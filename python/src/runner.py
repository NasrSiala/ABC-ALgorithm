"""
Experiment Runner for ABC Algorithm
Supports multi-run execution with parallel processing
"""

import numpy as np
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from multiprocessing import Pool, cpu_count
import json
import csv
import time
import logging
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed

from .abc_algorithm import ABCAlgorithm, ABCConfig, ABCResult, ABCVariant
from .benchmark_functions import get_benchmark_function, BENCHMARK_FUNCTIONS
from .utils import setup_logging, calculate_statistics, save_results_json, save_results_csv

logger = logging.getLogger(__name__)


@dataclass
class ExperimentConfig:
    """Configuration for a complete experiment"""
    functions: List[str] = field(default_factory=lambda: ["rastrigin", "ackley"])
    dimensions: List[int] = field(default_factory=lambda: [10, 30])
    runs_per_config: int = 30
    colony_size: int = 50
    max_iterations: int = 1000
    trial_limit: int = 100
    variants: List[str] = field(default_factory=lambda: ["standard"])
    base_seed: int = 42
    parallel_runs: bool = True
    max_workers: Optional[int] = None
    output_dir: str = "./results"
    save_convergence: bool = True
    save_checkpoints: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "functions": self.functions,
            "dimensions": self.dimensions,
            "runs_per_config": self.runs_per_config,
            "colony_size": self.colony_size,
            "max_iterations": self.max_iterations,
            "trial_limit": self.trial_limit,
            "variants": self.variants,
            "base_seed": self.base_seed,
            "parallel_runs": self.parallel_runs,
            "max_workers": self.max_workers,
            "output_dir": self.output_dir,
            "save_convergence": self.save_convergence,
            "save_checkpoints": self.save_checkpoints
        }


@dataclass
class RunResult:
    """Result of a single run"""
    function_name: str
    dimension: int
    variant: str
    run_index: int
    seed: int
    best_fitness: float
    convergence_history: List[float]
    execution_time_ms: float
    function_evaluations: int
    best_solution: List[float]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "function_name": self.function_name,
            "dimension": self.dimension,
            "variant": self.variant,
            "run_index": self.run_index,
            "seed": self.seed,
            "best_fitness": self.best_fitness,
            "convergence_history": self.convergence_history,
            "execution_time_ms": self.execution_time_ms,
            "function_evaluations": self.function_evaluations,
            "best_solution": self.best_solution
        }


@dataclass
class AggregatedResult:
    """Aggregated results for a configuration"""
    function_name: str
    dimension: int
    variant: str
    num_runs: int
    best_fitness_mean: float
    best_fitness_std: float
    best_fitness_min: float
    best_fitness_max: float
    time_mean_ms: float
    time_std_ms: float
    evaluations_mean: float
    convergence_mean: List[float]
    convergence_std: List[float]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "function_name": self.function_name,
            "dimension": self.dimension,
            "variant": self.variant,
            "num_runs": self.num_runs,
            "best_fitness_mean": self.best_fitness_mean,
            "best_fitness_std": self.best_fitness_std,
            "best_fitness_min": self.best_fitness_min,
            "best_fitness_max": self.best_fitness_max,
            "time_mean_ms": self.time_mean_ms,
            "time_std_ms": self.time_std_ms,
            "evaluations_mean": self.evaluations_mean,
            "convergence_mean": self.convergence_mean,
            "convergence_std": self.convergence_std
        }


def _run_single_experiment(args: tuple) -> RunResult:
    """Worker function for parallel execution"""
    (func_name, dimension, variant, run_idx, seed, 
     colony_size, max_iterations, trial_limit) = args
    
    benchmark_func = get_benchmark_function(func_name, dimension)
    bounds = benchmark_func.bounds
    
    config = ABCConfig(
        colony_size=colony_size,
        max_iterations=max_iterations,
        trial_limit=trial_limit,
        dimension=dimension,
        lower_bound=bounds[0],
        upper_bound=bounds[1],
        seed=seed,
        variant=ABCVariant(variant)
    )
    
    abc = ABCAlgorithm(config)
    result = abc.optimize(benchmark_func)
    
    return RunResult(
        function_name=func_name,
        dimension=dimension,
        variant=variant,
        run_index=run_idx,
        seed=seed,
        best_fitness=result.best_fitness,
        convergence_history=result.convergence_history,
        execution_time_ms=result.execution_time_ms,
        function_evaluations=result.function_evaluations,
        best_solution=result.best_solution.tolist()
    )


class ExperimentRunner:
    """Manages and executes ABC experiments"""
    
    def __init__(self, config: ExperimentConfig):
        self.config = config
        self.results: List[RunResult] = []
        self.aggregated_results: List[AggregatedResult] = []
        self.output_dir = Path(config.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def _generate_run_configs(self) -> List[tuple]:
        """Generate all run configurations"""
        run_configs = []
        seed_counter = self.config.base_seed
        
        for func_name in self.config.functions:
            for dimension in self.config.dimensions:
                for variant in self.config.variants:
                    for run_idx in range(self.config.runs_per_config):
                        run_configs.append((
                            func_name,
                            dimension,
                            variant,
                            run_idx,
                            seed_counter,
                            self.config.colony_size,
                            self.config.max_iterations,
                            self.config.trial_limit
                        ))
                        seed_counter += 1
                        
        return run_configs
    
    def run(self, progress_callback: Optional[Callable[[int, int], None]] = None) -> List[RunResult]:
        """Execute all experiments"""
        run_configs = self._generate_run_configs()
        total_runs = len(run_configs)
        
        logger.info(f"Starting {total_runs} experiment runs")
        start_time = time.time()
        
        if self.config.parallel_runs:
            max_workers = self.config.max_workers or max(1, cpu_count() - 1)
            logger.info(f"Running in parallel with {max_workers} workers")
            
            with ProcessPoolExecutor(max_workers=max_workers) as executor:
                futures = {executor.submit(_run_single_experiment, cfg): i 
                          for i, cfg in enumerate(run_configs)}
                
                for i, future in enumerate(as_completed(futures)):
                    result = future.result()
                    self.results.append(result)
                    
                    if progress_callback:
                        progress_callback(i + 1, total_runs)
                        
                    if (i + 1) % 10 == 0:
                        logger.info(f"Completed {i + 1}/{total_runs} runs")
        else:
            for i, cfg in enumerate(run_configs):
                result = _run_single_experiment(cfg)
                self.results.append(result)
                
                if progress_callback:
                    progress_callback(i + 1, total_runs)
                    
                if (i + 1) % 10 == 0:
                    logger.info(f"Completed {i + 1}/{total_runs} runs")
                    
        elapsed = time.time() - start_time
        logger.info(f"All experiments completed in {elapsed:.2f} seconds")
        
        return self.results
    
    def aggregate_results(self) -> List[AggregatedResult]:
        """Aggregate results by configuration"""
        from collections import defaultdict
        
        grouped = defaultdict(list)
        for result in self.results:
            key = (result.function_name, result.dimension, result.variant)
            grouped[key].append(result)
            
        self.aggregated_results = []
        
        for (func_name, dimension, variant), runs in grouped.items():
            fitness_values = [r.best_fitness for r in runs]
            times = [r.execution_time_ms for r in runs]
            evals = [r.function_evaluations for r in runs]
            
            convergence_arrays = [np.array(r.convergence_history) for r in runs]
            min_len = min(len(c) for c in convergence_arrays)
            convergence_arrays = [c[:min_len] for c in convergence_arrays]
            convergence_matrix = np.array(convergence_arrays)
            
            agg = AggregatedResult(
                function_name=func_name,
                dimension=dimension,
                variant=variant,
                num_runs=len(runs),
                best_fitness_mean=float(np.mean(fitness_values)),
                best_fitness_std=float(np.std(fitness_values)),
                best_fitness_min=float(np.min(fitness_values)),
                best_fitness_max=float(np.max(fitness_values)),
                time_mean_ms=float(np.mean(times)),
                time_std_ms=float(np.std(times)),
                evaluations_mean=float(np.mean(evals)),
                convergence_mean=np.mean(convergence_matrix, axis=0).tolist(),
                convergence_std=np.std(convergence_matrix, axis=0).tolist()
            )
            self.aggregated_results.append(agg)
            
        return self.aggregated_results
    
    def save_results(self) -> Dict[str, str]:
        """Save all results to files"""
        paths = {}
        
        results_json = self.output_dir / "results.json"
        with open(results_json, "w") as f:
            json.dump({
                "config": self.config.to_dict(),
                "results": [r.to_dict() for r in self.results],
                "aggregated": [a.to_dict() for a in self.aggregated_results]
            }, f, indent=2)
        paths["results_json"] = str(results_json)
        
        aggregated_csv = self.output_dir / "aggregated_results.csv"
        with open(aggregated_csv, "w", newline="") as f:
            if self.aggregated_results:
                writer = csv.DictWriter(f, fieldnames=[
                    "function_name", "dimension", "variant", "num_runs",
                    "best_fitness_mean", "best_fitness_std", 
                    "best_fitness_min", "best_fitness_max",
                    "time_mean_ms", "time_std_ms", "evaluations_mean"
                ])
                writer.writeheader()
                for agg in self.aggregated_results:
                    row = agg.to_dict()
                    del row["convergence_mean"]
                    del row["convergence_std"]
                    writer.writerow(row)
        paths["aggregated_csv"] = str(aggregated_csv)
        
        if self.config.save_convergence:
            conv_dir = self.output_dir / "convergence"
            conv_dir.mkdir(exist_ok=True)
            for agg in self.aggregated_results:
                filename = f"{agg.function_name}_d{agg.dimension}_{agg.variant}.json"
                with open(conv_dir / filename, "w") as f:
                    json.dump({
                        "mean": agg.convergence_mean,
                        "std": agg.convergence_std
                    }, f)
            paths["convergence_dir"] = str(conv_dir)
            
        logger.info(f"Results saved to {self.output_dir}")
        return paths


def run_experiment_from_config(config_dict: Dict[str, Any],
                               progress_callback: Optional[Callable] = None) -> Dict[str, Any]:
    """Run experiment from configuration dictionary"""
    config = ExperimentConfig(
        functions=config_dict.get("functions", ["rastrigin"]),
        dimensions=config_dict.get("dimensions", [10]),
        runs_per_config=config_dict.get("runs_per_config", 30),
        colony_size=config_dict.get("colony_size", 50),
        max_iterations=config_dict.get("max_iterations", 1000),
        trial_limit=config_dict.get("trial_limit", 100),
        variants=config_dict.get("variants", ["standard"]),
        base_seed=config_dict.get("base_seed", 42),
        parallel_runs=config_dict.get("parallel_runs", True),
        max_workers=config_dict.get("max_workers"),
        output_dir=config_dict.get("output_dir", "./results"),
        save_convergence=config_dict.get("save_convergence", True),
        save_checkpoints=config_dict.get("save_checkpoints", False)
    )
    
    runner = ExperimentRunner(config)
    runner.run(progress_callback)
    runner.aggregate_results()
    paths = runner.save_results()
    
    return {
        "config": config.to_dict(),
        "aggregated_results": [a.to_dict() for a in runner.aggregated_results],
        "output_paths": paths,
        "total_runs": len(runner.results)
    }


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Run ABC experiments")
    parser.add_argument("--config", type=str, help="Path to config YAML file")
    parser.add_argument("--output", type=str, default="./results", help="Output directory")
    parser.add_argument("--runs", type=int, default=30, help="Runs per configuration")
    parser.add_argument("--iterations", type=int, default=1000, help="Max iterations")
    args = parser.parse_args()
    
    setup_logging(level=logging.INFO)
    
    config = ExperimentConfig(
        output_dir=args.output,
        runs_per_config=args.runs,
        max_iterations=args.iterations
    )
    
    runner = ExperimentRunner(config)
    runner.run()
    runner.aggregate_results()
    runner.save_results()
