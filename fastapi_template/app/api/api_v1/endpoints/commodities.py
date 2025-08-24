from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import List, Optional
from uuid import UUID

from app.core.database import get_db
from app.models import DimCommodity
from app.schemas.commodity import Commodity, CommodityCreate, CommodityResponse
from app.schemas.common import PaginatedResponse, APIResponse

router = APIRouter()

@router.get("/", response_model=PaginatedResponse[CommodityResponse])
async def get_commodities(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    category: Optional[str] = Query(None, description="Filter by commodity category"),
    search: Optional[str] = Query(None, description="Search in commodity name"),
    db: Session = Depends(get_db)
):
    """
    Get list of commodities with optional filtering and pagination.
    
    - **skip**: Number of records to skip (for pagination)
    - **limit**: Maximum number of records to return
    - **category**: Filter by commodity category
    - **search**: Search term for commodity name
    """
    query = db.query(DimCommodity)
    
    # Apply filters
    if category:
        query = query.filter(DimCommodity.category == category)
    
    if search:
        query = query.filter(
            or_(
                DimCommodity.name.ilike(f"%{search}%"),
                DimCommodity.description.ilike(f"%{search}%")
            )
        )
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    commodities = query.offset(skip).limit(limit).all()
    
    # Convert to response format
    commodity_responses = []
    for commodity in commodities:
        commodity_responses.append(CommodityResponse(
            commodity_id=commodity.commodity_id,
            name=commodity.name,
            category=commodity.category,
            grade=commodity.grade,
            hs_code=commodity.hs_code,
            description=commodity.description,
            unit_of_measure=commodity.unit_of_measure,
            created_at=commodity.created_at,
            updated_at=commodity.updated_at,
            market_count=0,  # TODO: Calculate from related tables
            price_points=0,  # TODO: Calculate from fact_price table
            latest_price=None,  # TODO: Get latest price
            price_currency=None,
            last_updated=None
        ))
    
    return PaginatedResponse(
        items=commodity_responses,
        total=total,
        page=(skip // limit) + 1,
        size=limit,
        pages=(total + limit - 1) // limit,
        has_next=(skip + limit) < total,
        has_prev=skip > 0
    )

@router.get("/{commodity_id}", response_model=CommodityResponse)
async def get_commodity(
    commodity_id: UUID,
    db: Session = Depends(get_db)
):
    """Get a specific commodity by ID."""
    commodity = db.query(DimCommodity).filter(
        DimCommodity.commodity_id == commodity_id
    ).first()
    
    if not commodity:
        raise HTTPException(status_code=404, detail="Commodity not found")
    
    return CommodityResponse(
        commodity_id=commodity.commodity_id,
        name=commodity.name,
        category=commodity.category,
        grade=commodity.grade,
        hs_code=commodity.hs_code,
        description=commodity.description,
        unit_of_measure=commodity.unit_of_measure,
        created_at=commodity.created_at,
        updated_at=commodity.updated_at,
        market_count=0,
        price_points=0,
        latest_price=None,
        price_currency=None,
        last_updated=None
    )

@router.get("/categories/list")
async def get_commodity_categories(db: Session = Depends(get_db)):
    """Get list of all commodity categories."""
    categories = db.query(DimCommodity.category).distinct().all()
    return {
        "categories": [cat[0] for cat in categories if cat[0]],
        "total_count": len(categories)
    }

@router.post("/", response_model=CommodityResponse)
async def create_commodity(
    commodity: CommodityCreate,
    db: Session = Depends(get_db)
):
    """Create a new commodity."""
    # Check if commodity with same name already exists
    existing = db.query(DimCommodity).filter(
        DimCommodity.name == commodity.name
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=400, 
            detail="Commodity with this name already exists"
        )
    
    db_commodity = DimCommodity(**commodity.dict())
    db.add(db_commodity)
    db.commit()
    db.refresh(db_commodity)
    
    return CommodityResponse(
        commodity_id=db_commodity.commodity_id,
        name=db_commodity.name,
        category=db_commodity.category,
        grade=db_commodity.grade,
        hs_code=db_commodity.hs_code,
        description=db_commodity.description,
        unit_of_measure=db_commodity.unit_of_measure,
        created_at=db_commodity.created_at,
        updated_at=db_commodity.updated_at,
        market_count=0,
        price_points=0,
        latest_price=None,
        price_currency=None,
        last_updated=None
    )