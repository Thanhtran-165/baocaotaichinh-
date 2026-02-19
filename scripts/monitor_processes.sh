#!/bin/bash
# Auto-monitor script for BCTC Quarterly and Historical Prices
# Checks every 30 minutes for errors

DB_PATH="/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/vietnam_stocks.db"
LOG_DIR="/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/logs"
MONITOR_LOG="$LOG_DIR/process_monitor.log"
ALERT_LOG="$LOG_DIR/process_alerts.log"

mkdir -p "$LOG_DIR"

echo "========================================" | tee -a "$MONITOR_LOG"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] Bắt đầu giám sát tự động (mỗi 30 phút)" | tee -a "$MONITOR_LOG"
echo "========================================" | tee -a "$MONITOR_LOG"

check_historical_prices() {
    echo "--- Checking Historical Prices Process ---" | tee -a "$MONITOR_LOG"

    # Check if process is running
    PRICE_PID=$(ps aux | grep "fill_price_history" | grep -v grep | awk '{print $2}')

    if [ -n "$PRICE_PID" ]; then
        echo "[OK] Historical Prices process running (PID: $PRICE_PID)" | tee -a "$MONITOR_LOG"

        # Check for errors in recent logs
        if [ -f "$LOG_DIR/price_history.log" ]; then
            RECENT_ERRORS=$(tail -100 "$LOG_DIR/price_history.log" 2>/dev/null | grep -iE "error|exception|traceback" | tail -5)
            if [ -n "$RECENT_ERRORS" ]; then
                echo "[ALERT] Errors found in price history log:" | tee -a "$ALERT_LOG"
                echo "$RECENT_ERRORS" | tee -a "$ALERT_LOG"
            fi
        fi
    else
        echo "[INFO] Historical Prices process not running (may have completed)" | tee -a "$MONITOR_LOG"
    fi

    # Check DB stats
    PRICE_TOTAL=$(sqlite3 "$DB_PATH" "SELECT COUNT(*) FROM stock_price_history;" 2>/dev/null)
    PRICE_SYMBOLS=$(sqlite3 "$DB_PATH" "SELECT COUNT(DISTINCT symbol) FROM stock_price_history;" 2>/dev/null)
    PRICE_LATEST=$(sqlite3 "$DB_PATH" "SELECT MAX(time) FROM stock_price_history;" 2>/dev/null)
    echo "[DB] Price History: $PRICE_TOTAL records, $PRICE_SYMBOLS symbols, latest: $PRICE_LATEST" | tee -a "$MONITOR_LOG"

    # Check 2026 data
    DATA_2026=$(sqlite3 "$DB_PATH" "SELECT COUNT(DISTINCT symbol) FROM stock_price_history WHERE time >= '2026-01-01';" 2>/dev/null)
    echo "[DB] Symbols with 2026 data: $DATA_2026" | tee -a "$MONITOR_LOG"
}

check_quarterly_bctc() {
    echo "--- Checking Quarterly BCTC Data ---" | tee -a "$MONITOR_LOG"

    # Check quarter data distribution
    Q_WITH_QUARTER=$(sqlite3 "$DB_PATH" "SELECT COUNT(*) FROM balance_sheet WHERE quarter IS NOT NULL;" 2>/dev/null)
    Q_SYMBOLS=$(sqlite3 "$DB_PATH" "SELECT COUNT(DISTINCT symbol) FROM balance_sheet;" 2>/dev/null)
    echo "[DB] Balance Sheet: $Q_WITH_QUARTER quarterly records, $Q_SYMBOLS symbols" | tee -a "$MONITOR_LOG"

    # Check for NULL quarters (should be minimal for annual data only)
    NULL_QUARTERS=$(sqlite3 "$DB_PATH" "SELECT COUNT(*) FROM balance_sheet WHERE quarter IS NULL;" 2>/dev/null)
    echo "[DB] Records with NULL quarter: $NULL_QUARTERS (annual data)" | tee -a "$MONITOR_LOG"

    # Check recent quarter data
    RECENT_Q=$(sqlite3 "$DB_PATH" "SELECT year || '-Q' || quarter, COUNT(*) FROM balance_sheet WHERE quarter IS NOT NULL GROUP BY year, quarter ORDER BY year DESC, quarter DESC LIMIT 4;" 2>/dev/null)
    echo "[DB] Recent quarterly data:" | tee -a "$MONITOR_LOG"
    echo "$RECENT_Q" | while read line; do echo "    $line" | tee -a "$MONITOR_LOG"; done
}

check_database_integrity() {
    echo "--- Checking Database Integrity ---" | tee -a "$MONITOR_LOG"

    # Check DB file size
    DB_SIZE=$(ls -lh "$DB_PATH" 2>/dev/null | awk '{print $5}')
    echo "[DB] Database size: $DB_SIZE" | tee -a "$MONITOR_LOG"

    # Quick integrity check
    INTEGRITY=$(sqlite3 "$DB_PATH" "PRAGMA quick_check;" 2>/dev/null)
    if [ "$INTEGRITY" = "ok" ]; then
        echo "[OK] Database integrity: OK" | tee -a "$MONITOR_LOG"
    else
        echo "[ALERT] Database integrity issue: $INTEGRITY" | tee -a "$ALERT_LOG"
    fi
}

# Main monitoring loop
while true; do
    echo "" | tee -a "$MONITOR_LOG"
    echo "========================================" | tee -a "$MONITOR_LOG"
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Health Check" | tee -a "$MONITOR_LOG"
    echo "========================================" | tee -a "$MONITOR_LOG"

    check_historical_prices
    echo "" | tee -a "$MONITOR_LOG"
    check_quarterly_bctc
    echo "" | tee -a "$MONITOR_LOG"
    check_database_integrity

    # Check for alerts
    if [ -f "$ALERT_LOG" ]; then
        RECENT_ALERTS=$(tail -20 "$ALERT_LOG" | grep "$(date '+%Y-%m-%d')" | head -10)
        if [ -n "$RECENT_ALERTS" ]; then
            echo "" | tee -a "$MONITOR_LOG"
            echo "⚠️ RECENT ALERTS:" | tee -a "$MONITOR_LOG"
            echo "$RECENT_ALERTS" | tee -a "$MONITOR_LOG"
        fi
    fi

    echo "" | tee -a "$MONITOR_LOG"
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Next check in 30 minutes..." | tee -a "$MONITOR_LOG"
    echo "" | tee -a "$MONITOR_LOG"

    sleep 1800  # 30 minutes = 1800 seconds
done
