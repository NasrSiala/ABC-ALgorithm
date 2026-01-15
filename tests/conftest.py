"""Pytest configuration and fixtures"""

import pytest
import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "python"))

from python.src.abc_algorithm import ABCAlgorithm, ABCConfig, ABCVariant
from python.src.benchmark_functions import (
    Rastrigin, Ackley, Schwefel, Rosenbrock, Sphere, Griewank
)


@pytest.fixture
def default_config():
    return ABCConfig(
        colony_size=20,
        max_iterations=100,
        trial_limit=50,
        dimension=10,
        lower_bound=-5.0,
        upper_bound=5.0,
        seed=42
    )


@pytest.fixture
def adaptive_config():
    return ABCConfig(
        colony_size=20,
        max_iterations=100,
        trial_limit=50,
        dimension=10,
        lower_bound=-5.0,
        upper_bound=5.0,
        seed=42,
        variant=ABCVariant.ADAPTIVE
    )


@pytest.fixture
def abc_instance(default_config):
    return ABCAlgorithm(default_config)


@pytest.fixture
def rastrigin():
    return Rastrigin(dimension=10)


@pytest.fixture
def ackley():
    return Ackley(dimension=10)


@pytest.fixture
def schwefel():
    return Schwefel(dimension=10)


@pytest.fixture
def rosenbrock():
    return Rosenbrock(dimension=10)


@pytest.fixture
def sphere():
    return Sphere(dimension=10)


@pytest.fixture
def all_functions():
    return {
        "rastrigin": Rastrigin(10),
        "ackley": Ackley(10),
        "schwefel": Schwefel(10),
        "rosenbrock": Rosenbrock(10),
        "sphere": Sphere(10),
        "griewank": Griewank(10)
    }


@pytest.fixture
def test_configs():
    """Generate test configurations"""
    return [
        {"function": "sphere", "dimension": 5, "iterations": 50},
        {"function": "rastrigin", "dimension": 10, "iterations": 100},
    ]
