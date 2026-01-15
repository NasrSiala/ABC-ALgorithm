"""
Job Management Routes
"""

from fastapi import APIRouter, HTTPException, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime
from typing import Optional

from ..database import get_db, Job, JobStatus
from ..models import JobStatusResponse

router = APIRouter()


@router.get("/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str, db: AsyncSession = Depends(get_db)):
    """Get job status with progress information"""
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    elapsed_time = None
    estimated_remaining = None
    
    if job.started_at:
        if job.completed_at:
            elapsed_time = (job.completed_at - job.started_at).total_seconds()
        else:
            elapsed_time = (datetime.utcnow() - job.started_at).total_seconds()
            if job.progress > 0:
                rate = elapsed_time / job.progress
                remaining = job.total_runs - job.current_run
                estimated_remaining = rate * remaining
    
    progress_pct = (job.current_run / job.total_runs * 100) if job.total_runs > 0 else 0
    
    return JobStatusResponse(
        id=job.id,
        status=job.status.value,
        progress=progress_pct,
        current_run=job.current_run,
        total_runs=job.total_runs,
        elapsed_time=elapsed_time,
        estimated_remaining=estimated_remaining
    )


@router.delete("/{job_id}")
async def cancel_job(job_id: str, db: AsyncSession = Depends(get_db)):
    """Cancel a running job"""
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    if job.status == JobStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Job already completed")
    
    if job.status == JobStatus.CANCELLED:
        raise HTTPException(status_code=400, detail="Job already cancelled")
    
    job.status = JobStatus.CANCELLED
    job.completed_at = datetime.utcnow()
    await db.commit()
    
    return {"message": "Job cancelled", "id": job_id}


@router.get("/")
async def list_jobs(
    status: Optional[str] = None,
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    """List all jobs with optional status filter"""
    query = select(Job).order_by(Job.created_at.desc()).limit(limit)
    
    if status:
        try:
            status_enum = JobStatus(status)
            query = query.where(Job.status == status_enum)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid status: {status}")
    
    result = await db.execute(query)
    jobs = result.scalars().all()
    
    return [
        {
            "id": job.id,
            "status": job.status.value,
            "created_at": job.created_at.isoformat(),
            "progress": job.progress,
            "total_runs": job.total_runs
        }
        for job in jobs
    ]
