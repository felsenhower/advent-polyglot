from dataclasses import dataclass
from pathlib import Path
from typing import Any

import toml

from polyglot.errors import PolyglotError
from polyglot.paths import CONFIG_NAME

DAY_COUNTS = (12, 25)
PARTS = (1, 2)
MODES = ("free", "random", "pool")
PART_RULES = ("same", "different", "free")

_KEYS = {
    "event": {"days"},
    "challenge": {"mode", "languages", "part_language", "mangle_lock", "uses_per_language"},
}


@dataclass(frozen=True)
class Config:
    days: int = 25
    mode: str = "free"
    languages: tuple[str, ...] = ()
    part_language: str = "free"
    mangle_lock: bool = False
    uses_per_language: int = 1


def _table(data: dict[str, Any], name: str) -> dict[str, Any]:
    table = data.get(name, {})
    if not isinstance(table, dict):
        raise PolyglotError(f"[{name}] must be a table")
    unknown = set(table) - _KEYS[name]
    if unknown:
        raise PolyglotError(f"unknown key(s) in [{name}]: {', '.join(sorted(unknown))}")
    return table


def parse_config(data: dict[str, Any]) -> Config:
    unknown = set(data) - set(_KEYS)
    if unknown:
        raise PolyglotError(f"unknown table(s): {', '.join(sorted(unknown))}")
    event = _table(data, "event")
    challenge = _table(data, "challenge")
    defaults = Config()

    days = event.get("days", defaults.days)
    if days not in DAY_COUNTS or isinstance(days, bool):
        raise PolyglotError(f"[event] days must be one of {', '.join(map(str, DAY_COUNTS))}")

    mode = challenge.get("mode", defaults.mode)
    if mode not in MODES:
        raise PolyglotError(f"[challenge] mode must be one of {', '.join(MODES)}")

    languages = challenge.get("languages", list(defaults.languages))
    if not isinstance(languages, list) or not all(isinstance(name, str) for name in languages):
        raise PolyglotError("[challenge] languages must be a list of strings")

    part_language = challenge.get("part_language", defaults.part_language)
    if part_language not in PART_RULES:
        raise PolyglotError(f"[challenge] part_language must be one of {', '.join(PART_RULES)}")

    mangle_lock = challenge.get("mangle_lock", defaults.mangle_lock)
    if not isinstance(mangle_lock, bool):
        raise PolyglotError("[challenge] mangle_lock must be true or false")

    uses = challenge.get("uses_per_language", defaults.uses_per_language)
    if not isinstance(uses, int) or isinstance(uses, bool) or uses < 1:
        raise PolyglotError("[challenge] uses_per_language must be a positive integer")

    return Config(days, mode, tuple(languages), part_language, mangle_lock, uses)


def config_to_dict(config: Config) -> dict[str, Any]:
    return {
        "event": {"days": config.days},
        "challenge": {
            "mode": config.mode,
            "languages": list(config.languages),
            "part_language": config.part_language,
            "mangle_lock": config.mangle_lock,
            "uses_per_language": config.uses_per_language,
        },
    }


def load_config(root: Path) -> Config:
    try:
        return parse_config(toml.loads((root / CONFIG_NAME).read_text()))
    except toml.TomlDecodeError as error:
        raise PolyglotError(f"invalid {CONFIG_NAME}: {error}") from None
