import re
import sys
from pathlib import Path

from polyglot.config import DAY_COUNTS, PARTS
from polyglot.errors import PolyglotError


def infer_day_part(directory: Path) -> tuple[int, int] | None:
    """Day and part are the last two numbers in the directory name, e.g. 2026-01-1."""
    numbers = [int(number) for number in re.split(r"\D+", directory.name) if number]
    if len(numbers) < 2:
        return None
    day, part = numbers[-2:]
    if 1 <= day <= max(DAY_COUNTS) and part in PARTS:
        return day, part
    return None


def resolve_day_part(
    directory: Path, day: int | None, part: int | None, confirm: bool
) -> tuple[int, int]:
    """Fill in a missing day or part from the directory name, asking the user to confirm the guess."""
    if day is not None and part is not None:
        return day, part

    inferred = infer_day_part(directory)
    if inferred is None:
        raise PolyglotError(
            f"could not infer day and part from the directory name '{directory.name}'; "
            "pass --day and --part"
        )
    resolved_day = inferred[0] if day is None else day
    resolved_part = inferred[1] if part is None else part

    if confirm:
        if not sys.stdin.isatty():
            raise PolyglotError(
                "cannot ask for confirmation without a terminal; "
                "pass --day and --part, or --no-confirm"
            )
        answer = input(
            f"Detected day {resolved_day}, part {resolved_part} from '{directory.name}'. "
            "Correct? [Y/n] "
        )
        if answer.strip().lower() not in ("", "y", "yes"):
            raise PolyglotError("aborted; pass --day and --part explicitly")
    return resolved_day, resolved_part
