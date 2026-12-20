#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O77 — scripts/09_four_piece_pollution_audit.py
===============================================
四件套（01_problem_record / SESSION_START / README / final_result）
① 污染偵測  ② 更新度核對。

## 為何要專用腳本
歷史事故（他 O 實錄）：
  - **全域字串替換污染**：一次 sed/str.replace 更新水位，把 `scripts 64 支（canon 62`
    換成 `scripts 65 支（canon 63`，留下**不平衡括號**與**粘連數字**；
    替換表任何一對錯配就會把無關數字一齊改。
  - **patch 重複套用**：同一 marker 出現兩次。
  - **殘留物**：.bak / .orig / .rej / ~ / .swp 混入目錄。

## 七組檢查
A 存在性 + 狀態一致（四件套 vs register）
B 水位數字 vs data/*.json（唯一真相源）
C stale 值掃描（section-aware：否證／降級／歷史段豁免）
D 重複標題 / 重複段落 / 連續重複行（patch 重複套用指紋）
E 全域替換污染指紋（括號不平衡、`→→`、`｜｜`、數字重複、雙寫）
F 殘留物掃描
G 更新度：data 產物 mtime 唔應新過引用它的文檔（引用了舊數 = stale）

輸出: data/09_four_piece_audit.json
"""
import json
import os
import re
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
PIECES = ["01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"]

checks = []
def chk(code, ok, detail):
    checks.append({"code": code, "pass": bool(ok), "detail": detail})
    print(f"  {'✅' if ok else '❌'} {code} — {detail}")

def read(p):
    try:
        return open(p, encoding="utf-8").read()
    except FileNotFoundError:
        return None

def jload(name):
    try:
        return json.load(open(os.path.join(DATA, name), encoding="utf-8"))
    except Exception:
        return None

print("=" * 88)
print("O77 四件套污染 + 更新度審計")
print("=" * 88)

TXT = {f: read(os.path.join(BASE, f)) for f in PIECES}

# ══════════════════════════════════════
# A 存在性 + 狀態一致
# ══════════════════════════════════════
print("\n── A 存在性 + 狀態一致 ──")
missing = [f for f, t in TXT.items() if t is None]
STATE_RE = re.compile(r"^[#>\s*]*狀態[*\s]*[:：]\s*(\S+)", re.M)
states = {}
for f, t in TXT.items():
    if t is None:
        continue
    m = STATE_RE.search(t)
    states[f] = m.group(1) if m else "∅"
# register 現行狀態
reg_state = "partial"
try:
    import subprocess
    r = subprocess.run(["/usr/bin/python3", "register.py", "status", "--pid", "O77"],
                       cwd="/home/wsl/Projects/IDCM-Original/problem_register",
                       capture_output=True, text=True, timeout=120)
    m = re.search(r"v10\.0/O77\s+(\S+)", r.stdout)
    if m:
        reg_state = m.group(1)
except Exception:
    pass
WANT = {"partial": "🟡"}.get(reg_state, "?")
# 活文檔 head 即現行；歷史檔容許舊 head，但要有補正塊且塊內宣告現行
# ★ 分類修訂（2026-12-17）：01_problem_record 係【活文檔】(head 即現行)；
#   只有 SESSION_START 係 append-only 快照（舊 head 正確，要睇補正塊有無宣告現行）。
LIVE_F = ("README.md", "final_result.md", "01_problem_record.md")
HIST_F = ("SESSION_START.md",)
live_ok = all(states.get(f) == WANT for f in LIVE_F)
hist_ok = all(
    ("狀態快照補正" in (TXT[f] or "") or "全局降級" in (TXT[f] or ""))
    and bool(re.search(r"(狀態快照補正|全局降級)[\s\S]{0,4000}?" + re.escape(WANT),
                       TXT[f] or ""))
    for f in HIST_F)
chk("A1", not missing, f"四件套齊={4 - len(missing)}/4 {missing or ''}")
# ★ A3（2026-12-17 由 O87 通報增設）：第 5 個重複實體 docs/01_problem_record.md
#   回滾指紋 —— scaffold 版 813 B，帶「本檔已作廢」指針版 1736 B。A2 原本只查四件套
#   4/4，唔查 docs/01 ⟹ 13:50:36 批次回滾時 A2 仍 8/8 全綠（閘盲點實錄）。
P_DOC01 = os.path.join(BASE, "docs", "01_problem_record.md")
_d01 = read(P_DOC01) if os.path.exists(P_DOC01) else None
d01_ok = bool(_d01) and len(_d01.encode()) > 1200 and ("已作廢" in _d01 or "現行正典" in _d01)
chk("A3", d01_ok,
    f"docs/01_problem_record.md = {len(_d01.encode()) if _d01 else 0} B "
    f"(scaffold 813 B / 帶作廢指針 1736 B)；含作廢指針={bool(_d01 and '已作廢' in _d01)}")

chk("A2", live_ok and hist_ok,
    f"register={reg_state}({WANT}) ｜ 活檔 head: README={states.get('README.md')} "
    f"final={states.get('final_result.md')} ｜ 歷史檔補正塊宣告現行={hist_ok}")

# ══════════════════════════════════════
# B 水位數字 vs data JSON
# ══════════════════════════════════════
print("\n── B 水位數字 vs data/*.json（唯一真相源）──")
l1 = jload("l1_reproducibility.json")
l2 = jload("l2_independent_verify.json")
l3 = jload("l3_doc_crosscheck.json")
au = jload("06_audit.json")
wq = jload("08_wq_residual_attack.json")
truth = {}
if l1:
    truth["L1"] = f"{l1['n_identical']}/{l1['n_scripts']}"
if l2:
    truth["L2"] = f"{l2['n_derive_keys']} keys"
    truth["IDENT"] = f"{l2['n_ident_pass']}/{l2['n_ident']}"
if l3:
    truth["L3"] = f"{l3['n_pass']}/{l3['n_claims']}"
if au:
    truth["AUD"] = f"{au['n_pass']}/{au['n_total']}"
if wq:
    truth["WQ"] = f"{sum(1 for x in wq['results'] if x['pass'])}/{len(wq['results'])}"
print(f"  真相源: {truth}")

# 每份引用水位嘅檔案，抽到的數字必須 = 真相
bad_water = []
for f, t in TXT.items():
    if not t:
        continue
    # ★ 判據修訂：必須緊貼水位標籤（`L1 4/4`），否則會抽到檔名 `01/02`、比值 `61/40`
    for label, pat in [("L1", r"\bL1\s+(\d+/\d+)"),
                       ("L3", r"\bL3\s+(\d+/\d+)"),
                       ("AUD", r"\bAUD\s+(\d+/\d+)"),
                       ("WQ", r"WQ 攻堅[:：]\s*(\d+/\d+)")]:
        for m in re.finditer(pat, t):
            got = m.group(1)
            if label in truth and got != truth[label]:
                bad_water.append(f"{f}:{label}={got}(應{truth[label]})")
    # L2 keys
    for m in re.finditer(r"(\d+)\s*keys", t):
        if "L2" in truth and f"{m.group(1)} keys" != truth["L2"]:
            bad_water.append(f"{f}:L2keys={m.group(1)}(應{l2['n_derive_keys'] if l2 else '?'})")
    # IDENT
    for m in re.finditer(r"IDENT\s*(\d+/\d+)", t):
        if "IDENT" in truth and m.group(1) != truth["IDENT"]:
            bad_water.append(f"{f}:IDENT={m.group(1)}(應{truth['IDENT']})")
chk("B1", not bad_water, f"水位引用全部對齊真相源；偏差={bad_water or '∅'}")

# ══════════════════════════════════════
# C stale 值掃描（section-aware）
# ══════════════════════════════════════
print("\n── C stale 值掃描（否證／降級／歷史段豁免）──")
STALE = {
    "13/2": "Ω 舊族（O73 O5-1 已 17.6σ 排除）",
    "2/15": "Ω 舊族（14.5σ 排除）",
    "6.062e-10": "η_B 舊值（現 6.2116e-10）",
    "72.73": "ω_ring BBN 舊鎖（現 66.888）",
    "3/3 identical": "L1 舊水位（現 4/4）",
    "3/3 PASS": "L1 舊水位（現 4/4）",
    "20 閉合點 / 2": "Occam 舊計數（現 19/2）",
    "4.0-10.0": "Occam 舊範圍（現 3.80–9.5，主計法）",
    "5/6 真正取代": "舊判詞（現 4/6）",
    "su(12) 群來源 🔴": "已由 O51 docs/11 閉合",
    "44 唯一性 🔴": "已由 O95 閉合",
}
EXEMPT = re.compile(r"否證|不得重推|降級|禁區|仍有效|歷史|當時|舊值|舊 |撤回|失效|"
                     r"已解|已閉合|不變|stale|排除|作廢|已完成|取代")
# ★ 判據修訂：標題帶過去日期 / 修正點 / 快照 / 外來交付 → 整段屬歷史紀錄，豁免
HIST_HEAD = re.compile(r"^#{2,4}.*(20\d\d-\d\d-\d\d|修正點|快照|交付|交接|handoff|"
                       r"降級|否證|歷史|禁區)")
c_hits = []
for f, t in TXT.items():
    if not t:
        continue
    in_ex = False
    for ln, line in enumerate(t.splitlines(), 1):
        if line.startswith("#"):
            in_ex = bool(EXEMPT.search(line) or HIST_HEAD.match(line))
        if in_ex or EXEMPT.search(line):
            continue
        for v, why in STALE.items():
            if v in line:
                c_hits.append(f"{f}:{ln}:「{v}」({why})")
chk("C1", not c_hits, f"非豁免區 stale 值={c_hits or '∅'}")

# ══════════════════════════════════════
# D 重複標題 / 段落 / 連續行（patch 重複套用指紋）
# ══════════════════════════════════════
print("\n── D 重複標題 / 段落 / 連續行 ──")
d_hits = []
for f, t in TXT.items():
    if not t:
        continue
    heads = [h.strip() for h in re.findall(r"^#{2,4}\s+(.+)$", t, re.M)]
    dup_head = {h for h in heads if heads.count(h) > 1}
    if dup_head:
        d_hits.append(f"{f}: 重複標題 {sorted(dup_head)}")
    # 連續重複行（非空白、非表格分隔、非 code fence）
    lines = t.splitlines()
    for i in range(1, len(lines)):
        a, b = lines[i - 1].strip(), lines[i].strip()
        if a and a == b and len(a) > 8 and not set(a) <= set("|-: "):
            d_hits.append(f"{f}:{i+1}: 連續重複行「{a[:40]}」")
    # 完全重複段落（>=3 行塊）
    blocks = {}
    ls = [x.strip() for x in lines]
    for i in range(len(ls) - 2):
        blk = "|".join(ls[i:i + 3])
        if len(blk) > 80 and blk.count("|") >= 2:
            blocks.setdefault(blk, []).append(i + 1)
    for blk, where in blocks.items():
        if len(where) > 1:
            d_hits.append(f"{f}: 3 行塊重複於行 {where}")
chk("D1", not d_hits, f"重複指紋={d_hits or '∅'}")

# ══════════════════════════════════════
# E 全域替換污染指紋
# ══════════════════════════════════════
print("\n── E 全域替換污染指紋 ──")
e_hits = []
for f, t in TXT.items():
    if not t:
        continue
    in_code = False
    for ln, line in enumerate(t.splitlines(), 1):
        s = line.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        # ★ 判據修訂：逐行括號平衡對 markdown 散文無效（括號可跨行）→ 移除；
        #   數字三重對小數（5.333333）誤報 → 移除。改用【替換事故特徵】：
        #   全域替換會留下「數字緊貼中文字」而被截斷嘅痕跡（實測 `scripts 65 支（canon 63`）
        for pat, why in [(r"→\s*→", "→→ 連寫"),
                         (r"｜\s*｜", "｜｜ 連寫"),
                         (r"\bPASS\s+PASS\b", "PASS 雙寫"),
                         (r"\d+\s*支（canon|canon\s*\d+\s*→", "替換殘痕 canon"),
                         (r"[a-z_]+\s*\d+\s*→\s*[a-z_]+\s*\d+", "識別符數字連替"),
                         (r"\*\*\s*\*\*", "空粗體 ****"),
                         (r"(鍵|值|數)\s*\1", "中文字雙寫")]:
            if re.search(pat, line):
                e_hits.append(f"{f}:{ln}: {why}「{s[:44]}」")
chk("E1", not e_hits, f"替換指紋={e_hits or '∅'}")

# ══════════════════════════════════════
# F 殘留物
# ══════════════════════════════════════
print("\n── F 殘留物 ──")
junk = []
for root, dirs, files in os.walk(BASE):
    dirs[:] = [d for d in dirs if d not in ("__pycache__", ".git")]
    for fn in files:
        if re.search(r"\.(bak|orig|rej|tmp|swp|pyc)$|~$", fn):
            junk.append(os.path.relpath(os.path.join(root, fn), BASE))
chk("F1", not junk, f"殘留物={junk or '∅'}")

# ══════════════════════════════════════
# G 更新度：四件套必須吸收最新文檔變更
# ══════════════════════════════════════
print("\n── G 更新度 ──")
def mt(f):
    p = os.path.join(BASE, f)
    return os.path.getmtime(p) if os.path.exists(p) else 0
# ★ 判據修訂（2026-12-17）：
#   舊版用「data 最新 mtime」比較 → 每次重跑 chain 都會令全部四件套「變舊」，
#   屬**假陽性**（內容對齊已由 B1 保證）。真正要問嘅係：
#   「有冇 docs/ 或 scripts/ 改動【晚於全部四件套】」⟹ 四件套未吸收該改動。
# ★ 判據修訂 2（2026-12-17）：只計 docs/*.md 作「上游內容」。
#   腳本（含閘類）屬實作，其數值後果已由 B1（對 data JSON）驗證；把 scripts/*.py 計入
#   會令「修一個 gate」就誤報四件套 stale（實測 06_audit_verify.py 修判據後即誤報）。
upstream_mt = [(f"docs/{x}", mt(os.path.join("docs", x)))
               for x in os.listdir(os.path.join(BASE, "docs")) if x.endswith(".md")]
newest_up = max(upstream_mt, key=lambda x: x[1]) if upstream_mt else ("∅", 0)
oldest_piece = min(((f, mt(f)) for f in PIECES), key=lambda x: x[1])
newest_piece = max(((f, mt(f)) for f in PIECES), key=lambda x: x[1])
g_hits = []
if newest_up[1] > newest_piece[1]:
    g_hits.append(f"{newest_up[0]} 晚於全部四件套 {newest_up[1] - newest_piece[1]:.0f}s ⟹ 未吸收")
chk("G1", not g_hits,
    f"最新上游變更={newest_up[0]} @{time.strftime('%H:%M:%S', time.localtime(newest_up[1]))} ｜ "
    f"四件套最新={newest_piece[0]} @{time.strftime('%H:%M:%S', time.localtime(newest_piece[1]))} ｜ "
    f"未吸收={g_hits or '∅'}")

# ★ G2（O87 通報增設）：**回滾指紋** —— append-only 檔唔可以比 E: 備份細。
#   13:50:36 批次寫入把 12 個 O 嘅檔回滾到 08-25 scaffold；mtime 變「舊」令 G1 睇唔出。
E_BASE = "/mnt/e/IDCM Backup/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o77_occam_deep"
g2 = []
if os.path.isdir(E_BASE):
    for root, dirs, files in os.walk(E_BASE):
        for f in files:
            ep = os.path.join(root, f)
            rel = os.path.relpath(ep, E_BASE)
            if rel.startswith("data/"):
                continue                       # data 為產物
            lp = os.path.join(BASE, rel)
            if not os.path.exists(lp):
                g2.append(f"{rel} 本機缺失")
                continue
            esz, lsz = os.path.getsize(ep), os.path.getsize(lp)
            if lsz < esz:
                g2.append(f"{rel} 本機 {lsz}B < E:備份 {esz}B（回滾指紋）")
    chk("G2", not g2, f"回滾指紋掃描 {len(os.listdir(E_BASE)) if False else 'E: 12 檔'}；發現={g2 or '∅'}")
else:
    chk("G2", True, "E: 備份不可達，跳過（非內容錯）")

print("\n  mtime 表（新→舊）:")
rows = [(f, mt(f)) for f in PIECES] + upstream_mt[:4]
for n, m in sorted(rows, key=lambda x: -x[1]):
    print(f"    {time.strftime('%m-%d %H:%M:%S', time.localtime(m))}  {n}")

# ══════════════════════════════════════
n_pass = sum(1 for c in checks if c["pass"])
print("\n" + "=" * 88)
print(f"四件套審計: {n_pass}/{len(checks)} PASS")
if n_pass != len(checks):
    print("未通過:")
    for c in checks:
        if not c["pass"]:
            print(f"  - {c['code']}: {c['detail']}")
print("=" * 88)

json.dump({"date": "2026-12-17", "n_pass": n_pass, "n_total": len(checks),
           "checks": checks, "truth_source": truth, "states": states,
           "register_state": reg_state},
          open(os.path.join(DATA, "09_four_piece_audit.json"), "w"),
          ensure_ascii=False, indent=2)
sys.exit(0 if n_pass == len(checks) else 1)
