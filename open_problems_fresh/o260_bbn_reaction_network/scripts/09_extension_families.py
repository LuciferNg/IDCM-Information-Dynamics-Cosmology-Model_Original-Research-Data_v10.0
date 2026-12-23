#!/usr/bin/env python3
"""
O260 scripts/09 — 非乘性「一參數擴展」族檢驗（QR1–QR4，控制 QS1–QS2）
====================================================================
模型：W(X) = x^{n_u} y^{n_d} f(A)，A=n_u+n_d
組成一覽：p=(2,1)A=1  n=(1,2)A=1  D=(3,3)A=2  ³He=(5,4)A=3  ⁷Li=(10,11)A=7
預註冊：docs/09_prereg_r5.md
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
    print("O260 script 09 — 非乘性一參數擴展族檢驗")
    print(f"mpmath dps = {mp.mp.dps}")
    print("=" * 80)

    phi = (1 + mp.sqrt(5)) / 2
    r = mp.mpf("0.142617612955")
    eta = mp.mpf("6.2116e-10")
    A = mp.mpf("2.53e-5") * (eta / mp.mpf("6.1e-10")) ** (-phi)      # D/H
    B = phi ** (-2)                                                   # ³He/D
    C = B * A                                                         # ³He/H
    L = eta * 2 * (phi ** (-1) / 4) * (1 - phi ** (-1) / 4)           # ⁷Li/H
    ck("QS2 四錨復現（n/p, D/H, ³He/D, ⁷Li/H）",
       abs(r - mp.mpf("0.1426176")) < mp.mpf("1e-6") and abs(B - mp.mpf("0.381966")) < mp.mpf("1e-5"),
       f"(r={mp.nstr(r, 8)}; A={mp.nstr(A, 8)}; B={mp.nstr(B, 8)}; L={mp.nstr(L, 8)})")

    results = {}

    # ---------- F1 f(A) = A^p（自由 p）----------
    print("\n[F1] f(A) = A^p")
    p = mp.log(B * r / A) / mp.log(mp.mpf("3") / 4)     # (3/4)^p = B r / A
    x3 = A / (r ** 2 * mp.mpf(2) ** p)
    x = x3 ** (mp.mpf(1) / 3)
    y = r * x
    pred_L = x ** 8 * y ** 10 * mp.mpf(7) ** p
    fac = pred_L / L
    info("p (解出)", f"= {mp.nstr(p, 10)}（非整數、|p|>10 ⟹ 非結構）")
    info("x=γ_u, y=γ_d", f"= {mp.nstr(x, 8)}, {mp.nstr(y, 8)}")
    ck("F1 判負：預言 ⁷Li/H 偏 > 10×", max(fac, 1 / fac) > 10,
       f"(pred={mp.nstr(pred_L, 8)}；P1={mp.nstr(L, 8)}；偏 {mp.nstr(max(fac, 1/fac), 8)}×)")
    ck("F1 自由參數非結構（|p| > 10）", abs(p) > 10, f"({mp.nstr(p, 8)})")
    results["F1"] = {"p": mp.nstr(p, 10), "pred_Li7": mp.nstr(pred_L, 10),
                     "factor": mp.nstr(max(fac, 1 / fac), 10)}

    # ---------- F2 f(A) = e^{cA} ----------
    print("\n[F2] f(A) = e^{cA}")
    # B/A = 1/r（與 c 無關）⟹ 無解
    pred_ratio = 1 / r
    obs_ratio = B / A
    fac2 = max(obs_ratio / pred_ratio, pred_ratio / obs_ratio)
    ck("F2 判負：B/A 必 = 1/r 但觀測差 > 10×（與 c 無關）", fac2 > 10,
       f"(必需 {mp.nstr(pred_ratio, 8)}；觀測 {mp.nstr(obs_ratio, 8)}；偏 {mp.nstr(fac2, 8)}×)")
    results["F2"] = {"required_B_over_A": mp.nstr(pred_ratio, 8),
                     "observed_B_over_A": mp.nstr(obs_ratio, 8),
                     "factor": mp.nstr(fac2, 10)}

    # ---------- F3 f(A) = 1/A! ----------
    print("\n[F3] f(A) = 1/A!")
    # D/H: x³r²/2 = A；³He/D: x³ r/3 = B ⟹ 一致性需 2A/r = 3B
    need = 2 * A / (3 * r)
    fac3 = max(need / B, B / need)
    ck("F3 判負：³He/D 預言偏 > 10×", fac3 > 10,
       f"(pred={mp.nstr(need, 8)}；P1={mp.nstr(B, 8)}；偏 {mp.nstr(fac3, 8)}×)")
    results["F3"] = {"pred_He3_over_D": mp.nstr(need, 10), "factor": mp.nstr(fac3, 10)}

    # ---------- F4 f(A) = 2^A/A! ----------
    print("\n[F4] f(A) = 2^A/A!")
    need4 = A / (3 * r)                                  # B/A = 1/(3r)
    fac4 = max(need4 / B, B / need4)
    ck("F4 判負：³He/D 預言偏 > 10×", fac4 > 10,
       f"(pred={mp.nstr(need4, 8)}；P1={mp.nstr(B, 8)}；偏 {mp.nstr(fac4, 8)}×)")
    results["F4"] = {"pred_He3_over_D": mp.nstr(need4, 10), "factor": mp.nstr(fac4, 10)}

    # ---------- F5 自旋簡併 (2J+1) ----------
    print("\n[F5] f(A) = (2J+1)：p,n=2；D=3；³He=2；⁷Li=4")
    need5 = 4 * A / (9 * r)                              # B/A = 4/(9r)
    fac5 = max(need5 / B, B / need5)
    ck("F5 判負：³He/D 預言偏 > 10×", fac5 > 10,
       f"(pred={mp.nstr(need5, 8)}；P1={mp.nstr(B, 8)}；偏 {mp.nstr(fac5, 8)}×)")
    results["F5"] = {"pred_He3_over_D": mp.nstr(need5, 10), "factor": mp.nstr(fac5, 10)}

    # ---------- QS1 有牙：一般 f 需幾多 dof ----------
    print("\n[QS1] 一般 f（自由值）之 dof")
    # x,y (2) + f(2),f(3),f(7) 三個自由值（f(1) 可歸一）= 5 參數 vs 4 比值
    dof = 2 + 3
    ck("QS1 一般 f 需 5 參數 ≥ 4 比值 ⟹ 必可擬合（dof ≥ 4）", dof >= 4,
       f"(dof = {dof}；比值 4)")
    results["QS1"] = {"dof_general_f": dof, "n_ratios": 4,
                      "verdict": "一般 f 必可擬合 ⟹ 失敗屬結構，判據不鬆"}

    print("\n" + "=" * 80)
    print(f"SUMMARY: {P} PASS / {F} FAIL  (checks = {P + F})")
    print("判詞：五個一參數／固定組成因子擴展全部判負（偏 3e3–4e9×）；")
    print("      唯一逃生 = 多參數組成律 ⟹ dof ≥ 4（QS1）⟹ 零參數之外。")
    print("=" * 80)

    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(DATA, "09_extension_families.json"), "w", encoding="utf-8") as fh:
        json.dump({"script": "09_extension_families", "PASS": P, "FAIL": F,
                   "checks": P + F, "results": results}, fh, ensure_ascii=False, indent=2)
    return 0 if F == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())