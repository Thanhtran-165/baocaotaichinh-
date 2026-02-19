"""
Multi-Source Rate Limiter
Track rate limits separately for each data source (VCI, TCBS, MAS, etc.)
"""

import time
import logging
from datetime import datetime
from typing import Dict, Optional
from collections import defaultdict

logger = logging.getLogger(__name__)


class MultiSourceRateLimiter:
    """
    Track rate limits separately for each source
    VCI: 60 req/min
    TCBS: 60 req/min
    MAS: 60 req/min
    """

    def __init__(self, default_requests_per_minute: int = 60):
        """
        Initialize multi-source rate limiter

        Args:
            default_requests_per_minute: Default limit for unknown sources
        """
        self.default_limit = default_requests_per_minute

        # Track each source independently
        self.source_limits = {
            'VCI': 60,
            'TCBS': 60,
            'MAS': 60,
            'VND': 60
        }

        # Counters per source
        self.minute_counts = defaultdict(int)
        self.hour_counts = defaultdict(int)
        # Use callables returning "now" for per-source initial timestamps.
        # `defaultdict(datetime)` would call `datetime()` (requires year, month, day) and crash.
        self.last_minute_reset = defaultdict(datetime.now)
        self.last_hour_reset = defaultdict(datetime.now)

        # Delays per source
        self.source_delays = {}

    def get_rate_limit(self, source: str) -> int:
        """Get rate limit for specific source"""
        return self.source_limits.get(source.upper(), self.default_limit)

    def set_rate_limit(self, source: str, limit: int):
        """Set custom rate limit for a source"""
        self.source_limits[source.upper()] = limit
        logger.info(f"Set rate limit for {source}: {limit} requests/min")

    def check_rate_limit(self, source: str) -> bool:
        """
        Check and enforce rate limit for specific source

        Args:
            source: Data source name (VCI, TCBS, MAS, etc.)

        Returns:
            bool: True if OK, False if should wait
        """
        source = source.upper()
        now = datetime.now()

        # Get limit for this source
        limit = self.get_rate_limit(source)

        # Reset counters if needed
        time_since_minute = (now - self.last_minute_reset[source]).total_seconds()
        if time_since_minute >= 60:
            self.minute_counts[source] = 0
            self.last_minute_reset[source] = now

        time_since_hour = (now - self.last_hour_reset[source]).total_seconds()
        if time_since_hour >= 3600:
            self.hour_counts[source] = 0
            self.last_hour_reset[source] = now

        # Check minute limit (with buffer)
        if self.minute_counts[source] >= limit - 2:
            wait_time = 60 - time_since_minute
            logger.warning(f"[{source}] Rate limit reached, wait {wait_time:.1f}s")
            time.sleep(wait_time)
            self.minute_counts[source] = 0
            self.last_minute_reset[source] = datetime.now()
            return False

        # Check hour limit (3000 req/hour for all sources combined)
        if self.hour_counts[source] >= 2800:  # Buffer 200
            wait_time = 3600 - time_since_hour
            logger.warning(f"[{source}] Hourly limit reached, wait {wait_time:.0f}s")
            time.sleep(wait_time)
            self.hour_counts[source] = 0
            self.last_hour_reset[source] = datetime.now()
            return False

        # Calculate delay
        delay = max(0.6, 60.0 / limit)
        time.sleep(delay)

        # Increment counters
        self.minute_counts[source] += 1
        self.hour_counts[source] += 1

        # Log progress
        if self.minute_counts[source] % 30 == 0:
            logger.info(f"[{source}] {self.minute_counts[source]} req/min, "
                       f"{self.hour_counts[source]} req/hour")

        return True

    def get_stats(self) -> Dict:
        """Get rate limit statistics for all sources"""
        stats = {}
        for source in self.source_limits.keys():
            stats[source] = {
                'minute_count': self.minute_counts[source],
                'hour_count': self.hour_counts[source],
                'limit': self.source_limits[source]
            }
        return stats


# Singleton instance
_global_limiter = None


def get_rate_limiter() -> MultiSourceRateLimiter:
    """Get global rate limiter instance"""
    global _global_limiter
    if _global_limiter is None:
        _global_limiter = MultiSourceRateLimiter()
    return _global_limiter
