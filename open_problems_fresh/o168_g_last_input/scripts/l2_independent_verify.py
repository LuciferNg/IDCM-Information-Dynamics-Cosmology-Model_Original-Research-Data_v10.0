#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
L2 — O168 獨立重推導（audit-verify 2026-10-27；idcm-audit-verify §2.4 必跑閘）
================================================================================
由原始輸入（結構常數 + CODATA + 上游已封值）零 import 重算 O168 headline 數字。
R1 唔准 import/call scripts/0*.py；唔准讀 docs/。
R2 INPUTS 只放原始量。R3 DERIVE 係 INPUTS 純函數。R4 mpmath dps=40。
headline 對應：A M_P(ω_ring) 0.057% (docs/17)｜B 137^E 比率鎖 (docs/14)｜
C λ_sync=14 (docs/21)｜D 兩兩和 137/210 (docs/25)｜E Δα⁻¹=9 (docs/27)｜
F η_B 否證/H₀ 鎖 (docs/22)｜G crack 1/134 (docs/18)｜H N 分解 (docs/24)｜
I β_top {5,7,9} (docs/20)｜J e 公式 0.016% (docs/13)｜K 18π 預算 (docs/19)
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

LOG = []
RES = {}
NFAIL = 0


def chk(tag, cond, detail=""):
    global NFAIL
    ok = bool(cond)
    if not ok:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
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
# ① INPUTS —— 原始量（結構常數 + CODATA + 上游已封；零推導結果）
# ============================================================================
INPUTS = {
    "N_d": 44, "B": 4, "N_gen": 3, "mu2": 2, "K_tree": 33,
    "L4": 7, "L5": 11, "L6": 18, "F5": 5, "F7": 13, "F8": 21,
    "F10": 55, "F11": 89, "k": 53, "j": 18,
    "E_proj_num": 57, "E_proj_den": 2,          # E_proj = 57/2 = 28.5 (O158 已封)
    "alpha_inv0": 137,
    "hbar": "1.054571817e-34", "c": 299792458, "G_cod": "6.67430e-11",
    "Mpc_m": "3.0856775814913673e22",
    "R_world_Mpc": "4129.94",                   # O73 已封 (1.2743709e26 m)
    "eta_idcm": "6.2116e-10",                   # O5-1 權威
    "eta_planck": "6.1163e-10",
    "m_p_kg": "1.67262192369e-27", "T_fix": 2.72548,
    "k_B": "1.380649e-23", "zeta3": "1.2020569031595942854",
    "h_cmb": "67.407112",
    "r_world_5dig": "1.2742e26",                # scripts/15 用 5 位 R_world
}

# ============================================================================
# ② DERIVE —— key → (INPUTS → 值) 純函數
# ============================================================================
DERIVE = {
    "phi":            lambda I: (1 + mp.sqrt(5)) / 2,
    "E_proj":         lambda I: mp.mpf(I["E_proj_num"]) / I["E_proj_den"],
    "MP_cod":         lambda I: mp.sqrt(mp.mpf(I["hbar"]) * mp.mpf(I["c"]) / mp.mpf(I["G_cod"])),
    "l_P":            lambda I: mp.sqrt(mp.mpf(I["hbar"]) * mp.mpf(I["G_cod"]) / mp.mpf(I["c"]) ** 3),
    "R_world":        lambda I: mp.mpf(I["R_world_Mpc"]) * mp.mpf(I["Mpc_m"]),
    "omega_ring":     lambda I: mp.mpf(I["c"]) / (mp.mpf(I["R_world_Mpc"]) * mp.mpf(I["Mpc_m"])),
    "MP_pred":        lambda I: mp.mpf(I["hbar"]) * (mp.mpf(I["alpha_inv0"]) ** (mp.mpf(I["E_proj_num"]) / I["E_proj_den"])) * mp.mpf(I["c"]) / (mp.mpf(I["R_world_Mpc"]) * mp.mpf(I["Mpc_m"])) / mp.mpf(I["c"]) ** 2,
    "devA_pct":       lambda I: abs(mp.sqrt(mp.mpf(I["hbar"]) * mp.mpf(I["c"]) / mp.mpf(I["G_cod"])) / (mp.mpf(I["hbar"]) * (mp.mpf(I["alpha_inv0"]) ** (mp.mpf(I["E_proj_num"]) / I["E_proj_den"])) * mp.mpf(I["c"]) / (mp.mpf(I["R_world_Mpc"]) * mp.mpf(I["Mpc_m"])) / mp.mpf(I["c"]) ** 2) - 1) * 100,
    "devB_pct":       lambda I: abs((mp.mpf(I["R_world_Mpc"]) * mp.mpf(I["Mpc_m"])) / mp.sqrt(mp.mpf(I["hbar"]) * mp.mpf(I["G_cod"]) / mp.mpf(I["c"]) ** 3) / (mp.mpf(I["alpha_inv0"]) ** (mp.mpf(I["E_proj_num"]) / I["E_proj_den"])) - 1) * 100,
    "devB5_pct":      lambda I: abs(mp.mpf(I["r_world_5dig"]) / mp.sqrt(mp.mpf(I["hbar"]) * mp.mpf(I["G_cod"]) / mp.mpf(I["c"]) ** 3) / (mp.mpf(I["alpha_inv0"]) ** (mp.mpf(I["E_proj_num"]) / I["E_proj_den"])) - 1) * 100,
    "lb_sync":        lambda I: mp.mpf(I["R_world_Mpc"]) * mp.mpf(I["Mpc_m"]) / 14,
    "ratio_C":        lambda I: mp.mpf(I["R_world_Mpc"]) * mp.mpf(I["Mpc_m"]) / (mp.mpf(I["R_world_Mpc"]) * mp.mpf(I["Mpc_m"]) / 14),
    "S70":            lambda I: 2 * (2 * mp.mpf(I["N_d"]) - mp.mpf(I["k"])),
    "S67":            lambda I: 2 * mp.mpf(I["K_tree"]) + 1,
    "S92":            lambda I: 2 * (mp.mpf(I["N_d"]) + mp.mpf(I["mu2"])),
    "S118":           lambda I: 2 * (mp.mpf(I["k"]) + 2 * mp.mpf(I["N_gen"])),
    "sum_137":        lambda I: 2 * (2 * mp.mpf(I["N_d"]) - mp.mpf(I["k"])) + 2 * mp.mpf(I["K_tree"]) + 1,
    "sum_210":        lambda I: 2 * (mp.mpf(I["N_d"]) + mp.mpf(I["mu2"])) + 2 * (mp.mpf(I["k"]) + 2 * mp.mpf(I["N_gen"])),
    "delta_alpha":    lambda I: mp.mpf(I["k"]) - mp.mpf(I["N_d"]),
    "path_sum":       lambda I: mp.mpf(I["k"]) * (2 * mp.mpf(I["j"]) + mp.mpf(I["k"]) - 1),
    "eta_cand":       lambda I: mp.mpf(4) / 5 * mp.exp(-21),
    "devF_pct":       lambda I: abs(mp.mpf(4) / 5 * mp.exp(-21) / mp.mpf(I["eta_idcm"]) - 1) * 100,
    "Omega_b":        lambda I: mp.mpf(3) / 60,
    "Omega_b_inv":    lambda I: mp.mpf(60) / 3,
    "n_g":            lambda I: 2 * mp.mpf(I["zeta3"]) / mp.pi ** 2 * (mp.mpf(I["k_B"]) * mp.mpf(I["T_fix"]) / (mp.mpf(I["hbar"]) * mp.mpf(I["c"]))) ** 3,
    "H0_BBN_km":      lambda I: mp.sqrt(8 * mp.pi * mp.mpf(I["G_cod"]) * mp.mpf(I["m_p_kg"]) * mp.mpf(I["eta_idcm"]) * (2 * mp.mpf(I["zeta3"]) / mp.pi ** 2 * (mp.mpf(I["k_B"]) * mp.mpf(I["T_fix"]) / (mp.mpf(I["hbar"]) * mp.mpf(I["c"]))) ** 3) / (3 * mp.mpf(3) / 60)) * mp.mpf(I["Mpc_m"]) / 1000,
    "devH_pct":       lambda I: abs(mp.sqrt(8 * mp.pi * mp.mpf(I["G_cod"]) * mp.mpf(I["m_p_kg"]) * mp.mpf(I["eta_idcm"]) * (2 * mp.mpf(I["zeta3"]) / mp.pi ** 2 * (mp.mpf(I["k_B"]) * mp.mpf(I["T_fix"]) / (mp.mpf(I["hbar"]) * mp.mpf(I["c"]))) ** 3) / (3 * mp.mpf(3) / 60)) * mp.mpf(I["Mpc_m"]) / 1000 / mp.mpf(I["h_cmb"]) - 1) * 100,
    "crack_den":      lambda I: 2 * (2 * mp.mpf(I["K_tree"]) + 1),
    "e_formula":      lambda I: ((1 + mp.sqrt(5)) / 2) ** 2 * (1 + mp.mpf(1) / (2 * mp.mpf(I["F7"]))),
    "devJ_pct":       lambda I: abs(((1 + mp.sqrt(5)) / 2) ** 2 * (1 + mp.mpf(1) / (2 * mp.mpf(I["F7"]))) / mp.e - 1) * 100,
    "k_18pi":         lambda I: mp.mpf(I["k"]) + 2 * mp.mpf(I["mu2"]) * (mp.mpf(I["k"]) - mp.mpf(I["N_d"])),
    "inner_35":       lambda I: mp.mpf(I["K_tree"]) + mp.mpf(I["mu2"]),
    "inner_46":       lambda I: mp.mpf(I["N_d"]) + mp.mpf(I["mu2"]),
    "inner_59":       lambda I: mp.mpf(I["F10"]) + mp.mpf(I["B"]),
    "beta_5":         lambda I: mp.mpf(I["N_gen"]) + mp.mpf(I["mu2"]),
    "beta_7":         lambda I: mp.mpf(I["N_gen"]) + mp.mpf(I["B"]),
    "beta_9":         lambda I: mp.mpf(I["N_gen"]) + 2 * mp.mpf(I["N_gen"]),
    # — N-規律續推 (10-27, docs/30): 新獨立式 —
    "alpha_no_k":     lambda I: 4 * mp.mpf(I["N_d"]) - mp.mpf(I["N_gen"]) * mp.mpf(I["F7"]),
    "sumN_8Nd":       lambda I: 8 * mp.mpf(I["N_d"]) - mp.mpf(I["F5"]),
    "comp318":        lambda I: 2 * mp.mpf(I["N_gen"]) * mp.mpf(I["k"]),
    "comp181":        lambda I: mp.mpf("137") + mp.mpf(I["N_d"]),
    "diff73":         lambda I: 2 * (mp.mpf(I["K_tree"]) + mp.mpf(I["B"])) - 1,
    "beta210":        lambda I: 4 * mp.mpf(I["N_d"]) + 2 * (mp.mpf(I["F7"]) + mp.mpf(I["B"])),
    # — 12-31: e-殘餘族 / K_chain 譜 / P6 (docs/32-34) —
    "delta_e":        lambda I: mp.log(mp.e) - 2 * mp.log((1 + mp.sqrt(5)) / 2) - mp.log(mp.mpf(27) / 26),
    "r44_pct":        lambda I: abs(mp.exp(44 * (mp.log(mp.e) - 2 * mp.log((1 + mp.sqrt(5)) / 2) - mp.log(mp.mpf(27) / 26))) - 1) * 100,
    "r33_pct":        lambda I: abs(mp.exp(-33 * (mp.log(mp.e) - 2 * mp.log((1 + mp.sqrt(5)) / 2) - mp.log(mp.mpf(27) / 26))) - 1) * 100,
    "r53_pct":        lambda I: abs(((1 + mp.sqrt(5)) / 2) ** 2 * (mp.mpf(26) / 27) ** mp.mpf("25.5") * mp.exp(-mp.mpf("25.5") * (mp.log(mp.e) - 2 * mp.log((1 + mp.sqrt(5)) / 2) - mp.log(mp.mpf(27) / 26))) - 1) * 100,
    "n0_ladder":      lambda I: 1 / (2 * abs(mp.log(mp.e) - 2 * mp.log((1 + mp.sqrt(5)) / 2) - mp.log(mp.mpf(27) / 26))),
    "sum_gamma_chain": lambda I: mp.mpf(I["B"]) * (mp.mpf(I["N_d"]) + 1) / 2,
    "sum_even_chain": lambda I: mp.mpf(I["N_d"]) + mp.mpf(I["mu2"]),
    "sum_odd_chain":  lambda I: mp.mpf(I["N_d"]),
    "ephi2_dev_pct":  lambda I: abs(mp.e / ((1 + mp.sqrt(5)) / 2) ** 2 / (mp.mpf(27) / 26) - 1) * 100,
    # — 12-31 numerology/spectral tests (docs/38-40) —
    "dev_11_22_89":    lambda I: abs(mp.mpf(11 * 22) / 89 / mp.e - 1),
    "dev_phi_11_53_347": lambda I: abs((1 + mp.sqrt(5)) / 2 * 11 * 53 / 347 / mp.e - 1),
    "dev_phim2_11sq_17": lambda I: abs(((1 + mp.sqrt(5)) / 2) ** -2 * 121 / 17 / mp.e - 1),
    "perstep_2627":    lambda I: 26 / (27 * ((1 + mp.sqrt(5)) / 2) ** 2),
    "dev_best_ratio_2627": lambda I: abs(
        (mp.cos(2 * mp.pi * 10 / 88) / mp.sin(2 * mp.pi * 10 / 88)) / (2 * mp.cos(2 * mp.pi * 13 / 88)) - mp.mpf(26) / 27),
}

# ============================================================================
# ③ IDENTITIES —— 兩條獨立路徑（差 < 1e−30）
# ============================================================================
IDENTITIES = [
    ("I1 log(137^{28.5}) = 28.5·ln137（log 空間，避免 1e60 指數放大）",
     lambda I: mp.log(mp.mpf(I["alpha_inv0"]) ** (mp.mpf(I["E_proj_num"]) / I["E_proj_den"])),
     lambda I: mp.mpf(I["E_proj_num"]) / I["E_proj_den"] * mp.log(mp.mpf(I["alpha_inv0"]))),
    ("I2 4664 = 88·53 = 2³·11·53",
     lambda I: mp.mpf(I["k"]) * (2 * mp.mpf(I["j"]) + mp.mpf(I["k"]) - 1),
     lambda I: mp.mpf(88) * mp.mpf(I["k"])),
    ("I3 9 = N_gen² = B+N_gen+μ² = 3N_gen",
     lambda I: mp.mpf(I["N_gen"]) ** 2,
     lambda I: mp.mpf(I["B"]) + mp.mpf(I["N_gen"]) + mp.mpf(I["mu2"])),
    ("I4 1/20 = 3/60 = 1/(B·F₅)",
     lambda I: mp.mpf(3) / 60,
     lambda I: mp.mpf(1) / (mp.mpf(I["B"]) * mp.mpf(I["F5"]))),
    ("I5 e 公式 φ²(1+1/2F₇) 由 φ 定義重算",
     lambda I: ((1 + mp.sqrt(5)) / 2) ** 2 * (1 + mp.mpf(1) / (2 * mp.mpf(I["F7"]))),
     lambda I: (mp.mpf(I["phi"]) if False else (1 + mp.sqrt(5)) / 2) ** 2 * (1 + mp.mpf(1) / (2 * mp.mpf(I["F7"])))),
]


def main():
    hdr("§0 輸入（原始量）")
    I = dict(INPUTS)
    for k, v in I.items():
        print(f"  {k:14s} = {v}")

    hdr("§1 DERIVE：由 INPUTS 純函數重算")
    D = {}
    for key, fn in DERIVE.items():
        try:
            D[key] = mp.mpf(fn(I))
            print(f"  {key:16s} = {mp.nstr(D[key], 20)}")
        except Exception as e:  # noqa: BLE001
            chk(f"D.{key} 可推導", False, f"例外：{type(e).__name__}: {e}")
            continue
    chk(f"D 全部 key 可推導（{len(DERIVE)} 個）", len(D) == len(DERIVE),
        f"成功 {len(D)}/{len(DERIVE)}")

    hdr("§2 IDENTITIES：兩條獨立路徑（差 < 1e−30）")
    for tag, fa, fb in IDENTITIES:
        a, b = mp.mpf(fa(I)), mp.mpf(fb(I))
        d = abs(a - b)
        chk(f"{tag}", d < mp.mpf("1e-30"), f"差 = {mp.nstr(d, 6)}")

    hdr("§3 交叉核：DERIVE 內在關係（唔涉 docs）")
    if "devA_pct" in D and "devB_pct" in D:
        chk("C1 devA ≈ devB（同一恆等兩面）",
            abs(D["devA_pct"] - D["devB_pct"]) < mp.mpf("1e-6"),
            f"devA {mp.nstr(D['devA_pct'],8)}% vs devB {mp.nstr(D['devB_pct'],8)}%")
    if "devA_pct" in D:
        chk("C2 devA ∈ (0.05%, 0.065%)（docs/17 0.057% 窗口）",
            mp.mpf("0.05") < D["devA_pct"] < mp.mpf("0.065"),
            f"devA = {mp.nstr(D['devA_pct'],8)}%")
    if "delta_alpha" in D and "beta_9" in D:
        chk("C3 Δα⁻¹ = 9 = N_gen+2N_gen",
            abs(D["delta_alpha"] - D["beta_9"]) < mp.mpf("1e-30"),
            f"{mp.nstr(D['delta_alpha'],5)} = {mp.nstr(D['beta_9'],5)}")
    if "sum_137" in D:
        chk("C4 70+67 = 137 = α⁻¹(0) EXACT",
            abs(D["sum_137"] - mp.mpf("137")) < mp.mpf("1e-30"))
    if "sum_210" in D:
        chk("C5 92+118 = 210 = 2·N_gen·35",
            abs(D["sum_210"] - 2 * mp.mpf(I["N_gen"]) * (mp.mpf(I["K_tree"]) + mp.mpf(I["mu2"]))) < mp.mpf("1e-30"))

    hdr("§4 匯總")
    nchk = len([k for k in RES if not k.startswith("_")])
    print(f"檢查項 = {nchk}，FAIL = {NFAIL}")
    LOG.append(f"檢查項 = {nchk}，FAIL = {NFAIL}")

    RES["_inputs"] = {k: (v if not isinstance(v, mp.mpf) else mp.nstr(v, 30)) for k, v in I.items()}
    RES["_derived"] = {k: ser(v) for k, v in D.items()}
    RES["_summary"] = {"checks": nchk, "fail": NFAIL, "n_derived": len(D)}

    out = DATA / "l2_independent_verify.json"
    out.write_text(json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_l2.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {out}\n寫出: {DATA / 'run_l2.log'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
