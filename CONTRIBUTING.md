# Contributing Guide

## Development Workflow

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make changes
4. Run tests: `make test`
5. Commit with descriptive message
6. Push and create Pull Request

## Code Style

### Python
- Follow PEP 8
- Use type hints
- Docstrings for all public functions
- Maximum line length: 100 characters

```python
def example_function(param: str, count: int = 10) -> List[str]:
    """
    Brief description.
    
    Args:
        param: Description of param
        count: Description of count
        
    Returns:
        Description of return value
    """
    pass
```

### C++
- Use clang-format with project config
- C++17 standard
- Meaningful variable names
- Comments for complex logic

```cpp
/**
 * @brief Brief description
 * @param param Description
 * @return Description
 */
double exampleFunction(const std::vector<double>& param);
```

### JavaScript/React
- ESLint configuration
- Functional components with hooks
- PropTypes or TypeScript for type safety

## Testing Requirements

- All new features must have tests
- Maintain 80%+ code coverage
- Tests must pass before merge

```bash
# Run all tests
make test

# Run specific test file
pytest tests/test_abc.py -v

# Run with coverage
pytest --cov=python/src --cov-report=html
```

## Pull Request Process

1. Update documentation if needed
2. Add tests for new functionality
3. Ensure CI passes
4. Request review from maintainers
5. Address review comments
6. Squash commits before merge

## Commit Messages

Format: `type(scope): description`

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `test`: Tests
- `refactor`: Code refactoring
- `perf`: Performance improvement

Examples:
```
feat(abc): add adaptive trial limit mechanism
fix(frontend): resolve convergence plot rendering issue
docs(api): update endpoint documentation
```

## Issue Reporting

Include:
- Clear description
- Steps to reproduce
- Expected vs actual behavior
- Environment details
- Error messages/logs
