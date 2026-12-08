"""FixPilot AI sandbox package - Python-only version.

The sandbox package owns the *execution* boundary of FixPilot:
- DockerExecutor - the default and preferred runner. Target code executes inside a locked down container.
"""

import logging
from typing import Any, Dict, Optional

from fixpilot.config import is_unsafe_local_execution_allowed
from fixpilot.sandbox.docker_executor import DockerExecutor, DockerUnavailableError
from fixpilot.sandbox.local_executor import LocalExecutor

logger = logging.getLogger("fixpilot.sandbox")

__all__ = [
    "DockerExecutor",
    "DockerUnavailableError",
    "LocalExecutor",
    "create_executor",
]


def create_executor(
    config: Optional[Dict[str, Any]] = None,
    executor: Optional[Any] = None,
):
    """Select the executor used to run the target project's code.

    Policy: Docker is the default and preferred mode. If Docker is not available,
    a DockerUnavailableError is raised unless the operator explicitly enabled
    FIXPILOT_ALLOW_UNSAFE_LOCAL_EXECUTION.
    """
    if executor is not None:
        return executor

    config = config or {}
    docker_exec = DockerExecutor(config)

    if docker_exec.is_available():
        logger.info("Using Docker sandbox executor for target code execution.")
        return docker_exec

    if is_unsafe_local_execution_allowed(config):
        logger.warning(
            "Docker unavailable; falling back to UNSAFE LocalExecutor because "
            "FIXPILOT_ALLOW_UNSAFE_LOCAL_EXECUTION is enabled."
        )
        return LocalExecutor(config)

    raise DockerUnavailableError(
        "Docker sandbox is unavailable. "
        "Refusing to execute target project code on the host. "
        "Install/enable Docker to run FixPilot (or set "
        "FIXPILOT_ALLOW_UNSAFE_LOCAL_EXECUTION=true to run locally)."
    )