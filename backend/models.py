"""
Pydantic Models for API
"""

from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict, Any
from enum import Enum
from datetime import datetime


class ABCVariant(str, Enum):
    STANDARD = "standard"
    ADAPTIVE = "adaptive"


class Language(str, Enum):
    PYTHON = "python"
    CPP = "cpp"
    BOTH = "both"


class ExperimentConfig(BaseModel):
    functions: List[str] = Field(default=["rastrigin"], description="Benchmark functions to test")
    dimensions: List[int] = Field(default=[10], description="Problem dimensions")
    runs_per_config: int = Field(default=30, ge=1, le=100, description="Number of runs per configuration")
    colony_size: int = Field(default=50, ge=10, le=500, description="Colony size")
    max_iterations: int = Field(default=1000, ge=100, le=10000, description="Maximum iterations")
    trial_limit: int = Field(default=100, ge=10, le=1000, description="Trial limit before abandonment")
    variant: ABCVariant = Field(default=ABCVariant.STANDARD, description="Algorithm variant")
    language: Language = Field(default=Language.BOTH, description="Implementation language")
    base_seed: Optional[int] = Field(default=42, description="Base random seed")
    save_convergence: bool = Field(default=True, description="Save convergence history")
    
    @field_validator('functions')
    @classmethod
    def validate_functions(cls, v):
        valid = {"rastrigin", "ackley", "schwefel", "rosenbrock", "sphere", "griewank"}
        for f in v:
            if f.lower() not in valid:
                raise ValueError(f"Invalid function: {f}. Valid: {valid}")
        return [f.lower() for f in v]
    
    @field_validator('dimensions')
    @classmethod
    def validate_dimensions(cls, v):
        for d in v:
            if d < 2 or d > 100:
                raise ValueError(f"Dimension must be between 2 and 100")
        return v


class JobResponse(BaseModel):
    id: str
    status: str
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    progress: int
    total_runs: int
    current_run: int
    error_message: Optional[str] = None
    config: Dict[str, Any]


class JobStatusResponse(BaseModel):
    id: str
    status: str
    progress: float
    current_run: int
    total_runs: int
    elapsed_time: Optional[float] = None
    estimated_remaining: Optional[float] = None


class MetricResult(BaseModel):
    function_name: str
    dimension: int
    variant: str
    language: str
    num_runs: int
    best_fitness_mean: float
    best_fitness_std: float
    best_fitness_min: float
    best_fitness_max: float
    time_mean_ms: float
    time_std_ms: float


class ComparisonResult(BaseModel):
    function_name: str
    dimension: int
    python_mean: float
    python_std: float
    cpp_mean: float
    cpp_std: float
    python_time_mean: float
    cpp_time_mean: float
    speedup: float
    t_statistic: float
    p_value: float
    cohens_d: float
    significant: bool


class ConvergenceData(BaseModel):
    function_name: str
    dimension: int
    language: str
    variant: str
    iterations: List[int]
    mean_fitness: List[float]
    std_fitness: List[float]


class ExperimentSummary(BaseModel):
    job_id: str
    status: str
    config: ExperimentConfig
    metrics: List[MetricResult]
    comparisons: Optional[List[ComparisonResult]] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    execution_time_seconds: Optional[float] = None


class PresetConfig(BaseModel):
    name: str
    description: str
    config: ExperimentConfig


PRESETS = {
    "quick_test": PresetConfig(
        name="Quick Test",
        description="Fast test with minimal runs",
        config=ExperimentConfig(
            functions=["sphere"],
            dimensions=[10],
            runs_per_config=5,
            max_iterations=100
        )
    ),
    "standard": PresetConfig(
        name="Standard Benchmark",
        description="Standard benchmark suite",
        config=ExperimentConfig(
            functions=["rastrigin", "ackley", "rosenbrock"],
            dimensions=[10, 30],
            runs_per_config=30,
            max_iterations=1000
        )
    ),
    "comprehensive": PresetConfig(
        name="Comprehensive",
        description="Full benchmark with all functions and dimensions",
        config=ExperimentConfig(
            functions=["rastrigin", "ackley", "schwefel", "rosenbrock", "sphere", "griewank"],
            dimensions=[10, 30, 50],
            runs_per_config=30,
            max_iterations=1000
        )
    ),
    "adaptive_comparison": PresetConfig(
        name="Adaptive vs Standard",
        description="Compare standard and adaptive variants",
        config=ExperimentConfig(
            functions=["rastrigin", "ackley"],
            dimensions=[10, 30],
            runs_per_config=30,
            variant=ABCVariant.ADAPTIVE
        )
    )
}
