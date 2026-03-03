-- Macro Market Intel - Database Schema
-- SQLite database for tracking macro events and their market impact

-- Macro events (geopolitical, policy, supply-chain, etc.)
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    category TEXT NOT NULL,  -- geopolitical, policy, supply-chain, weather, earnings, etc.
    title TEXT NOT NULL,
    summary TEXT,
    source_url TEXT,
    severity INTEGER DEFAULT 5,  -- 1-10 scale
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Event tags for categorization
CREATE TABLE IF NOT EXISTS event_tags (
    event_id INTEGER NOT NULL,
    tag TEXT NOT NULL,
    PRIMARY KEY (event_id, tag),
    FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE
);

-- Assets to monitor (stocks, ETFs, commodities, FX)
CREATE TABLE IF NOT EXISTS assets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT UNIQUE NOT NULL,
    name TEXT,
    sector TEXT,
    asset_class TEXT,  -- equity, etf, commodity, fx, crypto
    exchange TEXT,
    watchlist TEXT,  -- defense, energy, commodities, fx, etc.
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Links between events and affected assets
CREATE TABLE IF NOT EXISTS event_asset_links (
    event_id INTEGER NOT NULL,
    asset_id INTEGER NOT NULL,
    relevance_score REAL DEFAULT 0.5,  -- 0.0-1.0
    notes TEXT,
    PRIMARY KEY (event_id, asset_id),
    FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE,
    FOREIGN KEY (asset_id) REFERENCES assets(id) ON DELETE CASCADE
);

-- Daily price snapshots
CREATE TABLE IF NOT EXISTS price_snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_id INTEGER NOT NULL,
    date TEXT NOT NULL,
    open REAL,
    high REAL,
    low REAL,
    close REAL,
    volume INTEGER,
    adj_close REAL,
    rsi_14 REAL,
    ma_20 REAL,
    ma_50 REAL,
    ma_200 REAL,
    UNIQUE(asset_id, date),
    FOREIGN KEY (asset_id) REFERENCES assets(id) ON DELETE CASCADE
);

-- Triggered alerts
CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    event_id INTEGER,
    asset_id INTEGER NOT NULL,
    alert_type TEXT NOT NULL,  -- breakout, volume-spike, event-catalyst, technical-setup
    triggered_price REAL,
    notes TEXT,
    acknowledged BOOLEAN DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE SET NULL,
    FOREIGN KEY (asset_id) REFERENCES assets(id) ON DELETE CASCADE
);

-- Report delivery log
CREATE TABLE IF NOT EXISTS report_deliveries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    report_type TEXT NOT NULL,  -- am, pm, weekly
    delivered_at TEXT DEFAULT CURRENT_TIMESTAMP,
    delivery_method TEXT,  -- email, obsidian, telegram
    status TEXT  -- success, failed
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_events_date ON events(date);
CREATE INDEX IF NOT EXISTS idx_events_category ON events(category);
CREATE INDEX IF NOT EXISTS idx_event_tags_tag ON event_tags(tag);
CREATE INDEX IF NOT EXISTS idx_assets_symbol ON assets(symbol);
CREATE INDEX IF NOT EXISTS idx_assets_watchlist ON assets(watchlist);
CREATE INDEX IF NOT EXISTS idx_price_snapshots_date ON price_snapshots(date);
CREATE INDEX IF NOT EXISTS idx_alerts_date ON alerts(date);
CREATE INDEX IF NOT EXISTS idx_alerts_acknowledged ON alerts(acknowledged);

-- Views for analytics

-- Recent events by category
CREATE VIEW IF NOT EXISTS v_recent_events AS
SELECT 
    e.id,
    e.date,
    e.category,
    e.title,
    e.severity,
    GROUP_CONCAT(et.tag, ', ') as tags
FROM events e
LEFT JOIN event_tags et ON e.id = et.event_id
WHERE e.date >= date('now', '-7 days')
GROUP BY e.id
ORDER BY e.date DESC, e.severity DESC;

-- Assets with recent alerts
CREATE VIEW IF NOT EXISTS v_active_alerts AS
SELECT 
    a.symbol,
    a.name,
    a.watchlist,
    al.alert_type,
    al.triggered_price,
    al.notes,
    al.date,
    e.title as event_title
FROM alerts al
JOIN assets a ON al.asset_id = a.id
LEFT JOIN events e ON al.event_id = e.id
WHERE al.acknowledged = 0
ORDER BY al.date DESC;

-- Latest price action by watchlist
CREATE VIEW IF NOT EXISTS v_watchlist_snapshot AS
SELECT 
    a.symbol,
    a.name,
    a.watchlist,
    ps.date,
    ps.close,
    ps.rsi_14,
    ps.ma_20,
    ps.ma_50,
    CASE 
        WHEN ps.close > ps.ma_50 THEN 'above-50d'
        WHEN ps.close > ps.ma_20 THEN 'above-20d'
        ELSE 'below-20d'
    END as ma_position
FROM assets a
JOIN price_snapshots ps ON a.id = ps.asset_id
WHERE ps.date = (SELECT MAX(date) FROM price_snapshots WHERE asset_id = a.id)
ORDER BY a.watchlist, a.symbol;
