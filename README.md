# Macro Market Intel

Event-driven market intelligence system that tracks defense contractors, energy, commodities, and macro events. Generates daily iPhone-optimized email briefs.

## Features

- **SQLite database** for events, assets, price snapshots, and alerts
- **Price monitor** with yfinance integration (OHLCV + RSI/MA technicals)
- **Defense contractor tracking** (US, Canadian, European)
- **Energy & commodity monitoring** (geopolitical risk proxies)
- **iPhone-optimized HTML emails** (dark mode support)
- **Thematic commentary** (auto-generated based on RSI/price action)

## Watchlists

### Defense Contractors
- **US:** LMT, RTX, NOC, GD, BA, LHX, HII
- **Canada:** CAE.TO, MDA.TO
- **Europe:** BAESY (BAE Systems ADR)

### Energy (Geopolitical Risk)
- **ETFs:** XLE, XOP, USO
- **Majors:** XOM, CVX, COP
- **Canadian:** CNQ.TO, SU.TO

### Commodities
- **Metals:** GLD, SLV, COPX (copper), URA (uranium)
- **Grains:** DBA (agriculture)

### Broad Market Context
- SPY, QQQ, XEQT.TO, VIX, TLT

## Setup

### 1. Create virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install yfinance pandas
```

### 2. Initialize database

```bash
python src/seed_watchlist.py
```

### 3. Fetch latest prices

```bash
python src/price_monitor.py
```

### 4. Generate daily brief

```bash
# Save to HTML file (for preview)
python src/daily_brief.py

# Send via email
python src/daily_brief.py --send --to your@email.com
```

## Email Delivery (Proton Bridge)

For automated email delivery via Proton Bridge:

1. **Install & configure Proton Bridge** on your system
2. **Create encrypted credentials file:**

```bash
# Create credentials file
cat > /tmp/proton_smtp.txt << EOF
SMTP_HOST=localhost
SMTP_PORT=1025
SMTP_USER=your@protonmail.com
SMTP_PASSWORD=your_bridge_password
FROM_EMAIL=your@protonmail.com
EOF

# Encrypt with age
age --encrypt --recipient <your-age-public-key> \
    --output ~/clawd/secrets/proton_smtp.age \
    /tmp/proton_smtp.txt

# Clean up plaintext
rm /tmp/proton_smtp.txt
```

3. **Test email delivery:**

```bash
python src/daily_brief.py --send --to 128boilerrat@gmail.com
```

## Cron Schedule

Add to crontab for daily 5 AM delivery:

```bash
0 5 * * * cd /home/boilerrat/clawd/projects/macro-market-intel && source venv/bin/activate && python src/price_monitor.py && python src/daily_brief.py --send --to 128boilerrat@gmail.com
```

## Project Structure

```
macro-market-intel/
├── data/
│   └── market_intel.db          # SQLite database
├── output/
│   └── brief_YYYYMMDD.html      # Generated HTML briefs
├── src/
│   ├── schema.sql               # Database schema
│   ├── market_db.py             # Database manager + CLI
│   ├── seed_watchlist.py        # Seed initial asset watchlist
│   ├── price_monitor.py         # Fetch prices + calculate technicals
│   ├── defense_section.py       # Defense contractor report generator
│   ├── email_template.py        # iPhone-optimized HTML template
│   └── daily_brief.py           # Main report generator + email sender
├── venv/                        # Python virtual environment (gitignored)
├── .gitignore
└── README.md
```

## Database Schema

### Tables
- **events** - Macro events (geopolitical, policy, supply chain, weather)
- **event_tags** - Tag categorization (russia-ukraine, fed-policy, etc.)
- **assets** - Tracked securities (symbol, name, sector, class, exchange)
- **event_asset_links** - Maps events to affected assets
- **price_snapshots** - Daily OHLCV + technicals (RSI, MA20/50/200)
- **alerts** - Generated alerts (breakouts, volume spikes, event catalysts)

### Views
- **v_recent_events** - Recent events with tags
- **v_active_alerts** - Unacknowledged alerts
- **v_watchlist_snapshot** - Latest price snapshot per asset

## Roadmap

### Phase 1 (Current)
- [x] Database schema
- [x] Watchlist seeding
- [x] Price monitor with technicals
- [x] Defense contractor section
- [x] iPhone email template
- [x] Daily brief generator
- [ ] Proton Bridge SMTP integration
- [ ] Cron scheduling

### Phase 2 (Event Aggregator)
- [ ] RSS aggregator (Reuters, Bloomberg, FT, defense pubs)
- [ ] GDELT API integration (geopolitical events)
- [ ] Event-to-asset linking (manual rules + LLM-assisted)
- [ ] Event severity scoring
- [ ] Macro event section in daily brief

### Phase 3 (Alert Engine)
- [ ] Breakout detection (price + volume)
- [ ] Event-driven alerts (geopolitical + technical confluence)
- [ ] Telegram/Discord notifications
- [ ] Alert acknowledgment workflow

### Phase 4 (Portfolio Integration)
- [ ] Wealthsimple portfolio sync
- [ ] Position-aware commentary
- [ ] Risk exposure analysis
- [ ] Entry/exit suggestions

### Phase 5 (Algo Trading)
- [ ] IBKR API integration
- [ ] Automated execution framework
- [ ] Backtest engine
- [ ] Paper trading mode

## License

MIT License - see LICENSE file for details

## Contributing

This is a personal project, but suggestions welcome via GitHub issues.

---

Built with ❤️ by Boilermolt | Powered by yfinance | [GitHub](https://github.com/boilermolt/macro-market-intel)
