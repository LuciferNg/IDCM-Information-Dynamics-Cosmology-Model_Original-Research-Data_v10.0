#!/usr/bin/env python3
"""
10_ell_and_smhw_adjudication.py — O8 殘留 R3 + R4 攻堅
=======================================================
R3 🟡: 「ℓ ≈ 44 只是近似 (26.09×44 vs 360π 差 1.5%)」
R4 🟡: 「4.17° R8 係 SMHW 尺度非 Gaussian FWHM」

=== Part A — R3: 兩條 ℓ 路線判決 ===
  route A (幾何): r = a/2π            ⟹ ℓ = 180/r = 360π/a
  route B (計數): ℓ = 44 = 2N_d        ⟹ r = 180/44
  用實測 HWHM_true (三估計) 判邊條路線被數據支持; 同時計 ℓ 隱含值與 Δℓ。

=== Part B — R4: SMHW ↔ Gaussian 卷積反解 (R4 的真正內容) ===
  Vielva R8 定義: SMHW kernel K(θ)=[1+cos θ]^N 降到半峰處嘅角距 = R8。
  N = ln½ / ln[(1+cos R8)/2]
  觀測 4.17° = 內稟凹陷 (Gaussian, 待求) ⊛ K(θ) 之後嘅半峰半徑。
  ⟹ 數值反解: 邊個內稟 HWHM 卷積後得出 4.17°。呢個係獨立於 scripts/05 線性外推嘅第四條估計。
  平台: <15° 用 2D FFT (flat-sky), pixel 0.05°。
"""
import os as _os
_IDCM_REPO = _os.path.dirname(_os.path.abspath(__file__))
while not (_os.path.isdir(_os.path.join(_IDCM_REPO, 'open_problems_fresh'))
           and _os.path.isdir(_os.path.join(_IDCM_REPO, 'main_problems'))):
    _up = _os.path.dirname(_IDCM_REPO)
    if _up == _IDCM_REPO:
        break
    _IDCM_REPO = _up
BASE = _IDCM_REPO + "/open_problems_fresh/o8_scale_radius"
import json
import numpy as np

A_EDGE = 26.091346          # o1 群論閉合 edge length (deg)
R8_SMHW = 4.17              # Vielva SMHW scale (half-max radius)
HWHM_MEAS = [("scripts/08 反卷積", 4.1477, 0.060),
             ("scripts/99 T4", 4.1522, 0.060),
             ("scripts/06 Gaussian擬合", 4.138, 0.100)]
LN2 = np.log(2.0)
HWHM2SIG = 1.0/np.sqrt(2*LN2)     # σ = HWHM/1.17741

# ================= Part A: ℓ 路線 =================
r_A = A_EDGE/(2*np.pi)
ell_A = 180.0/r_A
ell_B = 44.0
r_B = 180.0/ell_B
a_for_ell44 = 360*np.pi/ell_B

print("="*72)
print("Part A — R3: ℓ 兩條路線")
print("="*72)
print(f"  a = {A_EDGE}°")
print(f"  route A (幾何 r=a/2π) : r = {r_A:.6f}°   ⟹ ℓ = 180/r = {ell_A:.4f}")
print(f"  route B (計數 ℓ=44)   : r = 180/44 = {r_B:.6f}°  ⟹ 需要 a = 360π/44 = {a_for_ell44:.4f}°")
print(f"  兩 r 差 = {abs(r_A-r_B):.4f}° = {abs(r_A-r_B)/r_A*100:.2f}%")
print(f"  a 差   = {abs(A_EDGE-a_for_ell44):.4f}° = {abs(A_EDGE-a_for_ell44)/A_EDGE*100:.2f}%")
print(f"  ℓ 差   = Δℓ = {ell_B-ell_A:+.3f}")
print("\n  用實測 HWHM 判路線 (每一估計):")
rowsA = []
for name, h, sig in HWHM_MEAS:
    dA = (h - r_A)/sig
    dB = (h - r_B)/sig
    print(f"    {name:<26} HWHM={h:.4f}°±{sig:.3f} | routeA dev {r_A-h:+.4f}° ({dA:+.2f}σ) | routeB dev {r_B-h:+.4f}° ({dB:+.2f}σ)")
    rowsA.append(dict(est=name, hwhm=h, sigma=sig, zA=float(dA), zB=float(dB)))
zA_max = max(abs(r['zA']) for r in rowsA)
zB_min = min(abs(r['zB']) for r in rowsA)
print(f"\n  ⟹ route A 最大偏差 {zA_max:.2f}σ ; route B 最小偏差 {zB_min:.2f}σ")
print(f"  ⟹ 判: route A {'優於' if zA_max < zB_min else '劣於'} route B (幾何 a/2π 與數據一致; ℓ=44 只係最近整數)")

# ================= Part B: SMHW 卷積反解 =================
print("\n" + "="*72)
print("Part B — R4: SMHW ⊛ Gaussian 反解內稟半徑")
print("="*72)
N_SMHW = LN2/np.log(2.0/(1.0+np.cos(np.radians(R8_SMHW))))
print(f"  SMHW kernel: K(θ)=[1+cos θ]^N, 半峰半徑 R8={R8_SMHW}° ⟹ N = {N_SMHW:.3f}")

NPIX, PIX_DEG = 1024, 0.05           # 51.2° 平台
x = (np.arange(NPIX) - NPIX/2)*PIX_DEG
XX, YY = np.meshgrid(x, x)
TH = np.hypot(XX, YY)                # flat-sky 角距 (deg)
THMAX = 15.0

K = np.where(TH <= THMAX, (1.0+np.cos(np.radians(TH)))**N_SMHW, 0.0)
K /= K.sum()
print(f"  平台 {NPIX}×{NPIX} px @ {PIX_DEG}° = {NPIX*PIX_DEG:.1f}°, kernel 截斷 {THMAX}°")

def half_radius(field2d):
    """徑向平均後, 中央 → 半峰 嘅半徑 (deg)"""
    nb = int(THMAX/PIX_DEG)
    idx = np.digitize(TH.ravel(), np.arange(nb+1)*PIX_DEG) - 1
    ok = idx >= 0
    prof = np.bincount(idx[ok], weights=field2d.ravel()[ok], minlength=nb) / \
           np.maximum(np.bincount(idx[ok], minlength=nb), 1)
    # 由中心向外找跌到半峰
    peak = prof[0]
    target = peak/2.0
    for i in range(1, nb):
        if prof[i] <= target:
            f = (prof[i-1]-target)/(prof[i-1]-prof[i])
            return ((i-1)+f)*PIX_DEG
    return np.nan

def gauss2d(sigma_deg):
    return np.exp(-0.5*(TH/sigma_deg)**2)

def conv_half(sigma_intr):
    G = gauss2d(sigma_intr)
    G /= G.sum()
    F = np.real(np.fft.ifft2(np.fft.fft2(G)*np.fft.fft2(K)))
    F = np.fft.fftshift(F)
    return half_radius(F)

# 校驗: kernel 單獨嘅半峰半徑 = R8 (定義自洽性)
F0 = np.real(np.fft.ifft2(np.fft.fft2(K/np.max(K))))
print(f"  自洽檢查: kernel 單獨半峰半徑 = {half_radius(np.fft.fftshift(F0)):.3f}° (應 = {R8_SMHW}°, 定義 R8)")

# 反解: 求 sigma_intr 使 conv_half = R8
lo, hi = 0.05, 20.0
for _ in range(60):
    mid = 0.5*(lo+hi)
    if conv_half(mid) < R8_SMHW:
        lo = mid
    else:
        hi = mid
sig_intr = 0.5*(lo+hi)
hwhm_intr = sig_intr*np.sqrt(2*LN2)
print(f"\n  反解: 內稟 σ = {sig_intr:.4f}°  ⟹ 內稟 HWHM = {hwhm_intr:.4f}°  (卷積後半峰 = {conv_half(sig_intr):.4f}° = R8)")
dev_A = (hwhm_intr - r_A)/r_A*100
print(f"  對比 route A (a/2π = {r_A:.4f}°): 偏差 {dev_A:+.3f}%")
print(f"  對比 route B (180/44 = {r_B:.4f}°): 偏差 {(hwhm_intr-r_B)/r_B*100:+.3f}%")

# 反向: 若內稟 = a/2π, 卷積後半峰應該幾多?
sig_A = r_A*HWHM2SIG
pred_half = conv_half(sig_A)
print(f"\n  預言: 內稟 HWHM = a/2π ⟹ 觀測(SMHW) 半峰 = {pred_half:.4f}°  (實測 {R8_SMHW}°, 差 {(pred_half-R8_SMHW)/R8_SMHW*100:+.3f}%)")

out = dict(
    a_edge=A_EDGE, r_routeA=float(r_A), ell_routeA=float(ell_A),
    r_routeB=float(r_B), ell_routeB=ell_B, a_for_ell44=float(a_for_ell44),
    route_compare=rowsA,
    smhw=dict(R8=R8_SMHW, N=float(N_SMHW), pix=PIX_DEG, npix=NPIX, thmax=THMAX,
              sigma_intr=float(sig_intr), hwhm_intr=float(hwhm_intr),
              conv_half=float(conv_half(sig_intr)),
              pred_half_if_routeA=float(pred_half)),
)
with open(BASE + "/data/ell_smhw_adjudication.json", "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
with open(BASE + "/data/ell_smhw_adjudication.txt", "w") as f:
    f.write("# O8 殘留 R3 + R4\n")
    f.write(f"# a={A_EDGE}  r_A=a/2pi={r_A:.6f}  ell_A={ell_A:.4f}  r_B=180/44={r_B:.6f}  a_for_ell44={a_for_ell44:.4f}\n")
    for r in rowsA:
        f.write(f"# est {r['est']}: HWHM={r['hwhm']} zA={r['zA']:+.2f} zB={r['zB']:+.2f}\n")
    f.write(f"# SMHW N={N_SMHW:.3f}  sigma_intr={sig_intr:.4f}  HWHM_intr={hwhm_intr:.4f}\n")
    f.write(f"# pred_half_if_routeA={pred_half:.4f}  observed_R8={R8_SMHW}\n")
print("\n✅ 已存: data/ell_smhw_adjudication.json + .txt")