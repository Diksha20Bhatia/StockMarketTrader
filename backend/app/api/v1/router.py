from fastapi import APIRouter
from app.routers import (
    recommendations_router,
    portfolio_router,
    investment_planning_router,
    stocks_router,
    watchlist_router,
    data_import_router,
    auth_router
)

api_router = APIRouter()

# Include all routers
api_router.include_router(auth_router, prefix="/v1")
api_router.include_router(recommendations_router, prefix="/v1")
api_router.include_router(portfolio_router, prefix="/v1")
api_router.include_router(investment_planning_router, prefix="/v1")
api_router.include_router(stocks_router, prefix="/v1")
api_router.include_router(watchlist_router, prefix="/v1")
api_router.include_router(data_import_router, prefix="/v1")
