#!/usr/bin/env python3
"""
O62 L3 — 文檔交叉核對（READ-ONLY DOC AUDIT）
==============================================
硬規則 (idcm-audit-verify §2):
  1. 唯讀：唔准改任何 doc
  2. 期望值只可來自 L2 的 derived（禁抄 docs 內數字 = 自我確認）
  3. anchor 尾段避開數字本身（數字交由 span 窗口抽, §2.7.10）
  4. anchor 唔可以跨 markdown 強調／行內碼定界符

CLAIMS 格式: (doc, anchor, l2key, mode)
  mode = "after"  : anchor 之後 span 窗口內第一個數
  mode = "before" : anchor 之前 span 窗口內最後一個數
"""
import sys, os, json, re

HERE = os.path.dirname(os.path.abspath(__file__))
O62 = os.path.join(HERE, "..")
DATA = os.path.join(O62, "data")

print("=" * 72)
print("O62 L3 文檔交叉核對（唯讀）")
print("=" * 72)

with open(os.path.join(DATA, "l2_independent_verify.json")) as f:
    L2 = json.load(f)
D = L2["derived"]
print(f"L2 keys: {len(D)}; IDENT {L2['n_ident_pass']}/{L2['n_ident']}")

SUPER = "⁰¹²³⁴⁵⁶⁷⁸⁹"
def _norm(s):
    t = {ord(c): str(i) for i, c in enumerate(SUPER)}
    t[ord("⁻")] = "-"
    return s.translate(t)

PATS = [
    (r"(-?\d+(?:\.\d+)?)\s*[×x]\s*10\s*\^?\s*(-?[0-9]+)", "sci"),
    (r"(-?\d+(?:\.\d+)?)[eE]([-+]?\d+)", "e"),
    (r"(-?\d+\.\d+)", "f"),
    (r"(-?\d+)(?![\d.])", "i"),
]

def _all_nums(seg):
    """回 [(pos, value)] — 三種寫法全部抽, 由 caller 按最左位置揀"""
    seg = _norm(seg)
    hits = []
    for pat, kind in PATS:
        for m in re.finditer(pat, seg):
            try:
                if kind == "sci":
                    v = float(m.group(1)) * (10.0 ** int(m.group(2)))
                elif kind == "e":
                    v = float(m.group(1)) * (10.0 ** int(m.group(2)))
                else:
                    v = float(m.group(1))
                hits.append((m.start(), -len(m.group(0)), v))
            except (ValueError, IndexError):
                continue
    # 同一位置保留最長匹配 (避免 "1.234e5" 又被 f 型切成 1.234)
    hits.sort(key=lambda t: (t[0], t[1]))
    out, seen = [], set()
    for pos, neglen, v in hits:
        if pos in seen:
            continue
        seen.add(pos)
        out.append((pos, v))
    return out

def _first_num(seg):
    h = _all_nums(seg)
    return h[0][1] if h else None

def extract(text, anchor, mode="after", span=200):
    i = text.find(anchor)
    if i < 0:
        return None, f"anchor 未命中 {anchor!r}"
    if mode == "after":
        seg = text[i + len(anchor): i + len(anchor) + span]
        v = _first_num(seg)
        return (v, None) if v is not None else (None, f"after 無數值 {anchor!r}")
    else:
        seg = text[max(0, i - span): i]
        h = _all_nums(seg)
        if not h:
            return None, f"before 無數值 {anchor!r}"
        return h[-1][1], None

def close(got, want, rel=1e-3):
    if want == 0:
        return abs(got) <= rel
    return abs(got - want) / abs(want) <= rel

# ---------- CLAIMS ----------
CLAIMS = [
    # === docs/01 主閉合 ===
    ("docs/01_lambda_first_principles_closure.md", "V_Λ = F(γ) + 44 − F₈ − B =", "V_Lambda_float", "after"),
    ("docs/01_lambda_first_principles_closure.md", "F(γ) = (1/6) Σ κ_ijk γ_i γ_j γ_k =", "F_gamma_float", "after"),
    ("docs/01_lambda_first_principles_closure.md", "誤差 =", "dev_VLambda_pct", "after"),
    ("docs/01_lambda_first_principles_closure.md", "ρ 比 =", "rho_ratio_exp", "after"),
    # === docs/01 audit 段 ===
    ("docs/01_lambda_first_principles_closure.md", "κ 非零 =", "kappa_nnz", "after"),
    ("docs/01_lambda_first_principles_closure.md", "Σγ_odd =", "SumGamma_odd", "after"),
    ("docs/01_lambda_first_principles_closure.md", "Σγ_even =", "SumGamma_even", "after"),
    ("docs/01_lambda_first_principles_closure.md", "F(γ) − 264 =", "rem_float", "after"),
    # === docs/02 目標一 ===
    ("docs/02_target1_sr_cosimplex.md", "co-simplex triples (i≤j≤k)", "n_cosimplex", "before"),
    ("docs/02_target1_sr_cosimplex.md", "κ=0 +", "n_cosimplex_zero", "before"),
    ("docs/02_target1_sr_cosimplex.md", "κ≠0", "n_cosimplex_nonzero", "before"),
    # === docs/03 目標二 ===
    ("docs/03_target2_glsm_729.md", "Σ_int(Γ) = 42 − 4 − 2 =", "h11", "after"),
    ("docs/03_target2_glsm_729.md", "active 點 (star>0) +", "n_active37", "before"),
    # === docs/04 目標三 ===
    ("docs/04_target3_batyrev_45.md", "= N_d + B =", "Nd", "after"),
    ("docs/04_target3_batyrev_45.md", "div0 (center, point 0) κ_000 =", "kappa_000", "after"),
    ("docs/04_target3_batyrev_45.md", "(point 8) κ_888 =", "kappa_888", "after"),
    # === docs/05 九期 ===
    ("docs/05_phase9_four_projects.md", "M = Δ 點數 =", "M_points", "after"),
    ("docs/05_phase9_four_projects.md", "N = Δ* 點數 =", "N_points", "after"),
    # === docs/06 十期 ===
    ("docs/06_phase10_sr_closure.md", "triples (3-ary) =", "sr_raw", "after"),
    ("docs/06_phase10_sr_closure.md", "sage 484 raw =", "sr_unique", "after"),
    ("docs/06_phase10_sr_closure.md", "no_edge37 (", "no_edge37", "after"),
    # === docs/07 十一期 ===
    ("docs/07_phase11_glsm_closure.md", "= 2(4²) + 4 =", "h11", "before"),
    ("docs/07_phase11_glsm_closure.md", "  r = ", "glsm_r", "after"),
    ("docs/07_phase11_glsm_closure.md", "  N = ", "glsm_N", "after"),
    ("docs/07_phase11_glsm_closure.md", "kernel = N − rank =", "glsm_kernel", "after"),
    ("docs/07_phase11_glsm_closure.md", "★★★ 凍結 24 = N − kernel − 2B = 37 − 5 − 8 =", "frozen24", "after"),
    ("docs/07_phase11_glsm_closure.md", "= 10 real =", "glsm_vacdim", "after"),
    # === docs/08 十二期 ===
    ("docs/08_phase12_h11_first_principles.md", "= 2B + 1     =", "Ngen2_from_B", "after"),
    ("docs/08_phase12_h11_first_principles.md", "= 2B + 3     =", "L5_from_B", "after"),
    ("docs/08_phase12_h11_first_principles.md", "= B² + B + 1 =", "F8_repunit", "after"),
    ("docs/08_phase12_h11_first_principles.md", "= 4 × 11 =", "Nd_from_B_L5", "after"),
    ("docs/08_phase12_h11_first_principles.md", "h11 = N_d − 2B = 44−8", "h11_from_Nd_minus_2B", "after"),
    ("docs/08_phase12_h11_first_principles.md", "= N_d + Σγ = 44+90", "P_hat_rows", "after"),
    # === 四件套 ===
    ("01_problem_record.md", "V_Λ = F(γ) + 44 − F₈ − B =", "V_Lambda_float", "after"),
    ("01_problem_record.md", "F(γ)=", "F_gamma_float", "after"),
    ("SESSION_START.md", "V_Λ = F(γ) + 44 − F₈ − B =", "V_Lambda_float", "after"),
]

results, n_pass, n_tot = [], 0, 0
for doc, anchor, key, mode in CLAIMS:
    path = os.path.join(O62, doc)
    n_tot += 1
    if not os.path.exists(path):
        results.append({"doc": doc, "anchor": anchor, "key": key, "status": "DOC_MISSING"})
        print(f"  ❌ {doc} 缺檔")
        continue
    txt = open(path, encoding="utf-8").read()
    got, err = extract(txt, anchor, mode)
    exp = D.get(key)
    if got is None:
        results.append({"doc": doc, "anchor": anchor, "key": key, "status": "ANCHOR_FAIL", "detail": err})
        print(f"  ❌ {doc.split('/')[-1]:40s} {anchor[:32]:34s} ANCHOR_FAIL: {err}")
        continue
    if exp is None:
        results.append({"doc": doc, "anchor": anchor, "key": key, "status": "NO_L2_KEY", "got": got})
        print(f"  ❌ {doc.split('/')[-1]:40s} L2 無 key {key}")
        continue
    ok = close(got, float(exp))
    if ok:
        n_pass += 1
    rd = abs(got - float(exp)) / abs(float(exp)) if exp else abs(got)
    results.append({"doc": doc, "anchor": anchor, "key": key, "got": got, "want": float(exp),
                    "rel_dev": rd, "status": "PASS" if ok else "FAIL"})
    print(f"  {'✅' if ok else '❌'} {doc.split('/')[-1]:40s} {anchor[:30]:32s} got={got:<16.9g} L2={float(exp):<16.9g} rd={rd:.2e}")

# ---------- 覆蓋閘 ----------
print("\n[覆蓋]")
docsdir = os.path.join(O62, "docs")
disk = sorted(f for f in os.listdir(docsdir) if f.endswith(".md"))
claimed = sorted({r["doc"].split("/")[-1] for r in results if "/" in r["doc"]})
missing = [f for f in disk if f not in claimed]
extra = [c for c in claimed if c not in disk]
print(f"  docs = {len(disk)}; 有 claim = {len(claimed)}")
if missing:
    print(f"  ⚠️ 未納入 L3: {missing}")
if extra:
    print(f"  ❌ claim 指向唔存在 doc: {extra}")
cover_ok = not extra

out = {"test": "O62 L3 doc crosscheck", "n_claims": n_tot, "n_pass": n_pass,
       "n_fail": n_tot - n_pass, "docs_covered": len(claimed), "docs_on_disk": len(disk),
       "docs_missing_claim": missing, "coverage_ok": cover_ok, "results": results}
with open(os.path.join(DATA, "l3_doc_crosscheck.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print("\n" + "=" * 72)
print(f"L3: {n_pass}/{n_tot} PASS; 覆蓋 {len(claimed)}/{len(disk)} docs")
print("=" * 72)
if n_pass != n_tot or not cover_ok:
    sys.exit(1)
print("🎉 L3 完成")
