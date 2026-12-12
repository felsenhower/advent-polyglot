from collections.abc import Mapping
from pathlib import Path

from polyglot.languages.base import Language, scaffold, template_dir

ENTRY_FILE = "main.py"
UV_INIT = ("uv", "init", "--app", "--no-package", "--no-readme", "--no-workspace", "--vcs=git", "--name", "main")


def _init(directory: Path, env: Mapping[str, str]) -> None:
    scaffold(directory, env, UV_INIT)
    template = (template_dir("python") / ENTRY_FILE).read_text()
    (directory / ENTRY_FILE).write_text(template)


PYTHON = Language(
    name="python",
    aliases=("py",),
    entry_file=ENTRY_FILE,
    run=("uv", "run", ENTRY_FILE, "{input}"),
    init=_init,
)
