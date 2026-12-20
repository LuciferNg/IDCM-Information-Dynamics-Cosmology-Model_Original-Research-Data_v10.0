#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O77 — scripts/l3_doc_crosscheck.py  (L3 層)
=============================================
硬規則 (idcm-audit-verify §2):
  - 唯讀: 唔改任何 doc
  - 期望值【只可】來自 data/l2_independent_verify.json 之 DERIVE
  - 禁抄 docs 內數字 (等於自我確認)
  - anchor 取單一 code span 內部或純散文片段, 唔橫跨 ** 或 ` (§2.7.10)
  - anchor 尾段避開數字本身, 數字交由窗口抽

比較: |abs(got) − abs(want)| ≤ tol  (負值取絕對值比, 模板行為)
"""
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L2 = os.path.join(BASE, "data", "l2_independent_verify.json")
DOCS = os.path.join(BASE, "docs")

# 上標 → ASCII (§2.7.10 數字落地格式先正規化)
SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
def normalize(s):
    return s.translate(SUP).replace("−", "-").replace("–", "-")

def extract_numbers(text, anchor, span=120):
    """由 anchor 後 span 字元窗口抽【最左】數值。
    §2.7.10: 先正規化上標; 三種格式都要試, 但必須取【最左起點】者,
    同起點時科學記數優先。唔可以逐個 pattern search 全窗口 ——
    這樣 e-notation 會跳過更早嘅普通數字 (實測 6.062e-10 吃掉 21.171)。"""
    norm = normalize(text)
    a = normalize(anchor)
    idx = norm.find(a)
    if idx < 0:
        return None, "anchor 未命中"
    win = norm[idx + len(a): idx + len(a) + span]
    pats = [(0, r"(\d+(?:\.\d+)?)\s*[×x]\s*10\s*\^?\(?(-?\d+)\)?"),  # 科學 ×10ⁿ
            (1, r"(\d+(?:\.\d+)?)[eE]([+-]?\d+)"),                  # XeN
            (2, r"(-?\d+(?:\.\d+)?)")]                              # 純浮點
    best = None   # (start, prio, value)
    for prio, pat in pats:
        for m in re.finditer(pat, win):
            try:
                if len(m.groups()) == 2:
                    val = float(m.group(1)) * 10 ** int(m.group(2))
                else:
                    val = float(m.group(1))
            except (ValueError, IndexError):
                continue
            cand = (m.start(), prio, val)
            if best is None or cand[:2] < best[:2]:
                best = cand
            break   # 每個 pattern 只取自己最左命中
    return (best[2], None) if best else (None, "anchor 後無數值")

def read(p):
    try:
        return open(p, encoding="utf-8").read()
    except FileNotFoundError:
        return None

# ══════════════════════════════════════
# CLAIMS: (doc, anchor, l2_key, tol)
# ══════════════════════════════════════
CLAIMS = [
    # ── docs/07 §1-§3 現行權威 ──
    ("07_upstream_drift_and_recanonical.md",
     "Ω_b/Ω_m | 2/15 = 0.133333 | **", "dev_old_Ob_over_Om_2_15_pct", 0.01),
    ("07_upstream_drift_and_recanonical.md",
     "Ω_DM/Ω_b | 13/2 = 6.5 | **", "dev_old_ODM_over_Ob_13_2_pct", 0.01),
    ("07_upstream_drift_and_recanonical.md",
     "ε_φ⁵/8 (A_s) | 1.100707e-5 | **", "dev_rms_vs_fullspectrum_pct", 0.01),
    # ── docs/07 §2 循環 target 證據 ──
    ("07_upstream_drift_and_recanonical.md",
     "| Ω_b/Ω_m | 0.133281 | 0.157126 | **", "circular_gap_Ob_over_Om_pct", 0.01),
    ("07_upstream_drift_and_recanonical.md",
     "| Ω_DM/Ω_b | 6.502961 | 5.364327 | **", "circular_gap_ODM_over_Ob_pct", 0.01),
    # ── docs/07 §6 冷斑 ──
    ("07_upstream_drift_and_recanonical.md",
     "5ε_ring⁵/8·T = ", "coldspot_ering_muK", 0.001),
    ("07_upstream_drift_and_recanonical.md",
     "真觀測 134.2 μK → dev **", "dev_coldspot_eps_phi_pct", 0.01),
    # ── docs/02 降級表（現行值） ──
    ("02_occam_deep_dive.md",
     "3/19 = 0.157895, dev +", "dev_Ob_over_Om_pct", 0.002),
    ("02_occam_deep_dive.md",
     "16/3 = 5.333333, dev ", "dev_ODM_over_Ob_pct", 0.002),
    ("02_occam_deep_dive.md",
     "全譜 rms 4.0645e-5 → dev ", "dev_rms_vs_fullspectrum_pct", 0.01),
    ("02_occam_deep_dive.md",
     "0.054105, dev ", "dev_tau_pct", 0.002),
    # ── docs/04 降級表（Occam 計數） ──
    ("04_occam_count.md", "19/2 = ", "occam_idcm_strict", 0.01),
    ("04_occam_count.md", "19/5 = ", "occam_idcm_loose", 0.01),
    # ── docs/05 降級表 ──
    ("05_closure_record.md",
     "3/19 = 0.157895, dev +", "dev_Ob_over_Om_pct", 0.002),
    ("05_closure_record.md",
     "CMB 峰位 ℓ_m（O9, RMS ", "peak_rms_pct", 0.002),
]

l2 = json.load(open(L2))
D = l2["derive"]

print("=" * 96)
print("O77 L3 — 文檔交叉核對 (唯讀; 期望值只來自 L2)")
print("=" * 96)
print(f"{'Doc':<12} {'anchor':<36} {'L2 期望':>13} {'文檔值':>13} {'|Δ|':>9} 狀態")
print("-" * 96)

n_pass = n_fail = n_miss = 0
fails = []
for doc, anchor, key, tol in CLAIMS:
    txt = read(os.path.join(DOCS, doc))
    if txt is None:
        print(f"{doc:<12} ❌ 檔案缺失"); n_fail += 1
        fails.append((doc, anchor, "DOC-MISSING")); continue
    want = float(D[key])
    got, err = extract_numbers(txt, anchor)
    short = doc.split("_")[0]
    if got is None:
        n_miss += 1
        print(f"{short:<12} {anchor[:36]:<36} {want:>13.6g} {'∅':>13} {err:>9} ⚠️")
        fails.append((doc, anchor, err)); continue
    diff = abs(abs(got) - abs(want))
    ok = diff <= tol
    n_pass += ok; n_fail += (not ok)
    if not ok:
        fails.append((doc, anchor, f"|Δ| {diff:.4g} > tol {tol}"))
    print(f"{short:<12} {anchor[:36]:<36} {want:>13.6g} {got:>13.6g} {diff:>9.3g} "
          f"{'✅' if ok else '❌'}")

print("-" * 96)
print(f"L3: {n_pass}/{len(CLAIMS)} PASS ｜ FAIL {n_fail} ｜ anchor-miss {n_miss}")
if fails:
    print("\n未通過:")
    for f in fails:
        print(f"  - {f[0]} :: {f[1]} :: {f[2]}")

json.dump({"layer": "L3", "date": "2026-12-17", "n_claims": len(CLAIMS),
           "n_pass": n_pass, "n_fail": n_fail, "n_anchor_miss": n_miss,
           "fails": fails},
          open(os.path.join(BASE, "data", "l3_doc_crosscheck.json"), "w"),
          ensure_ascii=False, indent=2)
sys.exit(0 if (n_fail == 0 and n_miss == 0) else 1)
