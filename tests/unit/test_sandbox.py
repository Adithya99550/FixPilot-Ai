"""Unit tests for sandbox selection policy."""

from fixpilot.sandbox import DockerExecutor, DockerUnavailableError, LocalExecutor, create_executor


def test_create_executor_fails_closed_without_docker(monkeypatch):
    monkeypatch.setattr(DockerExecutor, "is_available", lambda self: False)
    try:
        create_executor({"FIXPILOT_ALLOW_UNSAFE_LOCAL_EXECUTION": False})
        assert False, "Expected DockerUnavailableError"
    except DockerUnavailableError:
        pass


def test_create_executor_allows_local_when_explicitly_enabled(monkeypatch):
    monkeypatch.setattr(DockerExecutor, "is_available", lambda self: False)
    executor = create_executor({"FIXPILOT_ALLOW_UNSAFE_LOCAL_EXECUTION": True})
    assert isinstance(executor, LocalExecutor)
