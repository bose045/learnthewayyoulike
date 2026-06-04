from __future__ import annotations

import shutil
import subprocess
import time
from pathlib import Path

from ltwyl.models import RunResult


class DockerUnavailableError(RuntimeError):
    pass


def require_docker() -> None:
    if shutil.which("docker") is None:
        raise DockerUnavailableError(
            "Docker was not found. Install Docker Desktop or set up Docker Engine to run submissions."
        )


def ensure_image(image: str, timeout_seconds: int) -> tuple[bool, str]:
    inspect_code, _, _stderr, _duration_ms = run_command(["docker", "image", "inspect", image], 10)
    if inspect_code == 0:
        return True, ""
    pull_code, stdout, stderr, _duration_ms = run_command(["docker", "pull", image], timeout_seconds)
    if pull_code == 0:
        return True, stdout
    return False, (stdout + stderr).strip() or f"Could not pull Docker image {image}."


def run_command(command: list[str], timeout_seconds: int) -> tuple[int, str, str, int]:
    started = time.monotonic()
    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
        duration_ms = int((time.monotonic() - started) * 1000)
        return completed.returncode, completed.stdout, completed.stderr, duration_ms
    except subprocess.TimeoutExpired as exc:
        duration_ms = int((time.monotonic() - started) * 1000)
        stdout = exc.stdout if isinstance(exc.stdout, str) else ""
        stderr = exc.stderr if isinstance(exc.stderr, str) else ""
        return 124, stdout, stderr + f"\nTimed out after {timeout_seconds} seconds.", duration_ms


def docker_run_command(image: str, workdir: Path, shell_command: str) -> list[str]:
    return [
        "docker",
        "run",
        "--rm",
        "--network",
        "none",
        "--cpus",
        "1",
        "--memory",
        "256m",
        "-v",
        f"{workdir.resolve()}:/workspace",
        "-w",
        "/workspace",
        image,
        "sh",
        "-lc",
        shell_command,
    ]


def error_result(message: str, *, phase: str = "setup") -> RunResult:
    return RunResult(
        passed=False,
        phase=phase,
        stdout="",
        stderr="",
        duration_ms=0,
        error=message,
    )
