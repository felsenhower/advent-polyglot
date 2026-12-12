import unittest
from pathlib import Path
from unittest import mock

from polyglot.errors import PolyglotError
from polyglot.inference import infer_day_part, resolve_day_part

ROOT = Path("/repo")


class InferTest(unittest.TestCase):
    def test_last_two_numbers(self) -> None:
        cases = {
            "2026-01-1": (1, 1),
            "day-01-part-1": (1, 1),
            "Day_3-Part2": (3, 2),
            "day25_part_2": (25, 2),
            "01.2": (1, 2),
            "12 2": (12, 2),
            "day01-solution-v3-12-2-final": (12, 2),
        }
        for name, expected in cases.items():
            with self.subTest(name=name):
                self.assertEqual(infer_day_part(ROOT / name), expected)

    def test_not_enough_or_invalid_numbers(self) -> None:
        for name in ("notes", "day-5", "2026-26-1", "2026-00-1", "day-3-part-3", "day-3-part-0"):
            with self.subTest(name=name):
                self.assertIsNone(infer_day_part(ROOT / name))


class ResolveTest(unittest.TestCase):
    directory = ROOT / "day-04-part-2"

    def test_explicit_values_need_no_confirmation(self) -> None:
        self.assertEqual(resolve_day_part(self.directory, 7, 1, True), (7, 1))
        self.assertEqual(resolve_day_part(ROOT / "notes", 7, 1, True), (7, 1))

    def test_explicit_values_win_over_the_name(self) -> None:
        self.assertEqual(resolve_day_part(self.directory, 9, None, False), (9, 2))
        self.assertEqual(resolve_day_part(self.directory, None, 1, False), (4, 1))

    def test_no_confirm(self) -> None:
        self.assertEqual(resolve_day_part(self.directory, None, None, False), (4, 2))

    def test_cannot_infer(self) -> None:
        with self.assertRaisesRegex(PolyglotError, "could not infer"):
            resolve_day_part(ROOT / "notes", None, None, False)
        with self.assertRaisesRegex(PolyglotError, "could not infer"):
            resolve_day_part(ROOT / "notes", 3, None, False)

    def test_prompt_accepts(self) -> None:
        with (
            mock.patch("polyglot.inference.sys.stdin.isatty", return_value=True),
            mock.patch("builtins.input", return_value="") as prompt,
        ):
            self.assertEqual(resolve_day_part(self.directory, None, None, True), (4, 2))
        self.assertIn("day 4, part 2", prompt.call_args.args[0])

    def test_prompt_rejects(self) -> None:
        with (
            mock.patch("polyglot.inference.sys.stdin.isatty", return_value=True),
            mock.patch("builtins.input", return_value="n"),
            self.assertRaisesRegex(PolyglotError, "aborted"),
        ):
            resolve_day_part(self.directory, None, None, True)

    def test_no_terminal(self) -> None:
        with (
            mock.patch("polyglot.inference.sys.stdin.isatty", return_value=False),
            self.assertRaisesRegex(PolyglotError, "without a terminal"),
        ):
            resolve_day_part(self.directory, None, None, True)
