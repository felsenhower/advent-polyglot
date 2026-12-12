from abc import ABC, abstractmethod
from dataclasses import dataclass
from random import Random
from typing import Any

from polyglot.config import PARTS, Config
from polyglot.errors import PolyglotError

Puzzles = dict[str, dict[str, Any]]


def puzzle_key(day: int, part: int) -> str:
    return f"{day}.{part}"


def other_language(puzzles: Puzzles, day: int, part: int) -> str | None:
    """Language of the other part of the same day, if that one was already initialized."""
    other_part = PARTS[0] if part == PARTS[1] else PARTS[1]
    record = puzzles.get(puzzle_key(day, other_part))
    return record["language"] if record else None


def part_rule_violation(
    rule: str, puzzles: Puzzles, day: int, part: int, language: str
) -> str | None:
    other = other_language(puzzles, day, part)
    if other is None:
        return None
    if rule == "same" and language != other:
        return f"the other part of day {day} uses {other}, and part_language is 'same'"
    if rule == "different" and language == other:
        return f"the other part of day {day} already uses {language}, and part_language is 'different'"
    return None


@dataclass(frozen=True)
class Choice:
    language: str
    # A restriction was bypassed with --force.
    forced: bool


class Challenge(ABC):
    """A game mode that decides which language may be used for which puzzle."""

    def __init__(self, config: Config) -> None:
        self.config = config

    def setup(self, rng: Random) -> dict[str, Any]:
        """Initial mode state, stored in the lock file."""
        return {}

    def status_lines(self, state: dict[str, Any], puzzles: Puzzles) -> list[str]:
        return []

    @abstractmethod
    def default_language(self, state: dict[str, Any], puzzles: Puzzles, day: int, part: int) -> str:
        """The language to use when none was requested; raises if there is none."""

    @abstractmethod
    def violation(
        self, state: dict[str, Any], puzzles: Puzzles, day: int, part: int, language: str
    ) -> str | None:
        """Why `language` isn't allowed for this puzzle, or None if it is."""

    def choose(
        self,
        state: dict[str, Any],
        puzzles: Puzzles,
        day: int,
        part: int,
        requested: str | None,
        force: bool,
    ) -> Choice:
        # A puzzle that is initialized again must not count against itself.
        others = {key: value for key, value in puzzles.items() if key != puzzle_key(day, part)}
        language = requested or self.default_language(state, others, day, part)
        problem = self.violation(state, others, day, part, language)
        if problem and not force:
            raise PolyglotError(f"{language} is not allowed: {problem} (use --force to override)")
        return Choice(language, forced=problem is not None)
