import shutil
import tempfile
from collections.abc import Mapping
from pathlib import Path

from polyglot.errors import PolyglotError
from polyglot.languages.base import Language, template_dir
from polyglot.process import run

ENTRY_FILE = "main.py"
UV_INIT = ("uv", "init", "--app", "--no-package", "--no-readme", "--no-workspace", "--vcs=git")


def _init(directory: Path, env: Mapping[str, str]) -> None:
    # uv only writes a .gitignore outside of git repositories, so generate in a scratch directory
    # and keep everything except the .git directory.
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp) / directory.name
        scratch.mkdir()
        if run(UV_INIT, scratch, env) != 0:
            raise PolyglotError("'uv init' failed")
        for entry in scratch.iterdir():
            if entry.name in (".git", ENTRY_FILE):
                continue
            if entry.is_dir():
                shutil.copytree(entry, directory / entry.name, dirs_exist_ok=True)
            else:
                shutil.copy2(entry, directory / entry.name)
    template = (template_dir("python") / ENTRY_FILE).read_text()
    (directory / ENTRY_FILE).write_text(template)


PYTHON = Language(
    name="python",
    aliases=("py",),
    entry_file=ENTRY_FILE,
    run=("uv", "run", ENTRY_FILE, "{input}"),
    init=_init,
)
