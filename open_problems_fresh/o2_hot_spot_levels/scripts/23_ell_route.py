#!/usr/bin/env python3
"""23_ell_route.py — ℓ 升級路線評估（2026-11-06）

問題
----
`docs/07` 講：相對宇宙方差 ∝ 1/√(2ℓ+1) ⟹ 升 ℓ 可繞開宇宙方差。本支量化：

  ① 每個 F_n 尺度之 ℓ_eff、宇宙方差 SD、儀器/方法噪聲 SD
  ② 定點 z（位置已預言）與 look-elsewhere 校正後 p（位置由掃描得）
  ③ 三點**帶相關矩陣**之 GLS 合成（非 naive √Σz²）
  ④ 判定：ℓ 路線被「宇宙方差」抑或「look-elsewhere」封死

方法（諧空間；零新假設）
----------------------
· 匹配濾波 w = 高斯（FWHM 同尺度），∫w dΩ = 1；Legendre 變換 W_ℓ = Σ_i w_i Ω_pix P_ℓ(cos θ_i)
· 有效窗 = W_ℓ × B_ℓ(fwhm)（B = 地圖平滑 beam）
· A_i = Σ_i w_i Ω_pix T_sm(pix)
· Cov_ij = Σ_ℓ (2ℓ+1) C_ℓ^{raw} (W_iB_i)(W_jB_j) P_ℓ(cos γ_ij)/(4π)；C_ℓ 取自同圖（未平滑）
· 噪聲：同式用差圖 (SMICA−NILC)/√2 之 C_ℓ；不同位置之噪聲假設獨立（只入對角）
· Ω_eff = 4π/Σ_ℓ (2ℓ+1)(W B)² ⟹ N_patch = f_sky·4π/Ω_eff
· p(方向) = Φ̄(|z|)（F_n 之符號由理論預定：F₅ 冷、F₆/F₇ 熱）
· GLS：u = sign·z，z_comb = (1ᵀR⁻¹u)/√(1ᵀR⁻¹1)

輸出：data/ell_route.txt
"""
import os
import numpy as np
import healpy as hp
from scipy.special import eval_legendre
from scipy.stats import norm

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAPS = os.path.join(BASE, 'data', 'maps')
OUT = os.path.join(BASE, 'data', 'ell_route.txt')
LMAX_CL, NSIDE_CL, FSKY = 1023, 512, 0.75
# name, l, b, FWHM(deg), 預言振幅, 預言符號
TARGETS = [('F5 coldspot', 209.0, -57.0, 3.00, -150.2, -1),
           ('F6 hotspot', 157.8, -70.3, 1.00, 240.3, +1),
           ('F7 hotspot', 0.2, -37.9, 0.50, 390.4, +1),
           ('F8', None, None, 0.25, 630.7, +1)]

lines = []
def say(s=''):
    print(s); lines.append(s)

say('=' * 104)
say('23 — ℓ 升級路線評估：宇宙方差 vs look-elsewhere')
say('=' * 104)

m_sm = hp.read_map(os.path.join(MAPS, 'smica2.fits'), field=0)
m_ni = hp.read_map(os.path.join(MAPS, 'nilc.fits'), field=0)
nside = hp.get_nside(m_sm)
diff = (m_sm - m_ni) / np.sqrt(2.0)
say(f'SMICA / NILC（nside {nside}）｜差圖全日 rms = {np.std(diff) * 1e6:.1f} μK')

def cl_raw(m):
    return hp.anafast(hp.ud_grade(m, NSIDE_CL), lmax=LMAX_CL) * 1e12      # μK²

cl_map, cl_dif = cl_raw(m_sm), cl_raw(diff)
ell = np.arange(LMAX_CL + 1)

def beam(fwhm_deg):
    sig = np.radians(fwhm_deg) / (2 * np.sqrt(2 * np.log(2)))
    return np.exp(-0.5 * ell * (ell + 1) * sig ** 2), sig

def filter_at(l_deg, b_deg, fwhm_deg):
    lon, lat = np.radians(l_deg), np.radians(b_deg)
    v = np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])
    B, sig = beam(fwhm_deg)
    pix = hp.query_disc(nside, v, 2.5 * sig, inclusive=True)
    th, ph = hp.pix2ang(nside, pix)
    uv = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)], 1)
    ang = np.arccos(np.clip(uv @ v, -1, 1))
    w = np.exp(-0.5 * (ang / sig) ** 2)
    omega = hp.nside2pixarea(nside)
    w = w / (w * omega).sum()
    P = eval_legendre(ell[:, None], np.cos(ang)[None, :])
    W = (P * w[None, :] * omega).sum(1)
    W = W / W[0]
    return dict(v=v, pix=pix, w=w, omega=omega, W=W, B=B, Wt=W * B, fwhm=fwhm_deg, sig=sig)

def cov_ij(fi, fj, cl):
    cg = np.clip(float(fi['v'] @ fj['v']), -1, 1)
    P = eval_legendre(ell, cg)
    return float(((2 * ell + 1) * cl * fi['Wt'] * fj['Wt'] * P).sum() / (4 * np.pi))

def sd_of(f, cl):
    return float(np.sqrt(((2 * ell + 1) * cl * f['Wt'] ** 2).sum() / (4 * np.pi)))

say('')
say(f'{"點":<13}{"ℓ_eff":>7}{"A(μK)":>10}{"CV SD":>8}{"噪聲 SD":>9}{"總 SD":>8}{"z(定點)":>9}{"p(方向)":>10}{"N_patch":>10}{"p×N":>8}')
say('-' * 104)
F, rows = {}, []
for name, l_deg, b_deg, fwhm, pred, sgn in TARGETS:
    if l_deg is None:
        say(f'{name:<13}{"—":>7}{"—":>10}{"—":>8}{"—":>9}{"—":>8}{"—":>9}{"—":>10}{"—":>10}{"—":>8}   （位置未定，全天空未見）')
        rows.append((name, None, sgn)); continue
    sig = np.radians(fwhm) / (2 * np.sqrt(2 * np.log(2)))
    msm = hp.remove_dipole(hp.smoothing(m_sm, sigma=sig))
    f = filter_at(l_deg, b_deg, fwhm)
    A = float((msm[f['pix']] * 1e6 * f['w'] * f['omega']).sum())
    sd_cv, sd_n = sd_of(f, cl_map), sd_of(f, cl_dif)
    sd = float(np.hypot(sd_cv, sd_n))
    z = A / sd
    p = float(norm.sf(abs(z)))                     # 方向已由理論預定
    omega_eff = 4 * np.pi / ((2 * ell + 1) * f['Wt'] ** 2).sum()
    npatch = FSKY * 4 * np.pi / omega_eff
    p_corr = min(1.0, p * npatch)
    leff = float((ell * (2 * ell + 1) * f['Wt'] ** 2).sum() / ((2 * ell + 1) * f['Wt'] ** 2).sum())
    F[name] = f
    rows.append((name, dict(A=A, cv=sd_cv, noise=sd_n, sd=sd, z=z, p=p, npatch=npatch,
                            p_corr=p_corr, leff=leff, fwhm=fwhm, sgn=sgn), sgn))
    say(f'{name:<13}{leff:7.1f}{A:+10.2f}{sd_cv:8.2f}{sd_n:9.3f}{sd:8.2f}{z:+9.2f}{p:10.2e}{npatch:10.0f}{p_corr:8.3f}')

ok = [(n, d, s) for n, d, s in rows if d is not None]
# 相關矩陣（CV 部分）+ 對角噪聲
k = len(ok)
Cov = np.zeros((k, k)); Sd = np.zeros(k)
for i, (ni, di, si) in enumerate(ok):
    for j, (nj, dj, sj) in enumerate(ok):
        c = cov_ij(F[ni], F[nj], cl_map)
        if i == j:
            c += di['noise'] ** 2
        Cov[i, j] = c
    Sd[i] = di['sd']
R = Cov / np.outer(Sd, Sd)
u = np.array([di['sgn'] * di['z'] for _, di, _ in ok])
Ri = np.linalg.inv(R)
z_comb = float((np.ones(k) @ Ri @ u) / np.sqrt(np.ones(k) @ Ri @ np.ones(k)))
z_naive = float(np.sqrt(np.sum(u ** 2)))
say('')
say('── 三點相關矩陣（含 CV 交叉項；對角加入噪聲）')
for i, (ni, _, _) in enumerate(ok):
    say('  ' + ni.ljust(13) + ' '.join(f'{R[i, j]:+7.3f}' for j in range(k)))
say('')
say(f'  帶號 z（方向已定）= {[f"{x:+.2f}" for x in u]}')
say(f'  naive 合成 √Σz²        = {z_naive:.2f}σ（忽略相關 ⟹ 偏大）')
say(f'  **GLS 合成（已計相關）** = **{z_comb:.2f}σ**')
say('')
say('── 判定')
_nv = [d['noise'] for _, d, _ in ok]; _cv = [d['cv'] for _, d, _ in ok]
_ls = [d['leff'] for _, d, _ in ok]; _np = [d['npatch'] for _, d, _ in ok]
_pc = [d['p_corr'] for _, d, _ in ok]
say(f'  ① 儀器/方法噪聲 = {min(_nv):.1f}–{max(_nv):.1f} μK，宇宙方差 = {min(_cv):.1f}–{max(_cv):.1f} μK '
    f'⟹ **Planck 在 ℓ_eff {min(_ls):.0f}–{max(_ls):.0f} 仍由宇宙方差主導**；')
say(f'     「升 ℓ 即可繞開宇宙方差」在 ℓ≲{max(_ls):.0f} 唔成立'
    f'（噪聲只佔總誤差 {100*min(_nv)/min(_cv):.1f}–{100*max(_nv)/max(_cv):.1f}%）。')
say(f'  ② 真正殺手係 **look-elsewhere**：N_patch = {min(_np):.0f}（{ok[0][1]["fwhm"]:.1f}°）→ '
    f'{max(_np):.0f}（{ok[-1][1]["fwhm"]:.2f}°）⟹ p×N = {min(_pc):.3f}–{max(_pc):.3f}。')
say(f'  ③ **若位置由結構預言**（非掃描），三點 GLS 合成 = {z_comb:.2f}σ'
    f'（{"過 5σ" if z_comb>=5 else "未過 5σ"}）。')
say('  ⟹ ℓ 路線可行版本唯一條件：**IDCM 必須預言 F_n 之位置**。本 O 全部位置皆由掃描得 ⟹ 待上游結構。')

with open(OUT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines) + '\n')
print(f'\n✅ Saved: {OUT}')