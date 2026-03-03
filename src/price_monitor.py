#!/usr/bin/env python3
"""
Fetch daily prices and calculate technicals for all tracked assets.
"""
import sys
from pathlib import Path
from datetime import datetime, timedelta
import yfinance as yf
import pandas as pd
from market_db import MarketDB

def calculate_rsi(prices, period=14):
    """Calculate RSI indicator."""
    delta = prices.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi.iloc[-1] if not rsi.empty else None

def fetch_price_data(symbol: str, lookback_days: int = 250):
    """Fetch price data and calculate technicals."""
    try:
        ticker = yf.Ticker(symbol)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=lookback_days)
        
        # Fetch historical data
        hist = ticker.history(start=start_date, end=end_date)
        
        if hist.empty:
            print(f"  ⚠️  {symbol:12s} - No data available")
            return None
        
        # Latest row
        latest = hist.iloc[-1]
        close_prices = hist['Close']
        
        # Calculate technicals
        technicals = {
            'rsi_14': calculate_rsi(close_prices, 14),
            'ma_20': close_prices.rolling(window=20).mean().iloc[-1] if len(close_prices) >= 20 else None,
            'ma_50': close_prices.rolling(window=50).mean().iloc[-1] if len(close_prices) >= 50 else None,
            'ma_200': close_prices.rolling(window=200).mean().iloc[-1] if len(close_prices) >= 200 else None,
        }
        
        # OHLCV data
        ohlcv = {
            'open': float(latest['Open']),
            'high': float(latest['High']),
            'low': float(latest['Low']),
            'close': float(latest['Close']),
            'volume': int(latest['Volume']),
            'adj_close': float(latest['Close'])  # yfinance auto-adjusts
        }
        
        # Date
        date_str = hist.index[-1].strftime('%Y-%m-%d')
        
        return {
            'date': date_str,
            'ohlcv': ohlcv,
            'technicals': {k: float(v) if v and pd.notna(v) else None for k, v in technicals.items()}
        }
        
    except Exception as e:
        print(f"  ❌ {symbol:12s} - Error: {e}")
        return None

def update_all_prices(db: MarketDB):
    """Fetch and store prices for all tracked assets."""
    assets = db.get_all_assets()
    print(f"Fetching prices for {len(assets)} assets...\n")
    
    success_count = 0
    fail_count = 0
    
    for asset in assets:
        data = fetch_price_data(asset.symbol)
        
        if data:
            db.add_price_snapshot(
                asset.id,
                data['date'],
                data['ohlcv'],
                data['technicals']
            )
            
            # Display summary
            price = data['ohlcv']['close']
            rsi = data['technicals'].get('rsi_14')
            ma_20 = data['technicals'].get('ma_20')
            
            rsi_str = f"RSI {rsi:.1f}" if rsi else "RSI --"
            ma_str = f"vs MA20 {((price/ma_20 - 1)*100):+.1f}%" if ma_20 else ""
            
            print(f"  ✓ {asset.symbol:12s} ${price:8.2f}  {rsi_str:10s} {ma_str}")
            success_count += 1
        else:
            fail_count += 1
    
    print(f"\n✅ Price update complete: {success_count} success, {fail_count} failed")

if __name__ == "__main__":
    db_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent.parent / "data" / "market_intel.db"
    db = MarketDB(db_path)
    update_all_prices(db)
