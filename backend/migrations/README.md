# Database Migrations

This directory contains Alembic database migrations for the ABC Experiment Platform.

## Running Migrations

### Apply all pending migrations
```bash
cd backend
alembic upgrade head
```

### Rollback one migration
```bash
alembic downgrade -1
```

### View migration history
```bash
alembic history
```

### View current revision
```bash
alembic current
```

## Creating New Migrations

### Auto-generate migration from model changes
```bash
alembic revision --autogenerate -m "description of changes"
```

### Create empty migration
```bash
alembic revision -m "description of changes"
```

## Migration Best Practices

1. **Always review auto-generated migrations** - Alembic might miss some changes or generate incorrect code
2. **Test migrations on a development database first**
3. **Write both upgrade() and downgrade()** - Make migrations reversible
4. **Never edit applied migrations** - Create a new migration instead
5. **Keep migrations small and focused** - One logical change per migration
6. **Add indexes for frequently queried columns**
7. **Use transactions** - Migrations run in a transaction by default

## Current Schema

### Tables

#### jobs
- Primary key: `id` (String/UUID)
- Tracks experiment job status and progress
- Indexes: `status`, `created_at`, composite `(status, created_at)`

#### experiment_results
- Primary key: `id` (Integer, auto-increment)
- Stores individual experiment run results
- Indexes: `job_id`, `function_name`, composite `(job_id, function_name, dimension)`

#### convergence_history
- Primary key: `id` (Integer, auto-increment)
- Stores convergence history for each run
- Indexes: `job_id`, composite `(job_id, function_name, dimension, language, run_index)`

## Performance Notes

- Composite indexes are created for common query patterns
- Index on `(status, created_at)` for efficient history queries with filtering
- Index on `(job_id, function_name, dimension)` for aggregation queries
- Convergence history uses composite index to speed up chart data retrieval
