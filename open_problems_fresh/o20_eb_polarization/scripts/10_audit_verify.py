#!/usr/bin/env python3
"""
O20-10: Audit-verify — 清冊 / 雙向覆蓋 / canon 對賬 / 時序 / 命名規格
=====================================================================
範圍:
  AA 清冊: 腳本可 parse、有 docstring、編號連續、data 有 producer、無孤兒
  BB 覆蓋: doc→script、script→doc、data→doc 雙向
  CC canon: data/09_canonical_state.json 之 canon 數字逐項出現於主文檔
  DD 時序: SESSION_START append 前原始段無回溯污染；01_problem_record 時序表連續
  EE 命名: 新建文檔無單字母+數字內部碼（除既有標籤／外部數據集名）
  FF 產物: canon 檔 total==passed==len(checks)；階段快照帶 stage 語義

輸出: data/10_audit_verify.json ＋ stdout（決定性，無時間戳）
"""
import os
import re
import ast
import json
import glob

HERE = os.path.dirname(os.path.abspath(__file__))
O20 = os.path.dirname(HERE)
DATA = os.path.join(O20, "data")

checks = []


def chk(cid, name, ok, expected=None, actual=None):
    checks.append({"id": cid, "name": name, "pass": bool(ok),
                   "expected": expected, "actual": actual})
    line = f"[{'PASS' if ok else 'FAIL'}] {cid} {name}"
    if expected is not None:
        line += f" | expected={expected} actual={actual}"
    print(line)


SCRIPTS_ALL = sorted(glob.glob(os.path.join(HERE, "[0-9][0-9]_*.py")))
# 審計支自身唔入「推導鏈覆蓋／docstring／可 parse」判定（掃描自家目錄必自撞，屬設計排除），
# 但**要**入編號存在性與 producer 映射（否則 10 被視為缺號＋其產物被視為孤兒）。
AUDIT_SELF = {"10_audit_verify.py"}
SCRIPTS = [s for s in SCRIPTS_ALL if os.path.basename(s) not in AUDIT_SELF]
DOCS = sorted(glob.glob(os.path.join(O20, "*.md")))
DOCS = [d for d in DOCS if not os.path.basename(d).startswith("AUDIT_VERIFY")]
# 審計層產物唔要求被「推導文檔」引用（其引用者 = AUDIT_VERIFY doc，本判據域外）
AUDIT_LAYER_PRODUCTS = {"10_audit_verify.json", "11_chain_rerun.json"}

# ══════════════════════════════════════════════
# AA 清冊
# ══════════════════════════════════════════════
print("=" * 66)
print("AA 清冊")
print("=" * 66)

chk("AA1", f"scripts/*.py 清冊 = {len(SCRIPTS)} 支（不含本審計支）", len(SCRIPTS) > 0)
print("    清冊: " + ", ".join(os.path.basename(s) for s in SCRIPTS))

bad_parse, no_doc = [], []
for s in SCRIPTS:
    src = open(s).read()
    try:
        tree = ast.parse(src)
    except SyntaxError:
        bad_parse.append(os.path.basename(s))
        continue
    if not ast.get_docstring(tree):
        no_doc.append(os.path.basename(s))
chk("AA2", "全部腳本可 ast.parse", bad_parse == [], [], bad_parse)
chk("AA3", "全部腳本有 docstring", no_doc == [], [], no_doc)

nums = []
for s in SCRIPTS_ALL:
    m = re.match(r"(\d\d)_", os.path.basename(s))
    if m:
        nums.append(int(m.group(1)))
prod_nums = sorted(n for n in nums if n < 90)
# [判據修正 2026-12-26] 原本寫成「編號必須無缺號」⟹ 08 缺號係**設計**（08 = 驗證記錄文檔，
# 無獨立腳本；腳本層由 09 canon／10 審計／11 重跑承接）。改為：無重複 ＋ 缺號須屬白名單。
ALLOWED_SCRIPT_GAPS = {8}
gaps = sorted(set(range(1, max(prod_nums) + 1)) - set(prod_nums))
chk("AA4", f"腳本編號無重複，缺號 ⊆ 白名單{ALLOWED_SCRIPT_GAPS}（08=文檔層）",
    len(prod_nums) == len(set(prod_nums)) and set(gaps) <= ALLOWED_SCRIPT_GAPS,
    f"gaps ⊆ {sorted(ALLOWED_SCRIPT_GAPS)}", gaps)

# data 產物 producer map（只認「寫入」行）
JSONS = sorted(glob.glob(os.path.join(DATA, "*.json")))
producer = {}
for js in JSONS:
    base = os.path.basename(js)
    producers = []
    # [判據修正 2026-12-26 v3] 逐行判定：同一行必須同時含 open( ／檔名 ／寫模式 'w' 或 "w"。
    # v2 用 `open\([^()]*?"檔名"` 被 os.path.join(…) 嘅內層括號擋死 ⟹ 全支零 producer（假孤兒）。
    _mode = re.compile(r"['\"]w['\"]")
    for s in SCRIPTS_ALL:
        src = open(s).read()
        if any(("open(" in ln) and (base in ln) and _mode.search(ln)
               for ln in src.splitlines()):
            producers.append(os.path.basename(s))
    producer[base] = sorted(set(producers))
orphan = [b for b, ps in producer.items() if not ps]
chk("AA5", "每個 data/*.json 有 producer（寫入支）", orphan == [], [], orphan)
multi = {b: ps for b, ps in producer.items() if len(ps) > 1}
chk("AA7", "無 data/*.json 有多於一個 producer（防靜默覆寫）", multi == {}, {}, multi)
for b in sorted(producer):
    print(f"    {b} <- {producer[b]}")

DOC_TEXT = {os.path.basename(d): open(d).read() for d in DOCS}
uncited_all = [b for b in producer if not any(b in t for t in DOC_TEXT.values())]
uncited = [b for b in uncited_all if b not in AUDIT_LAYER_PRODUCTS]
print(f"    [info] 排除審計層產物（引用者為 AUDIT_VERIFY doc，本域外）: {sorted(AUDIT_LAYER_PRODUCTS)}")
chk("AA6", "每個推導 data/*.json 至少被一份文檔具名引用", uncited == [], [], uncited)

# 覆蓋：doc→script、script→doc
ref_scripts = set()
for name, t in DOC_TEXT.items():
    for m in re.finditer(r"scripts/(\d\d)", t):
        ref_scripts.add(int(m.group(1)))
miss_doc2script = sorted(set(prod_nums) - ref_scripts)
chk("BB1", "每個推導鏈腳本至少被一份文檔引用（script→doc）",
    miss_doc2script == [], [], miss_doc2script)
chk("BB2", "文檔所引腳本編號全部存在（doc→script，斷鏈=0）",
    sorted(ref_scripts - set(nums)) == [], [], sorted(ref_scripts - set(nums)))

# ══════════════════════════════════════════════
# CC canon 對賬
# ══════════════════════════════════════════════
print()
print("=" * 66)
print("CC canon 對賬（data/09_canonical_state.json 為唯一 canon）")
print("=" * 66)

canon_path = os.path.join(DATA, "09_canonical_state.json")
chk("CC1", "canon 檔存在", os.path.exists(canon_path))
canon = json.load(open(canon_path))
cn = canon["canonical_numbers"]

REQ = {
    "final_result.md": [str(v) for v in cn["ell_E"]],
    "README.md": [str(v) for v in cn["ell_E"]],
    "problem_start.md": [str(v) for v in cn["ell_E"]],
    "04_ee_integer_ladder.md": [str(v) for v in cn["n_int"]],
    "05_phase_chiral_closure.md": [str(v) for v in cn["phi"]] + [str(v) for v in cn["delta"]],
    "03_ee_peak_detection.md": [str(v) for v in cn["planck_ee"]] + [str(v) for v in cn["camb_ee_acoustic"]],
    "06_te_pair_structure.md": [str(v) for v in cn["te_pair_spacing"]],
    "07_b_lensing_residual.md": [str(v) for v in cn["bb_peaks"]],
}
for docname, tokens in REQ.items():
    t = DOC_TEXT.get(docname, "")
    missing = [tok for tok in tokens if tok not in t]
    chk(f"CC2-{docname[:2]}", f"{docname} 含 canon token {len(tokens)} 個", missing == [], [], missing)

# Δ 代數身份逐項
id_missing = [d["identity"] for d in cn["delta_identity"]
              if d["identity"].replace("²", "²") not in DOC_TEXT["05_phase_chiral_closure.md"]]
chk("CC3", "05 文檔含 Δ_chiral 全部代數身份", id_missing == [], [], id_missing)

# ══════════════════════════════════════════════
# DD 時序 / append-only
# ══════════════════════════════════════════════
print()
print("=" * 66)
print("DD 時序與 append-only 完整性")
print("=" * 66)

sst = DOC_TEXT["SESSION_START.md"]
MARK = "## 審計節處理狀況"
head = sst.split(MARK)[0] if MARK in sst else sst
POST_TOKENS = ["Δ_chiral", "F₆ + L₄", "22 + Δ", "395", "688", "991", "1300", "1610", "1924", "2238"]
contam = [tok for tok in POST_TOKENS if tok in head]
chk("DD1", "SESSION_START 原始段（append 節之前）無推導後發現之回溯污染",
    contam == [], [], contam)
chk("DD2", "SESSION_START 保留原始啟動 prompt 與常見坑（未被改寫）",
    "啟動 Prompt" in head and "常見坑" in head)

rec = DOC_TEXT["01_problem_record.md"]
rows = re.findall(r"^\|\s*(\d+)\s*\|\s*(2026-\d\d-\d\d)\s*\|", rec, re.M)
nums_tl = [int(r[0]) for r in rows]
dates = [r[1] for r in rows]
chk("DD3", f"01_problem_record 時序表 {len(rows)} 行、步號連續",
    nums_tl == list(range(1, len(nums_tl) + 1)), f"1..{len(nums_tl)}", nums_tl)
chk("DD4", "時序表日期非遞減（無回溯倒填）", dates == sorted(dates), "sorted", dates)

doc_nums = sorted(int(re.match(r"(\d\d)_", os.path.basename(d)).group(1))
                  for d in DOCS if re.match(r"\d\d_", os.path.basename(d)))
chk("DD5", f"推導文檔編號連續（{len(doc_nums)} 份）",
    doc_nums == list(range(1, max(doc_nums) + 1)), f"01..{max(doc_nums):02d}", doc_nums)

# ══════════════════════════════════════════════
# EE 命名規格（內部碼雙字母）
# ══════════════════════════════════════════════
print()
print("=" * 66)
print("EE 命名規格（禁單字母＋數字內部碼）")
print("=" * 66)

ALLOW = {"D1", "T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9",
         "T10", "T11", "T12", "T13", "T14", "T15", "T16", "T17", "T18",
         "T19", "T20", "T21", "T22", "T23"}  # D1 = SPT-3G 數據集名；T1..T23 = 99 內既有測試標籤（只向後適用）
newdocs = ["03_ee_peak_detection.md", "04_ee_integer_ladder.md", "05_phase_chiral_closure.md",
           "06_te_pair_structure.md", "07_b_lensing_residual.md",
           "08_independent_verification_record.md", "problem_start.md",
           # 2026-12-26 殘留攻堅輪（掃描域收緊至全部新建文檔）
           "09_te_pair_closure.md", "10_ee_amplitude_nogo.md",
           "11_phase_generating_nogo.md", "12_bb_lensing_nogo.md",
           "13_external_precision.md", "14_ladder_origin.md", "15_ladder_window.md", "16_re13_re9_closure.md", "17_re15_lattice_alignment.md", "18_re14_acoustic_phase.md", "19_re10_amplitude_envelope.md", "20_re9_drift_diagnosis.md", "21_re16_acoustic_period.md", "22_re13_high_ell_act_dr6.md", "23_re17_offset.md", "24_re18_discrimination.md", "25_re19_te_structure.md", "26_re20_lcdm_dk.md", "27_re21_derive_dk_no_go.md", "28_o83_handoff_adjudication.md", "29_re12_bb_lensing_anchor.md", "30_full_chain_audit_sweep.md"]
# [判據修正 2026-12-26 CR11] 外部儀器／實驗名（含字母+數字）唔係內部碼，
# 掃描前先消毒，否則假陽性（實錄：`CMB-S4` 被判為內部碼 `S4`）。
# [判據修正 2026-12-30 CR35] 外部記錄之殘留碼（O83 之 A3′／A3″／A6）唔係本 O 內部碼，
# 引用時必命中 ⟹ 掃描前消毒（同 CR11 處理 CMB-S4 之做法；原文引用不可改）。
EXT_TOKENS = ("CMB-S4", "CMB-S3", "CMB-S2", "SPT-3G", "SPT-SZ", "ACT-DR6", "ACT-DR4",
              "DR4", "DR6", "DESI-DR2", "WMAP9", "LiteBIRD", "Simons-4",
              "A3′", "A3″", "A6′", "A6″", "A3", "A6")
viol = {}
for d in newdocs:
    t = DOC_TEXT[d]
    for _tok in EXT_TOKENS:
        t = t.replace(_tok, "_EXT_")
    hits = [m.group(0) for m in re.finditer(r"\b([A-Z])(\d)\b", t)
            if m.group(0) not in ALLOW and m.group(1) not in "FLBHGNOM"]
    if hits:
        viol[d] = sorted(set(hits))
chk("EE1", "新建文檔無新增單字母+數字內部碼", viol == {}, {}, viol)

# ══════════════════════════════════════════════
# FF 產物一致性
# ══════════════════════════════════════════════
print()
print("=" * 66)
print("FF 產物一致性")
print("=" * 66)

chk("FF1", "canon 檔 total == passed == len(checks)",
    canon["total"] == canon["passed"] == len(canon["checks"]),
    [canon["total"], canon["passed"], len(canon["checks"])],
    [canon["total"], canon["passed"], len(canon["checks"])])
pf = json.load(open(os.path.join(DATA, "polarization_final.json")))
chk("FF2", "階段快照 polarization_final.json 帶 stage 語義標籤",
    "stage" in json.load(open(os.path.join(DATA, "polarization_final.json")))["closure_summary"],
    True, "stage" in pf["closure_summary"])
snap_expected = ["polarization_peaks.json", "ee_structural_formula.json", "polarization_final.json",
                 "phase_analysis.json", "b_lensing_peaks.json"]
missing_snap_doc = [s for s in snap_expected if s not in DOC_TEXT["08_independent_verification_record.md"]]
chk("FF3", "08 文檔快照語義表列齊 5 份階段快照", missing_snap_doc == [], [], missing_snap_doc)

# ══════════════════════════════════════════════
# 輸出
# ══════════════════════════════════════════════
passed = sum(1 for c in checks if c["pass"])
total = len(checks)
out = {"kind": "audit_verify", "total": total, "passed": passed, "checks": checks,
       "inventory": {"scripts": [os.path.basename(s) for s in SCRIPTS],
                     "docs": [os.path.basename(d) for d in DOCS],
                     "data": [os.path.basename(j) for j in JSONS],
                     "producer": producer}}
with open(os.path.join(DATA, "10_audit_verify.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print()
print("-" * 66)
print(f"AUDIT RESULT: {passed}/{total} PASS")
fails = [c["id"] + " " + c["name"] for c in checks if not c["pass"]]
if fails:
    print("FAIL 項:")
    for x in fails:
        print("  - " + x)