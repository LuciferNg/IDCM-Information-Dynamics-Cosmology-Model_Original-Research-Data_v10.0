#!/usr/bin/env python3
"""fourdoc_sync.py — 檢查四件套（problem_record / SESSION_START / README / final_result）狀態一致（唯讀）

用法：
    python3 fourdoc_sync.py --o-dir /path/to/oNNN_*
"""
import argparse
import json
import os
import re
import sys

DOCS = ["01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"]

# 狀態詞 → 正規化
STATES = [
    (re.compile(r"已閉合|closed|全部閉合", re.I), "closed"),
    # ★次序修正（2026-12-01）：status 行若**明寫 partial**，不得被後文「否證」二字翻成 closed
    #   （實例：M4 final_result「🟡 partial — …外部否證…」曾被誤判 closed）。故 partial 先於否證啟發式。
    (re.compile(r"部分閉合|partial", re.I), "partial"),
    # 記錄常以判詞掛帥（路線判死但記錄本身 closed）；register state 仍係 closed
    (re.compile(r"已否證|否證|falsified|negative", re.I), "closed"),
    (re.compile(r"開放|open", re.I), "open"),
    (re.compile(r"已註冊|registered", re.I), "registered"),
    (re.compile(r"撤回|retracted", re.I), "retracted"),
    (re.compile(r"已合併|merged", re.I), "merged"),
]

STATUS_LINE = re.compile(r"^\s*(?:#{1,6}\s*)?>?\s*\*{0,2}狀態\*{0,2}\s*[:：]\s*(.+)$|^\s*state\s*:\s*(.+)$", re.I)


def norm(s):
    for rx, name in STATES:
        if rx.search(s):
            return name
    return "unknown"


def extract(path):
    if not os.path.isfile(path):
        return None, None
    txt = open(path, encoding="utf-8", errors="replace").read()
    lines = txt.splitlines()
    found = None
    for ln in lines[:80]:  # 只看檔頭區
        m = STATUS_LINE.match(ln)
        if m:
            raw = (m.group(1) or m.group(2) or "").strip()
            found = raw
            break
    # 也掃 frontmatter registry block
    if found is None:
        for ln in lines[:60]:
            m = re.match(r"^state:\s*(\S+)", ln.strip(), re.I)
            if m:
                found = m.group(1)
                break
    return found, (norm(found) if found else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--o-dir", required=True)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    o_dir = os.path.abspath(a.o_dir)
    if not os.path.isdir(o_dir):
        sys.exit("no such dir: " + o_dir)

    out = []
    for d in DOCS:
        p = os.path.join(o_dir, d)
        raw, n = extract(p)
        out.append(dict(doc=d, exists=os.path.isfile(p), raw=raw, normalized=n))

    present = [o for o in out if o["exists"]]
    known = [o for o in present if o["normalized"] and o["normalized"] != "unknown"]
    no_status = [o["doc"] for o in present if not o["normalized"] or o["normalized"] == "unknown"]
    vals = {o["normalized"] for o in known}
    # 一致 = 全部存在的檔案都有可辨識狀態行，且值相同
    consistent = (not no_status) and len(vals) <= 1 and len(known) >= 2

    if a.json:
        print(json.dumps(dict(o_dir=o_dir, docs=out, consistent=consistent,
                              distinct=sorted(vals)), ensure_ascii=False, indent=2))
        return

    print("=" * 78)
    print("四件套同步檢查：%s" % os.path.basename(o_dir))
    print("=" * 78)
    print("%-24s %-8s %-12s %s" % ("檔案", "存在", "正規化", "原文"))
    for o in out:
        print("%-24s %-8s %-12s %s" % (o["doc"], "✅" if o["exists"] else "🔴 缺",
                                        o["normalized"] or "—",
                                        (o["raw"] or "—")[:44]))

    missing = [o["doc"] for o in out if not o["exists"]]
    print()
    if missing:
        print("🔴 缺失檔案: %s" % ", ".join(missing))
    if no_status:
        print("🟡 存在但無可辨識狀態行: %s" % ", ".join(no_status))
    if consistent:
        print("✅ 四件套齊全且狀態一致（%s）" % ", ".join(sorted(vals)))
    elif len(vals) > 1:
        print("🔴 狀態不一致：%s" % " ｜ ".join("%s=%s" % (o["doc"], o["normalized"]) for o in known))
        print("   處置：以 01_problem_record.md 為準，同步其餘三份（SESSION_START 只 append）。")
    elif len(known) >= 2:
        print("🟡 狀態值一致（%s），但四件套不完整" % ", ".join(sorted(vals)))
        if missing:
            print("   → 補建：%s" % ", ".join(missing))
        if no_status:
            print("   → 補狀態行：%s" % ", ".join(no_status))
    else:
        print("🟡 可比較的狀態行不足（<2），無法判定一致性")


if __name__ == "__main__":
    main()