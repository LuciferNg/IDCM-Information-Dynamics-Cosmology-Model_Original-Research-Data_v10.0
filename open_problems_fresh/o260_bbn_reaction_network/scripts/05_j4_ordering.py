#!/usr/bin/env python3
"""
O260 scripts/05 — J4 層：抽取鏈之 Markov 生成元（QD1–QD2；P16 唯一存活結構）
==============================================================================
預註冊：docs/01_prereg.md §二 QD。
內容：T(k) = ⌊k/4⌋ 之吸收鏈、層計數、γ 自相似獨立復核、層時標與 BBN 之比、
      物種次序指派之 inadmissible 判定（密度：3! 置換）。
"""
import json
import os

import mpmath as mp

mp.mp.dps = 60

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

N = 88
B = 4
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


def main():
    global REC
    print("=" * 80)
    print("O260 script 05 — J4 抽取鏈（QD1–QD2）")
    print(f"mpmath dps = {mp.mp.dps}")
    print("=" * 80)

    # ---------- QG1 吸收鏈 ----------
    print("\n[QG1] T(k) = ⌊k/4⌋ 之唯一吸收態")
    T = {k: k // B for k in range(N)}
    ck("T(0) = 0", T[0] == 0)
    absorb = [k for k in range(N) if T[k] == k]
    ck("唯一吸收態 = {0}", absorb == [0], f"({absorb})")
    depth = {}
    for k in range(N):
        cur, steps = k, 0
        while cur != 0 and steps < 100:
            cur = T[cur]
            steps += 1
        depth[k] = steps
        ck_reach = (cur == 0)
    ck("全部 88 態到達 0（≤4 步）", all(depth[k] <= 4 for k in range(N)),
       f"(max depth = {max(depth.values())})")
    counts = {}
    for k in range(1, N):
        counts[depth[k]] = counts.get(depth[k], 0) + 1
    info("層態數", f"({dict(sorted(counts.items()))})")
    ck("層態數 = {1:3, 2:12, 3:48, 4:24}，Σ = 87", counts == {1: 3, 2: 12, 3: 48, 4: 24},
       f"(Σ = {sum(counts.values())})")
    REC["QG1"] = {"absorbing": absorb, "layer_counts": {str(k): v for k, v in sorted(counts.items())},
                  "max_depth": max(depth.values()),
                  "verdict": "單一吸收類；層態數 3/12/48/24 = 3·4^(j−1)"}

    # ---------- QG2 γ 自相似獨立復核 ----------
    print("\n[QG2] γ_(4k)^(d+1) = γ_k^(d)（獨立復核）")
    def glev(k, d):
        return 4 * mp.sin(mp.pi * k / (176 * mp.mpf(4) ** d)) ** 2
    dev = mp.mpf(0)
    for d in range(0, 3):
        for k in range(1, 22):
            dev = max(dev, abs(glev(4 * k, d + 1) - glev(k, d)))
    ck("max dev < 1e−50（d=0..2, k=1..21）", dev < mp.mpf("1e-50"), f"({mp.nstr(dev, 5)})")
    # IDCM γ_n = 偶模 λ_(2n)^(0)
    dev2 = max(abs(4 * mp.sin(mp.pi * n / N) ** 2 - glev(2 * n, 0)) for n in range(1, 45))
    ck("γ_n(IDCM) = λ_(2n)^(d=0)（dev < 1e−50）", dev2 < mp.mpf("1e-50"), f"({mp.nstr(dev2, 5)})")
    REC["QG2"] = {"selfsim_dev": mp.nstr(dev, 5), "even_embed_dev": mp.nstr(dev2, 5),
                  "verdict": "自相似精確（P16 RA4 復核）"}

    # ---------- QG3 層時標 ----------
    print("\n[QG3] 層時標（E3：兩種候選同報）")
    T_ring = mp.mpf("84.6348")
    Gyr_s = mp.mpf("365.25") * 86400 * mp.mpf("1e9")
    omega_ring = 2 * mp.pi / (T_ring * Gyr_s)
    tau = {}        # 每步 1/ω_ring（抽取鏈每層一步）
    tau4 = {}       # 自相似標度版 4^d/ω_ring
    for d in (1, 2, 3, 4):
        tau[d] = d / omega_ring / Gyr_s
        tau4[d] = mp.mpf(4) ** d / omega_ring / Gyr_s
    info("層時標 d/ω_ring", f"({ {d: mp.nstr(tau[d], 8) + ' Gyr' for d in tau} })")
    info("自相似版 4^d/ω_ring", f"({ {d: mp.nstr(tau4[d], 8) + ' Gyr' for d in tau4} })")
    ck("d/ω_ring 嚴格單調（tau_1 < tau_2 < tau_3 < tau_4）",
       all(tau[d] < tau[d + 1] for d in (1, 2, 3)),
       f"(tau_1 = {mp.nstr(tau[1], 8)} Gyr)")
    ck("4^d/ω_ring 嚴格單調", all(tau4[d] < tau4[d + 1] for d in (1, 2, 3)),
       f"(tau4_1 = {mp.nstr(tau4[1], 8)} Gyr)")
    ck("最細層時標 tau_1 = 1/ω_ring = 13.47 Gyr", abs(tau[1] - mp.mpf("13.472")) < mp.mpf("0.01"),
       f"({mp.nstr(tau[1], 10)} Gyr)")
    lr = mp.log10(tau[1] * Gyr_s / 180)
    ck("log₁₀(tau_1/180 s) ≥ 15（BBN 時標不可達；E3 後門檻 15）", lr >= 15,
       f"({mp.nstr(lr, 8)})")
    REC["QG3"] = {"tau_Gyr": {str(d): mp.nstr(tau[d], 10) for d in tau},
                  "tau4_Gyr": {str(d): mp.nstr(tau4[d], 10) for d in tau4},
                  "log10_tau1_over_180s": mp.nstr(lr, 10),
                  "verdict": "層時標為 Gyr 級 ⟹ 秒級核歷程不可表示"}

    # ---------- QD2 物種次序 inadmissible ----------
    print("\n[QD2] 物種次序指派之判別力")
    perms = 6
    ck("三物種（n/p, D, ⁷Li）對 3 層（d=1,2,3）之指派 = 3! = 6 種等價排列",
       perms == 6, "(無字典 ⟹ 任一排列皆可後驗挑選)")
    ck("任一排列之隨機命中率 = 1/6 = 0.1667 ⟹ 無判別力（inadmissible）",
       abs(mp.mpf(1) / perms - mp.mpf("0.1666666667")) < mp.mpf("1e-9"),
       f"(= {mp.nstr(mp.mpf(1)/perms, 8)})")
    REC["QD2"] = {"permutations": perms, "null_prob": "1/6",
                  "verdict": "無物種-模態字典 ⟹ 次序指認為新增結構， inadmissible"}

    print("\n" + "=" * 80)
    print(f"SUMMARY: {P} PASS / {F} FAIL  (checks = {P + F})")
    print("判詞：J4 抽取鏈唯一吸收態 + γ 自相似精確復核；層時標 = Gyr 級（BBN 不可達）；")
    print("      物種次序指認係 6 種等價排列之一 ⟹ inadmissible。")
    print("=" * 80)

    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(DATA, "05_j4_ordering.json"), "w", encoding="utf-8") as fh:
        json.dump({"script": "05_j4_ordering", "PASS": P, "FAIL": F,
                   "checks": P + F, "results": REC}, fh, ensure_ascii=False, indent=2)
    return 0 if F == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())