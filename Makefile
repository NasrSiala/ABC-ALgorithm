.PHONY: all build test run clean docker-build docker-run help

help:
	@echo "ABC Algorithm Platform"
	@echo ""
	@echo "Usage:"
	@echo "  make build       - Build C++ library"
	@echo "  make test        - Run all tests"
	@echo "  make run         - Start development servers"
	@echo "  make docker-build - Build Docker images"
	@echo "  make docker-run  - Run with Docker Compose"
	@echo "  make clean       - Clean build artifacts"

all: build

build:
	cd cpp && mkdir -p build && cd build && cmake .. -DCMAKE_BUILD_TYPE=Release && cmake --build .

test:
	cd python && python -m pytest tests/ -v
	cd tests && python -m pytest . -v

run-backend:
	cd backend && uvicorn app:app --reload --port 8000

run-frontend:
	cd frontend && npm run dev

run: 
	@echo "Start backend and frontend in separate terminals:"
	@echo "  Terminal 1: make run-backend"
	@echo "  Terminal 2: make run-frontend"

docker-build:
	docker-compose build

docker-run:
	docker-compose up

docker-down:
	docker-compose down

clean:
	rm -rf cpp/build
	rm -rf python/__pycache__
	rm -rf backend/__pycache__
	rm -rf results/*
	rm -rf frontend/node_modules
	rm -rf .pytest_cache
	find . -name "*.pyc" -delete
	find . -name "__pycache__" -type d -delete

install-python:
	pip install -r python/requirements.txt
	pip install -r backend/requirements.txt

install-frontend:
	cd frontend && npm install

install: install-python install-frontend build
	@echo "Installation complete!"
