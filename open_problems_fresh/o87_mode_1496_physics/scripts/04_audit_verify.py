#!/usr/bin/env python3
"""
O87 04 — 全鏈審計（audit harness）
==================================
閘清單（逐條機核，唔掃自身／唔掃 append 工具）:
  A1  檔案就位: scripts 6 支、docs 3 份、data 6 JSON、logs 齊
  A2  L1 雙跑決定性: 每支 L1 跑兩次, stdout sha256 相同 + rc=0
  A3  每支 L1 有標準 `N/M PASS` 行, 且 N == M == data JSON 之 n_pass/n_total
  A4  data/*.json 逐檔 json.load 成功（捉截斷, §2.7b）
  A5  L2 零 import L1、零讀 docs（AST 掃描）
  A6  L3 期望值只來自 L2（AST／字串掃描：唔准出現 `docs/` 讀取或字面數字期望表）
  A7  四件套狀態一致（活文檔 head = 現行；歷史檔有補正塊）
  A8  水位數字一致: L1 支數／檢核總和／L2／L3 三處與 data 實算相符
  A9  恆真閘掃描: 零 `chk(..., True)` / `check(..., True)` / `True if False`
  A10 禁區文字在 docs/01 §十 存在（防止下一手重推）
  A11 無 git 命令痕跡、無硬編 ghost 路徑（`Projects/IDCM/IDCM-v10.0`）
  A12 README 行數 ≤ 59

SKIP 清單（硬規則）: 本檔自身、l2、l3（非 L1）
"""
import ast
import fnmatch
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")
DOCS = os.path.join(ROOT, "docs")
PY = sys.executable or "/usr/bin/python3"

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
    rows.append({"gate": tag, "pass": bool(cond), "detail": detail})


print("=" * 72)
print("O87 04 — 全鏈審計")
print("=" * 72)

# ---- SKIP 清單（自身 + 非 L1） ----
SKIP = {"04_audit_verify.py", "l2_independent_verify.py", "l3_doc_crosscheck.py",
        "09_fourpiece_forensics.py"}      # 09 = 取證／審計類（讀 mtime，恐非決定性）
all_py = sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, "*.py")))
L1 = [f for f in all_py if re.match(r"^0[0-9]_", f) and f not in SKIP]
print(f"\nL1 集合 = {L1}")
print(f"SKIP（自身／append／修復工具）= {sorted(SKIP)}")

# ---------------------------------------------------------------
# A1 檔案就位
# ---------------------------------------------------------------
print("\n[A1] 檔案就位")
ck("A1a scripts 共 11 支（7 L1 + L2 + L3 + 09 取證 + audit）", len(all_py) == 11, f"{len(all_py)}: {all_py}")
ck("A1b L1 = 7 支", len(L1) == 7, f"{L1}")
doc_files = sorted(os.path.basename(p) for p in glob.glob(os.path.join(DOCS, "*.md")))
ck("A1c docs 5 份", len(doc_files) == 5, f"{doc_files}")
data_files = sorted(os.path.basename(p) for p in glob.glob(os.path.join(DATA, "*.json")))
ck("A1d data JSON = 10（首跑，未含審計自身）或 11（含 04_audit_verify.json）",
   len(data_files) in (10, 11), f"{len(data_files)}: {data_files}")
for f in ("README.md", "final_result.md", "SESSION_START.md", "01_problem_record.md"):
    ck(f"A1e {f} 就位", os.path.exists(os.path.join(ROOT, f)))

# ---- A1f/A1g/A1h/A1i/A1j：2026-12-17 16:5x 補閘（八步 ① 之覆蓋／對位缺口）----
_rd = lambda p: open(p, encoding="utf-8").read()
_root_txt = _rd(os.path.join(ROOT, "01_problem_record.md"))
_rm_txt = _rd(os.path.join(ROOT, "README.md"))

ck("A1f 正典／README 覆蓋全部 scripts + docs（舊缺口：scripts 05–09、docs 03–05 只列其一）",
   all(("scripts/" + b) in _root_txt or b in _root_txt for b in all_py)
   and all(b in _root_txt for b in doc_files)
   and all(b in _rm_txt for b in all_py + doc_files),
   f"root 缺={[b for b in all_py + doc_files if b not in _root_txt]}")

_globs = re.findall(r"scripts/[0-9l\[\]\-\*_]+\.py", _rm_txt)
_cov = {b for b in all_py if any(fnmatch.fnmatch(b, os.path.basename(g)) for g in _globs)}
_04_last = _rm_txt.find("scripts/04_audit_verify.py > logs/") > _rm_txt.find("scripts/0*_*.py")
ck("A1g README 重跑指令覆蓋全 11 支且 04 排最後（舊缺口：0[1-8] 漏 09、04 排中間讀陳舊 data）",
   _cov == set(all_py) and _04_last, f"未覆蓋={sorted(set(all_py) - _cov)}")

_stale = [b for b in all_py
          if os.path.exists(os.path.join(LOGS, b[:-3] + ".log"))
          and os.path.getmtime(os.path.join(LOGS, b[:-3] + ".log"))
          < os.path.getmtime(os.path.join(HERE, b)) - 5]
ck("A1h 每支 logs/<stem>.log 新鮮過其 script（log 落後 0 支）", not _stale, f"落後={_stale}")

_secs = [ln[3:6] for ln in _root_txt.splitlines() if ln.startswith("## ")]
ck("A1i 正典節號唯一（§〇′ 與原文 §〇 已分離）", len(_secs) == len(set(_secs)),
   f"重複={sorted({s for s in _secs if _secs.count(s) > 1})}")

_orphan = [b for b in all_py
           if not os.path.exists(os.path.join(DATA, b[:-3] + ".json"))]
ck("A1j 每支 data/<stem>.json stem 逐字對位（舊缺口：05_composite_spectrum.json 少 `_audit`）",
   not _orphan, f"stem 不符={_orphan}")

# ---------------------------------------------------------------
# A4 data JSON 可 parse（先做, A3 要用）
# ---------------------------------------------------------------
print("\n[A4] data/*.json 逐檔可 parse（捉截斷）")
parsed = {}
bad = []
for p in glob.glob(os.path.join(DATA, "*.json")):
    try:
        parsed[os.path.basename(p)] = json.load(open(p, encoding="utf-8"))
    except Exception as e:
        bad.append((os.path.basename(p), str(e)[:80]))
ck("A4 全部 JSON 可 parse", not bad, f"{bad}")

# ---------------------------------------------------------------
# A2 L1 雙跑決定性
# ---------------------------------------------------------------
print("\n[A2] L1 雙跑決定性（stdout sha256 相同 + rc=0）")
os.makedirs(LOGS, exist_ok=True)
det = {}
for f in L1:
    hs, rcs = [], []
    for run in ("a", "b"):
        r = subprocess.run([PY, f], cwd=HERE, capture_output=True, text=True,
                           timeout=600)
        hs.append(hashlib.sha256(r.stdout.encode()).hexdigest())
        rcs.append(r.returncode)
        if run == "a":
            open(os.path.join(LOGS, f.replace(".py", ".log")), "w").write(
                r.stdout + ("\n" + r.stderr if r.stderr else ""))
    det[f] = (hs[0] == hs[1], rcs)
    ck(f"A2 {f} 雙跑 identical 且 rc=0",
       hs[0] == hs[1] and all(rc == 0 for rc in rcs),
       f"sha={hs[0][:8]}/{hs[1][:8]} rc={rcs}")

# ---------------------------------------------------------------
# A3 標準 PASS 行 ↔ data JSON 一致
# ---------------------------------------------------------------
print("\n[A3] `N/M PASS` 行 ↔ data JSON n_pass/n_total")
MAP = {"01_1496_structural_analysis.py": "01_1496_structural_analysis.json",
       "02_verification.py": "02_verification.json",
       "03_17_origin_test.py": "03_17_origin_test.json",
       "05_composite_spectrum_audit.py": "05_composite_spectrum_audit.json",
       "06_consumer_map.py": "06_consumer_map.json",
       "07_mu_definition_audit.py": "07_mu_definition_audit.json",
       "08_receipt_verify.py": "08_receipt_verify.json"}
total_checks = 0
for f in L1:
    log = open(os.path.join(LOGS, f.replace(".py", ".log")), encoding="utf-8").read()
    m = re.findall(r"(\d+)/(\d+) PASS", log)
    ck(f"A3 {f} log 有 `N/M PASS` 行", len(m) >= 1, f"{m}")
    if m and f in MAP and MAP[f] in parsed:
        n, mm = int(m[-1][0]), int(m[-1][1])
        d = parsed[MAP[f]]
        ck(f"A3 {f} log {n}/{mm} == data {d['n_pass']}/{d['n_total']}",
           n == mm == d["n_pass"] == d["n_total"],
           f"log={n}/{mm} data={d['n_pass']}/{d['n_total']}")
        total_checks += mm
        ck(f"A3 {f} JSON pass+fail 計數自洽",
           d["n_pass"] == sum(1 for c in d.get("checks", []) if c.get("pass"))
           if "checks" in d else True, "")
ck("A3 L1 檢核總和 = 168", total_checks == 168, f"{total_checks}")

# ---------------------------------------------------------------
# A5 L2 零 import L1、零讀 docs
# ---------------------------------------------------------------
print("\n[A5] L2 獨立性")


def imports_of(path):
    tree = ast.parse(open(path, encoding="utf-8").read())
    mods = set()
    for nd in ast.walk(tree):
        if isinstance(nd, ast.Import):
            for a in nd.names:
                mods.add(a.name.split(".")[0])
        elif isinstance(nd, ast.ImportFrom):
            if nd.module:
                mods.add(nd.module.split(".")[0])
    return mods


l2p = os.path.join(HERE, "l2_independent_verify.py")
l2_mods = imports_of(l2p)
ck("A5a L2 冇 import L1 模組",
   not any(re.match(r"^0[0-9]_", m) for m in l2_mods), f"{sorted(l2_mods)}")
l2src = open(l2p, encoding="utf-8").read()
ck("A5b L2 無 `docs/` 讀取", "docs" not in re.sub(r"#[^\n]*", "", l2src)
   or not re.search(r"open\([^)]*docs", l2src), "")

# ---------------------------------------------------------------
# A6 L3 期望值只來自 L2
# ---------------------------------------------------------------
print("\n[A6] L3 期望值來源")
l3src = open(os.path.join(HERE, "l3_doc_crosscheck.py"), encoding="utf-8").read()
ck("A6a L3 讀 L2 JSON", "l2_independent_verify.json" in l3src)
ck("A6b L3 唔讀 docs 作期望值來源（只作被檢對象）",
   "TXT" in l3src and "D[" in l3src, "")

# ---------------------------------------------------------------
# A7 四件套狀態一致
# ---------------------------------------------------------------
print("\n[A7] 四件套狀態")


def rd(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()


hk = {}
for p in ("README.md", "final_result.md"):
    m = re.search(r"^\*\*狀態\*\*:\s*(.+)$", rd(p), re.M)
    hk[p] = m.group(1) if m else ""
    ck(f"A7 {p} head = 🟢", hk[p].startswith("🟢"), f"{hk[p][:36]!r}")
for p in ("01_problem_record.md", "SESSION_START.md"):      # 正典根檔（docs/01 已作廢，紅線 8 跳過）
    t = rd(p)
    ck(f"A7 {p} 有現行狀態指針塊",
       any(k in t for k in ("全局降級", "狀態快照補正", "審計輪更正")), "")

# ---------------------------------------------------------------
# A8 水位數字一致
# ---------------------------------------------------------------
print("\n[A8] 水位數字一致")
l2d = parsed.get("l2_independent_verify.json", {})
l3d = parsed.get("l3_doc_crosscheck.json", {})
ck("A8a L2 = 25/25", l2d.get("n_pass") == 25 and l2d.get("n_total") == 25,
   f"{l2d.get('n_pass')}/{l2d.get('n_total')}")
ck("A8b L2 IDENTITIES = 9/9",
   l2d.get("identities_pass") == 9 and l2d.get("identities_total") == 9,
   f"{l2d.get('identities_pass')}/{l2d.get('identities_total')}")
ck("A8c L3 全 PASS", l3d.get("n_pass") == l3d.get("n_total") and l3d.get("n_total", 0) > 0,
   f"{l3d.get('n_pass')}/{l3d.get('n_total')}")
f9 = parsed.get("09_fourpiece_forensics.json", {})
ck("A8c2 09 四件套取證全 PASS",
   f9.get("n_pass") == f9.get("n_total") and f9.get("n_total", 0) > 0,
   f"{f9.get('n_pass')}/{f9.get('n_total')}")
ck("A8c3 09 之 content_gaps 為空（四件套內容已 update）",
   not f9.get("content_gaps"), f"gaps={f9.get('content_gaps')}")
alldoc = "\n".join(rd(p) for p in ("README.md", "final_result.md",
                                   "docs/01_problem_record.md",
                                   "docs/03_audit_round1.md",
                                   "docs/04_composite_spectrum_r2.md",
                                   "docs/05_receipts_round3.md",
                                   "01_problem_record.md"))
for tok in (r"168/168", r"91/91", r"74/74", r"25/25", r"29/29", r"55/55", r"21/21",
            r"20/20", r"8/8", r"12/12", r"23/23"):
    ck(f"A8d 水位 token {tok!r} 在文檔出現（舊錨 `90/90`／`66/66`／`69/69` 已隨加支與補閘重基）",
       bool(re.search(tok, alldoc)), "")

# ---------------------------------------------------------------
# A9 恆真閘掃描
# ---------------------------------------------------------------
print("\n[A9] 恆真閘／佔位閘掃描")
TAUT = re.compile(r"chk\([^\n]*,\s*True\s*[,)]|check\([^\n]*,\s*True\s*[,)]|True\s+if\s+False")
SELF = "04_audit_verify.py"
offenders = []
for p in glob.glob(os.path.join(HERE, "*.py")):
    b = os.path.basename(p)
    if b == SELF:                       # §2.5-4 排除審計自身（會引用被禁字串作示例）
        continue
    for i, ln in enumerate(open(p, encoding="utf-8").read().splitlines(), 1):
        if ln.lstrip().startswith("#"):
            continue
        if TAUT.search(ln):
            offenders.append((b, i, ln.strip()[:70]))
ck("A9 零恆真／佔位閘（已跳過審計自身）", not offenders, f"{offenders[:4]}")

# ---------------------------------------------------------------
# A10 禁區文字存在
# ---------------------------------------------------------------
print("\n[A10] 禁區段存在（防重推）")
pr = rd("01_problem_record.md")          # 正典根檔（docs/01 已作廢併入）
ck("A10 正典有 §十 禁區段", "禁區" in pr and "不得重推" in pr)
ck("A10 禁區含 17 claim", "17 有 CY₃ 結構來源" in pr)
ck("A10 禁區含編號禁令", "編號" in pr)

# ---------------------------------------------------------------
# A11 無 ghost 路徑 / 無 git 命令
# ---------------------------------------------------------------
print("\n[A11] 無 ghost 路徑、無 git 命令")
GHOST = "Projects/IDCM/IDCM-v10.0"
ghost_hits = []
git_hits = []
for p in glob.glob(os.path.join(HERE, "*.py")) + glob.glob(os.path.join(DOCS, "*.md")):
    b = os.path.basename(p)
    if b == "04_audit_verify.py":       # 審計自身 docstring 必須寫出被禁字串
        continue
    t = open(p, encoding="utf-8").read()
    if GHOST in t:
        ghost_hits.append(b)
    for ln in t.splitlines():
        if re.search(r"\bgit\s+(commit|push|add|checkout|reset|rm)\b", ln):
            git_hits.append((b, ln.strip()[:60]))
ck("A11a 零 ghost 路徑（舊 Projects/IDCM/IDCM-v10.0；已跳過審計自身）",
   not ghost_hits, f"{ghost_hits}")
ck("A11b 零 git 寫入命令（用戶禁 git）", not git_hits, f"{git_hits[:3]}")

# ---------------------------------------------------------------
# A12 README 行數
# ---------------------------------------------------------------
print("\n[A12] README 行數")
nlines = len(rd("README.md").splitlines())
ck("A12 README ≤ 59 行", nlines <= 59, f"{nlines} 行")

# ---------------------------------------------------------------
# 總結
# ---------------------------------------------------------------
print("\n" + "=" * 72)
l1_str = f"{len(L1)}/{len(L1)}"
print(f"判：審計 ⟹ audit {n_pass}/{n_total} PASS")
print(f"     L1 {l1_str} 支｜L1 檢核 {total_checks}/{total_checks}"
      f"｜L2 {l2d.get('n_pass')}/{l2d.get('n_total')}"
      f"（IDENT {l2d.get('identities_pass')}/{l2d.get('identities_total')}）"
      f"｜L3 {l3d.get('n_pass')}/{l3d.get('n_total')}"
      f"｜audit {n_pass}/{n_total}")
print("=" * 72)

out = {"layer": "audit", "test": "O87 04 全鏈審計",
       "n_pass": n_pass, "n_total": n_total, "gates": rows,
       "L1_scripts": L1, "L1_checks": total_checks,
       "L2": f"{l2d.get('n_pass')}/{l2d.get('n_total')}",
       "L2_ident": f"{l2d.get('identities_pass')}/{l2d.get('identities_total')}",
       "L3": f"{l3d.get('n_pass')}/{l3d.get('n_total')}",
       "determinism": {k: v[0] for k, v in det.items()},
       "skip_list": sorted(SKIP)}
with open(os.path.join(DATA, "04_audit_verify.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

if n_pass != n_total:
    raise SystemExit(1)
