#!/usr/bin/env python3
"""
O260 scripts/06 — 字典互斥／乘性-γ no-go（QH1–QH6，控制 QK1–QK2）
=====================================================================
預註冊：docs/03_prereg_r2.md。
只讀 P1 與 O120 之原檔數字（不寫他記錄）。精確：mpmath dps=60。
"""
import json
import os

import mpmath as mp

mp.mp.dps = 60

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

N = 88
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


def g(n):
    return 4 * mp.sin(mp.pi * n / N) ** 2


def main():
    global REC
    print("=" * 80)
    print("O260 script 06 — 字典互斥（P1 u→20,d→7  vs  O120 u→2,d→3）")
    print(f"mpmath dps = {mp.mp.dps}")
    print("=" * 80)

    # ---------- 來源錨 ----------
    print("\n[§0] 來源錨（原檔）")
    info("P1 指派", "u→n=20, d→n=7（P1 06_complete_record L29/L87）")
    info("O120 指派", "u↔γ₂, d↔γ₃（O120 final_result L69；合法集 {1,2,3,4,5,7,9,11,13}）")
    ud_obs = mp.mpf("2.150538")
    ud_sig = mp.mpf("0.110995")
    info("u/d 觀測錨", f"= {mp.nstr(ud_obs,8)} ± {mp.nstr(ud_sig,8)}（O120 凍結層）")

    # ---------- QH1 ----------
    r_P1 = g(7) / g(20)
    ck("QH1 γ₇/γ₂₀ = 0.1426176（P1 指派，tol 1e−8）",
       abs(r_P1 - mp.mpf("0.142617612955")) < mp.mpf("1e-8"), f"({mp.nstr(r_P1, 16)})")

    # ---------- QH2 ----------
    r_O120 = g(3) / g(2)
    ck("QH2 γ₃/γ₂ = 2.245223（O120 指派，tol 1e−5）",
       abs(r_O120 - mp.mpf("2.245223")) < mp.mpf("1e-5"), f"({mp.nstr(r_O120, 16)})")
    ck("同一個 γ_d/γ_u：兩個指派值互斥（比值 = 15.74×）",
       abs(r_O120 / r_P1 - mp.mpf("15.7427")) < mp.mpf("0.01"),
       f"({mp.nstr(r_O120 / r_P1, 10)}×)")
    REC["QH12"] = {"gamma7_over_gamma20": mp.nstr(r_P1, 16),
                   "gamma3_over_gamma2": mp.nstr(r_O120, 16),
                   "exclusion_ratio": mp.nstr(r_O120 / r_P1, 10)}

    # ---------- QH3 ----------
    z = (g(20) / g(7) - ud_obs) / ud_sig
    ck("QH3 P1 指派被 u/d 量度排除（|z| > 20）", abs(z) > 20,
       f"(γ₂₀/γ₇ = {mp.nstr(g(20)/g(7), 8)}；z = {mp.nstr(z, 8)}σ)")
    REC["QH3"] = {"gamma20_over_gamma7": mp.nstr(g(20) / g(7), 12), "z": mp.nstr(z, 10)}

    # ---------- QH4 C 比值不能橋接 ----------
    CuCd = mp.mpf("1.038476")                        # O120 所需 C_u/C_d（final_result L41）
    need = ud_obs / r_P1                             # n/p = (m_d/m_u)(C_u/C_d) ⟹ 需 (C_u/C_d) = 15.079
    ck("QH4 要橋接需 C_u/C_d ≥ 15.0（實測所需 15.079）", need > mp.mpf("15.0"),
       f"(需 = {mp.nstr(need, 10)}×；O120 C_u/C_d = {mp.nstr(CuCd, 8)})")
    ck("C 比值 < 15 ⟹ C 不能橋接（量級判死）", CuCd < mp.mpf("15"),
       f"({mp.nstr(CuCd, 8)} vs 15；gap 仍差 {mp.nstr(need / CuCd, 8)}×)")
    REC["QH4"] = {"needed_Cu_over_Cd": mp.nstr(need, 10),
                  "O120_Cu_over_Cd": mp.nstr(CuCd, 8),
                  "verdict": "C 比值差 14.5× 不足以橋接 15.08× gap"}

    # ---------- QH5 三個 2σ 合法對 ----------
    print("\n[QH5] O120 合法模式集內 2σ 對 + 其 n/p 預言")
    legal = [1, 2, 3, 4, 5, 7, 9, 11, 13]
    pairs = []
    for u in legal:
        for d in legal:
            if u == d:
                continue
            r = g(d) / g(u)
            if abs(r - ud_obs) <= 2 * ud_sig:
                pairs.append((u, d, r, abs(r - ud_obs) / ud_sig))
    info("2σ 內合法對", f"({[(p[0], p[1], mp.nstr(p[3], 5)) for p in pairs]})")
    ck("2σ 內恰 3 對（與 O120 報值一致）", len(pairs) == 3,
       f"(n = {len(pairs)})")
    tgt = mp.mpf("0.142618")
    hits = [p for p in pairs if abs(p[2] / tgt - 1) < mp.mpf("0.01")]
    ck("無任何 2σ 對落入 P1 n/p 目標 ±1%", len(hits) == 0,
       f"(n/p 預言 = {[mp.nstr(p[2], 6) for p in pairs]})")
    REC["QH5"] = {"pairs_2sigma": [[p[0], p[1]] for p in pairs],
                  "np_predictions": [mp.nstr(p[2], 8) for p in pairs],
                  "hits_within_1pct": len(hits)}

    # ---------- QH6 通用 no-go ----------
    print("\n[QH6] 乘性-γ 字典類之通用 no-go")
    np_pred = ud_obs * CuCd                          # n/p = (m_d/m_u)(C_u/C_d)
    gap = np_pred / tgt
    ck("n/p_pred = (m_d/m_u)_obs·(C_u/C_d) = 2.2333", abs(np_pred - mp.mpf("2.2333")) < mp.mpf("0.001"),
       f"({mp.nstr(np_pred, 10)})")
    ck("|n/p_pred / 0.142618 − 1| > 10 ⟹ 乘性-γ 字典類整體判負", abs(gap - 1) > 10,
       f"(預言 = {mp.nstr(np_pred, 6)}；觀測 0.142618；偏 {mp.nstr(gap, 8)}× = {mp.nstr((np_pred/tgt-1)*100, 8)}%)")
    REC["QH6"] = {"np_pred": mp.nstr(np_pred, 10), "np_obs_target": "0.142618",
                  "ratio": mp.nstr(gap, 10),
                  "verdict": "乘性-γ 字典（每夸克一 γ 因子 + m=M₀γC）整體不可能"}

    # ---------- QK1 方向控制 ----------
    print("\n[QK1-QK2] 控制")
    swap = g(20) / g(7)
    ck("QK1 互換 (u,d)=(7,20) ⟹ n/p = 7.0118（≫1）⟹ 判據能區分方向",
       swap > 1 and abs(swap / tgt - 1) > 10, f"({mp.nstr(swap, 8)})")
    # 密度：9 合法模式全部有序對 = 72（E4：只報數 ＋ 結構讀法）
    allr = [g(d) / g(u) for u in legal for d in legal if u != d]
    hit_all = [x for x in allr if abs(x / tgt - 1) < mp.mpf("0.01")]
    ck("QK2-a 密度報數：N=72，±1% 命中 = 0 ⟹ P1 目標在合法集內不可達（u=20 ∉ 合法集）",
       len(hit_all) == 0 and 20 not in legal,
       f"(N_search = {len(allr)}；命中 = {len(hit_all)}；20 ∉ {legal})")
    spread = max(allr) / min(allr)
    ck("QK2-b 鑑別力：72 對比值 spread ≥ 10（判據能分辨不同比值）", spread >= 10,
       f"(spread = {mp.nstr(spread, 8)})")
    REC["QK"] = {"swap_ratio": mp.nstr(swap, 8), "N_search": len(allr),
                 "hits_1pct": len(hit_all), "spread": mp.nstr(spread, 8),
                 "verdict": "方向控制通過；密度 0/72 ⟹ 目標不在合法模式集內（結構讀法）"}

    print("\n" + "=" * 80)
    print(f"SUMMARY: {P} PASS / {F} FAIL  (checks = {P + F})")
    print("判詞：v10 存在兩個互斥 (u,d) γ-指派（P1: 20/7 vs O120: 2/3），同一 γ_d/γ_u 被要求")
    print("      等於 0.142618 與 2.150538（差 15.08×）；乘性-γ 字典類整體 no-go。")
    print("=" * 80)

    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(DATA, "06_dictionary_conflict.json"), "w", encoding="utf-8") as fh:
        json.dump({"script": "06_dictionary_conflict", "PASS": P, "FAIL": F,
                   "checks": P + F, "results": REC}, fh, ensure_ascii=False, indent=2)
    return 0 if F == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())