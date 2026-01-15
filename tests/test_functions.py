"""Unit tests for benchmark functions"""

import pytest
import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "python"))

from python.src.benchmark_functions import (
    Rastrigin, Ackley, Schwefel, Rosenbrock, Sphere, Griewank,
    get_benchmark_function, validate_against_known_optimum
)


class TestBenchmarkFunctions:
    def test_rastrigin_optimum(self, rastrigin):
        optimum = np.zeros(10)
        value = rastrigin(optimum)
        assert np.isclose(value, 0.0, atol=1e-10)

    def test_ackley_optimum(self, ackley):
        optimum = np.zeros(10)
        value = ackley(optimum)
        assert np.isclose(value, 0.0, atol=1e-10)

    def test_schwefel_optimum(self, schwefel):
        optimum = np.full(10, 420.9687)
        value = schwefel(optimum)
        assert np.abs(value) < 1.0

    def test_rosenbrock_optimum(self, rosenbrock):
        optimum = np.ones(10)
        value = rosenbrock(optimum)
        assert np.isclose(value, 0.0, atol=1e-10)

    def test_sphere_optimum(self, sphere):
        optimum = np.zeros(10)
        value = sphere(optimum)
        assert np.isclose(value, 0.0, atol=1e-10)

    def test_griewank_optimum(self):
        griewank = Griewank(10)
        optimum = np.zeros(10)
        value = griewank(optimum)
        assert np.isclose(value, 0.0, atol=1e-10)

    def test_function_properties(self, all_functions):
        for name, func in all_functions.items():
            props = func.properties
            assert props.name.lower() == name
            assert props.dimension == 10
            assert len(props.bounds) == 2
            assert props.bounds[0] < props.bounds[1]

    def test_batch_evaluation(self, sphere):
        X = np.random.uniform(-5, 5, size=(100, 10))
        batch_result = sphere.evaluate_batch(X)
        single_results = np.array([sphere(x) for x in X])
        np.testing.assert_array_almost_equal(batch_result, single_results)

    def test_get_benchmark_function(self):
        for name in ["rastrigin", "ackley", "schwefel", "rosenbrock", "sphere", "griewank"]:
            func = get_benchmark_function(name, 10)
            assert func is not None
            assert func.properties.dimension == 10

    def test_invalid_function_name(self):
        with pytest.raises(ValueError):
            get_benchmark_function("invalid_function", 10)

    def test_validate_against_known_optimum(self, all_functions):
        for name, func in all_functions.items():
            if name != "schwefel":
                assert validate_against_known_optimum(func, tolerance=1e-6)

    def test_function_bounds(self, rastrigin):
        bounds = rastrigin.bounds
        assert bounds == (-5.12, 5.12)

    def test_different_dimensions(self):
        for dim in [2, 5, 10, 20, 50]:
            func = Rastrigin(dim)
            assert func.properties.dimension == dim
            x = np.zeros(dim)
            assert np.isclose(func(x), 0.0)
