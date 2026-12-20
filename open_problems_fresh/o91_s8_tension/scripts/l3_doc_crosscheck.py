#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
L3 — O91 文檔交叉核（idcm-audit-verify §2.4）
=============================================================================
R1 唯讀：對任何 doc／script 只 open 讀；只寫 data/ 下兩個輸出。
R2 期望值**只可來自 L2**（`_derived[key]`）；禁抄 docs 內數字。
R3 容差依文檔有效位（≥6 位 1e−4；≥4 位 5e−4；其餘 5e−3）。
R4 負值以絕對值比。
R5 容差要仍分辨得出真錯。
R6 細整數 claim（90／272／22／44／46／946）必須帶 anchor。
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
DATA = ROOT / "data"
L2PATH = DATA / "l2_independent_verify.json"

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


# ============================================================================
# CLAIMS
# ============================================================================
D06 = "docs/06_o169_correction_recompute.md"
D07 = "docs/07_residuals_r2.md"
FR = "final_result.md"
RM = "README.md"

CLAIMS = [
    # ── b_spec（核心新常數） ──
    {"doc": D06, "key": "b_spec", "label": "b_spec (docs/06 §1)", "anchor": "1·ℓ+1.1191139820348"},
    {"doc": D06, "key": "b_spec", "label": "b_spec (docs/06 §2.1 C3/C4)", "anchor": "b=1/⟨v_g⟩_{1..22}"},
    {"doc": FR, "key": "b_spec", "label": "b_spec (final_result 公式)", "anchor": "1/⟨v_g⟩_{1..22}=1·ℓ+1.1191139820348"},
    {"doc": RM, "key": "b_spec", "label": "b_spec (README 公式)", "anchor": "E(ℓ)=ℓ+1.1191139820348"},
    # ── Pantheon+ χ² ──
    {"doc": D06, "key": "chi2_idcm_new", "label": "χ²_IDCM 1989.8935 (docs/06)", "anchor": "IDCM新式（權威）", "span": 90},
    {"doc": D06, "key": "chi2_lcdm", "label": "χ²_ΛCDM 2001.7890", "anchor": "ΛCDM(Planck2018)", "span": 60},
    {"doc": D06, "key": "delta_chi2_win", "label": "Δ=+11.8955", "anchor": "χ²_ΛCDM−χ²_IDCM(新)=+11.8955"},
    {"doc": FR, "key": "chi2_idcm_new", "label": "χ²_IDCM (final_result 公平基準表)", "anchor": "|IDCM|**0**|", "span": 40},
    {"doc": FR, "key": "chi2_lcdm_best", "label": "ΛCDM best-fit χ² (final_result)", "anchor": "ΛCDM最佳擬合（H₀=69.00,Ωₘ=0.380）", "span": 60},
    {"doc": FR, "key": "delta_AIC", "label": "ΔAIC +3.0986 (final_result)", "anchor": "ΔAIC=+3.0986", "span": 40},
    {"doc": FR, "key": "delta_BIC", "label": "ΔBIC +13.9766 (final_result)", "anchor": "ΔBIC=+13.9766", "span": 40},
    {"doc": FR, "key": "gap_lambda_ratio", "label": "gap 8.5168 (final_result)", "anchor": "（波長比，convention-free）|8.5168", "span": 30},
    {"doc": FR, "key": "sigma8_variance_like", "label": "σ₈ 方差型 0.494413 (final_result)", "anchor": "|0.494413（兩觀測窗之外）", "span": 30},
    {"doc": FR, "key": "highz_resid_mean", "label": "高 z +0.10429 (final_result)", "anchor": "系統性正偏移+0.10429", "span": 40},
    {"doc": FR, "key": "jackknife_min_delta", "label": "jackknife −8.574 (final_result)", "anchor": "Δ=−8.574", "span": 40},
    {"doc": FR, "key": "delta_vs_best", "label": "Δχ² vs best-fit (final_result)", "anchor": "Δχ²=−0.9014", "span": 30},
    {"doc": RM, "key": "chi2_idcm_new", "label": "χ²_IDCM (README)", "anchor": "χ²=1989.8935vs1988.9921", "span": 20},
    {"doc": RM, "key": "delta_AIC", "label": "ΔAIC (README)", "anchor": "ΔAIC=+3.0986", "span": 40},
    {"doc": RM, "key": "gap_lambda_ratio", "label": "gap (README)", "anchor": "只8.5168×", "span": 30},
    # ── 弱透鏡關鍵 bin ──
    {"doc": D06, "key": "bin0507_idcm", "label": "bin 0.5-0.7 IDCM +0.01562", "anchor": "+0.01562"},
    {"doc": D06, "key": "bin0507_lcdm", "label": "bin 0.5-0.7 ΛCDM −0.04243", "anchor": "−0.04243"},
    {"doc": FR, "key": "bin0507_idcm", "label": "bin IDCM (final_result)", "anchor": "殘差+0.01562"},
    # ── 距離比 ──
    {"doc": D06, "key": "DA_ratio_z0.1", "label": "比值 z=0.1", "anchor": "|0.1|445.983|394.646|", "span": 80},
    {"doc": D06, "key": "DA_ratio_z0.5", "label": "比值 z=0.5", "anchor": "|0.5|1943.268|1300.925|", "span": 80},
    {"doc": D06, "key": "DA_ratio_z0.8", "label": "比值 z=0.8", "anchor": "|0.8|2832.427|1596.396|", "span": 80},
    {"doc": D06, "key": "DA_ratio_z2.0", "label": "比值 z=2.0", "anchor": "|2.0|5263.182|1770.692|", "span": 80},
    {"doc": FR, "key": "DA_ratio_z0.5", "label": "比值表 z=0.5 (final_result)", "anchor": "|D_A比|1.1301|1.2205|1.3111|", "span": 120},
    {"doc": FR, "key": "DA_ratio_z2.0", "label": "比值表 z=2.0 (final_result)", "anchor": "|D_A比|1.1301|1.2205|1.3111|", "span": 120},
    # ── 弱透鏡幾何 ──
    {"doc": D06, "key": "chiavg_ratio_zs0.5", "label": "χ_avg 比 z_s=0.5", "anchor": "|0.5|1345.8|963.5|", "span": 80},
    {"doc": D06, "key": "chiavg_ratio_zs1.0", "label": "χ_avg 比 z_s=1.0", "anchor": "|1.0|2954.9|1682.9|", "span": 80},
    {"doc": D06, "key": "kratio_zs0.5_ell1000", "label": "k_ratio z_s=0.5", "anchor": "|0.5|1345.8|963.5|", "span": 80},
    {"doc": D06, "key": "kratio_zs1.0_ell1000", "label": "k_ratio z_s=1.0", "anchor": "|1.0|2954.9|1682.9|", "span": 80},
    {"doc": FR, "key": "kratio_zs0.7_ell1000", "label": "k_ratio z_s=0.7 (final_result)", "anchor": "|0.7|1.5397|0.6495|", "span": 40},
    # ── E(ℓ*) 與 Nyquist / H_eff ──
    {"doc": D06, "key": "E_at_zstar", "label": "E(ℓ*) = 6.1714", "anchor": "6.17141336"},
    {"doc": FR, "key": "DA_nyq_over_piR", "label": "Nyquist 0.96322871", "anchor": "0.96322871"},
    {"doc": FR, "key": "H_eff_0", "label": "H_eff(0) 72.5900274580", "anchor": "H_eff(0)=c/R_world=72.5900274580"},
    {"doc": RM, "key": "H_eff_0", "label": "H_eff(0) (README)", "anchor": "H_eff(0)=c/R_world=72.5900274580"},
    {"doc": D06, "key": "C_delta", "label": "C = −0.23606798", "anchor": "−(√5−2)=−0.23606798"},
    # ── 譜常數（細整數，需 anchor） ──
    {"doc": FR, "key": "sum_gamma", "label": "Σγ = 90", "anchor": "Σγ=90", "span": 80},
    {"doc": FR, "key": "sum_gamma_sq", "label": "Σγ² = 272", "anchor": "Σγ=90", "span": 80},
    {"doc": FR, "key": "sum_gamma_vg2", "label": "Σγv_g² = 22", "anchor": "Σγv_g²=22", "span": 30},
    {"doc": FR, "key": "sum_gamma_odd", "label": "Σγ_odd = 44", "anchor": "Σγ_odd=44=N_d", "span": 20},
    {"doc": FR, "key": "sum_gamma_even", "label": "Σγ_even = 46", "anchor": "Σγ_even=46", "span": 20},
    {"doc": D06, "key": "sum_gamma_odd", "label": "Σγ_odd = 44 (docs/06)", "anchor": "Σγ_odd(n奇)=44=N_d", "span": 30},
    {"doc": D06, "key": "sum_gamma_even", "label": "Σγ_even = 46 (docs/06)", "anchor": "Σγ_even(n偶)=46", "span": 20},
    {"doc": FR, "key": "n_beats", "label": "beat 946", "anchor": "C(44,2)=946", "span": 20},
    {"doc": D06, "key": "vg_mean_1_22", "label": "⟨v_g⟩ = 0.893564", "anchor": "⟨v_g⟩_{1..22}=0.893564030164056", "span": 10},
    {"doc": D06, "key": "a_slope", "label": "a = 1 (docs/06 C1)", "anchor": "a=⟨γ⟩_odd/2=1", "span": 40},
    # ══ docs/07（R2 殘留攻堅）══
    {"doc": D07, "key": "gap_lambda_ratio", "label": "gap = 8.5168", "anchor": "gap=λ_Nyq/λ₈=8.5168", "span": 40},
    {"doc": D07, "key": "ktree_layers_needed", "label": "K_Tree 需 1.5452 層", "anchor": "=log₄(8.5168)=1.5452", "span": 60},
    {"doc": D07, "key": "k_nyquist", "label": "k_Nyq = 0.06694048", "anchor": "0.06694048Mpc⁻¹", "span": 30},
    {"doc": D07, "key": "lambda_nyq", "label": "λ_Nyq = 93.8623", "anchor": "λ_Nyq=2Δs=93.8623", "span": 40},
    {"doc": D07, "key": "sigma8_variance_like", "label": "σ₈(方差型) = 0.494413", "anchor": "⟹σ₈=0.494413", "span": 30},
    {"doc": D07, "key": "chi2_lcdm_best", "label": "ΛCDM best-fit χ² = 1988.9921", "anchor": "1988.9921", "span": 40},
    {"doc": D07, "key": "delta_vs_best", "label": "Δ vs best-fit = −0.9014", "anchor": "−0.9014", "span": 40},
    {"doc": D07, "key": "delta_AIC", "label": "ΔAIC = +3.0986", "anchor": "+3.0986", "span": 30},
    {"doc": D07, "key": "delta_BIC", "label": "ΔBIC = +13.9766", "anchor": "+13.9766", "span": 30},
    {"doc": D07, "key": "highz_resid_mean", "label": "高 z 均值 +0.10429", "anchor": "**+0.10429**", "span": 40},
    {"doc": D07, "key": "highz_resid_trim", "label": "高 z 截尾 +0.10596", "anchor": "**+0.10596**", "span": 40},
    {"doc": D07, "key": "jackknife_min_delta", "label": "jackknife 反轉 −8.574", "anchor": "Δ=−8.574", "span": 40},
]

TOK = re.compile(r"(\d+(?:\.\d+)?)(?:[eE]([+\u2212-]?\d+))?")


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
    hdr("§0 讀 L2（期望值唯一來源）")
    if not L2PATH.exists():
        print(f"✗ 缺 {L2PATH} —— 先跑 scripts/l2_independent_verify.py")
        return 2
    l2 = json.loads(L2PATH.read_text(encoding="utf-8"))
    der = l2.get("_derived", {})
    chk("E1 L2 有 _derived 且非空", bool(der), f"n={len(der)}")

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
            chk(f"C.{label}", False, "L2 值超 float 範圍")
            continue
        _txt = cache[doc]
        if c.get("anchor"):
            _txt = window_around(cache[doc], c["anchor"], c.get("span", 70))
            if not _txt:
                chk(f"C.{label}", False, f"✗ 錨點「{c['anchor']}」不存在")
                continue
        ok, got, rel = match(tokens(_txt), exp, c.get("tol"))
        if ok:
            by_doc[doc][0] += 1
        chk(f"C.{label}", ok,
            f"L2 {exp:.8g} ↔ 文檔 {got:.8g}（rel {rel:.1e}）" if ok
            else f"✗ L2 {exp:.8g}，文檔最近 {got if got is None else format(got, '.8g')}")

    hdr("§2 逐檔命中率")
    for d, (h, t) in by_doc.items():
        print(f"    {d:50s} {h}/{t}")
        chk(f"F.{d} 全命中（{h}/{t}）", h == t)

    hdr("§3 負控制（期望值偏移必須 FAIL）")
    # 取一個 claim，把期望值 +1%，必須 match=False
    if "b_spec" in der:
        exp = der["b_spec"]["float"]
        _txt = cache.get(D06, "")
        ok_bad, _, _ = match(tokens(window_around(_txt, "1·ℓ+1.1191139820348", 60)), exp * 1.01)
        chk("N1 b_spec +1% 必須 FAIL", not ok_bad)
    if "chi2_idcm_new" in der:
        exp = der["chi2_idcm_new"]["float"]
        _txt = cache.get(D06, "")
        ok_bad, _, _ = match(tokens(window_around(_txt, "IDCM新式（權威）", 90)), exp * 1.01)
        chk("N2 χ²_IDCM +1% 必須 FAIL", not ok_bad)

    hdr("§4 匯總")
    n = len([k for k in RES if not k.startswith("_")])
    _pas = n - NFAIL
    print(f"檢查項 = {n}，FAIL = {NFAIL}")
    print(f"{_pas}/{n} PASS（L3）")
    LOG.append(f"{_pas}/{n} PASS（L3）")
    RES["_summary"] = {"checks": n, "fail": NFAIL, "by_doc": by_doc}
    RES["pass"] = _pas
    RES["fail"] = NFAIL
    (DATA / "l3_doc_crosscheck.json").write_text(
        json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_l3.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA/'l3_doc_crosscheck.json'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
