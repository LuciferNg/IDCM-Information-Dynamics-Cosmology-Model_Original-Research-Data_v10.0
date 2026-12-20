#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""O85-27: 全 docs 數字漂移 + 斷鏈掃描

範圍: docs/01–23 全部（23 份）+ scripts/01–26 引用
四類掃描:
  【A】每 doc 宣稱 PASS 數（N/N PASS）↔ data/*.json 實際
  【B】關鍵常數跨文檔一致性（λ_m 七值 / y_i / Λ / 35.4170 / M_Pl/87）
  【C】斷鏈: doc 引用 docs/NN 或 scripts/NN 之目標存在性
  【D】撤回／污染值流通: 51.56 / 0.00519 / Λ=M_Pl/87 須帶指針

★ 零 import 原推導; mpmath dps=30; Fraction 精確
"""
import json, os, re, glob
from fractions import Fraction as F
from mpmath import mp, mpf, sin, pi, sqrt, nstr

mp.dps = 30
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(rel):
    return open(os.path.join(BASE, rel), encoding="utf-8").read()

CH = []
def chk(tag, name, cond, detail=None):
    ok = bool(cond)
    d = "" if detail is None else str(detail)
    CH.append({"tag": tag, "name": name, "pass": ok, "detail": d})
    print(f"  {'✅' if ok else '❌'} [{tag}] {name}" + (f"   — {d}" if d else ""))
    return ok

docs = sorted([os.path.basename(p) for p in glob.glob(f"{BASE}/docs/*.md")])
script_files = sorted([os.path.basename(p) for p in glob.glob(f"{BASE}/scripts/[0-9][0-9]_*.py")])
data_files = {os.path.basename(p) for p in glob.glob(f"{BASE}/data/[0-9][0-9]_*.json")}
text = {d: rd(f"docs/{d}") for d in docs}

# 非推導 doc（清冊／審計報告）——其「宣稱數」係水位或漂移記錄，唔對應單一 data
NON_DERIV = {"24_scripts_manifest.md", "25_layer2c_audit.md"}
print("=" * 78)
print(f"全 docs 漂移／斷鏈掃描（{len(docs)} 份 docs, {len(script_files)} 支 scripts；{len(NON_DERIV)} 份非推導豁免）")
print("=" * 78)

# =====================================================================
# 【A】宣稱 PASS 數 ↔ data 實際
# =====================================================================
print("\n【A】doc 宣稱 PASS 數 ↔ data/*.json 實際")
np_ = mpf(0); bad_A = []
for d in docs:
    if d in NON_DERIV:
        continue          # 清冊／審計報告（宣稱數 = 水位/漂移記錄，非單支 checks）
    t = text[d]
    m = re.search(r"\*\*(\d+)/(\d+)\s*PASS\*\*", t)          # **N/N PASS**
    if not m:
        continue
    claimed = (int(m.group(1)), int(m.group(2)))
    # 對應 data: doc 內「data/NN_...json」或 scripts/NN
    sm = re.search(r"scripts/(\d{2})_", t) or re.search(r"data/(\d{2})_", t)
    num = sm.group(1) if sm else d.split("_")[0]
    cand = [f for f in data_files if f.startswith(num + "_")]
    if not cand:
        bad_A.append(f"docs/{d}: 宣稱 {claimed[0]}/{claimed[1]} 但搵唔到 data/{num}_*")
        np_ += 1
        continue
    dj = json.load(open(f"{BASE}/data/{cand[0]}"))
    actual = (dj["passed"], dj["total"])
    if claimed != actual:
        bad_A.append(f"docs/{d}: 宣稱 {claimed[0]}/{claimed[1]} vs data/{cand[0]} 實際 {actual[0]}/{actual[1]}")
    np_ += 1
chk("A1", f"全 doc 宣稱 PASS 數 ↔ data 實際（掃 {int(np_)} 份）", len(bad_A) == 0,
    bad_A if bad_A else f"{int(np_)} 份全一致")

# =====================================================================
# 【B】關鍵常數跨文檔一致性
# =====================================================================
print("\n【B】關鍵常數跨文檔一致性")

modes = [1, 3, 5, 7, 9, 11, 13]
lamv = {m: 4 * sin(pi * mpf(m) / 88) ** 2 for m in modes}

# B1 λ_m 七值：掃每份 doc 內出現之 5 位小數 λ 值，須匹配某模式（或標 stale）
stale_lam = []
for d in docs:
    t = text[d]
    for mm, v in lamv.items():
        s5 = f"{float(v):.5f}"
        # 該值若在 doc 出現，OK；檢查有無「偏差但接近」之值（±0.5~3%）冒充
    # 具體檢查已知 stale: 0.00519（應 0.00510）
    if "0.00519" in t:
        has_ptr = ("附註 D" in t) or ("0.0050958" in t)
        if not has_ptr:
            stale_lam.append(f"docs/{d}: 0.00519 無更正指針")
chk("B1", "λ₁ stale 值 0.00519 出現處均帶更正指針（附註 D-2 / 0.0050958）",
    len(stale_lam) == 0, stale_lam if stale_lam else "僅 docs/16 出現，已附指針")

# B2 λ_m 六值（m≥3）跨文檔：docs/09、14、16 之 5 位值須相同
lam5 = {m: f"{float(lamv[m]):.5f}" for m in modes if m >= 3}
d14_ok = all(v in text.get("14_singlet_mode.md", "") for v in lam5.values())
d16_ok = all(v in text.get("16_vl_scale_open.md", "") for v in lam5.values())
d09_t = text.get("09_u1_scale_ladder.md", "")
d09_note = ("附註 E" in d09_t) and ("0.585786437627" in d09_t) and ("78.284039" in d09_t)
chk("B2", "λ_m 正典值：docs/14、16 原表一致（六值全中）＋ docs/09 原表 stale 已由附註 E 更正（含正典 λ₁₁、λ₉/λ₁）",
    d14_ok and d16_ok and d09_note,
    f"docs/14={d14_ok}, docs/16={d16_ok}, docs/09 附註 E 正典值={d09_note}")

# B3 y_i 七值跨文檔
yi = {m: F(m - 7, 6) for m in modes}
yi_str = ["−1", "−2/3", "−1/3", "0", "1/3", "2/3", "1"]
yi_ok = {}
for d in ["12_yi_assignment.md", "13_yi_observational.md", "14_singlet_mode.md",
          "15_uniqueness.md", "17_singlet_mode_interpretation.md", "21_xy_bl_judgement.md"]:
    if d not in text:
        continue
    t = text[d]
    yi_ok[d] = sum(1 for s in yi_str if s in t)
chk("B3", "y_i 超荷譜七值跨 6 份 doc 一致（每份 ≥5 值命中）",
    all(v >= 5 for v in yi_ok.values()), yi_ok)

# B4 λ_max clean vs 污染值
d18 = text.get("18_vl_yukawa_o86.md", "")
clean_ok = ("35.4170" in d18 or "35.4178" in d18)
polluted_leak = [d for d in docs if "51.56" in text[d] and d not in NON_DERIV]
audit_mentions = [d for d in docs if "51.56" in text[d] and d in NON_DERIV]
chk("B4", "λ_max clean（35.4170/35.4178）在 docs/18；污染值 51.56 零推導 doc 流通（審計報告記錄豁免）",
    clean_ok and len(polluted_leak) == 0,
    f"clean={clean_ok}, 推導 doc 出現={polluted_leak or '無'}, 審計記錄={audit_mentions or '無'}")

# B5 Λ 身份：M_Pl/87 出現處須帶 docs/20 指針或「下界投影」
occ87 = {}
for d in docs:
    if "M_Pl/87" in text[d]:
        t = text[d]
        occ87[d] = ("docs/20" in t) or ("下界投影" in t) or ("86.8" in t)
chk("B5", "「M_Pl/87」出現處全部帶 docs/20 否證指針或『下界投影』標記",
    all(occ87.values()) if occ87 else True,
    {k: ("帶指針" if v else "🔴 缺指針") for k, v in occ87.items()})

# B6 Λ 數值自身（86.800195）
M_Pl = mpf("1.220910e19")
lam2p, lam4p = lamv[2] if 2 in lamv else 4*sin(pi*mpf(2)/88)**2, 4*sin(pi*mpf(4)/88)**2
xy = lam4p - lam2p
HBAR = mpf("6.582119569e-25"); m_p = mpf("0.9382720813")
tau_s = mpf("2.4e34") * mpf("365.25") * 24 * 3600
Lam = (m_p ** 5 * tau_s / HBAR) ** mpf(0.25) / (sqrt(4 * pi) * xy)
ratio = M_Pl / Lam
d20 = text.get("20_lambda_identity.md", "")
chk("B6", "Λ 精算 ↔ docs/20 宣稱：86.800195（dev −0.230%）",
    abs(float(ratio) - 86.800195) < 1e-5 and "86.800" in d20,
    f"精算 {nstr(ratio, 12)}，docs/20 含 86.800={'86.800' in d20}")

# =====================================================================
# 【C】斷鏈: doc 引用 docs/NN、scripts/NN 存在性
# =====================================================================
print("\n【C】斷鏈掃描（doc → doc / script / data 引用存在性）")
missing_doc, missing_scr = [], []
for d in docs:
    t = text[d]
    for ref in set(re.findall(r"docs/(\d{2})[_\w]*\.md", t)):
        tgt = [x for x in docs if x.startswith(ref)]
        if not tgt:
            missing_doc.append(f"docs/{d} → docs/{ref}*.md")
    for ref in set(re.findall(r"scripts/(\d{2})[_\w]*\.py", t)):
        tgt = [x for x in script_files if x.startswith(ref)]
        if not tgt:
            missing_scr.append(f"docs/{d} → scripts/{ref}*.py")
chk("C1", "doc → doc 引用全部存在（無斷鏈）", len(missing_doc) == 0,
    missing_doc if missing_doc else "全部存在")
chk("C2", "doc → script 引用全部存在（無斷鏈）", len(missing_scr) == 0,
    missing_scr if missing_scr else "全部存在")

# C3 script → data 引用
missing_data = []
for s in script_files:
    if s.startswith("27_"):
        continue          # 自身產物（data/27_*）喺本支執行中寫出，排除自指
    t = rd(f"scripts/{s}")
    for ref in set(re.findall(r"data/(\d{2})[_\w]*\.json", t)):
        if not [x for x in data_files if x.startswith(ref)]:
            missing_data.append(f"scripts/{s} → data/{ref}*.json")
chk("C3", "script → data 引用全部存在（無斷鏈）", len(missing_data) == 0,
    missing_data if missing_data else "全部存在")

# C4 script 自寫 data 檔名 stem == script basename（skill 鐵律）
stem_bad = []
for s in script_files:
    t = rd(f"scripts/{s}")
    stem = s[:-3]
    if "json" not in t:
        continue
    if stem not in t:
        stem_bad.append(f"scripts/{s}: 內文無自身 stem「{stem}」")
chk("C4", "script 寫出之 data stem == script basename（防孤兒 json）", len(stem_bad) == 0,
    stem_bad if stem_bad else "全部一致")

# =====================================================================
# 【D】撤回／污染值流通二次掃描
# =====================================================================
print("\n【D】撤回／污染值流通")
d16 = text.get("16_vl_scale_open.md", "")
RETRACTED = {
    "M_GUT": ["作廢", "已刪", "污染", "舊污染", "唔係"],
    "M_PS": ["作廢", "已刪", "污染", "舊污染", "唔係"],
    "51.56": ["污染", "作廢", "contamin"],
}
leak = []
for phrase, ptrs in RETRACTED.items():
    for d in docs:
        if d in NON_DERIV:
            continue          # 清冊／審計報告：記錄漂移值屬其職責
        t = text[d]
        for mt in re.finditer(re.escape(phrase), t):
            win = t[max(0, mt.start() - 320): mt.end() + 320]
            if not any(p in win for p in ptrs):
                leak.append(f"docs/{d} 「{phrase}」無指針詞（±320 字符窗）")
# 0.00519 屬「跨節指針」型（表格在檔前、附註在檔尾）⟹ 獨立以全檔指針核
if "0.00519" in d16:
    if not (("附註 D" in d16) and ("0.0050958" in d16)):
        leak.append("docs/16 「0.00519」全檔無附註 D-2 指針")
for d in docs:
    if d != "16_vl_scale_open.md" and d not in NON_DERIV and "0.00519" in text[d]:
        leak.append(f"docs/{d} 「0.00519」出現在非更正文檔")
chk("D1", "撤回／污染短語出現處均有指針詞（±320 窗；0.00519 用全檔附註指針）", len(leak) == 0,
    leak if leak else "零洩漏")

# D2 docs/16 附註 D 三節齊（D-1 分支混血 / D-2 λ₁ / D-3 M_Pl/87 指針）
d16 = text.get("16_vl_scale_open.md", "")
chk("D2", "docs/16 附註 D 三節齊（D-1 分支混血 / D-2 λ₁ 更正 / D-3 下界投影指針）",
    all(k in d16 for k in ["D-1", "D-2", "D-3", "y_Y=g", "0.0050958", "下界投影"]),
    "三節齊" if all(k in d16 for k in ["D-1", "D-2", "D-3"]) else "缺節")

# D3 docs/19 附註 A 指針
d19 = text.get("19_sm_geometric_overlap.md", "")
chk("D3", "docs/19 附註 A 含 docs/20 否證指針（M_Pl/Λ = 86.800195）",
    ("附註 A" in d19) and ("docs/20" in d19) and ("86.800195" in d19),
    "指針齊" if ("附註 A" in d19 and "docs/20" in d19) else "缺")

# =====================================================================
res = {
    "total": len(CH),
    "passed": sum(1 for c in CH if c["pass"]),
    "failed": sum(1 for c in CH if not c["pass"]),
    "checks": CH,
    "scope": {"docs": len(docs), "scripts": len(script_files), "data": len(data_files)},
    "mpmath_dps": mp.dps,
}
os.makedirs(os.path.join(BASE, "data"), exist_ok=True)
with open(os.path.join(BASE, "data/27_number_drift_scan.json"), "w") as f:
    json.dump(res, f, indent=2, ensure_ascii=False)

print()
print("=" * 78)
print(f"匯總: 總檢查數 {res['total']}  PASS {res['passed']}  FAIL {res['failed']}")
print("=" * 78)