-- Stock Investment Dashboard - PostgreSQL Schema
-- Database schema for AI-powered stock investment dashboard

-- Users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Stocks table (Nifty 50/100/500 stocks)
CREATE TABLE stocks (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    sector VARCHAR(100),
    industry VARCHAR(100),
    exchange VARCHAR(10) DEFAULT 'NSE',
    isin VARCHAR(20),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Price history table
CREATE TABLE prices_history (
    id SERIAL PRIMARY KEY,
    stock_id INTEGER REFERENCES stocks(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    open DECIMAL(12, 2),
    high DECIMAL(12, 2),
    low DECIMAL(12, 2),
    close DECIMAL(12, 2),
    volume BIGINT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(stock_id, date)
);

-- Fundamentals table
CREATE TABLE fundamentals (
    id SERIAL PRIMARY KEY,
    stock_id INTEGER REFERENCES stocks(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    pe_ratio DECIMAL(10, 2),
    pb_ratio DECIMAL(10, 2),
    roe DECIMAL(10, 2),
    debt_to_equity DECIMAL(10, 2),
    revenue_growth DECIMAL(10, 2),
    promoter_holding DECIMAL(10, 2),
    market_cap BIGINT,
    eps DECIMAL(10, 2),
    dividend_yield DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(stock_id, date)
);

-- Technical indicators table
CREATE TABLE technical_indicators (
    id SERIAL PRIMARY KEY,
    stock_id INTEGER REFERENCES stocks(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    rsi DECIMAL(10, 2),
    macd DECIMAL(10, 4),
    macd_signal DECIMAL(10, 4),
    macd_histogram DECIMAL(10, 4),
    sma_50 DECIMAL(12, 2),
    sma_200 DECIMAL(12, 2),
    support_level DECIMAL(12, 2),
    resistance_level DECIMAL(12, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(stock_id, date)
);

-- Recommendations table
CREATE TABLE recommendations (
    id SERIAL PRIMARY KEY,
    stock_id INTEGER REFERENCES stocks(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    recommendation_type VARCHAR(50) NOT NULL, -- 'LONG_TERM', 'SHORT_TERM', 'AVOID'
    score INTEGER NOT NULL CHECK (score >= 0 AND score <= 100),
    explanation TEXT NOT NULL,
    fundamental_score INTEGER,
    technical_score INTEGER,
    sentiment_score INTEGER,
    target_price DECIMAL(12, 2),
    stop_loss DECIMAL(12, 2),
    holding_duration VARCHAR(50), -- e.g., '3-5 years', '2-4 weeks'
    expected_cagr DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(stock_id, date, recommendation_type)
);

-- Portfolio table
CREATE TABLE portfolio (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    stock_id INTEGER REFERENCES stocks(id) ON DELETE CASCADE,
    quantity INTEGER NOT NULL,
    average_buy_price DECIMAL(12, 2) NOT NULL,
    total_invested DECIMAL(15, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, stock_id)
);

-- Transactions table
CREATE TABLE transactions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    stock_id INTEGER REFERENCES stocks(id) ON DELETE CASCADE,
    transaction_type VARCHAR(10) NOT NULL, -- 'BUY' or 'SELL'
    quantity INTEGER NOT NULL,
    price DECIMAL(12, 2) NOT NULL,
    total_amount DECIMAL(15, 2) NOT NULL,
    transaction_date DATE NOT NULL,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Watchlist table
CREATE TABLE watchlist (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    stock_id INTEGER REFERENCES stocks(id) ON DELETE CASCADE,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, stock_id)
);

-- News table
CREATE TABLE news (
    id SERIAL PRIMARY KEY,
    stock_id INTEGER REFERENCES stocks(id) ON DELETE CASCADE,
    headline TEXT NOT NULL,
    summary TEXT,
    source VARCHAR(100),
    url TEXT,
    sentiment VARCHAR(20), -- 'BULLISH', 'NEUTRAL', 'BEARISH'
    sentiment_score DECIMAL(5, 2),
    published_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Investment plans table
CREATE TABLE investment_plans (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    total_capital DECIMAL(15, 2) NOT NULL,
    monthly_sip DECIMAL(15, 2),
    risk_profile VARCHAR(20) NOT NULL, -- 'CONSERVATIVE', 'BALANCED', 'AGGRESSIVE'
    long_term_allocation_percent INTEGER,
    short_term_allocation_percent INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Investment plan recommendations table
CREATE TABLE investment_plan_recommendations (
    id SERIAL PRIMARY KEY,
    plan_id INTEGER REFERENCES investment_plans(id) ON DELETE CASCADE,
    stock_id INTEGER REFERENCES stocks(id) ON DELETE CASCADE,
    recommended_amount DECIMAL(15, 2) NOT NULL,
    allocation_percent DECIMAL(5, 2) NOT NULL,
    recommendation_type VARCHAR(50), -- 'LONG_TERM' or 'SHORT_TERM'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance optimization
CREATE INDEX idx_prices_history_stock_date ON prices_history(stock_id, date DESC);
CREATE INDEX idx_fundamentals_stock_date ON fundamentals(stock_id, date DESC);
CREATE INDEX idx_technical_indicators_stock_date ON technical_indicators(stock_id, date DESC);
CREATE INDEX idx_recommendations_date ON recommendations(date DESC);
CREATE INDEX idx_recommendations_type ON recommendations(recommendation_type);
CREATE INDEX idx_transactions_user_date ON transactions(user_id, transaction_date DESC);
CREATE INDEX idx_news_stock_published ON news(stock_id, published_at DESC);
CREATE INDEX idx_portfolio_user ON portfolio(user_id);
CREATE INDEX idx_watchlist_user ON watchlist(user_id);

-- Trigger to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_stocks_updated_at BEFORE UPDATE ON stocks
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_portfolio_updated_at BEFORE UPDATE ON portfolio
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();