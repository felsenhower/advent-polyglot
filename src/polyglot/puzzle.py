import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from polyglot.errors import PolyglotError
from polyglot.game import plan_puzzle, record_puzzle
from polyglot.languages import get_language
from polyglot.meta import META_NAME, Meta, load_meta, save_meta
from polyglot.process import run, tool_env


def init_puzzle(
    directory: Path,
    root: Path,
    language_name: str | None,
    day: int,
    part: int,
    force: bool,
) -> int:
    if directory == root:
        raise PolyglotError("run this inside a puzzle directory, not the repository root")
    if (directory / META_NAME).exists() and not force:
        raise PolyglotError(f"{META_NAME} already exists; use --force to initialize again")

    plan = plan_puzzle(root, day, part, language_name, force)
    language = get_language(plan.language)
    directory.mkdir(parents=True, exist_ok=True)
    language.initialize(directory, tool_env(root))
    save_meta(
        directory,
        Meta(language.name, day, part, datetime.now(UTC).isoformat(timespec="seconds")),
    )
    record_puzzle(root, plan, day, part)
    print(f"Initialized day {day} part {part} for {language.name} ({language.entry_file}).")
    return 0


def build_puzzle(directory: Path, root: Path) -> int:
    language = get_language(load_meta(directory).language)
    if language.build is None:
        print(f"Nothing to build for {language.name}.")
        return 0
    return run(language.build, directory, tool_env(root))


def run_puzzle(directory: Path, root: Path, input_name: str) -> int:
    language = get_language(load_meta(directory).language)
    input_path = (directory / input_name).resolve()
    if not input_path.is_file():
        raise PolyglotError(f"input file not found: {input_name}")

    env = tool_env(root)
    if language.build is not None:
        code = run(language.build, directory, env)
        if code != 0:
            return code

    command = [part.replace("{input}", str(input_path)) for part in language.run]
    start = time.monotonic()
    code = run(command, directory, env, stdin_path=input_path if language.stdin else None)
    print(f"[{language.name}] {time.monotonic() - start:.2f}s", file=sys.stderr)
    return code
