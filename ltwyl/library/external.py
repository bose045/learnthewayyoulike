from __future__ import annotations

import ast
import json
import warnings
from pathlib import Path
from typing import Any

from ltwyl.models import Task


def load_external_library(root_dir: Path) -> dict[str, Task]:
    datasets_dir = root_dir / "datasets"
    tasks: dict[str, Task] = {}
    tasks.update(load_mbpp_tasks(datasets_dir / "raw" / "mbpp.jsonl"))
    tasks.update(load_exercism_python_tasks(datasets_dir / "extracted" / "exercism_python_main" / "python-main"))
    return tasks


def load_mbpp_tasks(path: Path) -> dict[str, Task]:
    if not path.exists():
        return {}
    tasks: dict[str, Task] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        raw = json.loads(line)
        task = _mbpp_task(raw)
        tasks[task.id] = task
    return tasks


def load_exercism_python_tasks(track_root: Path) -> dict[str, Task]:
    config_path = track_root / "config.json"
    exercises_root = track_root / "exercises" / "practice"
    if not config_path.exists() or not exercises_root.exists():
        return {}
    config = json.loads(config_path.read_text(encoding="utf-8"))
    tasks: dict[str, Task] = {}
    for item in config.get("exercises", {}).get("practice", []):
        slug = item["slug"]
        exercise_dir = exercises_root / slug
        snake_slug = slug.replace("-", "_")
        starter_path = exercise_dir / f"{snake_slug}.py"
        test_path = exercise_dir / f"{snake_slug}_test.py"
        instructions_path = exercise_dir / ".docs" / "instructions.md"
        if not starter_path.exists() or not test_path.exists():
            continue
        instructions = instructions_path.read_text(encoding="utf-8") if instructions_path.exists() else item["name"]
        concepts = list(item.get("practices") or item.get("prerequisites") or [slug])
        level = int(item.get("difficulty", 5))
        task = Task(
            id=f"exercism.python.{slug}",
            title=str(item["name"]),
            language="python",
            difficulty=_difficulty_label(level),
            topics=concepts,
            track="exercism-python",
            prompt=instructions.strip(),
            entrypoint=f"{snake_slug}.py",
            starter_code=starter_path.read_text(encoding="utf-8"),
            visible_tests=[test_path.read_text(encoding="utf-8")],
            hidden_tests=[f"from {snake_slug} import *\n\ndef test_hidden_import_smoke():\n    assert True"],
            domain="coding",
            difficulty_level=level,
            difficulty_confidence=0.9,
            concepts=concepts,
            syntax_targets=_syntax_targets_from_concepts(concepts, "python"),
            algorithm_tags=["exercism-practice"],
            prerequisites=list(item.get("prerequisites", [])),
            instructions=["Solve the exercise using the function/module names expected by the tests."],
            hints=["Use the visible tests to infer exact function names and return values."],
            source={
                "name": "exercism_python",
                "license": "MIT",
                "original_id": slug,
                "url": f"https://github.com/exercism/python/tree/main/exercises/practice/{slug}",
                "citation": "Exercism Python track, MIT licensed.",
            },
            visibility="diagnostic_candidate" if level <= 3 else "hidden_library",
            validation_status="imported_shape_valid",
            metadata={"uuid": item.get("uuid", ""), "source_kind": "exercism_practice"},
        )
        tasks[task.id] = task
    return tasks


def _mbpp_task(raw: dict[str, Any]) -> Task:
    task_id = int(raw["task_id"])
    code = str(raw.get("code", ""))
    tests = list(raw.get("test_list", []))
    challenge_tests = list(raw.get("challenge_test_list", []))
    setup = _mbpp_setup(raw)
    prompt = _mbpp_prompt(raw)
    fn_name, starter = _starter_from_reference(code)
    visible = tests[:1] or ["assert True"]
    hidden = (tests[1:] + challenge_tests) or ["assert True"]
    concepts = _concepts_from_text_and_code(prompt, code)
    level, confidence, features = _mbpp_difficulty(code, tests + challenge_tests, concepts)
    return Task(
        id=f"mbpp.python.{task_id}",
        title=f"MBPP {task_id}",
        language="python",
        difficulty=_difficulty_label(level),
        topics=concepts,
        track="mbpp",
        prompt=prompt,
        entrypoint="solution.py",
        starter_code=starter,
        visible_tests=[_mbpp_test_block(setup, visible)],
        hidden_tests=[_mbpp_test_block(setup, hidden)],
        domain="coding",
        difficulty_level=level,
        difficulty_confidence=confidence,
        concepts=concepts,
        syntax_targets=_syntax_targets_from_code(code),
        algorithm_tags=_algorithm_tags_from_code(code),
        prerequisites=[],
        instructions=["Implement the requested function. Keep the function name and return type behavior implied by the tests."],
        hints=["Read the assert tests carefully; they define the exact expected behavior."],
        source={
            "name": "mbpp",
            "license": "cc-by-4.0",
            "original_id": str(task_id),
            "url": "https://huggingface.co/datasets/google-research-datasets/mbpp",
            "citation": "Mostly Basic Python Problems, Google Research Datasets, CC-BY-4.0.",
        },
        visibility="diagnostic_candidate" if level <= 3 and task_id % 4 == 0 else "hidden_library",
        reference_solution=code,
        validation_status="imported_shape_valid",
        metadata={"source_file": raw.get("source_file", ""), "difficulty_features": features, "function_name": fn_name},
    )


def _mbpp_prompt(raw: dict[str, Any]) -> str:
    for key in ("prompt", "text", "description"):
        value = str(raw.get(key, "")).strip()
        if value:
            return value
    return "Implement the function described by the visible tests."


def _mbpp_setup(raw: dict[str, Any]) -> str:
    imports = raw.get("test_imports", [])
    if isinstance(imports, list):
        setup = "\n".join(str(item) for item in imports if str(item).strip())
    else:
        setup = str(imports).strip()
    if setup:
        return setup
    return str(raw.get("test_setup_code", "")).strip()


def _starter_from_reference(code: str) -> tuple[str, str]:
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            tree = ast.parse(code)
    except SyntaxError:
        return "solve", "def solve(*args, **kwargs):\n    pass\n"
    imports: list[str] = []
    functions: list[ast.FunctionDef] = []
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            imports.append(ast.unparse(node))
        elif isinstance(node, ast.FunctionDef):
            functions.append(node)
    if not functions:
        return "solve", "\n".join(imports + ["", "def solve(*args, **kwargs):", "    pass", ""]).lstrip()
    function = functions[-1]
    args = ast.unparse(function.args)
    header = f"def {function.name}({args}):"
    return function.name, "\n".join(imports + ["", header, "    pass", ""]).lstrip()


def _mbpp_test_block(setup: str, tests: list[str]) -> str:
    body = "\n".join(tests)
    pieces = ["from solution import *"]
    if setup:
        pieces.append(setup)
    pieces.append("")
    pieces.append("def test_mbpp_asserts():")
    for line in body.splitlines():
        pieces.append(f"    {line}" if line.strip() else "")
    return "\n".join(pieces)


def _mbpp_difficulty(code: str, tests: list[str], concepts: list[str]) -> tuple[int, float, dict[str, int]]:
    lines = [line for line in code.splitlines() if line.strip()]
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            tree = ast.parse(code)
        loops = sum(isinstance(node, (ast.For, ast.While)) for node in ast.walk(tree))
        branches = sum(isinstance(node, ast.If) for node in ast.walk(tree))
        calls = sum(isinstance(node, ast.Call) for node in ast.walk(tree))
        imports = sum(isinstance(node, (ast.Import, ast.ImportFrom)) for node in ast.walk(tree))
    except SyntaxError:
        loops = branches = calls = imports = 0
    score = 1 + len(lines) // 8 + loops + branches + min(2, imports) + min(2, len(concepts) // 3) + max(0, len(tests) - 3) // 2
    level = max(1, min(10, score))
    features = {"lines": len(lines), "loops": loops, "branches": branches, "calls": calls, "imports": imports, "tests": len(tests)}
    return level, 0.62, features


def _concepts_from_text_and_code(prompt: str, code: str) -> list[str]:
    text = f"{prompt} {code}".lower()
    concepts: set[str] = {"functions"}
    keyword_map = {
        "list": "lists",
        "array": "lists",
        "tuple": "tuples",
        "string": "strings",
        "dict": "dicts",
        "dictionary": "dicts",
        "regex": "regex",
        "regular expression": "regex",
        "prime": "numbers",
        "number": "numbers",
        "sort": "sorting",
        "matrix": "matrices",
        "binary": "bitwise",
        "bit": "bitwise",
        "lambda": "lambda",
        "heap": "heaps",
    }
    for keyword, concept in keyword_map.items():
        if keyword in text:
            concepts.add(concept)
    if "for " in code or "while " in code:
        concepts.add("loops")
    if "if " in code:
        concepts.add("conditionals")
    if "sum(" in code or "max(" in code or "min(" in code:
        concepts.add("aggregation")
    return sorted(concepts)


def _syntax_targets_from_code(code: str) -> list[str]:
    targets: set[str] = {"function_def", "return"}
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            tree = ast.parse(code)
    except SyntaxError:
        return sorted(targets)
    for node in ast.walk(tree):
        if isinstance(node, ast.If):
            targets.add("if")
        elif isinstance(node, (ast.For, ast.While)):
            targets.add("loop")
        elif isinstance(node, ast.ListComp):
            targets.add("list_comprehension")
        elif isinstance(node, ast.Dict):
            targets.add("dict_literal")
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            targets.add("import")
        elif isinstance(node, ast.Lambda):
            targets.add("lambda")
    return sorted(targets)


def _syntax_targets_from_concepts(concepts: list[str], language: str) -> list[str]:
    if language != "python":
        return []
    targets = {"function_def", "return"}
    if "conditionals" in concepts or "bools" in concepts:
        targets.add("if")
    if any(concept in concepts for concept in {"lists", "loops", "sequences"}):
        targets.add("loop")
    if "dicts" in concepts:
        targets.add("dict_literal")
    return sorted(targets)


def _algorithm_tags_from_code(code: str) -> list[str]:
    tags = ["imported"]
    lowered = code.lower()
    if "sort" in lowered or "sorted(" in lowered:
        tags.append("sorting")
    if "regex" in lowered or "import re" in lowered:
        tags.append("regex")
    if "for " in code or "while " in code:
        tags.append("iteration")
    if "lambda" in code:
        tags.append("functional")
    return sorted(set(tags))


def _difficulty_label(level: int) -> str:
    if level <= 3:
        return "easy"
    if level <= 7:
        return "medium"
    return "hard"
