"""
Artificial Bee Colony (ABC) Algorithm Implementation
Includes adaptive trial limit mechanism with stagnation detection
"""

import numpy as np
from typing import Callable, Optional, List, Tuple, Dict, Any
from dataclasses import dataclass, field
import logging
import json
from enum import Enum

logger = logging.getLogger(__name__)


class ABCVariant(Enum):
    STANDARD = "standard"
    ADAPTIVE = "adaptive"


@dataclass
class ABCConfig:
    """Configuration for ABC algorithm"""
    colony_size: int = 50
    max_iterations: int = 1000
    trial_limit: int = 100
    dimension: int = 10
    lower_bound: float = -5.0
    upper_bound: float = 5.0
    seed: Optional[int] = None
    variant: ABCVariant = ABCVariant.STANDARD
    adaptive_trial_adjustment: float = 0.1
    stagnation_threshold: float = 1e-10
    checkpoint_interval: int = 50
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "colony_size": self.colony_size,
            "max_iterations": self.max_iterations,
            "trial_limit": self.trial_limit,
            "dimension": self.dimension,
            "lower_bound": self.lower_bound,
            "upper_bound": self.upper_bound,
            "seed": self.seed,
            "variant": self.variant.value,
            "adaptive_trial_adjustment": self.adaptive_trial_adjustment,
            "stagnation_threshold": self.stagnation_threshold,
            "checkpoint_interval": self.checkpoint_interval
        }


@dataclass
class ABCResult:
    """Result container for ABC algorithm run"""
    best_solution: np.ndarray
    best_fitness: float
    convergence_history: List[float]
    iterations_completed: int
    function_evaluations: int
    final_population: np.ndarray
    final_fitness: np.ndarray
    execution_time_ms: float = 0.0
    checkpoints: List[Dict] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "best_solution": self.best_solution.tolist(),
            "best_fitness": float(self.best_fitness),
            "convergence_history": [float(x) for x in self.convergence_history],
            "iterations_completed": self.iterations_completed,
            "function_evaluations": self.function_evaluations,
            "execution_time_ms": self.execution_time_ms
        }


class ABCAlgorithm:
    """
    Artificial Bee Colony (ABC) Optimization Algorithm
    
    Implements three phases:
    1. Employed Bee Phase: Exploits food sources
    2. Onlooker Bee Phase: Selects sources based on probability
    3. Scout Bee Phase: Abandons exhausted sources
    """
    
    def __init__(self, config: ABCConfig):
        self.config = config
        self.rng = np.random.default_rng(config.seed)
        
        self.population: Optional[np.ndarray] = None
        self.fitness: Optional[np.ndarray] = None
        self.trials: Optional[np.ndarray] = None
        self.best_solution: Optional[np.ndarray] = None
        self.best_fitness: float = np.inf
        self.convergence_history: List[float] = []
        self.function_evaluations: int = 0
        self.current_trial_limit: int = config.trial_limit
        self.checkpoints: List[Dict] = []
        
        self._previous_best: float = np.inf
        self._stagnation_counter: int = 0
        
    def _initialize_population(self) -> None:
        """Initialize food sources (solutions) randomly within bounds"""
        self.population = self.rng.uniform(
            self.config.lower_bound,
            self.config.upper_bound,
            size=(self.config.colony_size, self.config.dimension)
        )
        self.trials = np.zeros(self.config.colony_size, dtype=np.int32)
        self.fitness = np.full(self.config.colony_size, np.inf)
        logger.debug(f"Initialized population with shape {self.population.shape}")
        
    def _evaluate_fitness(self, solutions: np.ndarray, 
                          fitness_func: Callable[[np.ndarray], float]) -> np.ndarray:
        """Evaluate fitness for solutions (vectorized when possible)"""
        if solutions.ndim == 1:
            self.function_evaluations += 1
            return fitness_func(solutions)
        
        fitness_values = np.array([fitness_func(sol) for sol in solutions])
        self.function_evaluations += len(solutions)
        return fitness_values
    
    def _calculate_probability(self) -> np.ndarray:
        """Calculate selection probability based on fitness (roulette wheel)"""
        fit_values = 1.0 / (1.0 + self.fitness)
        probabilities = fit_values / np.sum(fit_values)
        return probabilities
    
    def _generate_neighbor(self, index: int) -> np.ndarray:
        """Generate a new solution in neighborhood of current solution"""
        neighbor = self.population[index].copy()
        
        dim_to_modify = self.rng.integers(0, self.config.dimension)
        
        partner_indices = np.delete(np.arange(self.config.colony_size), index)
        partner_idx = self.rng.choice(partner_indices)
        
        phi = self.rng.uniform(-1, 1)
        neighbor[dim_to_modify] += phi * (
            self.population[index, dim_to_modify] - 
            self.population[partner_idx, dim_to_modify]
        )
        
        neighbor = np.clip(neighbor, self.config.lower_bound, self.config.upper_bound)
        return neighbor
    
    def _employed_bee_phase(self, fitness_func: Callable[[np.ndarray], float]) -> None:
        """Employed bees exploit food sources"""
        for i in range(self.config.colony_size):
            neighbor = self._generate_neighbor(i)
            neighbor_fitness = self._evaluate_fitness(neighbor, fitness_func)
            
            if neighbor_fitness < self.fitness[i]:
                self.population[i] = neighbor
                self.fitness[i] = neighbor_fitness
                self.trials[i] = 0
            else:
                self.trials[i] += 1
                
    def _onlooker_bee_phase(self, fitness_func: Callable[[np.ndarray], float]) -> None:
        """Onlooker bees select sources based on probability"""
        probabilities = self._calculate_probability()
        
        for _ in range(self.config.colony_size):
            selected_idx = self.rng.choice(
                self.config.colony_size, 
                p=probabilities
            )
            
            neighbor = self._generate_neighbor(selected_idx)
            neighbor_fitness = self._evaluate_fitness(neighbor, fitness_func)
            
            if neighbor_fitness < self.fitness[selected_idx]:
                self.population[selected_idx] = neighbor
                self.fitness[selected_idx] = neighbor_fitness
                self.trials[selected_idx] = 0
            else:
                self.trials[selected_idx] += 1
                
    def _scout_bee_phase(self, fitness_func: Callable[[np.ndarray], float]) -> None:
        """Scout bees abandon exhausted sources and discover new ones"""
        exhausted_indices = np.where(self.trials >= self.current_trial_limit)[0]
        
        for idx in exhausted_indices:
            self.population[idx] = self.rng.uniform(
                self.config.lower_bound,
                self.config.upper_bound,
                size=self.config.dimension
            )
            self.fitness[idx] = self._evaluate_fitness(
                self.population[idx], fitness_func
            )
            self.trials[idx] = 0
            logger.debug(f"Scout bee replaced source {idx}")
            
    def _update_best(self) -> None:
        """Update global best solution"""
        min_idx = np.argmin(self.fitness)
        if self.fitness[min_idx] < self.best_fitness:
            self.best_fitness = self.fitness[min_idx]
            self.best_solution = self.population[min_idx].copy()
            
    def _adapt_trial_limit(self) -> None:
        """Adaptive trial limit mechanism based on stagnation detection"""
        if self.config.variant != ABCVariant.ADAPTIVE:
            return
            
        improvement = self._previous_best - self.best_fitness
        
        if improvement < self.config.stagnation_threshold:
            self._stagnation_counter += 1
            if self._stagnation_counter > 10:
                adjustment = int(self.config.trial_limit * 
                               self.config.adaptive_trial_adjustment)
                self.current_trial_limit = max(
                    10, 
                    self.current_trial_limit - adjustment
                )
                logger.debug(f"Reduced trial limit to {self.current_trial_limit}")
        else:
            self._stagnation_counter = 0
            self.current_trial_limit = min(
                self.config.trial_limit * 2,
                self.current_trial_limit + 5
            )
            
        self._previous_best = self.best_fitness
        
    def _save_checkpoint(self, iteration: int) -> None:
        """Save algorithm state for checkpointing"""
        if iteration % self.config.checkpoint_interval == 0:
            checkpoint = {
                "iteration": iteration,
                "best_fitness": float(self.best_fitness),
                "best_solution": self.best_solution.tolist(),
                "population": self.population.tolist(),
                "fitness": self.fitness.tolist(),
                "trials": self.trials.tolist(),
                "trial_limit": self.current_trial_limit
            }
            self.checkpoints.append(checkpoint)
            logger.debug(f"Checkpoint saved at iteration {iteration}")
            
    def restore_from_checkpoint(self, checkpoint: Dict) -> None:
        """Restore algorithm state from checkpoint"""
        self.population = np.array(checkpoint["population"])
        self.fitness = np.array(checkpoint["fitness"])
        self.trials = np.array(checkpoint["trials"])
        self.best_solution = np.array(checkpoint["best_solution"])
        self.best_fitness = checkpoint["best_fitness"]
        self.current_trial_limit = checkpoint.get("trial_limit", self.config.trial_limit)
        logger.info(f"Restored from checkpoint at iteration {checkpoint['iteration']}")

    # Backwards-compatible alias for older code/tests
    def restoreFromCheckpoint(self, checkpoint: Dict) -> None:
        """Alias for restore_from_checkpoint for backward compatibility."""
        self.restore_from_checkpoint(checkpoint)
        
    def optimize(self, fitness_func: Callable[[np.ndarray], float],
                 progress_callback: Optional[Callable[[int, float], None]] = None) -> ABCResult:
        """
        Run ABC optimization algorithm
        
        Args:
            fitness_func: Objective function to minimize
            progress_callback: Optional callback(iteration, best_fitness)
            
        Returns:
            ABCResult containing optimization results
        """
        import time
        start_time = time.perf_counter()
        
        self._initialize_population()
        
        self.fitness = self._evaluate_fitness(self.population, fitness_func)
        self._update_best()
        self.convergence_history.append(self.best_fitness)
        
        logger.info(f"Starting ABC optimization with {self.config.colony_size} bees, "
                   f"{self.config.max_iterations} iterations")
        
        for iteration in range(1, self.config.max_iterations + 1):
            self._employed_bee_phase(fitness_func)
            self._onlooker_bee_phase(fitness_func)
            self._scout_bee_phase(fitness_func)
            self._update_best()
            self._adapt_trial_limit()
            
            self.convergence_history.append(self.best_fitness)
            self._save_checkpoint(iteration)
            
            if progress_callback:
                progress_callback(iteration, self.best_fitness)
                
            if iteration % 100 == 0:
                logger.info(f"Iteration {iteration}: Best fitness = {self.best_fitness:.6e}")
                
        execution_time = (time.perf_counter() - start_time) * 1000
        
        result = ABCResult(
            best_solution=self.best_solution,
            best_fitness=self.best_fitness,
            convergence_history=self.convergence_history,
            iterations_completed=self.config.max_iterations,
            function_evaluations=self.function_evaluations,
            final_population=self.population,
            final_fitness=self.fitness,
            execution_time_ms=execution_time,
            checkpoints=self.checkpoints
        )
        
        logger.info(f"Optimization complete. Best fitness: {self.best_fitness:.6e}, "
                   f"Evaluations: {self.function_evaluations}, Time: {execution_time:.2f}ms")
        
        return result


def recommend_colony_size(dimension: int) -> int:
    """Recommend colony size based on problem dimension"""
    return max(20, int(2 * np.sqrt(dimension) * 10))


def create_abc_from_dict(config_dict: Dict[str, Any]) -> ABCAlgorithm:
    """Factory function to create ABC instance from dictionary"""
    variant = config_dict.get("variant", "standard")
    if isinstance(variant, str):
        variant = ABCVariant(variant)
    
    config = ABCConfig(
        colony_size=config_dict.get("colony_size", 50),
        max_iterations=config_dict.get("max_iterations", 1000),
        trial_limit=config_dict.get("trial_limit", 100),
        dimension=config_dict.get("dimension", 10),
        lower_bound=config_dict.get("lower_bound", -5.0),
        upper_bound=config_dict.get("upper_bound", 5.0),
        seed=config_dict.get("seed"),
        variant=variant,
        adaptive_trial_adjustment=config_dict.get("adaptive_trial_adjustment", 0.1),
        stagnation_threshold=config_dict.get("stagnation_threshold", 1e-10),
        checkpoint_interval=config_dict.get("checkpoint_interval", 50)
    )
    return ABCAlgorithm(config)
