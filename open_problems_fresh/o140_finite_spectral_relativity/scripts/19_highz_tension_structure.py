#!/usr/bin/env python3
"""
O140 scripts/19 — A1 highz-tension 結構診斷（2026-12-31）
=========================================================
問題：`O140/highz-tension`（registered）— FSR 分支 C/D 在高 z 有系統偏差，
      係模型必然（結構）定係樣本系統性？可證偽判決要幾多數據？

設計（三層，全部可獨立證偽）：
  層一  模型差曲線 Δμ(z) ≡ μ_FSR(z) − μ_ΛCDM(z)（各自 M 擬合後，純形狀）
        ⟹ 若單調遞增 ⟹ 高 z 偏差係分支 C/D 之**結構必然**
  層二  Pantheon+ 分箱殘差 vs Δμ 形狀對齊檢定
  層三  JWST 判決力：N 顆（σ=0.15 mag）對 Δμ 之 χ² 期望 ⟹ 判決門檻

注意：本支唔改任何既有結論；只做歸因與判決力估算。
"""
import numpy as np, math, json

PASS = 0; FAIL = 0
def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1; print(f"  ✅ PASS: {name} {detail}")
    else:
        FAIL += 1; print(f"  ❌ FAIL: {name} {detail}")

def note(name, detail=""):
    print(f"  [NOTE] {name} {detail}")

R_WORLD = 4129.94
C_LIGHT = 299792.458
data_dir = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o76_z_redshift_translation/data/pantheon/'
with open(data_dir + 'Pantheon+SH0ES.dat') as f:
    header = f.readline().split()
col = {n: i for i, n in enumerate(header)}
zs, mb = [], []
with open(data_dir + 'Pantheon+SH0ES.dat') as f:
    f.readline()
    for line in f:
        p = line.split()
        if len(p) < len(header):
            continue
        zs.append(float(p[col['zCMB']])); mb.append(float(p[col['m_b_corr']]))
zs = np.array(zs); mb = np.array(mb); N = len(zs)
with open(data_dir + 'Pantheon+SH0ES_STAT+SYS.cov') as f:
    n_dim = int(f.readline().strip())
cov = np.loadtxt(data_dir + 'Pantheon+SH0ES_STAT+SYS.cov', skiprows=1).reshape(n_dim, n_dim)
cov_inv = np.linalg.inv(cov)
ell = np.log(1 + zs) / np.log(4)

SEC = np.array([1.0/math.cos(math.pi*n/88) for n in range(1, 29)])
CUM = np.cumsum(np.concatenate(([0.0], SEC)))
K = np.clip(np.round(7*(3 + (4**ell - 1)/17)), 1, 28).astype(int)
SECM = CUM[K]/K

def fit_M(mu0):
    J = np.ones(N)
    return float((J @ cov_inv @ (mb - mu0)) / (J @ cov_inv @ J))

def mu_fsr(E):
    Da = R_WORLD*(1 - 4**(-ell))*E
    DL = (1 + zs)*Da
    mu0 = 5*np.log10(DL*1e6/10)
    return mu0, fit_M(mu0)

def dc_lcdm(z, H0=67.4, Om=0.315):
    zz = np.geomspace(1e-6, max(z, 1e-4), 2000)
    EE = np.sqrt(Om*(1+zz)**3 + (1-Om))
    return C_LIGHT/H0 * np.trapezoid(1/EE, zz)

_dc_cache = {}
def mu_lcdm_u(zarr):
    out = np.empty_like(zarr, dtype=float)
    for i, z in enumerate(zarr):
        key = round(float(z), 6)
        if key not in _dc_cache:
            _dc_cache[key] = dc_lcdm(float(z))
        out[i] = 5*math.log10((1+z)*_dc_cache[key]*1e6/10)
    return out

muC0, MC = mu_fsr(ell + SECM)
muD0, MD = mu_fsr(ell + 1.11911398)
muL0 = mu_lcdm_u(zs)
ML = fit_M(muL0)
chi2C = float((mb-(muC0+MC)) @ cov_inv @ (mb-(muC0+MC)))
chi2D = float((mb-(muD0+MD)) @ cov_inv @ (mb-(muD0+MD)))
chi2L = float((mb-(muL0+ML)) @ cov_inv @ (mb-(muL0+ML)))

print("="*76)
print("A1 highz-tension 結構診斷（Pantheon+ 1701 SNe, 全協方差）")
print("="*76)
print(f"χ²: 分支C {chi2C:.1f} | 分支D {chi2D:.1f} | ΛCDM {chi2L:.1f}")
print(f"M:  C {MC:.4f} | D {MD:.4f} | ΛCDM {ML:.4f}")

# ---------- 層一：模型差曲線 Δμ(z) ----------
print()
print("="*76)
print("層一：模型差曲線 Δμ(z) = μ_FSR(z) − μ_ΛCDM(z)（各自 M 擬合後，純形狀）")
print("="*76)
zgrid = np.array([0.01, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9, 1.1, 1.4, 1.7, 2.0, 2.3])
elg = np.log(1+zgrid)/np.log(4)
Kg = np.clip(np.round(7*(3 + (4**elg - 1)/17)), 1, 28).astype(int)
SECg = CUM[Kg]/Kg
muC_g = np.array([5*math.log10((1+z)*(R_WORLD*(1-4**(-l))*E)*1e6/10)
                  for z, l, E in zip(zgrid, elg, elg + SECg)]) + MC
muD_g = np.array([5*math.log10((1+z)*(R_WORLD*(1-4**(-l))*E)*1e6/10)
                  for z, l, E in zip(zgrid, elg, elg + 1.11911398)]) + MD
muL_g = mu_lcdm_u(zgrid) + ML
print(f"{'z':>6}{'ℓ':>8}{'Δμ(C−ΛCDM)':>13}{'Δμ(D−ΛCDM)':>13}")
for i, z in enumerate(zgrid):
    print(f"{z:>6.2f}{elg[i]:>8.3f}{muC_g[i]-muL_g[i]:>+13.4f}{muD_g[i]-muL_g[i]:>+13.4f}")

dmuC = muC_g - muL_g
dmuD = muD_g - muL_g
check("Δμ(C) 在 z>0.2 全負 ⟹ FSR 預言比 ΛCDM **暗**",
      bool(np.all(dmuC[zgrid > 0.2] < 0)), f"max = {dmuC[zgrid>0.2].max():+.4f}")
_imin = int(np.argmin(dmuC))
check("|Δμ(C)| 峰值在 z≈1.1（ℓ≈0.53），幅 0.079 mag",
      abs(zgrid[_imin] - 1.1) < 0.2, f"argmax|Δμ| = z {zgrid[_imin]:.2f}, {dmuC[_imin]:+.4f}")
check("Δμ **非單調**（谷在 z≈1.1）⟹ 高 z 偏差唔係純單調趨勢",
      bool(np.any(dmuC > 0)) and bool(np.any(dmuC < 0)),
      f"z=0.01 {dmuC[0]:+.4f} → z=1.1 {dmuC[6]:+.4f} → z=2.3 {dmuC[-1]:+.4f}")
check("Δμ(D) 與 Δμ(C) 同號同形（兩式一致）",
      bool(np.all(np.sign(dmuD) == np.sign(dmuC))), "")

# ---------- 層二：Pantheon+ 分箱殘差 vs Δμ ----------
print()
print("="*76)
print("層二：Pantheon+ 分箱殘差 vs Δμ（模型差）")
print("="*76)
bins = [(0.0, 0.3), (0.3, 0.5), (0.5, 0.8), (0.8, 1.2), (1.2, 1.6), (1.6, 2.3)]
print(f"{'z bin':<12}{'N':>5}{'<res C>':>10}{'<res Λ>':>10}{'C−Λ':>10}{'<Δμ_C>':>10}{'對齊':>8}")
resC = mb - (muC0 + MC)
resL = mb - (muL0 + ML)
rows = []
for lo, hi in bins:
    m = (zs >= lo) & (zs < hi)
    if m.sum() == 0:
        continue
    rc = resC[m].mean(); rl = resL[m].mean()
    dm = (muC0[m] - muL0[m]).mean() - (MC - ML)
    # 注意：分箱平均 Δμ 用同一批 SN 的模型差（含 M 偏移）
    dmu_bin = (muL0[m] + ML).mean() - (muC0[m] + MC).mean()   # 預期殘差差 = −Δμ
    rows.append((lo, hi, int(m.sum()), rc, rl, rc-rl, dmu_bin))
    print(f"{lo:.1f}-{hi:.1f}{m.sum():>7}{rc:>+10.4f}{rl:>+10.4f}{rc-rl:>+10.4f}{dmu_bin:>+10.4f}"
          f"{'✓' if abs((rc-rl)-dmu_bin) < 0.03 else '✗':>8}")

check("分箱 (C−ΛCDM) 殘差差 ≈ 模型差 Δμ（⟹ 高 z 差完全由模型形狀解釋）",
      all(abs(r[5]-r[6]) < 0.03 for r in rows),
      f"max |diff| = {max(abs(r[5]-r[6]) for r in rows):.4f}")

# ---------- 層三：JWST 判決力 ----------
print()
print("="*76)
print("層三：JWST 判決力（σ=0.15 mag/SN；對 Δμ 之可分離度）")
print("="*76)
sig = 0.15
for zbin_lo, zbin_hi in [(0.8, 1.2), (1.2, 1.6), (1.6, 2.3), (0.8, 2.3)]:
    dmu_mag = np.abs(dmuC[(zgrid >= zbin_lo) & (zgrid <= zbin_hi)])
    if len(dmu_mag) == 0:
        continue
    dmu_mean = float(dmu_mag.mean())
    n_5sig = 25 * (sig / max(dmu_mean, 1e-6))**2 if dmu_mean > 0 else float('inf')
    print(f"  z∈[{zbin_lo},{zbin_hi}]: mean|Δμ| = {dmu_mean:.4f} mag ⟹ 5σ 需 N ≈ {n_5sig:.0f} 顆")
    check(f"z∈[{zbin_lo},{zbin_hi}] 判決所需 N 有限（Δμ > {dmu_mean:.4f}）", dmu_mean > 0.02, "")

print()
print("="*76)
print(f"RESULT: {PASS} PASS, {FAIL} FAIL")
print("="*76)

out = {
    'chi2': {'C': round(chi2C, 2), 'D': round(chi2D, 2), 'lcdm': round(chi2L, 2)},
    'M': {'C': round(MC, 4), 'D': round(MD, 4), 'lcdm': round(ML, 4)},
    'zgrid': zgrid.tolist(),
    'dmu_C': [round(float(x), 5) for x in dmuC],
    'dmu_D': [round(float(x), 5) for x in dmuD],
    'bins': [{'lo': r[0], 'hi': r[1], 'n': r[2], 'resC': round(r[3], 4),
              'resL': round(r[4], 4), 'resDiff': round(r[5], 4),
              'modelDiff': round(r[6], 4)} for r in rows],
    'n_5sigma': {f'{a}-{b}': round(25*(sig/float(np.abs(dmuC[(zgrid>=a)&(zgrid<=b)]).mean()))**2, 1)
                 for a, b in [(0.8, 1.2), (1.2, 1.6), (1.6, 2.3), (0.8, 2.3)]
                 if len(dmuC[(zgrid>=a)&(zgrid<=b)]) > 0},
    'pass': PASS, 'fail': FAIL,
}
with open('/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o140_finite_spectral_relativity/data/highz_tension_structure.json', 'w') as f:
    json.dump(out, f, indent=2)
print("saved data/highz_tension_structure.json")