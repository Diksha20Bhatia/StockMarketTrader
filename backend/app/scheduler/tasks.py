from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import logging
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.db import models
from app.services.mcp_client import MCPClient
from app.services.ai_analyzer import AIAnalyzer

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()
mcp_client = MCPClient()
ai_analyzer = AIAnalyzer()

def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        return db
    finally:
        db.close()

def refresh_stock_data():
    """
    Daily task to refresh stock data from market sources.
    Runs every day at market close (3:30 PM IST).
    """
    logger.info(f"Starting daily stock data refresh at {datetime.now()}")
    
    try:
        db = SessionLocal()
        
        # Get all stocks from database
        stocks = db.query(models.Stock).all()
        
        for stock in stocks:
            try:
                # Fetch latest price data
                price_data = mcp_client.get_stock_price(stock.symbol)
                
                if "error" not in price_data:
                    # Update or create price history entry
                    today = datetime.now().date()
                    price_entry = db.query(models.PriceHistory).filter(
                        models.PriceHistory.stock_symbol == stock.symbol,
                        models.PriceHistory.date == today
                    ).first()
                    
                    if price_entry:
                        price_entry.close = price_data['current_price']
                        price_entry.volume = price_data['volume']
                    else:
                        price_entry = models.PriceHistory(
                            stock_symbol=stock.symbol,
                            date=today,
                            open=price_data['current_price'],
                            high=price_data['current_price'],
                            low=price_data['current_price'],
                            close=price_data['current_price'],
                            volume=price_data['volume']
                        )
                        db.add(price_entry)
                
                # Fetch and update fundamentals
                fundamentals = mcp_client.get_fundamentals(stock.symbol)
                
                if "error" not in fundamentals:
                    fund_entry = db.query(models.Fundamentals).filter(
                        models.Fundamentals.stock_symbol == stock.symbol
                    ).first()
                    
                    if fund_entry:
                        fund_entry.pe_ratio = fundamentals.get('pe_ratio')
                        fund_entry.pb_ratio = fundamentals.get('pb_ratio')
                        fund_entry.roe = fundamentals.get('roe')
                        fund_entry.debt_to_equity = fundamentals.get('debt_to_equity')
                        fund_entry.revenue_growth = fundamentals.get('revenue_growth')
                        fund_entry.promoter_holding = fundamentals.get('promoter_holding')
                        fund_entry.updated_at = datetime.utcnow()
                    else:
                        fund_entry = models.Fundamentals(
                            stock_symbol=stock.symbol,
                            pe_ratio=fundamentals.get('pe_ratio'),
                            pb_ratio=fundamentals.get('pb_ratio'),
                            roe=fundamentals.get('roe'),
                            debt_to_equity=fundamentals.get('debt_to_equity'),
                            revenue_growth=fundamentals.get('revenue_growth'),
                            promoter_holding=fundamentals.get('promoter_holding')
                        )
                        db.add(fund_entry)
                
                # Fetch and update technical indicators
                technicals = mcp_client.get_technical_indicators(stock.symbol)
                
                if "error" not in technicals:
                    tech_entry = db.query(models.TechnicalIndicators).filter(
                        models.TechnicalIndicators.stock_symbol == stock.symbol
                    ).first()
                    
                    if tech_entry:
                        tech_entry.rsi = technicals.get('rsi')
                        tech_entry.macd = technicals.get('macd')
                        tech_entry.macd_signal = technicals.get('macd_signal')
                        tech_entry.sma_50 = technicals.get('sma_50')
                        tech_entry.sma_200 = technicals.get('sma_200')
                        tech_entry.support_level = technicals.get('support_level')
                        tech_entry.resistance_level = technicals.get('resistance_level')
                        tech_entry.updated_at = datetime.utcnow()
                    else:
                        tech_entry = models.TechnicalIndicators(
                            stock_symbol=stock.symbol,
                            rsi=technicals.get('rsi'),
                            macd=technicals.get('macd'),
                            macd_signal=technicals.get('macd_signal'),
                            sma_50=technicals.get('sma_50'),
                            sma_200=technicals.get('sma_200'),
                            support_level=technicals.get('support_level'),
                            resistance_level=technicals.get('resistance_level')
                        )
                        db.add(tech_entry)
                
                db.commit()
                logger.info(f"Updated data for {stock.symbol}")
                
            except Exception as e:
                logger.error(f"Error updating {stock.symbol}: {e}")
                db.rollback()
                continue
        
        db.close()
        logger.info("Stock data refresh completed successfully")
        
    except Exception as e:
        logger.error(f"Error during stock data refresh: {e}")

def generate_daily_recommendations():
    """
    Daily task to generate AI-powered stock recommendations.
    Runs every day at 6:00 AM IST (before market opens).
    """
    logger.info(f"Starting daily recommendations generation at {datetime.now()}")
    
    try:
        db = SessionLocal()
        
        # Get all stocks
        stocks = db.query(models.Stock).all()
        
        long_term_picks = []
        short_term_picks = []
        avoid_stocks = []
        
        for stock in stocks:
            try:
                # Analyze stock using AI
                analysis = ai_analyzer.analyze_stock(
                    stock.symbol,
                    stock.name,
                    db
                )
                
                if "error" in analysis:
                    continue
                
                score = analysis.get('score', 0)
                recommendation_type = analysis.get('recommendation_type')
                
                # Create recommendation entry
                recommendation = models.Recommendation(
                    stock_symbol=stock.symbol,
                    recommendation_type=recommendation_type,
                    score=score,
                    reasoning=analysis.get('reasoning', ''),
                    target_price=analysis.get('target_price'),
                    stop_loss=analysis.get('stop_loss'),
                    holding_period=analysis.get('holding_period'),
                    date=datetime.now().date()
                )
                
                db.add(recommendation)
                
                # Categorize
                if recommendation_type == 'long_term':
                    long_term_picks.append(stock.symbol)
                elif recommendation_type == 'short_term':
                    short_term_picks.append(stock.symbol)
                elif recommendation_type == 'avoid':
                    avoid_stocks.append(stock.symbol)
                
            except Exception as e:
                logger.error(f"Error analyzing {stock.symbol}: {e}")
                continue
        
        db.commit()
        db.close()
        
        logger.info(f"Recommendations generated: {len(long_term_picks)} long-term, {len(short_term_picks)} short-term, {len(avoid_stocks)} avoid")
        logger.info("Daily recommendations generated successfully")
        
    except Exception as e:
        logger.error(f"Error during recommendations generation: {e}")

def update_portfolio_values():
    """
    Update current values for all portfolio holdings.
    Runs every hour during market hours (9:15 AM - 3:30 PM IST).
    """
    logger.info(f"Updating portfolio values at {datetime.now()}")
    
    try:
        db = SessionLocal()
        
        # Get all active holdings (not sold)
        holdings = db.query(models.Portfolio).filter(
            models.Portfolio.exit_date == None
        ).all()
        
        for holding in holdings:
            try:
                # Get current price
                price_data = mcp_client.get_stock_price(holding.stock_symbol)
                
                if "error" not in price_data:
                    # Update latest price in price_history
                    today = datetime.now().date()
                    price_entry = db.query(models.PriceHistory).filter(
                        models.PriceHistory.stock_symbol == holding.stock_symbol,
                        models.PriceHistory.date == today
                    ).first()
                    
                    if price_entry:
                        price_entry.close = price_data['current_price']
                    
            except Exception as e:
                logger.error(f"Error updating portfolio value for {holding.stock_symbol}: {e}")
                continue
        
        db.commit()
        db.close()
        logger.info("Portfolio values updated successfully")
        
    except Exception as e:
        logger.error(f"Error during portfolio value update: {e}")

def start_scheduler():
    """
    Start the background scheduler with all scheduled tasks.
    """
    # Schedule stock data refresh at 3:30 PM IST daily
    scheduler.add_job(
        refresh_stock_data,
        trigger=CronTrigger(hour=15, minute=30, timezone="Asia/Kolkata"),
        id="refresh_stock_data",
        name="Refresh stock data from market sources",
        replace_existing=True
    )
    
    # Schedule recommendations generation at 6:00 AM IST daily
    scheduler.add_job(
        generate_daily_recommendations,
        trigger=CronTrigger(hour=6, minute=0, timezone="Asia/Kolkata"),
        id="generate_recommendations",
        name="Generate daily AI recommendations",
        replace_existing=True
    )
    
    # Schedule portfolio value updates every hour during market hours
    # Runs at 9:15 AM, 10:15 AM, 11:15 AM, 12:15 PM, 1:15 PM, 2:15 PM, 3:15 PM IST
    scheduler.add_job(
        update_portfolio_values,
        trigger=CronTrigger(
            hour="9-15",
            minute=15,
            day_of_week="mon-fri",
            timezone="Asia/Kolkata"
        ),
        id="update_portfolio_values",
        name="Update portfolio values during market hours",
        replace_existing=True
    )
    
    scheduler.start()
    logger.info("Scheduler started successfully")

def stop_scheduler():
    """
    Stop the background scheduler.
    """
    scheduler.shutdown()
    logger.info("Scheduler stopped")
