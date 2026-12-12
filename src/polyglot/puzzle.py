import sys
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import toml

from polyglot.errors import PolyglotError
from polyglot.languages import get_language
from polyglot.process import run, tool_env

META_NAME = "meta.toml"
SCHEMA = 1
DAYS = range(1, 26)
PARTS = range(1, 3)


@dataclass(frozen=True)
class Meta:
    language: str
    day: int
    part: int
    created: str


def save_meta(directory: Path, meta: Meta) -> None:
    data = {
        "schema": SCHEMA,
        "language": meta.language,
        "day": meta.day,
        "part": meta.part,
        "created": meta.created,
    }
    (directory / META_NAME).write_text(toml.dumps(data))


def load_meta(directory: Path) -> Meta:
    path = directory / META_NAME
    if not path.is_file():
        raise PolyglotError(f"{META_NAME} not found; run this inside a puzzle directory")
    try:
        data = toml.loads(path.read_text())
        return Meta(
            language=data["language"],
            day=data["day"],
            part=data["part"],
            created=data["created"],
        )
    except (toml.TomlDecodeError, KeyError) as error:
        raise PolyglotError(f"invalid {META_NAME}: {error}") from None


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
    if language_name is None:
        raise PolyglotError("a language is required")
    if day not in DAYS:
        raise PolyglotError(f"day must be between {DAYS[0]} and {DAYS[-1]}")
    if part not in PARTS:
        raise PolyglotError(f"part must be between {PARTS[0]} and {PARTS[-1]}")
    if (directory / META_NAME).exists() and not force:
        raise PolyglotError(f"{META_NAME} already exists; use --force to initialize again")

    language = get_language(language_name)
    language.initialize(directory, tool_env(root))
    save_meta(
        directory,
        Meta(language.name, day, part, datetime.now(UTC).isoformat(timespec="seconds")),
    )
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
