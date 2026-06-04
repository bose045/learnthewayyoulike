from __future__ import annotations

import tempfile
from pathlib import Path

from ltwyl.config import AppConfig, default_config
from ltwyl.models import RunResult, Task
from ltwyl.runners.base import Runner
from ltwyl.runners.docker import (
    DockerUnavailableError,
    docker_run_command,
    ensure_image,
    error_result,
    require_docker,
    run_command,
)


class PythonDockerRunner(Runner):
    def __init__(self, config: AppConfig | None = None, image: str = "python:3.12-slim"):
        self.config = config or default_config()
        self.image = image

    def run_submission(self, task: Task, code: str) -> RunResult:
        try:
            require_docker()
        except DockerUnavailableError as exc:
            return error_result(str(exc))
        image_ready, pull_output = ensure_image(self.image, self.config.image_pull_timeout_seconds)
        if not image_ready:
            return error_result(pull_output, phase="docker-image")

        with tempfile.TemporaryDirectory(prefix="ltwyl-py-") as tmp:
            workdir = Path(tmp)
            (workdir / task.entrypoint).write_text(code, encoding="utf-8")
            visible = self._run_pytest_phase(workdir, task.visible_tests, "visible")
            if not visible.passed:
                return visible
            hidden = self._run_pytest_phase(workdir, task.hidden_tests, "hidden")
            return RunResult(
                passed=hidden.passed,
                phase=hidden.phase,
                stdout=visible.stdout + hidden.stdout,
                stderr=visible.stderr + hidden.stderr,
                duration_ms=visible.duration_ms + hidden.duration_ms,
                visible_passed=visible.passed,
                hidden_passed=hidden.passed,
                error=hidden.error,
            )

    def _run_pytest_phase(self, workdir: Path, tests: list[str], phase: str) -> RunResult:
        tests_dir = workdir / "tests"
        tests_dir.mkdir(exist_ok=True)
        test_path = tests_dir / f"test_{phase}.py"
        test_path.write_text("\n\n".join(tests), encoding="utf-8")
        harness_path = workdir / "run_tests.py"
        harness_path.write_text(
            """
import importlib.util
import inspect
import pathlib
import sys
import traceback
import unittest


def main():
    test_path = pathlib.Path(sys.argv[1])
    spec = importlib.util.spec_from_file_location("ltwyl_tests", test_path)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception:
        traceback.print_exc()
        return 1

    failures = 0
    tests = [
        (name, value)
        for name, value in vars(module).items()
        if name.startswith("test_") and inspect.isfunction(value)
    ]
    for name, test_func in tests:
        try:
            test_func()
            print(f"PASS {name}")
        except Exception:
            failures += 1
            print(f"FAIL {name}")
            traceback.print_exc()

    suite = unittest.defaultTestLoader.loadTestsFromModule(module)
    unittest_count = suite.countTestCases()
    if unittest_count:
        result = unittest.TextTestRunner(verbosity=1).run(suite)
        failures += len(result.failures) + len(result.errors)

    if not tests and not unittest_count:
        print("No test functions or unittest test cases found.")
        return 1
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
""".lstrip(),
            encoding="utf-8",
        )
        command = docker_run_command(
            self.image,
            workdir,
            f"python run_tests.py tests/test_{phase}.py",
        )
        code, stdout, stderr, duration_ms = run_command(command, self.config.runner_timeout_seconds)
        return RunResult(
            passed=code == 0,
            phase=phase,
            stdout=stdout,
            stderr=stderr,
            duration_ms=duration_ms,
            visible_passed=phase == "visible" and code == 0,
            hidden_passed=phase == "hidden" and code == 0,
            error=None if code == 0 else f"{phase} tests failed",
        )
