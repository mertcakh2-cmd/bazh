from __future__ import annotations
import argparse,json,re,shutil,sys,tempfile,urllib.request,urllib.error,zipfile
from pathlib import Path,PurePosixPath

HOME=Path.home()/".local"/"share"/"bazh"/"plugins"
NAME=re.compile(r"^[a-z][a-z0-9_-]{1,47}$")
MAX_ARCHIVE=4*1024*1024
REGISTRY="https://raw.githubusercontent.com/mertcakh2-cmd/bazh/main/plugins/registry.json"

def read_manifest(folder):
    f=folder/"bazh-plugin.json"
    if not f.is_file(): raise ValueError("Package needs bazh-plugin.json.")
    data=json.loads(f.read_text(encoding="utf-8"))
    if not isinstance(data.get("name"),str) or not NAME.fullmatch(data["name"]):
        raise ValueError("Invalid plugin name.")
    if not isinstance(data.get("version"),str) or not re.fullmatch(r"\d+\.\d+\.\d+",data["version"]):
        raise ValueError("Version must use MAJOR.MINOR.PATCH.")
    if data.get("entry","main.bzh")!="main.bzh" or not (folder/"main.bzh").is_file():
        raise ValueError("Package needs main.bzh at its root.")
    return data

def install_folder(folder,force=False):
    folder=Path(folder).resolve(); data=read_manifest(folder)
    files=[p for p in folder.rglob("*.bzh") if p.is_file() and not p.is_symlink()]
    if not files or len(files)>100 or sum(p.stat().st_size for p in files)>1024*1024:
        raise ValueError("Plugin must contain 1–100 .bzh files, max 1 MiB total.")
    HOME.mkdir(parents=True,exist_ok=True); dest=HOME/data["name"]
    if dest.exists() and not force: raise ValueError("Already installed; use --force.")
    stage=Path(tempfile.mkdtemp(prefix="bazh-plugin-",dir=str(HOME)))
    try:
        for src in files:
            rel=src.relative_to(folder)
            if ".." in rel.parts: raise ValueError("Unsafe plugin path.")
            out=stage/rel; out.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(src,out)
        shutil.copyfile(folder/"bazh-plugin.json",stage/"bazh-plugin.json")
        if dest.exists(): shutil.rmtree(dest)
        stage.rename(dest)
    except Exception:
        shutil.rmtree(stage,ignore_errors=True); raise
    return dest

def install_github(repo,force=False):
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}/[A-Za-z0-9_.-]{1,100}",repo):
        raise ValueError("Use GitHub owner/repository.")
    req=urllib.request.Request(f"https://codeload.github.com/{repo}/zip/refs/heads/main",
        headers={"User-Agent":"Bazh-Plugin-Manager/1.0"})
    with urllib.request.urlopen(req,timeout=20) as r: payload=r.read(MAX_ARCHIVE+1)
    if len(payload)>MAX_ARCHIVE: raise ValueError("Archive exceeds 4 MiB.")
    with tempfile.TemporaryDirectory(prefix="bazh-plugin-download-") as tmp:
        zpath=Path(tmp)/"p.zip"; zpath.write_bytes(payload)
        unpack=Path(tmp)/"unpack"; unpack.mkdir()
        with zipfile.ZipFile(zpath) as z:
            entries=z.infolist()
            if len(entries)>300: raise ValueError("Too many archive entries.")
            if sum(item.file_size for item in entries) > 2 * 1024 * 1024:
                raise ValueError("Uncompressed plugin archive exceeds 2 MiB.")
            for item in entries:
                p=PurePosixPath(item.filename)
                mode=(item.external_attr >> 16) & 0o170000
                if p.is_absolute() or ".." in p.parts or item.file_size>1024*1024 or mode==0o120000:
                    raise ValueError("Unsafe or oversized archive entry.")
            z.extractall(unpack)
        package=next((p for p in unpack.iterdir() if p.is_dir() and (p/"bazh-plugin.json").is_file()),None)
        if package is None: raise ValueError("Repository root needs bazh-plugin.json.")
        return install_folder(package,force)

def main(argv=None):
    p=argparse.ArgumentParser(prog="bazh plugin")
    sub=p.add_subparsers(dest="action",required=True)
    ins=sub.add_parser("install"); ins.add_argument("source"); ins.add_argument("--force",action="store_true")
    sub.add_parser("list"); sub.add_parser("search")
    rm=sub.add_parser("remove"); rm.add_argument("name")
    info=sub.add_parser("info"); info.add_argument("name")
    a=p.parse_args(argv)
    try:
        if a.action=="install":
            src=Path(a.source).expanduser()
            dest=install_folder(src,a.force) if src.is_dir() else install_github(a.source,a.force)
            print(f"Installed {dest.name}: {dest}\nUse in Bazh: import {dest.name}")
        elif a.action=="list":
            found=False
            if HOME.is_dir():
                for folder in sorted(HOME.iterdir()):
                    f=folder/"bazh-plugin.json"
                    if folder.is_dir() and f.is_file():
                        d=json.loads(f.read_text(encoding="utf-8"))
                        print(f"{d.get('name')} {d.get('version')} — {d.get('description','')}")
                        found=True
            if not found: print("No plugins installed.")
        elif a.action=="remove":
            if not NAME.fullmatch(a.name): raise ValueError("Invalid plugin name.")
            target=(HOME/a.name).resolve()
            if target.parent!=HOME.resolve() or not target.is_dir(): raise ValueError("Plugin not installed.")
            shutil.rmtree(target); print(f"Removed {a.name}.")
        elif a.action=="info":
            if not NAME.fullmatch(a.name): raise ValueError("Invalid plugin name.")
            print(json.dumps(read_manifest(HOME/a.name),indent=2))
        elif a.action=="search":
            req=urllib.request.Request(REGISTRY,headers={"User-Agent":"Bazh-Plugin-Manager/1.0"})
            with urllib.request.urlopen(req,timeout=12) as r: data=json.loads(r.read(512*1024).decode())
            if not isinstance(data,list): raise ValueError("Invalid registry.")
            for item in data:
                if isinstance(item,dict): print(f"{item.get('name')} — {item.get('description','')}\n  {item.get('repository','')}")
            print("Static JSON catalogue; no app server.")
        return 0
    except (OSError,ValueError,KeyError,json.JSONDecodeError,urllib.error.URLError,zipfile.BadZipFile) as exc:
        print(f"bazh plugin: {exc}",file=sys.stderr); return 1
