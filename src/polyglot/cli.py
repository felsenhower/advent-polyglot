import argparse
from importlib.metadata import version
from pathlib import Path

from polyglot.init import init_repo


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="polyglot")
    parser.add_argument("--version", action="version", version=version("polyglot"))
    subparsers = parser.add_subparsers(dest="command")

    init_parser = subparsers.add_parser("init", help="set up the current directory")
    init_parser.add_argument("--force", action="store_true", help="overwrite the wrapper scripts")

    args = parser.parse_args(argv)
    if args.command == "init":
        return init_repo(Path.cwd(), args.force)
    parser.print_help()
    return 0
