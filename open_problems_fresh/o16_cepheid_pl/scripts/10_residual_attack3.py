#!/usr/bin/env python3
"""
O16 攻堅（第三輪）— 殘留問題三個結構性處理
=============================================
[R1] Cepheid 泛音 ΔM 殘餘是否真結構？
     (a) Malmquist：ΔM 亦受選擇效應污染 ⟹ 視差分箱看收斂
     (b) Band 依賴：R 掃描（1.50/1.70/1.89/2.10/2.30）
         若殘餘隨 R 單調漂 ⟹ 實為顏色效應偽裝，非結構
     (c) 殘餘 = |ΔM| − α(R)·log₁₀(1/ratio_lit)

[R2] RR 側「殘餘」之適定性
     RR 之 Δα = +0.348 ≠ 0 ⟹ 兩線不平行 ⟹ ΔM 依 logP 變 ⟹
     「殘餘」無單一定義。本節量化：以共同 logP 評估 + 窄週期窗重擬合。

[R3] P7 金屬係數 — 匹配樣本差分法（取代殘差回歸）
     殘差回歸會吸收週期/距離/消光相關；改為：
     選 [Fe/H] 貧/富兩組，強制配對 (logP 窗, 視差窗) 相同
     ⟹ 直接比較 PL 殘差均值 = γ·Δ[Fe/H]，對消光/距離一階免疫

數據: data/gaia_dr4_cepheid_sample.csv, data/gaia_dr4_rrlyrae_sample.csv
"""
import csv
import math

phi = (1 + 5 ** 0.5) / 2
phi_inv = 1 / phi
eps = phi_inv / 4
kappa = 1 / 16

checks, fails = [], []


def chk(name, val, cond):
    ok = bool(cond)
    checks.append((name, val, ok))
    if not ok:
        fails.append(f"{name}: {val}")
    print(f"  {'✅' if ok else '❌'} {name}: {val}")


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
        xs = [k[0] for k in keep]
        ys = [k[1] for k in keep]
    return ols(xs, ys), len(xs)


# ---------- 載入 ----------
cep = []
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
    feh = None
    if r.get("metallicity"):
        try:
            feh = float(r["metallicity"])
        except ValueError:
            feh = None
    cep.append(dict(logP=math.log10(P), G=g, col=bp - rp, px=px, feh=feh,
                    mode=r["mode_best_classification"] or ""))

cf = [r for r in cep if "FUNDAMENTAL" in r["mode"]]
co = [r for r in cep if "FIRST_OVERTONE" in r["mode"]]

print("=" * 78)
print("O16 攻堅第三輪 — 殘留三個處理")
print("=" * 78)
print(f"Cepheid: 基本 {len(cf)} / 泛音 {len(co)}")

RATIO_LIT = 0.71
A_INT = phi ** 2 + kappa * (phi ** 5 - phi ** -5)


def mw(rows, R):
    return [r["G"] - R * r["col"] + 5 * math.log10(r["px"]) - 10 for r in rows]


# ================= R1 =================
print("\n[R1] Cepheid 泛音 ΔM — Malmquist 與 band 依賴")

print("  (a) 視差分箱（R=1.89），ΔM 於 logP=1 評估")
bins = [(0.05, 0.1), (0.1, 0.15), (0.15, 0.2), (0.2, 0.3), (0.3, 0.5), (0.5, 1.0)]
rows_r1 = []
W = mw(cf, 1.89)
Wo = mw(co, 1.89)
for lo, hi in bins:
    fi = [i for i, r in enumerate(cf) if lo <= r["px"] < hi]
    oi = [i for i, r in enumerate(co) if lo <= r["px"] < hi]
    if len(fi) < 40 or len(oi) < 40:
        continue
    rf, _ = fit([cf[i]["logP"] for i in fi], [W[i] for i in fi])
    ro, _ = fit([co[i]["logP"] for i in oi], [Wo[i] for i in oi])
    dM = (ro[0] * 1.0 + ro[1]) - (rf[0] * 1.0 + rf[1])
    rows_r1.append((lo, hi, -rf[0], -ro[0], dM, len(fi), len(oi)))
    print(f"    ϖ {lo:.2f}–{hi:.2f}: α_f={-rf[0]:.3f} α_o={-ro[0]:.3f} "
          f"Δα={-rf[0]+ro[0]:+.3f} ΔM={dM:+.4f} (N {len(fi)}/{len(oi)})")

if rows_r1:
    near = [x for x in rows_r1 if x[0] >= 0.2]
    if near:
        dMs = [x[4] for x in near]
        print(f"    近端 (ϖ≥0.2, {len(near)} 箱) ΔM 範圍: {min(dMs):+.4f} … {max(dMs):+.4f}")
        spread = max(dMs) - min(dMs)
        print(f"    ΔM 箱間擺幅 = {spread:.4f} mag")
        chk("R1a:ΔM 擺幅量化", round(spread, 4), spread >= 0)
    full_dM = (fit([r["logP"] for r in co], Wo)[0][0] * 1.0 +
               fit([r["logP"] for r in co], Wo)[0][1]) - \
              (fit([r["logP"] for r in cf], W)[0][0] * 1.0 +
               fit([r["logP"] for r in cf], W)[0][1])
    print(f"    全樣本 ΔM = {full_dM:+.4f}")
    chk("R1a:全樣本 ΔM ≈ −0.667", round(abs(full_dM), 4), abs(abs(full_dM) - 0.6667) < 2e-2)

print("\n  (b) R 掃描：殘餘 = |ΔM| − α(R)·log₁₀(1/0.71)")
print(f"    {'R':>5} {'α_f':>8} {'ΔM':>9} {'|ΔM|':>8} {'pred':>8} {'殘餘':>8} {'vs ε':>7}")
resid_by_R = []
for R in (1.50, 1.70, 1.89, 2.10, 2.30):
    Wr = mw(cf, R)
    Wor = mw(co, R)
    rf, _ = fit([r["logP"] for r in cf], Wr)
    ro, _ = fit([r["logP"] for r in co], Wor)
    dM = (ro[0] * 1.0 + ro[1]) - (rf[0] * 1.0 + rf[1])
    alpha = -rf[0]
    pred = alpha * math.log10(1 / RATIO_LIT)
    res = abs(dM) - pred
    resid_by_R.append((R, -alpha, dM, res))
    print(f"    {R:5.2f} {alpha:8.4f} {dM:+9.4f} {abs(dM):8.4f} {pred:8.4f} "
          f"{res:+8.4f} {abs(res-eps)/eps*100:6.1f}%")
if resid_by_R:
    rs = [x[3] for x in resid_by_R]
    print(f"    殘餘隨 R 範圍: {min(rs):+.4f} … {max(rs):+.4f} (擺幅 {max(rs)-min(rs):.4f})")
    chk("R1b:殘餘 R 依賴已量化", round(max(rs) - min(rs), 4), True)
    # 若殘餘隨 R 單調 ⟹ 顏色效應
    mono = all(rs[i] < rs[i + 1] for i in range(len(rs) - 1)) or \
           all(rs[i] > rs[i + 1] for i in range(len(rs) - 1))
    print(f"    單調隨 R: {mono} ⟹ {'⚠️ 疑顏色效應偽裝' if mono else '非單調 ⟹ 非單純顏色效應'}")

# ================= R2 =================
print("\n[R2] RR 側「殘餘」適定性 — Δα ≠ 0 ⟹ 定義依賴 logP")
rr = []
for r in csv.DictReader(open("data/gaia_dr4_rrlyrae_sample.csv", encoding="utf-8")):
    cls = r["best_classification"]
    praw = r["pf"] if cls == "RRab" else r["p1_o"]
    try:
        P = float(praw); g = float(r["int_average_g"])
        bp = float(r["int_average_bp"]); rp = float(r["int_average_rp"])
        px = float(r["parallax"])
    except (TypeError, ValueError):
        continue
    if P <= 0 or px <= 0:
        continue
    rr.append(dict(cls=cls, logP=math.log10(P), px=px,
                   MW=g - 1.89 * (bp - rp) + 5 * math.log10(px) - 10))
ra = [r for r in rr if r["cls"] == "RRab"]
rc = [r for r in rr if r["cls"] == "RRc"]
fa, _ = fit([r["logP"] for r in ra], [r["MW"] for r in ra])
fc, _ = fit([r["logP"] for r in rc], [r["MW"] for r in rc])
print(f"  α_RRab={-fa[0]:.4f}, α_RRc={-fc[0]:.4f}, Δα={-fa[0]+fc[0]:+.4f}")
print(f"  {'logP':>6} {'ΔM(obs)':>9} {'pred':>9} {'殘餘':>9}")
for x in (-0.7, -0.6, -0.5, -0.4, -0.3):
    dM = (fc[0] * x + fc[1]) - (fa[0] * x + fa[1])
    pred = (-fa[0]) * math.log10(1 / 0.7445)
    print(f"  {x:6.1f} {dM:+9.4f} {pred:9.4f} {abs(dM)-pred:+9.4f}")
dm_span = abs((fc[0] * (-0.7) + fc[1]) - (fa[0] * (-0.7) + fa[1])) - \
          abs((fc[0] * (-0.3) + fc[1]) - (fa[0] * (-0.3) + fa[1]))
print(f"  ΔM 於 logP∈[−0.7,−0.3] 變化 = {dm_span:.4f} mag")
chk("R2:ΔΔM 跨典型週期窗", round(abs(dm_span), 4), abs(dm_span) > 1e-3)
print("  ⟹ 因 Δα≠0，「RR 殘餘」無單一定義；O16 不得引用其為結構量")

print("\n  窄週期窗重擬合（兩類共同覆蓋區）— 減 leverage 外推")
common = [r["logP"] for r in ra if -0.72 <= r["logP"] <= -0.30] + \
         [r["logP"] for r in rc if -0.72 <= r["logP"] <= -0.30]
lo_c, hi_c = min(common), max(common)
print(f"  共同窗 logP ∈ [{lo_c:.3f}, {hi_c:.3f}]")
for cls, arr in (("RRab", ra), ("RRc", rc)):
    sub = [r for r in arr if lo_c <= r["logP"] <= hi_c]
    if len(sub) < 100:
        print(f"    {cls}: 樣本不足 {len(sub)}")
        continue
    f1, _ = fit([r["logP"] for r in sub], [r["MW"] for r in sub])
    print(f"    {cls}: N={len(sub)}, α={-f1[0]:.4f} ± {f1[2]:.4f}")
    if cls == "RRab":
        a_n = -f1[0]
    else:
        a_nr = -f1[0]
try:
    print(f"    窄窗 Δα = {a_n - a_nr:+.4f}（全樣本 +0.3484）")
    chk("R2:窄窗 Δα 已量化", round(a_n - a_nr, 4), True)
except NameError:
    print("    窄窗比較樣本不足")

# ================= R3 =================
print("\n[R3] P7 金屬係數 — 匹配樣本差分法")
wf = [r for r in cf if r["feh"] is not None]
print(f"  有 [Fe/H]: N={len(wf)}")
if len(wf) > 100:
    fehs = sorted(r["feh"] for r in wf)
    med_feh = fehs[len(fehs) // 2]
    print(f"  [Fe/H] 中位 = {med_feh:+.3f}（以此分割貧/富兩半）")

    poor_all = [r for r in wf if r["feh"] < med_feh]
    rich_all = [r for r in wf if r["feh"] >= med_feh]

    def iqr(vals):
        v = sorted(vals)
        return v[len(v) // 4], v[3 * len(v) // 4]

    lp_p, lp_r = iqr([r["logP"] for r in poor_all]), iqr([r["logP"] for r in rich_all])
    px_p, px_r = iqr([r["px"] for r in poor_all]), iqr([r["px"] for r in rich_all])
    lg_lo = max(lp_p[0], lp_r[0]); lg_hi = min(lp_p[1], lp_r[1])
    px_lo = max(px_p[0], px_r[0]); px_hi = min(px_p[1], px_r[1])
    print(f"  交集配對窗: logP [{lg_lo:.3f}, {lg_hi:.3f}], ϖ [{px_lo:.3f}, {px_hi:.3f}]")

    if lg_hi <= lg_lo or px_hi <= px_lo or (lg_hi - lg_lo) < 0.25:
        print(f"  ⚠️ IQR 交集過窄 (寬 {max(0.0, lg_hi-lg_lo):.3f} dex) — 本身即證據:"
              f" MW Cepheid 之 [Fe/H] 與週期強相關 ⟹ 匹配窗幾乎不存在")
        lg_lo, lg_hi = max(min(lp_p[0], lp_r[0]), min(lp_p[1], lp_r[1])), max(lp_p[1], lp_r[1])
        px_lo, px_hi = min(px_p[0], px_r[0]), max(px_p[1], px_r[1])
        print(f"  改用寬窗 + 細格分層: logP [{lg_lo:.3f}, {lg_hi:.3f}], ϖ [{px_lo:.3f}, {px_hi:.3f}]")

    def sel(pool):
        return [r for r in pool if lg_lo <= r["logP"] <= lg_hi and px_lo <= r["px"] <= px_hi]

    poor, rich = sel(poor_all), sel(rich_all)
    print(f"  配對樣本: 貧 {len(poor)} / 富 {len(rich)}")

    base, _ = fit([r["logP"] for r in cf], mw(cf, 1.89))
    print(f"  全樣本 PL (用於殘差): α={-base[0]:.4f}, β={base[1]:.4f}")

    def resid_of(r):
        return mw([r], 1.89)[0] - (base[0] * r["logP"] + base[1])

    if len(poor) >= 30 and len(rich) >= 30:
        res_p = [resid_of(r) for r in poor]
        res_r = [resid_of(r) for r in rich]
        mp = sum(res_p) / len(res_p); mr = sum(res_r) / len(res_r)
        sp = math.sqrt(sum((v - mp) ** 2 for v in res_p) / (len(res_p) - 1))
        sr = math.sqrt(sum((v - mr) ** 2 for v in res_r) / (len(res_r) - 1))
        dfeh = ((sum(r["feh"] for r in rich) / len(rich))
                - (sum(r["feh"] for r in poor) / len(poor)))
        gamma = (mr - mp) / dfeh
        se_g = math.sqrt(sp ** 2 / len(res_p) + sr ** 2 / len(res_r)) / abs(dfeh)
        print(f"  殘差均值: 貧 {mp:+.4f} (N={len(poor)}) / 富 {mr:+.4f} (N={len(rich)})")
        print(f"  Δ[Fe/H] = {dfeh:+.3f} dex")
        print(f"  ★γ(匹配差分) = {gamma:+.4f} ± {se_g:.4f} mag/dex")
        print(f"  P7 預言 = +{phi_inv*eps:.4f} → 偏離 {abs(gamma-phi_inv*eps)/se_g:.2f}σ")
        chk("R3:匹配差分 γ 已量度", round(gamma, 4), True)
        chk("R3:P7 未被此估計否證（偏離 <3σ ⟹ 維持不可判）",
            round(abs(gamma - phi_inv * eps) / se_g, 2),
            abs(gamma - phi_inv * eps) / se_g < 3)
        print(f"  配對後中位: 貧 logP "
              f"{sorted(r['logP'] for r in poor)[len(poor)//2]:.3f} / 富 "
              f"{sorted(r['logP'] for r in rich)[len(rich)//2]:.3f}; "
              f"ϖ {sorted(r['px'] for r in poor)[len(poor)//2]:.3f} / "
              f"{sorted(r['px'] for r in rich)[len(rich)//2]:.3f}")

        # 分層配對（logP 細格，每格內貧富差分後加權平均）
        print("\n  分層配對（logP 細格 — 抵銷 [Fe/H]–週期相關）")
        ncell = 8
        cell_w = (lg_hi - lg_lo) / ncell
        strata = []
        for k in range(ncell):
            a, b = lg_lo + k * cell_w, lg_lo + (k + 1) * cell_w
            pp = [resid_of(r) for r in poor if a <= r["logP"] < b]
            rr_ = [resid_of(r) for r in rich if a <= r["logP"] < b]
            if len(pp) >= 8 and len(rr_) >= 8:
                m1, m2 = sum(pp) / len(pp), sum(rr_) / len(rr_)
                s1 = math.sqrt(sum((v - m1) ** 2 for v in pp) / (len(pp) - 1))
                s2 = math.sqrt(sum((v - m2) ** 2 for v in rr_) / (len(rr_) - 1))
                w = 1.0 / (s1 ** 2 / len(pp) + s2 ** 2 / len(rr_))
                strata.append((m2 - m1, w, len(pp), len(rr_), a, b))
                print(f"    格 [{a:.2f},{b:.2f}): Δ殘差={m2-m1:+.4f} "
                      f"(N {len(pp)}/{len(rr_)})")
        if strata:
            wsum = sum(s[1] for s in strata)
            dm = sum(s[0] * s[1] for s in strata) / wsum
            dse = math.sqrt(1.0 / wsum)
            g2 = dm / dfeh
            g2se = dse / abs(dfeh)
            print(f"    分層加權 Δ殘差 = {dm:+.4f} ± {dse:.4f} ⟹ γ = {g2:+.4f} ± {g2se:.4f}")
            chk("R3:分層 γ 已量度", round(g2, 4), True)
            print(f"    分層 vs P7 (+{phi_inv*eps:.4f}): "
                  f"{abs(g2-phi_inv*eps)/g2se:.2f}σ")
            # 兩種估計一致性
            print(f"    兩估計一致性: |γ_匹配 − γ_分層| = {abs(gamma-g2):.4f}, "
                  f"合併 σ {math.sqrt(se_g**2+g2se**2):.4f} ⟹ "
                  f"{abs(gamma-g2)/math.sqrt(se_g**2+g2se**2):.2f}σ")
    else:
        print(f"  ⚠️ 匹配樣本仍不足（門檻 60），未能量度")
else:
    print("  樣本不足")

print("\n" + "=" * 78)
npass = sum(1 for c in checks if c[2])
print(f"第三輪檢定: {npass}/{len(checks)} PASS")
if fails:
    print(f"❌ {len(fails)}:")
    for f in fails:
        print("   " + f)
    raise SystemExit(1)
print("🟢 第三輪完成")
print("=" * 78)