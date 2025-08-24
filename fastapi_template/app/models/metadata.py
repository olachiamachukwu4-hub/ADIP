from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from .base import Base

class DatasetCatalog(Base):
    """Dataset catalog metadata table."""
    __tablename__ = "dataset_catalog"
    
    dataset_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    source_id = Column(UUID(as_uuid=True), nullable=False)
    category = Column(String(100))  # prices, trade, production, benchmarks
    refresh_frequency = Column(String(20), nullable=False)  # daily, weekly, monthly
    last_refresh = Column(DateTime(timezone=True))
    next_refresh = Column(DateTime(timezone=True))
    schema_definition = Column(JSON)  # Field definitions and types
    license = Column(String(100))
    coverage_start_date = Column(DateTime(timezone=True))
    coverage_end_date = Column(DateTime(timezone=True))
    geographic_coverage = Column(JSON)  # Array of countries/regions
    commodity_coverage = Column(JSON)  # Array of commodities
    file_format = Column(String(20))  # CSV, JSON, Parquet
    file_size_mb = Column(Float)
    record_count = Column(Integer)
    download_url = Column(String(500))
    api_endpoint = Column(String(500))
    documentation_url = Column(String(500))
    is_public = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)
    quality_score = Column(Float, default=1.0)  # 0-1 overall quality
    tags = Column(JSON)  # Search tags
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class QualityCheck(Base):
    """Data quality check results table."""
    __tablename__ = "quality_check"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    dataset_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    check_timestamp = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    total_rows = Column(Integer)
    null_rate = Column(Float)  # Percentage of null values
    duplicate_count = Column(Integer)
    outlier_count = Column(Integer)
    schema_violations = Column(Integer)
    data_freshness_hours = Column(Float)  # Hours since last update
    completeness_score = Column(Float)  # 0-1 completeness score
    accuracy_score = Column(Float)  # 0-1 accuracy score
    consistency_score = Column(Float)  # 0-1 consistency score
    overall_quality = Column(String(20))  # excellent, good, fair, poor
    status = Column(String(20), nullable=False)  # passed, failed, warning
    issues_detected = Column(JSON)  # Array of specific issues
    recommendations = Column(JSON)  # Array of improvement recommendations
    report_url = Column(String(500))
    created_by = Column(String(100), default='system')