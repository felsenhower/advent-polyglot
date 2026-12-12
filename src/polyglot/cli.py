import argparse
from importlib.metadata import version


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="polyglot")
    parser.add_argument("--version", action="version", version=version("polyglot"))
    parser.parse_args(argv)
    parser.print_help()
    return 0
