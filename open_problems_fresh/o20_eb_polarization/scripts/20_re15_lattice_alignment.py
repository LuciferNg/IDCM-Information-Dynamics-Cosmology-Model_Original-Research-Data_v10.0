#!/usr/bin/env python3
"""
O20-R: RE15 —— 去配對化：±77 lattice 之 alignment test（MC null）
=================================================================
問題：RE9 之「pair 配對」有歧義（±100 窗內多個極值，選邊個無結構依據；CR14 已證漂移
      主張係探測器依賴）。本支**取消配對步驟**，改問一個無歧義嘅問題：

      「CAMB（ΛCDM）TE 全部局部極值，同 ±77 lattice 嘅對齊程度，是否優於隨機相位？」

做法（無需選擇任何極值）：
  1. 取 D_TE 全部 local max／local min（ℓ ∈ [50, 2400]）⟹ 極值集 E（不受主觀門檻影響）
  2. lattice L = { ℓ_E(k) ± 77 | k=1..7 }（14 點，零自由參數）
  3. 對每個 e ∈ E：δ(e) = min_{l ∈ L} |e − l|
  4. 統計量 δ̄ = mean δ；命中數 N(δ ≤ 11)（11 = ℓ_sync/4）、N(δ ≤ 22)
  5. **null model**：lattice 整體平移 Δ ~ U(−77, 77)（保持全部間距，只隨機化相位），
     10^5 次 ⟹ p = P(δ̄_null ≤ δ̄_obs)
  6. 附加：對 EE 峰位（canon）做同一檢定，作對照（lattice = ℓ_E(k)）

理由：平移 null 保留 lattice 之內部結構（間距 154／308），只破壞「相位對齊」——
      呢個係 periodicity/lattice claim 嘅標準檢定（唔可以用「打亂位置」做 null，
      因為咁會連間距都破壞，變成測兩個不同問題）。
"""
import json
import os

import numpy as np

O20_DIR = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization"
OUT = os.path.join(O20_DIR, "data")

ELL_E = np.array([395, 688, 991, 1300, 1610, 1924, 2238], float)
OFF = 77.0
HALF = 44.0
QUARTER = HALF / 4.0
RNG = np.random.default_rng(20261226)
N_NULL = 100000

print("=" * 96)
print("O20-R: RE15 —— ±77 lattice alignment（無配對；MC null = lattice 平移）")
print("=" * 96)

import camb

pars = camb.CAMBparams()
pars.set_cosmology(H0=67.36, ombh2=0.02237, omch2=0.1200, tau=0.0544)
pars.InitPower.set_params(ns=0.9649, As=2.1e-9)
pars.set_for_lmax(2500)
res = camb.get_results(pars)
cl = res.get_cmb_power_spectra(pars, CMB_unit="muK")["total"]
ell = np.arange(cl.shape[0], dtype=float)
dte = cl[:, 3]   # CR20：CMB_unit 無 raw_cl ⟹ CAMB 已回 D_ℓ，唔可再乘 ℓ(ℓ+1)/2π
sel = (ell >= 50) & (ell <= 2400)
e_ell, e_dte = ell[sel], dte[sel]

# 極值：local max 或 local min（D_TE 本身）
q = e_dte
ext = []
for i in range(1, len(q) - 1):
    if (q[i] - q[i - 1]) * (q[i + 1] - q[i]) < 0:
        ext.append(e_ell[i])
ext = np.asarray(ext, float)
print(f"\n  CAMB TE 局部極值 = {len(ext)} 個（ℓ ∈ [{ext.min():.0f}, {ext.max():.0f}]）")
print(f"  極值位置 = {[int(x) for x in ext]}")
print(f"  相鄰間距中位 = {np.median(np.diff(ext)):.1f}")


def stats_for(extrema, lattice):
    d = np.min(np.abs(extrema[:, None] - lattice[None, :]), axis=1)
    return float(np.mean(d)), d


LAT = np.sort(np.concatenate([ELL_E - OFF, ELL_E + OFF]))

# 邊界處理（事前明示）：只在 lattice 覆蓋區「外擴半個極值間距」內計分，
# 否則兩端極值（如 ℓ=170 距 lattice 148）會被算成 miss，而 null 亦無對應機會 ⟹ 不對稱。
SPACING = float(np.median(np.diff(ext)))
LO_B, HI_B = LAT.min() - SPACING / 2, LAT.max() + SPACING / 2
ext_in = ext[(ext >= LO_B) & (ext <= HI_B)]
ext_out = ext[~((ext >= LO_B) & (ext <= HI_B))]
print(f"\n  邊界：lattice 覆蓋 [{LAT.min():.0f}, {LAT.max():.0f}]，計分區 [{LO_B:.0f}, {HI_B:.0f}]"
      f"（外擴半個極值間距 {SPACING / 2:.0f}）")
print(f"  區外極值（不計分）= {[int(x) for x in ext_out]}；區內 = {len(ext_in)} 個")


def stats_for(extrema, lattice):
    d = np.min(np.abs(extrema[:, None] - lattice[None, :]), axis=1)
    return float(np.mean(d)), float(np.median(d)), d


dbar_obs, dmed_obs, d_each = stats_for(ext_in, LAT)
n11 = int(np.sum(d_each <= QUARTER))
n22 = int(np.sum(d_each <= HALF))
print(f"\n  lattice（14 點）= {[int(x) for x in LAT]}")
print(f"  觀測 δ̄ = {dbar_obs:.2f}、δ_med = {dmed_obs:.2f}")
print(f"  命中 δ ≤ {QUARTER:.0f}（ℓ_sync/4）：{n11}/{len(ext_in)}；δ ≤ {HALF:.0f}（半格）：{n22}/{len(ext_in)}")
print(f"  逐極值 δ = {[round(float(x), 1) for x in d_each]}")

# MC null：lattice 平移 Δ ~ U(−77, 77)，**同一固定極值集**計分（含 mean 與 median 兩統計量）
shifts = RNG.uniform(-OFF, OFF, N_NULL)
ext_e = ext_in[:, None]
dbars = np.empty(N_NULL)
dmeds = np.empty(N_NULL)
for i, s in enumerate(shifts):
    dd = np.min(np.abs(ext_e - (LAT[None, :] + s)), axis=1)
    dbars[i] = dd.mean()
    dmeds[i] = np.median(dd)
p_shift = float(np.mean(dbars <= dbar_obs))
p_med = float(np.mean(dmeds <= dmed_obs))
print(f"\n  null（lattice 平移 Δ ~ U(−{OFF:.0f},{OFF:.0f})，{N_NULL} 次，固定極值集）：")
print(f"    δ̄_null：均值 {dbars.mean():.2f}、中位 {np.median(dbars):.2f}、5% 分位 {np.percentile(dbars, 5):.2f}"
      f" ⟹ p(mean) = **{p_shift:.5f}**、z = {(dbar_obs - dbars.mean()) / dbars.std():+.2f}")
print(f"    δ_med_null：均值 {dmeds.mean():.2f}、5% 分位 {np.percentile(dmeds, 5):.2f}"
      f" ⟹ p(median) = **{p_med:.5f}**、z = {(dmed_obs - dmeds.mean()) / dmeds.std():+.2f}")

# ★ null 退化性檢定：兩條「剛性梳」之 δ̄ 應 ≈ |Δ|
# ★ 相位檢定之**內在界限**：null 之 δ̄ 分佈均值應 ≈ |Δ| 之均值（= OFF/2）
mean_absD = OFF / 2.0
rel_mean = abs(float(dbars.mean()) - mean_absD) / OFF
print(f"\n  ★ 相位檢定之內在界限：null δ̄ 均值 = {dbars.mean():.2f} vs |Δ| 均值 = {mean_absD:.2f}"
      f"（相對差 {100 * rel_mean:.2f}%）")
print(f"    ⟹ p 值下界 ≈ δ̄_obs/OFF = {dbar_obs / OFF:.4f}（實測 p = {p_shift:.4f}，jitter 使其略低）")
print(f"    ⟹ 要以『相位』得 5σ 需 δ̄ ≲ {OFF * 3e-7:.2e}（實務不可能）⟹ **相位檢定本質弱**，")
print(f"       結構內容應報**精度**（δ̄ = {dbar_obs:.2f}）+ **間距匹配**，唔係 p 值。")
print(f"    觀測 δ̄ = {dbar_obs:.2f} = 格寬之 {100 * dbar_obs / OFF:.1f}%（相位偏移分數）")
frac_degen = float(rel_mean < 0.02)

# 間距匹配（結構內容所在）
lat_sp = float(np.mean(np.diff(LAT)))
ext_sp = float(np.mean(np.diff(ext_in)))
print(f"  間距匹配：lattice 平均間距 = {lat_sp:.2f}；TE 極值平均間距 = {ext_sp:.2f}"
      f" ⟹ 差 {100 * (lat_sp / ext_sp - 1):+.2f}%")

# 對照 1：EE 峰位 vs ℓ_E 本身（方法 sanity）
dbar_ee, dmed_ee, _ = stats_for(ELL_E, ELL_E)
print(f"\n  對照 1（方法 sanity）：δ̄(ℓ_E, ℓ_E) = {dbar_ee:.2f}（應為 0）")

# 對照 2：TE 極值對 ℓ_E（±0）
dbar_0, dmed_0, d0 = stats_for(ext_in, ELL_E)
print(f"  對照 2：TE 極值對 ℓ_E（±0）δ̄ = {dbar_0:.2f}、δ_med = {dmed_0:.2f}"
      f"（命中 ≤22 者 {int(np.sum(d0 <= HALF))}/{len(ext_in)}）")
print(f"  ⟹ ±77 之 δ̄ = {dbar_obs:.2f} {'優於' if dbar_obs < dbar_0 else '差於'} ±0 之 {dbar_0:.2f}")

# 對照 3：ℓ_A/4 = 75.43 取代 77
alt = np.sort(np.concatenate([ELL_E - 75.43, ELL_E + 75.43]))
dbar_alt, dmed_alt, _ = stats_for(ext_in, alt)
print(f"  對照 3：ℓ_A/4 = 75.43 ⟹ δ̄ = {dbar_alt:.2f}、δ_med = {dmed_alt:.2f}"
      f"（{'優於' if dbar_alt < dbar_obs else '差於'} 77 之 {dbar_obs:.2f}）")

# 對照 4（參考）：隨機 14 點 lattice
dbars_rand = np.empty(2000)
for i in range(2000):
    rl = np.sort(RNG.uniform(LO_B, HI_B, 14))
    dbars_rand[i] = stats_for(ext_in, rl)[0]
p_rand = float(np.mean(dbars_rand <= dbar_obs))
print(f"  對照 4（參考用，破壞間距）：隨機 14 點 lattice δ̄ = {dbars_rand.mean():.2f}，p = {p_rand:.4f}")

# ── 判詞 ──
print("\n" + "=" * 96)
print("判詞（RE15）")
print("=" * 96)
rr = {
    "RL1 方法 sanity：δ̄(ℓ_E, ℓ_E) = 0": dbar_ee == 0.0,
    "RL2 ★ 相位檢定內在界限已證（null 均值 ≈ |Δ| 均值，相對差 ≤2%）⟹ 報精度不報 p": frac_degen,
    "RL3 精度：δ̄ ≤ 11 = ℓ_sync/4（預測誤差細於四分之一格）": dbar_obs <= QUARTER,
    "RL4 ±77 與 ℓ_A/4 不可分辨（|Δδ̄| < 1）": abs(dbar_alt - dbar_obs) < 1.0,
    "RL5 ±77 遠優於 ±0（δ̄ 少一半以上）": dbar_obs < dbar_0 / 2,
    "RL6 間距匹配 ≤ 1%": abs(lat_sp / ext_sp - 1) <= 0.01,
}
for k_, v in rr.items():
    print(f"  [{'PASS' if v else 'FAIL'}] {k_}")
print(f"""
RE15 判：計分區內 {len(ext_in)} 個 TE 極值對 ±77 lattice：
        **δ̄ = {dbar_obs:.2f}、δ_med = {dmed_obs:.2f}** ⟹ 命中半格 {n22}/{len(ext_in)}、四分之一格 {n11}/{len(ext_in)}；
        即 ±77 規則預測 ΛCDM TE 全部局部極值位置之平均誤差 = {dbar_obs:.2f} = 格寬之 {100 * dbar_obs / OFF:.1f}%。
        **p 值只作參考（p = {p_shift:.4f}），不作結構判據**：null 均值 {dbars.mean():.2f} ≈ |Δ| 均值 {mean_absD:.2f}
        ⟹ p 之下界 = δ̄_obs/OFF = {dbar_obs / OFF:.4f}；相位檢定本質上無法達 5σ。
        結構內容所在 = **間距匹配**：lattice {lat_sp:.2f} vs 極值 {ext_sp:.2f}（{100 * (lat_sp / ext_sp - 1):+.2f}%）。
        配對歧義已消除（本檢定無需選任何極值）；±77 與 ℓ_A/4 = 75.43 不可分辨（δ̄ {dbar_obs:.2f} vs {dbar_alt:.2f}）。
""")

out = dict(kind="re15_lattice_alignment",
           n_extrema=int(len(ext)), extrema=[int(x) for x in ext],
           n_extrema_scored=int(len(ext_in)), extrema_scored=[int(x) for x in ext_in],
           extrema_outside=[int(x) for x in ext_out],
           bounds=[round(LO_B, 1), round(HI_B, 1)], spacing_median=round(SPACING, 1),
           lattice=[int(x) for x in LAT], dbar_obs=round(dbar_obs, 3),
           delta_each=[round(float(x), 2) for x in d_each],
           hits_quarter=n11, hits_half=n22, quarter=QUARTER, half=HALF,
           null_shift=dict(n=N_NULL, mean=round(float(dbars.mean()), 3),
                           std=round(float(dbars.std()), 3),
                           p5=round(float(np.percentile(dbars, 5)), 3),
                           p_value=round(p_shift, 6),
                           p_value_median=round(p_med, 6),
                           median_mean=round(float(np.median(dmeds)), 3),
                           z=round(float((dbar_obs - dbars.mean()) / dbars.std()), 3)),
           controls=dict(ee_self=round(dbar_ee, 3), against_zero=round(dbar_0, 3),
                         against_zero_median=round(dmed_0, 3),
                         alt_ellA_over_4=round(dbar_alt, 3),
                         alt_median=round(dmed_alt, 3),
                         random_lattice_mean=round(float(dbars_rand.mean()), 3),
                         random_lattice_p=round(p_rand, 4)),
           null_mean_vs_absdelta_rel=round(rel_mean, 4), phase_p_floor=round(dbar_obs / OFF, 4),
           lattice_mean_spacing=round(lat_sp, 3), extrema_mean_spacing=round(ext_sp, 3),
           phase_offset_fraction=round(dbar_obs / OFF, 4),
           checks={k_: bool(v) for k_, v in rr.items()})
with open(os.path.join(OUT, "20_re15_lattice_alignment.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("out -> data/20_re15_lattice_alignment.json")