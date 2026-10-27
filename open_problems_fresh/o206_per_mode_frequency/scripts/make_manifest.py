#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
O206 — data/MANIFEST.json 生成器（idcm-audit-verify §3.1 ④ / closeout §4.9）
================================================================================
記錄本 O 全部 artifacts 嘅 sha256 + bytes + mtime，供下輪漂移檢查。
排除：MANIFEST.json 自己（自指永遠唔一致）、__pycache__、logs/（每次重跑重生）。
"""
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
O_DIR = HERE.parent
OUT = O_DIR / "data" / "MANIFEST.json"

INCLUDE_GLOBS = [
    "01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md", "RESULT.md",
    "docs/*.md",
    "scripts/*.py", "scripts/*.sh",
    "data/*.json", "data/*.txt",
]


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    files = []
    seen = set()
    for g in INCLUDE_GLOBS:
        for p in sorted(O_DIR.glob(g)):
            if not p.is_file():
                continue
            rel = p.relative_to(O_DIR).as_posix()
            if rel in seen:
                continue
            seen.add(rel)
            if rel == "data/MANIFEST.json":
                continue
            st = p.stat()
            files.append({
                "path": rel,
                "sha256": sha(p),
                "bytes": st.st_size,
                "mtime": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
            })

    man = {
        "o_id": "O206",
        "title": "逐模式頻率 (Per-Mode Frequency)",
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "generator": "scripts/make_manifest.py",
        "counts": {
            "total": len(files),
            "scripts": sum(1 for f in files if f["path"].startswith("scripts/")),
            "docs": sum(1 for f in files if f["path"].startswith("docs/")),
            "data": sum(1 for f in files if f["path"].startswith("data/")),
            "root": sum(1 for f in files if "/" not in f["path"]),
        },
        "note": "MANIFEST.json 自身唔收錄（自指）；logs/ 每次重跑重生故唔收錄",
        "files": files,
    }
    OUT.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"✅ {OUT}  ({len(files)} files)")
    print(f"   scripts {man['counts']['scripts']} / docs {man['counts']['docs']} / "
          f"data {man['counts']['data']} / root {man['counts']['root']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())