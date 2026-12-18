"""Command-line interface for the Bazh language."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .interpreter import BazhError, Interpreter, Parser, tokenize
from .modules import configure_imports


def run_file(path: Path, check_only: bool = False) -> int:
    try:
        source = path.read_text(encoding="utf-8")
        if check_only:
            Parser(source).parse()
            print(f"OK: {path} is valid Bazh syntax")
            return 0
        interpreter = Interpreter()
        configure_imports(interpreter, path.parent)
        interpreter.run(source)
        return 0
    except (OSError, BazhError) as exc:
        print(f"bazh: {exc}", file=sys.stderr)
        return 1


def repl() -> int:
    from .shell import run_repl
    interpreter = Interpreter()
    configure_imports(interpreter, Path.cwd())
    return run_repl(interpreter, __version__, tokenize, BazhError)


def main(argv: list[str] | None = None) -> int:
    actual_argv = list(sys.argv[1:] if argv is None else argv)
    if actual_argv and actual_argv[0] == 'plugin':
        from .plugins import main as plugin_main
        return plugin_main(actual_argv[1:])
    parser = argparse.ArgumentParser(prog="bazh", description="The friendly Bazh programming language")
    parser.add_argument("--version", action="version", version=f"Bazh {__version__}")
    parser.add_argument("--check", action="store_true", help="check syntax without running the file")
    parser.add_argument("file", nargs="?", help="a .bzh source file")
    parser.add_argument("extra", nargs="*", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.file is None:
        if args.check:
            parser.error("--check requires a file")
        return repl()
    path = Path(args.file)
    if args.extra:
        parser.error("unexpected extra arguments")
    return run_file(path, check_only=args.check)


if __name__ == "__main__":
    raise SystemExit(main())
