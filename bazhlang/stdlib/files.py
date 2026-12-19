"""File helpers."""

from pathlib import Path

def read(path):
    return Path(path).read_text(encoding="utf-8")

def write(path, content):
    Path(path).write_text(str(content), encoding="utf-8")

def exists(path):
    return Path(path).exists()

def list_files(path="."):
    return [str(p) for p in Path(path).iterdir()]

def create_folder(path):
    Path(path).mkdir(parents=True, exist_ok=True)
