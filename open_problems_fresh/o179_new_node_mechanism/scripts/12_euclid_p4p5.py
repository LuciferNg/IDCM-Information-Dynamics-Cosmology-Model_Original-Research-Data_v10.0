#!/usr/bin/env python3
"""
O179 — Script 12: P5 紅星系密度檢驗 + P4 coverage VOID (pre-reg docs/09)
=========================================================================
P5: 顏色 c=log10(flux_vis/flux_y), 合併樣本最紅 10% quantile cut,
    galaxy (class=2) ∧ 0.5° cone → 兩節點密度比 vs 0.673.
P4: 檢查 partition sky extent → 節點 5° 外對照是否存在 (預期 VOID).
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

def dist_to_node(ra, dec, nra, ndec):
    x = np.stack([np.cos(np.radians(dec))*np.cos(np.radians(ra)),
                  np.cos(np.radians(dec))*np.sin(np.radians(ra)),
                  np.sin(np.radians(dec))], axis=1)
    c = np.array([math.cos(math.radians(ndec))*math.cos(math.radians(nra)),
                  math.cos(math.radians(ndec))*math.sin(math.radians(nra)),
                  math.sin(math.radians(ndec))])
    return np.degrees(np.arccos(np.clip(x@c, -1, 1)))

def load(nm, mer_fn, cls_fn, nra, ndec):
    t = pq.read_table(mer_fn, columns=['ra','dec','object_id','flux_vis_1fwhm_aper','flux_vis_to_y_templfit'])
    ra = t['ra'].to_numpy(); dec = t['dec'].to_numpy()
    oid = t['object_id'].to_numpy()
    fv = t['flux_vis_1fwhm_aper'].to_numpy().astype(float)
    fy = t['flux_vis_to_y_templfit'].to_numpy().astype(float)
    d = dist_to_node(ra, dec, nra, ndec)
    cm = d <= 0.5
    pix = hp.ang2pix(NS, np.radians(90-dec[cm]), np.radians(ra[cm]), nest=True)
    area = len(np.unique(pix))*PIXAREA
    ct = pq.read_table(cls_fn, columns=['object_id','phz_classification'])
    lut = dict(zip(ct['object_id'].to_numpy().tolist(), ct['phz_classification'].to_numpy().tolist()))
    gal = np.array([lut.get(int(o), -99) == 2 for o in oid[cm]])
    # colour: valid positive fluxes only
    good = np.isfinite(fv[cm]) & np.isfinite(fy[cm]) & (fv[cm] > 0) & (fy[cm] > 0)
    col = np.full(cm.sum(), np.nan)
    col[good] = np.log10(fv[cm][good]/fy[cm][good])
    return {'N': int(cm.sum()), 'gal': gal, 'col': col, 'area': area,
            'dist_max': float(d.max()), 'extent_dec': (float(dec.min()), float(dec.max()))}

print("="*76)
print("O179 Script 12 — P5 紅星系密度 + P4 coverage VOID")
print("="*76)

n34 = load('n34', f'{TMP}/n34_part.parquet', f'{TMP}/cls34.parquet', 226.75, 74.16)
n58 = load('n58', f'{TMP}/n58_part.parquet', f'{TMP}/cls58.parquet', 93.29, -35.74)
for nm, d in [('node34', n34), ('node58', n58)]:
    print(f"{nm}: N_cone={d['N']}  area={d['area']:.4f} deg²  dist_max={d['dist_max']:.2f}°")

# ---- P4 coverage 評估 ----
print("\n--- P4 coverage 評估 ---")
print(f"node34 partition 距節點最遠 = {n34['dist_max']:.2f}° (判據需對照 5° 外)")
print(f"node58 partition 距節點最遠 = {n58['dist_max']:.2f}°")
p4_ok = max(n34['dist_max'], n58['dist_max']) >= 5.0
p4_verdict = '⚫ VOID (coverage 不足 — 冇節點 5° 外對照)' if not p4_ok else '可檢驗'
print(f"P4 判定: {p4_verdict}")
ck("P4: coverage extent 檢查完成", True, p4_verdict)

# ---- P5 紅星系 ----
print("\n--- P5 紅星系密度 ---")
# 合併 galaxy 有效顏色樣本
comb = []
for d in [n34, n58]:
    comb.append(d['col'][d['gal'] & np.isfinite(d['col'])])
comb = np.concatenate(comb)
if len(comb) == 0:
    print("⚫ VOID: 冇有效顏色樣本")
    verdict = '⚫ VOID'
    rho_red = None
else:
    q10 = float(np.nanquantile(comb, 0.10))
    print(f"合併 galaxy 有效顏色樣本 N={len(comb)}; 最紅 10% cut: c < {q10:.4f}")
    rows = {}
    for nm, d in [('node34', n34), ('node58', n58)]:
        sel = d['gal'] & np.isfinite(d['col']) & (d['col'] < q10)
        rows[nm] = (int(sel.sum()), int(sel.sum())/d['area'])
        print(f"  {nm}: N_red={rows[nm][0]}  density={rows[nm][1]:.1f} deg^-2")
    n_ok = rows['node34'][0] >= 50 and rows['node58'][0] >= 50
    ck("P5 必要條件: 每節點 N_red >= 50", n_ok, f"{rows['node34'][0]}/{rows['node58'][0]}")
    if n_ok and rows['node58'][1] > 0:
        rho_red = rows['node34'][1]/rows['node58'][1]
        dev = abs(rho_red/0.673 - 1)
        verdict = '🟢 PASS' if dev <= 0.15 else ('🟡 邊緣' if dev <= 0.30 else '🔴 FAIL')
        print(f"  rho_red = {rho_red:.3f}  vs 0.673  dev={dev*100:.1f}%  → {verdict}")
        print(f"  方向: {'node58 紅星系密度高' if rho_red < 1 else 'node34 高'} ({(1/rho_red-1)*100:+.0f}%)")
    else:
        rho_red = None; verdict = '⚫ VOID (樣本不足)'
        print(f"  {verdict}")

out = {'P4': {'verdict': p4_verdict, 'dist_max_34': n34['dist_max'], 'dist_max_58': n58['dist_max']},
       'P5': {'verdict': verdict, 'colour_cut_q10': (float(q10) if len(comb) else None),
              'rho_red': (float(rho_red) if rho_red else None), 'prediction': 0.673,
              'n34_area': n34['area'], 'n58_area': n58['area']},
       'checks': [{'name': n, 'pass': p, 'detail': d} for n, p, d in results]}
with open(f'{OUT}/12_euclid_p4p5.json','w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print(f"\nSaved: {OUT}/12_euclid_p4p5.json")
ok = sum(1 for _, p, _ in results if p)
print(f"checks: {ok}/{len(results)} " + ("PASS" if ok == len(results) else "FAIL"))
