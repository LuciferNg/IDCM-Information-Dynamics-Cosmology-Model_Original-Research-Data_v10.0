#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
doc_ref_number_sweep.py — 審計用：文檔引用斷鏈 + 指定數字族漂移掃描（stdlib，唯讀）
================================================================================
用法:
  python3 doc_ref_number_sweep.py --root <記錄目錄> [--pattern '2\\.66|3\\.99|3\\.43'] [--json out.json]

行為:
  1. 掃 root 及各 docs/ 下 *.md，抽反引號檔案引用（`path.ext` / `path.ext:LINE`）。
  2. 解析次序：相對**該檔自身目錄** → 相對 root → 原樣；全部唔存在 = 斷鏈。
     （常見錯：root 檔寫 `../../sibling/...`，docs/ 檔寫 `../sibling/...`；本工具直接捉。）
  3. --pattern 提供正則時，逐行列出命中（給「已撤回／已降級數字」普查用）。
  4. 輸出統計 + 可選 JSON；exit 1 若有斷鏈。
"""
import argparse
import json
import os
import re
import sys

REF = re.compile(r"`([^`]+\.(?:md|py|json|npz|fits|txt|log|csv))(?::(\d+))?`")


def md_files(root):
    out = []
    for name in sorted(os.listdir(root)):
        p = os.path.join(root, name)
        if name.endswith(".md") and os.path.isfile(p):
            out.append(p)
    docs = os.path.join(root, "docs")
    if os.path.isdir(docs):
        for name in sorted(os.listdir(docs)):
            if name.endswith(".md"):
                out.append(os.path.join(docs, name))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--pattern", default=None)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    root = os.path.abspath(a.root)

    broken, hits = [], []
    nref = 0
    for md in md_files(root):
        base = os.path.dirname(md)
        rel = os.path.relpath(md, root)
        text = open(md, encoding="utf-8", errors="replace").read().splitlines()
        for i, line in enumerate(text, 1):
            for m in REF.finditer(line):
                ref = m.group(1)
                if ref.startswith(("http://", "https://")) or "*" in ref:
                    continue
                nref += 1
                cands = [os.path.join(base, ref), os.path.join(root, ref), ref]
                if not any(os.path.exists(c) for c in cands):
                    broken.append({"file": rel, "line": i, "ref": ref})
            if a.pattern and re.search(a.pattern, line):
                hits.append({"file": rel, "line": i, "text": line.strip()[:160]})

    print(f"md 檔: {len(md_files(root))}  引用: {nref}  斷鏈: {len(broken)}")
    for b in broken:
        print(f"  ✗ {b['file']}:{b['line']}  {b['ref']}")
    if a.pattern:
        print(f"\n數字族 '{a.pattern}' 命中: {len(hits)}")
        for h in hits:
            print(f"  {h['file']}:{h['line']}  {h['text']}")
    if a.json:
        json.dump({"root": root, "refs": nref, "broken": broken, "pattern": a.pattern, "hits": hits},
                  open(a.json, "w"), ensure_ascii=False, indent=2)
        print(f"\n已存 {a.json}")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
