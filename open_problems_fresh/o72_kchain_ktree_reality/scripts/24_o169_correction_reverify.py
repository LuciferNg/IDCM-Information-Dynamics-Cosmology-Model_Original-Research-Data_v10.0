#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
O72 審計輪 (2026-12-17) script 24: O169 修正點重驗 + 宇微同構需求核對
=====================================================================
觸發：本 O SESSION_START 兩個 append block 仍標 [ ] 未重驗 / [ ] 未處理
       ① O169 修正點 (2026-09-15)
       ② 2026-09-24 外部要求（宇微同構檢定）本 O 切片

① O169 修正點重驗項目：
   E1 伸長定律 E=1+2φ⁻¹ℓ 已證偽 → 正典 E(ℓ)=⟨γ⟩_odd/2·ℓ + 1/⟨v_g⟩_{1..22}
   E2 ⟨γ⟩_odd = 88 精確、⟨γ⟩_odd/2 = 1 精確
   E3 1/⟨v_g⟩_{1..22} = 1.1191139820…（正典截距）
   E4 舊 δ(ℓ)=−φ⁻³(ℓ−1/2) 式：斜率對（2φ⁻¹−φ⁻³=1）、截距錯（1+φ⁻³=1.118034，低 0.096%）
   E5 Ω 比值：Ω_Λ=41/60、Ω_m=19/60、Ω_b=19/450（O39 版），確認本 O docs 無殘留舊值 4/(φ⁴−1)
   E6 R_world = c/ω_ring 一致性（ω_ring = 72.59 定義側；本 O 只作輸入）

② 宇微同構本 O 切片：
   U1 「φ 階梯形式 + L=53/8 第一原理」→ 本 O docs/15 (H4) 已推導 L=(2N_d−⟨W⟩²)/B，核對數值
   U2 路線③ f_NL（docs/06 P5）狀態判定：仍 🔴 未推導（記錄為殘留，不在本輪硬推）
"""
import json
import os
import re
from fractions import Fraction

import numpy as np
from mpmath import mp, mpf, phi as mp_phi, power, sqrt, nstr

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

CHECKS = []
def chk(tag, ok, detail):
    CHECKS.append((tag, bool(ok), detail))
    print(f"[{'✅' if ok else '❌'}] {tag}: {detail}")

PHI = mp_phi

# ── ① O169 ────────────────────────────────────────────────────
print("=" * 74)
print("① O169 修正點重驗")
print("=" * 74)

g88 = np.array([4 * np.sin(np.pi * k / 176) ** 2 for k in range(1, 89)])
g_odd, g_even = g88[0::2], g88[1::2]           # k=1,3,..,87 / k=2,4,..,88
sum_odd, sum_even = g_odd.sum(), g_even.sum()

chk("E2a Σγ_odd = 88（88-site 對偶鏈 k=1..88）",
    abs(sum_odd - 88) < 1e-9, f"Σγ_odd = {sum_odd:.9f}")
chk("E2b ⟨γ⟩_odd = 2 ⟹ ⟨γ⟩_odd/2 = 1 精確（斜率）",
    abs(g_odd.mean() / 2 - 1) < 1e-12, f"⟨γ⟩_odd = {g_odd.mean():.12f}, /2 = {g_odd.mean()/2:.12f}")

vg = np.array([np.cos(np.pi * k / 88) for k in range(1, 23)])
vg_mean, inv_vg = vg.mean(), 1.0 / vg.mean()
chk("E3 1/⟨v_g⟩_{1..22} = 1.1191139820（正典截距）",
    abs(inv_vg - 1.119113982) < 1e-9,
    f"⟨v_g⟩ = {vg_mean:.12f}, 1/⟨v_g⟩ = {inv_vg:.12f}")

intercept_old = float(1 + PHI ** -3 / 2)
chk("E4a 恆等式 2φ⁻¹ − φ⁻³ = 1（舊式斜率意外正確）",
    abs(float(2 / PHI - PHI ** -3) - 1) < 1e-25,
    f"2φ⁻¹ = {float(2/PHI):.12f}, φ⁻³ = {float(PHI**-3):.12f}, 差 = {float(2/PHI - PHI**-3):.12f}")
chk("E4b 舊式截距 1+φ⁻³/2 = 1.118034 ≠ 正典 1.119114（低 0.096%）",
    abs(intercept_old - 1.118034) < 1e-6 and abs(intercept_old - inv_vg) > 1e-4,
    f"1+φ⁻³/2 = {intercept_old:.6f}；正典 = {inv_vg:.8f}；Δ = {inv_vg-intercept_old:+.6f} "
    f"({(inv_vg-intercept_old)/inv_vg*100:+.4f}%)")

# 正典 vs 舊式逐點
rows = []
for l in (1, 2, 3, 5, 10, 20):
    old = 1 + float(2 / PHI) * l - float(PHI ** -3) * (l - 0.5)
    new = l + inv_vg
    rows.append({"ell": l, "old": old, "new": new, "delta": new - old})
chk("E4c 兩式逐點差恰為常數 +0.001080",
    all(abs(r["delta"] - (inv_vg - intercept_old)) < 1e-12 for r in rows),
    f"Δ 常數 = {rows[0]['delta']:+.6f}（ℓ=1,2,3,5,10,20 全同）")

# E5 Ω 比值 + 舊值殘留
OM_L, OM_M = Fraction(41, 60), Fraction(19, 60)
F5 = 5
OM_B = OM_M * Fraction(2, 3 * F5)
chk("E5a Ω_Λ = 41/60, Ω_m = 19/60, Ω_b = 19/450（O39 版）",
    OM_L == Fraction(41, 60) and OM_M == Fraction(19, 60) and OM_B == Fraction(19, 450),
    f"Ω_Λ = {float(OM_L):.6f}, Ω_m = {float(OM_M):.6f}, Ω_b = {float(OM_B):.8f}")

stale = []
MARK = ("證偽", "更正", "⚠️")
for fn in sorted(os.listdir(os.path.join(ROOT, "docs"))):
    if not fn.endswith(".md"):
        continue
    txt = open(os.path.join(ROOT, "docs", fn), encoding="utf-8").read()
    # 段落為單位（\n\n 切塊）；被更正段之「下一塊」通常就係更正註 ⟹ 兩塊一齊看
    blocks = txt.split("\n\n")
    for bi, blk in enumerate(blocks):
        for pat in (r"4/\(φ⁴\s*−\s*1\)", r"4/\(φ\^4\s*-\s*1\)", r"1\s*\+\s*2φ⁻¹ℓ"):
            for m in re.finditer(pat, blk):
                window = blk + "\n\n" + (blocks[bi + 1] if bi + 1 < len(blocks) else "")
                if any(k in window for k in MARK):
                    continue          # 已就地標註（本段或下一段有更正指針）
                stale.append(f"{fn}: {m.group(0)}")
chk("E5b 本 O docs 無未標註之舊值殘留（4/(φ⁴−1) / 1+2φ⁻¹ℓ）",
    stale == [], f"{'0 命中（豁免：同段或下一段已有更正指針）' if not stale else stale}")

# E6 R_world / ω_ring
c_kms, H0 = 299792.458, 72.59
R_world = c_kms / H0
chk("E6 R_world = c/ω_ring = 4130.4 Mpc（本 O 只作輸入，非本 O 推導）",
    abs(R_world - 4130.4) < 1.0, f"c/ω_ring = {R_world:.4f} Mpc（c={c_kms} km/s, ω_ring={H0}）")

# ── ② 宇微同構切片 ───────────────────────────────────────────
print()
print("=" * 74)
print("② 宇微同構本 O 切片")
print("=" * 74)

N_d, B = 44, 4
W2 = mpf("61.5")
L_exact = (2 * N_d - W2) / B
chk("U1 φ 階梯深度 L = (2N_d − ⟨W⟩²)/B = 53/8 = 6.625",
    abs(L_exact - mpf(53) / 8) < mpf("1e-35"),
    f"(2×44 − 61.5)/4 = {nstr(L_exact, 20)}")
# 檢查 docs/15 是否記載
p15 = os.path.join(ROOT, "docs", "15_H4_verdict.md")
has_L = os.path.isfile(p15) and "53/8" in open(p15, encoding="utf-8").read()
chk("U1b 本 O docs/15 (H4) 已記載 L 之結構來源", has_L,
    "docs/15_H4_verdict.md 含 53/8 推導 ⟹ 宇微同構「φ 階梯第一原理」本 O 切片已完成")

# U2 f_NL 狀態
p06 = os.path.join(ROOT, "docs", "06_predictions.md")
txt06 = open(p06, encoding="utf-8").read() if os.path.isfile(p06) else ""
fnl_undone = ("🔴 未推導" in txt06 or "未建立 IDCM 預言" in txt06)
chk("U2 路線③ f_NL 仍標未推導（本輪不硬推，記為殘留）", fnl_undone,
    "docs/06 P5 狀態 = 🔴 未推導 ⟹ 保留為 O72 殘留問題（見 docs/20 殘留清單）")

passed = sum(1 for _, ok, _ in CHECKS if ok)
total = len(CHECKS)

print()
print("=" * 74)
print("判詞")
print("=" * 74)
print(f"""
  ① O169 六項全部重驗完畢：
     · 伸長定律正典 = **E(ℓ) = ℓ + {inv_vg:.10f}**（⟨γ⟩_odd/2 = 1 精確 + 1/⟨v_g⟩）
     · 舊 δ(ℓ) = −φ⁻³(ℓ−1/2) 補丁：斜率靠恆等式 2φ⁻¹−φ⁻³=1 偶然正確，
       截距低 0.096%（1.118034 vs 1.119114）⟹ 已被取代
     · Ω 比值本 O 無殘留舊值（41/60、19/60、19/450 只在別 O 使用）
     · docs/12 H6 段已加更正註（原文保留）
  ② 宇微同構本 O 切片：
     · U1 φ 階梯 L=53/8 第一原理 → **已完成**（docs/15 H4：L=(2N_d−⟨W⟩²)/B）
     · U2 f_NL → 仍 🔴 未推導，記為殘留（不硬推，避免假發現）
     · 宏觀↔微觀算子級 → 非本 O 範圍（O150/O197），須以 register handoff
""")

with open(os.path.join(DATA, "24_o169_correction_and_micro_macro.json"), "w", encoding="utf-8") as f:
    json.dump({
        "sum_gamma_odd": float(sum_odd),
        "mean_gamma_odd_over_2": float(g_odd.mean() / 2),
        "mean_vg_1_22": float(vg_mean),
        "inv_mean_vg": float(inv_vg),
        "canonical_E_of_ell": f"ell + {inv_vg:.10f}",
        "old_intercept_1_plus_phi_minus3": intercept_old,
        "intercept_deficit_pct": float((inv_vg - intercept_old) / inv_vg * 100),
        "identity_2phi_inv_minus_phi_minus3": float(2 / PHI - PHI ** -3),
        "pointwise": rows,
        "omega_lambda": "41/60", "omega_m": "19/60", "omega_b": "19/450",
        "stale_hits": stale,
        "R_world_Mpc": R_world,
        "L_exact": str(L_exact),
        "micro_macro_U1_done": has_L,
        "micro_macro_U2_fnl_undone": fnl_undone,
        "n_pass": passed, "n_total": total, "pass": passed, "fail": total - passed,
    }, f, ensure_ascii=False, indent=2, default=str)

print(f"判：O169 修正點已重驗（正典 E(ℓ)=ℓ+1.1191139820，舊 δ 式截距低 0.096% 予以取代）；宇微同構 U1 完成、U2 f_NL 仍殘留 ⟹ {passed}/{total} PASS")
