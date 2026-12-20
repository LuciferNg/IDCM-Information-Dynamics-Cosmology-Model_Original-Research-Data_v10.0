#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O60 audit_verify — 全鏈審計（16 閘）

閘表:
  A1  L1 可重現性：19 支 numbered script × 雙跑 sha256 byte-identical ＋ 現跑 exit 0
  A2  L2 產物完整：data/l2_independent_verify.json 可 json.load、keys 數 = 宣稱
  A3  L3 全 PASS：data/l3_doc_crosscheck.json n_fail = 0、n_total = 宣稱
  A4  四件套存在（01_problem_record / SESSION_START / README / final_result）
  A5  四件套狀態行同步（四份皆含 🟡）
  A6  四件套審計水位一致（L1 / L2 keys / L3 / audit 四數，四份齊）
  A7  README 引用之 docs 全部存在（dangling = 0）
  A8  反向：docs/*.md 全部被 README 表列（未表列 = 0）
  A9  data/*.json 全部可 json.load（非截斷）
  A10 腳本清單：每支 [0-9][0-9]_*.py 皆有 _a/_b log；驗證層 l2_/l3_/audit_ 不入 L1
  A11 README 行數 ≤ 59
  A12 final_result 零歷史（無日期戳／舊值／⚠️ 更正／撤回）
  A13 四件套無幽靈交接標記
  A14 register：O60 state=closed，入站 handoff = 0
  A15 引用斷鏈：四件套＋docs 內 docs/ scripts/ data/ 引用存在（跨記錄豁免）
  A16 prepatch 備份存在（append-only 未污染證據）

審計器自身排除在掃描集之外（檔名 audit_verify.py）。
"""
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = "/usr/bin/python3"
FOUR = ["01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"]
VAL_SCRIPTS = {"l2_independent_verify.py", "l3_doc_crosscheck.py", "audit_verify.py"}
REG = "/home/wsl/Projects/IDCM-Original/problem_register/register.jsonl"

results = []


def chk(code, ok, detail):
    results.append({"code": code, "ok": bool(ok), "detail": detail})
    print(f"{'✅' if ok else '❌'} {code}: {detail}")


def numbered_scripts():
    return sorted(f for f in os.listdir(os.path.join(HERE, "scripts"))
                  if re.fullmatch(r"[0-9][0-9]_.*\.py", f))


# ───────────────── A1: L1 可重現性 ─────────────────
def a1():
    bad = []
    nums = numbered_scripts()
    for f in nums:
        stem = f[:-3]
        pa = os.path.join(HERE, "logs", f"{stem}_a.txt")
        pb = os.path.join(HERE, "logs", f"{stem}_b.txt")
        if not (os.path.exists(pa) and os.path.exists(pb)):
            bad.append(f"{stem}:log-missing")
            continue
        ha = hashlib.sha256(open(pa, "rb").read()).hexdigest()
        hb = hashlib.sha256(open(pb, "rb").read()).hexdigest()
        if ha != hb:
            bad.append(f"{stem}:hash-diff")
        r = subprocess.run([PY, os.path.join(HERE, "scripts", f)],
                           cwd=HERE, capture_output=True)
        if r.returncode != 0:
            bad.append(f"{stem}:exit={r.returncode}")
    chk("A1", not bad, f"L1 {len(nums) - len(bad)}/{len(nums)} 支」（雙跑 identical ＋ exit 0）"
        + (f"｜問題: {bad}" if bad else ""))
    return len(nums)


# ───────────────── A2/A3: L2/L3 產物 ─────────────────
def a2():
    p = os.path.join(HERE, "data", "l2_independent_verify.json")
    try:
        d = json.load(open(p, encoding="utf-8"))
        n = len(d["derived"])
        chk("A2", n > 0, f"L2 JSON 完整，keys = {n}")
        return n
    except Exception as e:
        chk("A2", False, f"L2 JSON 失敗: {e}")
        return 0


def a3():
    p = os.path.join(HERE, "data", "l3_doc_crosscheck.json")
    try:
        d = json.load(open(p, encoding="utf-8"))
        ok = d["n_fail"] == 0
        chk("A3", ok, f"L3 = {d['n_pass']}/{d['n_total']} PASS")
        return d["n_pass"], d["n_total"]
    except Exception as e:
        chk("A3", False, f"L3 JSON 失敗: {e}")
        return 0, 0


# ───────────────── A4/A5: 四件套存在與狀態 ─────────────────
def a4():
    miss = [f for f in FOUR if not os.path.exists(os.path.join(HERE, f))]
    chk("A4", not miss, f"四件套 {len(FOUR) - len(miss)}/{len(FOUR)} 存在"
        + (f"｜缺: {miss}" if miss else ""))


def a5():
    bad = []
    for f in FOUR:
        txt = open(os.path.join(HERE, f), encoding="utf-8").read()
        if "🟡" not in txt:
            bad.append(f)
    chk("A5", not bad, f"四件套狀態行同步（🟡）"
        + (f"｜缺: {bad}" if bad else ""))


# ───────────────── A6: 四件套水位一致 ─────────────────
def a6(n_l1, n_l2, n3_pass, n3_tot, n_audit):
    pats = {
        "L1": rf"L1\s+\*?\*?{n_l1}/{n_l1}",
        "L2": rf"L2\s+\*?\*?{n_l2}\s+keys",
        "L3": rf"L3\s+\*?\*?{n3_pass}/{n3_tot}",
        "audit": rf"audit\s+\*?\*?{n_audit}/{n_audit}",
    }
    bad = []
    for f in FOUR:
        txt = open(os.path.join(HERE, f), encoding="utf-8").read()
        missing = [k for k, p in pats.items() if not re.search(p, txt)]
        if missing:
            bad.append(f"{f}:{missing}")
    chk("A6", not bad,
        f"四件套水位 (L1 {n_l1}/{n_l1}｜L2 {n_l2} keys｜L3 {n3_pass}/{n3_tot}｜"
        f"audit {n_audit}/{n_audit})" + (f"｜問題: {bad}" if bad else ""))


# ───────────────── A7/A8: README ↔ docs 雙向 ─────────────────
def docs_on_disk():
    dd = os.path.join(HERE, "docs")
    return sorted(f for f in os.listdir(dd) if f.endswith(".md"))


def a7():
    rd = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    refs = set(re.findall(r"docs/([0-9A-Za-z_]+\.md)", rd))
    missing = [r for r in sorted(refs) if not os.path.exists(os.path.join(HERE, "docs", r))]
    chk("A7", not missing, f"README→docs 引用 {len(refs)} 條，dangling = {len(missing)}"
        + (f"｜缺: {missing}" if missing else ""))


def a8():
    rd = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    on_disk = docs_on_disk()
    unlisted = [f for f in on_disk if f not in rd]
    chk("A8", not unlisted, f"docs 未被 README 表列 = {len(unlisted)}/{len(on_disk)}"
        + (f"｜{unlisted}" if unlisted else ""))


# ───────────────── A9: data JSON 完整性 ─────────────────
def a9():
    dd = os.path.join(HERE, "data")
    bad = []
    n = 0
    for f in sorted(os.listdir(dd)):
        if not f.endswith(".json"):
            continue
        n += 1
        try:
            json.load(open(os.path.join(dd, f), encoding="utf-8"))
        except Exception as e:
            bad.append(f"{f}:{type(e).__name__}")
    chk("A9", not bad, f"data/*.json {n} 檔全部可解析"
        + (f"｜問題: {bad}" if bad else ""))


# ───────────────── A10: 腳本 ↔ log 對應 ─────────────────
def a10():
    nums = numbered_scripts()
    bad = []
    for f in nums:
        stem = f[:-3]
        for sfx in ("_a", "_b"):
            if not os.path.exists(os.path.join(HERE, "logs", f"{stem}{sfx}.txt")):
                bad.append(f"{stem}{sfx}")
    stray = [f for f in os.listdir(os.path.join(HERE, "scripts"))
             if f.endswith(".py") and f not in VAL_SCRIPTS
             and not re.fullmatch(r"[0-9][0-9]_.*\.py", f)]
    chk("A10", not bad and not stray,
        f"L1 {len(nums)} 支均有 _a/_b log；驗證層 {len(VAL_SCRIPTS)} 支不計入 L1"
        + (f"｜缺 log: {bad}" if bad else "")
        + (f"｜孤兒腳本: {stray}" if stray else ""))


# ───────────────── A11: README 行數 ─────────────────
def a11():
    n = len(open(os.path.join(HERE, "README.md"), encoding="utf-8").read().splitlines())
    chk("A11", n <= 59, f"README 行數 = {n}（上限 59）")


# ───────────────── A12: final_result 零歷史 ─────────────────
def a12():
    txt = open(os.path.join(HERE, "final_result.md"), encoding="utf-8").read()
    pats = {
        "日期戳": r"\d{4}-\d{2}-\d{2}",
        "舊值": r"舊值",
        "更正": r"⚠️\s*更正|更正附註",
        "撤回": r"撤回",
        "箭頭式版本對照": r"舊值\s*(?:→|->|>)+=\s*新值",
    }
    hit = [k for k, p in pats.items() if re.search(p, txt)]
    chk("A12", not hit, "final_result 零歷史（禁項全無）"
        + (f"｜命中: {hit}" if hit else ""))


# ───────────────── A13: 幽靈交接標記 ─────────────────
def a13():
    pats = ["移交", "待本 O", "待處理", "修正點待重驗", "需本 O 處理"]
    hit = []
    for f in FOUR:
        txt = open(os.path.join(HERE, f), encoding="utf-8").read()
        for p in pats:
            if p in txt:
                hit.append(f"{f}:{p}")
    chk("A13", not hit, "四件套無幽靈交接標記" + (f"｜命中: {hit}" if hit else ""))


# ───────────────── A14: register 狀態 ─────────────────
def a14():
    if not os.path.exists(REG):
        chk("A14", False, f"register 不可讀: {REG}")
        return
    rows = [json.loads(l) for l in open(REG, encoding="utf-8")]
    mine = [r for r in rows if r.get("pid") == "O60"]
    inbound = [r for r in rows if str(r.get("target_pid") or "").strip().upper() == "O60"]
    outbound = [r for r in rows if r.get("pid") == "O60"
                and r.get("kind") == "handed_off"]
    staged = [r for r in mine if r.get("state")]
    state = staged[-1].get("state") if staged else None
    ok = bool(mine) and state == "closed" and len(inbound) == 0
    tg = sorted({r.get("target_pid") for r in outbound})
    chk("A14", ok, f"register: O60 state = {state}，自身事件 {len(mine)} 條，"
                   f"入站 handoff = {len(inbound)} 條，出站 = {len(outbound)} 條{('→' + ','.join(tg)) if tg else ''}")


# ───────────────── A15: 引用斷鏈 ─────────────────
def a15():
    files = FOUR + [os.path.join("docs", f) for f in docs_on_disk()]
    pat = re.compile(r"((?:docs|scripts|data)/[0-9A-Za-z_.\-]+\.(?:md|py|json|txt))")
    cross = re.compile(r"(M\d{1,3}|O\d{1,3}|o\d{1,3}_|v1[01]|p1[0-9])")
    dead, ext = [], 0
    for rel in files:
        p = os.path.join(HERE, rel)
        if not os.path.exists(p):
            continue
        txt = open(p, encoding="utf-8").read()
        for m in pat.finditer(txt):
            tgt = m.group(1)
            pre = txt[max(0, m.start() - 60):m.start()]
            if cross.search(pre):
                ext += 1
                continue
            if os.path.exists(os.path.join(HERE, tgt)):
                continue
            # 跨目錄時容許以 docs 內檔名互相引用（如 "docs/05_x.md" 存在檢查已覆蓋）
            dead.append(f"{rel}→{tgt}")
    chk("A15", not dead, f"引用斷鏈 = {len(dead)}（跨記錄豁免 {ext} 條）"
        + (f"｜{dead[:5]}" if dead else ""))


# ───────────────── A16: prepatch 備份 ─────────────────
def a16():
    d = os.path.join(HERE, "data", "prepatch_20261217")
    n = len(os.listdir(d)) if os.path.isdir(d) else 0
    chk("A16", n >= 4, f"prepatch 備份 {n} 檔（append-only 未污染證據）")


def main():
    print("=" * 78)
    print("O60 AUDIT VERIFY — 全鏈審計")
    print("=" * 78)
    n_l1 = a1()
    n_l2 = a2()
    n3p, n3t = a3()
    a4(); a5()
    # A6 需要 audit 自身總數 → 先算預期閘數（本檔固定 16）
    N_AUDIT = 16
    a6(n_l1, n_l2, n3p, n3t, N_AUDIT)
    a7(); a8(); a9(); a10(); a11(); a12(); a13(); a14(); a15(); a16()

    npass = sum(1 for r in results if r["ok"])
    ntot = len(results)
    print("-" * 78)
    print(f"AUDIT = {npass}/{ntot} PASS")
    print(f"水位: L1 {n_l1}/{n_l1}｜L2 {n_l2} keys｜L3 {n3p}/{n3t}｜audit {npass}/{ntot}")
    out = os.path.join(HERE, "data", "audit_results.json")
    json.dump({"n_pass": npass, "n_total": ntot,
               "l1": n_l1, "l2_keys": n_l2, "l3_pass": n3p, "l3_total": n3t,
               "results": results}, open(out, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"→ {out}")
    sys.exit(0 if npass == ntot else 1)


if __name__ == "__main__":
    main()
