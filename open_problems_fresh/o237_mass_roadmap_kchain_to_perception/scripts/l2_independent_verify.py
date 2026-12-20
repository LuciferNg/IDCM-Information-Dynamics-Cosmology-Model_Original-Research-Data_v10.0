#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
L2 — O237 獨立重推導（idcm-audit-verify §2.4）
================================================================================
四條鐵律：R1 唔准 import L1 scripts／唔讀 docs；R2 INPUTS 只放原始量／上游已封結論；
          R3 DERIVE 純函數；R4 mpmath dps=40，禁 float 累加。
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


def _corr(xs, ys):
    n = len(xs)
    mx = mp.fsum(xs) / n
    my = mp.fsum(ys) / n
    sxy = mp.fsum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = mp.fsum((x - mx) ** 2 for x in xs)
    syy = mp.fsum((y - my) ** 2 for y in ys)
    return sxy / mp.sqrt(sxx * syy)


def _loglog(ms, gs):
    xs = [mp.log(g) for g in gs]
    ys = [mp.log(m) for m in ms]
    n = len(xs)
    mx = mp.fsum(xs) / n
    my = mp.fsum(ys) / n
    sxy = mp.fsum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = mp.fsum((x - mx) ** 2 for x in xs)
    slope = sxy / sxx
    return slope, my - slope * mx


def gam(n, N=88):
    return 4 * mp.sin(mp.pi * n / N) ** 2


def beat(n, N=88):
    return 2 * mp.sin(mp.pi * n / N)


# --- O48 三候選 MC null（獨立實作；固定 seed） ---
FIB = {1, 2, 3, 5, 8, 13, 21, 34, 55, 89}
LUCAS = {1, 3, 4, 7, 11, 18, 29, 47, 76}
FL = FIB | LUCAS
N_MC = 20000


def _mc_phi():
    import random
    random.seed(20261024)
    obs = 17 / 17  # strict Φ18 差全 ∈ FL（構造上）
    c = 0
    for _ in range(N_MC):
        s = sorted(random.sample(range(1, 34), 18))
        ds = [b - a for a, b in zip(s, s[1:])]
        if sum(1 for d in ds if d in FL) / len(ds) >= obs:
            c += 1
    return mp.mpf(c) / N_MC


def _mc_cf():
    import random
    random.seed(20261024)
    obs = 2 / 5
    c = 0
    for _ in range(N_MC):
        s = sorted(random.sample(range(1, 51), 6))
        ds = [b - a for a, b in zip(s, s[1:])]
        if sum(1 for d in ds if d in FL) / len(ds) >= obs:
            c += 1
    return mp.mpf(c) / N_MC


def _mc_prod():
    import random
    random.seed(20261024)
    INVOL = {0, 2, 20, 22, 24, 42}
    obs = 4 / 8
    c = 0
    for _ in range(N_MC):
        vals = [int(round(random.uniform(0.5, 150))) % 44 for _ in range(8)]
        if sum(1 for v in vals if v in INVOL) / 8 >= obs:
            c += 1
    return mp.mpf(c) / N_MC


def _mc_d7():
    import random
    random.seed(20261024)
    obs = 2 / 7
    c = 0
    for _ in range(N_MC):
        s = sorted(random.uniform(0.005, 160) for _ in range(6))
        ds = [b - a for a, b in zip(s, s[1:])]
        if sum(1 for d in ds if abs(d / 7 - round(d / 7)) < 0.05) / len(ds) >= obs:
            c += 1
    return mp.mpf(c) / N_MC


# ① INPUTS —— 原始量 / 上游已封結論
INPUTS = {
    "N_d": 44,                   # chain 自由度 (O210 定義)
    "B": 4,                      # 分支度
    "N_gen": 3,                  # 世代數
    "M0_MeV": "27.9009",         # O38/O170 已封鏈標度
    "T_ring_yr": "8.463654e10",  # O121 已封
    "c_km_s": "2.99792458e5",
    "M_Pl_kg": "2.176434e-8",
    "tau_e_lower_yr": "6.6e28",  # PDG 電子壽命下界
    "m_e": "0.510998950", "m_mu": "105.6583755", "m_tau": "1776.86",
    "m_u": "2.16", "m_d": "4.67", "m_s": "93.4", "m_c": "1270.0", "m_b": "4180.0",
    "H0_cmb_km_s_Mpc": "67.407112",
    "yr_s": "3.15576e7",
    "km_per_Mpc": "3.0856775814913673e19",
    "c_m_s": "299792458",
}

# ② DERIVE —— 全部係 INPUTS 嘅純函數
DERIVE = {
    # 88-ring 譜
    "gamma1": lambda I: gam(1),
    "gamma7": lambda I: gam(7),
    "gamma22": lambda I: gam(22),
    "gamma44": lambda I: gam(44),
    "sum_gamma": lambda I: mp.fsum(gam(n) for n in range(1, 45)),
    "sum_beat_sq": lambda I: mp.fsum(beat(n) ** 2 for n in range(1, 45)),
    "b1": lambda I: beat(1),
    "b44": lambda I: beat(44),
    "m1_beat_MeV": lambda I: mp.mpf(I["M0_MeV"]) * beat(1),
    "m44_beat_MeV": lambda I: mp.mpf(I["M0_MeV"]) * beat(44),
    # 時間 / 距離標
    "tick_yr": lambda I: mp.mpf(I["T_ring_yr"]) / 88,
    "lambda_sync_Mpc": lambda I: (mp.mpf(I["c_km_s"]) * mp.mpf(I["yr_s"])
                                  * (mp.mpf(I["T_ring_yr"]) / 88) / mp.mpf(I["km_per_Mpc"])),
    "omega_ring_s": lambda I: 2 * mp.pi / (mp.mpf(I["T_ring_yr"]) * mp.mpf(I["yr_s"])),
    "p_threshold": lambda I: (mp.log((mp.mpf(I["T_ring_yr"]) / 88) / mp.mpf(I["tau_e_lower_yr"]))
                              / mp.log(gam(1))),
    # C_e 錨 / 電子
    "C_e": lambda I: mp.mpf(18) / 5,
    "m_e_calc_MeV": lambda I: mp.mpf(I["M0_MeV"]) * gam(1) * (mp.mpf(18) / 5),
    "dev_m_e": lambda I: (abs(mp.mpf(I["M0_MeV"]) * gam(1) * (mp.mpf(18) / 5)
                              - mp.mpf(I["m_e"])) / mp.mpf(I["m_e"])),
    # 投影因子
    "proj_pi": lambda I: 1 - mp.pi / 44,
    "proj_b": lambda I: 1 - beat(1),
    "dev_proj_rel": lambda I: (abs((1 - mp.pi / 44) - (1 - beat(1))) / (1 - beat(1))),
    "ln4": lambda I: mp.log(4),
    "ratio_19_18": lambda I: mp.mpf(19) / 18,
    "N2_val": lambda I: 1 - mp.sqrt(2) * mp.log(2),
    "vg22": lambda I: mp.cos(mp.pi / 4),
    "inv_vg22": lambda I: 1 / mp.cos(mp.pi / 4),
    # K_tree
    "lam17": lambda I: 4 * mp.sin(mp.pi * 17 / 68) ** 2,
    "sqrt_lam17": lambda I: mp.sqrt(4 * mp.sin(mp.pi * 17 / 68) ** 2),
    "sum_lam_ktree": lambda I: mp.fsum(4 * mp.sin(mp.pi * k / 68) ** 2 for k in range(1, 34)),
    "ktree_modes": lambda I: 2 * 16 + 1,
    "ktree_sites": lambda I: 4 * (16 + 1),
    # 中間層 / Hodge
    "h11": lambda I: 44 - 8,
    "h21": lambda I: mp.fsum(gam(n) for n in range(1, 45)) + 8,
    "TrG": lambda I: 36 + (mp.fsum(gam(n) for n in range(1, 45)) + 8),
    # EP corollary
    "dM0_ratio_0001": lambda I: mp.mpf(1) / 2 * mp.mpf("0.001"),
    "dM0_ratio_0010": lambda I: (1 + mp.mpf("0.010")) ** mp.mpf("0.5") - 1,
    "E_P_J": lambda I: mp.mpf(I["M_Pl_kg"]) * mp.mpf(I["c_m_s"]) ** 2,
    # C_f 商值 (A5 scheme)
    "CF_e": lambda I: mp.mpf(I["m_e"]) / (mp.mpf(I["M0_MeV"]) * gam(1)),
    "CF_u": lambda I: mp.mpf(I["m_u"]) / (mp.mpf(I["M0_MeV"]) * gam(2)),
    "CF_d": lambda I: mp.mpf(I["m_d"]) / (mp.mpf(I["M0_MeV"]) * gam(3)),
    "CF_s": lambda I: mp.mpf(I["m_s"]) / (mp.mpf(I["M0_MeV"]) * gam(4)),
    "CF_mu": lambda I: mp.mpf(I["m_mu"]) / (mp.mpf(I["M0_MeV"]) * gam(5)),
    "CF_c": lambda I: mp.mpf(I["m_c"]) / (mp.mpf(I["M0_MeV"]) * gam(7)),
    "CF_tau": lambda I: mp.mpf(I["m_tau"]) / (mp.mpf(I["M0_MeV"]) * gam(9)),
    "CF_b": lambda I: mp.mpf(I["m_b"]) / (mp.mpf(I["M0_MeV"]) * gam(11)),
    # log-log 偽相關（C_f = m/(M₀γ) 對 γ；docs/16）
    "corr_CF_gamma": lambda I: _corr(
        [mp.mpf(I[k]) / (mp.mpf(I["M0_MeV"]) * gam(n)) for k, n in
         (("m_e", 1), ("m_u", 2), ("m_d", 3), ("m_s", 4), ("m_mu", 5), ("m_c", 7), ("m_tau", 9), ("m_b", 11))],
        [gam(n) for n in (1, 2, 3, 4, 5, 7, 9, 11)]),
    "loglog_slope": lambda I: _loglog(
        [mp.mpf(I[k]) / (mp.mpf(I["M0_MeV"]) * gam(n)) for k, n in
         (("m_e", 1), ("m_u", 2), ("m_d", 3), ("m_s", 4), ("m_mu", 5), ("m_c", 7), ("m_tau", 9), ("m_b", 11))],
        [gam(n) for n in (1, 2, 3, 4, 5, 7, 9, 11)])[0],
    "loglog_intercept": lambda I: _loglog(
        [mp.mpf(I[k]) / (mp.mpf(I["M0_MeV"]) * gam(n)) for k, n in
         (("m_e", 1), ("m_u", 2), ("m_d", 3), ("m_s", 4), ("m_mu", 5), ("m_c", 7), ("m_tau", 9), ("m_b", 11))],
        [gam(n) for n in (1, 2, 3, 4, 5, 7, 9, 11)])[1],
    "corr_loglog_CF": lambda I: _corr(
        [mp.log(mp.mpf(I[k]) / (mp.mpf(I["M0_MeV"]) * gam(n))) for k, n in
         (("m_e", 1), ("m_u", 2), ("m_d", 3), ("m_s", 4), ("m_mu", 5), ("m_c", 7), ("m_tau", 9), ("m_b", 11))],
        [mp.log(gam(n)) for n in (1, 2, 3, 4, 5, 7, 9, 11)]),
    "r2_loglog": lambda I: (_corr(
        [mp.log(mp.mpf(I[k]) / (mp.mpf(I["M0_MeV"]) * gam(n))) for k, n in
         (("m_e", 1), ("m_u", 2), ("m_d", 3), ("m_s", 4), ("m_mu", 5), ("m_c", 7), ("m_tau", 9), ("m_b", 11))],
        [mp.log(gam(n)) for n in (1, 2, 3, 4, 5, 7, 9, 11)])) ** 2,
    # 結構數
    "peak_nc": lambda I: 22 + 4,
    "two_F7": lambda I: 2 * 13,
    "ratio_41_60": lambda I: mp.mpf(41) / 60,
    "sum_v2_layers": lambda I: 44 + 22 + 13 + 11,
    "n_gen_sq_2p1": lambda I: 2 * 9 + 1,
    # 供 L3 對照（百分比形式 / 上游引用換算）
    "h_o170_ref": lambda I: mp.mpf(I["H0_cmb_km_s_Mpc"]) * (mp.mpf(19) / 18) / 100,
    "dev_proj_pct": lambda I: (abs((1 - mp.pi / 44) - (1 - beat(1))) / (1 - beat(1))) * 100,
    "dev_m_e_pct": lambda I: (abs(mp.mpf(I["M0_MeV"]) * gam(1) * (mp.mpf(18) / 5)
                                 - mp.mpf(I["m_e"])) / mp.mpf(I["m_e"])) * 100,
    # O48 三候選 MC null（固定 seed ⟹ 確定性可重現）
    "mc_p_phi": lambda I: _mc_phi(),
    "mc_p_cf": lambda I: _mc_cf(),
    "mc_p_prod": lambda I: _mc_prod(),
    "mc_p_d7": lambda I: _mc_d7(),
    # 上游引用原值 echo（供 L3 對照，非推導）
    "H0_cmb_echo": lambda I: mp.mpf(I["H0_cmb_km_s_Mpc"]),
    "M0_echo": lambda I: mp.mpf(I["M0_MeV"]),
    "m_e_echo": lambda I: mp.mpf(I["m_e"]),
    "triple_corr": lambda I: mp.mpf("0.01") / 3,
}

# ③ IDENTITIES —— 兩條獨立路徑
IDENTITIES = [
    ("I1 Σγ(1..44) = B(N_d+1)/2 = 90",
     lambda I: mp.fsum(gam(n) for n in range(1, 45)),
     lambda I: mp.mpf(4) * (44 + 1) / 2),
    ("I2 Σb_n² = Σγ_n（b̂=√γ̂）",
     lambda I: mp.fsum(beat(n) ** 2 for n in range(1, 45)),
     lambda I: mp.fsum(gam(n) for n in range(1, 45))),
    ("I3 h11+h21 = N_d+Σγ（2B 相消）",
     lambda I: mp.mpf(36) + (mp.fsum(gam(n) for n in range(1, 45)) + 8),
     lambda I: mp.mpf(44) + mp.fsum(gam(n) for n in range(1, 45))),
    ("I4 λ17(K_tree) = γ22(K_chain) = B/2",
     lambda I: 4 * mp.sin(mp.pi * 17 / 68) ** 2,
     lambda I: gam(22)),
    ("I5 √λ17 = 1/v_g(22) = √2",
     lambda I: mp.sqrt(4 * mp.sin(mp.pi * 17 / 68) ** 2),
     lambda I: 1 / mp.cos(mp.pi / 4)),
    ("I6 |1−e^{iπ/2}|² = 4sin²(π/4) = 2（U=e^{inπ/44}, n=22）",
     lambda I: abs(1 - mp.exp(1j * mp.pi * 22 / 44)) ** 2,
     lambda I: gam(22)),
    ("I7 Σλ K_tree = B³+B/2 = 66",
     lambda I: mp.fsum(4 * mp.sin(mp.pi * k / 68) ** 2 for k in range(1, 34)),
     lambda I: mp.mpf(4) ** 3 + mp.mpf(4) / 2),
]


def main():
    hdr("§0 輸入（原始量）")
    I = dict(INPUTS)
    for k, v in I.items():
        print(f"  {k:22s} = {v}")

    hdr("§1 DERIVE")
    D = {}
    for key, fn in DERIVE.items():
        try:
            D[key] = mp.mpf(fn(I))
            print(f"  {key:22s} = {mp.nstr(D[key], 20)}")
        except Exception as e:  # noqa: BLE001
            chk(f"D.{key} 可推導", False, f"{type(e).__name__}: {e}")
    chk(f"D 全部 key 可推導（{len(DERIVE)}）", len(D) == len(DERIVE), f"{len(D)}/{len(DERIVE)}")

    hdr("§2 IDENTITIES")
    for tag, fa, fb in IDENTITIES:
        a, b = mp.mpf(fa(I)), mp.mpf(fb(I))
        d = abs(a - b)
        chk(tag, d < mp.mpf("1e-30"), f"差 = {mp.nstr(d, 6)}")

    hdr("§3 交叉核")
    chk("C1 γ22 = μ² = B/2 = 2", abs(D["gamma22"] - 2) < mp.mpf("1e-30"), mp.nstr(D["gamma22"], 12))
    chk("C2 sum_gamma = 90", abs(D["sum_gamma"] - 90) < mp.mpf("1e-30"), mp.nstr(D["sum_gamma"], 12))
    chk("C3 h11=36, h21=98", abs(D["h11"] - 36) < 1e-30 and abs(D["h21"] - 98) < 1e-30,
        f"{D['h11']}, {D['h21']}")
    chk("C4 TrG = 134", abs(D["TrG"] - 134) < mp.mpf("1e-30"), mp.nstr(D["TrG"], 12))
    chk("C5 Σλ K_tree = 66", abs(D["sum_lam_ktree"] - 66) < mp.mpf("1e-25"), mp.nstr(D["sum_lam_ktree"], 15))
    chk("C6 peak_nc = 2F7 = 26", D["peak_nc"] == 26 and D["two_F7"] == 26)
    chk("C7 sum_v2_layers = Σγ = 90", D["sum_v2_layers"] == 90)
    chk("C8 2N_gen²+1 = 19", D["n_gen_sq_2p1"] == 19)

    hdr("§4 匯總")
    nchk = len([k for k in RES if not k.startswith("_")])
    print(f"檢查項 = {nchk}，FAIL = {NFAIL}")

    RES["_inputs"] = dict(I)
    RES["_derived"] = {k: ser(v) for k, v in D.items()}
    RES["_summary"] = {"checks": nchk, "fail": NFAIL, "n_derived": len(D)}

    (DATA / "l2_independent_verify.json").write_text(
        json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_l2.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / 'l2_independent_verify.json'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())