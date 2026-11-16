#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
P11 — O252 結論獨立重建驗證 (2026-10-18)
==========================================
按 cross-record-result-import-verification 三步:
  1. 按文檔重建 (唔調 O252 scripts — 只讀其已發表 data JSON 做比對)
  2. 約定審計 (單位/公式/校準點/自由度/null 假設)
  3. 容差由對方所報位數決定

驗證對象: O252 τ(v) v2 結論 (docs/01,03,07,10,13,14; data/07,12,15)

Part A 結構代數 (可由譜量獨立重算)
Part B 統計重建 (用 data/07 dip 表, 自己實作統計)
Part C null 敏感性 (核心審計: p=4.26e-7 對 null 假設嘅依賴)
"""
import json, math, os
import numpy as np
from math import comb, sqrt, pi, exp

O252 = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o252_los_obscuration_operator'
OUT = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/main_problems/p11_little_red_dots'

C_KMS = 299792.458
B, L5, N_gen, N_d, mu2 = 4, 11, 3, 44, 2
L4 = 7
C_INT = B/L5   # 干涉對比度 4/11
M4M0 = (1-C_INT)/(1+C_INT)  # 7/15

LOG = []
def ck(name, cond, detail=''):
    LOG.append({'name': name, 'pass': bool(cond), 'detail': detail})
    print(f"[{'PASS' if cond else 'FAIL'}] {name}  {detail}")

print("="*84)
print("P11/34 — O252 結論獨立重建驗證 (唔調 O252 scripts)")
print("="*84)

# ══════════════════════════════════════════════════════════════
# Part A — 結構代數
# ══════════════════════════════════════════════════════════════
print("\n## Part A — 結構代數 (由譜量獨立重算)")

hop_ladder = {0:1, 1:4, 2:8, 3:11, 4:12, 5:11, 6:8, 7:4, 8:1}
n_tot = sum(hop_ladder.values())
h_mean = sum(h*n for h,n in hop_ladder.items())/n_tot
print(f"A1  hop 階梯 Σ={n_tot}, ⟨hop⟩={h_mean}")
ck("A1 hop 階梯 Σ=60 ∧ ⟨hop⟩=4 (=B)", n_tot==60 and abs(h_mean-4)<1e-12, f"{n_tot}, {h_mean}")

sig3 = C_KMS*pi/(88*4**3)
print(f"A2  σ₃ = c·π/(88·4³) = {sig3:.9f} km/s  (O252 報 167.22758942727745)")
ck("A2 σ₃ 重現", abs(sig3-167.22758942727745) < 1e-8, f"{sig3:.9f}")

ratio_band = 1 + 8/n_tot
sig_window = sig3*ratio_band
print(f"A3  17/15 = 1+8/60 = {ratio_band:.10f}; σ_window = {sig_window:.6f}  (O252 報 189.52)")
ck("A3 17/15 ∧ σ_window 重現", abs(ratio_band-17/15)<1e-12 and abs(sig_window-189.525)<0.01,
   f"{ratio_band:.10f}, {sig_window:.4f}")

vmax = C_KMS/sqrt(2*pi)*44**(-1.5)
v_abs = vmax/sqrt(2)
print(f"A4  V_max = c/√(2π)·44^(-3/2) = {vmax:.6f} km/s  (O252 報 409.78)")
print(f"A5  v_abs = V_max/√2 = {v_abs:.9f}  (O252 報 289.759)")
ck("A4 V_max 重現 (4 位)", abs(vmax-409.78)<0.05, f"{vmax:.4f}")
ck("A5 v_abs 重現", abs(v_abs-289.759)<0.01, f"{v_abs:.6f}")

depth_max = 1-exp(-h_mean)
tau_eff = h_mean*M4M0
depth_med = 1-exp(-tau_eff)
print(f"A6  depth_max = 1−e^(−4) = {depth_max:.9f}  (O252 報 0.98168)")
print(f"A7  M₄/M₀ = {M4M0:.10f} (=7/15); τ_eff = 4×7/15 = {tau_eff:.6f}; depth = {depth_med:.6f} (O252 報 0.845)")
ck("A6 depth_max 重現", abs(depth_max-0.9816843611112658)<1e-12, f"{depth_max:.9f}")
ck("A7 τ_eff=28/15 ∧ depth 重現", abs(tau_eff-28/15)<1e-12 and abs(depth_med-0.8454)<0.001,
   f"{tau_eff:.6f}, {depth_med:.6f}")

win_lo, win_hi = v_abs-sig3, v_abs+sig3
print(f"A8  命中窗 ±σ₃ = [{win_lo:.2f}, {win_hi:.2f}]  (O252 用 [122.5,457.0])")
ck("A8 窗 [122.5,457.0] 重現", abs(win_lo-122.5)<0.1 and abs(win_hi-457.0)<0.1,
   f"[{win_lo:.3f},{win_hi:.3f}]")

# ══════════════════════════════════════════════════════════════
# Part B — 統計重建 (讀 O252 已發表 data/07 dip 表)
# ══════════════════════════════════════════════════════════════
print("\n## Part B — 統計重建 (data/07 dip 表, 自己實作)")

d7 = json.load(open(f"{O252}/data/07_full_sample_scan.json"))
res = d7['results']

# B1 去重 (每 src,line 取首現 = m grating; 與 O252 script 08 同規則)
seen, uniq = set(), []
for r in res:
    if not r['sig']: continue
    k = (r['src'], r['line'])
    if k in seen: continue
    seen.add(k); uniq.append(r)
print(f"B1  去重: {len(uniq)} 獨立 (源,線) 顯著 dip  (O252 報 12)")
ck("B1 去重數 = 12", len(uniq)==12, f"{len(uniq)}")

# B2 命中 (窗 ±σ₃; O252 hit_pred 用同一窗)
hits = [r for r in uniq if abs(r['dv']) >= win_lo and abs(r['dv']) <= win_hi]
print(f"B2  命中 {len(hits)}/{len(uniq)}  (O252 報 9/12)")
ck("B2 命中數 = 9/12", len(uniq)==12 and len(hits)==9, f"{len(hits)}/{len(uniq)}")

# B3 σ_dip 統計 (50 < σ < 300, 與 docs/07 N=13 同 filter)
sigs = [r['sig_dip'] for r in res if r['sig'] and 50 < r['sig_dip'] < 300]
sig_mean = sum(sigs)/len(sigs)
sigs_sorted = sorted(sigs)
sig_med = sigs_sorted[len(sigs_sorted)//2] if len(sigs_sorted)%2 else 0.5*(sigs_sorted[len(sigs_sorted)//2-1]+sigs_sorted[len(sigs_sorted)//2])
print(f"B3  σ_dip: N={len(sigs)}, mean={sig_mean:.4f}, median={sig_med:.4f}  (O252: N=13, 189.2886, 184.3778)")
ck("B3 σ mean/median 重現", abs(sig_mean-189.28861845031585)<0.01 and abs(sig_med-184.37776076491215)<0.01,
   f"N={len(sigs)}, {sig_mean:.4f}, {sig_med:.4f}")

# B4 depth 統計 (非 bound: |dv|<700 ∧ depth<1.2)
nb = [r for r in res if r['sig'] and abs(r['dv'])<700 and r['depth']<1.2]
deps = [r['depth'] for r in nb]
dmax = max(deps); dsorted = sorted(deps)
dmed = dsorted[len(dsorted)//2] if len(dsorted)%2 else 0.5*(dsorted[len(dsorted)//2-1]+dsorted[len(dsorted)//2])
print(f"B4  depth: N={len(deps)}, max={dmax:.4f}, median={dmed:.4f}  (O252: 0.945, 0.816)")
ck("B4 depth max/median 重現", abs(dmax-0.945)<0.01 and abs(dmed-0.816)<0.01,
   f"N={len(deps)}, {dmax:.4f}, {dmed:.4f}")

# B5 μ_hat (11 命中 dip = 全部顯著且 hit_pred, 含重複 grating; 用 |dv| — 方向未定)
sigma_meas = 71.62370374065448
hits_all = [r for r in res if r['sig'] and r['hit_pred']]
mu = sum(abs(r['dv']) for r in hits_all)/len(hits_all)
se = sigma_meas/sqrt(len(hits_all))
print(f"B5  μ_hat = {mu:.4f} ± {se:.4f} (n={len(hits_all)}, |dv| 平均)  (O252: 235.7293 ± 21.5954, n=11)")
ck("B5 μ_hat/SE 重現", abs(mu-235.72932836140612)<0.01 and abs(se-21.59535921848413)<0.01,
   f"{mu:.4f} ± {se:.4f}")

# ══════════════════════════════════════════════════════════════
# Part C — ★ null 敏感性 (核心審計)
# ══════════════════════════════════════════════════════════════
print("\n## Part C — ★ null 敏感性: p=4.26e-7 對搜尋範圍假設嘅依賴")

def binom_p_ge(n, k, p):
    return sum(comb(n,i)*(p**i)*((1-p)**(n-i)) for i in range(k, n+1))

n, k = 12, 9
win_width = 2*sig3     # 334.46
for label, half_range in [("±1500 (O252 用)", 1500.0),
                          ("±700 (實際 scan filter)", 700.0),
                          ("±500 (實測 dip 範圍)", 500.0),
                          ("±400 (實測 |dv| max, 剔 bound)", 400.0)]:
    p_single = win_width/(2*half_range)
    p_ge = binom_p_ge(n, k, p_single)
    print(f"  {label:32s}: p_single={p_single:.4f}, P(≥{k}/{n}) = {p_ge:.4g}")
    LOG.append({'name': f'C null {label}', 'pass': None, 'detail': f'p_single={p_single:.4f}, p_ge={p_ge:.4g}'})

# ★ C-empirical: 「命中窗」等價於「|dv| ≥ 122.5」?
# 用實際 dip |dv| 分佈: 窗覆蓋比例 = 由分佈直接決定
dv_abs = sorted(abs(r['dv']) for r in uniq)
print(f"\n  ★ 實測 12 獨立 dip |dv| = {[round(x,1) for x in dv_abs]}")
in_win = sum(1 for x in dv_abs if win_lo <= x <= win_hi)
print(f"  ★ |dv|∈[{win_lo:.1f},{win_hi:.1f}] 比例 = {in_win}/{len(dv_abs)}")
print(f"  ★ 關鍵: 命中窗 ≡ |dv|≥{win_lo:.1f} (實測 |dv| 全部 ≤ {dv_abs[-1]:.0f})")
print(f"  ★ ⟹ 9/12 完全由 |dv| 分佈決定, 唔含窗中心信息")

# empirical 對照: 任何窗中心 c∈[150,350] 相同寬度嘅命中數
for c in [180, 204.89, 235.7, 289.76]:
    lo, hi = c-sig3, c+sig3
    n_in = sum(1 for x in dv_abs if lo <= x <= hi)
    print(f"  窗中心 {c:7.2f}: [{lo:.0f},{hi:.0f}] → {n_in}/12 命中")
    LOG.append({'name': f'C empirical centre {c}', 'pass': None, 'detail': f'{n_in}/12'})

print("\n" + "="*84)
np_ok = sum(1 for x in LOG if x['pass'] is True)
print(f"結果: {np_ok} PASS (結構/統計重現) — null 敏感性另列")
print("="*84)

os.makedirs(f'{OUT}/data', exist_ok=True)
with open(f'{OUT}/data/34_o252_verification.json', 'w') as f:
    json.dump({'checks': LOG, 'struct': {
        'sig3': sig3, 'sig_window': sig_window, 'vmax': vmax, 'v_abs': v_abs,
        'depth_max': depth_max, 'tau_eff': tau_eff, 'depth_med': depth_med,
        'window': [win_lo, win_hi]},
        'stats': {'n_uniq': len(uniq), 'n_hits': len(hits), 'sig_mean': sig_mean,
                  'sig_med': sig_med, 'depth_max': dmax, 'depth_med': dmed,
                  'mu_hat': mu, 'se': se},
        'dv_abs': dv_abs}, f, indent=2, ensure_ascii=False)
print(f"Saved: {OUT}/data/34_o252_verification.json")