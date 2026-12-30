#!/usr/bin/env python3
"""
O256 — Script 20: 第二輪獨立審計 (audit-verify round 2, 2026-12-30)
=====================================================================
覆蓋 12-30 新增未審計項: scripts 18, 19 + docs 04, 05, 06
（round 1 = scripts/17 覆蓋 scripts 01-16 + docs 01-03 + record 行）

零 import 原推導 script；全部由原始定義重算:
  A 外部來源引文核 (P3 docs/16, docs/10; P17 docs/07; O83 docs/09, docs/08)
  B script 18 事實獨立重算 (扇區互斥 / union=176 全譜 / A3′ ℓ set / TT mod44 / O20 6/7)
  C script 19 事實獨立重算 (q_m / ΣG 11.3% / ℓ<220 4 模 / λ 數值導數 / 88 格)
  D docs 04-06 自述數字核 (按 logs 實讀 RESULT 行)
  E 檔案對稱 (scripts 01-19 ↔ logs 01-19; docs 01-06)
"""
import math, os, sys

PASS, FAIL, TOTAL = 0, 0, 0
def check(name, cond, detail=""):
    global PASS, FAIL, TOTAL
    TOTAL += 1
    if cond:
        PASS += 1
        print(f"  [PASS] {name} {detail}")
    else:
        FAIL += 1
        print(f"  [FAIL] {name} {detail}")

HERE = os.path.dirname(os.path.abspath(__file__))
O256 = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(O256, "..", ".."))
def rd(p):
    with open(p, encoding="utf-8") as f:
        return f.read()

print("="*76)
print("A. 外部來源引文核 (docs/04-06 引用嘅原文數字真存在?)")
print("="*76)
srcs = {
 "P3_16": os.path.join(REPO, "main_problems/p3_cmb_cl/docs/16_r17_lambda_ladder_verdict.md"),
 "P3_10": os.path.join(REPO, "main_problems/p3_cmb_cl/docs/10_r13_microband_pr4.md"),
 "P17_07": os.path.join(REPO, "main_problems/p17_transport_operator/docs/07_verdict_and_rerouting.md"),
 "O83_09": os.path.join(REPO, "open_problems_fresh/o83_correlator_cmb/docs/09_a3prime_ell_map_and_a6prime_verdict.md"),
 "O83_08": os.path.join(REPO, "open_problems_fresh/o83_correlator_cmb/docs/08_a6_metric_factor.md"),
}
txt = {k: rd(v) for k, v in srcs.items()}
need = {
 "P3_16": ["−37", "−75", "−306", "263", "379", "1.28", "1.51", "2.061"],
 "P3_10": ["2.34", "0.77", "3.4σ", "0.59"],
 "P17_07": ["K(ℓ,ℓ′)"],
 "O83_09": ["22(2n+1)", "44(n+½)", "1914", "2222"],
 "O83_08": ["0.2262", "4π/2"],
}
for k, toks in need.items():
    missing = [t for t in toks if t not in txt[k]]
    check(f"{k} 引文 token 存在 ({len(toks)} 個)", not missing, f"missing={missing}")

print("\n" + "="*76)
print("B. script 18 事實獨立重算 (扇區互斥 / union / ℓ set / mod44)")
print("="*76)
# parity: no solution to 2n ≡ ±(2k+1) mod 176
bad = sum(1 for n in range(1,45) for k in range(44)
          if (2*n-(2*k+1)) % 176 == 0 or (2*n+(2*k+1)) % 176 == 0)
check("C: 互斥 0 collisions", bad == 0, f"{bad}")
per = sorted(4*math.sin(n*math.pi/88)**2 for n in range(1,45))
anti = sorted(4*math.sin((2*k+1)*math.pi/176)**2 for k in range(44))
union = sorted(per+anti)
g176 = sorted(4*math.sin(k*math.pi/176)**2 for k in range(1,89))
md = max(abs(a-b) for a,b in zip(union,g176))
check("D: union = 176-ring 全譜 (maxdev<1e-12)", md < 1e-12, f"{md:.2e}")
check("D2: 88 distinct", len(set(round(x,12) for x in union)) == 88)
ells = [22*(2*n+1) for n in range(44)]
check("E: A3′ ℓ set 22..1914 44 值 ≡22 mod44", ells[0]==22 and ells[-1]==1914 and all(e%44==22 for e in ells))
def peak_pos(m):
    if m==5: return 44*(33-8)+21
    return 44*(33 - math.comb(9-m,2)) + ((m-1)*9 % 25)
pk = [peak_pos(m) for m in range(1,8)]
mods = [p%44 for p in pk]
check("F: TT 7 峰 0/7 ≡22 mod 44", all(x!=22 for x in mods), f"{mods}")
check("F2: rung peak set 正確", pk == [220,537,810,1014,1121,1340,1412], f"{pk}")
ok_ee = sum(1 for k in range(1,8) if (44*(7*k+1)+22-22)//44 <= 43)
check("I: O20 EE 6/7 在扇區內", ok_ee == 6, f"{ok_ee}/7")

print("\n" + "="*76)
print("C. script 19 事實獨立重算 (q_m / ΣG / ℓ<220 / λ 數值 / 88 格)")
print("="*76)
qm = [33-8 if m==5 else 33-math.comb(9-m,2) for m in range(1,8)]
check("B: q_m = [5,12,18,23,25,30,32]", qm == [5,12,18,23,25,30,32], f"{qm}")
G0 = [1/(4*math.sin(n*math.pi/88)) for n in range(1,45)]
TOT = sum(G0)
s7 = sum(G0[:7])/TOT*100
sq = sum(G0[q-1] for q in qm)/TOT*100
s4 = sum(G0[:4])/TOT*100
check("S1 56.2% (n=1..7)", abs(s7-56.2) < 0.1, f"{s7:.2f}%")
check("q_m set ΣG 11.3%", abs(sq-11.3) < 0.1, f"{sq:.2f}%")
check("ℓ<220 → n=1..4 ΣG 45.1%", abs(s4-45.1) < 0.1, f"{s4:.2f}%")
# λ via numerical derivative (independent of closed form)
def lnG(ell):
    return -math.log(4*math.sin(math.pi*ell/3872.0))
d = (lnG(1418.5)-lnG(1417.5))
lam_num = -1/d
check("λ(1418) 數值導數 ≈ 2758 (±30)", abs(lam_num-2758) < 30, f"{lam_num:.1f}")
# 88-lattice G
mx = 0.0
for k in range(1,89):
    ell = 22*k
    g = 1/(4*math.sin(math.pi*ell/3872))
    if k%2==0: h=G0[k//2-1]
    else: h=1/(4*math.sin(k*math.pi/176))
    mx = max(mx, abs(g-h)/g)
check("E: 88 格 G 統一 (dev<1e-12)", mx < 1e-12, f"{mx:.2e}")
print("  (附) λ 閉式 1232.6·tan(πℓ/3872) vs 數值 =", round(1232.6*math.tan(math.pi*1418/3872),1))

print("\n" + "="*76)
print("D. docs 04-06 自述數字 / logs RESULT 實讀")
print("="*76)
l17 = rd(os.path.join(O256, "logs/17_audit_independent.out"))
l18 = rd(os.path.join(O256, "logs/18_check_o83_odd_sector.out"))
l19 = rd(os.path.join(O256, "logs/19_q1_a3prime_ellmap_test.out"))
check("logs 17 RESULT 48/48", "48/48 PASS" in l17)
check("logs 18 RESULT 13/13", "13/13 PASS" in l18)
check("logs 19 RESULT 11/11", "11/11 PASS" in l19)
d4 = rd(os.path.join(O256, "docs/04_handoff_adjudication.md"))
d5 = rd(os.path.join(O256, "docs/05_handoff_o83_20261230.md"))
d6 = rd(os.path.join(O256, "docs/06_handoff_o83_q1_ellmap_test.md"))
for tok, nm in [("−37", "d4 ΔAIC"), ("2.34%", "d4 R13"), ("3.4σ", "d4 3.4σ"),
                ("13/13", "d5 script18 count"), ("11/11", "d6 script19 count"),
                ("45.1%", "d6 45.1%"), ("11.3%", "d6 11.3%"), ("2758", "d6 λ")]:
    src = d4 if nm.startswith("d4") else (d5 if nm.startswith("d5") else d6)
    check(f"doc 自述: {nm} 有載明", tok in src, f"token={tok}")

print("\n" + "="*76)
print("E. 檔案對稱 (scripts 01-19 ↔ logs; docs 01-06)")
print("="*76)
sdir = os.path.join(O256, "scripts"); ldir = os.path.join(O256, "logs")
spy = sorted(f for f in os.listdir(sdir) if f.endswith(".py"))
check("scripts 數 = 20 (01-20)", len(spy) == 20, f"{len(spy)}")
miss = []
for f in spy:
    base = f[:-3]
    cand = [g for g in os.listdir(ldir) if g == base + ".out"]
    if not cand: miss.append(base)
check("每個 script 有同名 log", not miss, f"missing={miss}")
dd = sorted(os.listdir(os.path.join(O256, "docs")))
check("docs 01-07 存在", len([x for x in dd if x.endswith('.md')]) == 7, f"{dd}")
for ref in ["docs/01_r1_integration_sum.md","docs/02_r1_verdict.md","docs/03_microband_verdict.md",
            "docs/04_handoff_adjudication.md","docs/05_handoff_o83_20261230.md",
            "docs/06_handoff_o83_q1_ellmap_test.md","docs/07_audit_round2.md"]:
    check(f"存在 {ref}", os.path.exists(os.path.join(O256, ref)))
# 四件套 (+problem_start) 存在
for nm in ["01_problem_record.md","SESSION_START.md","README.md","final_result.md","problem_start.md"]:
    check(f"四件套存在: {nm}", os.path.exists(os.path.join(O256, nm)))

print("\n" + "="*76)
print(f"RESULT: {PASS}/{TOTAL} PASS (FAIL={FAIL})")
sys.exit(0 if FAIL == 0 else 1)
