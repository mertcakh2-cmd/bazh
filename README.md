# Bazh

<p align="center"><img src="website/assets/bazh-mark.svg" alt="Bazh logo" width="104"></p>
<h1 align="center">Bazh — code without the ceremony.</h1>
<p align="center">A readable interpreted language with Python-like syntax, C-style blocks, functions, structs, arrays, managed pointers, an interactive REPL, modules, and source-only plugins.</p>

<p align="center"><a href="https://github.com/mertcakh2-cmd/bazh/actions/workflows/tests.yml"><img src="https://github.com/mertcakh2-cmd/bazh/actions/workflows/tests.yml/badge.svg" alt="Tests"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-8b5cf6.svg" alt="MIT"></a> <img src="https://img.shields.io/badge/Python-3.10%2B-3776ab.svg" alt="Python 3.10+"> <img src="https://img.shields.io/badge/status-early%20prototype-orange.svg" alt="Early prototype"></p>

**Explore:** [Website](https://mertcakh2-cmd.github.io/bazh/) · [Developer guide](https://mertcakh2-cmd.github.io/bazh/docs/) · [Plugin catalogue](https://mertcakh2-cmd.github.io/bazh/plugins/) · [Source code](https://github.com/mertcakh2-cmd/bazh)

## What is Bazh?

Bazh is an experimental language for learning, small scripts, and exploring language design. Its interpreter is written in Python and requires Python 3.10+.

- Readable declarations: `let`, `var`, `const`, and `fn`.
- Arrays, functions, structs, and built-in utilities.
- Managed pointers: references to interpreter cells, not raw memory addresses.
- REPL with syntax coloring, completion, history, and startup animation where supported.
- Source modules using `import tools`.
- Source-only plugins installed with `bazh plugin`.

Bazh 0.1 is an early interpreter prototype, not a native compiler or replacement for Python, C, C++, C#, or Rust.

## Install

Install Python 3.10+ and Git, then on Linux, macOS, or Termux:

```bash
curl -fsSL https://raw.githubusercontent.com/mertcakh2-cmd/bazh/main/install.sh | bash
```

Or run from source:

```bash
git clone https://github.com/mertcakh2-cmd/bazh.git
cd bazh
python3 -m pip install .
bazh examples/hello.bzh
```

Run tests: `python3 -m unittest discover -s tests -v`.

## First program

```python
let name = input("What is your name? ")
print("Hello, " + name + "!")
```

Save as `hello.bzh`, then run `bazh hello.bzh`.

## Syntax tour

```python
let name = "Ada"
var score = 100
const language = "Bazh"
let values = [2, 4, 6]
push(values, 8)

fn add(a: int, b: int) -> int {
    return a + b
}

struct Player {
    name: string
    level: int
}
let hero = Player("Nova", 7)
print(add(hero.level, 35))
```

Type annotations are documentation hints in this prototype, not statically enforced.

### Managed pointers

```python
var health = 100
let health_ptr = &health
*health_ptr = 75
print(health)
```

These are language-level managed references, not raw addresses.

## Modules

Put `tools.bzh` beside `main.bzh`:

```python
fn double(value) {
    return value * 2
}
```

Then:

```python
import tools
print(double(21))
```

Modules execute in the current interpreter global scope and load once per session.

## Plugins

Plugins are Bazh source packages, not Python packages. A package contains:

```text
hello-tools/
├── bazh-plugin.json
└── main.bzh
```

Manifest:

```json
{
  "name": "hello-tools",
  "version": "1.0.0",
  "description": "Example helpers",
  "entry": "main.bzh"
}
```

Commands:

```bash
bazh plugin install ./hello-tools
bazh plugin install owner/repository
bazh plugin list
bazh plugin info hello-tools
bazh plugin search
bazh plugin remove hello-tools
```

After installation, use `import hello-tools` in a `.bzh` program. The installer validates metadata, limits archive/source sizes, rejects unsafe archive paths, and copies only `.bzh` files and the manifest.

### Plugin security

The installer never runs package scripts or installs Python code. The current runtime does not expose shell execution, arbitrary file access, or network APIs to plugins. This reduces the attack surface, but is not a guarantee that every future plugin or runtime version is risk-free. Review source before installing.

## CLI

| Command | Purpose |
|---|---|
| `bazh` | Start the REPL |
| `bazh file.bzh` | Run a file |
| `bazh --check file.bzh` | Check syntax |
| `bazh --version` | Print version |
| `bazh plugin list` | List plugins |

## Project layout

`bazhlang/` interpreter and CLI · `examples/` sample programs · `tests/` automated tests · `website/` landing page · `website/docs/` developer guide · `website/plugins/` catalogue · `plugins/` registry and example package and example package · `bazh.json` project metadata · `LICENSE` MIT license.

All three sites are static. They need no custom application server, database, or account system. GitHub Pages can host them, and the files can also be opened locally.

## Development

```bash
python3 -m unittest discover -s tests -v
python3 -m bazhlang.cli examples/hello.bzh
python3 -m bazhlang.cli examples/import_demo.bzh
```

## License

MIT. See [LICENSE](LICENSE).
