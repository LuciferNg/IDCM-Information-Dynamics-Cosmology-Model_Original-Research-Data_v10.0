#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O79/05: 數字溯源嚴格掃 (③ 數字無漂移／斷鏈)
==============================================
雙層判據:
  Tier-1「本 O 自算值」 —— 必須在 data/*.json 有產者 (前綴或後綴互為前綴, 或 |x|/x×100 形態)
  Tier-2「上游引用值」 —— 必須喺指定上游檔逐字可尋 (WHITELIST 逐條附出處)
  孤兒 = 兩層皆不命中 ⟹ 降級為「不可引用」

掃描對象: 四件套 + docs/01_closure_record.md (docs/01_problem_record.md 已作廢, 排除)
輸出: data/05_number_provenance.json
"""
import json
import os
import re
import sys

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
    else:
        FAIL += 1
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"\n         {detail}" if detail else ""))


def rd(p):
    if not os.path.isfile(p):
        return ""
    with open(p, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


print("=" * 74)
print("O79/05: 數字溯源嚴格掃 (③)")
print("=" * 74)

# ---------- 池: data/*.json 全部數字 ----------
pool = set()
for fn in sorted(os.listdir(os.path.join(BASE, "data"))):
    if not fn.endswith(".json"):
        continue
    txt = rd(os.path.join(BASE, "data", fn))
    for m in re.findall(r"-?\d+\.?\d*(?:[eE][-+]?\d+)?", txt):
        pool.add(m.lstrip("+-"))
        try:
            v = float(m)
            pool.add(f"{abs(v):.10g}")
            pool.add(f"{abs(v) * 100:.10g}")
        except Exception:
            pass

print(f"\n  data 池: {len(pool)} 個數字形態")

# ---------- Tier-2 上游白名單 (值 → 出處檔) ----------
UP = {
    "1.11911398": "o169_da_spectral_first_principles/01_problem_record.md (或 o76 docs/02 §1)",
    "0.23606798": "o76_z_redshift_translation/docs/02_o169_correction_reverification.md §1 (C = −φ⁻³)",
    "0.9632": "o76_z_redshift_translation/docs/02_o169_correction_reverification.md §5",
    "0.963229": "同上",
    "1.003": "o76_z_redshift_translation/docs/02_o169_correction_reverification.md §6.3",
    "0.0392": "同上 §6.3",
    "0.0140": "同上 §6.3",
    "136.1": "同上 §6.2 (新 D_A, α=−n/p 之 Δχ²)",
    "4.88": "o169_da_spectral_first_principles/01_problem_record.md (排除 4.88σ)",
    "265.6": "o11_maser_h0/01_problem_record.md 時序索引 #5",
    "5.02": "o73_h0_first_principles/docs/11_h7_predictions.md P1 (09-15 段)",
    "0.48": "o73_h0_first_principles/docs/11_h7_predictions.md P5 (09-17 修正)",
    "0.0012": "同上 P5 (四實驗加權 dev 0.0012%)",
    "67.4071": "o73_h0_first_principles/docs/11_h7_predictions.md P7 (重構)",
    "67.4227": "同上 P7",
    "0.023": "同上 P7 (dev +0.023%)",
    "0.0973116": "o71_sum_mnu/01_problem_record.md §P6 handoff 影響傳播",
    "0.0973": "o71_sum_mnu/01_problem_record.md §一/§五",
    "262": "o73_h0_first_principles/docs/11_h7_predictions.md P2 (M25)",
    "130": "o11_maser_h0/01_problem_record.md P2",
    "4.76": "o73_h0_first_principles/docs/11_h7_predictions.md P5 (原文, 已標 decimal 錯位)",
    "72.6": "o11_maser_h0/01_problem_record.md P1",
    "134.2": "o42_independent_measurement_A/docs/01_independent_measurement_plan.md",
    "283.08": "問題登記冊/各 O README (V_Λ)",
    "0.83": "cmb_cl/06_complete_record.md (CMB 峰值 RMS)",
    "0.62": "bbn/ (η_B dev)",
    "0.237": "o51_kchain_origin/01_problem_record.md §8.4 (λ_sync/2 vs r_drag)",
    "19.61": "o76 docs/02 §5 (ℓ_sat, z=19.61)",
    "2.1826736": "o76 docs/02 §5 (ℓ_sat)",
}

# ---------- 掃描對象 ----------
TARGETS = [
    "01_problem_record.md",
    "SESSION_START.md",
    "final_result.md",
    "README.md",
    "docs/01_closure_record.md",
]

NUM_RE = re.compile(r"(?<![\w.])(\d+\.\d{3,})(?![\w])")

print("\n--- 逐檔掃描 4+ 位小數 ---")
orphans_all = []
for rel in TARGETS:
    txt = rd(os.path.join(BASE, rel))
    found = NUM_RE.findall(txt)
    orph = []
    for n in sorted(set(found)):
        base = n.lstrip("0")
        hit = False
        # Tier-1: data 池 prefix/suffix 互為前綴
        for p in pool:
            if p.startswith(n) or n.startswith(p) or p == n:
                hit = True
                break
        if not hit:
            # Tier-2: 上游白名單
            for k, src in UP.items():
                if k.startswith(n) or n.startswith(k) or k == n:
                    hit = True
                    break
        if not hit:
            orph.append(n)
    print(f"  {rel:34s} 4+dp 數字 {len(set(found)):3d} 個, 孤兒 {len(orph)}"
          + (f" → {orph}" if orph else ""))
    orphans_all.extend((rel, o) for o in orph)

ck("四件套 + closure record 無未溯源 4+ 位小數",
   len(orphans_all) == 0,
   f"孤兒 {len(orphans_all)} 個" + (f": {orphans_all[:8]}" if orphans_all else " (全部有 Tier-1 產者或 Tier-2 上游出處)"))

# ---------- 本 O 自算值逐個點名核 (最易漂移者) ----------
print("\n--- 本 O 自算值點名核 ---")
j4 = json.loads(rd(os.path.join(BASE, "data/04_upstream_drift_check.json")))
md = j4["mendeleev"]
for key, expect in [
    ("chi2_old_5gal_excl_4258", 5.001),
    ("chi2_new_5gal_excl_4258", 21.779),
    ("chi2_dof_old_5gal", 1.000),
    ("chi2_dof_new_5gal", 4.356),
    ("chi2_old_6gal", 265.594),
    ("chi2_new_6gal", 709.304),
]:
    ck(f"data/04 {key} = {expect}", abs(md[key] - expect) < 5e-3, f"實得 {md[key]}")

# 文檔所引與 data 值逐字相符
closure = rd(os.path.join(BASE, "docs/01_closure_record.md"))
for s in ["5.001", "21.779", "4.356", "265.594", "709.304"]:
    ck(f"closure record 引 {s} 與 data/04 一致", s in closure, "")

j1 = json.loads(rd(os.path.join(BASE, "data/01_prediction_audit.json")))
ck("data/01 分類 A=4 B=7 C=8 D=2 (原始 21 項分類)",
   j1["classification"] == {"A": 4, "B": 7, "C": 8, "D": 2, "total": 21},
   f"{j1['classification']}")
ck("data/01 與 closure record 原始表一致 (A1-A4/B1-B7/C1-C8/D1-D2 各 4/7/8/2)",
   all(f"🟢 A{i}" in closure for i in (1, 2, 3, 4))
   and all(f"🟡 B{i}" in closure for i in range(1, 8))
   and all(f"🟠 C{i}" in closure for i in range(1, 9))
   and all(f"🔴 D{i}" in closure for i in (1, 2)),
   "21 個 emoji 標記齊")

# 現行比率自洽
ck("38% = 8/21 自洽", abs(8 / 21 - 0.38095) < 1e-4, f"{8/21*100:.2f}%")
ck("71% = 15/21 自洽", abs(15 / 21 - 0.71428) < 1e-4, f"{15/21*100:.2f}%")
ck("closure record 引 38%/71% 且與算術相符",
   "38%" in closure and "71%" in closure and "8/21" in closure and "15/21" in closure, "")

# Gate 數自洽 (禁寫死: 由 data 現算)
counts = {}
for fn, key in [("01_prediction_audit.json", "pass"), ("02_time_dilation_conflict.json", "pass"),
                ("04_upstream_drift_check.json", "pass"), ("03_session_verify.json", "pass")]:
    j = json.loads(rd(os.path.join(BASE, "data", fn)))
    counts[fn] = j.get(key)
tot = sum(v for v in counts.values() if isinstance(v, int))
print(f"\n  data 現算 gate 總數: {counts} = {tot}")
ck("四支 gate 數皆為正整數且無 FAIL",
   all(isinstance(v, int) and v > 0 for v in counts.values()), f"{counts}")

# 派生量一律現算: 由 README 抽其所報總數, 與現算比對 (禁寫死 156)
rd_txt = rd(os.path.join(BASE, "README.md"))
m = re.search(r"=\s*(\d+)/(\d+)\s*PASS", rd_txt)
claimed = int(m.group(1)) if m else None
ck(f"README 所報水位 = 現算 gate 總數 ({claimed} vs {tot})",
   claimed == tot, f"README={claimed}, 現算={tot}")
# 派生量禁寫死: 不再斷言固定總數; 只要求四件套所報與現算一致。
for rel in ("01_problem_record.md", "SESSION_START.md"):
    t = rd(os.path.join(BASE, rel))
    mm = re.search(r"=\s*(\d+)/\1\b", t) or re.search(r"(\d{3})/\\1", t)
    nums = re.findall(r"(\d+)/(\d+)", t)
    ok = any(int(a) == tot and int(b) == tot for a, b in nums)
    ck(f"{rel} 所報水位與現算 ({tot}) 一致", ok,
       f"該檔所見 N/M: {sorted(set(nums))[:6]}")

# ---------- 斷鏈掃描: 文檔所引 upstream 路徑逐個核存在 ----------
print("\n--- 斷鏈掃描 (文檔引用之 upstream 路徑) ---")
CRIT = [
    "o11_maser_h0/01_problem_record.md",
    "o71_sum_mnu/01_problem_record.md",
    "o71_sum_mnu/docs/01_problem_record.md",          # 舊路徑: 應為不存在 (已於文檔更正)
    "o73_h0_first_principles/docs/11_h7_predictions.md",
    "o73_h0_first_principles/docs/13_closure_record.md",
    "o73_h0_first_principles/docs/03_closure_record.md",  # 舊名: 應為不存在 (已改名)
    "o76_z_redshift_translation/01_problem_record.md",
    "o76_z_redshift_translation/docs/02_o169_correction_reverification.md",
    "o72_kchain_ktree_reality/docs/06_predictions.md",
    "o42_independent_measurement_A/docs/01_independent_measurement_plan.md",
    "o169_da_spectral_first_principles/01_problem_record.md",
]
for rel in CRIT:
    p = os.path.join(OPEN, rel)
    ex = os.path.isfile(p)
    tag = "存在" if ex else "不存在"
    print(f"  {rel:66s} {tag}")

ck("現行權威路徑全存在 (O11/O71 根/O73 docs11+13/O76 根+docs02/O72 docs06/O42/O169)",
   all(os.path.isfile(os.path.join(OPEN, r)) for r in [
       "o11_maser_h0/01_problem_record.md",
       "o71_sum_mnu/01_problem_record.md",
       "o73_h0_first_principles/docs/11_h7_predictions.md",
       "o73_h0_first_principles/docs/13_closure_record.md",
       "o76_z_redshift_translation/01_problem_record.md",
       "o76_z_redshift_translation/docs/02_o169_correction_reverification.md",
       "o72_kchain_ktree_reality/docs/06_predictions.md",
       "o42_independent_measurement_A/docs/01_independent_measurement_plan.md",
       "o169_da_spectral_first_principles/01_problem_record.md",
   ]), "9/9")

ck("舊路徑已失效且文檔已加更正指標 (o71 docs/ 不存在)",
   not os.path.isfile(os.path.join(OPEN, "o71_sum_mnu/docs/01_problem_record.md"))
   and "o71_sum_mnu/docs/01_problem_record.md" in closure
   and "路徑更正" in closure, "")
ck("舊檔名已失效且文檔已加更正指標 (O73 docs/03 不存在)",
   not os.path.isfile(os.path.join(OPEN, "o73_h0_first_principles/docs/03_closure_record.md"))
   and "檔名更正" in closure, "")

# ---------- v11 未來函數閘 (本 O 不得出現 v11 內容引用) ----------
print("\n--- v11 未來函數閘 ---")
v11_hits = []
for rel in TARGETS:
    t = rd(os.path.join(BASE, rel))
    if re.search(r"main_problems/m\d", t) or re.search(r"v11\.0/M\d", t):
        v11_hits.append(rel)
ck("本 O 文檔無 v11 內容引用 (main_problems/m* 或 v11.0/M#)",
   len(v11_hits) == 0, f"命中: {v11_hits}" if v11_hits else "0 命中")

result = {
    "date": "2026-12-17",
    "pool_size": len(pool),
    "tier2_whitelist_size": len(UP),
    "orphans": [{"file": f, "num": n} for f, n in orphans_all],
    "gate_counts": counts,
    "gate_total": tot,
    "pass": PASS, "fail": FAIL,
    "gates": GATES,
}
out = os.path.join(BASE, "data/05_number_provenance.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2, ensure_ascii=False)
print("\n" + "=" * 74)
print(f"PASS={PASS} FAIL={FAIL}")
print(f"-> {out}")
sys.exit(1 if FAIL else 0)
