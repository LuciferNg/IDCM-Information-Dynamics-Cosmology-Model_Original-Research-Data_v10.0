#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O201 audit/L3 — 文檔對賬（doc claim vs L1 canonical log + L2 truth）

三部分:
  §A  PASS 計數對賬: 每份 doc 宣稱嘅 N/N，必須等於對應 script 嘅 L1 總計
  §B  數字宣稱:      每份 doc 嘅關鍵數值必須與 L2 真值一致 (字串/數值雙檢)
  §C  跨檔一致性:    final_result / README / SESSION_START / problem_record / docs / data 計數
依賴: /tmp/o201audit/l1a/*.out (L1 canonical logs) — 唔讀 scripts、唔 import。
"""
import glob
import json
import os
import re
import sys

import mpmath as mp

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
LOGDIR = os.environ.get("O201_L1_LOGDIR", "/tmp/o201audit/l1a")

P = 0
F = 0
FAILS = []
WARNS = []

def chk(label, cond, detail=""):
    global P, F
    if cond:
        P += 1
        print("  [PASS] %-58s %s" % (label, detail))
    else:
        F += 1
        FAILS.append(label)
        print("  [FAIL] %-58s %s" % (label, detail))

def warn(label, detail):
    WARNS.append((label, detail))
    print("  [WARN] %-58s %s" % (label, detail))

def rd(p):
    with open(p, encoding="utf-8") as f:
        return f.read()

def sect(t):
    print("\n" + "=" * 88)
    print(t)
    print("=" * 88)

# canonical totals from L1
TOT = {}
for lp in sorted(glob.glob(os.path.join(LOGDIR, "*.out"))):
    b = os.path.basename(lp)[:-4]
    m = re.findall(r"總計: (\d+)/(\d+) PASS", rd(lp))
    if m:
        a, b2 = m[-1]
        TOT[b] = (int(a), int(b2))

sect("L3-A  PASS 計數對賬 (doc 宣稱 vs L1 canonical)")
PAIRS = [
    ("docs/02_spectral_dictionary.md", "01_spectral_dictionary"),
    ("docs/03_identity_criterion.md", "02_spectral_identity_criterion"),
    ("docs/04_counterexample_hunt.md", "03_counterexample_hunt"),
    ("docs/05_reduction_theorem.md", "04_reduction_field_separation"),
    ("docs/06_self_reference.md", "05_self_reference"),
    ("docs/07_regression.md", "06_regression"),
    ("docs/08_target_set_audit.md", "07_rational_refinement"),
    ("docs/09_expression_layer.md", "08_expression_layer"),
    ("docs/10_spectrum_uniqueness.md", "09_spectrum_uniqueness"),
    ("docs/11_transcendental_layer.md", "10_transcendental_layer"),
    ("docs/12_observer_dynamics.md", "11_observer_dynamics"),
    ("docs/17_observer_endpoints.md", "16_observer_endpoints"),
    ("docs/21_delta_transcendence.md", "20_delta_transcendence"),
    ("docs/22_abelian_axiom.md", "21_abelian_axiom"),
    ("docs/23_audit_session6.md", "22_audit_independent"),
    ("docs/24_info_energy_adjudication.md", "23_info_energy_adjudication"),
    ("docs/25_baryon_fraction_origin.md", "24_baryon_fraction_origin"),
    ("docs/26_equipartition_nogo.md", "25_equipartition_nogo"),
    ("docs/27_accounting_canonical.md", "26_accounting_canonical"),
    ("docs/29_r1_generation_identity.md", "27_r1_generation_identity"),
    ("docs/30_r4_zero_mode_window.md", "28_r4_zero_mode_window"),
    ("docs/31_r3_interface_law.md", "29_r3_interface_law_density"),
    ("docs/32_r2_omegab_tension.md", "31_r2_omegab_tension"),
    ("docs/33_r5_Fgamma_rebuild.md", "30_r5_Fgamma_rebuild"),
    ("docs/34_r6_c1_metric.md", "32_r6_c1_metric"),
    ("docs/35_handoff_ob7_operator.md", "33_handoff_ob7_operator"),
]
for doc, scr in PAIRS:
    txt = rd(os.path.join(ROOT, doc))
    cur = re.search(r"現行 (\d+)/(\d+)", txt)
    if cur:
        claim = (int(cur.group(1)), int(cur.group(2)))
    else:
        m = re.search(r"(\d+)/(\d+)\s*PASS", txt)
        claim = (int(m.group(1)), int(m.group(2))) if m else None
    want = TOT.get(scr)
    chk("%s → %s" % (os.path.basename(doc), scr), claim == want,
        "doc=%s L1=%s" % (claim, want))

# docs with no PASS claim but must reference the right script
REFS = [
    ("docs/13_expression_enumeration.md", "12_expression_enumeration"),
    ("docs/14_upstream_uniqueness.md", "13_upstream_uniqueness"),
    ("docs/15_interface_residuals.md", "14_interface_residuals"),
    ("docs/16_observer_remaining.md", "15_observer_remaining"),
    ("docs/18_residual_family_closure.md", "17_residual_family_closure"),
    ("docs/19_zn_carrier.md", "18_zn_carrier"),
    ("docs/20_lnyq_log4_closure.md", "19_lnyq_log4_closure"),
]
for doc, scr in REFS:
    txt = rd(os.path.join(ROOT, doc))
    chk("%s 引用 scripts/%s" % (os.path.basename(doc), scr), scr in txt)

sect("L3-B  關鍵數字宣稱 (presence + 正確性)")
# (doc, needle, note)
NEEDLES = [
    ("docs/10_spectrum_uniqueness.md", "44/44", "現行計數"),
    ("docs/11_transcendental_layer.md", "38/38", "現行計數"),
    ("docs/12_observer_dynamics.md", "1.118356810", "E(0) 邊界"),
    ("docs/12_observer_dynamics.md", "21", "窗下界"),
    ("docs/17_observer_endpoints.md", "9.35e-6", "b_req dev"),
    ("docs/17_observer_endpoints.md", "2.08496250072", "ℓ_Nyq"),
    ("docs/18_residual_family_closure.md", "0.718907%", "r44"),
    ("docs/18_residual_family_closure.md", "0.542594%", "r33"),
    ("docs/18_residual_family_closure.md", "0.423567%", "r25"),
    ("docs/20_lnyq_log4_closure.md", "2.08496250072", "ℓ_Nyq"),
    ("docs/21_delta_transcendence.md", "12/12", "現行計數"),
    ("docs/21_delta_transcendence.md", "6098.87526910689", "1/|δ| 真值"),
    ("docs/22_abelian_axiom.md", "9/9", "現行計數"),
    ("docs/23_audit_session6.md", "58/58", "審計"),
    ("docs/24_info_energy_adjudication.md", "50×", "3:16 失敗量級"),
    ("docs/24_info_energy_adjudication.md", "0.0083", "界面項"),
    ("docs/24_info_energy_adjudication.md", "101.2×", "量綱錯"),
    ("docs/25_baryon_fraction_origin.md", "41Σγ/⟨W⟩²", "分母恆等式"),
    ("docs/25_baryon_fraction_origin.md", "28.5082949", "ZP"),
    ("docs/25_baryon_fraction_origin.md", "42.04", "比值"),
    ("docs/25_baryon_fraction_origin.md", "0.0227185", "ω_b"),
    ("docs/26_equipartition_nogo.md", "φ(352) = φ(2⁵·11) = 16 × 10 = 160", "代數次數"),
    ("docs/26_equipartition_nogo.md", "0.00829492793547012", "Δ"),
    ("docs/26_equipartition_nogo.md", "−1.9e-12", "分解殘差"),
    ("docs/27_accounting_canonical.md", "99.788", "隱藏佔比"),
    ("docs/27_accounting_canonical.md", "分類錯", "判詞"),
    ("docs/27_accounting_canonical.md", "0.52σ", "16/3 z"),
    ("docs/27_accounting_canonical.md", "19.75σ", "78/12 z"),
]
for doc, needle, note in NEEDLES:
    txt = rd(os.path.join(ROOT, doc))
    chk("%s 含 %-22s (%s)" % (os.path.basename(doc), needle, note), needle in txt)

# 數值一致性: 由 L2 真值核對 doc 內可 parse 的值
d25 = json.load(open(os.path.join(ROOT, "data/25_equipartition_nogo.json"), encoding="utf-8"))
d26 = json.load(open(os.path.join(ROOT, "data/26_accounting_canonical.json"), encoding="utf-8"))
t25 = rd(os.path.join(ROOT, "docs/25_baryon_fraction_origin.md"))
t26 = rd(os.path.join(ROOT, "docs/26_equipartition_nogo.md"))
t27 = rd(os.path.join(ROOT, "docs/27_accounting_canonical.md"))
m = re.search(r"(28\.50829\d+)", t25)
chk("docs/25 ZP 數值 = data/25", m is not None and abs(mp.mpf(m.group(1)) - mp.mpf(str(d25["T4"]["ZP"]))) / mp.mpf(str(d25["T4"]["ZP"])) < 1e-7, m.group(1) if m else "not found")
m = re.search(r"(99\.78\d+)%", t27)
want_hf = mp.mpf(str(d26["T1"]["hidden_fraction"])) * 100
chk("docs/27 隱藏佔比 = data/26", m is not None and abs(mp.mpf(m.group(1)) - want_hf) / want_hf < 1e-4,
    "%s vs %s" % (m.group(1) if m else "?", mp.nstr(want_hf, 9)))
m = re.search(r"(0\.00829492793547012)", t26)
chk("docs/26 Δ 數值 = data/25", m is not None and abs(mp.mpf(m.group(1)) - mp.mpf(str(d25["T1"]["delta"]))) / mp.mpf(str(d25["T1"]["delta"])) < 1e-13,
    m.group(1) if m else "not found")

sect("L3-C  跨檔一致性 / 全鏈")
fr = rd(os.path.join(ROOT, "final_result.md"))
total = sum(a for a, b in TOT.values())
chk("L1 各 script 總計之和 = 613", total == 613, "sum=%d" % total)
chk("final_result 宣稱 613/613", "613/613" in fr)
m = re.search(r"Scripts \((\d+) 個", fr)
chk("final_result script 數 = 26", m is not None and int(m.group(1)) == len(TOT), "doc=%s actual=%d" % (m.group(1) if m else "?", len(TOT)))
m = re.search(r"文檔 \((\d+) 份", fr)
docs = sorted(glob.glob(os.path.join(ROOT, "docs/*.md")))
chk("final_result doc 數 = 27 = 實際", m is not None and int(m.group(1)) == len(docs), "doc=%s actual=%d" % (m.group(1) if m else "?", len(docs)))
nums = [int(os.path.basename(d)[:2]) for d in docs]
chk("docs 編號連續 01..36 無缺無重", nums == list(range(1, 37)), str(nums))
datas = sorted(glob.glob(os.path.join(ROOT, "data/*.json")))
chk("data JSON 數 = 33 (每 script 一份)", len(datas) == 33, "n=%d" % len(datas))
miss = [n for n in TOT if not glob.glob(os.path.join(ROOT, "data", n[:2] + "_*.json"))]
chk("每個 script 有對應 data JSON (按編號前綴)", not miss, "missing=%s" % miss)
# data total 與 L1 一致
bad = []
for n, (a, b) in TOT.items():
    p = glob.glob(os.path.join(ROOT, "data", n[:2] + "_*.json"))
    if not p:
        continue
    try:
        d = json.load(open(p[0], encoding="utf-8"))
    except Exception:
        continue
    t = d.get("total")
    if isinstance(t, dict) and "pass" in t and t["pass"] != a:
        bad.append((n, t["pass"], a))
chk("data.total.pass 與 L1 總計一致 (有記錄者)", not bad, str(bad))
readme = rd(os.path.join(ROOT, "..", "README.md"))
row = [l for l in readme.splitlines() if l.startswith("| **O201**")]
chk("README O201 列存在且唯一", len(row) == 1)
chk("README 宣稱 33 scripts 613/613", "33 scripts 613/613" in row[0] if row else False)
chk("README 宣稱 剩餘 🔴 = 0", "剩餘 🔴 = 0" in row[0] if row else False)
ss = rd(os.path.join(ROOT, "SESSION_START.md"))
CN = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8,
      "九": 9, "十": 10, "十一": 11, "十二": 12, "十三": 13, "十四": 14,
      "十五": 15, "十六": 16}
secs = re.findall(r"^## (十[一二三四五六]?|[一二三四五六七八九])、", ss, re.M)
nums_ss = sorted(CN[s] for s in secs)
chk("SESSION_START 節號無重複", len(nums_ss) == len(set(nums_ss)), str(nums_ss))
chk("SESSION_START 節號連續 1..N", nums_ss == list(range(1, len(nums_ss) + 1)), str(nums_ss))
chk("SESSION_START 有 §十六 (S10)", "十六、Session 10" in ss)
chk("SESSION_START 有 §十七 (Audit-verify)", "十七、Audit-verify" in ss)
chk("SESSION_START 有 §十九 (S11)", "十九、R1–R6" in ss)
chk("SESSION_START 無殘留重複標題", ss.count("## 十一、") == 1 and ss.count("## 十二、") == 1)
pr = rd(os.path.join(ROOT, "docs/01_problem_record.md"))
chk("problem_record 有 S10 時序行", "11-02 (S10)" in pr)
chk("problem_record 剩餘標題為 S10 之後", "剩餘 🔴 (Session 10 之後)" in pr)
chk("problem_record 宣稱剩餘 0", "**0**" in pr.split("剩餘 🔴 (Session 10 之後)")[1][:200])

print("\n" + "=" * 88)
print("L3 = %d/%d PASS ; FAIL = %d ; WARN = %d" % (P, P + F, F, len(WARNS)))
if FAILS:
    print("FAILS: %s" % FAILS)
print("=" * 88)
sys.exit(1 if F else 0)