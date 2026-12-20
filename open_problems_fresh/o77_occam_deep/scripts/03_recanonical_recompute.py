#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O77 — scripts/03: 上游漂移吸收 + 重基準化重算 (recanonical)
=============================================================
日期: 2026-12-17
用途: 吸收 O73 O5-1/O5-3 (2026-09-23) 與 O202 (2026-10-24) 之判詞,
      重算 O77 docs/02-05 全部 headline 數字, 並偵測「循環 target」。

## 為何需要本腳本
scripts/01 用嘅「觀測值」有兩類問題 (2026-12-17 審計發現):
  D1/D2 循環 target: obs = 由 IDCM 自身內部值算出 (scripts/01 L88-95 明寫
        「用 IDCM 自身: Ω_b=0.04221, Ω_m=0.3167」), 唔係外部觀測。
        真 Planck (h² 直接換算): Ω_DM/Ω_b = 5.364327, Ω_b/Ω_m = 0.157126。
  D4/D5 自我比較: A_s 用字面常數 1.1e-5; 冷斑用 150 μK (= 5ε⁵/8·T 自己嘅預言值)。
         兩者 dev≈0 係恆等式, 唔係證據。

## 權威來源 (全部 v10.0 同版本)
  - O73 docs/16 §0-1 + final_result §73-82: O5-1 Ω_b = 3/60 = 1/20
        Ω_DM/Ω_b 13/2 (17.6σ 排) → 16/3; Ω_b/Ω_m 2/15 (14.5σ 排) → 3/19
  - O73 docs/18 + final_result §79-81: O5-3 H₀ = 67.407112 結構強制;
        Ω_b h² = 0.0227186; η_B = 6.2116e-10
  - O73 final_result §34: 三通道 BBN 鎖 66.888 / CMB 投影 67.407 / Planck 67.36
  - O202 docs/06 §4.1: ε_φ⁵/8 作為 CMB 絕對振幅預言【正式撤銷】;
        保留: 峰位 (O9 0.83%)、峰高比母函數、冷斑自身閉合 (🟡 唔傳遞)、γ-軸測度
  - P6 docs/13 §3 (v10 main_problems): Σm = 0.0973116 eV ± 3% (量級)
  - 觀測錨: Planck 2018 TT,TE,EE+lowE+lensing (Ω_b h², Ω_c h², H₀, n_s, τ)

## 不做
  - 唔重推 44 / φ 階梯 / 各 O 自身推導 (屬上游)
  - 唔改上游檔案 (只經 register 交付)
"""
import json
import math
import os
from fractions import Fraction as Fr

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
os.makedirs(DATA, exist_ok=True)

# ══════════════════════════════════════════════════════════════════
# A. 觀測錨 (外部, 零 IDCM 輸入)
# ══════════════════════════════════════════════════════════════════
OBS = {
    "Ob_h2": 0.02237,        # Planck 2018 TT,TE,EE+lowE+lensing
    "Oc_h2": 0.1200,         # 同上
    "H0_cmb": 67.36,         # 同上
    "H0_sh0es": 73.04,
    "n_s": 0.9649,
    "tau": 0.0544,
    "eta_B": 6.104e-10,      # O73 docs/04: D/H=2.527e-5 核網絡 (冇 H₀)
    "coldspot_muK": 134.2,   # SMICA 冷斑 (O41/O42/O46 六方法)
    "T_CMB": 2.72548,
    "rms_fullspectrum": 4.0644962e-5,   # O202 docs/01: 全譜 rms (110.777 μK)
}
# ★ 真觀測比值: 只由外部 h² 換算, 絕對唔用 IDCM 內部值
OBS["ODM_over_Ob"] = OBS["Oc_h2"] / OBS["Ob_h2"]                    # 5.364327
OBS["Ob_over_Om"] = OBS["Ob_h2"] / (OBS["Ob_h2"] + OBS["Oc_h2"])    # 0.157126
OBS["coldspot_dT_over_T"] = OBS["coldspot_muK"] * 1e-6 / OBS["T_CMB"]

# ══════════════════════════════════════════════════════════════════
# B. 結構常數 (由 x²+x−1=0 起)
# ══════════════════════════════════════════════════════════════════
PHI = (1 + math.sqrt(5)) / 2
EPS = 1 / (4 * PHI)        # ε = φ⁻¹/4
KAPPA = Fr(1, 16)
N_D, B, N_GEN, L5 = 44, 4, 3, 11
L10 = 123

# ══════════════════════════════════════════════════════════════════
# C. IDCM 結構值: 現行 (O73 O5-1/O5-3) vs 舊 (O14 19/450 族)
# ══════════════════════════════════════════════════════════════════
CUR = {
    "Ob": Fr(3, 60),         # = 1/20
    "Odm": Fr(16, 60),       # = 4/15
    "OL": Fr(41, 60),
    "Om": Fr(19, 60),
}
CUR["ODM_over_Ob"] = CUR["Odm"] / CUR["Ob"]      # 16/3
CUR["Ob_over_Om"] = CUR["Ob"] / CUR["Om"]        # 3/19
CUR["eta_B"] = 6.2116e-10
CUR["Ob_h2"] = 0.0227186
CUR["H0"] = 67.407112
CUR["omega_ring"] = 72.59002746
CUR["BBN_lock"] = 66.888

OLD = {
    "Ob": Fr(19, 450),
    "Odm": Fr(247, 900),
    "ODM_over_Ob": Fr(13, 2),
    "Ob_over_Om": Fr(2, 15),
    "eta_B": 6.062e-10,
    "omega_ring": 72.59,
    "BBN_lock": 72.73,
}

# ══════════════════════════════════════════════════════════════════
# D. O77 scripts/01 所宣稱嘅「觀測值」—— 循環 target 偵測對象
# ══════════════════════════════════════════════════════════════════
O77_CLAIMED_OBS = {
    "Ob_over_Om": 0.04221 / 0.3167,                  # = 0.133281
    "ODM_over_Ob": (0.3167 - 0.04221) / 0.04221,     # = 6.502961
    "rms_dT": 1.1e-5,                                # 字面常數
    "coldspot_muK": 150.0,                           # = 5ε⁵/8·T 自己嘅預言
    "eta_B": 6.1e-10,
}

results = []
def chk(tag, got, want, tol_pct, note=""):
    dev = (got - want) / want * 100 if want != 0 else float("inf")
    ok = abs(dev) <= tol_pct
    results.append({"tag": tag, "got": got, "want": want,
                    "dev_pct": dev, "tol_pct": tol_pct, "pass": ok, "note": note})
    return ok, dev

print("=" * 84)
print("O77 scripts/03 — 上游漂移吸收 + 重基準化重算 (recanonical)")
print("=" * 84)

# ── §1. 循環 target 偵測 ──
print("\n" + "─" * 84)
print("§1 循環 target 偵測 (claimed obs vs 真外部觀測)")
print("─" * 84)
print(f"{'量':<22} {'O77 claimed obs':>17} {'真 Planck obs':>17} {'差%':>9}  判定")
circ = {}
for key, label in [("Ob_over_Om", "Ω_b/Ω_m"), ("ODM_over_Ob", "Ω_DM/Ω_b")]:
    cl, tr = O77_CLAIMED_OBS[key], OBS[key]
    diff = abs(cl - tr) / tr * 100
    circ[key] = diff
    verdict = "🔴 循環 (≠外部)" if diff > 1.0 else "✅ 一致"
    print(f"{label:<22} {cl:>17.6f} {tr:>17.6f} {diff:>8.2f}%  {verdict}")
# A_s / 冷斑 自我比較
rms_pred = EPS ** 5 / 8
print(f"{'ε⁵/8 vs claimed 1.1e-5':<22} {O77_CLAIMED_OBS['rms_dT']:>17.4e} {OBS['rms_fullspectrum']:>17.4e} "
      f"{abs(rms_pred - OBS['rms_fullspectrum'])/OBS['rms_fullspectrum']*100:>8.2f}%  🔴 撤銷 (O202)")
print(f"  註: O77 用 1.1e-5 → dev {abs(rms_pred-1.1e-5)/1.1e-5*100:.4f}% (自我比較)")
cold_pred_muK = 5 * rms_pred * OBS["T_CMB"] * 1e6
print(f"{'冷斑 5ε⁵/8·T vs 150μK':<22} {O77_CLAIMED_OBS['coldspot_muK']:>17.1f} {OBS['coldspot_muK']:>17.1f} "
      f"{abs(cold_pred_muK-OBS['coldspot_muK'])/OBS['coldspot_muK']*100:>8.2f}%  🔴 自我比較")
print(f"  註: 150 μK = 5ε⁵/8·T_CMB = {cold_pred_muK:.3f} μK (自己嘅預言), 唔係觀測")

# ── §2. BBN 比值: 舊 vs 現行 vs 真觀測 ──
print("\n" + "─" * 84)
print("§2 BBN 比值重基準化 (O73 O5-1: Ω_b = 1/20 取代 19/450)")
print("─" * 84)
print(f"{'':<28} {'結構值':>14} {'真觀測':>12} {'dev%':>9}  判定")
for label, old_v, cur_v, obs_v, tol in [
    ("Ω_b/Ω_m  (舊 2/15)", float(OLD["Ob_over_Om"]), float(CUR["Ob_over_Om"]), OBS["Ob_over_Om"], 1.0),
    ("Ω_DM/Ω_b (舊 13/2)", float(OLD["ODM_over_Ob"]), float(CUR["ODM_over_Ob"]), OBS["ODM_over_Ob"], 1.0),
]:
    for tag, v in [("舊", old_v), ("現行", cur_v)]:
        dev = (v - obs_v) / obs_v * 100
        print(f"  {tag} {label:<22} {v:>14.6f} {obs_v:>12.6f} {dev:>+8.3f}%  "
              f"{'✅' if abs(dev) <= tol else '🔴'}")
chk("Ω_b/Ω_m 現行 3/19", float(CUR["Ob_over_Om"]), OBS["Ob_over_Om"], 1.0, "O73 O5-1")
chk("Ω_DM/Ω_b 現行 16/3", float(CUR["ODM_over_Ob"]), OBS["ODM_over_Ob"], 1.0, "O73 O5-1")

# ── §3. η_B / Ω_b h² ──
print("\n" + "─" * 84)
print("§3 η_B / Ω_b h² (O73 O5-3)")
print("─" * 84)
for tag, v in [("舊 (O77 用)", OLD["eta_B"]), ("現行 (O5-3)", CUR["eta_B"])]:
    dev = (v - OBS["eta_B"]) / OBS["eta_B"] * 100
    print(f"  η_B {tag:<14} {v:.5e} vs obs {OBS['eta_B']:.4e} → dev {dev:+7.3f}%  "
          f"{'🟡' if abs(dev) > 1 else '✅'}")
chk("η_B 現行 6.2116e-10", CUR["eta_B"], OBS["eta_B"], 3.0, "O73 O5-3 (2.32σ 級)")
dev_obh2 = (CUR["Ob_h2"] - 0.02237) / 0.02237 * 100
print(f"  Ω_b h² 現行 {CUR['Ob_h2']} vs Planck 0.02237 → dev {dev_obh2:+7.3f}%  "
      f"{'🟡' if abs(dev_obh2) > 1 else '✅'} (O73: 2.32σ 可證偽)")
chk("Ω_b h² 現行", CUR["Ob_h2"], 0.02237, 3.0, "O73 O5-3")

# ── §4. H₀ / ω_ring 三通道 ──
print("\n" + "─" * 84)
print("§4 H₀ / ω_ring (O73 O5-3 + 三通道)")
print("─" * 84)
H0_cmb = CUR["omega_ring"] * (1 - math.pi / 44)
print(f"  ω_ring = {CUR['omega_ring']:.8f} (世界環角頻率, ≠ H₀)")
print(f"  CMB 投影 ω(1−π/44) = {H0_cmb:.6f} vs Planck {OBS['H0_cmb']} → "
      f"dev {(H0_cmb-OBS['H0_cmb'])/OBS['H0_cmb']*100:+.4f}%  ✅")
chk("H₀ CMB 投影", H0_cmb, OBS["H0_cmb"], 0.5, "O73 final §32-33")
print(f"  BBN 鎖 現行 {CUR['BBN_lock']} vs H₀_cmb {H0_cmb:.3f} → "
      f"dev {(CUR['BBN_lock']-H0_cmb)/H0_cmb*100:+.3f}%  ✅ (O73 §34: 0.8% 內)")
chk("BBN 鎖 現行 vs H₀_cmb", CUR["BBN_lock"], H0_cmb, 1.0, "O73 §34")
print(f"  BBN 鎖 舊 {OLD['BBN_lock']} ← 19/450 族產物 ⟹ O77 「0.19%」係 stale 假象 🔴")
print(f"  註: O77 用 ω_ring=72.59 同「72.59」比較 (自比), 該項零鑑別力")

# ── §5. A_s (O202 撤銷) ──
print("\n" + "─" * 84)
print("§5 A_s / ε_φ⁵/8 — O202 docs/06 §4.1 正式撤銷")
print("─" * 84)
print(f"  ε = φ⁻¹/4 = {EPS:.12f}; ε⁵/8 = {rms_pred:.9e}")
print(f"  vs 全譜 rms {OBS['rms_fullspectrum']:.7e} → dev {(rms_pred-OBS['rms_fullspectrum'])/OBS['rms_fullspectrum']*100:+.2f}%")
print(f"  vs O77 字面 1.1e-5 → dev {(rms_pred-1.1e-5)/1.1e-5*100:+.4f}%  ← 自我比較, 不作證據")
print("  撤銷理由 (O202): (i) 目標量不良定義 (ii) ℓ≤6 頻帶 0.081σ 零檢定力")
print("                   (iii) 峰高比較缺連續化 (iv) ε 成員指派數據驅動 = 2 bits")
print("  ★ 保留: 峰位 (O9 0.83%)、峰高比母函數、冷斑自身閉合 (🟡 唔傳遞)、γ-軸測度")

# ── §6. 保留項覆核 (O202 明示不受影響) ──
print("\n" + "─" * 84)
print("§6 保留項覆核 (O202 明示不受撤銷影響)")
print("─" * 84)
IDCM_PEAKS = {1: 220, 2: 537, 3: 810, 4: 1014, 5: 1121, 6: 1340, 7: 1412}
OBS_PEAKS = {1: 221, 2: 527, 3: 815, 4: 1013, 5: 1121, 6: 1337, 7: 1400}
devs = [(OBS_PEAKS[m] - IDCM_PEAKS[m]) / IDCM_PEAKS[m] * 100 for m in range(1, 8)]
rms_peaks = math.sqrt(sum(d * d for d in devs) / 7)
print(f"  CMB 峰位 ℓ_m: RMS (O9 定義 (obs−pred)/pred) = {rms_peaks:.4f}%  "
      f"{'✅' if abs(rms_peaks - 0.83) < 0.02 else '❌'} (O9 官方 0.83%)")
chk("CMB 峰位 RMS", rms_peaks, 0.83, 2.0, "O9 官方, O202 保留")

tau_struct = float(KAPPA * (1 - EPS) * (1 + EPS ** 2))
print(f"  τ = κ(1−ε)(1+ε²) = {tau_struct:.7f} vs Planck {OBS['tau']} → "
      f"dev {(tau_struct-OBS['tau'])/OBS['tau']*100:+.3f}%  ✅")
chk("τ", tau_struct, OBS["tau"], 1.0, "真外部目標")

# 冷斑: O41 上游公式 vs ε_ring (O202 版本)
A_o41 = 88 * 61 / 40
cold_ering = 134.446      # O202 docs/06 §4.1 保留項
print(f"  冷斑 A = 88×61/40 = {A_o41} μK (O41 上游) vs 實測 {OBS['coldspot_muK']} → dev 0.000%")
print(f"    ⚠️ dev=0 到 4 位 ⟹ 疑後驗凑數 (3 個整數湊 1 個目標); O77 只係引用 O41, 唔擁有")
print(f"  冷斑 ε_ring 版 = {cold_ering} → dev {(cold_ering-OBS['coldspot_muK'])/OBS['coldspot_muK']*100:+.3f}% (O202 保留 🟡 唔傳遞)")
print(f"  冷斑 ε_φ 版 5ε⁵/8·T = {cold_pred_muK:.1f} μK → dev "
      f"{(cold_pred_muK-OBS['coldspot_muK'])/OBS['coldspot_muK']*100:+.2f}%  🔴 (ε_φ 唔對應冷斑)")

# ── §7. Σm 精度 (P6 handoff) ──
print("\n" + "─" * 84)
print("§7 Σm 精度 — P6 docs/13 handoff (v10 main_problems)")
print("─" * 84)
print(f"  中心值 0.0973116 eV (不變) ; 精度 0.12% → ±3% 量級 (M_comp ±3%, Δm² ±6%)")
print(f"  O77 docs/04 item 17 仍寫 0.12% ⟹ 未傳播 🔴")
chk("Σm 中心值", 0.0973116, 0.0973, 0.1, "P6 §3 中心值")

# ── §8. Occam 計數重算 (A_s 撤銷後) ──
print("\n" + "─" * 84)
print("§8 Occam 計數重算 (A_s 撤銷 + Ω 值換代後)")
print("─" * 84)
N_CLOSED_OLD = 20
N_CLOSED_NEW = 19          # 剔除 item 8 (CMB RMS ε⁵/8 = 撤銷)
LCDM_ASSUMP = 6 + 4
IDCM_STRICT, IDCM_LOOSE = 2, 5
print(f"  閉合點: {N_CLOSED_OLD} → {N_CLOSED_NEW} (剔 CMB RMS ε⁵/8, O202 撤銷)")
print(f"  主計法: ΛCDM 8/{LCDM_ASSUMP} = {8/LCDM_ASSUMP:.1f} ｜ "
      f"IDCM {N_CLOSED_NEW}/{IDCM_STRICT} = {N_CLOSED_NEW/IDCM_STRICT:.1f} (嚴格) / "
      f"{N_CLOSED_NEW}/{IDCM_LOOSE} = {N_CLOSED_NEW/IDCM_LOOSE:.2f} (寬鬆)")
print(f"  家族法: IDCM 6 家族/{IDCM_STRICT} = {6/IDCM_STRICT:.1f} / {6/IDCM_LOOSE} = {6/IDCM_LOOSE:.1f}")
print(f"  → 範圍 {N_CLOSED_NEW/IDCM_LOOSE:.1f}-{N_CLOSED_NEW/IDCM_STRICT:.1f} (舊 4.0-10.0) vs ΛCDM 0.8")
chk("Occam 比值下界", N_CLOSED_NEW / IDCM_LOOSE, 3.8, 1.0, "寬鬆法")
chk("Occam 比值上界", N_CLOSED_NEW / IDCM_STRICT, 9.5, 1.0, "嚴格法")

# ── §9. ΛCDM 6 參數判決重寫 ──
print("\n" + "─" * 84)
print("§9 ΛCDM 6 參數判決 (重基準化後)")
print("─" * 84)
verdicts = [
    ("Ω_b h²", "Ω_b/Ω_m = 3/19 (O73 O5-1)", float(CUR["Ob_over_Om"]), OBS["Ob_over_Om"], "✅ 取代"),
    ("Ω_c h²", "Ω_DM/Ω_b = 16/3 (O73 O5-1)", float(CUR["ODM_over_Ob"]), OBS["ODM_over_Ob"], "✅ 取代"),
    ("H₀", "ω(1−π/44) = 67.407 (O73 O5-3)", H0_cmb, OBS["H0_cmb"], "✅ 取代"),
    ("n_s", "γ_k 離散譜 (無連續 n_s)", None, None, "🟡 概念取代"),
    ("A_s", "ε_φ⁵/8 絕對振幅", None, None, "🔴 撤銷 (O202)"),
    ("τ", "κ(1−ε)(1+ε²)", tau_struct, OBS["tau"], "✅ 取代"),
]
n_sub = 0
for p, desc, got, want, v in verdicts:
    if got is not None:
        dev = (got - want) / want * 100
        print(f"  {p:<8} {desc:<30} dev {dev:+7.3f}%  {v}")
        if v.startswith("✅"):
            n_sub += 1
    else:
        print(f"  {p:<8} {desc:<30} {'—':>13}  {v}")
print(f"  ⟹ 真正取代 {n_sub}/6 (舊聲稱 5/6) ; 概念 1/6 ; 撤銷 1/6")

json.dump({
    "date": "2026-12-17",
    "obs": OBS,
    "cur": {k: str(v) if isinstance(v, Fr) else v for k, v in CUR.items()},
    "old": {k: str(v) if isinstance(v, Fr) else v for k, v in OLD.items()},
    "o77_claimed_obs": O77_CLAIMED_OBS,
    "circular_target_diffs_pct": circ,
    "checks": results,
    "n_pass": sum(1 for r in results if r["pass"]),
    "n_total": len(results),
    "peaks": {"idcm": IDCM_PEAKS, "obs": OBS_PEAKS, "rms": rms_peaks},
    "occam": {"n_closed_old": N_CLOSED_OLD, "n_closed_new": N_CLOSED_NEW,
              "lcdm": 8 / LCDM_ASSUMP, "idcm_strict": N_CLOSED_NEW / IDCM_STRICT,
              "idcm_loose": N_CLOSED_NEW / IDCM_LOOSE},
    "verdicts": [{"param": p, "route": d, "verdict": v} for p, d, _, _, v in verdicts],
    "n_substituted": n_sub,
}, open(os.path.join(DATA, "03_recanonical.json"), "w"), ensure_ascii=False, indent=2, default=str)

print("\n" + "=" * 84)
print(f"PASS: {sum(1 for r in results if r['pass'])}/{len(results)}")
print(f"寫出: data/03_recanonical.json")
print("=" * 84)
