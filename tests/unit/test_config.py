"""Unit tests for FixPilot configuration."""

from fixpilot.config import get_config, is_unsafe_local_execution_allowed


def test_get_config_defaults():
    cfg = get_config()
    assert "FIXPILOT_MODEL" in cfg
    assert cfg["FIXPILOT_MAX_RETRIES"] >= 1
    assert cfg["FIXPILOT_TIMEOUT_SECONDS"] >= 1


def test_unsafe_local_execution_flag():
    assert is_unsafe_local_execution_allowed({}) is False
    assert is_unsafe_local_execution_allowed({"FIXPILOT_ALLOW_UNSAFE_LOCAL_EXECUTION": False}) is False
    assert is_unsafe_local_execution_allowed({"FIXPILOT_ALLOW_UNSAFE_LOCAL_EXECUTION": True}) is True
    assert is_unsafe_local_execution_allowed({"FIXPILOT_ALLOW_LOCAL_RUNNER": True}) is True
