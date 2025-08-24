from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc
from typing import List, Optional
from uuid import UUID

from app.core.database import get_db
from app.models import DatasetCatalog, QualityCheck, DimSource
from app.schemas.common import PaginatedResponse, APIResponse

router = APIRouter()

@router.get("/")
async def get_datasets(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    category: Optional[str] = Query(None, description="Filter by dataset category"),
    source_id: Optional[UUID] = Query(None, description="Filter by data source"),
    is_active: bool = Query(True, description="Filter by active status"),
    search: Optional[str] = Query(None, description="Search in title and description"),
    db: Session = Depends(get_db)
):
    """
    Get data catalog with filtering and pagination.
    
    Categories include: prices, trade, production, benchmarks, weather, macro
    """
    query = db.query(DatasetCatalog)
    
    if category:
        query = query.filter(DatasetCatalog.category == category)
    
    if source_id:
        query = query.filter(DatasetCatalog.source_id == source_id)
    
    if is_active:
        query = query.filter(DatasetCatalog.is_active == True)
    
    if search:
        query = query.filter(
            or_(
                DatasetCatalog.title.ilike(f"%{search}%"),
                DatasetCatalog.description.ilike(f"%{search}%")
            )
        )
    
    # Order by last refresh date
    query = query.order_by(desc(DatasetCatalog.last_refresh))
    
    total = query.count()
    datasets = query.offset(skip).limit(limit).all()
    
    dataset_responses = []
    for dataset in datasets:
        dataset_responses.append({
            "dataset_id": dataset.dataset_id,
            "title": dataset.title,
            "description": dataset.description,
            "category": dataset.category,
            "refresh_frequency": dataset.refresh_frequency,
            "last_refresh": dataset.last_refresh,
            "next_refresh": dataset.next_refresh,
            "license": dataset.license,
            "coverage": {
                "start_date": dataset.coverage_start_date,
                "end_date": dataset.coverage_end_date,
                "geographic": dataset.geographic_coverage,
                "commodities": dataset.commodity_coverage
            },
            "file_info": {
                "format": dataset.file_format,
                "size_mb": dataset.file_size_mb,
                "record_count": dataset.record_count
            },
            "access": {
                "download_url": dataset.download_url,
                "api_endpoint": dataset.api_endpoint,
                "documentation_url": dataset.documentation_url
            },
            "quality_score": dataset.quality_score,
            "is_public": dataset.is_public,
            "is_active": dataset.is_active,
            "tags": dataset.tags,
            "created_at": dataset.created_at,
            "updated_at": dataset.updated_at
        })
    
    return PaginatedResponse(
        items=dataset_responses,
        total=total,
        page=(skip // limit) + 1,
        size=limit,
        pages=(total + limit - 1) // limit,
        has_next=(skip + limit) < total,
        has_prev=skip > 0
    )

@router.get("/{dataset_id}")
async def get_dataset(dataset_id: UUID, db: Session = Depends(get_db)):
    """Get detailed information about a specific dataset."""
    dataset = db.query(DatasetCatalog).filter(
        DatasetCatalog.dataset_id == dataset_id
    ).first()
    
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    # Get quality check history
    quality_checks = db.query(QualityCheck).filter(
        QualityCheck.dataset_id == dataset_id
    ).order_by(desc(QualityCheck.check_timestamp)).limit(10).all()
    
    return {
        "dataset_id": dataset.dataset_id,
        "title": dataset.title,
        "description": dataset.description,
        "category": dataset.category,
        "refresh_frequency": dataset.refresh_frequency,
        "last_refresh": dataset.last_refresh,
        "next_refresh": dataset.next_refresh,
        "schema_definition": dataset.schema_definition,
        "license": dataset.license,
        "coverage": {
            "start_date": dataset.coverage_start_date,
            "end_date": dataset.coverage_end_date,
            "geographic": dataset.geographic_coverage,
            "commodities": dataset.commodity_coverage
        },
        "file_info": {
            "format": dataset.file_format,
            "size_mb": dataset.file_size_mb,
            "record_count": dataset.record_count
        },
        "access": {
            "download_url": dataset.download_url,
            "api_endpoint": dataset.api_endpoint,
            "documentation_url": dataset.documentation_url
        },
        "quality_score": dataset.quality_score,
        "is_public": dataset.is_public,
        "is_active": dataset.is_active,
        "tags": dataset.tags,
        "quality_history": [
            {
                "check_timestamp": check.check_timestamp,
                "overall_quality": check.overall_quality,
                "status": check.status,
                "completeness_score": check.completeness_score,
                "accuracy_score": check.accuracy_score,
                "issues_detected": check.issues_detected
            } for check in quality_checks
        ],
        "created_at": dataset.created_at,
        "updated_at": dataset.updated_at
    }

@router.get("/categories/list")
async def get_dataset_categories(db: Session = Depends(get_db)):
    """Get list of all dataset categories."""
    categories = db.query(DatasetCatalog.category).distinct().all()
    return {
        "categories": [cat[0] for cat in categories if cat[0]],
        "total_count": len(categories)
    }

@router.get("/sources/list")
async def get_data_sources(db: Session = Depends(get_db)):
    """Get list of data sources."""
    sources = db.query(DimSource).filter(DimSource.is_active == True).all()
    return {
        "sources": [
            {
                "source_id": source.source_id,
                "name": source.name,
                "organization": source.organization,
                "license": source.license,
                "url": source.url,
                "refresh_frequency": source.refresh_frequency
            } for source in sources
        ],
        "total_count": len(sources)
    }

@router.get("/quality-summary")
async def get_quality_summary(db: Session = Depends(get_db)):
    """Get overall data quality summary across all datasets."""
    
    # Get quality distribution
    quality_dist = db.query(
        QualityCheck.overall_quality,
        func.count(QualityCheck.id).label('count')
    ).group_by(QualityCheck.overall_quality).all()
    
    # Get latest quality checks per dataset
    latest_checks = db.query(QualityCheck).filter(
        QualityCheck.id.in_(
            db.query(func.max(QualityCheck.id)).group_by(QualityCheck.dataset_id)
        )
    ).all()
    
    total_datasets = len(latest_checks)
    avg_completeness = sum(check.completeness_score or 0 for check in latest_checks) / total_datasets if total_datasets > 0 else 0
    avg_accuracy = sum(check.accuracy_score or 0 for check in latest_checks) / total_datasets if total_datasets > 0 else 0
    
    return {
        "total_datasets": total_datasets,
        "quality_distribution": {
            quality: count for quality, count in quality_dist
        },
        "average_scores": {
            "completeness": round(avg_completeness, 3),
            "accuracy": round(avg_accuracy, 3),
            "overall": round((avg_completeness + avg_accuracy) / 2, 3)
        },
        "datasets_with_issues": len([
            check for check in latest_checks 
            if check.issues_detected and len(check.issues_detected) > 0
        ]),
        "last_updated": max(check.check_timestamp for check in latest_checks) if latest_checks else None
    }