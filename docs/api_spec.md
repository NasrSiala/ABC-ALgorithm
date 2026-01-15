# API Specification

## Base URL
```
http://localhost:8000/api
```

## Authentication
Currently no authentication required. Rate limiting ready for future implementation.

## Endpoints

### Experiments

#### POST /experiments/run
Start a new experiment.

**Request Body:**
```json
{
  "functions": ["rastrigin", "ackley"],
  "dimensions": [10, 30],
  "runs_per_config": 30,
  "colony_size": 50,
  "max_iterations": 1000,
  "trial_limit": 100,
  "variant": "standard",
  "language": "both",
  "base_seed": 42,
  "save_convergence": true
}
```

**Response:**
```json
{
  "id": "uuid-string",
  "status": "pending",
  "created_at": "2024-01-01T00:00:00Z",
  "progress": 0,
  "total_runs": 120,
  "config": {...}
}
```

#### GET /experiments/presets
Get available experiment presets.

**Response:**
```json
{
  "quick_test": {
    "name": "Quick Test",
    "description": "Fast test with minimal runs",
    "config": {...}
  },
  "standard": {...}
}
```

#### GET /experiments/history
Get experiment history.

**Query Parameters:**
- `limit` (int): Max results (default: 20)
- `offset` (int): Pagination offset
- `status` (string): Filter by status

**Response:**
```json
[
  {
    "id": "uuid",
    "status": "completed",
    "created_at": "...",
    "progress": 100,
    "total_runs": 120
  }
]
```

#### GET /experiments/{job_id}
Get experiment details.

**Response:**
```json
{
  "id": "uuid",
  "status": "completed",
  "created_at": "...",
  "started_at": "...",
  "completed_at": "...",
  "progress": 100,
  "total_runs": 120,
  "current_run": 120,
  "config": {...}
}
```

### Results

#### GET /results/metrics/{job_id}
Get aggregated metrics.

**Response:**
```json
[
  {
    "function_name": "rastrigin",
    "dimension": 10,
    "variant": "standard",
    "language": "python",
    "num_runs": 30,
    "best_fitness_mean": 1.234e-5,
    "best_fitness_std": 5.678e-6,
    "best_fitness_min": 1.0e-6,
    "best_fitness_max": 5.0e-5,
    "time_mean_ms": 150.5,
    "time_std_ms": 10.2
  }
]
```

#### GET /results/convergence/{job_id}
Get convergence data.

**Query Parameters:**
- `function_name` (string): Filter by function
- `dimension` (int): Filter by dimension

**Response:**
```json
[
  {
    "function_name": "rastrigin",
    "dimension": 10,
    "language": "python",
    "variant": "standard",
    "iterations": [0, 10, 20, ...],
    "mean_fitness": [100.5, 50.2, 25.1, ...],
    "std_fitness": [10.5, 5.2, 2.1, ...]
  }
]
```

#### GET /results/comparison/{job_id}
Get Python vs C++ comparison.

**Response:**
```json
[
  {
    "function_name": "rastrigin",
    "dimension": 10,
    "python_mean": 1.234e-5,
    "python_std": 5.678e-6,
    "cpp_mean": 1.234e-5,
    "cpp_std": 5.678e-6,
    "t_statistic": 0.123,
    "p_value": 0.902,
    "cohens_d": 0.01,
    "significant": false
  }
]
```

#### POST /results/export/{job_id}
Export results.

**Query Parameters:**
- `format` (string): "json" or "csv"

**Response:** File download

### Jobs

#### GET /jobs/{job_id}
Get job status with progress.

**Response:**
```json
{
  "id": "uuid",
  "status": "running",
  "progress": 45.5,
  "current_run": 55,
  "total_runs": 120,
  "elapsed_time": 125.5,
  "estimated_remaining": 152.3
}
```

#### DELETE /jobs/{job_id}
Cancel a running job.

**Response:**
```json
{
  "message": "Job cancelled",
  "id": "uuid"
}
```

### WebSocket

#### WS /ws/jobs/{job_id}
Real-time job progress updates.

**Messages:**
```json
{
  "type": "progress",
  "iteration": 500,
  "best_fitness": 1.234e-5,
  "current_run": 15,
  "total_runs": 120
}
```

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid configuration: ..."
}
```

### 404 Not Found
```json
{
  "detail": "Job not found"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "functions"],
      "msg": "Invalid function name",
      "type": "value_error"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

## Example cURL Commands

```bash
# Start experiment
curl -X POST http://localhost:8000/api/experiments/run \
  -H "Content-Type: application/json" \
  -d '{"functions": ["sphere"], "dimensions": [10], "runs_per_config": 5}'

# Get job status
curl http://localhost:8000/api/jobs/{job_id}

# Get metrics
curl http://localhost:8000/api/results/metrics/{job_id}

# Export results
curl -X POST http://localhost:8000/api/results/export/{job_id}?format=csv -o results.csv
```
