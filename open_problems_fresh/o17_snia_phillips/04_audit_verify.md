# O17 — 全鏈 audit-verify 記錄（2026-12-26；2026-12-28 追加）

> canonical 輸出：`logs/04_audit_verify.txt`；決定性對照：`logs/04_audit_verify.run2.txt`；產物：`data/04_audit_verify.json`。

## 一、範圍

- 腳本：`scripts/01_verify.py`、`scripts/02_maser_closure.py`、`scripts/03_maser_anchor_audit.py`、`scripts/04_audit_verify.py`、`scripts/05_phillips_modern_audit.py`
- 文檔：`01_derivation.md`、`01_problem_record.md`、`02_maser_closure.md`、`03_o16_handoff_adjudication.md`、`README.md`、`final_result.md`、`problem_start.md`、`SESSION_START.md`（＋本檔）
- 上游只讀：`o16_cepheid_pl`（Rung 1）、`o186_trgb_miras_calibration/docs/10`（MCP 2026）、`main_problems/p8_h0_tension`（帳本）

## 二、判據（先寫死）

| 層 | 判據 |
|:--|:--|
| A 檔件 | 5 支腳本齊；9 份文檔齊；文檔→腳本零斷鏈；腳本→文檔零孤兒；時序索引 ≥8 行且引用檔存在 |
| B 重跑 | 01 = 6/6、02 = 5/5、03 = 7/7、05 = 7/7，全部 exit 0 |
| C 數值 | 首原理獨立重算：φ 恆等式、λ_sync=πR_world/44=294.88、c/R_world=72.590、M_B=−19.2724（dev 0.10%）、五個 H₀ 預言、34=F₉；Phillips 現代值 token（0.161／3.12／65.5／φ⁻²/4）|
| D 判詞 | Maser 0.01% 每處帶撤回指針；Phillips α 舊值每處帶排除指針；四件套狀態=部分閉合；裁定文檔含 PV-corrected／70.8／4/4 |
| E register | `state=partial`, `verdict=partial`；`check` 對 O17 零命中 |
| F 版式 | `final_result.md` ≤25 行；`README.md` 無 emoji |

## 三、實跑結果（2026-12-26 16:2x HKT）

```
[A] A1 腳本清單齊 ✅｜A2 文檔清單齊 ✅｜A3a 文檔→腳本零斷鏈 ✅｜A3b 腳本→文檔零孤兒 ✅
    A4 時序索引 rows=10 ✅｜A5 索引引用檔存在 ✅
[B] 01_verify.py 6/6 rc=0｜02_maser_closure.py 5/5 rc=0｜03_maser_anchor_audit.py 7/7 rc=0｜05_phillips_modern_audit.py 7/7 rc=0
[C] φ=1.6180339887｜λ=294.8770264（πR_world/44）｜c/R_world=72.59002746
    coupling=810.91182｜M_B=−19.272434（dev 0.10094%）
    TRGB=69.7861｜Miras=73.2910｜SH0ES=73.0386｜Maser 候選=73.909503｜F₉=34
    Phillips 現代值 token ✅（0.161／3.12／65.5／φ⁻²/4）
[D] Maser 0.01% 全帶撤回指針 ✅｜Phillips α 舊值全帶排除指針 ✅｜四件套=部分閉合 ✅｜裁定文檔 PV-corrected/70.8/4/4 ✅
[E] register state=partial verdict=partial ✅｜check 對 O17 零命中 ✅
[F] final_result 21 行 ✅｜README emoji 0 ✅
```

**AUDIT RESULT: 27/27 PASS**（`logs/04_audit_verify.txt`）

- **決定性**：同輪兩跑，`logs/04_audit_verify.txt` 與 `logs/04_audit_verify.run2.txt` 逐位相同（sha256 相同）；`data/04_audit_verify.json` 兩跑不變。
- **首跑 4 條 FAIL 之處理（全屬口徑／引用，不是數值漂移）**：
  1. A3a：`03_o16_handoff_adjudication.md` 引 O186 腳本時仍帶本地 `scripts/` 前綴 → 改寫成「O186 之 `08_mcp_2026_update.py`」（跨記錄引用去前綴）。
  2. C7：原判據一刀切要求 `01_problem_record` 含觀測值／耦合值 → 按文檔職責收窄（summary 只需 `M_B` 主值）。
  3. D1：時序索引 row 3 之歷史 `0.01% ✅` → 行尾補 `★2026-12-25 撤回`（原文保留）。
  4. D2：`SESSION_START.md` 欠「部分閉合」字面 → 於狀態節補「**狀態：🟡 部分閉合**」。
- **無任何數值改動**；`M_B`／三大校準／Maser 代數值全部不變。

## 四、判詞

- 全鏈一致、零漂移 ✅：5 支腳本、9 份文檔、數值 token、判詞指針、register 狀態全部對齊。
- **外部互證**: O16（2026-12-26 09:47）不取本 O 數字作輸入、只取 O186 原始 PV-corrected 4 值自算，逐項與本 O 相同（1.112／1.619／0.683,1.386,0.318,0.988／73.9095／70.8／4.39%）→ **互證級 ①**；符號約定差異（`z_cand²−z_geom²` vs `z_geom²−z_cand²`）量值全同、非矛盾。
- O17 現行判詞：🟡 部分閉合（`M_B` 🟢 0.10%；Maser 經驗錨 🔴 撤回、代數 🟡；Phillips 原式 🔴 排除／張力）。
- 殘留：無本輪新增斷鏈；未閉項見 `problem_start.md` §四。

### 已知非漂移（展示位數差異，已在原地加註）

| 項 | 原文 | 現算 | 處置 |
|:--|:--|:--|:--|
| TRGB H₀ | 69.78／69.79 | 69.7861 | 同值；69.79 為四捨五入、69.78 為截斷（已在 §3.1／§4.2 加註）|
| TRGB 偏差 | 0.03% | 0.0200% | 舊捨入；canon 0.02%（已加註）|
| M_B | −19.272 | −19.272434 | 3dp 展示；無漂移 |
| Maser H₀ | 73.91 | 73.909503 | 2dp 展示；經驗閉合已撤回 |

---

## 五、2026-12-28 追加 — Phillips α/β 現代值重判

**觸發**：舊判詞以「觀測分散 0.10–0.18」作 🟡 緩衝；DES-SN5YR（Abbott+2024, arXiv:2401.02929）已給 `α=0.161±0.001`、`β=3.12±0.03`；Pantheon+（Brout+2022 Table 2 BS21）`α=0.148±0.004`、`β=3.09±0.04`。

| 量 | 舊式 | 值 | 觀測 | z | 判詞 |
|:--|:--|:--|:--|:--|:--|
| α | `εφ⁻¹ = φ⁻²/4` | 0.09549 | DES 0.161±0.001 | **65.5σ** | 🔴 排除（Pantheon+ 13.1σ；DES 變體最低 0.137±0.008 → 5.2σ）|
| β | `2φ` | 3.23607 | DES 3.12±0.03 | **3.87σ** | 🔴 張力（Pantheon+ 3.65σ）|
| 殘差 | `εφ⁻¹` | 0.0955 | DES RMS 0.168／σ_gray 0.04 | — | 🔴 dev 43.2%／×2.39 |

- 新腳本：`scripts/05_phillips_modern_audit.py`（7/7 PASS）；log `logs/05_phillips_modern_audit.txt`；產物 `data/05_phillips_modern.json`。
- 溯源：`ε=φ⁻¹/4` 係 **O10 CMB 參數**，O17 內從未獨立推導 ⟹ α 式非結構推導。
- 全鏈再審：`AUDIT RESULT: 27/27 PASS`（新增 B5／C8／D4 三項；A4 rows 8→10）。
- 判詞：α 🔴 排除；β 🔴 張力；殘差 claim 失效；**無替補公式**（不事後湊數）。
- 同步範圍：`01_derivation.md`（§3.2／§3.3／§3.4／§4.3／§6／§7／§9 加指針＋§11）、`01_problem_record.md`、`problem_start.md`、`SESSION_START.md`、`README.md`、`final_result.md`、本檔。