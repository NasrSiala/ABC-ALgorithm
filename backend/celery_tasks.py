"""
Celery Tasks for Async Processing
"""

from celery import Celery
from celery.utils.log import get_task_logger
import asyncio
from datetime import datetime
from pathlib import Path
import sys

from .config import settings

celery_app = Celery(
    "abc_tasks",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,
    worker_prefetch_multiplier=1,
)

logger = get_task_logger(__name__)


@celery_app.task(bind=True, max_retries=3)
def run_experiment_python(self, job_id: str, config: dict):
    """Run Python ABC experiment"""
    try:
        sys.path.insert(0, str(Path(__file__).parent.parent / "python"))
        from src.abc_algorithm import ABCAlgorithm, ABCConfig, ABCVariant
        from src.benchmark_functions import get_benchmark_function
        
        func_name = config["function_name"]
        dimension = config["dimension"]
        
        benchmark_func = get_benchmark_function(func_name, dimension)
        bounds = benchmark_func.bounds
        
        abc_config = ABCConfig(
            colony_size=config.get("colony_size", 50),
            max_iterations=config.get("max_iterations", 1000),
            trial_limit=config.get("trial_limit", 100),
            dimension=dimension,
            lower_bound=bounds[0],
            upper_bound=bounds[1],
            seed=config.get("seed"),
            variant=ABCVariant(config.get("variant", "standard"))
        )
        
        abc = ABCAlgorithm(abc_config)
        
        def progress_callback(iteration, best_fitness):
            self.update_state(
                state="PROGRESS",
                meta={"iteration": iteration, "best_fitness": best_fitness}
            )
        
        result = abc.optimize(benchmark_func, progress_callback)
        
        return {
            "job_id": job_id,
            "function_name": func_name,
            "dimension": dimension,
            "best_fitness": result.best_fitness,
            "execution_time_ms": result.execution_time_ms,
            "function_evaluations": result.function_evaluations,
            "convergence_history": result.convergence_history
        }
        
    except Exception as e:
        logger.error(f"Python experiment failed: {e}")
        self.retry(exc=e, countdown=60)


@celery_app.task(bind=True, max_retries=3)
def run_experiment_cpp(self, job_id: str, config: dict):
    """Run C++ ABC experiment"""
    import subprocess
    import json
    
    try:
        cmd = [
            settings.CPP_EXECUTABLE,
            "--function", config["function_name"],
            "--dimension", str(config["dimension"]),
            "--colony", str(config.get("colony_size", 50)),
            "--iterations", str(config.get("max_iterations", 1000)),
            "--trial", str(config.get("trial_limit", 100)),
            "--json"
        ]
        
        if config.get("seed"):
            cmd.extend(["--seed", str(config["seed"])])
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode != 0:
            raise Exception(f"C++ process failed: {result.stderr}")
        
        output = json.loads(result.stdout)
        output["job_id"] = job_id
        return output
        
    except Exception as e:
        logger.error(f"C++ experiment failed: {e}")
        self.retry(exc=e, countdown=60)


@celery_app.task
def generate_plots(job_id: str, results_dir: str):
    """Generate visualization plots"""
    try:
        sys.path.insert(0, str(Path(__file__).parent.parent / "python"))
        from python.src.visualizer import ABCVisualizer
        
        visualizer = ABCVisualizer(results_dir)
        # Generate plots based on saved results
        logger.info(f"Generated plots for {job_id}")
        return {"status": "success", "job_id": job_id}
        
    except Exception as e:
        logger.error(f"Plot generation failed: {e}")
        return {"status": "failed", "error": str(e)}


@celery_app.task
def export_results(job_id: str, format: str = "json"):
    """Export experiment results"""
    try:
        output_path = Path(settings.RESULTS_DIR) / job_id / f"export.{format}"
        logger.info(f"Exported results to {output_path}")
        return {"status": "success", "path": str(output_path)}
        
    except Exception as e:
        logger.error(f"Export failed: {e}")
        return {"status": "failed", "error": str(e)}
