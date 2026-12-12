import tempfile
import unittest
from pathlib import Path

from polyglot.config import Config
from polyglot.errors import PolyglotError
from polyglot.lock import MANGLED_MARKER, Lock, lock_path, read_lock, write_lock


def make_lock(mangled: bool) -> Lock:
    return Lock(
        config=Config(12, "random", ("python", "c"), "same", mangled, 1),
        state={"assignments": {"1.1": "python", "1.2": "python"}},
        puzzles={"1.1": {"language": "python", "forced": False, "done": True}},
        mangled=mangled,
    )


class LockTest(unittest.TestCase):
    def test_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(read_lock(Path(tmp)))

    def test_round_trip(self) -> None:
        for mangled in (False, True):
            with self.subTest(mangled=mangled), tempfile.TemporaryDirectory() as tmp:
                lock = make_lock(mangled)
                write_lock(Path(tmp), lock)
                self.assertEqual(read_lock(Path(tmp)), lock)

    def test_mangled_hides_content(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write_lock(Path(tmp), make_lock(True))
            text = lock_path(Path(tmp)).read_text()
            self.assertTrue(text.startswith(MANGLED_MARKER + "\n"))
            self.assertNotIn("python", text)
            self.assertNotIn("assignments", text)

    def test_plain_is_readable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write_lock(Path(tmp), make_lock(False))
            self.assertIn("assignments", lock_path(Path(tmp)).read_text())

    def test_corrupt(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            lock_path(Path(tmp)).write_text(MANGLED_MARKER + "\n!!!not base64!!!\n")
            with self.assertRaises(PolyglotError):
                read_lock(Path(tmp))
