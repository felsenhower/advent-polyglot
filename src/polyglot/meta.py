from dataclasses import dataclass
from pathlib import Path

import toml

from polyglot.errors import PolyglotError

META_NAME = "meta.toml"
SCHEMA = 1


@dataclass(frozen=True)
class Meta:
    language: str
    day: int
    part: int
    created: str


def save_meta(directory: Path, meta: Meta) -> None:
    data = {
        "schema": SCHEMA,
        "language": meta.language,
        "day": meta.day,
        "part": meta.part,
        "created": meta.created,
    }
    (directory / META_NAME).write_text(toml.dumps(data))


def load_meta(directory: Path) -> Meta:
    path = directory / META_NAME
    if not path.is_file():
        raise PolyglotError(f"{META_NAME} not found; run this inside a puzzle directory")
    try:
        data = toml.loads(path.read_text())
        return Meta(
            language=data["language"],
            day=data["day"],
            part=data["part"],
            created=data["created"],
        )
    except (toml.TomlDecodeError, KeyError) as error:
        raise PolyglotError(f"invalid {META_NAME}: {error}") from None
