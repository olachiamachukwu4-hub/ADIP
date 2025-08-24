from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from .base import Base

class FactPrice(Base):
    """Price fact table."""
    __tablename__ = "fact_price"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    date = Column(DateTime(timezone=True), nullable=False, index=True)
    commodity_id = Column(UUID(as_uuid=True), ForeignKey('dim_commodity.commodity_id'), nullable=False, index=True)
    market_id = Column(UUID(as_uuid=True), ForeignKey('dim_market.market_id'), nullable=False, index=True)
    price = Column(Float, nullable=False)
    currency_code = Column(String(3), ForeignKey('dim_currency.currency_code'), nullable=False)
    unit = Column(String(20), nullable=False)
    price_usd = Column(Float)  # Normalized to USD
    source_id = Column(UUID(as_uuid=True), ForeignKey('dim_source.source_id'), nullable=False)
    quality_score = Column(Float, default=1.0)  # 0-1 quality indicator
    is_outlier = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class FactVolume(Base):
    """Volume/quantity fact table."""
    __tablename__ = "fact_volume"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    date = Column(DateTime(timezone=True), nullable=False, index=True)
    commodity_id = Column(UUID(as_uuid=True), ForeignKey('dim_commodity.commodity_id'), nullable=False, index=True)
    market_id = Column(UUID(as_uuid=True), ForeignKey('dim_market.market_id'), nullable=False, index=True)
    volume = Column(Float, nullable=False)
    unit = Column(String(20), nullable=False)
    volume_normalized = Column(Float)  # Normalized to standard unit
    source_id = Column(UUID(as_uuid=True), ForeignKey('dim_source.source_id'), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class FactTrade(Base):
    """Trade fact table."""
    __tablename__ = "fact_trade"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    date = Column(DateTime(timezone=True), nullable=False, index=True)
    commodity_id = Column(UUID(as_uuid=True), ForeignKey('dim_commodity.commodity_id'), nullable=False, index=True)
    country = Column(String(100), nullable=False, index=True)
    trade_type = Column(String(20), nullable=False)  # import, export
    quantity = Column(Float, nullable=False)
    value = Column(Float, nullable=False)
    currency_code = Column(String(3), ForeignKey('dim_currency.currency_code'), nullable=False)
    value_usd = Column(Float)  # Normalized to USD
    unit_price = Column(Float)  # Calculated unit price
    source_id = Column(UUID(as_uuid=True), ForeignKey('dim_source.source_id'), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class FactBenchmark(Base):
    """Benchmark/efficiency KPI fact table."""
    __tablename__ = "fact_benchmark"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    year = Column(Integer, nullable=False, index=True)
    commodity_id = Column(UUID(as_uuid=True), ForeignKey('dim_commodity.commodity_id'), nullable=False, index=True)
    region = Column(String(100), nullable=False, index=True)
    kpi_name = Column(String(100), nullable=False)  # yield, energy_cost, wastage_rate
    value = Column(Float, nullable=False)
    unit = Column(String(50))
    percentile_25 = Column(Float)
    percentile_50 = Column(Float)  # median
    percentile_75 = Column(Float)
    sample_size = Column(Integer)
    source_id = Column(UUID(as_uuid=True), ForeignKey('dim_source.source_id'), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class FactForecast(Base):
    """Forecast fact table."""
    __tablename__ = "fact_forecast"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    forecast_date = Column(DateTime(timezone=True), nullable=False, index=True)
    target_date = Column(DateTime(timezone=True), nullable=False, index=True)
    horizon_days = Column(Integer, nullable=False, index=True)
    commodity_id = Column(UUID(as_uuid=True), ForeignKey('dim_commodity.commodity_id'), nullable=False, index=True)
    market_id = Column(UUID(as_uuid=True), ForeignKey('dim_market.market_id'), nullable=False, index=True)
    predicted_price = Column(Float, nullable=False)
    lower_bound = Column(Float)
    upper_bound = Column(Float)
    confidence_level = Column(Float, default=0.95)
    model_name = Column(String(100), nullable=False)
    model_version = Column(String(50))
    backtest_mape = Column(Float)
    backtest_rmse = Column(Float)
    feature_importance = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class FactRisk(Base):
    """Supply chain risk fact table."""
    __tablename__ = "fact_risk"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    date = Column(DateTime(timezone=True), nullable=False, index=True)
    commodity_id = Column(UUID(as_uuid=True), ForeignKey('dim_commodity.commodity_id'), nullable=False, index=True)
    region = Column(String(100), nullable=False, index=True)
    risk_index = Column(Float, nullable=False)  # 0-100 composite risk score
    price_volatility_score = Column(Float)
    supply_tightness_score = Column(Float)
    macro_shock_score = Column(Float)
    weather_risk_score = Column(Float)
    trade_disruption_score = Column(Float)
    drivers = Column(JSON)  # Detailed breakdown of risk drivers
    risk_level = Column(String(20))  # low, medium, high, critical
    alerts = Column(JSON)  # Array of active alerts
    created_at = Column(DateTime(timezone=True), server_default=func.now())