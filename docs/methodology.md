# Experimental Methodology

## Research Objectives

1. Compare Python and C++ ABC implementations for correctness and performance
2. Evaluate adaptive trial limit mechanism effectiveness
3. Analyze algorithm behavior across benchmark functions and dimensions
4. Provide reproducible experimental framework

## Experimental Design

### Benchmark Functions

| Function | Type | Global Optimum | Bounds | Characteristics |
|----------|------|----------------|--------|-----------------|
| Rastrigin | Multimodal | f(0) = 0 | [-5.12, 5.12] | Many local minima |
| Ackley | Multimodal | f(0) = 0 | [-32.768, 32.768] | Flat outer region |
| Schwefel | Multimodal | f(420.97) ≈ 0 | [-500, 500] | Deceptive |
| Rosenbrock | Unimodal | f(1) = 0 | [-5, 10] | Narrow valley |
| Sphere | Unimodal | f(0) = 0 | [-5.12, 5.12] | Simple baseline |
| Griewank | Multimodal | f(0) = 0 | [-600, 600] | Product of cosines |

### Dimension Scaling

Dimensions tested: D ∈ {10, 30, 50}

Colony size scaling formula:
```
SN = max(20, 2 × √D × 10)
```

### Parameter Configuration

| Parameter | Value | Justification |
|-----------|-------|---------------|
| Colony Size | 50 | Standard literature value |
| Max Iterations | 1000 | Sufficient for convergence |
| Trial Limit | 100 | Balance exploration/exploitation |
| Runs per Config | 30 | Statistical significance |

### Reproducibility

- Fixed random seeds: base_seed + run_index
- Deterministic tie-breaking in selection
- Checkpointing every 50 iterations
- Identical algorithm logic in Python and C++

## Statistical Analysis

### Performance Metrics

1. **Best Fitness**: Final best solution quality
2. **Mean Fitness**: Average across runs
3. **Standard Deviation**: Solution quality variability
4. **Execution Time**: Computational efficiency

### Comparison Tests

#### Independent Samples t-test
For Python vs C++ comparison:
```
t = (μ₁ - μ₂) / √(s₁²/n₁ + s₂²/n₂)
```

#### Effect Size (Cohen's d)
```
d = (μ₁ - μ₂) / s_pooled
```

Interpretation:
- |d| < 0.2: Negligible
- |d| < 0.5: Small
- |d| < 0.8: Medium
- |d| ≥ 0.8: Large

#### Variance Homogeneity (Levene's Test)
Tests assumption of equal variances for t-test validity.

### Convergence Analysis

- Plot mean convergence ± standard deviation
- Fit exponential decay model: f(t) = a × e^(bt)
- Calculate convergence rate from fitted parameters

## Cross-Validation Protocol

### Python ↔ C++ Alignment

1. Use identical random seeds
2. Compare population states at checkpoints
3. Verify floating-point equality within ε = 1e-10

### Verification Steps

```python
# At iterations 1, 100, 500:
assert np.allclose(python_population, cpp_population, atol=1e-10)
assert np.isclose(python_best, cpp_best, atol=1e-10)
```

## Reporting Standards

### Tables
- Mean ± Standard Deviation format
- Bold best results
- Statistical significance markers (* p < 0.05, ** p < 0.01, *** p < 0.001)

### Figures
- Convergence plots with confidence bands
- Box plots for distribution comparison
- Heatmaps for dimension × function analysis

### Export Formats
- CSV for raw data
- JSON for structured results
- PDF for publication-ready figures

## Quality Control

### Code Quality
- PEP 8 compliance (Python)
- clang-format (C++)
- ESLint (JavaScript)

### Testing Coverage
- Target: 80%+ code coverage
- Unit tests for all core functions
- Integration tests for API endpoints
- Reproducibility tests

### Documentation
- Docstrings for all public functions
- Type annotations
- Inline comments for complex logic
