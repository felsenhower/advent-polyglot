import shutil
import tempfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from importlib.resources import files
from importlib.resources.abc import Traversable
from pathlib import Path

from polyglot.errors import PolyglotError
from polyglot.process import run

InitHook = Callable[[Path, Mapping[str, str]], None]
# (puzzle directory, absolute input file, repository root, environment) -> exit code
RunHook = Callable[[Path, Path, Path, Mapping[str, str]], int]


def template_dir(name: str) -> Traversable:
    return files("polyglot") / "templates" / "languages" / name


def scaffold(directory: Path, env: Mapping[str, str], command: Sequence[str]) -> None:
    """Run a project generator in a scratch directory and copy its output, minus .git, over."""
    # Generators only write a .gitignore outside of git repositories.
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp) / directory.name
        scratch.mkdir()
        if run(command, scratch, env) != 0:
            raise PolyglotError(f"'{' '.join(command)}' failed")
        for entry in scratch.iterdir():
            if entry.name == ".git":
                continue
            if entry.is_dir():
                shutil.copytree(entry, directory / entry.name, dirs_exist_ok=True)
            else:
                shutil.copy2(entry, directory / entry.name)


def _copy_tree(source: Traversable, destination: Path) -> None:
    destination.mkdir(exist_ok=True)
    for entry in source.iterdir():
        if entry.is_dir():
            _copy_tree(entry, destination / entry.name)
        else:
            (destination / entry.name).write_bytes(entry.read_bytes())


@dataclass(frozen=True)
class Language:
    name: str
    aliases: tuple[str, ...]
    entry_file: str
    # `{input}` is replaced by the absolute path of the input file.
    run: tuple[str, ...] = ()
    build: tuple[str, ...] | None = None
    # Feed the input file on stdin instead of passing its path.
    stdin: bool = False
    # Defaults to copying the language's template directory.
    init: InitHook | None = None
    # Replaces `run` for languages that need more than a command line.
    runner: RunHook | None = None

    def initialize(self, directory: Path, env: Mapping[str, str]) -> None:
        if self.init:
            self.init(directory, env)
        else:
            _copy_tree(template_dir(self.name), directory)

    def execute(
        self, directory: Path, input_path: Path, root: Path, env: Mapping[str, str]
    ) -> int:
        if self.runner:
            return self.runner(directory, input_path, root, env)
        command = [part.replace("{input}", str(input_path)) for part in self.run]
        return run(command, directory, env, stdin_path=input_path if self.stdin else None)
