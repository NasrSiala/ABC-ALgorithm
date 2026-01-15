"""Tests for reproducibility and determinism"""

import pytest
import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "python"))

from python.src.abc_algorithm import ABCAlgorithm, ABCConfig
from python.src.benchmark_functions import Rastrigin, Sphere


class TestReproducibility:
    def test_same_seed_same_result(self):
        """Same seed should produce identical results"""
        config = ABCConfig(
            colony_size=20,
            max_iterations=50,
            dimension=10,
            seed=12345
        )
        
        sphere = Sphere(10)
        
        abc1 = ABCAlgorithm(config)
        result1 = abc1.optimize(sphere)
        
        abc2 = ABCAlgorithm(config)
        result2 = abc2.optimize(sphere)
        
        assert result1.best_fitness == result2.best_fitness
        np.testing.assert_array_equal(result1.best_solution, result2.best_solution)
        np.testing.assert_array_equal(
            result1.convergence_history, 
            result2.convergence_history
        )

    def test_different_seed_different_result(self):
        """Different seeds should produce different results"""
        sphere = Sphere(10)
        
        config1 = ABCConfig(colony_size=20, max_iterations=50, dimension=10, seed=111)
        config2 = ABCConfig(colony_size=20, max_iterations=50, dimension=10, seed=222)
        
        abc1 = ABCAlgorithm(config1)
        result1 = abc1.optimize(sphere)
        
        abc2 = ABCAlgorithm(config2)
        result2 = abc2.optimize(sphere)
        
        assert not np.array_equal(result1.best_solution, result2.best_solution)

    def test_convergence_history_length(self):
        """Convergence history should have consistent length"""
        config = ABCConfig(colony_size=20, max_iterations=100, dimension=10, seed=42)
        sphere = Sphere(10)
        
        abc = ABCAlgorithm(config)
        result = abc.optimize(sphere)
        
        assert len(result.convergence_history) == 101

    def test_multiple_runs_same_config(self):
        """Multiple runs with same config should be identical"""
        config = ABCConfig(
            colony_size=30,
            max_iterations=100,
            dimension=10,
            seed=99999
        )
        rastrigin = Rastrigin(10)
        
        results = []
        for _ in range(3):
            abc = ABCAlgorithm(config)
            result = abc.optimize(rastrigin)
            results.append(result)
        
        for i in range(1, len(results)):
            assert results[0].best_fitness == results[i].best_fitness
            np.testing.assert_array_equal(
                results[0].best_solution,
                results[i].best_solution
            )

    def test_checkpoint_restoration(self):
        """Restoring from checkpoint should give consistent results"""
        config = ABCConfig(
            colony_size=20,
            max_iterations=100,
            dimension=10,
            seed=42,
            checkpoint_interval=20
        )
        sphere = Sphere(10)
        
        abc = ABCAlgorithm(config)
        result = abc.optimize(sphere)
        
        if abc.checkpoints:
            checkpoint = abc.checkpoints[0]
            abc2 = ABCAlgorithm(config)
            abc2.restoreFromCheckpoint(checkpoint)
            
            assert abc2.best_fitness == checkpoint["best_fitness"]

    def test_floating_point_consistency(self):
        """Test floating point operations are consistent"""
        config = ABCConfig(colony_size=20, max_iterations=50, dimension=10, seed=42)
        sphere = Sphere(10)
        
        results = []
        for _ in range(5):
            abc = ABCAlgorithm(config)
            result = abc.optimize(sphere)
            results.append(result.best_fitness)
        
        for i in range(1, len(results)):
            assert results[0] == results[i]
