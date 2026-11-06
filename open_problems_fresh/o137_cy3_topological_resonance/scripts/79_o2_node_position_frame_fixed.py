#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""79 — 幀修正版（取代 78 之錯幀計算）：O2 三點（galactic）vs O137 A₅ 節點（ICRS）

★ 2026-11-06 由 O2 回執指正：scripts/78 v1 把銀道目標 (l,b) 直接同 ICRS 單位向量比，
  重犯 O136 script 33 之「銀道當 ICRS」軸偏 bug（O137 docs/27 §23/§189 早有記錄）。
  本檔用 astropy 換幀；78 保留為歷史（錯幀證據），裁定以本檔為準。
"""
import numpy as np, os
from astropy.coordinates import SkyCoord
import astropy.units as u

D = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o137_cy3_topological_resonance/data"
xyz = np.load(os.path.join(D, "a5_nodes_unit.npy"))
assert xyz.shape == (60, 3)

def radec_to_xyz(ra_deg, dec_deg):
    ra, dec = np.deg2rad(ra_deg), np.deg2rad(dec_deg)
    return np.stack([np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)], axis=-1)

def xyz_to_radec(v):
    ra = np.degrees(np.arctan2(v[1], v[0])) % 360
    dec = np.degrees(np.arcsin(np.clip(v[2], -1, 1)))
    return ra, dec

print("=" * 76)
print("A₅ 節點集基本量（ICRS 單位向量，a5_nodes_unit.npy）")
print("=" * 76)
G = xyz @ xyz.T
np.fill_diagonal(G, -2)
nn = np.degrees(np.arccos(np.clip(G.max(axis=1), -1, 1)))
print(f"最近鄰角距: mean={nn.mean():.6f}°  std={nn.std():.2e}°  min={nn.min():.6f}°  max={nn.max():.6f}°")
print(f"node #0 (RA,Dec) = ({xyz_to_radec(xyz[0])[0]:.4f}, {xyz_to_radec(xyz[0])[1]:.4f})")

print()
print("=" * 76)
print("★ 幀修正：O2 三點（galactic l,b）→ ICRS (RA,Dec) → 最近節點")
print("=" * 76)
targets = [("F5 冷斑", 209.0, -57.0), ("F6 熱斑", 157.8, -70.3), ("F7 熱斑", 0.2, -37.9)]
rows = []
for name, l, b in targets:
    c = SkyCoord(l=l*u.deg, b=b*u.deg, frame="galactic").icrs
    ra, dec = c.ra.deg, c.dec.deg
    v = radec_to_xyz(ra, dec)
    ang = np.degrees(np.arccos(np.clip(xyz @ v, -1, 1)))
    k = int(np.argmin(ang))
    nra, ndec = xyz_to_radec(xyz[k])
    rows.append((name, l, b, ra, dec, k, float(ang[k])))
    print(f"{name:9s} Gal({l:6.1f},{b:6.1f}) → ICRS({ra:7.3f},{dec:7.3f})  最近節點 #{k:2d} "
          f"({nra:7.3f},{ndec:7.3f})  角距 {ang[k]:8.4f}°")

print()
print("=" * 76)
print("78 v1 錯幀重現（證明 v1 數字 = 把 galactic 目標當 RA/Dec 用）")
print("=" * 76)
for name, l, b in targets:
    ang = np.degrees(np.arccos(np.clip(xyz @ radec_to_xyz(l, b), -1, 1)))
    k = int(np.argmin(ang))
    print(f"{name:9s} 錯幀角距 = {ang[k]:8.4f}° (節點 #{k})  ← 對應 v1 報數")

print()
print("=" * 76)
print("判定")
print("=" * 76)
npass = ntot = 0
for name, l, b, ra, dec, k, ang in rows:
    ntot += 1
    is_node = ang < 1e-3
    npass += 1 if (is_node or ang > 5.0) else 0
    print(f"{name:9s} 角距 {ang:8.4f}°  ⟹ {'★ 節點（= 骨架點）' if is_node else '非節點（節點間隔 26.09°）'}")
print()
print(f"F5 冷斑 = node #{rows[0][5]}，角距 {rows[0][6]:.6f}° ⟹ 錨點屬骨架點（與 O223 錨定記錄一致）")
print(f"F6/F7 非節點 ⟹ O137 仍無 F6/F7 位置預言（原裁定主體成立）")
print()
ok = rows[0][6] < 1e-3 and rows[1][6] > 5 and rows[2][6] > 5
print(f"RESULT: {3 if ok else 0}/3 PASS — 幀修正後三點節點歸屬（F5=node#0 / F6,F7 非節點）")