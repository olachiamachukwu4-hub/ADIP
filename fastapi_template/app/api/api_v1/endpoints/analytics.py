from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc
from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import datetime, date, timedelta

from app.core.database import get_db
from app.models import FactPrice, FactRisk, FactVolume, DimCommodity, DimMarket
from app.schemas.common import APIResponse

router = APIRouter()

@router.get("/summary")
async def get_analytics_summary(db: Session = Depends(get_db)):
    """
    Get high-level analytics summary for the portal dashboard.
    
    Returns key metrics, trends, and alerts.
    """
    
    # Get key metrics
    total_commodities = db.query(DimCommodity).count()
    total_markets = db.query(DimMarket).filter(DimMarket.is_active == True).count()
    
    # Get price data stats
    price_stats = db.query(
        func.count(FactPrice.id).label('total_prices'),
        func.max(FactPrice.date).label('latest_price_date'),
        func.count(func.distinct(FactPrice.commodity_id)).label('commodities_with_prices')
    ).first()
    
    # Get recent high-risk alerts
    high_risk_count = db.query(FactRisk).filter(
        and_(
            FactRisk.risk_index >= 70,
            FactRisk.date >= datetime.utcnow().date() - timedelta(days=7)
        )
    ).count()
    
    # Get top price movers (last 30 days)
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=30)
    
    # This would require more complex queries - simplified for now
    top_movers = []
    
    return {
        "overview": {
            "total_commodities": total_commodities,
            "total_markets": total_markets,
            "total_price_points": price_stats.total_prices or 0,
            "commodities_with_prices": price_stats.commodities_with_prices or 0,
            "latest_data_date": price_stats.latest_price_date,
            "high_risk_alerts": high_risk_count
        },
        "data_coverage": {
            "price_coverage_percent": round((price_stats.commodities_with_prices or 0) / max(total_commodities, 1) * 100, 1),
            "market_coverage_percent": 85.2,  # Would calculate from actual data
            "data_freshness_days": 1  # Would calculate from latest refresh
        },
        "alerts": {
            "high_risk_count": high_risk_count,
            "data_quality_issues": 0,  # Would calculate from quality checks
            "outdated_forecasts": 0   # Would calculate from forecast dates
        },
        "top_price_movers": top_movers,
        "last_updated": datetime.utcnow()
    }

@router.get("/risk-dashboard")
async def get_risk_dashboard(
    region: Optional[str] = Query(None, description="Filter by region"),
    commodity_id: Optional[UUID] = Query(None, description="Filter by commodity"),
    risk_threshold: float = Query(50.0, ge=0.0, le=100.0, description="Risk threshold"),
    db: Session = Depends(get_db)
):
    """
    Get supply chain risk dashboard data.
    
    Returns risk indices, alerts, and trend analysis.
    """
    
    # Get latest risk data
    latest_date = db.query(func.max(FactRisk.date)).scalar()
    if not latest_date:
        return {"message": "No risk data available"}
    
    query = db.query(FactRisk).filter(FactRisk.date == latest_date).join(DimCommodity)
    
    if region:
        query = query.filter(FactRisk.region.ilike(f"%{region}%"))
    
    if commodity_id:
        query = query.filter(FactRisk.commodity_id == commodity_id)
    
    risk_data = query.all()
    
    # Categorize by risk level
    risk_categories = {
        "critical": [],  # >= 80
        "high": [],      # 60-79
        "medium": [],    # 40-59
        "low": []        # < 40
    }
    
    for risk in risk_data:
        risk_item = {
            "commodity": {
                "commodity_id": risk.commodity_id,
                "name": risk.fact_risk_commodity.name,
                "category": risk.fact_risk_commodity.category
            },
            "region": risk.region,
            "risk_index": risk.risk_index,
            "risk_level": risk.risk_level,
            "drivers": risk.drivers,
            "alerts": risk.alerts,
            "component_scores": {
                "price_volatility": risk.price_volatility_score,
                "supply_tightness": risk.supply_tightness_score,
                "macro_shock": risk.macro_shock_score,
                "weather_risk": risk.weather_risk_score,
                "trade_disruption": risk.trade_disruption_score
            }
        }
        
        if risk.risk_index >= 80:
            risk_categories["critical"].append(risk_item)
        elif risk.risk_index >= 60:
            risk_categories["high"].append(risk_item)
        elif risk.risk_index >= 40:
            risk_categories["medium"].append(risk_item)
        else:
            risk_categories["low"].append(risk_item)
    
    # Get risk trend (last 30 days)
    trend_start = latest_date - timedelta(days=30)
    trend_data = db.query(FactRisk).filter(
        and_(
            FactRisk.date >= trend_start,
            FactRisk.date <= latest_date
        )
    ).order_by(FactRisk.date).all()
    
    # Calculate average risk by date
    risk_trends = {}
    for risk in trend_data:
        date_str = risk.date.strftime('%Y-%m-%d')
        if date_str not in risk_trends:
            risk_trends[date_str] = []
        risk_trends[date_str].append(risk.risk_index)
    
    trend_series = [
        {
            "date": date_str,
            "avg_risk_index": sum(values) / len(values),
            "max_risk_index": max(values),
            "count": len(values)
        }
        for date_str, values in sorted(risk_trends.items())
    ]
    
    return {
        "risk_summary": {
            "total_assessments": len(risk_data),
            "critical_count": len(risk_categories["critical"]),
            "high_count": len(risk_categories["high"]),
            "medium_count": len(risk_categories["medium"]),
            "low_count": len(risk_categories["low"]),
            "average_risk_index": sum(r.risk_index for r in risk_data) / len(risk_data) if risk_data else 0
        },
        "risk_categories": risk_categories,
        "risk_trends": trend_series,
        "assessment_date": latest_date,
        "regions_covered": list(set(r.region for r in risk_data)),
        "active_alerts": sum(len(r.alerts or []) for r in risk_data)
    }

@router.get("/market-intelligence")
async def get_market_intelligence(
    commodity_id: UUID = Query(..., description="Commodity ID"),
    period_days: int = Query(90, ge=30, le=365, description="Analysis period in days"),
    db: Session = Depends(get_db)
):
    """
    Get comprehensive market intelligence for a specific commodity.
    
    Combines price trends, volatility analysis, seasonal patterns, and forecasts.
    """
    
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=period_days)
    
    # Get commodity info
    commodity = db.query(DimCommodity).filter(
        DimCommodity.commodity_id == commodity_id
    ).first()
    
    if not commodity:
        raise HTTPException(status_code=404, detail="Commodity not found")
    
    # Get price data
    prices = db.query(FactPrice).filter(
        and_(
            FactPrice.commodity_id == commodity_id,
            FactPrice.date >= start_date,
            FactPrice.date <= end_date,
            FactPrice.is_outlier == False
        )
    ).join(DimMarket).order_by(FactPrice.date).all()
    
    if not prices:
        raise HTTPException(status_code=404, detail="No price data found for this commodity")
    
    # Calculate market metrics
    price_values = [p.price_usd or p.price for p in prices]
    
    # Volatility analysis
    volatility = calculate_volatility(price_values)
    
    # Price trend
    trend = calculate_trend(price_values)
    
    # Seasonal analysis (simplified)
    seasonal_patterns = analyze_seasonality(prices)
    
    # Market concentration (by markets)
    market_concentration = analyze_market_concentration(prices)
    
    # Get recent forecasts
    recent_forecasts = db.query(FactForecast).filter(
        FactForecast.commodity_id == commodity_id
    ).order_by(desc(FactForecast.forecast_date)).limit(3).all()
    
    return {
        "commodity": {
            "commodity_id": commodity.commodity_id,
            "name": commodity.name,
            "category": commodity.category,
            "description": commodity.description
        },
        "analysis_period": {
            "start_date": start_date,
            "end_date": end_date,
            "days": period_days,
            "data_points": len(prices)
        },
        "price_analytics": {
            "current_price": price_values[-1] if price_values else None,
            "min_price": min(price_values),
            "max_price": max(price_values),
            "avg_price": sum(price_values) / len(price_values),
            "median_price": sorted(price_values)[len(price_values) // 2],
            "volatility": volatility,
            "trend": "upward" if trend > 0.01 else "downward" if trend < -0.01 else "stable",
            "trend_strength": abs(trend)
        },
        "market_structure": market_concentration,
        "seasonal_patterns": seasonal_patterns,
        "forecasts": [
            {
                "horizon_days": f.horizon_days,
                "predicted_price": f.predicted_price,
                "confidence_level": f.confidence_level,
                "model_name": f.model_name,
                "forecast_date": f.forecast_date
            } for f in recent_forecasts
        ],
        "risk_indicators": {
            "price_volatility": "high" if volatility > 0.3 else "medium" if volatility > 0.15 else "low",
            "market_concentration": market_concentration.get("concentration_level", "unknown"),
            "data_availability": "good" if len(prices) > period_days * 0.8 else "limited"
        },
        "generated_at": datetime.utcnow()
    }

def calculate_volatility(prices):
    """Calculate price volatility (coefficient of variation)."""
    if len(prices) < 2:
        return 0
    
    mean_price = sum(prices) / len(prices)
    variance = sum((p - mean_price) ** 2 for p in prices) / (len(prices) - 1)
    std_dev = variance ** 0.5
    
    return std_dev / mean_price if mean_price > 0 else 0

def calculate_trend(prices):
    """Calculate price trend using simple linear regression."""
    if len(prices) < 2:
        return 0
    
    n = len(prices)
    x = list(range(n))
    
    sum_x = sum(x)
    sum_y = sum(prices)
    sum_xy = sum(x[i] * prices[i] for i in range(n))
    sum_x2 = sum(xi ** 2 for xi in x)
    
    if n * sum_x2 - sum_x ** 2 == 0:
        return 0
    
    slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x ** 2)
    return slope

def analyze_seasonality(prices):
    """Analyze seasonal price patterns."""
    # Group by month
    monthly_avg = {}
    for price in prices:
        month = price.date.month
        if month not in monthly_avg:
            monthly_avg[month] = []
        monthly_avg[month].append(price.price_usd or price.price)
    
    # Calculate average by month
    seasonal_data = {}
    for month, values in monthly_avg.items():
        seasonal_data[month] = {
            "avg_price": sum(values) / len(values),
            "data_points": len(values)
        }
    
    return seasonal_data

def analyze_market_concentration(prices):
    """Analyze market concentration."""
    market_counts = {}
    for price in prices:
        market_id = str(price.market_id)
        market_counts[market_id] = market_counts.get(market_id, 0) + 1
    
    total_observations = sum(market_counts.values())
    market_shares = {k: v/total_observations for k, v in market_counts.items()}
    
    # Calculate Herfindahl-Hirschman Index
    hhi = sum(share ** 2 for share in market_shares.values())
    
    concentration_level = "high" if hhi > 0.25 else "medium" if hhi > 0.15 else "low"
    
    return {
        "total_markets": len(market_counts),
        "hhi_index": hhi,
        "concentration_level": concentration_level,
        "top_markets": sorted(market_shares.items(), key=lambda x: x[1], reverse=True)[:5]
    }