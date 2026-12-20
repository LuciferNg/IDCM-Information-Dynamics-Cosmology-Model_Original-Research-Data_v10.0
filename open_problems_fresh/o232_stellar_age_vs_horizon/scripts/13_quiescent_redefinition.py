#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O232 — scripts/13: 樣本重定義更正 — JADES 真正 quiescent 44
==========================================================
背景：de la Vega+2025 嘅 2,282 係 UMAP candidate pool（2,282 fits），
      最終 quiescent 樣本係 Table 1 嘅 44 粒（3<z<6；sSFR_100 ≤ 0.2/t_U）。
      先前 scripts 04/06/08–11 將 2,282 當 quiescent，ρ=−0.80 係 pool 選樣效應。

本支：用 Table 1 44 個 ID（data/raw/jades_table1_ids.txt）重算 R6 全部量，
      並與 parent pool 並列，正式記錄更正。
判準（診斷式；確認更正成立）：
  C1 44/44 IDs 在 dlv.txt 匹配
  C2 parent pool N=2,282
  C3 quiescent ρ > −0.5（舊 −0.80 不適用）
  C4 quiescent 置換 p > 1e-4（非決定性）
  C5 quiescent 上包絡非單調
  C6 quiescent mwa50 > t_age = 0/44
  C7 parent-pool ρ < −0.7（記錄舊值為 pool artifact）
"""
import json, os, math
import numpy as np
from astropy.cosmology import FlatLambdaCDM

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "data", "raw", "dlv.txt")
IDS = os.path.join(BASE, "data", "raw", "jades_table1_ids.txt")
OUT = os.path.join(BASE, "data", "13_quiescent_redefinition.json")

print("=" * 80)
print("O232 / 13 — 樣本重定義更正：JADES quiescent 44 vs parent pool 2,282")
print("=" * 80)

wanted = set(int(x) for x in open(IDS).read().split())
iid = []; z = []; a = []; m = []
with open(RAW) as f:
    f.readline()
    for line in f:
        q = line.split()
        if len(q) < 20:
            continue
        try:
            iid.append(int(q[0])); z.append(float(q[4])); a.append(float(q[14])); m.append(float(q[17]))
        except ValueError:
            pass
iid = np.array(iid); z = np.array(z); a = np.array(a); m = np.array(m)
sel = np.isin(iid, list(wanted))
N = int(sel.sum())
print(f"matched {N}/{len(wanted)}  parent N={len(z)}")

cos = FlatLambdaCDM(H0=67.4, Om0=0.315)
t = cos.age(z).to_value("Gyr")

def rank(x):
    o = np.argsort(x, kind="mergesort"); r = np.empty(len(x)); r[o] = np.arange(1, len(x) + 1)
    return r

def spearman(x, y):
    rx, ry = rank(x), rank(y); rx = rx - rx.mean(); ry = ry - ry.mean()
    return float((rx @ ry) / math.sqrt((rx @ rx) * (ry @ ry)))

rho_q = spearman(a[sel], z[sel])
rho_p = spearman(a, z)
rng = np.random.default_rng(29)
T = 20000
cnt = 0
for _ in range(T):
    if abs(spearman(a[sel], rng.permutation(z[sel]))) >= abs(rho_q):
        cnt += 1
p_q = cnt / T

bins = [(3, 3.5), (3.5, 4), (4, 4.5), (4.5, 5), (5, 5.5), (5.5, 6)]
env = []
for lo, hi in bins:
    q = sel & (z >= lo) & (z < hi)
    env.append(float(a[q].max()) if q.sum() else float("nan"))
mono = all(env[i] >= env[i + 1] for i in range(len(env) - 1) if np.isfinite(env[i]) and np.isfinite(env[i + 1]))

massbins = []
for lo, hi in [(8, 9.5), (9.5, 10.5), (10.5, 12)]:
    q = sel & (m >= lo) & (m < hi)
    if q.sum() >= 5:
        massbins.append({"lo": lo, "hi": hi, "N": int(q.sum()), "rho": spearman(a[q], z[q])})

viol = int((a[sel] > t[sel]).sum())
print(f"quiescent: N={N} rho={rho_q:+.4f} p={p_q:.4f} violations={viol}")
print(f"parent pool: N={len(z)} rho={rho_p:+.4f}")
print(f"envelope={['%.3f' % x for x in env]} monotone={mono}")
print(f"mass bins={massbins}")

checks = []
def ck(name, cond, detail=""):
    checks.append({"name": name, "pass": bool(cond), "detail": str(detail)})
    print(("[PASS] " if cond else "[FAIL] ") + name + ("  --  " + str(detail) if detail else ""))

ck("C1 44/44 IDs 匹配", N == 44, f"{N}/44")
ck("C2 parent pool N=2,282", len(z) == 2282, f"N={len(z)}")
ck("C3 quiescent rho > -0.5", rho_q > -0.5, f"rho={rho_q:.4f}")
ck("C4 quiescent p > 1e-4", p_q > 1e-4, f"p={p_q:.4f}")
ck("C5 quiescent 上包絡非單調", not mono, str(np.round(env, 3).tolist()))
ck("C6 0/44 超齡", viol == 0, f"{viol}/44")
ck("C7 parent pool rho < -0.7", rho_p < -0.7, f"rho={rho_p:.4f}")

npass = sum(1 for c in checks if c["pass"]); nfail = len(checks) - npass
print("\n" + "=" * 80)
print(f"RESULT: {npass}/{len(checks)} PASS")
print("=" * 80)

out = {
    "script": "13_quiescent_redefinition.py",
    "source": "de la Vega+2025 JADES Table 1 (44 quiescent) vs dlv.txt parent pool (2,282)",
    "N_quiescent": N, "N_parent": int(len(z)),
    "rho_quiescent": rho_q, "perm_p_quiescent": p_q,
    "rho_parent": rho_p,
    "envelope": env, "envelope_monotone": mono,
    "mass_bins": massbins,
    "violations_mwa50_gt_tage": viol,
    "checks": checks, "n_pass": npass, "n_fail": nfail, "n_total": len(checks),
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("data/13_quiescent_redefinition.json written.")