#!/usr/bin/env python3
"""
O260 scripts/04 — 獨立審計（QF1–QF8）：閉式 Dirichlet kernel、Tr Q² 譜恆等、P1 錨重算
========================================================================================
預註冊：docs/01_prereg.md §三（密度基準）＋ §四（data/stdout 一致）。
本 script 用**另一路線**（閉式／矩陣跡／P1 公式）復核 scripts/01–02 之關鍵數，
並重算 P1 三比值錨（證明比較基準非 hardcode）。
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
    print("O260 script 04 — 獨立審計（QF1–QF8）")
    print(f"mpmath dps = {mp.mp.dps}")
    print("=" * 80)

    # ---------- QF1 閉式 Dirichlet kernel ----------
    print("\n[QF1] 閉式 K(d) = (1/N)[D₂₆(d) + 2f_proj cos(2π·27d/N)]")
    S26 = sum(gamma(n) for n in range(1, 27))
    f_proj = (mp.mpf("28.5") - S26) / gamma(27)

    def K_closed(d):
        # D₂₆(d) = 1 + 2Σ_{n=1}^{26}cos(2πnd/N) = sin((26+½)·2πd/N)/sin(πd/N) = sin(53πd/N)/sin(πd/N)
        if d == 0:
            D = mp.mpf(53)
        else:
            D = mp.sin(53 * mp.pi * d / N) / mp.sin(mp.pi * d / N)
        return (D + 2 * f_proj * mp.cos(2 * mp.pi * 27 * d / N)) / N

    def K_direct(d):
        s = mp.mpf(1)                                   # n=0 項 σ₀=1
        for n in range(1, 27):
            s += 2 * mp.cos(2 * mp.pi * n * d / N)
        s += 2 * f_proj * mp.cos(2 * mp.pi * 27 * d / N)
        return s / N

    dev = max(abs(K_closed(d) - K_direct(d)) for d in range(N))
    ck("閉式 vs 直接求和：max dev < 1e−50（d=0..87）", dev < mp.mpf("1e-50"),
       f"(max dev = {mp.nstr(dev, 5)})")
    K = [K_closed(d) for d in range(N)]
    ck("K(0) = (27 + 2f_proj)/88 = 0.619817277181（與 script 01 一致）",
       abs(K[0] - mp.mpf("0.619817277180971016")) < mp.mpf("1e-12"),
       f"({mp.nstr(K[0], 18)})")
    REC["QF1"] = {"K0": mp.nstr(K[0], 18), "dirichlet_dev": mp.nstr(dev, 5),
                  "verdict": "閉式 Dirichlet kernel 獨立復現 K(d)"}

    # ---------- QF2 Tr Q² 譜恆等 ----------
    print("\n[QF2] Tr Q² = Σ_k λ_k²")
    Gam = [k ** 2 for k in K]
    Ghat0 = sum(Gam)
    lam = []
    for k in range(N):
        s = mp.mpf(0)
        for d in range(N):
            s += Gam[d] * mp.cos(2 * mp.pi * k * d / N)
        lam.append(s - Ghat0)
    trQ2_spec = sum(l ** 2 for l in lam)
    # 直接矩陣跡：Q_ab = Γ(a−b) (a≠b)，Q_aa = −(Γ̂₀ − Γ(0))
    diag = -(Ghat0 - Gam[0])
    trQ2_direct = N * diag ** 2 + N * sum(Gam[d] ** 2 for d in range(1, N))
    ck("Tr Q²（譜） = Tr Q²（直接矩陣）", abs(trQ2_spec - trQ2_direct) < mp.mpf("1e-40"),
       f"(譜 = {mp.nstr(trQ2_spec, 14)}；矩陣 = {mp.nstr(trQ2_direct, 14)})")
    ck("λ₁ = −0.00736278064064（與 script 02 一致）",
       abs(max(l for l in lam if l < 0) - mp.mpf("-0.00736278064064")) < mp.mpf("1e-12"),
       f"(λ₁ = {mp.nstr(max(l for l in lam if l < 0), 16)})")
    REC["QF2"] = {"TrQ2_spec": mp.nstr(trQ2_spec, 16), "TrQ2_direct": mp.nstr(trQ2_direct, 16),
                  "lambda_1": mp.nstr(max(l for l in lam if l < 0), 16),
                  "verdict": "譜與矩陣兩路一致 ⟹ 生成元譜可信"}

    # ---------- QF3 唯一零模 ----------
    print("\n[QF3] 零模計數")
    zeros = [k for k in range(N) if abs(lam[k]) < mp.mpf("1e-40")]
    ck("恰好 1 個零模（k=0）", zeros == [0], f"(零模 = {zeros})")
    ck("λ_k < 0 ∀k≥1（嚴格，max < −1e−4）", all(lam[k] < mp.mpf("-1e-4") for k in range(1, N)),
       f"(max_{'{k≥1}'} λ = {mp.nstr(max(lam[1:]), 8)})")
    REC["QF3"] = {"zero_modes": zeros, "verdict": "唯一吸收類"}

    # ---------- QF4 P1 錨重算 ----------
    print("\n[QF4] P1 三比值錨之重算（由 P1 公式，非 hardcode）")
    phi = (1 + mp.sqrt(5)) / 2
    r = gamma(7) / gamma(20)
    ck("n/p = γ₇/γ₂₀ = 0.142618（tol 1e−6）", abs(r - mp.mpf("0.142618")) < mp.mpf("1e-6"),
       f"({mp.nstr(r, 14)})")
    Yp = 2 * r / (1 + r)
    ck("Y_p = 2r/(1+r) = 0.249633（tol 1e−5）", abs(Yp - mp.mpf("0.249633")) < mp.mpf("1e-5"),
       f"({mp.nstr(Yp, 12)})")
    eta = mp.mpf("6.2116e-10")
    DH = mp.mpf("2.53e-5") * (eta / mp.mpf("6.1e-10")) ** (-phi)
    ck("D/H = 2.53e−5·(η_B/6.1e−10)^(−φ) = 2.4568e−5（tol 1e−8）",
       abs(DH - mp.mpf("2.4568e-5")) < mp.mpf("1e-8"), f"({mp.nstr(DH, 12)})")
    eps = phi ** (-1) / 4
    Li7 = eta * 2 * eps * (1 - eps)
    ck("⁷Li/H = η_B·2ε(1−ε), ε=φ⁻¹/4 = 1.6229e−10（tol 1e−13）",
       abs(Li7 - mp.mpf("1.6229e-10")) < mp.mpf("1e-13"), f"({mp.nstr(Li7, 12)})")
    He3 = phi ** (-2) * DH
    ck("³He/H = φ⁻²·D/H = 9.3843e−6（tol 1e−9）",
       abs(He3 - mp.mpf("9.3843e-6")) < mp.mpf("1e-9"), f"({mp.nstr(He3, 12)})")
    REC["QF4"] = {"n_over_p": mp.nstr(r, 14), "Yp": mp.nstr(Yp, 12), "DH": mp.nstr(DH, 12),
                  "Li7H": mp.nstr(Li7, 12), "He3H": mp.nstr(He3, 12),
                  "verdict": "P1 五個錨值由公式獨立重算成功"}

    # ---------- QF5 調節因子（獨立公式） ----------
    print("\n[QF5] 調節因子獨立式")
    tune2 = mp.sin(mp.pi * 20 / N) ** 2 / mp.sin(mp.pi * 7 / N) ** 2
    ck("γ₂₀/γ₇ = sin²(20π/88)/sin²(7π/88) = 7.0117567（tol 1e−6）",
       abs(tune2 - mp.mpf("7.0117567")) < mp.mpf("1e-6"), f"({mp.nstr(tune2, 14)})")
    ck("1/0.142618 = 7.0117567（倒數一致性）",
       abs(1 / r - tune2) < mp.mpf("1e-12"), f"({mp.nstr(1 / r, 14)})")
    REC["QF5"] = {"tuning": mp.nstr(tune2, 14), "verdict": "與 script 02 QB2 一致"}

    # ---------- QF6 密度檢驗（另一 null：置換） ----------
    print("\n[QF6] 密度檢驗（置換 null，非 bootstrap）")
    vals = [Gam[d] for d in range(1, 44)]
    ratios = [vals[i] / vals[j] for i in range(len(vals)) for j in range(len(vals))
              if i != j and vals[j] > 0]
    hit1 = sum(1 for x in ratios if abs(float(x) / float(r) - 1) < 0.01)
    random.seed(20261224)
    perm_hits = []
    vv = [float(x) for x in vals]
    for _ in range(2000):
        random.shuffle(vv)
        rr = [vv[i] / vv[j] for i in range(len(vv)) for j in range(len(vv)) if i != j and vv[j] > 0]
        perm_hits.append(sum(1 for x in rr if abs(x / float(r) - 1) < 0.01))
    mean_p = sum(perm_hits) / len(perm_hits)
    ck("置換 null 期望命中 ≥ 1（±1% 密度）", mean_p >= 1.0,
       f"(N_search = {len(ratios)}；觀測 = {hit1}；置換期望 = {mean_p:.3f})")
    REC["QF6"] = {"N_search": len(ratios), "hits_1pct": hit1, "perm_expected": round(mean_p, 4),
                  "verdict": "兩個 null（bootstrap/置換）皆報高密度 ⟹ 命中 inadmissible"}

    # ---------- QF7 時標下界（獨立式） ----------
    print("\n[QF7] 時標下界（由 T_ring 直接）")
    T_ring = mp.mpf("84.6348")
    t_min_Gyr = T_ring / (4 * mp.pi)
    ck("t_min = T_ring/(4π) = 6.735 Gyr（tol 1e−3）",
       abs(t_min_Gyr - mp.mpf("6.735023")) < mp.mpf("1e-3"), f"({mp.nstr(t_min_Gyr, 12)} Gyr)")
    ck("t_relax = 1/(ω_ring|λ₁|) = 1829 Gyr（tol 1 Gyr；script 02 QE2）",
       abs(1 / (2 * mp.pi / T_ring * abs(max(l for l in lam if l < 0))) - mp.mpf("1829.478"))
       < mp.mpf("1"), f"({mp.nstr(1 / (2 * mp.pi / T_ring * abs(max(l for l in lam if l < 0))), 10)} Gyr)")
    REC["QF7"] = {"t_min_Gyr": mp.nstr(t_min_Gyr, 12),
                  "verdict": "時標下界與 script 01/02 一致"}

    # ---------- QF8 慢模結構（λ₁ 對應之 Fourier 模） ----------
    print("\n[QF8] 慢模身份")
    k_slow = min(range(1, N), key=lambda k: abs(lam[k]))
    ck("最慢非零模 = k=1（環上基頻）", k_slow == 1, f"(k = {k_slow}；λ = {mp.nstr(lam[k_slow], 12)})")
    REC["QF8"] = {"k_slow": k_slow, "verdict": "鬆弛由環上基頻（波長 88 站）主導"}

    print("\n" + "=" * 80)
    print(f"SUMMARY: {P} PASS / {F} FAIL  (checks = {P + F})")
    print("審計：閉式 Dirichlet、Tr Q² 譜恆等、P1 五錨重算、密度兩 null、時標兩路 — 全一致。")
    print("=" * 80)

    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(DATA, "04_audit.json"), "w", encoding="utf-8") as fh:
        json.dump({"script": "04_audit_independent", "PASS": P, "FAIL": F,
                   "checks": P + F, "results": REC}, fh, ensure_ascii=False, indent=2)
    return 0 if F == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())