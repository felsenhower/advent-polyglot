import os
import subprocess
from collections.abc import Mapping, Sequence
from contextlib import nullcontext
from pathlib import Path
from typing import IO

from polyglot.errors import PolyglotError


def tool_env(root: Path) -> dict[str, str]:
    """Environment for child processes, with package caches redirected into the repository."""
    cache = root / ".polyglot" / "cache"
    caches = {
        "CARGO_HOME": cache / "cargo",
        "UV_CACHE_DIR": cache / "uv",
        "UV_PYTHON_INSTALL_DIR": cache / "uv-python",
        "XDG_CACHE_HOME": cache / "xdg",
    }
    for path in caches.values():
        path.mkdir(parents=True, exist_ok=True)
    return {**os.environ, **{name: str(path) for name, path in caches.items()}}


def capture(command: Sequence[str], cwd: Path, env: Mapping[str, str]) -> tuple[int, str]:
    """Run a command, inheriting stderr, and return its exit code and stdout."""
    try:
        result = subprocess.run(
            command, cwd=cwd, env=env, stdout=subprocess.PIPE, text=True
        )
    except FileNotFoundError:
        raise PolyglotError(f"command not found: {command[0]}") from None
    return result.returncode, result.stdout


def run(
    command: Sequence[str],
    cwd: Path,
    env: Mapping[str, str],
    stdin_path: Path | None = None,
    stdout: IO[str] | None = None,
) -> int:
    """Run a command, inheriting stdout/stderr unless given, and return its exit code."""
    try:
        with open(stdin_path) if stdin_path else nullcontext() as stdin:
            return subprocess.run(command, cwd=cwd, env=env, stdin=stdin, stdout=stdout).returncode
    except FileNotFoundError:
        raise PolyglotError(f"command not found: {command[0]}") from None
