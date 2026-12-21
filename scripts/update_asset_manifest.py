#!/usr/bin/env python3
"""Write stable web asset paths, byte sizes, and SHA-256 hashes; omit QA caches."""
from pathlib import Path
import csv, hashlib
ROOT=Path(__file__).resolve().parents[1]
OMIT={"ASSET_MANIFEST.csv", "FINAL_VISUAL_QA_REPORT.md"}
OMIT_SUFFIX={".aux", ".log", ".out", ".toc", ".synctex.gz"}
files=[]
for p in ROOT.rglob('*'):
    if not p.is_file() or any(part in {'qa', '.git'} for part in p.relative_to(ROOT).parts): continue
    rel=p.relative_to(ROOT)
    if rel.as_posix() in OMIT or p.suffix in OMIT_SUFFIX: continue
    digest=hashlib.sha256(p.read_bytes()).hexdigest()
    files.append((rel.as_posix(),p.stat().st_size,digest))
with (ROOT/'ASSET_MANIFEST.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['path','bytes','sha256']);w.writerows(sorted(files))
print(f'updated {len(files)} web files')
