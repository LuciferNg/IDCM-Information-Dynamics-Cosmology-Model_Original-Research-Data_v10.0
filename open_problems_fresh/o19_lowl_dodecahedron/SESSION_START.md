# O19 新 Session 啟動文件 — 低 ℓ 異常

## 所需 Skills

1. `polyhedral-graph-analysis` (核心)
2. `camb-cmb-verification` (輔助)

## 前置資料

```
Planck 低 ℓ 異常: 功率低, 四極/八極對齊, 60° 尺度
dodecahedron 5-5 軸角: 63.435°
A₅ 60 節點: 26.09° 邊長 (已閉合)
冷斑: ℓ≈44 (已閉合)
```

## 啟動 Prompt

```
開 O19 低ℓ異常專案: /home/wsl/Projects/IDCM/IDCM-v10.0/open_problems_fresh/o19_lowl_dodecahedron/

任務: 用 A₅ 節點網絡解釋 Planck 低 ℓ 異常

背景: Planck 低 ℓ (ℓ<10) 有異常: 功率低, 對齊, 60° 尺度
IDCM: 60 節點網絡 = 拓撲結構 → 可能解釋

步驟:
1. 60° 異常 vs dodecahedron 63.435° 幾何
2. 低 ℓ 譜預測: 節點網絡 → C_ℓ (ℓ<10)
3. 對齊檢驗: 四極/八極 vs A₅ 軸
4. 冷斑連結: 同源?

載入 skills: polyhedral-graph-analysis, camb-cmb-verification
方法: 60 節點點場 → 諧波分解 → C_ℓ 預測
誠實: 如果預測唔符觀測 → 🟡
最後: 雙重驗證 + 更新 01_problem_record + README
```

## 常見坑

1. 低 ℓ 樣本少 (2ℓ+1 個 mode) — 宇宙方差大
2. 60° 異常同 dodecahedron 63.435° 有 5% 差 — 要解釋
3. 點場 C_ℓ 同溫度場 C_ℓ 唔同 — 要清楚做邊個
4. 對齊異常有爭議 (look-elsewhere effect)

---

## ✓ 審計節處理狀況（2026-12-26 append；原文上述內容不動）

**本輪 audit-verify 結論：O19 由 🟢 降為 🟡 partial。** 裁定全文見
`open_problems_fresh/o19_lowl_dodecahedron/10_audit_verify_20261226.md`。

### 幽靈 handoff 檢查（本檔）

- 掃描關鍵詞 `[ ]`／移交／handoff／處置／待處理／待辦／TODO／未核對／未重驗 ⟹ **0 命中**。
- 正向證據三件：① 本檔 mtime ≤ 本輪前最後寫入時間（無他人 append）；
  ② 全文塊標題逐個對得上本記錄自身輪次，無 `## ★ …審計註記`／`### 處置（本節只記移交）` 型外來段；
  ③ `register.py status --pid O19` incoming = 0，ledger 內 `target_pid == O19` 事件 0 條。
- ⟹ **幽靈 handoff 0 條**（已核，非「掃過冇命中」）。

### 本輪判詞變動（四項否證）

1. **CL1** 羽化 ℓ₀ = 4 係掃描擬合參數（理論 180/(πδ) = 13.80，偏離 71%），非結構導出。
2. **CL2** χ²/dof = 0.5079 之判據在 r→0 時單項飽和於 1（9 項中 4 項 |dev|>0.9）⟹ 非吻合證據。
3. **CL3** C₄₄/C₂ ≈ 2.07e−30 係 ℓ₀=4 窗 w(44)=1.34e−27 強制 ⟹ 循環驗證，該讀法永久作廢。
4. **CL4** Planck 宇宙方差加權 χ²/dof = **23.39**（ℓ5 −4.82σ／ℓ7 −5.90σ／ℓ9 −7.13σ／ℓ10 −8.16σ）
   ⟹ 絕對 μK² 幅度未閉合。

**標籤更正**：本主題舊文／舊 log 之「ℓ≈44 = 2N_d」係誤植 —— O95 已證 N_d=44、88=2N_d
⟹ 正確為 **ℓ = 44 = N_d**（腳本已加 docstring 附註，stdout 不變）。

### 下一輪入口

- 殘留台帳：`10_audit_verify_20261226.md` §七（10 項：CL1–CL4／SO1／CS1–CS3／VN1／UP1）
- 四件套：`problem_start.md`／`SESSION_START.md`（本檔）／`README.md`／`final_result.md`
- 推導文檔：02／03／04／06／07／08／09（七段式，root 平排）
- 重跑：`for s in scripts/*.py; do /usr/bin/python3 "$s"; done` 然後 `scripts/99_flat_audit.py --rerun`

---

## ✓ 殘留攻堅節（2026-12-26 第二輪 append；上述內容不動）

**本輪對 §七 台帳 9 項攻堅，殘留由 10 項收窄為 3 項（＋2 不變）。** 全文：
`open_problems_fresh/o19_lowl_dodecahedron/11_derivation_residual_attack.md`。

| 碼 | 終判 | 一句依據 |
|:--|:--|:--|
| CL1 | 🔴 閉（no-go） | ℓ₀ 176 點掃描 χ²_σ 全域最小 **25.303**（≫2）；同步窗 **0/176** |
| CL2 | 🔴 閉（判據已換） | χ²_σ（Planck 宇宙方差加權）為唯一判據；0.5079 永久作廢 |
| CL4 | 🔴 閉（no-go，機制更正） | 零參數譜 χ²_σ=**2041.87**；模板峰 ℓ_a=180/a=**6.899**；**偶** ℓ +12.6/+56.3/+113.8σ（奇 ℓ 反而在量級內） |
| SO1 | 🟡 仍未閉 | 10⁷ MC **p=2.099e−4（3.53σ）** ≪ 5σ；軸唔唯一（慣量軸 ⟹ 三窗全不入） |
| CS1 | 🔴 閉（no-go） | a/2π vs 180/N_d 差 **1.507%**；Niven ⟹ 對任何 N 不可能 |
| CS2 | 🔴 閉（no-go） | 同 CS1 |
| CS3 | 🟢 閉（定理） | det(−I)=−1 ⟹ −I ∉ SO(3) ⟹ A₅ 軌道必非中心對稱；5.3401° = π−174.6599° ⟹ 「特徵」非「張力」 |

**新增殘留**：CL5（須離開 ±1 二值 tessellation 族，🔴 大）、SO2（A₅ 軸定義須結構化，🟡 前設級）。

**★ 本輪最重要一句**：CL4 之失敗機制**不是**「奇 ℓ 抑制太強」，而係
**±1 棋盤模板在 ℓ≈7（=180/a）有一個峰**，而 Planck 低 ℓ 譜係平台形
⟹ 二值 tessellation 族之形狀預言已被否證。

**新腳本**：`scripts/08_residual_cl_zeroparam.py`、`scripts/09_residual_so3_null.py`、
`scripts/10_residual_cs_theorems.py`（另 `scripts/07_probe_env.py` 為環境探針）。
**新數據**：`data/cl_zeroparam_residual.json`、`data/so3_null_test.json`、`data/cs_theorems.json`。
