import argparse
import json
import os
import re
import shutil
import sys
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

try:
    import tomllib
except ImportError:
    try:
        import tomli as tomllib
    except ImportError:
        tomllib = None

PLUGIN_DIR = Path(os.environ.get("BAZH_PLUGIN_HOME", Path.home() / ".bazh/plugins"))
REGISTRY = Path(__file__).resolve().parents[1] / "plugins/registry.json"
MAX_SIZE = 5 * 1024 * 1024
NAME_RE = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")

def spinner(message):
    frames = ["|", "/", "-", "\\"]
    if not sys.stdout.isatty():
        print(message)
        return
    for i in range(12):
        print("\r" + frames[i % 4] + " " + message, end="", flush=True)
        time.sleep(0.07)
    print("\r✓ " + message + " " * 10)

def read_manifest(folder):
    manifest = folder / "bazh-plugin.toml"
    if not manifest.is_file():
        raise ValueError("Missing bazh-plugin.toml")
    if tomllib is None:
        raise ValueError("TOML requires Python 3.11+ or the tomli package.")
    data = tomllib.loads(manifest.read_text(encoding="utf-8"))
    plugin = data.get("plugin", {})
    name = plugin.get("name")
    version = plugin.get("version")
    entry = plugin.get("entry")
    if not isinstance(name, str) or not NAME_RE.fullmatch(name):
        raise ValueError("Invalid plugin name")
    if not isinstance(version, str) or not version:
        raise ValueError("Missing plugin version")
    if not isinstance(entry, str) or not entry.endswith(".bzh"):
        raise ValueError("Entry must be a .bzh file")
    relative = PurePosixPath(entry)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("Unsafe entry path")
    if not (folder / entry).is_file():
        raise ValueError("Plugin entry does not exist")
    return name, version, entry

def get_source(spec):
    path = Path(spec).expanduser()
    if path.is_dir():
        return path.resolve(), None

    if "/" not in spec or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", spec):
        registry = json.loads(REGISTRY.read_text())
        found = next((p for p in registry["plugins"] if p["name"] == spec), None)
        if not found:
            raise ValueError("Plugin not found in catalogue")
        spec = found["source"]

    url = f"https://github.com/{spec}/archive/refs/heads/main.zip"
    temp = tempfile.TemporaryDirectory(prefix="bazh-")
    archive = Path(temp.name) / "plugin.zip"

    request = urllib.request.Request(url, headers={"User-Agent": "Bazh"})
    with urllib.request.urlopen(request, timeout=20) as response:
        total = 0
        with archive.open("wb") as output:
            while True:
                chunk = response.read(65536)
                if not chunk:
                    break
                total += len(chunk)
                if total > MAX_SIZE:
                    raise ValueError("Archive too large")
                output.write(chunk)

    destination = Path(temp.name) / "unpacked"
    destination.mkdir()

    with zipfile.ZipFile(archive) as z:
        if len(z.infolist()) > 200:
            raise ValueError("Too many files in archive")
        for info in z.infolist():
            member = PurePosixPath(info.filename)
            if member.is_absolute() or ".." in member.parts:
                raise ValueError("Unsafe archive path")
            mode = info.external_attr >> 16
            if mode and (mode & 0o170000) not in (0, 0o100000, 0o040000):
                raise ValueError("Special files are not allowed")
        z.extractall(destination)

    roots = [p for p in destination.iterdir() if p.is_dir()]
    if len(roots) != 1:
        raise ValueError("Unexpected archive structure")
    return roots[0], temp

def install(spec):
    folder, temp = get_source(spec)
    try:
        name, version, entry = read_manifest(folder)
        files = list(folder.rglob("*.bzh"))
        if len(files) > 200:
            raise ValueError("Too many source files")

        target = PLUGIN_DIR / name
        PLUGIN_DIR.mkdir(parents=True, exist_ok=True)
        stage = Path(tempfile.mkdtemp(dir=PLUGIN_DIR))

        try:
            for file in files:
                relative = file.relative_to(folder)
                destination = stage / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(file, destination)

            shutil.copy2(folder / "bazh-plugin.toml", stage / "bazh-plugin.toml")

            if target.exists():
                shutil.rmtree(target)
            stage.replace(target)
        except Exception:
            shutil.rmtree(stage, ignore_errors=True)
            raise

        spinner(f"Installed {name} v{version}")
        print("Location:", target)
        print("Review plugin source before importing or running it.")
    finally:
        if temp:
            temp.cleanup()

def main():
    parser = argparse.ArgumentParser(prog="bazh install")
    parser.add_argument("plugin")
    args = parser.parse_args()
    try:
        install(args.plugin)
    except Exception as error:
        print("Bazh installer:", error, file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
