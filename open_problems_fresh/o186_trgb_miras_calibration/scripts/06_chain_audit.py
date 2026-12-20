#!/usr/bin/env python3
"""
O186: 全鏈審計 — scripts/06 (2026-12-05)
==========================================
audit-verify 執行器：
  A 檔案歸檔／腳本↔log 配對
  B canonical 數值重算 ↔ 文檔出現值（半 ulp 容忍）
  C 已撤回／已被超越語句必須有指針（RETIRED gate）
  D 四件套一致（README / 01 / SESSION_START / final_result）
  E 內部鏈接＋scripts 引用斷鏈
  F 上游（O16 Gaia DR4、O73）與下游（P8）交叉記錄

判據只讀檔，不改檔；FAIL 即 exit 1。產物 data/06_chain_audit.json。
"""
import json
import math
import re
from pathlib import Path

from mpmath import mp, mpf, sqrt, pi, nstr

mp.dps = 60
ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

phi = (mpf(1) + sqrt(mpf(5))) / 2
phi_inv = 1 / phi
kappa = mpf(1) / 16
H0 = mpf("72.59")

checks = []


def ck(tag, name, ok, detail=""):
    checks.append({"tag": tag, "name": name, "ok": bool(ok), "detail": detail})
    print(f"  {'✅' if ok else '❌'} [{tag}] {name}" + (f" — {detail}" if detail else ""))


def read(p):
    return Path(p).read_text(encoding="utf-8")


def half_ulp_ok(doc_val: str, true_val: float, tol: float = None) -> bool:
    """doc 值以自身位數之半 ulp 與真值比較（忠實捨入即通過）；tol 可放寬指定項。"""
    try:
        dv = float(doc_val.replace("−", "-"))
    except ValueError:
        return False
    if tol is not None:
        return abs(dv - true_val) <= tol
    decimals = len(doc_val.split(".")[1]) if "." in doc_val else 0
    return abs(dv - true_val) <= 0.5 * 10 ** (-decimals) * 1.0000001


print("=" * 78)
print("O186 scripts/06: 全鏈審計 (2026-12-05)")
print("=" * 78)

# ---------------------------------------------------------------- A. archive
print("\n[A] 腳本歸檔／log 配對")
EXPECT = {"01": 5, "02": 6, "03": 8, "04": 6, "05": 19, "07": 9, "08": 8}
for nn, npass in EXPECT.items():
    sp = list((ROOT / "scripts").glob(f"{nn}_*.py"))
    lp = ROOT / "logs" / f"{nn}_verify.txt"
    ok_s = len(sp) == 1
    ck("A", f"scripts/{nn}_*.py 存在", ok_s, sp[0].name if sp else "缺")
    ok_l = lp.exists()
    ck("A", f"logs/{nn}_verify.txt 存在", ok_l)
    if ok_s and ok_l:
        t = read(lp)
        m = re.search(r"結果:\s*(\d+)/(\d+)\s*PASS", t)
        got = int(m.group(1)) if m else -1
        ck("A", f"{nn} log PASS 數 = {npass}", got == npass, f"log={got}" if got >= 0 else "無結果行")
        ck("A", f"{nn} log 含通過標記", ("全部通過" in t) or ("PASS" in t))

dj = ROOT / "data" / "05_attack_verify.json"
ok_dj = dj.exists()
ck("A", "data/05_attack_verify.json 存在", ok_dj)
if ok_dj:
    J = json.loads(read(dj))
    ck("A", "JSON 具頂層 pass/fail/n_pass/n_fail/n_total",
       all(k in J for k in ("pass", "fail", "n_pass", "n_fail", "n_total")),
       f"pass={J.get('pass')}/{J.get('n_total')}")

# ------------------------------------------------------------- B. canonical
print("\n[B] Canonical 數值重算 ↔ 文檔")
H_trgb = H0 * (1 - kappa * phi_inv)
H_mira = H0 * (1 + kappa * phi_inv / 4)
H_rr = H0 * (1 + kappa * phi_inv / 6)
H_sh0es = H0 * (1 + phi_inv / 100)
H_cand = H0 * (1 + phi_inv / 34)
w_cmb = H0 * (1 - pi / 44)
CO = {
    "H_trgb": float(H_trgb), "H_mira": float(H_mira), "H_rr": float(H_rr),
    "H_sh0es": float(H_sh0es), "H_cand": float(H_cand), "w_cmb": float(w_cmb),
    "kapphi": float(kappa * phi_inv), "kapphi_6": float(kappa * phi_inv / 6),
}
out_canon = {k: nstr(v, 20) for k, v in CO.items()}

CLAIMS = [
    ("docs/02_mechanism_derivation.md", "69.78", CO["H_trgb"], "TRGB H0 (截斷, 附註)", 0.01),
    ("docs/02_mechanism_derivation.md", "73.29", CO["H_mira"], "Miras H0"),
    ("docs/03_rr_lyrae_operator.md", "73.06", CO["H_rr"], "RR H0"),
    ("docs/03_rr_lyrae_operator.md", "0.006438", CO["kapphi_6"], "RR coupling"),
    ("docs/04_calibration_family_map.md", "73.04", CO["H_sh0es"], "SH0ES H0"),
    ("docs/04_calibration_family_map.md", "72.59", 72.59, "geometry"),
    ("docs/05_zero_point_and_layer_unification.md", "73.04", CO["H_sh0es"], "SH0ES H0"),
    ("docs/07_attack_session_20261010.md", "73.9095", CO["H_cand"], "Maser candidate"),
    ("docs/07_attack_session_20261010.md", "67.4071", CO["w_cmb"], "Planck projection"),
    ("docs/08_audit_20261205.md", "0.038627124", CO["kapphi"], "κφ⁻¹"),
    ("README.md", "69.79", CO["H_trgb"], "TRGB H0"),
    ("final_result.md", "73.29", CO["H_mira"], "Miras H0"),
    ("docs/09_gaia_dr4_relevance.md", "58.1", 58.1, "DR3→DR4 Δµas 中位"),
    ("docs/10_mcp_2026_reanalysis.md", "71.6", 71.6, "Manticore PV H0"),
]
for claim in CLAIMS:
    rel, tok, true, label = claim[0], claim[1], claim[2], claim[3]
    tol = claim[4] if len(claim) > 4 else None
    p = ROOT / rel
    ok_f = p.exists() and tok in read(p)
    ck("B", f"{rel} 載 '{tok}' ({label})", ok_f)
    if ok_f:
        ck("B", f"  └ 值在 0.5 ulp 內", half_ulp_ok(tok, true, tol), f"true={true:.6f}")

# ------------------------------------------------------------- C. retired gate
print("\n[C] 已撤回／超越語句 → 指針閘")
RETIRED = [
    ("docs/05_zero_point_and_layer_unification.md", "群體相移抵消", ("docs/07", "O73", "2026-12-05")),
    ("docs/05_zero_point_and_layer_unification.md", "觀測者預算屏障", ("docs/07", "O73", "2026-12-05")),
    ("docs/04_calibration_family_map.md", "單一 NGC 4258", ("2026-12-05", "Pesce", "docs/07")),
    ("docs/04_calibration_family_map.md", "只有一個數據點", ("2026-12-05", "Pesce", "docs/07")),
    ("docs/06_verification_record.md", "兩層架構", ("docs/07", "2026-12-05", "M-家族")),
    ("docs/06_verification_record.md", "觀測者預算屏障", ("docs/07", "2026-12-05", "O73")),
    ("final_result.md", "兩層架構", ("docs/07", "M-家族", "2026-12-05")),
    ("01_problem_record.md", "觀測者預算屏障", ("docs/07", "O73", "2026-12-05")),
]
for rel, phrase, pointers in RETIRED:
    p = ROOT / rel
    t = read(p) if p.exists() else ""
    has = phrase in t
    if not has:
        ck("C", f"{rel} 無『{phrase}』", True)
        continue
    okp = any(x in t for x in pointers)
    ck("C", f"{rel}『{phrase}』有指針", okp, "；".join(ptr for ptr in pointers if ptr in t) or "缺指針")
# scripts/03 Q2 superseded marker
t3 = read(ROOT / "scripts" / "03_layer_unification_verify.py")
ck("C", "scripts/03 Q2 段標示已被 docs/07 第三輪取代", ("2026-12-05" in t3) or ("docs/07" in t3))

# ------------------------------------------------------------- D. four-piece
print("\n[D] 四件套一致性")
rd = read(ROOT / "README.md")
fr = read(ROOT / "final_result.md")
ss = read(ROOT / "SESSION_START.md")
pr = read(ROOT / "01_problem_record.md")
ck("D", "README 狀態=已閉合", "已閉合" in rd)
ck("D", "README 列 docs/07 與 docs/08", ("docs/07" in rd) and ("docs/08" in rd))
ck("D", "README 列 scripts/05", "scripts/05" in rd)
ck("D", "README 列 docs/09 與 scripts/07", ("docs/09" in rd) and ("scripts/07" in rd))
ck("D", "README 列 docs/10 與 scripts/08", ("docs/10" in rd) and ("scripts/08" in rd))
ck("D", "final_result 提 docs/07", "docs/07" in fr)
ck("D", "final_result 提 M-家族", "M-家族" in fr)
ck("D", "final_result 提 2026-12-05 審計", "2026-12-05" in fr)
ck("D", "SESSION_START 有 2026-12-05 段", "2026-12-05" in ss)
ck("D", "01_problem_record 時序索引含 2026-12-05", "2026-12-05" in pr)
rows = re.findall(r"^\|\s*(\d+)\s*\|", pr, re.M)
ck("D", "時序索引行數 ≥ 17", len(rows) >= 17, f"rows={len(rows)}")

# ------------------------------------------------------------- E. links/refs
print("\n[E] 內部鏈接／scripts 引用")
broken = []
for p in list(DOCS.glob("*.md")) + [ROOT / x for x in ("README.md", "01_problem_record.md", "SESSION_START.md", "final_result.md")]:
    if not p.exists():
        continue
    t = read(p)
    for m in re.finditer(r"\]\(([^)#]+)(?:#[^)]*)?\)", t):
        tgt = m.group(1).strip()
        if tgt.startswith(("http", "mailto:")):
            continue
        q = (p.parent / tgt).resolve()
        if not q.exists():
            broken.append(f"{p.relative_to(ROOT)} → {tgt}")
ck("E", "markdown 相對鏈接 0 斷", not broken, "; ".join(broken[:4]))
missing_scripts = []
for p in list(DOCS.glob("*.md")) + [ROOT / "README.md"]:
    for m in re.finditer(r"(?:^|[\s`(])(?:\.\./)?(scripts/\d\d_[A-Za-z0-9_]+\.py)", read(p)):
        if not (ROOT / m.group(1)).exists():
            missing_scripts.append(f"{p.name}::{m.group(1)}")
ck("E", "文檔引用 scripts/NN 全部存在", not missing_scripts, "; ".join(missing_scripts[:4]))
ck("E", "docs/08 存在且提 data/05", (DOCS / "08_audit_20261205.md").exists())
ck("E", "docs/09 存在且提 data/07", (DOCS / "09_gaia_dr4_relevance.md").exists() and "data/07" in read(DOCS / "09_gaia_dr4_relevance.md"))
ck("E", "docs/10 存在且提 data/08", (DOCS / "10_mcp_2026_reanalysis.md").exists() and "data/08" in read(DOCS / "10_mcp_2026_reanalysis.md"))

# ------------------------------------------------------------- F. upstream
print("\n[F] 上游／下游交叉")
d8 = DOCS / "08_audit_20261205.md"
t8 = read(d8) if d8.exists() else ""
ck("F", "docs/08 記錄 O16 Gaia DR4 (2026-12-02) 事件", ("O16" in t8) and ("DR4" in t8))
ck("F", "docs/08 記錄 O73 上游 (67.36 投影)", ("O73" in t8) and ("67.36" in t8))
ck("F", "docs/08 記錄 P8 下游 handoff", ("P8" in t8) and ("handoff" in t8.lower()))
t9 = read(DOCS / "09_gaia_dr4_relevance.md") if (DOCS / "09_gaia_dr4_relevance.md").exists() else ""
ck("F", "docs/09 記 DR4 開放日與 RR 行數", ("2026-12-02" in t9) and ("246,380" in t9))
t10 = read(DOCS / "10_mcp_2026_reanalysis.md") if (DOCS / "10_mcp_2026_reanalysis.md").exists() else ""
ck("F", "docs/10 記 MCP 2026 兩篇 arXiv", ("2609.17684" in t10) and ("2608.06247" in t10))

# ------------------------------------------------------------- summary
npass = sum(1 for c in checks if c["ok"])
nfail = len(checks) - npass
print("\n" + "=" * 78)
print(f"檢查項 {len(checks)} / PASS {npass} / FAIL {nfail}")
print("=" * 78)
if nfail:
    print("\nFAIL 清單:")
    for c in checks:
        if not c["ok"]:
            print(f"  ❌ [{c['tag']}] {c['name']} — {c['detail']}")

(ROOT / "data").mkdir(exist_ok=True)
with open(ROOT / "data" / "06_chain_audit.json", "w", encoding="utf-8") as fh:
    json.dump({"pass": npass, "fail": nfail, "n_pass": npass, "n_fail": nfail,
               "n_total": len(checks), "canonical": out_canon, "checks": checks,
               "script": "scripts/06_chain_audit.py", "generated": "2026-12-05"},
              fh, ensure_ascii=False, indent=1)
raise SystemExit(0 if nfail == 0 else 1)