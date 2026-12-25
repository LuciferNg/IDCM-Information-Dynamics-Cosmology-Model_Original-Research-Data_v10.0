#!/usr/bin/env python3
"""
O7 — 27_theta_explore_audit.py (2026-12-25)
====================================================================
補回 2026-10-11 之 /tmp 偵察 script (explore_theta2/3; /tmp 已清) 之驗證:
  E1  O143 R3 k-層 ⟨|cosθ|⟩ 重算 (0.4832 / 0.2268 / 0.1419)
  E2  corr(k, |T|) = −0.3819
  E3  Ising 觀測 H = +6 (阻挫邊 sign(T) 和; 基態 −56)
  E4  12 近零節點 (|T|<7.5): 8 endpoint + 3 connector + 1 non-frust;
      connector (k=2) 平均 |T| = 19.0 μK
  E5  site 格 frac 0.273; E6 half-site 格 recheck
  E7  鏈序 corr(idx, j_i)

⚠️ half-site: 本輪用標準定義 (最近半整數距離) 得 0.2271,
   與 docs/04 記錄之 0.274 唔符 (見 docs/04 §6 更正註) — 結論不變 (仍否證)。
"""
import math
import numpy as np
from collections import Counter

DATA = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/cmb_cold_spot/data'
results = []
def check(name, cond, detail=""):
    results.append(bool(cond))
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))

print("=" * 76)
print("  O7 — θ_i 偵察重驗 (27: 補回 /tmp explore_theta2/3)")
print("=" * 76)

# ── data ──
T = {}
for line in open(f'{DATA}/smica_smoothed.txt'):
    if line.startswith('#'): continue
    p = line.split(); T[int(p[0])] = float(p[2])
obs = np.array([T[i] for i in range(60)])
frust = []
for line in open(f'{DATA}/frustration_edges.txt'):
    if line.startswith('#'): continue
    p = line.split(); frust.append(tuple(sorted((int(p[0]), int(p[1])))))
deg = np.zeros(60, int)
for (u, v) in frust:
    deg[u] += 1; deg[v] += 1
A = 134.2
cs = obs / A
th = np.arccos(np.clip(cs, -1, 1))

# E1/E2 k-class
print("\n─── E1/E2: k-層 ⟨|cosθ|⟩ 同 corr(k,|T|) ───")
cls = {}
for k in [0, 1, 2]:
    m = deg == k
    cls[k] = float(np.abs(cs[m]).mean())
    print(f"  k={k} n={int(m.sum())} <|cos|>={cls[k]:.4f} <|T|>={float(np.abs(obs[m]).mean()):.2f}")
check("E1a: k=0 <|cos|> = 0.4832", abs(cls[0]-0.4832) < 5e-4, f"{cls[0]:.4f}")
check("E1b: k=1 <|cos|> = 0.2268", abs(cls[1]-0.2268) < 5e-4, f"{cls[1]:.4f}")
check("E1c: k=2 <|cos|> = 0.1419", abs(cls[2]-0.1419) < 5e-4, f"{cls[2]:.4f}")
c_kt = float(np.corrcoef(deg, np.abs(obs))[0, 1])
print(f"  corr(k,|T|) = {c_kt:+.4f}")
check("E2: corr(k,|T|) = −0.3819", abs(c_kt + 0.3819) < 5e-4, f"{c_kt:+.4f}")

# E3 Ising H
H = sum(np.sign(obs[u]) * np.sign(obs[v]) for (u, v) in frust)
print(f"\n─── E3: Ising H (frust sign sum) = {H:+.0f} ───")
check("E3: H = +6", H == 6, f"{H}")

# E4 12 near-zero
print("\n─── E4: |T|<7.5 之 12 近零節點 ───")
order = np.argsort(np.abs(obs))
low12 = order[:12]
print("  low12 idx:", low12.tolist())
print("  low12 |T|:", [round(float(np.abs(obs[i])), 2) for i in low12])
print("  k classes:", Counter(deg[low12].tolist()))
conn = float(np.abs(obs[deg == 2]).mean())
print(f"  connector (k=2) mean|T| = {conn:.2f}")
check("E4a: 12 近零 = 8 endpoint + 3 connector + 1 non-frust", Counter(deg[low12].tolist()) == Counter({1: 8, 2: 3, 0: 1}), f"{Counter(deg[low12].tolist())}")
check("E4b: connector mean|T| = 19.0 μK", abs(conn-19.0) < 0.1, f"{conn:.2f}")

# E5/E6 grids
print("\n─── E5/E6: site / half-site 格 frac ───")
g = th / (math.pi / 88)
fs = float(np.abs(g - np.round(g)).mean())
fh = float(np.abs(g - np.round(g - 0.5) - 0.5).mean())
print(f"  site mean|frac| = {fs:.4f};  half-site mean|frac| = {fh:.4f}")
check("E5: site 格 frac = 0.273", abs(fs-0.273) < 5e-4, f"{fs:.4f}")
print("  ⚠️ half-site: 本輪 0.2271 (標準定義) ≠ docs/04 記錄 0.274 — 見 docs/04 §6")
check("E6: half-site 結論不變 (frac > 0.1 → 唔呈格)", fh > 0.1, f"{fh:.4f}")

# E7 chain order
print("\n─── E7: 鏈序 (j_i = round(g)) corr(idx, j) ───")
j = np.round(g)
c_idx = float(np.corrcoef(np.arange(60), j)[0, 1])
print(f"  corr(idx, j) = {c_idx:+.4f}")
check("E7: corr(idx,j) ≈ −0.146 (|Δ|<0.002)", abs(c_idx + 0.146) < 2e-3, f"{c_idx:+.4f}")

print("\n" + "=" * 76)
print(f"  結果: {sum(results)}/{len(results)} PASS")
print("=" * 76)