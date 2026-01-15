"""
Benchmark Functions for ABC Algorithm Testing
Vectorized implementations with configurable dimensions
"""

import numpy as np
from typing import Dict, Any, Callable, Tuple
from dataclasses import dataclass
from enum import Enum


class Modality(Enum):
    UNIMODAL = "unimodal"
    MULTIMODAL = "multimodal"


@dataclass
class FunctionProperties:
    """Properties of a benchmark function"""
    name: str
    dimension: int
    bounds: Tuple[float, float]
    global_optimum: float
    optimum_location: np.ndarray
    modality: Modality
    separable: bool
    description: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "dimension": self.dimension,
            "bounds": list(self.bounds),
            "global_optimum": self.global_optimum,
            "optimum_location": self.optimum_location.tolist(),
            "modality": self.modality.value,
            "separable": self.separable,
            "description": self.description
        }


class BenchmarkFunction:
    """Base class for benchmark functions"""
    
    def __init__(self, dimension: int = 10):
        self.dimension = dimension
        self._properties: FunctionProperties = None
        
    @property
    def properties(self) -> FunctionProperties:
        raise NotImplementedError
        
    @property
    def bounds(self) -> Tuple[float, float]:
        return self.properties.bounds
        
    def __call__(self, x: np.ndarray) -> float:
        raise NotImplementedError
        
    def evaluate_batch(self, X: np.ndarray) -> np.ndarray:
        """Evaluate function on batch of solutions"""
        return np.array([self(x) for x in X])


class Rastrigin(BenchmarkFunction):
    """
    Rastrigin Function
    f(x) = 10n + sum(x_i^2 - 10*cos(2*pi*x_i))
    Global minimum: f(0,...,0) = 0
    """
    
    def __init__(self, dimension: int = 10):
        super().__init__(dimension)
        self._properties = FunctionProperties(
            name="Rastrigin",
            dimension=dimension,
            bounds=(-5.12, 5.12),
            global_optimum=0.0,
            optimum_location=np.zeros(dimension),
            modality=Modality.MULTIMODAL,
            separable=True,
            description="Highly multimodal function with regularly distributed local minima"
        )
        
    @property
    def properties(self) -> FunctionProperties:
        return self._properties
        
    def __call__(self, x: np.ndarray) -> float:
        n = len(x)
        return 10 * n + np.sum(x**2 - 10 * np.cos(2 * np.pi * x))
    
    def evaluate_batch(self, X: np.ndarray) -> np.ndarray:
        """Vectorized batch evaluation"""
        n = X.shape[1]
        return 10 * n + np.sum(X**2 - 10 * np.cos(2 * np.pi * X), axis=1)


class Ackley(BenchmarkFunction):
    """
    Ackley Function
    Global minimum: f(0,...,0) = 0
    """
    
    def __init__(self, dimension: int = 10, a: float = 20.0, 
                 b: float = 0.2, c: float = 2 * np.pi):
        super().__init__(dimension)
        self.a = a
        self.b = b
        self.c = c
        self._properties = FunctionProperties(
            name="Ackley",
            dimension=dimension,
            bounds=(-32.768, 32.768),
            global_optimum=0.0,
            optimum_location=np.zeros(dimension),
            modality=Modality.MULTIMODAL,
            separable=False,
            description="Nearly flat outer region with large hole at center"
        )
        
    @property
    def properties(self) -> FunctionProperties:
        return self._properties
        
    def __call__(self, x: np.ndarray) -> float:
        n = len(x)
        sum1 = np.sum(x**2)
        sum2 = np.sum(np.cos(self.c * x))
        
        term1 = -self.a * np.exp(-self.b * np.sqrt(sum1 / n))
        term2 = -np.exp(sum2 / n)
        
        return term1 + term2 + self.a + np.e
    
    def evaluate_batch(self, X: np.ndarray) -> np.ndarray:
        """Vectorized batch evaluation"""
        n = X.shape[1]
        sum1 = np.sum(X**2, axis=1)
        sum2 = np.sum(np.cos(self.c * X), axis=1)
        
        term1 = -self.a * np.exp(-self.b * np.sqrt(sum1 / n))
        term2 = -np.exp(sum2 / n)
        
        return term1 + term2 + self.a + np.e


class Schwefel(BenchmarkFunction):
    """
    Schwefel Function
    Global minimum: f(420.9687,...,420.9687) = 0
    """
    
    def __init__(self, dimension: int = 10):
        super().__init__(dimension)
        self._properties = FunctionProperties(
            name="Schwefel",
            dimension=dimension,
            bounds=(-500.0, 500.0),
            global_optimum=0.0,
            optimum_location=np.full(dimension, 420.9687),
            modality=Modality.MULTIMODAL,
            separable=True,
            description="Deceptive function with global optimum far from next best local optima"
        )
        
    @property
    def properties(self) -> FunctionProperties:
        return self._properties
        
    def __call__(self, x: np.ndarray) -> float:
        n = len(x)
        return 418.9829 * n - np.sum(x * np.sin(np.sqrt(np.abs(x))))
    
    def evaluate_batch(self, X: np.ndarray) -> np.ndarray:
        """Vectorized batch evaluation"""
        n = X.shape[1]
        return 418.9829 * n - np.sum(X * np.sin(np.sqrt(np.abs(X))), axis=1)


class Rosenbrock(BenchmarkFunction):
    """
    Rosenbrock Function (Banana function)
    Global minimum: f(1,...,1) = 0
    """
    
    def __init__(self, dimension: int = 10):
        super().__init__(dimension)
        self._properties = FunctionProperties(
            name="Rosenbrock",
            dimension=dimension,
            bounds=(-5.0, 10.0),
            global_optimum=0.0,
            optimum_location=np.ones(dimension),
            modality=Modality.UNIMODAL,
            separable=False,
            description="Valley-shaped function, easy to find valley but hard to converge to optimum"
        )
        
    @property
    def properties(self) -> FunctionProperties:
        return self._properties
        
    def __call__(self, x: np.ndarray) -> float:
        return np.sum(100 * (x[1:] - x[:-1]**2)**2 + (1 - x[:-1])**2)
    
    def evaluate_batch(self, X: np.ndarray) -> np.ndarray:
        """Vectorized batch evaluation"""
        return np.sum(100 * (X[:, 1:] - X[:, :-1]**2)**2 + (1 - X[:, :-1])**2, axis=1)


class Sphere(BenchmarkFunction):
    """
    Sphere Function (Simple unimodal)
    Global minimum: f(0,...,0) = 0
    """
    
    def __init__(self, dimension: int = 10):
        super().__init__(dimension)
        self._properties = FunctionProperties(
            name="Sphere",
            dimension=dimension,
            bounds=(-5.12, 5.12),
            global_optimum=0.0,
            optimum_location=np.zeros(dimension),
            modality=Modality.UNIMODAL,
            separable=True,
            description="Simple convex function for algorithm validation"
        )
        
    @property
    def properties(self) -> FunctionProperties:
        return self._properties
        
    def __call__(self, x: np.ndarray) -> float:
        return np.sum(x**2)
    
    def evaluate_batch(self, X: np.ndarray) -> np.ndarray:
        """Vectorized batch evaluation"""
        return np.sum(X**2, axis=1)


class Griewank(BenchmarkFunction):
    """
    Griewank Function
    Global minimum: f(0,...,0) = 0
    """
    
    def __init__(self, dimension: int = 10):
        super().__init__(dimension)
        self._properties = FunctionProperties(
            name="Griewank",
            dimension=dimension,
            bounds=(-600.0, 600.0),
            global_optimum=0.0,
            optimum_location=np.zeros(dimension),
            modality=Modality.MULTIMODAL,
            separable=False,
            description="Function with many widespread local minima, regularly distributed"
        )
        
    @property
    def properties(self) -> FunctionProperties:
        return self._properties
        
    def __call__(self, x: np.ndarray) -> float:
        sum_sq = np.sum(x**2) / 4000
        prod_cos = np.prod(np.cos(x / np.sqrt(np.arange(1, len(x) + 1))))
        return sum_sq - prod_cos + 1
    
    def evaluate_batch(self, X: np.ndarray) -> np.ndarray:
        """Vectorized batch evaluation"""
        sum_sq = np.sum(X**2, axis=1) / 4000
        indices = np.sqrt(np.arange(1, X.shape[1] + 1))
        prod_cos = np.prod(np.cos(X / indices), axis=1)
        return sum_sq - prod_cos + 1


BENCHMARK_FUNCTIONS: Dict[str, type] = {
    "rastrigin": Rastrigin,
    "ackley": Ackley,
    "schwefel": Schwefel,
    "rosenbrock": Rosenbrock,
    "sphere": Sphere,
    "griewank": Griewank
}


def get_benchmark_function(name: str, dimension: int = 10) -> BenchmarkFunction:
    """Factory function to get benchmark function by name"""
    name_lower = name.lower()
    if name_lower not in BENCHMARK_FUNCTIONS:
        raise ValueError(f"Unknown benchmark function: {name}. "
                        f"Available: {list(BENCHMARK_FUNCTIONS.keys())}")
    return BENCHMARK_FUNCTIONS[name_lower](dimension)


def get_all_functions(dimension: int = 10) -> Dict[str, BenchmarkFunction]:
    """Get all benchmark functions with specified dimension"""
    return {name: cls(dimension) for name, cls in BENCHMARK_FUNCTIONS.items()}


def validate_against_known_optimum(func: BenchmarkFunction, 
                                   tolerance: float = 1e-6) -> bool:
    """Validate function implementation against known optimum"""
    optimum_value = func(func.properties.optimum_location)
    expected = func.properties.global_optimum
    return np.abs(optimum_value - expected) < tolerance
