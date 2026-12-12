import unittest

from polyglot.config import Config, config_to_dict, parse_config
from polyglot.errors import PolyglotError


class ParseConfigTest(unittest.TestCase):
    def test_empty_gives_defaults(self) -> None:
        self.assertEqual(parse_config({}), Config())

    def test_round_trip(self) -> None:
        config = Config(12, "pool", ("python", "c"), "different", True, 2)
        self.assertEqual(parse_config(config_to_dict(config)), config)

    def test_unknown_key(self) -> None:
        with self.assertRaisesRegex(PolyglotError, "unknown key"):
            parse_config({"challenge": {"mdoe": "random"}})

    def test_unknown_table(self) -> None:
        with self.assertRaisesRegex(PolyglotError, "unknown table"):
            parse_config({"challange": {}})

    def test_invalid_values(self) -> None:
        invalid = [
            {"event": {"days": 24}},
            {"challenge": {"mode": "chaos"}},
            {"challenge": {"languages": "python"}},
            {"challenge": {"part_language": "both"}},
            {"challenge": {"mangle_lock": "yes"}},
            {"challenge": {"uses_per_language": 0}},
        ]
        for data in invalid:
            with self.subTest(data=data), self.assertRaises(PolyglotError):
                parse_config(data)
