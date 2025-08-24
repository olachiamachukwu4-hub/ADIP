from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import List, Optional
from uuid import UUID

from app.core.database import get_db
from app.models import DimMarket
from app.schemas.common import PaginatedResponse, APIResponse

router = APIRouter()

@router.get("/")
async def get_markets(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    country: Optional[str] = Query(None, description="Filter by country"),
    market_type: Optional[str] = Query(None, description="Filter by market type"),
    active_only: bool = Query(True, description="Only return active markets"),
    db: Session = Depends(get_db)
):
    """
    Get list of markets with optional filtering and pagination.
    
    Market types include: wholesale, retail, farmgate, export
    """
    query = db.query(DimMarket)
    
    if active_only:
        query = query.filter(DimMarket.is_active == True)
    
    if country:
        query = query.filter(DimMarket.country.ilike(f"%{country}%"))
    
    if market_type:
        query = query.filter(DimMarket.market_type == market_type)
    
    total = query.count()
    markets = query.offset(skip).limit(limit).all()
    
    market_responses = []
    for market in markets:
        market_responses.append({
            "market_id": market.market_id,
            "country": market.country,
            "admin1": market.admin1,
            "admin2": market.admin2,
            "market_name": market.market_name,
            "market_type": market.market_type,
            "latitude": market.latitude,
            "longitude": market.longitude,
            "is_active": market.is_active,
            "created_at": market.created_at,
            "updated_at": market.updated_at
        })
    
    return PaginatedResponse(
        items=market_responses,
        total=total,
        page=(skip // limit) + 1,
        size=limit,
        pages=(total + limit - 1) // limit,
        has_next=(skip + limit) < total,
        has_prev=skip > 0
    )

@router.get("/{market_id}")
async def get_market(market_id: UUID, db: Session = Depends(get_db)):
    """Get a specific market by ID."""
    market = db.query(DimMarket).filter(DimMarket.market_id == market_id).first()
    
    if not market:
        raise HTTPException(status_code=404, detail="Market not found")
    
    return {
        "market_id": market.market_id,
        "country": market.country,
        "admin1": market.admin1,
        "admin2": market.admin2,
        "market_name": market.market_name,
        "market_type": market.market_type,
        "latitude": market.latitude,
        "longitude": market.longitude,
        "is_active": market.is_active,
        "created_at": market.created_at,
        "updated_at": market.updated_at
    }

@router.get("/countries/list")
async def get_countries(db: Session = Depends(get_db)):
    """Get list of all countries with markets."""
    countries = db.query(DimMarket.country).distinct().all()
    return {
        "countries": [country[0] for country in countries if country[0]],
        "total_count": len(countries)
    }

@router.get("/types/list")
async def get_market_types(db: Session = Depends(get_db)):
    """Get list of all market types."""
    types = db.query(DimMarket.market_type).distinct().all()
    return {
        "market_types": [type_[0] for type_ in types if type_[0]],
        "total_count": len(types)
    }