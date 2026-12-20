#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O232 — scripts/08: R6 殘留攻堅 — age–z 相關與上包絡置換檢定
=============================================================
問題：R6 原判據只用「z-分箱上包絡是否單調下降」，樣本數不均（z 6-8 只有 11 個），
      且 mwa84 有 5 個「違反」。本支做三個獨立檢定：

T1  age–z Spearman 相關（IDCM「z-無關」直接檢定；唔靠天花板）
T2  上包絡單調性置換檢定（null = 年齡與 z 無關；10^5 次）
T3  mwa84 違反者審計（係咪真超齡，抑或 prior 壓制下嘅上誤差尾）

數據：data/raw/dlv.txt（de la Vega+2025 JADES，N=2,282；只讀）
判準：預先固定（唔因結果調整）：
  C1 N=2,282 且 z 範圍覆蓋 0–11
  C2 Spearman ρ(age,z) < −0.5
  C3 置換 p < 1e-4
  C4 控質量 partial ρ < −0.5
  C5 7 箱上包絡單調下降
  C6 置換 p(monotone) < 5e-3
  C7 5 個 mwa84 違反者全部 mwa50 < t_age（非真超齡）
"""
import json, os, math
import numpy as np
from mpmath import mp

mp.dps = 30
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "data", "raw", "dlv.txt")
OUT = os.path.join(BASE, "data", "08_r6_age_z_null.json")

print("=" * 80)
print("O232 / 08 — R6 殘留攻堅：age–z 相關 + 上包絡置換檢定 + mwa84 審計")
print("=" * 80)

z = []; a50 = []; a84 = []; ms = []; ssfr = []
with open(RAW) as f:
    f.readline()
    for line in f:
        q = line.split()
        if len(q) < 20:
            continue
        try:
            z.append(float(q[4])); a50.append(float(q[14]))  # mwa_50 = col 14 (2026-12-05 fix)
            a84.append(float(q[16])); ms.append(float(q[17])); ssfr.append(float(q[7]))
        except ValueError:
            pass
z = np.array(z); a50 = np.array(a50); a84 = np.array(a84); ms = np.array(ms); ssfr = np.array(ssfr)
N = len(z)

checks = []
def ck(name, cond, detail=""):
    checks.append({"name": name, "pass": bool(cond), "detail": str(detail)})
    print(("[PASS] " if cond else "[FAIL] ") + name + ("  --  " + str(detail) if detail else ""))

# ---- T1 Spearman ----
def rank(x):
    order = np.argsort(x, kind="mergesort")
    r = np.empty(len(x)); r[order] = np.arange(1, len(x) + 1)
    return r

def spearman(x, y):
    rx, ry = rank(x), rank(y)
    rx = rx - rx.mean(); ry = ry - ry.mean()
    return float((rx @ ry) / math.sqrt((rx @ rx) * (ry @ ry)))

rho = spearman(a50, z)
rng = np.random.default_rng(42)
T = 100000
cnt = 0
for _ in range(T):
    if abs(spearman(a50, rng.permutation(z))) >= abs(rho):
        cnt += 1
p_rho = cnt / T

# partial (control mass)
def resid(y, x):
    b = np.polyfit(x, y, 1)
    return y - np.polyval(b, x)
ra, rz, rm = rank(a50), rank(z), rank(ms)
partial = float(np.corrcoef(resid(ra, rm), resid(rz, rm))[0, 1])

# ---- T2 bin maxima permutation ----
bins = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 8)]
def binmax(ages):
    return np.array([ages[(z >= lo) & (z < hi)].max() for lo, hi in bins])
obs = binmax(a50)
mono = bool(np.all(np.diff(obs) <= 0))
cntm = 0
for _ in range(T):
    m = binmax(rng.permutation(a50))
    if np.all(np.diff(m) <= 0):
        cntm += 1
p_mono = cntm / T

# ---- T3 t_age + mwa84 violators ----
MPC = mp.mpf("3.0856775814913673e19"); GYR = mp.mpf("3.15576e16")
H0 = mp.mpf("67.4"); Om = mp.mpf("0.315")
Ht = (MPC / H0) / GYR
def t_age(zz):
    zz = mp.mpf(str(zz))
    E = lambda x: 1 / ((1 + x) * mp.sqrt(Om * (1 + x) ** 3 + (1 - Om)))
    return float(Ht * mp.quad(E, [0, 5000]) - Ht * mp.quad(E, [0, zz]))
t = np.array([t_age(x) for x in z])
viol = np.where(a84 > t)[0]
viol_rows = []
for i in viol:
    viol_rows.append({
        "z": float(z[i]), "mwa50": float(a50[i]), "mwa84": float(a84[i]),
        "t_age": float(t[i]), "mstar": float(ms[i]), "ssfr": float(ssfr[i]),
    })
all_m50_below = all(r["mwa50"] < r["t_age"] for r in viol_rows)

print(f"\nN={N}  z=[{z.min():.2f},{z.max():.2f}]")
print(f"T1 Spearman rho(age,z) = {rho:.4f}   perm p = {p_rho:.2e}   partial(mass) = {partial:.4f}")
print(f"T2 bin maxima = {['%.3f' % x for x in obs]}   monotone={mono}   perm p = {p_mono:.2e}")
print(f"T3 mwa84>t_age = {len(viol)}/{N} = {len(viol)/N:.4f}; all mwa50<t_age = {all_m50_below}")
for r in viol_rows:
    print(f"   z={r['z']:.2f} m50={r['mwa50']:.3f} m84={r['mwa84']:.3f} t_age={r['t_age']:.3f} logM={r['mstar']:.2f}")

ck("C1 N=2,282 且 z 覆蓋 0–11", N == 2282 and z.min() < 0.1 and z.max() > 11.0, f"N={N}, zmax={z.max():.2f}")
ck("C2 Spearman rho < -0.5", rho < -0.5, f"rho={rho:.4f}")
ck("C3 置換 p < 1e-4", p_rho < 1e-4, f"p={p_rho:.2e}")
ck("C4 控質量 partial rho < -0.5", partial < -0.5, f"partial={partial:.4f}")
ck("C5 7 箱上包絡單調下降", mono, str(np.round(obs, 3).tolist()))
ck("C6 置換 p(monotone) < 5e-3", p_mono < 5e-3, f"p={p_mono:.2e}")
ck("C7 mwa84 違反者全部 mwa50 < t_age", all_m50_below, f"n_viol={len(viol)}")

npass = sum(1 for c in checks if c["pass"]); nfail = len(checks) - npass
print("\n" + "=" * 80)
print(f"RESULT: {npass}/{len(checks)} PASS")
print("=" * 80)

out = {
    "script": "08_r6_age_z_null.py",
    "source": "de la Vega+2025 JADES (data/raw/dlv.txt)",
    "N": N,
    "spearman_rho": rho,
    "spearman_perm_p": p_rho,
    "partial_rho_mass": partial,
    "bin_maxima": [float(x) for x in obs],
    "monotone": mono,
    "monotone_perm_p": p_mono,
    "mwa84_violators": viol_rows,
    "violator_fraction": len(viol) / N,
    "all_violators_m50_below_tage": all_m50_below,
    "checks": checks,
    "n_pass": npass, "n_fail": nfail, "n_total": len(checks),
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("data/08_r6_age_z_null.json written.")