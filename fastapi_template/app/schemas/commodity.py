from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID

class CommodityBase(BaseModel):
    """Base commodity schema."""
    name: str = Field(..., min_length=1, max_length=255)
    category: str = Field(..., min_length=1, max_length=100)
    grade: Optional[str] = Field(None, max_length=50)
    hs_code: Optional[str] = Field(None, max_length=20)
    description: Optional[str] = Field(None, max_length=500)
    unit_of_measure: str = Field(default="kg", max_length=20)

class CommodityCreate(CommodityBase):
    """Schema for creating a commodity."""
    pass

class Commodity(CommodityBase):
    """Schema for commodity with ID."""
    commodity_id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        orm_mode = True

class CommodityResponse(BaseModel):
    """Response schema for commodity with additional metadata."""
    commodity_id: UUID
    name: str
    category: str
    grade: Optional[str] = None
    hs_code: Optional[str] = None
    description: Optional[str] = None
    unit_of_measure: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    # Additional computed fields
    market_count: Optional[int] = 0
    price_points: Optional[int] = 0
    latest_price: Optional[float] = None
    price_currency: Optional[str] = None
    last_updated: Optional[datetime] = None

class CommodityList(BaseModel):
    """Schema for commodity list with filters."""
    commodities: List[CommodityResponse]
    total_count: int
    categories: List[str]
    units: List[str]

class CommoditySearch(BaseModel):
    """Schema for commodity search parameters."""
    query: Optional[str] = None
    category: Optional[str] = None
    hs_code: Optional[str] = None
    unit: Optional[str] = None