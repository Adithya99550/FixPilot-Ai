"""Integration test for Python-only WorkflowEngine with LocalExecutor and mock LLM."""

import json
from pathlib import Path
from fixpilot.llm.provider import BaseLLMProvider
from fixpilot.sandbox.local_executor import LocalExecutor
from fixpilot.storage.database import Storage
from fixpilot.workflow.engine import WorkflowEngine


class MockLLMProvider(BaseLLMProvider):
    @property
    def model_name(self) -> str:
        return "mock-model"

    @property
    def supports_structured_output(self) -> bool:
        return True

    def generate(self, prompt: str, temperature: float = 0.7, max_tokens=None) -> str:
        if "Output Format" in prompt or "root_cause_hypotheses" in prompt:
            return json.dumps({
                "summary": "Off-by-one error in add()",
                "root_cause_hypotheses": [{
                    "explanation": "add() returns a + b + 1 instead of a + b",
                    "confidence": "high",
                    "evidence": ["calc.py:2"],
                    "affected_files": ["calc.py"],
                }],
                "evidence": ["calc.py:2"],
                "affected_files": ["calc.py"],
                "missing_information": [],
                "recommended_next_action": "plan_repair",
                "confidence": "high",
                "limitations": [],
            })
        return (
            "--- a/calc.py\n"
            "+++ b/calc.py\n"
            "@@ -1,2 +1,2 @@\n"
            " def add(a, b):\n"
            "-    return a + b + 1\n"
            "+    return a + b\n"
        )

    def generate_structured(self, prompt: str, output_schema: type, temperature: float = 0.7, max_tokens=None):
        return {}


def test_workflow_repairs_off_by_one(tmp_path: Path):
    proj = tmp_path / "proj"
    proj.mkdir()
    (proj / "calc.py").write_text("def add(a, b):\n    return a + b + 1\n", encoding="utf-8")
    (proj / "test_calc.py").write_text(
        "from calc import add\n\ndef test_add():\n    assert add(2, 3) == 5\n",
        encoding="utf-8",
    )

    storage = Storage(str(tmp_path / "test.sqlite3"), reports_dir=str(tmp_path / "reports"))
    cfg = {
        "FIXPILOT_MODEL": "mock-model",
        "FIXPILOT_MAX_RETRIES": 2,
        "FIXPILOT_TIMEOUT_SECONDS": 30,
        "FIXPILOT_APPROVAL_REQUIRED": False,
        "FIXPILOT_ALLOW_UNSAFE_LOCAL_EXECUTION": True,
    }
    engine = WorkflowEngine(
        config=cfg,
        storage=storage,
        llm_provider=MockLLMProvider(),
        executor=LocalExecutor(cfg),
    )

    result = engine.execute(proj, auto_approve=True)
    assert str(result["status"]).upper() == "SUCCESS"
