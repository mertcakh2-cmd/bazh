from __future__ import annotations
import re
from pathlib import Path
from .interpreter import BazhError

IMPORT=re.compile(r"^([ \t]*)import[ \t]+([A-Za-z][A-Za-z0-9_-]*)[ \t]*(?:#.*)?$",re.MULTILINE)
NAME=re.compile(r"^[A-Za-z][A-Za-z0-9_-]{0,63}$")

def transform_imports(source):
    return IMPORT.sub(lambda m:f'{m.group(1)}__bazh_import__("{m.group(2)}")',source)

def configure_imports(interpreter,base_dir=None):
    original_run=interpreter.run
    plugin_root=Path.home()/".local"/"share"/"bazh"/"plugins"
    roots=[]
    for item in (base_dir,Path.cwd()):
        if item is not None:
            folder=Path(item).expanduser().resolve()
            if folder not in roots: roots.append(folder)
    loaded=set(); active=set()
    def load_module(name):
        if not isinstance(name,str) or not NAME.fullmatch(name):
            raise BazhError("Invalid module name.")
        candidates=[]
        for folder in roots:
            candidates.extend((folder/f"{name}.bzh",folder/name/"main.bzh"))
        candidates.append(plugin_root/name/"main.bzh")
        target=next((p.resolve() for p in candidates if p.is_file()),None)
        if target is None:
            raise BazhError(f"Module '{name}' not found. Add {name}.bzh or install a plugin.")
        approved=roots+[plugin_root.resolve()]
        if not any(target==d or d in target.parents for d in approved):
            raise BazhError("Module is outside an approved directory.")
        if target in loaded: return None
        if target in active: raise BazhError(f"Circular module import: {name}")
        active.add(target)
        try:
            interpreter.run(target.read_text(encoding="utf-8"),interpreter.globals)
            loaded.add(target)
        except OSError as exc:
            raise BazhError(f"Cannot read module '{name}': {exc}") from exc
        finally: active.discard(target)
        return None
    def run_with_modules(source,env=None):
        return original_run(transform_imports(source),env)
    interpreter.run=run_with_modules
    if "__bazh_import__" not in interpreter.globals.values:
        interpreter.globals.define("__bazh_import__",load_module,mutable=False)
