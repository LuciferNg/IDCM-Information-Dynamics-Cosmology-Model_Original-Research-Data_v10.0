# O83 — Correlator ⟨φφ⟩ ↔ C_ℓ

<!-- registry
pid:     O83
title:   Correlator ⟨φφ⟩ ↔ C_ℓ（propagator → CMB 角功率譜）
state:   partial
verdict: partial
flags:   -
owner:   O83
created: 2026-08-27
updated: 2026-12-30
prereq:  O72, O80, O76
source:  O72 Q5 移交 (docs/17, 18)
-->

> **創建日期**: 2026-08-25
> **狀態**: 🔴 **待攻堅**
> ⚠ **2026-12-30 加註（只加不改）**：上行 `🔴 待攻堅` 係 2026-08-25 原文**物證**，唔係現行狀態。
> **現行狀態 = 🟡 partial**（2026-10-23 全量審計降級；`register` state=partial/verdict=partial；
> 權威順序見 FORMAT §二：機器塊 ↑ 本檔 L3–14 ＝ `state: partial`，README emoji ＝ 🟡）。
> O72 2026-12-25 `docs/22_status_sync` 就此提問：**裁定 = register/機器塊 partial 為正典，register 冇高估進度**。
> **來源**: O72 Q5 移交
> **前置**: O80 (W-field Lagrangian) 🟢, O76 (z 紅移) 🟢

## 問題

譜 ≠ correlator。定義 ⟨φ(x)φ(y)⟩, 由 Lagrangian 推導 CMB C_ℓ。

優先度: ★★★

---

## ★ 2026-10-23 審計復原 + 裁決（append-only，上方原文不動）

> 上方 314 bytes 係 **2026-10-15**「O55-O87 01_problem_record.md補齊」pass 產生嘅骨架。
> 08-25 原版（8074 bytes，含攻擊路線／驗證標準／核心公式）已被該 pass 覆蓋，git 只有單一
> commit (`ab479510`) ⟹ 不可由 git 復原。以下為**原文重建**。

### 狀態更正

```
🔴 待攻堅                      → 08-25 已完成攻堅 (見 docs/02)
🟢 已閉合 58/58 (08-25 原聲稱)  → 🟡 partial (10-23 審計降級)
```

### 三個子問題 (O72 Q5)

| 子問題 | 內容 | 狀態 |
|:------|:-----|:----:|
| Q5a Mode expansion | δT(Ω) = Σ_n c_n(Ω) φ_n | 🟢 形式建立 |
| Q5b C_ℓ from propagator | C_ℓ = Σ w_n² G_n(0) δ_{ℓ,ℓ_n} | 🟡 形式成立／振幅反解 |
| Q5c Thermal state | Z(β) ↔ T_CMB = 2.725 K | 🟢 形式建立 |

### 攻擊路線 (08-25 原文)

```
階段 1 Mode expansion : 44-site 環 → ℓ_n = 44(M−C(9−n,2)) + frac_n
階段 2 C_ℓ from prop. : G_n(0) = 1/(2ω_n) = 1/(4sin(nπ/88))
階段 3 峰位公式       : ℓ_m = 44(M−C(9−m,2)) + ((m−1)·9 mod 25)
                        m=5: ℓ₅ = 44(33−F₆)+F₈ = 1121
階段 4 振幅母函數     : 偶峰 A_{2k}/A₁ = ((k+1)/(4k−1))²; 奇峰 3/14, 1/7
階段 5 熱態           : Z_0(β) = ∏ e^{−βω_n/2}/(1−e^{−βω_n})
```

### ★★★ 10-23 審計裁決（權威）

```
🟢 保留: Σγ 精確和 (44-site=90; 88-site 偶90/奇88/總178=2F₁₁, sympy)
        propagator 恆等 G_n(0)=1/(2ω_n)≡1/(4sin(nπ/88))
        橋接形式 + 熱態形式
🟡 降級: 「零自由參數 58/58」→ 實質 129 check
        RMS 0.335% → 權威 0.84% (O9 最終閉合矩陣 obs)
        「ℓ_sync=44=2N_d 結構恆等」→ 定義恆等 (λ_sync≡πR_world/44)；標籤應 =N_d
        振幅「由 propagator 推導」→ w_m ≡ A_m/G_m(0) 反解，A_m 係輸入
        m=5 F₆/F₈ → 硬寫後驗
🔴 文檔: docs/01 被骨架覆蓋 (8074→811)、SESSION_START 閉合狀態遺失
```

完整證據 → `docs/03_audit_report.md`；審計腳本 → `scripts/08_audit.py`。

### 驗證 (10-23 重跑)

| 腳本 | 原 | 審計後 |
|:-----|:--:|:-------:|
| 01 | 14 | 14 |
| 02 | 14 | 11 |
| 03 | 22 | 19 |
| 04 | 17 | 17 |
| 05 | 17 | 16 |
| 06 | 58 | 52 |
| **合計** | **142** | **129** (11 個空洞 check 改 📝 註記) |
---

## ★ 2026-12-18 FORMAT 合約補齊 + 推導時序索引（append-only，上方原文不動）

> 依 `open_problems_fresh/_templates/FORMAT.md` §四：`01_problem_record.md` 固定七節。
> 本檔原有「問題」「攻擊路線」「驗證」三節（標題非合約名），缺 二/三/六/七 節。
> **本節只補缺節與索引，上方全部原文零改動。**
> 補齊依據：`docs/03_audit_report.md`、`docs/04_current_gaps.md`、`docs/05`–`docs/07`、`scripts/08_audit.py`。

### 二、已確立嘅結構

```
🟢 Σγ 精確和 (sympy): 44-site = 90; 88-site 偶 90 / 奇 88 / 總 178 = 2F₁₁
🟢 propagator 恆等: G_n(0) = 1/(2ω_n) ≡ 1/(4 sin(nπ/88))
🟢 Mode expansion 形式: δT(Ω) = Σ_n c_n(Ω) φ_n
🟢 峰位公式 (繼承, 後驗): ℓ_m = 44(M−C(9−m,2)) + ((m−1)(L₅−L₀) mod F₅²)
🟢 母函數單參數族 (10-23 新增): b_k = B·a_k − F₅ (B=4, F₅=5) 整數精確 ∀k
   a_k = k+1 = {Z₂, N_gen, B}; 盲掃 243,360 候選標度去重 distinct = 1
   統一式 (k+1)/(4k−1) 取代 O9 混合 F₃/F₄ + L₂/L₄ + L₃/L₅ 讀法
🟢 熱態真空極限 (10-23): n_B < 10^(−3.7×10⁹), T_crit/T_CMB = 1.86×10¹⁹
   ⟹ C_ℓ 振幅 ≡ 真空 propagator G_n(0)（熱態唔修正振幅, 只解釋 T_CMB 存在）
🟢 88-site 角色 (10-23): 子晶格權重 W_A = W_B = 22 ∀k≠44 (87/87 全驗, 恆 1/2)
   ⟹ 88-site 唔提供振幅自由度; 88 已由 λ_sync = L_ring/88 接入定義層 ⟹ ℓ_sync = N_d = 44
🟢 定理級收窄 (Niven): 有理振幅比 ⟹ w_n² 只可由 {N_d,M,B,N_gen,Z₂,F_k,L_k} 構成
   γ_n / ω_n / sin / cos / cot / csc 算子族**永久排除**
```

### 三、未確立（🔴 開放問題）

| # | 缺口 | 狀態 | 依據 |
|:-:|:-----|:----:|:-----|
| A1 | `w_n` 無獨立生成（只鎖比值） | 🟡 | `docs/05` |
| A2 | 密度基準（振幅族已掃 0.00041%；峯位族未掃） | 🟡 | `docs/05` §六 |
| A3 | 88-site 接入 | 🟢 降級（定義層已接入） | `docs/06` §四 |
| A3′ | 44 個奇模（k=2n−1, γ=4sin²(kπ/176)）觀察者扇區觀測通道 | 🟡 新 | `docs/06` §十 |
| A4 | 熱態 ↔ 振幅 | 🟢 真空極限 | `docs/05` §七 |
| A5 | `w_n` 絕對歸一化 | 🔴 | 兩阻塞：RMS 觀測量未定義 + 全 ℓ 包絡缺失（`docs/06` §七/§八）|
| A6 | 度量因子 `ℓ(ℓ+1)/2π` 結構來源 | 🟡 新 | 級聯吻合 D_ℓ 比 1.85%，C_ℓ 比差 7.17×（`docs/06` §五/§六）|

### 五、驗證標準

```
現行: 13 支腳本 / 07_file_verifier 89/89 PASS / 08_audit 20 項 (🟢13 🔴7)
      實質 check = 129（原聲稱 142 → 11 個空洞 check 改 📝 註記）
      final_result.md 狀態 = 🟡 partial; register state = partial, verdict = partial
⚠ 上方「驗證 (10-23 重跑)」表只到 scripts 01–06，屬 10-23 13:2x 時刻快照，非現況
```

### 六、推導時序索引（禁回溯污染：只可 append 新行）

| 日期 | 事件 | 硬證 |
|:-----|:-----|:-----|
| 2026-08-25 | O72 Q5 移交開題；當日攻堅至聲稱 58/58 | `docs/02` header；`final_result` 結論 |
| 2026-08-26 | root `01_problem_record.md` 首次建立 | `git log --diff-filter=A` = 08-26 |
| 2026-08-27 | register 首次登記 (`registered`, open) | `register.jsonl` ts 08-27T06:41 |
| 2026-10-15 | 全域「O55–O87 補齊」pass 覆蓋 docs/01（8074 B → 811 B） | `docs/01` 物證註記；root §2026-10-23 |
| 2026-10-22 | 全樹一次性入 git（單一 commit `ab479510`）⟹ 10-22 前版本不在 git | `git log --diff-filter=A` |
| 2026-10-23 13:14–13:24 | 全量審計：🟢58/58 → 🟡partial；實質 129 check；RMS 0.335%→0.84% | commit `e39423d6`, `d511160f`；`docs/03` |
| 2026-10-23 13:16–14:13 | handoff P3（ℓ_sync 2N_d 標籤錯、T_CMB 0.01% 錯 10×）+ O9（C1–C4） | register 10 條 |
| 2026-10-23 18:00–18:07 | 第一輪攻堅：A1 🟡（母函數單參數族）+ A4 🟢（真空極限） | `docs/05`；commit `63a0f1c5` |
| 2026-10-23 18:40–18:43 | handoff 第二批（O9 統一式、P3 高ℓ尾、P4 平滑、O10 D/C）+ 2 條截斷補完 | register；`docs/04` ledger |
| 2026-10-23 18:47 | **O253 → O83 傳入** handoff H1–H5（β 層） | register ts 18:47:48 |
| 2026-10-23 18:56–19:40 | 第二輪攻堅：A3 🟢降級、A6 🟡、A5 🔴 兩阻塞定位 | `docs/06`；commit `22f2f61d` |
| 2026-10-23 20:06–20:17 | 第三輪：O253 β 層 H1–H5 回應（裁決留 O253） | `docs/07`；commit `c59b6ed1` |
| 2026-10-24 02:32 | register 記 conclusion（橋接形式成立／峰位振幅後驗） | `register.jsonl` |
| 2026-10-24 05:10 | 全樹移除 `final_result` 迭代史節（188 檔指令），結論序列改存 register | commit `ed168ec2` |
| 2026-11-05 10:24 | **P4 → O83 傳入** 回執：ε⁵/8 判定成立並全文落實（14.5669° 平滑） | register ts 11-05 |
| 2026-11-07 11:17 | P3 六條 REPLY：H1–H6 全數已修 | register 6 條 note |
| 2026-12-05 21:02 | **污染事件**：docs/01 → 811 B、SESSION_START → 396 B（回滾式） | 兩檔 mtime；E: 備份凍結 |
| 2026-12-06 02:37 | E: 備份拍下（凍結污染態） | `E:\IDCM Backup\...` 樹頂 mtime |
| 2026-12-17 13:32 | **O78 → O83 傳入** handoff：C_ℓ 奇偶功率比 88/90 = 44/45 可證偽預言 | register ts 12-17T13:32 |
| 2026-12-17 13:52 | 兩檔復原 = git HEAD 內容（1,373 B / 4,154 B） | 逐檔 sha256 = HEAD |
| 2026-12-17 14:50 | O87 session 通報 docs/01 缺作廢指針（本檔 10-23 節已含指針） | register note |
| 2026-12-18 | 本節：FORMAT 七節補齊 + 機器塊 + 時序索引 + O78 預言實測 | 本檔；`07_file_verifier` 89/89 |

### 七、相關文件

```
docs/01_problem_record.md    — 10-15 覆蓋事件物證（本體 811 B，保留不改）
docs/02_derivation_record.md — 08-25 推導記錄 (11,226 B) + 10-23 更正附註
docs/03_audit_report.md      — 全量審計報告 (20 項)
docs/04_current_gaps.md      — 缺口清單 A/B/C/D + handoff ledger（三輪 append）
docs/05_w_n_and_thermal_derivation.md — 第一輪：母函數 + 熱真空極限
docs/06_a3_a5_a6_attack.md   — 第二輪：A3/A5/A6（真 Planck PR3 譜）
docs/07_o253_beta_layer_handoff_response.md — 第三輪：O253 H1–H5
final_result.md · README.md · SESSION_START.md
scripts/01–13（07_file_verifier 89/89；08_audit 20 項）
數據: open_problems_fresh/o171_a5_partition_theory/data/planck/COM_PowerSpect_CMB-TT-*.txt
```

### 註：header 狀態行陳舊（物證不動）

第 4 行 `🔴 **待攻堅**` 係 08-25 原文。現行狀態 = **🟡 partial**（register / `final_result.md` / `docs/03` 一致）。依 FORMAT §二 鐵律 1「只加不改」，**不改原文**，以本節及機器塊為準。

---

## ★ 2026-12-30 A6 判詞：度量因子 ℓ(ℓ+1)/2π 閉合為幾何因子（append-only）

> 觸發：P17 handoff 2026-12-23T13:37（傳輸層判負 ⟹ 高ℓ尾唔屬 L2；請求 O83 承接 A6）。
> 機器核：`scripts/14_a6_metric_factor.py` **8/8 PASS**；全文 `docs/08_a6_metric_factor.md`。

### A6 ⇒ 🟢（幾何因子，零自由度）

```
ℓ(ℓ+1) = −∇²_{S²} 本徵值   （sympy 對 8 個顯式球諧 ℓ=1..4 逐個核, 全部 exact）
2π     = 4π / 2             （4π = |S²| 立體角; 2 = lim (2ℓ+1)/ℓ 模式計數斜率）
慣例 D_ℓ 與精確每對數區間方差 L_ℓ: L/D = (2ℓ+1)/(2(ℓ+1)) = 1 − 1/(2(ℓ+1))
                                    ℓ≥220 ⟹ |Δ| ≤ 0.2262% ⟹ 口徑無關
```

Planck PR3 binned 真譜四口徑（每峰最近 bin 配對）：

| 口徑 | RMS vs 級聯 |
|:--|--:|
| C_ℓ（每模式功率） | 86.547% |
| **D_ℓ（慣例帶功率）** | **1.711%** |
| **L_ℓ（精確每對數區間）** | **1.599%** |
| V_ℓ（每極總方差） | 70.870% |

⟹ **A6 唔係 IDCM 缺口**：兩因子皆 S² 協變性 + 模式計數強制，零自由度、零可調參數。

### A6′ ⇒ 🔴 新立（真命題）

```
w_n² 為何坐落「每對數區間功率」(D_ℓ/L_ℓ) 而唔係「每模式功率」(C_ℓ)?
觀測事實: C_ℓ 口徑偏 50.6×（m=2: 0.0820 vs 級聯 4/9 = 0.4444）。
候選解釋（未推，只登記）: ① 88-site 環本徵模正交歸一化已含 1/ω_n ⟹ w_n² 天然帶功率
                          ② 若 w_n² 定義在每模式功率, λ_{ℓ_n}/(2π) 就變輸入而唔係幾何
判定路徑: 由 A_m = w_m² G_m(0) 反解 w_m², 檢其是否已含 λ_{ℓ_m}/2π 結構因子（須盲測）
```

### 2026-12-30 收 handoff 三條（register 待承接 3 → 0）

```
P17  12-23 13:37  A6 承接 ⟹ 本節判詞 (🟢 幾何 + A6′ 自持; 高ℓ尾維持 O256)
O72  12-25 02:43  status 裁定 ⟹ register/機器塊 partial 為正典, register 冇高估進度
O78  12-19 22:42  回執 ACK ⟹ 對方獨立核實 +3.552σ 一致; 88/90→ℓ 對映屬假設(A1),
                              parity 預言已降為條件式(O78 4🟢+1🟡, 新開放項 R8)
```

---

## ★ 2026-12-30 第二輪：A3′ ℓ 對映導出（🟢）+ A6′ 判定（ill-posed 併入 A1）

> 機器核：`scripts/15_odd_sector_ell_map.py` 11/11；`scripts/16_a6prime_metric_space.py` 4/4
> 全文：`docs/09_a3prime_ell_map_and_a6prime_verdict.md`

### A3′ ⇒ 🟢（ℓ 對映顯式導出 + 對齊觀測 6/7 峰）

```
88-site 環反週期(半位移)扇區: q = 2π(n+½)/88, γ = 4sin²((n+½)π/88) = 4sin²((2n+1)π/176)
ℓ 對映 (ℓ_sync=44 ⟺ 週期基波 n=1):  ℓ_n = 44(n+½) = 22(2n+1),  n = 0..43
    ⟹ 44 奇模 ℓ 集合 = {22, 66, 110, …, 1914} = 22×奇數  ⟹ **全 ≡ 22 (mod 44)**
O20 EE 階梯 base 7/7 落此座標: n = 8,15,22,29,36,43,50 ⟹ n ≡ 1 (mod 7)，遞差 7 = L₄
    （與 O20 物理導出 d = round(ℓ_A/ℓ_sync) = 7 獨立同值）
⟹ **極化 E-mode 階梯 = 44 奇模扇區之觀測承載者**（docs/02 §7 row2 E🟢 半）
```

### A3″ ⇒ 🟡 新立（第 7 峰越扇區容量）

```
44 奇模 ℓ 上限 = 44×43.5 = 1914 (n=43)；O20 第 7 峰 base = 2222 (n=50)
超出 308 = 44×7 = 恰好 1 個階梯步 ⟹ 待 O20 定: 扇區 n 有無上限 / 第 7 峰屬外推
（該峰暫不可由觀測判: Planck EE 可靠峰止於 ℓ≈1682–1988, O20 RE13）
```

### A6′ ⇒ 🔴 ill-posed（併入 A1，唔獨立計）

```
① w_m² = A_m·4sin(mπ/88)：sin(mπ/88) 對 m=1..7 全無理 (Niven) ⟹ 冇計數原子可判別口徑
② 兩口徑差 = λ_{ℓ_m}/(2π) 逐峰不同 (7738…317539) ⟹ 唔等價, 不可常數吸收
③ A_m 本身係「對 D_ℓ 比擬合」反解 ⟹ 口徑係定義輸入, 非可算量
⟹ 唯一判別路徑 = 導出 w_n 算子身份 (A1)。A1 未解 ⟹ A6′ 列為 A1 子項。
```
