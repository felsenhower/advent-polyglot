import unittest

from polyglot.errors import PolyglotError
from polyglot.languages import get_language
from polyglot.languages.python import PYTHON
from polyglot.languages.rust import RUST


class RegistryTest(unittest.TestCase):
    def test_lookup_by_name_alias_and_case(self) -> None:
        self.assertIs(get_language("python"), PYTHON)
        self.assertIs(get_language("py"), PYTHON)
        self.assertIs(get_language("PY"), PYTHON)
        self.assertIs(get_language("rs"), RUST)

    def test_unknown_language(self) -> None:
        with self.assertRaisesRegex(PolyglotError, "known languages: bash, c, python, rust, typst"):
            get_language("cobol")
