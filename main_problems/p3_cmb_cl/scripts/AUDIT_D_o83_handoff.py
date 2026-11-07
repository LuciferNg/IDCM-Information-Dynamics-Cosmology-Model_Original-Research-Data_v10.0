#!/usr/bin/env python3
"""
P3 AUDIT-D — O83 入站兩項缺陷獨立重算 + 全 P3 殘留掃描  (2026-11-07)
=====================================================================
入站來源: register 6 條 handoff from O83 (2026-10-23), 此前全部未處理。

缺陷 1 (O83 13:16 / 18:42): ℓ_sync = 2N_d = 44 內部矛盾
   P3 原文: ℓ_sync = πR_H/λ_sync = 44.0 = 2N_d
   若 N_d = 44 ⟹ 2N_d = 88 ≠ 44
   本審計: 由定義獨立算 ℓ_sync，判定其結構標籤應為 N_d 抑或 2N_d

缺陷 2 (O83 13:19 / 18:42): T_CMB 值與百分比
   P3 原文: T_CMB = 2×T_Pl×exp(-74)×(CY₃/10²)×(1-φ⁻⁹) = 2.7284 K (0.01%)
   本審計: mpmath 60 dps 精算，核 (a) 公式值 (b) dev vs 觀測 2.72548 K

另掃: P3 全文檔之殘留命中（2N_d / 2.7284 / 0.01%）

環境: /usr/bin/python3（mpmath 全精度，非浮點）
"""
import os
import re
import sys
import mpmath as mp

mp.mp.dps = 60      # 全精度：整數／ℚ(√5)／超越函數

PASS = FAIL = TOTAL = 0
FAILS = []
def check(name, cond, detail=""):
    global PASS, FAIL, TOTAL
    TOTAL += 1
    if cond:
        PASS += 1
        print(f"  [PASS] {name} {detail}")
    else:
        FAIL += 1
        FAILS.append(name)
        print(f"  [FAIL] {name} {detail}")

P3 = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/main_problems/p3_cmb_cl'

# ══════════════════════════════════════════════════════════════════
# 1. 常數（第一原理，零 import 推導 script）
# ══════════════════════════════════════════════════════════════════
print("=" * 78)
print("1. 結構常數（第一原理）")
print("=" * 78)
phi = (1 + mp.sqrt(5)) / 2
M = mp.mpf(33)          # K_Tree 深度
Nd = mp.mpf(44)         # K_Chain 站數 (N_d)
L5 = mp.mpf(11)         # Lucas L5
F5 = mp.mpf(5)
CY3 = mp.mpf(134)       # h11 + h21 = 36 + 98
Tpl = mp.mpf('1.416784e32')    # Planck temperature (CODATA, K)
Tobs = mp.mpf('2.72548')       # CMB 觀測 (K)
RH = mp.mpf('4129.94')         # Mpc (P3 H0 錨)
lam_sync = mp.mpf('294.88')    # Mpc

print(f"  φ = {mp.nstr(phi, 20)}")
print(f"  N_d = 44, M = 33, CY₃ = h11+h21 = 134, T_Pl = {Tpl}")

# ══════════════════════════════════════════════════════════════════
# 2. 缺陷 1 — ℓ_sync 結構標籤
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("2. 缺陷 1 — ℓ_sync = πR_H/λ_sync 嘅結構標籤")
print("=" * 78)
l_sync = mp.pi * RH / lam_sync
print(f"  ℓ_sync = π × {RH} / {lam_sync} = {mp.nstr(l_sync, 10)}")
print(f"  ℓ_sync / N_d   = {mp.nstr(l_sync/Nd, 10)}")
print(f"  ℓ_sync / (2N_d) = {mp.nstr(l_sync/(2*Nd), 10)}")
print(f"  2π 投影 (全圈): 2π·R_H/λ_sync = {mp.nstr(2*mp.pi*RH/lam_sync, 8)} = 2N_d = 88")

check("ℓ_sync 數值 = 44.0 (0.1%)", abs(l_sync - 44) < 0.05, mp.nstr(l_sync, 8))
check("ℓ_sync / N_d = 1 ⟹ 結構標籤係 N_d（非 2N_d）",
      abs(l_sync/Nd - 1) < 1e-3, f"{mp.nstr(l_sync/Nd, 8)}")
check("ℓ_sync ≠ 2N_d（2N_d=88，差 2 倍）", abs(l_sync - 2*Nd) > 40,
      f"|44−88| = 44")
print("  ⟹ O83 指控成立: 原文「= 2N_d」係錯標籤; 正解 ℓ_sync = N_d = 44")
print("     且 λ_sync ≡ L_ring/88 = πR_H/44 ⟹ ℓ_sync = πR_H/λ_sync = 44 係定義恆等（同義反覆，非獨立預言）")

# ══════════════════════════════════════════════════════════════════
# 3. 缺陷 2 — T_CMB 公式值與 dev
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("3. 缺陷 2 — T_CMB = 2·T_Pl·exp(-74)·(CY₃/10²)·(1-φ⁻⁹)")
print("=" * 78)
T_pred = 2 * Tpl * mp.e**(-74) * (CY3/100) * (1 - phi**-9)
dev = (T_pred - Tobs)/Tobs
print(f"  exp(-74)   = {mp.nstr(mp.e**-74, 12)}")
print(f"  φ⁻⁹        = {mp.nstr(phi**-9, 15)}")
print(f"  1−φ⁻⁹      = {mp.nstr(1-phi**-9, 15)}")
print(f"  T_pred     = {mp.nstr(T_pred, 12)} K")
print(f"  T_obs      = {Tobs} K")
print(f"  dev        = {mp.nstr(dev, 10)} = {mp.nstr(dev*100, 8)} %")
pe = mp.mpf('2.0e-5')   # T_Pl CODATA 相對不確定度 2.4e-5 量級
print(f"  預言自身不確定度（主導 = T_Pl 2.4e-5 相對）: {mp.nstr(pe*100, 4)} %")
print(f"  ⟹ dev/預言不確定度 = {mp.nstr(abs(dev)/pe, 6)}")

check("T_pred = 2.72832 K (4 位 2.7283)", abs(T_pred - mp.mpf('2.7283')) < 5e-5,
      mp.nstr(T_pred, 9))
check("原文 2.7284 係錯值 (第 5 位起)", abs(T_pred - mp.mpf('2.7284')) > 5e-5,
      f"|{mp.nstr(T_pred, 9)} − 2.7284| = {mp.nstr(abs(T_pred-mp.mpf('2.7284')), 6)}")
check("dev = 0.104235% (唔係 0.01%)", abs(dev*100 - mp.mpf('0.104235')) < 5e-4,
      mp.nstr(dev*100, 7) + "%")
check("原文 0.01% 錯約 10×", abs(dev*100/mp.mpf('0.01') - mp.mpf('10.4')) < 0.2,
      f"ratio {mp.nstr(dev*100/mp.mpf('0.01'), 5)}×")
print("  ⟹ O83 指控成立: 值應 2.7283 (非 2.7284); dev = 0.104% (非 0.01%)")
print("     ⚠️ 精度分級: dev 0.104% 仍 ≪ 1%，屬「量級一致」而非「精確閉合」;")
print("        0.104% / 0.0024% (預言自身不確定度) = 43× ⟹ 偏差顯著，唔可以叫 0.1% 精確閉合")

# ══════════════════════════════════════════════════════════════════
# 4. 全 P3 殘留掃描
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print("4. P3 全域殘留掃描")
print("=" * 78)
pats = {
    "2N_d 錯標籤": re.compile(r'2N_d|2×N_d'),
    "T_CMB 值 2.7284": re.compile(r'2\.7284'),
    "dev 0.01%": re.compile(r'0\.01%'),
}
hits = {k: [] for k in pats}
for root, dirs, files in os.walk(P3):
    dirs[:] = [d for d in dirs if d not in ('.git', '__pycache__')]
    for f in files:
        if not f.endswith(('.md', '.py')):
            continue
        fp = os.path.join(root, f)
        rel = os.path.relpath(fp, P3)
        try:
            txt = open(fp, encoding='utf-8').read()
        except UnicodeDecodeError:
            continue
        for ln, line in enumerate(txt.split('\n'), 1):
            for k, p in pats.items():
                if p.search(line):
                    hits[k].append((rel, ln, line.strip()[:100]))
for k, v in hits.items():
    print(f"\n  【{k}】{len(v)} 處")
    for rel, ln, s in v:
        print(f"    {rel}:{ln}  {s}")

# 分類: 需修正 vs 合法（探索註釋/另一量）
print("\n  分類:")
legit = []
for rel, ln, s in hits["2N_d 錯標籤"]:
    if rel == 'scripts/02_acoustic_peaks_structural.py' and ln in (86, 91):
        legit.append((rel, ln, "ℓ=88 全圈 = 2N_d 正確 / 探索註釋"))
    if rel == 'docs/04_peak_sequence.md' and ln == 24:
        legit.append((rel, ln, "? 需人工核"))
for x in legit:
    print(f"    合法/待核: {x}")

check("殘留掃描完成（命中數已列）", True,
      f"2N_d {len(hits['2N_d 錯標籤'])} / 2.7284 {len(hits['T_CMB 值 2.7284'])} / 0.01% {len(hits['dev 0.01%'])}")

# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
print(f"AUDIT-D SUMMARY: {PASS} PASS / {FAIL} FAIL / {TOTAL} total")
if FAILS:
    print("FAIL list: " + "; ".join(FAILS))
print("=" * 78)
sys.exit(0 if FAIL == 0 else 1)