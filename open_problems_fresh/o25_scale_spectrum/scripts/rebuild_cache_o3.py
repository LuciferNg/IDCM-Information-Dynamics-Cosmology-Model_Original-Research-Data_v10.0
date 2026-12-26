#!/usr/bin/env python3
"""
rebuild_cache_o3.py — 重建 O25 主分析 cache (data/smooth_cache_o3/)
====================================================================
O3 邏輯: 10 尺度 × 3 地圖, nside=2048, RING, float32, remove_dipole。

★ 2026-12-26 路徑衛生修正（原寫 /tmp/cache_o3，違反「推導產物不出 repo」：
   SESSION_START.md 2026-10-02 幽靈交接 + register note 2026-10-02 所記 1 處 WRITE）:
   - 寫入 → 本 O `data/smooth_cache_o3/`（repo 內）
   - 讀取 → 本 O `data/raw_maps/`（symlink 指向唯讀上游 raw 地圖，唔複製）
   本檔為前置基建支（先跑本支，01–22 才可重跑）。

輸入（唯讀 symlink，住 data/raw_maps/）:
  - smica2.fits   -> open_problems_fresh/o2_hot_spot_levels/data/maps/smica2.fits (RING, 2.0GB)
  - nilc.fits     -> open_problems_fresh/o2_hot_spot_levels/data/maps/nilc.fits   (NESTED → n2r)
  - commander.fits-> open_problems_fresh/o2_hot_spot_levels/data/maps/commander.fits (NESTED → n2r)

平滑: hp.smoothing(sigma = fwhm/(2*sqrt(2ln2))) + remove_dipole
Cache 命名: SMICA_smooth{scale}.fits / NILC_{scale}.fits / Commander_{scale}.fits
"""
import healpy as hp
import numpy as np
import os, time

O25 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(O25, "data", "smooth_cache_o3")
RAW = os.path.join(O25, "data", "raw_maps")
os.makedirs(CACHE, exist_ok=True)

SCALES = [0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 4.17, 5.0, 7.0, 10.0]
RAWFILE = {"SMICA": "smica2.fits", "NILC": "nilc.fits", "Commander": "commander.fits"}
NESTED = {"SMICA": False, "NILC": True, "Commander": True}

print("載入 raw 地圖 (data/raw_maps/)...")
maps_raw = {}
for name, fn in RAWFILE.items():
    p = os.path.join(RAW, fn)
    m = hp.read_map(p, field=0, nest=NESTED[name])
    if NESTED[name]:
        m = hp.reorder(m, n2r=True)
    maps_raw[name] = m
print("  載入完成:", {k: hp.get_nside(v) for k, v in maps_raw.items()})


def cache_path(name, fw):
    if name == "SMICA":
        return os.path.join(CACHE, f"SMICA_smooth{fw}.fits")
    return os.path.join(CACHE, f"{name}_{fw}.fits")


def get_smoothed(name, fw):
    fname = cache_path(name, fw)
    if os.path.exists(fname):
        try:
            m = hp.read_map(fname)
            if hp.get_nside(m) == 2048 and len(m) == 50331648 and np.isfinite(m).all():
                print(f"[cache] {name} {fw}° 重用")
                return m
        except Exception:
            pass
    t0 = time.time()
    sigma = np.radians(fw) / (2 * np.sqrt(2 * np.log(2)))
    m = hp.remove_dipole(hp.smoothing(maps_raw[name], sigma=sigma))
    hp.write_map(fname, m.astype(np.float32), overwrite=True)
    print(f"[平滑] {name} {fw}° 完成 ({time.time() - t0:.0f}s)")
    return m


print("=" * 60)
t_start = time.time()
for fw in SCALES:
    for name in ["SMICA", "NILC", "Commander"]:
        get_smoothed(name, fw)
n = len([f for f in os.listdir(CACHE) if f.endswith(".fits")])
print(f"全部完成! 共用 {time.time() - t_start:.0f}s")
print(f"Cache 檔案數: {n}")