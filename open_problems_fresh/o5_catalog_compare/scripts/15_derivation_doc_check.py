#!/usr/bin/env python3
"""
O5 Step 15: 推導文檔層核對器 (doc-claim verify)
=================================================
為 02_derivation_* … 09_derivation_* 八份推導文檔提供可重跑核對。

A 存在性 : 8 份文檔存在且 >800 chars
B needle : 每份文檔關鍵數值逐項 in text
C 獨立重算: 由節點檔／match_results.json／目錄從頭算（唔靠文檔自證）
D 撤回語境: 舊錯值必須連（撤回|禁引|作廢|假陽性）字樣
E 溯源 : 每份文檔提及支撐腳本且腳本存在

RESULT: n/m PASS; exit 1 if any FAIL.
"""
import os, json, math, ast

_IDCM_REPO = os.path.dirname(os.path.abspath(__file__))
while not (os.path.isdir(os.path.join(_IDCM_REPO, 'open_problems_fresh'))
           and os.path.isdir(os.path.join(_IDCM_REPO, 'main_problems'))):
    _up = os.path.dirname(_IDCM_REPO)
    if _up == _IDCM_REPO:
        break
    _IDCM_REPO = _up

import numpy as np

BASE = _IDCM_REPO + '/open_problems_fresh/o5_catalog_compare'
NODES = np.loadtxt(f'{BASE}/../cmb_cold_spot/data/a5_nodes.txt')
HIT_RADIUS = 5.0
N_ROT = 1000

passes, fails = [], []

def chk(name, cond, detail=""):
    (passes if cond else fails).append(name)
    print(("OK   " if cond else "FAIL ") + name + ("  " + str(detail) if detail else ""))

def read(fn):
    p = os.path.join(BASE, fn)
    return open(p, encoding='utf-8').read() if os.path.exists(p) else None

# ── node vectors ───────────────────────────────────────────────────────────
nra = np.radians(NODES[:, 0]); ndec = np.radians(NODES[:, 1])
NV = np.stack([np.cos(ndec)*np.cos(nra), np.cos(ndec)*np.sin(nra), np.sin(ndec)], axis=1)

def unit(ra, dec):
    ra, dec = math.radians(ra), math.radians(dec)
    return np.array([math.cos(dec)*math.cos(ra), math.cos(dec)*math.sin(ra), math.sin(dec)])

def nearest(ra, dec):
    d = np.degrees(np.arccos(np.clip(NV @ unit(ra, dec), -1, 1)))
    k = int(np.argmin(d))
    return k, float(d[k])

# ── A: existence ───────────────────────────────────────────────────────────
DOCS = [
    '02_derivation_geometry_coverage.md',
    '03_derivation_catalog_construction.md',
    '04_derivation_match_statistics.md',
    '05_derivation_rotation_null.md',
    '06_derivation_cross_scale.md',
    '07_derivation_node9.md',
    '08_derivation_null_results.md',
    '09_derivation_verification_chain.md',
]
texts = {}
for fn in DOCS:
    t = read(fn)
    texts[fn] = t or ''
    chk(f'A {fn} exists & >800 chars', bool(t) and len(t) > 800, len(t or 0))

# ── B: needles ─────────────────────────────────────────────────────────────
NEEDLES = {
 '02_derivation_geometry_coverage.md': ['26.091319430', '11.4159', '11.4075', '0.001902650954',
                                        '3.996', '13.045660', '10.798', '0.0084'],
 '03_derivation_catalog_construction.md': ['0405341', '0505341', '冷 15 個', '熱 14 個',
                                           '76.2', '38.1', '0.75°', '35 spots'],
 '04_derivation_match_statistics.md': ['8 / 35', '8.60°', '8.43°', '17.80°', '1/2', '5/6',
                                       '1/15', '2/14', '3.996', 'argmin'],
 '05_derivation_rotation_null.md': ['0.1130', '0.0420', '0.0460', '0.1730', '0.4240',
                                    '0.0720', '1.77', '1000', '20260817'],
 '06_derivation_cross_scale.md': ['2/12', '1/12', '46', '39', '36', '38', '16', '15',
                                  '1.37', '10/10', '[53, 54]'],
 '07_derivation_node9.md': ['26.1664', '163.7', '90.3', '0.018', '2.6%', '0.7%',
                            '24.0', '1.70', '75.4', '110.6'],
 '08_derivation_null_results.md': ['9.033', '8.247', '0505341', '0405341', '59.7',
                                   '67.6', '0.098', 'argmin', '10/10', '8.58'],
 '09_derivation_verification_chain.md': ['12/12', '37/37', '108/108', '10/10', 'b95b203a'],
}
for fn, ns in NEEDLES.items():
    miss = [n for n in ns if n not in texts[fn]]
    chk(f'B {fn[:12]} needles ({len(ns)})', not miss, f'missing={miss}')

# ── C: independent recompute ───────────────────────────────────────────────
# C1: min pair distance
D = np.degrees(np.arccos(np.clip(NV @ NV.T, -1, 1)))
np.fill_diagonal(D, 999.0)
dmin = float(D.min())
chk('C1 min pair distance 26.091319430', abs(dmin - 26.091319430) < 1e-6, f'{dmin:.9f}')

# C2: coverage analytic (caps disjoint)
pc = (1 - math.cos(math.radians(HIT_RADIUS))) / 2
cov = 60 * pc
chk('C2 caps disjoint (10 < dmin)', 2*HIT_RADIUS < dmin, f'{2*HIT_RADIUS} < {dmin:.4f}')
chk('C3 analytic coverage 11.4159%', abs(cov - 0.114159057) < 1e-9, f'{cov:.9f}')
mr = json.load(open(f'{BASE}/data/match_results.json'))
chk('C4 MC coverage 0.114075', abs(mr['frac_sky_covered'] - 0.114075) < 5e-6,
    mr['frac_sky_covered'])
chk('C5 E_hits(35)=3.996', abs(35*cov - 3.996) < 0.002, f'{35*cov:.4f}')

# C6: match statistics
mm = mr['matches']
dists = np.array([m['nearest_deg'] for m in mm])
hits = int((dists < HIT_RADIUS).sum())
chk('C6 spots=35', len(mm) == 35, len(mm))
chk('C7 hits=8', hits == 8, hits)
chk('C8 mean nearest 8.60', abs(dists.mean() - 8.60) < 0.01, f'{dists.mean():.3f}')
chk('C9 median 8.43', abs(float(np.median(dists)) - 8.43) < 0.01, float(np.median(dists)))
chk('C10 max 17.80', abs(dists.max() - 17.80) < 0.01, f'{dists.max():.2f}')
kinds = {}
for m in mm:
    kinds[m['kind']] = kinds.get(m['kind'], 0) + 1
chk('C11 catalogue sizes 6/15/14', kinds.get('lit') == 6 and kinds.get('cold') == 15 and kinds.get('hot') == 14, kinds)
lit_conf = [m for m in mm if m['kind'] == 'lit' and m['status'] != 'sub-spot']
chk('C12 lit confirmed=2, hits=1', len(lit_conf) == 2 and sum(1 for m in lit_conf if m['hit']) == 1, len(lit_conf))
chk('C13 lit all 6, hits=5', sum(1 for m in mm if m['kind'] == 'lit' and m['hit']) == 5)
chk('C14 smica cold 1/15', sum(1 for m in mm if m['kind'] == 'cold' and m['hit']) == 1)
chk('C15 smica hot 2/14', sum(1 for m in mm if m['kind'] == 'hot' and m['hit']) == 2)

# C16: true nearest nodes of the 8 hits
hitnodes = sorted({nearest(m['ra'], m['dec'])[0] for m in mm if m['hit']})
chk('C16 hit nodes = {0,53,54}', hitnodes == [0, 53, 54], hitnodes)
n0hits = sum(1 for m in mm if m['hit'] and nearest(m['ra'], m['dec'])[0] == 0)
chk('C17 node0 hits = 6', n0hits == 6, n0hits)

# C18: node geometry
d90 = float(np.degrees(np.arccos(np.clip(NV[9] @ NV[0], -1, 1))))
chk('C18 node9-node0 26.1664', abs(d90 - 26.1664) < 5e-4, f'{d90:.6f}')
d570 = float(np.degrees(np.arccos(np.clip(NV[57] @ NV[0], -1, 1))))
chk('C19 node57-node0 174.6599', abs(d570 - 174.6599) < 5e-4, f'{d570:.6f}')

# C20: F6/F7 (galactic -> ICRS, astropy)
try:
    from astropy.coordinates import SkyCoord
    import astropy.units as u
    f6 = SkyCoord(l=157.8*u.deg, b=-70.3*u.deg, frame='galactic').icrs
    f7 = SkyCoord(l=0.2*u.deg, b=-37.9*u.deg, frame='galactic').icrs
    k6, d6 = nearest(f6.ra.deg, f6.dec.deg)
    k7, d7 = nearest(f7.ra.deg, f7.dec.deg)
    chk('C20 F6 node55 9.033', k6 == 55 and abs(d6 - 9.033) < 0.001, f'node{k6} {d6:.4f}')
    chk('C21 F7 node51 8.247', k7 == 51 and abs(d7 - 8.247) < 0.001, f'node{k7} {d7:.4f}')
except Exception as e:
    chk('C20/C21 F6/F7 astropy', False, repr(e))

# C22: rotation null — replicate 04 protocol exactly (single rng, subset order)
def rot_matrix(rng):
    z = rng.uniform(-1, 1); phi = rng.uniform(0, 2*np.pi)
    ax = np.array([math.sqrt(1-z*z)*math.cos(phi), math.sqrt(1-z*z)*math.sin(phi), z])
    theta = rng.uniform(0, 2*np.pi)
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + math.sin(theta)*K + (1-math.cos(theta))*(K@K)

cat = np.array([unit(m['ra'], m['dec']) for m in mm])
lit_conf_idx = [i for i, m in enumerate(mm) if m['kind'] == 'lit' and m['status'] != 'sub-spot']
smica_cold_idx = [i for i, m in enumerate(mm) if m['kind'] == 'cold']
smica_hot_idx = [i for i, m in enumerate(mm) if m['kind'] == 'hot']
all_except_cs = [i for i, m in enumerate(mm)
                 if not (m['status'] == 'confirmed' and m['nearest_deg'] < 0.01)]
subsets = [('all', list(range(len(mm)))), ('lit', lit_conf_idx), ('cold', smica_cold_idx),
           ('hot', smica_hot_idx), ('all-cs', all_except_cs)]
rng = np.random.default_rng(20260817)
rotres = {}
for label, idx in subsets:
    cv = cat[idx]
    oh = int((np.degrees(np.arccos(np.clip(cv @ NV.T, -1, 1))) < HIT_RADIUS).any(axis=1).sum())
    om = float(np.degrees(np.arccos(np.clip(cv @ NV.T, -1, 1))).min(axis=1).mean())
    rh = np.zeros(N_ROT, dtype=int); rm = np.zeros(N_ROT)
    for k in range(N_ROT):
        RN = (rot_matrix(rng) @ NV.T).T
        dd = np.degrees(np.arccos(np.clip(cv @ RN.T, -1, 1)))
        rh[k] = int((dd < HIT_RADIUS).any(axis=1).sum())
        rm[k] = float(dd.min(axis=1).mean())
    rotres[label] = dict(p_hit=float((rh >= oh).mean()), p_mean=float((rm <= om).mean()),
                         z=float((om - rm.mean())/rm.std()), oh=oh, om=om)
exp = {'all': (0.1130, 0.0420, -1.77), 'lit': (0.1970, 0.0460, -1.75),
       'cold': (0.8310, 0.1730, -0.94), 'hot': (0.4880, 0.4240, -0.11),
       'all-cs': (0.1340, 0.0720, -1.58)}
for k, (ph, pm, z) in exp.items():
    r = rotres[k]
    chk(f'C22 rotation {k} p_hit={ph}', abs(r['p_hit'] - ph) < 5e-5, f"{r['p_hit']:.4f}")
    chk(f'C23 rotation {k} p_mean={pm}', abs(r['p_mean'] - pm) < 5e-5, f"{r['p_mean']:.4f}")
    chk(f'C24 rotation {k} z={z}', abs(r['z'] - z) < 0.01, f"{r['z']:+.2f}")

# ── D: retraction context ──────────────────────────────────────────────────
t8 = texts['08_derivation_null_results.md']
chk('D1 0505341 with 作廢', '0505341' in t8 and '作廢' in t8)
chk('D2 frame bug 撤回', 'frame' in t8 and ('撤回' in t8 or '修正' in t8))
chk('D3 frame old value -67.6 contextual', '67.6' in t8 and '0.098' in t8)
chk('D4 argmin bug labelled', 'argmin' in t8 and 'bug' in t8)
t6 = texts['06_derivation_cross_scale.md']
chk('D5 pixel trap 假陽性/禁引', ('像素' in t6) and ('假陽性' in t6 or '禁引' in t6))
chk('D6 03 argmin noted in 04', 'argmin' in texts['04_derivation_match_statistics.md'])

# ── E: provenance ──────────────────────────────────────────────────────────
DERIV_SRC = {
 '02_derivation_geometry_coverage.md': ['03_match_nodes.py'],
 '03_derivation_catalog_construction.md': ['01_fetch_catalogs.py', '02_smica_catalog.py'],
 '04_derivation_match_statistics.md': ['03_match_nodes.py'],
 '05_derivation_rotation_null.md': ['04_significance.py'],
 '06_derivation_cross_scale.md': ['06_cross_scale_match.py', '05_scale_check.py'],
 '07_derivation_node9.md': ['08_node9_deepdive.py', '09_node9_null.py',
                             '10_node9_hop.py', '11_node9_crossmap.py'],
 '08_derivation_null_results.md': ['05_scale_check.py', '13_open_issues.py',
                                   '14_audit_independent.py'],
 '09_derivation_verification_chain.md': ['07_verify.py', '12_file_verify.py',
                                         '14_audit_independent.py',
                                         '15_derivation_doc_check.py'],
}
for fn, srcs in DERIV_SRC.items():
    miss = [s for s in srcs if not os.path.exists(os.path.join(BASE, 'scripts', s))]
    chk(f'E1 {fn[:12]} scripts exist', not miss, miss)
    not_mentioned = [s for s in srcs if s not in texts[fn]]
    chk(f'E2 {fn[:12]} cites scripts', not not_mentioned, not_mentioned)
    chk(f'E3 {fn[:12]} footer checker',
        '15_derivation_doc_check.py' in texts[fn])

# E4: 零孤兒 script — 每支 .py 至少被一份 md 提及
import glob
alltext = '\n'.join(open(p, encoding='utf-8').read() for p in glob.glob(BASE + '/*.md'))
scripts = sorted(f for f in os.listdir(os.path.join(BASE, 'scripts')) if f.endswith('.py'))
orphans = [s for s in scripts if s not in alltext]
chk('E4 zero orphan scripts', not orphans, orphans)

# ── summary ────────────────────────────────────────────────────────────────
print('=' * 70)
print(f'RESULT: {len(passes)} passed, {len(fails)} failed (total {len(passes)+len(fails)})')
if fails:
    print('FAILED: ' + ', '.join(fails))
    raise SystemExit(1)
print('✅ ALL DERIVATION-DOC CHECKS PASSED')