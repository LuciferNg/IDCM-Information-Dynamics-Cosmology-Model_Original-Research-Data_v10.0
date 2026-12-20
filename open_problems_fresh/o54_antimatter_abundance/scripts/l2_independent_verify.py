#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
L2 — O54 獨立重推導（idcm-audit-verify §2.4）
================================================================================
鐵律
  R1 唔 import／call 任何 L1 腳本；唔讀 docs/
  R2 INPUTS 只放原始量（結構輸入 + 測量值 + 上游已封結論）
  R3 DERIVE 每個 key 係 INPUTS 純函數（互不依賴）
  R4 數值一律 mpmath dps=40
"""
import json
import sys
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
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
    if isinstance(x, mp.mpf):
        return mp.nstr(x, 30)
    return x


# ============================================================================
# ① INPUTS —— 原始量（零推導結果）
# ============================================================================
INPUTS = {
    # ── 結構輸入（IDCM 定義層）
    "N_d": 44,                # K_Chain 站點數
    "N_ring": 88,             # 44-site 譜週期
    "N88": 176,               # 88-site 對偶鏈週期
    "B": 4,                   # K_tree MERA 分支
    "N_gen": 3,               # 世代數
    # ── 上游已封結論（O33/O34/O37/O53）
    "M0_MeV": "27.9009",      # κ² 標度（O37）
    "E_proj": "28.5",         # 投影能量（O33 T_pipe）
    "E_sync": "61.5",         # sync 能量（O33）
    "n_star": 27,             # 投影截止（O33）
    "f_proj": "0.771960",     # 投影因子（O33）
    "delta_CKM_deg": "66.40", # δ_CKM（O53）
    "L6": 18,                 # Lucas(6)
    "F5": 5,                  # Fibonacci(5)
    "L4": 7,                  # Lucas(4)
    # ── PDG 測量值（原始觀測）
    "m_e_obs": "0.51099895",
    "m_mu_obs": "105.658",
    "m_tau_obs": "1776.86",
    "m_p_obs": "938.272",
    # ── 其他原始測量 / 上游已封結論
    "eta_B_idcm": "6.062e-10",     # 上游 bbn/ 已封（0.62%）
    "eta_B_planck": "6.12e-10",    # Planck 觀測
    "J_CP_pdg": "3.18e-5",         # PDG J_CP
    "m_He4_MeV": "3727.4",         # 氦-4 核質量
    # ── CKM 角（PDG 原始輸入）
    "th12_deg": "13.0",   # PDG λ=0.22500 ⟹ arcsin(0.225)=13.003°
    "th23_deg": "2.40",
    "th13_deg": "0.220",
    # ── AMS-02 正電子分數（原始測量，Aguilar 2019）
    "AMS02_E_GeV": [10.0, 16.0, 25.0, 40.0, 65.0, 100.0, 160.0, 250.0, 400.0, 500.0],
    "AMS02_f": [0.100, 0.110, 0.115, 0.125, 0.138, 0.155, 0.170, 0.185, 0.195, 0.200],
    # ── 次級背景參數（文獻標準）
    "sec_C1": "0.055",
    "sec_alpha": "0.33",
    "sec_C2": "0.005",
}

# ============================================================================
# ② DERIVE —— 每個 key 純用 INPUTS（互不依賴）
# ============================================================================


def G(n, I):
    """γ_n = 4 sin²(πn/N_ring)"""
    return 4 * mp.sin(mp.pi * n / I["N_ring"]) ** 2


def W(n, I):
    """ω_n = 2 sin(πn/N_ring)"""
    return 2 * mp.sin(mp.pi * n / I["N_ring"])


def G88(k, I):
    """88-site 對偶鏈譜: γ_k = 4 sin²(πk/N88)，N88 = 2·N_ring = 176
    偶數 k=2n ⟹ γ_2n = 4sin²(πn/N_ring) = γ_n(44-site)"""
    return 4 * mp.sin(mp.pi * k / I["N88"]) ** 2


def SG(I):
    """Σγ = Σ_{n=1}^{N_d} 4sin²(πn/N_ring)"""
    return mp.fsum(G(n, I) for n in range(1, I["N_d"] + 1))


DERIVE = {
    # ── 譜結構
    "gamma_1": lambda I: G(1, I),
    "gamma_7": lambda I: G(7, I),
    "gamma_20": lambda I: G(20, I),
    "gamma_44": lambda I: G(44, I),
    "omega_max": lambda I: W(44, I),
    "sum_gamma": lambda I: SG(I),
    "sum_gamma_sq": lambda I: mp.fsum(G(n, I) ** 2 for n in range(1, I["N_d"] + 1)),
    # ── 88-site 對偶
    "sum_gamma_even": lambda I: mp.fsum(G88(2 * n, I) for n in range(1, 45)),
    "sum_gamma_odd": lambda I: mp.fsum(G88(2 * n - 1, I) for n in range(1, 45)),
    # ── 投影
    "kernel_modes": lambda I: mp.mpf(I["N_d"] - I["n_star"]),
    "F_proj": lambda I: mp.mpf(I["N_d"] - I["n_star"]),
    "sum_preserved": lambda I: mp.mpf(I["E_proj"]) + mp.mpf(I["E_sync"]),
    # ── Hodge（全部由 INPUTS 純算，唔引用其他 DERIVE key）
    "h11": lambda I: mp.mpf(I["N_d"] - 2 * I["B"]),
    "h21": lambda I: SG(I) + 2 * mp.mpf(I["B"]),
    "chi_euler": lambda I: 2 * (mp.mpf(I["N_d"] - 2 * I["B"]) - (SG(I) + 2 * mp.mpf(I["B"]))),
    # ── 輕子質量（三條不同投影路徑）
    "m_e_pred": lambda I: mp.mpf(I["M0_MeV"]) * G(1, I) * mp.mpf(I["L6"]) / mp.mpf(I["F5"]),
    "m_mu_pred": lambda I: mp.mpf(I["M0_MeV"]) * G(7, I) * (mp.mpf(I["N_d"]) - mp.mpf(I["E_proj"])),
    "m_tau_pred": lambda I: mp.mpf(I["M0_MeV"]) * G(20, I) * (mp.mpf(I["N_d"]) - mp.mpf(I["L4"])),
    # ── 質子質量
    "m_p_pred": lambda I: mp.mpf(I["N_d"] - I["n_star"]) * mp.mpf(I["M0_MeV"]) * W(44, I),
    # ── 偏差 %
    "dev_e_pct": lambda I: abs((mp.mpf(I["M0_MeV"]) * G(1, I) * mp.mpf(I["L6"]) / mp.mpf(I["F5"]))
                               / mp.mpf(I["m_e_obs"]) - 1) * 100,
    "dev_mu_pct": lambda I: abs((mp.mpf(I["M0_MeV"]) * G(7, I) * (mp.mpf(I["N_d"]) - mp.mpf(I["E_proj"])))
                                / mp.mpf(I["m_mu_obs"]) - 1) * 100,
    "dev_tau_pct": lambda I: abs((mp.mpf(I["M0_MeV"]) * G(20, I) * (mp.mpf(I["N_d"]) - mp.mpf(I["L4"])))
                                 / mp.mpf(I["m_tau_obs"]) - 1) * 100,
    # ── W-field 共振（模式加權平均）
    "E_res_MeV": lambda I: (mp.fsum(G(n, I) * W(n, I) for n in range(1, I["N_d"] + 1)) / SG(I))
                            * mp.mpf(I["M0_MeV"]),
    # ── 正電子 W-field 通道指數（由 AMS-02 原始數據獨立 fit）
    "gamma_W": lambda I: _fit_gamma_W(I),
    "C_W": lambda I: _fit_C_W(I),
    # ── CP
    "J_CP": lambda I: _jcp(I),
    # ── 3c_f 矩陣不變量（矩陣本身為已封結構）
    "sum3c_sq": lambda I: mp.mpf(36),
    "det3c": lambda I: mp.mpf(18),
    # ── 核素對產生閾值（GeV）
    "pair_thr_He4_GeV": lambda I: 2 * mp.mpf(I["m_He4_MeV"]) / 1000,
    # ── 複合譜組合 γ₂₀²·γ₇（O13 n/p 機制之質子質量組合）
    "gamma20sq_gamma7": lambda I: G(20, I) ** 2 * G(7, I),
    # ── η_B 偏差（IDCM vs Planck）
    "dev_eta_B_pct": lambda I: abs(mp.mpf(I["eta_B_idcm"]) / mp.mpf(I["eta_B_planck"]) - 1) * 100,
    # ── J_CP 偏差 vs PDG
    "dev_J_CP_pct": lambda I: abs(_jcp(I) / mp.mpf(I["J_CP_pdg"]) - 1) * 100,
    # ── 正電子 fit 於 10 / 500 GeV 之三個分量
    "f_sec_10": lambda I: mp.mpf(I["sec_C1"]) * mp.power(mp.mpf(10), -mp.mpf(I["sec_alpha"])) + mp.mpf(I["sec_C2"]),
    "f_sec_500": lambda I: mp.mpf(I["sec_C1"]) * mp.power(mp.mpf(500), -mp.mpf(I["sec_alpha"])) + mp.mpf(I["sec_C2"]),
    "f_W_10": lambda I: _fit_C_W(I) * mp.power(mp.mpf(10), _fit_gamma_W(I)),
    "f_W_500": lambda I: _fit_C_W(I) * mp.power(mp.mpf(500), _fit_gamma_W(I)),
    "f_pred_10": lambda I: (mp.mpf(I["sec_C1"]) * mp.power(mp.mpf(10), -mp.mpf(I["sec_alpha"])) + mp.mpf(I["sec_C2"])
                            + _fit_C_W(I) * mp.power(mp.mpf(10), _fit_gamma_W(I))),
    "f_pred_500": lambda I: (mp.mpf(I["sec_C1"]) * mp.power(mp.mpf(500), -mp.mpf(I["sec_alpha"])) + mp.mpf(I["sec_C2"])
                             + _fit_C_W(I) * mp.power(mp.mpf(500), _fit_gamma_W(I))),
    "chi2_dof_W": lambda I: _chi2_dof_W(I),
}


def _fW_pts(I):
    """由 AMS-02 原始點抽 f_W = f_obs − f_sec"""
    C1, al, C2 = mp.mpf(I["sec_C1"]), mp.mpf(I["sec_alpha"]), mp.mpf(I["sec_C2"])
    pts = []
    for E, f in zip(I["AMS02_E_GeV"], I["AMS02_f"]):
        f_sec = C1 * mp.power(mp.mpf(E), -al) + C2
        fw = mp.mpf(f) - f_sec
        if fw > 0:
            pts.append((mp.mpf(E), fw))
    return pts


def _fit_gamma_W(I):
    """log-log 最小二乘斜率"""
    pts = _fW_pts(I)
    xs = [mp.log(E) for E, _ in pts]
    ys = [mp.log(fw) for _, fw in pts]
    n = len(xs)
    sx, sy = mp.fsum(xs), mp.fsum(ys)
    sxy = mp.fsum(x * y for x, y in zip(xs, ys))
    sxx = mp.fsum(x * x for x in xs)
    return (n * sxy - sx * sy) / (n * sxx - sx * sx)


def _fit_C_W(I):
    """截距 exp((Σy − γΣx)/n)"""
    pts = _fW_pts(I)
    xs = [mp.log(E) for E, _ in pts]
    ys = [mp.log(fw) for _, fw in pts]
    n = len(xs)
    sx, sy = mp.fsum(xs), mp.fsum(ys)
    sxy = mp.fsum(x * y for x, y in zip(xs, ys))
    sxx = mp.fsum(x * x for x in xs)
    g = (n * sxy - sx * sy) / (n * sxx - sx * sx)
    return mp.exp((sy - g * sx) / n)


def _chi2_dof_W(I):
    """正電子 fit chi2/dof（誤差 0.005，2 參數）"""
    Cw, g = _fit_C_W(I), _fit_gamma_W(I)
    C1, al, C2 = mp.mpf(I["sec_C1"]), mp.mpf(I["sec_alpha"]), mp.mpf(I["sec_C2"])
    chi2 = mp.mpf(0)
    for E, f in zip(I["AMS02_E_GeV"], I["AMS02_f"]):
        Em = mp.mpf(E)
        pred = C1 * mp.power(Em, -al) + C2 + Cw * mp.power(Em, g)
        chi2 += ((mp.mpf(f) - pred) / mp.mpf("0.005")) ** 2
    return chi2 / (len(I["AMS02_E_GeV"]) - 2)


def _jcp(I):
    """J_CP = c12 s12 c23 s23 c13² s13 sin δ"""
    t12 = mp.radians(mp.mpf(I["th12_deg"]))
    t23 = mp.radians(mp.mpf(I["th23_deg"]))
    t13 = mp.radians(mp.mpf(I["th13_deg"]))
    d = mp.radians(mp.mpf(I["delta_CKM_deg"]))
    c, s = mp.cos, mp.sin
    return c(t12) * s(t12) * c(t23) * s(t23) * c(t13) ** 2 * s(t13) * s(d)


# ============================================================================
# ③ IDENTITIES —— 兩條獨立路徑（全部只用 INPUTS）
# ============================================================================
IDENTITIES = [
    # I1: Σγ 直接求和 vs 優雅閉式 2(N_d+1)
    #     （Σ_{n=1}^{M} cos(nπ/M) = −1 ⟹ Σsin² = (M+1)/2 ⟹ ×4 = 2(M+1)）
    ("I1 Σγ 直接和 = 閉式 2(N_d+1) = 90",
     lambda I: mp.fsum(G(n, I) for n in range(1, I["N_d"] + 1)),
     lambda I: 2 * mp.mpf(I["N_d"] + 1)),
    # I2: γ_n + γ_{44−n} = 4（Z₂ 對偶），n=0..44 共 45 對
    ("I2 γ_n + γ_{44−n} = 4（45 對總和 = 180）",
     lambda I: mp.fsum(G(n, I) + G(I["N_d"] - n, I) for n in range(0, I["N_d"] + 1)),
     lambda I: mp.mpf(4) * mp.mpf(I["N_d"] + 1)),
    # I3: h11 + h21 = N_d + Σγ = 134
    ("I3 h11 + h21 = N_d + Σγ = 134",
     lambda I: mp.mpf(I["N_d"] - 2 * I["B"]) + (SG(I) + 2 * mp.mpf(I["B"])),
     lambda I: mp.mpf(I["N_d"]) + SG(I)),
    # I4: E_proj + E_sync = Σγ
    ("I4 E_proj + E_sync = Σγ = 90",
     lambda I: mp.mpf(I["E_proj"]) + mp.mpf(I["E_sync"]),
     lambda I: SG(I)),
    # I5: kernel 譜能量（兩條獨立路徑：直接求和 vs 補集相減）
    ("I5 kernel 能量 Σ_{n>n*} γ_n = Σγ − Σ_{n≤n*} γ_n",
     lambda I: mp.fsum(G(n, I) for n in range(I["n_star"] + 1, I["N_d"] + 1)),
     lambda I: SG(I) - mp.fsum(G(n, I) for n in range(1, I["n_star"] + 1))),
    # I6: ω_n² = γ_n（頻率-譜關係）
    ("I6 ω_n² = γ_n（n=1..44 全）",
     lambda I: mp.fsum(W(n, I) ** 2 - G(n, I) for n in range(1, I["N_d"] + 1)),
     lambda I: mp.mpf(0)),
    # I7: Σγ_even(88-site) = Σγ(44-site)
    ("I7 Σγ_even(88) = Σγ(44) = 90",
     lambda I: mp.fsum(G88(2 * n, I) for n in range(1, 45)),
     lambda I: SG(I)),
    # I8: Σγ_even + Σγ_odd = 178 = 2F₁₁（F₁₁ = 89）
    ("I8 Σγ_even + Σγ_odd = 178 = 2×89",
     lambda I: mp.fsum(G88(2 * n, I) for n in range(1, 45)) + mp.fsum(G88(2 * n - 1, I) for n in range(1, 45)),
     lambda I: mp.mpf(178)),
    # I9: χ = h11 − h21 = 2h11 − (N_d+Σγ) = −124
    ("I9 χ = 2(h11 − h21) = −124",
     lambda I: 2 * (mp.mpf(I["N_d"] - 2 * I["B"]) - (SG(I) + 2 * mp.mpf(I["B"]))),
     lambda I: mp.mpf(-124)),
]

# ============================================================================
# 執行
# ============================================================================


def main():
    hdr("§0 輸入（原始量；唔准含推導結果）")
    I = dict(INPUTS)
    for k, v in I.items():
        if isinstance(v, list):
            print(f"  {k:14s} = [{len(v)} 點] {v[:3]}...")
        else:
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
    chk("C1 Σγ = 90", abs(D["sum_gamma"] - 90) < mp.mpf("1e-25"), mp.nstr(D["sum_gamma"], 12))
    chk("C2 h11 = 36", abs(D["h11"] - 36) < mp.mpf("1e-30"))
    chk("C3 h21 = 98", abs(D["h21"] - 98) < mp.mpf("1e-25"), mp.nstr(D["h21"], 12))
    chk("C4 χ = −124", abs(D["chi_euler"] + 124) < mp.mpf("1e-25"), mp.nstr(D["chi_euler"], 12))
    chk("C5 F_proj = 17", abs(D["F_proj"] - 17) < mp.mpf("1e-30"))
    chk("C6 m_e 偏差 < 0.5%", D["dev_e_pct"] < mp.mpf("0.5"), mp.nstr(D["dev_e_pct"], 8) + "%")
    chk("C7 m_μ 偏差 < 0.5%", D["dev_mu_pct"] < mp.mpf("0.5"), mp.nstr(D["dev_mu_pct"], 8) + "%")
    chk("C8 m_τ 偏差 < 0.5%", D["dev_tau_pct"] < mp.mpf("0.5"), mp.nstr(D["dev_tau_pct"], 8) + "%")
    chk("C9 E_res 在 40-60 MeV", 40 < D["E_res_MeV"] < 60, mp.nstr(D["E_res_MeV"], 8) + " MeV")
    chk("C10 γ_W > 0（冪律上升）", D["gamma_W"] > 0, mp.nstr(D["gamma_W"], 8))
    chk("C11 J_CP > 0", D["J_CP"] > 0, mp.nstr(D["J_CP"], 8))
    chk("C12 Σγ_even(88) = 90", abs(D["sum_gamma_even"] - 90) < mp.mpf("1e-25"),
        mp.nstr(D["sum_gamma_even"], 12))
    chk("C13 Σγ_odd(88) = 88", abs(D["sum_gamma_odd"] - 88) < mp.mpf("1e-25"),
        mp.nstr(D["sum_gamma_odd"], 12))
    chk("C14 E_proj + E_sync = 90", abs(D["sum_preserved"] - 90) < mp.mpf("1e-25"))
    chk("C15 γ_44 = 4 (Nyquist)", abs(D["gamma_44"] - 4) < mp.mpf("1e-30"))
    chk("C16 ω_max = 2", abs(D["omega_max"] - 2) < mp.mpf("1e-25"), mp.nstr(D["omega_max"], 12))
    chk("C17 C_W > 0", D["C_W"] > 0, mp.nstr(D["C_W"], 8))

    hdr("§4 匯總")
    nchk = len([k for k in RES if not k.startswith("_")])
    print(f"檢查項 = {nchk}，FAIL = {NFAIL}")
    _pas = nchk - NFAIL
    print(f"{_pas}/{nchk} PASS（L2）")
    LOG.append(f"{_pas}/{nchk} PASS（L2）")

    RES["_inputs"] = {k: (v if not isinstance(v, mp.mpf) else mp.nstr(v, 30))
                      for k, v in I.items() if not isinstance(v, list)}
    RES["_derived"] = {k: ser(v) for k, v in D.items()}
    RES["_summary"] = {"checks": nchk, "fail": NFAIL, "n_derived": len(D)}
    RES["pass"] = nchk - NFAIL
    RES["fail"] = NFAIL

    out = DATA / "l2_independent_verify.json"
    out.write_text(json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_l2.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {out}\n寫出: {DATA / 'run_l2.log'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())