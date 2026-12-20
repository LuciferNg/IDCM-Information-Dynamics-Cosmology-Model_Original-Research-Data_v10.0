#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
L2 — P5 crystal_stress 獨立重推導（idcm-audit-verify §2.4；2026-11-12）
======================================================================
R1 唔 import / call L1 scripts；唔讀 docs／data（只讀本檔 INPUTS）。
R2 INPUTS = 原始量（物理常數、整數計數、觀測參考值）。
R3 DERIVE 全部係 INPUTS 純函數。
R4 mpmath dps=40。
輸出：data/l2_independent_verify.json ＋ data/run_l2.log
"""
import json
import sys
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

LOG, RES, NFAIL = [], {}, 0


def chk(tag, cond, detail=""):
    global NFAIL
    ok = bool(cond)
    if not ok:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line); LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}
    return ok


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    LOG.append("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)


def ser(x):
    try:
        xf = float(x)
    except (OverflowError, ValueError):
        xf = None
    if xf is not None and (xf == 0 or 1e-300 < abs(xf) < 1e300):
        return {"float": xf, "str": mp.nstr(x, 25)}
    return {"float": None, "str": mp.nstr(x, 25)}


# ============================================================================
# ① INPUTS —— 原始量（零推導結果）
# ============================================================================
INPUTS = {
    # 物理常數（SI；CODATA/定義值）
    "c": "299792458",                 # m/s (exact)
    "h": "6.62607015e-34",            # J·s (exact)
    "L_P": "1.616255e-35",            # m (Planck length)
    "eV_in_J": "1.602176634e-19",     # J/eV (exact)
    # 觀測參考值（文獻）
    "E_GZK_ref_eV": "5.0e19",         # 文獻 GZK cut-off ≈5×10¹⁹ eV
    "E_max_ref_eV": "3.2e20",         # Fly's Eye 1991 Oh-My-God 3.2×10²⁰ eV
    # 結構整數（計數，零自由參數）
    "N_d": 44, "mu2": 2, "N_gen": 3, "B": 4, "L4": 7, "L5": 11,
    # 驗證項計數（T1-T45）
    "n_T_tests": 45,
    # Fibonacci（φ^n = F_n φ + F_{n−1} 用）
    "F44": 701408733, "F43": 433494437,
}

# ============================================================================
# ② DERIVE
# ============================================================================
def _phi(I):
    return (1 + mp.sqrt(5)) / 2


DERIVE = {
    "phi":          lambda I: _phi(I),
    "phi_pow44":    lambda I: _phi(I) ** I["N_d"],
    "E_GZK_eV":     lambda I: mp.mpf(I["h"]) * mp.mpf(I["c"]) / (mp.mpf(I["L_P"]) * _phi(I) ** I["N_d"]) / mp.mpf(I["eV_in_J"]),
    "E_max_eV":     lambda I: 4 * _phi(I) * (mp.mpf(I["h"]) * mp.mpf(I["c"]) / (mp.mpf(I["L_P"]) * _phi(I) ** I["N_d"]) / mp.mpf(I["eV_in_J"])),
    "dev_GZK_pct":  lambda I: 100 * (mp.mpf(I["E_GZK_ref_eV"]) - mp.mpf(I["h"]) * mp.mpf(I["c"]) / (mp.mpf(I["L_P"]) * _phi(I) ** I["N_d"]) / mp.mpf(I["eV_in_J"])) / mp.mpf(I["E_GZK_ref_eV"]),
    "dev_Emax_pct": lambda I: 100 * (mp.mpf(I["E_max_ref_eV"]) - 4 * _phi(I) * (mp.mpf(I["h"]) * mp.mpf(I["c"]) / (mp.mpf(I["L_P"]) * _phi(I) ** I["N_d"]) / mp.mpf(I["eV_in_J"]))) / mp.mpf(I["E_max_ref_eV"]),
    "eta_phi_m21":  lambda I: _phi(I) ** (-(I["N_d"] - I["mu2"]) // 2),
    "C_contrast":   lambda I: mp.mpf(I["B"]) / I["L5"],
    "M4_M0":        lambda I: mp.mpf(I["L4"]) / (I["L5"] + I["B"]),
    "dbdl":         lambda I: mp.mpf(4 * I["N_d"]) / (I["N_d"] - I["mu2"]),
    "n_verify_T":   lambda I: mp.mpf(I["n_T_tests"]),
    "L4L5_m_mu2":   lambda I: mp.mpf(I["L4"] * I["L5"] - I["mu2"]),
}

# ============================================================================
# ③ IDENTITIES —— 兩條獨立路徑
# ============================================================================
IDENTITIES = [
    ("I1 E_GZK: φ^44 vs Fibonacci (φ^44 = F44·φ + F43)",
     lambda I: mp.mpf(I["h"]) * mp.mpf(I["c"]) / (mp.mpf(I["L_P"]) * _phi(I) ** 44) / mp.mpf(I["eV_in_J"]),
     lambda I: mp.mpf(I["h"]) * mp.mpf(I["c"]) / (mp.mpf(I["L_P"]) * (mp.mpf(I["F44"]) * _phi(I) + mp.mpf(I["F43"]))) / mp.mpf(I["eV_in_J"])),
    ("I2 E_max/E_GZK = 4φ = 2+2√5",
     lambda I: 4 * _phi(I),
     lambda I: 2 + 2 * mp.sqrt(5)),
    ("I3 4N_d/(N_d−μ²) = 176/42 = 88/21",
     lambda I: mp.mpf(4 * I["N_d"]) / (I["N_d"] - I["mu2"]),
     lambda I: mp.mpf(88) / 21),
    ("I4 L₄L₅−μ² = 75",
     lambda I: mp.mpf(I["L4"] * I["L5"] - I["mu2"]),
     lambda I: mp.mpf(75)),
]


def main():
    hdr("§0 輸入（原始量）")
    I = dict(INPUTS)
    for k, v in I.items():
        print(f"  {k:14s} = {v}")

    hdr("§1 DERIVE")
    D = {}
    for key, fn in DERIVE.items():
        try:
            D[key] = mp.mpf(fn(I))
            print(f"  {key:16s} = {mp.nstr(D[key], 20)}")
        except Exception as e:
            chk(f"D.{key}", False, f"{type(e).__name__}: {e}")
    chk(f"D 全部可推導（{len(DERIVE)}）", len(D) == len(DERIVE), f"{len(D)}/{len(DERIVE)}")

    hdr("§2 IDENTITIES（相對差 < 1e−30）")
    for tag, fa, fb in IDENTITIES:
        a, b = mp.mpf(fa(I)), mp.mpf(fb(I))
        d = abs(a - b)
        rel = d / max(abs(a), mp.mpf("1e-300"))
        chk(tag, rel < mp.mpf("1e-30"), f"絕對差 = {mp.nstr(d, 6)}, 相對差 = {mp.nstr(rel, 6)}")

    hdr("§3 交叉核")
    chk("C1 eta = φ^−21 ≈ 4.09e−5", abs(D["eta_phi_m21"] - mp.mpf("4.09e-5")) / mp.mpf("4.09e-5") < mp.mpf("5e-3"),
        f"{mp.nstr(D['eta_phi_m21'], 6)}")
    chk("C2 E_GZK 介於 4.8-5.0e19", mp.mpf("4.8e19") < D["E_GZK_eV"] < mp.mpf("5.0e19"), mp.nstr(D["E_GZK_eV"], 8))
    chk("C3 E_max 介於 3.1-3.2e20", mp.mpf("3.1e20") < D["E_max_eV"] < mp.mpf("3.2e20"), mp.nstr(D["E_max_eV"], 8))

    hdr("§4 匯總")
    nchk = len([k for k in RES if not k.startswith("_")])
    print(f"檢查項 = {nchk}，FAIL = {NFAIL}")
    RES["_inputs"] = {k: v for k, v in I.items()}
    RES["_derived"] = {k: ser(v) for k, v in D.items()}
    RES["_summary"] = {"checks": nchk, "fail": NFAIL, "n_derived": len(D)}
    (DATA / "l2_independent_verify.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_l2.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / 'l2_independent_verify.json'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())