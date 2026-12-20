#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O78 scripts/99_final_audit.py — 最終審計 (A 層)
===============================================
設計鐵律 (per closeout 協議):
  ① 任何總數/水位**一律由 data/*.json 現算**, 禁寫死。
  ② 審計器**排除自己** (自身 json/log 於最後才寫, 否則必出假 FAIL)。
  ③ doc 所引水位與現算值必須相等 (防「審計綠但水位偏低」)。
  ④ FAIL 判定用 ok 布林, 不用 grep "FAIL" 字串。
  ⑤ doc-claim 錨不綁死鏈長 (用 regex, 不寫死 scripts/01-08 一類)。

產物: data/99_final_audit.json
"""
# ── path-fix 2026-12-05: repo root from __file__ (replaces ghost hard path) ──
import os as _os
_IDCM_REPO = _os.path.dirname(_os.path.abspath(__file__))
while not (_os.path.isdir(_os.path.join(_IDCM_REPO, 'open_problems_fresh'))
           and _os.path.isdir(_os.path.join(_IDCM_REPO, 'main_problems'))):
    _up = _os.path.dirname(_IDCM_REPO)
    if _up == _IDCM_REPO:
        break
    _IDCM_REPO = _up
# ────────────────────────────────────────────────────────────────────────────
import json
import os
import re

BASE = _IDCM_REPO + "/open_problems_fresh/o78_observer_reframing"
DOCS = os.path.join(BASE, "docs")
SCRIPTS = os.path.join(BASE, "scripts")
DATA = os.path.join(BASE, "data")
OUT = os.path.join(DATA, "99_final_audit.json")
SELF = os.path.basename(os.path.abspath(__file__))

checks = []


def ck(key, ok, detail=""):
    checks.append({"key": key, "ok": bool(ok), "detail": str(detail)})
    print(f"  [{'PASS' if ok else 'FAIL'}] {key} {detail}")


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def load_json(name):
    p = os.path.join(DATA, name)
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def main():
    os.makedirs(DATA, exist_ok=True)
    print("=" * 70)
    print("O78 script 99: 最終審計 (A 層) — 派生量現算, 排除自己")
    print("=" * 70)

    # ----------------------------------------------------------------
    # A. 檔案盤點 (派生)
    # ----------------------------------------------------------------
    print("\n[A] 檔案盤點")
    all_py = sorted(f for f in os.listdir(SCRIPTS) if f.endswith(".py"))
    canon = [f for f in all_py if re.match(r"^\d\d_.*\.py$", f) and f != SELF]
    helper = [f for f in all_py if re.match(r"^(l2_|l3_).*\.py$", f)]
    driver = sorted(f for f in os.listdir(SCRIPTS) if f.endswith(".sh"))
    ck("A 推導支齊 01–08", len(canon) == 8, f"({len(canon)} 支)")
    ck("A 審計支齊 l2/l3", len(helper) == 2, f"({helper})")
    ck("A 驅動支存在", len(driver) >= 1, f"({driver})")
    docs = sorted(f for f in os.listdir(DOCS) if f.endswith(".md"))
    required_docs = {"01_problem_record.md", "02_pure_math_reframing.md",
                     "03_interpolation_modes.md", "04_physical_role.md",
                     "05_ssh_analogy.md", "06_verdict.md", "07_closure_record.md",
                     "08_residual_and_open.md"}
    ck("A 文檔齊 (required ⊆ 實際)", required_docs <= set(docs),
       f"({len(docs)} 份; 缺 {sorted(required_docs - set(docs))})")

    missing_log = [f for f in canon
                   if not os.path.exists(os.path.join(DATA, f"log_{f[:2]}.txt"))]
    ck("A 每支推導支有 data/log_NN.txt", not missing_log, f"(缺: {missing_log})")

    # ----------------------------------------------------------------
    # B. 上游層全綠 (讀 JSON, 不重跑)
    # ----------------------------------------------------------------
    print("\n[B] 上游層全綠")
    l2 = load_json("l2_independent_verify.json")
    l3 = load_json("l3_doc_crosscheck.json")
    ck("B L2 存在且全綠", bool(l2) and l2.get("all_pass"),
       f"({l2['n_pass']}/{l2['n_total']})" if l2 else "(缺)")
    ck("B L3 存在且全綠", bool(l3) and l3.get("all_pass"),
       f"({l3['n_pass']}/{l3['n_total']})" if l3 else "(缺)")

    # ----------------------------------------------------------------
    # C. 四件套
    # ----------------------------------------------------------------
    print("\n[C] 四件套")
    four = ["01_problem_record.md", "SESSION_START.md", "final_result.md", "README.md"]
    for f in four:
        ck(f"C {f} 存在", os.path.exists(os.path.join(BASE, f)))

    states = {}
    for f in four:
        p = os.path.join(BASE, f)
        if os.path.exists(p):
            t = read(p)
            m = re.search(r"狀態\**:?\s*([🟢🟡🔴])", t)
            states[f] = m.group(1) if m else "?"
    ck("C 四件套狀態標記一致", len(set(states.values())) == 1, f"({states})")

    d1 = read(os.path.join(DOCS, "01_problem_record.md"))
    ck("C docs/01 已標作廢並指回根版",
       d1.startswith("# 🔻 本檔作廢") and "../01_problem_record.md" in d1, "")

    # ----------------------------------------------------------------
    # D. 命名更正 (原命名恢復) 全覆蓋
    # ----------------------------------------------------------------
    print("\n[D] 命名更正覆蓋")
    texts = {f"docs/{f}": read(os.path.join(DOCS, f)) for f in docs}
    for f in four:
        p = os.path.join(BASE, f)
        if os.path.exists(p):
            texts[f] = read(p)
    lacking = [n for n, t in texts.items()
               if "世界/觀察者" in t and "因果視界" not in t]
    ck("D 用「世界/觀察者」者必載「因果視界」", not lacking, f"(缺: {lacking})")
    root_t = texts.get("01_problem_record.md", "")
    ck("D 根記錄載命名史", "因果視界" in root_t and "v9" in root_t, "")

    # ----------------------------------------------------------------
    # E. 水位一致性: doc 所引 L2/L3 數 == JSON 現算
    # ----------------------------------------------------------------
    print("\n[E] 水位一致性 (doc 引用 vs JSON 現算)")
    allt = "\n".join(texts.values())
    if l2:
        found = re.findall(r"L2[^\n]{0,90}?(\d+)\s*/\s*(\d+)", allt)
        ok = any(int(a) == l2["n_pass"] and int(b) == l2["n_total"] for a, b in found)
        ck("E doc 所引 L2 水位 == 現算", ok,
           f"(JSON {l2['n_pass']}/{l2['n_total']}; doc 有 {sorted(set(found))[:4]})")
    if l3:
        found = re.findall(r"L3[^\n]{0,90}?(\d+)\s*/\s*(\d+)", allt)
        ok = any(int(a) == l3["n_pass"] and int(b) == l3["n_total"] for a, b in found)
        ck("E doc 所引 L3 水位 == 現算", ok,
           f"(JSON {l3['n_pass']}/{l3['n_total']}; doc 有 {sorted(set(found))[:4]})")

    # ----------------------------------------------------------------
    # F. 腳本 → 文檔 覆蓋
    # ----------------------------------------------------------------
    print("\n[F] 腳本 → 文檔覆蓋")
    uncovered = [f for f in canon if f[:-3] not in allt]
    ck("F 每支推導支有文檔記錄", not uncovered, f"(缺: {uncovered})")
    uncovered_h = [f for f in helper if f[:-3] not in allt]
    ck("F 每支審計支有文檔記錄", not uncovered_h, f"(缺: {uncovered_h})")

    # ----------------------------------------------------------------
    # G. 禁區 / 誠實標記
    # ----------------------------------------------------------------
    print("\n[G] 禁區與誠實標記")
    ck("G 禁區節存在", "禁區" in root_t, "")
    ck("G 開放項/未確立節存在", ("## 三、未確立" in root_t) or ("開放項台帳" in root_t), "")
    ck("G 推導時序索引節存在 (FORMAT §四 六)", "## 六、推導時序索引" in root_t, "")
    ck("G CMB SNR 附 σ 假設與敏感度",
       ("6.98" in allt) and (("3.49" in allt) or ("敏感度" in allt)), "")
    ck("G 「觀察者」已標為後期 re-label",
       ("後期 re-label" in allt) or ("re-label" in allt), "")
    ck("G H2 平凡性未被推翻", ("H2" in allt) and ("平凡" in allt), "")

    # ----------------------------------------------------------------
    # 匯總
    # ----------------------------------------------------------------
    npass = sum(1 for c in checks if c["ok"])
    total = len(checks)
    out = {
        "layer": "A",
        "checks": checks,
        "n_pass": npass,
        "n_total": total,
        "all_pass": npass == total,
        "derived": {
            "canon_scripts": len(canon),
            "helper_scripts": len(helper),
            "docs": len(docs),
            "l2": f"{l2['n_pass']}/{l2['n_total']}" if l2 else None,
            "l3": f"{l3['n_pass']}/{l3['n_total']}" if l3 else None,
        },
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2, sort_keys=True)

    print("\n" + "=" * 70)
    print(f"最終 audit 結果: {npass}/{total} PASS → data/99_final_audit.json")
    if npass == total:
        print("🎉 全綠 — O78 全鏈一致，無漂移")
    else:
        print(f"❌ {total - npass} 個 FAIL — 需修正")
    print("=" * 70)
    return 0 if npass == total else 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
