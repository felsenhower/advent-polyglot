import base64
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import toml

from polyglot.config import Config, config_to_dict, parse_config
from polyglot.errors import PolyglotError

LOCK_NAME = "polyglot.lock"
MANGLED_MARKER = "# base64-encoded; run `polyglot challenge unmangle` to read it"
SCHEMA = 1


@dataclass
class Lock:
    config: Config
    state: dict[str, Any]
    puzzles: dict[str, dict[str, Any]]
    mangled: bool


def lock_path(root: Path) -> Path:
    return root / LOCK_NAME


def read_lock(root: Path) -> Lock | None:
    path = lock_path(root)
    if not path.is_file():
        return None
    lines = path.read_text().splitlines()
    mangled = bool(lines) and lines[0] == MANGLED_MARKER
    try:
        if mangled:
            lines = [base64.b64decode(line, validate=True).decode() for line in lines[1:]]
        data = toml.loads("\n".join(lines))
        if data["schema"] != SCHEMA:
            raise PolyglotError(f"unsupported {LOCK_NAME} schema: {data['schema']}")
        return Lock(
            config=parse_config(data["config"]),
            state=data.get("state", {}),
            puzzles=data.get("puzzles", {}),
            mangled=mangled,
        )
    except (ValueError, KeyError, toml.TomlDecodeError) as error:
        raise PolyglotError(f"invalid {LOCK_NAME}: {error}") from None


def write_lock(root: Path, lock: Lock) -> None:
    text = toml.dumps(
        {
            "schema": SCHEMA,
            "config": config_to_dict(lock.config),
            "state": lock.state,
            "puzzles": lock.puzzles,
        }
    )
    lines = text.splitlines()
    if lock.mangled:
        # Per line, so that git diffs stay small but unreadable.
        lines = [MANGLED_MARKER, *(base64.b64encode(line.encode()).decode() for line in lines)]
    lock_path(root).write_text("\n".join(lines) + "\n")
