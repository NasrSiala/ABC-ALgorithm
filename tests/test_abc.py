"""Unit tests for ABC algorithm"""

import pytest
import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "python"))

from python.src.abc_algorithm import ABCAlgorithm, ABCConfig, ABCVariant


class TestABCAlgorithm:
    def test_initialization(self, default_config):
        abc = ABCAlgorithm(default_config)
        assert abc.config.colony_size == 20
        assert abc.config.dimension == 10
        assert abc.best_fitness == np.inf

    def test_population_initialization(self, abc_instance, sphere):
        abc_instance._initialize_population()
        assert abc_instance.population.shape == (20, 10)
        assert np.all(abc_instance.population >= -5.0)
        assert np.all(abc_instance.population <= 5.0)

    def test_neighbor_generation(self, abc_instance, sphere):
        abc_instance._initialize_population()
        neighbor = abc_instance._generate_neighbor(0)
        assert len(neighbor) == 10
        assert np.all(neighbor >= -5.0)
        assert np.all(neighbor <= 5.0)

    def test_probability_calculation(self, abc_instance, sphere):
        abc_instance._initialize_population()
        abc_instance.fitness = abc_instance._evaluate_fitness(
            abc_instance.population, sphere
        )
        probs = abc_instance._calculate_probability()
        assert len(probs) == 20
        assert np.isclose(np.sum(probs), 1.0)
        assert np.all(probs >= 0)

    def test_optimization_sphere(self, default_config, sphere):
        abc = ABCAlgorithm(default_config)
        result = abc.optimize(sphere)
        assert result.best_fitness < 100
        assert len(result.convergence_history) == 101
        assert result.iterations_completed == 100

    def test_optimization_rastrigin(self, default_config, rastrigin):
        config = ABCConfig(
            colony_size=30,
            max_iterations=200,
            trial_limit=100,
            dimension=10,
            lower_bound=-5.12,
            upper_bound=5.12,
            seed=42
        )
        abc = ABCAlgorithm(config)
        result = abc.optimize(rastrigin)
        assert result.best_fitness < 50
        assert result.function_evaluations > 0

    def test_adaptive_variant(self, adaptive_config, sphere):
        abc = ABCAlgorithm(adaptive_config)
        result = abc.optimize(sphere)
        assert result.best_fitness < 100

    def test_reproducibility(self, default_config, sphere):
        abc1 = ABCAlgorithm(default_config)
        result1 = abc1.optimize(sphere)

        abc2 = ABCAlgorithm(default_config)
        result2 = abc2.optimize(sphere)

        assert result1.best_fitness == result2.best_fitness
        np.testing.assert_array_equal(result1.best_solution, result2.best_solution)

    def test_convergence_decreasing(self, default_config, sphere):
        abc = ABCAlgorithm(default_config)
        result = abc.optimize(sphere)
        
        for i in range(1, len(result.convergence_history)):
            assert result.convergence_history[i] <= result.convergence_history[i-1]

    def test_checkpoint_saving(self, default_config, sphere):
        config = ABCConfig(**{**default_config.__dict__, 'checkpoint_interval': 10})
        abc = ABCAlgorithm(config)
        result = abc.optimize(sphere)
        assert len(abc.checkpoints) > 0

    def test_progress_callback(self, default_config, sphere):
        iterations_seen = []
        
        def callback(iteration, best_fitness):
            iterations_seen.append(iteration)
        
        abc = ABCAlgorithm(default_config)
        abc.optimize(sphere, progress_callback=callback)
        
        assert len(iterations_seen) == 100
        assert iterations_seen[-1] == 100
