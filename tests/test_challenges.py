import unittest
from collections import Counter
from random import Random

from polyglot.challenges import get_challenge
from polyglot.config import Config
from polyglot.errors import PolyglotError


def record(language: str, forced: bool = False) -> dict:
    return {"language": language, "forced": forced, "done": False}


class FreeTest(unittest.TestCase):
    def test_language_required(self) -> None:
        challenge = get_challenge(Config(mode="free"))
        with self.assertRaisesRegex(PolyglotError, "language is required"):
            challenge.choose({}, {}, 1, 1, None, False)

    def test_any_language_without_rule(self) -> None:
        challenge = get_challenge(Config(mode="free"))
        choice = challenge.choose({}, {"1.1": record("c")}, 1, 2, "python", False)
        self.assertEqual((choice.language, choice.forced), ("python", False))

    def test_same_rule_defaults_to_other_part(self) -> None:
        challenge = get_challenge(Config(mode="free", part_language="same"))
        choice = challenge.choose({}, {"1.1": record("c")}, 1, 2, None, False)
        self.assertEqual(choice.language, "c")
        with self.assertRaises(PolyglotError):
            challenge.choose({}, {"1.1": record("c")}, 1, 2, "python", False)

    def test_different_rule(self) -> None:
        challenge = get_challenge(Config(mode="free", part_language="different"))
        with self.assertRaises(PolyglotError):
            challenge.choose({}, {"1.1": record("c")}, 1, 2, "c", False)
        choice = challenge.choose({}, {"1.1": record("c")}, 1, 2, "c", True)
        self.assertTrue(choice.forced)

    def test_reinitializing_ignores_own_record(self) -> None:
        challenge = get_challenge(Config(mode="free", part_language="different"))
        choice = challenge.choose({}, {"1.2": record("c")}, 1, 2, "c", False)
        self.assertFalse(choice.forced)


class RandomTest(unittest.TestCase):
    def assignments(self, **options) -> dict[str, str]:
        config = Config(mode="random", languages=("a", "b", "c"), **options)
        return get_challenge(config).setup(Random(1))["assignments"]

    def test_covers_all_puzzles(self) -> None:
        self.assertEqual(len(self.assignments(days=12)), 24)
        self.assertEqual(len(self.assignments(days=25)), 50)

    def test_deterministic_for_a_seed(self) -> None:
        self.assertEqual(self.assignments(), self.assignments())

    def test_same_rule(self) -> None:
        assignments = self.assignments(part_language="same")
        for day in range(1, 26):
            self.assertEqual(assignments[f"{day}.1"], assignments[f"{day}.2"])

    def test_different_rule(self) -> None:
        assignments = self.assignments(part_language="different")
        for day in range(1, 26):
            self.assertNotEqual(assignments[f"{day}.1"], assignments[f"{day}.2"])

    def test_usage_is_balanced(self) -> None:
        counts = Counter(self.assignments(days=12, part_language="same").values())
        self.assertEqual(set(counts.values()), {8})

    def test_default_and_force(self) -> None:
        config = Config(mode="random", languages=("a", "b"))
        challenge = get_challenge(config)
        state = challenge.setup(Random(1))
        assigned = state["assignments"]["3.1"]
        other = "a" if assigned == "b" else "b"
        self.assertEqual(challenge.choose(state, {}, 3, 1, None, False).language, assigned)
        with self.assertRaisesRegex(PolyglotError, "assigned"):
            challenge.choose(state, {}, 3, 1, other, False)
        forced = challenge.choose(state, {}, 3, 1, other, True)
        self.assertEqual((forced.language, forced.forced), (other, True))


class PoolTest(unittest.TestCase):
    config = Config(mode="pool", languages=("a", "b"), uses_per_language=1)

    def test_language_required(self) -> None:
        with self.assertRaisesRegex(PolyglotError, "available: a, b"):
            get_challenge(self.config).choose({}, {}, 1, 1, None, False)

    def test_uses_run_out(self) -> None:
        challenge = get_challenge(self.config)
        puzzles = {"1.1": record("a")}
        with self.assertRaisesRegex(PolyglotError, "no uses left"):
            challenge.choose({}, puzzles, 2, 1, "a", False)
        self.assertEqual(challenge.choose({}, puzzles, 2, 1, "b", False).language, "b")

    def test_both_parts_of_a_day_cost_one_use(self) -> None:
        challenge = get_challenge(self.config)
        choice = challenge.choose({}, {"1.1": record("a")}, 1, 2, "a", False)
        self.assertFalse(choice.forced)

    def test_language_outside_pool(self) -> None:
        with self.assertRaisesRegex(PolyglotError, "not in the pool"):
            get_challenge(self.config).choose({}, {}, 1, 1, "z", False)

    def test_forced_puzzles_do_not_consume_uses(self) -> None:
        challenge = get_challenge(self.config)
        puzzles = {"1.1": record("z", forced=True), "2.1": record("a", forced=True)}
        self.assertFalse(challenge.choose({}, puzzles, 3, 1, "a", False).forced)

    def test_remaining(self) -> None:
        challenge = get_challenge(Config(mode="pool", languages=("a", "b"), uses_per_language=2))
        puzzles = {"1.1": record("a"), "1.2": record("a"), "2.1": record("b")}
        self.assertEqual(challenge.remaining(puzzles), {"a": 1, "b": 1})
