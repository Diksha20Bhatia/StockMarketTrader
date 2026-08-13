from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta, date
from app.db.session import get_db
from app.db import models
from app.services.ai_analyzer import AIAnalyzer
from pydantic import BaseModel

router = APIRouter(prefix="/api/recommendations", tags=["recommendations"])

class RecommendationResponse(BaseModel):
    id: int
    stock_symbol: str
    stock_name: str
    recommendation_type: str  # long_term, short_term, avoid
    score: float
    reasoning: str
    entry_price: float | None
    target_price: float | None
    stop_loss: float | None
    holding_duration: str | None
    expected_return: float | None
    created_at: datetime

    class Config:
        from_attributes = True

@router.get("/daily", response_model=dict)
async def get_daily_recommendations(db: Session = Depends(get_db)):
    """
    Get today's AI-generated recommendations across all three categories.
    Returns: {
        "long_term": [...],
        "short_term": [...],
        "avoid": [...],
        "generated_at": datetime
    }
    """
    today = datetime.utcnow().date()
    
    # Check if recommendations exist for today
    existing = db.query(models.Recommendation).filter(
        models.Recommendation.created_at >= today
    ).all()
    
    if not existing:
        # Generate new recommendations using AI analyzer
        analyzer = AIAnalyzer(db)
        recommendations = await analyzer.generate_daily_recommendations()
    else:
        recommendations = existing
    
    # Group by type
    result = {
        "long_term": [],
        "short_term": [],
        "avoid": [],
        "generated_at": datetime.utcnow()
    }
    
    for rec in recommendations:
        rec_data = RecommendationResponse.from_orm(rec)
        result[rec.recommendation_type].append(rec_data)
    
    # Sort by score (descending for long/short, ascending for avoid)
    result["long_term"].sort(key=lambda x: x.score, reverse=True)
    result["short_term"].sort(key=lambda x: x.score, reverse=True)
    result["avoid"].sort(key=lambda x: x.score)
    
    return result

@router.get("/history", response_model=List[RecommendationResponse])
async def get_recommendation_history(
    days: int = 30,
    stock_symbol: str | None = None,
    db: Session = Depends(get_db)
):
    """
    Get historical recommendations for accuracy tracking.
    """
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    query = db.query(models.Recommendation).filter(
        models.Recommendation.created_at >= cutoff_date
    )
    
    if stock_symbol:
        query = query.filter(models.Recommendation.stock_symbol == stock_symbol)
    
    recommendations = query.order_by(models.Recommendation.created_at.desc()).all()
    
    return [RecommendationResponse.from_orm(rec) for rec in recommendations]

@router.get("/accuracy", response_model=dict)
async def get_recommendation_accuracy(
    days: int = 30,
    db: Session = Depends(get_db)
):
    """
    Calculate accuracy of past recommendations vs actual price movements.
    """
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    recommendations = db.query(models.Recommendation).filter(
        models.Recommendation.created_at >= cutoff_date,
        models.Recommendation.recommendation_type.in_(["long_term", "short_term"])
    ).all()
    
    total = len(recommendations)
    correct = 0
    
    for rec in recommendations:
        # Get current price
        latest_price = db.query(models.PriceHistory).filter(
            models.PriceHistory.stock_symbol == rec.stock_symbol
        ).order_by(models.PriceHistory.date.desc()).first()
        
        if latest_price and rec.entry_price:
            price_change_pct = ((latest_price.close - rec.entry_price) / rec.entry_price) * 100
            
            # Consider correct if:
            # - Long/short term: price increased
            # - Avoid: price decreased or stayed flat
            if rec.recommendation_type in ["long_term", "short_term"] and price_change_pct > 0:
                correct += 1
    
    accuracy = (correct / total * 100) if total > 0 else 0
    
    return {
        "total_recommendations": total,
        "correct_predictions": correct,
        "accuracy_percentage": round(accuracy, 2),
        "period_days": days
    }
