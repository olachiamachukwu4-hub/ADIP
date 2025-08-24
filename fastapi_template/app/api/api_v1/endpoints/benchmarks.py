from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc
from typing import List, Optional
from uuid import UUID

from app.core.database import get_db
from app.models import FactBenchmark, DimCommodity
from app.schemas.common import PaginatedResponse, APIResponse

router = APIRouter()

@router.get("/")
async def get_benchmarks(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    commodity_id: Optional[UUID] = Query(None, description="Filter by commodity ID"),
    region: Optional[str] = Query(None, description="Filter by region"),
    kpi_name: Optional[str] = Query(None, description="Filter by KPI name"),
    year: Optional[int] = Query(None, description="Filter by year"),
    db: Session = Depends(get_db)
):
    """
    Get efficiency benchmarks with filtering and pagination.
    
    Available KPIs include: yield, energy_cost, wastage_rate, processing_time, labor_productivity
    """
    query = db.query(FactBenchmark).join(DimCommodity)
    
    if commodity_id:
        query = query.filter(FactBenchmark.commodity_id == commodity_id)
    
    if region:
        query = query.filter(FactBenchmark.region.ilike(f"%{region}%"))
    
    if kpi_name:
        query = query.filter(FactBenchmark.kpi_name == kpi_name)
    
    if year:
        query = query.filter(FactBenchmark.year == year)
    
    # Order by year descending
    query = query.order_by(desc(FactBenchmark.year))
    
    total = query.count()
    benchmarks = query.offset(skip).limit(limit).all()
    
    benchmark_responses = []
    for benchmark in benchmarks:
        benchmark_responses.append({
            "id": benchmark.id,
            "year": benchmark.year,
            "commodity": {
                "commodity_id": benchmark.commodity_id,
                "name": benchmark.fact_benchmark_commodity.name,
                "category": benchmark.fact_benchmark_commodity.category
            },
            "region": benchmark.region,
            "kpi_name": benchmark.kpi_name,
            "value": benchmark.value,
            "unit": benchmark.unit,
            "percentiles": {
                "p25": benchmark.percentile_25,
                "p50": benchmark.percentile_50,
                "p75": benchmark.percentile_75
            },
            "sample_size": benchmark.sample_size,
            "created_at": benchmark.created_at
        })
    
    return PaginatedResponse(
        items=benchmark_responses,
        total=total,
        page=(skip // limit) + 1,
        size=limit,
        pages=(total + limit - 1) // limit,
        has_next=(skip + limit) < total,
        has_prev=skip > 0
    )

@router.get("/kpis")
async def get_available_kpis(db: Session = Depends(get_db)):
    """Get list of available KPI names."""
    kpis = db.query(FactBenchmark.kpi_name).distinct().all()
    return {
        "kpis": [kpi[0] for kpi in kpis if kpi[0]],
        "total_count": len(kpis)
    }

@router.get("/regions")
async def get_benchmark_regions(db: Session = Depends(get_db)):
    """Get list of regions with benchmark data."""
    regions = db.query(FactBenchmark.region).distinct().all()
    return {
        "regions": [region[0] for region in regions if region[0]],
        "total_count": len(regions)
    }

@router.get("/comparison")
async def compare_benchmarks(
    commodity_id: UUID = Query(..., description="Commodity ID"),
    kpi_name: str = Query(..., description="KPI to compare"),
    regions: List[str] = Query(..., description="Regions to compare"),
    year: Optional[int] = Query(None, description="Year for comparison"),
    db: Session = Depends(get_db)
):
    """
    Compare benchmark performance across regions for a specific commodity and KPI.
    """
    query = db.query(FactBenchmark).filter(
        and_(
            FactBenchmark.commodity_id == commodity_id,
            FactBenchmark.kpi_name == kpi_name,
            FactBenchmark.region.in_(regions)
        )
    ).join(DimCommodity)
    
    if year:
        query = query.filter(FactBenchmark.year == year)
    else:
        # Get latest year data
        latest_year = db.query(func.max(FactBenchmark.year)).filter(
            and_(
                FactBenchmark.commodity_id == commodity_id,
                FactBenchmark.kpi_name == kpi_name
            )
        ).scalar()
        if latest_year:
            query = query.filter(FactBenchmark.year == latest_year)
    
    benchmarks = query.all()
    
    if not benchmarks:
        raise HTTPException(status_code=404, detail="No benchmark data found for comparison")
    
    comparison_data = []
    for benchmark in benchmarks:
        comparison_data.append({
            "region": benchmark.region,
            "value": benchmark.value,
            "unit": benchmark.unit,
            "percentiles": {
                "p25": benchmark.percentile_25,
                "p50": benchmark.percentile_50,
                "p75": benchmark.percentile_75
            },
            "sample_size": benchmark.sample_size,
            "year": benchmark.year
        })
    
    # Calculate rankings
    comparison_data.sort(key=lambda x: x["value"], reverse=True)
    for i, item in enumerate(comparison_data):
        item["rank"] = i + 1
    
    return {
        "commodity_id": commodity_id,
        "kpi_name": kpi_name,
        "comparison_data": comparison_data,
        "best_performer": comparison_data[0] if comparison_data else None,
        "worst_performer": comparison_data[-1] if comparison_data else None,
        "total_regions": len(comparison_data)
    }