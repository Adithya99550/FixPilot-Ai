"""Unit tests for PatchApplier validation and application."""

from pathlib import Path
from fixpilot.patching.validator import PatchApplier


def test_patch_applier_rejects_traversal(tmp_path: Path):
    applier = PatchApplier({})
    bad_patch = (
        "--- a/../secret.py\n"
        "+++ b/../secret.py\n"
        "@@ -1,1 +1,1 @@\n"
        "-x = 1\n"
        "+x = 2\n"
    )
    ok, msg = applier.validate_patch(bad_patch, tmp_path)
    assert ok is False
    assert msg


def test_patch_applier_applies_valid_diff(tmp_path: Path):
    target = tmp_path / "calc.py"
    target.write_text("def add(a, b):\n    return a + b + 1\n", encoding="utf-8")

    applier = PatchApplier({})
    good_patch = (
        "--- a/calc.py\n"
        "+++ b/calc.py\n"
        "@@ -1,2 +1,2 @@\n"
        " def add(a, b):\n"
        "-    return a + b + 1\n"
        "+    return a + b\n"
    )
    ok, _ = applier.validate_patch(good_patch, tmp_path)
    assert ok is True

    applied, msg, _ = applier.apply_patch(good_patch, tmp_path, create_backup=False)
    assert applied is True, msg
    assert "return a + b\n" in target.read_text(encoding="utf-8")
