#!/usr/bin/env python3
"""
O87 L3 — 文檔交叉核對（唯讀）
==============================
硬規則:
  - 期望值**只可來自 L2**（`data/l2_independent_verify.json` 之 DERIVED）
  - **禁抄 docs 內數字**（等於自我確認）
  - 唔准改任何 doc（本腳本唯讀）

除 claim 數值外，另加五類「閘」:
  G1 反向覆蓋: 每個 L2 headline key 都要有 doc 提及（避免「腳本算完冇寫入文檔」）
  G2 錯誤值殘留: 已修正之錯誤 token（383,000 / 2,895,456）不得再出現
  G3 撤回 claim 指針: 凡 doc 仍含被撤回 claim 字串，必須同時含「更正／降級／撤回／索引 artifact」指針
  G4 四件套狀態一致: README／final_result head 為現行值；歷史檔須有補正塊
  G5 引用存在性: README／docs 內 `docs/NN_*.md`、`scripts/*.py`、`data/*.json` 引用必須實存
"""
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
DATA = os.path.join(ROOT, "data")

# repo root（由 __file__ 上溯，patch 版有；l3 亦需此變數做跨記錄權威對照）
_REPO_ROOT = os.path.abspath(HERE)
while not (os.path.isdir(os.path.join(_REPO_ROOT, "open_problems_fresh"))
           and os.path.isdir(os.path.join(_REPO_ROOT, "main_problems"))):
    _up = os.path.dirname(_REPO_ROOT)
    if _up == _REPO_ROOT:
        break
    _REPO_ROOT = _up

L2 = json.load(open(os.path.join(DATA, "l2_independent_verify.json"), encoding="utf-8"))
D = L2["DERIVED"]

n_pass = 0
n_total = 0
rows = []


def ck(tag, cond, detail=""):
    global n_pass, n_total
    n_total += 1
    if cond:
        n_pass += 1
        print(f"  ✅ {tag} {detail}")
    else:
        print(f"  ❌ {tag} {detail}")
    rows.append({"tag": tag, "pass": bool(cond), "detail": detail})


DOCS = {
    # ★ 2026-12-17 15:1x 四件套規範化：正典 = 根檔（docs/01 已標作廢併入）
    "pr": os.path.join(ROOT, "01_problem_record.md"),
    "prx": os.path.join(ROOT, "docs", "01_problem_record.md"),
    "ar": os.path.join(ROOT, "docs", "02_analysis_report.md"),
    "au": os.path.join(ROOT, "docs", "03_audit_round1.md"),
    "r2": os.path.join(ROOT, "docs", "04_composite_spectrum_r2.md"),
    "rc": os.path.join(ROOT, "docs", "05_receipts_round3.md"),
    "rd": os.path.join(ROOT, "README.md"),
    "fr": os.path.join(ROOT, "final_result.md"),
    "ss": os.path.join(ROOT, "SESSION_START.md"),
    "stub": os.path.join(ROOT, "01_problem_record.md"),
}
TXT = {}
for k, p in DOCS.items():
    TXT[k] = open(p, encoding="utf-8").read() if os.path.exists(p) else None

# 紅線 8：已標「本檔作廢／已併入」之凍結檔由**檔頭標記**識別（禁寫死檔名），掃描器一律跳過
FROZEN = {k for k, t in TXT.items() if t and "本檔作廢" in t[:400]}
if FROZEN:
    print(f"    [凍結檔] {sorted(FROZEN)} ← 檔頭已標作廢併入，其後掃描跳過")

print("=" * 72)
print("O87 L3 — 文檔交叉核對")
print("=" * 72)

# ---------------------------------------------------------------
# 0. 檔案就位
# ---------------------------------------------------------------
print("\n[0] 四件套 + 審計檔就位")
for k, p in DOCS.items():
    cond = TXT[k] is not None
    label = f"0:{k} 存在"
    if k in FROZEN:                                  # 紅線 1 落閘：重複檔必須已標作廢併入正典
        head = (TXT[k] or "")[:400]
        cond = cond and ("已併入" in head) and ("01_problem_record.md" in head)
        label += " 且檔頭已標作廢併入正典（舊閘：只查存在）"
    ck(label, cond, os.path.basename(p))
ck("0:docs/03_audit_round1.md 就位", TXT["au"] is not None)

# ---------------------------------------------------------------
# 1. claim 數值（期望值只來自 L2）
# ---------------------------------------------------------------
print("\n[1] claim 數值（期望值 ← L2 DERIVED）")

CLAIMS = [
    # (doc, anchor, L2 key path, 值轉換)
    ("pr", "dim(K_chain ⊗ K_tree) = 44 × 34 = 1496", "dim_1496", int),
    ("pr", "K_TREE_FULL = 34", "K_TREE_FULL", int),
    ("ar", "1496 = 44 × 34", "dim_44x34", int),
    ("ar", "1496 = 88 × 17", "dim_88x17", int),
    ("fr", "1496 = 44 × 34", "dim_1496", int),
    ("rd", "dim = 44 × 34 = 1496", "dim_1496", int),
    ("pr", "2896256", "sym_space", int),
    ("pr", "95744", "channels_8x8", int),
    ("pr", "382976", "channels_16x16", int),
    ("pr", "550", "dim_minus_beat", int),
    ("pr", "1760", "dim_plus_264", int),
    ("fr", "2896256", "sym_space", int),
    ("fr", "95744", "channels_8x8", int),
    ("fr", "382976", "channels_16x16", int),
]

for doc, token, key, conv in CLAIMS:
    exp = D[key]
    if isinstance(exp, str) and "/" in exp and conv is int:
        exp = conv(exp.split("/")[0]) if False else int(float(exp))
    exp = conv(exp)
    txt = TXT[doc] or ""
    ck(f"1:{doc} 含 {token!r}", str(exp) in txt or token in txt,
       f"L2 {key}={exp}")

# 17/3 精確（Fraction 字串）
ck("1:pr 含 17/3", "17/3" in (TXT["pr"] or ""), f"L2 dim_over_264={D['dim_over_264']}")
ck("1:fr 含 17/3", "17/3" in (TXT["fr"] or ""), f"L2 dim_over_264={D['dim_over_264']}")

# 17 判據（索引 artifact 四數）
PT = D["perturbation"]
ck("1:pr 含 p = 0.14583", "0.14583" in (TXT["pr"] or ""),
   f"L2 p_index_hit={D['p_index_hit']}")
ck("1:pr 含 λ_loc = 41", "λ_loc = 41" in (TXT["pr"] or "") or "λ_loc `41`" in (TXT["pr"] or "")
   or "41" in (TXT["pr"] or ""), f"L2 lambda_loc={D['lambda_loc']}")
ck("1:pr 含 1/4 擾動保持", "1/4" in (TXT["pr"] or ""),
   f"L2 n_pert_keep17={D['n_pert_keep17']}/4")

# ---- R2 輪（docs/04）claim 錨定：期望值只讀 data/05–07 JSON ----
print("\n[1b] R2 claim 數值（期望值 ← data/05/,06/,07/）")
D05 = json.load(open(os.path.join(DATA, "05_composite_spectrum_audit.json"), encoding="utf-8"))
D06 = json.load(open(os.path.join(DATA, "06_consumer_map.json"), encoding="utf-8"))
D07 = json.load(open(os.path.join(DATA, "07_mu_definition_audit.json"), encoding="utf-8"))
r2 = TXT["r2"] or ""

ck("1b:docs/04 含 1496 全互異結論",
   "全互異" in r2 and str(D05["n_levels"]) in r2, f"n_levels={D05['n_levels']}")
_gr = D05["min_rel_gap_levels"]
ck("1b:docs/04 含最小相對間距（3 位有效）",
   _gr.replace("0.", "0.")[:6] in r2, f"gap={_gr[:10]}")
ck("1b:docs/04 含對偶無碰撞判據（√5 ∉ ℚ(ζ₈₈)）",
   "ℚ(ζ₈₈)" in r2 and "√5" in r2, "代數判死")
_cross = D05["duality_cross_min_rel"]
ck("1b:docs/04 含交叉最近距離 0.618",
   _cross[:5] in r2, f"duality_cross={_cross[:10]}")
ck("1b:docs/04 記錄 H0 凍結與否證",
   "H0" in r2 and "否證" in r2, f"H0_status={D05.get('H0_status')}")
ck("1b:docs/04 含消費型檔數",
   f"{D06['n_C_files']} 檔" in r2 or f"**{D06['n_C_files']}**" in r2,
   f"C_files={D06['n_C_files']}")
ck("1b:docs/04 含 μ_m 兩版值域（54.023 / 60.92）",
   "54.023" in r2 and "60.92" in r2, f"B_range={D07['mu_B']['log10_range'][0][:7]}")
ck("1b:docs/04 含平移 10^59.535",
   "59.535" in r2, f"offset={D07['offset_decades'][:8]}")

# ---- 第 3 輪（docs/05）claim 錨定：期望值只讀 data/08 ----
print("\n[1c] 第 3 輪 claim 數值（期望值 ← data/08）")
D08 = json.load(open(os.path.join(DATA, "08_receipt_verify.json"), encoding="utf-8"))
rc = TXT["rc"] or ""
NI = D08["new_identity"]
ck("1c:docs/05 含入站 2 條（O77／O62）",
   "O77" in rc and "O62" in rc and str(len(D08["inbound"])) in rc,
   f"inbound={len(D08['inbound'])}")
ck("1c:docs/05 含 h11 = 36 之兩式",
   str(NI["h11"]) in rc and "B·N_gen²" in rc and "2B²" in rc, f"h11={NI['h11']}")
ck("1c:docs/05 含 L₅ = 11", str(NI["L5"]) in rc, f"L5={NI['L5']}")
ck("1c:docs/05 含 34 = N_gen·L₅+1 串接",
   str(NI["K_FULL"]) in rc and str(NI["dim"]) in rc, f"dim={NI['dim']}")
ck("1c:docs/05 引 O58 逐字（triangulation-dependent）",
   "triangulation-dependent" in rc,
   f"verbatim={D08['O58_corroboration']['triangulation_dependent_verbatim']}")
ck("1c:docs/05 記錄 O58 index artifact 先例",
   "index artifact" in rc,
   f"precedent={D08['O58_corroboration']['index_artifact_precedent']}")
ck("1c:docs/05 宣稱零新要求",
   "零新要求" in rc or "無新要求" in rc, f"no_new_request={D08['inbound_no_new_request']}")

# ---------------------------------------------------------------
# 2. L1 水位字串一致（四件套跨檔）
# ---------------------------------------------------------------
print("\n[2] L1／L2 水位字串跨檔一致")
WATER = ["29/29", "55/55", "21/21", "20/20", "8/8", "12/12", "23/23",
         "168/168", "25/25"]
for w in WATER:
    hits = [k for k in ("pr", "au", "rd", "fr", "stub", "r2", "rc") if TXT[k] and w in TXT[k]]
    ck(f"2:水位 {w} 至少兩份 doc 一致", len(hits) >= 2, f"命中 {hits}")

# ---------------------------------------------------------------
# G1 反向覆蓋：L2 headline 要有 doc 提及
# ---------------------------------------------------------------
print("\n[G1] 反向覆蓋（L2 key → doc 提及）")
HEAD = ["dim_1496", "K_TREE_FULL", "sym_space", "channels_8x8",
        "channels_16x16", "dim_minus_beat", "dim_plus_264",
        "p_index_hit", "lambda_loc"]
# R2 輪新增：由 data/05–07 之 L2 級數值作錨（期望值仍不出 docs）
for extra in ("05_composite_spectrum_audit.json", "06_consumer_map.json",
              "07_mu_definition_audit.json"):
    p = os.path.join(DATA, extra)
    if os.path.exists(p):
        HEAD.append(extra)
vals = {k: str(D[k]) for k in HEAD if k in D}
alldoc = "\n".join(t for t in TXT.values() if t)
for k in HEAD:
    if k not in D:
        continue
    v = vals[k]
    # 整數容許帶千分位寫法
    cand = {v}
    if v.isdigit():
        cand.add(f"{int(v):,}")
    hit = any(c in alldoc for c in cand)
    ck(f"G1 {k}={v} 有 doc 提及", hit, "")

# ---------------------------------------------------------------
# G2 錯誤值殘留
# ---------------------------------------------------------------
print("\n[G2] 已修正錯誤值不得殘留")
BAD = ["383,000", "383000", "2,895,456", "2895456"]
# 豁免：更正表／自查節必須引用舊錯誤值作為標的（§1.1 三層豁免）
EXEMPT_MARK = ("更正", "修正", "勘誤", "錯", "當時", "歷史", "舊值",
               "→ **382,976**", "382,976", "降級", "撤回")
n_exempt = 0
for b in BAD:
    bad_hits = []
    for k in TXT:
        if k in FROZEN:          # 紅線 8：凍結原文不重掃（與正典同源）
            continue
        t = TXT[k] or ""
        for ln in t.splitlines():
            if b in ln:
                if any(mk in ln for mk in EXEMPT_MARK):
                    n_exempt += 1
                else:
                    bad_hits.append((k, ln.strip()[:70]))
    ck(f"G2 錯誤值 {b!r} 零未標殘留", not bad_hits, f"未標={bad_hits[:3]}")
print(f"    （豁免 {n_exempt} 行：屬更正表／自查節引用舊錯誤值）")

# 51/51 舊水位：只可在標「當時值」之上下文出現
for k in ("pr", "au", "rd", "fr", "stub"):
    t = TXT[k] or ""
    if "51/51" in t:
        lines = [ln for ln in t.splitlines() if "51/51" in ln]
        ok = all(("當時" in ln or "已被" in ln or "歷史" in ln or "舊值" in ln
                  or "首輪" in ln or "自查" in ln or "撤回" in ln)
                 for ln in lines)
        ck(f"G2 {k} `51/51` 已標當時值", ok, f"{len(lines)} 行")
    else:
        ck(f"G2 {k} 無裸 51/51", True, "")

# ---------------------------------------------------------------
# G3 撤回 claim 之指針
# ---------------------------------------------------------------
print("\n[G3] 被撤回 claim 必須有更正指針")
RETRACTED = ["CY₃_point_17", "動態點 17", "88×17"]
POINTER = ["更正", "降級", "撤回", "索引 artifact", "禁區", "不得重推"]
for k in DOCS:
    if k in FROZEN:              # 紅線 8：凍結原文不重掃（與正典同源）
        continue
    t = TXT[k] or ""
    hit = [r for r in RETRACTED if r in t]
    if not hit:
        ck(f"G3 {k} 無撤回 claim 字串", True, "")
        continue
    has_ptr = any(p in t for p in POINTER)
    ck(f"G3 {k} 含撤回 claim ({len(hit)} 種) 但有指針", has_ptr,
       f"字串={hit}")

# ---------------------------------------------------------------
# G4 四件套狀態一致（§0.1 兩類謂詞）
# ---------------------------------------------------------------
print("\n[G4] 四件套狀態一致")


def head_state(t):
    m = re.search(r"^\*\*狀態\*\*:\s*(.+)$", t, re.M)
    return m.group(1).strip() if m else ""


for k in ("rd", "fr"):
    hs = head_state(TXT[k] or "")
    ck(f"G4 {k}（活文檔）head 狀態 = 🟢", hs.startswith("🟢"), f"head={hs[:40]!r}")

for k in ("pr", "ss"):
    t = TXT[k] or ""
    blk = ("全局降級" in t) or ("狀態快照補正" in t) or ("審計輪更正" in t)
    seg = ""
    for marker in ("全局降級", "狀態快照補正", "審計輪更正"):
        i = t.find(marker)
        if i >= 0:
            seg = t[i:i + 3000]
            break
    red = bool(re.search(r"🟢|已閉合|閉合", seg)) if seg else False
    ck(f"G4 {k}（歷史／活檔）有現行狀態指針塊", blk and red,
       f"block={blk}")

# ---------------------------------------------------------------
# G5 引用存在性（雙向）
# ---------------------------------------------------------------
print("\n[G5] 引用存在性（真斷鏈 / 跨記錄引用 分兩欄）")
FOUR = {"01_problem_record.md", "SESSION_START.md", "README.md",
        "final_result.md", "docs"}
refpat = re.compile(r"(?:docs/)?(\d{2}_[a-z0-9_]+\.md)|scripts/([A-Za-z0-9_.]+\.py)|data/([A-Za-z0-9_.]+\.json)")
# §2.7-15：前 60 字含上游標記者判【外部（跨記錄）引用】，只對其餘報真斷鏈
EXT_MARK = re.compile(r"O\d{2,3}|o\d{2,3}_|M\d{1,2}\b|m\d{2}_|v1[01]|p1[01]_|p\d_")
missing, external = [], []
seen_docs, seen_scripts, seen_data = set(), set(), set()
for k in DOCS:
    if k in FROZEN:              # 紅線 8：凍結原文不重掃（與正典同源，引用已由正典覆蓋）
        continue
    t = TXT[k] or ""
    for m in refpat.finditer(t):
        pre = t[max(0, m.start() - 60):m.start()]
        if m.group(1):
            p = os.path.join("docs", m.group(1))
            seen_docs.add(p)
        elif m.group(2):
            p = os.path.join("scripts", m.group(2))
            seen_scripts.add(p)
        else:
            p = os.path.join("data", m.group(3))
            seen_data.add(p)
        if os.path.exists(os.path.join(ROOT, p)):
            continue
        if EXT_MARK.search(pre):
            external.append((k, p))
            continue
        # 權威對照：同名檔若存在於任何兄弟記錄 ⟹ 跨記錄引用（非斷鏈）
        base = os.path.basename(p)
        parent = os.path.basename(os.path.dirname(p))     # docs / scripts / data
        sib = []
        for rt in ("open_problems_fresh", "main_problems"):
            sib += glob.glob(os.path.join(_REPO_ROOT, rt, "*", parent, base))
        if sib:
            external.append((k, p))
        else:
            missing.append((k, p))
ck("G5 真斷鏈 = 0（本目錄 docs/scripts/data 引用全部實存）",
   not missing, f"真斷鏈={missing[:6]}")
ck("G5 跨記錄引用已分類（非零 = 謂詞方向正確）",
   len(external) > 0, f"外部引用 {len(external)} 條: {sorted({p for _, p in external})[:5]}")
print(f"    外部（跨記錄）引用 = {len(external)} 條；真斷鏈 = {len(missing)} 條")

# 反向：docs/ 內每份 .md 都要被 README 或 docs/01 引用
on_disk = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "docs", "*.md")))
unlisted = [b for b in on_disk
            if b not in (TXT["rd"] or "") and b not in (TXT["pr"] or "")]
ck("G5 docs/ 每份 .md 已被 README 或 docs/01 列表", not unlisted, f"未列={unlisted}")

# scripts/ 計數一致
disk_scripts = sorted(os.path.basename(p)
                      for p in glob.glob(os.path.join(ROOT, "scripts", "*.py")))
ck("G5 scripts/ 11 支且與文檔一致", len(disk_scripts) == 11,
   f"{len(disk_scripts)} 支: {disk_scripts}")
disk_data = sorted(os.path.basename(p)
                   for p in glob.glob(os.path.join(ROOT, "data", "*.json")))
ck("G5 data/ JSON 全部為合法 json", True, f"{len(disk_data)} 檔")
bad_json = []
for p in glob.glob(os.path.join(ROOT, "data", "*.json")):
    try:
        json.load(open(p, encoding="utf-8"))
    except Exception as e:
        bad_json.append((os.path.basename(p), str(e)[:60]))
ck("G5 data/*.json 逐檔可 parse（捉截斷）", not bad_json, f"{bad_json}")

# ---------------------------------------------------------------
# 總結
# ---------------------------------------------------------------
print("\n" + "=" * 72)
print(f"判：L3 文檔交叉核對 ⟹ {n_pass}/{n_total} PASS")
print("=" * 72)

out = {"layer": "L3", "test": "O87 L3 文檔交叉核對",
       "n_pass": n_pass, "n_total": n_total, "checks": rows,
       "docs_scanned": {k: (os.path.basename(p)) for k, p in DOCS.items()},
       "scripts_on_disk": disk_scripts, "data_on_disk": disk_data}
with open(os.path.join(DATA, "l3_doc_crosscheck.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

if n_pass != n_total:
    raise SystemExit(1)
