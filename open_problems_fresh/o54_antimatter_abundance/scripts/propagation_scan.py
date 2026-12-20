#!/usr/bin/env python3
"""propagation_scan.py — 給定一個錯誤值／式，掃描全倉下游引用（唯讀）

對每個命中分類：
  A 純引用（doc 提及，不參與計算）
  B 參與計算（script 內做輸入/運算）
  C 輸出/資料產物（data JSON 內出現）
  D 已 stale（同行或上下 3 行有 取代/撤回/stale/superseded 標記）

用法：
    python3 propagation_scan.py --root /path/to/repo --old "1/45"
    python3 propagation_scan.py --root /path/to/repo --old "0.022222" --regex
"""
import argparse
import json
import os
import re
import sys

SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", "memory_archive"}
STALE_RX = re.compile(
    "取代|撤回|stale|superseded|已作廢|已否證|RETRACTED|禁區|"
    "條目錯|需更正|不可並存|不成立|已更正|已裁定|巧合非恆等|"
    "已發現|已確認錯|已處理", re.I)
COMMENT_RX = re.compile(r"^\s*#|^\s*\"\"\"|^\s*'''")


def iter_files(root, max_bytes=2_000_000):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if not fn.endswith((".md", ".py", ".json", ".txt", ".out")):
                continue
            p = os.path.join(dirpath, fn)
            try:
                if os.path.getsize(p) > max_bytes:
                    continue
            except OSError:
                continue
            yield p


def classify(path, line, lineno, lines):
    ext = os.path.splitext(path)[1]
    ctx = "\n".join(lines[max(0, lineno - 4):lineno + 3])
    if STALE_RX.search(ctx):
        return "D"
    if ext == ".json":
        return "C"
    if ext == ".py":
        s = line.strip()
        if COMMENT_RX.match(s):
            return "A"
        # 字串內且有 print/log → 純展示
        if re.search(r"print\(|f\"|f'", s) and not re.search(r"=|\+=|-=|\*=|/=", s.split("print")[0] if "print" in s else s):
            return "A"
        return "B"
    return "A"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--old", required=True, help="要搜尋的舊值/式")
    ap.add_argument("--new", default=None)
    ap.add_argument("--regex", action="store_true", help="把 --old 當 regex")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--limit", type=int, default=400)
    a = ap.parse_args()

    root = os.path.abspath(a.root)
    if not os.path.isdir(root):
        sys.exit("no such dir: " + root)

    rx = re.compile(a.old if a.regex else re.escape(a.old))

    # 第一輪：逐檔讀取，偵測「本檔已有裁決/更正」的檔
    cache = {}
    for p in iter_files(root):
        try:
            lines = open(p, encoding="utf-8", errors="replace").read().splitlines()
        except OSError:
            continue
        cache[p] = lines

    ruled_files = {}
    for p, lines in cache.items():
        for i, ln in enumerate(lines):
            if STALE_RX.search(ln) and rx.search(ln):
                ruled_files[p] = (i + 1, ln.strip()[:120])
                break

    hits = []
    for p, lines in cache.items():
        for i, ln in enumerate(lines):
            if rx.search(ln):
                k = classify(p, ln, i, lines)
                # 若本檔已有裁決行，且該命中不是裁決行本身 → 標記 in_file_ruling
                if p in ruled_files and ruled_files[p][0] != i + 1 and k not in ("D",):
                    k = "D'"   # D' = 本檔已有裁決，此行屬原文待標
                hits.append(dict(
                    file=os.path.relpath(p, root),
                    line=i + 1,
                    kind=k,
                    text=ln.strip()[:180],
                    ruled_at=(ruled_files[p][0] if p in ruled_files else None),
                ))
                if len(hits) >= a.limit:
                    break
        if len(hits) >= a.limit:
            break

    counts = {}
    for h in hits:
        counts[h["kind"]] = counts.get(h["kind"], 0) + 1

    if a.json:
        print(json.dumps(dict(root=root, old=a.old, new=a.new, hits=len(hits),
                              counts=counts, rows=hits), ensure_ascii=False, indent=2))
        return

    print("=" * 78)
    print("傳播掃描：'%s'%s" % (a.old, (" → '%s'" % a.new) if a.new else ""))
    print("根目錄: %s" % root)
    print("=" * 78)
    print("命中: %d ｜ 分類: %s" % (len(hits), " ｜ ".join("%s=%d" % (k, v) for k, v in sorted(counts.items()))))

    legend = {"A": "純引用（加附註）", "B": "參與計算（必須重算）",
              "C": "資料產物（需重跑產生）", "D": "已 stale／裁決行本身",
              "D'": "本檔已有裁決，此行屬原文（只需補 ⚠️ 附註）"}
    for k in ("B", "C", "A", "D'", "D"):
        sel = [h for h in hits if h["kind"] == k]
        if not sel:
            continue
        print("\n[%s] %s — %d 處" % (k, legend[k], len(sel)))
        for h in sel[:60]:
            print("   %s:%d  %s" % (h["file"], h["line"], h["text"][:120]))
        if len(sel) > 60:
            print("   … 其餘 %d 處" % (len(sel) - 60))

    print("\n處置：")
    print("  B/C 類 → 改 script → 重跑 → 更新 data → 改 doc → 寫傳播表")
    print("  A 類   → 加 ⚠️ 修正附註（原文保留）")
    print("  D 類   → 確認 stale 標記存在即可")
    print("⚠️ 「影響 = 0」是 claim，B/C 類必須逐個量化，唔可以身份斷言。")


if __name__ == "__main__":
    main()