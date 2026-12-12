from random import Random
from typing import Any

from polyglot.challenges.base import Challenge, Puzzles, puzzle_key
from polyglot.config import PARTS
from polyglot.errors import PolyglotError


class RandomChallenge(Challenge):
    """Every puzzle gets a language assigned up front, spread evenly over the configured ones."""

    def setup(self, rng: Random) -> dict[str, Any]:
        languages = list(self.config.languages)
        queue: list[str] = []

        def draw(exclude: str | None = None) -> str:
            # Each round uses every language once, so usage stays balanced.
            for _ in range(2):
                for index, language in enumerate(queue):
                    if language != exclude:
                        return queue.pop(index)
                refill = languages.copy()
                rng.shuffle(refill)
                queue.extend(refill)
            raise PolyglotError("not enough languages to satisfy part_language")

        rule = self.config.part_language
        assignments: dict[str, str] = {}
        for day in range(1, self.config.days + 1):
            first = draw()
            second = first if rule == "same" else draw(first if rule == "different" else None)
            assignments[puzzle_key(day, PARTS[0])] = first
            assignments[puzzle_key(day, PARTS[1])] = second
        return {"assignments": assignments}

    def default_language(self, state: dict[str, Any], puzzles: Puzzles, day: int, part: int) -> str:
        return state["assignments"][puzzle_key(day, part)]

    def violation(
        self, state: dict[str, Any], puzzles: Puzzles, day: int, part: int, language: str
    ) -> str | None:
        assigned = state["assignments"][puzzle_key(day, part)]
        if language != assigned:
            return f"day {day} part {part} is assigned {assigned}"
        return None
