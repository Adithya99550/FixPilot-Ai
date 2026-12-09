"""FixPilot AI Docker sandbox executor - Python-only version.

Responsibilities:
- Run pytest tests inside Docker sandbox
- Mount only the disposable working copy
- Use non-root container user
- Disable network by default
- Apply CPU, memory, process, and time limits
- Return structured execution results
"""

import logging
import os
import platform
import subprocess
import time
import uuid
from pathlib import Path
from typing import List, Optional

from fixpilot.schemas.execution import ExecutionResult

logger = logging.getLogger("fixpilot.sandbox.docker")


class DockerUnavailableError(Exception):
    """Raised when Docker is not available."""
    pass


class DockerExecutor:
    """Execute Python tests in a Docker sandbox."""

    def __init__(self, config: Optional[dict] = None):
        self.config = config or {}
        self.sandbox_image = self.config.get(
            "FIXPILOT_SANDBOX_IMAGE", "fixpilot-python:test"
        )
        self.timeout_seconds = int(self.config.get("FIXPILOT_TIMEOUT_SECONDS", 120))
        self.memory_limit = self.config.get("memory_limit", "1g")
        self.cpus = self.config.get("cpus", 1)
        self.pids_limit = self.config.get("pids_limit", 128)
        self.max_output_bytes = self.config.get("max_output_bytes", 2000000)

    def is_available(self) -> bool:
        """Return True when the Docker daemon is actually reachable."""
        try:
            result = subprocess.run(
                ["docker", "info"],
                capture_output=True,
                timeout=5,
                shell=False,
            )
            return result.returncode == 0
        except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
            return False

    def _check_docker_available(self) -> bool:
        """Backwards compatible alias."""
        return self.is_available()

    def ensure_docker_running(self, timeout: int = 30, auto_start: bool = True) -> bool:
        """
        Ensure Docker daemon is running. If not running and auto_start is True,
        attempt to start Docker Desktop and wait for it to become available.

        Args:
            timeout: Maximum seconds to wait for Docker to become available.
            auto_start: Whether to attempt auto-starting Docker Desktop.

        Returns:
            True if Docker is available (either already or after start), False otherwise.
        """
        # First check if already available
        if self.is_available():
            logger.info("Docker daemon is already running")
            return True

        if not auto_start:
            logger.warning("Docker daemon is not available and auto_start is disabled")
            return False

        logger.info("Docker daemon not available, attempting to start Docker Desktop...")
        self._start_docker_desktop()

        # Poll for Docker availability
        start_time = time.time()
        poll_interval = 2  # seconds

        while time.time() - start_time < timeout:
            time.sleep(poll_interval)
            if self.is_available():
                logger.info("Docker daemon started successfully")
                return True

        logger.error(f"Docker daemon did not become available within {timeout} seconds")
        return False

    def _start_docker_desktop(self) -> None:
        """Attempt to start Docker Desktop based on the operating system."""
        system = platform.system().lower()

        try:
            if system == "windows":
                self._start_docker_windows()
            elif system == "darwin":
                self._start_docker_macos()
            elif system == "linux":
                self._start_docker_linux()
            else:
                logger.warning(f"Unsupported OS for auto-start: {system}")
        except Exception as e:
            logger.error(f"Failed to start Docker Desktop: {e}")

    def _start_docker_windows(self) -> None:
        """Start Docker Desktop on Windows."""
        # Common Docker Desktop installation paths
        possible_paths = [
            r"C:\Program Files\Docker\Docker\Docker Desktop.exe",
            r"C:\Program Files\Docker\Docker\Docker Desktop.exe",
            os.path.expandvars(r"%LOCALAPPDATA%\Docker\Docker\Docker Desktop.exe"),
        ]

        docker_path = None
        for path in possible_paths:
            if os.path.exists(path):
                docker_path = path
                break

        if docker_path:
            logger.info(f"Launching Docker Desktop from: {docker_path}")
            subprocess.Popen([docker_path], shell=False)
        else:
            # Try using 'start' command which uses the registered protocol handler
            logger.info("Docker Desktop path not found, trying 'start docker' protocol")
            subprocess.Popen(["start", "docker://"], shell=True)

    def _start_docker_macos(self) -> None:
        """Start Docker Desktop on macOS."""
        docker_app = "/Applications/Docker.app"
        if os.path.exists(docker_app):
            logger.info(f"Launching Docker Desktop from: {docker_app}")
            subprocess.Popen(["open", "-a", "Docker"], shell=False)
        else:
            logger.warning("Docker.app not found in /Applications")

    def _start_docker_linux(self) -> None:
        """Start Docker daemon on Linux."""
        # Try systemctl first (most common)
        try:
            result = subprocess.run(
                ["systemctl", "is-active", "docker"],
                capture_output=True,
                timeout=5,
                shell=False,
            )
            if result.returncode == 0:
                logger.info("Docker service is already active")
                return
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

        # Try starting via systemctl
        try:
            logger.info("Attempting to start Docker service via systemctl...")
            subprocess.Popen(["systemctl", "start", "docker"], shell=False)
        except FileNotFoundError:
            logger.warning("systemctl not available, cannot auto-start Docker on Linux")

    def build_run_command(
        self,
        command: List[str],
        workspace_path: Path,
        container_name: str = None,
        network: str = "none",
    ) -> List[str]:
        """Build the ``docker run`` argument list for Python."""
        name = container_name or f"fixpilot-sandbox-{uuid.uuid4().hex[:12]}"

        docker_cmd = [
            "docker",
            "run",
            "--rm",
            "--name",
            name,
            "--network",
            network,
            "--memory",
            str(self.memory_limit),
            "--cpus",
            str(self.cpus),
            "--pids-limit",
            str(self.pids_limit),
            "--user",
            "nonroot:nonroot",
            "--cap-drop",
            "ALL",
            "--security-opt",
            "no-new-privileges",
            "-v",
            f"{Path(workspace_path).resolve()}:/project:rw",
            "-w",
            "/project",
        ]

        docker_cmd.append(self.sandbox_image)
        docker_cmd.extend(list(command))
        return docker_cmd

    def run_tests(
        self,
        test_command: list,
        workspace_path: Path,
        workdir: Path = None,
        build_command: list = None,
    ) -> ExecutionResult:
        """Run pytest tests in a Docker sandbox.

        Args:
            test_command: The test command to execute (e.g., ["python", "-m", "pytest", "-q"])
            workspace_path: Path to the disposable workspace
            workdir: Working directory within the workspace (not used, kept for compat)
            build_command: Optional build command to run before tests

        Returns:
            ExecutionResult with test output and metadata

        Raises:
            DockerUnavailableError: If Docker is not available
        """
        if not self.is_available():
            raise DockerUnavailableError(
                "Docker is not available on this system. "
                "Sandboxed execution requires Docker. "
                "Install Docker or configure the environment with "
                "valid Docker access to run target code."
            )

        # Run build command first if provided (still network isolated).
        if build_command:
            build_result = self._execute(
                self._as_command(build_command),
                workspace_path,
                purpose="build",
            )
            if build_result.exit_code != 0 or build_result.timed_out:
                return build_result

        cmd = list(test_command) if test_command else ["python", "-m", "pytest", "-q"]
        return self._execute(cmd, workspace_path, purpose="test")

    def _as_command(self, command) -> List[str]:
        """Normalise a command into an argument list."""
        if isinstance(command, str):
            command_str = command
        else:
            command_str = " ".join(str(part) for part in command)

        if any(op in command_str for op in ("&&", "||", ";", "|", ">", "$")):
            return ["sh", "-c", command_str]
        return command_str.split()

    def _execute(
        self,
        command: List[str],
        workspace_path: Path,
        purpose: str = "test",
        network: str = "none",
    ) -> ExecutionResult:
        """Run a command inside the sandbox and always clean up afterwards."""
        container_name = f"fixpilot-sandbox-{uuid.uuid4().hex[:12]}"
        docker_cmd = self.build_run_command(
            command,
            workspace_path,
            container_name=container_name,
            network=network,
        )

        start_time = time.time()
        try:
            result = subprocess.run(
                docker_cmd,
                capture_output=True,
                timeout=self.timeout_seconds,
                shell=False,
            )
        except subprocess.TimeoutExpired:
            duration = round(time.time() - start_time, 3)
            self._remove_container(container_name)
            return ExecutionResult(
                exit_code=-1,
                stdout="",
                stderr=f"Execution timed out after {self.timeout_seconds}s",
                timed_out=True,
                duration=duration,
                sandbox_id=container_name,
            )
        except FileNotFoundError as exc:
            duration = round(time.time() - start_time, 3)
            return ExecutionResult(
                exit_code=-1,
                stdout="",
                stderr=f"Docker CLI not found: {exc}",
                timed_out=False,
                duration=duration,
                sandbox_id=container_name,
            )
        except OSError as exc:
            duration = round(time.time() - start_time, 3)
            self._remove_container(container_name)
            return ExecutionResult(
                exit_code=-1,
                stdout="",
                stderr=f"Docker execution failed: {exc}",
                timed_out=False,
                duration=duration,
                sandbox_id=container_name,
            )

        duration = round(time.time() - start_time, 3)
        self._remove_container(container_name)

        stdout = self._truncate_output(result.stdout.decode("utf-8", errors="replace"))
        stderr = self._truncate_output(result.stderr.decode("utf-8", errors="replace"))

        if result.returncode == 125:
            return ExecutionResult(
                exit_code=-1,
                stdout=stdout,
                stderr=(
                    f"Sandbox container failed to start (docker exit 125): {stderr}"
                    if stderr
                    else "Sandbox container failed to start (docker exit 125)."
                ),
                timed_out=False,
                duration=duration,
                sandbox_id=container_name,
            )

        return ExecutionResult(
            exit_code=result.returncode,
            stdout=stdout,
            stderr=stderr,
            timed_out=False,
            duration=duration,
            sandbox_id=container_name,
        )

    def _remove_container(self, container_name: str) -> None:
        """Force-remove a container, ignoring errors."""
        if not container_name:
            return
        try:
            subprocess.run(
                ["docker", "rm", "-f", container_name],
                capture_output=True,
                timeout=30,
                shell=False,
            )
        except (FileNotFoundError, subprocess.TimeoutExpired, OSError) as exc:
            logger.debug("Container cleanup for %s failed: %s", container_name, exc)

    def _truncate_output(self, output: str) -> str:
        """Truncate output if it exceeds size limits."""
        max_bytes = self.max_output_bytes
        if len(output.encode("utf-8")) > max_bytes:
            truncated = output[:max_bytes]
            return truncated + "\n... [output truncated] ..."
        return output