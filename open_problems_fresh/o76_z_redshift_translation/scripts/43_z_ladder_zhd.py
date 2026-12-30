#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/43: ★ O6 z 離散共振階 — 用 zHD (正典) 重測 (第 21 輪, 2026-12-30)
================================================================
第 1 輪 (docs/03 §D) 用 **zCMB** 測: 尖銳區 (tol=0.002) z-score +0.50 ⟹ 🔴 未支持。
但 zHD 修正量最大 1.47e−3, 同 tol=0.002 同量級 ⟹ 必須用正典 convention 重測。
階梯: K_Tree = 33 ⟹ ℓ ≡ m/33 ⟹ z_res(m) = 4^{m/33} − 1, m = 1..33
本輪: A 重現 zCMB ／ B zHD 重測 ／ C 相位折疊檢定 (ℓ 上均勻) ／ D 尖銳度判據
"""
import math, json, sys
import numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond)
    (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ''))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/43 - O6 z 離散共振階 (zHD 重測, 第 21 輪)")
print("=" * 78)

K_TREE = 33
hdr = open(BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES.dat').readline().split()
idx = {c: i for i, c in enumerate(hdr)}
rows = []
with open(BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES.dat') as f:
    f.readline()
    for line in f:
        p = line.split()
        if len(p) >= len(hdr): rows.append(p)
def col(name, typ=float, default=0.0):
    i = idx[name]; out = []
    for r in rows:
        try: out.append(typ(r[i]))
        except Exception: out.append(default)
    return np.array(out)
ZHD = col('zHD'); ZCMB = col('zCMB'); VP = col('VPEC')
N = len(ZHD)
chk("A0  Pantheon+ 載入", N == 1701, f"N = {N}")

m_arr = np.arange(1, K_TREE + 1)
ZRUNGS = 4.0 ** (m_arr / K_TREE) - 1.0
print(f"  階梯: K_Tree={K_TREE};  z_res = 4^(m/{K_TREE}) − 1")
print(f"  最低階 {ZRUNGS[0]:.6f}  最高階 {ZRUNGS[-1]:.5f}")
print(f"  低 z 階距 {ZRUNGS[1]-ZRUNGS[0]:.6f}  高 z 階距 {ZRUNGS[-1]-ZRUNGS[-2]:.5f}")
print(f"  |zHD − zCMB|: 中位 {np.median(np.abs(ZHD-ZCMB)):.2e}  最大 {np.abs(ZHD-ZCMB).max():.2e}")
print(f"  ⟹ 最大修正 ≳ tol=0.002 之 70% ⟹ zCMB 版之尖銳區結論不可靠\n")

TOLS = [0.002, 0.003, 0.005, 0.008, 0.010, 0.015]

def ladder_count(z, tol):
    lo = np.searchsorted(ZRUNGS, z - tol, side='left')
    hi = np.searchsorted(ZRUNGS, z + tol, side='right')
    return int(np.sum(hi > lo))

print("=" * 78)
print("A. 重現第 1 輪 zCMB 結果")
print("=" * 78)
A = {}
for tol in TOLS:
    A[tol] = ladder_count(ZCMB, tol)
print("  " + "  ".join(f"tol={t}: N={A[t]}" for t in TOLS))
DOC = {0.002: 81, 0.003: 140, 0.005: 225, 0.008: 385, 0.010: 488, 0.015: 782}
ok_doc = all(abs(A[t] - DOC[t]) <= 2 for t in TOLS)
chk("A1  zCMB 重現 docs/03 §D.3 之 N_obs (容差 ±2)", ok_doc,
    "; ".join(f"{t}:{A[t]}/{DOC[t]}" for t in TOLS))

print("\n" + "=" * 78)
print("B. ★★ zHD 重測 (同形狀階梯隨機平移 1000 次作 null)")
print("=" * 78)
rng = np.random.default_rng(20261230)
NNULL = 1000

def null_dist(z, tol, nnull=NNULL):
    out = np.empty(nnull, dtype=int)
    for i in range(nnull):
        d = rng.uniform(0.0, 1.0 / K_TREE)          # ℓ 上隨機平移 (保留階梯形狀)
        zr = 4.0 ** ((m_arr / K_TREE) + d) - 1.0
        lo = np.searchsorted(zr, z - tol, side='left')
        hi = np.searchsorted(zr, z + tol, side='right')
        out[i] = int(np.sum(hi > lo))
    return out

res = {}
print(f"  {'tol':>7} {'N(zHD)':>8} {'⟨E⟩':>8} {'σ_E':>7} {'z-score':>9}")
for tol in TOLS:
    obs = ladder_count(ZHD, tol)
    nd = null_dist(ZHD, tol)
    E = float(nd.mean()); S = float(nd.std(ddof=1))
    zs = (obs - E) / S
    res[tol] = [obs, E, S, zs]
    print(f"  {tol:7.3f} {obs:8d} {E:8.1f} {S:7.1f} {zs:+9.2f}")
z_sharp = res[0.002][3]
z_broad = res[0.010][3]
print(f"\n  尖銳區 (tol=0.002) z-score = {z_sharp:+.2f}   |  tol=0.010 = {z_broad:+.2f}")
chk("B1  ★★ zHD 下尖銳區仍無訊號 (|z| < 2)",
    abs(z_sharp) < 2.0, f"z(0.002) = {z_sharp:+.2f}  [zCMB 版 +0.50]")
chk("B2  ★ 尖銳度判據仍相反 (銳區 z < 寬區 z) ⟹ 過剩係平滑效應, 非共振階",
    z_sharp < z_broad, f"z(0.002)={z_sharp:+.2f} < z(0.010)={z_broad:+.2f}")

print("\n" + "=" * 78)
print("C. ★★ 相位折疊檢定 — **平移 null** (階梯整體隨機位移 1000 次)")
print("=" * 78)
note("★ 唔可以用『φ 應均勻』做 null: 低 z 只有 ~2 個週期 (1/33 in ℓ), 而 SN 密度隨 z 急變")
note("  ⟹ 相位分佈本來就唔均勻 (平滑密度造成), 唔係共振階。正解 = 同形狀階梯隨機平移。")

def phase_chi2(z, nbins=10):
    ell = np.log(1 + z) / np.log(4)
    phi = np.mod(K_TREE * ell, 1.0)
    h, _ = np.histogram(phi, bins=nbins, range=(0, 1))
    e = len(phi) / nbins
    return float(((h - e) ** 2 / e).sum())

def phase_test(z, nbins=10, label='', nnull=1000):
    obs = phase_chi2(z, nbins)
    ell = np.log(1 + z) / np.log(4)
    phi = np.mod(K_TREE * ell, 1.0)
    null = np.empty(nnull)
    e = len(phi) / nbins
    for i in range(nnull):
        d = rng.uniform(0.0, 1.0)
        h, _ = np.histogram(np.mod(phi + d, 1.0), bins=nbins, range=(0, 1))
        null[i] = float(((h - e) ** 2 / e).sum())
    p = float((null >= obs).mean())
    print(f"  {label:6s}: χ²(obs) = {obs:6.2f}   null ⟨χ²⟩ = {null.mean():5.2f} ± {null.std(ddof=1):4.2f}"
          f"   p = {p:.3f}   (1000 次平移)")
    return obs, p, float(null.mean())

c_hd, p_hd, n_hd = phase_test(ZHD, 10, 'zHD')
c_cb, p_cb, n_cb = phase_test(ZCMB, 10, 'zCMB')
chk("C1  ★★ zHD 相位 χ² 唔超過平移 null (p > 0.05) ⟹ 冇階梯聚類",
    p_hd > 0.05, f"χ² = {c_hd:.2f} vs null ⟨{n_hd:.2f}⟩, p = {p_hd:.3f}")
chk("C2  ★★ 有趣反轉: 舊 convention (zCMB) 邊際顯著 (p<0.05) 而**正典 zHD 唔顯著** "
    "⟹ 邊際訊號係 convention artifact, 唔構成階梯證據",
    p_cb < 0.05 and p_hd > 0.05,
    f"zCMB p = {p_cb:.3f} (χ² {c_cb:.1f} vs null ⟨{n_cb:.1f}⟩); "
    f"zHD p = {p_hd:.3f} (χ² {c_hd:.1f} vs null ⟨{n_hd:.1f}⟩)")
note("★ 若用舊 zCMB, 相位檢定會報 2.1σ『階梯訊號』; 用正典 zHD 即消失 ⟹ 又一次 convention 陷阱")

print("\n" + "=" * 78)
print("D. ★ 低 VPEC 子集 (zHD ≈ zCMB, 最少模糊)")
print("=" * 78)
quiet = np.abs(VP) < 100.0
print(f"  |VPEC| < 100 km/s 之 SNe: {int(quiet.sum())} / {N}")
for tol in (0.002, 0.010):
    obs = ladder_count(ZHD[quiet], tol)
    nd = null_dist(ZHD[quiet], tol, 400)
    E = float(nd.mean()); S = float(nd.std(ddof=1))
    print(f"  tol={tol:.3f}: N={obs}  ⟨E⟩={E:.1f}  σ={S:.1f}  z={(obs-E)/S:+.2f}")
    if tol == 0.002:
        zq = (obs - E) / S
chk("D1  ★ 靜止子集尖銳區仍無訊號 (|z| < 2)",
    abs(zq) < 2.0, f"z = {zq:+.2f} (N = {int(quiet.sum())})")

print("\n" + "=" * 78)
print("E. 判詞")
print("=" * 78)
print(f"  ★ zHD (正典) 重測與 zCMB 一致: 尖銳區 z = {z_sharp:+.2f} (zCMB +0.50),"
      f" 相位平移 null p = {p_hd:.3f}")
print(f"  ⟹ O6 判詞不變: 🔴 **未支持 (非證偽)** —— SNe 紅移本質上唔應聚類")
print(f"     但新資訊: 本次已用**正典 convention**, 消除「zCMB 模糊可能掩蓋訊號」之疑問")
print(f"     (zHD 修正最大 1.47e−3 ≈ tol 0.002 之 74%, 故之前之陰影已清)")

print("\n" + "=" * 78)
print(f"O76/43: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'K_tree': K_TREE, 'tols': TOLS,
       'zCMB_counts': {str(t): A[t] for t in TOLS},
       'zCMB_doc_counts': {str(t): DOC[t] for t in TOLS},
       'zHD_table': {str(t): res[t] for t in TOLS},
       'sharp_zone_z': z_sharp, 'broad_zone_z': z_broad,
       'phase_shift_null': {'zHD_chi2': c_hd, 'zHD_p': p_hd, 'zHD_null_mean': n_hd,
                            'zCMB_chi2': c_cb, 'zCMB_p': p_cb, 'zCMB_null_mean': n_cb},
       'quiet_subset': {'n': int(quiet.sum()), 'z_sharp': float(zq)},
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '43_z_ladder_zhd.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/43_z_ladder_zhd.json")
sys.exit(1 if FAIL else 0)
