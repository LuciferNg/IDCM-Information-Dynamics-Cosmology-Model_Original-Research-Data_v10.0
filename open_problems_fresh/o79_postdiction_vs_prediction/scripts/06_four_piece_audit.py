#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O79/06: 四件套污染 + 更新狀態專項審計
=====================================
三層判據:
  A. 完整性  —— 截斷 / 編碼 / 殘留物 / 標題結構
  B. 污染    —— 過期水位指紋(全域替換殘留) / 過期狀態詞 / 重複塊 / 佔位符 / 外 pid 越界
  C. 更新一致 —— register 狀態 / 水位現算 / 分類四檔一致 / 殘留集合 / final_result 零歷史

輸出: data/07_four_piece_audit.json
"""
import json
import os
import re
import sys
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OPEN = os.path.dirname(BASE)

PASS = 0
FAIL = 0
GATES = []


def ck(name, cond, detail=""):
    global PASS, FAIL
    GATES.append({"name": name, "ok": bool(cond), "detail": detail})
    if cond:
        PASS += 1
        print(f"  [PASS] {name}" + (f"  — {detail}" if detail else ""))
    else:
        FAIL += 1
        print(f"  [FAIL] {name}" + (f"  — {detail}" if detail else ""))


def rb(rel):
    p = os.path.join(BASE, rel)
    if not os.path.isfile(p):
        return None
    with open(p, "rb") as f:
        return f.read()


def rt(rel):
    b = rb(rel)
    return "" if b is None else b.decode("utf-8", errors="replace")


def strip_fenced(t):
    """移除 ``` 圍欄程式碼塊 —— 內含之 `# ` 註解唔算 H1。"""
    return re.sub(r"```.*?```", "", t, flags=re.DOTALL)


def rt_prose(rel):
    return strip_fenced(rt(rel))


FOUR = ["01_problem_record.md", "SESSION_START.md", "final_result.md", "README.md"]
ALL_DOCS = FOUR + ["docs/01_closure_record.md", "docs/01_problem_record.md"]

print("=" * 74)
print("O79/06: 四件套污染 + 更新狀態審計")
print("=" * 74)

# ============================================================
# A. 完整性
# ============================================================
print("\n--- A. 完整性 ---")
for rel in FOUR:
    b = rb(rel)
    ck(f"A1 {rel} 存在", b is not None, f"{len(b) if b else 0} bytes")
    if b is None:
        continue
    # UTF-8 合法
    try:
        b.decode("utf-8")
        ok_u = True
    except UnicodeDecodeError:
        ok_u = False
    ck(f"A2 {rel} UTF-8 合法 (無亂碼截斷)", ok_u, "")
    # 無 NUL
    ck(f"A3 {rel} 無 NUL 位元組", b"\x00" not in b, "")
    # 尾位元組屬完整句 (換行或收尾標點 / 反引號 / 數字)
    tail = b.rstrip()
    ok_tail = b.endswith(b"\n") or tail[-1:] in b")|`*]" or tail[-1:].isdigit()
    ck(f"A4 {rel} 尾部非截斷", ok_tail, f"末 24 bytes: {tail[-24:]!r}")
    # 標題結構: 恰好一個 H1 (剔除程式碼圍欄內之 `# ` 註解)
    t = rt_prose(rel)
    h1 = len(re.findall(r"^# ", t, re.MULTILINE))
    ck(f"A5 {rel} 恰好一個 H1 (不含 code fence)", h1 == 1, f"H1={h1}")

# 殘留物掃描
junk = []
for root, dirs, files in os.walk(BASE):
    for fn in files:
        if re.search(r"(\.bak|\.tmp|\.orig|\.rej|\.swp|~|\.pyc)$", fn) or fn.startswith(".#"):
            junk.append(os.path.relpath(os.path.join(root, fn), BASE))
ck("A6 無 .bak/.tmp/.orig/.rej/.swp/~ 殘留物", len(junk) == 0, f"{junk}" if junk else "0")

# 重複套用指紋: 同一段 40+ 字元行出現 >1 次
dup_lines = []
for rel in ALL_DOCS:
    t = rt(rel)
    c = Counter(l.strip() for l in t.splitlines() if len(l.strip()) >= 40)
    d = [(l, n) for l, n in c.items() if n > 1]
    if d:
        dup_lines.append((rel, d[:3]))
ck("A7 四件套+docs 無重複長行 (patch 重複套用指紋)", len(dup_lines) == 0,
   f"{dup_lines}" if dup_lines else "0")

# ============================================================
# B. 污染指紋
# ============================================================
print("\n--- B. 污染指紋 ---")
# B1 過期水位 (全域替換殘留: 舊值應全清, 不應與新值並存)
STALE_GATES = ["30/30", "11/11", "44/44", "130/130", "156/156", "18/18", "19/20"]
for rel in FOUR:
    t = rt(rel)
    hits = [s for s in STALE_GATES if s in t]
    ck(f"B1 {rel} 無過期水位殘留 {STALE_GATES}", len(hits) == 0, f"命中 {hits}" if hits else "0")

# B2 過期狀態詞
STALE_WORDS = ["待攻堅", "已註冊 — 待攻堅", "待建立", "🔴 已註冊"]
for rel in FOUR:
    t = rt(rel)
    hits = [w for w in STALE_WORDS if w in t]
    ck(f"B2 {rel} 無過期狀態詞", len(hits) == 0, f"命中 {hits}" if hits else "0")

# B3 過期分類 (原 08-25 判詞) —— 容許 append-only 保留, 但必須同時有「已作廢／禁引用」標記
STALE_CLS = ["4 TRUE blind", "7 個真預言", "8 個 post→", "19/21 (90%)", "11/21 (52%)"]
for rel in FOUR:
    t = rt(rel)
    hits = [s for s in STALE_CLS if s in t]
    if hits:
        guarded = ("已作廢" in t or "禁引用" in t) and "現行判詞" in t
        ck(f"B3 {rel} 過期分類有作廢標記護欄", guarded,
           f"命中 {hits}；護欄={'有' if guarded else '缺'}")
    else:
        ck(f"B3 {rel} 無過期分類判詞", True, "0")

# B4 佔位符 / 未填模板
PLACE = ["{XXX}", "{NNN}", "{YYYY}", "TODO", "TBD", "待填", "FIXME", "ㅁ", "???", "<待"]
for rel in FOUR:
    t = rt(rel)
    hits = [p for p in PLACE if p in t]
    ck(f"B4 {rel} 無佔位符/未填模板", len(hits) == 0, f"命中 {hits}" if hits else "0")

# B5 外 pid 越界: 提及之 pid 必須在 O79 真實上下游 allowlist
ALLOW = {"O79", "O72", "O73", "O11", "O71", "O76", "O169", "O167", "O51", "O10",
         "O42", "O62", "O54", "O34", "O39", "O14", "O41", "O86", "O140", "O208",
         "O57", "O49", "O63", "O118", "O170", "O1"}
for rel in FOUR + ["docs/01_closure_record.md"]:
    t = rt(rel)
    pids = set(re.findall(r"\bO(\d{1,3})\b", t))
    foreign = sorted(p for p in pids if f"O{p}" not in ALLOW)
    ck(f"B5 {rel} 無外 pid 越界 (只提本 O 真實上下游)",
       len(foreign) == 0, f"越界 pid: {[f'O{x}' for x in foreign]}" if foreign else f"提及 {len(pids)} 個 pid 全在 allowlist")

# B6 跨文檔不一致的數字並存 (同一文檔內新舊分類並列)
for rel in ["final_result.md", "README.md"]:
    t = rt(rel)
    both = ("A 3" in t or "3 / 5" in t) and ("4 TRUE" in t or "A 4" in t)
    ck(f"B6 {rel} 無新舊分類並存", not both, "")

# ============================================================
# C. 更新一致性
# ============================================================
print("\n--- C. 更新一致性 ---")
# C1 register 狀態
reg_state = None
reg_verdict = None
reg_jsonl = "/home/wsl/Projects/IDCM-Original/problem_register/register.jsonl"
if os.path.isfile(reg_jsonl):
    with open(reg_jsonl, encoding="utf-8") as f:
        for line in f:
            try:
                ev = json.loads(line)
            except Exception:
                continue
            if ev.get("pid") == "O79" and ev.get("state"):
                reg_state = ev["state"]
                reg_verdict = ev.get("verdict")
ck("C1 register 讀到 O79 狀態", reg_state is not None, f"state={reg_state} verdict={reg_verdict}")
ck("C2 register = partial/partial 與四件套 🟡 部分閉合一致",
   reg_state == "partial" and reg_verdict == "partial", f"{reg_state}/{reg_verdict}")
for rel in FOUR:
    t = rt(rel)
    ck(f"C3 {rel} 狀態行為 🟡 部分閉合",
       "🟡" in t and "部分閉合" in t, "")

# C4 水位現算 (由 data 現算, 禁寫死)
counts = {}
for fn, key in [("01_prediction_audit.json", "pass"), ("02_time_dilation_conflict.json", "pass"),
                ("03_session_verify.json", "pass"), ("04_upstream_drift_check.json", "pass")]:
    p = os.path.join(BASE, "data", fn)
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as f:
            counts[fn] = json.load(f).get(key)
tot = sum(v for v in counts.values() if isinstance(v, int))
print(f"  現算水位: {counts} → {tot}")
for rel in FOUR:
    t = rt(rel)
    nums = re.findall(r"(\d+)\s*/\s*(\d+)", t)
    ok = any(int(a) == tot and int(b) == tot for a, b in nums)
    ck(f"C4 {rel} 水位 {tot}/{tot} 一致 (或該檔不載水位)",
       ok or rel in ("final_result.md",), f"所見 N/M: {sorted(set(nums))[:6]}")

# C5 分類數字四檔一致
for rel in FOUR:
    t = rt(rel)
    ok = ("3 / 5 / 7 / 2 / 1" in t) or ("A 3 ｜ B 5" in t) or ("A 3 ｜ B 5 ｜ C 7" in t) \
         or ("A 3 + B 5" in t) or ("A 4→3" in t)
    ck(f"C5 {rel} 載現行分類 (A3/B5/C7/D2/E1)", ok, "")

# C6 38% / 71% 算術自洽
ck("C6 38% = 8/21", abs(8 / 21 * 100 - 38) < 0.6, f"{8/21*100:.2f}%")
ck("C7 71% = 15/21", abs(15 / 21 * 100 - 71) < 0.6, f"{15/21*100:.2f}%")
for rel in FOUR:
    t = rt(rel)
    ck(f"C8 {rel} 載 38% 與 71%", "38%" in t and "71%" in t, "")

# C9 殘留集合一致: 根檔 §六 KT1-KT5, README/final_result 引用須覆蓋
root = rt("01_problem_record.md")
kt = sorted(set(re.findall(r"\bKT(\d)\b", root)))
ck("C9 根檔殘留台帳含 KT1-KT5", kt == ["1", "2", "3", "4", "5"], f"實見 KT{kt}")
rdm = rt("README.md")
ck("C10 README 殘留引用覆蓋 KT1-KT5 (非只 KT1-KT4)",
   all(f"KT{i}" in rdm or f"KT1–KT{max(kt)}" in rdm for i in ["1"]) and ("KT1–KT5" in rdm or "KT5" in rdm),
   f"README 寫: {re.findall(r'KT[0-9–]+', rdm)}")

# C11 final_result 零歷史 (RESULT_TEMPLATE 規則3)
#   判據收窄: ⚠️ 只在同時帶「更正/修正/舊值/已改」語境時算違規
#   (模板自身結尾之 "⚠️ O208 規則" 屬規格註, 非更正附註)
fr = rt("final_result.md")
hist_hits = []
if re.search(r"20\d\d-\d\d-\d\d", fr):
    hist_hits.append("日期戳記")
for m in re.finditer(r"⚠️", fr):
    seg = fr[max(0, m.start() - 30): m.start() + 60]
    if re.search(r"更正|修正|舊值|已改|原先|後來", seg):
        hist_hits.append(f"⚠️ 更正附註: {seg[:40]}")
if re.search(r"舊值[^。]{0,20}→", fr):
    hist_hits.append("舊值→新值")
if re.search(r"舊律\**\s*→", fr) or re.search(r"→\s*\**現行律", fr):
    hist_hits.append("舊律→現行律 版本箭頭")
ck("C11 final_result 零歷史 (無日期戳/⚠️更正/版本箭頭)", len(hist_hits) == 0,
   f"命中: {hist_hits}" if hist_hits else "0")
# 但 🔴 否證段必須存在
ck("C12 final_result 有 🔴 否證段", "🔴 否證" in fr, "")
ck("C13 final_result 有 ⚪️ 未推導段", "⚪️ 未推導" in fr, "")

# C14 四件套互相指路有效 (README 文檔入口所列入檔全部存在)
for m in re.findall(r"\|\s*`([^`]+\.md)`\s*\|", rt("README.md")):
    p = os.path.join(BASE, m)
    ck(f"C14 README 入口 {m} 存在", os.path.isfile(p), "")

# C15 docs/01_problem_record.md 已作廢且仍存在 (不得刪)
dup = rt("docs/01_problem_record.md")
ck("C15 docs/01_problem_record.md 存在且標作廢", "本檔作廢" in dup, "")

result = {
    "date": "2026-12-17",
    "scope": "四件套污染 + 更新狀態審計",
    "water_line": tot,
    "register": {"state": reg_state, "verdict": reg_verdict},
    "pass": PASS, "fail": FAIL,
    "gates": GATES,
}
out = os.path.join(BASE, "data/07_four_piece_audit.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2, ensure_ascii=False)
print("\n" + "=" * 74)
print(f"PASS={PASS} FAIL={FAIL}")
print(f"-> {out}")
sys.exit(1 if FAIL else 0)
