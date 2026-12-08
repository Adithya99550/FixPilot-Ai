"""FixPilot AI sandbox package - Python-only version.

The sandbox package owns the *execution* boundary of FixPilot:
- DockerExecutor - the default and preferred runner. Target code executes inside a locked down container.
"""

import logging
from typing import Any, Dict, Optional

from fixpilot.sandbox.docker_executor import DockerExecutor, DockerUnavailableError

logger = logging.getLogger("fixpilot.sandbox")

__all__ = [
    "DockerExecutor",
    "DockerUnavailableError",
    "create_executor",
]


def create_executor(
    config: Optional[Dict[str, Any]] = None,
    executor: Optional[Any] = None,
):
    """Select the executor used to run the target project's code.

    Policy: Docker is the default and preferred mode. If Docker is not available,
    a DockerUnavailableError is raised. FixPilot never silently falls back to
    executing untrusted code on the host.

    Args:
        config: FixPilot configuration dictionary.
        executor: Optional pre-built executor (used by tests).

    Returns:
        The executor instance to use.

    Raises:
        DockerUnavailableError: If Docker sandbox is unavailable.
    """
    if executor is not None:
        return executor

    config = config or {}
    docker_exec = DockerExecutor(config)

    if docker_exec.is_available():
        logger.info("Using Docker sandbox executor for target code execution.")
        return docker_exec

    raise DockerUnavailableError(
        "Docker sandbox is unavailable. "
        "Refusing to execute target project code on the host. "
        "Install/enable Docker to run FixPilot."
    )