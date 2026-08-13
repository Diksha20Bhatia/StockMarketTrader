# Import all models here for Alembic to detect them
from app.db.session import Base
from app.db.models import (
    User,
    Stock,
    PriceHistory,
    Fundamental,
    TechnicalIndicator,
    Recommendation,
    Portfolio,
    Transaction,
    Watchlist,
    News,
    InvestmentPlan,
    InvestmentPlanRecommendation
)

__all__ = [
    "Base",
    "User",
    "Stock",
    "PriceHistory",
    "Fundamental",
    "TechnicalIndicator",
    "Recommendation",
    "Portfolio",
    "Transaction",
    "Watchlist",
    "News",
    "InvestmentPlan",
    "InvestmentPlanRecommendation"
]