"""
Repository layer for database access.

These repositories encapsulate common queries so that services can depend on
small, testable abstractions instead of raw SQLAlchemy sessions.
"""

from typing import List, Optional
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .database import Job, JobStatus, ExperimentResult, ConvergenceHistory


class JobRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, job_id: str) -> Optional[Job]:
        result = await self.session.execute(select(Job).where(Job.id == job_id))
        return result.scalar_one_or_none()

    async def list_recent(self, limit: int = 20, status: Optional[JobStatus] = None) -> List[Job]:
        query = select(Job).order_by(Job.created_at.desc()).limit(limit)
        if status is not None:
            query = query.where(Job.status == status)
        result = await self.session.execute(query)
        return result.scalars().all()

    async def mark_running(self, job: Job) -> None:
        job.status = JobStatus.RUNNING
        job.started_at = datetime.utcnow()
        await self.session.commit()

    async def mark_completed(self, job: Job) -> None:
        job.status = JobStatus.COMPLETED
        job.completed_at = datetime.utcnow()
        await self.session.commit()

    async def mark_failed(self, job: Job, message: str) -> None:
        job.status = JobStatus.FAILED
        job.error_message = message
        job.completed_at = datetime.utcnow()
        await self.session.commit()

    async def mark_cancelled(self, job: Job) -> None:
        job.status = JobStatus.CANCELLED
        job.completed_at = datetime.utcnow()
        await self.session.commit()


class ExperimentResultRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def for_job(self, job_id: str) -> List[ExperimentResult]:
        result = await self.session.execute(
            select(ExperimentResult).where(ExperimentResult.job_id == job_id)
        )
        return result.scalars().all()



