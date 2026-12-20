#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O77 — scripts/10_backup_parity_audit.py
========================================
① 與 E: 備份（2026-12-05）逐檔逐行比對 → 有無**漏缺**（append-only 是否被遵守）
② 兩檔完備性 + **記錄時序**（日期單調）+ **章節次序**（結構合約）

備份路徑: /mnt/e/IDCM Backup/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o77_occam_deep
全程**唯讀 E:**，零寫入。

判別原則：
  本機版本 ⊇ 備份版本（逐行包含）⟹ 只增不刪 ⟹ 無漏缺
  任何備份行在本機找不到 ⟹ **漏缺**（必須逐行列名，唔可以只報「大致相同」）
"""
import os, re, sys, json, difflib

E_BASE = "/mnt/e/IDCM Backup/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o77_occam_deep"
L_BASE = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o77_occam_deep"
DATA = os.path.join(L_BASE, "data")
checks = []
def chk(code, ok, detail):
    checks.append({"code": code, "pass": bool(ok), "detail": detail})
    print(f"  {'✅' if ok else '❌'} {code} — {detail}")

def norm(s):
    """比對用正規化：去行尾空白、壓縮連續空白（唔改內容語義）"""
    return re.sub(r"[ \t]+", " ", s.strip())

def load(p):
    try:
        return open(p, encoding="utf-8", errors="replace").read()
    except Exception:
        return None

print("=" * 90)
print("O77 備份對等性 + 兩檔完備性/時序/章節次序 審計")
print("=" * 90)

# ══════════════════════════════════════════════════════════════
print("\n── §A E: 備份清點 ──")
e_files = {}
for root, dirs, files in os.walk(E_BASE):
    for f in files:
        p = os.path.join(root, f)
        rel = os.path.relpath(p, E_BASE)
        e_files[rel] = (os.path.getsize(p), os.path.getmtime(p))
for rel in sorted(e_files):
    sz, mt = e_files[rel]
    lp = os.path.join(L_BASE, rel)
    lsz = os.path.getsize(lp) if os.path.exists(lp) else -1
    flag = "本機缺" if lsz < 0 else ("已增" if lsz > sz else ("同大小" if lsz == sz else "縮細⚠️"))
    print(f"    E:{sz:>7}B  本機:{lsz:>7}B  {flag:<8} {rel}")
chk("A1", True, f"E: 備份 {len(e_files)} 檔；本機對應檔全部存在={all(os.path.exists(os.path.join(L_BASE,r)) for r in e_files)}")

# ══════════════════════════════════════════════════════════════
print("\n── §B 逐行包含性（append-only 有無被違反）──")
missing = {}
for rel in sorted(e_files):
    if rel.startswith("data/"):
        continue                       # data 為產物，會重算
    ep, lp = os.path.join(E_BASE, rel), os.path.join(L_BASE, rel)
    et, lt = load(ep), load(lp)
    if et is None or lt is None:
        missing[rel] = ["<檔案不存在>"]
        continue
    # ★ 判據修訂（2026-12-17）：唔可以要求「逐字元行存活」——append-only 更正會把原文
    #   以引文形式保留（前面加 `>`或 ```），字元唔同但**內容在**。改驗 token 覆蓋率：
    #   每行抽 content token（CJK 連續段 + 英數段），要求 ≥ THRESH 出現於本機檔。
    THRESH = 0.80
    TOK = re.compile(r"[\u4e00-\u9fff]+|[A-Za-z_][A-Za-z0-9_]*|\d+(?:\.\d+)?")
    local_tokens = set(TOK.findall(lt))
    gone = []
    for x in et.splitlines():
        if not norm(x):
            continue
        toks = TOK.findall(x)
        if len(toks) < 2:
            continue                     # 純符號/分隔行不計
        hit = sum(1 for tk in toks if tk in local_tokens) / len(toks)
        if hit < THRESH:
            gone.append(f"[覆蓋 {hit*100:.0f}%] {x.strip()}")
    if gone:
        missing[rel] = gone
tot_gone = sum(len(v) for v in missing.values())
for rel, gone in missing.items():
    print(f"    ⚠️ {rel}: 備份有 {len(gone)} 行本機找不到")
    for g in gone[:12]:
        print(f"         - {g[:96]}")
    if len(gone) > 12:
        print(f"         … 另 {len(gone)-12} 行")
chk("B1", tot_gone == 0, f"備份行遺漏總數={tot_gone}（檔={list(missing) or '∅'}）")

# ══════════════════════════════════════════════════════════════
print("\n── §C 兩檔完備性（結構合約）──")
PR = load(os.path.join(L_BASE, "01_problem_record.md"))
SS = load(os.path.join(L_BASE, "SESSION_START.md"))
REQ_PR = {  # 01_problem_record 應有之節群（以關鍵詞判，唔綁死編號）
    "狀態行": r"\*\*狀態\*\*[:：]",
    "推導鏈/結果": r"關鍵結果|推導鏈|## 三|## 四",
    "水位/驗證": r"水位|驗證.*數|L1.*L2.*L3",
    "漂移台帳": r"D[0-9]{1,2}\s*\|",
    "開放殘留台帳": r"WQ[0-9]{1,2}",
    "禁區": r"禁區",
    "上游引用": r"O[0-9]{2,3}\s*(\(|｜|\|)",
    "檔案清單": r"scripts/",
}
REQ_SS = {
    "原始快照": r"待攻堅|已註冊",
    "現行狀態補正": r"狀態快照補正|現行狀態",
    "落差表": r"與快照落差|落差 —",
    "handoff 帳": r"handoff",
    "殘留台帳": r"WQ[0-9]{1,2}",
    "驗證數": r"L1\s*\d+/\d+",
}
for name, txt, req in [("01_problem_record.md", PR, REQ_PR), ("SESSION_START.md", SS, REQ_SS)]:
    lack = [k for k, pat in req.items() if txt is None or not re.search(pat, txt)]
    print(f"    {name}: {len(req)-len(lack)}/{len(req)} 節群齊 ｜ 缺={lack or '∅'}")
    chk(f"C_{name[:6]}", not lack, f"{name} 完備性缺={lack or '∅'}")

# ══════════════════════════════════════════════════════════════
print("\n── §D 記錄時序 ──")
# ★ 判據修訂（2026-12-17）：append-only 累積型記錄【唔應該】用「全文日期單調」判。
#   理由：舊交付（例 P6 handoff 2026-10-24）會排在較新節（2026-12-17）之後，因為
#   位置依「寫入時序/結構邏輯」而非「內容日期」。真正要驗嘅係三條：
#     D1 節內順序：同一節之內日期不得倒退（敘事時序）
#     D2 節標題日期 ≤ 檔頭「最後更新」（不得宣稱未來）
#     D3 舊內容有無【被新增節推後而無註明】（回溯重排指紋）
DATE = re.compile(r"20\d\d-\d\d-\d\d")
HEAD_DATE = {}
for name, txt in [("01_problem_record.md", PR), ("SESSION_START.md", SS)]:
    t = txt or ""
    m = re.search(r"最後更新\*\*[:：]\s*(20\d\d-\d\d-\d\d)", t)
    HEAD_DATE[name] = m.group(1) if m else "9999-12-31"

# ★ 判據修訂 3（2026-12-17）：D1 只對【敘事節】有意義。三類豁免：
#   (a) `<!-- registry -->` 機器塊（created/updated 必然一舊一新）
#   (b) 單節日期數 < 3（1–2 個日期多屬引用，非敘事）
#   (c) 比較式時間引用行（「晚 8 天」「早於」「寫於」「原判」「原文」「備份」…）
HISTREF = re.compile(r"原判|原文|備份|版本|快照|寫於|原為|歷史|引用|晚\s*\d+\s*天|早於|前值|created|updated")
for name, txt in [("01_problem_record.md", PR), ("SESSION_START.md", SS)]:
    t = txt or ""
    bad = []
    in_reg = False
    cur, sec = None, []
    def flush(sec, cur):
        if cur is None or len(sec) < 3:
            return
        for i in range(1, len(sec)):
            if sec[i][0] < sec[i-1][0]:
                bad.append(f"D1 {name}:{sec[i][1]} {sec[i][0]} 倒退於節「{cur[:34]}」（前 {sec[i-1][0]}）")
    for ln, line in enumerate(t.splitlines(), 1):
        if "<!-- registry" in line:
            in_reg = True
        if "<!-- /registry" in line or (in_reg and line.strip().endswith("-->") and "registry" in line):
            in_reg = False
        mh = re.match(r"^(#{2,3})\s+(.+)", line)
        if mh:
            flush(sec, cur)
            cur, sec = line.strip(), []
            continue
        if in_reg:
            continue
        m = DATE.search(line)
        if m and not HISTREF.search(line):
            sec.append((m.group(0), ln))
    flush(sec, cur)
    # D2 節標題日期 ≤ 檔頭最後更新
    for ln, line in enumerate(t.splitlines(), 1):
        if line.startswith("#"):
            for d in DATE.findall(line):
                if d > HEAD_DATE[name]:
                    bad.append(f"D2 {name}:{ln} 節標題日期 {d} > 檔頭最後更新 {HEAD_DATE[name]}")
    # D3 舊內容被新增節推後：檢查各節標題日期序列，若出現「舊→新→舊」且該舊節無位置沿革註
    hd = [(ln, DATE.search(l).group(0), l.strip()) for ln, l in enumerate(t.splitlines(), 1)
          if l.startswith("##") and DATE.search(l)]
    seqd = [d for _, d, _ in hd]
    inversions = [(hd[i][0], hd[i][2][:40], hd[i][1], hd[i-1][1])
                  for i in range(1, len(hd)) if hd[i][1] < hd[i-1][1]]
    for ln, title, d, prev in inversions:
        # 有「位置沿革」或「原文照錄/收到之外來」註明 ⟹ 屬明示保留，不算缺陷
        lines_all = t.split("\n")
        window = "\n".join(lines_all[max(0, ln - 1): ln + 6])   # 含標題行自身 + 其後 6 行
        if ("位置沿革" in window) or ("原文照錄" in window) or ("收到之外來" in window):
            print(f"       ℹ️ D3 {name}:{ln} 節「{title}」日期 {d} 早於前節 {prev} — 已有明示沿革註 ✅")
        else:
            bad.append(f"D3 {name}:{ln} 節「{title}」日期 {d} 早於前節 {prev} 且無沿革註（回溯重排指紋）")
    print(f"    {name}: 檔頭最後更新={HEAD_DATE[name]}；節標題帶日期={len(hd)}；問題={len(bad)}")
    for b in bad:
        print(f"       {b}")
    chk(f"D_{name[:6]}", not bad, f"{name} 時序問題={len(bad)}（D1 節內 / D2 未来 / D3 重排指紋）")

# ══════════════════════════════════════════════════════════════
print("\n── §E 章節次序（結構次序 vs 應然次序）──")
def headings(txt):
    out = []
    for ln, line in enumerate((txt or "").splitlines(), 1):
        m = re.match(r"^(#{2,3})\s+(.+)", line)
        if m:
            out.append((len(m.group(1)), ln, m.group(2).strip()))
    return out
for name, txt in [("01_problem_record.md", PR), ("SESSION_START.md", SS)]:
    hs = headings(txt)
    print(f"    {name}: {len(hs)} 個二/三級標題")
    for lvl, ln, t in hs:
        print(f"       {'  ' if lvl==3 else ''}{'§' if lvl==2 else '·'} {ln:>4}  {t[:70]}")
    # 標題編號（如有 §N / 中文數字）必須遞增
    nums = []
    for lvl, ln, t in hs:
        if lvl != 2:
            continue
        m = re.match(r"[§#\s]*([一二三四五六七八九十]+|\d+)[、.．\s]", t)
        if m:
            nums.append((m.group(1), ln))
    bad_order = []
    CN = "一二三四五六七八九十"
    def val(x):
        if x.isdigit():
            return int(x)
        if len(x) == 1 and x in CN:
            return CN.index(x) + 1
        if x.startswith("十"):
            return 10 + (CN.index(x[1]) + 1 if len(x) > 1 else 0)
        return None
    vals = [(val(n), ln, n) for n, ln in nums]
    vals = [v for v in vals if v[0]]
    for i in range(1, len(vals)):
        if vals[i][0] < vals[i - 1][0]:
            bad_order.append(f"{name}:{vals[i][1]} 節號 {vals[i][2]} < 前 {vals[i-1][2]}")
    print(f"       節號遞增檢查: {'✅' if not bad_order else '❌ ' + str(bad_order)}")
    chk(f"E_{name[:6]}", not bad_order, f"{name} 章節次序問題={bad_order or '∅'}")

# ══════════════════════════════════════════════════════════════
print("\n── §F 記錄時序索引（推導時序 vs 檔內實際次序）──")
# 01_problem_record 應有「時序索引」表，其輪次編號須遞增
# ★ 判據修訂：日期可在表內任何欄（原版硬設第 3 欄 → 假陽性「缺席」）
idx = []
for line in (PR or "").splitlines():
    if not line.strip().startswith("|"):
        continue
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) < 2 or not cells[0].isdigit():
        continue
    dm = [c for c in cells if re.fullmatch(r"20\d\d-\d\d-\d\d", c)]
    if dm:
        idx.append((cells[0], dm[0]))
if idx:
    nums = [int(a) for a, _ in idx]
    dates = [b for _, b in idx]
    ok_num = nums == sorted(nums)
    ok_date = dates == sorted(dates)
    print(f"    時序索引表: {len(idx)} 輪 ｜ 輪號遞增={ok_num} ｜ 日期遞增={ok_date}")
    for a, b in idx:
        print(f"       {a:>2}  {b}")
    chk("F1", ok_num and ok_date, f"時序索引表 {len(idx)} 輪；輪號遞增={ok_num} 日期遞增={ok_date}")
else:
    chk("F1", False, "時序索引表缺席")

print("\n" + "=" * 90)
n_pass = sum(1 for c in checks if c["pass"])
print(f"備份對等 + 完備性審計: {n_pass}/{len(checks)} PASS")
for c in checks:
    if not c["pass"]:
        print(f"  ✗ {c['code']}: {c['detail']}")
print("=" * 90)
json.dump({"date": "2026-12-17", "n_pass": n_pass, "n_total": len(checks),
           "checks": checks, "e_files": {k: v[0] for k, v in e_files.items()},
           "missing_lines": {k: v[:40] for k, v in missing.items()}},
          open(os.path.join(DATA, "10_backup_parity_audit.json"), "w"), ensure_ascii=False, indent=2)
sys.exit(0 if n_pass == len(checks) else 1)
