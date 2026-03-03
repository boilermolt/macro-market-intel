#!/usr/bin/env python3
"""
Generate and send daily market intelligence brief.
Combines defense contractor analysis, market overview, and macro events.
"""
import sys
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path
from datetime import datetime
import subprocess

from market_db import MarketDB
from defense_section import generate_defense_section
from email_template import generate_email_html


def get_proton_bridge_smtp():
    """Get Proton Bridge SMTP credentials from encrypted file."""
    credentials_file = Path.home() / "clawd" / "secrets" / "proton.env.age"
    key_file = Path.home() / ".config" / "age" / "keys.txt"
    
    if not credentials_file.exists():
        raise FileNotFoundError(
            f"Proton Bridge credentials not found at {credentials_file}\n"
            "Expected: ~/clawd/secrets/proton.env.age"
        )
    
    if not key_file.exists():
        raise FileNotFoundError(
            f"Age key not found at {key_file}\n"
            "Expected: ~/.config/age/keys.txt"
        )
    
    # Decrypt with age
    try:
        result = subprocess.run(
            ["age", "-d", "-i", str(key_file), str(credentials_file)],
            capture_output=True,
            text=True,
            check=True
        )
        
        # Parse env-style config
        config = {}
        for line in result.stdout.strip().split('\n'):
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split('=', 1)
            config[key.strip()] = value.strip()
        
        smtp_user = config.get('PROTON_BRIDGE_USER') or config.get('PROTON_EMAIL')
        from_email = config.get('PROTON_EMAIL') or smtp_user
        
        return {
            'host': config.get('SMTP_HOST', '127.0.0.1'),
            'port': int(config.get('SMTP_PORT', 1025)),
            'user': smtp_user,
            'password': config.get('PROTON_BRIDGE_PASS'),
            'from_email': from_email,
            'security': (config.get('SMTP_SECURITY') or '').upper()
        }
    
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Failed to decrypt Proton Bridge credentials: {e.stderr}")


def send_email(to_email: str, subject: str, html_body: str, smtp_config: dict = None):
    """Send HTML email via SMTP."""
    import ssl
    
    if smtp_config is None:
        smtp_config = get_proton_bridge_smtp()
    
    msg = MIMEMultipart('alternative')
    msg['Subject'] = subject
    msg['From'] = smtp_config['from_email']
    msg['To'] = to_email
    
    # Add plain text fallback
    text_part = MIMEText("This email requires HTML support to display properly.", 'plain')
    html_part = MIMEText(html_body, 'html')
    msg.attach(text_part)
    msg.attach(html_part)
    
    # Bridge uses local cert; allow unverified for localhost
    local_ctx = ssl._create_unverified_context()
    sec = smtp_config.get('security', '')
    
    try:
        if "SSL" in sec and "START" not in sec:
            # Direct SSL
            with smtplib.SMTP_SSL(smtp_config['host'], smtp_config['port'], 
                                   context=local_ctx, timeout=30) as server:
                if smtp_config.get('password'):
                    server.login(smtp_config['user'], smtp_config['password'])
                server.send_message(msg)
        elif "START" in sec:
            # STARTTLS
            with smtplib.SMTP(smtp_config['host'], smtp_config['port'], timeout=30) as server:
                server.ehlo()
                server.starttls(context=local_ctx)
                server.ehlo()
                if smtp_config.get('password'):
                    server.login(smtp_config['user'], smtp_config['password'])
                server.send_message(msg)
        else:
            # Plain SMTP (no TLS)
            with smtplib.SMTP(smtp_config['host'], smtp_config['port'], timeout=30) as server:
                if smtp_config.get('password'):
                    server.login(smtp_config['user'], smtp_config['password'])
                server.send_message(msg)
        
        print(f"✅ Email sent to {to_email}")
    
    except Exception as e:
        raise RuntimeError(f"Failed to send email: {e}")


def generate_daily_brief(db: MarketDB) -> dict:
    """Generate daily market intelligence brief."""
    
    now = datetime.now()
    date_str = now.strftime("%B %d, %Y")
    
    # Generate defense section (markdown)
    defense_md = generate_defense_section(db)
    
    # Market overview (fetch key indices)
    import sqlite3
    with sqlite3.connect(db.db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Get key indices
        indices_query = """
            SELECT a.symbol, a.name, ps.close, ps.rsi_14,
                   ((ps.close / ps.ma_20 - 1) * 100) as vs_ma20
            FROM assets a
            LEFT JOIN price_snapshots ps ON a.id = ps.asset_id
            WHERE a.symbol IN ('SPY', 'QQQ', 'XEQT.TO', 'TLT', 'GLD')
              AND ps.date = (SELECT MAX(date) FROM price_snapshots WHERE asset_id = a.id)
            ORDER BY a.symbol
        """
        cursor.execute(indices_query)
        indices = [dict(row) for row in cursor.fetchall()]
    
    # Build sections for email
    sections = []
    
    # 1. Market Overview
    overview_content = "<ul>"
    for idx in indices:
        rsi = f"RSI {idx['rsi_14']:.1f}" if idx['rsi_14'] else "RSI --"
        vs_ma20 = f"{idx['vs_ma20']:+.1f}%" if idx['vs_ma20'] else "n/a"
        
        signal = ""
        if idx['rsi_14']:
            if idx['rsi_14'] < 40:
                signal = "📉 weak"
            elif idx['rsi_14'] > 60:
                signal = "📈 strong"
        
        overview_content += f"<li><strong>{idx['symbol']}:</strong> ${idx['close']:.2f} | {rsi} | vs MA20 {vs_ma20} {signal}</li>"
    
    overview_content += "</ul>"
    
    sections.append({
        "heading": "Market Overview",
        "content": overview_content
    })
    
    # 2. Defense & Geopolitical Risk Assets
    # Convert markdown defense section to HTML
    defense_html = defense_md.replace('\n', '<br>')
    defense_html = defense_html.replace('##', '<h3>').replace('<h3> ', '<h3>').replace('<br><h3>', '</p><h3>').replace('</h3><br>', '</h3><p>')
    defense_html = f"<div>{defense_html}</div>"
    
    sections.append({
        "heading": "Defense & Geopolitical Risk",
        "content": defense_html
    })
    
    # 3. Macro Events (placeholder for now)
    sections.append({
        "heading": "Macro Events",
        "content": "<p><em>Event aggregator coming soon. For now, check:</em></p><ul><li>Fed speeches & policy announcements</li><li>Geopolitical developments (Ukraine, Middle East, Taiwan)</li><li>Major earnings releases</li></ul>"
    })
    
    # Footer
    footer = f"Generated {now.strftime('%Y-%m-%d %H:%M')} ET | Data: yfinance | <a href='https://github.com/boilermolt/macro-market-intel'>GitHub</a>"
    
    # Generate HTML email
    title = f"Market Intel Brief - {date_str}"
    html = generate_email_html(title, sections, footer)
    
    return {
        'title': title,
        'html': html,
        'date': date_str
    }


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Generate and send daily market brief")
    parser.add_argument('--to', default='128boilerrat@gmail.com', help='Recipient email')
    parser.add_argument('--send', action='store_true', help='Send email (default: save to file)')
    parser.add_argument('--db', default=None, help='Database path')
    
    args = parser.parse_args()
    
    # Database
    db_path = Path(args.db) if args.db else Path(__file__).parent.parent / "data" / "market_intel.db"
    db = MarketDB(db_path)
    
    # Generate brief
    print("Generating daily market brief...")
    brief = generate_daily_brief(db)
    
    if args.send:
        # Send email
        print(f"Sending to {args.to}...")
        send_email(args.to, brief['title'], brief['html'])
    else:
        # Save to file
        output_path = Path(__file__).parent.parent / "output" / f"brief_{datetime.now().strftime('%Y%m%d')}.html"
        output_path.parent.mkdir(exist_ok=True)
        
        with open(output_path, 'w') as f:
            f.write(brief['html'])
        
        print(f"✅ Brief saved to {output_path}")
        print(f"   Open in browser to preview: file://{output_path.absolute()}")


if __name__ == "__main__":
    main()
