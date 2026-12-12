from typing import Any

from polyglot.challenges.base import Challenge, Puzzles, other_language, part_rule_violation
from polyglot.errors import PolyglotError


class PoolChallenge(Challenge):
    """You choose, but every configured language can only be used a limited number of times."""

    def _used_days(self, puzzles: Puzzles, language: str) -> set[int]:
        # Both parts of a day with the same language count as one use; forced puzzles don't count.
        return {
            int(key.split(".")[0])
            for key, record in puzzles.items()
            if record["language"] == language and not record.get("forced", False)
        }

    def remaining(self, puzzles: Puzzles) -> dict[str, int]:
        uses = self.config.uses_per_language
        return {
            language: uses - len(self._used_days(puzzles, language))
            for language in self.config.languages
        }

    def status_lines(self, state: dict[str, Any], puzzles: Puzzles) -> list[str]:
        remaining = ", ".join(f"{name} ({left})" for name, left in self.remaining(puzzles).items())
        return [f"Uses left: {remaining}"]

    def default_language(self, state: dict[str, Any], puzzles: Puzzles, day: int, part: int) -> str:
        if self.config.part_language == "same":
            other = other_language(puzzles, day, part)
            if other:
                return other
        available = [name for name, left in self.remaining(puzzles).items() if left > 0]
        raise PolyglotError(f"a language is required; available: {', '.join(available) or 'none'}")

    def violation(
        self, state: dict[str, Any], puzzles: Puzzles, day: int, part: int, language: str
    ) -> str | None:
        if language not in self.config.languages:
            return "it is not in the pool"
        problem = part_rule_violation(self.config.part_language, puzzles, day, part, language)
        if problem:
            return problem
        used = self._used_days(puzzles, language)
        if day not in used and len(used) >= self.config.uses_per_language:
            return "it has no uses left"
        return None
