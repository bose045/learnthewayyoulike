from __future__ import annotations

import ast

from ltwyl.core.entities import SyntaxObservation


class PythonAstSyntaxAnalyzer:
    name = "python_ast_v1"
    version = "1.0"
    language = "python"

    def analyze(self, user_id: int, task_id: str, code: str, passed: bool) -> list[SyntaxObservation]:
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return [
                self._observation(user_id, task_id, "syntax_error", "Syntax Error", passed, code[:120], 0.7)
            ]

        found: dict[str, str] = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                found["function_def"] = "Function Definition"
            elif isinstance(node, ast.Return):
                found["return"] = "Return Statement"
            elif isinstance(node, ast.If):
                found["if"] = "Conditional"
            elif isinstance(node, (ast.For, ast.While)):
                found["loop"] = "Loop"
            elif isinstance(node, ast.ListComp):
                found["list_comprehension"] = "List Comprehension"
            elif isinstance(node, ast.Dict):
                found["dict_literal"] = "Dictionary Literal"
            elif isinstance(node, ast.JoinedStr):
                found["f_string"] = "F-string"
            elif isinstance(node, ast.Call):
                name = _call_name(node)
                if name in {"len", "sum", "min", "max", "range"}:
                    found[f"builtin_{name}"] = f"{name}()"
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                found["import"] = "Import"

        return [
            self._observation(user_id, task_id, syntax_id, label, passed, code[:120], 1.0)
            for syntax_id, label in sorted(found.items())
        ]

    def _observation(
        self,
        user_id: int,
        task_id: str,
        syntax_id: str,
        label: str,
        passed: bool,
        snippet: str,
        confidence: float,
    ) -> SyntaxObservation:
        return SyntaxObservation(
            user_id=user_id,
            task_id=task_id,
            language=self.language,
            syntax_id=syntax_id,
            label=label,
            passed=passed,
            snippet=snippet,
            model_name=self.name,
            model_version=self.version,
            confidence=confidence,
        )


def _call_name(node: ast.Call) -> str:
    if isinstance(node.func, ast.Name):
        return node.func.id
    if isinstance(node.func, ast.Attribute):
        return node.func.attr
    return ""
