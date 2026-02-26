from src.application.repository import ExecutionRepository
from src.models.execution import TestExecution as ExecutionModel


def test_repository_rejects_invalid_transition():
    repo = ExecutionRepository()
    execution = ExecutionModel(
        execution_id="e1",
        skill_id="s",
        skill_name="n",
        start_time=None,
        status="queued",
    )
    repo.upsert_execution(execution)

    execution.status = "completed"
    try:
        repo.upsert_execution(execution)
        assert False, "expected ValueError"
    except ValueError:
        assert True
