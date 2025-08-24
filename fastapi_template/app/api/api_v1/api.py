from fastapi import APIRouter
from app.api.api_v1.endpoints import commodities, markets, prices, forecasts, benchmarks, datasets, analytics

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(
    commodities.router, 
    prefix="/commodities", 
    tags=["Commodities"]
)

api_router.include_router(
    markets.router, 
    prefix="/markets", 
    tags=["Markets"]
)

api_router.include_router(
    prices.router, 
    prefix="/prices", 
    tags=["Prices"]
)

api_router.include_router(
    forecasts.router, 
    prefix="/forecasts", 
    tags=["Forecasts"]
)

api_router.include_router(
    benchmarks.router, 
    prefix="/benchmarks", 
    tags=["Benchmarks"]
)

api_router.include_router(
    datasets.router, 
    prefix="/datasets", 
    tags=["Datasets"]
)

api_router.include_router(
    analytics.router, 
    prefix="/analytics", 
    tags=["Analytics"]
)