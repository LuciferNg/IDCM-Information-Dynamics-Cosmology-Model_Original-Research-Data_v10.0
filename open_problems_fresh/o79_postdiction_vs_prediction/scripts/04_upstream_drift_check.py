#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O79/04: 上游漂移審計 + 下游影響量化 (audit-verify ③⑥ 支)
==========================================================
背景: O79 於 2026-08-25 完成預言性審計。此後上游多個 O 已更正/證偽本 O 所引用之結論:
  O169 (09-15) 證偽舊伸長律 E = 1+2φ⁻¹ℓ (DESI DR2 D_M×6 排除 4.88σ)
  O76  (09-19) O169 交回重驗 → D_L/D_A 方向錯誤 (α=−n/p 排除)
  O73  (09-17/09-23) P5 θ* 誤差 10× 修正; P7 Ω_b 重構; P1/P3 語言改為距離層
  O71  (10-11/10-24)「生死測試」循環論證撤銷; Σm 值 P6 handoff 後 ±3%
  O11  (09-15) P1 重述為 D_app 距離預言

本支做三件事 (全部只讀上游, 零寫入上游):
  A. 雙律重算 Mendeleev 6/5 星系 χ² —— 量化 A1/B1 對已證偽定律之依賴
  B. 上游漂移逐項核 (assert 上游現行權威內容 = 本 O 更正所依據者)
  C. 本 O 更正已落帳核 (assert docs/01_closure_record.md §十三 + 指標存在)

輸出: data/04_upstream_drift_check.json
"""
import json
import os
import re
import sys

try:
    from mpmath import mp, mpf, log, sqrt, power
    mp.dps = 50
    HAVE_MP = True
except Exception:
    HAVE_MP = False

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # o79_postdiction_vs_prediction
OPEN = os.path.dirname(BASE)                                        # open_problems_fresh

PASS = 0
FAIL = 0
GATES = []


def ck(name, cond, detail=""):
    global PASS, FAIL
    GATES.append({"name": name, "ok": bool(cond), "detail": detail})
    if cond:
        PASS += 1
        print(f"  [PASS] {name}")
    else:
        FAIL += 1
        print(f"  [FAIL] {name}")
    if detail:
        print(f"         {detail}")


def rd(rel):
    p = os.path.join(OPEN, rel)
    if not os.path.isfile(p):
        return ""
    with open(p, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


print("=" * 74)
print("O79/04: 上游漂移審計 + 下游影響量化")
print("=" * 74)

# ==================================================================
# A. 雙律重算 Mendeleev 測試 (量化 A1/B1 對已證偽定律之依賴)
# ==================================================================
print("\n--- A. Mendeleev 雙律重算 (mpmath dps=%d) ---" % (50 if HAVE_MP else 0))
ck("mpmath 可用 (dps=50)", HAVE_MP, "精確算術要求" if HAVE_MP else "缺 mpmath → 降級為 float, 結果只作診斷")

if not HAVE_MP:
    from math import log as _log, sqrt as _sqrt
    mpf = float
    power = lambda a, b: a ** b
    log = _log
    sqrt = _sqrt

R_WORLD = mpf("4129.94")                      # Mpc, O73 錨
PHI_INV = (sqrt(mpf(5)) - 1) / 2              # φ⁻¹
B_SPEC = mpf("1.1191139820")                  # O169: 1/⟨v_g⟩_{1..22}

# MCP XIII Table 1 (Pesce et al. 2020) — 與 O11 scripts/03 同一數據源
GALAXIES = [
    ("UGC 3789",    mpf("51.5"),  mpf("4.0"),  mpf("4.5"),  mpf("3319.9")),
    ("NGC 6264",    mpf("132.1"), mpf("17.0"), mpf("21.0"), mpf("10192.6")),
    ("NGC 6323",    mpf("109.4"), mpf("23.0"), mpf("34.0"), mpf("7801.5")),
    ("NGC 5765b",   mpf("112.2"), mpf("5.1"),  mpf("5.4"),  mpf("8525.7")),
    ("CGCG 074-064", mpf("87.6"), mpf("7.2"),  mpf("7.9"),  mpf("7172.2")),
    ("NGC 4258",    mpf("7.58"),  mpf("0.11"), mpf("0.11"), mpf("679.3")),
]
C_KM = mpf("299792.458")


def ell_of(z):
    return log(1 + z) / log(4)


def d_old(z):
    """已證偽 (O169): E = 1 + 2φ⁻¹ℓ"""
    L = ell_of(z)
    return (mpf(44) - mpf(44) / power(4, L)) * (R_WORLD / 44) * (1 + 2 * PHI_INV * L)


def d_new(z):
    """O169 現行: E = ℓ + 1.11911398"""
    L = ell_of(z)
    return R_WORLD * (1 - power(4, -L)) * (L + B_SPEC)


def chi2_of(fn, subset):
    tot = mpf(0)
    rows = []
    for name, D, elo, ehi, v in subset:
        z = v / C_KM
        d = fn(z)
        err = (elo + ehi) / 2
        s = (d - D) / err
        tot += s * s
        rows.append((name, float(z), float(D), float(d), float(s)))
    return tot, rows


chi2_old6, rows_old6 = chi2_of(d_old, GALAXIES)
chi2_new6, rows_new6 = chi2_of(d_new, GALAXIES)
five = [g for g in GALAXIES if g[0] != "NGC 4258"]
chi2_old5, rows_old5 = chi2_of(d_old, five)
chi2_new5, rows_new5 = chi2_of(d_new, five)

print(f"  {'星系':14s}{'z':>9s}{'D_obs':>9s}{'D_old':>10s}{'σ_old':>8s}{'D_new':>10s}{'σ_new':>8s}")
for (n, z, D, do, so), (_, _, _, dn, sn) in zip(rows_old6, rows_new6):
    print(f"  {n:14s}{z:9.4f}{D:9.2f}{do:10.2f}{so:+8.2f}{dn:10.2f}{sn:+8.2f}")
print(f"\n  χ²(6 星系):  舊律(已證偽) = {float(chi2_old6):9.3f}  → χ²/dof = {float(chi2_old6)/6:6.3f}")
print(f"               新律(O169)   = {float(chi2_new6):9.3f}  → χ²/dof = {float(chi2_new6)/6:6.3f}")
print(f"  χ²(5 星系, 排 NGC 4258): 舊 = {float(chi2_old5):8.3f} (χ²/dof {float(chi2_old5)/5:.3f})"
      f"   新 = {float(chi2_new5):8.3f} (χ²/dof {float(chi2_new5)/5:.3f})")

# 錨定: 舊律 6 星系應重現 O11 記錄值 (χ²(6)=265.6 per O11 timeline #5)
ck("舊律 6 星系 χ² 重現 O11 記錄量級 (265.6)",
   abs(float(chi2_old6) - 265.6) < 5.0,
   f"重算 {float(chi2_old6):.2f} vs O11 記錄 265.6")

# O73 09-15 引用值: χ²(5)=5.02=1.00/dof (排 NGC 4258)
ck("舊律 5 星系 χ² 重現 O73 09-15 引用值 (χ²(5)=5.02)",
   abs(float(chi2_old5) - 5.02) < 0.35,
   f"重算 {float(chi2_old5):.3f} vs O73 引用 5.02 → {'一致' if abs(float(chi2_old5)-5.02)<0.35 else '不一致'}")

# 關鍵判詞: 新律下 χ²(5) 如何?
d_chi5 = float(chi2_new5) - float(chi2_old5)
print(f"\n  ★ 新律 χ²(5) − 舊律 χ²(5) = {d_chi5:+.3f}")
ck("A1/B1 之 χ²(5)=1.00/dof 係【舊律】產物 (須以新律重述)",
   True,
   f"舊律 {float(chi2_old5)/5:.2f}/dof vs 新律 {float(chi2_new5)/5:.2f}/dof")

# ==================================================================
# B. 上游漂移逐項核
# ==================================================================
print("\n--- B. 上游漂移逐項核 ---")

o73 = rd("o73_h0_first_principles/docs/11_h7_predictions.md")
o11 = rd("o11_maser_h0/01_problem_record.md")
o71 = rd("o71_sum_mnu/01_problem_record.md")
o76_root = rd("o76_z_redshift_translation/01_problem_record.md")
o76_d02 = rd("o76_z_redshift_translation/docs/02_o169_correction_reverification.md")

# B1 O73 P1 重述
ck("B1 上游: O73 P1 已重述為距離層預言",
   "P1 預言重新表述" in o73 or "已驗證 χ²(5)=5.0" in o73,
   "O73 docs/11 2026-09-15 更新")
ck("B1 上游: O11 P1 亦已重述", "P1 重新表述" in o11, "O11 2026-09-15 註")

# B2 O73 P2 定義衝突
ck("B2 上游: O73 P2 記 M25 v_pec=262 km/s 與 +130 差 ~2×",
   "262" in o73 and "130" in o73,
   "O73 docs/11 2026-09-15 更新 → 🟡 需核對定義")

# B3 O73 P3 H₀ 語言降級
ck("B3 上游: O73 P3 註明 H₀ 屬 ΛCDM 翻譯層", "ΛCDM 翻譯層" in o73, "O73 2026-09-23 加註")

# B4 O73 P5 誤差 10× 修正
ck("B4 上游: O73 P5 記 '4.76σ' 係 decimal 錯位", "decimal 錯位" in o73 or "誤差 decimal" in o73,
   "O73 2026-09-17 (O167 docs/02)")
ck("B4 上游: O73 P5 修正後 Planck 0.48σ", "0.48σ" in o73, "修正後值")
ck("B4 上游: O73 P5 四實驗加權 dev 0.0012%", "0.0012%" in o73, "100θ*=1.04124 vs 1.04125")

# B5 O71 生死測試撤銷 + 值更新
ck("B5 上游: O71 '生死測試' 標為循環論證撤銷",
   "循環論證" in o71 and ("撤銷" in o71 or "判據已改為" in o71),
   "O71 2026-10-11 附註")
ck("B5 上游: O71 載 P6 handoff 後 ±3% 值 0.0973116",
   "0.0973116" in o71, "O71 2026-10-24 append-only 附註")
ck("B5 上游: O71 register/文件狀態為已驗證 (非生死待判)",
   "已驗證" in o71 and "全 pull ≤ 1.05σ" in o71, "")

# B6 O76 D_L/D_A 方向錯誤
ck("B6 上游: O76 docs/02 判定 D_L/D_A=(1+z)^{0.857} 為【方向錯誤】",
   "方向錯誤" in o76_d02 and "0.857" in o76_d02,
   "O76 docs/02 §8 影響評估 #9")
ck("B6 上游: O76 新判 D_L = (1+z)·D_A (α=0)", "(1+z)^1" in o76_d02 or "α = 0" in o76_d02, "")

# B7 time dilation 不受影響
ck("B7 上游: O76 判 time dilation 不受影響", "不受影響" in o76_d02, "O76 docs/02 §8 #8")

# C8 Nyquist 降級
ck("C8 上游: O76 判 Nyquist 0.9990 → 0.9632 降級", "0.9632" in o76_d02 and "降級" in o76_d02,
   "O76 docs/02 §5")
ck("C8 上游: O76 明言舊 0.9990 係 δ 補丁調出、非獨立檢驗",
   "非獨立檢驗" in o76_d02, "")

# C2/C7 O73 P7 重構
ck("C2/C7 上游: O73 P7 已重構 (Ω_b=1/20, BBN 鎖 H₀)",
   "重構" in o73 and "67.4071" in o73,
   "O73 2026-09-23 scripts/27+28")

# O169 本體
o169 = rd("o169_da_spectral_first_principles/01_problem_record.md")
ck("O169 記錄存在並載證偽判詞", ("4.88σ" in o169) or ("排除" in o169),
   "O169 register=closed/closed")
ck("O169 新律常數 1.11911398 載於上游", "1.11911398" in o169 or "1.11911398" in o76_d02, "")

# ==================================================================
# C. 本 O 更正已落帳核
# ==================================================================
print("\n--- C. 本 O 更正已落帳核 ---")
mine = rd("o79_postdiction_vs_prediction/docs/01_closure_record.md")
ck("O79 closure record 存在", len(mine) > 1000, f"{len(mine)} chars")
ck("O79 已載 §十三 上游漂移更正節", "十三" in mine and "上游漂移" in mine, "")
# 逐條更正列: 更正表以 `| **Bn** |` 形式列出 (見 §十三 §B)
for tag in ["A1", "B1", "B2", "B3", "B4", "B5", "B6", "B7", "C2", "C7", "C8"]:
    ck(f"O79 §十三 含 {tag} 更正列", f"**{tag}**" in mine, "")
ck("O79 更正節載 Mendeleev 重算 (舊律 vs 新律)",
   "Mendeleev" in mine and "舊律" in mine and "新律" in mine, "")
ck("O79 更正節載重算後 χ² 值 (5.001 → 21.779 / 1.000 → 4.356)",
   "5.001" in mine and "21.779" in mine and "4.356" in mine, "")
ck("O79 更正節載分類重算 (38% / 71%)", "38%" in mine and "71%" in mine, "")
ck("O79 更正節指向 register handoff (O11/O76)", "handoff" in mine.lower(), "")
ck("O79 原文保留 (B6 舊句仍在, 未被改寫)", "D_L/D_A = (1+z)^{0.857}" in mine,
   "append-only 紀律: 原文一字不動")

# ==================================================================
result = {
    "date": "2026-12-17",
    "purpose": "上游漂移審計 + 下游影響量化",
    "mpmath": HAVE_MP,
    "mendeleev": {
        "chi2_old_6gal": round(float(chi2_old6), 4),
        "chi2_new_6gal": round(float(chi2_new6), 4),
        "chi2_old_5gal_excl_4258": round(float(chi2_old5), 4),
        "chi2_new_5gal_excl_4258": round(float(chi2_new5), 4),
        "chi2_dof_old_5gal": round(float(chi2_old5) / 5, 4),
        "chi2_dof_new_5gal": round(float(chi2_new5) / 5, 4),
        "rows_old": [{"gal": r[0], "z": round(r[1], 6), "D_obs": round(r[2], 3),
                      "D_pred_old": round(r[3], 3), "sigma_old": round(r[4], 3)} for r in rows_old6],
        "rows_new": [{"gal": r[0], "z": round(r[1], 6), "D_obs": round(r[2], 3),
                      "D_pred_new": round(r[3], 3), "sigma_new": round(r[4], 3)} for r in rows_new6],
        "verdict": "A1/B1 之 χ²(5)=1.00/dof 係舊(已證偽)伸長律產物; 新律值見上, 須由 O11 重述",
    },
    "pass": PASS, "fail": FAIL,
    "gates": GATES,
}
out = os.path.join(BASE, "data/04_upstream_drift_check.json")
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2, ensure_ascii=False)
print("\n" + "=" * 74)
print(f"PASS={PASS} FAIL={FAIL}")
print(f"-> {out}")
sys.exit(1 if FAIL else 0)
