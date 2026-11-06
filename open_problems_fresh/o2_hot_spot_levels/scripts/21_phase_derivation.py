#!/usr/bin/env python3
"""21_phase_derivation.py — 攻「面心／邊中點之相能否由結構導出」（2026-11-06）

問題
----
`docs/08` 量到面心／邊中點兩族與頂點**反相**（−1.1/−1.2σ）。但「反相」係後驗觀察。
本支問：**結構上（唔靠數據）有冇一條唯一嘅續延規則？** 若有，其預測符號係咩？

結構層次（逐層判定）
--------------------
D1 **orbit 層**：60 頂點 = 單一 A₅ orbit（傳遞）。邊 120 = 2 個 orbit（各 60：Δ□邊 / □⬠邊）；
   面 62 = 20Δ + 30□ + 12⬠（各自 orbit）。⟹ 場只定義在 60-orbit 上；面/邊**非同一 orbit**，
   故「面心之相」唔可以由 orbit 結構本身給出 —— 呢一層係 no-go。
D2 **調和/重心續延**：面心 = 其頂點之平均 ⟹ 奇面（Δ,⬠）取多數色；**偶面 2−2 = 節點（場值 ≈0）**。
   邊中點：同色對（wall）→ 腹點（取該色）；異色對（non-wall）→ 節點（≈0）。
D3 **Z₂ 規範場（plaquette 乘積）**：面 = ∏ 頂點 σ ⟹ 2−1 分裂時取**少數色**（與 D2 相反），
   4 頂點面（□）乘積恆 +1（另一種退化）。

三層給出**互相排斥**的符號 ⟹ 唔可以「唯一導出」；但可以把它們當**有限假設族**一齊檢定，
並用 look-elsewhere 校正。同時 D2 給出一個**非均值型**硬預測：
  節點（□面心、non-wall 中點）之 |T| 應**小於**腹點（Δ/⬠面心、wall 中點）。

方法
----
5 個由結構決定的統計量（符號全部先定），GRF 蒙地卡羅 null（N=10⁴，由觀測 C_ℓ 建 242 點協方差）。
多重比較：Bonferroni(5) 與 max-|z| 置換 p。
輸出：data/phase_derivation.txt
"""
import os
import numpy as np
import healpy as hp
from scipy.special import eval_legendre
from astropy.coordinates import SkyCoord
import astropy.units as u

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P4 = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/main_problems/p4_cmb_cold_spot/data'
OUT = os.path.join(BASE, 'data', 'phase_derivation.txt')
SMICA = os.path.join(BASE, 'data', 'maps', 'smica2.fits')
FWHM, EDGE_DEG, LMAX_CL = 5.0, 26.5, 1023
GAP_CANON = 20.5900
NMC = 10000
RNG = np.random.default_rng(20261106)

lines = []
def say(s=''):
    print(s); lines.append(s)

# ── 幾何
A = np.loadtxt(os.path.join(P4, 'a5_nodes.txt'), comments='#')
V = SkyCoord(ra=A[:, 0] * u.deg, dec=A[:, 1] * u.deg, frame='icrs').cartesian.xyz.value.T
V /= np.linalg.norm(V, axis=1, keepdims=True)
col = np.loadtxt(os.path.join(P4, 'anchored_coloring.txt'), comments='#', usecols=[0, 3])[:, 1].astype(int)
n = len(V)
Gd = np.degrees(np.arccos(np.clip(V @ V.T, -1, 1)))
adj = [sorted(np.where((Gd[i] < EDGE_DEG) & (np.arange(n) != i))[0].tolist()) for i in range(n)]
E = [(i, j) for i in range(n) for j in adj[i] if i < j]

rot = {}
for i in range(n):
    nrm = V[i]
    e1 = np.cross(nrm, [0., 0., 1.])
    if np.linalg.norm(e1) < 1e-8:
        e1 = np.cross(nrm, [1., 0., 0.])
    e1 /= np.linalg.norm(e1); e2 = np.cross(nrm, e1)
    lst = [((np.arctan2((V[j] - (V[j] @ nrm) * nrm) @ e2, (V[j] - (V[j] @ nrm) * nrm) @ e1)) % (2 * np.pi), j)
           for j in adj[i]]
    lst.sort(); rot[i] = [j for _, j in lst]
visited, faces = set(), []
for (a, b) in E:
    for start in ((a, b), (b, a)):
        if start in visited:
            continue
        cyc, cur = [], start
        while cur not in visited:
            visited.add(cur); cyc.append(cur[0])
            i, j = cur; ring = rot[j]
            cur = (j, ring[(ring.index(i) + 1) % len(ring)])
            if cur == start:
                break
        if len(cyc) >= 3:
            faces.append(cyc)
uniq = {}
for f in faces:
    uniq[tuple(sorted(f))] = f
faces = list(uniq.values())

# ── 取樣（與 01 同管線）
m = hp.read_map(SMICA, field=0)
nside = hp.get_nside(m)
sig_rad = np.radians(FWHM) / (2 * np.sqrt(2 * np.log(2)))
m_s = hp.remove_dipole(hp.smoothing(m, sigma=sig_rad))
def to_gal(P):
    g = SkyCoord(x=P[:, 0], y=P[:, 1], z=P[:, 2], representation_type='cartesian', frame='icrs').galactic
    return g
def sample(P):
    g = to_gal(P)
    pix = hp.ang2pix(nside, g.l.deg, g.b.deg, lonlat=True)
    return m_s[pix] * 1e6
def gal_xyz(P):
    q = to_gal(P).cartesian.xyz.value.T
    return q / np.linalg.norm(q, axis=1, keepdims=True)

mid_pts = V[[i for i, _ in E]] + V[[j for _, j in E]]
mid_pts /= np.linalg.norm(mid_pts, axis=1, keepdims=True)
face_pts = np.array([V[list(f)].mean(0) / np.linalg.norm(V[list(f)].mean(0)) for f in faces])
# 點集：0-59 頂點、60-179 中點、180-241 面心
P_all = np.vstack([V, mid_pts, face_pts])
T_all = sample(P_all)
T_v, T_e, T_f = T_all[:n], T_all[n:n + len(E)], T_all[n + len(E):]
Pg = gal_xyz(P_all)

# ── GRF 協方差
cl = hp.anafast(hp.smoothing(hp.ud_grade(m, 512), sigma=sig_rad), lmax=LMAX_CL) * 1e12
ell = np.arange(len(cl))
Gm = np.degrees(np.arccos(np.clip(Pg @ Pg.T, -1, 1)))
C = np.empty((len(Pg), len(Pg)))
for i in range(len(Pg)):
    ci = np.cos(np.radians(Gm[i]))
    C[i] = [np.sum((2 * ell + 1) * cl * eval_legendre(ell, ci[j])) / (4 * np.pi) for j in range(len(Pg))]

# ── 自校驗：S_V
nH, nC = int((col == 0).sum()), int((col == 1).sum())
wV = np.zeros(len(P_all)); wV[:n] = np.where(col == 0, 1.0 / nH, -1.0 / nC)
S_V = float(wV @ T_all); sd_V = float(np.sqrt(wV @ C @ wV))
say('=' * 76)
say('21 — 面心／邊中點之相：結構可否導出？（三層判定 + 有限假設族檢定）')
say('=' * 76)
say(f'圖：V={n} E={len(E)} F={len(faces)} | 邊 orbit（兩殼）| S_V 自校驗 = {S_V:+.3f} μK '
    f'(正典 {GAP_CANON:+.3f}, Δ={S_V-GAP_CANON:+.2e})  z={S_V/sd_V:+.2f}σ')
if abs(S_V - GAP_CANON) > 0.05:
    say('🔴 自我校驗失敗 ⟹ 中止')
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    raise SystemExit(1)

# ── 標籤
lab_v = col.copy()                                   # 1 cold / 0 hot
lab_e = np.array([1 if lab_v[i] == lab_v[j] else 0 for i, j in E])   # 1 = wall（同色 = 阻挫）
face_size = np.array([len(f) for f in faces])
face_cold = np.array([int((lab_v[list(f)] == 1).sum()) for f in faces])
face_n = face_size
odd = face_size % 2 == 1
maj = np.where(face_cold > face_n / 2, 1, np.where(face_cold < face_n / 2, 0, -1))   # -1 = tie/節點
wall_hot = np.array([1 if (lab_v[i] == 0 and lab_v[j] == 0) else 0 for i, j in E])
wall_cold = np.array([1 if (lab_v[i] == 1 and lab_v[j] == 1) else 0 for i, j in E])
nonwall = lab_e == 0
wall = lab_e == 1

say('')
say('── 結構標籤統計')
say(f'  邊：wall（同色/阻挫）= {int(wall.sum())}（其中 hot-hot {int(wall_hot.sum())} / cold-cold {int(wall_cold.sum())}）'
    f'｜non-wall（異色）= {int(nonwall.sum())}')
say(f'  面：奇面（Δ 20 + ⬠ 12）= {int(odd.sum())}（多數色 cold {int((maj[odd]==1).sum())} / hot {int((maj[odd]==0).sum())}）'
    f'｜偶面 □ 2−2 節點 = {int((~odd).sum())}')

# ── 5 個結構決定統計量（符號先定）
def wvec(idx_pos, idx_neg):
    w = np.zeros(len(P_all))
    if len(idx_pos):
        w[idx_pos] += 1.0 / len(idx_pos)
    if len(idx_neg):
        w[idx_neg] -= 1.0 / len(idx_neg)
    return w

iF = np.arange(len(faces)) + n + len(E)
HYP = {}
# H1 D2 調和續延：奇面 多數色 hot − cold   > 0
HYP['H1 面心多數色 hot−cold (D2)'] = (wvec(iF[odd & (maj == 0)], iF[odd & (maj == 1)]), +1)
# H2 D3 plaquette 乘積：奇面 少數色熱 = 多數色冷 ⟹ 反向
HYP['H2 面心少數色 hot−cold (D3)'] = (wvec(iF[odd & (maj == 1)], iF[odd & (maj == 0)]), +1)
# H3 D2 腹點：wall 中點繼承端點色（hot-hot vs cold-cold）
ie = np.arange(len(E)) + n
HYP['H3 wall 中點 hot−hot vs cold−cold'] = (wvec(ie[wall_hot == 1], ie[wall_cold == 1]), +1)
# H4 D2 節點硬預測：|T| 偶面(□節點) < |T| 奇面(腹點)
#     以均值差表示（非 |T| 線性 ⟹ 用 MC null 判）
# ── MC null
L = np.linalg.cholesky(C + 1e-9 * np.eye(len(C)) * C[0, 0])
def mc_null(stat_fn, n_draw=NMC):
    out = np.empty(n_draw)
    for k in range(n_draw):
        out[k] = stat_fn(L @ RNG.standard_normal(len(P_all)))
    return out

say('')
say('── 假設族檢定（GRF MC null，N=10⁴；符號全部先定）')
res = {}
for name, (w, sgn) in HYP.items():
    val = float(w @ T_all); sd = float(np.sqrt(w @ C @ w)); z = val / sd
    nl = mc_null(lambda x: float(w @ x))
    p_one = float((nl * sgn >= val * sgn).mean())
    res[name] = (val, sd, z, p_one)
    say(f'  {name:<34} 值={val:+8.3f}  SD={sd:6.3f}  z={z:+6.2f}σ  p(定向)={p_one:.4f}')

# ── 節點/腹點 |T| 硬預測
def stat_node_mag(x):
    Tf, Te = x[iF], x[ie]
    return np.mean(np.abs(Tf[odd])) - np.mean(np.abs(Tf[~odd]))    # >0：奇面(腹點) 幅度大於 □(節點)
def stat_edge_node(x):
    Te = x[ie]
    return np.mean(np.abs(Te[wall])) - np.mean(np.abs(Te[nonwall]))  # >0：wall(腹點) 幅度大於 non-wall(節點)
obs_f = stat_node_mag(T_all); obs_e = stat_edge_node(T_all)
null_f = mc_null(stat_node_mag); null_e = mc_null(stat_edge_node)
for nm, obs, nl in (('H4 |T| 奇面 > □面（□=節點）', obs_f, null_f),
                    ('H5 |T| wall > non-wall（non-wall=節點）', obs_e, null_e)):
    z = (obs - nl.mean()) / nl.std()
    p = float((nl >= obs).mean())
    res[nm] = (obs, nl.std(), z, p)
    say(f'  {nm:<34} 值={obs:+8.3f}  null={nl.mean():+7.3f}±{nl.std():5.3f}  z={z:+6.2f}σ  p={p:.4f}')

# ── 多重比較
zs = np.array([v[2] for v in res.values()])
ps = np.array([v[3] for v in res.values()])
k = len(zs)
say('')
say(f'假設族 k = {k}')
say(f'  max|z| = {np.abs(zs).max():.2f}σ（{list(res)[int(np.argmax(np.abs(zs)))]}）')
say(f'  Bonferroni 校正 p = {min(1.0, ps.min()*k):.4f}（未校正 {ps.min():.4f}）')
# max-|z| null：由 MC 同步重算（用同一批 draws 已各自算過，這裡用近似：z 的分佈 ~ N(0,1) 相關結構未知）
say(f'  （max|z| 精確置換需同步 draws；此處用 Bonferroni 作保守上界）')

say('')
say('── 三層結構判定（重點，非統計）')
say('  D1 orbit 層 🔴 NO-GO：20Δ / 30□ / 12⬠ 與 120 邊各自成 orbit，場只定義在 60-orbit；')
say('     面心/邊中點**唔係**同一 orbit ⟹ 「相」冇 orbit 結構來源。')
say('  D2 調和續延：奇面多數色、□面 2−2 為節點；wall=腹點、non-wall=節點。')
say('  D3 Z₂ plaquette 乘積：2−1 分裂取少數色（與 D2 反），□ 恆 +1（退化）。')
say('  ⟹ 三層互斥 ⟹ **唔存在唯一結構續延**；只在「有限假設族 + 多重比較」層面可檢定。')

with open(OUT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines) + '\n')
print(f'\n✅ Saved: {OUT}')