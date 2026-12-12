from pathlib import Path

from polyglot.errors import PolyglotError

CONFIG_NAME = "polyglot.toml"


def find_root(start: Path | None = None) -> Path:
    """Return the closest directory (starting at `start`) that contains polyglot.toml."""
    start = (start or Path.cwd()).resolve()
    for directory in (start, *start.parents):
        if (directory / CONFIG_NAME).is_file():
            return directory
    raise PolyglotError(f"not inside a polyglot repository ({CONFIG_NAME} not found)")
