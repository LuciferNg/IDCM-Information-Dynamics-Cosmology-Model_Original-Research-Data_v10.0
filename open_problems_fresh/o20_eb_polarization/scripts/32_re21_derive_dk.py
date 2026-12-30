#!/usr/bin/env python3
"""
O20-R: RE21 —— d(k) 之 k-依賴可否由 IDCM 44-格結構導出？（no-go 判別）
=========================================================================
背景：`26_re20_lcdm_dk.md` —— ΛCDM 自身 d(k) 係波浪（均值 74.59、σ 10.81），
      實測追蹤它（加權 χ² 改善 2.98×、r +0.868）；**CR31**：canon ±77 已降級為
      「ΛCDM 平均值之四捨五入」。RE21 問：IDCM 之 44-格結構可否產生該 k-依賴？

可導出嘅必要條件（若 d(k) 由格點量化產生）：
  ℓ_E(k) 與 ℓ_TE(k) 同落 44-格（各自相位固定）⟹ d(k) = 44·(整數差) + (相位差)
  ⟹ **d(k) mod 44 必須聚簇**（圓統計 Rayleigh 顯著），唔會均勻鋪滿 0–44
次條件：即使聚簇，亦須與 EE 之量化殘差 Δ(k) 相關（同一格點來源）

判準（事前寫死）：
  RA21 d_CAMB(k) mod 44 不聚簇（Rayleigh p > 0.05）⟹ 格點律表達唔到
  RB21 實測 d_obs(k) mod 44 同樣不聚簇（Rayleigh p > 0.05）
  RC21 |corr(d_CAMB(k), Δ(k))| < 0.5（Δ(k) = canon ℓ_E − 44·n_int − 22）
  ⟹ 三閘齊 PASS ⟹ **RE21 = no-go**（本 O 內容不可導出 d(k) 之 k-依賴）
"""
import json
import math
import os

import numpy as np

O20_DIR = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
OUT = os.path.join(O20_DIR, "data")
PK30 = json.load(open(os.path.join(OUT, "30_re20_lcdm_dk.json")))
PK09 = json.load(open(os.path.join(OUT, "09_canonical_state.json")))

CELL = 44.0
N_INT = {1: 8, 2: 15, 3: 22, 4: 29, 5: 36, 6: 43, 7: 50}
CANON_LE = {1: 395, 2: 688, 3: 991, 4: 1300, 5: 1610, 6: 1924, 7: 2238}

print("=" * 100)
print("O20-R: RE21 —— d(k) 之 k-依賴可否由 IDCM 44-格導出？（圓統計 ＋ Δ(k) 相關）")
print("=" * 100)


def rayleigh(degs):
    th = np.deg2rad(degs)
    n = len(th)
    R = float(np.abs(np.sum(np.exp(1j * th))) / n)
    Z = n * R ** 2
    p = math.exp(-Z) * (1 + (2 * Z - Z ** 2) / (4 * n) - (24 * Z - 132 * Z ** 2 + 76 * Z ** 3 - 9 * Z ** 4) / (288 * n ** 2))
    return R, Z, float(min(max(p, 0.0), 1.0))


rows = PK30["rows"]
d_cam = [r[3] for r in rows]
d_obs = [r[2] for r in rows]
ks = [r[0] for r in rows]

ang_c = [(d % CELL) / CELL * 360.0 for d in d_cam]
ang_o = [(d % CELL) / CELL * 360.0 for d in d_obs]
print(f"\n  n = {len(rows)}（k = {sorted(set(ks))}）")
print(f"\n  {'d_CAMB':>8} {'mod44':>7} {'角度°':>8} | {'d_obs':>8} {'mod44':>7} {'角度°':>8}")
for dc, do, ac, ao in zip(d_cam, d_obs, ang_c, ang_o):
    print(f"  {dc:>8.2f} {dc % CELL:>7.2f} {ac:>8.1f} | {do:>8.2f} {do % CELL:>7.2f} {ao:>8.1f}")

Rc, Zc, pc = rayleigh(ang_c)
Ro, Zo, po = rayleigh(ang_o)
print(f"\n  Rayleigh（ΛCDM d(k)）：R = {Rc:.3f}、Z = {Zc:.2f}、p = {pc:.4f}")
print(f"  Rayleigh（實測 d_obs）：R = {Ro:.3f}、Z = {Zo:.2f}、p = {po:.4f}")
print(f"  ⟹ {'聚簇（量化可能）' if pc < 0.05 else '不聚簇（均勻鋪開）'}；mod44 範圍 "
      f"[{min(d % CELL for d in d_cam):.2f}, {max(d % CELL for d in d_cam):.2f}]")

# ── Δ(k)：EE 之量化殘差 ──
print("\n" + "-" * 100)
print("EE 之量化殘差 Δ(k) = canon ℓ_E − 44·n_int(k) − 22，與 d_CAMB(k) 之相關")
print("-" * 100)
delta = {}
for k in sorted(set(ks)):
    delta[k] = CANON_LE[k] - CELL * N_INT[k] - 22.0
    print(f"  k={k}: ℓ_E = {CANON_LE[k]}；n_int = {N_INT[k]}；Δ = {delta[k]:+.0f}")
x = np.array([d_cam[i] for i in range(len(rows))], float)
y = np.array([delta[ks[i]] for i in range(len(rows))], float)
r = float(np.corrcoef(x, y)[0, 1]) if np.std(y) > 0 else float("nan")
print(f"\n  Pearson r(d_CAMB, Δ) = {r:+.3f}（n = {len(x)}）")

rr = {
    "RA21 d_CAMB mod 44 不聚簇（p > 0.05）": pc > 0.05,
    "RB21 d_obs mod 44 不聚簇（p > 0.05）": po > 0.05,
    "RC21 |corr(d_CAMB, Δ)| < 0.5": (not math.isnan(r)) and abs(r) < 0.5,
}
print("\n" + "=" * 100)
print("判詞（RE21）")
print("=" * 100)
for k_, v in rr.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k_}")
nog = all(rr.values())
print(f"""
  ⟹ {'**RE21 = no-go**：d(k) mod 44 均勻鋪滿 0–44（Rayleigh p = %.3f / %.3f）⟹ 44-格量化表達唔到 d(k) 之 k-依賴；且與 EE 量化殘差 Δ(k) 唔相關（r = %+.2f）' % (pc, po, r) if nog else '**唔可以判 no-go**'}
  ⟹ 結論：d(k) 之 k-依賴屬 ΛCDM 微觀物理（重子負載／相位移動／Silk 阻尼），
     O20 之 IDCM 內容（幾何階梯 ＋ ℓ_A）**無物件可表達此 k-依賴**。
  ⟹ canon 該項（ℓ_TE = ℓ_E ± 77）除降級外**無替代推導路徑** ⟹ 建議：撤回為近似描述，
     不得列為 IDCM 結構預言（CR31 已降級；本支為 no-go 憑證）
""")

out = dict(kind="re21_derive_dk_nogo", n=len(rows),
           d_camb=d_cam, d_obs=d_obs, k=ks,
           mod44_camb=[round(d % CELL, 2) for d in d_cam],
           mod44_obs=[round(d % CELL, 2) for d in d_obs],
           rayleigh_camb=dict(R=round(Rc, 4), Z=round(Zc, 3), p=round(pc, 4)),
           rayleigh_obs=dict(R=round(Ro, 4), Z=round(Zo, 3), p=round(po, 4)),
           delta_ee={str(k): delta[k] for k in delta},
           pearson_dcamb_delta=None if math.isnan(r) else round(r, 3),
           checks={k_: bool(v) for k_, v in rr.items()},
           verdict="no-go" if nog else "undetermined")
with open(os.path.join(OUT, "32_re21_derive_dk.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("out -> data/32_re21_derive_dk.json")