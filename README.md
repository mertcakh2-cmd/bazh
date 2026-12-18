# Bazh

<p align="center">
  <img src="website/assets/bazh-mark.svg" alt="Bazh logo" width="112" />
</p>

<h1 align="center">Bazh — code without the ceremony.</h1>

<p align="center">
  A small, readable programming language with Python-like syntax, C-style blocks,
  structs, functions, arrays, and explicit pointers.
</p>

<p align="center">
  <a href="https://github.com/mertcakh2-cmd/bazh/actions/workflows/tests.yml"><img src="https://github.com/mertcakh2-cmd/bazh/actions/workflows/tests.yml/badge.svg" alt="Tests" /></a>
  <a href="https://github.com/mertcakh2-cmd/bazh/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT license" /></a>
  <img src="https://img.shields.io/badge/version-0.1.0-purple" alt="Version 0.1.0" />
</p>

## Install

Bazh runs on Python 3.10+ and has no third-party runtime dependencies.

### Linux, macOS, or Termux

```bash
curl -fsSL https://raw.githubusercontent.com/mertcakh2-cmd/bazh/main/install.sh | bash
```

Open a new terminal (or run `source ~/.bashrc`) and check it:

```bash
bazh --version
bazh examples/hello.bzh
```

The installer places the command in `~/.local/bin` and the interpreter files in `~/.local/share/bazh`. Make sure `~/.local/bin` is on your `PATH`.

### Docker

```bash
docker pull ghcr.io/mertcakh2-cmd/bazh:latest
docker run --rm -it ghcr.io/mertcakh2-cmd/bazh:latest
```

Run a file from the current directory:

```bash
docker run --rm -v "$PWD:/work" -w /work ghcr.io/mertcakh2-cmd/bazh:latest main.bzh
```

The first published GHCR package may need its visibility changed to **Public** in GitHub → Packages → bazh → Package settings.

## Your first Bazh program

Save this as `hello.bzh`:

```python
let name = input("What is your name? ")
print("Hello, " + name + "!")
```

Run it:

```bash
bazh hello.bzh
```

## Language tour

### Variables and values

```python
let username = "Ada"  # let and var are mutable
var score = 100
const language = "Bazh"  # const cannot be reassigned

let ready = true
let nothing = null
let numbers = [2, 4, 6]
numbers[0] = 10
push(numbers, 8)
print(numbers, len(numbers))
```

### Functions and control flow

```python
fn add(a: int, b: int) -> int {
    return a + b
}

fn classify(value) {
    if value >= 90 {
        return "great"
    } else if value >= 50 {
        return "good"
    } else {
        return "keep going"
    }
}

for number in range(5) {
    print(number, add(number, 10))
}

var countdown = 3
while countdown > 0 {
    print(countdown)
    countdown -= 1
}
```

### Pointers

Bazh has explicit, interpreter-managed pointers. `&value` takes a reference to a variable or array item; `*pointer` reads or writes the referenced value.

```python
var health = 100
let health_ptr = &health

print(*health_ptr)  # 100
*health_ptr = 75
print(health)       # 75

let values = [10, 20]
let first_ptr = &values[0]
*first_ptr = 99
print(values)       # [99, 20]
```

These are safe language-level references, **not raw memory addresses**. They do not expose arbitrary process memory.

### Structs

```python
struct Player {
    name: string
    level: int
    health: int
}

let hero = Player("Nova", 7, 100)
hero.health = 80
print(hero.name, hero.level, hero.health)
```

Struct values are currently constructed with positional field values. Fields can be read and reassigned.

## CLI

| Command | Description |
| --- | --- |
| `bazh` | Start the interactive prompt |
| `bazh file.bzh` | Run a source file |
| `bazh --check file.bzh` | Parse/check a file without running it |
| `bazh --version` | Print the version |

## Built-ins

`print`, `input`, `len`, `str`, `int`, `float`, `bool`, `type`, `range`, `abs`, `min`, `max`, `sum`, `round`, `push`, `pop`, and `assert`.

## Syntax at a glance

- Newlines or `;` separate statements.
- `#` and `//` start comments.
- Blocks use `{ ... }`.
- `true`, `false`, and `null` are built-in literals.
- Type annotations such as `count: int` and return annotations such as `-> int` are accepted as documentation hints; **they are not enforced yet**.
- Operators include arithmetic, comparisons, `and` / `or` / `not` (also `&&` / `||` / `!`), `in`, and compound assignment (`+=`, `-=`, `*=`, `/=`, `%=`).

## Project status

Bazh **0.1.0 is an early interpreter prototype**, implemented in Python. It is useful for learning, small scripts, and experimenting with the syntax. It is not yet a native compiler and is not compatible with C, C++, C#, Rust, or Python source code. Many advanced language features—modules, classes with methods, generics, static type checking, async, and native compilation—are not implemented yet.

The pointer feature uses managed references. It intentionally does not provide unsafe raw-memory access.

## Development

```bash
git clone https://github.com/mertcakh2-cmd/bazh.git
cd bazh
python -m unittest discover -s tests -v
python -m bazhlang.cli examples/functions.bzh
```

## Contributing

Issues and pull requests are welcome. Keep changes small, add tests for new language behavior, and update the docs when syntax changes.

## License

MIT. See [LICENSE](LICENSE).
