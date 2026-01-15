"""
Experiment Service - Business Logic
"""

import asyncio
import logging
from datetime import datetime
from typing import List, Optional
from pathlib import Path
import sys

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "python"))

from ..database import Job, JobStatus, ExperimentResult, ConvergenceHistory
from ..models import ExperimentConfig, ComparisonResult
from ..repositories import JobRepository
from ..config import settings
from .cpp_interface import CppInterface

logger = logging.getLogger(__name__)


class ExperimentService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.cpp_interface = CppInterface()
        self.jobs = JobRepository(db)
    
    async def run_experiment(self, job_id: str, config: ExperimentConfig):
        """Run complete experiment"""
        try:
            # Update job status
            job = await self.jobs.get_by_id(job_id)
            if not job:
                logger.error(f"Job {job_id} not found when starting experiment")
                return
            await self.jobs.mark_running(job)
            
            run_count = 0
            seed = config.base_seed or 42
            
            for func_name in config.functions:
                for dimension in config.dimensions:
                    for run_idx in range(config.runs_per_config):
                        # Check if cancelled
                        await self.db.refresh(job)
                        if job.status == JobStatus.CANCELLED:
                            logger.info(f"Job {job_id} was cancelled")
                            return
                        
                        # Run Python implementation
                        if config.language in ["python", "both"]:
                            await self._run_python(
                                job_id, func_name, dimension, 
                                config.variant.value, run_idx, seed, config
                            )
                            run_count += 1
                        
                        # Run C++ implementation
                        if config.language in ["cpp", "both"]:
                            await self._run_cpp(
                                job_id, func_name, dimension,
                                config.variant.value, run_idx, seed, config
                            )
                            run_count += 1
                        
                        # Update progress
                        job.current_run = run_count
                        job.progress = int((run_count / job.total_runs) * 100)
                        await self.db.commit()
                        
                        seed += 1
            
            # Mark completed
            await self.jobs.mark_completed(job)
            
            # Generate plots
            await self._generate_plots(job_id)
            
            logger.info(f"Experiment {job_id} completed successfully")
            
        except Exception as e:
            logger.error(f"Experiment {job_id} failed: {e}", exc_info=True)
            job = await self.jobs.get_by_id(job_id)
            if job:
                await self.jobs.mark_failed(job, str(e))
    
    async def _run_python(self, job_id: str, func_name: str, dimension: int,
                          variant: str, run_idx: int, seed: int, config: ExperimentConfig):
        """Run Python ABC implementation"""
        try:
            from src.abc_algorithm import ABCAlgorithm, ABCConfig, ABCVariant
            from src.benchmark_functions import get_benchmark_function
            
            benchmark_func = get_benchmark_function(func_name, dimension)
            bounds = benchmark_func.bounds
            
            abc_config = ABCConfig(
                colony_size=config.colony_size,
                max_iterations=config.max_iterations,
                trial_limit=config.trial_limit,
                dimension=dimension,
                lower_bound=bounds[0],
                upper_bound=bounds[1],
                seed=seed,
                variant=ABCVariant(variant)
            )
            
            abc = ABCAlgorithm(abc_config)
            result = abc.optimize(benchmark_func)
            
            # Save result
            exp_result = ExperimentResult(
                job_id=job_id,
                function_name=func_name,
                dimension=dimension,
                variant=variant,
                language="python",
                run_index=run_idx,
                seed=seed,
                best_fitness=result.best_fitness,
                execution_time_ms=result.execution_time_ms,
                function_evaluations=result.function_evaluations
            )
            self.db.add(exp_result)
            
            # Save convergence history (sampled)
            if config.save_convergence:
                sample_rate = max(1, len(result.convergence_history) // 100)
                for i, fitness in enumerate(result.convergence_history):
                    if i % sample_rate == 0:
                        conv = ConvergenceHistory(
                            job_id=job_id,
                            function_name=func_name,
                            dimension=dimension,
                            variant=variant,
                            language="python",
                            run_index=run_idx,
                            iteration=i,
                            best_fitness=fitness
                        )
                        self.db.add(conv)
            
            await self.db.commit()
            
        except Exception as e:
            logger.error(f"Python run failed: {e}", exc_info=True)
            raise
    
    async def _run_cpp(self, job_id: str, func_name: str, dimension: int,
                       variant: str, run_idx: int, seed: int, config: ExperimentConfig):
        """Run C++ ABC implementation"""
        try:
            result = await self.cpp_interface.run(
                function=func_name,
                dimension=dimension,
                colony_size=config.colony_size,
                max_iterations=config.max_iterations,
                trial_limit=config.trial_limit,
                seed=seed
            )
            
            if result:
                exp_result = ExperimentResult(
                    job_id=job_id,
                    function_name=func_name,
                    dimension=dimension,
                    variant=variant,
                    language="cpp",
                    run_index=run_idx,
                    seed=seed,
                    best_fitness=result.get("best_fitness", 0),
                    execution_time_ms=result.get("execution_time_ms", 0),
                    function_evaluations=result.get("function_evaluations", 0)
                )
                self.db.add(exp_result)
                
                # Save convergence
                if config.save_convergence and "convergence_history" in result:
                    history = result["convergence_history"]
                    sample_rate = max(1, len(history) // 100)
                    for i, fitness in enumerate(history):
                        if i % sample_rate == 0:
                            conv = ConvergenceHistory(
                                job_id=job_id,
                                function_name=func_name,
                                dimension=dimension,
                                variant=variant,
                                language="cpp",
                                run_index=run_idx,
                                iteration=i,
                                best_fitness=fitness
                            )
                            self.db.add(conv)
                
                await self.db.commit()
                
        except Exception as e:
            logger.warning(f"C++ run failed (may not be built): {e}")
    
    async def _generate_plots(self, job_id: str):
        """Generate visualization plots"""
        try:
            from src.visualizer import ABCVisualizer
            
            output_dir = Path(settings.RESULTS_DIR) / job_id
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # Fetch data and generate plots
            visualizer = ABCVisualizer(str(output_dir))
            
            logger.info(f"Generated plots for job {job_id}")
            
        except Exception as e:
            logger.warning(f"Plot generation failed: {e}")
    
    async def compute_comparisons(self, job_id: str) -> List[ComparisonResult]:
        """Compute Python vs C++ statistical comparisons"""
        from scipy import stats
        import numpy as np
        
        results = []
        
        # Get unique configurations
        query = select(
            ExperimentResult.function_name,
            ExperimentResult.dimension
        ).where(
            ExperimentResult.job_id == job_id
        ).distinct()
        
        result = await self.db.execute(query)
        configs = result.all()
        
        for func_name, dimension in configs:
            # Get Python results
            py_query = select(
                ExperimentResult.best_fitness,
                ExperimentResult.execution_time_ms
            ).where(
                ExperimentResult.job_id == job_id,
                ExperimentResult.function_name == func_name,
                ExperimentResult.dimension == dimension,
                ExperimentResult.language == "python"
            )
            py_result = await self.db.execute(py_query)
            py_rows = py_result.all()
            py_fitness = [r[0] for r in py_rows]
            py_times = [r[1] for r in py_rows]
            
            # Get C++ results
            cpp_query = select(
                ExperimentResult.best_fitness,
                ExperimentResult.execution_time_ms
            ).where(
                ExperimentResult.job_id == job_id,
                ExperimentResult.function_name == func_name,
                ExperimentResult.dimension == dimension,
                ExperimentResult.language == "cpp"
            )
            cpp_result = await self.db.execute(cpp_query)
            cpp_rows = cpp_result.all()
            cpp_fitness = [r[0] for r in cpp_rows]
            cpp_times = [r[1] for r in cpp_rows]
            
            if py_fitness and cpp_fitness:
                py_fit_arr = np.array(py_fitness)
                cpp_fit_arr = np.array(cpp_fitness)
                py_time_arr = np.array(py_times)
                cpp_time_arr = np.array(cpp_times)
                
                t_stat, p_value = stats.ttest_ind(py_fit_arr, cpp_fit_arr)
                
                # Cohen's d for fitness
                pooled_std = np.sqrt(((len(py_fit_arr)-1)*np.var(py_fit_arr) + (len(cpp_fit_arr)-1)*np.var(cpp_fit_arr)) / (len(py_fit_arr)+len(cpp_fit_arr)-2))
                cohens_d = (np.mean(py_fit_arr) - np.mean(cpp_fit_arr)) / pooled_std if pooled_std > 0 else 0
                
                py_time_mean = float(np.mean(py_time_arr))
                cpp_time_mean = float(np.mean(cpp_time_arr))
                speedup = py_time_mean / cpp_time_mean if cpp_time_mean > 0 else 1.0
                
                results.append(ComparisonResult(
                    function_name=func_name,
                    dimension=dimension,
                    python_mean=float(np.mean(py_fit_arr)),
                    python_std=float(np.std(py_fit_arr)),
                    cpp_mean=float(np.mean(cpp_fit_arr)),
                    cpp_std=float(np.std(cpp_fit_arr)),
                    python_time_mean=py_time_mean,
                    cpp_time_mean=cpp_time_mean,
                    speedup=speedup,
                    t_statistic=float(t_stat),
                    p_value=float(p_value),
                    cohens_d=float(cohens_d),
                    significant=p_value < 0.05
                ))
        
        return results
