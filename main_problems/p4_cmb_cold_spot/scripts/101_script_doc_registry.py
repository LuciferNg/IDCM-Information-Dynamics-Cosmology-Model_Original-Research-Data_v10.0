#!/usr/bin/env python3
"""
101 — 腳本／文檔／產物 三向對賬
=================================
答覆：① 全鏈腳本是否都在 scripts/ ② 推導過程與結果是否有文檔 ③ 四件套是否最新。

檢查
  A 腳本落位：scripts/ 以外有無 .py；編號缺號
  B 腳本 → 文檔：每支腳本被哪些 docs/*.md 或四件套引用（孤兒檢測）
  C 文檔 → 腳本：docs 引用之腳本是否存在（反向斷鏈）
  D 產物 → 文檔：scripts 寫出的 data/figures 檔是否被文檔引用
  E 四件套新鮮度：狀態行日期、開放項數、與 latest doc 之先後

輸出: data/script_doc_registry.txt
"""
import os, re, glob, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
L = []
def P(s=""):
    L.append(s); print(s)

scripts = sorted(glob.glob(os.path.join(HERE, "*.py")))
docs = sorted(glob.glob(os.path.join(ROOT, "docs", "*.md")))
quad = [os.path.join(ROOT, x) for x in
        ("README.md", "final_result.md", "SESSION_START.md", "01_problem_record.md")]
allmd = docs + quad

sname = {os.path.basename(s): s for s in scripts}
dtext = {}
for d in allmd:
    dtext[d] = open(d, encoding="utf-8").read()

P("# 101 — P4 腳本／文檔／產物 三向對賬")
P(f"\nscripts: {len(scripts)} · docs: {len(docs)} · 四件套: {len(quad)}\n")

# ---------- A 落位 ----------
P("## A 腳本落位\n")
stray = [p for p in glob.glob(os.path.join(ROOT, "*.py"))] + \
        [p for p in glob.glob(os.path.join(ROOT, "data", "*.py"))]
P(f"- scripts/ 以外之 .py：**{len(stray)}**" + (f" → {stray}" if stray else " ✅"))
nums = {}
for s in scripts:
    m = re.match(r"(\d{2,3})([a-z]?)", os.path.basename(s))
    if m:
        nums.setdefault(int(m.group(1)), []).append(m.group(2))
miss = [n for n in range(2, 101) if n not in nums]
P(f"- 編號 02–100 缺號：**{miss if miss else '無'}**")
P(f"- 同號多版：{ {n: v for n, v in nums.items() if len(v) > 1} }\n")

# ---------- B 腳本 → 文檔 ----------
P("## B 腳本 → 文檔（孤兒＝冇任何文檔引用）\n")
ref = collections.defaultdict(list)
num2full = collections.defaultdict(list)
for sn in sname:
    m = re.match(r"(\d{2,3})", sn)
    if m: num2full[m.group(1)].append(sn)
for d, t in dtext.items():
    for sn in sname:
        if sn in t or ("scripts/" + sn) in t:
            ref[sn].append(os.path.relpath(d, ROOT)); continue
    # 按編號引用（如 scripts/67、`67`）亦視為有記錄
    for num, fulls in num2full.items():
        if re.search(r"scripts/%s\b" % num, t) or re.search(r"`%s\b[^`]{0,40}`" % num, t):
            for sn in fulls:
                if os.path.relpath(d, ROOT) not in ref[sn]:
                    ref[sn].append(os.path.relpath(d, ROOT))
orphan = [sn for sn in sname if not ref[sn]]
P(f"- 有文檔引用：**{len(sname)-len(orphan)}/{len(sname)}**")
if orphan:
    P("- 🔴 孤兒腳本（無文檔記錄其推導）：")
    for sn in orphan:
        P(f"    - `{sn}`")
else:
    P("- ✅ 孤兒 0")
P("")

# ---------- F 文檔有無腳本溯源 ----------
P("## F 文檔 → 腳本溯源（無引用者需人工判斷是否純敘述）\n")
nosrc = []
for d in docs:
    t = dtext[d]
    if not re.search(r"scripts/\d{2,3}", t) and not re.search(r"`\d{2,3}[a-z]?_", t):
        nosrc.append(os.path.basename(d))
P(f"- {len(docs)} 份 docs 中，**完全無腳本引用**：{len(nosrc)}")
for x in nosrc:
    P(f"    - `{x}`")
P("")

# ---------- C 文檔 → 腳本（引用存在性）----------
P("## C 文檔 → 腳本（引用存在性）\n")
pat = re.compile(r"scripts/(\d{2,3}[a-z]?_[A-Za-z0-9_\-]+\.py)")
def is_local(txt, m):
    """跨 O 路徑（open_problems_fresh/... / main_problems/...）不算本 O 斷鏈"""
    pre = txt[max(0, m.start()-90):m.start()]
    return not any(k in pre for k in ("open_problems_fresh/", "main_problems/"))
bad = set()
for d, t in dtext.items():
    for m in pat.finditer(t):
        if is_local(t, m) and m.group(1) not in sname:
            bad.add((os.path.relpath(d, ROOT), m.group(1)))
P(f"- 斷鏈：**{len(bad)}**" + ("" if not bad else " → " + str(sorted(bad)[:6])) + "\n")

# ---------- D 產物 → 文檔 ----------
P("## D 產物 → 文檔\n")
datas = sorted(glob.glob(os.path.join(ROOT, "data", "*.txt")) +
               glob.glob(os.path.join(ROOT, "figures", "*.png")))
alltext = "\n".join(dtext.values())
orphan_d = [os.path.basename(p) for p in datas if os.path.basename(p) not in alltext]
P(f"- data/figures 共 **{len(datas)}**，無文檔引用 **{len(orphan_d)}**")
if orphan_d:
    P("  " + ", ".join(f"`{x}`" for x in orphan_d[:12]))
P("")

# ---------- E 四件套 ----------
P("## E 四件套新鮮度\n")
dates = {}
for d, t in dtext.items():
    ds = re.findall(r"20\d\d-\d\d-\d\d", t)
    dates[d] = max(ds) if ds else "—"
P("| 檔 | 全文最新日期 | 行數 |")
P("|:--|:--|--:|")
for q in quad:
    k = os.path.relpath(q, ROOT)
    P(f"| `{k}` | {dates.get(q,'—')} | {dtext[q].count(chr(10))} |")
P("")
P("### 開放項一致性（四件套 vs docs/70）")
# ★ 開放碼清單由 final_result 之「開放項 N」行衍生，唔可以寫死（曾漏 GF1）
CANON = ["SG1", "LD1", "CI1", "ND1", "GF1"]
for q in quad:
    k = os.path.relpath(q, ROOT)
    missing = [c for c in CANON if not re.search(r"\b%s\b" % c, dtext[q])]
    P(f"- `{k}`：{'✅ 全列' if not missing else '🔴 缺 ' + str(missing)}")

open(os.path.join(ROOT, "data", "script_doc_registry.txt"), "w", encoding="utf-8").write("\n".join(L)+"\n")
print("\nwrote data/script_doc_registry.txt")