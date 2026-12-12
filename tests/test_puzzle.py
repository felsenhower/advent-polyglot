import tempfile
import unittest
from pathlib import Path

from polyglot.errors import PolyglotError
from polyglot.paths import CONFIG_NAME, find_root
from polyglot.puzzle import META_NAME, Meta, load_meta, save_meta


class MetaTest(unittest.TestCase):
    def test_round_trip(self) -> None:
        meta = Meta(language="python", day=3, part=2, created="2026-12-12T10:00:00+00:00")
        with tempfile.TemporaryDirectory() as tmp:
            save_meta(Path(tmp), meta)
            self.assertEqual(load_meta(Path(tmp)), meta)

    def test_missing_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(PolyglotError):
            load_meta(Path(tmp))

    def test_missing_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / META_NAME).write_text('language = "python"\n')
            with self.assertRaises(PolyglotError):
                load_meta(Path(tmp))


class FindRootTest(unittest.TestCase):
    def test_finds_closest_ancestor(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / CONFIG_NAME).touch()
            nested = root / "a" / "b"
            nested.mkdir(parents=True)
            self.assertEqual(find_root(nested), root)
            self.assertEqual(find_root(root), root)

    def test_outside_repository(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(PolyglotError):
            find_root(Path(tmp))
