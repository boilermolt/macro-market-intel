#!/usr/bin/env python3
"""
Generate defense contractor section for morning market brief.
Uses macro-market-intel database for price snapshots.
"""
import sys
from pathlib import Path
from market_db import MarketDB

def generate_defense_section(db: MarketDB) -> str:
    """Generate markdown section for defense contractors."""
    
    lines = []
    lines.append("## Defense Contractors & Geopolitical Risk Assets")
    lines.append("")
    
    # Get defense contractors
    defense_query = """
        SELECT 
            a.symbol, a.name, 
            ps.close, ps.rsi_14, ps.ma_20, ps.ma_50,
            ((ps.close / ps.ma_20 - 1) * 100) as vs_ma20
        FROM assets a
        LEFT JOIN price_snapshots ps ON a.id = ps.asset_id
        WHERE a.sector = 'Aerospace & Defense'
          AND ps.date = (SELECT MAX(date) FROM price_snapshots WHERE asset_id = a.id)
        ORDER BY a.symbol
    """
    
    import sqlite3
    with sqlite3.connect(db.db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(defense_query)
        defense_stocks = [dict(row) for row in cursor.fetchall()]
    
    if defense_stocks:
        lines.append("### US Defense Primes")
        us_defense = [s for s in defense_stocks if not s['symbol'].endswith('.TO') and s['symbol'] not in ['BAESY']]
        for stock in us_defense:
            rsi = f"RSI {stock['rsi_14']:.1f}" if stock['rsi_14'] else "RSI --"
            vs_ma20 = f"{stock['vs_ma20']:+.1f}%" if stock['vs_ma20'] else "n/a"
            
            # Signal interpretation
            signal = ""
            if stock['rsi_14']:
                if stock['rsi_14'] > 70:
                    signal = "🔥 overbought"
                elif stock['rsi_14'] < 30:
                    signal = "💎 oversold"
                elif stock['close'] and stock['ma_50']:
                    if stock['close'] > stock['ma_50']:
                        signal = "📈 above MA50"
                    else:
                        signal = "📉 below MA50"
            
            lines.append(f"- **{stock['symbol']}** ({stock['name']}): ${stock['close']:.2f} | {rsi} | vs MA20 {vs_ma20} {signal}")
        
        lines.append("")
        lines.append("### Canadian Defense")
        can_defense = [s for s in defense_stocks if s['symbol'].endswith('.TO')]
        for stock in can_defense:
            rsi = f"RSI {stock['rsi_14']:.1f}" if stock['rsi_14'] else "RSI --"
            vs_ma20 = f"{stock['vs_ma20']:+.1f}%" if stock['vs_ma20'] else "n/a"
            
            signal = ""
            if stock['rsi_14']:
                if stock['rsi_14'] > 70:
                    signal = "🔥 overbought"
                elif stock['rsi_14'] < 30:
                    signal = "💎 oversold"
            
            lines.append(f"- **{stock['symbol']}** ({stock['name']}): ${stock['close']:.2f} | {rsi} | vs MA20 {vs_ma20} {signal}")
    
    # Energy sector (geopolitical risk proxy)
    lines.append("")
    lines.append("### Energy (Geopolitical Risk Proxy)")
    
    energy_query = """
        SELECT 
            a.symbol, a.name,
            ps.close, ps.rsi_14,
            ((ps.close / ps.ma_20 - 1) * 100) as vs_ma20
        FROM assets a
        LEFT JOIN price_snapshots ps ON a.id = ps.asset_id
        WHERE a.sector = 'Energy'
          AND a.symbol IN ('XLE', 'XOP', 'USO')
          AND ps.date = (SELECT MAX(date) FROM price_snapshots WHERE asset_id = a.id)
        ORDER BY a.symbol
    """
    
    with sqlite3.connect(db.db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(energy_query)
        energy_etfs = [dict(row) for row in cursor.fetchall()]
    
    for etf in energy_etfs:
        rsi = f"RSI {etf['rsi_14']:.1f}" if etf['rsi_14'] else "RSI --"
        vs_ma20 = f"{etf['vs_ma20']:+.1f}%" if etf['vs_ma20'] else "n/a"
        lines.append(f"- **{etf['symbol']}**: ${etf['close']:.2f} | {rsi} | vs MA20 {vs_ma20}")
    
    # Commodities (safe haven / industrial demand)
    lines.append("")
    lines.append("### Commodities (Safe Haven + Industrial)")
    
    commodity_query = """
        SELECT 
            a.symbol, a.name,
            ps.close, ps.rsi_14,
            ((ps.close / ps.ma_20 - 1) * 100) as vs_ma20
        FROM assets a
        LEFT JOIN price_snapshots ps ON a.id = ps.asset_id
        WHERE a.sector = 'Commodities'
          AND a.symbol IN ('GLD', 'SLV', 'URA', 'COPX')
          AND ps.date = (SELECT MAX(date) FROM price_snapshots WHERE asset_id = a.id)
        ORDER BY a.symbol
    """
    
    with sqlite3.connect(db.db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(commodity_query)
        commodities = [dict(row) for row in cursor.fetchall()]
    
    for comm in commodities:
        rsi = f"RSI {comm['rsi_14']:.1f}" if comm['rsi_14'] else "RSI --"
        vs_ma20 = f"{comm['vs_ma20']:+.1f}%" if comm['vs_ma20'] else "n/a"
        lines.append(f"- **{comm['symbol']}**: ${comm['close']:.2f} | {rsi} | vs MA20 {vs_ma20}")
    
    lines.append("")
    lines.append("**Thematic Commentary:**")
    
    # Generate basic thematic commentary based on RSI/price action
    strong_defense = [s for s in defense_stocks if s.get('rsi_14') and s['rsi_14'] > 65]
    weak_defense = [s for s in defense_stocks if s.get('rsi_14') and s['rsi_14'] < 35]
    
    if strong_defense:
        symbols = ", ".join([s['symbol'] for s in strong_defense[:3]])
        lines.append(f"- Defense sector showing strength: {symbols} with RSI >65 (may be approaching overbought).")
    
    if weak_defense:
        symbols = ", ".join([s['symbol'] for s in weak_defense[:2]])
        lines.append(f"- Potential entry opportunities: {symbols} oversold (RSI <35).")
    
    if energy_etfs:
        avg_energy_rsi = sum(e.get('rsi_14', 50) or 50 for e in energy_etfs) / len(energy_etfs)
        if avg_energy_rsi > 65:
            lines.append("- Energy complex running hot (avg RSI >65) - watch for pullbacks or geopolitical catalysts.")
        elif avg_energy_rsi < 40:
            lines.append("- Energy weakness (avg RSI <40) - risk-off or oversupply concerns?")
    
    lines.append("")
    lines.append("*Data from macro-market-intel database. Last updated: [check price_snapshots table for dates]*")
    
    return "\n".join(lines)


if __name__ == "__main__":
    db_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent.parent / "data" / "market_intel.db"
    db = MarketDB(db_path)
    section = generate_defense_section(db)
    print(section)
