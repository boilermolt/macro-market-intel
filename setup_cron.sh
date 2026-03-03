#!/bin/bash
# Setup daily cron job for Macro Market Intel brief

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
VENV_PYTHON="$SCRIPT_DIR/venv/bin/python"
RECIPIENT="${1:-128boilerrat@gmail.com}"

# Cron entry (runs at 5:00 AM daily)
CRON_ENTRY="0 5 * * * cd $SCRIPT_DIR && $VENV_PYTHON src/price_monitor.py >> /tmp/market-intel-prices.log 2>&1 && $VENV_PYTHON src/daily_brief.py --send --to $RECIPIENT >> /tmp/market-intel-brief.log 2>&1"

echo "Setting up daily market brief cron job..."
echo "Schedule: 5:00 AM daily"
echo "Recipient: $RECIPIENT"
echo ""

# Check if entry already exists
if crontab -l 2>/dev/null | grep -q "market-intel"; then
    echo "⚠️  Existing market-intel cron job found. Remove it first:"
    echo "   crontab -e"
    echo ""
    echo "Or run: crontab -l | grep -v market-intel | crontab -"
    exit 1
fi

# Add to crontab
(crontab -l 2>/dev/null; echo "# Macro Market Intel - Daily Brief"; echo "$CRON_ENTRY") | crontab -

echo "✅ Cron job installed successfully!"
echo ""
echo "Verify with: crontab -l"
echo "Logs:"
echo "  - Prices: /tmp/market-intel-prices.log"
echo "  - Email: /tmp/market-intel-brief.log"
echo ""
echo "To remove: crontab -l | grep -v market-intel | crontab -"
