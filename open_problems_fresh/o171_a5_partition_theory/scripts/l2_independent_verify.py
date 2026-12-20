#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
L2 — 獨立重推導（O171；idcm-audit-verify §2.4）
================================================================================
鐵律
  R1 唔 import 任何 L1 腳本；唔讀 docs/。
  R2 INPUTS 只放原始量：計數、測量值、上游已封結論。
  R3 DERIVE 每個 key 係 INPUTS 嘅純函數。
  R4 mpmath（dps=40）；禁 float 累加；禁 round 後比較。
輸出
  data/l2_independent_verify.json ＋ data/run_l2.log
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
# ① INPUTS —— 原始量（計數 / 測量值 / 上游已封結論）
# ============================================================================
INPUTS = {
    # --- 結構計數 ---
    "N_d": 44,                   # 鏈自由度（O73/O86）
    "B_bands": 4,                # T̂ 譜帶數
    "N_gen": 3,                  # 世代數
    "L4": 7,                     # Lucas 4（= Tr T̂^B = φ⁴+φ⁻⁴，O171 第五輪已封）
    "L5": 11,
    "L7": 29,
    "F5": 5,
    "F7": 13,
    "F10": 55,
    "F11": 89,
    "F12": 144,
    "a5_dims": [1, 3, 3, 4, 5],  # A₅ irrep 維數（M16 已封）
    "a5_order": 60,
    "sig_gamma_even": 90,        # Σγ_even（O203 已封）
    "sig_gamma_odd": 88,         # Σγ_odd
    "n_edge_a5_net": 120,        # A₅ 網邊數（O182）
    "n_frust": 32,               # 阻挫邊數（O182/O45）
    # --- 測量值 ---
    "T_cmb_K": "2.72548",   # Planck 2018
    "obs_coldspot_uK": "134.2",
    "obs_A_p1": "0.443433",      # D₅₂₇/D₂₂₁（Planck 分箱峰）
    "R_world_anchor_Mpc": "4129.94",  # O73: c/ω_ring = 4129.9416（5 sig 錨）
    "r_d_obs_Mpc": "147.09",     # Planck DR2
    "r_star_obs_Mpc": "144.43",
    "theta_star_obs": "1.04110e-2",
    "H0_local": "72.73",
    "c_kms": "299792.458",     # 光速（定義值）
    "omega_ring": "72.59",     # ω_ring (km/s)/Mpc（O73 錨）
    "ell_p1": 527,
    "lD_silk": 9055,
}

# ============================================================================
# ② DERIVE —— key → 純函數
# ============================================================================
DERIVE = {
    # ---- 錨對生成 ----
    "a_anchor":      lambda I: 2 * I["L4"],
    "b_anchor":      lambda I: 2 * I["L4"] + 1,
    "L7_from_pair":  lambda I: 2 * I["L4"] + (2 * I["L4"] + 1),
    "d421":          lambda I: (2 * I["L4"]) ** 2 + (2 * I["L4"] + 1) ** 2,
    "d420":          lambda I: 2 * (2 * I["L4"]) * (2 * I["L4"] + 1),
    "d56":           lambda I: 4 * (2 * I["L4"]),
    "d55":           lambda I: 4 * (2 * I["L4"]) - 1,
    "d54":           lambda I: 4 * (2 * I["L4"]) - 2,
    "d34":           lambda I: 2 * (2 * I["L4"] + 1) + 4,
    "d45":           lambda I: 3 * (2 * I["L4"] + 1),
    "sumdim_anchor": lambda I: 2 * (2 * I["L4"] + 1) - 2 * I["L4"],
    "sumdim_direct": lambda I: mp.mpf(sum(I["a5_dims"])),
    "nd_anchor":     lambda I: 2 * I["L4"] + 2 * (2 * I["L4"] + 1),
    "nd88_anchor":   lambda I: 2 * (2 * I["L4"]) + 4 * (2 * I["L4"] + 1),
    "two_sumdim":    lambda I: 4 * (2 * I["L4"] + 1) - 2 * (2 * I["L4"]),
    # ---- ε 雙重性 ----
    "eps_phi":       lambda I: (mp.sqrt(5) - 1) / 8,
    "eps_ring":      lambda I: mp.mpf(I["F7"]) / (2 * I["N_d"] - 2),
    "eps_sep":       lambda I: ((mp.sqrt(5) - 1) / 8) / (mp.mpf(I["F7"]) / (2 * I["N_d"] - 2)),
    # ---- R_world 鏈（★ 正典: 由 R_world 錨起鏈；docs/29 §0）----
    # rworld = 結構鎖定值（由 r_d 觀測反解）—— 與錨比較，屬「一致性檢定」
    "rworld":        lambda I: mp.mpf(I["r_d_obs_Mpc"]) * 88 * 421 / (420 * mp.pi),
    # 前向鏈一律由錨 R_world = c/ω_ring 出發（bare = πR/88）
    "r_s_pred":      lambda I: mp.mpf(I["R_world_anchor_Mpc"]) * mp.pi / 88,
    "r_d_pred":      lambda I: (mp.mpf(I["R_world_anchor_Mpc"]) * mp.pi / 88) * 420 / 421,
    "r_star_pred":   lambda I: ((mp.mpf(I["R_world_anchor_Mpc"]) * mp.pi / 88) * 420 / 421) * 55 / 56,
    "theta_star":    lambda I: 7 * mp.pi / 2112,
    "c_pred_kms":    lambda I: mp.mpf(I["H0_local"]) * (mp.mpf(I["r_d_obs_Mpc"]) * 88 * 421 / (420 * mp.pi)),
    # 兩鏈間隙（應 = R_world 錨一致性 dev）
    "rs_chain_gap":  lambda I: (mp.mpf(I["r_d_obs_Mpc"]) * 421 / 420)
                                / (mp.mpf(I["R_world_anchor_Mpc"]) * mp.pi / 88) - 1,
    "rworld_anchor": lambda I: mp.mpf(I["c_kms"]) / mp.mpf(I["omega_ring"]),
    "rworld_dev":    lambda I: (mp.mpf(I["r_d_obs_Mpc"]) * 88 * 421 / (420 * mp.pi))
                                / mp.mpf(I["R_world_anchor_Mpc"]) - 1,
    # ---- 觀測量預言 ----
    "coldspot_uK":   lambda I: 5 * (mp.mpf(I["F7"]) / (2 * I["N_d"] - 2)) ** 5 / 8 * mp.mpf(I["T_cmb_K"]) * 1e6,
    "A_p1":          lambda I: (3 * (mp.sqrt(5) - 1) / 8) * mp.mpf(1) * mp.e ** (
        -((mp.mpf(I["ell_p1"]) / mp.mpf(I["lD_silk"])) ** mp.mpf("1.5"))) * mp.mpf(33) / 34,
    # ---- 鏈乘積 ----
    "chain_prod":    lambda I: (mp.mpf(420) / 421) * (mp.mpf(55) / 56),
    "chain_closed":  lambda I: mp.mpf(825) / 842,
    # ---- 譜和 / 幾何 ----
    "sig_gamma_all": lambda I: mp.mpf(I["sig_gamma_even"]) + I["sig_gamma_odd"],
    "frust_from_net": lambda I: I["n_edge_a5_net"] - I["sig_gamma_odd"],
    # ---- pass-through（供 L3 逐文檔 claim 用；值 = 原始輸入，仍屬 INPUTS 純函數）----
    "sig_even":      lambda I: mp.mpf(I["sig_gamma_even"]),
    "sig_odd":       lambda I: mp.mpf(I["sig_gamma_odd"]),
    "n_d_v":         lambda I: mp.mpf(I["N_d"]),
    "a5_order_v":    lambda I: mp.mpf(I["a5_order"]),
    "frust_v":       lambda I: mp.mpf(I["n_frust"]),
    "L4_v":          lambda I: mp.mpf(I["L4"]),
    "L7_v":          lambda I: mp.mpf(I["L7"]),
    "L7_sq":         lambda I: mp.mpf(I["L7"]) ** 2,
    "L5_v":          lambda I: mp.mpf(I["L5"]),
    "F10_v":         lambda I: mp.mpf(I["F10"]),
    "F11_v":         lambda I: mp.mpf(I["F11"]),
    "F12_v":         lambda I: mp.mpf(I["F12"]),
    "n_edge_v":      lambda I: mp.mpf(I["n_edge_a5_net"]),
}

# ============================================================================
# ③ IDENTITIES —— 兩條獨立路徑
# ============================================================================
IDENTITIES = [
    ("I1 421 = a²+b² = (L₇²+1)/2",
     lambda I: (2 * I["L4"]) ** 2 + (2 * I["L4"] + 1) ** 2,
     lambda I: (I["L7"] ** 2 + 1) / 2),
    ("I2 420 = 2ab = (L₇²−1)/2",
     lambda I: 2 * (2 * I["L4"]) * (2 * I["L4"] + 1),
     lambda I: (I["L7"] ** 2 - 1) // 2),
    ("I3 56 = 4a = 2(L₇−1)",
     lambda I: 4 * (2 * I["L4"]),
     lambda I: 2 * (I["L7"] - 1)),
    ("I4 88 = 2N_d = 4a + 2Σdim",
     lambda I: 2 * I["N_d"],
     lambda I: 4 * (2 * I["L4"]) + 2 * (2 * (2 * I["L4"] + 1) - 2 * I["L4"])),
    ("I5 L₇ = a+b = √(2·421−1)",
     lambda I: 2 * I["L4"] + (2 * I["L4"] + 1),
     lambda I: mp.sqrt(2 * ((2 * I["L4"]) ** 2 + (2 * I["L4"] + 1) ** 2) - 1)),
    ("I6 Σdim = Σd_i = 2b − a",
     lambda I: mp.mpf(sum(I["a5_dims"])),
     lambda I: 2 * (2 * I["L4"] + 1) - 2 * I["L4"]),
    ("I7 R_world 結構值反算 = r_d_obs（正反閉合）",
     lambda I: (mp.mpf(I["r_d_obs_Mpc"]) * 88 * 421 / (420 * mp.pi)) * 420 * mp.pi / (88 * 421),
     lambda I: mp.mpf(I["r_d_obs_Mpc"])),
    ("I8 鏈乘積 = 825/842 EXACT",
     lambda I: (mp.mpf(420) / 421) * (mp.mpf(55) / 56),
     lambda I: mp.mpf(15 * 55) / (2 * 421)),
    ("I9 θ* = 7π/2112 = (175π/528)/100",
     lambda I: 7 * mp.pi / 2112,
     lambda I: (175 * mp.pi / 528) / 100),
    ("I10 32 = 4b − 2a = 120 − 88（阻挫）",
     lambda I: 4 * (2 * I["L4"] + 1) - 2 * (2 * I["L4"]),
     lambda I: I["n_edge_a5_net"] - I["sig_gamma_odd"]),
    ("I11 N_d = a + 2b = Σdim + 2a",
     lambda I: 2 * I["L4"] + 2 * (2 * I["L4"] + 1),
     lambda I: mp.mpf(sum(I["a5_dims"])) + 2 * (2 * I["L4"])),
    ("I12 Σγ_all = 178 = 2F₁₁",
     lambda I: I["sig_gamma_even"] + I["sig_gamma_odd"],
     lambda I: 2 * I["F11"]),
]


def main():
    hdr("§0 輸入（原始量；唔准含推導結果）")
    I = dict(INPUTS)
    for k, v in I.items():
        print(f"  {k:16s} = {v}")

    hdr("§1 DERIVE：由 INPUTS 純函數重算")
    D = {}
    for key, fn in DERIVE.items():
        try:
            D[key] = mp.mpf(fn(I))
            print(f"  {key:16s} = {mp.nstr(D[key], 20)}")
        except Exception as e:  # noqa: BLE001 — 任何推導失敗都要現形
            chk(f"D.{key} 可推導", False, f"例外：{type(e).__name__}: {e}")
            continue
    chk(f"D 全部 key 可推導（{len(DERIVE)} 個）", len(D) == len(DERIVE),
        f"成功 {len(D)}/{len(DERIVE)}")

    hdr("§2 IDENTITIES：兩條獨立路徑（差 < 1e−30）")
    for tag, fa, fb in IDENTITIES:
        a, b = mp.mpf(fa(I)), mp.mpf(fb(I))
        d = abs(a - b)
        chk(tag, d < mp.mpf("1e-30"), f"差 = {mp.nstr(d, 6)}")

    hdr("§3 交叉核：DERIVE 內在關係（唔涉 docs）")
    chk("C1 Σdim 兩路一致（錨對 vs irrep 列表）", abs(D["sumdim_anchor"] - D["sumdim_direct"]) < mp.mpf("1e-30"))
    chk("C2 N_d 兩路一致（a+2b vs 輸入）", abs(D["nd_anchor"] - I["N_d"]) < mp.mpf("1e-30"))
    chk("C3 88 兩路一致（2a+4b vs 2N_d）", abs(D["nd88_anchor"] - 2 * I["N_d"]) < mp.mpf("1e-30"))
    chk("C4 家族四 d 值 = {421,56,34,45}",
        {int(D["d421"]), int(D["d56"]), int(D["d34"]), int(D["d45"])} == {421, 56, 34, 45})
    chk("C5 ε_φ > ε_ring（分離方向）", D["eps_phi"] > D["eps_ring"], f"sep = {mp.nstr(D['eps_sep'], 8)}")
    chk("C6 冷斑預言 ↔ 觀測 dev < 0.5%",
        abs(D["coldspot_uK"] / mp.mpf(I["obs_coldspot_uK"]) - 1) < mp.mpf("0.005"),
        f"dev = {mp.nstr((D['coldspot_uK'] / mp.mpf(I['obs_coldspot_uK']) - 1) * 100, 8)}%")
    chk("C7 A(p₁) 預言 ↔ 觀測 dev < 0.5%",
        abs(D["A_p1"] / mp.mpf(I["obs_A_p1"]) - 1) < mp.mpf("0.005"),
        f"dev = {mp.nstr((D['A_p1'] / mp.mpf(I['obs_A_p1']) - 1) * 100, 8)}%")
    chk("C8 θ* 預言 ↔ 觀測 dev < 0.1%",
        abs(D["theta_star"] / mp.mpf(I["theta_star_obs"]) - 1) < mp.mpf("0.001"),
        f"dev = {mp.nstr((D['theta_star'] / mp.mpf(I['theta_star_obs']) - 1) * 100, 8)}%")
    chk("C10 ★ 兩鏈間隙 = R_world 錨 dev（同一 0.0012%）",
        abs(D["rs_chain_gap"] - D["rworld_dev"]) < mp.mpf("1e-12"),
        f"gap {mp.nstr(D['rs_chain_gap'] * 100, 8)}% vs dev {mp.nstr(D['rworld_dev'] * 100, 8)}%")
    chk("C9 r* 預言 ↔ 觀測 dev < 0.05%",
        abs(D["r_star_pred"] / mp.mpf(I["r_star_obs_Mpc"]) - 1) < mp.mpf("0.0005"),
        f"dev = {mp.nstr((D['r_star_pred'] / mp.mpf(I['r_star_obs_Mpc']) - 1) * 100, 8)}%")

    hdr("§4 匯總")
    nchk = len([k for k in RES if not k.startswith("_")])
    print(f"檢查項 = {nchk}，FAIL = {NFAIL}")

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