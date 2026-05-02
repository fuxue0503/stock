-- ============================================================
-- 美股商业分析系统 — 数据库 Schema
-- 严格按 PRD v2.0 §5.3 定义
-- 加载顺序: companies → financials/segments/kpis → filings/transcripts
--          → events → theses → macro → analyst
-- ============================================================

-- 公司基本信息
CREATE TABLE IF NOT EXISTS companies (
    ticker VARCHAR(10) PRIMARY KEY,
    cik VARCHAR(10) UNIQUE,
    name TEXT NOT NULL,
    sector_gics VARCHAR(50),
    sector_custom VARCHAR(50),
    coverage_tier INT,
    market_cap_usd NUMERIC,
    listed_date DATE,
    delisted_date DATE,
    primary_exchange VARCHAR(10),
    reporting_currency VARCHAR(3) DEFAULT 'USD',  -- TSM=TWD, ASML=EUR 等外国发行人
    fiscal_year_end_month INT,                     -- 1-12; NULL = calendar year (Dec)
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_companies_sector_custom ON companies(sector_custom);
CREATE INDEX IF NOT EXISTS idx_companies_tier ON companies(coverage_tier);

-- 季度财务
CREATE TABLE IF NOT EXISTS financials_quarterly (
    ticker VARCHAR(10) NOT NULL REFERENCES companies(ticker) ON DELETE CASCADE,
    fiscal_period VARCHAR(10) NOT NULL,
    period_end_date DATE,
    filing_date DATE,
    revenue NUMERIC,
    gross_profit NUMERIC,
    operating_income NUMERIC,
    net_income NUMERIC,
    free_cash_flow NUMERIC,
    capex NUMERIC,
    raw_json JSONB,
    source VARCHAR(20),
    inserted_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (ticker, fiscal_period)
);

CREATE INDEX IF NOT EXISTS idx_fin_period_end ON financials_quarterly(period_end_date);

-- 业务条线
CREATE TABLE IF NOT EXISTS segments (
    ticker VARCHAR(10) NOT NULL REFERENCES companies(ticker) ON DELETE CASCADE,
    fiscal_period VARCHAR(10) NOT NULL,
    segment_name TEXT NOT NULL,
    revenue NUMERIC,
    operating_income NUMERIC,
    notes TEXT,
    PRIMARY KEY (ticker, fiscal_period, segment_name)
);

-- 赛道特定 KPI
CREATE TABLE IF NOT EXISTS kpis (
    ticker VARCHAR(10) NOT NULL REFERENCES companies(ticker) ON DELETE CASCADE,
    fiscal_period VARCHAR(10) NOT NULL,
    kpi_name VARCHAR(50) NOT NULL,
    kpi_value NUMERIC,
    unit VARCHAR(20),
    source TEXT,
    PRIMARY KEY (ticker, fiscal_period, kpi_name)
);

-- Filings 元数据
CREATE TABLE IF NOT EXISTS filings (
    filing_id VARCHAR(64) PRIMARY KEY,
    ticker VARCHAR(10) REFERENCES companies(ticker) ON DELETE CASCADE,
    form_type VARCHAR(20),
    filing_date DATE,
    period_of_report DATE,
    url TEXT,
    parsed_at TIMESTAMPTZ,
    indexed_in_vector BOOLEAN DEFAULT FALSE
);

CREATE INDEX IF NOT EXISTS idx_filings_ticker_date ON filings(ticker, filing_date DESC);
CREATE INDEX IF NOT EXISTS idx_filings_form ON filings(form_type);

-- Earnings call transcripts
CREATE TABLE IF NOT EXISTS transcripts (
    transcript_id SERIAL PRIMARY KEY,
    ticker VARCHAR(10) NOT NULL REFERENCES companies(ticker) ON DELETE CASCADE,
    call_date DATE,
    fiscal_period VARCHAR(10),
    raw_text TEXT,
    sections JSONB,
    indexed_in_vector BOOLEAN DEFAULT FALSE,
    UNIQUE (ticker, fiscal_period)
);

CREATE INDEX IF NOT EXISTS idx_transcripts_ticker_date ON transcripts(ticker, call_date DESC);

-- 事件日历 (earnings, 8-K, macro_release, fomc, fda...)
CREATE TABLE IF NOT EXISTS events (
    event_id SERIAL PRIMARY KEY,
    event_type VARCHAR(30),
    event_date DATE,
    event_time TIME,
    ticker VARCHAR(10) REFERENCES companies(ticker) ON DELETE CASCADE,
    description TEXT,
    confirmed BOOLEAN DEFAULT FALSE,
    metadata JSONB
);

CREATE INDEX IF NOT EXISTS idx_events_date ON events(event_date);
CREATE INDEX IF NOT EXISTS idx_events_ticker ON events(ticker);

-- ============ 公司层 Thesis ============
CREATE TABLE IF NOT EXISTS theses (
    thesis_id SERIAL PRIMARY KEY,
    ticker VARCHAR(10) REFERENCES companies(ticker) ON DELETE CASCADE,
    thesis_text TEXT NOT NULL,
    thesis_type VARCHAR(20),
    written_date DATE,
    success_criteria TEXT,
    failure_criteria TEXT,
    current_status VARCHAR(20) DEFAULT 'active',
    last_review_date DATE
);

CREATE INDEX IF NOT EXISTS idx_theses_ticker_status ON theses(ticker, current_status);

CREATE TABLE IF NOT EXISTS thesis_reviews (
    review_id SERIAL PRIMARY KEY,
    thesis_id INT REFERENCES theses(thesis_id) ON DELETE CASCADE,
    review_date DATE,
    fiscal_period VARCHAR(10),
    verdict VARCHAR(20),
    evidence TEXT,
    note TEXT
);

CREATE INDEX IF NOT EXISTS idx_thesis_reviews_thesis ON thesis_reviews(thesis_id, review_date DESC);

-- ============ 宏观层 (M7) ============
CREATE TABLE IF NOT EXISTS macro_series (
    series_id VARCHAR(50) PRIMARY KEY,
    series_name TEXT,
    source VARCHAR(20),
    frequency VARCHAR(10),
    unit TEXT,
    description TEXT
);

CREATE TABLE IF NOT EXISTS macro_observations (
    series_id VARCHAR(50) NOT NULL REFERENCES macro_series(series_id) ON DELETE CASCADE,
    obs_date DATE NOT NULL,
    obs_value NUMERIC,
    revision_date DATE,
    PRIMARY KEY (series_id, obs_date)
);

CREATE INDEX IF NOT EXISTS idx_macro_obs_date ON macro_observations(obs_date DESC);

CREATE TABLE IF NOT EXISTS macro_theses (
    macro_thesis_id SERIAL PRIMARY KEY,
    title TEXT,
    thesis_text TEXT,
    related_series TEXT[],
    related_sectors TEXT[],
    written_date DATE,
    success_criteria TEXT,
    failure_criteria TEXT,
    current_status VARCHAR(20) DEFAULT 'active',
    last_review_date DATE
);

-- ============ 外部观点 (M8) ============
CREATE TABLE IF NOT EXISTS analyst_sources (
    source_id SERIAL PRIMARY KEY,
    source_name VARCHAR(100) UNIQUE,
    source_type VARCHAR(30),
    url TEXT,
    rss_url TEXT,
    language VARCHAR(10),
    quality_score INT,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS analyst_notes (
    note_id SERIAL PRIMARY KEY,
    source_id INT REFERENCES analyst_sources(source_id) ON DELETE SET NULL,
    title TEXT,
    author VARCHAR(100),
    publish_date DATE,
    url TEXT UNIQUE,
    raw_text TEXT,
    summary TEXT,
    tickers_mentioned TEXT[],
    sectors_mentioned TEXT[],
    sentiment VARCHAR(20),
    key_points JSONB,
    indexed_in_vector BOOLEAN DEFAULT FALSE,
    inserted_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_analyst_notes_pub ON analyst_notes(publish_date DESC);
CREATE INDEX IF NOT EXISTS idx_analyst_notes_tickers ON analyst_notes USING GIN (tickers_mentioned);

CREATE TABLE IF NOT EXISTS consensus_snapshots (
    snapshot_id SERIAL PRIMARY KEY,
    ticker VARCHAR(10) REFERENCES companies(ticker) ON DELETE CASCADE,
    snapshot_date DATE,
    bull_themes JSONB,
    bear_themes JSONB,
    bull_count INT,
    bear_count INT,
    neutral_count INT,
    sources_used INT[],
    summary TEXT
);

CREATE INDEX IF NOT EXISTS idx_consensus_ticker_date ON consensus_snapshots(ticker, snapshot_date DESC);

-- ============ 数据质量告警（PRD §5.2 双源校验）============
CREATE TABLE IF NOT EXISTS data_alerts (
    alert_id SERIAL PRIMARY KEY,
    ticker VARCHAR(10),
    fiscal_period VARCHAR(10),
    field_name VARCHAR(50),
    source_a VARCHAR(20),
    value_a NUMERIC,
    source_b VARCHAR(20),
    value_b NUMERIC,
    diff_pct NUMERIC,
    detected_at TIMESTAMPTZ DEFAULT NOW(),
    resolved BOOLEAN DEFAULT FALSE,
    resolution_note TEXT
);

CREATE INDEX IF NOT EXISTS idx_data_alerts_unresolved ON data_alerts(detected_at DESC) WHERE resolved = FALSE;

-- ============ News (yfinance + RSS) ============
CREATE TABLE IF NOT EXISTS news (
    news_id BIGSERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    publisher VARCHAR(100),
    publish_time TIMESTAMPTZ,
    url TEXT UNIQUE,
    related_tickers TEXT[],
    summary TEXT,
    source VARCHAR(50) DEFAULT 'yfinance',
    inserted_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_news_publish_time ON news(publish_time DESC);
CREATE INDEX IF NOT EXISTS idx_news_tickers ON news USING GIN (related_tickers);
