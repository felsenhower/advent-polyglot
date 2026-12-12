from collections.abc import Mapping
from pathlib import Path

from polyglot.errors import PolyglotError
from polyglot.languages.base import Language, template_dir
from polyglot.process import run

ENTRY_FILE = "main.py"
UV_INIT = ("uv", "init", "--app", "--no-package", "--no-readme", "--no-workspace", "--vcs=none")


def _init(directory: Path, env: Mapping[str, str]) -> None:
    if run(UV_INIT, directory, env) != 0:
        raise PolyglotError("'uv init' failed")
    template = (template_dir("python") / ENTRY_FILE).read_text()
    (directory / ENTRY_FILE).write_text(template)


PYTHON = Language(
    name="python",
    aliases=("py",),
    entry_file=ENTRY_FILE,
    run=("uv", "run", ENTRY_FILE, "{input}"),
    init=_init,
)
