"""Bazh package manager.

Supports:
  bazh find NAME
  bazh install NAME
  bazh upgradable
  bazh upgrade [NAME]

Packages are source-only .bzh projects. No plugin install scripts are executed.
"""

import argparse
import json
import os
import re
import shutil
import sys
import tempfile
import urllib.request
import zipfile

from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "packages" / "registry.json"
HOME = Path(os.environ.get("BAZH_HOME", Path.home() / ".bazh"))
PACKAGE_DIR = HOME / "packages"
MAX_DOWNLOAD = 8 * 1024 * 1024
MAX_FILES = 300

try:
    import tomllib
except ImportError:
    tomllib = None


def version_tuple(value):
    try:
        return tuple(int(x) for x in str(value).split("."))
    except ValueError:
        raise ValueError("Invalid version: " + str(value))


def load_registry():
    if not REGISTRY.is_file():
        raise RuntimeError("Package registry not found: " + str(REGISTRY))

    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    packages = data.get("packages")

    if not isinstance(packages, list):
        raise ValueError("Invalid package registry.")

    return packages


def manifest(folder):
    path = folder / "bazh-plugin.toml"

    if not path.is_file():
        raise ValueError("Missing bazh-plugin.toml in " + str(folder))

    raw = path.read_text(encoding="utf-8")

    if tomllib:
        data = tomllib.loads(raw)
        info = data.get("plugin", {})
    else:
        # Minimal fallback for this project's simple TOML manifest.
        info = {}
        in_plugin = False

        for line in raw.splitlines():
            line = line.strip()

            if line == "[plugin]":
                in_plugin = True
                continue

            if line.startswith("[") and line.endswith("]"):
                in_plugin = False
                continue

            if in_plugin and "=" in line:
                key, value = line.split("=", 1)
                info[key.strip()] = value.strip().strip('"').strip("'")

    name = info.get("name")
    version = info.get("version")
    entry = info.get("entry")

    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", name):
        raise ValueError("Invalid package name.")

    if not isinstance(version, str):
        raise ValueError("Missing package version.")

    if not isinstance(entry, str) or not entry.endswith(".bzh"):
        raise ValueError("Entry must point to a .bzh file.")

    relative = PurePosixPath(entry)

    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("Unsafe package entry.")

    if not (folder / entry).is_file():
        raise ValueError("Package entry file does not exist.")

    return {
        "name": name,
        "version": version,
        "entry": entry,
        "description": str(info.get("description", "")),
    }


def find_package(name):
    packages = load_registry()

    for package in packages:
        if package.get("name") == name:
            return package

    return None


def show_search(query):
    query = query.lower()
    matches = [
        p for p in load_registry()
        if query in p.get("name", "").lower()
        or query in p.get("description", "").lower()
        or any(query in tag.lower() for tag in p.get("tags", []))
    ]

    if not matches:
        print("No packages found.")
        return

    print("\nBAZH PACKAGE CATALOGUE\n")

    for p in matches:
        print("  " + p["name"] + "  v" + p.get("version", "?"))
        print("  " + p.get("description", ""))
        print("  Tags: " + ", ".join(p.get("tags", [])))
        print()


def safe_download(source, subdirectory):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", source):
        raise ValueError("Invalid GitHub source.")

    owner, repo = source.split("/", 1)

    url = (
        "https://codeload.github.com/"
        + owner + "/" + repo
        + "/zip/refs/heads/main"
    )

    temp = tempfile.TemporaryDirectory(prefix="bazh-pm-")
    archive = Path(temp.name) / "source.zip"

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Bazh-Package-Manager/2.0"},
    )

    total = 0

    with urllib.request.urlopen(request, timeout=25) as response:
        with archive.open("wb") as output:
            while True:
                chunk = response.read(65536)

                if not chunk:
                    break

                total += len(chunk)

                if total > MAX_DOWNLOAD:
                    raise ValueError("Package download exceeds 8 MiB.")

                output.write(chunk)

    unpacked = Path(temp.name) / "unpacked"
    unpacked.mkdir()

    with zipfile.ZipFile(archive) as z:
        infos = z.infolist()

        if len(infos) > MAX_FILES:
            raise ValueError("Too many files in package.")

        for info in infos:
            path = PurePosixPath(info.filename)

            if path.is_absolute() or ".." in path.parts:
                raise ValueError("Unsafe archive path.")

            mode = info.external_attr >> 16

            if mode and (mode & 0o170000) not in (0, 0o100000, 0o040000):
                raise ValueError("Special files are not allowed.")

        z.extractall(unpacked)

    roots = [p for p in unpacked.iterdir() if p.is_dir()]

    if len(roots) != 1:
        raise ValueError("Unexpected archive structure.")

    package_folder = roots[0] / subdirectory

    if not package_folder.is_dir():
        raise ValueError("Package folder not found in repository.")

    return package_folder, temp


def install(name):
    package = find_package(name)

    if package is None:
        raise ValueError("Unknown package. Try: bazh find " + name)

    print("Resolving " + name + "...")

    folder, temp = safe_download(
        package["source"],
        package.get("path", ""),
    )

    try:
        info = manifest(folder)

        if info["name"] != name:
            raise ValueError("Manifest package name does not match registry.")

        if version_tuple(info["version"]) != version_tuple(package["version"]):
            raise ValueError("Registry and package versions do not match.")

        files = list(folder.rglob("*.bzh"))

        if len(files) > MAX_FILES:
            raise ValueError("Too many source files.")

        destination = PACKAGE_DIR / name
        PACKAGE_DIR.mkdir(parents=True, exist_ok=True)

        stage = Path(tempfile.mkdtemp(
            prefix=".install-",
            dir=PACKAGE_DIR,
        ))

        try:
            for file in files:
                relative = file.relative_to(folder)
                target = stage / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(file, target)

            shutil.copy2(
                folder / "bazh-plugin.toml",
                stage / "bazh-plugin.toml",
            )

            if destination.exists():
                shutil.rmtree(destination)

            stage.replace(destination)

        except Exception:
            shutil.rmtree(stage, ignore_errors=True)
            raise

        print("✓ Installed " + name + " v" + info["version"])
        print("Location:", destination)

    finally:
        temp.cleanup()


def installed_packages():
    if not PACKAGE_DIR.exists():
        return []

    result = []

    for folder in PACKAGE_DIR.iterdir():
        if folder.is_dir():
            try:
                result.append((folder.name, manifest(folder)))
            except Exception:
                print("Warning: invalid installed package:", folder.name)

    return result


def upgradable():
    registry = {p["name"]: p for p in load_registry()}
    updates = []

    for name, local in installed_packages():
        remote = registry.get(name)

        if not remote:
            continue

        if version_tuple(remote["version"]) > version_tuple(local["version"]):
            updates.append((name, local["version"], remote["version"]))

    if not updates:
        print("✓ All installed packages are up to date.")
        return []

    print("\nAVAILABLE UPDATES\n")

    for name, old, new in updates:
        print(name + "  " + old + " -> " + new)

    return updates


def upgrade(name=None):
    if name:
        updates = [
            (n, old, new)
            for n, old, new in upgradable()
            if n == name
        ]

        if not updates:
            print("No update available for " + name)
            return

    else:
        updates = upgradable()

    for package_name, old, new in updates:
        print("\nUpdating " + package_name + "...")
        install(package_name)

    if updates:
        print("\n✓ Upgrade finished.")


def main():
    parser = argparse.ArgumentParser(prog="bazh")
    sub = parser.add_subparsers(dest="command")

    search = sub.add_parser("find")
    search.add_argument("query")

    install_cmd = sub.add_parser("install")
    install_cmd.add_argument("package")

    sub.add_parser("upgradable")

    upgrade_cmd = sub.add_parser("upgrade")
    upgrade_cmd.add_argument("package", nargs="?")

    validate_cmd = sub.add_parser("validate")
    validate_cmd.add_argument("folder")

    args = parser.parse_args()

    try:
        if args.command == "find":
            show_search(args.query)

        elif args.command == "install":
            install(args.package)

        elif args.command == "upgradable":
            upgradable()

        elif args.command == "upgrade":
            upgrade(args.package)

        elif args.command == "validate":
            info = manifest(Path(args.folder).resolve())
            print("Valid package:", info["name"], info["version"])

        else:
            parser.print_help()
            return 2

    except Exception as error:
        print("Bazh package manager:", error, file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
