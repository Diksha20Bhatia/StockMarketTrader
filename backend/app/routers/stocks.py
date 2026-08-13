from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta, date
from app.db.session import get_db
from app.db import models
from app.services.ai_analyzer import AIAnalyzer
from pydantic import BaseModel

router = APIRouter(prefix="/api/stocks", tags=["stocks"])

class StockDetailResponse(BaseModel):
    symbol: str
    name: str
    sector: str | None
    market_cap: float | None
    current_price: float
    day_change: float
    day_change_pct: float
    volume: int
    fundamentals: dict
    technicals: dict
    news: list
    price_history: list

class PriceHistoryResponse(BaseModel):
    date: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int

    class Config:
        from_attributes = True

@router.get("/{symbol}", response_model=StockDetailResponse)
async def get_stock_detail(
    symbol: str,
    db: Session = Depends(get_db)
):
    """
    Get comprehensive stock detail including price, fundamentals, technicals, and news.
    """
    # Get stock from database
    stock = db.query(models.Stock).filter(
        models.Stock.symbol == symbol
    ).first()
    
    if not stock:
        raise HTTPException(status_code=404, detail="Stock not found")
    
    # Get latest price data
    latest_price = db.query(models.PriceHistory).filter(
        models.PriceHistory.stock_symbol == symbol
    ).order_by(models.PriceHistory.date.desc()).first()
    
    if not latest_price:
        raise HTTPException(status_code=404, detail="Price data not available")
    
    # Get previous day's price for change calculation
    previous_price = db.query(models.PriceHistory).filter(
        models.PriceHistory.stock_symbol == symbol,
        models.PriceHistory.date < latest_price.date
    ).order_by(models.PriceHistory.date.desc()).first()
    
    day_change = latest_price.close - (previous_price.close if previous_price else latest_price.open)
    day_change_pct = (day_change / (previous_price.close if previous_price else latest_price.open)) * 100
    
    # Fetch real-time data from MCP servers
    analyzer = AIAnalyzer(db)
    detail_data = await analyzer.get_stock_detail(symbol)
    
    # Get price history for chart
    price_history = await get_price_history(symbol, "1M", db)
    
    return StockDetailResponse(
        symbol=stock.symbol,
        name=stock.name,
        sector=stock.sector,
        market_cap=stock.market_cap,
        current_price=latest_price.close,
        day_change=round(day_change, 2),
        day_change_pct=round(day_change_pct, 2),
        volume=latest_price.volume,
        fundamentals=detail_data.get("fundamentals", {}),
        technicals=detail_data.get("technicals", {}),
        news=detail_data.get("news", {}).get("articles", []),
        price_history=[{
            "date": p.date.isoformat(),
            "open": p.open,
            "high": p.high,
            "low": p.low,
            "close": p.close,
            "volume": p.volume
        } for p in price_history]
    )

@router.get("/{symbol}/history", response_model=List[PriceHistoryResponse])
async def get_stock_price_history(
    symbol: str,
    period: str = "1M",  # 1M, 6M, 1Y, 5Y
    db: Session = Depends(get_db)
):
    """
    Get historical price data for charting.
    """
    return await get_price_history(symbol, period, db)

async def get_price_history(
    symbol: str,
    period: str,
    db: Session
) -> List[models.PriceHistory]:
    """
    Helper function to fetch price history.
    """
    # Calculate date range
    period_map = {
        "1M": 30,
        "6M": 180,
        "1Y": 365,
        "5Y": 1825
    }
    
    days = period_map.get(period, 30)
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    prices = db.query(models.PriceHistory).filter(
        models.PriceHistory.stock_symbol == symbol,
        models.PriceHistory.date >= cutoff_date
    ).order_by(models.PriceHistory.date).all()
    
    return prices

@router.get("/search/{query}", response_model=List[dict])
async def search_stocks(
    query: str,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Search stocks by symbol or name.
    """
    stocks = db.query(models.Stock).filter(
        (models.Stock.symbol.ilike(f"%{query}%")) |
        (models.Stock.name.ilike(f"%{query}%"))
    ).limit(limit).all()
    
    return [{
        "symbol": stock.symbol,
        "name": stock.name,
        "sector": stock.sector
    } for stock in stocks]
