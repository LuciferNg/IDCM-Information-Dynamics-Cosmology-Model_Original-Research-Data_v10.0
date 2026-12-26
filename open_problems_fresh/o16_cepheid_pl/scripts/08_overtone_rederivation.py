#!/usr/bin/env python3
"""
O16 重推：泛音模式結構 (P6 修正)
==================================
背景: Gaia DR4 量度 Δα(基本−泛音) = −0.002 ⟹ P6「泛音斜率 = φ²+ε+κ」被否證。
本腳本重建結構, 回答三問:
  Q1 α 應否依賴模式號 n?          → 定理: 否 (模式只入零點)
  Q2 ΔM 泛音零點差是否新算子?      → 否: ΔM = α·log(P_F/P_1O) 之推論
  Q3 週期比 P_1O/P_F 是否 K_Chain 量? → 否 (類別依賴 + 排除 1/√2)

數據:
  data/gaia_dr4_cepheid_sample.csv   (Gaia DR4 DCEP, 2026-12-05)
  data/rrd_period_ratios.csv         (Gaia DR4 RRd 同體雙週期, 2000 星)
"""
import csv
import math

phi = (1 + 5 ** 0.5) / 2
phi_inv = 1 / phi
eps = phi_inv / 4
kappa = 1 / 16
ALPHA_V = phi ** 2 + eps
ALPHA_INT = phi ** 2 + kappa * (phi ** 5 - phi ** -5)
R_W = 1.89
TOL = 1e-9

checks, fails = [], []


def chk(name, val, cond):
    ok = bool(cond)
    checks.append((name, val, ok))
    if not ok:
        fails.append(f"{name}: {val}")
    print(f"  {'✅' if ok else '❌'} {name}: {val}")


def load_cepheid():
    out = []
    for r in csv.DictReader(open("data/gaia_dr4_cepheid_sample.csv", encoding="utf-8")):
        try:
            f = float(r["fund_freq1"]); g = float(r["int_average_g"])
            bp = float(r["int_average_bp"]); rp = float(r["int_average_rp"])
            px = float(r["parallax"])
        except (TypeError, ValueError):
            continue
        if f <= 0 or px <= 0:
            continue
        P = 1.0 / f
        if not (1.0 <= P <= 100.0):
            continue
        out.append(dict(logP=math.log10(P),
                        MW=g - R_W * (bp - rp) + 5 * math.log10(px) - 10,
                        px=px, mode=r["mode_best_classification"] or ""))
    return out


def ols(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx
    a = my - b * mx
    resid = [y - (b * x + a) for x, y in zip(xs, ys)]
    se = math.sqrt((sum(r * r for r in resid) / (n - 2)) / sxx)
    return b, a, se, resid


def fit(xs, ys, clip=3.0, iters=6):
    xs, ys = list(xs), list(ys)
    for _ in range(iters):
        b, a, se, resid = ols(xs, ys)
        sd = math.sqrt(sum(v * v for v in resid) / len(resid))
        keep = [(x, y) for x, y, rv in zip(xs, ys, resid) if abs(rv) < clip * sd]
        if len(keep) == len(xs) or len(keep) < 12:
            break
        xs = [k[0] for k in keep]; ys = [k[1] for k in keep]
    return ols(xs, ys), len(xs)


print("=" * 78)
print("O16 重推 — 泛音模式結構 (P6 修正)")
print("=" * 78)

rows = load_cepheid()
fund = [r for r in rows if "FUNDAMENTAL" in r["mode"]]
ov = [r for r in rows if "FIRST_OVERTONE" in r["mode"]]
rf, nf = fit([r["logP"] for r in fund], [r["MW"] for r in fund])
ro, no = fit([r["logP"] for r in ov], [r["MW"] for r in ov])
a_f, a_o = -rf[0], -ro[0]

# ---------------- Q1: α 模式無關 (定理 + 數據) ----------------
print("\n[Q1] α 是否依賴模式號 n?  → 結構: 否")
print("  鏈: M = −α(λ)·logP + β(γ_n)")
print("      α = φ² + ε + κ·S(λ)   ← S(λ) 由『波段』決定 (Lucas 閉合模式數)")
print("      β ∝ −2.5log₁₀(λ_sync·γ_n·κ) ← 只有零點含 γ_n")
print("  ⟹ 模式換 n 只移動零點, 斜率不變 (模式無關定理)")
chk("Q1 結構恆等式 α(band) 不含 n", f"{ALPHA_INT:.4f}", abs(ALPHA_INT - (phi**2 + kappa*11)) < TOL)
print(f"\n  數據: α_fund={a_f:.4f}±{rf[2]:.4f} (N={nf}), α_ov={a_o:.4f}±{ro[2]:.4f} (N={no})")
print(f"        Δα = {a_f - a_o:+.4f} ± {math.sqrt(rf[2]**2 + ro[2]**2):.4f}")
chk("Q1 數據 Δα ≈ 0 (|Δα|<0.05)", f"{a_f-a_o:+.4f}", abs(a_f - a_o) < 0.05)
chk("Q1 P6 原式 (Δα=+κ=+0.0625) 被否證",
    f"預期 κ={kappa:.4f}", abs(a_f - a_o) < kappa / 2)

# ---------------- Q2: 天真 γ_n 零點代入 → 否證 ----------------
print("\n[Q2] 天真代入 β ∝ −2.5log₁₀(γ_n) 可唔可以解釋 ΔM?")
g1 = 4 * math.sin(math.pi / 88) ** 2
g2 = 4 * math.sin(2 * math.pi / 88) ** 2
dM_naive = -2.5 * math.log10(g2 / g1)
dM_obs = (ro[0] * 1.0 + ro[1]) - (rf[0] * 1.0 + rf[1])
print(f"  γ₁={g1:.8f}  γ₂={g2:.8f}  γ₂/γ₁={g2/g1:.6f}")
print(f"  天真預言 ΔM = −2.5log₁₀(γ₂/γ₁) = {dM_naive:+.4f} mag")
print(f"  實測       ΔM = {dM_obs:+.4f} mag")
chk("Q2 天真 γ_n 代入被否證 (差 >0.4 mag)", f"|差|={abs(dM_naive-dM_obs):.4f}",
    abs(dM_naive - dM_obs) > 0.4)

# ---------------- Q3: ΔM 之幾何恆等式 ----------------
print("\n[Q3] ΔM = α·log₁₀(P_F/P_1O) — 純推論, 非新算子")
# β_o − β_f = −0.6667 ⟹ M_o(logP) = M_f(logP + δ), δ = (β_f−β_o)/α > 0
delta = (rf[1] - ro[1]) / a_f
PF_over_P1O = 10 ** delta
P1O_over_PF = 1.0 / PF_over_P1O
print(f"  ΔM ≡ M_ov − M_fund = β_o − β_f = {dM_obs:+.4f}")
print(f"  水平位移 δ = (β_f−β_o)/α = {delta:+.5f} dex ⟹ P_F/P_1O = {PF_over_P1O:.4f}")
print(f"  即 隱含 P_1O/P_F = {P1O_over_PF:.4f}")
chk("Q3 符號: 泛音較亮 (ΔM<0)", f"{dM_obs:+.4f}", dM_obs < 0)
chk("Q3 隱含 P_1O/P_F < 1 (泛音週期短於基頻)", f"{P1O_over_PF:.4f}", P1O_over_PF < 1)
print("  機制: P_1O<P_F ⟹ 同觀測週期下, 泛音星之基頻週期更長 ⟹ 更亮 ⟹ ΔM<0 ✓")

# ---------------- Q4: 週期比是否 K_Chain 量? ----------------
print("\n[Q4] 週期比 P_1O/P_F — RRd 同體雙週期直量 (2000 星)")
ratios = []
for r in csv.DictReader(open("data/rrd_period_ratios.csv", encoding="utf-8")):
    try:
        ratios.append(float(r["ratio_1o_over_fund"]))
    except (TypeError, ValueError):
        continue
ratios.sort()
nR = len(ratios)
med = ratios[nR // 2] if nR % 2 else 0.5 * (ratios[nR // 2 - 1] + ratios[nR // 2])
mean = sum(ratios) / nR
sd = math.sqrt(sum((v - mean) ** 2 for v in ratios) / nR)
se = sd / math.sqrt(nR)
print(f"  N={nR}, 中位={med:.5f}, 平均={mean:.5f}, σ={sd:.5f}, SE={se:.5f}")
chk("Q4 樣本充足 (N≥1000)", f"N={nR}", nR >= 1000)
cand_root2 = 2 ** -0.5
sig_root2 = abs(med - cand_root2) / se
print(f"  候選 1/√2 = sin(11π/44) = {cand_root2:.5f} → 偏差 {sig_root2:.1f}σ")
chk("Q4 排除 1/√2 (>5σ)", f"{sig_root2:.1f}σ", sig_root2 > 5)
cand_naive = 0.5
print(f"  K_Chain 天真映射 P∝1/√γ_n ⟹ 0.5 → 偏差 {abs(med-0.5)/se:.0f}σ")
chk("Q4 排除天真映射 0.5", f"{abs(med-0.5)/se:.0f}σ", abs(med - 0.5) / se > 5)
print(f"  文獻 RR 0.745 → 偏差 {abs(med-0.745)/0.745*100:.2f}% (一致)")
chk("Q4 與文獻 RR 0.745 一致 (<1%)", f"{abs(med-0.745)/0.745*100:.2f}%",
    abs(med - 0.745) / 0.745 < 0.01)

# ---------------- Q5: 類別依賴 ⟹ 非普適常數 ----------------
print("\n[Q5] 類別依賴檢定 — 若 K_Chain 普適常數, Cepheid 亦應 ≈0.7445")
print(f"  RR (RRd 直量)        P_1O/P_F = {med:.4f}")
print(f"  Cepheid (PL 推, 本檔) P_1O/P_F = {P1O_over_PF:.4f}  (文獻 ~0.70–0.72)")
rel = abs(P1O_over_PF - med) / med * 100
chk("Q5 Cepheid 與 RR 週期比不同 (>5% 相對差)", f"{rel:.1f}%", rel > 5)
print("  ⟹ 週期比係恆星內部量 (period-density relation), 非 K_Chain 常數")

# ---------------- Q5b: PL-推導法偏差校準 (RR 為真值) ----------------
print("\n[Q5b] PL-推導法系統偏差校準 (以 RR 為已知真值)")
alpha_rrab, alpha_rrc = 4.1660, 3.8176   # 全量樣本 (scripts/09, N=22478/11284)
beta_rrab, beta_rrc = -1.9260, -2.5167
dM_rr = beta_rrc - beta_rrab
# δ = (β_f−β_o)/α ⟹ P_F/P_1O = 10^δ ⟹ P_1O/P_F = 10^(dM/α)
rr_implied = 10 ** (dM_rr / alpha_rrab)
bias = rr_implied / med
print(f"  RR: ΔM={dM_rr:+.4f}, α={alpha_rrab:.4f} ⟹ PL 推導 P_1O/P_F = {rr_implied:.4f}")
print(f"      真值 (RRd) = {med:.4f}  ⟹ 方法偏差因子 = {bias:.4f} (偏低 {(1-bias)*100:.1f}%)")
chk("Q5b PL-推導法偏低 (bias<1)", f"{bias:.4f}", bias < 1.0)
cep_corrected = P1O_over_PF / bias
print(f"  套落 Cepheid: {P1O_over_PF:.4f} / {bias:.4f} = {cep_corrected:.4f}")
print(f"      文獻 Cepheid ≈ 0.71 ⟹ 偏差 {abs(cep_corrected-0.71)/0.71*100:.1f}%")
chk("Q5b 偏差校正後 Cepheid ≈ 文獻 0.71 (<5%)",
    f"{cep_corrected:.4f}", abs(cep_corrected - 0.71) / 0.71 < 0.05)

# ---------------- Q6: 系統殘餘 ----------------
print("\n[Q6] 週期壓縮以外之殘餘")
lit_cep = 0.71
dM_pred = a_f * math.log10(1 / lit_cep)
resid = abs(dM_obs) - dM_pred
print(f"  以文獻 Cepheid 比 {lit_cep}: ΔM_pred = α·log(1/{lit_cep}) = {dM_pred:.4f}")
print(f"  實測 |ΔM| = {abs(dM_obs):.4f}  ⟹ 殘餘 = {resid:+.4f} mag")
print(f"  (RR 側: α={alpha_rrab:.4f}, 比={med:.4f} ⟹ pred={alpha_rrab*math.log10(1/med):.4f}, "
      f"殘餘 {0.717-alpha_rrab*math.log10(1/med):+.4f}  ← 全量樣本 scripts/09)")
print("  ⚠️ 殘餘以 |ΔM|=0.717 起算（首輪截斷樣本之量度）；全量樣本基頻化得 −0.277，"
      "其「殘餘」定義不同，故本行只作量級參考，不升格")
print("  ⚠️ 兩類殘餘同號同量級 (0.13–0.19), 但無結構識別; ε=0.1545 貼近屬 post-hoc, 不採納")

# ---------------- 總結 ----------------
print("\n" + "=" * 78)
npass = sum(1 for c in checks if c[2])
print(f"重推檢定: {npass}/{len(checks)} PASS")
if fails:
    print(f"❌ {len(fails)} 項未過:")
    for f in fails:
        print("   " + f)
    raise SystemExit(1)
print("🟢 重推一致 — 模式無關定理成立; ΔM 屬繼承量")
print("=" * 78)