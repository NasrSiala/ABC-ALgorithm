"""
Database Configuration and Models
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, Text, Enum as SQLEnum
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from datetime import datetime
import enum
from typing import AsyncGenerator

from .config import settings

SQLALCHEMY_DATABASE_URL = settings.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")

engine = create_async_engine(SQLALCHEMY_DATABASE_URL, echo=settings.DEBUG)
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

Base = declarative_base()


class JobStatus(enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Job(Base):
    __tablename__ = "jobs"
    
    id = Column(String, primary_key=True)
    status = Column(SQLEnum(JobStatus), default=JobStatus.PENDING)
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    config = Column(JSON)
    progress = Column(Integer, default=0)
    total_runs = Column(Integer, default=0)
    current_run = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)


class ExperimentResult(Base):
    __tablename__ = "experiment_results"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String, index=True)
    function_name = Column(String)
    dimension = Column(Integer)
    variant = Column(String)
    language = Column(String)
    run_index = Column(Integer)
    seed = Column(Integer)
    best_fitness = Column(Float)
    execution_time_ms = Column(Float)
    function_evaluations = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)


class ConvergenceHistory(Base):
    __tablename__ = "convergence_history"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String, index=True)
    function_name = Column(String)
    dimension = Column(Integer)
    variant = Column(String)
    language = Column(String)
    run_index = Column(Integer)
    iteration = Column(Integer)
    best_fitness = Column(Float)


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        yield session
