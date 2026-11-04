#!/usr/bin/env python3
"""
49 — P4 殘留 ①–④：手性偏轉 δ 掃描 + achiral 對照 + 最優 δ vs 2.6722° + 多重比較
================================================================================
① δ 掃描: 0 → 2.6722° → 5°（slerp 內插 RH↔chiral, 保持 node0 = 冷斑）
② achiral RH (δ=0) 對照: 若 achiral 統計同樣好 ⟹ chirality 無觀測依據
③ CMB 最優 δ vs 結構值 2.6722°
④ 多重比較校正（多統計量 × 多 δ）

節點集: a5_nodes = O137 官方 chiral 60-orbit（δ_struct = 2.6722°）
RH: O137 scripts/41 構造式（展開正二十面體）
統計量: 阻挫/正常 |ΔT| 差（BFS 錨定著色）、KS、MWU、能量距離
Null: 打亂 60 節點溫度 → 重跑同一 BFS（固定拓撲規則，無優化偏差）
"""
import math, os, itertools
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import deque
from scipy.stats import ks_2samp, mannwhitneyu

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
rng = np.random.default_rng(11)
phi = (1 + 5**0.5) / 2


def norm1(v):
    return v / np.linalg.norm(v)


def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


# ---------- RH 60 頂點（O137 scripts/41 構造式）----------
ico = set()
for b in [(0, 1, phi), (0, 1, -phi), (0, -1, phi), (0, -1, -phi)]:
    for p in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]:
        ico.add(tuple(round(b[i], 10) for i in p))
ICO = np.array(sorted(ico), float)
ICO = ICO / np.linalg.norm(ICO[0])
dd = np.linalg.norm(ICO[:, None, :] - ICO[None, :, :], axis=2)
ee = np.min(dd[dd > 1e-9])
faces = [c for c in itertools.combinations(range(12), 3)
         if all(abs(dd[i, j] - ee) < 1e-6 for i, j in itertools.combinations(c, 2))]
R_rh = 2 * math.sqrt(11 + 4 * math.sqrt(5)) / 2
cos3 = math.sqrt(R_rh**2 - (2/math.sqrt(3))**2) / R_rh
th3 = math.acos(cos3)
pts = []
for f in faces:
    c = ICO[list(f)].sum(0); c /= np.linalg.norm(c)
    for i in f:
        v = ICO[i]; p = v - (v @ c) * c; p /= np.linalg.norm(p)
        pts.append(math.cos(th3)*c + math.sin(th3)*p)
uniq = []
for p in pts:
    if not any(np.allclose(p, q, atol=1e-9) for q in uniq):
        uniq.append(p)
RH = np.array([norm1(p) for p in uniq])
print(f"RH 頂點 = {len(RH)}")

# ---------- chiral orbit (O137 官方) ----------
CH = np.load(os.path.join("/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat",
                          "open_problems_fresh/o137_cy3_topological_resonance/data/a5_nodes_unit.npy"))
print(f"chiral orbit = {CH.shape}")

# a5_nodes.txt 是否同 CH 同序（P4 用 txt）
txt = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
Vt = np.array([norm1([math.cos(math.radians(b))*math.cos(math.radians(a)),
                      math.cos(math.radians(b))*math.sin(math.radians(a)),
                      math.sin(math.radians(b))]) for a, b in txt[:, :2]])
same = np.allclose(np.sort(Vt, axis=0), np.sort(CH, axis=0), atol=1e-6)
print(f"a5_nodes.txt ≡ O137 npy: {same} (同點集, 次序可能不同)")

# 用 txt 版本（node0 = 冷斑），配對 RH
Dcr = np.array([[ang(CH[i], RH[j]) for j in range(60)] for i in range(60)])
print(f"CH→RH 最近距離: min {Dcr.min(axis=1).min():.6f}° max {Dcr.max(axis=1).max():.6f}° (應 2.6722)")
pair = Dcr.argmin(axis=1)
print(f"配對唯一性: {len(set(pair.tolist()))} 個不同 RH 頂點 (應 60)")

# 用 txt 次序重排 RH
Dt_r = np.array([[ang(Vt[i], RH[j]) for j in range(60)] for i in range(60)])
pair_t = Dt_r.argmin(axis=1)
print(f"txt→RH 配對: {len(set(pair_t.tolist()))} 不同; 最近距離 mean {Dt_r.min(axis=1).mean():.6f}°")
RH_al = RH[pair_t]

# ---------- slerp ----------
def slerp(a, b, t):
    c = np.clip(np.dot(a, b), -1, 1)
    th = math.acos(c)
    if th < 1e-12:
        return a.copy()
    return (math.sin((1-t)*th)*a + math.sin(t*th)*b) / math.sin(th)


DELTA_STRUCT = 2.6722
deltas = [0.0, 0.5, 1.0, 1.5, 2.0, DELTA_STRUCT, 3.5, 5.0]


def nodes_at(delta):
    t = delta / DELTA_STRUCT if DELTA_STRUCT > 0 else 0.0
    return np.array([norm1(slerp(RH_al[i], Vt[i], t)) for i in range(60)])


# ---------- SMICA ----------
m = hp.read_map(os.environ.get('SMICA_MAP', '/tmp/smica2.fits'), field=0)
nside = hp.get_nside(m)
m_s = hp.remove_dipole(hp.smoothing(m, sigma=np.radians(4.17)/(2*np.sqrt(2*np.log(2)))))


def T_of(V):
    ra = np.degrees(np.arctan2(V[:, 1], V[:, 0])) % 360
    dec = np.degrees(np.arcsin(np.clip(V[:, 2], -1, 1)))
    gal = SkyCoord(ra=ra*u.deg, dec=dec*u.deg, frame='icrs').galactic
    return m_s[hp.ang2pix(nside, gal.l.deg, gal.b.deg, lonlat=True)] * 1e6


def graph_of(V, thresh=28.0):
    n = len(V)
    D = np.array([[ang(V[i], V[j]) for j in range(n)] for i in range(n)])
    np.fill_diagonal(D, 999)
    E = [(i, j) for i in range(n) for j in range(i+1, n) if D[i, j] <= thresh]
    return E, D


def bfs_col(E, n):
    adj = {i: set() for i in range(n)}
    for i, j in E:
        adj[i].add(j); adj[j].add(i)
    col = np.full(n, -1, int); col[0] = 0; q = deque([0])
    while q:
        i = q.popleft()
        for j in adj[i]:
            if col[j] < 0:
                col[j] = 1 - col[i]; q.append(j)
    return col


def energy_stat(a, b):
    """Energy distance (1D), 容許不同樣本數"""
    a = np.asarray(a, float); b = np.asarray(b, float)
    cross = np.abs(a[:, None] - b[None, :]).mean()
    aa = np.abs(a[:, None] - a[None, :]).mean()
    bb = np.abs(b[:, None] - b[None, :]).mean()
    return 2*cross - aa - bb


def one_delta(delta, nperm=150):
    V = nodes_at(delta)
    E, D = graph_of(V)
    deg = np.zeros(60, int)
    for i, j in E:
        deg[i] += 1; deg[j] += 1
    ok_graph = (len(E) == 120 and set(deg.tolist()) == {4})
    T = T_of(V)
    col = bfs_col(E, 60)
    if (col < 0).any():
        return None
    fr = np.array([abs(T[i]-T[j]) for i, j in E if col[i] == col[j]])
    nm = np.array([abs(T[i]-T[j]) for i, j in E if col[i] != col[j]])
    obs = dict(delta=delta, nE=len(E), ok=ok_graph, nfr=len(fr),
               mfr=fr.mean(), mnm=nm.mean(), diff=nm.mean()-fr.mean(),
               ks=ks_2samp(fr, nm).statistic, ksp=ks_2samp(fr, nm).pvalue,
               mwu=mannwhitneyu(fr, nm, alternative='less').pvalue,
               en=energy_stat(fr, nm), node0=T[0], tstd=T.std())
    null = []
    for _ in range(nperm):
        Tp = rng.permutation(T)
        c = bfs_col(E, 60)
        f2 = np.array([abs(Tp[i]-Tp[j]) for i, j in E if c[i] == c[j]])
        n2 = np.array([abs(Tp[i]-Tp[j]) for i, j in E if c[i] != c[j]])
        null.append(n2.mean() - f2.mean())
    null = np.array(null)
    obs["null_mean"] = null.mean(); obs["null_std"] = null.std()
    obs["p_perm"] = (np.sum(null >= obs["diff"]) + 1) / (nperm + 1)
    obs["z"] = (obs["diff"] - null.mean()) / null.std() if null.std() > 0 else np.nan
    return obs


print(f"\n{'δ(°)':>6} | {'E':>4} | {'阻挫':>4} | {'ΔT阻挫':>7} | {'ΔT正常':>7} | {'Δ':>7} | {'null':>13} | {'p':>7} | {'z':>6} | KS p")
rows = []
for dl in deltas:
    r = one_delta(dl)
    if r is None:
        print(f"{dl:6.2f} | 圖非 4-正則/120 邊 (跳過: E={r})")
        continue
    rows.append(r)
    print(f"{r['delta']:6.2f} | {r['nE']:4d} | {r['nfr']:4d} | {r['mfr']:7.2f} | {r['mnm']:7.2f} | "
          f"{r['diff']:+7.2f} | {r['null_mean']:+6.2f}±{r['null_std']:4.2f} | {r['p_perm']:7.4f} | "
          f"{r['z']:+6.2f} | {r['ksp']:.5f}")

# ---------- ④ 多重比較 ----------
ps = [r['p_perm'] for r in rows]
print(f"\n④ 多重比較 ({len(ps)} 個 δ 檢驗):")
print(f"   最小 p = {min(ps):.4f} @ δ = {rows[int(np.argmin(ps))]['delta']}°")
print(f"   Bonferroni 門檻 (0.05/{len(ps)}) = {0.05/len(ps):.4f}")
bp = min(1.0, min(ps)*len(ps))
print(f"   Bonferroni 校正後 p = {bp:.4f}")
# 統計量家族
best = min(rows, key=lambda r: r['p_perm'])
print(f"\n   各統計量 @ δ={best['delta']}°: perm p={best['p_perm']:.4f}, KS p={best['ksp']:.2e}, "
      f"MWU p={best['mwu']:.2e}, Energy={best['en']:.3f}")
n_tests = len(rows) * 4  # 4 統計量
print(f"   全家族 ({n_tests} tests) Bonferroni = {min(1.0, best['p_perm']*n_tests):.4f}")

lines = [
    "# 49 — P4 殘留 ①–④：δ 掃描 / achiral / 最優 δ / 多重比較",
    f"δ_struct = 2.6722° (O137 docs/28); RH 由 O137 scripts/41 構造式重建 ({len(RH)} 頂點)",
    "a5_nodes.txt ≡ O137 a5_nodes_unit.npy (同點集)",
    f"CH→RH 位移: {Dcr.min(axis=1).min():.6f}–{Dcr.max(axis=1).max():.6f}° (均勻 = 2.6722)",
    "",
    "| δ(°) | E | 阻挫 | ΔT阻挫 | ΔT正常 | Δ | null | p_perm | z | KS p |",
    "|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|",
] + [f"| {r['delta']:.2f} | {r['nE']} | {r['nfr']} | {r['mfr']:.2f} | {r['mnm']:.2f} | {r['diff']:+.2f} | "
     f"{r['null_mean']:+.2f}±{r['null_std']:.2f} | {r['p_perm']:.4f} | {r['z']:+.2f} | {r['ksp']:.2e} |" for r in rows] + [
    "",
    f"最小 p = {min(ps):.4f} @ δ={rows[int(np.argmin(ps))]['delta']}°; Bonferroni({len(ps)}) = {bp:.4f}",
    f"全家族 {n_tests} tests Bonferroni = {min(1.0, best['p_perm']*n_tests):.4f}",
]
with open(os.path.join(DATA, "delta_scan.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\nwrote data/delta_scan.txt")