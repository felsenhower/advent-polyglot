import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from polyglot.errors import PolyglotError
from polyglot.languages.base import Language
from polyglot.process import capture

ENTRY_FILE = "main.typ"
# Typst can't be run like a program, so the solution is a function exposed through metadata.
EXPRESSION = "(query(<main>).first().value)()"


def render(value: Any) -> str:
    """Text to print for the value that `main` returned."""
    text = value if isinstance(value, str) else json.dumps(value)
    return text if text.endswith("\n") else text + "\n"


def _run(directory: Path, input_path: Path, root: Path, env: Mapping[str, str]) -> int:
    try:
        relative = input_path.relative_to(root)
    except ValueError:
        # Typst only reads files below its project root.
        raise PolyglotError("Typst can only read input files inside the repository") from None
    command = [
        "typst", "eval", EXPRESSION,
        "--in", ENTRY_FILE,
        "--root", str(root),
        "--input", f"input_file=/{relative.as_posix()}",
    ]  # fmt: skip
    code, output = capture(command, directory, env)
    if code != 0:
        return code
    try:
        print(render(json.loads(output)), end="")
    except json.JSONDecodeError:
        raise PolyglotError("`main` must return a value that can be serialized as JSON") from None
    return 0


TYPST = Language(
    name="typst",
    aliases=("typ",),
    entry_file=ENTRY_FILE,
    runner=_run,
)
