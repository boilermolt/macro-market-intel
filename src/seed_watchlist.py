#!/usr/bin/env python3
"""
Seed the database with initial defense contractor & macro asset watchlist.
"""
import sys
from pathlib import Path
from market_db import MarketDB, Asset

def seed_watchlist(db: MarketDB):
    """Seed initial watchlist of defense contractors, energy, commodities."""
    
    assets = [
        # US Defense Contractors
        ("LMT", "Lockheed Martin", "Aerospace & Defense", "equity", "NYSE"),
        ("RTX", "RTX Corporation", "Aerospace & Defense", "equity", "NYSE"),
        ("NOC", "Northrop Grumman", "Aerospace & Defense", "equity", "NYSE"),
        ("GD", "General Dynamics", "Aerospace & Defense", "equity", "NYSE"),
        ("BA", "Boeing", "Aerospace & Defense", "equity", "NYSE"),
        ("LHX", "L3Harris Technologies", "Aerospace & Defense", "equity", "NYSE"),
        ("HII", "Huntington Ingalls Industries", "Aerospace & Defense", "equity", "NYSE"),
        
        # Canadian Defense
        ("CAE.TO", "CAE Inc", "Aerospace & Defense", "equity", "TSX"),
        ("MDA.TO", "MDA Ltd", "Aerospace & Defense", "equity", "TSX"),
        
        # European Defense (ADRs or direct)
        ("BAESY", "BAE Systems (ADR)", "Aerospace & Defense", "equity", "OTC"),
        
        # Energy (Geopolitical Risk)
        ("XLE", "Energy Select Sector SPDR", "Energy", "etf", "NYSE"),
        ("XOP", "SPDR S&P Oil & Gas Exploration", "Energy", "etf", "NYSE"),
        ("USO", "United States Oil Fund", "Energy", "etf", "NYSE"),
        ("XOM", "Exxon Mobil", "Energy", "equity", "NYSE"),
        ("CVX", "Chevron", "Energy", "equity", "NYSE"),
        ("COP", "ConocoPhillips", "Energy", "equity", "NYSE"),
        ("CNQ.TO", "Canadian Natural Resources", "Energy", "equity", "TSX"),
        ("SU.TO", "Suncor Energy", "Energy", "equity", "TSX"),
        
        # Commodities
        ("GLD", "SPDR Gold Trust", "Commodities", "etf", "NYSE"),
        ("SLV", "iShares Silver Trust", "Commodities", "etf", "NYSE"),
        ("URA", "Global X Uranium ETF", "Commodities", "etf", "NYSE"),
        ("COPX", "Global X Copper Miners ETF", "Commodities", "etf", "NYSE"),
        ("DBA", "Invesco DB Agriculture Fund", "Commodities", "etf", "NYSE"),
        
        # Broad Market (Context)
        ("SPY", "SPDR S&P 500 ETF", "Broad Market", "etf", "NYSE"),
        ("QQQ", "Invesco QQQ Trust", "Broad Market", "etf", "NASDAQ"),
        ("XEQT.TO", "iShares Core Equity ETF Portfolio", "Broad Market", "etf", "TSX"),
        
        # Volatility / Risk
        ("VIX", "CBOE Volatility Index", "Volatility", "index", "CBOE"),
        ("TLT", "iShares 20+ Year Treasury Bond ETF", "Fixed Income", "etf", "NASDAQ"),
    ]
    
    print(f"Seeding {len(assets)} assets...")
    for symbol, name, sector, asset_class, exchange in assets:
        asset = Asset(
            symbol=symbol,
            name=name,
            sector=sector,
            asset_class=asset_class,
            exchange=exchange
        )
        asset_id = db.add_asset(asset)
        print(f"  ✓ {symbol:12s} ({sector})")
    
    print(f"\n✅ Watchlist seeded successfully.")

if __name__ == "__main__":
    db_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent.parent / "data" / "market_intel.db"
    db = MarketDB(db_path)
    seed_watchlist(db)
