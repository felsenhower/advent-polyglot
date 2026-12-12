import random
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

from polyglot.challenges import get_challenge
from polyglot.challenges.base import puzzle_key
from polyglot.config import PARTS, Config, load_config
from polyglot.errors import PolyglotError
from polyglot.languages import get_language
from polyglot.lock import LOCK_NAME, Lock, lock_path, read_lock, write_lock
from polyglot.meta import load_meta


def _require_lock(root: Path) -> Lock:
    lock = read_lock(root)
    if lock is None:
        raise PolyglotError(f"{LOCK_NAME} not found; run `polyglot challenge init` first")
    return lock


def _prepare_config(config: Config) -> Config:
    names = tuple(get_language(name).name for name in config.languages)
    if len(set(names)) != len(names):
        raise PolyglotError("[challenge] languages contains duplicates")
    config = replace(config, languages=names)
    if config.mode == "free":
        return config

    if not names:
        raise PolyglotError(f"mode '{config.mode}' needs [challenge] languages")
    if config.part_language == "different" and len(names) < 2:
        raise PolyglotError("part_language 'different' needs at least two languages")
    if config.mode == "pool":
        slots = len(names) * config.uses_per_language
        needed = config.days * (len(PARTS) if config.part_language == "different" else 1)
        if slots < needed:
            raise PolyglotError(
                f"the pool allows {slots} uses, but {needed} are needed for {config.days} days"
            )
    return config


def init_challenge(root: Path, force: bool) -> int:
    if lock_path(root).exists() and not force:
        raise PolyglotError(f"{LOCK_NAME} already exists; use --force to start over")
    config = _prepare_config(load_config(root))
    state = get_challenge(config).setup(random.Random())
    write_lock(root, Lock(config, state, {}, config.mangle_lock))
    print(f"Created {LOCK_NAME} (mode: {config.mode}, {config.days} days).")
    return 0


def _cell(record: dict[str, Any] | None) -> str:
    if record is None:
        return "-"
    flags = (" [forced]" if record.get("forced") else "") + (" [done]" if record.get("done") else "")
    return record["language"] + flags


def show_status(root: Path) -> int:
    lock = _require_lock(root)
    config = lock.config
    print(f"Mode: {config.mode}, {config.days} days, part_language: {config.part_language}")
    for line in get_challenge(config).status_lines(lock.state, lock.puzzles):
        print(line)
    for day in range(1, config.days + 1):
        cells = [_cell(lock.puzzles.get(puzzle_key(day, part))) for part in PARTS]
        print(f"day {day:02d}  part 1: {cells[0]:<24} part 2: {cells[1]}")
    return 0


def set_mangled(root: Path, mangled: bool) -> int:
    lock = _require_lock(root)
    state = "mangled" if mangled else "unmangled"
    if lock.mangled == mangled:
        print(f"{LOCK_NAME} is already {state}.")
        return 0
    lock.mangled = mangled
    write_lock(root, lock)
    print(f"{LOCK_NAME} is now {state}.")
    return 0


def mark_done(directory: Path, root: Path) -> int:
    meta = load_meta(directory)
    lock = _require_lock(root)
    record = lock.puzzles.setdefault(
        puzzle_key(meta.day, meta.part), {"language": meta.language, "forced": False}
    )
    record["done"] = True
    write_lock(root, lock)
    print(f"Marked day {meta.day} part {meta.part} as done.")
    return 0


@dataclass(frozen=True)
class Plan:
    language: str
    forced: bool
    # None when no challenge is being tracked.
    lock: Lock | None


def plan_puzzle(root: Path, day: int, part: int, requested: str | None, force: bool) -> Plan:
    lock = read_lock(root)
    config = lock.config if lock else load_config(root)
    if day not in range(1, config.days + 1):
        raise PolyglotError(f"day must be between 1 and {config.days}")
    if part not in PARTS:
        raise PolyglotError(f"part must be one of {', '.join(map(str, PARTS))}")
    language = get_language(requested).name if requested else None

    if lock is None:
        if config.mode != "free":
            raise PolyglotError(
                f"mode '{config.mode}' needs {LOCK_NAME}; run `polyglot challenge init` first"
            )
        if language is None:
            raise PolyglotError("a language is required; pass --language")
        return Plan(language, False, None)

    if puzzle_key(day, part) in lock.puzzles and not force:
        raise PolyglotError(
            f"day {day} part {part} was already initialized; use --force to do it again"
        )
    choice = get_challenge(config).choose(lock.state, lock.puzzles, day, part, language, force)
    return Plan(choice.language, choice.forced, lock)


def record_puzzle(root: Path, plan: Plan, day: int, part: int) -> None:
    if plan.lock is None:
        return
    plan.lock.puzzles[puzzle_key(day, part)] = {
        "language": plan.language,
        "forced": plan.forced,
        "done": False,
    }
    write_lock(root, plan.lock)
