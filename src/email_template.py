#!/usr/bin/env python3
"""
iPhone-optimized HTML email template for market briefs.
Responsive design that works well on iPhone Mail app.
"""

def generate_email_html(title: str, sections: list[dict], footer: str = None) -> str:
    """
    Generate iPhone-optimized HTML email.
    
    Args:
        title: Email subject/title
        sections: List of dicts with 'heading' and 'content' (markdown or HTML)
        footer: Optional footer text
    
    Returns:
        Complete HTML email string
    """
    
    # Convert markdown-style bold to HTML
    def md_to_html(text: str) -> str:
        """Basic markdown to HTML conversion."""
        import re
        # Bold: **text** -> <strong>text</strong>
        text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
        # Emoji-based headers
        text = re.sub(r'^(📈|📉|🔥|💎|⚠️|✅)', r'<span style="font-size: 1.2em;">\1</span>', text, flags=re.MULTILINE)
        return text
    
    sections_html = ""
    for section in sections:
        heading = section.get('heading', '')
        content = md_to_html(section.get('content', ''))
        
        sections_html += f"""
        <div class="section">
            <h2>{heading}</h2>
            <div class="content">
                {content}
            </div>
        </div>
        """
    
    footer_html = ""
    if footer:
        footer_html = f"""
        <div class="footer">
            {md_to_html(footer)}
        </div>
        """
    
    html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="color-scheme" content="light dark">
    <meta name="supported-color-schemes" content="light dark">
    <title>{title}</title>
    <style>
        /* Base styles */
        body {{
            margin: 0;
            padding: 0;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
            font-size: 16px;
            line-height: 1.6;
            color: #1d1d1f;
            background-color: #f5f5f7;
        }}
        
        /* Container */
        .container {{
            max-width: 600px;
            margin: 0 auto;
            background-color: #ffffff;
        }}
        
        /* Header */
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #ffffff;
            padding: 24px 20px;
            text-align: center;
        }}
        
        .header h1 {{
            margin: 0;
            font-size: 24px;
            font-weight: 600;
            letter-spacing: -0.5px;
        }}
        
        .header .subtitle {{
            margin: 8px 0 0 0;
            font-size: 14px;
            opacity: 0.9;
        }}
        
        /* Section */
        .section {{
            padding: 20px;
            border-bottom: 1px solid #e5e5e7;
        }}
        
        .section:last-of-type {{
            border-bottom: none;
        }}
        
        .section h2 {{
            margin: 0 0 12px 0;
            font-size: 18px;
            font-weight: 600;
            color: #1d1d1f;
        }}
        
        .content {{
            font-size: 15px;
            line-height: 1.6;
            color: #424245;
        }}
        
        .content p {{
            margin: 0 0 12px 0;
        }}
        
        .content ul {{
            margin: 0 0 12px 0;
            padding-left: 20px;
        }}
        
        .content li {{
            margin-bottom: 8px;
        }}
        
        .content strong {{
            color: #1d1d1f;
            font-weight: 600;
        }}
        
        /* Metric cards */
        .metrics {{
            display: flex;
            flex-wrap: wrap;
            gap: 12px;
            margin: 16px 0;
        }}
        
        .metric {{
            flex: 1;
            min-width: 140px;
            padding: 12px;
            background-color: #f5f5f7;
            border-radius: 8px;
        }}
        
        .metric-label {{
            font-size: 13px;
            color: #86868b;
            margin-bottom: 4px;
        }}
        
        .metric-value {{
            font-size: 20px;
            font-weight: 600;
            color: #1d1d1f;
        }}
        
        .metric-change {{
            font-size: 14px;
            margin-top: 4px;
        }}
        
        .positive {{
            color: #34c759;
        }}
        
        .negative {{
            color: #ff3b30;
        }}
        
        /* Footer */
        .footer {{
            padding: 20px;
            background-color: #f5f5f7;
            font-size: 13px;
            color: #86868b;
            text-align: center;
            line-height: 1.5;
        }}
        
        /* Dark mode support */
        @media (prefers-color-scheme: dark) {{
            body {{
                background-color: #000000;
            }}
            
            .container {{
                background-color: #1c1c1e;
            }}
            
            .section {{
                border-bottom-color: #2c2c2e;
            }}
            
            .section h2 {{
                color: #ffffff;
            }}
            
            .content {{
                color: #ebebf5;
            }}
            
            .content strong {{
                color: #ffffff;
            }}
            
            .metric {{
                background-color: #2c2c2e;
            }}
            
            .metric-value {{
                color: #ffffff;
            }}
            
            .footer {{
                background-color: #000000;
                color: #8e8e93;
            }}
        }}
        
        /* Mobile responsive */
        @media only screen and (max-width: 600px) {{
            .header {{
                padding: 20px 16px;
            }}
            
            .header h1 {{
                font-size: 20px;
            }}
            
            .section {{
                padding: 16px;
            }}
            
            .section h2 {{
                font-size: 17px;
            }}
            
            .content {{
                font-size: 15px;
            }}
            
            .metrics {{
                flex-direction: column;
            }}
            
            .metric {{
                min-width: 100%;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{title}</h1>
            <div class="subtitle">Macro Market Intelligence Brief</div>
        </div>
        
        {sections_html}
        
        {footer_html}
    </div>
</body>
</html>
"""
    
    return html


if __name__ == "__main__":
    # Test template
    sections = [
        {
            "heading": "Market Overview",
            "content": """
            <ul>
                <li><strong>SPY:</strong> $686.38 | RSI 42.4 | Neutral zone</li>
                <li><strong>QQQ:</strong> $608.09 | RSI 45.1 | Tech weakness</li>
                <li><strong>VIX:</strong> 16.2 | Low volatility environment</li>
            </ul>
            """
        },
        {
            "heading": "Defense Sector 🚀",
            "content": """
            <p>Defense contractors showing exceptional strength across the board:</p>
            <ul>
                <li><strong>LMT:</strong> $676.70 | RSI 66.2 | +5.8% vs MA20</li>
                <li><strong>RTX:</strong> $212.16 | RSI 71.5 | 🔥 overbought</li>
                <li><strong>MDA.TO:</strong> $42.05 | RSI 71.1 | +12.2% vs MA20 ⚡</li>
            </ul>
            <p><strong>Thematic Commentary:</strong> Geopolitical risk premium fully priced in. Watch for pullbacks.</p>
            """
        }
    ]
    
    footer = "Data powered by yfinance. Generated at 5:00 AM ET."
    
    html = generate_email_html("Daily Market Brief", sections, footer)
    
    # Save test output
    with open("/tmp/test_email.html", "w") as f:
        f.write(html)
    
    print("✓ Test email generated: /tmp/test_email.html")
