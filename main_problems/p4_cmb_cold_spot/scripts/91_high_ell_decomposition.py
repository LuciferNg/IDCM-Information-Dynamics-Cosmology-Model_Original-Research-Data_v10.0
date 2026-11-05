#!/usr/bin/env python3
"""
91 — 高解析度 CMB 圖裡，漲落究竟係咩？
==========================================
用戶問：越新的 CMB 圖解析度越高，但高解析度漲落大部分係雜訊？星光/星系放射？

本檔用 Planck 實測分解（唔靠文獻印象）：
  對每個頻率圖 A 與 CMB 圖 S（SMICA）：
     C_ℓ^{cross} = (A×S)      ← 與 CMB 相關之部分
     C_ℓ^{auto}  = (A×A)
     CMB 比例   f(ℓ) = C_cross / C_S
     殘餘        R(ℓ) = C_auto − C_cross² / C_S   ← 前景 + 噪聲
  噪聲直接估計：差圖 (SEVEM−NILC)/√2 之功率譜（信號相消）

銀河面遮罩 |b| < 20°（所有圖同一遮罩，故比例仍有意義；未做 mode-coupling 去卷積）
輸出: data/high_ell_decomposition.txt
"""
import os
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(os.path.dirname(HERE), "data")
P14 = os.path.join(BASE, "main_problems/p14_global_routing_table/data/planck_pr3")
HFI = os.path.join(BASE, "open_problems_fresh/o27_node47_foreground/data")
NS, LMAX = 1024, 1500

# 遮罩：|b| > 20°
npix = hp.nside2npix(NS)
th, ph = hp.pix2ang(NS, np.arange(npix))
g = SkyCoord(ra=np.degrees(ph)*u.deg, dec=(90-np.degrees(th))*u.deg, frame='icrs').galactic
MASK = (np.abs(g.b.deg) > 20).astype(float)
print(f"遮罩 |b|>20°：保留 {MASK.mean()*100:.1f}% 天空")


def load(fn, folder):
    p = os.path.join(folder, fn)
    if not os.path.exists(p):
        return None
    m = hp.read_map(p, field=0, verbose=False)
    if hp.get_nside(m) != NS:
        m = hp.ud_grade(m, NS)
    m = hp.remove_dipole(m)
    return m[MASK.shape[0] == 0:] if False else m*1e6


print("讀圖…")
S = None
maps = {}
for name, fn, folder in [
        ("SMICA(CMB)", "smica2.fits", P14),
        ("SEVEM", "sevem.fits", P14),
        ("NILC", "nilc.fits", P14),
        ("100GHz", "HFI_SkyMap_100_2048_R3.01_full.fits", HFI),
        ("143GHz", "HFI_SkyMap_143_2048_R3.01_full.fits", HFI),
        ("217GHz", "HFI_SkyMap_217_2048_R3.01_full.fits", HFI),
        ("353GHz", "HFI_SkyMap_353_2048_R3.01_full.fits", HFI)]:
    m = load(fn, folder)
    if m is None:
        print(f"  {name}: 缺檔"); continue
    maps[name] = m
    print(f"  {name}: rms {np.std(m[MASK > 0]):.1f} μK")

S = maps["SMICA(CMB)"]


def cl(m):
    return hp.anafast(m*MASK, lmax=LMAX)


clS = cl(S)
print("計算功率譜…")
cls = {k: cl(v) for k, v in maps.items()}
clx = {k: hp.anafast(v*MASK, S*MASK, lmax=LMAX) for k, v in maps.items()}
noise = cl((maps["SEVEM"]-maps["NILC"])/np.sqrt(2))

BINS = [(2, 50), (50, 100), (100, 200), (200, 500), (500, 1000), (1000, 1500)]
row = {}
for k in maps:
    row[k] = {}
    for lo, hi in BINS:
        idx = slice(lo, hi)
        a = np.mean(cls[k][idx]); x = np.mean(clx[k][idx]); s = np.mean(clS[idx])
        f = x/s if s > 0 else np.nan
        r = a - x*x/s if s > 0 else np.nan
        row[k][(lo, hi)] = (a, f, r)
nb = {b: np.mean(noise[b[0]:b[1]]) for b in BINS}

print("\n=== C_ℓ（μK²，|b|>20°，未去卷積）===")
hdr = f"{'圖':>11} | " + " | ".join(f"{lo}-{hi}" for lo, hi in BINS)
print(hdr)
for k in maps:
    print(f"{k:>11} | " + " | ".join(f"{row[k][b][0]:9.1f}" for b in BINS))
print(f"{'噪聲(SEV−NIL)':>11} | " + " | ".join(f"{nb[b]:9.1f}" for b in BINS))

print("\n=== CMB 比例 f(ℓ) = C_cross / C_SMICA ===")
print(hdr)
for k in maps:
    if k == "SMICA(CMB)":
        continue
    print(f"{k:>11} | " + " | ".join(f"{100*row[k][b][1]:8.1f}%" for b in BINS))

print("\n=== 殘餘 R(ℓ) = C_auto − C_cross²/C_S（前景＋噪聲，μK²）===")
print(hdr)
for k in maps:
    if k == "SMICA(CMB)":
        continue
    print(f"{k:>11} | " + " | ".join(f"{row[k][b][2]:9.1f}" for b in BINS))

lines = ["# 91 — 高解析度漲落分解（Planck 實測）", "",
         f"nside {NS}, lmax {LMAX}, 遮罩 |b|>20°（保留 {MASK.mean()*100:.1f}% 天空），未去卷積", "",
         "## C_ℓ (μK²)", "", "| 圖 | " + " | ".join(f"{lo}-{hi}" for lo, hi in BINS) + " |",
         "|:--|" + ":--|"*len(BINS)]
for k in maps:
    lines.append(f"| {k} | " + " | ".join(f"{row[k][b][0]:.1f}" for b in BINS) + " |")
lines.append("| 噪聲(SEV−NIL)/√2 | " + " | ".join(f"{nb[b]:.1f}" for b in BINS) + " |")
lines += ["", "## CMB 比例 f(ℓ)", "", "| 圖 | " + " | ".join(f"{lo}-{hi}" for lo, hi in BINS) + " |",
          "|:--|" + ":--|"*len(BINS)]
for k in maps:
    if k == "SMICA(CMB)":
        continue
    lines.append(f"| {k} | " + " | ".join(f"{100*row[k][b][1]:.1f}%" for b in BINS) + " |")
lines += ["", "## 殘餘 R(ℓ)（前景＋噪聲）", "", "| 圖 | " + " | ".join(f"{lo}-{hi}" for lo, hi in BINS) + " |",
          "|:--|" + ":--|"*len(BINS)]
for k in maps:
    if k == "SMICA(CMB)":
        continue
    lines.append(f"| {k} | " + " | ".join(f"{row[k][b][2]:.1f}" for b in BINS) + " |")
open(os.path.join(DATA, "high_ell_decomposition.txt"), "w").write("\n".join(lines)+"\n")
print("\nwrote data/high_ell_decomposition.txt")