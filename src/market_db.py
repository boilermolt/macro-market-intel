#!/usr/bin/env python3
"""
Macro Market Intel - Database Manager
"""

import sqlite3
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, date

DB_PATH = Path(__file__).parent.parent / "data" / "market_intel.db"
SCHEMA_PATH = Path(__file__).parent / "schema.sql"


@dataclass
class Event:
    date: str
    category: str
    title: str
    summary: str
    source_url: Optional[str] = None
    severity: int = 5
    tags: List[str] = None
    id: Optional[int] = None


@dataclass
class Asset:
    symbol: str
    name: str
    sector: Optional[str] = None
    asset_class: str = "equity"
    exchange: Optional[str] = None
    watchlist: Optional[str] = None
    id: Optional[int] = None


class MarketDB:
    """Manage market intelligence database."""
    
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """Initialize database schema."""
        with sqlite3.connect(self.db_path) as conn:
            schema = SCHEMA_PATH.read_text()
            conn.executescript(schema)
    
    def add_event(self, event: Event) -> int:
        """Add an event. Returns event ID."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO events (date, category, title, summary, source_url, severity)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (event.date, event.category, event.title, event.summary, 
                  event.source_url, event.severity))
            event_id = cursor.lastrowid
            
            if event.tags:
                for tag in event.tags:
                    cursor.execute("""
                        INSERT INTO event_tags (event_id, tag) VALUES (?, ?)
                    """, (event_id, tag))
            
            conn.commit()
            return event_id
    
    def add_asset(self, asset: Asset) -> int:
        """Add an asset. Returns asset ID."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO assets (symbol, name, sector, asset_class, exchange, watchlist)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(symbol) DO UPDATE SET
                    name=excluded.name,
                    sector=excluded.sector,
                    watchlist=excluded.watchlist
            """, (asset.symbol, asset.name, asset.sector, asset.asset_class,
                  asset.exchange, asset.watchlist))
            
            cursor.execute("SELECT id FROM assets WHERE symbol = ?", (asset.symbol,))
            return cursor.fetchone()[0]
    
    def link_event_asset(self, event_id: int, asset_id: int, relevance: float = 0.5, notes: str = None):
        """Link an event to an asset."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO event_asset_links 
                (event_id, asset_id, relevance_score, notes)
                VALUES (?, ?, ?, ?)
            """, (event_id, asset_id, relevance, notes))
    
    def add_price_snapshot(self, asset_id: int, date: str, ohlcv: dict, technicals: dict):
        """Add daily price snapshot."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO price_snapshots
                (asset_id, date, open, high, low, close, volume, adj_close,
                 rsi_14, ma_20, ma_50, ma_200)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                asset_id, date,
                ohlcv.get('open'), ohlcv.get('high'), ohlcv.get('low'),
                ohlcv.get('close'), ohlcv.get('volume'), ohlcv.get('adj_close'),
                technicals.get('rsi_14'), technicals.get('ma_20'),
                technicals.get('ma_50'), technicals.get('ma_200')
            ))
    
    def add_alert(self, asset_id: int, alert_type: str, triggered_price: float,
                  notes: str = None, event_id: int = None):
        """Add an alert."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO alerts 
                (date, event_id, asset_id, alert_type, triggered_price, notes)
                VALUES (date('now'), ?, ?, ?, ?, ?)
            """, (event_id, asset_id, alert_type, triggered_price, notes))
    
    def get_recent_events(self, days: int = 7) -> List[Dict]:
        """Get recent events."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM v_recent_events
                WHERE date >= date('now', ?)
                ORDER BY date DESC, severity DESC
            """, (f'-{days} days',))
            return [dict(row) for row in cursor.fetchall()]
    
    def get_active_alerts(self) -> List[Dict]:
        """Get unacknowledged alerts."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM v_active_alerts")
            return [dict(row) for row in cursor.fetchall()]
    
    def get_watchlist_snapshot(self, watchlist: str = None) -> List[Dict]:
        """Get latest price snapshot for a watchlist."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            if watchlist:
                cursor.execute("""
                    SELECT * FROM v_watchlist_snapshot WHERE watchlist = ?
                """, (watchlist,))
            else:
                cursor.execute("SELECT * FROM v_watchlist_snapshot")
            return [dict(row) for row in cursor.fetchall()]
    
    def get_asset_by_symbol(self, symbol: str) -> Optional[Dict]:
        """Get asset by symbol."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM assets WHERE symbol = ?", (symbol,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def get_all_assets(self) -> List[Asset]:
        """Get all assets."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT id, symbol, name, sector, asset_class, exchange, watchlist FROM assets ORDER BY symbol")
            return [Asset(**dict(row)) for row in cursor.fetchall()]


def main():
    """CLI for market database."""
    import sys
    
    db = MarketDB()
    
    if len(sys.argv) < 2:
        print("Usage: market_db.py [events|alerts|watchlist <name>]")
        return 1
    
    command = sys.argv[1]
    
    if command == 'events':
        events = db.get_recent_events(days=7)
        print(f"\n📰 Recent Events (Last 7 Days): {len(events)}\n")
        for e in events:
            print(f"  [{e['date']}] {e['category'].upper()}")
            print(f"  {e['title']} (severity: {e['severity']}/10)")
            if e['tags']:
                print(f"  Tags: {e['tags']}")
            print()
    
    elif command == 'alerts':
        alerts = db.get_active_alerts()
        print(f"\n🚨 Active Alerts: {len(alerts)}\n")
        for a in alerts:
            print(f"  {a['symbol']} ({a['watchlist']}): {a['alert_type']}")
            print(f"  Price: {a['triggered_price']} | {a['notes']}")
            if a['event_title']:
                print(f"  Event: {a['event_title']}")
            print()
    
    elif command == 'watchlist':
        wl = sys.argv[2] if len(sys.argv) > 2 else None
        snapshot = db.get_watchlist_snapshot(wl)
        print(f"\n📊 Watchlist Snapshot: {wl or 'ALL'}\n")
        for s in snapshot:
            print(f"  {s['symbol']} ({s['name']})")
            print(f"  Price: {s['close']:.2f} | RSI: {s['rsi_14']:.1f} | MA Position: {s['ma_position']}")
            print()
    
    else:
        print(f"Unknown command: {command}")
        return 1


if __name__ == "__main__":
    exit(main() or 0)
