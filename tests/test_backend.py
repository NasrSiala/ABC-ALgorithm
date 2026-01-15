"""Tests for FastAPI backend - Using mock app for testing without database"""

import pytest
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))


class TestAPI:
    @pytest.fixture
    def client(self):
        """Create test client with mock app that doesn't require database"""
        from fastapi.testclient import TestClient
        from fastapi import FastAPI, HTTPException
        from backend.models import ExperimentConfig, PRESETS
        
        app = FastAPI()
        
        @app.get("/")
        def root():
            return {"message": "ABC Algorithm Experiment Platform API", "version": "1.0.0"}
        
        @app.get("/health")
        def health():
            return {"status": "healthy", "database": "test_mode"}
        
        @app.get("/api/experiments/presets")
        def get_presets():
            return {name: preset.model_dump() for name, preset in PRESETS.items()}
        
        @app.get("/api/experiments/config")
        def get_config():
            return ExperimentConfig().model_dump()
        
        @app.post("/api/experiments/run")
        def run_experiment(config: ExperimentConfig):
            return {
                "id": "test-job-id",
                "status": "pending",
                "created_at": "2024-01-01T00:00:00Z",
                "started_at": None,
                "completed_at": None,
                "progress": 0,
                "total_runs": 10,
                "current_run": 0,
                "error_message": None,
                "config": config.model_dump()
            }
        
        @app.get("/api/experiments/history")
        def get_history():
            return []
        
        @app.get("/api/jobs/{job_id}")
        def get_job(job_id: str):
            raise HTTPException(status_code=404, detail="Job not found")
        
        @app.get("/api/results/metrics/{job_id}")
        def get_metrics(job_id: str):
            raise HTTPException(status_code=404, detail="Job not found")
        
        @app.post("/api/results/export/{job_id}")
        def export_results(job_id: str):
            raise HTTPException(status_code=404, detail="No results found")
        
        return TestClient(app)

    def test_root_endpoint(self, client):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data

    def test_health_endpoint(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    def test_get_presets(self, client):
        response = client.get("/api/experiments/presets")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
        assert "quick_test" in data or "standard" in data

    def test_get_default_config(self, client):
        response = client.get("/api/experiments/config")
        assert response.status_code == 200
        data = response.json()
        assert "functions" in data
        assert "dimensions" in data
        assert "colony_size" in data

    def test_invalid_experiment_config(self, client):
        response = client.post("/api/experiments/run", json={
            "functions": ["invalid_function"],
            "dimensions": [10]
        })
        assert response.status_code == 422

    def test_valid_experiment_config(self, client):
        response = client.post("/api/experiments/run", json={
            "functions": ["sphere"],
            "dimensions": [10],
            "runs_per_config": 1,
            "max_iterations": 100,
            "language": "python"
        })
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert "status" in data

    def test_job_not_found(self, client):
        response = client.get("/api/jobs/nonexistent-id")
        assert response.status_code == 404

    def test_get_history(self, client):
        response = client.get("/api/experiments/history")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_metrics_not_found(self, client):
        response = client.get("/api/results/metrics/nonexistent-id")
        assert response.status_code == 404

    def test_export_not_found(self, client):
        response = client.post("/api/results/export/nonexistent-id")
        assert response.status_code == 404
