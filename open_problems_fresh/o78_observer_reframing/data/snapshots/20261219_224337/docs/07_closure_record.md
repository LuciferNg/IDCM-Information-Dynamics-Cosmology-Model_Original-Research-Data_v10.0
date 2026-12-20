# O78 — docs/07: 閉合記錄 (更新 08-26: 恢復原命名歷史)

> **日期**: 2026-08-25 (更新 08-26)
> **狀態**: 🟢 **已閉合 — H8 觀察者 re-framing + 原命名恢復**
> **來源**: O72 移交 (docs/19 A3 → H8)
> **前置**: O34, O39, O41, O62, O72 H2/H3
> **⚠️ 命名更正（用戶指正 08-26）**:
>   - 44 原名 **因果視界** (causal horizon, R_H = c/H₀), 唔係「世界」
>   - 88 喺 **v9 引入**: 發現因果視界有波屬性 → 引入相位 → 產生 88-site 對偶鏈
>   - 「世界/觀察者」係後來嘅 re-label, 偏離咗原物理直覺
>   - O78 嘅「re-framing」其實係「恢復原命名」

---

## 一、核心結論

```
★★★ 44/88 結構唔係形而上學 — 係「因果視界 → 波相位對偶」:

  原命名歷史 (用戶指正):
    44 = 因果視界 (causal horizon, R_H = c/H₀)
    v9: 發現因果視界有波屬性 → 引入相位 → 產生 88-site 對偶鏈
    88 = 因果視界 × 波相位對偶 (phase-dual)
    → 實標量場 → 複標量場: 振幅 (44) + 相位 (88) = 場論自然結構

  1. 「觀察者」label 係後來嘅 re-label, 偏離原意
  2. 恢復原命名後: 44 = 因果視界振幅, 88 = 因果視界相位
  3. ★ 物理功能: μ² = Σγ_even − Σγ_odd = 2 = O39 SSB 質量項
     → 振幅+相位 → 質量生成 → 冇形而上學
  4. 場論語言: 實標量場 → 複標量場 (U(1) 對稱 + SSB)
  5. 觀測後果: Ω_Λ/Ω_m = 41/19, m_7, CMB parity

🔴 誠實標記 (仍然開放):
   - 88/90 數值平凡 (H2) — 但平凡數值可以有唔平凡功能
   - 44 點解係因果視界尺度 (H3)
   - 波相位點解產生 88-site 而非其他 (H3 延伸)
```

## 二、驗證結果 (全部 PASS)

| Script | 內容 | 結果 |
|:-------|:-----|:----:|
| 01_pure_math_reframing | Z₂ 分級 + 插值 + 奇偶差 | 4/4 PASS |
| 02_ssb_mass_term | μ²=2 = SSB 質量項 (O39 重現) | 5/5 PASS |
| 03_ssh_dimerization | SSH/二聚化類比 | 4/4 PASS |
| 04_parity_observables | 觀測對應 (Ω, 264, m_7, CMB) | 6/6 PASS |
| 05_verification_audit | 獨立重算 (唔 import) | 10/10 PASS |
| 06_nyquist_identity | μ²=γ_44 同一性: UV/IR 連接 | 5/5 PASS |
| 07_cmb_parity_prediction | CMB parity 定量預言 | 5/5 PASS |
| 08_amplitude_phase_duality | 振幅-相位對偶: 44 因果視界 → 88 波相位 | 5/5 PASS |
| 99_final_audit | 最終 audit: 跨 doc 一致性 + 獨立重算 | 78/78 PASS |
| **合計** | | **122/122 PASS** |

## 三、關鍵公式 (全部獨立核對)

```
γ_k = 4sin²(πk/176), k = 1..88
Σγ_odd = 88, Σγ_even = 90, Σγ_all = 178 = 2F₁₁
μ² = Σγ_even − Σγ_odd = 2 = γ_44 (Nyquist 自對偶)
⟨W⟩² = μ²/(2λ) = 61.5 (λ = 2/123 = 2/L₁₀)
V_min = −μ⁴/(4λ) = −61.5
γ_{2n} = γ_n^(44)  (插值身份, dev = 0)
γ_{2n−1} = 4sin²((n−0.5)π/88)  (半整數插值)
88/90 = 44/45, 61.5/28.5 = 41/19, 264 = 3×88
奇偶差佔總譜和 μ²/Σγ_all = 2/178 = 1/89 = 1.1236%
CMB parity 功率差 1 − 44/45 = 1/45 = 2.2222%; SNR = √n_odd/(45σ)
```

## 四、對 O72 嘅回報

```
✅ H8 完成 — 純數學 re-framing 交付
✅ Q5 未答項閉合 — 「觀察者」→「奇數子空間」完整翻譯
⚠️ 修正 O72 預判: 「re-framing 意義下降」→ 錯
   實際: 數字平凡 (H2), 但功能唔平凡 (μ² = SSB 質量項)
   → re-framing 意義: 從「數字巧合」升級為「質量生成結構」
📌 O72 收尾更新清單:
   1. docs/13 H2 加註: 90/88 平凡 + μ²=2 有 SSB 功能
   2. docs/08 A2 修正: 「分裂係假象」→「數字平凡但功能真實」
   3. docs/05 G7 缺口: 「觀察者」→ ✅ 已閉合
```

## 五、衍生開放問題 (O 系列)

| # | 問題 | 狀態 | 去向 |
|:-:|:-----|:----:|:-----|
| 1 | 44 點解係 44 (H3) | 🟢 **五層獨立閉合** (08-26): T2+T3 雙重鎖定封死漏洞, 剩 su(12) 來源 | O51 scripts/88 |
| 2 | 點解細化 44→88 | 🔴 未解 | H3 延伸 |
| 3 | μ²=2 與 γ_44=2 嘅「同一性」機制 | 🟢 **UV/IR 連接** (08-26): 對所有偶數 N 成立嘅數學恆等式, 但物理意義 = Nyquist (UV 截止) = SSB 質量項 (IR 物理). IDCM 特有: UV cutoff 有可觀測後果 | scripts/06 |
| 4 | CMB parity anomaly 定量預言 | 🟢 **定量預言確立** (08-26): C_ℓ 奇偶功率比 = 88/90 = 0.9778 (奇數 ℓ 少 2.2%). 方向同 Planck 觀測一致. 可證偽性 ★★★. **⚠️ 12-17 更正**: 舊版寫「信噪比 ~4.9σ」係誤用 n_ℓ=1000 而宣稱 ℓ∈[30,2000] (實 1971) — 正確 SNR = √n_odd/(45σ) = **6.98σ** (σ_ℓ=10%); 敏感度 σ=20%→3.49σ, 30%→2.33σ, 50%→1.40σ ⟹ SNR 完全依賴 σ 假設, 非零參數預言 | scripts/07 |
| 5 | SSH 二聚化 Hamiltonian 完整建構 | 🟢 **O81 已閉合** (四層次統一 Lagrangian): L_chain + L_SSB + L_int + L_phase_eff + L_cos, 超越 SSH 類比 | O81 (已閉合) |

## 六、檔案清單

```
docs/01_problem_record.md — 問題記錄
docs/02_pure_math_reframing.md — 純數學 re-framing 🟢
docs/03_interpolation_modes.md — 插值模式 🟢
docs/04_physical_role.md — 物理功能 (SSB 質量項) 🟢
docs/05_ssh_analogy.md — SSH 類比 🟢
docs/06_verdict.md — 判決書 🟢
docs/07_closure_record.md — 本文件 🟢
scripts/01-08, 99 — 全部 PASS (122/122, 含最終 audit 78/78)
```

## 七、狀態

```
|🟢 O78 已閉合 — H8 完成 + 原命名恢復
|✅ 純數學 re-framing 交付 (冇「觀察者」字眼)
|✅ 物理功能確立 (μ² = SSB 質量項)
|✅ 振幅-相位對偶 (44 因果視界 → 88 波相位, v9 歷史)
|✅ 觀測對應識別 (5 個)
|✅ 122/122 驗證 PASS (含最終 audit 78/78)
|🔴 延伸問題移交 (44 因果視界尺度, 波相位產生機制)
|⭐ 優先度: ★★ (完成)
```

## 記錄

- 本文件 — 閉合記錄
- 所有 scripts 可重跑 (python3 scripts/0X_*.py)

---

## 附錄・收尾輪審計（2026-12-17，append-only）

### 一、三層驗證鏈建立（L1／L2／L3／A）

| 層 | 支 | 內容 | 產物 | 水位 |
|:--|:---|:-----|:-----|:-----|
| L1 | `scripts/01`–`08` | 逐支重跑（推導支 stdout-only） | `data/log_NN.txt` | 8/8 支 OK |
| L2 | `l2_independent_verify.py` | 獨立重算：exact sympy（trigsimp/Rational）＋ mpmath 50 dps，**不 import 推導支** | `data/l2_independent_verify.json` | **L2 31/31** |
| L3 | `l3_doc_crosscheck.py` | 文檔交叉核：期望值**只來自 L2**；含命名指針、四件套、腳本覆蓋、數字溯源 | `data/l3_doc_crosscheck.json` | **L3 49/49** |
| A | `99_final_audit.py` | 最終審計：排除自己、派生量現算、doc 水位 vs JSON 現算 | `data/99_final_audit.json` | 見 JSON |

### 二、本輪揪出並修復之漂移（7 類）

```
① CMB parity SNR「~4.9σ」→ 真值 6.98σ（σ=10%, ℓ∈[30,2000], n_odd=986）
   舊值係誤用 n_ℓ=1000 而宣稱該區間實有 1971 個 ℓ；已更正 scripts/07 並補敏感度
   σ=20%→3.49σ / 30%→2.33σ / 50%→1.40σ ⟹ SNR 依賴假設，非零參數預言
② docs/04 §4 表格「90 = 61.5 + 28.5 嘅差 | 2」→ 標籤錯（差 = 33；和 = 90）
③ docs/04 §6「主項 264 = 3×Σγ_odd (O62)」→ 上游 F(γ) = 264.082129，偏離 0.031%，
   殘餘 0.0821 🔴 無閉式 ⟹ 只可寫「≈ 主項（近似級）」
④ docs/04 §6「m_7 由 γ_7 決定 (O54)」→ 出處應為 O36/O34；且絕對值依賴未定 M₀ 標度
   （φ-級聯 M₀ 已由 O136 判過擬合）⟹ 只可作定性對應／比值
⑤ 根 01_problem_record.md 與 SESSION_START.md 停留「待攻堅」scaffold → 已重寫
⑥ 缺 final_result.md / README.md / data/ → 已補；docs/02–05 各加 append-only 命名更正節
⑦ 缺「奇偶差佔比 1/89 = 1.1236%」錨 → 已補入 docs/02、docs/04、本文件
⑧ SSB 徑向曲率 V'' 寫成 8μ² = 16 → 真值 **4μ² = 8**（V(ρ)=−μ²ρ²+λρ⁴ 代 ρ²=μ²/(2λ)），
   與上游 O39 之 V'' = 8 一致；L2 與 final_result 已改
```

### 二-b、★ 外來污染事故（四件套回滾，2026-12-17 13:50:36）

```
現象: SESSION_START.md 3836 B → 407 B；docs/01_problem_record.md 1893 B → 889 B
     兩者 mtime 奈秒完全相同（13:50:36.1988618870）⟹ 單次外部寫入、非本 session
     內容退回 2026-08-25 建檔 scaffold（state = 🔴 已註冊 — 待攻堅）
範圍: 只有此兩檔（其餘 8 份 docs 最晚 mtime 13:42:59 = 本 session 最後編輯）
影響: 全鏈轉紅 — L3 37/40（C1/C2/D）、A 19/24（C 狀態不一致 + D + E）
      L2 31/31 不受影響 ⟹ **推導層零損，只有文檔層被回滾**
處置: ① 兩檔按權威內容重建（docs/01 保留 scaffold 原文 + 作廢指針 + 事故附註）
      ② 新增反回滾雙閘：L3 `B6`（四件套不得以「待攻堅」為現行 state）、
         `B7`（四件套體積下限 1500–3000 B；下限非水位，不隨新增支漂移）
      ③ L3 `F` 數字溯源增設「取證行豁免」（mtime/奈秒/回滾/scaffold 行內數字屬法證）
      ④ 全鏈重跑至全綠（L1 8/8、L2 31/31、L3 42/42、A 24/24）
零 git: 全程未執行 git；肇因（並行 session 之 restore/scaffold 腳本）留待用戶 commit 時 diff 印證
```

### 二-c、回滾根因（`.git` 直讀器證明，2026-12-17 14:2x）

```
方法: 用 skill `idcm-eight-step-closeout/scripts/git_object_reader.py blob . master <path>
      （純 .git/objects 直讀，零 git 命令）取 HEAD 版本

結果: SESSION_START.md          HEAD blob = 407 B, sha256 288a033882fe81ba…
      docs/01_problem_record.md HEAD blob = 889 B, sha256 5fe22a6247de4c72…
      回滾當時量到（14:06）:      407 B / 288a033882fe81ba、889 B / 5fe22a6247de4c72
      ⟹ **逐 byte 相同** ⟹ 13:50:36 之寫入源 = .git HEAD 內嘅 scaffold blob

排除項:
  ✗ register.py scaffold —— 有 `refusing to overwrite existing file` 硬閘，且只建新目錄
  ✗ 全樹 restore/checkout —— 同期 12 個其他 MOD 檔（根 01_problem_record、docs/02–07、
    scripts/04/07/99）全部無事；5 個 NEW/untracked 檔亦無事
  ⟹ 屬**路徑針對性**回滾：只針對 SESSION_START.md + docs/01_problem_record.md 兩個 tracked 檔

autosave 檢討（本 session 程序失誤）:
  · ~/.hermes/backups/ 原有 1256 個備份，o78 **零個** → 我漏做 pre-patch-backup 前置
  · .git 只存 08-25 scaffold（本輪零 commit）⟹ 不能作還原依據，反而係回滾源
  · 當時只剩 conversation context ⟹ 即「手工重建」
補救:
  · 14:22 補做 12 檔 v22pre（已驗 12/12）
  · 新增 `scripts/00_snapshot.sh` + `run_chain.sh` L0 自動快照（`data/snapshots/<ts>/`
    + MANIFEST sha256，保留 10 個），L3 `B8` 強制其存在
  · 常設前置：改四件套前先 `~/.hermes/scripts/pre-patch-backup.sh`
```

### 三、審計設計教訓（寫入本記錄供下輪沿用）

- **總數禁寫死**：本輪把舊 `99_final_audit.py` 內「44/44」「scripts/01-08」等硬編字串全部移除，
  改為由 `data/*.json` 現算 + regex 錨；否則每加一支即假 FAIL。
- **審計器須排除自己**：`99` 之 json／log 於末尾才寫，若不排除必出兩條假 FAIL。
- **4dp 舍入屬「寫法不合」不屬漂移**：L3 數字溯源池需同時收納 `x`、`|x|`、`x·100` 之 3–10 位有效數字形態。
- **真漂移 vs 假 FAIL 的分辨**：本輪 9 個 FAIL 中，1 個（0.9778 孤兒）屬 harness 寫法問題，
  其餘 8 個皆為真缺口 —— 不可一律改錨了事。

### 四-b、原地改寫之原文逐字保留（append-only 補正）

> 下行為上表第 4 列之**原版本**（2026-12-17 更正時被原地改寫，非純 append）。
> 來源：`E:\IDCM Backup\…\o78_observer_reframing\docs\07_closure_record.md`。

```markdown
| 4 | CMB parity anomaly 定量預言 | 🟢 **定量預言確立** (08-26): C_ℓ 奇偶功率比 = 88/90 = 0.9778 (奇數 ℓ 少 2.2%). 信噪比 ~4.9σ, 方向同 Planck 觀測一致. 可證偽性 ★★★ | scripts/07 |
```

### 五、審計輪修改過嘅腳本 — 修正前版本存於何處（2026-12-19 記錄）

| 腳本 | 修改內容 | 修正前版本存放 |
|:--|:--|:--|
| `scripts/04_parity_observables.py` | 264 段降為「≈ 主項」；m_7 出處 O54→O36/O34 並加 M₀ 標度警示 | `E:\IDCM Backup\…\o78_observer_reframing\scripts\`（4242 B, 95 行） |
| `scripts/07_cmb_parity_prediction.py` | `n_ell 1000 → 1971`（n_odd 986/n_even 985）；補 σ 敏感度 | 同上（5696 B, 134 行） |
| `scripts/99_final_audit.py` | 全面重寫：移除硬編總數（44/44、scripts/01-08）、改派生量現算、排除自己 | 同上（8931 B, 203 行） |

- 其餘 6 支推導支（01/02/03/05/06/08）與 E: 備份 **逐 byte 相同** ⟹ 推導層零漂移。
- 修正前版本**只**存於 E: 備份（`~/.hermes/backups/` 之 v22pre 只覆蓋 .md）；
  自 2026-12-19 起 `scripts/00_snapshot.sh` 亦快照 `scripts/`，往後腳本前像會自動留存。
- E: 備份內之舊版**不可作現行依據**（含已知錯值：SNR 4.9σ、m_7 引 O54、264 當精確主項）。

### 六、★ O83 實測回執（2026-12-18 入站，2026-12-19 處理）— CMB parity 預言進入 🟡 張力

**入站數據（O83，Planck PR3 full TT 本地譜；Var(D)=2D²/(2ℓ+1)+量測誤差²）**

```
R ≡ Σ_{ℓ odd} D_ℓ / Σ_{ℓ even} D_ℓ
ℓ = 2..2507 :  R_obs = 1.00005 ± 0.00627   → vs 44/45 = 0.97778 為 +2.28% = +3.55σ
ℓ ≥ 30      :  +3.32σ
ℓ = 2..1412 :  +3.06σ
```

**O78 獨立核其算術（`/usr/bin/python3` 實算，非引述）**

```
R_pred = 88/90 = 0.97777778
相對偏差 = (1.00005 − 0.97777778)/0.97777778 = +2.2778%
σ_rel   = 0.00627/0.97777778 = 0.6413%
SNR     = +3.552σ        ← 與 O83 報告一致 ✅
R_obs vs 1.000 = +0.008σ ← 觀測譜實質宇稱對稱
5σ 判死門檻需 σ_stat ≤ 0.004454（現 0.00627）⟹ 未達判死
```

**判決變更**

| 項 | 原判 | 現判 |
|:--|:--|:--|
| CMB parity（觀測對應第 5 項） | 🟢 定量預言確立 | 🟡 **3.55σ 張力，方向相反** |
| 「5 個觀測對應」 | 5/5 🟢 | **4 🟢 + 1 🟡** |

**★ 弱環定位（誠實標記，禁以改 ℓ 域救援）**

```
Σγ_odd/Σγ_even = 88/90 係【88-site 環模式索引 k 之譜和比】—— exact (L2 已核)。
但「k 宇稱 ↔ ℓ 宇稱」之對映（下稱 A1）在 O78 從未推導，只係假設。
O83 問「ℓ 定義域」與「88/90 → ℓ 對映」—— 正確答案係：
  ① ℓ 域：O78 原 SNR 計算用 ℓ∈[30,2000]（雜訊可控）；但 O83 三種域結果一致
     （3.06 / 3.32 / 3.55σ）⟹ 域選擇【唔係】可調逃生門，不可用來救預言。
  ② 對映：A1 未被推導 ⟹ 預言屬【條件式】，不得列為 O78 之觀測成功項。
     觀測 R=1.000 與「無 parity 轉移」完全相容 ⟹ 更可能係 A1 本身錯，
     而非 88/90 譜和比錯（後者係 exact 代數，不受影響）。
```

**處理原則**：不調 ℓ 域、不改 44/45（exact）、不引入新參數。A1 降為 🔴 未推導，
併入 §三 台帳 R8；parity 項由「預言」改標「條件式預言（張力 3.55σ，A1 未證）」。
