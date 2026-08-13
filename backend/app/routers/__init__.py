from .recommendations import router as recommendations_router
from .portfolio import router as portfolio_router
from .investment_planning import router as investment_planning_router
from .stocks import router as stocks_router
from .watchlist import router as watchlist_router
from .data_import import router as data_import_router
from .auth import router as auth_router

__all__ = [
    "recommendations_router",
    "portfolio_router",
    "investment_planning_router",
    "stocks_router",
    "watchlist_router",
    "data_import_router",
    "auth_router"
]
