import os, fnmatch, zipfile, shutil
from typing import Iterable, List

def ensure_dirs(*paths):
    for p in paths:
        os.makedirs(p, exist_ok=True)

def glob_files(root: str, include_globs: List[str], exclude_globs: List[str]) -> Iterable[str]:
    for base, _, files in os.walk(root):
        for f in files:
            full = os.path.join(base, f)
            rel = os.path.relpath(full, root)
            if any(fnmatch.fnmatch(rel, g) for g in include_globs) and not any(fnmatch.fnmatch(rel, g) for g in exclude_globs):
                yield full

def extract_zip_to_dir(zip_path: str, dest_dir: str) -> str:
    if os.path.exists(dest_dir):
        shutil.rmtree(dest_dir)
    os.makedirs(dest_dir, exist_ok=True)
    with zipfile.ZipFile(zip_path, 'r') as z:
        z.extractall(dest_dir)
    # return first-level dir (best-effort), else dest_dir
    names = os.listdir(dest_dir)
    if len(names) == 1 and os.path.isdir(os.path.join(dest_dir, names[0])):
        return os.path.join(dest_dir, names[0])
    return dest_dir
