#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
L3 — 文檔交叉核（O171；idcm-audit-verify §2.4）
================================================================================
鐵律
  R1 唯讀：對 doc 只 open 讀，零寫入（只寫 data/ 下兩個輸出）。
  R2 期望值只可來自 L2（_derived[key]）；禁抄 docs 內數字。
  R3 容差依文檔有效位（≥6 位 → 1e−4；≥4 位 → 5e−4；其餘 → 5e−3）。
  R4 負值以絕對值比。
  R5 容差要仍分辨得出真錯。
  R6 細整數 claim 必須帶 anchor（±span 窗口）。
輸出
  data/l3_doc_crosscheck.json ＋ data/run_l3.log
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

# ============================================================================
# ① CLAIMS —— (doc, L2 key, 標籤[, anchor])   覆蓋 docs/01–33 全部
#    細整數一律帶 anchor（R6）；高精度數值用全 doc 掃描。
# ============================================================================
CLAIMS = [
    # ---- docs/03: 主結果表 ----
    {"doc": "docs/03_verification_and_open_items.md", "key": "rworld", "label": "R_world"},
    {"doc": "docs/03_verification_and_open_items.md", "key": "r_s_pred", "label": "r_s"},
    {"doc": "docs/03_verification_and_open_items.md", "key": "r_star_pred", "label": "r*"},
    {"doc": "docs/03_verification_and_open_items.md", "key": "c_pred_kms", "label": "c_pred"},
    {"doc": "docs/03_verification_and_open_items.md", "key": "sig_gamma_all", "label": "Σγ=178", "anchor": "Σγ"},
    # ---- docs/12, 16, 17: ε 雙重性 ----
    {"doc": "docs/12_r7_33_34_discrimination.md", "key": "eps_phi", "label": "ε_φ"},
    {"doc": "docs/16_r7_as_amplitude_anchor.md", "key": "eps_phi", "label": "ε_φ"},
    {"doc": "docs/16_r7_as_amplitude_anchor.md", "key": "eps_ring", "label": "ε_ring"},
    {"doc": "docs/17_r7_epsilon_disambiguation.md", "key": "eps_phi", "label": "ε_φ"},
    {"doc": "docs/17_r7_epsilon_disambiguation.md", "key": "eps_ring", "label": "ε_ring"},
    {"doc": "docs/17_r7_epsilon_disambiguation.md", "key": "eps_sep", "label": "分離比"},
    {"doc": "docs/17_r7_epsilon_disambiguation.md", "key": "coldspot_uK", "label": "冷斑預言"},
    {"doc": "docs/17_r7_epsilon_disambiguation.md", "key": "A_p1", "label": "A(p₁)"},
    # ---- 冷斑 ----
    {"doc": "docs/21_q3_real_planck_amplitude.md", "key": "coldspot_uK", "label": "冷斑"},
    {"doc": "docs/23_r7_anchor_chain_retraction.md", "key": "coldspot_uK", "label": "冷斑"},
    {"doc": "docs/23_r7_anchor_chain_retraction.md", "key": "eps_phi", "label": "ε_φ"},
    {"doc": "docs/28_o202_handoff_verification.md", "key": "coldspot_uK", "label": "冷斑"},
    # ---- 距離鏈 ----
    {"doc": "docs/22_channel_split_matrix.md", "key": "r_s_pred", "label": "r_s"},
    {"doc": "docs/22_channel_split_matrix.md", "key": "r_d_pred", "label": "r_d"},
    {"doc": "docs/24_remaining_difficulty_audit.md", "key": "d421", "label": "421 結構頻帶", "anchor": "結構頻帶"},
    {"doc": "docs/25_channel_assignment_law.md", "key": "r_d_pred", "label": "r_d"},
    {"doc": "docs/25_channel_assignment_law.md", "key": "r_star_pred", "label": "r*"},
    {"doc": "docs/25_channel_assignment_law.md", "key": "chain_prod", "label": "鏈乘積"},
    {"doc": "docs/25_channel_assignment_law.md", "key": "chain_closed", "label": "825/842"},
    {"doc": "docs/26_channel_selection_rule.md", "key": "r_s_pred", "label": "r_s"},
    {"doc": "docs/26_channel_selection_rule.md", "key": "r_d_pred", "label": "r_d"},
    {"doc": "docs/27_planck_reference_and_code_audit.md", "key": "r_s_pred", "label": "r_s"},
    {"doc": "docs/29_rworld_decomposition.md", "key": "rworld", "label": "R_world"},
    {"doc": "docs/29_rworld_decomposition.md", "key": "r_s_pred", "label": "r_s"},
    {"doc": "docs/29_rworld_decomposition.md", "key": "c_pred_kms", "label": "c_pred"},
    {"doc": "docs/30_epsilon_support_law.md", "key": "rworld", "label": "R_world"},
    {"doc": "docs/30_epsilon_support_law.md", "key": "r_d_pred", "label": "r_d"},
    {"doc": "docs/30_epsilon_support_law.md", "key": "r_star_pred", "label": "r*"},
    {"doc": "docs/31_fenzipai_chain.md", "key": "r_s_pred", "label": "r_s"},
    {"doc": "docs/31_fenzipai_chain.md", "key": "r_star_pred", "label": "r*"},
    {"doc": "docs/32_chain_order_and_l7_generator.md", "key": "d421", "label": "420/421", "anchor": "420/421"},
    # ---- 其餘文檔：錨定整數 claim（R6）----
    {"doc": "docs/01_partition_share_theorem.md", "key": "d45", "label": "45=N_d+1", "anchor": "邊界截斷比"},
    {"doc": "docs/02_a5_group_action_and_88site.md", "key": "d420", "label": "420=|A₅|L₄", "anchor": "群階進入sector計數"},
    {"doc": "docs/04_r1_sector_selection_law.md", "key": "d421", "label": "421=14²+15²", "anchor": "14²+15²"},
    {"doc": "docs/05_r2_layer_origin.md", "key": "L4_v", "label": "L₄=7", "anchor": "層數"},
    {"doc": "docs/06_r3_grid_identity_collapse.md", "key": "L7_sq", "label": "L₇²=841", "anchor": "(29^2+1)/2"},
    {"doc": "docs/07_r4_89_90_demotion.md", "key": "d421", "label": "421", "anchor": "唯一命中"},
    {"doc": "docs/09_r1b_rung_law.md", "key": "sig_odd", "label": "88", "anchor": "R=88/8"},
    {"doc": "docs/10_r8_type_dichotomy.md", "key": "d420", "label": "420=(L₇²−1)/2", "anchor": "841-1"},
    {"doc": "docs/11_r6_sector90_membership.md", "key": "sig_even", "label": "Σγ_even=90", "anchor": "sector90"},
    {"doc": "docs/13_r1b_exponent_derived.md", "key": "sig_odd", "label": "88=2N_d", "anchor": "鏈週期"},
    {"doc": "docs/14_r8_operator_gaussian_norm.md", "key": "d421", "label": "421=N(z)", "anchor": "421唔係特徵標值"},
    {"doc": "docs/15_hierarchy_law_derived.md", "key": "d420", "label": "420=全積", "anchor": "全積**=群階"},
    {"doc": "docs/18_r7_trichotomy_normalization.md", "key": "d34", "label": "d=34", "anchor": "d=34", "span": 40},
    {"doc": "docs/19_surface_type_pythagorean.md", "key": "d55", "label": "55=5R", "anchor": "5R=F₁₀"},
    {"doc": "docs/20_r6_identifiability_barrier.md", "key": "sig_even", "label": "Σγ_even=90", "anchor": "even"},
    {"doc": "docs/08_r5_vacuum_uniqueness_theorem.md", "key": "sig_odd", "label": "88-site", "anchor": "88-site鏈"},
    {"doc": "docs/33_anchor_generation.md", "key": "L7_v", "label": "L₇=29", "anchor": "√841"},
    {"doc": "docs/34_audit_verify_round.md", "key": "r_s_pred", "label": "r_s（審計輪）"},
    {"doc": "docs/34_audit_verify_round.md", "key": "r_star_pred", "label": "r*（審計輪）"},
    {"doc": "docs/35_assignment_first_principle.md", "key": "r_s_pred", "label": "r_s 半格"},
    {"doc": "docs/36_open_problems_inventory.md", "key": "sig_odd", "label": "44/45 → 88", "anchor": "90×44/45"},
    {"doc": "docs/37_oa_attack.md", "key": "d421", "label": "L₇² orbit = 421", "anchor": "(841+1)/2"},
    {"doc": "docs/38_chain_spectrum_derivation.md", "key": "sig_gamma_all", "label": "Σγ=178", "anchor": "Σγ = 178"},
    {"doc": "docs/39_incoming_handoff_processing.md", "key": "sig_gamma_all", "label": "Σγ=178（handoff）", "anchor": "Σ=178"}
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
    hdr("§0 讀 L2（期望值唯一來源）")
    if not L2PATH.exists():
        print(f"✗ 缺 {L2PATH} —— 先跑 scripts/l2_independent_verify.py")
        return 2
    l2 = json.loads(L2PATH.read_text(encoding="utf-8"))
    der = l2.get("_derived", {})
    chk("E1 L2 有 _derived 且非空", bool(der), f"keys = {len(der)}")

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
        _txt = cache[doc]
        if c.get("anchor"):
            _txt = window_around(cache[doc], c["anchor"], c.get("span", 70))
            if not _txt:
                chk(f"C.{doc.split('/')[-1][:16]}.{label}", False, f"✗ 錨點「{c['anchor']}」不存在")
                continue
        _tol = c.get("tol")
        if _tol is None and key in ("r_s_pred", "r_d_pred", "r_star_pred", "rworld"):
            _tol = 1e-5          # ★ 鏈參數收緊：0.0012% 混鏈必須被捉
        ok, got, rel = match(tokens(_txt), exp, _tol)
        if ok:
            by_doc[doc][0] += 1
        chk(f"C.{doc.split('/')[-1][:16]}.{label}", ok,
            f"L2 {exp:.6g} ↔ 文檔 {got:.6g}（rel {rel:.1e}）" if ok
            else f"✗ L2 {exp:.6g}，文檔最近 {got if got is None else format(got, '.6g')}")

    hdr("§2 逐檔命中率")
    for d, (h, t) in sorted(by_doc.items()):
        print(f"    {d:48s} {h}/{t}")
        chk(f"F.{d.split('/')[-1][:18]} 全命中（{h}/{t}）", h == t)

    hdr("§3 全 33 文檔存在性 + 完整性（結構閘）")
    docs = sorted((ROOT / "docs").glob("*.md"))
    chk("D0 docs 檔數 = 39", len(docs) == 39, f"({len(docs)})")
    nums = [int(d.name[:2]) for d in docs]
    chk("D1 docs 編號 01–39 連續無缺", nums == list(range(1, 40)), f"{nums}")
    for d in docs:
        t = d.read_text(encoding="utf-8")
        chk(f"D.{d.name[:2]} 非空且含 O171", len(t) > 800 and "O171" in t, f"({len(t)} chars)")

    hdr("§4 負控制（R5：期望值 +1% 必須 FAIL）")
    ctrl = [c for c in CLAIMS if "anchor" not in c][:3]
    for c in ctrl:
        p = ROOT / c["doc"]
        txt = p.read_text(encoding="utf-8")
        exp = der[c["key"]]["float"]
        ok_false, got, _ = match(tokens(txt), exp * 1.01, 1e-4)
        chk(f"N.{c['label']} +1% 必須 FAIL", not ok_false,
            f"最近 {got:.6g}" if ok_false else "正確 FAIL")

    hdr("§5 匯總")
    n = len([k for k in RES if not k.startswith("_")])
    print(f"檢查項 = {n}，FAIL = {NFAIL}")
    RES["_summary"] = {"checks": n, "fail": NFAIL,
                       "by_doc": {k: v for k, v in by_doc.items()}}

    (DATA / "l3_doc_crosscheck.json").write_text(
        json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_l3.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / 'l3_doc_crosscheck.json'}\n寫出: {DATA / 'run_l3.log'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())