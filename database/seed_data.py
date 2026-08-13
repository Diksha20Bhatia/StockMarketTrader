#!/usr/bin/env python3
"""
Database Seed Data Script
Populates the database with initial data for testing and development.
"""

import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.db.session import SessionLocal
from app.db import models
from app.core.security import get_password_hash
from datetime import datetime, timedelta
import random

def seed_users():
    """Create sample users."""
    db = SessionLocal()
    
    users = [
        {
            "email": "demo@example.com",
            "hashed_password": get_password_hash("demo123"),
            "full_name": "Demo User"
        },
        {
            "email": "investor@example.com",
            "hashed_password": get_password_hash("investor123"),
            "full_name": "Smart Investor"
        }
    ]
    
    for user_data in users:
        existing = db.query(models.User).filter(
            models.User.email == user_data["email"]
        ).first()
        
        if not existing:
            user = models.User(**user_data)
            db.add(user)
    
    db.commit()
    db.close()
    print("✓ Users seeded")

def seed_stocks():
    """Create Nifty 50 stocks."""
    db = SessionLocal()
    
    # Nifty 50 stocks (sample)
    stocks = [
        {"symbol": "RELIANCE.NS", "name": "Reliance Industries", "exchange": "NSE", "sector": "Energy"},
        {"symbol": "TCS.NS", "name": "Tata Consultancy Services", "exchange": "NSE", "sector": "IT"},
        {"symbol": "HDFCBANK.NS", "name": "HDFC Bank", "exchange": "NSE", "sector": "Banking"},
        {"symbol": "INFY.NS", "name": "Infosys", "exchange": "NSE", "sector": "IT"},
        {"symbol": "ICICIBANK.NS", "name": "ICICI Bank", "exchange": "NSE", "sector": "Banking"},
        {"symbol": "HINDUNILVR.NS", "name": "Hindustan Unilever", "exchange": "NSE", "sector": "FMCG"},
        {"symbol": "ITC.NS", "name": "ITC Limited", "exchange": "NSE", "sector": "FMCG"},
        {"symbol": "SBIN.NS", "name": "State Bank of India", "exchange": "NSE", "sector": "Banking"},
        {"symbol": "BHARTIARTL.NS", "name": "Bharti Airtel", "exchange": "NSE", "sector": "Telecom"},
        {"symbol": "KOTAKBANK.NS", "name": "Kotak Mahindra Bank", "exchange": "NSE", "sector": "Banking"},
        {"symbol": "LT.NS", "name": "Larsen & Toubro", "exchange": "NSE", "sector": "Infrastructure"},
        {"symbol": "AXISBANK.NS", "name": "Axis Bank", "exchange": "NSE", "sector": "Banking"},
        {"symbol": "ASIANPAINT.NS", "name": "Asian Paints", "exchange": "NSE", "sector": "Consumer Goods"},
        {"symbol": "MARUTI.NS", "name": "Maruti Suzuki", "exchange": "NSE", "sector": "Automobile"},
        {"symbol": "SUNPHARMA.NS", "name": "Sun Pharmaceutical", "exchange": "NSE", "sector": "Pharma"},
        {"symbol": "TITAN.NS", "name": "Titan Company", "exchange": "NSE", "sector": "Consumer Goods"},
        {"symbol": "NESTLEIND.NS", "name": "Nestle India", "exchange": "NSE", "sector": "FMCG"},
        {"symbol": "WIPRO.NS", "name": "Wipro", "exchange": "NSE", "sector": "IT"},
        {"symbol": "ULTRACEMCO.NS", "name": "UltraTech Cement", "exchange": "NSE", "sector": "Cement"},
        {"symbol": "POWERGRID.NS", "name": "Power Grid Corporation", "exchange": "NSE", "sector": "Power"},
    ]
    
    for stock_data in stocks:
        existing = db.query(models.Stock).filter(
            models.Stock.symbol == stock_data["symbol"]
        ).first()
        
        if not existing:
            stock = models.Stock(**stock_data)
            db.add(stock)
    
    db.commit()
    db.close()
    print("✓ Stocks seeded")

def seed_price_history():
    """Create sample price history data."""
    db = SessionLocal()
    
    stocks = db.query(models.Stock).all()
    
    # Generate 30 days of price data
    for stock in stocks:
        base_price = random.uniform(100, 3000)
        
        for days_ago in range(30, 0, -1):
            date = (datetime.now() - timedelta(days=days_ago)).date()
            
            # Random price movement
            daily_change = random.uniform(-0.05, 0.05)
            price = base_price * (1 + daily_change)
            
            existing = db.query(models.PriceHistory).filter(
                models.PriceHistory.stock_symbol == stock.symbol,
                models.PriceHistory.date == date
            ).first()
            
            if not existing:
                price_entry = models.PriceHistory(
                    stock_symbol=stock.symbol,
                    date=date,
                    open=round(price * 0.99, 2),
                    high=round(price * 1.02, 2),
                    low=round(price * 0.98, 2),
                    close=round(price, 2),
                    volume=random.randint(100000, 10000000)
                )
                db.add(price_entry)
            
            base_price = price
    
    db.commit()
    db.close()
    print("✓ Price history seeded")

def seed_fundamentals():
    """Create sample fundamental data."""
    db = SessionLocal()
    
    stocks = db.query(models.Stock).all()
    
    for stock in stocks:
        existing = db.query(models.Fundamentals).filter(
            models.Fundamentals.stock_symbol == stock.symbol
        ).first()
        
        if not existing:
            fundamentals = models.Fundamentals(
                stock_symbol=stock.symbol,
                pe_ratio=round(random.uniform(10, 50), 2),
                pb_ratio=round(random.uniform(1, 10), 2),
                roe=round(random.uniform(5, 25), 2),
                debt_to_equity=round(random.uniform(0.1, 2.0), 2),
                revenue_growth=round(random.uniform(-10, 30), 2),
                promoter_holding=round(random.uniform(40, 75), 2)
            )
            db.add(fundamentals)
    
    db.commit()
    db.close()
    print("✓ Fundamentals seeded")

def seed_technical_indicators():
    """Create sample technical indicator data."""
    db = SessionLocal()
    
    stocks = db.query(models.Stock).all()
    
    for stock in stocks:
        existing = db.query(models.TechnicalIndicators).filter(
            models.TechnicalIndicators.stock_symbol == stock.symbol
        ).first()
        
        if not existing:
            # Get latest price
            latest_price = db.query(models.PriceHistory).filter(
                models.PriceHistory.stock_symbol == stock.symbol
            ).order_by(models.PriceHistory.date.desc()).first()
            
            if latest_price:
                price = latest_price.close
                
                technicals = models.TechnicalIndicators(
                    stock_symbol=stock.symbol,
                    rsi=round(random.uniform(30, 70), 2),
                    macd=round(random.uniform(-5, 5), 4),
                    macd_signal=round(random.uniform(-5, 5), 4),
                    sma_50=round(price * random.uniform(0.95, 1.05), 2),
                    sma_200=round(price * random.uniform(0.90, 1.10), 2),
                    support_level=round(price * 0.95, 2),
                    resistance_level=round(price * 1.05, 2)
                )
                db.add(technicals)
    
    db.commit()
    db.close()
    print("✓ Technical indicators seeded")

def seed_portfolio():
    """Create sample portfolio holdings."""
    db = SessionLocal()
    
    # Get demo user
    user = db.query(models.User).filter(
        models.User.email == "demo@example.com"
    ).first()
    
    if not user:
        print("✗ Demo user not found, skipping portfolio seed")
        db.close()
        return
    
    # Sample holdings
    holdings_data = [
        {"stock_symbol": "RELIANCE.NS", "quantity": 10, "entry_price": 2400.00, "days_ago": 60},
        {"stock_symbol": "TCS.NS", "quantity": 5, "entry_price": 3500.00, "days_ago": 45},
        {"stock_symbol": "INFY.NS", "quantity": 15, "entry_price": 1450.00, "days_ago": 30},
        {"stock_symbol": "HDFCBANK.NS", "quantity": 8, "entry_price": 1600.00, "days_ago": 20},
    ]
    
    for holding_data in holdings_data:
        existing = db.query(models.Portfolio).filter(
            models.Portfolio.user_id == user.id,
            models.Portfolio.stock_symbol == holding_data["stock_symbol"]
        ).first()
        
        if not existing:
            entry_date = datetime.now() - timedelta(days=holding_data["days_ago"])
            
            holding = models.Portfolio(
                user_id=user.id,
                stock_symbol=holding_data["stock_symbol"],
                quantity=holding_data["quantity"],
                entry_price=holding_data["entry_price"],
                entry_date=entry_date
            )
            db.add(holding)
            
            # Add buy transaction
            transaction = models.Transaction(
                user_id=user.id,
                stock_symbol=holding_data["stock_symbol"],
                transaction_type="buy",
                quantity=holding_data["quantity"],
                price=holding_data["entry_price"],
                transaction_date=entry_date
            )
            db.add(transaction)
    
    db.commit()
    db.close()
    print("✓ Portfolio seeded")

def seed_watchlist():
    """Create sample watchlist."""
    db = SessionLocal()
    
    user = db.query(models.User).filter(
        models.User.email == "demo@example.com"
    ).first()
    
    if not user:
        print("✗ Demo user not found, skipping watchlist seed")
        db.close()
        return
    
    watchlist_stocks = ["MARUTI.NS", "TITAN.NS", "ASIANPAINT.NS", "WIPRO.NS"]
    
    for stock_symbol in watchlist_stocks:
        existing = db.query(models.Watchlist).filter(
            models.Watchlist.user_id == user.id,
            models.Watchlist.stock_symbol == stock_symbol
        ).first()
        
        if not existing:
            watchlist_item = models.Watchlist(
                user_id=user.id,
                stock_symbol=stock_symbol
            )
            db.add(watchlist_item)
    
    db.commit()
    db.close()
    print("✓ Watchlist seeded")

def main():
    """Run all seed functions."""
    print("\n🌱 Starting database seeding...\n")
    
    seed_users()
    seed_stocks()
    seed_price_history()
    seed_fundamentals()
    seed_technical_indicators()
    seed_portfolio()
    seed_watchlist()
    
    print("\n✅ Database seeding completed!\n")
    print("Demo credentials:")
    print("  Email: demo@example.com")
    print("  Password: demo123\n")

if __name__ == "__main__":
    main()
