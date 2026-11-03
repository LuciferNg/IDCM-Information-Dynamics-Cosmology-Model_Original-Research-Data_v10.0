#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""O120 _known_fail_check.py — 判定一個 log 內嘅 ❌ 行係唔係全部屬「已記錄、已接受」項目。

用法： _known_fail_check.py <log> <known_fail.txt>
exit 0 = 全部 ❌ 都匹配 known_fail.txt（黃燈，唔阻鏈）
exit 1 = 有未登記嘅 ❌（紅燈，阻鏈）
注意：本工具**唔會**改任何測試結果，只係分類；新失敗一律紅。
"""
import re
import sys
from pathlib import Path

log, known = Path(sys.argv[1]), Path(sys.argv[2])
pats = []
for ln in known.read_text().splitlines():
    ln = ln.split("#")[0].strip()
    if ln:
        pats.append(re.compile(ln))

fails = [ln for ln in log.read_text(errors="replace").splitlines() if "❌" in ln]
if not fails:
    print("  （無 ❌）")
    sys.exit(0)

unknown = [f for f in fails if not any(p.search(f) for p in pats)]
known_hit = len(fails) - len(unknown)
for f in fails:
    tag = "已知" if any(p.search(f) for p in pats) else "★新"
    print(f"  [{tag}] {f.strip()[:110]}")
print(f"  已登記 {known_hit} / 未登記 {len(unknown)}")
sys.exit(1 if unknown else 0)