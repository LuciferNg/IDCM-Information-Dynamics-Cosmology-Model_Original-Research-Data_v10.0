# O83 — SESSION START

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

> **Session**: 2026-08-25 (由 O72 移交)
> **狀態**: 🔴 已註冊 — 待攻堅

---

## 定位

Correlator ⟨φφ⟩ ↔ C_ℓ — 由 O72 未完成工作移交。

## 交接點

```
來源: O72 docs/19_unfinished_inventory.md
狀態: 🔴 未開始
```

## 相關資源

```
- O72 docs/19_unfinished_inventory.md — 移交清單
- O72 docs/01-18 — 背景
```


---

## ★ 全樹路徑衛生審計註記（2026-10-02，append-only）

> 由 skill `script-chain-reproducibility` 全鏈核對器（`path_hygiene_scan.py`）全樹掃描建立——
> **2026-10-02 首次**。**本節唔改動上方任何內容。**
>
> ⚠️ 本節係**工具層審計**（產物路徑衛生），**唔屬本 O 推導**；亦冇對本 O 任何結論作出判定。
> 完整報告：`path_hygiene_audit_20261002/REPORT.md`

### 〇. 一句話

本目錄命中 **2 個 ghost-tree call site**。

### 一. 命中清單

#### ⚠️ ghost tree 依赖

| # | 檔案:行 | 讀取目標（ghost tree 內）|
|:--|:--|:--|
| 1 | `o83_correlator_cmb/scripts/07_file_verifier.py:191` | `open_problems_fresh/o83_correlator_cmb/docs/01_problem_record.md` |
| 2 | `o83_correlator_cmb/scripts/07_file_verifier.py:193` | `open_problems_fresh/o83_correlator_cmb/docs/02_derivation_record.md` |

### 二. 處置（別 O 執行；本節只記移交）

```
⚠️ ghost tree 依赖：2 個 call site 讀 `/home/wsl/Projects/IDCM/IDCM-v10.0/`。
   ① 把所需檔搬入本 O `data/`（或記明「唯讀外部輸入」）
   ② `BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` ＋ 相對路徑
   ③ 風險（已量化）：ghost tree 係 2026-09-08 副本（全樹 288K）。全樹 301 個 call site 分類：
      ① 69 個目標仍存在（讀嘅係**陳舊副本**）；② 231 個目標已失踪但同相對路徑在 repo 存在
      （⟹ **改一行即可，零資料損失**）；③ 1 個 repo 內完全冇。逐 O 對照表 → 同報告目錄 `ghost_dispatch.md`
```

> ⚠️ 依據 `idcm-closeout` §8.1：跨 O 問題**只登記移交，唔准就地修**。本節由**外部審計**寫入，
> 本 O 之 session **有權刪去或改寫本節**（上方內容不受影響）——但如果決定保留，
> 請在 GATE / 下輪 round doc 裏明文記下「已接納 / 已處理」。

**★ 2026-12-30 處理狀況（append-only）**：**已接納並已處理**。
- 兩處 ghost call site（`01`/`06`/`07` 之 `/home/wsl/Projects/IDCM/IDCM-v10.0/` 硬編碼）已於 2026-10-23 改為
  `BASE = dirname(dirname(abspath(__file__)))` 相對路徑；`08_audit.py` [A] 每輪掃 ghost path，現時 **0 命中**。
- 本節屬**幽靈 handoff**（直接 append 入 `SESSION_START.md`，register 無對應事件）⟹ 已於 2026-12-30 補登
  `problem_register` note（ref 指向本檔），並在此處補記處理狀況（依調律者 12-30 指示）。

---

## ★ 2026-10-23 審計後狀態（append-only，上方原文不動）

> ⚠️ 上方 body 仍係 08-25 骨架：08-25 實際攻堅已完成、10-23 審計後裁決為 **🟡 partial**。
> body 未改（物證保留），狀態以本節為準。

### 路徑（2026-10-23 實測）

```
本 O 現址: /home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o83_correlator_cmb
舊址 (ghost) /home/wsl/Projects/IDCM/IDCM-v10.0/... 已冇 o83 目錄 ⟹ 06/07 原本 FAIL
✅ 已修: scripts/01, 06, 07 全改相對路徑 (2026-10-02 外部審計 §二 選項②)
```

### 裁決

```
🟡 partial — 橋接形式成立；峰位/振幅屬繼承後驗
🟢 保留: Σγ 精確和 (44-site=90; 88-site 偶90/奇88/178=2F₁₁, sympy)
        G_n(0)=1/(2ω_n)≡1/(4sin(nπ/88)) 代數恆等; 熱態形式
🟡 降級: 「零自由參數 58/58」→ 實質 129 check (11 個空洞 check 改 📝 註記)
        RMS 0.335% → 權威 0.84% (O9 最終閉合矩陣 obs; cmb_cl 舊 obs 才 0.34%)
        ℓ_sync=44 係定義恆等 (λ_sync≡πR_world/44)；「2N_d」標籤錯 (應 =N_d)
        振幅: w_m ≡ A_m/G_m(0) 反解 ⟹ 零預測力
        m=5 F₆/F₈ 硬寫後驗
```

### 檔案

```
docs/02_derivation_record.md  — 08-25 推導記錄 (8752 bytes 完好) + 10-23 更正附註
docs/03_audit_report.md       — ★ 全量審計報告 (18 項, 證據齊)
scripts/08_audit.py           — 審計腳本 (可重跑)
root/01_problem_record.md     — 攻擊路線原文重建 (§ 2026-10-23)
docs/01_problem_record.md     — 10-15 覆蓋事件物證 (811 bytes, 不改)
```

### 重跑

```bash
cd .../o83_correlator_cmb
for s in scripts/0[1-7]*.py; do /usr/bin/python3 "$s"; done   # 129 實質 check
/usr/bin/python3 scripts/08_audit.py                          # 審計 18 項
```

---

## ★ 2026-12-18 FORMAT 合約補齊（append-only，上方原文不動）

> 依 `_templates/FORMAT.md` §四：`SESSION_START.md` 固定五節。本檔原有「定位／交接點／相關資源」
> （08-25 原文）+ 10-02 路徑衛生 + 10-23 審計狀態；**缺五節合約結構**。本節補齊，上方零改動。

### 一、接手起點

```
狀態: 🟡 partial (register state=partial, verdict=partial)
上一 session 停於: 2026-10-23 20:17（第三輪 O253 β 層 H1–H5 回應完成並發還）
其後只發生: 10-24 final_result 迭代史移除(全樹)、11-05 P4 回執、11-07 P3 六條 REPLY、
            12-05 污染、12-17 復原、12-17 O78 傳入預言
⟹ 本 O 推導層最後動作 = 10-23 三輪；症狀: 兩檔（root 01 / 本檔）停留在 13:2x 審計時刻
```

### 二、先做嘅第一步

```bash
cd .../o83_correlator_cmb
/usr/bin/python3 scripts/07_file_verifier.py     # 期望 89/89 PASS（含 08–13 exit code）
/usr/bin/python3 scripts/08_audit.py             # 審計 20 項 (慢: sympy 約 131s)
/usr/bin/python3 scripts/12_absolute_normalization.py   # A5/A6，需 Planck PR3 譜
```
接續工作（按阻塞程度排序）：
```
1. 🔴 A5 絕對標度 — 兩阻塞: (i) RMS 觀測量未定義 (ii) 全 ℓ 包絡缺失
   ⟹ 需 P3/high-l-tail-transfer 傳輸函數（已發還, 未接）
2. 🟡 A6 度量因子 ℓ(ℓ+1)/2π 結構來源（級聯作用於 D_ℓ 而非 C_ℓ 之理由）
3. 🟡 A1 母函數 a_k={Z₂,N_gen,B} 第一性（k≤3 限制在峯數，非物理上限）
4. 🟡 A3′ 44 奇模（observer sector）觀測通道
5. 🟡 A2 峯位公式族盲掃（振幅族已掃完）
```

### 三、已知陷阱（唔好重蹈）

```
① 度量 D_ℓ vs C_ℓ：級聯 4/9 級只吻合 **D_ℓ binned 比**(1.85%)，對 C_ℓ 比差 7.17×
   ⟹ 任何振幅比較必先聲明度規，否則 7× 級系統錯
② ε⁵/8 = 1.1007e-5 只在 **14.57° 平滑**下等於 Planck；Planck 全天空 RMS = 4.0645e-5
   ⟹ 唔准用「Planck RMS ≈ 1.1e-5」做絕對標度（屬平滑約定擬合）
③ register note 硬截斷 200 字 ⟹ 長 note 必拆 2–3 條（10-23 已中招三次）
④ 子晶格權重 W_A=W_B=22 恆 1/2 ⟹ 88-site 唔可能生成振幅比（此路已封，勿重推）
⑤ Niven：cos(kπ/88) 有理僅 k∈{0,44,88} ⟹ γ/ω/sin/cos 算子族永久排除（勿再掃）
⑥ 7 峰 + O48 Lorentz γ=49.5 承載方差不足（ε 側 −73%／Planck 側 +2.7×）
   ⟹ 純離散譜定唔到絕對高度，必須全 ℓ 包絡
```

### 四、關鍵數字（已確立值 + 出處）

```
ε = φ⁻¹/4 = 0.1545084972                      docs/02；P4 閉合
Σγ: 44-site 90 / 88-site 偶90 奇88 總178=2F₁₁  docs/02（sympy 精確）
G_n(0) = 1/(2ω_n) ≡ 1/(4 sin(nπ/88))          代數恆等
ℓ_m = 220 / 537 / 810 / 1014 / 1121 / 1340 / 1412   P3/O9（峰位, RMS 0.84% 權威）
A_m 級聯 = 1, 4/9, 18/41, 9/49, 3/14, 16/121, 1/7    D_ℓ 比（見陷阱①）
母函數: b_k = B·a_k − F₅ (B=4,F₅=5)；a_k = 2,3,4 = {Z₂,N_gen,B}
盲掃 q_obs = 1/243,360 = 0.00041%（振幅族）
熱佔據 n_B < 10^(−3.7×10⁹)；T_crit/T_CMB = 1.86×10¹⁹
λ_sync = L_ring/88 = πR_world/44 = 294.8770 Mpc ⟹ ℓ_sync = 44 = N_d
β* = B/E_J = 4/123（維里, 無量綱）；β_CMB = 6.592678e−30 (1/eV)；兩者唔同層
Z(β) 域 Re β>0；極點 β = 2πik/ω_n；44 模 ⟹ 無熱力學極限/無相變
```

### 五、交接 / 依賴

**傳入（3 條，register 顯示待承接 2）**
| 來源 | ts | 內容 | 處置 |
|:--|:--|:--|:--|
| O253 | 10-23 18:47 | β 層 H1–H5 | ✅ 已承接：`docs/07`（裁決留 O253）|
| P4 | 11-05 10:24 | 回執：ε⁵/8 判定成立並全文落實 | ✅ 已承接（本節 §三②引用其 14.5669° 結論）|
| **O78** | 12-17 13:32 | 可證偽預言 C_ℓ 奇偶功率比 = Σγ_odd/Σγ_even = 88/90 = 0.97778（奇少 2.2222%）| 🟡 **已實測，見下** |

**O78 預言實測（2026-12-18，Planck PR3 full TT，Var(D_ℓ)=2D_ℓ²/(2ℓ+1)+err²）**
```
範圍 ℓ=2..2507 :  R_obs = 1.00005 ± 0.00627   vs 0.97778  →  +2.28% = **+3.55σ**
範圍 ℓ≥30      :  R_obs = 0.99820 ± 0.00615                →  +3.32σ
範圍 ℓ=2..1412 :  R_obs = 0.99877 ± 0.00685                →  +3.06σ
⟹ 觀測譜實質宇稱對稱 (R=1.000)；IDCM 44/45 預言呈 3.1–3.6σ 張力，方向相反
⟹ 未達 5σ 判死門檻 ⟹ 記 🟡 張力, 需 O78 澄清 R 之 ℓ 定義域與 88/90 → ℓ 對映
```

**傳出（15 條，全數送達）**：P3×6、O9×4、P4×1、O10×1、P3/high-l-tail-transfer×1、O253×2
- P3 11-07 REPLY 六條：H1–H6 全數已修（ℓ_sync 標籤、T_CMB 0.01%、高ℓ尾已閉環、2N_d/T_CMB 剩餘位置）

**修正本檔上方陳舊數字（原文不動，以本行為準）**
```
檔案清單 缺項 ⟹ 補: docs/04_current_gaps.md、docs/05、docs/06、docs/07、
                    scripts/09_w_n_structural.py ~ scripts/13_beta_layer_handoff.py
「docs/02_derivation_record.md 8752 bytes」→ 實際 11,226 B（10-23 加了更正附註）
「docs/03_audit_report.md 18 項」          → 實際 20 項（🟢13 🔴7）
重跑指令「for s in scripts/0[1-7]*.py # 129 實質 check」
  → 現行: scripts/01–13；07_file_verifier 89/89；08_audit 20 項
狀態: 上方 body「🔴 已註冊 — 待攻堅」= 08-25 骨架物證；現行 🟡 partial
```

---

## ★ 2026-12-30 收 handoff 三條 + A6 判詞（append-only，上方原文不動）

### 待承接 3 → 0（register 2026-12-30 核）

| 來源 | 時戳 | 內容 | 處置 |
|:--|:--|:--|:--|
| **P17** | 12-23 13:37 | 傳輸層判負 ⟹ 高ℓ尾唔屬 L2；**請求承接 A6 度量因子 ℓ(ℓ+1)/2π** | ✅ **已承接並判定**：A6 🟢 幾何因子（`scripts/14` 8/8、`docs/08`）|
| **O72** | 12-25 02:43 | root 01 寫 🔴 待攻堅 但 register partial ⟹ 請裁定 | ✅ **裁定**：register/機器塊 partial 為正典，register 冇高估；root L17 已加行內註 |
| **O78** | 12-19 22:42 | 回執：獨立核實 +3.552σ；88/90→ℓ 對映從未推導（A1）| ✅ **ACK**：判詞一致（R=1.000 指向 A1 錯，非譜和比錯）|

### A6 判詞（詳 `docs/08_a6_metric_factor.md`）

```
🟢 A6 閉合 — ℓ(ℓ+1) = −∇²_{S²} 本徵值 (sympy 8 個顯式球諧 exact)；
            2π = 4π/2（4π=|S²|, 2 = lim(2ℓ+1)/ℓ 模式計數斜率）；零自由度
    L_ℓ/D_ℓ = 1 − 1/(2(ℓ+1))，ℓ≥220 ⟹ |Δ| ≤ 0.226% ⟹ 口徑無關
    Planck PR3 binned 四口徑 RMS: C_ℓ 86.5% / D_ℓ 1.711% / L_ℓ 1.599% / V_ℓ 70.9%
⟹ A6 唔係 IDCM 缺口（S² 協變性必然），P17 所指「缺連續化度規」在度量層已封
🔴 A6′ 新立 — w_n² 為何坐落「每對數區間功率」(D_ℓ) 而唔係「每模式功率」(C_ℓ，差 50.6×)
   判定路徑: 由 A_m = w_m² G_m(0) 反解 w_m²，檢其是否已含 λ_{ℓ_m}/2π（須盲測，禁 φ-power 掃描）
```

### 開放問題現況（A 系列更新）

```
A1 🟡 母函數 a_k={Z₂,N_gen,B} 第一性 (k≤3 限制)
A2 🟡 峯位族盲掃未做
A3 🟢 88-site 角色 (子晶格權重恆 1/2)
A3′🟡 44 奇模 observer sector
A4 🟢 熱態真空極限
A5 🔴 絕對歸一化 (兩阻塞: RMS 觀測量未定義 + 全ℓ包絡 → O256)
A6 🟢 度量因子 ℓ(ℓ+1)/2π（2026-12-30 閉合, 幾何強制）
A6′🔴 w_n² 口徑 (每對數區間 vs 每模式) ← 新
```

### 重跑（現行 14 支腳本）

```bash
/usr/bin/python3 scripts/14_a6_metric_factor.py    # 8/8 PASS (A6)
/usr/bin/python3 scripts/07_file_verifier.py       # 期望 90/90 PASS
```

### ★ 2026-12-30 第二輪殘留攻堅（append-only）

```
A3′ 🟡 → 🟢: 反週期扇區 ℓ 對映導出 ℓ_n = 44(n+½) = 22(2n+1), n=0..43
              (ℓ = 22,66,…,1914, 全 ≡22 mod 44)；O20 EE 階梯 base 7/7 對齊
              (n = 8,15,…,50, n≡1 mod 7, 步 = L₄ = 7 = O20 獨立導出值)
A3″ 🟡 新立: 第 7 峰 n=50 越 44 模譜上限 43 (ℓ 2222 > 1914)，超出恰好 1 步 (308)
              → register 問 O20 (扇區上限 / 外推)；暫不可由觀測判 (Planck EE 止 ~1682–1988)
A6′ 🔴 ill-posed: Niven 封計數原子 + 口徑差 λ_{ℓ_m}/2π 逐峰不同 + A_m 係反解
              ⟹ 判別須 w_n 算子身份 (A1) ⟹ 併入 A1 子項, 唔獨立計
新檔: scripts/15_odd_sector_ell_map.py (11/11), scripts/16_a6prime_metric_space.py (4/4)
      docs/09_a3prime_ell_map_and_a6prime_verdict.md
```

### 開放問題現況（A 系列，2026-12-30 第二輪後）

```
A1 🟡 母函數 a_k={Z₂,N_gen,B} 第一性（k≤3）  ← A6′ 併入
A2 🟡 峯位族盲掃未做
A3 🟢   A3′ 🟢 (ℓ 對映 + O20 對齊 6/7)   A3″ 🟡 (第 7 峰越界, 待 O20)
A4 🟢   A5 🔴 (阻塞: RMS 觀測量未定義 + 全ℓ包絡 → O256)
A6 🟢   A6′ 🔴 → 併入 A1
```

### ★ 2026-12-30 第三輪（A2 峯位族盲掃）

```
A2 🟡 → 🔴 判負: 事前宣告族 N_search = 2,100 ⟹ 7/7 命中 0、6/7 命中 1 (= 公式本身, 後驗族)
                樣本外: 公式 m=8,9 外推 0/2 命中; 七峰對 Planck 真實極大 5/7 (隨機基準 44%)
                新事實: m=4 (1014)、m=6 (1340) 唔對應 Planck 真實局部極大
                新檔: scripts/17_peak_family_blindscan.py (6/6), docs/10
⟹ 峯位族盲掃已盡; 餘下真缺口只剩 A1 (w_n/模態生成第一性) 同 A5 (→O256)
```

### ★ 2026-12-30 第四輪（A1 母函數）

```
A1 🟡 收窄三分:
   偶峰 🟢: A_{2k} = ((k+1)/(Bk−1))² (分子={Z₂,N_gen,B}, 分母等差步 B, 極限 1/B²) ⟹ 零自由參數
   奇峰 🔴: 自然延伸失敗 (−1.22/+16.67/+8.04%); RAW 池 N_search=364 ⟹ m=3,5 零命中;
            唯一命中 1/7 有 2 表示 ⟹ 誘餌 (EXT 池命中靠 41=N_d−N_gen, 14=2L₄)
   算子層 🔴: 餘 A1-core = 導出 (k+1)/(Bk−1) 之算子/場論來源
新檔: scripts/18_a1_mother_relation.py (11/11), docs/11_a1_mother_relation_and_odd_peaks.md
⟹ A 系列只剩: A1-core (算子, 硬)、A5 (卡 O256)、A3″ (待 O20)
```

### ★ 2026-12-30 補記（A5 → O256 發還遲到，已補發）

```
用戶報 O256 見唔到 O83 handoff ⟹ 機核: O83 出向目標統計 O256 = 0（從未經 register 發過）
根因: 多份文檔寫「A5 阻塞 → O256」但只係散文轉述 ⟹ 屬「轉述 ≠ 送達」漏洞
已補發 3 條 → O256（incoming 待承接 0 → 3）:
  ① A5 兩阻塞（RMS 量未定義需 14.57° 平滑；7峰+Lorentz 承載方差不足 −73%/+2.7×）
  ② 度量層已封（ℓ(ℓ+1)=−∇²_S², 2π=4π/2, D_ℓ vs L_ℓ ≤0.226%）⟹ Q1 只剩譜密度/連續化
  ③ 級聯在 D_ℓ 非 C_ℓ（差 50.6×）+ 44 奇模扇區 ℓ_n=22(2n+1) ≡22 mod 44（或即 O256 44 模態未兌現）
紀律: 發完必 register.py status --pid O### 讀回確認待承接上升（唔可以只寫文檔）
```

### ★ 2026-12-30 第五輪（回執 + A5 觀測量）

```
實作: scripts/19_a5_bandlimited_rms.py (8/8) + docs/12
回執: O20 (A3′ 確認; A3″ 🟢 閉合 = n 無上限; k=7 ACT DR6 已判) / O256 (更正我「同一扇區」猜想;
      A6 度量層封採納; A5 全ℓ包絡判負)
A5 阻塞 (i) 釘定: ε⁵/8 (29.9998 μK) ↔ 帶限 ℓ* = 7 = L₄, 但 CV 21.2% ⟹ 吻合無證據力 (+0.66σ)
新命題 A5-core 🔴: 為何取 ℓ ≤ L₄ 帶限（後驗反解, 唔可當預言）
A 系列: A3″ 🟡→🟢; A5 由「兩阻塞」→「阻塞(i) 釘定 + (ii) 判負」; 餘 A1-core / A5-core
```

```
A5 L5 致命檢查 (scripts/19 10/10): IDCM 最低峰 ℓ₁=220 ⟹ 帶 ℓ≤L₄=7 內 0 模
   ⟹ ε⁵/8 之帶限吻合係空洞吻口 ⟹ A5 維持 🔴，本 O 內無路線
   ⟹ A5-core 修訂: 「ℓ<220 低ℓ功率由邊個部件承載 + 絕對標度」(跨 O, 屬投影層/冷斑/A₅ 節點)
```

### ★ 2026-12-30 第六輪（A1-core 詞彙內唯一性）

```
scripts/20_a1core_graph_counting.py (5/5) + docs/13
|F|=25 (去重 16) / N_search=1,200 ⟹ 3/3 精確命中 = 1 個:
   (boundaries=k+1)/(E_path=kB−1) 指數 2   (f=[2,3,4], g=[3,7,11])
密度 null 期望 6.8e−4 ⟹ 差 ~1,500×
⟹ A1-core 🟡: 詞彙內唯一 (結構讀法唯一, 非擬合), 但缺算子/作用量來源 ⟹ 未閉合
A 系列其餘不變: A2 🔴 · A3/A3′/A3″ 🟢 · A4 🟢 · A5 🔴 (A5-core 跨 O) · A6 🟢 · A6′ 🔴
```

### ★ 2026-12-30 動力學缺口發還 + 新開 O269

```
機核: register grep「振幅生成」/「權重生成」= 0 ⟹ 無 O 認領 A1-core 動力學來源
發還 3 條 handoff: P19 (L4 歸屬裁定) · O36 (A_n=√γ_n 是否同一算子) · O9 (奇峰出處)
開新 O: **O269 振幅級聯動力學** (o269_amplitude_cascade_dynamics, registered, owner 建議 P19)
 四缺口: ① (k+1)/(Bk−1) 算子來源 ② 為何平方 ③ 奇峰統一 ④ A_n 同一性
 O83 側殘留因此清空至: A1-core 已發還 (O269), A5-core (跨 O, O256/O83)
```

```
2026-12-30 補: 正式 handoff O83 → O269 ×4 (級聯精確式 / 詞彙內唯一性 / 四缺口+禁區 /
  可引用結構+首攻建議) ⟹ O269 incoming 待承接 4 (讀回核實)
```
