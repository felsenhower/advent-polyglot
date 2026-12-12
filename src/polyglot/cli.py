import argparse
import os
import sys
from importlib.metadata import version
from pathlib import Path

from polyglot.errors import PolyglotError
from polyglot.game import init_challenge, mark_done, set_mangled, show_status
from polyglot.inference import resolve_day_part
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
    directory = (Path.cwd() / args.directory).resolve()
    root = find_root(directory)
    day, part = resolve_day_part(directory, args.day, args.part, not args.no_confirm)
    return init_puzzle(directory, root, args.language, day, part, args.force)


def _puzzle_build(args: argparse.Namespace) -> int:
    return build_puzzle(Path.cwd().resolve(), find_root())


def _puzzle_run(args: argparse.Namespace) -> int:
    return run_puzzle(Path.cwd().resolve(), find_root(), args.input)


def _puzzle_done(args: argparse.Namespace) -> int:
    return mark_done(Path.cwd().resolve(), find_root())


def _challenge_init(args: argparse.Namespace) -> int:
    return init_challenge(find_root(), args.force)


def _challenge_status(args: argparse.Namespace) -> int:
    return show_status(find_root())


def _challenge_mangle(args: argparse.Namespace) -> int:
    return set_mangled(find_root(), True)


def _challenge_unmangle(args: argparse.Namespace) -> int:
    return set_mangled(find_root(), False)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="polyglot")
    parser.add_argument("--version", action="version", version=version("polyglot"))
    subparsers = parser.add_subparsers(dest="subcommand")

    init = subparsers.add_parser("init", help="set up the current directory")
    init.add_argument("-f", "--force", action="store_true", help="overwrite the wrapper scripts")
    init.set_defaults(handler=_init)

    languages = subparsers.add_parser("languages", help="list supported languages")
    languages.set_defaults(handler=_languages)

    exec_parser = subparsers.add_parser("exec", help="run a command in the container")
    exec_parser.add_argument("command", nargs=argparse.REMAINDER)
    exec_parser.set_defaults(handler=_exec)

    puzzle = subparsers.add_parser("puzzle", help="work on the puzzle in the current directory")
    puzzle_commands = puzzle.add_subparsers(dest="puzzle_command", required=True)

    puzzle_init = puzzle_commands.add_parser("init", help="create a solution template")
    puzzle_init.add_argument("directory", nargs="?", default=".", help="puzzle directory, created if missing (default: current)")
    puzzle_init.add_argument("-l", "--language", help="language name or alias")
    puzzle_init.add_argument("-d", "--day", type=int, help="default: from the directory name")
    puzzle_init.add_argument("-p", "--part", type=int, help="default: from the directory name")
    puzzle_init.add_argument("--no-confirm", action="store_true", help="don't ask whether a day and part read from the directory name are correct")
    puzzle_init.add_argument("-f", "--force", action="store_true", help="ignore challenge restrictions and initialize again")
    puzzle_init.set_defaults(handler=_puzzle_init)

    puzzle_build = puzzle_commands.add_parser("build", help="build the solution")
    puzzle_build.set_defaults(handler=_puzzle_build)

    puzzle_run = puzzle_commands.add_parser("run", help="build and run the solution")
    puzzle_run.add_argument("input", nargs="?", default="input.txt", help="input file")
    puzzle_run.set_defaults(handler=_puzzle_run)

    puzzle_done = puzzle_commands.add_parser("done", help="mark the puzzle as solved")
    puzzle_done.set_defaults(handler=_puzzle_done)

    challenge = subparsers.add_parser("challenge", help="manage the challenge mode and progress")
    challenge_commands = challenge.add_subparsers(dest="challenge_command", required=True)

    challenge_init = challenge_commands.add_parser("init", help="create polyglot.lock")
    challenge_init.add_argument("-f", "--force", action="store_true", help="replace an existing lock file")
    challenge_init.set_defaults(handler=_challenge_init)

    challenge_status = challenge_commands.add_parser("status", help="show the progress")
    challenge_status.set_defaults(handler=_challenge_status)

    challenge_mangle = challenge_commands.add_parser("mangle", help="base64-encode polyglot.lock")
    challenge_mangle.set_defaults(handler=_challenge_mangle)

    challenge_unmangle = challenge_commands.add_parser("unmangle", help="make polyglot.lock readable")
    challenge_unmangle.set_defaults(handler=_challenge_unmangle)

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
