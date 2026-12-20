#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
L3 — O54 文檔交叉核（idcm-audit-verify §2.4）
================================================================================
鐵律
  R1 唯讀：對 doc／script 只 open 讀，零寫入（只寫 data/ 下兩輸出）
  R2 期望值只可來自 L2（_derived / _inputs）；禁抄 docs 內數字
  R3 容差依文檔有效位（≥6 位 1e−4／≥4 位 5e−4／其餘 5e−3）
  R4 負值以絕對值比
  R5 容差仍要分辨真錯
  R6 細整數（17／36／90／98／124）必須帶 anchor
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
# ① CLAIMS —— (doc, L2 key, 標籤, anchor 可選)
#    key 可為 "D:xxx"（_derived）或 "I:xxx"（_inputs）
# ============================================================================
CLAIMS = [
    # ── docs/01_summary.md
    {"doc": "docs/01_summary.md", "key": "I:f_proj", "label": "f_proj = 0.7719", "anchor": "f_proj", "span": 80},
    {"doc": "docs/01_summary.md", "key": "I:E_proj", "label": "E_proj = 28.5", "anchor": "E_proj", "span": 80},
    {"doc": "docs/01_summary.md", "key": "I:E_sync", "label": "E_sync = 61.5", "anchor": "E_sync", "span": 60},
    {"doc": "docs/01_summary.md", "key": "D:sum_gamma", "label": "Σγ = 90", "anchor": "Σγ", "span": 80},
    {"doc": "docs/01_summary.md", "key": "D:sum_gamma_even", "label": "Σγ_even = 90", "anchor": "Σγ_even", "span": 80},
    {"doc": "docs/01_summary.md", "key": "D:sum_gamma_odd", "label": "Σγ_odd = 88", "anchor": "Σγ_odd", "span": 60},
    # ── docs/03_antimatter_definition.md
    {"doc": "docs/03_antimatter_definition.md", "key": "D:J_CP", "label": "J_CP = 3.2267e-5"},
    {"doc": "docs/03_antimatter_definition.md", "key": "D:sum_gamma", "label": "Σγ = 90 (定義)", "anchor": "h21 = 98", "span": 80},
    # ── docs/04_positron_cr_connection.md
    {"doc": "docs/04_positron_cr_connection.md", "key": "D:C_W", "label": "C_W = 0.0400"},
    {"doc": "docs/04_positron_cr_connection.md", "key": "D:gamma_W", "label": "γ_W = 0.258"},
    {"doc": "docs/04_positron_cr_connection.md", "key": "D:E_res_MeV", "label": "E_res = 47.6 MeV"},
    # ── docs/05_lepton_mass_hierarchy.md
    {"doc": "docs/05_lepton_mass_hierarchy.md", "key": "D:m_e_pred", "label": "m_e = 0.5118"},
    {"doc": "docs/05_lepton_mass_hierarchy.md", "key": "D:m_mu_pred", "label": "m_μ = 105.79"},
    {"doc": "docs/05_lepton_mass_hierarchy.md", "key": "D:m_tau_pred", "label": "m_τ = 1770.8"},
    {"doc": "docs/05_lepton_mass_hierarchy.md", "key": "D:dev_e_pct", "pct": True, "label": "m_e 偏差 0.16%"},
    {"doc": "docs/05_lepton_mass_hierarchy.md", "key": "D:dev_mu_pct", "pct": True, "label": "m_μ 偏差 0.13%"},
    {"doc": "docs/05_lepton_mass_hierarchy.md", "key": "D:dev_tau_pct", "pct": True, "label": "m_τ 偏差 0.34%"},
    # ── docs/06_o53_a1_a2_closure.md
    {"doc": "docs/06_o53_a1_a2_closure.md", "key": "D:sum3c_sq", "label": "Σ(3c)² = 36 = h11", "anchor": "Σ(3c)²", "span": 60},
    {"doc": "docs/06_o53_a1_a2_closure.md", "key": "D:det3c", "label": "det = 18 = h11/2", "anchor": "det", "span": 60},
    # ── 01_problem_record.md
    {"doc": "01_problem_record.md", "key": "D:m_e_pred", "label": "[PR] m_e = 0.5118"},
    {"doc": "01_problem_record.md", "key": "D:m_mu_pred", "label": "[PR] m_μ = 105.79"},
    {"doc": "01_problem_record.md", "key": "D:m_tau_pred", "label": "[PR] m_τ = 1770.8"},
    {"doc": "01_problem_record.md", "key": "D:E_res_MeV", "label": "[PR] E_res = 47.6"},
    {"doc": "01_problem_record.md", "key": "D:gamma_W", "label": "[PR] γ_W = 0.258"},
    {"doc": "01_problem_record.md", "key": "D:F_proj", "label": "[PR] F_proj = 17", "anchor": "F_proj=17", "span": 80},
    # ── SESSION_START.md
    {"doc": "SESSION_START.md", "key": "D:m_e_pred", "label": "[SS] m_e = 0.5118"},
    {"doc": "SESSION_START.md", "key": "D:m_mu_pred", "label": "[SS] m_μ = 105.79"},
    {"doc": "SESSION_START.md", "key": "D:m_tau_pred", "label": "[SS] m_τ = 1770.8"},
    {"doc": "SESSION_START.md", "key": "D:E_res_MeV", "label": "[SS] E_res = 47.6"},
]


# ============================================================================
# ② 執行
# ============================================================================
def tol_for(tok):
    """依文檔有效位定容差（R3）"""
    digits = len(re.sub(r'[^0-9]', '', tok.split('e')[0].split('E')[0]).lstrip('0'))
    if digits >= 6:
        return 1e-4
    if digits >= 4:
        return 5e-4
    return 5e-3


def main():
    if not L2PATH.exists():
        print(f"🔴 缺 {L2PATH} — 先跑 L2")
        return 1
    L2 = json.loads(L2PATH.read_text(encoding="utf-8"))
    DER, INP = L2.get("_derived", {}), L2.get("_inputs", {})

    hdr("§0 L2 權威值（期望值唯一來源）")
    print(f"  _derived keys = {len(DER)}，_inputs keys = {len(INP)}")

    hdr("§1 逐 claim 核對")
    cache = {}
    for c in CLAIMS:
        doc, key, label = c["doc"], c["key"], c["label"]
        path = ROOT / doc
        if not path.exists():
            chk(f"{doc} 存在", False)
            continue
        if doc not in cache:
            cache[doc] = path.read_text(encoding="utf-8", errors="replace")
        txt = cache[doc]

        # 期望值
        src = DER if key.startswith("D:") else INP
        k = key[2:]
        if k not in src:
            chk(f"{label} | L2 缺 key {key}", False)
            continue
        try:
            exp = float(src[k])
        except (TypeError, ValueError):
            chk(f"{label} | L2 值非數值", False)
            continue

        # 抽取窗口
        if "anchor" in c:
            a = txt.find(c["anchor"])
            if a < 0:
                chk(f"{label} | 錨點 '{c['anchor']}' 未見於 {doc}", False)
                continue
            span = c.get("span", 70)
            window = txt[max(0, a - 20): a + span]
        else:
            window = txt

        # 抽所有數值 token
        toks = re.findall(r'\d+(?:\.\d+)?(?:[eE][+-]?\d+)?', window)
        best = None
        for t in toks:
            v = abs(float(t))
            e = abs(exp)
            if c.get("pct"):
                # pct 模式：絕對差 ≤ 半個最末有效位（文檔寫 0.16% 對 L2 0.16375%）
                decs = len(t.split('.')[1]) if '.' in t else 0
                half_ulp = 0.5 * (10 ** -decs) if decs else 0.5
                rel = abs(v - e)
                if rel <= half_ulp:
                    best = (t, rel)
                    break
            else:
                rel = abs(v - e) / e if e > 0 else abs(v)
                if rel <= tol_for(t):
                    best = (t, rel)
                    break
        if best:
            chk(label, True, f"{doc}: '{best[0]}' (Δ={best[1]:.2e})")
        else:
            shown = toks[:8]
            chk(label, False, f"期望 {exp:.10g}；窗內數值={shown}")

    hdr("§2 負控制（期望值 +5% 必須 FAIL）")
    neg_fail = 0
    for c in CLAIMS[:6]:
        doc, key = c["doc"], c["key"]
        path = ROOT / doc
        if not path.exists():
            continue
        txt = cache.get(doc) or path.read_text(encoding="utf-8", errors="replace")
        src = DER if key.startswith("D:") else INP
        exp = float(src[key[2:]]) * 1.05
        if "anchor" in c:
            a = txt.find(c["anchor"])
            if a < 0:
                continue
            window = txt[max(0, a - 20): a + c.get("span", 70)]
        else:
            window = txt
        toks = re.findall(r'\d+(?:\.\d+)?(?:[eE][+-]?\d+)?', window)
        hit = any(abs(abs(float(t)) - abs(exp)) / abs(exp) <= tol_for(t) for t in toks)
        if not hit:
            neg_fail += 1
    chk(f"負控制 {neg_fail}/6 正確 FAIL", neg_fail == 6, f"{neg_fail}/6")

    hdr("§3 匯總")
    nchk = len([k for k in RES if not k.startswith("_")])
    _pas = nchk - NFAIL
    print(f"檢查項 = {nchk}，FAIL = {NFAIL}")
    print(f"{_pas}/{nchk} PASS（L3）")
    LOG.append(f"{_pas}/{nchk} PASS（L3）")

    RES["_summary"] = {"checks": nchk, "fail": NFAIL, "claims": len(CLAIMS)}
    RES["pass"] = nchk - NFAIL
    RES["fail"] = NFAIL
    (DATA / "l3_doc_crosscheck.json").write_text(
        json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_l3.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / 'l3_doc_crosscheck.json'}\n寫出: {DATA / 'run_l3.log'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())