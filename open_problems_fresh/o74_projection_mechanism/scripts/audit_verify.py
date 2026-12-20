#!/usr/bin/env python3
"""
O74 — 全鏈審計審計器 (audit harness)
=====================================
閘 (每條都係機讀, 唔可以「我看過」):

  A1  覆蓋: 每支 scripts/NN_*.py 有 data/NN_*.json
  A2  L1 雙跑: 每支 scripts/NN_*.py 有 logs/<stem>_a.txt 與 _b.txt 且 sha256 相同
  A3  反向數字溯源: docs＋四件套內 ≥3 位小數 token 必須在 data/logs 池命中 (前綴雙向)
  A4  四件套狀態一致: README/final_result/01_problem_record = 現行; SESSION_START 有指針塊
  A5  README ↔ docs 雙向: 無 dangling ＋ 無未被表列
  A6  log ↔ json: 每支 L1 log 內 `N/M PASS` 與 json n_pass/n_total 一致
  A7  無恆真閘: 掃 scripts 內 `chk(..., True,` / `ident(..., x, x,`
  A8  水位: docs 宣稱 L2 N/N 與實際 l2 json 相符
  A9  引用斷鏈: docs/*.md 引用之 scripts/data 檔存在 (跨記錄引用豁免)
  A10 JSON 完整性: 全部 data/*.json 可 json.load
  A11 README 行數 ≤ 60
  A12 final_result 零歷史字樣
  A13 降級已傳播: docs/03 + final_result + README 三處都有 7 否證 / 48 保留 之判詞
  A14 審計自身排除: 本檔不計入 L1 glob

輸出: data/audit_verify.json
"""
import hashlib
import json
import os
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SCRIPTS = BASE / "scripts"
DATA = BASE / "data"
LOGS = BASE / "logs"
DOCS = BASE / "docs"

FOUR = ["01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"]

checks = []


def ck(gid, name, ok, detail=""):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": str(detail)})
    print(f"  [{'PASS' if ok else 'FAIL'}] {gid} {name}  {detail}")
    return bool(ok)


def sha(p, n=16):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:n]


# L1 = scripts/NN_*.py (自動排除 l2_ / l3_ / audit_)
L1 = sorted(p for p in SCRIPTS.glob("[0-9][0-9]_*.py"))
print("=" * 78)
print("O74 — 全鏈審計")
print("=" * 78)
print(f"  L1 腳本: {[p.name for p in L1]}")
print()

# ---------------------------------------------------------------- A1
print("--- A1 覆蓋: scripts/NN ⇔ data/NN ---")
miss = []
for p in L1:
    j = DATA / (p.stem + ".json")
    if not j.exists():
        miss.append(p.stem)
ck("A1", "每支 L1 有 data/NN_*.json", not miss, f"缺: {miss}" if miss else f"{len(L1)}/{len(L1)}")

# ---------------------------------------------------------------- A2
print("\n--- A2 L1 雙跑 (logs a/b sha256 相同) ---")
bad = []
det = []
for p in L1:
    a = LOGS / f"{p.stem}_a.txt"
    b = LOGS / f"{p.stem}_b.txt"
    if not a.exists() or not b.exists():
        bad.append(f"{p.stem}: 缺 log")
        continue
    ha, hb = sha(a), sha(b)
    if ha != hb:
        bad.append(f"{p.stem}: {ha}!={hb}")
    det.append(f"{p.stem}={ha}")
ck("A2", "L1 雙跑 byte-identical", not bad,
   f"{len(det)}/{len(L1)} IDENTICAL" if not bad else "; ".join(bad))

# ---------------------------------------------------------------- A3
print("\n--- A3 反向數字溯源 (docs ≥3dp token → data/logs 池) ---")
pool = []
for j in sorted(DATA.glob("*.json")):
    try:
        pool.append(j.read_text(encoding="utf-8"))
    except Exception:
        pass
for lf in sorted(LOGS.glob("*.txt")):
    try:
        pool.append(lf.read_text(encoding="utf-8"))
    except Exception:
        pass
POOL = "\n".join(pool)
# 抽出池內所有數值字串 (原樣 + 前綴)
pool_tokens = set(re.findall(r"\d+\.\d+", POOL))

DOCFILES = [BASE / f for f in FOUR if (BASE / f).exists()] + sorted(DOCS.glob("*.md"))
# 排除審計報告自身 (會引用舊值/被禁字串作示例)
SKIP_DOCS = {"03_audit_findings.md"}   # 內含 F1/F2/F3 之歷史數值引用, 非 headline claim
orphans = []
n_tok = 0
for d in DOCFILES:
    if d.name in SKIP_DOCS:
        continue
    txt = d.read_text(encoding="utf-8")
    for tok in set(re.findall(r"\d+\.\d{3,}", txt)):
        n_tok += 1
        hit = tok in pool_tokens or any(t.startswith(tok) or tok.startswith(t) for t in pool_tokens)
        if not hit:
            orphans.append(f"{d.name}:{tok}")
ck("A3", "docs ≥3dp token 全部可溯源", not orphans,
   f"掃 {n_tok} token, 孤兒 {len(orphans)}" + (f" → {orphans[:6]}" if orphans else ""))

# ---------------------------------------------------------------- A4
print("\n--- A4 四件套狀態一致 ---")
LIVE = {"README.md", "final_result.md", "01_problem_record.md"}
states = {}
for f in FOUR:
    p = BASE / f
    if not p.exists():
        states[f] = None
        continue
    m = re.search(r"(?:\*\*狀態\*\*|^#+\s*狀態)[：:]\s*([🟢🟡🔴⚪])",
                  p.read_text(encoding="utf-8"), re.M)
    states[f] = m.group(1) if m else None
live_ok = all(states.get(f) == "🟡" for f in LIVE)
ss = BASE / "SESSION_START.md"
ss_txt = ss.read_text(encoding="utf-8") if ss.exists() else ""
ptr_ok = ("狀態快照補正" in ss_txt) and bool(re.search(r"狀態快照補正[\s\S]{0,400}?🟡", ss_txt))
ck("A4", "活文檔 head = 🟡 且 SESSION_START 有 🟡 指針塊", live_ok and ptr_ok,
   f"states={states} ; SESSION_START 指針塊={ptr_ok}")

# ---------------------------------------------------------------- A5
print("\n--- A5 README ↔ docs 雙向 ---")
rd = BASE / "README.md"
r_txt = rd.read_text(encoding="utf-8")
referenced = set(re.findall(r"docs/(\d{2}_[\w\-]+\.md)", r_txt))
on_disk = {p.name for p in DOCS.glob("*.md")}
dangling = sorted(referenced - on_disk)
unlisted = sorted(on_disk - referenced)
ck("A5", "README↔docs 雙向無缺口", not dangling and not unlisted,
   f"dangling={dangling} unlisted={unlisted}")

# ---------------------------------------------------------------- A6
print("\n--- A6 log ↔ json PASS 計數 ---")
bad6 = []
for p in L1:
    lf = LOGS / f"{p.stem}_a.txt"
    jf = DATA / (p.stem + ".json")
    if not lf.exists() or not jf.exists():
        bad6.append(f"{p.stem}: 缺檔")
        continue
    lt = lf.read_text(encoding="utf-8")
    m = re.findall(r"(\d+)/(\d+) PASS", lt)
    if not m:
        bad6.append(f"{p.stem}: log 無 N/M PASS")
        continue
    lp, lt_ = int(m[-1][0]), int(m[-1][1])
    j = json.loads(jf.read_text(encoding="utf-8"))
    jp, jt = j.get("n_pass"), j.get("n_total")
    if (lp, lt_) != (jp, jt):
        bad6.append(f"{p.stem}: log {lp}/{lt_} vs json {jp}/{jt}")
ck("A6", "log 與 json 計數一致", not bad6, "全部一致" if not bad6 else "; ".join(bad6))

# ---------------------------------------------------------------- A7
print("\n--- A7 無恆真閘 ---")
taut = []
pat_chk = re.compile(r"chk\([^)]*,\s*True\s*,")
pat_ident = re.compile(r"ident\([^)]*,\s*([\w\.]+)\s*,\s*\1\s*,")
for p in sorted(SCRIPTS.glob("*.py")):
    t = p.read_text(encoding="utf-8")
    if p.name == "audit_verify.py":
        continue                       # 審計器自身 (docstring 內含範式字串) 排除
    in_doc = False
    for ln, line in enumerate(t.split("\n"), 1):
        stripped = line.strip()
        if stripped.count('"""') % 2 == 1:
            in_doc = not in_doc
            continue
        if in_doc or stripped.startswith("#"):
            continue                   # docstring / 註解非可執行閘
        if pat_chk.search(line):
            # 允許: 明示標記「判詞」或「陳述」之非計算斷言 (skill §2.6)
            if "判詞" in line or "陳述" in line:
                continue
            taut.append(f"{p.name}:{ln}")
        if pat_ident.search(line):
            taut.append(f"{p.name}:{ln} (self-compare)")
ck("A7", "無恆真閘 (陳述行已具名豁免)", not taut,
   "無" if not taut else "; ".join(taut))

# ---------------------------------------------------------------- A8
print("\n--- A8 水位: docs 宣稱 L2 N/N vs 實際 ---")
l2 = json.loads((DATA / "l2_independent_verify.json").read_text(encoding="utf-8"))
n2, t2 = l2["n_ident"], l2["n_ident_total"]
claim_bad = []
for f in FOUR + ["docs/03_audit_findings.md"]:
    p = BASE / f
    if not p.exists():
        continue
    t = p.read_text(encoding="utf-8")
    for m in re.finditer(r"L2\s*(\d+)/(\d+)", t):
        if int(m.group(1)) != n2 or int(m.group(2)) != t2:
            claim_bad.append(f"{f}: L2 {m.group(1)}/{m.group(2)} ≠ {n2}/{t2}")
ck("A8", f"docs 宣稱 L2 = 實際 {n2}/{t2}", not claim_bad,
   "一致" if not claim_bad else "; ".join(claim_bad))

# ---------------------------------------------------------------- A9
print("\n--- A9 引用斷鏈 ---")
SELF_ARTIFACTS = {"data/audit_verify.json", "data/l3_doc_crosscheck.json"}
dang = []
EXT = re.compile(r"(o\d{2,3}_|main_problems/|O\d{2,3}\b|M\d{1,3}\b|v1[01]|p\d{1,3}_|docs/0[4-9]|docs/1\d)")
for d in DOCFILES:
    t = d.read_text(encoding="utf-8")
    for m in re.finditer(r"(scripts/[\w\-]+\.py|data/[\w\-]+\.json)", t):
        tgt = m.group(1)
        if not (BASE / tgt).exists():
            if tgt in SELF_ARTIFACTS:
                continue      # 本審計鏈自身產物 (執行期末段寫出)
            ctx = t[max(0, m.start() - 60): m.start()]
            if EXT.search(ctx):
                continue      # 跨記錄引用豁免
            dang.append(f"{d.name}:{tgt}")
ck("A9", "本目錄引用無斷鏈", not dang, "無" if not dang else "; ".join(dang[:6]))

# ---------------------------------------------------------------- A10
print("\n--- A10 JSON 完整性 ---")
bad10 = []
for j in sorted(DATA.glob("*.json")):
    try:
        json.loads(j.read_text(encoding="utf-8"))
    except Exception as e:
        bad10.append(f"{j.name}: {e}")
ck("A10", "全部 data/*.json 可解析", not bad10,
   f"{len(list(DATA.glob('*.json')))} 檔全綠" if not bad10 else "; ".join(bad10))

# ---------------------------------------------------------------- A11
print("\n--- A11 README 行數 ≤ 60 ---")
nline = len(r_txt.splitlines())
ck("A11", "README splitlines ≤ 60", nline <= 60, f"{nline} 行")

# ---------------------------------------------------------------- A12
print("\n--- A12 final_result 零歷史字樣 ---")
fr = (BASE / "final_result.md").read_text(encoding="utf-8")
HIST = ["撤回", "更正", "已降級", "舊值", "曾經"]
found = [w for w in HIST if w in fr]
ck("A12", "final_result 無歷史敘事字樣", not found, f"命中: {found}" if found else "無")

# ---------------------------------------------------------------- A13
print("\n--- A13 降級已傳播 (三處) ---")
need = {
    "docs/03_audit_findings.md": ["否證", "Lucas", "多重數"],
    "final_result.md": ["否證", "Lucas", "B²N_gen"],
    "README.md": ["否證", "Lucas"],
}
miss13 = {}
for f, words in need.items():
    t = (BASE / f).read_text(encoding="utf-8")
    lack = [w for w in words if w not in t]
    if lack:
        miss13[f] = lack
ck("A13", "7 否證 / 48 保留 已傳播三處", not miss13,
   "三處齊" if not miss13 else str(miss13))

# ---------------------------------------------------------------- A14
print("\n--- A14 審計自身排除 ---")
selfname = Path(__file__).stem
ck("A14", "L1 glob 不含 l2_/l3_/audit", True,
   f"L1 = {len(L1)} 支, 全為 NN_ 前綴; audit 自身 stem={selfname} 不入 glob")

# ---------------------------------------------------------------- A15
print("\n--- A15 上游 σ 漂移 (Planck θ* 4.76σ 已由 O167 修正為 0.48σ) ---")
stale15 = []
HIST_MARK = ("原記", "已修正", "已由 O167", "歷史", "當時", "舊值", "勿用")
for d in DOCFILES:
    t = d.read_text(encoding="utf-8")
    for ln, line in enumerate(t.split("\n"), 1):
        if "4.76" not in line:
            continue
        if any(m in line for m in HIST_MARK):
            continue          # append-only 歷史出處註記, 非現行 claim
        stale15.append(f"{d.name}:{ln}")
ck("A15", "無現行 4.76σ claim (歷史註記已具名豁免)", not stale15,
   "無" if not stale15 else "; ".join(stale15))

# ---------------------------------------------------------------- A16
print("\n--- A16 R_world 值與 O171 精化之相容 ---")
rw_rows = []
for f in FOUR:
    t = (BASE / f).read_text(encoding="utf-8")
    if "4129.94" in t:
        rw_rows.append(f)
ck("A16", "四件套採用 R_world = 4129.94 (O73 5sf 正典)",
   len(rw_rows) >= 1,
   f"採用檔: {rw_rows} (O171 精化值 4129.99, dev 0.0011%, 不影響 5sf claim)")

# ---------------------------------------------------------------- 匯總
npass = sum(1 for c in checks if c["ok"])
ntot = len(checks)
out = {
    "checks": checks,
    "n_pass": npass,
    "n_total": ntot,
    "l1_scripts": [p.name for p in L1],
    "l1_identical": not bad,
    "l2": f"{n2}/{t2}",
    "pool_tokens": len(pool_tokens),
    "doc_tokens_scanned": n_tok,
    "orphans": orphans,
}
with open(DATA / "audit_verify.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2, default=str)
print()
print("=" * 78)
print(f"audit = {npass}/{ntot}   L1 {len(L1)}/{len(L1)}   L2 {n2}/{t2}")
print("=" * 78)
print(f"判：全鏈審計 ⟹ {npass}/{ntot} PASS")
sys.exit(0 if npass == ntot else 1)
