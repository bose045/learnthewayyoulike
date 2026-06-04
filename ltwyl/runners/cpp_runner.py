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


class CppDockerRunner(Runner):
    def __init__(self, config: AppConfig | None = None, image: str = "gcc:14"):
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

        with tempfile.TemporaryDirectory(prefix="ltwyl-cpp-") as tmp:
            workdir = Path(tmp)
            (workdir / task.entrypoint).write_text(code, encoding="utf-8")
            visible = self._compile_and_run(workdir, task, task.visible_tests, "visible")
            if not visible.passed:
                return visible
            hidden = self._compile_and_run(workdir, task, task.hidden_tests, "hidden")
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

    def _compile_and_run(self, workdir: Path, task: Task, tests: list[str], phase: str) -> RunResult:
        test_file = workdir / f"test_{phase}.cpp"
        test_file.write_text("\n\n".join(tests), encoding="utf-8")
        command = docker_run_command(
            self.image,
            workdir,
            f"g++ -std=c++20 -O2 -Wall -Wextra {task.entrypoint} test_{phase}.cpp -o run_tests && ./run_tests",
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
            error=None if code == 0 else f"{phase} compile or test failed",
        )
