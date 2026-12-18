# Bazh Plugin Development

## Plugin structure

```text
my-plugin/
├── bazh-plugin.toml
└── src/
    └── main.bzh
```

## Manifest

```toml
[plugin]
name = "my-plugin"
version = "1.0.0"
description = "My first plugin"
author = "Your Name"
entry = "src/main.bzh"
license = "MIT"
```

## Installation

```bash
python -m bazhlang.plugins ./plugins/example-hello
```

## GitHub installation

```bash
python -m bazhlang.plugins owner/repository
```

## Plugin safety

Bazh plugins are source-only packages.

The installer:
- Copies `.bzh` files.
- Checks archive paths.
- Limits archive size.
- Does not execute shell scripts.
- Does not execute Python files.
- Does not run arbitrary install hooks.

Always inspect plugin source before importing or running it.
