#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O60 L3 — 文檔交叉核對（Doc Crosscheck）

鐵律:
  * 期望值**只可**來自 data/l2_independent_verify.json
  * **禁**由 doc 抄數字（等於自我確認）
  * 唯讀：唔改任何 doc
  * anchor 取「緊接數字之前」嘅穩定純文字片段

數字抽取：左起點優先、同起點時科學記數優先（避免 e-notation 吃掉較早數字）
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

with open(os.path.join(HERE, "data", "l2_independent_verify.json"), encoding="utf-8") as f:
    L2 = json.load(f)["derived"]

# ─────────────────── CLAIMS: (doc, anchor, key, tol, label) ───────────────────
CLAIMS = [
    # ── 01_problem_record.md ──
    ("01_problem_record.md", "τ = R_H/c = **", "tau_Gyr", 5e-4, "τ"),
    ("01_problem_record.md", "T_sync = 2πτ = **", "T_sync_Gyr", 5e-4, "T_sync"),
    ("01_problem_record.md", "合併質量比 ", "merger_ratio_LKH_over_MW", 5e-2, "質量比"),
    ("01_problem_record.md", "43.5 Gyr ≈ ", "orbit_over_tsync", 5e-2, "T_orbit/T_sync"),
    ("01_problem_record.md", "t_iso 14.48 偏差 ", "tiso_dev_vs_tau_pct", 5e-2, "t_iso 偏差%"),
    ("01_problem_record.md", "間隔/step = ", "gap1_over_step", 5e-2, "LKH→GSE 步數"),
    # ── SESSION_START.md ──
    ("SESSION_START.md", "43.5 Gyr ≈ ", "orbit_over_tsync", 5e-2, "T_orbit/T_sync"),
    ("SESSION_START.md", "χ²/dof ≈ ", "m31_chi2_per_dof_inner", 5e-2, "M31 內圈 χ²/dof"),
    ("SESSION_START.md", "質量比 ", "merger_ratio_LKH_over_MW", 5e-2, "質量比"),
    # ── docs/02_m31_rar_verification.md ──
    ("docs/02_m31_rar_verification.md", "| χ²/dof 內圈 (R≤20) | 0.19 | **",
     "m31_chi2_per_dof_inner", 5e-2, "χ²/dof best-fit"),
    ("docs/02_m31_rar_verification.md", "| V_IDCM(25 kpc) | 221 km/s | **", "m31_V25_kms", 5e-3, "V25"),
    ("docs/02_m31_rar_verification.md", "| V_IDCM(125 kpc) | 207 km/s | **", "m31_V125_kms", 5e-3, "V125"),
    ("docs/02_m31_rar_verification.md", "| IDCM 下跌 | 14 km/s (7%) | **14.5 km/s (",
     "m31_outer_drop_pct", 5e-2, "IDCM 跌幅%"),
    ("docs/02_m31_rar_verification.md", "`m31_obs_drop_pct` = ", "m31_obs_drop_pct", 5e-3, "觀測跌幅%"),
    # ── docs/03_merger_mass_ladder.md ──
    ("docs/03_merger_mass_ladder.md", "d=3: ", "M_d3_Msun", 5e-3, "M_d3"),
    ("docs/03_merger_mass_ladder.md", "d=4: ", "M_d4_Msun", 5e-3, "M_d4"),
    ("docs/03_merger_mass_ladder.md", "d=5: ", "M_d5_Msun", 5e-3, "M_d5"),
    ("docs/03_merger_mass_ladder.md", "| LKH/GSE M_tot | 1.47e10 | **", "LKH_Mtot_Msun", 5e-3, "LKH M_tot"),
    ("docs/03_merger_mass_ladder.md", "| Sgr M_tot | 1.18e10 | **", "Sgr_Mtot_Msun", 5e-3, "Sgr M_tot"),
    ("docs/03_merger_mass_ladder.md", "| LKH d 級 | 4.38 | **", "LKH_d_level", 5e-3, "LKH d 級"),
    ("docs/03_merger_mass_ladder.md", "`LKH_Mtot_Msun`=", "LKH_Mtot_Msun", 5e-3, "勘誤證據 M_tot"),
    ("docs/03_merger_mass_ladder.md", "`LKH_d_level`=", "LKH_d_level", 5e-3, "勘誤證據 d"),
    # ── docs/04_three_directions.md ──
    ("docs/04_three_directions.md", "| LKH | 12.3 | **7** | ", "T_n7_Gyr", 5e-3, "T_7"),
    ("docs/04_three_directions.md", "| GSE | 10.5 | **8** | ", "T_n8_Gyr", 5e-3, "T_8"),
    ("docs/04_three_directions.md", "| Sgr | 6.0 | **15** | ", "T_n15_Gyr", 5e-3, "T_15"),
    ("docs/04_three_directions.md", "| M31 合併 | 8.0 | 11 | ", "T_n11_Gyr", 5e-3, "T_11"),
    ("docs/04_three_directions.md", "**p ≈ ", "p_strong", 5e-2, "p_strong"),
    ("docs/04_three_directions.md", "| VPOS 法向量 vs M31 方向 | ", "vpos_vs_m31_deg", 5e-3, "VPOS vs M31"),
    ("docs/04_three_directions.md", "VPOS 平面 vs 銀河盤 | 傾角 ", "vpos_disk_tilt_deg", 5e-2, "VPOS 盤傾角"),
    ("docs/04_three_directions.md", "| M31 距 VPOS 平面 | ", "m31_off_vpos_deg", 5e-2, "M31 距 VPOS"),
    # ── README.md ──
    ("README.md", "τ = R_H/c = **", "tau_Gyr", 5e-4, "τ"),
    ("README.md", "T_sync = 2πτ = **", "T_sync_Gyr", 5e-4, "T_sync"),
    ("README.md", "T₇=", "T_n7_Gyr", 5e-3, "T_7"),
    ("README.md", "T₈=", "T_n8_Gyr", 5e-3, "T_8"),
    ("README.md", "T₁₅=", "T_n15_Gyr", 5e-3, "T_15"),
    ("README.md", "d=3 ", "M_d3_Msun", 5e-3, "M_d3"),
    ("README.md", "d=4 ", "M_d4_Msun", 5e-3, "M_d4"),
    ("README.md", "d=5 ", "M_d5_Msun", 5e-3, "M_d5"),
    ("README.md", "LKH M_tot = **", "LKH_Mtot_Msun", 5e-3, "LKH M_tot"),
    ("README.md", "d = **", "LKH_d_level", 5e-3, "LKH d"),
    ("README.md", "合併質量比 **", "merger_ratio_LKH_over_MW", 5e-2, "質量比"),
    ("README.md", "χ²/dof = **", "m31_chi2_per_dof_inner", 5e-2, "χ²/dof"),
    ("README.md", "43.5 Gyr（= ", "orbit_over_tsync", 5e-2, "T_orbit/T_sync"),
    # ── final_result.md ──
    ("final_result.md", "d=3/4/5 = ", "M_d3_Msun", 5e-3, "M_d3"),
    ("final_result.md", "1/29 = ", "f_star", 5e-3, "f_peak"),
    ("final_result.md", "LKH/GSE = ", "LKH_Mtot_Msun", 5e-3, "LKH M_tot"),
    ("final_result.md", "Sgr = ", "Sgr_Mtot_Msun", 5e-3, "Sgr M_tot"),
    ("final_result.md", "6e10 = ", "merger_ratio_LKH_over_MW", 5e-2, "質量比"),
    ("final_result.md", "T_sync = 2πτ = ", "T_sync_Gyr", 5e-4, "T_sync"),
    ("final_result.md", "LKH→n=7 (T=", "T_n7_Gyr", 5e-3, "T_7"),
    ("final_result.md", "GSE→n=8 (", "T_n8_Gyr", 5e-3, "T_8"),
    ("final_result.md", "Sgr→n=15 (", "T_n15_Gyr", 5e-3, "T_15"),
    ("final_result.md", "D³/GM) = ", "orbit_Gyr", 5e-3, "軌道週期"),
    ("final_result.md", "χ²/dof = ", "m31_chi2_per_dof_inner", 5e-2, "χ²/dof"),
    ("final_result.md", "d_obs = ", "null_real_mean_pct", 5e-3, "d_obs"),
    ("final_result.md", "d_med = ", "null_mean_pct", 5e-3, "d_med"),
    ("final_result.md", "q_obs = ", "null_percentile_pct", 5e-2, "q_obs"),
    ("final_result.md", "p = ", "p_strong", 5e-2, "p_strong"),
    ("final_result.md", "夾角 ", "vpos_vs_m31_deg", 5e-3, "VPOS vs M31"),
    ("final_result.md", "VPOS 平面 ", "m31_off_vpos_deg", 5e-3, "M31 距 VPOS"),
    ("final_result.md", "v_rel/v_esc = ", "lg_vrel_over_vesc", 5e-2, "v_rel/v_esc"),
]

# ─────────────────── 數字抽取器 ───────────────────
SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")
PATS = [
    (0, re.compile(r"(-?\d+(?:\.\d+)?)\s*[×x]\s*10\^?([+-]?\d+)")),   # 4.5×10^12
    (1, re.compile(r"(-?\d+(?:\.\d+)?)[eE]([+-]?\d+)")),                # 4.5e12
    (2, re.compile(r"(-?\d+(?:\.\d+)?)")),                              # 4.5
]

def first_number(text):
    """左起點優先；同起點時科學記數優先。"""
    t = text.translate(SUP)
    best = None
    for prio, pat in PATS:
        m = pat.search(t)
        if not m:
            continue
        start = m.start(1)
        if m.lastindex and m.lastindex >= 2 and prio in (0, 1):
            val = float(m.group(1)) * (10.0 ** int(m.group(2)))
        else:
            val = float(m.group(1))
        if best is None or (start, prio) < (best[0], best[1]):
            best = (start, prio, val)
    return None if best is None else best[2]

# ─────────────────── 執行 ───────────────────
rows, npass, nfail = [], 0, 0
print("=" * 78)
print("O60 L3 文檔交叉核對（期望值只來自 L2）")
print("=" * 78)
for doc, anchor, key, tol, label in CLAIMS:
    path = os.path.join(HERE, doc)
    if not os.path.exists(path):
        rows.append({"doc": doc, "label": label, "status": "DOC-MISSING"})
        nfail += 1
        print(f"❌ {doc} [{label}]: 檔案不存在")
        continue
    txt = open(path, encoding="utf-8").read()
    cnt = txt.count(anchor)
    if cnt == 0:
        rows.append({"doc": doc, "label": label, "status": "ANCHOR-MISS"})
        nfail += 1
        print(f"❌ {doc} [{label}]: anchor 未命中 {anchor!r}")
        continue
    pos = txt.index(anchor) + len(anchor)
    got = first_number(txt[pos:pos + 220])
    exp = L2[key]
    if got is None:
        rows.append({"doc": doc, "label": label, "status": "NO-NUMBER"})
        nfail += 1
        print(f"❌ {doc} [{label}]: anchor 後無數字")
        continue
    dev = abs(got - exp) / max(abs(exp), 1e-30)
    ok = dev <= tol
    npass += ok
    nfail += (not ok)
    rows.append({"doc": doc, "label": label, "anchor": anchor, "key": key,
                 "got": got, "exp": exp, "rel_dev": dev, "tol": tol,
                 "status": "PASS" if ok else "FAIL"})
    mark = "✅" if ok else "❌"
    extra = f" (anchor×{cnt})" if cnt > 1 else ""
    print(f"{mark} {doc.split('/')[-1]:34s} [{label:16s}] got={got:<12.6g} "
          f"exp={exp:<12.6g} dev={dev:.2e}{extra}")

total = npass + nfail
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
with open(os.path.join(HERE, "data", "l3_doc_crosscheck.json"), "w", encoding="utf-8") as f:
    json.dump({"n_pass": npass, "n_fail": nfail, "n_total": total, "rows": rows},
              f, ensure_ascii=False, indent=1)
print(f"\nL3 = {npass}/{total} PASS")
sys.exit(0 if nfail == 0 else 1)
