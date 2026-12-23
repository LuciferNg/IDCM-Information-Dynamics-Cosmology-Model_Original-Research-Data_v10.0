#!/usr/bin/env python3
"""
O260 scripts/08 — P1 四比值之輸入／自由度帳（QN1–QN6，控制 QP1–QP3）
======================================================================
預註冊：docs/07_prereg_r4.md。只讀 P1 原式；不寫他記錄。mpmath dps=60。
"""
import json
import os

import mpmath as mp

mp.mp.dps = 60

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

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
    print("O260 script 08 — P1 四比值之輸入／自由度帳")
    print(f"mpmath dps = {mp.mp.dps}")
    print("=" * 80)

    phi = (1 + mp.sqrt(5)) / 2
    h = mp.mpf("0.67407112")
    Om_b = mp.mpf(1) / 20
    C_eta = mp.mpf("2.7341586e-8")
    eta = Om_b * h ** 2 * C_eta
    ck("QN1 η_B = Ω_b h² · 2.7341586e−8 = 6.2116e−10（tol 1e−14）",
       abs(eta - mp.mpf("6.2116e-10")) < mp.mpf("1e-14"), f"({mp.nstr(eta, 12)})")
    info("Ω_b h²", f"= {mp.nstr(Om_b * h ** 2, 10)}")

    # D/H 式
    def DH(eta_val, eta_ref=mp.mpf("6.1e-10")):
        return mp.mpf("2.53e-5") * (eta_val / eta_ref) ** (-phi)

    val = DH(eta)
    ck("QN2 D/H(η_B) = 2.4568e−5（tol 1e−8）", abs(val - mp.mpf("2.4568e-5")) < mp.mpf("1e-8"),
       f"({mp.nstr(val, 10)})")
    anchor = DH(mp.mpf("6.1e-10"))
    ck("QN3 D/H(η = 6.1e−10) = 2.53e−5 逐位（公式穿過錨點）",
       abs(anchor - mp.mpf("2.53e-5")) < mp.mpf("1e-22"), f"({mp.nstr(anchor, 12)})")

    # QN4 對數斜率
    d = mp.mpf("1e-12")
    slope = (mp.log(DH(eta * (1 + d))) - mp.log(DH(eta))) / mp.log(1 + d)
    ck("QN4 ∂ln(D/H)/∂ln η = −φ（tol 1e−8）", abs(slope + phi) < mp.mpf("1e-8"),
       f"({mp.nstr(slope, 12)})")

    # QN5 輸入分類
    obs_anchors = ["2.53e-5 (D/H 基準, O13 無推導)", "6.1e-10 (η 參考值)"]
    obs_inputs = ["Ω_b h² / h = 0.67407112（h 為觀測；Ω_b=3/60 之『3』O163 判觀測輸入）"]
    structs = ["γ₇/γ₂₀（指派為選）", "φ⁻²", "2ε(1−ε)", "指數 −φ", "2r/(1+r)"]
    n_obs = len(obs_anchors) + len(obs_inputs)
    ck("QN5 觀測輸入類項 ≥ 3 ⟹ 「P1 比值集零參數」不成立", n_obs >= 3,
       f"(錨 2 ＋ 輸入 1 = {n_obs}；結構式 {len(structs)} 條)")
    info("分類", f"(觀測錨 {len(obs_anchors)}；觀測輸入 {len(obs_inputs)}；結構 {len(structs)})")

    # 六條逐條入表
    table = [
        ("n/p", "γ₇/γ₂₀", "結構（指派待定 → R2 已否）", "無"),
        ("Y_p", "2r/(1+r)", "結構（代數）", "無"),
        ("D/H", "2.53e−5·(η/6.1e−10)^(−φ)", "冪律結構 ＋ 2 錨", "2.53e−5；6.1e−10"),
        ("³He/D", "φ⁻²", "結構", "無"),
        ("³He/H", "φ⁻²·D/H", "結構＋D/H 繼承", "繼承 2 錨"),
        ("⁷Li/H", "η_B·2ε(1−ε)", "線性 η_B ＋ 結構 ε", "η_B/Ω_b h²"),
    ]
    ck("QP3 六條全入表（無漏）", len(table) == 6, f"({len(table)} 行)")
    REC["QN5"] = {"table": table, "n_observed": n_obs,
                  "verdict": "P1 比值集合含 ≥3 觀測輸入 ⟹ 非零參數"}

    # QP1 有牙：消去錨
    no_anchor = DH(eta, eta_ref=eta)
    rel = abs(no_anchor / val - 1)
    ck("QP1 若把參考值換成 η_B（消錨）⟹ D/H = 2.53e−5，與 P1 差 > 1%（判據能偵測）",
       rel > mp.mpf("0.01"), f"(= {mp.nstr(no_anchor, 8)}；差 {mp.nstr(rel * 100, 6)}%)")

    # QP2 反解 η_ref
    target = mp.mpf("2.4568e-5")
    ratio = (target / mp.mpf("2.53e-5")) ** (-mp.mpf(1) / phi)
    eta_ref_solved = eta / ratio
    ck("QP2 由 P1 D/H 反解 η_ref = 6.10e−10（|Δ| < 0.1%）",
       abs(eta_ref_solved - mp.mpf("6.1e-10")) / mp.mpf("6.1e-10") < mp.mpf("1e-3"),
       f"({mp.nstr(eta_ref_solved, 10)})")

    print("\n" + "=" * 80)
    print(f"SUMMARY: {P} PASS / {F} FAIL  (checks = {P + F})")
    print("判詞：P1 比值集合 = 4 條結構式 ＋ 3 個觀測輸入（2.53e−5、6.1e−10、Ω_b h² 之 h）；")
    print("      「零新參數網絡重現三比值」之驗證標準不可達（標的本身非零參數）。")
    print("=" * 80)

    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(DATA, "08_input_ledger.json"), "w", encoding="utf-8") as fh:
        json.dump({"script": "08_input_ledger", "PASS": P, "FAIL": F,
                   "checks": P + F, "results": REC}, fh, ensure_ascii=False, indent=2)
    return 0 if F == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())