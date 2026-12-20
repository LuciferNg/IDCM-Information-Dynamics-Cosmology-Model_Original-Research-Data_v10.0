#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O82 09 — 記錄層審計（收尾② / ⑦ 閘；本支排最後執行）
=====================================================
檢查嘅係「記錄嘅形狀」：四件套齊唔齊、檔件對位、log 新鮮度、register 狀態一致、
06_closure 缺口表是否與 register 同步、append-only 時序單調、假綠燈回歸、數字錨有無產者。

本支零字面 True；每一條都係現算條件。輸出 data/log_09.txt。
"""
import os
import re
import ast
import json
import glob

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
DATA = os.path.join(BASE, "data")
SELF = os.path.basename(__file__)

rows = []
npass = 0
ntotal = 0


def check(name, cond, detail=""):
    global npass, ntotal
    ntotal += 1
    ok = bool(cond)
    npass += ok
    print(f"[{'PASS' if ok else 'FAIL'}] {name} | {detail}")
    rows.append({"check": name, "ok": ok, "detail": detail})
    return ok


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


# ── register 位置（候選清單，先 print 出處，0 事件唔可以靠猜）───────
CANDS = [
    os.path.join(os.path.dirname(os.path.dirname(BASE)), "problem_register", "register.jsonl"),
    os.path.join(os.path.dirname(BASE), "problem_register", "register.jsonl"),
    os.path.join(os.path.expanduser("~"), "Projects", "IDCM-Original", "problem_register", "register.jsonl"),
]
REG = next((p for p in CANDS if os.path.exists(p)), None)
print(f"[info] register = {REG}")

reg_events = []
if REG:
    for ln in open(REG, encoding="utf-8"):
        d = json.loads(ln)
        if d.get("pid") == "O82" or d.get("target_pid") == "O82":
            reg_events.append(d)
print(f"[info] O82 相關 register 事件 = {len(reg_events)}")

# ══════════════════════════════════════════════════════════════
print("=" * 78)
print("A. 四件套與檔件對位")
print("=" * 78)

four = {
    "01_problem_record.md": os.path.join(BASE, "01_problem_record.md"),
    "docs/01_problem_record.md": os.path.join(BASE, "docs", "01_problem_record.md"),
    "SESSION_START.md": os.path.join(BASE, "SESSION_START.md"),
    "README.md": os.path.join(BASE, "README.md"),
    "final_result.md": os.path.join(BASE, "final_result.md"),
}
for nm, p in four.items():
    check(f"A1 存在 {nm}", os.path.exists(p), f"{os.path.getsize(p) if os.path.exists(p) else 0} B")

scripts = sorted(glob.glob(os.path.join(HERE, "[0-9][0-9]_*.py")))
docs = sorted(glob.glob(os.path.join(BASE, "docs", "[0-9][0-9]_*.md")))
readme = read(four["README.md"]) if os.path.exists(four["README.md"]) else ""
canon = read(four["01_problem_record.md"]) if os.path.exists(four["01_problem_record.md"]) else ""

miss_s = [os.path.basename(s) for s in scripts if os.path.basename(s) not in readme]
check("A2 README 全列 scripts（全名，短形式不算）", miss_s == [], f"scripts={len(scripts)}, 未列={miss_s}")
miss_d = [os.path.basename(d) for d in docs if os.path.basename(d) not in readme]
check("A3 README 全列 docs（全名）", miss_d == [], f"docs={len(docs)}, 未列={miss_d}")

# A4 log 新鮮度（審計支自身排除自身，08 亦需有 log）
stale = []
for s in scripts:
    stem = os.path.basename(s)[:-3]
    if os.path.basename(s) == SELF:
        continue  # 審計支自身之 log 在本支末尾才寫，排除（自撞陷阱）
    lg = os.path.join(DATA, f"log_{stem[:2]}.txt")
    if not os.path.exists(lg):
        stale.append(f"{stem}: 無 log")
        continue
    if os.path.getmtime(lg) < os.path.getmtime(s) - 5:
        stale.append(f"{stem}: log 舊過腳本")
check("A4 每支 canon 腳本有 data/log_NN.txt 且不舊於腳本", stale == [], f"支數={len(scripts)}, 問題={stale}")

# A5 stem 對位：凡有 data/NN_*.json 者其 stem 必須與腳本 basename 逐字相等
orphan = []
for jp in sorted(glob.glob(os.path.join(DATA, "*.json"))):
    stem = os.path.basename(jp)[:-5]
    if not os.path.exists(os.path.join(HERE, stem + ".py")):
        orphan.append(os.path.basename(jp))
check("A5 data/*.json stem 與 scripts 逐字對位（無孤兒）", orphan == [], f"json 數={len(glob.glob(os.path.join(DATA, '*.json')))}, 孤兒={orphan}")

# ══════════════════════════════════════════════════════════════
print("=" * 78)
print("B. 狀態一致性（register ⇄ 四件套 ⇄ 06 缺口表）")
print("=" * 78)

last_state = None
for e in reg_events:
    if e.get("state"):
        last_state = (e.get("kind"), e.get("state"), e.get("verdict"))
check("B1 register O82 現行 state 已讀到", last_state is not None, f"{last_state}")

ST_MAP = {"closed": "🟢", "partial": "🟡", "open": "🔴", "falsified": "🔴"}


def reg_state(pid):
    st = None
    for e in reg_events:
        pass
    # 逐 pid 讀全檔（事件可能唔含 O82 以外 pid）
    st = None
    if REG:
        for ln in open(REG, encoding="utf-8"):
            d = json.loads(ln)
            if d.get("pid") == pid and d.get("state"):
                st = d["state"]
    return st


if last_state:
    want = ST_MAP.get(last_state[1], "?")
    heads = {
        "SESSION_START.md": read(four["SESSION_START.md"])[:400],
        "01_problem_record.md": read(four["01_problem_record.md"])[:400],
        "README.md": read(four["README.md"])[:400],
        "final_result.md": read(four["final_result.md"])[:400],
    }
    bad = [nm for nm, h in heads.items() if want not in h]
    check(f"B2 四件套狀態行含 register 現行判詞 glyph {want}", bad == [], f"state={last_state[1]}, 未含={bad}")

# B3 06_closure.py 缺口表 ⇄ register
gaps = None
if os.path.exists(os.path.join(HERE, "06_closure.py")):
    tree = ast.parse(read(os.path.join(HERE, "06_closure.py")))
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "gaps" for t in node.targets):
            gaps = ast.literal_eval(node.value)
mism = []
if gaps:
    for pid, tup in gaps.items():
        st = reg_state(pid)
        if st is None:
            mism.append(f"{pid}: register 無狀態")
            continue
        want = ST_MAP.get(st, "?")
        if not tup[1].startswith(want):
            mism.append(f"{pid}: 06 寫 {tup[1]} / register {st}")
check("B3 06_closure 缺口表狀態與 register 逐條一致", gaps is not None and mism == [], f"mismatch={mism}")

# ══════════════════════════════════════════════════════════════
print("=" * 78)
print("C. append-only 時序 ＋ 假綠燈回歸 ＋ 數字錨")
print("=" * 78)

doc5 = os.path.join(BASE, "docs", "05_closeout_audit_20261219.md")
dates = []
if os.path.exists(doc5):
    for line in read(doc5).splitlines():
        if line.startswith("## "):
            m = re.search(r"(\d{4}-\d{2}-\d{2})", line)
            if m:
                dates.append(m.group(1))
mono = all(dates[i] <= dates[i + 1] for i in range(len(dates) - 1))
check("C1 收尾審計 doc 之 H2 日期單調非遞減", bool(dates) and mono, f"節數={len(dates)}, 首={dates[:1]}, 尾={dates[-1:]}")

lit = {}
for s in scripts:
    stem = os.path.basename(s)[:-3]
    if stem[:2] in ("08", "09"):
        tree = ast.parse(read(s))
        cnt = 0
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "check":
                if len(node.args) >= 2 and isinstance(node.args[1], ast.Constant) and node.args[1].value is True:
                    cnt += 1
        lit[stem] = cnt
check("C2 canon 支（08／09）零無條件字面 True（假綠燈回歸閘）", all(v == 0 for v in lit.values()) and len(lit) == 2, f"{lit}")

j8 = os.path.join(DATA, "08_exact_reverification.json")
ok8 = os.path.exists(j8)
summ = json.load(open(j8, encoding="utf-8"))["summary"] if ok8 else {}
check("C3 08 json 全綠（npass == ntotal）", ok8 and summ.get("npass") == summ.get("ntotal"), f"{summ.get('npass')}/{summ.get('ntotal')}")

lg8 = os.path.join(DATA, "log_08.txt")
txt8 = read(lg8) if os.path.exists(lg8) else ""
check("C4 08 自寫 log 與 json 計數一致", f"{summ.get('npass')}/{summ.get('ntotal')} PASS" in txt8, f"log 尾: {txt8.splitlines()[-1] if txt8 else 'NONE'}")

pool = (read(j8) if ok8 else "") + txt8
anchors = ["90", "88", "0.511836", "105.798911", "1770.83", "61.5", "55.80183", "3.557794", "0.144324"]
missing = [a for a in anchors if a not in pool]
check("C5 文檔數字錨全部在 data 池有產者", missing == [], f"缺={missing}")

four_txt = "".join(read(four[k]) for k in ("01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md")
                   if os.path.exists(four[k]))
claim = ["Σγ = 90", "Σγ_even = 90", "Σγ_odd = 88", "m_e", "105.79", "1770.8", "61.5", "3.5578", "55.80", "0.144324"]
miss_cl = [c for c in claim if c not in four_txt]
check("C6 四件套載齊 08 所核之關鍵數字", miss_cl == [], f"缺={miss_cl}")

# ══════════════════════════════════════════════════════════════
print("=" * 78)
print(f"判：{npass}/{ntotal} PASS")
print("=" * 78)

with open(os.path.join(DATA, "log_09.txt"), "w", encoding="utf-8") as f:
    for r in rows:
        f.write(f"[{'PASS' if r['ok'] else 'FAIL'}] {r['check']} | {r['detail']}\n")
    f.write(f"=== 總計: {npass}/{ntotal} PASS ===\n")
with open(os.path.join(DATA, "09_audit_verify.json"), "w", encoding="utf-8") as f:
    json.dump({"summary": {"npass": npass, "ntotal": ntotal}, "checks": rows}, f, ensure_ascii=False, indent=1)

print(f"=== 總計: {npass}/{ntotal} PASS ===")
raise SystemExit(0 if npass == ntotal else 1)
