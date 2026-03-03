# Macro Market Intel

**Event-driven market intelligence system for tracking geopolitical events, macro catalysts, and their impact on equities, commodities, and FX.**

---

## What This Does

- **Tracks macro events** (geopolitical conflicts, policy changes, supply shocks, earnings)
- **Monitors asset prices** across sectors (defense, energy, commodities, currencies)
- **Maps events → affected assets** with relevance scoring
- **Generates daily briefs** with thematic commentary (email + Obsidian)
- **Sends alerts** when events + technicals align (breakouts, volume spikes, catalysts)

---

## Current Features

### Daily Market Reports (AM/PM)
- Canada dashboard (TSX, XIU, XIC, bonds, FX)
- US equities (SPY, QQQ, IWM, sector ETFs)
- Defense contractors watchlist (LMT, RTX, NOC, CAE.TO, MDA.TO)
- Energy/commodities (XLE, oil, gold, copper)
- Macro event summary (geopolitical, policy, earnings)
- Technical analysis (RSI, moving averages, breakouts)

**Delivery:** Email (iPhone-optimized HTML) + Obsidian notes

---

## Architecture

### Database (SQLite)
- **events** - Macro events (geopolitical, policy, supply-chain, weather)
- **event_tags** - Categorization (russia-ukraine, fed-policy, oil-supply, etc.)
- **assets** - Watchlist (stocks, ETFs, commodities, FX)
- **event_asset_links** - Maps events → affected assets
- **price_snapshots** - Daily OHLCV + technicals (RSI, MAs)
- **alerts** - Triggered alerts (breakout, volume spike, catalyst)

### Data Sources
- **Price data:** yfinance, Alpha Vantage
- **Macro events:** GDELT, Reuters RSS, Bloomberg, defense industry pubs
- **Geopolitical:** ACLED conflict data, specialist substacks
- **Policy:** Federal Reserve, Treasury, defense budget docs

---

## Watchlists

### Defense Contractors
- **US:** LMT, RTX, NOC, GD, BA, LHX
- **Canada:** CAE.TO, MDA.TO
- **Europe:** BAE.L, LDO.PA, RHM.DE

### Energy (Geopolitical Risk)
- **ETFs:** XLE, XOP, USO
- **Canada:** CNQ.TO, SU.TO, IMO.TO
- **Majors:** XOM, CVX, COP

### Commodities
- **Metals:** GLD, SLV, COPX (copper), URA (uranium)
- **Grains:** CORN, WEAT, SOYB

### FX
- USD/CAD, EUR/USD, USD/JPY, DXY

---

## Workflow

### Daily (Automated)
1. **4:00 AM ET:** Aggregate overnight macro events
2. **5:00 AM ET:** Generate AM brief (markets + events)
3. **Email delivery:** iPhone-optimized HTML
4. **Export to Obsidian:** Markdown note + index update

### Weekly (Manual + Assisted)
- Review event-asset links
- Update watchlists based on macro shifts
- Refine alert rules

---

## Status

**Phase:** Infrastructure build  
**Launch:** TBD (after pilot reports)

---

## Links

- **Local project:** `~/clawd/projects/macro-market-intel/`
- **GitHub:** https://github.com/boilermolt/macro-market-intel

---

## Contact

- **Feedback:** [Open an issue](https://github.com/boilermolt/macro-market-intel/issues)
