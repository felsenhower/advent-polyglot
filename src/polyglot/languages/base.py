from collections.abc import Callable, Mapping
from dataclasses import dataclass
from importlib.resources import files
from importlib.resources.abc import Traversable
from pathlib import Path

InitHook = Callable[[Path, Mapping[str, str]], None]


def template_dir(name: str) -> Traversable:
    return files("polyglot") / "templates" / "languages" / name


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
    run: tuple[str, ...]
    build: tuple[str, ...] | None = None
    # Feed the input file on stdin instead of passing its path.
    stdin: bool = False
    # Defaults to copying the language's template directory.
    init: InitHook | None = None

    def initialize(self, directory: Path, env: Mapping[str, str]) -> None:
        if self.init:
            self.init(directory, env)
        else:
            _copy_tree(template_dir(self.name), directory)
