"""Python-specific schemas for FixPilot AI."""

from pydantic import BaseModel, Field
from typing import List, Optional


class PythonBugInspection(BaseModel):
    """Python file inspection result."""

    file_path: str
    line_number: int
    bug_type: str
    description: str
    evidence: str = ""
    severity: str = "medium"


class StaticAnalysisResult(BaseModel):
    """Result of static Python analysis."""

    summary: str = ""
    bugs: list[PythonBugInspection] = []
    issues_count: int = 0
    files_inspected: int = 0
    lines_checked: int = 0


class DiagnosticEvidence(BaseModel):
    """Evidence from diagnostic parsing (test failures, static analysis)."""

    summary: str
    exception_type: str
    exception_message: str
    failing_test: Optional[str] = None
    traceback: str = ""
    file_references: List[str] = []
    line_range: tuple[int, int] = (0, 0)
    snippet: str = ""
    redacting: bool = False
    language: str = "python"
    test_framework: str = "pytest"
