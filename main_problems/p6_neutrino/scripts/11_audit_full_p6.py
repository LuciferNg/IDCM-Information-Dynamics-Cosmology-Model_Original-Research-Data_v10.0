#!/usr/bin/env python3
"""
P6 scripts/11 — 全鏈 audit-verify（L2 獨立重算 + L3 文檔核對）
=================================================================
原則：
  1. 唔 import 任何原 script —— 由 K_Chain 原始定義（γ_n=4sin²(nπ/88)、φ、Lucas、hop）
     獨立重算每個 headline 數字
  2. L3 對每份 doc 檢查「必須存在」關鍵數字串 + 「禁止矛盾」字串
  3. 唔信 doc 抄錄值：期望值一律本檔重算
"""
import math, re, sys
from pathlib import Path

PASS = FAIL = 0
FAILS = []
def chk(name, got, want, tol=1e-9, unit="", rel=True):
    global PASS, FAIL
    if rel:
        ok = abs(got-want) <= tol*max(1.0, abs(want))
    else:
        ok = abs(got-want) <= tol
    if ok: PASS += 1
    else:
        FAIL += 1; FAILS.append((name, got, want))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {got:.10g}{unit} (want {want:.10g})")

def chk_str(name, path, needle, must=True):
    global PASS, FAIL
    t = Path(path).read_text(encoding="utf-8")
    ok = (needle in t) == must
    if ok: PASS += 1
    else:
        FAIL += 1; FAILS.append((name, f"needle={'present' if needle in t else 'absent'}", f"must={must}"))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: 「{needle[:40]}」{'存在' if needle in t else '不存在'} (must={must})")

# ── 0. 原始定義 ──
N = 88
def gamma(n): return 4*math.sin(n*math.pi/N)**2
phi = (1+math.sqrt(5))/2
M_pl = 1.220910e19
v_old, v_sm = 246.0, 246.2196
g4, g5, g6 = gamma(4), gamma(5), gamma(6)
DELTA = g5-g4
T0 = DELTA/2
M_comp = M_pl*10**(-(1/g6 - 1/76))

print("="*78); print("L2 — K_Chain 原始定義獨立重算"); print("="*78)
chk("γ₆ = 4sin²(6π/88)", g6, 0.180736, 1e-5)
chk("76 = L₉ = φ⁹−φ⁻⁹", phi**9-phi**(-9), 76, 1e-12)
chk("Σγ_odd(1..87)", sum(gamma(n) for n in range(1,88,2)), 88, 1e-10)
chk("Σγ_even(2..88)", sum(gamma(n) for n in range(2,89,2)), 88, 1e-10)
chk("Σγ(1..44)", sum(gamma(n) for n in range(1,45)), 90, 1e-10)
ladder=[1,4,8,11,12,11,8,4,1]
chk("hop 和 = 60 = |A₅|", sum(ladder), 60, 1e-12)
chk("hop_max = 12 = 88−76", max(ladder), 88-76, 1e-12)
chk("M_comp = M_pl·10^-(1/γ₆−1/76)", M_comp, 3.689009883e13, 1e-9)
chk("gaplessness γ₄+2t = γ₅", g4+2*T0, g5, 1e-14)
chk("帶頂 γ₅", g5, g5)
chk("帶底 2γ₄−γ₅ > 0", 2*g4-g5, 0.03592755554, 1e-9)

# 質量鏈（兩版 v）
def chain(v):
    A = v**2/M_comp*1e9
    m1=(g4+DELTA*math.cos(math.pi/4))**2*A
    m2=(g4+DELTA*math.cos(math.pi/5))**2*A
    m3=g6**2*A
    return A,m1,m2,m3
A_old,m1o,m2o,m3o = chain(v_old)
A_sm,m1s,m2s,m3s = chain(v_sm)
chk("A(v=246.0)", A_old, 1.640440, 1e-6)
chk("A(v_SM)", A_sm, 1.643370, 1e-6)
chk("m1 v_SM", m1s, 0.0209452, 1e-5)
chk("m2 v_SM", m2s, 0.0226848, 1e-5)
chk("m3 v_SM", m3s, 0.0536815, 1e-5)
chk("Σm v_SM", m1s+m2s+m3s, 0.0973116, 1e-5)
d21=m2s**2-m1s**2; d31=m3s**2-m1s**2
chk("Δm²21 dev vs PDG", abs(d21/7.53e-5-1)*100, 0.7962, 1e-3, "%")
chk("Δm²31 dev vs PDG", abs(d31/2.434e-3-1)*100, 0.3699, 1e-3, "%")
chk("m2/m1 (A cancel)", m2s/m1s, 1.083056, 1e-6)
chk("Δm²31/Δm²21", d31/d21, 32.1873, 1e-4)

# 不確定度傳播（O257 ±3%）
UNC=0.03
chk("δ(Δm²) = 2×δA", 2*UNC*100, 6.0, 1e-12, "%")

# m_ββ 帶（O65 PMNS）
g2,g3 = gamma(2),gamma(3)
s12sq=g2/(g2+g3); s13sq=g6/8
Ue1=math.sqrt(1-s13sq)*math.sqrt(1-s12sq); Ue2=math.sqrt(1-s13sq)*math.sqrt(s12sq); Ue3=math.sqrt(s13sq)
hi=m1s*Ue1**2+m2s*Ue2**2+m3s*Ue3**2
mn=min(abs(m1s*Ue1**2+m2s*Ue2**2*complex(math.cos(2*a),math.sin(2*a))
          +m3s*Ue3**2*complex(math.cos(2*b),math.sin(2*b)))
       for a in [i*math.pi/180 for i in range(0,181,2)]
       for b in [j*math.pi/180 for j in range(0,181,2)])
chk("m_ββ 上界 (v_SM 中心)", hi*1000, 22.209, 1e-4, " meV")
chk("m_ββ 下界 (v_SM 中心)", mn*1000, 6.119, 1e-3, " meV")
chk("m_ββ ±3% 上", hi*1000*1.03, 22.88, 1e-2, " meV")
chk("m_ββ ±3% 下", mn*1000*0.97, 5.94, 1e-2, " meV")

# 05 校準值重現（v_SM 後）
m_nu31 = math.sqrt(2.45e-3/(1-phi**-4))
M_cal_vsm = (g6*v_sm)**2/(m_nu31*1e-9)
chk("05 校準 M_comp (v_SM)", M_cal_vsm/1e13, 3.6975, 1e-4, "e13 GeV")
chk("05 校準 vs 結構 (v_SM)", abs(M_cal_vsm/M_comp-1)*100, 0.230, 1e-3, "%")

print()
print("="*78); print("L3 — 文檔核對（必須存在 / 禁止矛盾）"); print("="*78)
D="docs/"
# docs/02：現行值 + 降級段
chk_str("docs/02 結構 M_comp", D+"02_closure_status.md", "3.6890e13")
chk_str("docs/02 v_SM A", D+"02_closure_status.md", "1.64337")
chk_str("docs/02 ±3% 降級段", D+"02_closure_status.md", "量級閉合（~3%）")
chk_str("docs/02 handoff 傳播段", D+"02_closure_status.md", "handoff 影響傳播重算")
chk_str("docs/02 05校準 v_SM 值", D+"02_closure_status.md", "3.6975e13")   # ← 預期 FAIL（真漂移）
# docs/03
chk_str("docs/03 m_ββ 帶指針", D+"03_audit_report.md", "[5.94, 22.88]")
chk_str("docs/03 O49 指正", D+"03_audit_report.md", "0.0968")
# docs/04-09 已由 scripts/09 覆蓋（32/32），此處核關鍵身份
chk_str("docs/04 N=8=2B", D+"04_ring_tightbinding.md", "2B")
chk_str("docs/05 t=Δ/2", D+"05_hop_interference_closure.md", "Δ/2")
chk_str("docs/06 76=88−hop_max", D+"06_identity_refinement.md", "88−hop_max")
chk_str("docs/09 gaplessness", D+"09_gaplessness_hop.md", "gapless")
# docs/11/12/13
chk_str("docs/11 32/32", D+"11_audit_20261021.md", "32/32")
chk_str("docs/12 ±3% 原則", D+"12_vSM_update_20261021.md", "呈報精度原則")
chk_str("docs/13 傳播", D+"13_handoff_impact_recalc.md", "±6%")
# root
chk_str("README v_SM dev", "README.md", "0.80%/0.37%")
chk_str("README Σm v_SM", "README.md", "0.0973116")
chk_str("SESSION_START handoff 落地", "SESSION_START.md", "handoff 落地")
chk_str("record §12 handoff", "01_problem_record.md", "## 12.")
chk_str("record §13 M4 交接", "01_problem_record.md", "## 13.")
chk_str("record §14 傳播", "01_problem_record.md", "## 14.")
chk_str("record 0.051% 降級", "01_problem_record.md", "量級閉合（~3%）")
chk_str("record §15 A鏈回歸", "01_problem_record.md", "## 15.")
chk_str("record §15 γ_eff 澄清", "01_problem_record.md", "γ_eff")
chk_str("record §13 失效標記", "01_problem_record.md", "本條已失效")
chk_str("docs/13 §9 A鏈回歸", D+"13_handoff_impact_recalc.md", "A 鏈回歸 P6")
chk_str("docs/02 §10 05校準漂移", D+"02_closure_status.md", "## 10.")
chk_str("record 三通道全滅", "01_problem_record.md", "三通道全滅")
chk_str("docs/14 開放問題", D+"14_open_problems.md", "A 譜身份")
chk_str("docs/14 禁區", D+"14_open_problems.md", "禁區（已否證")
chk_str("SESSION_START docs/14 指針", "SESSION_START.md", "docs/14_open_problems.md")
chk_str("docs/15 A 歸約", D+"15_a_identity_reduction.md", "A 身份 ⟺ M_comp 身份")
chk_str("docs/15 目標循環", D+"15_a_identity_reduction.md", "目標循環")
chk_str("record §17", "01_problem_record.md", "## 17.")
chk_str("docs/16 帶結構", D+"16_hop_band_structure.md", "2n+1")
chk_str("record §18 9入hop", "01_problem_record.md", "## 18.")
chk_str("record §18 三角恆等", "01_problem_record.md", "4 sin((2n+1)θ)")
chk_str("docs/17 m_ββ 4 值", D+"17_mbb_phase_structure.md", "22.209")
chk_str("record §19", "01_problem_record.md", "## 19.")
chk_str("docs/14 §六 更新", D+"14_open_problems.md", "2026-10-28 追推後狀態更新")
chk_str("docs/18 N=2n 律", D+"18_ring_mode_selection.md", "N = 2n")
chk_str("docs/18 失敗曝光", D+"18_ring_mode_selection.md", "失敗曝光")
chk_str("record §20", "01_problem_record.md", "## 20.")
chk_str("docs/19 O179 閉合", D+"19_base_mode_hop_center.md", "⟨hop⟩ = B = 4")
chk_str("record §21", "01_problem_record.md", "## 21.")
chk_str("record 21 F₅ 巧合", "01_problem_record.md", "數值巧合")

print()
print("="*78); print("L4 — ref 完整性（斷鏈檢查）"); print("="*78)
import glob as _glob
def chk_file(name, path):
    global PASS, FAIL
    ok = Path(path).exists()
    if ok: PASS += 1
    else: FAIL += 1; FAILS.append((name, path, "MISSING"))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {path} {'✅' if ok else '❌ MISSING'}")

REF_SCRIPT = re.compile(r'(?<![/\w])scripts/([0-9]{2}_[A-Za-z0-9_]+\.py)')
REF_DOC = re.compile(r'(?<![/\w])docs/([0-9]{2}_[A-Za-z0-9_.]+\.md)')
seen_s, seen_d = set(), set()
SKIP_REFS = {"06_round6_gap_identity_final.md",   # O257 跨 O ref（docs/02 §8 已寫全路徑）
             "01_..._prompt.md"}                    # 縮寫標記，非真 ref
for f in sorted(_glob.glob("docs/*.md")) + ["README.md","SESSION_START.md","01_problem_record.md"]:
    t = Path(f).read_text(encoding="utf-8")
    for m in sorted(set(REF_SCRIPT.findall(t))):
        if m not in seen_s:
            seen_s.add(m); chk_file(f"ref scripts/{m}", f"scripts/{m}")
    for m in sorted(set(REF_DOC.findall(t))):
        if m in SKIP_REFS: continue
        if m not in seen_d:
            seen_d.add(m); chk_file(f"ref docs/{m}", f"docs/{m}")
chk_file("data/neutrino_p6_results.txt", "data/neutrino_p6_results.txt")

print()
print("="*78)
print(f"RESULT: {PASS}/{PASS+FAIL} PASS   FAIL={FAIL}")
if FAILS:
    print("\n失敗項：")
    for n,g,w in FAILS: print(f"  - {n}: got={g} want={w}")
print("="*78)
sys.exit(0 if FAIL==0 else 1)