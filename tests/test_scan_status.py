from src.domain.scan_status import can_transition


def test_valid_transitions():
    assert can_transition("queued", "running")
    assert can_transition("running", "completed")
    assert can_transition("running", "failed")
    assert can_transition("running", "timeout")


def test_invalid_transitions():
    assert not can_transition("queued", "completed")
    assert not can_transition("completed", "running")
    assert not can_transition("failed", "completed")
