# p3_cmb_cl — Session 啟動文件（P3 CMB 角功率譜 C_ℓ）

> 開新 session 時: 載入下面 skills, 然後將「啟動 prompt」複製做第一條訊息。

## 所需 Skills（載入順序）

### 1. `idcm-cmb-analysis`（核心, 必須）
- CMB C_ℓ 峰分析 / CAMB / Planck 數據處理
- 聲學峰位置、峰幅度、高ℓ尾

### 2. `idcm-cl-to-pk-projection`（輔助/需要時）
- IDCM C_ℓ → 3D P(k) / σ8 映射（零參數 ℳ）

### 3. `userskills-idcm-v10.0-research-navigation`（輔助）
- main_problems vs open_problems_fresh 慣例；register pid 對照

### 4. `idcm-rag-search`（查公式前）
- 版本隔離 RAG; 跨版本數字必核歸一化

## 前置資料（session 內需知）

```
專案: /home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/main_problems/p3_cmb_cl/
docs/     # 03_first_results 首推 / 04_peak_sequence 峰序列閉合 / 05_external_verification 外部驗證
          # 06_complete_record 完整記錄 / 08_open_items 開放位
scripts/  # 02 首個結構推導 / 03 峰序列搜索 / 05 CAMB 驗證 / 06 高ℓ峰 / 07 峰幅度 / 08 audit 獨立審計
logs/     # 2026-10-20 全量重跑正典輸出（02/03/05/06/07/08）
data/     # （空 — 冇產物落碟）
```

## 狀態快照（2026-10-20 16:26 HKT 記錄）

- 🟢 **主體閉合**: ℓ_sync=44, ℓ_A=301, 峰 m=1-4 = 220/537/810/1014（0.00-0.05%）
- 🔀 **O9 接管** m=5-7 峰修正（1121/1340/1412）; **O10 接管** 峰幅度（4/9, 11/26…）; **O48** 峰高模型（RMS 0.30%）
- 🔴 **真正缺口**: IDCM C_ℓ 譜高ℓ尾（ℓ>1409）傳輸函數模型 — O48 docs/02 指明 cmb_cl 課題承接
- ⚠️ **m=2 obs 核歸一化**: 文獻 537 vs O9 binned 527（Δ=10）— 引用閉合須註明 obs 來源
- ⚠️ scripts/05 用 lensed `total` 譜（docs/05 宣稱 raw_cl=True 不實）— 附註已加

## 註冊狀態

- register pid: `P3`（舊名 `cmb_cl` 已 merged, 2026-10-20）
- 事件: registered (10-05) → alias → merged → P3; audit/閉合事件 2026-10-20 補註冊

---

## 📌 2026-11-07 更新 — 高ℓ尾攻堅 (R1-R15) + 全量審計 + O83 handoff 處理

### 狀態快照（2026-11-07）

| 項 | 狀態 |
|:--|:--|
| 主體（ℓ_sync / ℓ_A / 峰 m=1-4） | 🟢 已閉合（不變） |
| 高ℓ尾 ℓ>1409（原「真正缺口」） | 🟡 **形式閉合** — 純指數 `D=A·exp(−ℓ/λ)` α=1.0；λ(ℓ) 階梯 SPT 309/408/456、ACT 306/424 |
| 高ℓ尾 IDCM 特有簽名 | 🔴 **無**（R13 微帶 1ℓ 格否證 +5% 預言 3.2σ；306 = CAMB lensed band 巧合） |
| 高ℓ尾結構身份 (λ₁=306 為何=峰間隙) | 🟡 已交 O256/O162，非 P3 範圍 |
| 文檔層 | ✅ 已修 ℓ_sync 標籤（11 處）+ T_CMB 值/dev（6 處） |

### 本 session 產出

```
R1-R15 攻堅   docs/09 (R1-R12), docs/10 (R13), docs/11 (R14), docs/12 (R15)
審計四支      AUDIT_A (R1-R12, 39 checks), AUDIT_B (R13-R15, 21),
              AUDIT_C (記錄/register, 28), AUDIT_D (O83 handoff, 8)
              合計 96 checks
審計報告      docs/13_audit_r1r15.md
handoff 裁定  docs/14_o83_handoff_adjudication.md
數據          PR4 HiLLiPoP 38 fits → /home/wsl/data/planck_2020_hillipop/ (持久, 875MB)
```

### O83 入站（6 條，2026-10-23 → 本輪處理）

| # | 議題 | 判決 |
|:--|:--|:--|
| H1/H5 | ℓ_sync = 2N_d 標籤錯 | ✅ 成立（ℓ_sync = 43.9996 = **N_d**；2N_d = 88 係 2π 全圈） |
| H2/H6 | T_CMB 值/百分比 | ✅ 成立（2.728320901 K；dev **0.104235%** 非 0.01%；屬量級一致非精確閉合） |
| H3 | 高ℓ尾發還 | ✅ 已由 R1-R15 閉環 |
| H4 | 熱佔據附帶 | 📋 記錄，與 P3 R2b 無衝突 |

下游污染（P4 / P10 / O32）已發 register handoff，**零改對方檔**。

---

## 開放問題（2026-11-07 整理，按可推性排序）

### 🔴 真開放（P3 內可推但未閉）

| # | 問題 | 現狀 | 下一步 |
|:--|:--|:--|:--|
| Q1 | **高ℓ尾 IDCM 特有可觀測簽名** | R13 微帶否證（+2.25% vs 預言 +5%，3.2σ）；306 = CAMB lensed band（Δχ²<4） | 需新結構預言（非 λ 或微帶類）；O256/O162 候選 |
| Q2 | **λ(ℓ) 階梯過渡機制** | R14 logistic 測唔到（1ℓ λ_loc 窗寬依賴 2-7×，方法不可判別） | 需 binned 數據 + 直接模型比較（非 λ_loc） |
| Q3 | **1ℓ 格高段（ℓ>1700）異常成因** | PR4/PR3 ratio 0.89→2.62；100GHz SNR 0.4-2.7（noise 主導）確認；但 beam error vs foreground residual 未分離 | 需 217×217 vs 143×143 逐ℓ比對 + beam transfer function |

### 🟡 已交他 O（非 P3 範圍）

| # | 問題 | 去向 |
|:--|:--|:--|
| Q4 | λ₁ = 306 = 峰間隙 之結構身份 | O256 / O162（P3 只提供觀測事實） |
| Q5 | O202 R6 IDCM 連續形式 | O256 承接 |
| Q6 | T_CMB 絕對值公式（exp(−74) + 任意 10²） | O166 已判「公式不合」→ P3 降級為投影閉合值 |
| Q7 | m=5-7 高ℓ峰 | O9 接管（1121/1340/1412） |
| Q8 | 峰幅度 / 峰高模型 | O10 / O48 接管 |

### 📋 已解決但需留意

| # | 項 | 註 |
|:--|:--|:--|
| N1 | ℓ_sync = 44 | **定義恆等**（λ_sync ≡ L_ring/88），非獨立預言（O86 #168） |
| N2 | R4 λ=533±3 | **方法 artifact**，joint 真值 507.0（docs/13 §3.1） |
| N3 | docs/10 §2.1 「36 檔 +4.94%」 | ghost claim，不可重現（真值 +0.57%）；auto bias 8.1× 仍真（docs/13 §3.2） |
| N4 | m=2 obs 537 vs 527 | 兩種取樣（文獻 vs Planck binned），引用須註明來源 |


---

## 📌 2026-11-07 續推 — R16 高ℓ異常成因閉合

### Q3 已閉合 ✅（原 🔴 1ℓ 格高段異常成因）

```
★ 成因 = 未減白噪聲 floor（excess ∝ ℓ^2.44，白噪聲 ℓ² 預期）
· 第三方確證: SPT-3G 101.2 / ACT DR6 84.8 / PR3 83.9  vs  PR4 219.5 = 2.59×
· 排除 foreground（217×217/143×143 = 1.12）
· 排除 IVW 權重（高 SNR 子集 ratio 2.609 ≈ 全 15 嘅 2.615）
· 只有 PR4 喺 2400-2500 反升（+3.8%），其餘三方跌 20-29%
⟹ PR4 1ℓ 格可用範圍收緊至 ℓ ≲ 2000
```

### 開放問題更新

| # | 問題 | 舊 | 新 |
|:--|:--|:--|:--|
| Q1 | 高ℓ尾 IDCM 特有簽名 | 🔴 無 | 🔴 無（不變；R13 微帶否證） |
| Q2 | λ(ℓ) 階梯過渡機制 | 🔴 測唔到 | 🔴 測唔到（R16 確認 λ_loc 受 noise floor 污染） |
| **Q3** | **1ℓ 格高段異常成因** | 🔴 | ✅ **已閉合（noise floor，p=2.44）** |
| Q9 | HiLLiPoP 官方 invfll（10646²）用法 | — | 📋 新（非 P3 範圍，記錄備查） |


---

## 📌 2026-11-07 續推 — R17 λ 階梯判決（Q2 閉合）

```
Q2 由 🔴 → ✅ 閉合（負結果）:
  ★ 觀測分段 λ (307/412/464, 309/408/456, 313/430/400)
    ≈ CAMB lensed (293/415/409)，逐段比值 0.98-1.13
  ★ CAMB unlensed 亦升 (263→379) ⟹ 曲率 = Silk damping 非純指數性
  ★ 模型: M2 分段勝 M1 logistic（ΔAIC −37/−75/−306）
  ★ O256 S6/S7 過渡預言（上升比 2.061）vs 觀測 1.28-1.51 ⟹ 形式層否證
```

### 開放問題現狀（2026-11-07 最終）

| # | 問題 | 狀態 |
|:--|:--|:--|
| Q1 | 高ℓ尾 IDCM 特有簽名 | 🔴 無（R13 微帶 + R17 曲率 雙重否證） |
| Q2 | λ(ℓ) 階梯機制 | ✅ **閉合（= ΛCDM 曲率）** |
| Q3 | 1ℓ 格高段異常 | ✅ **閉合（noise floor）** |
| Q4 | λ₁=306 結構身份 | 🟡 已交 O256/O162（R17 進一步削弱：306 = lensed band，非結構） |
| Q9 | HiLLiPoP invfll 用法 | 📋 記錄備查 |
| **Q10** | **Silk damping 顯式形式（M4）擬合** | 📋 **新開放**（R17 §6 界線：M2 只是分段投影） |


---

## 📌 2026-11-07 — R18（重做）高ℓ尾形式判別

```
★ 形式 = 純 Silk damping 高斯:  D(ℓ) = A·exp[−ℓ(ℓ+1)/ℓ_D²]
   ℓ_D = 1364/1418/1379 (PR3/SPT/ACT)，平均 1387 ≈ Silk 1411 (−1.7%)
   CAMB lensed 1389 / unlensed 1376 —— 逐值一致

方法（重做版）: 純線性回歸 ln D vs ℓ(ℓ+1)，零 scipy；bootstrap 500×
退化診斷: corr(ln ℓ, ℓ(ℓ+1)) = 0.99, VIF 42-50 ⟹ 冪次 p 不可獨立測
   （加 p 後 σ(ℓ_D) ±8 → ±104~478）

⟹ 高ℓ尾 = ΛCDM Silk damping，無 IDCM 特有結構（Q1/Q2 一致）
```
