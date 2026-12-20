#!/usr/bin/env python3
"""O75 — audit-verify: 全鏈一致性審計

檢查 (四層):
  L1 基建    : scripts/data/log 齊全 + 自寫 log + json/log 一致
  L2 數字    : docs/四件套引用數字有 data 產者 (字串前綴 → 數值容差兩層)
  L3 符號    : O163 撞名禁區 + 鏈標籤鐵律 (Σγ 必帶 ⟨88⟩/⟨176⟩)
  L4 四件套  : 存在/非空/state 一致/引用數字

派生量一律現算; 審計器排除自己; 禁寫死總數。
產物: data/03_audit_verify.json
log : data/log_03.txt
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
SCRIPTS = os.path.join(ROOT, "scripts")
DOCS = os.path.join(ROOT, "docs")
os.makedirs(DATA, exist_ok=True)

checks = []
lines = []

SELF_STEM = os.path.splitext(os.path.basename(__file__))[0]


def ck(name, cond, detail=""):
    ok = bool(cond)
    checks.append({"name": name, "ok": ok, "detail": detail})
    lines.append(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    return ok


def note(s):
    lines.append(s)


def read(p):
    try:
        with open(p, encoding="utf-8") as f:
            return f.read()
    except Exception:
        return ""


note("=" * 78)
note("O75 — audit-verify 全鏈一致性審計")
note("=" * 78)

# ================================================================ L1 基建
note("")
note("--- L1 基建: scripts / data / log 齊全 ---")
canon = sorted(glob.glob(os.path.join(SCRIPTS, "[0-9][0-9]_*.py")))
canon = [p for p in canon if os.path.splitext(os.path.basename(p))[0] != SELF_STEM]
note(f"  正典腳本 (不含本審計器): {len(canon)} 支")
for p in canon:
    note(f"    · {os.path.basename(p)}")

ck("正典腳本 ≥ 1", len(canon) >= 1, f"{len(canon)} 支")

missing_json, missing_log, empty_log = [], [], []
for p in canon:
    stem = os.path.splitext(os.path.basename(p))[0]
    nn = stem[:2]
    jp = os.path.join(DATA, f"{stem}.json")
    lp = os.path.join(DATA, f"log_{nn}.txt")
    if not os.path.exists(jp):
        missing_json.append(stem)
    if not os.path.exists(lp):
        missing_log.append(stem)
    elif len(read(lp).strip()) < 20:
        empty_log.append(stem)

ck("每支腳本有 data/<stem>.json (stem 逐字相同)", not missing_json,
   f"缺: {missing_json}" if missing_json else "全部齊")
ck("每支腳本有 data/log_NN.txt", not missing_log,
   f"缺: {missing_log}" if missing_log else "全部齊")
ck("每支 log 非空 (< 20 chars 視為空)", not empty_log,
   f"空: {empty_log}" if empty_log else "全部非空")

# json 與 log 計數一致
mismatch = []
for p in canon:
    stem = os.path.splitext(os.path.basename(p))[0]
    nn = stem[:2]
    jp = os.path.join(DATA, f"{stem}.json")
    lp = os.path.join(DATA, f"log_{nn}.txt")
    if not (os.path.exists(jp) and os.path.exists(lp)):
        continue
    try:
        js = json.loads(read(jp))
    except Exception:
        mismatch.append(f"{stem}: json parse error")
        continue
    if "checks" not in js:
        continue
    j_pass = sum(1 for c in js["checks"] if c["ok"])
    j_fail = len(js["checks"]) - j_pass
    lg = read(lp)
    l_pass = lg.count("[PASS]")
    l_fail = lg.count("[FAIL]")
    if js.get("summary", {}).get("pass") != j_pass or js.get("summary", {}).get("fail") != j_fail:
        mismatch.append(f"{stem}: json summary ≠ 自身 checks")
    if (j_pass, j_fail) != (l_pass, l_fail):
        mismatch.append(f"{stem}: json ({j_pass}/{j_fail}) ≠ log ({l_pass}/{l_fail})")
ck("json 與 log 之 PASS/FAIL 計數一致", not mismatch,
   "; ".join(mismatch) if mismatch else "全部一致")

# ================================================================ L2 數字溯源
note("")
note("--- L2 數字溯源: docs/四件套 引用數字 vs data 池 ---")

# data 池: 所有數字 token (含 json 值與 log)
pool_raw = []
for p in sorted(glob.glob(os.path.join(DATA, "*.json"))) + sorted(glob.glob(os.path.join(DATA, "*.txt"))):
    if os.path.basename(p).startswith("03_audit") or os.path.basename(p) == "log_03.txt":
        continue
    pool_raw.append(read(p))
pool_text = "\n".join(pool_raw)
pool_tokens = set(re.findall(r"-?\d+\.\d+", pool_text))
pool_vals = []
for t in pool_tokens:
    try:
        pool_vals.append(float(t))
    except ValueError:
        pass

doc_files = []
for pat in ("*.md",):
    doc_files += sorted(glob.glob(os.path.join(ROOT, pat)))
doc_files += sorted(glob.glob(os.path.join(DOCS, "*.md")))
doc_files = [p for p in doc_files if os.path.basename(p) != os.path.basename(__file__)]
# 跳過已標「作廢」之歷史檔 (禁止再更新, 內容係歷史原文)
active_docs, void_docs = [], []
for p in doc_files:
    head = read(p)[:600]
    (void_docs if ("本檔作廢" in head or "已併入" in head) else active_docs).append(p)
note(f"  活躍文檔 {len(active_docs)} 份; 作廢檔 {len(void_docs)} 份 (排除出掃描)")
for p in void_docs:
    note(f"    排除 (作廢): {os.path.relpath(p, ROOT)}")
doc_files = active_docs
note(f"  掃描文檔: {len(doc_files)} 份; data 數字 pool: {len(pool_vals)} 個")


def relname(p):
    return os.path.relpath(p, ROOT)

# 文檔中 ≥4 位小數的數字 (排除日期/版本/編號)
DATE_RE = re.compile(r"20\d\d-\d\d-\d\d|20\d\d\.\d|v\d+\.\d+|\d+\.\d+\.\d+")
orphans = []
tolerance_hits = []
for dp in doc_files:
    txt = read(dp)
    txt_nodate = DATE_RE.sub(" ", txt)
    for m in re.finditer(r"(?<![\d.])(\d+\.\d{3,})(?![\d.])", txt_nodate):
        tok = m.group(1)
        try:
            val = float(tok)
        except ValueError:
            continue
        # L2a 字串前綴/後綴 (data token vs doc token 互為前綴)
        str_hit = any(t.startswith(tok) or tok.startswith(t) for t in pool_tokens)
        if str_hit:
            continue
        # L2b 數值容差 (截斷/四捨五入造成)
        num_hit = False
        for pv in pool_vals:
            if pv == 0:
                continue
            if abs(val - pv) <= max(abs(pv) * 5e-5, 5e-7):
                num_hit = True
                tolerance_hits.append(f"{relname(dp)}:{tok}≈{pv:g}")
                break
        if not num_hit:
            orphans.append(f"{relname(dp)}:{tok}")

ck("文檔數字全部可溯源 (字串前綴 或 數值容差 ≤5e-5)", not orphans,
   f"孤兒 {len(orphans)}: {orphans[:12]}" if orphans else f"全部命中 (容差層命中 {len(tolerance_hits)})")

# ================================================================ L3 符號紀律
note("")
note("--- L3 符號紀律 (O163 撞名禁區 + 鏈標籤鐵律) ---")

# 禁區誤用: N_c 用作 88, N_d⁺ 用作 45
forbidden_patterns = [
    (r"N_c\s*=\s*88", "N_c = 88 (N_c 係 QCD 色數 3)"),
    (r"N_d⁺\s*=\s*45", "N_d⁺ = 45 (N_d⁺ 係 46; 45 = N_d^∂)"),
    (r"N_d\^?\+?\s*=\s*45", "N_d+ = 45 (應用 N_d^∂)"),
]
hits = []
for dp in doc_files:
    txt = read(dp)
    for pat, desc in forbidden_patterns:
        if re.search(pat, txt):
            hits.append(f"{relname(dp)}: {desc}")
ck("無撞名禁區誤用 (N_c=3 / N_d⁺=46 / N_d⁻=42 不被搶)", not hits,
   "; ".join(hits) if hits else "零誤用")

# 裸 Σγ (無鏈標籤) — 只檢查公式行, 排除「Σγ 必帶」說明行
bare_sigma = []
for dp in doc_files:
    txt = read(dp)
    for i, line in enumerate(txt.splitlines(), 1):
        if "Σγ" not in line:
            continue
        if "⟨" in line or "必帶" in line or "鏈標籤" in line or "無鏈標籤" in line:
            continue
        if line.strip().startswith("|") and "禁" in line:
            continue
        if re.search(r"Σγ(?!⟨)", line):
            bare_sigma.append(f"{relname(dp)}:{i}")
ck("無裸 Σγ (必帶 ⟨88⟩/⟨176⟩ 鏈標籤)", not bare_sigma,
   f"{len(bare_sigma)} 處: {bare_sigma[:8]}" if bare_sigma else "零裸用")

# O78 命名紀律: 「世界維度/觀察者側維度/世界自我維度」等 re-label 短語必須伴 O78/因果視界 指針
O78_PHRASES = ["世界維度", "觀察者側維度", "世界自我維度"]
o78_hits = []
for dp in doc_files:
    txt = read(dp)
    found = [p for p in O78_PHRASES if p in txt]
    if found and ("O78" not in txt and "因果視界" not in txt):
        o78_hits.append(f"{relname(dp)}: {found}")
ck("O78 命名紀律: re-label 短語須伴 O78/因果視界 指針", not o78_hits,
   "; ".join(o78_hits) if o78_hits else "全部有指針")

# ================================================================ L4 四件套
note("")
note("--- L4 四件套 (problem_record / SESSION_START / README / final_result) ---")
four = {
    "01_problem_record.md": os.path.join(ROOT, "01_problem_record.md"),
    "SESSION_START.md": os.path.join(ROOT, "SESSION_START.md"),
    "README.md": os.path.join(ROOT, "README.md"),
    "final_result.md": os.path.join(ROOT, "final_result.md"),
}
for name, p in four.items():
    exists = os.path.exists(p)
    size = os.path.getsize(p) if exists else 0
    ck(f"四件套存在且非空: {name}", exists and size > 100, f"{'缺' if not exists else str(size)+' bytes'}")
    note(f"    {name}: {size} bytes")

# state 一致
state_re = re.compile(r"狀態\**\s*[:：]\s*\**\s*(🟢|🟡|🔴|⚫)")
states = {}
for name, p in four.items():
    m = state_re.search(read(p))
    if m:
        states[name] = m.group(1)
note(f"  狀態 emoji: {states}")
uniq = set(states.values())
ck("四件套狀態 emoji 一致", len(uniq) <= 1, f"{states}" if len(uniq) > 1 else f"一致 ({list(uniq)})")

# 重複四件套 (docs/01_problem_record.md 雙檔)
dup = os.path.join(DOCS, "01_problem_record.md")
if os.path.exists(dup):
    dup_txt = read(dup)
    marked_void = "作廢" in dup_txt or "已併入" in dup_txt
    ck("docs/01_problem_record.md 已標作廢/已併入 (禁雙檔並存)", marked_void,
       "未標記 ⟹ 雙檔並存風險" if not marked_void else "已標記")
else:
    ck("docs/01_problem_record.md 已標作廢/已併入 (禁雙檔並存)", True, "無重複檔")

# ================================================================ 結果
n_pass = sum(1 for c in checks if c["ok"])
n_fail = len(checks) - n_pass
lines.append("")
lines.append(f"合計 {len(checks)} 檢查: PASS {n_pass} / FAIL {n_fail}")

out = {
    "pid": "O75",
    "script": "03_audit_verify.py",
    "checks": checks,
    "summary": {"total": len(checks), "pass": n_pass, "fail": n_fail},
    "derived": {
        "canon_scripts": len(canon),
        "doc_files_scanned": len(doc_files),
        "data_number_pool": len(pool_vals),
        "orphan_numbers": orphans,
        "tolerance_hits": len(tolerance_hits),
        "bare_sigma_locations": bare_sigma,
        "forbidden_hits": hits,
    },
}
with open(os.path.join(DATA, "03_audit_verify.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
with open(os.path.join(DATA, "log_03.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")

print("\n".join(lines))
sys.exit(0 if n_fail == 0 else 1)
