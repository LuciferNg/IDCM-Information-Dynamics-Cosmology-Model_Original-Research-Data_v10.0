#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
reverse_numeric_coverage.py — 反向覆蓋檢查（docs 的每個精確數字必須在 data 落地）
================================================================================
用途：`idcm-audit-verify` §3.1 ⑦。審計「doc 寫了什麼」→「data 有無載它」的反方向。

判準：docs/*.md 內每個 **4+ 有效位小數** token，必須在 `data/*.json` 或 `data/run_*.log`
      找到同值（相對容差 0.5%）；否則報 UNTRACEABLE。

兩個實測陷阱（已內建處理，勿自創簡化版）：
  1. **上標指數**：doc 寫 `5.09577077949×10⁻³`，data 寫 `0.00509577077949`。
     必須先 translate 上標數字再乘；否則整批假 FAIL。
  2. **尾數雙重計數**：同一數字既被 `×10^e` 規則抽到，又被裸小數規則再抽一次
     （`5.095…` 無對應池值）⟹ 假 UNTRACEABLE。
     正解：記錄 `×10` 匹配的 span，裸小數落在 span 內就跳過。

用法：
    /usr/bin/python3 reverse_numeric_coverage.py --o-dir <O 目錄> [--tol 0.005] [--allow allow.json]
    allow.json 形如 {"02_x.md": {"0.1657": "O137 屏障曲線，跨記錄引用"}}
    exit 1 ⟺ 有未追溯值（且不在 allow 內）

注意：只讀，不改任何檔。零外部依賴（stdlib）。
"""
import argparse
import bisect
import json
import re
import sys
from pathlib import Path

SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
DEC = re.compile(r"[-+]?\d+\.\d{3,}")      # ★ 必須帶符號：文檔寫 −0.63645 而 data 存 -0.63645
SCI = re.compile(r"(\d+(?:\.\d+)?)\s*[×x]\s*10([⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+)")
ENOT = re.compile(r"(\d+(?:\.\d+)?)[eE]([-+]?\d+)")   # ★ 1.578e−4 類（無 ×10）
PLAIN = re.compile(r"[-+]?\d+\.\d+")
SELF_SKIP = {"reverse_coverage.json"}       # ★ 排除本工具自身輸出，否則池自我餵養


def _enot(m):
    """e-記法歸一；防呆：hex 碎片（md5 之 3e485897）／超界指數不得轉換。"""
    try:
        exp = int(m.group(2))
    except ValueError:
        return m.group(0)
    if abs(exp) > 400:
        return m.group(0)
    try:
        return f"{float(m.group(1)) * 10 ** exp:.12g}"
    except (OverflowError, ValueError):
        return m.group(0)


def build_pool(o: Path):
    pool = []
    for f in list((o / "data").glob("*.json")) + list((o / "data").glob("*.log")):
        if f.name in SELF_SKIP:
            continue
        t = f.read_text(errors="ignore")
        for m in SCI.finditer(t):
            pool.append(float(m.group(1)) * 10 ** int(m.group(2).translate(SUP)))
        pool += [float(x) for x in PLAIN.findall(t)]
    pool.sort()
    return pool


def hit(pool, v, tol):
    i = bisect.bisect_left(pool, v)
    return any(0 <= j < len(pool) and abs(pool[j] - v) <= tol * max(abs(v), 1e-12)
               for j in (i - 1, i, i + 1))


def tokens(txt):
    """回傳 (值集合)。上標指數先處理，裸小數避開已被 sci 覆蓋的尾數。"""
    t = txt.replace("\u2212", "-")
    # ★ e-記法先歸一為十進位（否則 1.578e−4 會被抽成 1.578，與 data 之 0.0001578 對不上）
    t = ENOT.sub(_enot, t)
    vals, spans = set(), []
    for m in SCI.finditer(t):
        vals.add(float(m.group(1)) * 10 ** int(m.group(2).translate(SUP)))
        spans.append(m.span(1))
    for m in DEC.finditer(t):
        if any(a <= m.start() < b for a, b in spans):
            continue
        vals.add(float(m.group(0)))
    return vals


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--o-dir", required=True, help="記錄目錄（含 docs/ 與 data/）")
    ap.add_argument("--tol", type=float, default=5e-3)
    ap.add_argument("--allow", default=None, help="JSON: {doc: {value: reason}}")
    a = ap.parse_args()

    o = Path(a.o_dir).resolve()
    docs = o / "docs"
    if not docs.is_dir():
        print(f"[FAIL] {docs} 不存在")
        return 2

    allow = {}
    if a.allow:
        raw = json.loads(Path(a.allow).read_text())
        allow = {k: {float(x) for x in v} for k, v in raw.items()}

    pool = build_pool(o)
    if not pool:
        print("[FAIL] data 池為空 —— 先跑 L1 產生 logs／JSON")
        return 2

    total = miss = 0
    rows = []
    for f in sorted(docs.glob("*.md")):
        for v in sorted(tokens(f.read_text())):
            total += 1
            if v in allow.get(f.name, set()):
                continue
            if not hit(pool, v, a.tol):
                miss += 1
                rows.append((f.name, v))

    print(f"反向覆蓋（docs → data，容差 {a.tol:.1%}）：token {total}｜未追溯 {miss}")
    for name, v in rows:
        print(f"  UNTRACEABLE  {name:<46} {v}")
    if allow:
        print(f"  ALLOW 豁免 {sum(len(v) for v in allow.values())} 項（已明示理由）")
    if miss:
        print("\n判讀：先分三類 —— ① 真錯（數字無產者）② 原始輸入未 expose 成 L2 key")
        print("      ③ 跨記錄引用（上游 O 給的值）⟹ ①② 要修，③ 入 allow.json 並在 doc 寫出處")
    return 1 if miss else 0


if __name__ == "__main__":
    sys.exit(main())
