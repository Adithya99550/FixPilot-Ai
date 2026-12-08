"""FixPilot AI Local Test Executor (unsafe fallback).

Only used when Docker is unavailable AND the operator explicitly sets
FIXPILOT_ALLOW_UNSAFE_LOCAL_EXECUTION=true (or FIXPILOT_ALLOW_LOCAL_RUNNER=true).
"""

import subprocess
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from fixpilot.schemas.execution import ExecutionResult


class LocalExecutor:
    """Execute target tests directly on the host (unsafe fallback)."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.timeout_seconds = int(self.config.get("FIXPILOT_TIMEOUT_SECONDS", 120))

    def is_available(self) -> bool:
        """Local execution is always available on the host."""
        return True

    def run_tests(
        self,
        test_command: List[str],
        workspace_path: Path,
        workdir: Optional[Path] = None,
        build_command: Optional[List[str]] = None,
    ) -> ExecutionResult:
        """Run tests locally inside the disposable workspace."""
        cwd = str(Path(workdir or workspace_path).resolve())

        if build_command:
            build_result = self._run_command(list(build_command), cwd)
            if build_result.exit_code != 0 or build_result.timed_out:
                return build_result

        cmd = list(test_command) if test_command else ["python", "-m", "pytest", "-q"]
        return self._run_command(cmd, cwd)

    def _run_command(self, cmd: List[str], cwd: str) -> ExecutionResult:
        """Run a command with timeout and capture output."""
        start_time = time.time()
        try:
            result = subprocess.run(
                cmd,
                cwd=cwd,
                capture_output=True,
                timeout=self.timeout_seconds,
                shell=False,
            )
            duration = round(time.time() - start_time, 3)
            return ExecutionResult(
                exit_code=result.returncode,
                stdout=result.stdout.decode("utf-8", errors="replace"),
                stderr=result.stderr.decode("utf-8", errors="replace"),
                timed_out=False,
                duration=duration,
                sandbox_id="local",
            )
        except subprocess.TimeoutExpired:
            duration = round(time.time() - start_time, 3)
            return ExecutionResult(
                exit_code=-1,
                stdout="",
                stderr=f"Local execution timed out after {self.timeout_seconds}s",
                timed_out=True,
                duration=duration,
                sandbox_id="local",
            )
        except OSError as exc:
            duration = round(time.time() - start_time, 3)
            return ExecutionResult(
                exit_code=-1,
                stdout="",
                stderr=str(exc),
                timed_out=False,
                duration=duration,
                sandbox_id="local",
            )
