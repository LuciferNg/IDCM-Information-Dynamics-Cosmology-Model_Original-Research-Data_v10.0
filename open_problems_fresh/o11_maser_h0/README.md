# O11 — Maser H₀ 偏移

## 狀態: 🟢 已閉合 (2026-08-20; 2026-12-26 現行律重算)

> ⚠️ 舊伸長律 (E=1+2φ⁻¹ℓ) 已於 2026-09-15 被 O169 證偽 (DESI 4.88σ)。
> 本頁數字 = **現行律** (O169 docs/16 低 ℓ 修正) 重算; 舊律數字見 `docs/01_new_law_recompute.md`。

**核心發現: 「+1.80% 偏移」= 統計漲落 (0.44–0.48σ) + peculiar velocity 模型依賴, 唔係結構效應。**

Maser = 純幾何 angular diameter distance → 直接量度 IDCM D_app → H₀_idcm = 72.59, 冇投影層 → 偏移 = 0。

| 測試 | 結果 (現行律) |
|:-----|:-----|
| 文獻 (2026 最新) | MCP XIII 73.9±3.0; 2025 profile 73.5; 5 種 pv 處理 71.8–76.9 |
| 統計顯著性 | (73.9−72.59)/3.0 = **0.44σ** (加權平均 72.45 → 0.48σ) — 唔顯著 |
| IDCM 零參數預測 | **χ²(5) = 6.023 (1.205/dof) m=6**; MC null p=0.303 ✅; NGC 4258 = M106 v_pec (+16.25σ) |
| 結構候選 | 冇任何 <1% 偏差 (最佳 κφ⁻¹/2 = 7.02%) |
| 機制 | Maser 冇恆星投影層 → 偏移 = 0 (TRGB/Miras/SH0ES 先有 κφ⁻¹ 家族) |
| MCP fit | ΛCDM 73.25 / IDCM 現行律 76.00 (1σ 73.50–79.25) |

## 檔案

```
01_problem_record.md   — 問題 + 閉合摘要 + 推導時序索引
02_closure_record.md   — 完整閉合記錄 (§10 = 2026-12-26 現行律更正)
final_result.md        — RESULT_TEMPLATE 格式結論
SESSION_START.md       — 啟動文件 + O169 修正點 (已處理)
docs/01_new_law_recompute.md — 現行律重算 + O79 handoff 處置
docs/02_o79_handoff_reply.md — O79 回執
docs/03_rms_smoothing_angle_closure.md — 平滑角 14.5669° 攻堅 (殘留 closed)
docs/04_structural_search_derivation.md — 結構搜索推導 (scripts/01)
docs/05_statistical_significance_derivation.md — 統計顯著性推導 (scripts/02)
docs/06_mendeleev_test_derivation.md — Mendeleev 零參數測試推導 (scripts/03)
docs/07_model_dependence_derivation.md — 模型依賴 / likelihood 重現推導 (scripts/04-06)
docs/08_final_verification_derivation.md — 最終驗證 + verifier v2 (scripts/07-08)
docs/09_audit_chain.md — 四層審計鏈架構 (scripts/09,10,14,16)
docs/10_script_doc_registry.md — 腳本↔文檔註冊表 (全 16 支)
scripts/01-10          — 舊律時期驗證腳本 (歷史, 保留)
scripts/11-14          — 現行律重算 + audit-verify
scripts/15             — 平滑角結構搜索 (Planck TT 實讀)
scripts/16             — 腳本↔文檔三向對賬 (registry)
```

## 可證偽預測

- **P1:** MCP 增加星系 → H₀ 收斂 72.5 ± 0.5 (vs ΛCDM 73.9)
- **P2:** NGC 4258 v_pec ≈ +130 km/s (M106 infall)
- **P3:** ngVLA (2028+) 100+ maser 星系 → σ < 1% → 分辨 72.5 vs 73.9

## 重跑

```
cd open_problems_fresh/o11_maser_h0
/usr/bin/python3 scripts/12_new_law_low_ell_recompute.py   # 現行律全面重算 (mpmath)
/usr/bin/python3 scripts/13_mc_null_and_exclusion.py       # MC null + NGC4258 正當性
```
