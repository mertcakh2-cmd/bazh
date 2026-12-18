<div align="center">

# ✦ BAZH

**A programming language. A growing ecosystem.**

![License](https://img.shields.io/badge/license-see%20LICENSE-8b7cff?style=for-the-badge)
![Plugins](https://img.shields.io/badge/plugins-community-76e7df?style=for-the-badge)
![Documentation](https://img.shields.io/badge/docs-available-9b8cff?style=for-the-badge)

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=20&pause=1000&color=76E7DF&center=true&vCenter=true&width=500&lines=Create+without+limits.;Welcome+to+Bazh.;Build.+Extend.+Explore." alt="Bazh animation">

</div>

---

## ✨ About

Bazh is an evolving programming language project with a growing plugin ecosystem.

## 🚀 Installation

```bash
git clone https://github.com/mertcakh2-cmd/bazh.git
cd bazh
```

Follow the installation instructions for the current interpreter version.

## 🧩 Plugins

Plugins use TOML metadata and `.bzh` source files.

Example manifest:

```toml
[plugin]
name = "hello-world"
version = "1.0.0"
description = "My first plugin"
author = "Your Name"
entry = "src/main.bzh"
license = "MIT"
```

Install a local plugin:

```bash
python -m bazhlang.plugins ./plugins/example-hello
```

Browse the [plugin catalogue](website/plugins/index.html).

Read the [plugin developer guide](docs/PLUGINS.md).

## 📁 Project structure

- `bazhlang/` — language implementation
- `plugins/` — plugins and registry
- `docs/` — documentation
- `website/plugins/` — plugin website

## 🔐 Plugin security

The installer copies Bazh source files only. It does not run plugin-provided
shell scripts, Python files, native binaries, or installation hooks.

Review source code before importing or executing a plugin.

## 🤝 Contributing

Issues and pull requests are welcome!

## 📜 License

See the repository's `LICENSE` file.
