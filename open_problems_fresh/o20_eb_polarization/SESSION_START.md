# O20 新 Session 啟動文件 — E/B 極化峰

## 所需 Skills

1. `camb-cmb-verification` (核心)
2. `web-access-protocol` (輔助)

## 前置資料

```
T 峰公式: ℓ_m=44×(M−C(9−m,2))+((m−1)×9 mod 25)
T m=1-4: 220/537/810/1014 (0.00-0.49% ✅)
M=33, 44=2N_d
E 峰: 同 T 峰有相位偏移 (ΛCDM: E 領先 T ~π/2)
B lensing: ℓ≈1000
```

## 啟動 Prompt

```
開 O20 極化峰專案: /home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o20_eb_polarization/

任務: 推導 E/B 極化峰位置結構公式

背景: T 峰公式已閉合 (m=1-4)。極化峰 (E, B) 未推導。
ΛCDM: E 峰同 T 峰有相位偏移 (聲波速度差)

步驟:
1. E 峰位: Planck PR4 E-mode 譜 → 峰位置
2. TE 相位: T-E 峰位 offset (=結構常數?)
3. B lensing: 透鏡 B 峰 (ℓ≈1000) vs 公式預測
4. 結構: 極化峰 = 溫度峰 + 偏移量 (偏移 = ?)

載入 skills: camb-cmb-verification, web-access-protocol
數據: Planck PR4 (pla.esac.esa.int) 或 CAMB E-mode 模擬
誠實: 如果 E 峰冇簡單結構公式 → 🟡
最後: 雙重驗證 + 更新 01_problem_record + README
```

## 常見坑

1. Planck PR4 極化數據未完全公開 — 可能要 CAMB 模擬
2. E 峰比 T 峰更闊 (damping tail) — 峰檢測更難
3. B lensing 好弱 — 峰位誤差大
4. 相位偏移 (TE offset) 可能係結構常數 — 但有冇 φ 公式?

---

## 審計節處理狀況

> append 2026-12-26（原文以上**一字不改**，append-only）。本節只記錄審計輪處置，**非新推導**。

### 本節性質

- 審計輪（2026-12-26）：補齊推導文檔層、修偵測器缺陷、建立 canon 檔、register 入站掃描、四件套同步。
- 判詞：EE 🟢 不變（7/7 零殘差）· TE 🟡 不變 · B lensing 🔴 不變 ⟹ **零判詞改動**；本輪只改**偵測器實作**與**文檔層**。
- 詳情：`AUDIT_VERIFY_20261226.md`（審計）／`REGISTER_INBOUND_20261226.md`（入站裁定）／`08_independent_verification_record.md`（三層核與快照語義）。

### 幽靈 handoff 掃描（正向證據四件）

| 證據 | 實測 |
|:--|:--|
| 檔 mtime | 本檔 = 2026-10-15 23:34:44（早於本輪 2026-12-26）⟹ 無他人近日 append |
| 塊標題 | 只有 `所需 Skills`／`前置資料`／`啟動 Prompt`／`常見坑` ＋ 本節 |
| register | `target_pid == O20` 未回應事件 = **0**（入站 0、出向 0）|
| 關鍵詞 | `移交|handoff|處置|待處理|待辦|TODO` = **0 命中**（append 前段）|

**判定：幽靈 handoff = 0 條。**

### 本輪對本檔之唯一改動

append 本節。`啟動 Prompt` 內之路徑已於 2026-08-20 更新為現址（repo 搬遷後之機械修正，非內容改動）。

---

## 殘留攻堅輪處理狀況（2026-12-26，append-only）

本輪按「繼續推殘留」指示，攻堅 `problem_start.md` §四 全部未閉項（RE1–RE5、RE7）。**全部判詞到位，無一延後**：

| 殘留 | 本輪判 | 依據 |
|:--|:--|:--|
| RE1 TE 成對結構 | ~~🟢 閉~~ **→ 🔴 已撤回（2026-12-27 CR31＋CR34）** | ℓ_TE = ℓ_E(k) ± 44·L₄/4 = ±77，14/14 落 ±16；間距均 153.56 vs 154（−0.29%）；手性 5/5（可辨幅度）→ `scripts/12`、`09_te_pair_closure.md`　★撤回理由：ΛCDM 自身 d(k) 為波浪（σ 10.81），±77 只係其均值四捨五入；見 `26_re20_lcdm_dk.md`／`27_re21_derive_dk_no_go.md` |
| RE2 第 6 對 323 | 🟢 **閉（判為偵測器缺陷）** | ℓ = 2169 有弱極值 \|D\| = 0.0306 μK²（聲學峰之 0.19%），舊 `min_height` 門檻濾走 ⟹ 323 = 跨對合併（正確分段 1996→2169→2319 = 173/150）|
| RE3 B lensing | 🔴 **closed-no-go** | unlensed BB **精確為 0**（全透鏡生成）；峰寬 FWHM ≈ 377 = 8.6×ℓ_sync ⟹ 峰位無階梯語義；舊「44n+r」係除法算式同義反覆（任何整數唯一分解）⟹ **撤回** → `scripts/15`、`12_bb_lensing_nogo.md` |
| RE4 EE 幅度 | 🔴 **closed-no-go** | 幅度先升後跌（argmax k=3）；純阻尼包絡 R² = 0.744 被否；半節點固定中心（ℓ₀ = 968 零參數）R² = 0.9657 但仍餘 1 自由參數 σ = 666.67 ⟹ 無零參數階梯 → `scripts/13`、`10_ee_amplitude_nogo.md` |
| RE5 外部精度 | 🟡 **一致但受限** | Planck 加權擬合 χ²/dof = **1.11**、s = 1.000281 ± 0.00268；SPT-3G χ²/dof = 0.53、s = 1.000802 ⟹ 無系統偏移。⚠ 早前「Planck χ²/dof = 12.98 張力」係**判據錯**（bin 半寬 ≠ 峰位誤差）已撤 → `scripts/16`、`13_external_precision.md` |
| RE7 Δ_chiral 生成式 | 🔴 **closed-no-go** | 族掃 N = 4955（答案數字不入池）、對照 t=1..60 基線：7 個「代數身份」命中百分位 **52–97%** ⟹ 零選擇力；右翼幾何級數 B^{(k−3)/2} 於 k=6 **被否證**（預 8 實 10，+25%）；和律 Σ_{1..6} = 44 之子集命中率 32.3% ⟹ 無選擇力 → `scripts/14`、`11_phase_generating_nogo.md` |

**新增殘留**：RE9（±77 之 |dev| ≤ 16 來源）· RE10（σ = 666.67 之身份）· **RE11（n_int = 8+7(k−1) 之鏈／樹推導 —— 本輪最重要）**· RE12（BB 需 O83 透鏡核）· RE13（k ≥ 5 精度需細 bin 數據）

**本輪對本檔之改動**：append 本節（原文 72 行零改動）。未執行任何 git 命令；未寫本 O 目錄以外任何檔案。

---

## §符號更正 CR8（2026-12-26，append-only）

本文檔（或其所引段落）寫「44 = 2N_d」，與 canonical 裁決相反。`main_problems/p3_cmb_cl/final_result.md` 第 33–35／59 行已明確裁定：

```
N_d = 44（K_Chain 維度）⟹ 2N_d = 88
2π 全圈投影 = 2πR_H/λ_sync = 87.999113 = 88 = 2N_d   ← 兩者係唔同量，原文混淆
ℓ_sync 標籤：「= 2N_d」→ N_d（ℓ_sync = 43.9996；2N_d = 88 係 2π 全圈）
```

**正確寫法：ℓ_sync = 44 = N_d；88 = 2N_d。** 本 O 腳本常數（`Nd = 44`、`N_CH = 88`）本身正確，無需改。原文保留，以本附註為準。詳見 `14_ladder_origin.md` §五。

---

## 第十輪水位（2026-12-30 · append-only；上文 §水位 為 12-26 快照，此節為現行）

| 項 | 值 |
|:--|:--|
| canon `09_canonical_state.py` | **136/136 PASS**（＋AB1–AB4 RE21；＋AD1–AD6 RE22/O83）|
| 獨立重推 `98_independent_verify.py` | **86/86 PASS**（＋CV39：奇模扇區 88 模 / 44 相異）|
| 審計 `10_audit_verify.py` | **28/28 PASS**（CR35：外部殘留碼 A3/A6 入 EXT_TOKENS）|
| 全鏈 `11_chain_rerun.py` | **30 支 ×2 跑，零漂移** |
| register（`status --pid O20`）| 入站 **4 條**（待承接 3 ＋ 1 `[回覆]`）→ 本輪全數裁畢；出向 **1 條** `handoff --target-pid O83` |
| 幽靈 handoff（文檔式 append）| **0 條**（`SESSION_START.md`／`01_problem_record.md` 關鍵詞掃 0 命中）|
| 檔案 | md 34 · scripts 34 · data 33 |

**本輪裁定**（`28_o83_handoff_adjudication.md`）：
- A3′（O83）：**對映確認** —— ℓ_n = 44(n+½) = 22(2n+1)，n = n_int = ⌊k·r⌋+2（六項機核 AD1–AD6 全 PASS）
- A3″（O83）：**裁定 (a) 扇區索引 n 無上限** —— 奇模扇區 88 模、γ_(87−n) = γ_n ⟹ 44 個相異本徵值；n = 50 合法（退化伴 n = 37）
- 更正 O83 之過時註：k=7 已由 ACT DR6 binning_20 觀測（頂點 2225.96 ± 8.66）⟹ 非外推
- 提醒：n_int 之絕對值含 Boltzmann 聲學相位（+2 = c = 2）；環結構量只有步長 L₄ = 7 與半節點 22

---

## 第十一輪水位（2026-12-30 · append-only）

| 項 | 值 |
|:--|:--|
| canon `09` | **141/141 PASS**（＋AC 節 AE1–AE5：RE12）|
| 獨立 `98` | **87/87 PASS**（＋CV40：獨立 A_lens = 0.9620 ± 0.2669）|
| 審計 `10` | **28/28 PASS** |
| 全鏈 `11` | **31 支 ×2 跑，零漂移** |
| 檔案 | md 36 · scripts 35 · data 34 |

**本輪（RE12）**：ACT DR6 binning_20 BB 模板擬合 ⟹ A_lens = **0.9472 ± 0.2618**（vs 1：−0.20σ）、
σ_δ(**≳400 ℓ = 10.5 格**)、χ²/dof 0.86；EE 對照 δ = 0.0 ± 0.5。
⟹ 判詞：RE12 **🟢 O20 側完備**（BB 唔可判 44-格階梯；B 半結構化屬 O83）。CR36：δ 未受約束（掃描邊界）。

**更正（append-only，2026-12-30 第十一輪）**：上表「檔案 | md 36 · scripts 35 · data 34」之 md 數誤寫，實際 **md 35**（`ls *.md | wc -l` 核）；scripts 35、data 34 正確。

---

## 第十二輪水位（2026-12-30 · 全鏈對賬輪 · append-only）

| 項 | 值 |
|:--|:--|
| canon `09` | **145/145 PASS**（＋AD 節 GF1–GF4：四件套 sweep／孤兒／斷鏈／撤回標記）|
| 獨立 `98` | **88/88 PASS**（＋CV41：四件套水位獨立核）|
| 主驗證 `99` | **81/81** ＋ 文檔 30/30 |
| 審計 `10` | **28/28 PASS** |
| 對賬 `35` | **11/11 PASS**（四件套水位／三向對賬／撤回標記）|
| 全鏈 `11` | **36 支 ×2 跑，零漂移** |
| 檔案 | md 36 · scripts 36 · data 35（編號 27 ＋ 快照 8）|

**本輪修好之漂移**：DF1 README canon 76/76、DF2 final_result 94/94、DF3 problem_start 72/72、
DF4 全鏈 31→36 支、DF5 ±77 判詞 3 處補撤回標記、DF6 README 重跑指令。
**register**：incoming 5、待承接 **0**、幽靈 handoff **0**、發還涉 O20 = 0。
**殘留**：O20 未閉殘留 **0**（唯一對外依賴 O83 透鏡核）；新開放問題 XV1（TE 側撤回後無結構預言）／XV2（透鏡核 → O83）／XV3（外部精度受限）。
詳見 `30_full_chain_audit_sweep.md`。
