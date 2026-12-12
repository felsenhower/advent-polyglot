from collections.abc import Mapping
from pathlib import Path

from polyglot.errors import PolyglotError
from polyglot.languages.base import Language, template_dir
from polyglot.process import run

ENTRY_FILE = "main.py"


def merge_script(generated: str, template: str) -> str:
    """Keep the PEP 723 header written by `uv init --script` and append the template body."""
    lines = generated.splitlines()
    ends = [i for i, line in enumerate(lines) if line.strip() == "# ///"]
    if not lines or lines[0].strip() != "# /// script" or not ends:
        raise PolyglotError("unexpected output from 'uv init --script'")
    return "\n".join(lines[: ends[0] + 1]) + "\n\n" + template


def _init(directory: Path, env: Mapping[str, str]) -> None:
    if run(["uv", "init", "--script", ENTRY_FILE], directory, env) != 0:
        raise PolyglotError("'uv init --script' failed")
    path = directory / ENTRY_FILE
    template = (template_dir("python") / ENTRY_FILE).read_text()
    path.write_text(merge_script(path.read_text(), template))


PYTHON = Language(
    name="python",
    aliases=("py",),
    entry_file=ENTRY_FILE,
    run=("uv", "run", "--script", ENTRY_FILE, "{input}"),
    init=_init,
)
