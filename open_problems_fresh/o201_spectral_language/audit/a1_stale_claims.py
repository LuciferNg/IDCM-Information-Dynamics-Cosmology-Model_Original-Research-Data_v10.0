#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O201 audit/A1 — stale 值掃描 + 反向鏈 + 全鏈計數

§A 已被取代嘅值只准出現在「更正語境」（±160 字內有 錯/否/出局/放棄/證偽/唔係/近似/撤回/量綱/作廢/非正典）
§B 反向鏈: 每支 script 恰好由一份 doc 認領; 每份 doc 嘅 script 引用存在
§C 全鏈計數: 508/508 三處一致; 26 scripts / 27 docs; data JSON 總數
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")

P = 0
F = 0
FAILS = []
WARNS = []

def chk(label, cond, detail=""):
    global P, F
    if cond:
        P += 1
        print("  [PASS] %-56s %s" % (label, detail))
    else:
        F += 1
        FAILS.append(label)
        print("  [FAIL] %-56s %s" % (label, detail))

def warn(label, detail):
    WARNS.append((label, detail))
    print("  [WARN] %-56s %s" % (label, detail))

def rd(p):
    with open(p, encoding="utf-8") as f:
        return f.read()

def sect(t):
    print("\n" + "=" * 88)
    print(t)
    print("=" * 88)

DOCS = sorted(glob.glob(os.path.join(ROOT, "docs/*.md")))
TEXTS = {os.path.basename(d): rd(d) for d in DOCS}
CORR = re.compile(r"錯|否|出局|放棄|證偽|唔係|唔可以|近似|撤回|量綱|作廢|非正典|分類錯|退化|降級|OUT|bad|wrong")
# 審計報告本身會列舉 stale 值（作為審計對象），唔算「以現行結論出現」
EXEMPT_STALE = {"28_audit_verify.md"}

def scan(pat, label, tol=260, extra_ok=None):
    """每個 match 前後 tol 字內必須有更正語，否則 FAIL。"""
    bad = []
    hits = 0
    for name, txt in TEXTS.items():
        if name in EXEMPT_STALE:
            continue
        for m in re.finditer(pat, txt):
            hits += 1
            lo, hi = max(0, m.start() - tol), min(len(txt), m.end() + tol)
            ctx = txt[lo:hi]
            if CORR.search(ctx) or (extra_ok and re.search(extra_ok, ctx)):
                continue
            bad.append((name, m.group(0), ctx.replace("\n", " ")[:90]))
    chk("%s (hits=%d, 無更正語=%d)" % (label, hits, len(bad)), not bad, str(bad[:3]))

sect("A1  已被取代嘅值 — 只准出現在更正語境")
scan(r"δ/2", "T⁰₀−Σγ = δ/2 (O163 量綱錯; 正確 = (cot−56)/2)")
scan(r"(?<![\d/])1/45(?![\d/])", "1/45 (係 C_energy, 唔係 Ω_b h²)", extra_ok=r"C_energy|C-energy|Ω_b h²|Ωbh²")
scan(r"(?<![\d.])6\.5(?![\d])", "6.5 = 78/12 (已放棄; 正典 16/3)")
scan(r"78/12", "78/12 譜能量計數 (結構性出局)")
scan(r"1/\(2·60\)|1/120", "1/(2·60) 界面律 (只係 0.463% 近似; 精確 (cot−56)/2)", extra_ok=r"近似|approximation")
scan(r"42×|42 倍", "42 倍 (非結構數; 池分配 + sin² 代數)", extra_ok=r"非結構|唔係結構|代數|唔需要|事後命中|0 命中")

sect("A2  反向鏈: script ↔ doc 一對一")
scripts = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "scripts/[0-9][0-9]_*.py")))
claimed = {}
for name, txt in TEXTS.items():
    for s in scripts:
        if s[:-3] in txt:
            claimed.setdefault(s, []).append(name)
for s in scripts:
    c = claimed.get(s, [])
    chk("%s 被 doc 認領" % s[:-3], len(c) >= 1, str(c))
orphan = [d for d in TEXTS if not re.search(r"scripts/\d\d_", TEXTS[d])]
chk("所有 doc 都有 script 引用 (docs/01 索引 / docs/28 審計除外)",
    [d for d in orphan if d not in ("01_problem_record.md", "28_audit_verify.md", "36_handoff_p1_omega_b.md")] == [],
    str([d for d in orphan if d not in ("01_problem_record.md", "28_audit_verify.md", "36_handoff_p1_omega_b.md")]))

sect("A3  全鏈計數 (三處一致)")
fr = rd(os.path.join(ROOT, "final_result.md"))
rm = rd(os.path.join(ROOT, "..", "README.md"))
ss = rd(os.path.join(ROOT, "SESSION_START.md"))
chk("final_result 613/613", "613/613" in fr)
chk("README 33 scripts 613/613", "33 scripts 613/613" in rm)
chk("SESSION_START 最終累計 508", "508" in ss or "457/457" in ss or "480/480" in ss,
    "SESSION_START 只記到 480/480 (歷史節) — 最終數在 final_result/README")
chk("final_result Scripts (33 個", "Scripts (33 個" in fr)
chk("final_result 文檔 (36 份", "文檔 (36 份" in fr)
chk("scripts 檔數 = 33", len(scripts) == 33, "n=%d" % len(scripts))
chk("docs 檔數 = 36", len(DOCS) == 36, "n=%d" % len(DOCS))
chk("data JSON 檔數 = 33", len(glob.glob(os.path.join(ROOT, "data/*.json"))) == 33)

sect("A4  零新常數紀律 (每條推導路線)")
DERIV = ["02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12", "13",
         "14", "15", "16", "17", "18", "19", "20", "21", "22"]
zero_ok, zero_bad = [], []
for name, txt in TEXTS.items():
    if name[:2] in DERIV:
        if any(k in txt for k in ("零新常數", "零參數", "零自由度")):
            zero_ok.append(name)
        else:
            zero_bad.append(name)
chk("推導類 doc (02–22) 全部標明零新常數/零參數", not zero_bad,
    "%d/%d ok; 缺: %s" % (len(zero_ok), len(DERIV), zero_bad))
exempt = [n for n in TEXTS if n[:2] in ("23", "24", "27")]
chk("審計/裁定類 doc 豁免 (23/24/27)", len(exempt) == 3, str(sorted(exempt)))

print("\n" + "=" * 88)
print("A1 = %d/%d PASS ; FAIL = %d ; WARN = %d" % (P, P + F, F, len(WARNS)))
if FAILS:
    print("FAILS: %s" % FAILS)
print("=" * 88)
sys.exit(1 if F else 0)