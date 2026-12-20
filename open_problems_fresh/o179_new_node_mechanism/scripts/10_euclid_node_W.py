#!/usr/bin/env python3
"""
O179 — Script 10: Euclid DR1 覆蓋節點嘅 W(i) 預言 + 檢驗力評估 (2026-11-14)
==========================================================================
DR1-Foundation 覆蓋 2 個 A₅ 節點 (script 09): node 34 (RA 226.75, Dec +74.16),
node 58 (RA 93.29, Dec −35.74) — 兩者 100% 覆蓋.
計呢兩個節點嘅 W(i) / hop / frust, 評估 O179 P1/P4/P5 可檢驗性.
"""
import math, json, os
import numpy as np

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat'
DATA = f'{BASE}/open_problems_fresh/cmb_cold_spot/data'
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/data'

B, L5 = 4, 11
C = B/L5

# ---- 重建圖 (同 01/06/07/08 一致) ----
def ang_dist(a, b):
    r1, d1 = math.radians(a[0]), math.radians(a[1])
    r2, d2 = math.radians(b[0]), math.radians(b[1])
    cd = math.sin(d1)*math.sin(d2) + math.cos(d1)*math.cos(d2)*math.cos(r1-r2)
    return math.degrees(math.acos(max(-1, min(1, cd))))

nodes = np.loadtxt(f'{DATA}/a5_nodes.txt')
N = len(nodes)
adj = {i: set() for i in range(N)}
for i in range(N):
    ds = sorted(((ang_dist(nodes[i], nodes[j]), j) for j in range(N) if j != i))
    for _, j in ds[:4]:
        adj[i].add(j)
for i in range(N):
    for j in list(adj[i]):
        adj[j].add(i)

frust = set()
for line in open(f'{DATA}/frustration_edges.txt'):
    line = line.strip()
    if not line or line.startswith('#'): continue
    p = line.split()
    frust.add((min(int(p[0])-1, int(p[1])-1), max(int(p[0])-1, int(p[1])-1)))

cs = min(range(N), key=lambda i: ang_dist((209, -57), nodes[i]))
hop = [-1]*N; hop[cs] = 0; q = [cs]
for u in q:
    for v in adj[u]:
        if hop[v] == -1:
            hop[v] = hop[u]+1; q.append(v)

fc = {i: 0 for i in range(N)}
for (u, v) in frust:
    fc[u] += 1; fc[v] += 1

def W(i):
    return (fc[i]+1) * (1 + C*math.cos(math.pi*hop[i]/4))

sumW = sum(W(i) for i in range(N))

print("="*76)
print("O179 Script 10 — Euclid DR1 覆蓋節點 W(i) 預言 + 檢驗力")
print("="*76)

# ---- 覆蓋節點 ----
cov_nodes = [34, 58]
print("\n=== DR1-Foundation 覆蓋節點 ===")
rows = []
for i in cov_nodes:
    w = W(i)
    rows.append({'node': i, 'ra': float(nodes[i,0]), 'dec': float(nodes[i,1]),
                 'hop': int(hop[i]), 'frust': int(fc[i]), 'W': float(w),
                 'W_share': float(w/sumW)})
    print(f"  node {i:2d}: RA={nodes[i,0]:7.2f} Dec={nodes[i,1]:+6.2f}  "
          f"hop={hop[i]}  frust={fc[i]}  W={w:.4f}  share={w/sumW*100:.2f}%")

w34, w58 = W(34), W(58)
ratio_pred = w34/w58
print(f"\n節點密度比預言 (P1): W(34)/W(58) = {w34:.4f}/{w58:.4f} = {ratio_pred:.3f}")
print(f"  (對比全 60 節點 W 範圍: {min(W(i) for i in range(N)):.4f} – {max(W(i) for i in range(N)):.4f}, "
      f"範圍 {max(W(i) for i in range(N))/min(W(i) for i in range(N)):.2f}×)")

# ---- 檢驗力評估 ----
print("\n=== 檢驗力 (2 節點) ===")
print(f"P1 (密度 ∝ W): 1 個密度比 vs 1 個 W 比 → 只能做單點一致性檢驗 (唔係相關性)")
print(f"  W 差 = {abs(w34-w58):.4f} ({abs(w34-w58)/((w34+w58)/2)*100:.1f}% of mean)")
if abs(ratio_pred-1) < 0.05:
    print("  ⚠️ 兩節點 W 幾乎相同 → 檢驗力極低 (密度比預言 ≈ 1, 冇分辨力)")
else:
    print(f"  預言密度比 = {ratio_pred:.3f} — 若星系密度比偏離此值 >2σ 則結構受壓")
print(f"P4 (無節點外凝聚): 2 節點可做 — LRD 距節點距離直方圖 (<5° 判據)")
print(f"P5 (高 z 分層 ∝ W·4^-ℓ): 2 節點 + PHZ 可做單比對")

# ---- 全 60 節點 W 表 (供未來 full DR1 用) ----
print("\n=== W(i) 全表 (top 10, 供 full DR1 對照) ===")
order = sorted(range(N), key=lambda i: -W(i))
for i in order[:10]:
    print(f"  node {i:2d}: hop={hop[i]} frust={fc[i]} W={W(i):.4f} share={W(i)/sumW*100:.2f}%")

out = {
    'covered_nodes': rows,
    'W_ratio_pred': float(ratio_pred),
    'W_range_all': [float(min(W(i) for i in range(N))), float(max(W(i) for i in range(N)))],
    'W_top10': [{'node': int(i), 'hop': int(hop[i]), 'frust': int(fc[i]), 'W': float(W(i)),
                 'share': float(W(i)/sumW)} for i in order[:10]],
    'test_power': {
        'P1': 'single ratio test only (2 nodes)',
        'P4': 'feasible (2 nodes, LRD positions)',
        'P5': 'single comparison (2 nodes + PHZ)'}}
with open(f'{OUT}/10_euclid_node_W.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print(f"\nSaved: {OUT}/10_euclid_node_W.json")
