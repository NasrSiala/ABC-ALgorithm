"""
Experiment Routes
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
import uuid
from datetime import datetime
import re

from ..database import get_db, Job, JobStatus
from ..models import ExperimentConfig, JobResponse, PresetConfig, PRESETS
from ..services.experiment_service import ExperimentService
from ..errors import ValidationError

router = APIRouter()


@router.post("/run", response_model=JobResponse)
async def run_experiment(
    config: ExperimentConfig,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """Start a new experiment"""
    job_id = str(uuid.uuid4())
    
    total_runs = (
        len(config.functions) * 
        len(config.dimensions) * 
        config.runs_per_config * 
        (2 if config.language == "both" else 1)
    )
    
    job = Job(
        id=job_id,
        status=JobStatus.PENDING,
        config=config.model_dump(),
        total_runs=total_runs
    )
    
    db.add(job)
    await db.commit()
    
    service = ExperimentService(db)
    background_tasks.add_task(service.run_experiment, job_id, config)
    
    return JobResponse(
        id=job_id,
        status=job.status.value,
        created_at=job.created_at,
        started_at=job.started_at,
        completed_at=job.completed_at,
        progress=0,
        total_runs=total_runs,
        current_run=0,
        error_message=None,
        config=config.model_dump()
    )


@router.get("/presets", response_model=dict)
async def get_presets():
    """Get available experiment presets"""
    return {name: preset.model_dump() for name, preset in PRESETS.items()}


@router.get("/presets/{name}", response_model=PresetConfig)
async def get_preset(name: str):
    """Get specific preset by name"""
    if name not in PRESETS:
        raise HTTPException(status_code=404, detail=f"Preset '{name}' not found")
    return PRESETS[name]


@router.get("/config", response_model=ExperimentConfig)
async def get_default_config():
    """Get default experiment configuration"""
    return ExperimentConfig()


@router.get("/history", response_model=List[JobResponse])
async def get_experiment_history(
    limit: int = Query(20, ge=1, le=100, description="Number of results to return"),
    offset: int = Query(0, ge=0, description="Number of results to skip"),
    status: Optional[str] = Query(None, description="Filter by job status"),
    db: AsyncSession = Depends(get_db)
):
    """Get experiment history with pagination"""
    query = select(Job).order_by(Job.created_at.desc()).offset(offset).limit(limit)
    
    if status:
        try:
            status_enum = JobStatus(status)
            query = query.where(Job.status == status_enum)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid status: {status}")
    
    result = await db.execute(query)
    jobs = result.scalars().all()
    
    return [
        JobResponse(
            id=job.id,
            status=job.status.value,
            created_at=job.created_at,
            started_at=job.started_at,
            completed_at=job.completed_at,
            progress=job.progress,
            total_runs=job.total_runs,
            current_run=job.current_run,
            error_message=job.error_message,
            config=job.config
        )
        for job in jobs
    ]


@router.get("/{job_id}", response_model=JobResponse)
async def get_experiment(job_id: str, db: AsyncSession = Depends(get_db)):
    """Get experiment details by ID"""
    # Validate UUID format
    try:
        uuid.UUID(job_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid job ID format. Must be a valid UUID")
    
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(status_code=404, detail="Experiment not found")
    
    return JobResponse(
        id=job.id,
        status=job.status.value,
        created_at=job.created_at,
        started_at=job.started_at,
        completed_at=job.completed_at,
        progress=job.progress,
        total_runs=job.total_runs,
        current_run=job.current_run,
        error_message=job.error_message,
        config=job.config
    )
