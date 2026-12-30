#!/usr/bin/env python3
"""
O20-R: RE14 —— `a₀ = d + 1` 之偏移與取整規則
=============================================
第三輪已得 d = round(ℓ_A/ℓ_sync) = 7（r = ℓ_A/ℓ_sync = 6.8575）。
本支問：整條階梯 [8,15,22,29,36,43,50] 可否用同一 r 生成？「+1」係乜？

── 事前宣告 ──
ℓ_A ≡ π/θ_s，θ_s 由同一次 CAMB 現算（`get_derived_params()['thetastar']`）。
ℓ_sync = 44（= N_d，見 CR8）。
候選生成式族（全部試，事後不得增刪）：
   F1  ⌊k·r⌋ + c      c = 0..4
   F2  ⌈k·r⌉ + c      c = 0..4
   F3  round(k·r) + c c = 0..4
   F4  k·d + c        d = round(r)，c = 0..4
判準：整條 7 點全中才計 PASS（部分命中 = FAIL，唔准補位）。
再算：
   RW  窗條件：ladder 不變之 r 區間（由 ⌊k·r⌋ = 7k−1 對 k=1..7 反解）
   RU  ℓ_A 之不確定度 vs 窗邊距 ⟹ 刀刃程度（σ 單位）
   RF  失效模式：若 r 跌落窗下緣，第 7 峰預言值變乜
"""
import json
import math
import os

import numpy as np

O20_DIR = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
OUT = os.path.join(O20_DIR, "data")

HALF = 44                      # ℓ_sync = N_d
N_INT = [8, 15, 22, 29, 36, 43, 50]
DELTA = [21, 6, 1, 2, 4, 10, 16]
K = list(range(1, 8))

print("=" * 92)
print("O20-R: RE14 —— 整條階梯之生成式 ＋ ℓ_A 窗條件")
print("=" * 92)

# ── ℓ_A 現算 ──
import camb
pars = camb.CAMBparams()
pars.set_cosmology(H0=67.36, ombh2=0.02237, omch2=0.1200, tau=0.0544)
pars.InitPower.set_params(ns=0.9649, As=2.1e-9)
pars.set_for_lmax(2500)
res = camb.get_results(pars)
_der = res.get_derived_params()
TH100 = float(_der.get("thetastar", _der.get("theta")))
ELL_A = math.pi / (TH100 / 100.0)
R = ELL_A / HALF
print(f"\nCAMB thetastar = {TH100:.6f} ⟹ ℓ_A = π/θ_s = {ELL_A:.6f}")
print(f"r = ℓ_A/ℓ_sync = {R:.6f}")
print(f"k·r = {[round(k * R, 4) for k in K]}")
print(f"frac(k·r) = {[round(k * R - int(k * R), 4) for k in K]}")

# ── 生成式族全掃 ──
print("\n" + "-" * 92)
print("生成式族全掃（7 點全中才算）")
print("-" * 92)
D_STEP = int(round(R))
fams = {
    "F1 ⌊k·r⌋+c": lambda k, c: math.floor(k * R) + c,
    "F2 ⌈k·r⌉+c": lambda k, c: math.ceil(k * R) + c,
    "F3 round(k·r)+c": lambda k, c: int(round(k * R)) + c,
    "F4 k·d+c (d=round r)": lambda k, c: k * D_STEP + c,
}
hits = {}
for fname, f in fams.items():
    ok = []
    for c in range(5):
        pred = [f(k, c) for k in K]
        full = pred == N_INT
        ok.append((c, full, pred))
    hits[fname] = ok
    good = [c for c, full, _ in ok if full]
    print(f"  {fname:<20} 全中之 c = {good if good else '∅'}"
          + (f"  ⟹ 範例 pred = {[p for c, full, p in ok if full][0]}" if good else ""))

full_hits = {f: [c for c, full, _ in v if full] for f, v in hits.items()}
n_full = sum(len(v) for v in full_hits.values())
FC = [c for f, v in full_hits.items() if v for c in v]
print(f"\n  全中方案總數 = {n_full}（散落於 {len([f for f,v in full_hits.items() if v])} 個族，c ∈ {sorted(set(FC))}）")
print(f"  ⟹ 階梯**圖案**由 r 固定；餘下 dof = 加法常數 c（1 個整數），未由 r 導出")

# ── RW 窗條件 ──
print("\n" + "-" * 92)
print("RW. 窗條件 —— 階梯不變之 r 區間")
print("-" * 92)
# 要求 ⌊k·r⌋ = 7k − 1 對所有 k = 1..7（因為 n_int = 7k + 1 = ⌊k·r⌋ + 2）
# ⌊k·r⌋ = 7k−1 ⟺ 7k−1 ≤ k·r < 7k ⟺ 7 − 1/k ≤ r < 7
lo_strict = max(7 - 1.0 / k for k in K)      # k=7 ⟹ 48/7
print(f"  逐 k 條件：7 − 1/k ≤ r < 7 ⟹ 最緊者 k=7：r ≥ 48/7 = {48/7:.6f}")
print(f"  窗 = r ∈ [{48/7:.6f}, 7.0) ⟺ ℓ_A ∈ [{HALF * 48 / 7:.4f}, {HALF * 7:.1f})")
print(f"  現值 r = {R:.6f} ⟹ 距下緣 {R - 48/7:+.6f}（相對 {(R / (48 / 7) - 1) * 100:+.4f}%）")
print(f"  現值 ℓ_A = {ELL_A:.4f} ⟹ 距下緣 {ELL_A - HALF * 48 / 7:+.4f}")
print(f"  ⟹ 窗內 r 任取，7 點階梯**完全相同** ⟹ 階梯只檢窗，不檢點值")

# ── RU 刀刃程度 ──
print("\n" + "-" * 92)
print("RU. 刀刃程度 —— ℓ_A 之不確定度 vs 窗邊距")
print("-" * 92)
PLANCK_TH100, PLANCK_SIG = 1.04089, 0.00031     # Planck 2018 TT,TE,EE+lowE+lensing
sig_rel = PLANCK_SIG / PLANCK_TH100
sig_ell_A = ELL_A * sig_rel
margin = ELL_A - HALF * 48 / 7
print(f"  Planck 100θ = {PLANCK_TH100} ± {PLANCK_SIG}（相對 {100 * sig_rel:.3f}%）")
print(f"  ⟹ σ(ℓ_A) ≈ {sig_ell_A:.4f}；邊距 = {margin:+.4f}")
print(f"  ⟹ 邊距 / σ(ℓ_A) = {margin / sig_ell_A:+.2f}σ ⟹ **刀刃**（窗不確定）")
print(f"  另：窗上緣 ℓ_A < 308 ⟹ 現值距上緣 {308 - ELL_A:.2f} = {(308 - ELL_A) / sig_ell_A:.0f}σ（寬鬆）")

# ── RF 失效模式 ──
print("\n" + "-" * 92)
print("RF. 失效模式 —— 若 ℓ_A 跌落窗下緣，第 7 峰變乜")
print("-" * 92)
ELL_E = [HALF * n + 22 + d for n, d in zip(N_INT, DELTA)]
print(f"  現行（r ∈ 窗內）：n_int = {N_INT}，ℓ_E = {ELL_E}")
for name, r_test in (("ℓ_A = 301.70（略低於窗）", 301.70 / HALF), ("r = 7（窗上緣）", 7.0)):
    n_alt = [math.floor(k * r_test) + 2 for k in K]
    ell_alt = [HALF * n + 22 + d for n, d in zip(n_alt, DELTA)]
    print(f"  {name:<26} ⟹ n_int = {n_alt}；ℓ_E(7) = {ell_alt[-1]}（現行 2238，差 {ell_alt[-1] - 2238:+d}）")
print(f"  ⟹ **可證偽預言**：ℓ_A ∈ [301.714, 308)；若 ℓ_A < 301.714，第 7 峰應落 2194（非 2238）")

# ── RG 檢定可用性：k = 7 刀刃可否被現有數據裁決？ ──
print("\n" + "-" * 92)
print("RG. 檢定可用性 —— k=7 刀刃可否被現有 EE 數據裁決？")
print("-" * 92)
_esf = os.path.join(OUT, "ee_structural_formula.json")
pk = []
if os.path.exists(_esf):
    _d = json.load(open(_esf))
    pk = _d.get("planck_ee", {}).get("peaks", [])
print(f"  Planck EE 已偵測可靠峰（`data/ee_structural_formula.json`）= {pk}")
print(f"  ⟹ 峰數 = {len(pk)}；最高 ℓ = {max(pk) if pk else None}")
print(f"  第 7 峰（公 2238）之替代值 2194 距 44（= 一個 ℓ_sync 格）")
print(f"  ⟹ 若 Planck EE 只到 ℓ ≈ {max(pk) if pk else 'N/A'}，則 k=7 之刀刃**未被數據裁決**；")
print(f"     CAMB 之 k=7 由同一 ΛCDM 參數生成 ⟹ 循環，不可當獨立檢定 ⟹ 刀刃維持『未測』")

# ── 判詞 ──
print("\n" + "=" * 92)
print("判詞")
print("=" * 92)
ladder_from_r = [math.floor(k * R) for k in K] == [n - 2 for n in N_INT]
rr = {
    "RV1 階梯圖案 = ⌊k·r⌋（r 由 CAMB 現算）": ladder_from_r,
    "RV2 全中方案 ≥ 1（c 有解）": n_full >= 1,
    "RV3 窗條件存在（7−1/k ≤ r < 7）": (R >= 48 / 7) and (R < 7.0),
    "RV4 加法常數 c 未被 r 決定（c 有多於一解）": len(set(FC)) > 1 or n_full > 1,
    "RV5 k=7 刀刃（邊距 < 1σ）": margin / sig_ell_A < 1.0,
}
for k_, v in rr.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k_}")
print(f"""
判詞：整條階梯由 **r = ℓ_A/ℓ_sync** 生成 —— n_int(k) = ⌊k·r⌋ + c，c = 2（等價 ⌈k·r⌉ + 1）。
     ⟹ 7 個整數 → **1 個窗條件（r ∈ [48/7, 7)。** ＋ **1 個加法常數 dof（c = 2，未導出）**。
     ⟹ 窗內 r 任取階梯不變 ⟹ 階梯唔可能再細化 ℓ_A；唯一可證偽者係窗邊界。
     ⟹ k=7 邊距 = {margin:+.4f} = {margin / sig_ell_A:+.2f}σ ⟹ **刀刃**；失效模式：ℓ_E(7) = 2194。
     殘留：c = 2 之來源（RE14 主體）仍未導出；r 為觀測量 ⟹ 屬物理識別層，非結構必然。
""")

out = dict(kind="ladder_generating_form_window", thetastar=TH100, ell_A=round(ELL_A, 6),
           r=round(R, 6), k_r=[round(k * R, 6) for k in K],
           family_full_hits={f: v for f, v in full_hits.items()},
           n_full_solutions=n_full, c_values=sorted(set(FC)),
           window={"r_lo": round(48 / 7, 6), "r_hi": 7.0,
                   "ell_A_lo": round(HALF * 48 / 7, 4), "ell_A_hi": float(HALF * 7)},
           margin_ellA=round(margin, 4), sigma_ellA=round(sig_ell_A, 4),
           margin_sigma=round(margin / sig_ell_A, 2),
           ladder_current=N_INT, ell_E_current=ELL_E,
           failure_mode_ell_E7=2194, checks={k_: bool(v) for k_, v in rr.items()})
with open(os.path.join(OUT, "18_ladder_window.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("out -> data/18_ladder_window.json")