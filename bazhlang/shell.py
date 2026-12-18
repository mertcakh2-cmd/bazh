from __future__ import annotations
import os, re, sys, time
from pathlib import Path
from typing import Any

KEYWORDS = {"let","var","const","fn","func","function","struct","if","else","while","for","in","return","break","continue","and","or","not","true","false","null","nil","none"}
BUILTINS = {"print","input","len","str","int","float","bool","type","range","abs","min","max","sum","round","push","pop","assert"}
TOKEN_RE = re.compile(r"""(?P<comment>\#.*|//.*)|(?P<string>"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|(?P<number>\b\d+(?:\.\d+)?\b)|(?P<operator>->|==|!=|<=|>=|\+=|-=|\*=|/=|%=|&&|\|\||[+*/%<>=!&|.-])|(?P<identifier>[A-Za-z_][A-Za-z0-9_]*)""")

def names(interpreter: Any) -> set[str]:
    result = set(BUILTINS)
    env = getattr(interpreter, "globals", None)
    while env is not None:
        result.update(getattr(env, "values", {}).keys())
        env = getattr(env, "parent", None)
    return result

def intro() -> None:
    if not sys.stdout.isatty() or os.getenv("NO_COLOR") or os.getenv("BAZH_NO_ANIMATION"):
        return
    for frame in ("·", "✦", "✧", "✦"):
        sys.stdout.write(f"\\r\\033[36m{frame}  Bazh\\033[0m")
        sys.stdout.flush()
        time.sleep(.045)
    sys.stdout.write("\\r\\033[36m✦  Bazh — code without the ceremony.\\033[0m\\n")

def fallback(interpreter: Any, version: str, tokenize: Any, error_type: type[Exception]) -> int:
    import readline
    def complete(text: str, state: int):
        choices = sorted(n for n in names(interpreter) | KEYWORDS if n.startswith(text))
        return choices[state] if state < len(choices) else None
    readline.set_completer(complete)
    readline.parse_and_bind("tab: complete")
    history = Path.home() / ".bazh_history"
    try: readline.read_history_file(history)
    except OSError: pass
    readline.set_history_length(5000)
    print(f"Bazh {version} — type 'exit' to quit")
    buffer, depth = [], 0
    try:
        while True:
            try: line = input("...> " if depth else "\\033[1;36mbazh> \\033[0m")
            except EOFError:
                print(); return 0
            except KeyboardInterrupt:
                print("\\nUse exit to quit."); buffer.clear(); depth = 0; continue
            if not buffer and line.strip() in ("exit", "quit"): return 0
            buffer.append(line)
            try:
                depth = sum(1 if t.value == "{" else -1 if t.value == "}" else 0 for t in tokenize("\\n".join(buffer)) if t.kind == "SYMBOL")
            except error_type as exc:
                print(f"Syntax error: {exc}", file=sys.stderr); buffer.clear(); depth = 0; continue
            if depth > 0: continue
            try: interpreter.run("\\n".join(buffer))
            except error_type as exc: print(f"Error: {exc}", file=sys.stderr)
            buffer.clear(); depth = 0
    finally:
        try: readline.write_history_file(history)
        except OSError: pass

def run_repl(interpreter: Any, version: str, tokenize: Any, error_type: type[Exception]) -> int:
    intro()
    try:
        from prompt_toolkit import PromptSession
        from prompt_toolkit.auto_suggest import AutoSuggestFromHistory
        from prompt_toolkit.completion import WordCompleter
        from prompt_toolkit.history import FileHistory
        from prompt_toolkit.lexers import Lexer
        from prompt_toolkit.styles import Style
    except ImportError:
        return fallback(interpreter, version, tokenize, error_type)

    class BazhLexer(Lexer):
        def lex_document(self, document):
            def get_line(index):
                line = document.lines[index]
                parts, pos = [], 0
                for m in TOKEN_RE.finditer(line):
                    if m.start() > pos: parts.append(("", line[pos:m.start()]))
                    kind, value = m.lastgroup, m.group()
                    if kind == "comment": style = "class:comment"
                    elif kind == "string": style = "class:string"
                    elif kind == "number": style = "class:number"
                    elif kind == "operator": style = "class:operator"
                    elif kind == "identifier" and value in KEYWORDS: style = "class:keyword"
                    elif kind == "identifier" and value in names(interpreter): style = "class:builtin"
                    else: style = ""
                    parts.append((style, value)); pos = m.end()
                if pos < len(line): parts.append(("", line[pos:]))
                return parts
            return get_line

    style = Style.from_dict({
        "prompt":"bold #22d3ee","keyword":"bold #c084fc","builtin":"#60a5fa",
        "string":"#86efac","number":"#fbbf24","operator":"#f472b6",
        "comment":"italic #64748b","auto-suggestion":"italic #64748b",
        "completion-menu.completion":"bg:#1e293b #e2e8f0",
        "completion-menu.completion.current":"bg:#0e7490 #ffffff"})
    completer = WordCompleter(sorted(names(interpreter) | KEYWORDS), sentence=True)
    session = PromptSession(lexer=BazhLexer(), completer=completer,
        auto_suggest=AutoSuggestFromHistory(),
        history=FileHistory(str(Path.home()/".bazh_history")),
        style=style, complete_while_typing=True, enable_history_search=True)
    print(f"Bazh {version} — type 'exit' to quit")
    buffer, depth = [], 0
    while True:
        completer.words = sorted(names(interpreter) | KEYWORDS)
        try: line = session.prompt([("class:prompt", "bazh> " if not depth else "...> ")])
        except EOFError:
            print(); return 0
        except KeyboardInterrupt:
            print("\\nUse exit to quit."); buffer.clear(); depth = 0; continue
        if not buffer and line.strip() in ("exit", "quit"): return 0
        buffer.append(line)
        try:
            depth = sum(1 if t.value == "{" else -1 if t.value == "}" else 0 for t in tokenize("\\n".join(buffer)) if t.kind == "SYMBOL")
        except error_type as exc:
            print(f"\\033[31mSyntax error: {exc}\\033[0m", file=sys.stderr); buffer.clear(); depth = 0; continue
        if depth > 0: continue
        try: interpreter.run("\\n".join(buffer))
        except error_type as exc: print(f"\\033[31mError: {exc}\\033[0m", file=sys.stderr)
        buffer.clear(); depth = 0
