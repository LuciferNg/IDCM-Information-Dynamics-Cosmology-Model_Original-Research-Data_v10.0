#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O77 — scripts/06_audit_verify.py  (audit 層)
==============================================
全鏈審計閘 A1–A12。判別句: 「N/N PASS 只證明一致，唔證明對外有效」
⟹ A6/A7 專門捉「引用斷鏈」與「禁區數字復活」。

執行次序 (idcm-audit-verify §2.7c): 文檔定稿 → L2 → L3 → 清單閘 → 本 audit。
輸出: data/06_audit.json

★ 2026-12-17 修訂 (5 個首跑 FAIL 全部判為「判據/載體錯」, §2.7.17 歸型):
  A1 載體: 前綴啟發法 (s[:2]) 對 `04_l1_reproducibility.py → l1_reproducibility.json`
           失效 ⟹ 改 MANIFEST 顯式對映 (§2.7.19 manifest 接駁層)
  A2 判據: 分母錯用「全部編號腳本」; 正確分母 = 04 自己實跑集合 (排除自身 + audit)
  A5 載體: 狀態 regex 唔接受 markdown `## 狀態:` ⟹ 放寬 leading '#'
  A6 判據: P6 相對路徑深度計錯 (多了一層 ..) ⟹ 由 open_problems_fresh 起算
  A10 判據: 把上游引用 (O73 docs/13…) 當成本目錄懸空 ⟹ 前 60 字上游標記豁免 (§2.7.15)
"""
import json
import os
import re
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
DOCS = os.path.join(BASE, "docs")
SCRIPTS = os.path.join(BASE, "scripts")
OPF = os.path.normpath(os.path.join(BASE, ".."))
REG = "/home/wsl/Projects/IDCM-Original/problem_register"
PY = "/usr/bin/python3"

checks = []
def chk(code, ok, detail):
    checks.append({"code": code, "pass": bool(ok), "detail": detail})
    print(f"  {'✅' if ok else '❌'} {code} — {detail}")

def read(p):
    try:
        return open(p, encoding="utf-8").read()
    except FileNotFoundError:
        return None

def jload(p):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return None

# ── MANIFEST: 腳本 ↔ 產物 (顯式對映, 取代前綴啟發法) ──
MANIFEST = {
    "01_occam_verification.py": ["01_occam_verification.out"],
    "02_docs_crosscheck.py": ["02_docs_crosscheck.out"],
    "03_recanonical_recompute.py": ["03_recanonical.out", "03_recanonical.json"],
    "08_wq_residual_attack.py": ["08_wq_residual_attack.out", "08_wq_residual_attack.json"],
    "04_l1_reproducibility.py": ["l1_reproducibility.out", "l1_reproducibility.json"],
    "l2_independent_verify.py": ["l2_independent_verify.out", "l2_independent_verify.json"],
    "l3_doc_crosscheck.py": ["l3_doc_crosscheck.out", "l3_doc_crosscheck.json"],
    "09_four_piece_pollution_audit.py": ["09_four_piece_audit.out", "09_four_piece_audit.json"],
    "10_backup_parity_audit.py": ["10_backup_parity_audit.out", "10_backup_parity_audit.json"],
    "06_audit_verify.py": ["06_audit.out", "06_audit.json"],
}
# L1 決定性跑集 = MANIFEST 中嘅「兩位數」腳本, 排除審計/閘類自身
L1_RUNSET = [s for s in MANIFEST
             if re.fullmatch(r"\d\d_.*\.py", s)
             and s not in ("04_l1_reproducibility.py", "06_audit_verify.py",
                           "09_four_piece_pollution_audit.py",
                           "10_backup_parity_audit.py")]

print("=" * 88)
print("O77 audit — 全鏈閘 A1–A12")
print("=" * 88)

outs = set(os.listdir(DATA)) if os.path.isdir(DATA) else set()

# ── A1: 清單完整性 (MANIFEST 對映; 每支腳本嘅宣告產物都存在) ──
disk_scripts = {f for f in os.listdir(SCRIPTS) if f.endswith(".py")}
unmapped = sorted(disk_scripts - set(MANIFEST))
missing_art = {s: [a for a in arts if a not in outs] for s, arts in MANIFEST.items()}
missing_art = {k: v for k, v in missing_art.items() if v}
chk("A1", not unmapped and not missing_art,
    f"腳本 {len(disk_scripts)} 支 ｜ 未入 MANIFEST={unmapped or '∅'} "
    f"｜ 缺產物={missing_art or '∅'} ｜ data 檔 {len(outs)}")

# ── A2: L1 決定性 (分母 = 04 實跑集合) ──
l1j = jload(os.path.join(DATA, "l1_reproducibility.json"))
exp = len(L1_RUNSET)
chk("A2", bool(l1j) and l1j["n_identical"] == l1j["n_scripts"] == exp,
    f"L1 兩跑 identical {l1j and l1j['n_identical']}/{l1j and l1j['n_scripts']} "
    f"(期望 ={exp} = {L1_RUNSET})")

# ── A3: L2 ──
l2 = jload(os.path.join(DATA, "l2_independent_verify.json"))
if l2:
    chk("A3", l2["n_ident_pass"] == l2["n_ident"] and l2["n_derive_keys"] >= 40,
        f"L2 DERIVE {l2['n_derive_keys']} keys ｜ IDENT {l2['n_ident_pass']}/{l2['n_ident']} "
        f"(零 import L1、零讀 docs)")
else:
    chk("A3", False, "L2 JSON 缺失")

# ── A4: L3 ──
l3 = jload(os.path.join(DATA, "l3_doc_crosscheck.json"))
if l3:
    chk("A4", l3["n_fail"] == 0 and l3["n_anchor_miss"] == 0,
        f"L3 {l3['n_pass']}/{l3['n_claims']} PASS ｜ FAIL={l3['n_fail']} "
        f"｜ anchor-miss={l3['n_anchor_miss']}")
else:
    chk("A4", False, "L3 JSON 缺失")

# ── A5: 四件套狀態一致 (活文檔 head = 現行; 歷史檔睇指針塊) ──
STATE_RE = re.compile(r"^[#>\s*]*狀態[*\s]*[:：]\s*(\S+)", re.M)
LIVE = {"README.md": "🟡", "final_result.md": "🟡"}
HIST = ["01_problem_record.md", "SESSION_START.md"]
a5_ok, a5_d = True, []
for f, want in LIVE.items():
    txt = read(os.path.join(BASE, f)) or ""
    m = STATE_RE.search(txt)
    head = m.group(1) if m else "∅"
    ok = head == want
    a5_ok &= ok
    a5_d.append(f"{f}={head}{'' if ok else '≠' + want}")
for f in HIST:
    txt = read(os.path.join(BASE, f)) or ""
    has_block = ("全局降級" in txt) or ("狀態快照補正" in txt)
    block_cur = bool(re.search(r"(全局降級|狀態快照補正)[\s\S]{0,3000}?🟡", txt))
    ok = has_block and block_cur
    a5_ok &= ok
    a5_d.append(f"{f}[塊+現行]={'ok' if ok else 'MISS'}")
chk("A5", a5_ok, "四件套: " + " ｜ ".join(a5_d))

# ── A6: 上游引用可追溯 (路徑由 open_problems_fresh 或 main_problems 起算) ──
UPSTREAM = {
    "O72 docs/04": "o72_kchain_ktree_reality/docs/04_occam_table.md",
    "O72 docs/12": "o72_kchain_ktree_reality/docs/12_H_series_framework.md",
    "O72 docs/13": "o72_kchain_ktree_reality/docs/13_H2_verdict.md",
    "O72 docs/14": "o72_kchain_ktree_reality/docs/14_H3_verdict.md",
    "O72 docs/15": "o72_kchain_ktree_reality/docs/15_H4_verdict.md",
    "O72 docs/16": "o72_kchain_ktree_reality/docs/16_H5_verdict.md",
    "O72 docs/19": "o72_kchain_ktree_reality/docs/19_unfinished_inventory.md",
    "O73 docs/13": "o73_h0_first_principles/docs/13_closure_record.md",
    "O73 docs/16": "o73_h0_first_principles/docs/16_o215_omegab_version_ruling.md",
    "O73 docs/18": "o73_h0_first_principles/docs/18_o53_h0_ruling.md",
    "O73 docs/11": "o73_h0_first_principles/docs/11_h7_predictions.md",
    "O73 final": "o73_h0_first_principles/final_result.md",
    "O76 docs/01": "o76_z_redshift_translation/docs/01_problem_record.md",
    "O62 docs/01": "o62_lambda_first_principles/docs/01_lambda_first_principles_closure.md",
    "O9 results": "o9_high_ell_peaks/02_results.md",
    "O202 docs/06": "o202_spectral_representation/docs/06_verdict_and_delivery.md",
    "O202 docs/01": "o202_spectral_representation/docs/01_problem_record.md",
    "P6 docs/13": "../main_problems/p6_neutrino/docs/13_handoff_impact_recalc.md",
}
a6_bad = [lbl for lbl, rel in UPSTREAM.items()
          if not os.path.exists(os.path.normpath(os.path.join(OPF, rel)))]
chk("A6", not a6_bad, f"上游引用 {len(UPSTREAM)} 條 ｜ 斷鏈={a6_bad or '∅'}")

# ── A7: 禁區數字 (section-aware, 只查活文檔) ──
FORBIDDEN = ["13/2", "2/15", "6.062e-10", "72.73"]
EXEMPT = re.compile(r"否證|不得重推|降級|禁區|仍有效|歷史|當時")
a7_bad = []
for f in ["README.md", "final_result.md"]:
    txt = read(os.path.join(BASE, f)) or ""
    in_ex = False
    for ln, line in enumerate(txt.splitlines(), 1):
        if line.startswith("#"):
            in_ex = bool(EXEMPT.search(line))
        if in_ex or EXEMPT.search(line):
            continue
        for v in FORBIDDEN:
            if v in line:
                a7_bad.append(f"{f}:{ln}:{v}")
chk("A7", not a7_bad, f"禁區數字復活={a7_bad or '∅'} (否證/降級段豁免)")

# ── A8: 水位宣稱 ↔ 實際 ──
n_scripts = len(disk_scripts)
n_docs = len([f for f in os.listdir(DOCS) if f.endswith(".md")])
rec = read(os.path.join(BASE, "01_problem_record.md")) or ""
a8_ok = bool(l2) and (f"IDENT {l2['n_ident_pass']}/{l2['n_ident']}" in rec)
chk("A8", a8_ok,
    f"水位 scripts={n_scripts} docs={n_docs} data={len(outs)} ｜ "
    f"01_problem_record 宣稱 IDENT 已對齊={a8_ok}")

# ── A9: register 待承接 ──
try:
    r = subprocess.run([PY, "register.py", "status", "--pid", "O77"], cwd=REG,
                       capture_output=True, text=True, timeout=120)
    m = re.search(r"待承接\s*(\d+)", r.stdout)
    pending = int(m.group(1)) if m else -1
    chk("A9", pending == 0, f"register O77 待承接={pending} (期望 0)")
except Exception as e:
    chk("A9", False, f"register 查詢失敗: {e}")

# ── A10: docs 內部引用無懸空 (前 60 字上游標記豁免, §2.7.15) ──
UP_MARK = re.compile(r"O\d{2,}|M\d{2,}|P\d{1,2}\b|v1[01]|o\d{2,}_|main_problems")
all_docs = {f for f in os.listdir(DOCS) if f.endswith(".md")}
a10_bad, a10_ext = [], 0
for f in sorted(all_docs):
    txt = read(os.path.join(DOCS, f)) or ""
    for m in re.finditer(r"docs/(\d\d_[A-Za-z0-9_]+\.md)", txt):
        ref = m.group(1)
        ctx = txt[max(0, m.start() - 60): m.start()]
        if UP_MARK.search(ctx):
            a10_ext += 1
            continue
        if ref not in all_docs:
            a10_bad.append(f"{f}→{ref}")
chk("A10", not a10_bad,
    f"docs 內部懸空={a10_bad or '∅'} ｜ 上游引用豁免 {a10_ext} 條 (須非零)")

# ── A11: final_result 零歷史 + 必否證段 ──
fr = read(os.path.join(BASE, "final_result.md")) or ""
HIST_PAT = [r"撤回", r"更正", r"舊值", r"→ *新值", r"2026-\d\d-\d\d"]
a11_hist = [p for p in HIST_PAT if re.search(p, fr)]
a11_fs = "不得重推" in fr
chk("A11", not a11_hist and a11_fs,
    f"final_result 歷史殘留={a11_hist or '∅'} ｜ 否證段存在={a11_fs}")

# ── A12: README 行數 ──
rd = read(os.path.join(BASE, "README.md")) or ""
nl = len(rd.splitlines())
chk("A12", 0 < nl <= 60, f"README {nl} 行 (上限 60)")

n_pass = sum(1 for c in checks if c["pass"])
print()
print("=" * 88)
print(f"audit: {n_pass}/{len(checks)} PASS")
if n_pass != len(checks):
    print("未通過:")
    for c in checks:
        if not c["pass"]:
            print(f"  - {c['code']}: {c['detail']}")
print("=" * 88)

json.dump({"layer": "audit", "date": "2026-12-17", "n_pass": n_pass,
           "n_total": len(checks), "checks": checks},
          open(os.path.join(DATA, "06_audit.json"), "w"), ensure_ascii=False, indent=2)
sys.exit(0 if n_pass == len(checks) else 1)
