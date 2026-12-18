# O186 — TRGB/Miras 校準差異機制

## 狀態: 已閉合 🟢（61/61 scripts checks + 88 項全鏈審計；3 項觀測數據閘 🟡）

TRGB (69.79) 同 Miras (73.29) 嘅校準差異機制已從第一原理推導：

- **TRGB 負偏移 (−φ⁻¹/16):** 核心 He 閃 (收縮, 能量向內) → 單層同步事件 → 全耦合
- **Miras 正偏移 (+φ⁻¹/64):** 表面脈動 (膨脹, 能量向外) → 4 分支樹振盪 → B 稀釋
- **RR Lyrae (+φ⁻¹/96):** L₄−1 = 2×3 雙模態 × 三世代（🟡 0.5σ，待 Hubble-flow H₀ σ<0.5）

**核心:** 4 = φ³−φ⁻³ = MERA 分支因子 B；6 = L₄−1 = 7−1 = 2×3。

**統一（2026-10-10 攻堅）:** 全部 H₀ 修正 = **φ⁻¹/M 家族** — κφ⁻¹/n ≡ φ⁻¹/(16n) EXACT，κ = 1/16 = B⁻²；
M 序列 TRGB 16=B²、Miras 64=B³、RR 96=B²·6、SH0ES 100=10²、Maser 候選 34=F₉。
Cepheid = 校準載體（零修正軸，n ∉ L1）。

## 檔案

| 檔案 | 描述 | 狀態 |
|:----|:-----|:----:|
| `01_problem_record.md` | 問題記錄 + 推導結果 + 推導時序索引 | 🟢 |
| `docs/02_mechanism_derivation.md` | 完整結構推導 (6 步) | 🟢 |
| `docs/03_rr_lyrae_operator.md` | RR Lyrae n=6 算符同構 | 🟢 |
| `docs/04_calibration_family_map.md` | 全天體標尺修補總地圖 | 🟢 |
| `docs/05_zero_point_and_layer_unification.md` | Q1-Q5 開放問題閉合 | 🟢 |
| `docs/06_verification_record.md` | 最終核對 + 獨立審計 (2026-09-11) | ✅ 19/19 |
| `docs/07_attack_session_20261010.md` | 攻堅記錄 (四輪: R1-R8 判定、M-家族、Cepheid 重構) | 🟢 |
| `docs/08_audit_20261205.md` | 全鏈審計 (2026-12-05): archive / numbers / drift / handoff | 🟢 |
| `docs/09_gaia_dr4_relevance.md` | Gaia DR4 相關性判定 (2026-12-05): DR3→DR4 視差零點差 −18…−58 µas | 🟢 |
| `docs/10_mcp_2026_reanalysis.md` | MCP 2026 再分析 (2026-12-05): PV-corrected 69.7–71.6; R1 候選退場 | 🔴 R1 |
| `final_result.md` | 結論摘要 (RESULT_TEMPLATE) | 🟢 |
| `scripts/01_mechanism_verify.py` | TRGB/Miras 驗證 | ✅ 5/5 |
| `scripts/02_rr_lyrae_verify.py` | n=6 同構驗證 | ✅ 6/6 |
| `scripts/03_layer_unification_verify.py` | 層級統一驗證 (Q2 段標歷史基線) | ✅ 8/8 |
| `scripts/04_m_family_verify.py` | M-家族統一驗證 | ✅ 6/6 |
| `scripts/05_attack_verify.py` | 攻堅四輪計算歸檔 (MC/likelihood/Δα/恆等) | ✅ 19/19 |
| `scripts/06_chain_audit.py` | 全鏈審計器 | ✅ 88/88 |
| `scripts/07_gaia_dr4_check.py` | Gaia DR4 檢查 (TAP 樣本、視差零點差) | ✅ 9/9 |
| `scripts/08_mcp_2026_update.py` | MCP 2026 再分析 → R1 判定 | ✅ 8/8 |
| `logs/01-05_verify.txt` | canonical 輸出 (01–04 逐字節 identical) | ✅ |
| `data/05_attack_verify.json`、`data/06_chain_audit.json` | canonical 數值池 | ✅ |
| `SESSION_START.md` | Session 啟動文件 | — |

## 預測

- RR Lyrae H₀ ≈ 73.06 km/s/Mpc（+φ⁻¹/96）— 待 Hubble-flow RR Lyrae H₀ 誤差 < 0.5
- Maser 幾何 72.59 vs 候選 φ⁻¹/34 = 73.9095 — 待 MCP N≳124 星系方可 2σ 二分
- 新增標準燭光（δ Scuti / SX Phe）應歸 L1 且 n ∈ {1, B, L₄−1} — 可證偽延伸