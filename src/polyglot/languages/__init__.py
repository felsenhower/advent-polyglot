from polyglot.errors import PolyglotError
from polyglot.languages.base import Language
from polyglot.languages.bash import BASH
from polyglot.languages.c import C
from polyglot.languages.cpp import CPP
from polyglot.languages.python import PYTHON
from polyglot.languages.rust import RUST
from polyglot.languages.typst import TYPST

LANGUAGES: tuple[Language, ...] = (BASH, C, CPP, PYTHON, RUST, TYPST)


def get_language(name: str) -> Language:
    key = name.lower()
    for language in LANGUAGES:
        if key == language.name or key in language.aliases:
            return language
    known = ", ".join(language.name for language in LANGUAGES)
    raise PolyglotError(f"unknown language '{name}'; known languages: {known}")
