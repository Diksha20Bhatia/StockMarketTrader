from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, date
from app.db.session import get_db
from app.db import models
from pydantic import BaseModel

router = APIRouter(prefix="/api/portfolio", tags=["portfolio"])

class PortfolioHoldingResponse(BaseModel):
    id: int
    stock_symbol: str
    stock_name: str
    quantity: float
    entry_price: float
    entry_date: datetime
    current_price: float | None
    unrealized_gain_loss: float | None
    unrealized_gain_loss_pct: float | None
    exit_price: float | None
    exit_date: datetime | None
    realized_gain_loss: float | None
    realized_gain_loss_pct: float | None

    class Config:
        from_attributes = True

class AddHoldingRequest(BaseModel):
    stock_symbol: str
    quantity: float
    entry_price: float
    entry_date: datetime | None = None

class SellHoldingRequest(BaseModel):
    holding_id: int
    quantity: float
    exit_price: float
    exit_date: datetime | None = None

@router.get("/holdings", response_model=List[PortfolioHoldingResponse])
async def get_portfolio_holdings(
    user_id: int = 1,  # TODO: Get from auth
    db: Session = Depends(get_db)
):
    """
    Get all current portfolio holdings with live gain/loss calculations.
    """
    holdings = db.query(models.Portfolio).filter(
        models.Portfolio.user_id == user_id
    ).all()
    
    result = []
    for holding in holdings:
        # Get current price
        latest_price = db.query(models.PriceHistory).filter(
            models.PriceHistory.stock_symbol == holding.stock_symbol
        ).order_by(models.PriceHistory.date.desc()).first()
        
        holding_data = {
            "id": holding.id,
            "stock_symbol": holding.stock_symbol,
            "stock_name": holding.stock.name if holding.stock else holding.stock_symbol,
            "quantity": holding.quantity,
            "entry_price": holding.entry_price,
            "entry_date": holding.entry_date,
            "current_price": latest_price.close if latest_price else None,
            "exit_price": holding.exit_price,
            "exit_date": holding.exit_date,
            "unrealized_gain_loss": None,
            "unrealized_gain_loss_pct": None,
            "realized_gain_loss": None,
            "realized_gain_loss_pct": None
        }
        
        if holding.exit_price and holding.exit_date:
            # Realized gain/loss
            realized_gl = (holding.exit_price - holding.entry_price) * holding.quantity
            realized_gl_pct = ((holding.exit_price - holding.entry_price) / holding.entry_price) * 100
            holding_data["realized_gain_loss"] = round(realized_gl, 2)
            holding_data["realized_gain_loss_pct"] = round(realized_gl_pct, 2)
        elif latest_price:
            # Unrealized gain/loss
            unrealized_gl = (latest_price.close - holding.entry_price) * holding.quantity
            unrealized_gl_pct = ((latest_price.close - holding.entry_price) / holding.entry_price) * 100
            holding_data["unrealized_gain_loss"] = round(unrealized_gl, 2)
            holding_data["unrealized_gain_loss_pct"] = round(unrealized_gl_pct, 2)
        
        result.append(PortfolioHoldingResponse(**holding_data))
    
    return result

@router.post("/holdings", response_model=PortfolioHoldingResponse)
async def add_holding(
    request: AddHoldingRequest,
    user_id: int = 1,  # TODO: Get from auth
    db: Session = Depends(get_db)
):
    """
    Add a new stock holding to the portfolio.
    """
    # Verify stock exists
    stock = db.query(models.Stock).filter(
        models.Stock.symbol == request.stock_symbol
    ).first()
    
    if not stock:
        raise HTTPException(status_code=404, detail="Stock not found")
    
    holding = models.Portfolio(
        user_id=user_id,
        stock_symbol=request.stock_symbol,
        quantity=request.quantity,
        entry_price=request.entry_price,
        entry_date=request.entry_date or datetime.utcnow()
    )
    
    db.add(holding)
    db.commit()
    db.refresh(holding)
    
    # Create transaction record
    transaction = models.Transaction(
        user_id=user_id,
        stock_symbol=request.stock_symbol,
        transaction_type="buy",
        quantity=request.quantity,
        price=request.entry_price,
        transaction_date=request.entry_date or datetime.utcnow()
    )
    db.add(transaction)
    db.commit()
    
    return await get_holding_with_current_price(holding.id, db)

@router.put("/holdings/sell", response_model=PortfolioHoldingResponse)
async def sell_holding(
    request: SellHoldingRequest,
    user_id: int = 1,  # TODO: Get from auth
    db: Session = Depends(get_db)
):
    """
    Mark a holding as sold and calculate realized gain/loss.
    """
    holding = db.query(models.Portfolio).filter(
        models.Portfolio.id == request.holding_id,
        models.Portfolio.user_id == user_id
    ).first()
    
    if not holding:
        raise HTTPException(status_code=404, detail="Holding not found")
    
    if request.quantity > holding.quantity:
        raise HTTPException(status_code=400, detail="Sell quantity exceeds holding quantity")
    
    # Update holding
    holding.exit_price = request.exit_price
    holding.exit_date = request.exit_date or datetime.utcnow()
    holding.quantity -= request.quantity
    
    db.commit()
    
    # Create transaction record
    transaction = models.Transaction(
        user_id=user_id,
        stock_symbol=holding.stock_symbol,
        transaction_type="sell",
        quantity=request.quantity,
        price=request.exit_price,
        transaction_date=request.exit_date or datetime.utcnow()
    )
    db.add(transaction)
    db.commit()
    
    return await get_holding_with_current_price(holding.id, db)

@router.get("/summary", response_model=dict)
async def get_portfolio_summary(
    user_id: int = 1,  # TODO: Get from auth
    db: Session = Depends(get_db)
):
    """
    Get portfolio summary: total value, allocation, overall gain/loss.
    """
    holdings = await get_portfolio_holdings(user_id, db)
    
    total_investment = sum(h.entry_price * h.quantity for h in holdings if not h.exit_date)
    total_current_value = sum(
        (h.current_price or h.entry_price) * h.quantity 
        for h in holdings if not h.exit_date
    )
    total_unrealized_gl = sum(h.unrealized_gain_loss or 0 for h in holdings)
    total_realized_gl = sum(h.realized_gain_loss or 0 for h in holdings)
    
    # Sector allocation
    sector_allocation = {}
    for holding in holdings:
        if holding.exit_date:
            continue
        stock = db.query(models.Stock).filter(
            models.Stock.symbol == holding.stock_symbol
        ).first()
        sector = stock.sector if stock else "Unknown"
        current_value = (holding.current_price or holding.entry_price) * holding.quantity
        sector_allocation[sector] = sector_allocation.get(sector, 0) + current_value
    
    return {
        "total_investment": round(total_investment, 2),
        "total_current_value": round(total_current_value, 2),
        "total_unrealized_gain_loss": round(total_unrealized_gl, 2),
        "total_realized_gain_loss": round(total_realized_gl, 2),
        "overall_gain_loss_pct": round(
            ((total_current_value - total_investment) / total_investment * 100) if total_investment > 0 else 0,
            2
        ),
        "sector_allocation": {
            sector: round(value, 2) for sector, value in sector_allocation.items()
        },
        "holdings_count": len([h for h in holdings if not h.exit_date])
    }

async def get_holding_with_current_price(holding_id: int, db: Session):
    """Helper to get holding with current price calculation."""
    holdings = await get_portfolio_holdings(db=db)
    return next((h for h in holdings if h.id == holding_id), None)
