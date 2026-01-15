"""Tests for input validation"""

import pytest
from fastapi.testclient import TestClient
from fastapi import FastAPI
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.models import ExperimentConfig


@pytest.fixture
def client():
    """Create test client with validation endpoints"""
    from fastapi import HTTPException
    
    app = FastAPI()
    
    @app.post("/api/experiments/run")
    def run_experiment(config: ExperimentConfig):
        return {"id": "test-id", "status": "pending", "config": config.model_dump()}
    
    @app.get("/api/experiments/{job_id}")
    def get_experiment(job_id: str):
        import uuid
        try:
            uuid.UUID(job_id)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid job ID format")
        return {"id": job_id, "status": "completed"}
    
    return TestClient(app)


class TestExperimentConfigValidation:
    """Test experiment configuration validation"""
    
    def test_valid_config(self, client):
        """Test that valid config is accepted"""
        response = client.post("/api/experiments/run", json={
            "functions": ["sphere", "rastrigin"],
            "dimensions": [10, 30],
            "runs_per_config": 10,
            "colony_size": 50,
            "max_iterations": 1000,
            "trial_limit": 100,
            "variant": "standard",
            "language": "python"
        })
        assert response.status_code == 200
    
    def test_invalid_function_name(self, client):
        """Test that invalid function name is rejected"""
        response = client.post("/api/experiments/run", json={
            "functions": ["invalid_function"],
            "dimensions": [10]
        })
        assert response.status_code == 422
    
    def test_invalid_dimension_too_low(self, client):
        """Test that dimension below 2 is rejected"""
        response = client.post("/api/experiments/run", json={
            "functions": ["sphere"],
            "dimensions": [1]
        })
        assert response.status_code == 422
    
    def test_invalid_dimension_too_high(self, client):
        """Test that dimension above 100 is rejected"""
        response = client.post("/api/experiments/run", json={
            "functions": ["sphere"],
            "dimensions": [101]
        })
        assert response.status_code == 422
    
    def test_invalid_runs_per_config_too_low(self, client):
        """Test that runs_per_config below 1 is rejected"""
        response = client.post("/api/experiments/run", json={
            "functions": ["sphere"],
            "dimensions": [10],
            "runs_per_config": 0
        })
        assert response.status_code == 422
    
    def test_invalid_runs_per_config_too_high(self, client):
        """Test that runs_per_config above 100 is rejected"""
        response = client.post("/api/experiments/run", json={
            "functions": ["sphere"],
            "dimensions": [10],
            "runs_per_config": 101
        })
        assert response.status_code == 422
    
    def test_invalid_colony_size_too_low(self, client):
        """Test that colony_size below 10 is rejected"""
        response = client.post("/api/experiments/run", json={
            "functions": ["sphere"],
            "dimensions": [10],
            "colony_size": 5
        })
        assert response.status_code == 422
    
    def test_invalid_language(self, client):
        """Test that invalid language is rejected"""
        response = client.post("/api/experiments/run", json={
            "functions": ["sphere"],
            "dimensions": [10],
            "language": "javascript"
        })
        assert response.status_code == 422
    
    def test_case_insensitive_function_names(self, client):
        """Test that function names are case insensitive"""
        response = client.post("/api/experiments/run", json={
            "functions": ["SPHERE", "Rastrigin"],
            "dimensions": [10]
        })
        assert response.status_code == 200


class TestJobIdValidation:
    """Test job ID validation"""
    
    def test_valid_uuid(self, client):
        """Test that valid UUID is accepted"""
        response = client.get("/api/experiments/550e8400-e29b-41d4-a716-446655440000")
        assert response.status_code == 200
    
    def test_invalid_uuid(self, client):
        """Test that invalid UUID is rejected"""
        response = client.get("/api/experiments/not-a-uuid")
        assert response.status_code == 400
        assert "Invalid job ID format" in response.json()["detail"]
    
    def test_empty_uuid(self, client):
        """Test that empty string is rejected"""
        response = client.get("/api/experiments/")
        assert response.status_code == 404  # Not found, path doesn't match


class TestBoundaryValues:
    """Test boundary value validation"""
    
    def test_min_valid_values(self, client):
        """Test minimum valid values"""
        response = client.post("/api/experiments/run", json={
            "functions": ["sphere"],
            "dimensions": [2],  # Minimum valid dimension
            "runs_per_config": 1,  # Minimum valid runs
            "colony_size": 10,  # Minimum valid colony
            "max_iterations": 100,  # Minimum valid iterations
            "trial_limit": 10  # Minimum valid trial limit
        })
        assert response.status_code == 200
    
    def test_max_valid_values(self, client):
        """Test maximum valid values"""
        response = client.post("/api/experiments/run", json={
            "functions": ["sphere"],
            "dimensions": [100],  # Maximum valid dimension
            "runs_per_config": 100,  # Maximum valid runs
            "colony_size": 500,  # Maximum valid colony
            "max_iterations": 10000,  # Maximum valid iterations
            "trial_limit": 1000  # Maximum valid trial limit
        })
        assert response.status_code == 200
