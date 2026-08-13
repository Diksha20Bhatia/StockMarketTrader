from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, date
from app.db.session import get_db
from app.db import models
from pydantic import BaseModel

router = APIRouter(prefix="/api/watchlist", tags=["watchlist"])

class WatchlistResponse(BaseModel):
    id: int
    name: str
    description: str | None
    stocks: List[dict]
    created_at: datetime

    class Config:
        from_attributes = True

class CreateWatchlistRequest(BaseModel):
    name: str
    description: str | None = None

class AddStockToWatchlistRequest(BaseModel):
    stock_symbol: str

@router.get("/", response_model=List[WatchlistResponse])
async def get_watchlists(
    user_id: int = 1,  # TODO: Get from auth
    db: Session = Depends(get_db)
):
    """
    Get all watchlists for the user.
    """
    watchlists = db.query(models.Watchlist).filter(
        models.Watchlist.user_id == user_id
    ).all()
    
    result = []
    for watchlist in watchlists:
        # Get stocks in this watchlist
        stocks = db.query(models.Stock).join(
            models.WatchlistStock,
            models.Stock.symbol == models.WatchlistStock.stock_symbol
        ).filter(
            models.WatchlistStock.watchlist_id == watchlist.id
        ).all()
        
        # Get latest prices
        stock_data = []
        for stock in stocks:
            latest_price = db.query(models.PriceHistory).filter(
                models.PriceHistory.stock_symbol == stock.symbol
            ).order_by(models.PriceHistory.date.desc()).first()
            
            stock_data.append({
                "symbol": stock.symbol,
                "name": stock.name,
                "sector": stock.sector,
                "current_price": latest_price.close if latest_price else None,
                "day_change_pct": 0  # TODO: Calculate from price history
            })
        
        result.append(WatchlistResponse(
            id=watchlist.id,
            name=watchlist.name,
            description=watchlist.description,
            stocks=stock_data,
            created_at=watchlist.created_at
        ))
    
    return result

@router.post("/", response_model=WatchlistResponse)
async def create_watchlist(
    request: CreateWatchlistRequest,
    user_id: int = 1,  # TODO: Get from auth
    db: Session = Depends(get_db)
):
    """
    Create a new watchlist.
    """
    watchlist = models.Watchlist(
        user_id=user_id,
        name=request.name,
        description=request.description,
        created_at=datetime.utcnow()
    )
    
    db.add(watchlist)
    db.commit()
    db.refresh(watchlist)
    
    return WatchlistResponse(
        id=watchlist.id,
        name=watchlist.name,
        description=watchlist.description,
        stocks=[],
        created_at=watchlist.created_at
    )

@router.post("/{watchlist_id}/stocks", response_model=dict)
async def add_stock_to_watchlist(
    watchlist_id: int,
    request: AddStockToWatchlistRequest,
    user_id: int = 1,  # TODO: Get from auth
    db: Session = Depends(get_db)
):
    """
    Add a stock to a watchlist.
    """
    # Verify watchlist exists and belongs to user
    watchlist = db.query(models.Watchlist).filter(
        models.Watchlist.id == watchlist_id,
        models.Watchlist.user_id == user_id
    ).first()
    
    if not watchlist:
        raise HTTPException(status_code=404, detail="Watchlist not found")
    
    # Verify stock exists
    stock = db.query(models.Stock).filter(
        models.Stock.symbol == request.stock_symbol
    ).first()
    
    if not stock:
        raise HTTPException(status_code=404, detail="Stock not found")
    
    # Check if already in watchlist
    existing = db.query(models.WatchlistStock).filter(
        models.WatchlistStock.watchlist_id == watchlist_id,
        models.WatchlistStock.stock_symbol == request.stock_symbol
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Stock already in watchlist")
    
    # Add to watchlist
    watchlist_stock = models.WatchlistStock(
        watchlist_id=watchlist_id,
        stock_symbol=request.stock_symbol,
        added_at=datetime.utcnow()
    )
    
    db.add(watchlist_stock)
    db.commit()
    
    return {"message": "Stock added to watchlist", "stock_symbol": request.stock_symbol}

@router.delete("/{watchlist_id}/stocks/{stock_symbol}", response_model=dict)
async def remove_stock_from_watchlist(
    watchlist_id: int,
    stock_symbol: str,
    user_id: int = 1,  # TODO: Get from auth
    db: Session = Depends(get_db)
):
    """
    Remove a stock from a watchlist.
    """
    # Verify watchlist exists and belongs to user
    watchlist = db.query(models.Watchlist).filter(
        models.Watchlist.id == watchlist_id,
        models.Watchlist.user_id == user_id
    ).first()
    
    if not watchlist:
        raise HTTPException(status_code=404, detail="Watchlist not found")
    
    # Remove stock
    watchlist_stock = db.query(models.WatchlistStock).filter(
        models.WatchlistStock.watchlist_id == watchlist_id,
        models.WatchlistStock.stock_symbol == stock_symbol
    ).first()
    
    if not watchlist_stock:
        raise HTTPException(status_code=404, detail="Stock not in watchlist")
    
    db.delete(watchlist_stock)
    db.commit()
    
    return {"message": "Stock removed from watchlist", "stock_symbol": stock_symbol}

@router.delete("/{watchlist_id}", response_model=dict)
async def delete_watchlist(
    watchlist_id: int,
    user_id: int = 1,  # TODO: Get from auth
    db: Session = Depends(get_db)
):
    """
    Delete a watchlist.
    """
    watchlist = db.query(models.Watchlist).filter(
        models.Watchlist.id == watchlist_id,
        models.Watchlist.user_id == user_id
    ).first()
    
    if not watchlist:
        raise HTTPException(status_code=404, detail="Watchlist not found")
    
    # Delete all stocks in watchlist first
    db.query(models.WatchlistStock).filter(
        models.WatchlistStock.watchlist_id == watchlist_id
    ).delete()
    
    # Delete watchlist
    db.delete(watchlist)
    db.commit()
    
    return {"message": "Watchlist deleted", "watchlist_id": watchlist_id}
