# Installation Guide

## System Requirements

- Python 3.10+
- Node.js 18+
- C++17 compatible compiler (GCC 8+, Clang 7+, MSVC 2019+)
- CMake 3.16+
- PostgreSQL 14+ (optional, for production)
- Redis 6+ (optional, for async processing)

## Quick Install (Development)

### Windows

```powershell
# Clone repository
git clone <repository-url>
cd Projet_IA_Algorithme_ABC

# Python setup
python -m venv venv
.\venv\Scripts\Activate
pip install -r python\requirements.txt
pip install -r backend\requirements.txt

# Frontend setup
cd frontend
npm install
cd ..

# C++ build
cd cpp
mkdir build
cd build
cmake .. -DCMAKE_BUILD_TYPE=Release
cmake --build . --config Release
cd ..\..

# Start backend
uvicorn backend.app:app --reload

# In another terminal, start frontend
cd frontend
npm run dev
```

### Linux/macOS

```bash
# Clone repository
git clone <repository-url>
cd Projet_IA_Algorithme_ABC

# Python setup
python3 -m venv venv
source venv/bin/activate
pip install -r python/requirements.txt
pip install -r backend/requirements.txt

# Frontend setup
cd frontend && npm install && cd ..

# C++ build
cd cpp && mkdir -p build && cd build
cmake .. -DCMAKE_BUILD_TYPE=Release
make -j$(nproc)
cd ../..

# Start servers
make run-backend  # Terminal 1
make run-frontend # Terminal 2
```

## Docker Install (Recommended)

```bash
# Build and run all services
docker-compose up --build

# Or run in background
docker-compose up -d
```

## Database Setup

### PostgreSQL (Production)

```bash
# Create database
createdb abc_experiments

# Or with Docker
docker run -d --name abc-postgres \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=abc_experiments \
  -p 5432:5432 \
  postgres:15

# Set environment variable
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/abc_experiments
```

### SQLite (Development)

For quick development, modify `backend/config.py`:
```python
DATABASE_URL = "sqlite:///./abc_experiments.db"
```

## Redis Setup (Optional)

```bash
# With Docker
docker run -d --name abc-redis -p 6379:6379 redis:7

# Or install locally
# Ubuntu: sudo apt install redis-server
# macOS: brew install redis
```

## Environment Variables

Create `.env` file:
```bash
cp .env.example .env
# Edit .env with your settings
```

## Verification

```bash
# Test Python installation
python -c "from python.src import ABCAlgorithm; print('Python OK')"

# Test C++ build
./cpp/build/abc_cli --help

# Test backend
curl http://localhost:8000/health

# Test frontend
# Open http://localhost:5173 in browser
```

## Troubleshooting

### Python import errors
```bash
export PYTHONPATH=$PWD:$PYTHONPATH
```

### C++ OpenMP not found
```bash
# Ubuntu
sudo apt install libomp-dev

# macOS
brew install libomp
```

### Database connection errors
Ensure PostgreSQL is running and credentials are correct in `.env`

### Frontend build errors
```bash
rm -rf frontend/node_modules
cd frontend && npm install
```
