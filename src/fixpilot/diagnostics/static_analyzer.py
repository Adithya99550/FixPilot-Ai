"""FixPilot AI Static Python Bug Analyzer.

Detects bugs in Python code without running tests using AST analysis.
"""

import ast
import os
from pathlib import Path
from typing import Any

from fixpilot.schemas.python import StaticAnalysisResult, PythonBugInspection


class StaticAnalyzer:
    """Static Python bug analyzer using AST."""

    def __init__(self):
        self.bugs: list[PythonBugInspection] = []

    def analyze_project(self, project_path: Path) -> StaticAnalysisResult:
        """Analyze all Python files in a project for bugs."""
        self.bugs = []
        python_files = list(project_path.rglob("*.py"))
        python_files = [f for f in python_files if not self._is_excluded(f, project_path)]

        files_inspected = 0
        lines_checked = 0

        for py_file in python_files:
            try:
                content = py_file.read_text(encoding="utf-8")
                lines_checked += len(content.splitlines())
                tree = ast.parse(content)
                files_inspected += 1
                self._visit_file(py_file, project_path, content, tree)
            except SyntaxError:
                # Add syntax error as a bug
                self.bugs.append(PythonBugInspection(
                    file_path=str(py_file.relative_to(project_path)),
                    line_number=1,
                    bug_type="SyntaxError",
                    description=f"Syntax error in {py_file.name}",
                    severity="high",
                ))
            except Exception:
                continue

        return StaticAnalysisResult(
            summary=f"Found {len(self.bugs)} potential issues in {files_inspected} files",
            bugs=self.bugs,
            issues_count=len(self.bugs),
            files_inspected=files_inspected,
            lines_checked=lines_checked,
        )

    def _is_excluded(self, path: Path, root: Path) -> bool:
        """Check if a file should be excluded."""
        rel = path.relative_to(root)
        parts = rel.parts
        exclude_dirs = {
            ".git", ".venv", "venv", ".env", "node_modules", "__pycache__",
            "build", "dist", "*.egg-info", ".pytest_cache", ".mypy_cache",
        }
        for part in parts:
            if part in exclude_dirs:
                return True
        if path.name.startswith("."):
            return True
        return False

    def _visit_file(self, file_path: Path, root: Path, content: str, tree: ast.AST):
        """Visit a single Python file and find bugs."""
        rel_path = str(file_path.relative_to(root))
        lines = content.splitlines()

        # Check each node
        for node in ast.walk(tree):
            # 1. Bare except: (catches all exceptions including KeyboardInterrupt)
            if isinstance(node, ast.ExceptHandler) and node.type is None:
                self._add_bug(rel_path, node.lineno, "BareExcept",
                    "Bare 'except:' catches all exceptions including KeyboardInterrupt and SystemExit",
                    "Use 'except Exception:' or specific exception types",
                    "medium")

            # 2. Unused imports (simple check)
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                for alias in node.names:
                    name = alias.asname or alias.name
                    if name.startswith("_"):
                        continue
                    # Check if used elsewhere in file (simple string check)
                    if name not in content.replace(f"import {alias.name}", "").replace(f"from ", ""):
                        pass  # Too simple, skip for now

            # 3. Mutable default argument
            if isinstance(node, ast.FunctionDef):
                for default in node.args.defaults:
                    if isinstance(default, (ast.List, ast.Dict, ast.Set, ast.Call)):
                        if isinstance(default, ast.Call) and isinstance(default.func, ast.Name):
                            if default.func.id not in ("list", "dict", "set", "frozenset"):
                                continue
                        self._add_bug(rel_path, node.lineno, "MutableDefaultArg",
                            f"Mutable default argument in function '{node.name}'",
                            "Use None as default and create mutable inside function",
                            "medium")

            # 4. Unreachable code after return/raise/break/continue
            self._check_unreachable(rel_path, lines, node)

            # 5. Accessing dict key without check (only string-key reads, not assignments/list slices)
            if isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Load):
                if isinstance(node.value, ast.Name) and isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, str):
                    self._add_bug(rel_path, node.lineno, "DictKeyAccess",
                        f"Direct dict key access '{ast.unparse(node) if hasattr(ast, 'unparse') else '...'}' may raise KeyError",
                        "Use .get() or check 'key in dict' first",
                        "low")

            # 6. Division by zero risk
            if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod)):
                if isinstance(node.right, ast.Constant) and node.right.value == 0:
                    self._add_bug(rel_path, node.lineno, "DivisionByZero",
                        "Division by zero",
                        "Check divisor is not zero",
                        "high")

            # 7. Assert with side effect
            if isinstance(node, ast.Assert):
                for n in ast.walk(node.test):
                    if isinstance(n, (ast.Call, ast.Assign, ast.AugAssign)):
                        self._add_bug(rel_path, node.lineno, "AssertSideEffect",
                            "Assert statement contains side effects",
                            "Assert should not have side effects (removed with -O flag)",
                            "medium")

            # 8. Empty except block
            if isinstance(node, ast.ExceptHandler):
                if len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                    self._add_bug(rel_path, node.lineno, "EmptyExcept",
                        "Empty except block silently swallows exceptions",
                        "At least log the exception or re-raise",
                        "medium")

            # 9. Not implemented / TODO in production
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
                if isinstance(node.value.value, str):
                    val = node.value.value.upper()
                    if any(kw in val for kw in ["TODO", "FIXME", "HACK", "XXX", "NOT IMPLEMENTED"]):
                        self._add_bug(rel_path, node.lineno, "CodeSmell",
                            f"Code comment: {node.value.value[:50]}",
                            "Address TODOs/FIXMEs before production",
                            "low")

            # 10. Compare with True/False/None using ==
            if isinstance(node, ast.Compare):
                for op, comparator in zip(node.ops, node.comparators):
                    if isinstance(op, (ast.Eq, ast.NotEq)):
                        if isinstance(comparator, ast.Constant):
                            if comparator.value in (True, False, None):
                                self._add_bug(rel_path, node.lineno, "CompareWithConst",
                                    f"Comparison with {comparator.value} using ==/!=",
                                    f"Use 'is {comparator.value}' or 'is not {comparator.value}'",
                                    "low")

    def _check_unreachable(self, rel_path: str, lines: list[str], node: ast.AST):
        """Check for unreachable code after return/raise/break/continue."""
        terminators = (ast.Return, ast.Raise, ast.Break, ast.Continue)
        for attr in ("body", "orelse", "finalbody"):
            stmts = getattr(node, attr, None)
            if not isinstance(stmts, list) or len(stmts) < 2:
                continue
            for idx, stmt in enumerate(stmts[:-1]):
                if isinstance(stmt, terminators):
                    next_stmt = stmts[idx + 1]
                    self._add_bug(
                        rel_path,
                        next_stmt.lineno,
                        "UnreachableCode",
                        f"Unreachable code after '{type(stmt).__name__.lower()}' statement",
                        "Remove or refactor dead code after control-flow terminator",
                        "medium",
                    )
                    break

    def _add_bug(self, file_path: str, line: int, bug_type: str,
                 description: str, evidence: str, severity: str):
        """Add a bug to the list."""
        self.bugs.append(PythonBugInspection(
            file_path=file_path,
            line_number=line,
            bug_type=bug_type,
            description=description,
            evidence=evidence,
            severity=severity,
        ))


def analyze_static(project_path: Path) -> StaticAnalysisResult:
    """Convenience function to analyze a project."""
    analyzer = StaticAnalyzer()
    return analyzer.analyze_project(project_path)
