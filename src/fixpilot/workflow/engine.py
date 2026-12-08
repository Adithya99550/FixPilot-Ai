"""FixPilot AI Workflow Engine - Python-only version.

Orchestrates the autonomous debugging and self-healing lifecycle for Python projects:
Scan -> Baseline -> Diagnostics -> Static Analysis -> Investigation -> Planning ->
Patching -> Approval -> Verification -> Storage/Report.
"""

import logging
import shutil
import tempfile
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from fixpilot.config import get_config
from fixpilot.scanner.project_scanner import scan_project, scan_project_detailed
from fixpilot.sandbox import create_executor
from fixpilot.sandbox.docker_executor import DockerExecutor, DockerUnavailableError
from fixpilot.diagnostics import parse_pytest_output
from fixpilot.diagnostics.static_analyzer import analyze_static
from fixpilot.llm.provider import BaseLLMProvider, GeminiProvider
from fixpilot.agents.investigator import Investigator
from fixpilot.agents.planner import Planner
from fixpilot.agents.repairer import Repairer, RepairGenerationError
from fixpilot.agents.verifier import Verifier
from fixpilot.agents.retry_manager import RetryManager
from fixpilot.patching.validator import PatchApplier
from fixpilot.storage.database import Storage
from fixpilot.schemas.execution import ExecutionResult, RunStatus

logger = logging.getLogger("fixpilot.workflow")

MAX_CONSECUTIVE_INVALID_PATCHES = 2
MAX_PATCH_GENERATION_ATTEMPTS = 3


class WorkflowEngine:
    """FixPilot end-to-end self-healing workflow orchestrator for Python."""

    def __init__(
        self,
        config: Optional[Dict[str, Any]] = None,
        storage: Optional[Storage] = None,
        llm_provider: Optional[BaseLLMProvider] = None,
        executor: Optional[DockerExecutor] = None,
    ):
        self.config = config or get_config()
        self.storage = storage or Storage(
            self.config.get("FIXPILOT_DB_PATH", "artifacts/fixpilot.sqlite3"),
            reports_dir=self.config.get("FIXPILOT_REPORTS_DIR", "reports"),
        )

        # LLM Provider setup
        if llm_provider:
            self.llm_provider = llm_provider
        else:
            api_key = self.config.get("GEMINI_API_KEY")
            if api_key:
                try:
                    self.llm_provider = GeminiProvider(
                        api_key=api_key,
                        model=self.config.get("FIXPILOT_MODEL", "gemini-1.5-flash"),
                    )
                except Exception as exc:
                    logger.warning("Could not initialise the Gemini provider: %s", exc)
                    self.llm_provider = None
            else:
                self.llm_provider = None

        # Sandbox setup - Docker preferred; unsafe local fallback only if explicitly enabled
        self.executor = create_executor(self.config, executor)

    def execute(
        self,
        project_path: Path,
        analysis_only: bool = False,
        auto_approve: bool = False,
        apply_to_original: bool = False,
    ) -> Dict[str, Any]:
        """Execute the full repair workflow on a Python project."""
        project_path = Path(project_path).resolve()
        if not project_path.is_dir():
            raise ValueError(f"Project directory does not exist: {project_path}")

        if apply_to_original:
            self.config["FIXPILOT_APPLY_TO_ORIGINAL"] = True

        run_id = f"run_{uuid.uuid4().hex[:12]}"
        run_config = dict(self.config)
        run_config["target_path"] = str(project_path)
        run_config["mode"] = "analysis" if analysis_only else "repair"
        run_config["language"] = "python"
        run_config["test_framework"] = "pytest"
        self.storage.start_run(run_id, run_config)

        # Create isolated disposable copy
        temp_dir = tempfile.mkdtemp(prefix="fixpilot_work_")
        workspace_path = Path(temp_dir)
        keep_workspace = bool(self.config.get("FIXPILOT_KEEP_WORKSPACE", False))
        try:
            shutil.copytree(project_path, workspace_path, dirs_exist_ok=True)
            return self._run_pipeline(
                run_id=run_id,
                project_path=project_path,
                workspace_path=workspace_path,
                analysis_only=analysis_only,
                auto_approve=auto_approve,
            )
        except KeyboardInterrupt:
            print("\n[!] Run cancelled by the user.")
            self.storage.complete_run(
                run_id, RunStatus.CANCELLED, exit_code=1,
                error_summary="Cancelled by the user",
            )
            self.storage.save_report(run_id)
            return {"run_id": run_id, "status": RunStatus.CANCELLED,
                    "reason": "Cancelled by the user"}
        except Exception as exc:
            print(f"\n[!] Workflow failed: {exc}")
            try:
                self.storage.complete_run(
                    run_id, RunStatus.FAILED, exit_code=1,
                    error_summary=f"{type(exc).__name__}: {exc}",
                )
                self.storage.log_event(
                    run_id, "FINALIZE_REPORT",
                    f"Workflow error: {type(exc).__name__}: {exc}",
                    level="ERROR",
                )
                self.storage.save_report(run_id)
            except Exception:
                pass
            raise
        finally:
            if keep_workspace:
                print(f"[i] Disposable workspace kept at: {workspace_path}")
            else:
                shutil.rmtree(temp_dir, ignore_errors=True)

    def _run_pipeline(
        self,
        run_id: str,
        project_path: Path,
        workspace_path: Path,
        analysis_only: bool,
        auto_approve: bool,
    ) -> Dict[str, Any]:
        print(f"\n[1/6] Scanning Python project: {project_path}")

        language = "python"
        test_framework = "pytest"
        test_cmd = ["python", "-m", "pytest", "-q"]
        build_cmd = None

        self.storage.set_run_toolchain(
            run_id, language, test_framework, " ".join(test_cmd), ""
        )
        self.storage.log_event(
            run_id, "SCAN_PROJECT",
            f"Detected language={language} framework={test_framework}",
            metadata={"language": language, "test_framework": test_framework},
        )

        scan_data = scan_project_detailed(workspace_path, self.config)
        scan_info = scan_project(workspace_path, self.config)
        scan_files = [
            entry["path"]
            for entry in (scan_data.get("source_files") or [])
            + (scan_data.get("test_files") or [])
        ]

        print("\n[2/6] Running baseline tests...")
        baseline_result = self.executor.run_tests(test_cmd, workspace_path)
        self.storage.log_event(
            run_id, "BASELINE_TEST",
            f"Baseline exit code: {baseline_result.exit_code}",
            metadata={"exit_code": baseline_result.exit_code},
        )

        if baseline_result.timed_out:
            print("ERROR: Baseline tests timed out.")
            return self._finish(
                run_id, RunStatus.TIMEOUT, baseline_result.exit_code,
                "Baseline tests timed out",
                baseline_exit_code=baseline_result.exit_code,
            )

        if baseline_result.exit_code == -1 and not baseline_result.stdout:
            print("ERROR: The test command could not be executed.")
            return self._finish(
                run_id, RunStatus.EXECUTION_FAILED, baseline_result.exit_code,
                baseline_result.stderr or "Test command could not be executed",
                baseline_exit_code=baseline_result.exit_code,
            )

        static_result = None
        if baseline_result.exit_code == 0:
            print("Baseline tests passed - no failing tests detected.")
            # Still run static analysis for bugs
            static_result = analyze_static(workspace_path)
            if static_result.issues_count == 0:
                return self._finish(
                    run_id, RunStatus.SUCCESS, 0, "No failing tests and no static issues",
                    message="All tests pass and no static issues found",
                    final_result=baseline_result,
                    baseline_exit_code=baseline_result.exit_code,
                )
            print(f"Static analysis found {static_result.issues_count} potential issues.")
        elif baseline_result.exit_code == 5 and (
            "no tests ran" in (baseline_result.stdout + baseline_result.stderr).lower()
            or "no tests collected" in (baseline_result.stdout + baseline_result.stderr).lower()
        ):
            # pytest exits with 5 when no tests collected
            print("No tests were collected - running static analysis only.")
            static_result = analyze_static(workspace_path)
            if static_result.issues_count == 0:
                return self._finish(
                    run_id, RunStatus.NO_TESTS, baseline_result.exit_code,
                    "No tests collected and no static issues",
                    message="No tests found and no static issues",
                    final_result=baseline_result,
                    baseline_exit_code=baseline_result.exit_code,
                )
            # Fall through to investigation with static analysis findings
        else:
            print(f"Detected test failures (exit code: {baseline_result.exit_code})")

        # Static Analysis (reuse result if already computed above)
        print("\n[3/6] Running static analysis...")
        if static_result is None:
            static_result = analyze_static(workspace_path)
        self.storage.log_event(
            run_id, "STATIC_ANALYSIS",
            f"Found {static_result.issues_count} static issues in {static_result.files_inspected} files",
            metadata={"issues_count": static_result.issues_count},
        )
        print(f"Static analysis: {static_result.summary}")

        # Diagnostics & Investigation
        print("\n[4/6] Extracting diagnostics & investigating root cause...")

        diagnostics = self._build_diagnostics(baseline_result, static_result)
        self.storage.log_event(
            run_id, "COLLECT_DIAGNOSTICS",
            f"Collected diagnostics for Python/pytest",
        )

        investigator = Investigator(self.llm_provider)
        investigation = investigator.investigate(
            diagnostics=diagnostics,
            project_metadata={
                "path": str(workspace_path),
                "scan": scan_info,
                "language": language,
                "test_framework": test_framework,
                "test_output": diagnostics.get("test_output", ""),
                "stderr": diagnostics.get("stderr", ""),
                "affected_files": scan_files,
                "test_summary": f"pytest suite in {workspace_path.name}",
            },
            config=self.config,
        )
        self.storage.log_event(
            run_id, "INVESTIGATE",
            f"{len(investigation.root_cause_hypotheses)} hypothesis(es)",
        )

        print(
            f"Investigation completed: "
            f"{len(investigation.root_cause_hypotheses)} hypothesis(es) found."
        )
        for i, hyp in enumerate(investigation.root_cause_hypotheses, 1):
            print(f"  {i}. {hyp.explanation} (Confidence: {hyp.confidence})")

        if analysis_only:
            print("\nAnalysis-only mode requested. Halting repair workflow.")
            return self._finish(
                run_id, RunStatus.SUCCESS, baseline_result.exit_code,
                "Analysis completed",
                investigation=investigation,
                final_result=baseline_result,
                baseline_exit_code=baseline_result.exit_code,
            )

        # Planning
        print("\n[5/6] Creating repair plan...")
        planner = Planner()
        plan = planner.create_plan(investigation, self.config, workspace_path=workspace_path)

        if not plan.files_to_change:
            fallback_files = self._files_from_diagnostics(
                diagnostics, workspace_path.resolve()
            )
            if fallback_files:
                print(
                    "[!] The plan named no file - falling back to the files "
                    f"referenced by the failing tests: {', '.join(fallback_files)}"
                )
                plan.files_to_change = fallback_files
        print(f"Plan goal: {plan.goal}")
        print(
            f"Files to modify: "
            f"{', '.join(plan.files_to_change) if plan.files_to_change else 'None specified'}"
        )
        self.storage.log_event(
            run_id, "PLAN_REPAIR",
            f"Plan: {plan.goal}",
            metadata={
                "files_to_change": list(plan.files_to_change),
                "files_not_to_change": list(plan.files_not_to_change),
            },
        )

        # Repair & Verification Loop
        print("\n[6/6] Executing repair and verification loop...")
        repairer = Repairer(llm_provider=self.llm_provider)
        verifier = Verifier()
        retry_manager = RetryManager(self.config, workspace_path=workspace_path)

        applier_config = dict(self.config)
        protected = list(getattr(plan, "files_not_to_change", []) or [])
        if protected:
            applier_config["protected_paths"] = protected
        applier = PatchApplier(applier_config)

        attempt_num = 0
        current_pre_result = baseline_result
        current_diagnostics = diagnostics
        final_status = RunStatus.FAILED
        final_reason = "Repair was not verified"
        final_result: Optional[ExecutionResult] = baseline_result
        seen_patch_hashes: Dict[str, int] = {}
        consecutive_invalid = 0
        verification: Dict[str, Any] = {}
        verified_patch: str = ""

        while attempt_num < retry_manager.max_retries:
            attempt_num += 1
            attempt_id = f"att_{run_id}_{attempt_num}"
            print(f"\n--- Attempt {attempt_num}/{retry_manager.max_retries} ---")

            file_contents = self._collect_file_contents(
                workspace_path, plan, current_diagnostics
            )

            current_diagnostics = self._build_diagnostics(
                current_pre_result, analyze_static(workspace_path)
            )
            if not file_contents:
                file_contents = self._collect_file_contents(
                    workspace_path, plan, current_diagnostics
                )

            if attempt_num > 1:
                investigation = investigator.investigate(
                    diagnostics=current_diagnostics,
                    project_metadata={
                        "path": str(workspace_path),
                        "scan": scan_info,
                        "language": language,
                    },
                    config=self.config,
                )
                refreshed_plan = planner.create_plan(
                    investigation, self.config, workspace_path=workspace_path
                )
                if refreshed_plan.files_to_change:
                    plan = refreshed_plan
                    applier_config["protected_paths"] = list(
                        getattr(plan, "files_not_to_change", []) or []
                    )
                    applier = PatchApplier(applier_config)
                    print(f"Updated plan goal: {plan.goal}")

            # Generate the patch
            patch_result, generation_error = self._generate_patch_with_feedback(
                repairer,
                plan,
                {
                    "file_contents": file_contents,
                    "changed_files": plan.files_to_change,
                    "test_output": current_pre_result.stdout,
                    "diagnostics": current_diagnostics,
                },
            )
            if patch_result is None:
                print(f"Repair generation failed: {generation_error}")
                self.storage.create_attempt(
                    attempt_id, run_id, attempt_num,
                    self._failed_patch_result(generation_error), self.config,
                )
                self.storage.update_attempt(
                    attempt_id, "ERROR", "REPAIR_FAILED", approval_status="NOT_REQUESTED"
                )
                final_status = RunStatus.REPAIR_FAILED
                final_reason = str(generation_error)
                break

            self.storage.create_attempt(
                attempt_id, run_id, attempt_num, patch_result, self.config
            )
            self.storage.log_event(
                run_id, "GENERATE_PATCH",
                f"Attempt {attempt_num}: generated a patch",
                metadata={"attempt": attempt_num, "patch_hash": patch_result.patch_hash},
            )

            if not patch_result.patch or not patch_result.patch.strip():
                print("No patch diff generated.")
                self.storage.update_attempt(attempt_id, "NO_PATCH", "STOP")
                final_status = RunStatus.REPAIR_FAILED
                final_reason = "The repairer did not produce a patch"
                break

            # Validate the patch
            is_valid, validation_msg = applier.validate_patch(
                patch_result.patch, workspace_path
            )
            self.storage.log_event(
                run_id, "VALIDATE_PATCH",
                "Patch accepted" if is_valid else f"Patch rejected: {validation_msg}",
                level="INFO" if is_valid else "WARNING",
                metadata={"attempt": attempt_num},
            )
            if not is_valid:
                print(f"Patch validation failed: {validation_msg}")
                self.storage.update_attempt(
                    attempt_id, "INVALID_PATCH", "REJECTED",
                    approval_status="NOT_REQUESTED",
                )
                consecutive_invalid += 1
                if consecutive_invalid >= MAX_CONSECUTIVE_INVALID_PATCHES:
                    final_status = RunStatus.PATCH_INVALID
                    final_reason = (
                        f"The model repeatedly produced invalid patches: "
                        f"{validation_msg}"
                    )
                    break
                continue

            consecutive_invalid = 0

            # Never apply the same patch twice
            patch_hash = PatchApplier.patch_hash(patch_result.patch)
            if patch_hash in seen_patch_hashes:
                print(
                    "The model produced a patch that was already tried and "
                    "failed - stopping to avoid an endless loop."
                )
                self.storage.update_attempt(
                    attempt_id, "REPEATED_PATCH", "REJECTED",
                    approval_status="NOT_REQUESTED",
                )
                final_status = RunStatus.FAILED
                final_reason = (
                    "The model repeated an identical patch that had already "
                    "failed"
                )
                break
            seen_patch_hashes[patch_hash] = attempt_num

            # Approval gate
            approval_required = self.config.get("FIXPILOT_APPROVAL_REQUIRED", True)
            if approval_required and not auto_approve:
                print(f"\nPatch Preview:\n{patch_result.patch}\n")
                approved = self._ask_for_approval()
                if not approved:
                    print("Patch rejected by user.")
                    self.storage.update_attempt(
                        attempt_id, "ABORTED", "USER_REJECTED", approval_status="REJECTED"
                    )
                    final_status = RunStatus.REJECTED
                    final_reason = "The patch was rejected by the user"
                    break
                self.storage.update_attempt(attempt_id, approval_status="APPROVED")
                self.storage.log_event(
                    run_id, "AWAIT_APPROVAL", "Patch approved by the user"
                )
            else:
                self.storage.update_attempt(attempt_id, approval_status="AUTO_APPROVED")
                self.storage.log_event(
                    run_id, "AWAIT_APPROVAL", "Patch auto-approved", level="INFO"
                )

            # Apply the patch
            applied, apply_msg, _backup_path = applier.apply_patch(
                patch_result.patch, workspace_path, create_backup=True
            )
            self.storage.log_event(
                run_id, "APPLY_PATCH",
                "Patch applied" if applied else f"Patch failed to apply: {apply_msg}",
                level="INFO" if applied else "WARNING",
                metadata={"attempt": attempt_num},
            )
            if not applied:
                print(f"Failed to apply patch: {apply_msg}")
                self.storage.update_attempt(
                    attempt_id, "APPLY_FAILED", "RETRY", apply_status="FAILED"
                )
                final_reason = apply_msg
                continue
            self.storage.update_attempt(attempt_id, apply_status="APPLIED")

            # Run the tests again
            post_result = self.executor.run_tests(
                test_cmd, workspace_path
            )
            self.storage.log_event(
                run_id, "POST_PATCH_TEST",
                f"Post-patch exit code: {post_result.exit_code}",
                metadata={"exit_code": post_result.exit_code},
            )
            final_result = post_result
            verification = verifier.verify(
                current_pre_result, post_result, baseline_result, self.config
            )
            v_status = verification.get("status", "stop")
            print(f"Verification result: {v_status.upper()} - {verification.get('evidence', '')}")
            self.storage.log_event(
                run_id, "VERIFY",
                f"{v_status.upper()}: {verification.get('evidence', '')}",
                level="INFO" if v_status == "success" else "WARNING",
                metadata={"attempt": attempt_num, "status": v_status},
            )

            test_status_str = "PASS" if post_result.exit_code == 0 else "FAIL"
            self.storage.update_attempt(attempt_id, test_status_str, v_status.upper())
            retry_manager.record_attempt(
                attempt_number=attempt_num,
                patch=patch_result,
                verification=verification,
            )

            if v_status == "success":
                print("Repair successfully verified!")
                final_status = RunStatus.SUCCESS
                final_reason = verification.get("evidence", "Repair verified")
                verified_patch = patch_result.patch
                break

            if v_status == "regression":
                final_status = RunStatus.FAILED
                final_reason = verification.get("evidence", "Regression detected")
                break

            if verification.get("failure_kind") == "suite_not_executed":
                print(
                    "The test suite could not be executed after the patch - "
                    "retrying with the new diagnostics."
                )
                current_pre_result = post_result
                if retry_manager.should_retry(verification):
                    continue
                final_status = RunStatus.FAILED
                final_reason = verification.get(
                    "evidence", "The test suite could not be executed"
                )
                break

            if v_status in ("partial", "stop") and retry_manager.should_retry(
                verification, attempt_number=attempt_num
            ):
                print("Retrying repair with updated diagnostics...")
                self.storage.log_event(
                    run_id, "RETRY_DECISION",
                    f"Retrying after attempt {attempt_num}",
                    metadata={"attempt": attempt_num, "status": v_status},
                )
                current_pre_result = post_result
                continue

            final_status = RunStatus.FAILED
            final_reason = verification.get("evidence", "Repair was not verified")
            break
        else:
            final_status = RunStatus.FAILED
            final_reason = (
                f"The retry limit of {retry_manager.max_retries} attempt(s) was "
                f"reached without a verified repair"
            )

        # Optional delivery of the verified patch
        delivery_result: Optional[Dict[str, Any]] = None
        if verified_patch and final_status == RunStatus.SUCCESS:
            delivery_result = self._deliver_verified_patch(
                run_id=run_id,
                project_path=project_path,
                patch=verified_patch,
                protected_paths=list(getattr(plan, "files_not_to_change", []) or []),
            )

        return self._finish(
            run_id,
            final_status,
            0 if final_status == RunStatus.SUCCESS else 1,
            final_reason,
            final_result=final_result,
            verification=verification,
            attempts=attempt_num,
            baseline_exit_code=baseline_result.exit_code,
            delivery=delivery_result,
            baseline_output=baseline_result.stdout,
        )

    def _deliver_verified_patch(
        self,
        run_id: str,
        project_path: Path,
        patch: str,
        protected_paths: List[str],
    ) -> Dict[str, Any]:
        """Offer the verified patch for delivery to the original project."""
        from fixpilot.patching.delivery import deliver_patch

        approved = bool(self.config.get("FIXPILOT_APPLY_TO_ORIGINAL", False))
        if not approved and self.config.get("FIXPILOT_APPROVAL_REQUIRED", True):
            print("\n" + "=" * 60)
            print("The repair was verified in the disposable workspace.")
            print("Apply the verified patch to the ORIGINAL project?")
            print(f"  Target: {project_path}")
            print("  (a backup of every changed file is created first)")
            approved = self._ask_for_approval(
                prompt="Apply the verified patch to the original project? [y/N]: "
            )
        elif not approved:
            print(
                "\n[i] The verified patch was NOT applied to the original "
                "project (approval was not given)."
            )

        if not approved:
            self.storage.log_event(
                run_id, "DELIVER_PATCH", "Delivery declined by the user"
            )
            return {
                "success": False,
                "delivered": False,
                "message": "The original project was left unchanged.",
            }

        result = deliver_patch(
            patch,
            project_path,
            protected_paths=protected_paths,
        )
        self.storage.log_event(
            run_id,
            "DELIVER_PATCH",
            result.message,
            level="INFO" if result.success else "WARNING",
            metadata=result.as_dict(),
        )
        if result.success:
            print(f"[+] {result.message}")
            if result.backup_path:
                print(f"    Backup of the original files: {result.backup_path}")
        else:
            print(f"[!] {result.message}")
        return {
            "success": result.success,
            "delivered": result.success,
            "message": result.message,
            "changed_files": result.changed_files,
            "backup_path": str(result.backup_path) if result.backup_path else None,
            "rolled_back": result.rolled_back,
        }

    def _build_diagnostics(
        self,
        result: ExecutionResult,
        static_result: Any = None,
    ) -> Dict[str, Any]:
        """Parse an execution result into structured diagnostics."""
        failures = parse_pytest_output(result.stdout, result.stderr)
        if failures:
            return {
                "test_output": result.stdout,
                "stderr": result.stderr,
                "traceback": failures[0].traceback,
                "failing_test": failures[0].failing_test,
                "parsed_failures": failures,
            }

        # Include static analysis results if no test failures
        static_bugs = []
        if static_result:
            static_bugs = static_result.bugs or []

        return {
            "test_output": result.stdout,
            "stderr": result.stderr,
            "traceback": result.stderr or result.stdout,
            "failing_test": "unknown",
            "parsed_failures": [],
            "static_issues": static_bugs,
        }

    @staticmethod
    def _generate_patch_with_feedback(
        repairer: Repairer,
        plan: Any,
        context: Dict[str, Any],
        max_attempts: int = MAX_PATCH_GENERATION_ATTEMPTS,
    ) -> Tuple[Optional[Any], str]:
        """Generate a patch, retrying with feedback when the model misbehaves."""
        feedback = ""
        last_error = ""
        for attempt in range(1, max_attempts + 1):
            call_context = dict(context)
            if feedback:
                call_context["feedback"] = feedback
            try:
                return repairer.generate_patch(plan, call_context), ""
            except RepairGenerationError as exc:
                last_error = str(exc)
                if not exc.recoverable or attempt >= max_attempts:
                    break
                feedback = last_error
                logger.info(
                    "Repair generation attempt %s/%s failed (%s) - asking the "
                    "model again with feedback.",
                    attempt,
                    max_attempts,
                    last_error,
                )
        return None, last_error or "No patch could be generated."

    @staticmethod
    def _collect_file_contents(
        workspace_path: Path,
        plan: Any,
        diagnostics: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, str]:
        """Read the current on-disk content of every file the repair needs."""
        contents: Dict[str, str] = {}
        try:
            root = Path(workspace_path).resolve()
        except OSError:
            return contents

        targets = list(getattr(plan, "files_to_change", []) or [])
        if not targets and diagnostics:
            targets = WorkflowEngine._files_from_diagnostics(
                diagnostics, root
            )

        for file_name in targets:
            try:
                target_f = (root / str(file_name)).resolve()
                if not target_f.is_relative_to(root):
                    continue
                if target_f.exists() and target_f.is_file():
                    contents[file_name] = target_f.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError, ValueError):
                continue
        return contents

    @staticmethod
    def _files_from_diagnostics(
        diagnostics: Dict[str, Any],
        root: Path,
        limit: int = 3,
    ) -> List[str]:
        """Derive candidate source files from the parsed diagnostics."""
        from fixpilot.agents.planner import _map_test_to_source

        candidates: List[str] = []
        for failure in diagnostics.get("parsed_failures", []) or []:
            for reference in getattr(failure, "file_references", []) or []:
                mapped = _map_test_to_source(reference, root)
                if mapped and mapped not in candidates:
                    candidates.append(mapped)
                elif reference and reference not in candidates:
                    candidates.append(reference)

        # Also check static issues
        for bug in diagnostics.get("static_issues", []) or []:
            if bug.file_path and bug.file_path not in candidates:
                candidates.append(bug.file_path)

        existing: List[str] = []
        for candidate in candidates:
            try:
                target = (root / candidate).resolve()
                if target.is_relative_to(root) and target.is_file():
                    existing.append(candidate)
            except (OSError, ValueError):
                continue
        return existing[:limit]

    @staticmethod
    def _ask_for_approval(
        prompt: str = "Approve and apply this patch? [y/N]: "
    ) -> bool:
        """Ask the user for approval."""
        try:
            answer = input(prompt)
        except (EOFError, KeyboardInterrupt):
            print()
            return False
        return answer.strip().lower() in ("y", "yes")

    @staticmethod
    def _failed_patch_result(exc: Exception):
        """Build an empty PatchResult used to record a failed repair."""
        from fixpilot.schemas.patch import PatchResult

        return PatchResult(
            patch="",
            patch_summary="Repair generation failed",
            rejection_reason=str(exc),
            approval_status="not_requested",
        )

    def _finish(
        self,
        run_id: str,
        status: str,
        exit_code: int,
        reason: str,
        message: Optional[str] = None,
        investigation: Any = None,
        final_result: Optional[ExecutionResult] = None,
        verification: Optional[Dict[str, Any]] = None,
        attempts: int = 0,
        baseline_exit_code: Optional[int] = None,
        delivery: Optional[Dict[str, Any]] = None,
        baseline_output: str = "",
    ) -> Dict[str, Any]:
        """Persist the final state of a run and build the result payload."""
        self.storage.complete_run(
            run_id,
            status,
            exit_code=exit_code,
            error_summary="" if status == RunStatus.SUCCESS else reason,
        )
        self.storage.update_run_results(
            run_id,
            test_status=self._test_status(final_result),
            test_exit_code=final_result.exit_code if final_result else None,
            test_output=(
                (final_result.stdout or "")[-20000:] if final_result else ""
            ),
            attempt_count=attempts,
            baseline_exit_code=baseline_exit_code,
            retry_count=max(attempts - 1, 0),
            baseline_test_output=(
                (baseline_output or "")[-20000:] if baseline_output else ""
            ),
            delivery_status=(delivery or {}).get("message", "") or None,
            delivery_files=", ".join((delivery or {}).get("changed_files", [])) or None,
            delivery_backup=(delivery or {}).get("backup_path"),
        )
        self.storage.log_event(
            run_id, "FINALIZE_REPORT",
            f"Run finished with status {status}",
            level="INFO" if status == RunStatus.SUCCESS else "WARNING",
            metadata={"status": status, "attempts": attempts},
        )

        report = self.storage.export_report(run_id)
        report_path = self.storage.save_report(run_id)
        if report_path:
            print(f"Report saved to: {report_path.resolve()}")
        print("\n" + "=" * 60)
        print(f"FixPilot run {run_id} finished with status: {status}")
        if reason and status != RunStatus.SUCCESS:
            print(f"Reason: {reason}")
        print("=" * 60)

        result: Dict[str, Any] = {
            "run_id": run_id,
            "status": status,
            "reason": reason,
            "report": report,
            "report_path": str(report_path) if report_path else None,
            "attempts": attempts,
        }
        if message:
            result["message"] = message
        if investigation is not None:
            result["investigation"] = investigation
        if verification:
            result["verification"] = verification
        if final_result is not None:
            result["test_output"] = final_result.stdout
            result["test_exit_code"] = final_result.exit_code
            result["test_stderr"] = final_result.stderr
        if delivery is not None:
            result["delivery"] = delivery
        return result

    @staticmethod
    def _test_status(result: Optional[ExecutionResult]) -> str:
        """Map an execution result onto a persisted test status."""
        if result is None:
            return "NOT_RUN"
        if result.timed_out:
            return "TIMEOUT"
        if result.exit_code == 0:
            return "PASS"
        if result.exit_code == -1:
            return "ERROR"
        return "FAIL"