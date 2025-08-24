from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc
from typing import List, Optional
from uuid import UUID
from datetime import datetime, date, timedelta

from app.core.database import get_db
from app.models import FactForecast, DimCommodity, DimMarket
from app.schemas.common import PaginatedResponse, APIResponse

router = APIRouter()

@router.get("/")
async def get_forecasts(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    commodity_id: Optional[UUID] = Query(None, description="Filter by commodity ID"),
    market_id: Optional[UUID] = Query(None, description="Filter by market ID"),
    horizon_days: Optional[int] = Query(None, description="Forecast horizon in days"),
    model_name: Optional[str] = Query(None, description="Filter by model name"),
    min_confidence: float = Query(0.0, ge=0.0, le=1.0, description="Minimum confidence level"),
    db: Session = Depends(get_db)
):
    """
    Get price forecasts with filtering and pagination.
    
    Returns forecast data with confidence intervals and model performance metrics.
    """
    query = db.query(FactForecast).join(DimCommodity).join(DimMarket)
    
    if commodity_id:
        query = query.filter(FactForecast.commodity_id == commodity_id)
    
    if market_id:
        query = query.filter(FactForecast.market_id == market_id)
    
    if horizon_days:
        query = query.filter(FactForecast.horizon_days == horizon_days)
    
    if model_name:
        query = query.filter(FactForecast.model_name == model_name)
    
    if min_confidence > 0:
        query = query.filter(FactForecast.confidence_level >= min_confidence)
    
    # Order by forecast date descending
    query = query.order_by(desc(FactForecast.forecast_date))
    
    total = query.count()
    forecasts = query.offset(skip).limit(limit).all()
    
    forecast_responses = []
    for forecast in forecasts:
        forecast_responses.append({
            "id": forecast.id,
            "forecast_date": forecast.forecast_date,
            "target_date": forecast.target_date,
            "horizon_days": forecast.horizon_days,
            "commodity": {
                "commodity_id": forecast.commodity_id,
                "name": forecast.fact_forecast_commodity.name,
                "category": forecast.fact_forecast_commodity.category
            },
            "market": {
                "market_id": forecast.market_id,
                "market_name": forecast.fact_forecast_market.market_name,
                "country": forecast.fact_forecast_market.country
            },
            "predicted_price": forecast.predicted_price,
            "lower_bound": forecast.lower_bound,
            "upper_bound": forecast.upper_bound,
            "confidence_level": forecast.confidence_level,
            "model_name": forecast.model_name,
            "model_version": forecast.model_version,
            "backtest_mape": forecast.backtest_mape,
            "backtest_rmse": forecast.backtest_rmse,
            "feature_importance": forecast.feature_importance,
            "created_at": forecast.created_at
        })
    
    return PaginatedResponse(
        items=forecast_responses,
        total=total,
        page=(skip // limit) + 1,
        size=limit,
        pages=(total + limit - 1) // limit,
        has_next=(skip + limit) < total,
        has_prev=skip > 0
    )

@router.get("/latest")
async def get_latest_forecasts(
    commodity_id: UUID = Query(..., description="Commodity ID"),
    market_id: Optional[UUID] = Query(None, description="Market ID (optional)"),
    horizons: List[int] = Query([30, 90, 180], description="Forecast horizons in days"),
    db: Session = Depends(get_db)
):
    """
    Get latest forecasts for a commodity across different horizons.
    
    Returns the most recent forecasts for 30, 90, and 180-day horizons.
    """
    
    # Get latest forecast date for each horizon
    latest_forecasts = []
    
    for horizon in horizons:
        query = db.query(FactForecast).filter(
            and_(
                FactForecast.commodity_id == commodity_id,
                FactForecast.horizon_days == horizon
            )
        )
        
        if market_id:
            query = query.filter(FactForecast.market_id == market_id)
        
        # Get the most recent forecast for this horizon
        forecast = query.order_by(desc(FactForecast.forecast_date)).first()
        
        if forecast:
            latest_forecasts.append({
                "horizon_days": horizon,
                "forecast_date": forecast.forecast_date,
                "target_date": forecast.target_date,
                "predicted_price": forecast.predicted_price,
                "lower_bound": forecast.lower_bound,
                "upper_bound": forecast.upper_bound,
                "confidence_level": forecast.confidence_level,
                "model_name": forecast.model_name,
                "backtest_mape": forecast.backtest_mape,
                "backtest_rmse": forecast.backtest_rmse
            })
    
    if not latest_forecasts:
        raise HTTPException(status_code=404, detail="No forecasts found for this commodity")
    
    return {
        "commodity_id": commodity_id,
        "market_id": market_id,
        "forecasts": latest_forecasts,
        "last_updated": max(f["forecast_date"] for f in latest_forecasts)
    }

@router.get("/performance")
async def get_forecast_performance(
    model_name: Optional[str] = Query(None, description="Filter by model name"),
    horizon_days: Optional[int] = Query(None, description="Filter by horizon"),
    period_days: int = Query(90, ge=30, le=365, description="Performance evaluation period"),
    db: Session = Depends(get_db)
):
    """
    Get forecast model performance statistics.
    
    Returns MAPE, RMSE, and accuracy metrics for different models and horizons.
    """
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=period_days)
    
    query = db.query(FactForecast).filter(
        and_(
            FactForecast.forecast_date >= start_date,
            FactForecast.forecast_date <= end_date,
            FactForecast.backtest_mape.isnot(None)
        )
    )
    
    if model_name:
        query = query.filter(FactForecast.model_name == model_name)
    
    if horizon_days:
        query = query.filter(FactForecast.horizon_days == horizon_days)
    
    forecasts = query.all()
    
    if not forecasts:
        raise HTTPException(status_code=404, detail="No forecast performance data found")
    
    # Group by model and horizon
    performance_stats = {}
    
    for forecast in forecasts:
        key = f"{forecast.model_name}_{forecast.horizon_days}d"
        
        if key not in performance_stats:
            performance_stats[key] = {
                "model_name": forecast.model_name,
                "horizon_days": forecast.horizon_days,
                "mape_values": [],
                "rmse_values": [],
                "forecast_count": 0
            }
        
        if forecast.backtest_mape:
            performance_stats[key]["mape_values"].append(forecast.backtest_mape)
        if forecast.backtest_rmse:
            performance_stats[key]["rmse_values"].append(forecast.backtest_rmse)
        
        performance_stats[key]["forecast_count"] += 1
    
    # Calculate summary statistics
    summary_stats = []
    for key, stats in performance_stats.items():
        mape_values = stats["mape_values"]
        rmse_values = stats["rmse_values"]
        
        summary_stats.append({
            "model_name": stats["model_name"],
            "horizon_days": stats["horizon_days"],
            "forecast_count": stats["forecast_count"],
            "avg_mape": sum(mape_values) / len(mape_values) if mape_values else None,
            "median_mape": sorted(mape_values)[len(mape_values) // 2] if mape_values else None,
            "avg_rmse": sum(rmse_values) / len(rmse_values) if rmse_values else None,
            "accuracy_rating": get_accuracy_rating(sum(mape_values) / len(mape_values) if mape_values else 100)
        })
    
    return {
        "period_days": period_days,
        "evaluation_period": f"{start_date} to {end_date}",
        "performance_stats": summary_stats,
        "total_forecasts": len(forecasts)
    }

def get_accuracy_rating(mape):
    """Convert MAPE to accuracy rating."""
    if mape <= 10:
        return "Excellent"
    elif mape <= 20:
        return "Good"
    elif mape <= 30:
        return "Fair"
    else:
        return "Poor"