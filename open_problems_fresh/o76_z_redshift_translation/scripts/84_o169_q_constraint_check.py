#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/84: ★★★ O169 之 q 約束（πR 端點）獨立覆核 (第 63 輪, 2026-12-31)
================================================================
O169 第十九輪 (2026-12-31T03:55) 回答本 O 第 58 輪之問「若你側有獨立約束 q 之來源」:
  πR 端點 + z_max = F_proj = 17 (1+z = 18 端點) + 譜 b = ⟨sec⟩_{1..28} = 1.24141811 (q-independent)
  (17/18)(log_q 18 + b) = π  ⟹  log_q 18 = 18π/17 − b = 2.0849741111
  ⟹ q = 18^{1/(18π/17 − b)} = **3.99996912** (dev(4) = −3.09e-5, rel −7.72e-6)
  誤用 b21 (低 z 窗) ⟹ q = 3.7026 ⟹ 約束專屬 K=28 之 b
本輪: **不照收**, 用 mpmath 50 位獨立重算全部數字 (含 ⟨sec⟩_{1..28} 自算), 並查端點誤差傳播。
"""
import math, json, sys
from pathlib import Path
import mpmath as mp
mp.mp.dps = 50

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond); (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ""))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/84 - O169 q 約束 (πR 端點) 獨立覆核 (第 63 輪)")
print("=" * 78)

def sec_bar(K):
    return sum(mp.mpf(1) / mp.cos(mp.pi * mp.mpf(n) / 88) for n in range(1, K + 1)) / K

print("\n" + "=" * 78); print("A. ⟨sec⟩_{1..K} 自算 (mpmath 50 位)"); print("=" * 78)
tbl = {}
for K in (21, 22, 28):
    s = sec_bar(K); tbl[K] = s
    print(f"  K = {K:2d}: ⟨sec⟩ = {mp.nstr(s, 12)}")
chk("A1  ⟨sec⟩_{1..28} = 1.24141811 (對上 O169 之數)",
    abs(tbl[28] - mp.mpf('1.24141811')) < mp.mpf('5e-9'), f"{mp.nstr(tbl[28], 12)}")
chk("A2  ⟨sec⟩_{1..21} = 1.118357 (本 O docs/45 之數, 低 z 窗)",
    abs(tbl[21] - mp.mpf('1.118357')) < mp.mpf('5e-7'), f"{mp.nstr(tbl[21], 12)}")

print("\n" + "=" * 78); print("B. ★★ 解 q: log_q 18 = 18π/17 − b"); print("=" * 78)
b = tbl[28]
logq18 = 18 * mp.pi / 17 - b
q = mp.power(18, 1 / logq18)
print(f"  18π/17 = {mp.nstr(18*mp.pi/17, 14)}")
print(f"  b      = {mp.nstr(b, 14)}")
print(f"  log_q 18 = {mp.nstr(logq18, 14)}")
print(f"  ⟹ q = 18^(1/(18π/17 − b)) = **{mp.nstr(q, 14)}**")
dev = q - 4
print(f"  距 4: 絕對 {mp.nstr(dev, 6)}, 相對 **{mp.nstr(dev/4, 6)}**")
chk("B1  重現 q = 3.99996912 (7 位)",
    abs(q - mp.mpf('3.99996912')) < mp.mpf('5e-8'), f"q = {mp.nstr(q, 10)}")
chk("B2  相對偏離 ≈ −7.72e-6", abs(dev / 4 + mp.mpf('7.72e-6')) < mp.mpf('5e-8'),
    f"rel = {mp.nstr(dev/4, 6)}")
chk("B3  ★ q 距 4 < 10 ppm ⟹ 端點約束實質鎖 q = 4", abs(dev / 4) < mp.mpf('1e-5'),
    f"|rel| = {mp.nstr(abs(dev/4), 5)}")

print("\n" + "=" * 78); print("C. ★ 代回端點: D_A(ℓ_Nyq)/R = π"); print("=" * 78)
ell_N = mp.log(18) / mp.log(q)
DA_R = (1 - mp.power(q, -ell_N)) * (ell_N + b)
print(f"  ℓ_Nyq = log_q 18 = {mp.nstr(ell_N, 14)}")
print(f"  D_A/R = (1 − q^{{−ℓ}})(ℓ + b) = {mp.nstr(DA_R, 30)}")
print(f"  π                             = {mp.nstr(mp.pi, 30)}")
print(f"  差 = {mp.nstr(abs(DA_R - mp.pi), 6)} (相對 {mp.nstr(abs(DA_R-mp.pi)/mp.pi, 6)})")
chk("C1  ★★ 代回後 D_A(ℓ_Nyq)/R = π 至 < 1e-40（恆等, 因 q 由此式解出）",
    abs(DA_R - mp.pi) < mp.mpf('1e-40'), f"差 = {mp.nstr(abs(DA_R-mp.pi), 4)}")

print("\n" + "=" * 78); print("D. ★ q = 4 精確時之端點殘差 (= 約束之實際解析度)"); print("=" * 78)
ell4 = mp.log(18) / mp.log(4)
DA4 = (1 - mp.power(4, -ell4)) * (ell4 + b)
res4 = DA4 / mp.pi - 1
print(f"  ℓ(1+z=18, q=4) = log_4 18 = {mp.nstr(ell4, 20)}")
print(f"  D_A/R = {mp.nstr(DA4, 20)}")
print(f"  D_A/(πR) − 1 = **{mp.nstr(res4, 6)}** (相對)")
chk("D1  q=4 精確下端點殘差為 ~3.5e-6 級 (對上 O169 之 ±3.49e-6)",
    abs(res4) < mp.mpf('1e-5'), f"{mp.nstr(res4, 6)}")
# 端點誤差傳播: 端點 dev ±3.49e-6 ⟹ q 誤差
dq = mp.mpf('3.49e-6') * abs(q) / abs(mp.log(18)) * abs(logq18)
print(f"  ★ 傳播: 端點 dev ±3.49e-6 ⟹ q 誤差 ≈ **±{mp.nstr(dq, 4)}**")
chk("D2  傳播後 q 誤差 ≈ ±9.8e-6", abs(dq - mp.mpf('9.8e-6')) < mp.mpf('3e-6'),
    f"±{mp.nstr(dq, 4)}")

print("\n" + "=" * 78); print("E. ★ 排他性: 誤用低 z 窗 b21 會得 q ≠ 4"); print("=" * 78)
b21 = tbl[21]
q21 = mp.power(18, 1 / (18 * mp.pi / 17 - b21))
print(f"  b21 = {mp.nstr(b21, 12)} ⟹ q = **{mp.nstr(q21, 8)}**")
chk("E1  用 b21 得 q ≈ 3.7026 (對上 O169)",
    abs(q21 - mp.mpf('3.7026')) < mp.mpf('5e-4'), f"q21 = {mp.nstr(q21, 8)}")
chk("E2  ★ 約束專屬 K = 28 之 b（b21 版本距 4 為 "
    "−7.4e-2 級 ⟹ 明細分辨）", abs(q21 - 4) > mp.mpf('0.2'),
    f"|q21 − 4| = {mp.nstr(abs(q21-4), 4)}")

print("\n" + "=" * 78); print("F. 判詞"); print("=" * 78)
print(f"  ① 獨立重算 ⟨sec⟩_{{1..28}} = {mp.nstr(b, 12)} ⟹ 對上 O169 之 1.24141811")
print(f"  ② q = {mp.nstr(q, 10)} ⟹ 距 4: 絕對 {mp.nstr(dev, 5)}, 相對 {mp.nstr(dev/4, 5)} (7.72 ppm)")
print(f"  ③ 代回 D_A(ℓ_Nyq)/R = π 至 {mp.nstr(abs(DA_R-mp.pi), 4)} (恆等)")
print(f"  ④ q = 4 精確時端點殘差 {mp.nstr(res4, 5)}；誤差傳播 ⟹ q ±{mp.nstr(dq, 4)}")
print(f"  ⑤ 用 b21 得 q = {mp.nstr(q21, 6)} ⟹ 約束專屬 K=28 之 ⟨sec⟩")
print(f"  ⑥ ⟹ **接受**：O169 之 πR 端點獨立鎖 q = 4（7.7 ppm），與本 O 第 58 輪")
print(f"     『數據唔鎖 q、結構鎖 q=4』互補 —— 本 O 之 q 掃描 (最佳 5, Δχ² 4.44)")
print(f"     與此端點約束一致, 端點約束強度遠勝 SN 數據")

print("\n" + "=" * 78)
print(f"O76/84: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'sec28': mp.nstr(b, 20), 'sec21': mp.nstr(b21, 20), 'sec22': mp.nstr(tbl[22], 20),
       'logq18': mp.nstr(logq18, 20), 'q_solved': mp.nstr(q, 20),
       'dev_from_4_abs': mp.nstr(dev, 8), 'dev_from_4_rel': mp.nstr(dev / 4, 8),
       'DA_over_R': mp.nstr(DA_R, 30), 'pi': mp.nstr(mp.pi, 30),
       'residual_at_q4_rel': mp.nstr(res4, 8), 'q_err_est': mp.nstr(dq, 6),
       'q_with_b21': mp.nstr(q21, 10),
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '84_o169_q_constraint_check.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/84_o169_q_constraint_check.json")
sys.exit(1 if FAIL else 0)
