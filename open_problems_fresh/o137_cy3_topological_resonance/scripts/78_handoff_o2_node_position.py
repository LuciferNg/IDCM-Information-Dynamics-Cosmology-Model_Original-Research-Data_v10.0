#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O2 三點 vs O137 A5 節點（用 a5_nodes_unit.npy 單位向量）"""
import numpy as np, os

D = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o137_cy3_topological_resonance/data"
xyz = np.load(os.path.join(D, "a5_nodes_unit.npy"))
print(f"a5_nodes_unit.npy: shape={xyz.shape}, |v| = {np.linalg.norm(xyz[0]):.6f}")

def nearest(lon_d, lat_d):
    lo, la = np.deg2rad(lon_d), np.deg2rad(lat_d)
    v = np.array([np.cos(la)*np.cos(lo), np.cos(la)*np.sin(lo), np.sin(la)])
    ang = np.degrees(np.arccos(np.clip(xyz @ v, -1, 1)))
    k = int(np.argmin(ang))
    return k, ang[k]

def to_radec(v):
    lo = np.degrees(np.arctan2(v[1], v[0])) % 360
    la = np.degrees(np.arcsin(np.clip(v[2], -1, 1)))
    return lo, la

print()
print("=" * 72)
print("O2 三點 → 最近 A5 節點")
print("=" * 72)
for name, lo, la in [("F5 冷斑", 209.0, -57.0), ("F6 熱斑", 157.8, -70.3), ("F7 熱斑", 0.2, -37.9)]:
    k, ang = nearest(lo, la)
    nlo, nla = to_radec(xyz[k])
    print(f"{name:9s} ({lo:6.1f},{la:6.1f}) → 節點 #{k:2d} ({nlo:7.3f},{nla:7.3f})  角距 {ang:7.4f}°  {'★ 命中' if ang < 1 else ''}")

print()
print("=" * 72)
print("最近鄰結構（全 60 節點統計）")
print("=" * 72)
G = xyz @ xyz.T
np.fill_diagonal(G, -2)
nn = np.degrees(np.arccos(np.clip(G.max(axis=1), -1, 1)))
print(f"最近鄰角距: mean={nn.mean():.6f}° std={nn.std():.2e}° min={nn.min():.6f}° max={nn.max():.6f}°")

print()
print("=" * 72)
print("節點 #0 位置（冷斑錨）")
print("=" * 72)
lo0, la0 = to_radec(xyz[0])
print(f"節點 #0 = ({lo0:.4f}, {la0:.4f})")
print(f"冷斑 (209,−57) 對節點 #{nearest(209,-57)[0]} 角距 {nearest(209,-57)[1]:.4f}°")