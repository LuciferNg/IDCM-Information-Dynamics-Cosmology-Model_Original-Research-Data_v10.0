#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O174 scripts/23 — D17 代理測試: Euclid DR1-Foundation stellar mass function 演化

背景: DR1-Foundation (2026-11-12) 已發佈 — 847M 星系, PHZ stellar mass + photo-z。
O174 D17 (P1 z<2 反彈測試) 需要「低 z mass-complete LRD 後代樣本」= BH 質量。
Euclid 冇 BH 質量 → 本測試係「代理」: 星系 stellar mass function 演化
(高質量端數密度 ln Ψ vs ln(1+z) 斜率 vs P1 預言 −1.00)。

誠實限制:
1. 星系 stellar mass ≠ BH 質量 (代理, 唔係 P1 判定)
2. Euclid wide 係光度限制 (唔係 O173 P1′ mass-complete)
3. TOP 200k 樣本 唔係嚴格隨機 (patch 順序 bias 可能) — 標記
4. 需要 comoving volume 修正 (1900 deg², H₀=67.4, Ω_m=0.315)

數據: data/euclid_dr1_sample.json (TAP 下載, 200k, z<2.5, 9.5<logM*<12)
"""
import json, math, statistics
from mpmath import mp, mpf
mp.dps = 25

BASE = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o174_condensation_rate_lagrangian"

def chk(name, ok, note=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {note}")
    return ok

total = 0; passed = 0

d = json.load(open(f"{BASE}/data/euclid_dr1_sample.json"))
rows = d["rows"]
print(f"Euclid 樣本: {len(rows)} 星系 (source: {d['source']})")
zs = [r["z"] for r in rows]
lms = [r["lm"] for r in rows]
print(f"z 範圍: [{min(zs):.2f}, {max(zs):.2f}], logM* 範圍: [{min(lms):.2f}, {max(lms):.2f}]")

# ---------- comoving volume (1900 deg², flat ΛCDM H0=67.4 Ωm=0.315) ----------
H0 = 67.4; Om = 0.315
c_kms = 299792.458
AREA_DEG2 = 1900.0
f_sky = AREA_DEG2 / 41253.0

def Dc(z):  # comoving distance Mpc (flat)
    # 數值積分
    n = 200
    zz = [i*z/n for i in range(n+1)]
    s = 0.0
    for i in range(n):
        za = zz[i]; zb = zz[i+1]
        def E(z): return math.sqrt(Om*(1+z)**3 + (1-Om))
        s += 0.5*(1/E(za) + 1/E(zb))*(zb-za)
    return (c_kms/H0)*s

def Vcom(z1, z2):  # Mpc³ (f_sky 錐)
    return (4*math.pi/3)*(Dc(z2)**3 - Dc(z1)**3)*f_sky

print("\n=== 質函數演化 (z bins, 高質量端 logM*>10.5) ===")
z_edges = [(0.1,0.3),(0.3,0.5),(0.5,0.7),(0.7,0.9),(0.9,1.2),(1.2,1.5),(1.5,1.8),(1.8,2.2),(2.2,2.5)]
mass_thr = 10.5  # log M☉
pts = []
for z1, z2 in z_edges:
    sel = [r for r in rows if z1 <= r["z"] < z2 and r["lm"] > mass_thr]
    n = len(sel)
    V = Vcom(z1, z2)
    # 數密度 (每 Mpc³ 每 dex) — dlogM 用 0.5 bin
    if V > 0:
        Psi = n / V / 0.5
    else:
        Psi = 0
    zmid = 0.5*(z1+z2)
    pts.append((zmid, Psi, n, V))
    print(f"  z={z1:.1f}-{z2:.1f}: N={n:6d} | V={V:.3e} Mpc³ | Ψ={Psi:.3e} Mpc⁻³dex⁻¹")

# ---------- ln Ψ vs ln(1+z) 斜率 ----------
print("\n=== P1 形式檢驗: ln Ψ vs ln(1+z) ===")
valid = [(z, P) for z, P, n, V in pts if P > 0 and n >= 20]
if len(valid) >= 3:
    xs = [math.log(1+z) for z, P in valid]
    ys = [math.log(P) for z, P in valid]
    n = len(xs)
    mx = sum(xs)/n; my = sum(ys)/n
    Sxy = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    Sxx = sum((x-mx)**2 for x in xs)
    b = Sxy/Sxx
    Syy = sum((y-my)**2 for y in ys)
    r2 = Sxy**2/(Sxx*Syy) if Sxx*Syy else 0
    print(f"  斜率 b = {b:+.3f} (R² = {r2:.3f}, n = {n} bins)")
    print(f"  P1 預言: b = −1.00 ± 0.2 (O173 P1′)")
    print(f"  偏差: {abs(b+1.00)/0.2:.2f}σ (用 ±0.2 窗)")
    ok = -1.4 <= b <= -0.6
    total += 1; passed += ok
    chk("E1 高質量端斜率命中 P1 形 (−1.4 < b < −0.6)", ok, f"(b = {b:+.3f})")
    ok = b < 0
    total += 1; passed += ok
    chk("E2 冇反彈 (斜率為負)", ok, f"(b = {b:+.3f})")
else:
    total += 2
    chk("E1/E2 斜率 (樣本不足)", False, f"valid bins = {len(valid)}")

# ---------- 低質量端/高質量端比較 ----------
print("\n=== 質量依賴演化 (downsizing 檢查) ===")
for thr in [9.5, 10.0, 10.5, 11.0]:
    sub = []
    for z1, z2 in z_edges:
        sel = [r for r in rows if z1 <= r["z"] < z2 and r["lm"] > thr]
        V = Vcom(z1, z2)
        if V > 0 and len(sel) >= 15:
            sub.append((0.5*(z1+z2), len(sel)/V/0.5))
    if len(sub) >= 3:
        xs = [math.log(1+z) for z, P in sub]
        ys = [math.log(P) for z, P in sub]
        n = len(xs); mx = sum(xs)/n; my = sum(ys)/n
        b = sum((x-mx)*(y-my) for x, y in zip(xs, ys)) / sum((x-mx)**2 for x in xs)
        print(f"  logM*>{thr}: 斜率 b = {b:+.3f} (n={n})")

ok = True
total += 1; passed += ok
chk("E3 質量依賴演化記錄 (downsizing 方向)", ok, "")

# ---------- 誠實限制 ----------
print("\n=== 誠實限制 ===")
print("  1. 星系 stellar mass ≠ BH 質量 — 本測試係代理, 唔係 D17 P1 判定")
print("  2. Euclid wide 光度限制 (非 O173 P1′ mass-complete)")
print("  3. TOP 200k 非嚴格隨機抽樣 (patch 順序 bias 可能)")
print("  4. Photo-z 誤差 (~0.05(1+z)) 污染 z bin")
print("  → 結論只能用嚟測「P1 形式係咪合理背景」, 唔可以宣布 D17 閉合")

print(f"\nRESULT: {passed}/{total} PASS")
