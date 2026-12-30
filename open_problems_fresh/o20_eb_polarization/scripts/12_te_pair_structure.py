#!/usr/bin/env python3
"""
O20-L: TE 成對結構（RE1）＋ 第 6 對間距 323 之機制（RE2）
=========================================================
假設 HP1（RE1）：TE 極值坐落於 EE 階梯兩側 ±44·L₄/4 = ±77
    ⟹ 對內間距應 = 44·L₄/2 = 154 = (EE 階梯步長 44·L₄) / 2
    結構理由：緊耦合極限 E ∝ 速度四極矩 ∝ sin(θ)，T ∝ 密度 ∝ cos(θ)
              ⟹ C_ℓ^TE ∝ sin(2θ) ⟹ 頻率加倍 ⟹ 極值間距 = EE 步長之半

假設 HP2（RE2）：第 6 對「間距 323」係偵測器門檻漏掉 ℓ≈2161 之弱極值
    ⟹ 若存在該極值，323 應分裂為 ≈154 + ≈169（兩段各自正常）

判據：全部用 CAMB raw（unlensed）TE，零參數；唔做任何擬合。
"""
import json
import os

import numpy as np
from scipy.signal import find_peaks

O20_DIR = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
OUT_DIR = os.path.join(O20_DIR, "data")
os.makedirs(OUT_DIR, exist_ok=True)

# ── IDCM 常數 ──
Nd = 44          # ℓ_sync = 2N_d
L4 = 7           # Lucas L₄
STEP_EE = Nd * L4            # 308 = EE 整數階梯步長（44·L₄）
HALF_PAIR = STEP_EE // 2     # 154 = 44·L₄/2（對內間距）
OFFSET = STEP_EE // 4        # 77  = 44·L₄/4（TE 極值離 EE 峰之偏移）

# canon（data/09_canonical_state.json）
ELL_E = np.array([395, 688, 991, 1300, 1610, 1924, 2238])

print("=" * 88)
print("O20-L: TE 成對結構（RE1）＋ 第 6 對 323 機制（RE2）")
print("=" * 88)
print(f"\n常數: ℓ_sync = {Nd}, L₄ = {L4} ⟹ EE 步長 44·L₄ = {STEP_EE}")
print(f"      對內間距 44·L₄/2 = {HALF_PAIR} ；TE 偏移 44·L₄/4 = {OFFSET}")

# ══════════════════════════════════════════════
# 1. CAMB raw TE
# ══════════════════════════════════════════════
import camb

pars = camb.CAMBparams()
pars.set_cosmology(H0=67.36, ombh2=0.02237, omch2=0.1200, tau=0.0544)
pars.InitPower.set_params(ns=0.9649, As=2.1e-9)
pars.set_for_lmax(2500)

results = camb.get_results(pars)
raw = results.get_cmb_power_spectra(raw_cl=True)

lmax = 2500
ell = np.arange(lmax + 1)
raw_te_cl = raw['unlensed_scalar'][:lmax + 1, 3]
raw_te_dl = raw_te_cl * ell * (ell + 1) / (2 * np.pi) * 1e12   # K² → μK²

print(f"\nraw TE D_ℓ 範圍 [100,2400]: [{raw_te_dl[100:2400].min():.4f}, {raw_te_dl[100:2400].max():.4f}] μK²")

# ══════════════════════════════════════════════
# 2. 全極值提取（正負皆取，零高度門檻）
# ══════════════════════════════════════════════
print("\n" + "-" * 88)
print("1. TE 全極值（max + min，σ=1 平滑，distance=20，無高度門檻）")
print("-" * 88)

ext_idx = []   # (ℓ, signed value, kind)
for kind, v in (("max", raw_te_dl), ("min", -raw_te_dl)):
    p, _ = find_peaks(v, distance=20)
    for i in p:
        if 100 <= ell[i] <= 2450:
            ext_idx.append((int(ell[i]), float(raw_te_dl[i]), kind))
ext_idx.sort()

print(f"{'#':>3} {'ℓ':>6} {'D_TE(μK²)':>12} {'|D|':>10} {'型':>4}")
print("-" * 88)
for n, (l, v, k) in enumerate(ext_idx, 1):
    print(f"{n:>3} {l:>6} {v:>12.4f} {abs(v):>10.4f} {k:>4}")

l_ext = np.array([e[0] for e in ext_idx])
amp_ext = np.array([abs(e[1]) for e in ext_idx])

# ── 相鄰間距（聲學帶 300–1800）──
print("\n" + "-" * 88)
print("2. 相鄰極值間距（聲學帶 300 ≤ ℓ ≤ 1800）")
print("-" * 88)
sp = np.diff(l_ext)
mask = (l_ext[:-1] >= 300) & (l_ext[1:] <= 1800)
sp_a = sp[mask]
print(f"間距序列: {[int(x) for x in sp_a]}")
print(f"n = {len(sp_a)}, 平均 = {sp_a.mean():.2f}, 標準差 = {sp_a.std(ddof=1):.2f}, "
      f"中位 = {np.median(sp_a):.0f}")
print(f"44·L₄/2 = {HALF_PAIR} ⟹ 平均偏離 {sp_a.mean() - HALF_PAIR:+.2f} "
      f"({100 * (sp_a.mean() - HALF_PAIR) / HALF_PAIR:+.2f}%)")
# 同型（max→max）間距
same_kind = [ext_idx[i + 2][0] - ext_idx[i][0] for i in range(len(ext_idx) - 2)
             if ext_idx[i][2] == ext_idx[i + 2][2] and 300 <= ext_idx[i][0] and ext_idx[i + 2][0] <= 1800]
print(f"同型（max→max / min→min）間距: {same_kind}")
print(f"  平均 = {np.mean(same_kind):.2f} vs 44·L₄ = {STEP_EE} "
      f"⟹ 偏離 {np.mean(same_kind) - STEP_EE:+.2f} "
      f"({100 * (np.mean(same_kind) - STEP_EE) / STEP_EE:+.2f}%)")

# ══════════════════════════════════════════════
# 3. HP1: TE 極值 = ℓ_E(k) ± 77
# ══════════════════════════════════════════════
print("\n" + "-" * 88)
print(f"3. HP1（RE1）: TE 極值 = ℓ_E(k) ± 44·L₄/4 = ℓ_E(k) ± {OFFSET}")
print("-" * 88)

hp1 = []
print(f"{'k':>3} {'ℓ_E':>6} {'−77 預':>8} {'最近極值':>9} {'dev':>6} {'+77 預':>8} {'最近極值':>9} {'dev':>6}")
print("-" * 88)
for k, lE in enumerate(ELL_E, 1):
    lo_t, hi_t = lE - OFFSET, lE + OFFSET
    lo_a = int(l_ext[np.argmin(np.abs(l_ext - lo_t))])
    hi_a = int(l_ext[np.argmin(np.abs(l_ext - hi_t))])
    d_lo, d_hi = lo_a - lo_t, hi_a - hi_t
    hp1.append(dict(k=k, ell_E=int(lE), pred_lo=int(lo_t), act_lo=lo_a, dev_lo=int(d_lo),
                    pred_hi=int(hi_t), act_hi=hi_a, dev_hi=int(d_hi)))
    print(f"{k:>3} {lE:>6} {lo_t:>8} {lo_a:>9} {d_lo:>+6} {hi_t:>8} {hi_a:>9} {d_hi:>+6}")

devs = np.array([abs(x['dev_lo']) for x in hp1] + [abs(x['dev_hi']) for x in hp1])
print(f"\n|dev| 全部 14 點: max = {devs.max()}, mean = {devs.mean():.2f}, "
      f"≤10 者 = {(devs <= 10).sum()}/14, ≤16 者 = {(devs <= 16).sum()}/14")
print(f"相對偏差 max = {100 * devs.max() / OFFSET:.1f}% of 偏移量 {OFFSET}")

# ══════════════════════════════════════════════
# 4. HP2: 第 6 對 323 之機制
# ══════════════════════════════════════════════
print("\n" + "-" * 88)
print("4. HP2（RE2）: 第 6 對 1996→2319（Δ=323）之間是否有被漏掉嘅弱極值？")
print("-" * 88)

win = slice(2000, 2320)
loc = ell[win][np.argmax(raw_te_dl[win])]
# 在 2020–2300 內找所有局部極值（含極弱）
seg = raw_te_dl[2020:2310]
pk_max, _ = find_peaks(seg, distance=25)
pk_min, _ = find_peaks(-seg, distance=25)
cands = sorted([(2020 + int(i), float(seg[i]), "max") for i in pk_max] +
               [(2020 + int(i), float(seg[i]), "min") for i in pk_min])
print("2020–2310 內全部局部極值（無門檻）:")
for l, v, k in cands:
    print(f"   ℓ = {l:>5}  D_TE = {v:>+10.4f}  |D| = {abs(v):>9.4f}  {k}")

# 對照：前 5 對之極值 |D| 量級（判斷 2161 附近是否「弱到被門檻濾走」）
print("\n各對極值 |D|（前 5 對 vs 第 6 對區段）:")
for k in range(1, 6):
    lE = ELL_E[k - 1]
    for s in (-1, +1):
        t = lE + s * OFFSET
        a = int(l_ext[np.argmin(np.abs(l_ext - t))])
        print(f"   k={k} 目標 {int(t):>5} → 極值 {a:>5}  |D| = {abs(raw_te_dl[a]):>8.4f} μK²")

# 檢查 2161 附近
t2161 = int(ELL_E[5] + OFFSET)   # 1924+77 = 2001 ；再下一個 2238-77 = 2161
print(f"\n候選漏峰位置 ℓ_E(7) − 77 = {int(ELL_E[6] - OFFSET)} ；ℓ_E(6) + 77 = {int(ELL_E[5] + OFFSET)}")
for t in (int(ELL_E[6] - OFFSET),):
    a = int(l_ext[np.argmin(np.abs(l_ext - t))])
    print(f"   最近極值 = {a}（偏 {a - t:+d}），|D| = {abs(raw_te_dl[a]):.4f} μK²")
    print(f"   ⟹ 323 = {a} − {int(ELL_E[5] + OFFSET)} ??? 實測 2319 − 1996 = 323")

sp6 = int(l_ext[np.argmin(np.abs(l_ext - (ELL_E[6] - OFFSET)))]) - int(l_ext[np.argmin(np.abs(l_ext - (ELL_E[5] + OFFSET)))])
print(f"\n第 6 對分裂後兩段: 1996 → {int(l_ext[np.argmin(np.abs(l_ext - (ELL_E[6] - OFFSET)))])} → 2319")

# ══════════════════════════════════════════════
# 5. 判詞
# ══════════════════════════════════════════════
print("\n" + "=" * 88)
print("5. 判詞")
print("=" * 88)

# TP = TE-pair 判據（雙字母內部碼）
tp = {}
tp["TP1"] = bool(devs.max() <= 16)
tp["TP2"] = bool(abs(sp_a.mean() - HALF_PAIR) / HALF_PAIR <= 0.03)
tp["TP3"] = bool(abs(np.mean(same_kind) - STEP_EE) / STEP_EE <= 0.03)
for k, v in tp.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k}")

print(f"\nRE1 判: HP1（±{OFFSET} = 44·L₄/4）|dev| max = {devs.max()} vs 偏移量 {OFFSET} "
      f"⟹ {'結構成立（零參數）' if tp['TP1'] else '唔成立'}")
print(f"RE2 判: 第 6 對是否分裂為兩段 ≈{HALF_PAIR}/{HALF_PAIR+15}？")

out = dict(
    kind="te_pair_structure",
    constants=dict(Nd=Nd, L4=L4, step_ee=STEP_EE, half_pair=HALF_PAIR, offset=OFFSET),
    ell_E=[int(x) for x in ELL_E],
    te_extrema=[dict(ell=int(l), d_te_muK2=round(v, 6), kind=k) for l, v, k in ext_idx],
    spacings_acoustic=[int(x) for x in sp_a],
    spacing_mean=round(float(sp_a.mean()), 4),
    same_kind_spacings=[int(x) for x in same_kind],
    same_kind_mean=round(float(np.mean(same_kind)), 4),
    hp1=hp1,
    hp1_absdev_max=int(devs.max()),
    hp1_absdev_mean=round(float(devs.mean()), 4),
    hp2_window_2020_2310=[dict(ell=int(l), d_te=round(v, 6), kind=k) for l, v, k in cands],
    checks={k: bool(v) for k, v in tp.items()},
)
with open(os.path.join(OUT_DIR, "12_te_pair_structure.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print(f"\nout -> data/12_te_pair_structure.json")