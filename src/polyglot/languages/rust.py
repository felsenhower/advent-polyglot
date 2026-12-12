from collections.abc import Mapping
from pathlib import Path

from polyglot.languages.base import Language, scaffold, template_dir

ENTRY_FILE = "src/main.rs"
# The package name is fixed because directory names like "01" are not valid crate names.
CARGO_INIT = ("cargo", "init", "--bin", "--name", "main", "--vcs", "git")


def _init(directory: Path, env: Mapping[str, str]) -> None:
    scaffold(directory, env, CARGO_INIT)
    template = (template_dir("rust") / "main.rs").read_text()
    (directory / ENTRY_FILE).write_text(template)


RUST = Language(
    name="rust",
    aliases=("rs",),
    entry_file=ENTRY_FILE,
    run=("cargo", "run", "--release", "--quiet", "--", "{input}"),
    build=("cargo", "build", "--release"),
    init=_init,
)
