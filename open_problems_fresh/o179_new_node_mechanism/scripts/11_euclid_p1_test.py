#!/usr/bin/env python3
"""
O179 — Script 11: Euclid DR1 P1 正式檢驗 (pre-registered docs/08)
=================================================================
凍結 selection: MER(wide) × phz_classification==2 (galaxy), 0.5° cone,
光度 cut = 合併 galaxy 樣本 median flux_vis_1fwhm_aper.
判準: |rho/0.673-1| <=0.15 PASS; <=0.30 邊緣; >0.30 FAIL.
必要條件: N>=100, area>=0.03 deg2, join_rate>=0.9.
"""
import pyarrow.parquet as pq, numpy as np, math, json, os, healpy as hp

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/data'
TMP = '/tmp'
NS = 4096
PIXAREA = hp.nside2pixarea(NS, degrees=True)

results = []
def ck(name, cond, detail=''):
    results.append((name, bool(cond), detail))
    print(f"[{'PASS' if cond else 'FAIL'}] {name} {detail}")

def cone_load(nm, mer_fn, cls_fn, ra, dec, r=0.5):
    """回傳 cone 內 MER rows joined classification；occupied area。"""
    m = pq.read_table(mer_fn, columns=['ra','dec','object_id','flux_vis_1fwhm_aper'])
    mr = m['ra'].to_numpy(); md = m['dec'].to_numpy()
    mo = m['object_id'].to_numpy(); mf = m['flux_vis_1fwhm_aper'].to_numpy().astype(float)
    x = np.stack([np.cos(np.radians(md))*np.cos(np.radians(mr)),
                  np.cos(np.radians(md))*np.sin(np.radians(mr)),
                  np.sin(np.radians(md))], axis=1)
    c = np.array([math.cos(math.radians(dec))*math.cos(math.radians(ra)),
                  math.cos(math.radians(dec))*math.sin(math.radians(ra)),
                  math.sin(math.radians(dec))])
    dist = np.degrees(np.arccos(np.clip(x@c, -1, 1)))
    cm = dist <= r
    # occupied area from ALL mer rows in cone (geometry)
    pix = hp.ang2pix(NS, np.radians(90-md[cm]), np.radians(mr[cm]), nest=True)
    area = len(np.unique(pix))*PIXAREA
    # classification join
    t = pq.read_table(cls_fn, columns=['object_id','phz_classification'])
    co = t['object_id'].to_numpy(); cc = t['phz_classification'].to_numpy()
    lut = dict(zip(co.tolist(), cc.tolist()))
    gal = np.array([lut.get(int(o), -99) == 2 for o in mo[cm]])
    flux = mf[cm]
    join_ok = np.array([int(o) in lut for o in mo[cm]])
    return {'N_mer': int(cm.sum()), 'N_gal': int(gal.sum()), 'gal': gal,
            'flux': flux, 'area': float(area), 'join_rate': float(join_ok.mean())}

print("="*76)
print("O179 Script 11 — Euclid DR1 P1 正式檢驗 (pre-registered docs/08)")
print("="*76)

n34 = cone_load('node34', f'{TMP}/n34_part.parquet', f'{TMP}/cls34.parquet', 226.75, 74.16)
n58 = cone_load('node58', f'{TMP}/n58_part.parquet', f'{TMP}/cls58.parquet', 93.29, -35.74)
for nm, d in [('node34', n34), ('node58', n58)]:
    print(f"{nm}: N_mer={d['N_mer']}  N_gal={d['N_gal']}  area={d['area']:.4f} deg²  join_rate={d['join_rate']:.3f}")

# 必要條件 (docs/08 §3)
ck("(i) N_gal >= 100 兩節點", n34['N_gal'] >= 100 and n58['N_gal'] >= 100,
   f"{n34['N_gal']}/{n58['N_gal']}")
ck("(ii) area >= 0.03 deg² 兩節點", n34['area'] >= 0.03 and n58['area'] >= 0.03,
   f"{n34['area']:.3f}/{n58['area']:.3f}")
ck("(iii) join_rate >= 0.9 兩節點", n34['join_rate'] >= 0.9 and n58['join_rate'] >= 0.9,
   f"{n34['join_rate']:.3f}/{n58['join_rate']:.3f}")

# 凍結光度 cut: 合併 galaxy 樣本 median (NaN 剔除 — 有效 flux 前提)
comb = np.concatenate([n34['flux'][n34['gal']], n58['flux'][n58['gal']]])
comb = comb[np.isfinite(comb)]
median_flux = float(np.median(comb))
print(f"\n合併 galaxy 樣本 median flux_vis_1fwhm_aper = {median_flux:.4f} (N={len(comb)})")

# 密度 (只計有效 flux)
def dens(d, cut):
    sel = d['gal'] & np.isfinite(d['flux']) & (d['flux'] > cut)
    return int(sel.sum()), int(sel.sum())/d['area']

n34n, d34 = dens(n34, median_flux)
n58n, d58 = dens(n58, median_flux)
rho = d34/d58
print(f"\n--- 凍結 cut 結果 ---")
print(f"node34: N={n34n}  density={d34:.1f} deg^-2")
print(f"node58: N={n58n}  density={d58:.1f} deg^-2")
print(f"rho = {rho:.3f}   預言 0.673   |rho/0.673-1| = {abs(rho/0.673-1)*100:.1f}%")

# 判準
dev = abs(rho/0.673 - 1)
if dev <= 0.15: verdict = '🟢 PASS (兼容)'
elif dev <= 0.30: verdict = '🟡 邊緣'
else: verdict = '🔴 FAIL (結構受壓)'
print(f"判定: {verdict}")

# Poisson
s34 = math.sqrt(n34n)/n34n if n34n else float('inf')
s58 = math.sqrt(n58n)/n58n if n58n else float('inf')
sig_rho = rho*math.sqrt(s34**2 + s58**2)
print(f"Poisson σ(ρ) = {sig_rho:.3f}  (ρ±σ = {rho:.3f}±{sig_rho:.3f})")
print(f"vs 預言 0.673 偏差 = {(rho-0.673)/sig_rho:.1f}σ (Poisson only; cosmic variance 另計 ~20-30%)")

out = {'median_flux_cut': median_flux,
       'node34': {'N': n34n, 'density': d34, 'area': n34['area'], 'N_gal': n34['N_gal']},
       'node58': {'N': n58n, 'density': d58, 'area': n58['area'], 'N_gal': n58['N_gal']},
       'rho': float(rho), 'prediction': 0.673, 'dev': float(dev), 'verdict': verdict,
       'poisson_sigma_rho': float(sig_rho),
       'checks': [{'name': n, 'pass': p, 'detail': d} for n, p, d in results]}
with open(f'{OUT}/11_euclid_p1_test.json','w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print(f"\nSaved: {OUT}/11_euclid_p1_test.json")
ok = sum(1 for _, p, _ in results if p)
print(f"checks: {ok}/{len(results)} " + ("PASS" if ok == len(results) else "FAIL"))
