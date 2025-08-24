from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from .base import Base

class DimCommodity(Base):
    """Commodity dimension table."""
    __tablename__ = "dim_commodity"
    
    commodity_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, index=True)
    category = Column(String(100), nullable=False, index=True)
    grade = Column(String(50))
    hs_code = Column(String(20))
    description = Column(String(500))
    unit_of_measure = Column(String(20), default='kg')
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class DimMarket(Base):
    """Market dimension table."""
    __tablename__ = "dim_market"
    
    market_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    country = Column(String(100), nullable=False, index=True)
    admin1 = Column(String(100))  # State/Province
    admin2 = Column(String(100))  # County/District
    market_name = Column(String(255), nullable=False)
    market_type = Column(String(50))  # wholesale, retail, farmgate
    latitude = Column(Float)
    longitude = Column(Float)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class DimCurrency(Base):
    """Currency dimension table."""
    __tablename__ = "dim_currency"
    
    currency_code = Column(String(3), primary_key=True)  # ISO 4217
    name = Column(String(100), nullable=False)
    iso_numeric = Column(String(3))
    symbol = Column(String(10))
    decimal_places = Column(Integer, default=2)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class DimTime(Base):
    """Time dimension table."""
    __tablename__ = "dim_time"
    
    date = Column(DateTime(timezone=True), primary_key=True)
    year = Column(Integer, nullable=False, index=True)
    quarter = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False, index=True)
    week = Column(Integer, nullable=False)
    day_of_year = Column(Integer)
    day_of_month = Column(Integer)
    day_of_week = Column(Integer)
    is_weekend = Column(Boolean)
    is_holiday = Column(Boolean, default=False)
    season = Column(String(20))  # spring, summer, autumn, winter

class DimSource(Base):
    """Data source dimension table."""
    __tablename__ = "dim_source"
    
    source_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, unique=True)
    organization = Column(String(255))
    license = Column(String(100))
    url = Column(String(500))
    api_endpoint = Column(String(500))
    refresh_frequency = Column(String(20))  # daily, weekly, monthly
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())