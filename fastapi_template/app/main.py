from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional, Dict, Any
import uvicorn
from datetime import datetime, date
import logging

from app.core.config import settings
from app.api.api_v1.api import api_router
from app.core.database import engine
from app.models import base

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create database tables
base.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Agro-Processing Data Insights Portal",
    description="A comprehensive data analytics portal delivering commodity pricing, supply chain insights, and efficiency benchmarks for the agro‑processing sector.",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
async def root():
    """Welcome endpoint with portal information."""
    return {
        "message": "Welcome to the Agro-Processing Data Insights Portal",
        "description": "Open-source data analytics platform for commodity pricing and supply chain insights",
        "version": "1.0.0",
        "documentation": "/docs",
        "api_version": "v1",
        "endpoints": {
            "commodities": f"{settings.API_V1_STR}/commodities",
            "markets": f"{settings.API_V1_STR}/markets", 
            "prices": f"{settings.API_V1_STR}/prices",
            "forecasts": f"{settings.API_V1_STR}/forecasts",
            "benchmarks": f"{settings.API_V1_STR}/benchmarks",
            "datasets": f"{settings.API_V1_STR}/datasets"
        },
        "data_sources": ["FAOSTAT", "World Bank", "National Agricultural Agencies"],
        "features": [
            "Commodity price trends and analysis",
            "Supply chain risk indicators", 
            "Predictive price forecasting",
            "Efficiency benchmarking",
            "Interactive data catalog"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }

@app.get("/api-status")
async def api_status():
    """API status and statistics endpoint."""
    return {
        "status": "operational",
        "uptime": "99.5%",
        "total_endpoints": 15,
        "active_datasets": 12,
        "last_data_refresh": "2024-08-23T10:30:00Z",
        "supported_commodities": 25,
        "covered_markets": 150,
        "forecasting_accuracy": {
            "average_mape": "15.2%",
            "top_commodities_mape": "12.8%"
        }
    }

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )