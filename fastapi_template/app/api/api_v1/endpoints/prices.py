from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_, desc
from typing import List, Optional
from uuid import UUID
from datetime import datetime, date

from app.core.database import get_db
from app.models import FactPrice, DimCommodity, DimMarket, DimCurrency
from app.schemas.common import PaginatedResponse, APIResponse

router = APIRouter()

@router.get("/")
async def get_prices(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    commodity_id: Optional[UUID] = Query(None, description="Filter by commodity ID"),
    market_id: Optional[UUID] = Query(None, description="Filter by market ID"),
    start_date: Optional[date] = Query(None, description="Start date filter (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="End date filter (YYYY-MM-DD)"),
    currency: Optional[str] = Query(None, description="Filter by currency code"),
    exclude_outliers: bool = Query(True, description="Exclude outlier prices"),
    db: Session = Depends(get_db)
):
    """
    Get commodity prices with filtering and pagination.
    
    Returns price data with commodity and market information.
    """
    query = db.query(FactPrice).join(DimCommodity).join(DimMarket).join(DimCurrency)
    
    if commodity_id:
        query = query.filter(FactPrice.commodity_id == commodity_id)
    
    if market_id:
        query = query.filter(FactPrice.market_id == market_id)
    
    if start_date:
        query = query.filter(FactPrice.date >= start_date)
    
    if end_date:
        query = query.filter(FactPrice.date <= end_date)
    
    if currency:
        query = query.filter(FactPrice.currency_code == currency)
    
    if exclude_outliers:
        query = query.filter(FactPrice.is_outlier == False)
    
    # Order by date descending
    query = query.order_by(desc(FactPrice.date))
    
    total = query.count()
    prices = query.offset(skip).limit(limit).all()
    
    price_responses = []
    for price in prices:
        price_responses.append({
            "id": price.id,
            "date": price.date,
            "commodity": {
                "commodity_id": price.commodity_id,
                "name": price.fact_price_commodity.name,
                "category": price.fact_price_commodity.category
            },
            "market": {
                "market_id": price.market_id,
                "market_name": price.fact_price_market.market_name,
                "country": price.fact_price_market.country
            },
            "price": price.price,
            "currency_code": price.currency_code,
            "unit": price.unit,
            "price_usd": price.price_usd,
            "quality_score": price.quality_score,
            "is_outlier": price.is_outlier,
            "created_at": price.created_at
        })
    
    return PaginatedResponse(
        items=price_responses,
        total=total,
        page=(skip // limit) + 1,
        size=limit,
        pages=(total + limit - 1) // limit,
        has_next=(skip + limit) < total,
        has_prev=skip > 0
    )

@router.get("/trends")
async def get_price_trends(
    commodity_id: UUID = Query(..., description="Commodity ID"),
    market_id: Optional[UUID] = Query(None, description="Market ID (optional)"),
    period_days: int = Query(365, ge=30, le=1825, description="Period in days"),
    db: Session = Depends(get_db)
):
    """
    Get price trends for a commodity over a specified period.
    
    Returns aggregated price statistics and trend data.
    """
    end_date = datetime.utcnow().date()
    start_date = datetime.utcnow().date() - timedelta(days=period_days)
    
    query = db.query(FactPrice).filter(
        and_(
            FactPrice.commodity_id == commodity_id,
            FactPrice.date >= start_date,
            FactPrice.date <= end_date,
            FactPrice.is_outlier == False
        )
    )
    
    if market_id:
        query = query.filter(FactPrice.market_id == market_id)
    
    prices = query.order_by(FactPrice.date).all()
    
    if not prices:
        raise HTTPException(status_code=404, detail="No price data found")
    
    # Calculate statistics
    price_values = [p.price_usd or p.price for p in prices]
    
    statistics = {
        "commodity_id": commodity_id,
        "market_id": market_id,
        "period_days": period_days,
        "data_points": len(prices),
        "start_date": start_date,
        "end_date": end_date,
        "statistics": {
            "min_price": min(price_values),
            "max_price": max(price_values),
            "avg_price": sum(price_values) / len(price_values),
            "median_price": sorted(price_values)[len(price_values) // 2],
            "volatility": calculate_volatility(price_values),
            "trend": calculate_trend(price_values)
        },
        "time_series": [
            {
                "date": p.date,
                "price": p.price_usd or p.price,
                "currency": p.currency_code,
                "unit": p.unit
            } for p in prices
        ]
    }
    
    return statistics

@router.get("/latest")
async def get_latest_prices(
    commodity_id: Optional[UUID] = Query(None),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """Get latest prices for commodities."""
    
    # Subquery to get latest date for each commodity-market combination
    latest_dates = db.query(
        FactPrice.commodity_id,
        FactPrice.market_id,
        func.max(FactPrice.date).label('latest_date')
    ).group_by(FactPrice.commodity_id, FactPrice.market_id).subquery()
    
    # Join with main table to get latest prices
    query = db.query(FactPrice).join(
        latest_dates,
        and_(
            FactPrice.commodity_id == latest_dates.c.commodity_id,
            FactPrice.market_id == latest_dates.c.market_id,
            FactPrice.date == latest_dates.c.latest_date
        )
    ).join(DimCommodity).join(DimMarket)
    
    if commodity_id:
        query = query.filter(FactPrice.commodity_id == commodity_id)
    
    latest_prices = query.limit(limit).all()
    
    return {
        "latest_prices": [
            {
                "commodity": {
                    "commodity_id": price.commodity_id,
                    "name": price.fact_price_commodity.name,
                    "category": price.fact_price_commodity.category
                },
                "market": {
                    "market_id": price.market_id,
                    "market_name": price.fact_price_market.market_name,
                    "country": price.fact_price_market.country
                },
                "price": price.price,
                "currency_code": price.currency_code,
                "unit": price.unit,
                "price_usd": price.price_usd,
                "date": price.date
            } for price in latest_prices
        ],
        "total_count": len(latest_prices)
    }

def calculate_volatility(prices):
    """Calculate price volatility (standard deviation / mean)."""
    if len(prices) < 2:
        return 0
    
    mean_price = sum(prices) / len(prices)
    variance = sum((p - mean_price) ** 2 for p in prices) / (len(prices) - 1)
    std_dev = variance ** 0.5
    
    return std_dev / mean_price if mean_price > 0 else 0

def calculate_trend(prices):
    """Calculate price trend (simple linear regression slope)."""
    if len(prices) < 2:
        return 0
    
    n = len(prices)
    x = list(range(n))
    
    # Calculate slope using least squares
    sum_x = sum(x)
    sum_y = sum(prices)
    sum_xy = sum(x[i] * prices[i] for i in range(n))
    sum_x2 = sum(xi ** 2 for xi in x)
    
    slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x ** 2)
    
    return slope