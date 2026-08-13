from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, date, timedelta
from app.db.session import get_db
from app.db import models
from app.services.investment_planner import InvestmentPlanner
from pydantic import BaseModel

router = APIRouter(prefix="/api/investment-planning", tags=["investment_planning"])

class InvestmentPlanRequest(BaseModel):
    total_capital: float
    monthly_sip: float | None = None
    risk_profile: str = "balanced"  # conservative, balanced, aggressive
    max_single_stock_pct: float = 10.0
    max_single_sector_pct: float = 25.0

class StockAllocation(BaseModel):
    stock_symbol: str
    stock_name: str
    recommendation_type: str
    score: float
    suggested_amount: float
    suggested_quantity: int
    percentage_of_capital: float
    entry_price: float | None
    target_price: float | None
    stop_loss: float | None
    holding_duration: str | None
    expected_return_pct: float | None
    reasoning: str

class InvestmentPlanResponse(BaseModel):
    long_term_allocation_pct: float
    short_term_allocation_pct: float
    long_term_amount: float
    short_term_amount: float
    reserve_amount: float
    allocations: List[StockAllocation]
    risk_profile: str
    diversification_score: float
    total_allocated: float
    monthly_sip_suggestion: dict | None

@router.post("/generate-plan", response_model=InvestmentPlanResponse)
async def generate_investment_plan(
    request: InvestmentPlanRequest,
    user_id: int = 1,  # TODO: Get from auth
    db: Session = Depends(get_db)
):
    """
    Generate AI-powered investment plan based on capital, risk profile, and current recommendations.
    """
    planner = InvestmentPlanner(db)
    
    # Validate risk profile
    if request.risk_profile not in ["conservative", "balanced", "aggressive"]:
        raise HTTPException(status_code=400, detail="Invalid risk profile")
    
    # Get today's recommendations
    from .recommendations import get_daily_recommendations
    recommendations = await get_daily_recommendations(db)
    
    # Generate plan
    plan = await planner.generate_plan(
        total_capital=request.total_capital,
        monthly_sip=request.monthly_sip,
        risk_profile=request.risk_profile,
        max_single_stock_pct=request.max_single_stock_pct,
        max_single_sector_pct=request.max_single_sector_pct,
        recommendations=recommendations
    )
    
    return plan

class WhatIfRequest(BaseModel):
    stock_symbol: str
    investment_amount: float
    holding_period_days: int = 365

class WhatIfResponse(BaseModel):
    stock_symbol: str
    stock_name: str
    investment_amount: float
    current_price: float
    quantity: int
    holding_period_days: int
    scenarios: dict  # conservative, moderate, optimistic
    historical_volatility: float
    disclaimer: str

@router.post("/what-if", response_model=WhatIfResponse)
async def what_if_simulator(
    request: WhatIfRequest,
    db: Session = Depends(get_db)
):
    """
    Simulate potential outcomes if investing X amount in a stock today.
    Based on historical volatility and price patterns.
    """
    # Get stock
    stock = db.query(models.Stock).filter(
        models.Stock.symbol == request.stock_symbol
    ).first()
    
    if not stock:
        raise HTTPException(status_code=404, detail="Stock not found")
    
    # Get current price
    latest_price = db.query(models.PriceHistory).filter(
        models.PriceHistory.stock_symbol == request.stock_symbol
    ).order_by(models.PriceHistory.date.desc()).first()
    
    if not latest_price:
        raise HTTPException(status_code=404, detail="Price data not available")
    
    current_price = latest_price.close
    quantity = int(request.investment_amount / current_price)
    
    # Calculate historical volatility (simplified)
    from sqlalchemy import func
    from datetime import datetime, timedelta
    
    cutoff_date = datetime.utcnow() - timedelta(days=365)
    prices = db.query(models.PriceHistory).filter(
        models.PriceHistory.stock_symbol == request.stock_symbol,
        models.PriceHistory.date >= cutoff_date
    ).order_by(models.PriceHistory.date).all()
    
    if len(prices) < 30:
        raise HTTPException(status_code=400, detail="Insufficient historical data")
    
    # Calculate daily returns
    returns = []
    for i in range(1, len(prices)):
        daily_return = (prices[i].close - prices[i-1].close) / prices[i-1].close
        returns.append(daily_return)
    
    import statistics
    volatility = statistics.stdev(returns) if returns else 0
    avg_return = statistics.mean(returns) if returns else 0
    
    # Project scenarios
    days_factor = request.holding_period_days / 365
    
    conservative_return = (avg_return - volatility) * 252 * days_factor  # 252 trading days
    moderate_return = avg_return * 252 * days_factor
    optimistic_return = (avg_return + volatility) * 252 * days_factor
    
    scenarios = {
        "conservative": {
            "expected_return_pct": round(conservative_return * 100, 2),
            "final_value": round(request.investment_amount * (1 + conservative_return), 2),
            "gain_loss": round(request.investment_amount * conservative_return, 2)
        },
        "moderate": {
            "expected_return_pct": round(moderate_return * 100, 2),
            "final_value": round(request.investment_amount * (1 + moderate_return), 2),
            "gain_loss": round(request.investment_amount * moderate_return, 2)
        },
        "optimistic": {
            "expected_return_pct": round(optimistic_return * 100, 2),
            "final_value": round(request.investment_amount * (1 + optimistic_return), 2),
            "gain_loss": round(request.investment_amount * optimistic_return, 2)
        }
    }
    
    return WhatIfResponse(
        stock_symbol=request.stock_symbol,
        stock_name=stock.name,
        investment_amount=request.investment_amount,
        current_price=current_price,
        quantity=quantity,
        holding_period_days=request.holding_period_days,
        scenarios=scenarios,
        historical_volatility=round(volatility * 100, 2),
        disclaimer="This is a statistical estimate based on historical data and does not guarantee future results. Actual returns may vary significantly."
    )
