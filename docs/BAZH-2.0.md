# Bazh 2.0 Ecosystem

## Standard library foundations

Available Python modules:

- `bazhlang.stdlib.mathx`
- `bazhlang.stdlib.strings`
- `bazhlang.stdlib.jsonx`
- `bazhlang.stdlib.files`
- `bazhlang.stdlib.timeutils`
- `bazhlang.stdlib.web`
- `bazhlang.stdlib.ui`

These are Python-side library foundations. They are not automatically
available as imports inside Bazh source until the interpreter's module
system is connected to them.

## Local development server

```bash
python -m bazhlang.devtools.server --directory website --port 8080
```

Open `http://127.0.0.1:8080`.

The server binds to localhost only.

## HTTP fetcher

```python
from bazhlang.stdlib.web import fetch
result = fetch("https://example.com")
print(result["status"])
```

Only fetch URLs you trust. Responses are limited to 2 MiB.

## UI component tree

```python
from bazhlang.stdlib import ui

app = ui.window("My App")
app.children.append(ui.label("Hello"))
print(ui.render_tree(app))
```

This is a declarative UI foundation, not a native desktop GUI renderer.

## Terminal

```bash
python bazh-terminal.py
```

This is a Python developer console, not the Bazh language REPL.
