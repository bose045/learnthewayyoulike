from __future__ import annotations

from collections import Counter

from ltwyl.models import Task


DEFAULT_LIBRARY_SIZE = 1000
LANGUAGES = ("python", "cpp")
LEVELS = tuple(range(1, 11))


PYTHON_TASK_KINDS = (
    "string_suffix",
    "numeric_clamp",
    "list_count_threshold",
    "list_sum_window",
    "dict_frequency",
    "scientific_normalize",
)

CPP_TASK_KINDS = (
    "numeric_clamp",
    "vector_count_threshold",
    "vector_sum_window",
    "string_suffix",
    "vector_find_first",
    "scientific_scale",
)


def build_builtin_library(count: int = DEFAULT_LIBRARY_SIZE) -> dict[str, Task]:
    tasks: dict[str, Task] = {}
    index = 0
    while len(tasks) < count:
        language = LANGUAGES[index % len(LANGUAGES)]
        level = LEVELS[(index // len(LANGUAGES)) % len(LEVELS)]
        kind = _kind_for(language, index)
        variant = index // (len(LANGUAGES) * len(LEVELS))
        task = _python_task(kind, level, variant) if language == "python" else _cpp_task(kind, level, variant)
        tasks[task.id] = task
        index += 1
    return tasks


def library_stats(tasks: dict[str, Task]) -> dict[str, object]:
    by_language = Counter(task.language for task in tasks.values())
    by_level = Counter(task.difficulty_level for task in tasks.values())
    by_source = Counter(str(task.source.get("name", "local_authored")) for task in tasks.values())
    by_visibility = Counter(task.visibility for task in tasks.values())
    by_concept = Counter(concept for task in tasks.values() for concept in task.concepts)
    return {
        "count": len(tasks),
        "by_language": dict(sorted(by_language.items())),
        "by_level": dict(sorted(by_level.items())),
        "by_source": dict(sorted(by_source.items())),
        "by_visibility": dict(sorted(by_visibility.items())),
        "top_concepts": dict(by_concept.most_common(20)),
    }


def _kind_for(language: str, index: int) -> str:
    kinds = PYTHON_TASK_KINDS if language == "python" else CPP_TASK_KINDS
    return kinds[(index // (len(LANGUAGES) * len(LEVELS))) % len(kinds)]


def _difficulty_label(level: int) -> str:
    if level <= 3:
        return "easy"
    if level <= 7:
        return "medium"
    return "hard"


def _base_source(kind: str, variant: int) -> dict[str, object]:
    return {
        "name": "builtin_template_library",
        "license": "project-local-generated",
        "original_id": f"{kind}.{variant}",
        "url": "",
        "citation": "Generated locally from ltwyl deterministic templates.",
    }


def _visibility(level: int, variant: int) -> str:
    return "diagnostic_candidate" if level <= 4 and variant < 5 else "hidden_library"


def _task_id(language: str, level: int, kind: str, variant: int) -> str:
    return f"builtin.{language}.level_{level:02d}.{kind}.{variant:03d}"


def _python_task(kind: str, level: int, variant: int) -> Task:
    if kind == "string_suffix":
        suffix = ["!", "?", ".", "++", "::"][variant % 5]
        fn = f"add_suffix_{variant}"
        return _python(
            kind,
            level,
            variant,
            f"Add Suffix {variant}",
            ["strings", "functions"],
            ["function_def", "return", "f_string"],
            f"Implement {fn}(text). Return text with the suffix {suffix!r} appended.",
            f"def {fn}(text):\n    pass\n",
            [
                f"from solution import {fn}\n\ndef test_visible():\n    assert {fn}('code') == 'code{suffix}'",
            ],
            [
                f"from solution import {fn}\n\ndef test_empty():\n    assert {fn}('') == '{suffix}'\n\ndef test_spaces():\n    assert {fn}('data set') == 'data set{suffix}'",
            ],
        )
    if kind == "numeric_clamp":
        fn = f"clamp_to_band_{variant}"
        low = -(variant % 7)
        high = low + level + 3
        return _python(
            kind,
            level,
            variant,
            f"Clamp To Band {variant}",
            ["numbers", "conditionals", "functions"],
            ["function_def", "return", "if"],
            f"Implement {fn}(value). Clamp value into the inclusive range [{low}, {high}].",
            f"def {fn}(value):\n    pass\n",
            [
                f"from solution import {fn}\n\ndef test_visible():\n    assert {fn}({low - 2}) == {low}\n    assert {fn}({low + 1}) == {low + 1}",
            ],
            [
                f"from solution import {fn}\n\ndef test_high():\n    assert {fn}({high + 5}) == {high}\n\ndef test_boundary():\n    assert {fn}({high}) == {high}",
            ],
        )
    if kind == "list_count_threshold":
        fn = f"count_at_least_{variant}"
        threshold = (variant % 9) - 2
        return _python(
            kind,
            level,
            variant,
            f"Count At Least {threshold}",
            ["lists", "loops", "conditionals", "aggregation"],
            ["function_def", "return", "loop", "if"],
            f"Implement {fn}(values). Count how many numbers are greater than or equal to {threshold}.",
            f"def {fn}(values):\n    pass\n",
            [
                f"from solution import {fn}\n\ndef test_visible():\n    assert {fn}([{threshold - 1}, {threshold}, {threshold + 2}]) == 2",
            ],
            [
                f"from solution import {fn}\n\ndef test_empty():\n    assert {fn}([]) == 0\n\ndef test_all_low():\n    assert {fn}([{threshold - 3}, {threshold - 2}]) == 0",
            ],
        )
    if kind == "list_sum_window":
        fn = f"sum_every_window_{variant}"
        window = 2 + (variant % 4)
        return _python(
            kind,
            level,
            variant,
            f"Sum Windows Of {window}",
            ["lists", "loops", "aggregation", "edge-cases"],
            ["function_def", "return", "loop", "builtin_sum"],
            f"Implement {fn}(values). Return a list containing the sum of every contiguous window of size {window}.",
            f"def {fn}(values):\n    pass\n",
            [
                f"from solution import {fn}\n\ndef test_visible():\n    assert {fn}([1, 2, 3, 4]) == {[sum([1,2,3,4][i:i+window]) for i in range(max(0, 5-window))]}",
            ],
            [
                f"from solution import {fn}\n\ndef test_short():\n    assert {fn}([1]) == []\n\ndef test_negative():\n    assert {fn}([-1, 2, -3, 4, 5]) == {[sum([-1,2,-3,4,5][i:i+window]) for i in range(max(0, 6-window))]}",
            ],
        )
    if kind == "dict_frequency":
        fn = f"frequency_map_{variant}"
        return _python(
            kind,
            level,
            variant,
            f"Frequency Map {variant}",
            ["dicts", "loops", "aggregation"],
            ["function_def", "return", "loop", "dict_literal"],
            f"Implement {fn}(items). Return a dictionary mapping each item to its count.",
            f"def {fn}(items):\n    pass\n",
            [
                f"from solution import {fn}\n\ndef test_visible():\n    assert {fn}(['a', 'b', 'a']) == {{'a': 2, 'b': 1}}",
            ],
            [
                f"from solution import {fn}\n\ndef test_empty():\n    assert {fn}([]) == {{}}\n\ndef test_numbers():\n    assert {fn}([1, 1, 2, 3, 3, 3]) == {{1: 2, 2: 1, 3: 3}}",
            ],
        )
    fn = f"normalize_by_max_{variant}"
    return _python(
        kind,
        level,
        variant,
        f"Normalize By Max {variant}",
        ["scientific", "lists", "numbers", "edge-cases"],
        ["function_def", "return", "loop", "builtin_max"],
        f"Implement {fn}(values). Divide each value by the largest absolute value. Return [] for empty input and zeros unchanged when the max absolute value is 0.",
        f"def {fn}(values):\n    pass\n",
        [
            f"from solution import {fn}\n\ndef test_visible():\n    assert {fn}([2, 4]) == [0.5, 1.0]",
        ],
        [
            f"from solution import {fn}\n\ndef test_empty():\n    assert {fn}([]) == []\n\ndef test_zero():\n    assert {fn}([0, 0]) == [0, 0]\n\ndef test_negative():\n    assert {fn}([-2, 4]) == [-0.5, 1.0]",
        ],
    )


def _cpp_task(kind: str, level: int, variant: int) -> Task:
    if kind == "numeric_clamp":
        fn = f"clamp_to_band_{variant}"
        low = -(variant % 7)
        high = low + level + 3
        return _cpp(
            kind,
            level,
            variant,
            f"Clamp To Band {variant}",
            ["numbers", "conditionals", "functions"],
            ["function", "return", "if"],
            f"Implement {fn}(value). Clamp value into the inclusive range [{low}, {high}].",
            f"int {fn}(int value) {{\n    return value;\n}}\n",
            [
                f"#include <cassert>\nint {fn}(int value);\nint main() {{ assert({fn}({low - 2}) == {low}); assert({fn}({low + 1}) == {low + 1}); return 0; }}",
            ],
            [
                f"#include <cassert>\nint {fn}(int value);\nint main() {{ assert({fn}({high + 5}) == {high}); assert({fn}({high}) == {high}); return 0; }}",
            ],
        )
    if kind == "vector_count_threshold":
        fn = f"count_at_least_{variant}"
        threshold = (variant % 9) - 2
        return _cpp(
            kind,
            level,
            variant,
            f"Count At Least {threshold}",
            ["vectors", "loops", "conditionals", "aggregation"],
            ["function", "return", "loop", "if", "vector", "const_reference"],
            f"Implement {fn}(values). Count how many numbers are greater than or equal to {threshold}.",
            f"#include <vector>\n\nint {fn}(const std::vector<int>& values) {{\n    return 0;\n}}\n",
            [
                f"#include <cassert>\n#include <vector>\nint {fn}(const std::vector<int>& values);\nint main() {{ assert({fn}(std::vector<int>{{{threshold - 1}, {threshold}, {threshold + 2}}}) == 2); return 0; }}",
            ],
            [
                f"#include <cassert>\n#include <vector>\nint {fn}(const std::vector<int>& values);\nint main() {{ assert({fn}(std::vector<int>{{}}) == 0); assert({fn}(std::vector<int>{{{threshold - 3}, {threshold - 2}}}) == 0); return 0; }}",
            ],
        )
    if kind == "vector_sum_window":
        fn = f"sum_every_window_{variant}"
        window = 2 + (variant % 4)
        visible = [sum([1, 2, 3, 4][i : i + window]) for i in range(max(0, 5 - window))]
        hidden = [sum([-1, 2, -3, 4, 5][i : i + window]) for i in range(max(0, 6 - window))]
        return _cpp(
            kind,
            level,
            variant,
            f"Sum Windows Of {window}",
            ["vectors", "loops", "aggregation", "edge-cases"],
            ["function", "return", "loop", "vector", "const_reference"],
            f"Implement {fn}(values). Return sums of every contiguous window of size {window}.",
            f"#include <vector>\n\nstd::vector<int> {fn}(const std::vector<int>& values) {{\n    return {{}};\n}}\n",
            [
                f"#include <cassert>\n#include <vector>\nstd::vector<int> {fn}(const std::vector<int>& values);\nint main() {{ assert({fn}(std::vector<int>{{1, 2, 3, 4}}) == std::vector<int>{{{_cpp_values(visible)}}}); return 0; }}",
            ],
            [
                f"#include <cassert>\n#include <vector>\nstd::vector<int> {fn}(const std::vector<int>& values);\nint main() {{ assert({fn}(std::vector<int>{{1}}) == std::vector<int>{{}}); assert({fn}(std::vector<int>{{-1, 2, -3, 4, 5}}) == std::vector<int>{{{_cpp_values(hidden)}}}); return 0; }}",
            ],
        )
    if kind == "string_suffix":
        suffix = ["!", "?", ".", "++", "::"][variant % 5]
        fn = f"add_suffix_{variant}"
        return _cpp(
            kind,
            level,
            variant,
            f"Add Suffix {variant}",
            ["strings", "functions"],
            ["function", "return", "string", "const_reference"],
            f"Implement {fn}(text). Return text with the suffix {suffix!r} appended.",
            f"#include <string>\n\nstd::string {fn}(const std::string& text) {{\n    return text;\n}}\n",
            [
                f"#include <cassert>\n#include <string>\nstd::string {fn}(const std::string& text);\nint main() {{ assert({fn}(\"code\") == \"code{suffix}\"); return 0; }}",
            ],
            [
                f"#include <cassert>\n#include <string>\nstd::string {fn}(const std::string& text);\nint main() {{ assert({fn}(\"\") == \"{suffix}\"); assert({fn}(\"data set\") == \"data set{suffix}\"); return 0; }}",
            ],
        )
    if kind == "vector_find_first":
        fn = f"find_first_at_least_{variant}"
        threshold = variant % 10
        return _cpp(
            kind,
            level,
            variant,
            f"Find First At Least {threshold}",
            ["vectors", "loops", "conditionals"],
            ["function", "return", "loop", "if", "vector", "const_reference"],
            f"Implement {fn}(values). Return the index of the first value >= {threshold}, or -1 if none exists.",
            f"#include <vector>\n\nint {fn}(const std::vector<int>& values) {{\n    return -1;\n}}\n",
            [
                f"#include <cassert>\n#include <vector>\nint {fn}(const std::vector<int>& values);\nint main() {{ assert({fn}(std::vector<int>{{{threshold - 1}, {threshold + 1}}}) == 1); return 0; }}",
            ],
            [
                f"#include <cassert>\n#include <vector>\nint {fn}(const std::vector<int>& values);\nint main() {{ assert({fn}(std::vector<int>{{}}) == -1); assert({fn}(std::vector<int>{{{threshold - 3}, {threshold - 2}}}) == -1); return 0; }}",
            ],
        )
    fn = f"scale_by_max_{variant}"
    return _cpp(
        kind,
        level,
        variant,
        f"Scale By Max {variant}",
        ["scientific", "vectors", "numbers", "edge-cases"],
        ["function", "return", "loop", "vector", "const_reference"],
        f"Implement {fn}(values). Return each value divided by the largest absolute value. Return an empty vector for empty input and zeros unchanged when max absolute value is 0.",
        f"#include <vector>\n\nstd::vector<double> {fn}(const std::vector<double>& values) {{\n    return {{}};\n}}\n",
        [
            f"#include <cassert>\n#include <vector>\nstd::vector<double> {fn}(const std::vector<double>& values);\nint main() {{ auto out = {fn}(std::vector<double>{{2, 4}}); assert(out == std::vector<double>{{0.5, 1.0}}); return 0; }}",
        ],
        [
            f"#include <cassert>\n#include <vector>\nstd::vector<double> {fn}(const std::vector<double>& values);\nint main() {{ assert({fn}(std::vector<double>{{}}).empty()); assert({fn}(std::vector<double>{{0, 0}}) == std::vector<double>{{0, 0}}); return 0; }}",
        ],
    )


def _python(
    kind: str,
    level: int,
    variant: int,
    title: str,
    concepts: list[str],
    syntax_targets: list[str],
    prompt: str,
    starter_code: str,
    visible_tests: list[str],
    hidden_tests: list[str],
) -> Task:
    return _task("python", kind, level, variant, title, concepts, syntax_targets, prompt, "solution.py", starter_code, visible_tests, hidden_tests)


def _cpp(
    kind: str,
    level: int,
    variant: int,
    title: str,
    concepts: list[str],
    syntax_targets: list[str],
    prompt: str,
    starter_code: str,
    visible_tests: list[str],
    hidden_tests: list[str],
) -> Task:
    return _task("cpp", kind, level, variant, title, concepts, syntax_targets, prompt, "solution.cpp", starter_code, visible_tests, hidden_tests)


def _task(
    language: str,
    kind: str,
    level: int,
    variant: int,
    title: str,
    concepts: list[str],
    syntax_targets: list[str],
    prompt: str,
    entrypoint: str,
    starter_code: str,
    visible_tests: list[str],
    hidden_tests: list[str],
) -> Task:
    task_id = _task_id(language, level, kind, variant)
    return Task(
        id=task_id,
        title=f"{title} L{level}",
        language=language,  # type: ignore[arg-type]
        difficulty=_difficulty_label(level),  # type: ignore[arg-type]
        topics=concepts,
        track="builtin-library",
        prompt=prompt,
        entrypoint=entrypoint,
        starter_code=starter_code,
        visible_tests=visible_tests,
        hidden_tests=hidden_tests,
        domain="coding",
        difficulty_level=level,
        difficulty_confidence=0.82,
        concepts=concepts,
        syntax_targets=syntax_targets,
        algorithm_tags=_algorithm_tags(level, concepts),
        prerequisites=_prerequisites(level, concepts),
        instructions=_instructions(level, concepts),
        hints=_hints(language, concepts),
        source=_base_source(kind, variant),
        visibility=_visibility(level, variant),
        validation_status="generated_validated_shape",
        metadata={"template_kind": kind, "variant": variant, "difficulty_model": "template_rubric_v1"},
    )


def _algorithm_tags(level: int, concepts: list[str]) -> list[str]:
    tags = ["direct-implementation"]
    if "aggregation" in concepts:
        tags.append("aggregation")
    if "edge-cases" in concepts or level >= 5:
        tags.append("edge-case-handling")
    if level >= 8:
        tags.append("multi-step-reasoning")
    return tags


def _prerequisites(level: int, concepts: list[str]) -> list[str]:
    prereqs = ["functions"]
    if level >= 3 and any(concept in concepts for concept in {"lists", "vectors"}):
        prereqs.append("loops")
    if level >= 5:
        prereqs.append("conditionals")
    return sorted(set(prereq for prereq in prereqs if prereq in concepts or prereq == "functions"))


def _instructions(level: int, concepts: list[str]) -> list[str]:
    instructions = ["Read the function signature and return exactly what the tests expect."]
    if "edge-cases" in concepts or level >= 4:
        instructions.append("Handle empty inputs and boundary values before the general case.")
    if level >= 6:
        instructions.append("Prefer a clear helper variable for intermediate results.")
    if level >= 8:
        instructions.append("Think through the algorithm before writing code; keep the implementation deterministic.")
    return instructions


def _hints(language: str, concepts: list[str]) -> list[str]:
    hints = []
    if "strings" in concepts:
        hints.append("String concatenation is enough; no parsing is required.")
    if "lists" in concepts:
        hints.append("A loop or list comprehension can build the answer one item at a time.")
    if "vectors" in concepts:
        hints.append("Use const references for input vectors and return a new value rather than mutating tests.")
    if "conditionals" in concepts:
        hints.append("Check low and high boundary cases explicitly.")
    if language == "cpp":
        hints.append("Include the standard headers needed by your function.")
    return hints


def _cpp_values(values: list[int]) -> str:
    return ", ".join(str(value) for value in values)
