"""
Results Routes
"""

from fastapi import APIRouter, HTTPException, Depends, Response
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
import json
import csv
import io
from pathlib import Path

from ..database import get_db, Job, ExperimentResult, ConvergenceHistory, JobStatus
from ..models import MetricResult, ComparisonResult, ConvergenceData
from ..services.experiment_service import ExperimentService
from ..config import settings

router = APIRouter()


@router.get("/metrics/{job_id}", response_model=List[MetricResult])
async def get_metrics(job_id: str, db: AsyncSession = Depends(get_db)):
    """Get aggregated metrics for an experiment"""
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    if job.status != JobStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Experiment not completed yet")
    
    query = select(
        ExperimentResult.function_name,
        ExperimentResult.dimension,
        ExperimentResult.variant,
        ExperimentResult.language,
        func.count().label('num_runs'),
        func.avg(ExperimentResult.best_fitness).label('best_fitness_mean'),
        func.stddev(ExperimentResult.best_fitness).label('best_fitness_std'),
        func.min(ExperimentResult.best_fitness).label('best_fitness_min'),
        func.max(ExperimentResult.best_fitness).label('best_fitness_max'),
        func.avg(ExperimentResult.execution_time_ms).label('time_mean_ms'),
        func.stddev(ExperimentResult.execution_time_ms).label('time_std_ms')
    ).where(
        ExperimentResult.job_id == job_id
    ).group_by(
        ExperimentResult.function_name,
        ExperimentResult.dimension,
        ExperimentResult.variant,
        ExperimentResult.language
    )
    
    result = await db.execute(query)
    rows = result.all()
    
    return [
        MetricResult(
            function_name=row.function_name,
            dimension=row.dimension,
            variant=row.variant,
            language=row.language,
            num_runs=row.num_runs,
            best_fitness_mean=row.best_fitness_mean or 0,
            best_fitness_std=row.best_fitness_std or 0,
            best_fitness_min=row.best_fitness_min or 0,
            best_fitness_max=row.best_fitness_max or 0,
            time_mean_ms=row.time_mean_ms or 0,
            time_std_ms=row.time_std_ms or 0
        )
        for row in rows
    ]


@router.get("/convergence/{job_id}", response_model=List[ConvergenceData])
async def get_convergence(
    job_id: str,
    function_name: Optional[str] = None,
    dimension: Optional[int] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get convergence data for an experiment"""
    query = select(
        ConvergenceHistory.function_name,
        ConvergenceHistory.dimension,
        ConvergenceHistory.language,
        ConvergenceHistory.variant,
        ConvergenceHistory.iteration,
        func.avg(ConvergenceHistory.best_fitness).label('mean_fitness'),
        func.stddev(ConvergenceHistory.best_fitness).label('std_fitness')
    ).where(
        ConvergenceHistory.job_id == job_id
    ).group_by(
        ConvergenceHistory.function_name,
        ConvergenceHistory.dimension,
        ConvergenceHistory.language,
        ConvergenceHistory.variant,
        ConvergenceHistory.iteration
    ).order_by(
        ConvergenceHistory.function_name,
        ConvergenceHistory.dimension,
        ConvergenceHistory.iteration
    )
    
    if function_name:
        query = query.where(ConvergenceHistory.function_name == function_name)
    if dimension:
        query = query.where(ConvergenceHistory.dimension == dimension)
    
    result = await db.execute(query)
    rows = result.all()
    
    # Group by configuration
    grouped = {}
    for row in rows:
        key = (row.function_name, row.dimension, row.language, row.variant)
        if key not in grouped:
            grouped[key] = {"iterations": [], "mean_fitness": [], "std_fitness": []}
        grouped[key]["iterations"].append(row.iteration)
        grouped[key]["mean_fitness"].append(row.mean_fitness or 0)
        grouped[key]["std_fitness"].append(row.std_fitness or 0)
    
    return [
        ConvergenceData(
            function_name=key[0],
            dimension=key[1],
            language=key[2],
            variant=key[3],
            iterations=data["iterations"],
            mean_fitness=data["mean_fitness"],
            std_fitness=data["std_fitness"]
        )
        for key, data in grouped.items()
    ]


@router.get("/comparison/{job_id}", response_model=List[ComparisonResult])
async def get_comparison(job_id: str, db: AsyncSession = Depends(get_db)):
    """Get Python vs C++ comparison statistics"""
    service = ExperimentService(db)
    return await service.compute_comparisons(job_id)


@router.get("/plots/{job_id}/{plot_type}")
async def get_plot(job_id: str, plot_type: str):
    """Get generated plot image"""
    valid_types = ["convergence", "box", "heatmap", "comparison"]
    if plot_type not in valid_types:
        raise HTTPException(status_code=400, detail=f"Invalid plot type. Valid: {valid_types}")
    
    plot_path = Path(settings.RESULTS_DIR) / job_id / f"{plot_type}.png"
    if not plot_path.exists():
        raise HTTPException(status_code=404, detail="Plot not found")
    
    return FileResponse(plot_path, media_type="image/png")


@router.post("/export/{job_id}")
async def export_results(
    job_id: str,
    format: str = "json",
    db: AsyncSession = Depends(get_db)
):
    """Export results in various formats"""
    result = await db.execute(
        select(ExperimentResult).where(ExperimentResult.job_id == job_id)
    )
    results = result.scalars().all()
    
    if not results:
        raise HTTPException(status_code=404, detail="No results found")
    
    data = [
        {
            "function_name": r.function_name,
            "dimension": r.dimension,
            "variant": r.variant,
            "language": r.language,
            "run_index": r.run_index,
            "seed": r.seed,
            "best_fitness": r.best_fitness,
            "execution_time_ms": r.execution_time_ms,
            "function_evaluations": r.function_evaluations
        }
        for r in results
    ]
    
    if format == "json":
        return Response(
            content=json.dumps(data, indent=2),
            media_type="application/json",
            headers={"Content-Disposition": f"attachment; filename={job_id}_results.json"}
        )
    elif format == "csv":
        output = io.StringIO()
        if data:
            writer = csv.DictWriter(output, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
        return Response(
            content=output.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={job_id}_results.csv"}
        )
    else:
        raise HTTPException(status_code=400, detail="Invalid format. Use 'json' or 'csv'")
