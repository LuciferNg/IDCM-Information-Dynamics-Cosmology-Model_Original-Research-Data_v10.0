#!/usr/bin/env python3
"""座標一致性探針（唯讀）— 核 a5_nodes ICRS→Galactic vs node_temps 內 l,b"""
import numpy as np
from astropy.coordinates import SkyCoord
import astropy.units as u

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh'
nr = np.loadtxt(f'{BASE}/cmb_cold_spot/data/a5_nodes.txt')
nd = np.loadtxt(f'{BASE}/o3_node_temperatures/data/node_temps.txt', comments='#')
sc = SkyCoord(ra=nr[:, 0] * u.deg, dec=nr[:, 1] * u.deg, frame='icrs')
g = sc.galactic
lc, bc = g.l.deg, g.b.deg
lo, bo = nd[:, 3], nd[:, 4]
dl = (lc - lo + 180) % 360 - 180
db = bc - bo

print('=== l 差 (wrap-safe) ===')
print('  max|dl| =', np.abs(dl).max(), ' (idx of max:', int(np.argmax(np.abs(dl))), ')')
print('  n(|dl|>1e-6) =', int((np.abs(dl) > 1e-6).sum()), '/60')
print('=== b 差 ===')
print('  max|db| =', np.abs(db).max(), '  n(|db|>1e-6) =', int((np.abs(db) > 1e-6).sum()), '/60')
print()
print('=== 頭 8 行對照 ===')
print(f'  {"idx":>4} {"l_orig":>11} {"l_calc":>11} {"dl":>11} {"b_orig":>10} {"b_calc":>10} {"db":>9}')
for i in range(8):
    print(f'  {int(nd[i,0]):>4} {lo[i]:>11.6f} {lc[i]:>11.6f} {dl[i]:>11.6f} '
          f'{bo[i]:>10.6f} {bc[i]:>10.6f} {db[i]:>9.6f}')
print()
print('=== 範圍 ===')
print(f'  l_orig [{lo.min():.4f}, {lo.max():.4f}]   l_calc [{lc.min():.4f}, {lc.max():.4f}]')
print(f'  b_orig [{bo.min():.4f}, {bo.max():.4f}]   b_calc [{bc.min():.4f}, {bc.max():.4f}]')
print()
print('=== 是否只係次序問題 ===')
print('  sorted l identical?', bool(np.allclose(np.sort(lo), np.sort(lc), atol=1e-4)))
print('  sorted b identical?', bool(np.allclose(np.sort(bo), np.sort(bc), atol=1e-4)))
print()
print('=== 用 b 最近鄰配對（b 應近唯一）===')
pair = [int(np.argmin(np.abs(bc - bo[i]))) for i in range(60)]
print('  配對 == identity?', pair == list(range(60)))
print('  配對唯一?', len(set(pair)) == 60)
print('  前 12 配對:', pair[:12])
print()
print('=== 用完整球面最近鄰配對 ===')
vec_c = np.array(SkyCoord(ra=nr[:, 0]*u.deg, dec=nr[:, 1]*u.deg).cartesian.xyz.value).T
print('  球面最近鄰是否 identity?',
      [int(np.argmax(vec_c @ vec_c[i])) for i in range(60)] == list(range(60)))