"""Unit tests for StaticAnalyzer."""

from pathlib import Path
from fixpilot.diagnostics.static_analyzer import analyze_static


def test_static_analyzer_counts_lines_and_finds_bugs(tmp_path: Path):
    sample = tmp_path / "buggy.py"
    sample.write_text(
        "def bad(items=[]):\n"
        "    try:\n"
        "        x = 1 / 0\n"
        "        return x\n"
        "        y = 2\n"
        "    except:\n"
        "        pass\n",
        encoding="utf-8",
    )

    result = analyze_static(tmp_path)
    assert result.files_inspected == 1
    assert result.lines_checked > 0

    bug_types = {b.bug_type for b in result.bugs}
    assert "MutableDefaultArg" in bug_types
    assert "DivisionByZero" in bug_types
    assert "UnreachableCode" in bug_types
    assert "BareExcept" in bug_types
    assert "EmptyExcept" in bug_types


def test_static_analyzer_ignores_list_indexing_and_dict_writes(tmp_path: Path):
    sample = tmp_path / "clean.py"
    sample.write_text(
        "def ok(arr, data):\n"
        "    data['key'] = arr[0]\n"
        "    return arr[1:]\n",
        encoding="utf-8",
    )

    result = analyze_static(tmp_path)
    assert result.issues_count == 0
    assert result.lines_checked > 0
