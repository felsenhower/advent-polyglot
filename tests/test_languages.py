import unittest

from polyglot.errors import PolyglotError
from polyglot.languages import get_language
from polyglot.languages.python import PYTHON, merge_script

GENERATED = """\
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///


def main():
    print("Hello from main.py!")
"""


class RegistryTest(unittest.TestCase):
    def test_lookup_by_name_alias_and_case(self) -> None:
        self.assertIs(get_language("python"), PYTHON)
        self.assertIs(get_language("py"), PYTHON)
        self.assertIs(get_language("PY"), PYTHON)

    def test_unknown_language(self) -> None:
        with self.assertRaisesRegex(PolyglotError, "known languages: python"):
            get_language("cobol")


class MergeScriptTest(unittest.TestCase):
    def test_keeps_header_and_replaces_body(self) -> None:
        merged = merge_script(GENERATED, "print('solution')\n")
        self.assertTrue(merged.startswith("# /// script\n"))
        self.assertIn('requires-python = ">=3.12"', merged)
        self.assertTrue(merged.endswith("# ///\n\nprint('solution')\n"))
        self.assertNotIn("Hello", merged)

    def test_rejects_unexpected_output(self) -> None:
        with self.assertRaises(PolyglotError):
            merge_script("print('no header')\n", "")
