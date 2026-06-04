from __future__ import annotations

import re

from ltwyl.core.entities import SyntaxObservation


TOKEN_PATTERNS = {
    "include": (r"^\s*#include", "Include Directive"),
    "vector": (r"\bstd::vector\b|\bvector\s*<", "Vector"),
    "string": (r"\bstd::string\b|\bstring\b", "String"),
    "function": (r"\b(?:int|double|float|bool|void|std::string|string)\s+\w+\s*\(", "Function Definition"),
    "return": (r"\breturn\b", "Return Statement"),
    "if": (r"\bif\s*\(", "Conditional"),
    "loop": (r"\b(for|while)\s*\(", "Loop"),
    "const_reference": (r"\bconst\b[^;\n]*&", "Const Reference"),
    "std_algorithm": (r"\bstd::(?:clamp|sort|find|accumulate|min|max)\b", "STL Algorithm"),
}


class CppTokenSyntaxAnalyzer:
    name = "cpp_tokens_v1"
    version = "1.0"
    language = "cpp"

    def analyze(self, user_id: int, task_id: str, code: str, passed: bool) -> list[SyntaxObservation]:
        observations: list[SyntaxObservation] = []
        for syntax_id, (pattern, label) in TOKEN_PATTERNS.items():
            if re.search(pattern, code, flags=re.MULTILINE):
                observations.append(
                    SyntaxObservation(
                        user_id=user_id,
                        task_id=task_id,
                        language=self.language,
                        syntax_id=syntax_id,
                        label=label,
                        passed=passed,
                        snippet=code[:120],
                        model_name=self.name,
                        model_version=self.version,
                    )
                )
        return observations
