# ABC Algorithm Experiment Platform

Comprehensive study and comparison of Artificial Bee Colony (ABC) algorithm implementations in Python and C++, with interactive web platform for experimentation and analysis.

## Features

- **Dual Implementation**: Python (NumPy-based) and C++ (OpenMP parallelized)
- **Benchmark Suite**: Rastrigin, Ackley, Schwefel, Rosenbrock, Sphere, Griewank
- **Adaptive Mechanism**: Dynamic trial limit adjustment based on stagnation detection
- **Web Platform**: React frontend with real-time progress tracking
- **Statistical Analysis**: t-tests, effect sizes, convergence analysis
- **Docker Support**: Single-command deployment

## Quick Start

### Using Docker (Recommended)

```bash
docker-compose up
```

Access:
- Frontend: http://localhost:5173
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Local Development

#### Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
uvicorn app:app --reload
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

#### C++ Build
```bash
cd cpp
mkdir build && cd build
cmake .. -DCMAKE_BUILD_TYPE=Release
cmake --build .
```

## Project Structure

```
Projet_IA_Algorithme_ABC/
├── python/              # Python ABC implementation
│   └── src/
│       ├── abc_algorithm.py
│       ├── benchmark_functions.py
│       ├── runner.py
│       └── visualizer.py
├── cpp/                 # C++ ABC implementation
│   ├── include/
│   └── src/
├── backend/             # FastAPI backend
│   ├── routes/
│   └── services/
├── frontend/            # React frontend
│   └── src/
├── config/              # Configuration files
├── tests/               # Test suite
└── docs/                # Documentation
```

## Running Experiments

### Via Web UI
1. Navigate to http://localhost:5173
2. Click "Run Experiment"
3. Select functions, dimensions, and parameters
4. Monitor progress in real-time
5. View results with convergence plots and comparisons

### Via CLI (Python)
```python
from python.src.runner import ExperimentRunner, ExperimentConfig

config = ExperimentConfig(
    functions=["rastrigin", "ackley"],
    dimensions=[10, 30],
    runs_per_config=30
)

runner = ExperimentRunner(config)
runner.run()
runner.aggregate_results()
runner.save_results()
```

### Via CLI (C++)
```bash
./cpp/build/abc_cli --function rastrigin --dimension 10 --iterations 1000 --json
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/experiments/run | Start new experiment |
| GET | /api/experiments/history | Get experiment history |
| GET | /api/experiments/{id} | Get experiment details |
| GET | /api/results/metrics/{id} | Get aggregated metrics |
| GET | /api/results/convergence/{id} | Get convergence data |
| GET | /api/results/comparison/{id} | Get Python vs C++ comparison |
| POST | /api/results/export/{id} | Export results (JSON/CSV) |

## Configuration

Edit `config/parameters.yaml` for algorithm parameters:

```yaml
default:
  colony_size: 50
  max_iterations: 1000
  trial_limit: 100
```

## Testing

```bash
# Python tests
cd python && pytest tests/ -v

# API tests
pytest tests/test_backend.py -v
```

## License

MIT License
