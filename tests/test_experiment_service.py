"""Unit tests for ExperimentService."""

import asyncio
from types import SimpleNamespace

import pytest

from backend.services.experiment_service import ExperimentService
from backend.models import ExperimentConfig, ABCVariant, Language
from backend.database import Job, JobStatus


class DummySession:
    """Minimal async session stub for ExperimentService tests."""

    def __init__(self, job: Job):
        self._job = job
        self.committed = 0

    async def execute(self, *_args, **_kwargs):
        return SimpleNamespace(scalar_one_or_none=lambda: self._job)

    async def commit(self):
        self.committed += 1

    async def refresh(self, _obj):
        # In these tests, job is updated in-memory, so refresh is a no-op
        return

    def add(self, _obj):
        # No-op for now; we just care that commit is called without error
        return


@pytest.mark.asyncio
async def test_run_experiment_marks_completed(monkeypatch):
    job = Job(id="job-1", status=JobStatus.PENDING, total_runs=2, current_run=0)
    session = DummySession(job)

    # Patch out heavy Python/C++ execution with no-ops
    async def dummy_run_python(*_args, **_kwargs):
        return

    async def dummy_run_cpp(*_args, **_kwargs):
        return

    async def dummy_generate_plots(*_args, **_kwargs):
        return

    service = ExperimentService(session)  # type: ignore[arg-type]
    monkeypatch.setattr(service, "_run_python", dummy_run_python)
    monkeypatch.setattr(service, "_run_cpp", dummy_run_cpp)
    monkeypatch.setattr(service, "_generate_plots", dummy_generate_plots)

    config = ExperimentConfig(
        functions=["sphere"],
        dimensions=[10],
        runs_per_config=1,
        colony_size=10,
        max_iterations=100,
        trial_limit=10,
        variant=ABCVariant.STANDARD,
        language=Language.PYTHON,
        base_seed=1,
        save_convergence=False,
    )

    await service.run_experiment(job.id, config)

    assert job.status == JobStatus.COMPLETED
    assert job.current_run == 1


