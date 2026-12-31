#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
L3 — O168 文檔交叉核（audit-verify 2026-10-27；idcm-audit-verify §2.4 必跑閘）
================================================================================
R1 唯讀。R2 期望值只可來自 L2 `data/l2_independent_verify.json`。
CLAIMS = (doc, L2 key, label)：逐 docs headline 數字對 L2 重算值。
先跑 scripts/l2_independent_verify.py → data/l2_independent_verify.json。
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
L2PATH = DATA / "l2_independent_verify.json"

LOG = []
RES = {}
NFAIL = 0


CLAIMS = [
    # A. M_P(ω_ring) 算子 (docs/17) + 殘餘 (docs/26)
    {"doc": "docs/17_mp_absolute_scale.md", "key": "devA_pct", "label": "M_P 算子 dev 0.057%"},
    {"doc": "docs/26_mp_ring_residual.md", "key": "devA_pct", "label": "殘餘 0.057% 無結構"},
    # B. R_world/l_P = 137^{E_proj} (docs/14) — 全精度 0.0572% + 5 位 0.044%
    {"doc": "docs/14_mp_internal_lock.md", "key": "devB_pct", "label": "137^E 全精度 dev 0.0572%"},
    {"doc": "docs/14_mp_internal_lock.md", "key": "devB5_pct", "label": "5 位 R_world dev 0.044%"},
    # C. λ_sync = R_world/14 (docs/21)
    {"doc": "docs/21_omega_ring_closure.md", "key": "ratio_C", "label": "R_world/λ_sync = 14"},
    # D. N 兩兩和 (docs/25)
    {"doc": "docs/25_n_law_pairs_sum.md", "key": "sum_137", "label": "70+67 = 137"},
    {"doc": "docs/25_n_law_pairs_sum.md", "key": "sum_210", "label": "92+118 = 210"},
    # E. α-跑動 (docs/27)
    {"doc": "docs/27_alpha_run_origin.md", "key": "delta_alpha", "label": "Δα⁻¹ = 9 = k−N_d"},
    # F. η_B 否證 + H₀ 鎖 (docs/22)
    {"doc": "docs/22_etaB_structure.md", "key": "devF_pct", "label": "(4/5)e⁻²¹ dev 2.34%"},
    {"doc": "docs/22_etaB_structure.md", "key": "Omega_b_inv", "label": "Ω_b = 1/20（分母 20）"},
    {"doc": "docs/28_phase_closeout.md", "key": "H0_BBN_km", "label": "H₀_BBN = 67.4062"},
    # G. crack 1/134 (docs/18)
    {"doc": "docs/18_casimir_shadow.md", "key": "crack_den", "label": "2(2K_tree+1) = 134"},
    # H. N 分解 (docs/24)
    {"doc": "docs/24_n_law_search.md", "key": "S92", "label": "92 = 2(N_d+μ²)"},
    {"doc": "docs/24_n_law_search.md", "key": "S118", "label": "118 = 2(k+2N_gen)"},
    {"doc": "docs/24_n_law_search.md", "key": "S70", "label": "70 = 2(2N_d−k)"},
    {"doc": "docs/24_n_law_search.md", "key": "S67", "label": "67 = 2K_tree+1"},
    # I. β_top 分母 (docs/20/24)
    {"doc": "docs/20_n_law_unification.md", "key": "beta_5", "label": "β 分母 5 = N_gen+μ²"},
    {"doc": "docs/20_n_law_unification.md", "key": "beta_7", "label": "β 分母 7 = N_gen+B"},
    {"doc": "docs/20_n_law_unification.md", "key": "beta_9", "label": "β 分母 9 = 3N_gen"},
    # J. e 公式 (docs/13)
    {"doc": "docs/13_ebase_bridge.md", "key": "devJ_pct", "label": "e 公式 dev 0.016%"},
    # K. 18π 預算 (docs/19)
    {"doc": "docs/19_anomaly_phase.md", "key": "k_18pi", "label": "F₁₁ = k+2μ²Δα⁻¹ = 89"},
    # L. N-規律續推第三輪 (docs/30, 10-27)
    {"doc": "docs/30_n_law_completion_phase3.md", "key": "alpha_no_k", "label": "137 = 4N_d−N_gen·F₇ (無 k)"},
    {"doc": "docs/30_n_law_completion_phase3.md", "key": "sumN_8Nd", "label": "ΣN = 8N_d−F₅ = 347"},
    {"doc": "docs/30_n_law_completion_phase3.md", "key": "comp318", "label": "528−210 = 318 = 2N_gen·k"},
    {"doc": "docs/30_n_law_completion_phase3.md", "key": "comp181", "label": "528−ΣN = 181 = 137+N_d"},
    {"doc": "docs/30_n_law_completion_phase3.md", "key": "diff73", "label": "210−137 = 73"},
    # M. e-殘餘族 / K_chain 譜 / P6 (docs/32-34, 12-31)
    {"doc": "docs/32_n_law_exponent_family.md", "key": "delta_e", "label": "δ = ln e − 2ln φ − ln(27/26)"},
    {"doc": "docs/32_n_law_exponent_family.md", "key": "r44_pct", "label": "r44 = 0.7189%"},
    {"doc": "docs/32_n_law_exponent_family.md", "key": "r33_pct", "label": "r33 = 0.5426%"},
    {"doc": "docs/32_n_law_exponent_family.md", "key": "r53_pct", "label": "r53 = 0.4236%"},
    {"doc": "docs/33_kchain_spectrum_vs_n.md", "key": "sum_gamma_chain", "label": "Σγ = 90"},
    {"doc": "docs/33_kchain_spectrum_vs_n.md", "key": "sum_even_chain", "label": "Σ_even = 46"},
    {"doc": "docs/33_kchain_spectrum_vs_n.md", "key": "sum_odd_chain", "label": "Σ_odd = 44"},
    {"doc": "docs/34_p6_ebase_ladder.md", "key": "ephi2_dev_pct", "label": "e/φ² vs 27/26 dev 0.0164%"},
    {"doc": "docs/34_p6_ebase_ladder.md", "key": "n0_ladder", "label": "n0 = 3049.1876"},
    # N. e numerology / 26-27 spectral scan (docs/38-40, 12-31)
    {"doc": "docs/38_e_coincidence_density.md", "key": "dev_11_22_89", "label": "11·22/89 dev 3.014e-4"},
    {"doc": "docs/38_e_coincidence_density.md", "key": "dev_phi_11_53_347", "label": "φ·11·53/347 dev 7.423e-5"},
    {"doc": "docs/38_e_coincidence_density.md", "key": "dev_phim2_11sq_17", "label": "φ⁻²·11²/17 dev 1.536e-4"},
    {"doc": "docs/40_2627_spectral_scan.md", "key": "perstep_2627", "label": "per-step 26/(27φ²) = 0.3678191"},
    {"doc": "docs/40_2627_spectral_scan.md", "key": "dev_best_ratio_2627", "label": "best ratio dev 8.58e-5"},
]

TOK = re.compile(r"(\d+(?:\.\d+)?)(?:[eE]([+\u2212-]?\d+))?")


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


def tokens(text):
    out = []
    for m in TOK.finditer(text.replace("\u2212", "-")):
        mant, exp = m.group(1), m.group(2)
        try:
            v = float(mant) * (10.0 ** int(exp)) if exp else float(mant)
        except (ValueError, OverflowError):
            continue
        sig = len(mant.replace(".", "").lstrip("0")) or 1
        out.append((v, sig))
    return out


def match(toks, target, tol_override=None):
    t = abs(target)
    best, best_d = None, float("inf")
    for v, sig in toks:
        if v == 0:
            continue
        rel = abs(abs(v) - t) / t
        tol = tol_override if tol_override else (1e-4 if sig >= 6 else (5e-4 if sig >= 4 else 5e-3))
        if rel <= tol and rel < best_d:
            best, best_d = v, rel
    return (best is not None), best, best_d


def main():
    hdr("§0 讀 L2（期望值唯一來源）")
    if not L2PATH.exists():
        print(f"✗ 缺 {L2PATH} —— 先跑 scripts/l2_independent_verify.py")
        return 2
    l2 = json.loads(L2PATH.read_text(encoding="utf-8"))
    der = l2.get("_derived", {})
    chk("E1 L2 有 _derived 且非空", bool(der), f"keys = {sorted(der)[:8]}...")

    hdr("§1 逐 claim 交叉核（唯讀）")
    cache, by_doc = {}, {}
    for c in CLAIMS:
        doc, key, label = c["doc"], c["key"], c.get("label", c["key"])
        p = ROOT / doc
        if not p.exists():
            chk(f"C.{doc} 存在", False, "檔案不存在")
            continue
        if doc not in cache:
            cache[doc] = p.read_text(encoding="utf-8")
        if key not in der:
            chk(f"C.{doc}.{label}（L2 key={key}）", False, "L2 冇此 key")
            continue
        by_doc.setdefault(doc, [0, 0])
        by_doc[doc][1] += 1

        exp = der[key].get("float")
        if exp is None:
            chk(f"C.{doc.split('/')[-1][:16]}.{label}", False, "L2 值超出 float 範圍")
            continue
        ok, got, rel = match(tokens(cache[doc]), exp, c.get("tol"))
        if ok:
            by_doc[doc][0] += 1
        chk(f"C.{doc.split('/')[-1][:16]}.{label}", ok,
            f"L2 {exp:.6g} ↔ 文檔 {got:.6g}（rel {rel:.1e}）" if ok
            else f"✗ L2 {exp:.6g}，文檔最近 {got if got is None else format(got, '.6g')}")

    hdr("§2 逐檔命中率")
    for d, (h, t) in by_doc.items():
        print(f"    {d:46s} {h}/{t}")
        chk(f"F.{d} 全命中（{h}/{t}）", h == t)

    hdr("§3 匯總")
    n = len([k for k in RES if not k.startswith("_")])
    print(f"檢查項 = {n}，FAIL = {NFAIL}")
    LOG.append(f"檢查項 = {n}，FAIL = {NFAIL}")
    RES["_summary"] = {"checks": n, "fail": NFAIL, "by_doc": by_doc}

    (DATA / "l3_doc_crosscheck.json").write_text(
        json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_l3.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / 'l3_doc_crosscheck.json'}\n寫出: {DATA / 'run_l3.log'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
