#!/usr/bin/env python3
"""
12_residual_signflip.py — O6 殘留 #2: 2°→3° 符號翻轉機制 (2026-12-25)
=====================================================================
問題: 節點 57 (冷色, hop=8) 在 0.5–2° 係負溫 (-5.76,-36.37,-15.37), 3–10° 轉正
      (+4.78,+8.21,...); 03_derivation §6 稱機制未解釋。

本 script 檢定「符號翻轉係普通零均值高斯場之尺度交叉」vs「節點 57 特殊」:
  A. 天空線基準: (2°,3°) 平滑圖逐像素 sign 翻轉率; 60 節點翻轉數
  B. 條件虛無檢定: 在 |T2 − T57(2°)| ≤ 1 μK 之像素中, T3 之分佈 vs T57(3°)=+4.78
  C. 細尺度掃描 (raw SMICA → 2.2/2.4/2.6/2.8°) 定出翻轉尺度 s*
  D. 局部結構: 2° 圖 3° 半徑內最低點位置/值 (局部冷核?)

輸出: data/s12_signflip_20261225.txt
"""
import os
import math
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u

# ── path prelude ──
import os as _os
_IDCM_REPO = _os.path.dirname(_os.path.abspath(__file__))
while not (_os.path.isdir(_os.path.join(_IDCM_REPO, 'open_problems_fresh'))
           and _os.path.isdir(_os.path.join(_IDCM_REPO, 'main_problems'))):
    _up = _os.path.dirname(_IDCM_REPO)
    if _up == _IDCM_REPO:
        break
    _IDCM_REPO = _up
# ────────────────

BASE = _IDCM_REPO + "/open_problems_fresh"
DATA = os.path.join(BASE, "o6_antipode_check/data")
CACHE = os.path.join(DATA, "audit_cache/cache_o3")  # symlinks -> o5 smooth_cache (同源)
RAWMAP = os.path.join(BASE, "o26_node57_region/data/smica_iqu_2048.fits")
NODES_F = os.path.join(BASE, "cmb_cold_spot/data/a5_nodes.txt")
OUT = os.path.join(DATA, "s12_signflip_20261225.txt")

lines = []


def emit(s=""):
    print(s)
    lines.append(s)


nodes = np.array([tuple(map(float, l.split())) for l in open(NODES_F) if l.strip()])
sc = SkyCoord(ra=nodes[:, 0] * u.deg, dec=nodes[:, 1] * u.deg, frame='icrs')
g = sc.galactic
l_deg, b_deg = g.l.deg, g.b.deg

emit("=" * 70)
emit("O6 殘留 #2 — 2°→3° 符號翻轉機制 (2026-12-25)")
emit("=" * 70)

m2 = hp.read_map(os.path.join(CACHE, "SMICA_2.0.fits"), field=0)
m3 = hp.read_map(os.path.join(CACHE, "SMICA_3.0.fits"), field=0)
ns = hp.get_nside(m2)
pix = hp.ang2pix(ns, l_deg, b_deg, lonlat=True)
T2 = m2[pix] * 1e6
T3 = m3[pix] * 1e6

# ---------- A. 天空基準 ----------
emit("\n### A. 天空線基準 (2°→3°) ###")
flipmask = (m2 < 0) != (m3 < 0)
sky_frac = float(flipmask.mean())
emit(f"sky: Npix={len(m2)}, sign-flip fraction = {sky_frac*100:.2f}%")
flip_nodes = [i for i in range(60) if (T2[i] < 0) != (T3[i] < 0)]
emit(f"60 節點 sign-flip: {len(flip_nodes)}/60  nodes={flip_nodes}")
emit(f"  (若隨機 ~ 60×{sky_frac:.3f} = {60*sky_frac:.1f})")
emit(f"節點 57: T2={T2[57]:+.2f}, T3={T3[57]:+.2f} → flip={flip_nodes and 57 in flip_nodes}")

# 60 節點在 2° 及 3° 之 sign 表
emit("\n60 節點 T2/T3 一覽 (flip 者 *):")
for i in range(60):
    star = "*" if ((T2[i] < 0) != (T3[i] < 0)) else " "
    emit(f"  {i:2d}{star} T2={T2[i]:+8.2f}  T3={T3[i]:+8.2f}")

# ---------- B. 條件虛無 ----------
emit("\n### B. 條件虛無檢定: 固定 T2 值帶, T3 分佈 ###")
for band in [0.5, 1.0, 2.0, 5.0]:
    sel = np.abs(m2 * 1e6 - T2[57]) <= band
    v = (m3[sel] * 1e6).astype(float)
    p_pos = float((v > 0).mean())
    mu, sd = float(v.mean()), float(v.std())
    z = (float(T3[57]) - mu) / sd if sd > 0 else float("nan")
    pct = float((v < T3[57]).mean() * 100)
    emit(f"band ±{band} μK: N={int(sel.sum())}, P(T3>0)={p_pos:.3f}, "
         f"T3 mean={mu:+.2f} std={sd:.2f}, T57 z={z:+.2f}, pct={pct:.1f}%")

# ---------- C. 細尺度掃描 ----------
emit("\n### C. 細尺度掃描 node57 (raw SMICA, 2.2–2.8°) ###")
raw = hp.read_map(RAWMAP, field=0)
p57 = hp.ang2pix(ns, l_deg[57], b_deg[57], lonlat=True)
fine_scales = [2.2, 2.4, 2.6, 2.8]
vals = {2.0: float(T2[57]), 3.0: float(T3[57])}
for s in fine_scales:
    sig = np.radians(s) / (2 * np.sqrt(2 * np.log(2)))
    ms = hp.remove_dipole(hp.smoothing(raw, sigma=sig))
    vals[s] = float(ms[p57] * 1e6)
    emit(f"  s={s:.1f}°: T57 = {vals[s]:+.2f} μK")
srt = sorted(vals.items())
emit("  curve: " + ", ".join(f"{k:.1f}°:{v:+.2f}" for k, v in srt))
# linear crossing between neighbours
cross = None
for (s1, v1), (s2, v2) in zip(srt[:-1], srt[1:]):
    if v1 < 0 <= v2:
        cross = s1 + (0 - v1) / (v2 - v1) * (s2 - s1)
        break
emit(f"  linear zero-crossing s* ≈ {cross:.2f}°" if cross else "  no sign crossing 2–3°")
del raw

# ---------- D. 局部結構 ----------
emit("\n### D. 局部結構 (2° 圖, 3° radius around node57) ###")
vec57 = hp.ang2vec(l_deg[57], b_deg[57], lonlat=True)
disc = hp.query_disc(ns, vec57, np.radians(3.0))
vv = m2[disc] * 1e6
imin = int(np.argmin(vv))
lmin, bmin = hp.pix2ang(ns, disc[imin], lonlat=True)
sep = math.degrees(math.acos(np.clip(np.dot(vec57, hp.ang2vec(lmin, bmin, lonlat=True)), -1, 1)))
emit(f"  2° 圖 3° 內: min={vv.min():+.2f} μK, max={vv.max():+.2f} μK, mean={vv.mean():+.2f}")
emit(f"  冷核位置: (l={lmin:.2f}, b={bmin:.2f}), 距 node57 = {sep:.2f}°")
emit(f"  node57 值 = {T2[57]:+.2f} (即全域 min 的 {T2[57]/vv.min()*100:.0f}%)")
emit(f"  3° 內 |T| > |T57| 之像素比例: {(np.abs(vv) > abs(T2[57])).mean()*100:.1f}%")

emit("\n" + "=" * 70)
emit("DONE")
open(OUT, "w").write("\n".join(lines) + "\n")
print("\n已存:", OUT)
