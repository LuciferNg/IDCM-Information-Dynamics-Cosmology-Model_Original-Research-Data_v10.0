# O117 — DH/r_d 視線投影 (Line-of-Sight)

## 狀態: 🟢 已閉合（診斷性）— 2026-09-26 ｜ 最後審計 2026-12-31

## 結論

DM 與 DH 係 IDCM 中兩個獨立投影 —— `D_H = dD_A/dz` 係 Friedmann 方程嘅推論，
IDCM 冇 Friedmann 方程，故此關係唔成立。此**結構診斷**為本 O 唯一存活結果。
本 O 全部**數值**內容已作廢；現行徑向律由 **O170 arch 核**提供。
O169→O117（2026-12-30）handoff 裁定：O18 之 D_H「張力」= 用 `H=c/(dD_M/dz)` 造 D_H，
即此被否決關係之重演；σ(Lyα D_H)=0.101 正典；D_M 用 O169 E(ℓ)，D_H 用 O170 arch 核。

## 關鍵公式

- ✅ ★ **`D_H ≠ dD_A/dz`**（唯一存活；O169 + O170 雙重確認）
- ✅ 取代者（O170）：`M(ℓ) = sec(π·n_c/88)`，`n_c = N_d/2 + B·sin(πℓ) | N_d/2`，χ²(D_H) = 3.4712/6
- 🔴 作廢：DH 全式、`C_DM`、`C_DH`、`4/3`、`δ_k0` Gaussian、**AP χ² = 4.65/5**、**盲測 Σm_ν = 0.08711 eV**、`T̂⁵`
- 🔴 Lyα 量值：σ=0.532→0.101 後 O117 式 χ²=29.50/6；arch 核 Lyα −0.30σ

## 依賴

O76 → O51 → O117（診斷）→ O170（徑向律取代）→ O118（已閉合：前提作廢）

## 密度基準

- `N_search = N/A` — 存活聲稱係**結構/no-go 陳述**，非數值匹配（O208 §二豁免）
- `q_obs = N/A` — 全部數值聲稱已作廢，無候選可定義

## 審計（2026-12-31）

- `scripts/15_audit_verify.py` → `data/15_audit_verify.json`（A–F 六層；scripts 01–14,16 全重跑 exit 0）
- `scripts/16_o169_handoff_adjudication.py` → 9/9 PASS（`docs/08`）
- `docs/09_audit_verify_20261231.md`（審計報告）
- register: closed / closed；incoming 3（O246, O18, O169）已回執；待承接 0
- 幽靈 handoff（SESSION_START O169 09-15、O170 09-24）已於 09-24/26 重驗完成，本輪補登錄＋處理狀況

## 未閉合（本 O）

無（🟢 診斷性閉合；本域殘留 0）。
