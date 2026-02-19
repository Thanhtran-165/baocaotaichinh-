#!/usr/bin/env python3
"""
Script test monitor với dummy data
Dùng để test monitor trước khi chạy thật
"""

import time
import logging
from pathlib import Path
from datetime import datetime

# Setup logging như financial_reports_updater.py
log_dir = Path(__file__).resolve().parents[1] / "logs"
log_dir.mkdir(parents=True, exist_ok=True)

log_file = log_dir / "financial_update.log"

# Configure logger
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - stock_database.financial_reports_updater - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def simulate_update():
    """Giả lập update process"""
    print("🧪 Simulating financial update process...")
    print("   Creating dummy log entries for testing monitor\n")

    # Simulate batches
    symbols = ['VCB', 'VIC', 'HPG', 'MSN', 'VNM', 'FPT', 'STB', 'MBB', 'TCB', 'ACB']

    for batch_idx in range(1, 4):  # 3 batches
        logger.info(f"{'='*60}")
        logger.info(f"BATCH {batch_idx}/3")
        logger.info(f"{'='*60}")

        batch_results = {}
        for symbol in symbols[:3]:  # 3 symbols per batch
            # Simulate processing
            logger.info(f"INFO:stock_database.financial_reports_updater:Bắt đầu cập nhật tất cả báo cáo tài chính cho {symbol}...")

            time.sleep(0.5)  # Giả lập processing time

            # Random success/skip
            import random
            if random.random() > 0.3:
                records = random.randint(1, 4)
                logger.info(f"  ✅ {symbol}: {records} records")
                batch_results[symbol] = records
            else:
                logger.info(f"  ⊙ {symbol}: Skipped (data còn mới)")
                batch_results[symbol] = 0

            # Simulate rate limiting
            if random.random() > 0.8:
                logger.warning(f"⚠️  Rate limit warning: {random.randint(25, 32)} req/phút")

        # Pause message
        logger.info(f"⏸️  Pausing 120s before next batch...")

        print(f"✅ Batch {batch_idx}/3 completed")
        print(f"   Log written to: {log_file}")

        time.sleep(2)  # Giả lập pause (rút ngắn cho test)

    logger.info(f"{'='*60}")
    logger.info(f"🎉 ALL BATCHES COMPLETED")
    logger.info(f"{'='*60}")

    print(f"\n✅ Simulation complete!")
    print(f"📂 Log file: {log_file}")
    print(f"📊 Check monitor output above\n")

if __name__ == "__main__":
    try:
        simulate_update()
    except KeyboardInterrupt:
        print("\n\n⚠️  Test stopped by user")
