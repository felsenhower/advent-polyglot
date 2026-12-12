import argparse
import os
import sys
from importlib.metadata import version
from pathlib import Path

from polyglot.errors import PolyglotError
from polyglot.init import init_repo
from polyglot.languages import LANGUAGES
from polyglot.paths import find_root
from polyglot.process import tool_env
from polyglot.puzzle import build_puzzle, init_puzzle, run_puzzle


def _init(args: argparse.Namespace) -> int:
    return init_repo(Path.cwd(), args.force)


def _languages(args: argparse.Namespace) -> int:
    for language in LANGUAGES:
        aliases = f" (aliases: {', '.join(language.aliases)})" if language.aliases else ""
        print(f"{language.name}{aliases}")
    return 0


def _exec(args: argparse.Namespace) -> int:
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        raise PolyglotError("no command given")
    env = tool_env(find_root())
    try:
        os.execvpe(command[0], command, env)
    except FileNotFoundError:
        raise PolyglotError(f"command not found: {command[0]}") from None


def _puzzle_init(args: argparse.Namespace) -> int:
    directory = Path.cwd().resolve()
    return init_puzzle(directory, find_root(), args.language, args.day, args.part, args.force)


def _puzzle_build(args: argparse.Namespace) -> int:
    return build_puzzle(Path.cwd().resolve(), find_root())


def _puzzle_run(args: argparse.Namespace) -> int:
    return run_puzzle(Path.cwd().resolve(), find_root(), args.input)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="polyglot")
    parser.add_argument("--version", action="version", version=version("polyglot"))
    subparsers = parser.add_subparsers(dest="subcommand")

    init = subparsers.add_parser("init", help="set up the current directory")
    init.add_argument("--force", action="store_true", help="overwrite the wrapper scripts")
    init.set_defaults(handler=_init)

    languages = subparsers.add_parser("languages", help="list supported languages")
    languages.set_defaults(handler=_languages)

    exec_parser = subparsers.add_parser("exec", help="run a command in the container")
    exec_parser.add_argument("command", nargs=argparse.REMAINDER)
    exec_parser.set_defaults(handler=_exec)

    puzzle = subparsers.add_parser("puzzle", help="work on the puzzle in the current directory")
    puzzle_commands = puzzle.add_subparsers(dest="puzzle_command", required=True)

    puzzle_init = puzzle_commands.add_parser("init", help="create a solution template")
    puzzle_init.add_argument("language", nargs="?", help="language name or alias")
    puzzle_init.add_argument("--day", type=int, required=True)
    puzzle_init.add_argument("--part", type=int, required=True)
    puzzle_init.add_argument("--force", action="store_true", help="initialize again")
    puzzle_init.set_defaults(handler=_puzzle_init)

    puzzle_build = puzzle_commands.add_parser("build", help="build the solution")
    puzzle_build.set_defaults(handler=_puzzle_build)

    puzzle_run = puzzle_commands.add_parser("run", help="build and run the solution")
    puzzle_run.add_argument("input", nargs="?", default="input.txt", help="input file")
    puzzle_run.set_defaults(handler=_puzzle_run)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not hasattr(args, "handler"):
        parser.print_help()
        return 0
    try:
        return args.handler(args)
    except PolyglotError as error:
        print(f"polyglot: {error}", file=sys.stderr)
        return 1
