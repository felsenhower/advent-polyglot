import unittest

from polyglot.languages.typst import render


class RenderTest(unittest.TestCase):
    def test_strings_get_a_trailing_newline(self) -> None:
        self.assertEqual(render("a\nb"), "a\nb\n")
        self.assertEqual(render("a\nb\n"), "a\nb\n")

    def test_other_values_are_serialized(self) -> None:
        self.assertEqual(render(42), "42\n")
        self.assertEqual(render([1, 2]), "[1, 2]\n")
        self.assertEqual(render(None), "null\n")
