#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O11 scripts/15 — 平滑角 14.5669° 結構來源攻堅 (register: O11/rms-smoothing-angle)
================================================================================
register 條件 (2026-10-24):
  「若可推導平滑角 (88-site/N_d/φ 生成) 則 P4 §1.1 復活; 否則 P4 振幅聲明永久
    降為『14.57° 平滑 RMS』約定」

本腳本:
 A. 精確 θ* (RMS_smoothed = ε⁵/8 所需 FWHM), 用 Planck PR3 TT-full 實讀 + bisection
 B. 結構 ℓ 掃描 (ℓ = 180/θ 慣例, P4 docs/03): 全部 ℓ 1..44 之偏差排名
 C. 結構表達式掃描 (88-site/N_d/φ/γ/F/L/δ_m 生成): 命中率 vs 偶然期望
 D. 觀測/管道角對照 (4.17° R8, 2.670063° δ_m, 5.3402° 2δ_m, 26.09°, 19.47° …)
 E. 判決: 有無「機制級」來源 (vs 數值巧合)
決定性: 實讀頻譜 + bisection 1e-9, 無隨機
"""
import math
import numpy as np

TT = ("/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/"
      "open_problems_fresh/o171_a5_partition_theory/data/planck/"
      "COM_PowerSpect_CMB-TT-full_R3.01.txt")

d = np.loadtxt(TT)
ell, Dl = d[:, 0], d[:, 1]
Tcmb = 2.7255e6
Cl = Dl * 2 * np.pi / (ell * (ell + 1))
m = (ell >= 2) & (ell <= 2507)
l, C = ell[m], Cl[m]

phi = (1 + 5**0.5) / 2
phi_inv = 1 / phi
eps = phi_inv / 4                      # 0.1545084972 (P4/O83 用)
target = eps**5 / 8                    # ε⁵/8 = 1.100707e-5
target_uK = target * Tcmb

def rms_sm(deg):
    sig = math.radians(deg) / math.sqrt(8 * math.log(2))
    bl2 = np.exp(-l * (l + 1) * sig**2)
    v = np.sum((2 * l + 1) * C * bl2) / (4 * np.pi)
    return math.sqrt(v)

def dev(deg):
    return (rms_sm(deg) / Tcmb - target) / target * 100.0

print("=" * 84)
print("O11/15 — 平滑角結構來源攻堅")
print("=" * 84)
print(f"\nε = φ⁻¹/4 = {eps:.10f}")
print(f"ε⁵/8 = {target:.6e} = {target_uK:.4f} μK")
print(f"全天空 RMS (ℓ=2..2507) = {math.sqrt(np.sum((2*l+1)*C)/(4*np.pi)):.4f} μK")

# ---------- A. 精確 θ* ----------
lo, hi = 5.0, 40.0
for _ in range(200):
    mid = (lo + hi) / 2
    if rms_sm(mid) > target_uK:
        lo = mid
    else:
        hi = mid
theta_star = (lo + hi) / 2
print("\n[A] 精確 θ*")
print(f"  θ* (RMS = ε⁵/8) = {theta_star:.6f}°   (P4/O83: 14.5669°)")
print(f"  RMS(θ*) = {rms_sm(theta_star):.4f} μK, dev {dev(theta_star):.2e}%")
print(f"  對應 ℓ = 180/θ = {180/theta_star:.4f}  (P4 慣例 ℓ=π/θ)")

# ---------- B. 結構 ℓ 掃描 ----------
print("\n[B] 結構 ℓ 掃描 (θ = 180/ℓ, P4 docs/03 慣例)")
print(f"\n{'ℓ':>4} {'θ(deg)':>9} {'RMS(μK)':>9} {'dev%':>8}")
rows = []
for L in range(1, 45):
    th = 180.0 / L
    r = rms_sm(th)
    dv = dev(th)
    rows.append((L, th, r, dv))
best = sorted(rows, key=lambda x: abs(x[3]))
for L, th, r, dv in rows:
    if L <= 20 or L in (22, 33, 44):
        mark = " ★" if (L, th, r, dv) == best[0] else ""
        print(f"{L:>4} {th:9.4f} {r:9.3f} {dv:+8.2f}{mark}")
print(f"\n  最佳結構 ℓ: ℓ={best[0][0]} → θ={best[0][1]:.4f}° dev={best[0][3]:+.2f}%")
within5 = [x for x in rows if abs(x[3]) < 5]
within2 = [x for x in rows if abs(x[3]) < 2]
print(f"  |dev| < 5% 之 ℓ 個數: {len(within5)}/{len(rows)} → {[x[0] for x in within5]}")
print(f"  |dev| < 2% 之 ℓ 個數: {len(within2)}/{len(rows)} → {[x[0] for x in within2]}")

# ---------- C. 結構表達式掃描 ----------
print("\n[C] 結構表達式掃描 (命中率 vs 偶然期望)")
# 已註冊結構常數
ints = {
    4: "B", 5: "F₅", 8: "F₆", 13: "F₇", 21: "F₈", 34: "F₉",
    7: "L₄", 11: "L₅", 18: "L₆", 29: "L₇", 47: "L₈", 76: "L₉", 123: "L₁₀",
    44: "N_d", 88: "2N_d", 33: "M", 3: "N_gen", 9: "N_gen²", 12: "B·N_gen",
    90: "Σγ", 178: "2F₁₁", 60: "A₅|x|", 120: "|A₅|", 20: "A₅ Δ", 30: "A₅ □", 24: "2B·N_gen",
}
ang = {
    "δ_m": 2.670063, "2δ_m": 5.3402, "δ3": 2.6722,
    "node26.09": 26.09, "edge19.47": 19.4712, "R8=4.17": 4.17, "σ2°": 2.0,
}
cands = []   # (label, value_deg)
for k, name in ints.items():
    cands.append((f"180/{k}({name})", 180.0 / k))
    cands.append((f"360/{k}({name})", 360.0 / k))
for k, name in ints.items():
    for k2 in (3, 4, 9, 12):
        cands.append((f"180·{k2}/{k}", 180.0 * k2 / k))
for an, av in ang.items():
    cands.append((an, av))
    for mult, mn in [(phi, "φ"), (phi**2, "φ²"), (phi_inv, "φ⁻¹"), (2, "2"), (3, "3"), (k2 := 4, "4")]:
        cands.append((f"{an}×{mn}", av * mult))
# ε/φ-k 級數: θ = 180·ε^k 等
for k in range(1, 7):
    cands.append((f"180·ε^{k}", 180.0 * eps**k))
    cands.append((f"360·ε^{k}", 360.0 * eps**k))

print(f"  候選總數 = {len(cands)}")
def pct(tol):
    return [c for c in cands if abs(dev(c[1])) < tol]
for tol in (0.05, 0.1, 0.2, 0.5, 1.0):
    hits = pct(tol)
    print(f"  |dev| < {tol}% : {len(hits):3d} 個 " +
          (f"→ {[h[0] for h in hits[:6]]}" if hits else ""))

# 偶然期望: 用 log-uniform 密度估 (θ 分佈於 0.1..360)
hits_05 = pct(0.5)
# 期望命中 = N_cand × (2×0.5% × 容許域佔比) — 用實際候選值分佈之核密度粗估
vals = np.array([c[1] for c in cands])
dens = len(vals) / (math.log(360.0) - math.log(0.1))   # log-uniform per e-fold
width = theta_star * (0.01)                            # ±0.5% 寬度 (linear → log 寬度)
expected_05 = dens * math.log((1.005) / (0.995))
print(f"\n  偶然期望 (log-uniform 密度模型): |dev|<0.5% 期望命中 ≈ {expected_05:.2f} 個")
print(f"  實際命中 = {len(hits_05)} 個")
print(f"  → {'✅ 命中數 ≫ 期望 ⟹ 有結構聚集' if len(hits_05) > 3*expected_05 else '🔴 命中數 ≲ 期望 ⟹ 屬偶然'}")
print(f"\n  最近 θ* 的候選 (|dev| 升序, 前 5):")
for lab, v in sorted(cands, key=lambda c: abs(dev(c[1])))[:5]:
    print(f"    {lab:22s} θ={v:9.4f}° dev={dev(v):+7.2f}%")

# ---------- D. 觀測/管道角 ----------
print("\n[D] 觀測/管道角對照")
print(f"  θ*/4.17 (R8) = {theta_star/4.17:.4f}")
print(f"  θ*/2.670063 (δ_m) = {theta_star/2.670063:.4f}")
print(f"  θ*/5.3402 (2δ_m) = {theta_star/5.3402:.4f}")
print(f"  θ*/2.6722 (δ3) = {theta_star/2.6722:.4f}")
print(f"  θ*/φ = {theta_star/phi:.4f}   θ*·φ = {theta_star*phi:.4f}")
print(f"  θ*/ε = {theta_star/eps:.4f}")
print(f"  180/θ* = {180/theta_star:.4f}  → 最近整數 ℓ = {round(180/theta_star)}")
print(f"  dev(ℓ={round(180/theta_star)}) = {dev(180/round(180/theta_star)):+.2f}%")
print(f"  dev(15°=ℓ12) = {dev(15.0):+.2f}%   dev(13°=ℓ13.85) = {dev(180/13.85):+.2f}%")
print(f"  dev(4.17° R8, P4 標準管道) = {dev(4.17):+.1f}%")

# ---------- E. 判決 ----------
print("\n" + "=" * 84)
print("[E] 判決輸入")
print("=" * 84)
print(f"  1. θ* = {theta_star:.4f}° (無結構角命中 0.1% 內: "
      f"{'有' if pct(0.1) else '冇'})")
print(f"  2. |dev|<0.5% 命中 {len(hits_05)} 個 vs 偶然期望 {expected_05:.2f} → 判偶然")
print(f"  3. 機制級候選: ℓ=12=B·N_gen ⇒ θ=15° ⇒ dev {dev(15.0):+.2f}% (1 個自由選擇: 揀 ℓ)")
print(f"  4. P4 標準管道 (4.17°) ⇒ dev {dev(4.17):+.1f}%")
print("=" * 84)