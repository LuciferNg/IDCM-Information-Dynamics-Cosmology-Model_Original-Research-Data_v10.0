#!/usr/bin/env python3
"""watermark_scan.py — 掃描 O 目錄的檔案閉合水位（唯讀）

讀 01_problem_record.md 的「檔案閉合水位」表，與磁碟 mtime 比對，
列出：已驗 / 增量待驗 / 從未驗。

用法：
    python3 watermark_scan.py --o-dir /path/to/open_problems_fresh/oNNN_*
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime


WATERMARK_HDR = re.compile(r"檔案閉合水位|close-out watermark", re.I)
ROW = re.compile(r"^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*(\d{4}-\d{2}-\d{2}[^|]*?)\s*\|\s*([^|]*?)\s*\|")


def parse_watermark_table(md_path):
    """回傳 {relpath: {'mtime': str, 'closed_out': str, 'scope': str, 'state': str}}"""
    if not os.path.isfile(md_path):
        return {}
    lines = open(md_path, encoding="utf-8", errors="replace").read().splitlines()
    start = None
    for i, ln in enumerate(lines):
        if WATERMARK_HDR.search(ln):
            start = i
            break
    if start is None:
        return {}
    out = {}
    for ln in lines[start:]:
        m = ROW.match(ln)
        if not m:
            continue
        _, path, upd, rest = m.groups()
        cells = [c.strip() for c in rest.split("|")]
        closed = cells[0] if cells else ""
        scope = cells[1] if len(cells) > 1 else ""
        state = " | ".join(cells[2:]) if len(cells) > 2 else ""
        out[path.strip()] = dict(mtime=upd.strip(), closed_out=closed, scope=scope, state=state)
    return out


def scan_files(o_dir):
    out = []
    for sub in ("docs", "scripts", "data", "logs"):
        d = os.path.join(o_dir, sub)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            p = os.path.join(d, fn)
            if not os.path.isfile(p):
                continue
            if not fn.endswith((".md", ".py", ".json", ".out", ".txt")):
                continue
            out.append((os.path.join(sub, fn), p, os.path.getmtime(p)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--o-dir", required=True)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    o_dir = os.path.abspath(a.o_dir)
    if not os.path.isdir(o_dir):
        sys.exit("no such dir: " + o_dir)

    wm = parse_watermark_table(os.path.join(o_dir, "01_problem_record.md"))
    files = scan_files(o_dir)

    rows = []
    for rel, path, mt in files:
        key = rel
        rec = wm.get(key)
        mt_s = datetime.fromtimestamp(mt).strftime("%Y-%m-%d %H:%M")
        if rec is None:
            # 容忍路徑寫法差異（docs/xx vs xx）
            base = os.path.basename(rel)
            for k, v in wm.items():
                if os.path.basename(k) == base:
                    rec = v
                    break
        if rec is None:
            status = "NEVER"
        else:
            co = rec.get("closed_out", "").strip()
            if not co or co in ("—", "-"):
                status = "NEVER"
            elif mt_s <= co:
                status = "IN_WATERMARK"
            else:
                status = "BEHIND"
        rows.append(dict(file=rel, mtime=mt_s, closed_out=(rec or {}).get("closed_out", ""),
                         state=(rec or {}).get("state", ""), status=status))

    counts = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1

    if a.json:
        print(json.dumps(dict(o_dir=o_dir, files=len(rows), counts=counts, rows=rows),
                         ensure_ascii=False, indent=2))
        return

    print("=" * 78)
    print("水位掃描：%s" % os.path.basename(o_dir))
    print("=" * 78)
    print("水位表條目: %d ｜ 磁碟檔案: %d" % (len(wm), len(rows)))
    print("狀態統計: " + " ｜ ".join("%s=%d" % (k, v) for k, v in sorted(counts.items())))
    print()
    for st in ("BEHIND", "NEVER", "IN_WATERMARK"):
        sel = [r for r in rows if r["status"] == st]
        if not sel:
            continue
        label = {"BEHIND": "⏳ 增量待驗（mtime > closed-out）",
                 "NEVER": "⏳ 從未 closed-out",
                 "IN_WATERMARK": "✅ 水位內（skip）"}[st]
        print("%s — %d 檔" % (label, len(sel)))
        for r in sel[:40]:
            print("   %-42s mtime=%s  closed=%s" % (r["file"], r["mtime"], r["closed_out"] or "—"))
        if len(sel) > 40:
            print("   … 其餘 %d 檔" % (len(sel) - 40))
        print()

    print("處置：BEHIND 只驗 closed-out 之後的增量；NEVER 全檔驗；IN_WATERMARK 跳過。")
    print("⚠️ mtime 只用來篩選；內容是否真變要 git diff / byte 比對。")


if __name__ == "__main__":
    main()