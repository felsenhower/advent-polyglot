from typing import Any

from polyglot.challenges.base import Challenge, Puzzles, other_language, part_rule_violation
from polyglot.errors import PolyglotError


class FreeChallenge(Challenge):
    """No restrictions, except for the part_language rule."""

    def default_language(self, state: dict[str, Any], puzzles: Puzzles, day: int, part: int) -> str:
        if self.config.part_language == "same":
            other = other_language(puzzles, day, part)
            if other:
                return other
        raise PolyglotError("a language is required; pass --language")

    def violation(
        self, state: dict[str, Any], puzzles: Puzzles, day: int, part: int, language: str
    ) -> str | None:
        return part_rule_violation(self.config.part_language, puzzles, day, part, language)
