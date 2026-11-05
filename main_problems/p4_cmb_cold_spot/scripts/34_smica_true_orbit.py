#!/usr/bin/env python3
# ⚠️ SUPERSEDED (2026-11-05 audit) — 基於換錯圖之分支
# 本檔用 data/a5_nodes_true.txt = truncated dodecahedron（degree 3 / 90 邊），
# 於 2026-11-05 撤回：IDCM 正典 = Rhombicosidodecahedron（degree 4 / 120 邊）。
# 結果只作歷史，不得引用。見 docs/34_rid_correction.md。
"""
34 — 真 A₅ orbit (truncated dodecahedron) 之 SMICA 統計重算
=============================================================
上游修正後 (scripts/32,33): a5_nodes_true.txt 取代 a5_nodes.txt
  圖: 60v/90e/degree 3, 32 面 (20Δ + 12 十邊形), 邊 19.4682°×30 + 26.0914°×60

對照舊 (docs/20,21,22 數字): 120 邊, 阻挫 32, z=-3.25σ, p=0.0186, 錨點 -3.24

方法同 scripts/25 一致:
  SMICA 4.17° FWHM 平滑 + remove_dipole
  閾值建圖 → BFS 錨定著色 (節點0=冷) → 阻挫 = 同色邊
  排列檢驗 10000 次 / 隨機著色對照 5000 次 / 60 錨點對照
"""
import math, os
from collections import defaultdict, deque
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
rng = np.random.default_rng(42)

nodes = np.loadtxt(os.path.join(DATA, "a5_nodes_true.txt"))
print(f"真 orbit: {len(nodes)} 節點")

m = hp.read_map(os.environ.get('SMICA_MAP', '/tmp/smica2.fits'), field=0)
nside = hp.get_nside(m)
fwhm_rad = np.radians(4.17)
m_s = hp.remove_dipole(hp.smoothing(m, sigma=fwhm_rad / (2 * np.sqrt(2 * np.log(2)))))
print(f"SMICA nside={nside}, 4.17° 平滑後 std={m_s.std()*1e6:.1f} μK")

sc = SkyCoord(ra=nodes[:, 0] * u.deg, dec=nodes[:, 1] * u.deg, frame='icrs')
gal = sc.galactic
pix = hp.ang2pix(nside, gal.l.deg, gal.b.deg, lonlat=True)
T = m_s[pix] * 1e6
print(f"節點溫度: mean={T.mean():.2f}, std={T.std():.2f} μK")
print(f"節點 0 (冷斑): T = {T[0]:.2f} μK")

vecs = np.array([[math.cos(math.radians(d)) * math.cos(math.radians(r)),
                  math.cos(math.radians(d)) * math.sin(math.radians(r)),
                  math.sin(math.radians(d))] for r, d in nodes])

D = np.array([[math.degrees(math.acos(np.clip(v @ w, -1, 1))) for w in vecs] for v in vecs])
np.fill_diagonal(D, 999)
THRESH = 26.5
edges = [(i, j) for i in range(60) for j in range(i + 1, 60) if D[i, j] <= THRESH]
adj = defaultdict(set)
for i, j in edges:
    adj[i].add(j)
    adj[j].add(i)
print(f"圖: {len(edges)} 邊 (閾值 {THRESH}°)")


def bfs_color(anchor, adj, n=60):
    color = {anchor: 0}
    q = deque([anchor])
    while q:
        u = q.popleft()
        for w in adj[u]:
            if w not in color:
                color[w] = 1 - color[u]
                q.append(w)
    return {k: color.get(k, -1) for k in range(n)}


def frustration_of(color):
    return [(i, j) for i, j in edges if color[i] == color[j]]


color0 = bfs_color(0, adj)
fr = frustration_of(color0)
n_cold = sum(1 for v in color0.values() if v == 0)
print(f"錨定著色: 冷={n_cold}, 熱={60-n_cold}, 阻挫邊={len(fr)}")

dT_all = np.array([abs(T[i] - T[j]) for i, j in edges])
dT_fr = np.array([abs(T[i] - T[j]) for i, j in fr])
dT_norm = np.array([abs(T[i] - T[j]) for i, j in edges if (i, j) not in fr])
print(f"|ΔT|: 阻挫({len(dT_fr)}) mean={dT_fr.mean():.1f}; 正常({len(dT_norm)}) mean={dT_norm.mean():.1f}; 差異={dT_norm.mean()-dT_fr.mean():.1f} μK")

# 排列檢驗
obs = dT_norm.mean() - dT_fr.mean()
nf = len(dT_fr)
cnt = 0
diffs = np.empty(10000)
for k in range(10000):
    idx = rng.permutation(len(dT_all))
    d = dT_all[idx[nf:]].mean() - dT_all[idx[:nf]].mean()
    diffs[k] = d
    if d >= obs:
        cnt += 1
p_perm = (cnt + 1) / 10001
print(f"排列檢驗: p = {p_perm:.4f}, 隨機 mean={diffs.mean():.2f} std={diffs.std():.2f}, 觀測={obs:.1f} = {obs/diffs.std():.2f}σ")

# 隨機著色對照 (同 20/40 比例)
rand_means = np.empty(5000)
for k in range(5000):
    idx = rng.permutation(60)
    c = np.zeros(60, int)
    c[idx[:n_cold]] = 1
    same = [abs(T[i] - T[j]) for i, j in edges if c[i] == c[j]]
    rand_means[k] = np.mean(same) if same else 0
z_shuffle = (dT_fr.mean() - rand_means.mean()) / rand_means.std()
print(f"隨機著色({n_cold}/{60-n_cold}): mean={rand_means.mean():.1f}±{rand_means.std():.1f}; 錨定={dT_fr.mean():.1f}; z={z_shuffle:.2f}σ")

# 60 錨點對照
zs = []
for a in range(60):
    ca = bfs_color(a, adj)
    fa = [abs(T[i] - T[j]) for i, j in edges if ca[i] == ca[j]]
    zs.append((a, np.mean(fa) if fa else np.nan))
zs_arr = np.array([z for _, z in zs])
print(f"錨點阻挫 mean: min={np.nanmin(zs_arr):.1f} (節點 {zs[int(np.nanargmin(zs_arr))][0]}), max={np.nanmax(zs_arr):.1f}, mean={np.nanmean(zs_arr):.1f}")

# 邊長 vs |ΔT|
e19 = [abs(T[i] - T[j]) for i, j in edges if abs(D[i, j] - 19.468175) < 1e-3]
e26 = [abs(T[i] - T[j]) for i, j in edges if abs(D[i, j] - 26.091352) < 1e-3]
print(f"|ΔT| by 邊距: 19.4682° ({len(e19)}) mean={np.mean(e19):.1f}; 26.0914° ({len(e26)}) mean={np.mean(e26):.1f}")

lines = [
    "# 34 — 真 A₅ orbit (truncated dodecahedron) SMICA 統計重算",
    f"節點: a5_nodes_true.txt (60), 圖 {len(edges)} 邊 (閾值 {THRESH}°)",
    f"SMICA 4.17° 平滑: 節點 mean={T.mean():.2f} std={T.std():.2f} μK; 節點0(冷斑)={T[0]:.2f} μK",
    f"錨定 BFS 著色: 冷={n_cold} 熱={60-n_cold} 阻挫={len(fr)}",
    f"|ΔT|: 阻挫={dT_fr.mean():.1f} 正常={dT_norm.mean():.1f} 差異={obs:.1f} μK",
    f"排列檢驗: p={p_perm:.4f}, {obs/diffs.std():.2f}σ",
    f"隨機著色({n_cold}/{60-n_cold}): {rand_means.mean():.1f}±{rand_means.std():.1f}, z={z_shuffle:.2f}σ",
    f"60 錨點阻挫: min={np.nanmin(zs_arr):.1f} (節點{zs[int(np.nanargmin(zs_arr))][0]}), max={np.nanmax(zs_arr):.1f}",
    f"邊距 |ΔT|: 19.4682°={np.mean(e19):.1f} vs 26.0914°={np.mean(e26):.1f}",
    "舊 (錯 orbit, docs/20-22): 120 邊, 阻挫 32, 冷30/熱30, z=-3.25σ, p=0.0186, 錨點 -3.24",
]
with open(os.path.join(DATA, "smica_true_orbit_stats.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\nwrote data/smica_true_orbit_stats.txt")