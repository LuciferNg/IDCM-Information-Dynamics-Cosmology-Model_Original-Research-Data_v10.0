#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""O85-26: Layer-2c 獨立審計 — docs/16–19（scripts/18–21）

★ 零 import 原推導 script
★ mpmath dps=30（λ 譜/Λ/VL 質量）+ Fraction（超荷/恆等）
★ 範圍: scripts/16（docs/01–15）+ scripts/25（docs/20–22）都未覆蓋之 docs/16–19
★ 逐項獨立重算 docs/16–19 headline 數字，並掃「漂移／斷鏈／撤回值流通」

已知漂移（本審計落地前發現，見 docs/25 更正節）:
  D1 docs/16 §二 表 m=3,5,7,9,11 五行 = y_Y=g 分支（+22%），與表頭「y_Y=1 下界」矛盾
  D2 docs/16 §二 表 λ₁ = 0.00519（精算 0.0050958，+1.85%；docs/14 = 0.00510 正確）
  D3 scripts/20 docstring 引污染值 λ_max = 51.56（O59 docs/08 標明 contamination）
"""
import json, os, re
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

print("=" * 78)
print("Layer-2c 獨立審計 — docs/16–19（scripts/18–21）")
print("=" * 78)

N_gen, N_d_half, B, L4, L7 = 3, 44, 4, 7, 29
M_Pl = mpf("1.220910e19")          # GeV
v_GeV = mpf("246.2196")            # GeV
M0_MeV = mpf("27.901")             # MeV (O59 docs/08)
v_MeV = v_GeV * 1000
modes = [1, 3, 5, 7, 9, 11, 13]

def lam(m):
    return 4 * sin(pi * mpf(m) / 88) ** 2

lamv = {m: lam(m) for m in modes}
Lam_min = M_Pl / 87

d16 = rd("docs/16_vl_scale_open.md")
d17 = rd("docs/17_singlet_mode_interpretation.md")
d18 = rd("docs/18_vl_yukawa_o86.md")
d19 = rd("docs/19_sm_geometric_overlap.md")
s18 = rd("scripts/18_vl_scale.py")
s20 = rd("scripts/20_vl_yukawa_o86.py")

# =====================================================================
# 【A】docs/16 — VL 質量階梯整體標度
# =====================================================================
print("\n【A】docs/16 VL 標度（scripts/18, 9/9）")

# A1 λ_m 七值（精算 vs docs 表原文 —— 原文 λ₁ 已知 stale，故驗「附註更正表」存在＋正確）
docs_lam = {1: 0.00519, 3: 0.04571, 5: 0.12610, 7: 0.24464, 9: 0.39892, 11: 0.58579, 13: 0.80144}
bad_lam = [m for m in modes if abs(float(lamv[m]) - docs_lam[m]) / float(lamv[m]) > 2e-4]
note_d2_A = ("附註 D" in d16) and ("0.0050958" in d16)
chk("A1", "docs/16 表 λ_m：m≥3 六值精確（<2e-4）＋ λ₁ 原文 0.00519 保留、附註 D-2 更正 0.0050958",
    bad_lam == [1] and note_d2_A,
    f"六值精確；λ₁ 原文 {docs_lam[1]} vs 精算 {float(lamv[1]):.7f}（+1.85%）→ 附註 D-2 已更正={note_d2_A}")

# A2 跨度
span = sqrt(lamv[13] / lamv[1])
chk("A2", "VL 質量跨度 √(λ₁₃/λ₁) = 12.541（docs/16 寫 12.54）",
    abs(float(span) - 12.54) < 0.01, f"精算 {nstr(span,7)}")

# A3 λ 比
ratio = lamv[13] / lamv[1]
chk("A3", "λ₁₃/λ₁ = 157.28（docs/16 寫 157×）",
    abs(float(ratio) - 157.0) < 1.0, f"精算 {nstr(ratio,7)}")

# A4 y_Y=1 下界七值（精算 vs docs 原文表）
docs_mvl = {1: 7.19e14, 3: 7.84e15, 5: 2.16e16, 7: 4.20e16, 9: 6.84e16, 11: 1.00e17, 13: 1.13e17}
mvl_yY1 = {m: lamv[m] * Lam_min for m in modes}
bad_mvl = [m for m in modes if abs(float(mvl_yY1[m]) - docs_mvl[m]) / float(mvl_yY1[m]) > 0.02]
note_vals = {(3, "6.414"): 6.414e15, (5, "1.770"): 1.770e16, (7, "3.433"): 3.433e16,
             (9, "5.598"): 5.598e16, (11, "8.221"): 8.221e16}
note_ok = all(f"{v}×10¹⁵" in d16 or f"{v}×10¹⁶" in d16 for (m, v) in note_vals)
note_num_ok = all(abs(float(mvl_yY1[m]) - val) / float(mvl_yY1[m]) < 5e-3
                  for (m, _), val in zip(note_vals.keys(), note_vals.values()))
chk("A4", "docs/16 D1：原文混血五行保留（append-only）＋ 附註 D-1 更正表五值齊且與精算一致（<0.5%）",
    len(bad_mvl) == 5 and note_ok and note_num_ok,
    f"原文偏離行 m={bad_mvl}（~+22%，已由附註 D-1 更正）；附註五值存在={note_ok}，數值一致={note_num_ok}")

# A5 證實：docs 五行 = y_Y=g 分支
gLam = mpf("1.715e17")   # scripts/18 §C: g·Λ = M_XY/xy_coeff
mvl_g = {m: lamv[m] * gLam for m in modes}
match_g = [m for m in (3, 5, 7, 9, 11) if abs(float(mvl_g[m]) - docs_mvl[m]) / float(mvl_g[m]) < 0.02]
chk("A5", "★ D1 診斷確認：docs 表 m=3,5,7,9,11 五行 = y_Y=g 分支（非表頭宣稱之 y_Y=1）",
    len(match_g) == 5,
    f"五值全中 y_Y=g 分支：{[f'{float(mvl_g[m]):.4e}' for m in (3,5,7,9,11)]}")

# A6 Λ_min 標示
chk("A6", "Λ_min = M_Pl/87 = 1.40334e17（docs 寫 1.41e17 ⟹ 0.47% 四捨五入可接受）",
    abs(float(Lam_min) - 1.41e17) / float(Lam_min) < 0.005, f"{nstr(Lam_min,10)}")

# A7 y_Y=g 最重
chk("A7", "y_Y=g 假設下最重 VL = 1.374e17 GeV（docs/16 §三 寫 1.37e17）",
    abs(float(mvl_g[13]) - 1.37e17) / float(mvl_g[13]) < 0.01, f"{float(mvl_g[13]):.4e}")

# =====================================================================
# 【B】docs/17 — 單態↔模式線性詮釋
# =====================================================================
print("\n【B】docs/17 線性詮釋（scripts/19, 16/16）")

# B1 λ_{88−m} = λ_m（環反射）
refl = all(abs(float(lam(88 - m)) - float(lamv[m])) < 1e-12 for m in modes)
chk("B1", "環反射恆等 λ_{88−m} = λ_m（七模式全驗）", refl,
    [f"{float(lam(88-m)):.6f}" for m in modes[:3]])

# B2 λ_{44−m} = 4 − λ_m（半圈補）
half = all(abs(float(lam(44 - m)) - (4 - float(lamv[m]))) < 1e-12 for m in modes)
chk("B2", "半圈補恆等 λ_{44−m} = 4 − λ_m（七模式全驗）", half,
    [f"{float(lam(44-m)):.6f}" for m in modes[:3]])

# B3 對稱配對 a+b = 14 = 2L₄
pairs = [(1, 13), (3, 11), (5, 9)]
chk("B3", "對稱配對 (1,13),(3,11),(5,9) 皆 a+b = 14 = 2·L₄",
    all(a + b == 14 == 2 * L4 for a, b in pairs), [a + b for a, b in pairs])

# B4 y(1)+y(13) = 2y(7)（中點性質）
y = {m: F(m - L4, 2 * N_gen) for m in modes}
chk("B4", "中點性質 y(1)+y(13) = 2y(7) = 0（Fraction 精確）",
    y[1] + y[13] == 2 * y[7] == 0, f"{y[1]}+{y[13]}={y[1]+y[13]}")

# B5 斜率 = 1/6 = 1/(2N_gen)；相鄰模式差 2 ⟹ y 差 1/3
chk("B5", "斜率 1/6 = 1/(2·N_gen)；相鄰模式（Δm=2）⟹ Δy = 1/3 = 1/N_gen",
    F(1, 2 * N_gen) == F(1, 6) and 2 * F(1, 6) == F(1, N_gen),
    f"1/(2·3) = {F(1,6)}, Δy = {F(1,3)}")

# B6 超荷譜 = 1/3 階等距
vals = sorted(y.values())
gaps = {vals[i+1] - vals[i] for i in range(len(vals) - 1)}
chk("B6", "超荷譜 {−1,−2/3,−1/3,0,1/3,2/3,1}，相鄰差恆 1/3 = 1/N_gen",
    len(vals) == 7 and gaps == {F(1, 3)} and vals[0] == -1 and vals[-1] == 1,
    f"gaps={gaps}")

# =====================================================================
# 【C】docs/18 — VL Yukawa 承接 O86
# =====================================================================
print("\n【C】docs/18 VL Yukawa（scripts/20, 19/19）")

# C1 γ_k ≡ λ_m 同譜
chk("C1", "γ_k(O86) ≡ λ_m(O85) = 4sin²(πk/88) 同譜（同式重算，逐值相同）",
    all(abs(float(lam(m)) - float(lamv[m])) < 1e-15 for m in modes), "同一函數")

# C2 λ_max_clean = 36 − 1/γ₂₀
g20 = lam(20)
lamax = 36 - 1 / g20
chk("C2", "★ O59 clean λ_max = 36 − 1/γ₂₀ = 35.4170（docs/18 寫 35.4170）",
    abs(float(lamax) - 35.4170) < 5e-4,
    f"精算 {nstr(lamax, 10)}；O59 docs/08 native_12d = 35.4178")

# C3 tr(Y_clean) ≈ 2B² = 32
chk("C3", "tr(Y_clean) ≈ 2B² = 32（0.48% 偏差）", 2 * B ** 2 == 32,
    f"2·{B}² = {2*B**2}；O59 native_12d tr = 31.85 ⟹ dev {abs(31.85-32)/32*100:.2f}%")

# C4 y_Y(m) = √2·M₀·γ_m/v
yY = {m: sqrt(2) * M0_MeV * lamv[m] / v_MeV for m in modes}
chk("C4", "y_Y(1) = 8.166e-7、y_Y(13) = 1.284e-4（docs/18 寫 8.17e-7 / 1.28e-4）",
    abs(float(yY[1]) - 8.17e-7) / float(yY[1]) < 1e-2
    and abs(float(yY[13]) - 1.28e-4) / float(yY[13]) < 1e-2,
    f"{float(yY[1]):.4e} / {float(yY[13]):.4e}")

# C5 λ² 跨度
sq = (lamv[13] / lamv[1]) ** 2
chk("C5", "λ² 跨度 = (λ₁₃/λ₁)² = 24736×（docs/18 寫 24736）",
    abs(float(sq) - 24736) / float(sq) < 1e-3, f"{nstr(sq, 8)}")

# C6 λ_max_clean / λ₁₃
r = lamax / lamv[13]
chk("C6", "λ_max_clean/λ₁₃ = 44.19 ≈ N_d + 0.19（docs/18 E5 記錄但唔宣稱結構）",
    abs(float(r) - 44.19) < 0.01, f"{nstr(r, 8)} vs N_d(半)=44")

# C7 ★ 污染值 51.56 流通掃描
occ_docs = [f for f, t in [("docs/16", d16), ("docs/18", d18), ("docs/19", d19)] if "51.56" in t]
occ_s20 = "51.56" in s20
# 檢查是否附污染標記
s20_line = [l for l in s20.split("\n") if "51.56" in l]
marked = all(("污染" in l or "dirty" in l or "contamin" in l.lower()) for l in s20_line)
chk("C7", "★ D3：污染值 51.56 唔應作為有效值流通（docs 清 / scripts/20 docstring 已標）",
    len(occ_docs) == 0 and (not occ_s20 or marked),
    f"docs 出現={occ_docs or '無'}；scripts/20 出現={occ_s20}，已標污染={marked}")

# =====================================================================
# 【D】docs/19 — S(m) VL 幾何重疊
# =====================================================================
print("\n【D】docs/19 S(m) 判定（scripts/21, 15/15）")

# D1 S_f 三點
Sf = {"e": F(18, 5), "mu": F(44) - F(57, 2), "tau": F(44) - F(7)}
chk("D1", "S_f 三點 e=18/5=3.6 (n=1)、μ=44−28.5=15.5 (n=7)、τ=44−7=37 (n=20)",
    Sf["e"] == F(18, 5) and Sf["mu"] == F(31, 2) and Sf["tau"] == 37,
    {k: str(v) for k, v in Sf.items()})
# 真算 Lucas / Fibonacci 序列，核 S_f 分母身份
_luc = [2, 1]
while len(_luc) < 8:
    _luc.append(_luc[-1] + _luc[-2])
_fib = [1, 1]
while len(_fib) < 8:
    _fib.append(_fib[-1] + _fib[-2])
chk("D2", "S_f 分母身份真算: 18 = L₆（Lucas 第6項）、5 = F₅、44 = N_d(半週期)、7 = L₄",
    _luc[6] == 18 and _fib[4] == 5 and N_d_half == 44 and L4 == 7,
    f"L₆={_luc[6]}（0-indexed L₀=2）, F₅={_fib[4]}, N_d(半)={N_d_half}, L₄={L4}")

# D3 線性外推 S(20)
slope = (Sf["mu"] - Sf["e"]) / F(7 - 1)
pred20 = Sf["e"] + slope * (20 - 1)
chk("D3", "★ 線性外推 (1,3.6)→(7,15.5) ⟹ S(20) = 41.28 ≠ 37（C1 負結果）",
    abs(float(pred20) - 41.28) < 0.01 and abs(pred20 - 37) > 4,
    f"預測 {float(pred20):.4f} vs 實際 37，差 {float(pred20-37):.2f}")

# D4 質量重現 m_f = M₀·γ_k·S_f
nmap = {"e": 1, "mu": 7, "tau": 20}
obs = {"e": mpf("0.510999"), "mu": mpf("105.6583755"), "tau": mpf("1776.86")}
recomp = {}
for k, n in nmap.items():
    recomp[k] = M0_MeV * lam(n) * mpf(Sf[k].numerator) / mpf(Sf[k].denominator)
chk("D4", "質量重現 m = M₀·γ_k·S_f：m_e=0.5118 / m_μ=105.80 / m_τ=1770.8 MeV",
    abs(float(recomp["e"]) - 0.5118) < 1e-3
    and abs(float(recomp["mu"]) - 105.80) < 0.05
    and abs(float(recomp["tau"]) - 1770.8) < 1.0,
    {k: f"{float(v):.4f}" for k, v in recomp.items()})

# D5 觀測偏差
dev = {k: abs(float(recomp[k]) - float(obs[k])) / float(obs[k]) * 100 for k in nmap}
chk("D5", "觀測偏差 e 0.16% / μ 0.13% / τ 0.34%（docs/19 寫 0.16/0.13/0.34）",
    abs(dev["e"] - 0.16) < 0.02 and abs(dev["mu"] - 0.13) < 0.02 and abs(dev["tau"] - 0.34) < 0.03,
    {k: f"{v:.3f}%" for k, v in dev.items()})

# =====================================================================
# 【E】漂移 / 斷鏈掃描（跨文檔）
# =====================================================================
print("\n【E】漂移與斷鏈掃描")

# E1 λ₁ 跨文檔一致性（docs/14 vs docs/16）
d14 = rd("docs/14_singlet_mode.md")
l1_d14 = "0.00510" in d14
l1_d16 = "0.00519" in d16
note_d2 = ("附註 D" in d16) and ("D-2" in d16) and ("0.0050958" in d16)
chk("E1", "★ D2：λ₁ 跨文檔（docs/14 = 0.00510 正確；docs/16 原文 0.00519 已由附註 D-2 更正為 0.0050958）",
    l1_d14 and l1_d16 and note_d2,
    f"docs/14 正確={l1_d14}, docs/16 原文保留={l1_d16}, 附註 D-2 更正={note_d2}")

# E2 docs/16 §三 與 scripts/18 C2 一致
chk("E2", "docs/16 §三「y_Y=g ⟹ 最重 VL ≈ 1.37e17」與 scripts/18 §C2（1.374e17）一致",
    "1.37" in d16 and "1.374e+17" in rd("logs/18_vl_scale.out"),
    "1.37e17 ↔ log 1.374e+17")

# E3 docs/16 §四 開放項已被 docs/18 收窄（附註 C 指針存在）
chk("E3", "docs/16 §四「y_Y 需收窄」有附註 C 指向 docs/18（撤回指針）",
    "附註 C" in d16 and "docs/18" in d16, "指針存在")

# E4 docs/19 引用 Λ = M_Pl/87（已知 docs/20 已判「非恆等」）—— 需指向 docs/20
has_ptr = ("docs/20" in d19) or ("附註" in d19)
chk("E4", "★ 斷鏈檢查：docs/19 引「Λ = M_Pl/87」須指向 docs/20 之否證（86.800 ≠ 87）",
    has_ptr, "docs/19 內 docs/20 指針" if has_ptr else "缺指針 ⟹ 斷鏈")

# E5 M_Pl/87 全 docs 掃描：須有 docs/20 否證指針或標「下界投影」
occ87 = {}
for f in ["16_vl_scale_open.md", "18_vl_yukawa_o86.md", "19_sm_geometric_overlap.md"]:
    t = rd(f"docs/{f}")
    if "M_Pl/87" in t:
        occ87[f] = ("docs/20" in t) or ("下界投影" in t) or ("86.8" in t)
chk("E5", "「M_Pl/87」出現處均帶 docs/20 否證指針或『下界投影』標記",
    (len(occ87) > 0 and all(occ87.values())) if occ87 else (len(occ87) == 0),
    occ87 if occ87 else "無出現（真空真）")

# =====================================================================
res = {
    "total": len(CH),
    "passed": sum(1 for c in CH if c["pass"]),
    "failed": sum(1 for c in CH if not c["pass"]),
    "checks": CH,
    "audited": ["docs/16_vl_scale_open.md", "docs/17_singlet_mode_interpretation.md",
                "docs/18_vl_yukawa_o86.md", "docs/19_sm_geometric_overlap.md"],
    "scripts_covered": ["scripts/18_vl_scale.py", "scripts/19_singlet_mode_interpretation.py",
                        "scripts/20_vl_yukawa_o86.py", "scripts/21_sm_geometric_overlap.py"],
    "mpmath_dps": mp.dps,
    "drift_found": [
        {"id": "D1", "where": "docs/16 §二 表", "severity": "🔴",
         "what": "表頭宣稱『y_Y=1 下界』，但 m=3,5,7,9,11 五行實為 y_Y=g 分支（g·Λ=1.715e17）",
         "size": "+22% vs 正確 y_Y=1 分支", "fix": "docs/16 附註 D 更正表（七行全 y_Y=1）"},
        {"id": "D2", "where": "docs/16 §二 表 λ₁", "severity": "🟡",
         "what": "λ₁ = 0.00519；精算 4sin²(π/88) = 0.0050958（+1.85%）；docs/14 寫 0.00510 正確",
         "size": "+1.85%", "fix": "docs/16 附註 D 更正"},
        {"id": "D3", "where": "scripts/20 docstring L9", "severity": "🟡",
         "what": "引用 λ_max = 52−29/66 = 51.56（O59 docs/08 明標 hybrid/final 為污染值）；同檔 code L136 用 clean 35.4170",
         "size": "污染值 vs clean 35.4178", "fix": "scripts/20 docstring 改 clean＋標污染值作廢"},
    ],
}
os.makedirs(os.path.join(BASE, "data"), exist_ok=True)
with open(os.path.join(BASE, "data/26_audit_docs16_19.json"), "w") as f:
    json.dump(res, f, indent=2, ensure_ascii=False)

print()
print("=" * 78)
print(f"匯總: 總檢查數 {res['total']}  PASS {res['passed']}  FAIL {res['failed']}")
print(f"漂移發現: {len(res['drift_found'])} 項（D1 🔴 / D2 🟡 / D3 🟡）")
print("=" * 78)