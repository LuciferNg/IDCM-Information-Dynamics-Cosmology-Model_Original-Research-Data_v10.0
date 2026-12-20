#!/usr/bin/env python3
"""
O74 L3 — 文檔核對 (doc crosscheck, 唯讀)
==========================================
硬規則 (skill §2):
  · 期望值**只可來自 L2** (`data/l2_independent_verify.json` 之 `derived`)
  · **禁**抄 docs 內數字 (等於自我確認)
  · 唔准改任何 doc

anchor 設計守則 (skill §2.7.10):
  · 取單一 code span 內部或純散文片段, 唔橫跨 ** / `
  · anchor 尾段避開數字本身 (數字交由 window 抽)
  · 抽取器: 科學記數優先 → XeN → 純浮點, 取**最左起點**

輸出: data/l3_doc_crosscheck.json
"""
import json
import os
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"

# ---------------------------------------------------------------------------
# 期望值: 只由 L2 讀
# ---------------------------------------------------------------------------
with open(DATA / "l2_independent_verify.json", encoding="utf-8") as f:
    L2 = json.load(f)
D = L2["derived"]

# ---------------------------------------------------------------------------
# CLAIMS: (doc, anchor, l2_key, mode, tol)
#   mode: "num" 數值 | "str" 逐字 | "int" 整數
# ---------------------------------------------------------------------------
CLAIMS = [
    ("final_result.md", "θ_site = 2π/88 = π/44 = ", "theta_site_rad", "num", 1e-4),
    ("final_result.md", "λ_sync = 2πR_world/88 = ", "lam_sync_Mpc", "num", 1e-4),
    ("final_result.md", "ω_cmb = ω_ring(1−π/44) = ", "omega_cmb_derived", "num", 1e-4),
    ("final_result.md", "67.4070861199（dev ", "omega_cmb_dev_pct", "num", 5e-3),
    ("final_result.md", "ω_ring(1−1/88) = ", "omega_cmb_wrong", "num", 1e-4),
    ("final_result.md", "71.7651136364（dev ", "omega_cmb_wrong_dev_pct", "num", 5e-3),
    ("final_result.md", "r_s = λ_sync/2 = ", "r_s_Mpc", "num", 1e-4),
    ("final_result.md", "A = 1/(2π)（格林歸一化）｜ B = 2π（環上測度）｜ A×B = ", "A_times_B", "num", 1e-4),
    ("final_result.md", "= (2B·N_gen/L₄)R = ", "D_A_Mpc", "num", 1e-4),
    ("final_result.md", "= 7/48 = ", "ratio_theta_star_over_site", "num", 1e-4),
    ("README.md", "ω_cmb = ω_ring(1−π/44) = ", "omega_cmb_derived", "num", 1e-4),
    ("README.md", "λ_sync = ", "lam_sync_Mpc", "num", 1e-4),
    ("README.md", "r_s = ", "r_s_Mpc", "num", 1e-4),
    ("README.md", "D_A = 24R/7 = ", "D_A_Mpc", "num", 1e-4),
    ("README.md", "θ* = π·L₄/(4·B·N_gen·N_d) = ", "theta_star_rad", "num", 1e-4),
    ("docs/03_audit_findings.md", "E_rand = N_expr / N_distinct = 2465 / 848 = ", "E_rand_per_value", "num", 5e-3),
    ("docs/03_audit_findings.md", "多重數(48) = ", "mult_48", "int", 0),
    ("docs/03_audit_findings.md", "θ* | ", "theta_star_rad", "num", 1e-4),
    ("docs/03_audit_findings.md", "θ_site | ", "theta_site_rad", "num", 1e-4),
    ("docs/03_audit_findings.md", "| D_A | ", "D_A_Mpc", "num", 1e-3),
    ("docs/01_problem_record.md", "ω_cmb = ω_ring(1−π/44) = ", "omega_cmb_derived", "num", 1e-4),
    ("docs/01_problem_record.md", "67.40708612`（dev ", "omega_cmb_dev_pct", "num", 5e-3),
    ("SESSION_START.md", "｜ L2 ", "n_ident", "int", 0),
]

# ---------------------------------------------------------------------------
# 數字抽取器: 科學記數 → XeN → 純浮點, 取最左起點 (同起點科學記數優先)
# ---------------------------------------------------------------------------
SUPERSCRIPT = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
PAT_SCI = re.compile(r"([-+]?\d+(?:\.\d+)?)\s*[×x]\s*10\s*\^?\s*([-+]?\d+)")
PAT_ENOT = re.compile(r"([-+]?\d+(?:\.\d+)?)\s*[eE]\s*([-+]?\d+)")
PAT_PLAIN = re.compile(r"[-+]?\d+(?:\.\d+)?")


def extract_number(win):
    """回傳 (value, matched_text) 或 (None, None)"""
    win = win.translate(SUPERSCRIPT)
    best = None      # (start, prio, value, text)
    m = PAT_SCI.search(win)
    if m:
        best = (m.start(), 0, float(m.group(1)) * (10 ** int(m.group(2))), m.group(0))
    m = PAT_ENOT.search(win)
    if m:
        cand = (m.start(), 1, float(m.group(1)) * (10 ** int(m.group(2))), m.group(0))
        if best is None or cand[:2] < best[:2]:
            best = cand
    m = PAT_PLAIN.search(win)
    if m:
        try:
            cand = (m.start(), 2, float(m.group(0)), m.group(0))
            if best is None or cand[:2] < best[:2]:
                best = cand
        except ValueError:
            pass
    if best is None:
        return None, None
    return best[2], best[3]


def rel_tol_ok(got, want, tol):
    if want == 0:
        return abs(got) <= max(tol, 1e-12)
    return abs(got - want) / abs(want) <= tol


# ---------------------------------------------------------------------------
# 執行
# ---------------------------------------------------------------------------
results = []
npass = 0
print("=" * 78)
print("O74 L3 — 文檔核對 (期望值只來自 L2)")
print("=" * 78)

by_doc = {}
for doc, anchor, key, mode, tol in CLAIMS:
    path = BASE / doc
    rec = {"doc": doc, "anchor": anchor, "l2_key": key, "mode": mode, "tol": tol}
    if not path.exists():
        rec.update(ok=False, reason="doc 不存在")
        results.append(rec)
        print(f"  [FAIL] {doc}: 檔案不存在")
        continue
    txt = path.read_text(encoding="utf-8")
    idx = txt.find(anchor)
    if idx < 0:
        rec.update(ok=False, reason="anchor 未命中")
        results.append(rec)
        print(f"  [FAIL] {doc}: anchor 未命中 → {anchor!r}")
        continue
    want = D[key] if key in D else L2.get(key)
    rec["expected"] = want
    if want is None:
        rec.update(ok=False, reason=f"L2 無 key {key}")
        results.append(rec)
        print(f"  [FAIL] {doc}: L2 無 key {key}")
        continue

    if mode == "int":
        win = txt[idx + len(anchor): idx + len(anchor) + 40]
        m = re.match(r"\s*(\d+)", win)
        got = int(m.group(1)) if m else None
        rec["got"] = got
        ok = got == int(want)
        rec.update(ok=ok, reason="" if ok else f"{got} != {want}")
    elif mode == "str":
        win = txt[idx + len(anchor): idx + len(anchor) + 80]
        got = win.split("\n")[0].strip()
        rec["got"] = got
        ok = got.startswith(str(want))
        rec.update(ok=ok, reason="" if ok else f"{got!r} vs {want!r}")
    else:
        win = txt[idx + len(anchor): idx + len(anchor) + 120]
        got, raw = extract_number(win)
        rec["got"] = got
        rec["raw"] = raw
        if got is None:
            rec.update(ok=False, reason="anchor 後無數值")
            ok = False
        else:
            ok = rel_tol_ok(got, float(want), tol)
            rec["rel"] = abs(got - float(want)) / abs(float(want)) if float(want) else None
            rec.update(ok=ok, reason="" if ok else f"{got} vs {want} (tol {tol})")
    npass += 1 if rec.get("ok") else 0
    results.append(rec)
    print(f"  [{'PASS' if rec.get('ok') else 'FAIL'}] {doc} · {anchor!r} → got={rec.get('got')} want={want} {rec.get('reason','')}")
    by_doc[doc] = by_doc.get(doc, 0) + (1 if rec.get("ok") else 0)

n = len(CLAIMS)
out = {
    "claims": results,
    "n_pass": npass,
    "n_total": n,
    "per_doc": by_doc,
    "expected_source": "data/l2_independent_verify.json::derived ONLY",
}
os.makedirs(DATA, exist_ok=True)
with open(DATA / "l3_doc_crosscheck.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2, default=str)
print(f"\n  寫出: {DATA / 'l3_doc_crosscheck.json'}")
print(f"\n判：L3 文檔核對 ⟹ {npass}/{n} PASS")
