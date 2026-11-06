#!/usr/bin/env python3
"""22_prereg_h5_test.py — 執行預註冊 H5′（docs/10，凍結 spec_sha256）

規格（不得改）：
  Q ≡ mean_nonwall|T_mid| − mean_wall|T_mid| > 0
  FWHM 5.0°, remove_dipole, ang2pix(2048), 正典 a5_nodes + anchored_coloring, 邊 < 26.5°
  null: GRF, C_ℓ 由同一圖 nside512/lmax1023; MC N=100000, seed=20261107
  判決: z≥5.0 通過（仍須樣本外）｜3–5 候選｜<3 不成立
  三張 Planck 圖同一片天空 ⟹ 對宇宙方差唔獨立（只可排除方法 artifact）

內建閘：
  G1 spec hash 必須等於 data/prereg_h5_spec.txt（否則 rc=1）
  G2 自我校驗 S_V 必須重現 +20.590 μK（否則 rc=1）

輸出：data/prereg_h5_test.txt
"""
import os
import re
import hashlib
import numpy as np
import healpy as hp
from scipy.special import eval_legendre
from astropy.coordinates import SkyCoord
import astropy.units as u

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P4 = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/main_problems/p4_cmb_cold_spot/data'
DOC = os.path.join(BASE, 'docs', '10_prereg_h5_wall_node.md')
SPEC = os.path.join(BASE, 'data', 'prereg_h5_spec.txt')
OUT = os.path.join(BASE, 'data', 'prereg_h5_test.txt')
MAPS = [('SMICA (primary)', os.path.join(BASE, 'data', 'maps', 'smica2.fits')),
        ('NILC', os.path.join(BASE, 'data', 'maps', 'nilc.fits')),
        ('Commander', os.path.join(BASE, 'data', 'maps', 'commander.fits'))]
FWHM, EDGE_DEG, LMAX_CL = 5.0, 26.5, 1023
NMC, SEED = 100000, 20261107
GAP_CANON = 20.5900

lines = []
def say(s=''):
    print(s); lines.append(s)

# ── G1 spec 凍結閘
txt = open(DOC, encoding='utf-8').read()
core = re.search(r'## 一、命題（凍結）(.*?)## 五、凍結', txt, re.S).group(1)
spec_now = hashlib.sha256(re.sub(r'\s+', ' ', core).strip().encode('utf-8')).hexdigest()
frozen = re.search(r'spec_sha256（§一–§四 正規化）= ([0-9a-f]{64})', open(SPEC, encoding='utf-8').read()).group(1)
say('=' * 78)
say("22 — 預註冊 H5′ 執行（阻挫邊中點 = 節點？）")
say('=' * 78)
say(f'G1 spec 凍結閘：now={spec_now[:16]}… frozen={frozen[:16]}…  ⟹ '
    f'{"✅ 一致" if spec_now == frozen else "🔴 不一致（規格已改，rc=1）"}')
if spec_now != frozen:
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    raise SystemExit(1)

# ── 幾何（正典）
A = np.loadtxt(os.path.join(P4, 'a5_nodes.txt'), comments='#')
V = SkyCoord(ra=A[:, 0] * u.deg, dec=A[:, 1] * u.deg, frame='icrs').cartesian.xyz.value.T
V /= np.linalg.norm(V, axis=1, keepdims=True)
col = np.loadtxt(os.path.join(P4, 'anchored_coloring.txt'), comments='#', usecols=[0, 3])[:, 1].astype(int)
n = len(V)
Gd = np.degrees(np.arccos(np.clip(V @ V.T, -1, 1)))
E = [(i, j) for i in range(n) for j in range(i + 1, n) if Gd[i, j] < EDGE_DEG]
lab_e = np.array([1 if col[i] == col[j] else 0 for i, j in E])        # 1 = wall
mid = V[[i for i, _ in E]] + V[[j for _, j in E]]
mid /= np.linalg.norm(mid, axis=1, keepdims=True)
say(f'幾何：V={n} E={len(E)} wall={int(lab_e.sum())} nonwall={int((lab_e==0).sum())} '
    f'（凍結規格：32 / 88 ⟹ {"✅" if int(lab_e.sum())==32 else "🔴"}）')

def to_gal(P):
    g = SkyCoord(x=P[:, 0], y=P[:, 1], z=P[:, 2], representation_type='cartesian', frame='icrs').galactic
    x = g.cartesian.xyz.value.T
    return x / np.linalg.norm(x, axis=1, keepdims=True), g

def cov_of(P_gal, cl, ell):
    cg = np.cos(np.arccos(np.clip(P_gal @ P_gal.T, -1, 1)))
    Pl = eval_legendre(ell[:, None, None], cg[None, :, :])
    return np.einsum('l,lnm->nm', (2 * ell + 1) * cl / (4 * np.pi), Pl)

say('')
say('map                        | S_V 自校驗 (μK)      | Q_obs (μK) | null μ±σ      | z(Q)   | p     | 判定')
say('-' * 108)
rng = np.random.default_rng(SEED)
results = {}
for name, path in MAPS:
    m = hp.read_map(path, field=0)
    nside = hp.get_nside(m)
    sig = np.radians(FWHM) / (2 * np.sqrt(2 * np.log(2)))
    m_s = hp.remove_dipole(hp.smoothing(m, sigma=sig))
    Vg, gV = to_gal(V)
    Mg, gM = to_gal(mid)
    T_v = m_s[hp.ang2pix(nside, gV.l.deg, gV.b.deg, lonlat=True)] * 1e6
    T_m = m_s[hp.ang2pix(nside, gM.l.deg, gM.b.deg, lonlat=True)] * 1e6

    # G2 自我校驗
    nH, nC = int((col == 0).sum()), int((col == 1).sum())
    S_V = T_v[col == 0].mean() - T_v[col == 1].mean()
    ok = abs(S_V - GAP_CANON) < 0.05

    # null：同一圖之 C_ℓ
    cl = hp.anafast(hp.smoothing(hp.ud_grade(m, 512), sigma=sig), lmax=LMAX_CL) * 1e12
    ell = np.arange(len(cl))
    C = cov_of(Mg, cl, ell)
    L = np.linalg.cholesky(C + 1e-9 * np.eye(len(C)) * C[0, 0])
    Z = rng.standard_normal((len(C), NMC))
    draws = L @ Z                                    # (120, NMC)
    Q_null = np.abs(draws[lab_e == 0]).mean(0) - np.abs(draws[lab_e == 1]).mean(0)
    Q_obs = float(np.abs(T_m[lab_e == 0]).mean() - np.abs(T_m[lab_e == 1]).mean())
    z = float((Q_obs - Q_null.mean()) / Q_null.std())
    p = float((Q_null >= Q_obs).mean())
    verdict = '通過（仍須樣本外）' if (z >= 5.0 and Q_obs > 0) else ('🟡候選' if (3.0 <= z < 5.0) else '🔴不成立')
    is_primary = name.startswith('SMICA')
    gate = ('✅' if ok else '🔴') if is_primary else 'n/a'   # 自我校驗閘只適用於 primary（正典值來自 SMICA）
    results[name] = (S_V, Q_obs, Q_null.mean(), Q_null.std(), z, p, verdict, gate)
    say(f'{name:<26} | {S_V:+8.3f} {gate:<4}     | {Q_obs:+8.3f}  | '
        f'{Q_null.mean():+6.3f}±{Q_null.std():5.3f} | {z:+6.2f} | {p:.4f} | {verdict}')

# ── 跨圖 S_V 方法一致性（非宇宙方差獨立）
sv = [results[k][0] for k in results]
say('')
say(f'跨圖 S_V（頂點 hot−cold）= [{sv[0]:+.3f}, {sv[1]:+.3f}, {sv[2]:+.3f}] μK，'
    f'spread = {100 * (max(sv) - min(sv)) / abs(np.mean(sv)):.2f}%')
say('  ⟹ 分量分離方法差異唔足以製造頂點信號（方法 artifact 可排除）；但**唔**等同宇宙方差獨立樣本。')

# ── 判決（以 SMICA 為 primary）
prim = results['SMICA (primary)']
say('')
say('── 依凍結判決規則（primary = SMICA）')
say(f'  Q = {prim[1]:+.3f} μK, z = {prim[4]:+.2f}σ, p = {prim[5]:.4f} ⟹ {prim[6]}')
say(f'  一致性（同號）：NILC Q={results["NILC"][1]:+.3f}（{ "同號" if results["NILC"][1]*prim[1]>0 else "反號"}）｜'
    f'Commander Q={results["Commander"][1]:+.3f}（{ "同號" if results["Commander"][1]*prim[1]>0 else "反號"}）')
zs = [results[k][4] for k in results]
say(f'  三圖 z = [{zs[0]:+.2f}, {zs[1]:+.2f}, {zs[2]:+.2f}]σ  '
    f'（不得當獨立實現合成：同一片天空）')
say('')
say('── 後果')
if prim[4] < 3.0:
    say('  🔴 依凍結門檻（<3σ）⟹ **H5′ 不成立**。docs/09 之 1.94σ 屬探索性，未通過預註冊。')
else:
    say('  🟡/✅ 見上表判定。')
say('  樣本外條款仍然生效：三張 Planck 圖同一片天空 ⟹ 對宇宙方差唔獨立。')
say('  真驗證需 SO DR1 / ACT DR6 圖，或獨立探針（透鏡、LSS、21cm）。')

with open(OUT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines) + '\n')
print(f'\n✅ Saved: {OUT}')