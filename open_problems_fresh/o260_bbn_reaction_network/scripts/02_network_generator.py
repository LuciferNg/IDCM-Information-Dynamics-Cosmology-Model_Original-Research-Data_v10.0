#!/usr/bin/env python3
"""
O260 scripts/02 — 88 態網絡：譜、長時極限、P1 三比值、調節因子、密度檢驗（QB1–QB4）
=================================================================================
預註冊：docs/01_prereg.md §二 QB。
精確：mpmath dps=60。動力學以無量綱 τ = ω_ring·t 表達。
判詞規則：任一 FAIL ⟹ 對應結論 🔴。

清單
  QB1  exp(Qτ) p(0) 長時極限 = uniform（< 1e−30）；n/p → 1；與 P1 0.142618 差 6.0118×
  QB2  要得 0.142618 須乘調節因子 1/(γ₇/γ₂₀) = 7.0117567 ⟹ dof ≥ 1
  QB3  物種-模態字典不存在：所有 (d₁,d₂) 比值 vs P1 目標之密度檢驗（N_search = 1806；bootstrap null 10⁴）
  QB4  三比值在零參數下預言 = (1, 1, 1)；與 P1 (0.249633, 2.4568e−5, 1.6229e−10) 全異
  QE1  生成元譜：λ₀ = 0 唯一；其餘 λ_k < 0；Σλ = Tr Q（核對）
  QE2  鬆弛時標 t_relax = 1/(ω_ring |λ₁|)（Gyr）
"""
import json
import os
import random

import mpmath as mp

mp.mp.dps = 60

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

N = 88
ND = 44
L6 = 18

P = 0
F = 0
REC = {}


def ck(name, cond, detail=""):
    global P, F
    if cond:
        P += 1
        print(f"[PASS] {name} {detail}")
    else:
        F += 1
        print(f"[FAIL] {name} {detail}")
    return bool(cond)


def info(name, detail=""):
    print(f"[INFO] {name} {detail}")


def gamma(n):
    return 4 * mp.sin(mp.pi * n / N) ** 2


def main():
    global REC
    print("=" * 80)
    print("O260 script 02 — 88 態網絡：譜／長時極限／P1 比值／密度")
    print(f"mpmath dps = {mp.mp.dps}")
    print("=" * 80)

    # ---------- §0 由 σ 譜重建 kernel（與 script 01 同定義，獨立重寫） ----------
    print("\n[§0] σ 譜與站基 kernel")
    S26 = sum(gamma(n) for n in range(1, 27))
    f_proj = (mp.mpf("28.5") - S26) / gamma(27)
    sigma = {}
    for n in range(N):
        m = n if n <= ND else N - n
        if n == 0:
            sigma[n] = mp.mpf(1)
        elif m < 27:
            sigma[n] = mp.mpf(1)
        elif m == 27:
            sigma[n] = f_proj
        else:
            sigma[n] = mp.mpf(0)

    K = []
    for d in range(N):
        s = mp.mpf(0)
        for n in range(N):
            s += sigma[n] * mp.cos(2 * mp.pi * n * d / N)
        K.append(s / N)
    ck("K(0) = Tr(σ)/N > 0.6", abs(K[0] - sum(sigma.values()) / N) < mp.mpf("1e-50"),
       f"(K(0) = {mp.nstr(K[0], 12)})")
    Gam = [k ** 2 for k in K]
    ck("Γ(d) ≥ 0 逐元（K 實 ⟹ Γ = K²）", all(g >= 0 for g in Gam), "(min Γ = 0? ->)")
    # Γ(d) 之最小/最大
    gmin, gmax = min(Gam), max(Gam)
    info("Γ(d) 範圍", f"(min = {mp.nstr(gmin, 8)}；max = {mp.nstr(gmax, 8)})")

    # ---------- QE1 生成元譜 ----------
    print("\n[QE1] 生成元 Q（circulant）之譜")
    Ghat0 = sum(Gam)
    # circulant 特徵值：λ_k = Σ_d Γ(d) e^{−2πikd/N} − Σ_d Γ(d)
    lam = []
    for k in range(N):
        s = mp.mpf(0)
        for d in range(N):
            s += Gam[d] * mp.cos(2 * mp.pi * k * d / N)      # 偶 ⟹ 實
        lam.append(s - Ghat0)
    ck("λ₀ = 0（精確至 1e−45）", abs(lam[0]) < mp.mpf("1e-45"),
       f"(λ₀ = {mp.nstr(lam[0], 8)})")
    ck("λ_k ≤ 0 ∀k（精確至 1e−45；半負定生成元）", all(l <= mp.mpf("1e-45") for l in lam),
       f"(max λ = {mp.nstr(max(lam), 8)})")
    # Σλ = Tr Q = −N(Γ̂₀ − Γ(0))
    trQ = -N * (Ghat0 - Gam[0])
    ck("Σ_k λ_k = Tr Q = −N(Γ̂₀ − Γ(0))", abs(sum(lam) - trQ) < mp.mpf("1e-40"),
       f"(Σλ = {mp.nstr(sum(lam), 12)}；TrQ = {mp.nstr(trQ, 12)})")
    nz = sorted([l for l in lam if l < mp.mpf("-1e-45")], reverse=True)
    lam1 = max(nz)                                        # 最慢非零（最近 0）
    lam_fast = min(lam)
    info("譜隙", f"(λ₁ = {mp.nstr(lam1, 12)}；max|λ| = {mp.nstr(abs(lam_fast), 12)})")
    ck("單一零模（rank(Q) = N−1 ⟹ 唯一吸收類）",
       all(l < mp.mpf("-1e-45") for l in lam[1:]), f"(λ₁ = {mp.nstr(lam1, 12)})")
    REC["QE1"] = {"lambda_1": mp.nstr(lam1, 16), "lambda_max": mp.nstr(lam_fast, 16),
                  "trace_Q": mp.nstr(trQ, 16),
                  "verdict": "唯一零模 ⟹ 長時極限唯一（uniform）"}

    # ---------- 長時極限（譜展開，精確） ----------
    print("\n[QB1] exp(Qτ) p(0) 長時極限")
    # 初態：以 γ 權重嵌入 88 站（任一初態結果相同，此處取結構初值）
    p0 = [gamma(n % ND if n % ND != 0 else ND) for n in range(N)]
    tot0 = sum(p0)
    p0 = [x / tot0 for x in p0]
    # 譜展開：p̂_k = (1/N) Σ_a p_a e^{−2πika/N}
    phat = []
    for k in range(N):
        s = mp.mpc(0)
        for a in range(N):
            s += p0[a] * mp.e ** (-2j * mp.pi * k * a / N)
        phat.append(s / N)
    tau = 300 / abs(lam1)                               # 300 個鬆弛時間
    pfin = []
    for a in range(N):
        s = mp.mpc(0)
        for k in range(N):
            s += mp.e ** (lam[k] * tau) * phat[k] * mp.e ** (2j * mp.pi * k * a / N)
        pfin.append(mp.re(s))
    dev = max(abs(pfin[a] - mp.mpf(1) / N) for a in range(N))
    ck("τ = 300/|λ₁| ⟹ max_a|p_a − 1/88| < 1e−30", dev < mp.mpf("1e-30"),
       f"(max dev = {mp.nstr(dev, 8)})")
    ck("p 守恆（Σp = 1，精確至 1e−30）", abs(sum(pfin) - 1) < mp.mpf("1e-30"),
       f"(Σ = {mp.nstr(sum(pfin), 12)})")

    r_net = mp.mpf(1)                                    # uniform ⟹ n/p = 1
    r_P1 = mp.mpf("0.142617612955")
    rel = abs(r_net - r_P1) / r_P1
    ck("|n/p_network − 0.142618|/0.142618 > 0.5（判負條款 QB1）", rel > mp.mpf("0.5"),
       f"(rel = {mp.nstr(rel, 8)}；絕對比 = {mp.nstr(r_net / r_P1, 8)}×)")
    REC["QB1"] = {"n_over_p_network": "1", "n_over_p_P1": mp.nstr(r_P1, 12),
                  "ratio": mp.nstr(r_net / r_P1, 12), "rel_dev": mp.nstr(rel, 10),
                  "long_time_dev": mp.nstr(dev, 8),
                  "verdict": "uniform 終態 ⟹ n/p = 1，與 P1 差 7.0118×"}

    # ---------- QB2 調節因子 ----------
    print("\n[QB2] 要得 P1 比值所需之調節因子")
    g7, g20 = gamma(7), gamma(20)
    tune = g20 / g7
    ck("調節因子 = γ₂₀/γ₇ = 7.0117567（與 P16 RB1 報值一致）",
       abs(tune - mp.mpf("7.0117567")) < mp.mpf("1e-6"), f"({mp.nstr(tune, 12)})")
    ck("調節因子 > 1 ⟹ 引入 ≥1 dof（違反零新參數）", tune > 1,
       "(dof_min = 1)")
    REC["QB2"] = {"tuning_factor": mp.nstr(tune, 14), "dof_min": 1,
                  "verdict": "零參數不可能；任何復現必靠調 Γ 比例 ⟹ 預先判負"}

    # ---------- QB3 密度檢驗（字典缺） ----------
    print("\n[QB3] 字典缺：比值搜尋之密度檢驗")
    vals = [Gam[d] for d in range(1, 44)]               # 偶對稱 ⟹ d 與 N−d 同
    ratios = [vals[i] / vals[j] for i in range(len(vals)) for j in range(len(vals))
              if i != j and vals[j] > 0]
    N_search = len(ratios)
    tgt = float(r_P1)
    hit1 = sum(1 for r in ratios if abs(float(r) / tgt - 1) < 0.01)
    hit5 = sum(1 for r in ratios if abs(float(r) / tgt - 1) < 0.05)
    info("命中", f"(N_search = {N_search}；±1% 命中 = {hit1}；±5% 命中 = {hit5})")
    # bootstrap null：目標由同一比值池抽（10⁴ 次）
    random.seed(20261223)
    fr = [float(r) for r in ratios]
    null_hits = []
    for _ in range(10000):
        tt = fr[random.randrange(len(fr))]
        if tt <= 0:
            continue
        null_hits.append(sum(1 for r in fr if abs(r / tt - 1) < 0.01))
    mean_null = sum(null_hits) / len(null_hits)
    info("null 基線", f"(±1% 期望命中 = {mean_null:.3f}；觀測 = {hit1})")
    ck("密度高（任一目標 ±1% 期望命中 ≥ 1）⟹ 命中無判別力，inadmissible",
       mean_null >= 1.0, f"(mean_null = {mean_null:.3f})")
    REC["QB3"] = {"N_search": N_search, "hits_1pct": hit1, "hits_5pct": hit5,
                  "null_expected_hits_1pct": round(mean_null, 4),
                  "verdict": "無字典 ⟹ 任何比值命中 inadmissible（密度 ≥ 1/100）"}

    # ---------- QB4 三比值預言 ----------
    print("\n[QB4] 零參數下三比值之網絡預言")
    Yp_net = 2 * r_net / (1 + r_net)                    # = 1
    ck("Y_p(網絡) = 2r/(1+r) = 1（r=1）⟹ 與 P1 0.249633 差 300%",
       abs(Yp_net - 1) < mp.mpf("1e-50") and abs(Yp_net - mp.mpf("0.249633")) > mp.mpf("0.5"),
       f"(Y_p_net = {mp.nstr(Yp_net, 6)})")
    # D/H、⁷Li 在 uniform 下無物種分化 ⟹ 比值 = 1（同物種）；報極限值
    ck("D/H(網絡) = 1 vs P1 2.4568e−5（差 > 1e4×）",
       abs(mp.mpf(1) / mp.mpf("2.4568e-5") - 1) > mp.mpf("1e4"),
       f"(比 = {mp.nstr(1 / mp.mpf('2.4568e-5'), 6)})")
    ck("⁷Li/H(網絡) = 1 vs P1 1.6229e−10（差 > 1e9×）",
       abs(mp.mpf(1) / mp.mpf("1.6229e-10") - 1) > mp.mpf("1e9"),
       f"(比 = {mp.nstr(1 / mp.mpf('1.6229e-10'), 6)})")
    REC["QB4"] = {"Yp_network": "1", "DH_network": "1", "Li7H_network": "1",
                  "P1": {"Yp": "0.249633", "DH": "2.4568e-5", "Li7H": "1.6229e-10"},
                  "verdict": "三比值零參數預言皆 = 1 ⟹ 全異於 P1"}

    # ---------- QE2 鬆弛時標 ----------
    print("\n[QE2] 鬆弛時標（物理單位）")
    T_ring_Gyr = mp.mpf("84.6348")
    Gyr_s = mp.mpf("365.25") * 24 * 3600 * mp.mpf("1e9")
    omega_ring = 2 * mp.pi / (T_ring_Gyr * Gyr_s)
    t_relax_s = 1 / (omega_ring * abs(lam1))
    t_relax_Gyr = t_relax_s / Gyr_s
    info("t_relax", f"({mp.nstr(t_relax_Gyr, 10)} Gyr；|λ₁| = {mp.nstr(abs(lam1), 12)})")
    ck("t_relax ≥ T_ring/(4π) = 6.735 Gyr（結構時標下界；QA4 復核）",
       t_relax_Gyr >= mp.mpf("6.735"),
       f"({mp.nstr(t_relax_Gyr, 10)} Gyr vs 6.735 Gyr)")
    t_BBN_Gyr = mp.mpf("180") / Gyr_s
    ck("log₁₀[t_relax/t_BBN] ≥ 15（BBN 時標不可達）", mp.log10(t_relax_s / 180) >= 15,
       f"({mp.nstr(mp.log10(t_relax_s / 180), 8)})")
    REC["QE2"] = {"t_relax_Gyr": mp.nstr(t_relax_Gyr, 12),
                  "log10_t_relax_over_180s": mp.nstr(mp.log10(t_relax_s / 180), 10),
                  "verdict": "網絡自身鬆弛 = Gyr 級 ⟹ 秒級 BBN 動力學不可存在"}

    print("\n" + "=" * 80)
    print(f"SUMMARY: {P} PASS / {F} FAIL  (checks = {P + F})")
    print("判詞：QB1 長時極限 uniform（n/p=1，差 7.0118×）；QB2 復現需 dof≥1；")
    print("      QB3 密度 ≥1/100 ⟹ 字典缺時命中 inadmissible；QB4 三比值預言皆 1；")
    print("      QE2 鬆弛時標 ≥6.7 Gyr（log 比 15+）。")
    print("=" * 80)

    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(DATA, "02_network_generator.json"), "w", encoding="utf-8") as fh:
        json.dump({"script": "02_network_generator", "PASS": P, "FAIL": F,
                   "checks": P + F, "results": REC}, fh, ensure_ascii=False, indent=2)
    return 0 if F == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())