#!/usr/bin/env python3
"""l3_doc_crosscheck.py — O2 文檔 claim 對賬 (L3 層, 唯讀)
==========================================================
硬規則 (skill §2):
  - 期望值只可來自 L2 (`_derived`)，禁抄 docs 內數字
  - 唔准改任何 doc
  - U+2212 歸一、e-記法、千分位、上標指數都要處理
"""
import os, re, json, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, 'data')
L2 = json.load(open(os.path.join(DATA, 'l2_independent_verify.json')))

DOCS = [
    '01_problem_record.md',
    'final_result.md',
    'NN_results.md',
    'SESSION_START.md',
    'literature_comparison.md',
    'independent_audit_20260909.md',
    'docs/06_f7_foreground_diagnosis.md',
]

SUP = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻', '0123456789-')

def norm(t):
    return t.replace('\u2212', '-').translate(SUP)

def get(doc):
    p = os.path.join(BASE, doc)
    if not os.path.exists(p):
        return None
    return norm(open(p, encoding='utf-8').read())

TEXTS = {d: get(d) for d in DOCS}

# ── CLAIMS: (doc, anchor, L2key, tol, label) ─────────────────
# ★ 2026-11-04 修正: anchor 必須係文檔真實字串；派生量（熱-冷差 20.6）文檔未直接寫
#   ⟹ 改驗原始兩值（hot_mean / cold_mean）；docs/06 T4 段無「節點數」⟹ 移除該 claim
CLAIMS = [
    ('01_problem_record.md', 'F₆', 'F6_theory_uK', 2e-3, 'F6 理論值'),
    ('01_problem_record.md', 'F₇', 'F7_theory_uK', 2e-3, 'F7 理論值'),
    ('01_problem_record.md', 'F₅', 'F5_theory_uK', 2e-3, 'F5 理論值'),
    ('final_result.md', 'Fₙ = Fib', 'F6_theory_uK', 2e-3, 'F6 理論值'),
    ('final_result.md', 'Fₙ = Fib', 'F8_theory_uK', 2e-3, 'F8 理論值'),
    ('final_result.md', 'F₆ 觀測/理論', 'F6_obs_over_theory', 5e-3, 'F6 比值'),
    ('final_result.md', 'F₇ 觀測/理論', 'F7_obs_over_theory', 5e-3, 'F7 比值'),
    ('01_problem_record.md', 'Map std', 'map_std_uK_fwhm5.0', 5e-3, '5° map σ'),
    ('01_problem_record.md', '1.0°', 'hotspot_max_masked_uK_fwhm1.0', 5e-3, '1° masked max'),
    ('01_problem_record.md', '0.5°', 'hotspot_max_masked_uK_fwhm0.5', 5e-3, '0.5° masked max'),
    ('01_problem_record.md', '3.0°', 'hotspot_max_masked_uK_fwhm3.0', 5e-3, '3° masked max'),
    ('01_problem_record.md', '5.0°', 'hotspot_max_masked_uK_fwhm5.0', 5e-3, '5° masked max'),
    ('01_problem_record.md', '熱節點平均', 'hot_mean_uK_fwhm5.0', 5e-3, '5° 熱節點均值'),
    ('final_result.md', '熱節點', 'hot_mean_uK_fwhm5.0', 5e-3, '熱節點均值'),
    ('final_result.md', '冷節點', 'cold_mean_uK_fwhm5.0', 5e-3, '冷節點均值'),
]

# 舊值掃描：真舊值才列入（2026-11-04 修正：277.6 = 277.5815 四捨五入，屬合法值；
# 631 = F₈ 正式值，屬合法值 ⟹ 兩者移出）
OLDVALS = [
    ('113.54', ['bug', '覆蓋', '非公式值', 'loop']),
    ('705.4', ['無 mask', '全天空', 'mask 失效', '未 mask']),
]
TAGWORDS = ['bug', '錯', '舊', '失效', '更正', '非公式值', '撤回', '⚠️', 'caveat', '候選', '未見', '≈']

def tokens(text):
    """抽取數值 token（含 e-記法、上標指數）"""
    out = set()
    for m in re.finditer(r'[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?', text):
        s = m.group(0)
        try:
            out.add(round(float(s), 10))
        except ValueError:
            pass
    return out

PASS = FAIL = 0
rows = []
per_doc = {}
fails = []

for doc, anchor, key, tol, label in CLAIMS:
    txt = TEXTS.get(doc)
    if txt is None:
        FAIL += 1; fails.append((doc, label, 'doc 缺失')); continue
    exp = L2.get(key)
    if exp is None:
        FAIL += 1; fails.append((doc, label, f'L2 key 缺 {key}')); continue
    exp = float(exp)
    # anchor 窗口
    idx = txt.find(norm(anchor))
    window = txt[max(0, idx - 250): idx + 350] if idx >= 0 else txt
    toks = tokens(window)
    hit = False
    for v in toks:
        if exp == 0:
            hit = (v == 0)
        else:
            rel = abs(v - exp) / abs(exp)
            if rel <= tol or abs(v - exp) <= max(tol * abs(exp), 1e-9):
                hit = True; break
    per_doc.setdefault(doc, [0, 0])
    if idx < 0:
        hit = False
        note = 'anchor 未找到'
    else:
        note = ''
    if hit:
        PASS += 1; per_doc[doc][0] += 1
        rows.append(('PASS', doc, label, exp))
    else:
        FAIL += 1; per_doc[doc][1] += 1
        fails.append((doc, label, f'exp={exp} anchor={anchor!r} {note}'))
        rows.append(('FAIL', doc, label, exp))

print("=" * 78)
print("O2 L3 文檔 claim 對賬")
print("=" * 78)
for st, doc, label, exp in rows:
    print(f"[{st}] {doc}:{label}  exp={exp}")

# ── A8a 舊值掃描 ────────────────────────────────────────────
print("\n" + "=" * 78)
print("A8a 舊值掃描（已撤回/舊值必須帶標註詞）")
print("=" * 78)
a8_pass = a8_fail = 0
a8_untagged = []
for old, extra in OLDVALS:
    for doc, txt in TEXTS.items():
        if txt is None: continue
        for m in re.finditer(re.escape(old), txt):
            ctx = txt[max(0, m.start() - 120): m.start() + 160]
            tagged = any(w in ctx for w in TAGWORDS) or any(w in ctx for w in extra)
            if tagged:
                a8_pass += 1
            else:
                a8_fail += 1
                a8_untagged.append((doc, old))

print(f"A8a: 已標註 {a8_pass} / 未標註 {a8_fail}")
for d, o in a8_untagged[:10]:
    print(f"  [UNTAGGED] {d}: {o}")

print("\n" + "=" * 78)
print(f"L3 CLAIMS: {PASS}/{PASS+FAIL} PASS   FAIL={FAIL}")
print(f"A8a: 已標註 {a8_pass} / 未標註 {a8_fail}")
print("=" * 78)
for d, l, e in fails:
    print(f"  FAIL {d} {l}: {e}")

json.dump({'claims_pass': PASS, 'claims_fail': FAIL, 'a8_pass': a8_pass, 'a8_fail': a8_fail,
           'per_doc': per_doc, 'fails': fails, 'a8_untagged': a8_untagged},
          open(os.path.join(DATA, 'l3_doc_crosscheck.json'), 'w'), indent=2)
sys.exit(0 if FAIL == 0 else 1)