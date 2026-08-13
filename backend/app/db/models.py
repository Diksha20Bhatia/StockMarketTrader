from sqlalchemy import Column, Integer, String, Boolean, DateTime, Date, Numeric, Text, BigInteger, ForeignKey, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    portfolio = relationship("Portfolio", back_populates="user", cascade="all, delete-orphan")
    transactions = relationship("Transaction", back_populates="user", cascade="all, delete-orphan")
    watchlist = relationship("Watchlist", back_populates="user", cascade="all, delete-orphan")
    investment_plans = relationship("InvestmentPlan", back_populates="user", cascade="all, delete-orphan")


class Stock(Base):
    __tablename__ = "stocks"
    
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    sector = Column(String(100))
    industry = Column(String(100))
    exchange = Column(String(10), default="NSE")
    isin = Column(String(20))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    prices = relationship("PriceHistory", back_populates="stock", cascade="all, delete-orphan")
    fundamentals = relationship("Fundamental", back_populates="stock", cascade="all, delete-orphan")
    technical_indicators = relationship("TechnicalIndicator", back_populates="stock", cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="stock", cascade="all, delete-orphan")
    news = relationship("News", back_populates="stock", cascade="all, delete-orphan")


class PriceHistory(Base):
    __tablename__ = "prices_history"
    
    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False)
    date = Column(Date, nullable=False)
    open = Column(Numeric(12, 2))
    high = Column(Numeric(12, 2))
    low = Column(Numeric(12, 2))
    close = Column(Numeric(12, 2))
    volume = Column(BigInteger)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    stock = relationship("Stock", back_populates="prices")
    
    __table_args__ = (
        UniqueConstraint('stock_id', 'date', name='uq_stock_date'),
    )


class Fundamental(Base):
    __tablename__ = "fundamentals"
    
    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False)
    date = Column(Date, nullable=False)
    pe_ratio = Column(Numeric(10, 2))
    pb_ratio = Column(Numeric(10, 2))
    roe = Column(Numeric(10, 2))
    debt_to_equity = Column(Numeric(10, 2))
    revenue_growth = Column(Numeric(10, 2))
    promoter_holding = Column(Numeric(10, 2))
    market_cap = Column(BigInteger)
    eps = Column(Numeric(10, 2))
    dividend_yield = Column(Numeric(10, 2))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    stock = relationship("Stock", back_populates="fundamentals")
    
    __table_args__ = (
        UniqueConstraint('stock_id', 'date', name='uq_fundamental_stock_date'),
    )


class TechnicalIndicator(Base):
    __tablename__ = "technical_indicators"
    
    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False)
    date = Column(Date, nullable=False)
    rsi = Column(Numeric(10, 2))
    macd = Column(Numeric(10, 4))
    macd_signal = Column(Numeric(10, 4))
    macd_histogram = Column(Numeric(10, 4))
    sma_50 = Column(Numeric(12, 2))
    sma_200 = Column(Numeric(12, 2))
    support_level = Column(Numeric(12, 2))
    resistance_level = Column(Numeric(12, 2))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    stock = relationship("Stock", back_populates="technical_indicators")
    
    __table_args__ = (
        UniqueConstraint('stock_id', 'date', name='uq_technical_stock_date'),
    )


class Recommendation(Base):
    __tablename__ = "recommendations"
    
    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False)
    date = Column(Date, nullable=False, index=True)
    recommendation_type = Column(String(50), nullable=False, index=True)  # LONG_TERM, SHORT_TERM, AVOID
    score = Column(Integer, nullable=False)
    explanation = Column(Text, nullable=False)
    fundamental_score = Column(Integer)
    technical_score = Column(Integer)
    sentiment_score = Column(Integer)
    target_price = Column(Numeric(12, 2))
    stop_loss = Column(Numeric(12, 2))
    holding_duration = Column(String(50))
    expected_cagr = Column(Numeric(10, 2))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    stock = relationship("Stock", back_populates="recommendations")
    
    __table_args__ = (
        CheckConstraint('score >= 0 AND score <= 100', name='check_score_range'),
        UniqueConstraint('stock_id', 'date', 'recommendation_type', name='uq_recommendation'),
    )


class Portfolio(Base):
    __tablename__ = "portfolio"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False)
    quantity = Column(Integer, nullable=False)
    average_buy_price = Column(Numeric(12, 2), nullable=False)
    total_invested = Column(Numeric(15, 2), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="portfolio")
    stock = relationship("Stock")
    
    __table_args__ = (
        UniqueConstraint('user_id', 'stock_id', name='uq_user_stock'),
    )


class Transaction(Base):
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False)
    transaction_type = Column(String(10), nullable=False)  # BUY or SELL
    quantity = Column(Integer, nullable=False)
    price = Column(Numeric(12, 2), nullable=False)
    total_amount = Column(Numeric(15, 2), nullable=False)
    transaction_date = Column(Date, nullable=False)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="transactions")
    stock = relationship("Stock")


class Watchlist(Base):
    __tablename__ = "watchlist"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False)
    added_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="watchlist")
    stock = relationship("Stock")
    
    __table_args__ = (
        UniqueConstraint('user_id', 'stock_id', name='uq_watchlist_user_stock'),
    )


class News(Base):
    __tablename__ = "news"
    
    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False)
    headline = Column(Text, nullable=False)
    summary = Column(Text)
    source = Column(String(100))
    url = Column(Text)
    sentiment = Column(String(20))  # BULLISH, NEUTRAL, BEARISH
    sentiment_score = Column(Numeric(5, 2))
    published_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    stock = relationship("Stock", back_populates="news")


class InvestmentPlan(Base):
    __tablename__ = "investment_plans"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    total_capital = Column(Numeric(15, 2), nullable=False)
    monthly_sip = Column(Numeric(15, 2))
    risk_profile = Column(String(20), nullable=False)  # CONSERVATIVE, BALANCED, AGGRESSIVE
    long_term_allocation_percent = Column(Integer)
    short_term_allocation_percent = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="investment_plans")
    recommendations = relationship("InvestmentPlanRecommendation", back_populates="plan", cascade="all, delete-orphan")


class InvestmentPlanRecommendation(Base):
    __tablename__ = "investment_plan_recommendations"
    
    id = Column(Integer, primary_key=True, index=True)
    plan_id = Column(Integer, ForeignKey("investment_plans.id", ondelete="CASCADE"), nullable=False)
    stock_id = Column(Integer, ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False)
    recommended_amount = Column(Numeric(15, 2), nullable=False)
    allocation_percent = Column(Numeric(5, 2), nullable=False)
    recommendation_type = Column(String(50))  # LONG_TERM or SHORT_TERM
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    plan = relationship("InvestmentPlan", back_populates="recommendations")
    stock = relationship("Stock")