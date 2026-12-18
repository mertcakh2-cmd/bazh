"""Command-line interface for the Bazh language."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .interpreter import BazhError, Interpreter, Parser, tokenize


def run_file(path: Path, check_only: bool = False) -> int:
    try:
        source = path.read_text(encoding="utf-8")
        if check_only:
            Parser(source).parse()
            print(f"OK: {path} is valid Bazh syntax")
            return 0
        Interpreter().run(source)
        return 0
    except (OSError, BazhError) as exc:
        print(f"bazh: {exc}", file=sys.stderr)
        return 1


def repl() -> int:
    interpreter = Interpreter()
    print(f"Bazh {__version__} — type 'exit' to quit")
    buffer: list[str] = []
    depth = 0
    while True:
        try:
            line = input("... " if depth else "bazh> ")
        except EOFError:
            print()
            return 0
        except KeyboardInterrupt:
            print("\nUse exit to quit.")
            buffer.clear()
            depth = 0
            continue
        if not buffer and line.strip() in ("exit", "quit"):
            return 0
        buffer.append(line)
        try:
            depth = sum(1 if t.value == "{" else -1 if t.value == "}" else 0
                        for t in tokenize("\n".join(buffer)) if t.kind == "SYMBOL")
        except BazhError as exc:
            print(f"Syntax error: {exc}", file=sys.stderr)
            buffer.clear()
            depth = 0
            continue
        if depth > 0:
            continue
        source = "\n".join(buffer)
        try:
            interpreter.run(source)
        except BazhError as exc:
            print(f"Error: {exc}", file=sys.stderr)
        buffer.clear()
        depth = 0


def main(argv: list[str] | None = None) -> int:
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
