"""Bazh language lexer, parser, and tree-walking interpreter.

Bazh is a small, readable, dynamically typed language with optional type
annotations, functions, structs, arrays, and explicit pointers.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Iterable


class BazhError(Exception):
    """A user-facing Bazh error."""


class BazhSyntaxError(BazhError):
    pass


@dataclass
class Token:
    kind: str
    value: Any
    line: int
    column: int


_MULTI = ("==", "!=", "<=", ">=", "+=", "-=", "*=", "/=", "%=", "->", "&&", "||")
_SINGLE = set("+-*/%(){}[],:;.=<>!&|")


def tokenize(source: str) -> list[Token]:
    tokens: list[Token] = []
    i, line, col = 0, 1, 1
    n = len(source)
    while i < n:
        ch = source[i]
        if ch in " \t\r":
            i += 1
            col += 1
            continue
        if ch == "\n":
            tokens.append(Token("NEWLINE", "\n", line, col))
            i += 1
            line += 1
            col = 1
            continue
        if ch == "#" or (ch == "/" and i + 1 < n and source[i + 1] == "/"):
            while i < n and source[i] != "\n":
                i += 1
                col += 1
            continue
        if ch.isdigit():
            start, start_col = i, col
            while i < n and source[i].isdigit():
                i += 1
                col += 1
            if i < n and source[i] == "." and i + 1 < n and source[i + 1].isdigit():
                i += 1
                col += 1
                while i < n and source[i].isdigit():
                    i += 1
                    col += 1
                value: Any = float(source[start:i])
            else:
                value = int(source[start:i])
            tokens.append(Token("NUMBER", value, line, start_col))
            continue
        if ch in "'\"":
            quote, start_line, start_col = ch, line, col
            i += 1
            col += 1
            chars: list[str] = []
            while i < n and source[i] != quote:
                if source[i] == "\n":
                    raise BazhSyntaxError(f"Unterminated string at line {start_line}, column {start_col}")
                if source[i] == "\\":
                    i += 1
                    col += 1
                    if i >= n:
                        raise BazhSyntaxError(f"Unterminated escape at line {line}, column {col}")
                    escapes = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\", "'": "'", '"': '"', "0": "\0"}
                    chars.append(escapes.get(source[i], source[i]))
                else:
                    chars.append(source[i])
                i += 1
                col += 1
            if i >= n:
                raise BazhSyntaxError(f"Unterminated string at line {start_line}, column {start_col}")
            i += 1
            col += 1
            tokens.append(Token("STRING", "".join(chars), start_line, start_col))
            continue
        if ch.isalpha() or ch == "_":
            start, start_col = i, col
            while i < n and (source[i].isalnum() or source[i] == "_"):
                i += 1
                col += 1
            tokens.append(Token("IDENT", source[start:i], line, start_col))
            continue
        matched = next((op for op in _MULTI if source.startswith(op, i)), None)
        if matched:
            tokens.append(Token("SYMBOL", matched, line, col))
            i += len(matched)
            col += len(matched)
            continue
        if ch in _SINGLE:
            tokens.append(Token("SYMBOL", ch, line, col))
            i += 1
            col += 1
            continue
        raise BazhSyntaxError(f"Unexpected character {ch!r} at line {line}, column {col}")
    tokens.append(Token("EOF", None, line, col))
    return tokens


# ----- AST -----
@dataclass
class Node:
    pass

@dataclass
class Literal(Node):
    value: Any

@dataclass
class Name(Node):
    value: str

@dataclass
class ArrayLiteral(Node):
    values: list[Node]

@dataclass
class Unary(Node):
    op: str
    right: Node

@dataclass
class Binary(Node):
    left: Node
    op: str
    right: Node

@dataclass
class Assign(Node):
    target: Node
    op: str
    value: Node

@dataclass
class Call(Node):
    callee: Node
    args: list[Node]

@dataclass
class Index(Node):
    value: Node
    index: Node

@dataclass
class Member(Node):
    value: Node
    name: str

@dataclass
class VarDecl(Node):
    name: str
    value: Node | None
    mutable: bool

@dataclass
class FunctionDecl(Node):
    name: str
    params: list[str]
    body: Block

@dataclass
class StructDecl(Node):
    name: str
    fields: list[str]

@dataclass
class Block(Node):
    statements: list[Node]

@dataclass
class ExpressionStmt(Node):
    expression: Node

@dataclass
class IfStmt(Node):
    condition: Node
    then_branch: Block
    else_branch: Block | IfStmt | None

@dataclass
class WhileStmt(Node):
    condition: Node
    body: Block

@dataclass
class ForStmt(Node):
    name: str
    iterable: Node
    body: Block

@dataclass
class ReturnStmt(Node):
    value: Node | None

@dataclass
class BreakStmt(Node):
    pass

@dataclass
class ContinueStmt(Node):
    pass


class Parser:
    PRECEDENCE = {
        "=": 1, "+=": 1, "-=": 1, "*=": 1, "/=": 1, "%=": 1,
        "or": 2, "||": 2,
        "and": 3, "&&": 3,
        "==": 4, "!=": 4,
        "<": 5, "<=": 5, ">": 5, ">=": 5, "in": 5,
        "+": 6, "-": 6,
        "*": 7, "/": 7, "%": 7,
    }

    def __init__(self, source: str):
        self.tokens = tokenize(source)
        self.pos = 0

    @property
    def current(self) -> Token:
        return self.tokens[self.pos]

    def advance(self) -> Token:
        token = self.current
        if token.kind != "EOF":
            self.pos += 1
        return token

    def check(self, value: str) -> bool:
        return self.current.value == value

    def match(self, *values: str) -> bool:
        if self.current.value in values:
            self.advance()
            return True
        return False

    def expect(self, value: str) -> Token:
        if not self.check(value):
            token = self.current
            raise BazhSyntaxError(f"Expected {value!r}, got {token.value!r} at line {token.line}, column {token.column}")
        return self.advance()

    def expect_ident(self) -> str:
        token = self.current
        if token.kind != "IDENT":
            raise BazhSyntaxError(f"Expected a name at line {token.line}, column {token.column}")
        self.advance()
        return str(token.value)

    def separators(self) -> None:
        while self.current.kind == "NEWLINE" or self.check(";"):
            self.advance()

    def parse(self) -> list[Node]:
        statements: list[Node] = []
        self.separators()
        while self.current.kind != "EOF":
            statements.append(self.statement())
            if self.current.kind != "EOF" and not self.check("}") and self.current.kind != "NEWLINE" and not self.check(";"):
                t = self.current
                raise BazhSyntaxError(f"Expected a new line or ';' at line {t.line}, column {t.column}")
            self.separators()
        return statements

    def statement(self) -> Node:
        if self.match("let", "var", "const"):
            keyword = self.tokens[self.pos - 1].value
            name = self.expect_ident()
            if self.match(":"):
                self.parse_type()
            value = self.expression() if self.match("=") else None
            if keyword == "const" and value is None:
                raise BazhSyntaxError("A const declaration needs a value")
            return VarDecl(name, value, keyword != "const")
        if self.match("fn", "func", "function"):
            name = self.expect_ident()
            self.expect("(")
            params: list[str] = []
            if not self.check(")"):
                while True:
                    params.append(self.expect_ident())
                    if self.match(":"):
                        self.parse_type()
                    if not self.match(","):
                        break
            self.expect(")")
            if self.match("->"):
                self.parse_type()
            return FunctionDecl(name, params, self.block())
        if self.match("struct"):
            name = self.expect_ident()
            self.expect("{")
            fields: list[str] = []
            self.separators()
            while not self.check("}"):
                fields.append(self.expect_ident())
                if self.match(":"):
                    self.parse_type()
                if not self.check("}") and self.current.kind != "NEWLINE" and not self.check(";") and not self.check(","):
                    t = self.current
                    raise BazhSyntaxError(f"Expected a separator in struct at line {t.line}, column {t.column}")
                self.match(",")
                self.separators()
            self.expect("}")
            return StructDecl(name, fields)
        if self.match("if"):
            condition = self.condition_expression()
            then_branch = self.block()
            separator_position = self.pos
            self.separators()
            else_branch: Block | IfStmt | None = None
            if self.match("else"):
                if self.match("if"):
                    else_condition = self.condition_expression()
                    else_then = self.block()
                    self.separators()
                    else_else = None
                    if self.match("else"):
                        else_else = self.block()
                    else_branch = IfStmt(else_condition, else_then, else_else)
                else:
                    else_branch = self.block()
            else:
                # Leave line separators for the enclosing block when there is no else.
                self.pos = separator_position
            return IfStmt(condition, then_branch, else_branch)
        if self.match("while"):
            return WhileStmt(self.condition_expression(), self.block())
        if self.match("for"):
            name = self.expect_ident()
            if not self.match("in"):
                t = self.current
                raise BazhSyntaxError(f"Expected 'in' in for loop at line {t.line}, column {t.column}")
            return ForStmt(name, self.expression(), self.block())
        if self.match("return"):
            if self.current.kind in ("NEWLINE", "EOF") or self.check(";") or self.check("}"):
                return ReturnStmt(None)
            return ReturnStmt(self.expression())
        if self.match("break"):
            return BreakStmt()
        if self.match("continue"):
            return ContinueStmt()
        if self.check("{"):
            return self.block()
        return ExpressionStmt(self.expression())

    def parse_type(self) -> None:
        # Type annotations are currently descriptive; runtime values stay dynamic.
        self.expect_ident()
        if self.match("["):
            self.parse_type()
            self.expect("]")

    def condition_expression(self) -> Node:
        if self.match("("):
            expr = self.expression()
            self.expect(")")
            return expr
        return self.expression()

    def block(self) -> Block:
        self.expect("{")
        self.separators()
        statements: list[Node] = []
        while not self.check("}") and self.current.kind != "EOF":
            statements.append(self.statement())
            if not self.check("}") and self.current.kind != "EOF" and self.current.kind != "NEWLINE" and not self.check(";"):
                t = self.current
                raise BazhSyntaxError(f"Expected a new line or ';' at line {t.line}, column {t.column}")
            self.separators()
        self.expect("}")
        return Block(statements)

    def expression(self, min_precedence: int = 1) -> Node:
        token = self.advance()
        if token.kind == "NUMBER" or token.kind == "STRING":
            left: Node = Literal(token.value)
        elif token.kind == "IDENT":
            word = str(token.value)
            if word == "true":
                left = Literal(True)
            elif word == "false":
                left = Literal(False)
            elif word in ("null", "nil", "none"):
                left = Literal(None)
            elif word in ("not",):
                left = Unary("!", self.expression(8))
            else:
                left = Name(word)
        elif token.value in ("!", "-", "+", "*", "&"):
            left = Unary(str(token.value), self.expression(8))
        elif token.value == "(":
            left = self.expression()
            self.expect(")")
        elif token.value == "[":
            values: list[Node] = []
            if not self.check("]"):
                while True:
                    values.append(self.expression())
                    if not self.match(","):
                        break
            self.expect("]")
            left = ArrayLiteral(values)
        else:
            raise BazhSyntaxError(f"Expected an expression, got {token.value!r} at line {token.line}, column {token.column}")

        while True:
            # Postfix call, indexing, and member access bind most tightly.
            if 9 >= min_precedence and self.match("("):
                args: list[Node] = []
                if not self.check(")"):
                    while True:
                        args.append(self.expression())
                        if not self.match(","):
                            break
                self.expect(")")
                left = Call(left, args)
                continue
            if 9 >= min_precedence and self.match("["):
                index = self.expression()
                self.expect("]")
                left = Index(left, index)
                continue
            if 9 >= min_precedence and self.match("."):
                left = Member(left, self.expect_ident())
                continue
            op = self.current.value
            precedence = self.PRECEDENCE.get(op)
            if precedence is None or precedence < min_precedence:
                break
            self.advance()
            next_min = precedence if op in ("=", "+=", "-=", "*=", "/=", "%=") else precedence + 1
            right = self.expression(next_min)
            if op in ("=", "+=", "-=", "*=", "/=", "%="):
                left = Assign(left, str(op), right)
            else:
                left = Binary(left, str(op), right)
        return left


# ----- Runtime -----
@dataclass
class Cell:
    value: Any
    mutable: bool = True

@dataclass
class ListCell:
    values: list[Any]
    index: int
    mutable: bool = True
    @property
    def value(self) -> Any:
        return self.values[self.index]
    @value.setter
    def value(self, value: Any) -> None:
        self.values[self.index] = value

@dataclass
class Pointer:
    cell: Cell | ListCell

class Environment:
    def __init__(self, parent: Environment | None = None):
        self.parent = parent
        self.values: dict[str, Cell] = {}

    def define(self, name: str, value: Any, mutable: bool = True) -> None:
        if name in self.values:
            raise BazhError(f"'{name}' is already defined in this scope")
        self.values[name] = Cell(value, mutable)

    def find_cell(self, name: str) -> Cell:
        if name in self.values:
            return self.values[name]
        if self.parent is not None:
            return self.parent.find_cell(name)
        raise BazhError(f"Unknown name '{name}'")

    def get(self, name: str) -> Any:
        return self.find_cell(name).value

@dataclass
class UserFunction:
    name: str
    params: list[str]
    body: Block
    closure: Environment

@dataclass
class StructType:
    name: str
    fields: list[str]

@dataclass
class StructInstance:
    struct_type: StructType
    fields: dict[str, Cell]


class ReturnSignal(Exception):
    def __init__(self, value: Any):
        self.value = value

class BreakSignal(Exception):
    pass

class ContinueSignal(Exception):
    pass


def _format(value: Any) -> str:
    if value is True:
        return "true"
    if value is False:
        return "false"
    if value is None:
        return "null"
    if isinstance(value, list):
        return "[" + ", ".join(_format(v) for v in value) + "]"
    if isinstance(value, Pointer):
        return f"<pointer {id(value.cell):x}>"
    if isinstance(value, StructInstance):
        fields = ", ".join(f"{k}: {_format(v.value)}" for k, v in value.fields.items())
        return f"{value.struct_type.name}{{{fields}}}"
    return str(value)


class Interpreter:
    def __init__(self, output: Callable[[str], None] = print, input_fn: Callable[[str], str] = input):
        self.output = output
        self.input_fn = input_fn
        self.globals = Environment()
        self._install_builtins()

    def _install_builtins(self) -> None:
        def bazh_print(*values: Any) -> None:
            self.output(" ".join(_format(v) for v in values))
            return None
        def bazh_input(prompt: Any = "") -> str:
            return self.input_fn(str(prompt))
        def checked_int(value: Any = 0) -> int:
            try: return int(value)
            except (TypeError, ValueError) as exc: raise BazhError(f"Cannot convert {value!r} to int") from exc
        def checked_float(value: Any = 0) -> float:
            try: return float(value)
            except (TypeError, ValueError) as exc: raise BazhError(f"Cannot convert {value!r} to float") from exc
        def push(values: list[Any], value: Any) -> int:
            if not isinstance(values, list): raise BazhError("push() expects an array")
            values.append(value)
            return len(values)
        def pop(values: list[Any]) -> Any:
            if not isinstance(values, list): raise BazhError("pop() expects an array")
            if not values: raise BazhError("Cannot pop from an empty array")
            return values.pop()
        def require_args(name: str, args: tuple[Any, ...], count: int) -> None:
            if len(args) != count: raise BazhError(f"{name}() expects {count} argument(s), got {len(args)}")
        builtins: dict[str, Any] = {
            "print": bazh_print,
            "input": bazh_input,
            "len": len,
            "str": _format,
            "int": checked_int,
            "float": checked_float,
            "bool": bool,
            "type": lambda x: self.type_name(x),
            "range": range,
            "abs": abs,
            "min": min,
            "max": max,
            "sum": sum,
            "round": round,
            "push": push,
            "pop": pop,
            "assert": lambda condition, message="assertion failed": None if condition else (_raise(BazhError(str(message)))),
        }
        for name, value in builtins.items():
            self.globals.define(name, value, mutable=False)

    @staticmethod
    def type_name(value: Any) -> str:
        if value is None: return "null"
        if isinstance(value, bool): return "bool"
        if isinstance(value, int): return "int"
        if isinstance(value, float): return "float"
        if isinstance(value, str): return "string"
        if isinstance(value, list): return "array"
        if isinstance(value, Pointer): return "pointer"
        if isinstance(value, StructInstance): return value.struct_type.name
        if isinstance(value, UserFunction): return "function"
        return getattr(value, "__name__", type(value).__name__)

    def run(self, source: str, env: Environment | None = None) -> Any:
        statements = Parser(source).parse()
        target = env or self.globals
        try:
            self.execute(statements, target)
        except ReturnSignal:
            raise BazhError("return used outside a function")
        except BreakSignal:
            raise BazhError("break used outside a loop")
        except ContinueSignal:
            raise BazhError("continue used outside a loop")
        return None

    def execute(self, statements: Iterable[Node], env: Environment) -> None:
        for statement in statements:
            self.execute_statement(statement, env)

    def execute_block(self, block: Block, parent: Environment, new_scope: bool = True) -> None:
        env = Environment(parent) if new_scope else parent
        self.execute(block.statements, env)

    def execute_statement(self, node: Node, env: Environment) -> None:
        if isinstance(node, VarDecl):
            value = self.evaluate(node.value, env) if node.value is not None else None
            env.define(node.name, value, node.mutable)
            return
        if isinstance(node, FunctionDecl):
            env.define(node.name, UserFunction(node.name, node.params, node.body, env), mutable=False)
            return
        if isinstance(node, StructDecl):
            env.define(node.name, StructType(node.name, node.fields), mutable=False)
            return
        if isinstance(node, Block):
            self.execute_block(node, env)
            return
        if isinstance(node, ExpressionStmt):
            self.evaluate(node.expression, env)
            return
        if isinstance(node, IfStmt):
            if self.evaluate(node.condition, env):
                self.execute_block(node.then_branch, env)
            elif node.else_branch is not None:
                if isinstance(node.else_branch, IfStmt):
                    self.execute_statement(node.else_branch, env)
                else:
                    self.execute_block(node.else_branch, env)
            return
        if isinstance(node, WhileStmt):
            while self.evaluate(node.condition, env):
                try:
                    self.execute_block(node.body, env)
                except ContinueSignal:
                    continue
                except BreakSignal:
                    break
            return
        if isinstance(node, ForStmt):
            iterable = self.evaluate(node.iterable, env)
            try:
                iterator = iter(iterable)
            except TypeError as exc:
                raise BazhError("The value in a for loop must be iterable") from exc
            for value in iterator:
                loop_env = Environment(env)
                loop_env.define(node.name, value)
                try:
                    self.execute_block(node.body, loop_env)
                except ContinueSignal:
                    continue
                except BreakSignal:
                    break
            return
        if isinstance(node, ReturnStmt):
            raise ReturnSignal(self.evaluate(node.value, env) if node.value is not None else None)
        if isinstance(node, BreakStmt):
            raise BreakSignal()
        if isinstance(node, ContinueStmt):
            raise ContinueSignal()
        raise BazhError(f"Internal error: unsupported statement {type(node).__name__}")

    def evaluate(self, node: Node | None, env: Environment) -> Any:
        if node is None:
            return None
        if isinstance(node, Literal):
            return node.value
        if isinstance(node, Name):
            return env.get(node.value)
        if isinstance(node, ArrayLiteral):
            return [self.evaluate(v, env) for v in node.values]
        if isinstance(node, Unary):
            if node.op == "&":
                return Pointer(self.resolve_cell(node.right, env))
            if node.op == "*":
                pointer = self.evaluate(node.right, env)
                if not isinstance(pointer, Pointer):
                    raise BazhError("You can only dereference a pointer")
                return pointer.cell.value
            right = self.evaluate(node.right, env)
            if node.op == "!": return not self.truthy(right)
            if node.op == "-": return -right
            if node.op == "+": return +right
        if isinstance(node, Binary):
            left = self.evaluate(node.left, env)
            if node.op in ("and", "&&"):
                return self.evaluate(node.right, env) if self.truthy(left) else left
            if node.op in ("or", "||"):
                return left if self.truthy(left) else self.evaluate(node.right, env)
            right = self.evaluate(node.right, env)
            try:
                operations = {
                    "+": lambda: left + right, "-": lambda: left - right,
                    "*": lambda: left * right, "/": lambda: left / right,
                    "%": lambda: left % right, "==": lambda: left == right,
                    "!=": lambda: left != right, "<": lambda: left < right,
                    "<=": lambda: left <= right, ">": lambda: left > right,
                    ">=": lambda: left >= right, "in": lambda: left in right,
                }
                return operations[node.op]()
            except KeyError as exc:
                raise BazhError(f"Unknown operator {node.op}") from exc
            except (TypeError, ValueError, ZeroDivisionError) as exc:
                raise BazhError(f"Cannot apply '{node.op}' to {self.type_name(left)} and {self.type_name(right)}: {exc}") from exc
        if isinstance(node, Assign):
            cell = self.resolve_cell(node.target, env)
            if not cell.mutable:
                raise BazhError("Cannot assign to a const value")
            value = self.evaluate(node.value, env)
            if node.op != "=":
                op = node.op[0]
                try:
                    value = {"+": lambda: cell.value + value, "-": lambda: cell.value - value,
                             "*": lambda: cell.value * value, "/": lambda: cell.value / value,
                             "%": lambda: cell.value % value}[op]()
                except (TypeError, ValueError, ZeroDivisionError) as exc:
                    raise BazhError(f"Invalid compound assignment: {exc}") from exc
            cell.value = value
            return value
        if isinstance(node, Call):
            callee = self.evaluate(node.callee, env)
            args = [self.evaluate(arg, env) for arg in node.args]
            if isinstance(callee, UserFunction):
                if len(args) != len(callee.params):
                    raise BazhError(f"{callee.name}() expects {len(callee.params)} argument(s), got {len(args)}")
                call_env = Environment(callee.closure)
                for name, value in zip(callee.params, args):
                    call_env.define(name, value)
                try:
                    self.execute(callee.body.statements, call_env)
                except ReturnSignal as signal:
                    return signal.value
                return None
            if isinstance(callee, StructType):
                if len(args) > len(callee.fields):
                    raise BazhError(f"{callee.name}() accepts at most {len(callee.fields)} field value(s)")
                fields = {name: Cell(args[i] if i < len(args) else None) for i, name in enumerate(callee.fields)}
                return StructInstance(callee, fields)
            if callable(callee):
                try:
                    return callee(*args)
                except BazhError:
                    raise
                except (TypeError, ValueError, IndexError, KeyError, OverflowError) as exc:
                    raise BazhError(f"Function call failed: {exc}") from exc
            raise BazhError(f"A {self.type_name(callee)} value is not callable")
        if isinstance(node, Index):
            value = self.evaluate(node.value, env)
            index = self.evaluate(node.index, env)
            try:
                return value[index]
            except (TypeError, IndexError, KeyError) as exc:
                raise BazhError(f"Invalid index: {exc}") from exc
        if isinstance(node, Member):
            value = self.evaluate(node.value, env)
            if isinstance(value, StructInstance) and node.name in value.fields:
                return value.fields[node.name].value
            if isinstance(value, dict) and node.name in value:
                return value[node.name]
            raise BazhError(f"'{self.type_name(value)}' has no field '{node.name}'")
        raise BazhError(f"Internal error: unsupported expression {type(node).__name__}")

    def resolve_cell(self, node: Node, env: Environment) -> Cell | ListCell:
        if isinstance(node, Name):
            return env.find_cell(node.value)
        if isinstance(node, Unary) and node.op == "*":
            pointer = self.evaluate(node.right, env)
            if not isinstance(pointer, Pointer):
                raise BazhError("The left side of '*' must be a pointer")
            return pointer.cell
        if isinstance(node, Member):
            value = self.evaluate(node.value, env)
            if isinstance(value, StructInstance) and node.name in value.fields:
                return value.fields[node.name]
            raise BazhError(f"'{self.type_name(value)}' has no assignable field '{node.name}'")
        if isinstance(node, Index):
            value = self.evaluate(node.value, env)
            index = self.evaluate(node.index, env)
            if isinstance(value, list):
                try: return ListCell(value, index)
                except (TypeError, IndexError) as exc: raise BazhError(f"Invalid array index: {exc}") from exc
            raise BazhError("Only array items can be assigned")
        raise BazhError("Invalid assignment target")

    @staticmethod
    def truthy(value: Any) -> bool:
        return bool(value)


def _raise(error: Exception) -> None:
    raise error
