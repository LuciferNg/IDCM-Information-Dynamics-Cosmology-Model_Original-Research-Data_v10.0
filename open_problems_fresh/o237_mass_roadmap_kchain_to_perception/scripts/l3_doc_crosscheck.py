#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
L3 — O237 文檔交叉核（idcm-audit-verify §2.4）
================================================================================
期望值唯一來源：data/l2_independent_verify.json `_derived`；唯讀 docs。
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
L2PATH = DATA / "l2_independent_verify.json"

LOG, RES, NFAIL = [], {}, 0

CLAIMS = [
    # docs/01 路線圖（上游 H0 引用）
    {"doc": "docs/01_mass_pipeline_roadmap.md", "key": "H0_cmb_echo", "label": "H0_cmb 67.407112", "anchor": "BBN鎖H"},
    # docs/02 時間/距離標
    {"doc": "docs/02_beat_space_formalization.md", "key": "tick_yr", "label": "tick 9.617789e8 yr"},
    {"doc": "docs/02_beat_space_formalization.md", "key": "lambda_sync_Mpc", "label": "λ_sync 294.881 Mpc"},
    # docs/03 阻尼收口
    {"doc": "docs/03_damping_hypothesis_closeout.md", "key": "gamma1", "label": "γ₁=0.005096"},
    {"doc": "docs/03_damping_hypothesis_closeout.md", "key": "tick_yr", "label": "tick 9.617789e8"},
    {"doc": "docs/03_damping_hypothesis_closeout.md", "key": "p_threshold", "label": "p 門檻 8.6517"},
    # docs/04 U2 攻堅（C_f 商值表）
    {"doc": "docs/04_fproj_generation_attack.md", "key": "M0_echo", "label": "M₀=27.9009 MeV"},
    {"doc": "docs/04_fproj_generation_attack.md", "key": "CF_e", "label": "C_f(e)=3.5941"},
    {"doc": "docs/04_fproj_generation_attack.md", "key": "CF_u", "label": "C_f(u)=3.8029"},
    {"doc": "docs/04_fproj_generation_attack.md", "key": "CF_d", "label": "C_f(d)=3.6620"},
    {"doc": "docs/04_fproj_generation_attack.md", "key": "CF_s", "label": "C_f(s)=41.3208"},
    {"doc": "docs/04_fproj_generation_attack.md", "key": "CF_mu", "label": "C_f(μ)=30.0309"},
    {"doc": "docs/04_fproj_generation_attack.md", "key": "CF_c", "label": "C_f(c)=186.0606"},
    {"doc": "docs/04_fproj_generation_attack.md", "key": "CF_tau", "label": "C_f(τ)=159.6437"},
    {"doc": "docs/04_fproj_generation_attack.md", "key": "CF_b", "label": "C_f(b)=255.7518"},
    # docs/05 𝒯 算子對齊
    {"doc": "docs/05_beat_operator_align.md", "key": "m1_beat_MeV", "label": "m₁=1.991696 MeV"},
    {"doc": "docs/05_beat_operator_align.md", "key": "m44_beat_MeV", "label": "m₄₄=55.801800 MeV"},
    # docs/06 EP corollary
    {"doc": "docs/06_ep_corollary.md", "key": "dM0_ratio_0001", "label": "δM₀ 0.000500"},
    {"doc": "docs/06_ep_corollary.md", "key": "dM0_ratio_0010", "label": "δM₀ 0.004988"},
    {"doc": "docs/06_ep_corollary.md", "key": "omega_ring_s", "label": "ω_ring 2.3522e-18"},
    {"doc": "docs/06_ep_corollary.md", "key": "E_P_J", "label": "E_P 1.9561e9 J"},
    # docs/10 U2 收口（同名唔同義）
    {"doc": "docs/10_u2_closeout_analysis.md", "key": "CF_e", "label": "C_f 商值 3.5941"},
    {"doc": "docs/10_u2_closeout_analysis.md", "key": "CF_u", "label": "C_f 商值 3.8029"},
    # docs/12 H0 投影身份
    {"doc": "docs/12_h0_projection_identity.md", "key": "proj_pi", "label": "1−π/44 = 0.928600"},
    {"doc": "docs/12_h0_projection_identity.md", "key": "proj_b", "label": "1−b₁ = 0.928615"},
    {"doc": "docs/12_h0_projection_identity.md", "key": "dev_proj_pct", "label": "dev 0.0016%（2 sig）", "tol": 6e-2},
    {"doc": "docs/12_h0_projection_identity.md", "key": "ln4", "label": "ln4 = 1.386294"},
    {"doc": "docs/12_h0_projection_identity.md", "key": "ratio_19_18", "label": "19/18 = 1.055556"},
    {"doc": "docs/12_h0_projection_identity.md", "key": "N2_val", "label": "N2 = 0.019742"},
    {"doc": "docs/12_h0_projection_identity.md", "key": "h_o170_ref", "label": "h_o170 = 0.7116"},
    # docs/13 sin(πℓ) 機制
    {"doc": "docs/13_sin_pi_ell_mechanism.md", "key": "h_o170_ref", "label": "0.7116 裁定引用"},
    # docs/14 U3+U5
    {"doc": "docs/14_u3_u5_attack.md", "key": "gamma1", "label": "γ₁ 0.0051（2 sig）"},
    {"doc": "docs/14_u3_u5_attack.md", "key": "gamma7", "label": "γ₇ 0.2446"},
    # docs/16 U2 算子化
    {"doc": "docs/16_u2_quotient_operator.md", "key": "corr_CF_gamma", "label": "corr +0.9464"},
    {"doc": "docs/16_u2_quotient_operator.md", "key": "loglog_slope", "label": "斜率 1.0634"},
    {"doc": "docs/16_u2_quotient_operator.md", "key": "loglog_intercept", "label": "截距 5.9793"},
    # docs/17 U5 收口
    {"doc": "docs/17_u5_measurement_closeout.md", "key": "M0_echo", "label": "M₀ 27.9009"},
    {"doc": "docs/17_u5_measurement_closeout.md", "key": "m_e_calc_MeV", "label": "m_e 計算 0.511836"},
    {"doc": "docs/17_u5_measurement_closeout.md", "key": "m_e_echo", "label": "PDG 0.510999"},
    # docs/18 O48 候選（MC 值：統計容差）
    {"doc": "docs/18_handoff_correction_o48_candidates.md", "key": "mc_p_phi", "label": "P=0.8593", "tol": 1e-2},
    {"doc": "docs/18_handoff_correction_o48_candidates.md", "key": "mc_p_cf", "label": "P=0.9837", "tol": 3e-2},
    {"doc": "docs/18_handoff_correction_o48_candidates.md", "key": "mc_p_prod", "label": "P=0.0113", "tol": 5e-1},
    {"doc": "docs/18_handoff_correction_o48_candidates.md", "key": "mc_p_d7", "label": "P=0.0806", "tol": 1.5e-1},
    {"doc": "docs/18_handoff_correction_o48_candidates.md", "key": "triple_corr", "label": "0.0033（2 sig）", "tol": 2e-2},
    {"doc": "docs/18_handoff_correction_o48_candidates.md", "key": "gamma1", "label": "γ₁=0.0051"},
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


def window_around(text, anchor, span=70):
    flat = re.sub(r"[\s\u00a0]+", "", text)
    a = re.sub(r"[\s\u00a0]+", "", str(anchor))
    i = flat.find(a)
    if i < 0:
        return ""
    return flat[max(0, i - 12): i + len(a) + span]


def main():
    hdr("§0 讀 L2")
    if not L2PATH.exists():
        print(f"✗ 缺 {L2PATH}")
        return 2
    l2 = json.loads(L2PATH.read_text(encoding="utf-8"))
    der = l2.get("_derived", {})
    chk("E1 L2 _derived 非空", bool(der), f"{len(der)} keys")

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
            chk(f"C.{doc}.{label}（key={key}）", False, "L2 冇此 key")
            continue
        by_doc.setdefault(doc, [0, 0])
        by_doc[doc][1] += 1

        exp = der[key].get("float")
        if exp is None:
            chk(f"C.{doc.split('/')[-1][:18]}.{label}", False, "L2 值超 float 範圍")
            continue
        _txt = cache[doc]
        if c.get("anchor"):
            _txt = window_around(cache[doc], c["anchor"], c.get("span", 70))
            if not _txt:
                chk(f"C.{doc.split('/')[-1][:18]}.{label}", False, f"✗ 錨點「{c['anchor']}」不存在")
                continue
        ok, got, rel = match(tokens(_txt), exp, c.get("tol"))
        if ok:
            by_doc[doc][0] += 1
        chk(f"C.{doc.split('/')[-1][:18]}.{label}", ok,
            f"L2 {exp:.6g} ↔ doc {got:.6g}（rel {rel:.1e}）" if ok
            else f"✗ L2 {exp:.6g}，doc 最近 {got if got is None else format(got, '.6g')}")

    hdr("§2 逐檔命中率")
    for d, (h, t) in sorted(by_doc.items()):
        print(f"    {d:52s} {h}/{t}")
        chk(f"F.{d} 全命中（{h}/{t}）", h == t)

    hdr("§3 匯總")
    n = len([k for k in RES if not k.startswith("_")])
    print(f"檢查項 = {n}，FAIL = {NFAIL}")
    RES["_summary"] = {"checks": n, "fail": NFAIL, "by_doc": by_doc}

    (DATA / "l3_doc_crosscheck.json").write_text(
        json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_l3.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / 'l3_doc_crosscheck.json'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())