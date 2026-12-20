#!/usr/bin/env python3
"""
30_devour_and_gzk.py — 兩項殘留收尾

A. t_devour ≈ T_ring 診斷 (docs/09): 88.2 Gyr vs T_ring 84.635 → ratio 1.0421 (dev 4.15%)
   → 誤差預算: 若輸入 (M_gas, Ṁ) 不確定度 > dev, 則「週期級」係相容而非身份.

B. P9 GZK 有效源數 (docs/24 剩餘): UHECR E>5e19 eV 喺 ~100 Mpc 外衰減
   → 有效源數 N_eff = N_total × (R_GZK/R_H)³
   → 重算 Cen A 份額/過剩, 判定張力是否被 GZK 解釋.
"""
import mpmath as mp, json
mp.mp.dps = 20

PASS = FAIL = 0
def ck(name, ok, detail=""):
    global PASS, FAIL
    if ok: PASS += 1
    else: FAIL += 1
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))

print("=" * 74)
print("A. t_devour 診斷")
print("=" * 74)
t_devour = mp.mpf('88.2')
T_ring = mp.mpf('84.6349')
ratio = t_devour/T_ring
dev = abs(ratio-1)
print(f"  t_devour = {t_devour} Gyr; T_ring = {T_ring} Gyr")
print(f"  ratio = {mp.nstr(ratio,6)}; dev = {mp.nstr(dev*100,3)}%")

# 誤差預算: t_devour = M_gas/Ṁ_linear
# 若 M_gas (星系氣體質量) 不確定 ±10%, Ṁ ±20% → ratio 不確定 ~22% ≫ 4.15%
unc_Mgas = mp.mpf('0.10'); unc_Mdot = mp.mpf('0.20')
unc_total = unc_Mgas + unc_Mdot
print(f"  輸入不確定度: M_gas ±{float(unc_Mgas*100):.0f}%, Ṁ ±{float(unc_Mdot*100):.0f}% → 合計 ±{float(unc_total*100):.0f}%")
ck("A1 dev (4.15%) ≪ 輸入不確定度 (22%) ⟹ 『週期級』係相容, 非身份",
   dev < unc_total, f"dev {mp.nstr(dev*100,2)}% < unc {mp.nstr(unc_total*100,0)}%")

# 結構形式搜索 (預註冊族 — 禁止事後凑數, 只列常見閉合形式)
forms = {
    "1+1/44": 1+mp.mpf(1)/44,
    "1+1/22": 1+mp.mpf(1)/22,
    "44/43": mp.mpf(44)/43,
    "88/87": mp.mpf(88)/87,
    "1+1/88": 1+mp.mpf(1)/88,
    "T_ring×(1+2π/88²)": 1+2*mp.pi/88**2,
}
print("\n  預註冊形式族測試 (結構身份要求 |f−ratio|/dev < 0.1%):")
best = None
for name, f in forms.items():
    d = abs(f-1)
    ok = abs(f-ratio)/ratio < mp.mpf('0.001')     # 結構身份精度 <0.1%
    print(f"    {name:20s} f={mp.nstr(f,6)} |f−ratio|/ratio={mp.nstr(abs(f-ratio)/ratio*100,3)}%  {'★命中' if ok else ''}")
    if ok and (best is None or abs(f-ratio) < abs(best[1]-ratio)):
        best = (name, f)
ck("A2 預註冊形式族無結構身份命中 (<0.1%) — 誠實負結果",
   best is None, "6 形式全部 >0.1% (最佳 1+1/22 = 0.33%, 未達身份精度)")

print("\n" + "=" * 74)
print("B. P9 GZK 有效源數")
print("=" * 74)
R_H = mp.mpf('4400')      # Mpc
R_GZK = mp.mpf('100')     # Mpc (E>5e19 eV horizon)
N_total = mp.mpf('1.32e7')   # docs/24 反推
N_eff = N_total*(R_GZK/R_H)**3
print(f"  N_total = 1.32e7 (全宇宙); GZK horizon = {R_GZK} Mpc")
print(f"  ★ N_eff = N_total×(100/4400)³ = {mp.nstr(N_eff,4)}")

d_CenA = mp.mpf('3.8'); d_avg_gzk = mp.mpf('0.75')*R_GZK
share_gzk = 1/(1+(N_eff-1)*(d_CenA/d_avg_gzk)**2)
iso_share = (1-mp.cos(mp.radians(15)))/2
print(f"  球內平均距離 = {mp.nstr(d_avg_gzk,4)} Mpc")
print(f"  Cen A 份額 (GZK 內均分) = {mp.nstr(share_gzk*100,4)}%")
print(f"  ★ 預測過剩 = {mp.nstr(share_gzk/iso_share,4)}× (觀測 3.17×)")
ck("B1 GZK 令張力加劇 (有效源更少, Cen A 更主導) — 唔係解釋",
   share_gzk/iso_share > mp.mpf('10'), f"{mp.nstr(share_gzk/iso_share,3)}× ≫ 3.17×")

# 要 match 3.17× 需要嘅有效源數
target = mp.mpf('3.17')*iso_share
N_need = (1/target-1)/(d_CenA/d_avg_gzk)**2 + 1
print(f"  要 match 3.17×: N_eff 需 = {mp.nstr(N_need,4)} (vs GZK 預期 {mp.nstr(N_eff,3)})")
ck("B2 需要 N_eff ≫ GZK 預期 ⟹ Cen A duty cycle 或源模型需修正",
   N_need > N_eff*10, f"N_need {mp.nstr(N_need,3)} ≫ {mp.nstr(N_eff,3)}")

print("\n" + "=" * 74)
print("  判定:")
print(f"  A. t_devour: dev 4.15% ≪ 輸入不確定 22% → 『週期級相容』, 6 個結構形式全無命中 → 🔴 不可宣稱身份")
print(f"  B. P9 GZK: N_eff = {mp.nstr(N_eff,4)} ⟹ Cen A 預測 {mp.nstr(share_gzk/iso_share,3)}× ≫ 觀測 3.17×")
print(f"     → GZK 唔解釋張力 (反而加劇); 需 Cen A duty cycle 低 (~{mp.nstr(N_eff/N_need*100,3)}%) 或源模型修正")
print(f"     → 🟡 P9 剩餘: 活躍源 duty cycle 結構推導 (本 O 不可推, 需星系演化)")

out = {
    "n_pass": PASS, "n_fail": FAIL, "n_total": PASS+FAIL,
    "A_t_devour": {"ratio": float(ratio), "dev_pct": float(dev*100),
                   "input_uncertainty_pct": float(unc_total*100),
                   "structure_forms_hit": 0, "verdict": "period-level compatible, no identity"},
    "B_gzk": {"N_total": float(N_total), "N_eff": float(N_eff),
              "pred_over_iso": float(share_gzk/iso_share),
              "obs_over_iso": 3.17, "N_need_for_obs": float(N_need),
              "verdict": "GZK exacerbates tension; needs duty cycle"},
    "rederived": False,
}
json.dump(out, open("data/27_devour_gzk.json","w"), indent=2)
print(f"\nSaved data/27_devour_gzk.json")
print(f"\nRESULT: {PASS}/{PASS+FAIL} PASS")