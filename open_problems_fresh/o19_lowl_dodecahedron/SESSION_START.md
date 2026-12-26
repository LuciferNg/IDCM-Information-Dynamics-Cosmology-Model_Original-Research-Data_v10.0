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

---

## ✓ 第三輪（軸病態性 ＋ 類別 no-go）節（2026-12-26 同日 append；上述內容不動）

**SO1／SO2 一併判死、CL5 no-go 確立 —— 殘留收窄至 4 項（CL6／SO3／VN1／UP1）。**
全文：`open_problems_fresh/o19_lowl_dodecahedron/12_derivation_axis_and_class_nogo.md`。

### ★ 決定性發現：canon 軸係病態對象

溯源查出 canon 軸（ICRS 332.2587°, 18.6784°）來自 `I_w = Σ w v⊗v` 之**最大特徵向量**。
因 **tr(I_w) = Σw = 0** ⟹ 三特徵值代數和為零 ⟹ 必有兩者近簡併：

```
λ = (−0.38813555, +0.19406561, +0.19406994)
λ_max − λ_mid = 4.328e−06        條件數 = 1.345e+05
輸入精度（±5e−5°）內擾動 500 次：軸移動 median 20.461°、p90 149.33°、91% 超 3° 容差
```

⟹ 該軸係**數值任意**，唔係良態結構 ⟹ 任何以它為輸入之 3° 級結論（含 3.53σ、歐拉角
(144,108,120) 命題）**皆無結構內容**。

### 良態替代軸下，對齊命題全滅

改用 **ℓ=2 帶限圖最大功率方向**（無權重選擇、擾動散佈 **0.000°** = 良態）：

| 檢定 | 結果 |
|:--|:--|
| 模板 ℓ=2 軸 ICRS | (359.211°, −69.051°) |
| vs Planck 四極軸 未定向夾角 | **58.595°** |
| p（精確 1−cos α）／MC 10⁷ 核 | **4.789e−01**／4.7879e−01（差 0.03%） |
| 單邊顯著度 | **0.05σ**（比隨機更平常） |
| 歐拉角（canonical 軸） | γ=**24.782°** α=**354.397°** β=**120.492°** ⟹ **不入窗** |
| 歐拉角（canon 病態軸，對照） | γ=144.957° α=106.730° β=122.606° ⟹ 入窗 |
| 模板內部 ℓ=2 ↔ ℓ=3 | **31.950°**（唯一保留之弱結果） |

### CL5 no-go：單尺度族全滅

| 族 | 點 (+/−) | ℓ_char | ℓ_peak | 對比度 | χ²_σ | 判 |
|:--|:--|:--|:--|:--|:--|:--|
| F1_N60 | 60 (+30/−30) | 6.90 | 8 | 93.74 | 2041.85 | 🔴 |
| F2_T20 | 20 (+10/−10) | 4.31 | 4 | 4.09e12 | 38.54 | 🔴 |
| F3_S30 | 30 | — | — | — | — | 結構性無號（各面 2+2 平衡） |
| F4_P12 | 12 (+6/−6) | 2.84 | 2 | 4.86e13 | 41.06 | 🔴 |
| F5_E32 | 32 (+16/−16) | 7.01 | 4 | 694.05 | 123.20 | 🔴 |

Planck 對比度 **6.107**（ℓ=4/ℓ=2）。⟹ **可解釋族 0/4**。
機制：單尺度離散結構必然在自身尺度（ℓ_char = 180/θ_char）出峰或出完美相消谷；
Planck 係跨 ℓ=3..10 之平台 ⟹ 需要**尺度無關**機制。
**新結構事實**：30 個四邊形面全部無阻挫邊 ⟹ 各面恰 2 cold + 2 hot ⟹ 該族無 ±1 符號資訊。

**新腳本**：`scripts/11_axis_canonical_so2.py`、`scripts/12_residual_cl5_family_scan.py`。
**新數據**：`data/axis_canonical_so2.json`、`data/cl5_family_scan.json`。
**新增殘留**：CL6（尺度無關機制，🔴 最大）、SO3（軸良態性須事前證明，🟡 方法級）。

---

## ✓ 第四輪（觀測數據 erratum ＋ CL6 ＋ SO3 閘）節（2026-12-26 同日 append；上述內容不動）

全文：`open_problems_fresh/o19_lowl_dodecahedron/13_derivation_erratum_and_cl6.md`。

### ★ E1 erratum（本輪最上游發現，必須最先讀）

本輪**實際下載** Planck 2018 R3.01 權威檔（`data/raw/` 兩份）後發現：

1. **單位約定錯**：官方欄位為 **D_ℓ ≡ ℓ(ℓ+1)C_ℓ/2π（μK²）**；O19 全程當其為 **C_ℓ**。
2. **數值來源錯**：O19 內嵌 9 值與權威檔最大差 **1.811×**（ℓ=6：1010 vs 557.611）。

⟹ 記錄內全部 χ²（0.5079／25.303／2041.87／23.39／5.09…）**一律 superseded**。
**但邏輯性判詞不變**（ℓ₀ 擬合、判據飽和、循環驗證、單尺度族 no-go）—— 那些係結構缺陷，非數據問題。

### CL6 判死 ＋ 正面結構結論

| 模型（權威 D_ℓ、非對稱誤差） | 參數 | χ²/dof |
|:--|:--|:--|
| M0 尺度無關（D_ℓ = const） | **0 形狀** | **0.492** |
| M1 A₅ ±1 模板 | 1 | **5.09** |
| M2 HZ ＋ ε·m_ℓ，ε = μ²/Σγ = 1/45 | 1 | **0.537** |

- ℓ=2 虧缺 = 0.222×ΛCDM = **−2.38σ**；其餘 ℓ=3..10 全部 **|σ| ≤ 1.01**
  ⟹ 「低 ℓ 異常」實際只剩**單一低四極**，奇偶交替無統計顯著性。
- **尺度無關 ⟺ 無質量場** ⟹ 對應 IDCM W-field Goldstone 相位模（m_θ=0、零色散、
  c = R_world·ω_ring 第一性原理）；A₅ 離散結構只能作 **ε = 1/45** 調製，
  幅度 9.6% ≪ 宇宙方差 ⟹ **低 ℓ 不可證偽**。
- 新殘留 **CL7**：把該調製推到 **ℓ ≳ 100** 作可證偽檢驗。

### SO3 🟢 閉（軸良態閘）

| 軸 | G1 譜分離 ≥1e−3 | G2 擾動 median ≤3° | 判 |
|:--|:--|:--|:--|
| canon 慣量軸 | **FAIL** 2.2e−5 | **FAIL** 20.461° | 🔴 |
| ℓ=2 帶限圖最大功率方向 | n/a | **PASS** 0.000° | 🟢 |

G3：同一 α 之 p 視「定向／未定向」相差 **2×**，必須明示。

### 上游接口（UP1 收窄並已 handoff）

- a = arccos(cos²δ − sin²δ/2) = **26.091357°**（**O1/edge-length，closed**，偏差 0.000011°）
- r_node = 間距/2π = **4.1526°**（**O8，closed**）
- 剩餘限制 = 節點座標只 4 位小數 ⟹ 邊長展開 0.288%、軸病態 ⟹ 已 register handoff → **P4**

**新腳本**：`scripts/13_erratum_and_cl6.py`、`scripts/14_so3_axis_gate.py`。
**新數據**：`data/erratum_and_cl6.json`、`data/so3_axis_gate.json`、
`data/raw/COM_PowerSpect_CMB-TT-full_R3.01.txt`、
`data/raw/COM_PowerSpect_CMB-base-plikHM-TTTEEE-lowl-lowE-lensing-minimum-theory_R3.01.txt`。
