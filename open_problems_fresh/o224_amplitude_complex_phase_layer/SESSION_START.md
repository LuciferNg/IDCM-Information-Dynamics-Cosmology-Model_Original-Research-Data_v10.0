# SESSION_START — O224 amplitude／複相位層之構造（Complex-Phase / Amplitude Layer）

> **狀態**: 🟢 **本輪裁決已發出（2026-09-30）**｜**更新**: 2026-09-30｜**前置**: O222（保留開放，最終裁決及整合）
> **目標權威來源**: `o222_qm_evaluation_semantics/docs/45_no_go_boundary_charter.md`
> **合約**: `o222-no-go-boundary-charter-v1 / o224-r1-contract-v1`（`data/00_contract.json`，P1–P16 先於任何本輪數字）
> **結果**: `final_result.md`｜**裁決**: `docs/01_phase_layer_verdict.md`｜**審計**: `data/07_audit.json`（12/12 PASS）

---

## 一、接手起點

### 0. 調律者指令（原文，2026-09-30）
> 「把你修正後的目標寫入新開o的指示，這些正是新開o要解決的目標」

### 1. 修正後目標（權威 = O222 no-go 邊界憲章 `docs/45`）
本 o 承接之判決項：****B1 · CHSH 封頂、B2 · 無連續複相位、B6 · 無多體關聯層****
★ 憲章要點：所有邊界皆為「**對凍結協定**」之陳述；精確講法唔係「IDCM 無法解釋量子統計」，而係「**喺此協定下其可觀測關聯係古典（Bell-local），且係構造性**」；其**終局性** = 本 o 之判決對象。

### 2. 本 session 之交付定義（**已全部完成**）
1. 讀 `01_problem_record.md` §二（已確立）與 §三（🔴 判決項）✓
2. **先立合約**（操作空間封死）＋ **先預註冊**（P1–P16 先寫低），才跑數 ✓
3. 逐判決項給 **✅（附顯式構造）** 或 **🔴（附不可能性證明）** —— 唔接受「未明」✓（(a)🔴 (b)🔴 (c)🔴 (d)✅ (e)✅）
4. 每輪：`docs/` 新檔 ＋ `scripts/` ＋ `data/` ＋ `logs/`；四道硬測試全過方可宣稱閉合 ✓（`scripts/07` A5a–A5d）

### 3. 唯讀前置資產
- 凍結機器：`o222.../scripts/12_b5_budget.py`（`load_machine()`）→ 本輪**重實作**於 `scripts/lib2i.py`
- 最近一輪精確值：`o222.../docs/43_r29_rt1_boundary.md`、`docs/45_no_go_boundary_charter.md`

### 4. 交接限制
**禁止**在 O222 或任何其他 O 目錄寫入檔案；跨 O 只可經 register。本輪以 size+mtime 快照雜湊**證明** O222 未被寫入（`scripts/07` A1）。

---

## 二、本輪產物索引（推導時序，append-only）

| # | 產物 | 內容 | 狀態 |
|---|---|---|---|
| 0 | `data/frozen/`（3 件，sha256 記錄）＋ `o222_snapshot.sha256` | 凍結輸入逐字複本；O222 唯讀快照 | ✅ |
| 1 | `scripts/00_contract.py` → `data/00_contract.json` | 合約 ＋ 預註冊（S0–S5、判項 (a)–(e) 定義、P1–P16）；已有結果即拒跑 | ✅ FROZEN |
| 2 | `scripts/lib2i.py` | 精確 Q(√5)／2I／讀出核／`e1_table`（分子/120）／`e2_table`（帳本世界線）／`chsh_max` | ✅ |
| 3 | `scripts/01_relock.py` | 機器重鎖 ＋ P1–P4 ＋ rank ＋ R9 120→60 行為坍縮 | ✅ 15/15 |
| 4 | `scripts/02_phase.py` | (a) 相位層：階譜、完全群、實特徵標、FS = −1（四元數型） | ✅ 11/11 |
| 5 | `scripts/03_tensor.py` | (b) 張量層：交換讀出代數、12 點古典商、乘積封閉、類型二分 | ✅ 6/6 |
| 6 | `scripts/04_multiparty.py` | (c) B6：M1 校準／M2 顯式 LHVM 憑證／M3 無信號／M4 修正註記／M5 n=4／M6 邏輯審計／M7 範圍 | ✅ 8/8 |
| 7 | `scripts/04b_window.py` | (c) 真 E3/E4 精確枚舉器；真 E3 全量 62⁶ 最大 22/15；暴力窗口核對 | ✅ 5/5 |
| 8 | `scripts/05_valueset.py` | (d) 值集量化：15 帶號值／8 大小值、模 8 整除、機制審計、300 抽樣對照 ＋ null、連續對照 | ✅ 9/9 |
| 9 | `scripts/06_escape.py` | (e) F1/F2、F1 決策程序 ＋ 5 物件校準、F2 偽值判決、深度定理、逃生圖成本 | ✅ 8/8 |
| 10 | `scripts/07_audit.py` | 審計：完整性／清單／預測帳／剛性電池／四道硬測試／判決總表／憲章一致性 | ✅ 12/12 |
| 11 | `docs/01_phase_layer_verdict.md` | 五判項裁決（含全部精確數） | ✅ |
| 12 | `docs/02_findings_and_deltas.md` | 方法學發現與修正 10 條（含憲章 M6 邏輯發現） | ✅ |
| 13 | `docs/03_escape_map.md` | 逃生圖：後繼協定新增物件之成本規格 ＋ 驗收條件 | ✅ |

---

## 三、核心結論（詳見 `final_result.md` / `docs/01`）

```
(a) 相位擴張   🔴  2I 完全群 ＋ 全實特徵標 ＋ FS(2維) = −1（四元數型）⟹ 凍結庫存無複相位自由度
(b) 張量層     🔴  62 讀出兩兩交換（0/1891）；交換代數於 12 點古典商 ⟹ 無非平凡張量因式
(c) 多體界     🔴  全量 62⁶ 精確最大 |Mermin₃| = 22/15 < 2；n=4（聲明 6 軸池）38/15 < 4
                  ★ 邏輯發現：憲章「無信號 ⟹ 無 GHZ/Mermin 通道」之推論一般不成立，界須枚舉
(d) 值集量化   ✅  1/15 結構必然（60 Z₂ 軌道 ＋ 符號宇稱）⟹ 全部 3844 分子 ≡ 0 (mod 8)
                  300 抽樣泛用軸 300/300 通過；隨機符號 null ~50% 失敗；連續對照 11 值
(e) F1/F2      ✅  F1 決策程序在 5 物件校準集精確分離；F2 判兩個超界值為偽；深度 = 1
```

**四道硬測試**：① 零新參數 ✓ ② MC null（＋窮舉）✓ ③ 樣本外盲測（P9/P13/P14 先寫後跑）✓ ④ 結構剛性（h 洗牌／內自同構重標／泛用軸）✓

---

## 四、唯讀與紀律狀態

- O222 唯讀：size+mtime 快照雜湊於合約時取、審計時重取，**未變**（`scripts/07` A1）✓
- 本輪**未**在其他 O 目錄寫入任何檔案 ✓
- 精確算術：所有判決算術 = `Fraction` ／ Q(√5) 之 `Fraction` 對；numpy 僅作整數/布林加速器（Mermin 最大），**未**出現在任何判決算術中 ✓
- 預註冊與結果之時間序：`data/00_contract.json` 之寫入時間早於所有 `data/0*.json` 產物 ✓

---

## 五、第二輪（殘留攻堅，2026-10-01，append-only）

> 狀態：第一輪四項殘留 → **三項精確閉合、一項誠實收窄並保持 OPEN**；第一輪五判項不變。

| # | 產物 | 內容 | 狀態 |
|---|---|---|---|
| 14 | `scripts/08_residuals.py` | 第二輪殘留：R1 rank-3 構造性上界／R2 `sign_rank = 3` 精確下界／R3 `C1rev` 語義／R4 F1 v2／R5 n=4 範圍 | ✅ 6/6 |
| 15 | `logs/08_residuals.out`＋`data/08_residuals.json` | `RESULT: 6/6 PASS (0 FAIL)`、`exit=0`；`sign_rank={upper:3, lower:3}` | ✅ |
| 16 | `scripts/07_audit.py`（＋`data/07_audit.json`） | 新增 A8（第二輪稽核）、A2 ledger 納入 08 | ✅ **13/13**、totals **68/0** |
| 17 | `docs/04_residuals.md` | 第二輪全文記錄（含方法學新增 12–15 條） | ✅ |

**閉合結果**：
- ① `sign_rank(K) = 3` **EXACT**：上界＝構造性（30/62 軸有 tie；逐軸 perceptron 修正 ＋ ε=1/10；7440 項**零值 0／錯配 0**，無需 tie 約定）；下界＝否證 rank-2（rank-2 ⟹ 12 類環序使 62 個列 +集合皆為弧；窮盡搜索 **362 節點無解**，空間已窮盡）。
  判準已校準：rank-2 生成實例 **200/200** 通過、隨機型 **0/12** 可容。
- ③ F1 **v2**：加「態相干」子句 ⟹ **6/6** 精確分離（含兩種 product state 讀法）；凍結機器非交換讀出對 = **0**。
- ④ `C1rev_num ≡ C1_numᵗ`（3844 項 0 不符）；並證 `C1 ≠ C1ᵗ`（2388 項）。
- ② n = 4：逐 tuple 精確可算，代數界 16 弱於 LHV 界 4，**全局 62⁸ 最大仍未算（OPEN）**——留第三輪（需結構性歸約）。

---

## 六、第三輪（E4/E5 全量與 n = 4 界結構，2026-10-01，append-only）

> 狀態：把多體界推至一般 n 的**層結構**——E4 全量（14.8M）＋ E5 全量（916M）＋ n = 4 三窗口極值 ＋ 無條件全域區間。**第一輪五判項不變**；n = 4 全域極值**未閉合**（誠實標示）。

| # | 產物 | 內容 | 狀態 |
|---|---|---|---|
| 18 | `scripts/09_global_n.py` | R6 E4 全量／R7a 第四方精確分離／R7b raw 窗退化／R7c 三角界否證／R7d 三窗口池內極值／R7f 無條件放鬆憑證／R7e 全域狀態／R9 E3 交叉核對 | ✅ **8/8** |
| 19 | `logs/09_global_n.out`＋`data/09_global_n.json` | `RESULT: 8/8 PASS (0 FAIL)`、`exit=0` | ✅ |
| 20 | `scripts/10_e5.py`＋`logs/10_e5.out`＋`data/10_e5.json` | E5 全 62⁵（916,132,832 項）grid ＋ 全域最大值；n = 5 界比較 | ✅ **2/2** |
| 21 | `scripts/11_determinism.py`＋`logs/11_determinism.out`＋`data/11_determinism.json` | D1/D2 決定性重跑（宣告式時序正規化；決策投影逐位元相同）| ✅ **2/2** |
| 22 | `scripts/07_audit.py`＋`data/07_audit.json` | 新增 A9/A10/A11/A12；ledger 納入 09/10/11（`round_totals = 80 / 0`）| ⚠️ **16/17 PASS、1 FAIL**（A1，見下）|
| 23 | `docs/05_global_n.md` | 第三輪全文（含方法學 16–24、A1/A11 環境發現、產物雜湊）| ✅ |

**核心數字**：

- E4 全 62⁴：off-grid **0 / 14,776,336**；19 個相異值；`max|E4| = 120/120 = 1`（於 (V00,V00,V00,V00)）；**遮罩版本（四軸相異／相異且無對映）仍為 120** ⟹ 三角界不解。
- 三角界：`8·max|E4| = 960/120 = 8 > 4`（LHV 界）⟹ **預註冊希望否證**（記為 finding）。
- raw 窗對 n = 4 **退化**：精確池最大值 = **480/120 = 4.000000 = 界**，argmax 六設定全同 ⟹ 任何合法陳述必須加窗。
- 三合法窗口（池內精確、雙極值）：party **480/120 = 4.0（飽和）**｜eight **320/120 = 8/3 ≈ 2.667**｜eight_anti **224/120 = 28/15 ≈ 1.867** ⟹ 全 ≤ 界，**無違反**。
- 無條件全域憑證（放鬆，全部 62⁴ 外層）：`sup|M4| ≤ 768/120 = 6.4`、`inf ≥ −6.4` ⟹ **全域最大值 ∈ [4.0, 6.4]**（有限區間，未閉合）；支配性／校準（池 640）／一致性三驗 ✓。
- E5 全 62⁵：off-grid **0 / 916,132,832**；`max|E5| = 48/120 = 0.4`；`16·max = 6.4 > 4` ⟹ n = 5 **OPEN**。
- 決定性：09 投影 `86817f4ab30f7f2b…`、10 投影 `0767a3c6b83d30e9…` 重跑前後**完全相同**。

### 六.1 環境發現（第三輪）：並行 session 與 mtime 儀器不足

`07_audit.py` 之 **A1**（預註冊 size+mtime 快照）**如實 FAIL**：O222 快照漂移。完整歸因（A11 **PASS**，以更強儀器成立原結論）：

- 漂移檔 = O222 自身延長版 closeout 審計輸出（`data/32_closeout3_audit.json`、`logs/32_closeout3_audit.out`，mtime 2026-10-01 00:13:38）＋ **另一個並行 session** 的 `o229_mu2_b4_particle_accounting/{SESSION_START,01_problem_record}.md`（00:13:25）＋ 共享 `README.md`（00:13:35）——全在**同一分鐘簇**內。
- 替代證明：① O222 `data/frozen/MANIFEST.json` 之 **350/350** 凍結產物內容雜湊相符（獨立重算）；② 足跡歸因逐檔列出；③ 第三輪原始碼**零目錄外路徑字面量**。
- **儀器修正（下一輪）**：改「滾動讀集快照」（round 開始對讀集取內容 sha256，結束重取），mtime 不再作主判。

### 六.2 紀律

- 本輪只寫入 `o224_amplitude_complex_phase_layer/`；跨 O 只經 `idcm_problem_register` note（register 已 append）。
- 判決算術 = 整數（numpy 僅整數加速器，樣本以精確算術覆核）；零新參數。
- 第一、二輪已閉合記錄（§一–§五、`docs/01–04`）**一字未改**；第三輪修訂（R7b/R7c 由「期望閉合」改記為 finding）發生在本輪**尚未閉合期間**，並在本檔與 `docs/05` §0 明示。

---

## 七、第四輪（2026-10-01）— n = 4 全域精確閉合（路線 (1)）

**目標**：履行第三輪 R7e 記錄的路線 (1) —— 用 R7a 之 `(d,d′)` 精確分離，把 n = 4 Mermin 之全域最大值
化約為 **62⁶ 外層的精確全枚舉**，閉合第三輪遺留之 `[480, 768]/120` 區間。

**方法**：`scripts/12_n4_global.py`（分片模式 + 聚合模式）：每「派對 1 有序對」(a,a′) 為一分片單位
（共 3844 對），片內對 (b,b′) 與 (c,c′) 各 62² 做 max-plus 化約，沿 d 取 max ⟹ 12 分片（約 29 min）。
聚合斷言覆蓋 = 每對恰一次、`outer_tuples = 62⁶ = 56,800,235,584`。
四路獨立驗證：①達成配置之 8 項直接枚舉 ②達成組之全 4-D 枚舉（不經分離）③5 個聲明組別「分離 vs
全枚舉」對打 ④A/R/U/V 分解 vs 第三輪直接索引式（4/4）。

**結果（`docs/06` 全文）**：

| 項 | 值 |
|:--|:--|
| 全域 max M4（62⁸ 精確）| **512/120 = 4.266667 = 64/15** ⟹ 第三輪區間**崩塌為單一數** ✅ |
| 全域 min M4 | −512/120 |
| argmax | (V00, E28, V00, E21, E11, F10, F01, F16) |
| LHV 古典界（256 策略窮舉）| 480/120 = 4 |
| ★ 合法性 | argmax 之四對設定**全部相異** ⟹ 落在**合法（每對內相異）Bell 窗**內；故 合法窗 ⊆ 原始窗 兩者皆達 512 ⟹ **party 窗全域 = 512 恰好**（子集 + 達成者 → 等式夾）|
| ★ 結論 | **凍結機器在合法窗內超越 n = 4 Mermin 不等式，超額 = 32/480 = 6.667%** |
| 第三輪 `eight_anti` 語意 | finding：v3 語意**允許** `(d,d′)` 對極；池內 880/46080 = 1.910% 之 v3 最大值必用對極（見證 six (0,1,2,5,7,3)、(d,d′) = (24,19)、值 128/120，見 `data/12_n4_global.json`）|
| eight / eight_anti 全域 | 🟡 未閉合：界於 [320, 512] / [224, 512]（達成配置非八者相異，不能夾等式）|

**對預註冊之影響**：P9（blind，n = 4 子句曾以「6 軸頂點池」範圍聲明記錄為 confirmed）之 **n = 4 子句
證偽**（n = 3 子句 22/15 < 2 不變）；docs/01 §四 已加 dated cross-reference，(c) 標籤**留待判決層**.

**加值驗證**：`scripts/13_party_window.py`（P1 成員資格、P2 party 約束下全 4-D 重現 512/−512、P3 界
比較、P4 嚴格窗之界、P5 網格）5/5 PASS。

**紀律**：判決算術全整數；numpy 僅整數加速器（每分片對聲明樣本精確覆核）；零新參數；只寫入本 O
目錄；第一、二、三輪已閉合記錄未改（docs/01 只加 dated cross-reference）。

**Close-out 鏈（03:03 完成）**：`11_determinism` **3/3**（D1/D2/**D3 同片重跑**，決策投影逐位元相同
⟹ 分片路徑不受聚合段修訂影響）→ `12 --aggregate` **6/6** → `13_party_window` **5/5** →
`07_audit` **17/18**（唯一 FAIL = A1 環境儀器，A11 PASS）。**ledger 總計 92 claims / 0 FAIL**。
產物雜湊 21 檔存 `scratch/o224_r4.sha256`（`sha256sum -c` 全 OK；全表見 `docs/06` §5.3）。

### 七.1 加值審計（addenda 14/15，遲到通知之核，03:2x）

- **觸發**：遲到通知（`probe_r4.py`）報 v3 `eight_anti` 對極實現 = **392** vs 本輪普查 **880** ⟹ 先核污染：
  `o224_r4.sha256` 21/21 OK、活躍判決進程 0、目錄內無落在探針時窗之檔 ⟹ **零污染**。
- **結論**：392 與 880 **皆為 tie-breaking 慣例之產物**（同一退化最大值）；**規則無關之存在計數 =
  11,318 / 46,080 = 24.5616%**（`scripts/14` Q1/Q2/Q4 PASS、**Q3 如實 FAIL 保留為 finding**；
  `scripts/15` 判別性測試 **4/4 PASS**：T1 逐字重現 880/392、T2 另一算法重現 11,318、T4 混合達成見證）。
- **量化更正**：v3 精度發現之發生率由 **1.91%（census 慣例）** 更正為 **24.56%（存在計數）**（≈ 12.9 倍）。
- **審計**：新增 **A14** ⟹ 現為 **18/19 PASS**（唯一 FAIL 仍 A1）；方法學新增 30–32。

---

## 八、第五輪（2026-10-01）— 五窗全域精確閉合（第三輪兩個界消滅）

**觸發**：用戶「繼續，全部計算精確不優化/簡化」；另問「必須cpu嗎 ?用gpu不行？」（另見 §8.1）。
履行前三輪遺留：嚴格窗全域精確值（原為界 `eight ∈ [320, 512]`、`eight_anti ∈ [224, 512]`）。

### 八.1 引擎選型之實測定案（答「用 GPU 行不行」）

| 引擎 | 每 outer group | 全 62⁸ | 處置 |
|:--|:--|:--|:--|
| `scripts/16` numpy CPU | 21.5 ms／核 | 12 進程 5–7 h | 覆核路徑 |
| `scripts/17` CuPy GPU（GTX 1060 3 GB）| 2.87 ms（穩態）| **11.8 h**（單流）| 精確（G1 全過）但**最慢** ⟹ 第三引擎，不用 |
| `scripts/18` Numba JIT 12 線程 | **1.30 ms** | **5.3 h** | ★ 生產引擎 |

**GPU 可以用（純整數、零 float、已跨引擎核對）但更慢**：負載係「62 軸小歸約 × 62⁴ 網格選取」，
memory/latency-bound、唔食 tensor core，3 GB VRAM 又逼細 chunk。實測 2.87 vs 1.30 ms/group。

### 八.2 結果（`logs/16_aggregate.out`：C1–C9 **9/9 PASS**）

| 窗 | max | min |
|:--|:--|:--|
| `raw_full`（無約束）| **512/120** | −512/120 |
| `party`（每對內相異）| **512/120** | −512/120 |
| `eight`（八者兩兩相異）| **512/120** | −512/120 |
| `anti_v3`（八者相異 ∧ 無對極對）| **512/120** | −512/120 |
| `anti_str`（最嚴：八者相異 ∧ 兩兩非對極）| **512/120** | −512/120 |

- 得勝配置：`eight`／`anti_v3`／`anti_str` max = `[0, 60, 32, 59, 23, 44, 14, 31]`、min = `[0, 60, 32, 59, 23, 44, 29, 12]`；
  `raw_full`／`party` = 第四輪之 `[0, 60, 0, 53, 43, 22, 13, 28]`（min […, 30, 15]）。
- ⟹ **界 `[320, 512]`／`[224, 512]` 塌縮為單一精確數 `512/120 = 4.266667 = 64/15`**；窗鏈全 = 512。
- ★ **超越 LHV 古典界 480/120 = 4 達 32/480 = 6.667%，且在最嚴窗內同樣成立** ⟹ 第四輪「合法窗內超越」
  升級為「**最嚴窗內超越**」；超越**唔係**放寬約束之產物。

### 八.3 為何係「雙錨」閉合（唔靠窮舉之聲稱）

窗 ⊆ raw ⟹ 上界 = 第四輪已獨立閉合之全域 raw max 512（來源與本輪搜索無關）；本輪只需交**一個**見證，
而見證經 **C8 四路獨立驗證**：①直接 8 項 Mermin ②窗成員檢查 ③未因式化四項 ④**該群完整 62⁴ 材化枚舉**
——逐窗逐側全一致（max 512 / min −512）。**窮舉只負責找到見證，界由上界提供。**

### 八.4 驗證鏈與修訂留痕

- **J1**（136 宣告群，JIT vs numpy-化約 vs numpy-全 62⁴）**ALL OK**；**J6**（累加＋存在標記 vs numpy 逐 pair，
  共同受限域 `b,bp < 2`）**ALL OK**；**G1**（GPU vs CPU 兩路）**ALL OK**；聚合器 **C1–C9 9/9**；
  **決定性**：`--merge` 由 8 個 checkpoint npz 重跑，12 分片 `windows` 逐位元相同。
- ★ J1 三路比對**抓出 3 個互相遮蔽之真 bug**（兩路比對會一齊通過）：化約路徑 party/eight 窗誤加對極排除、
  `raw_full` 缺負號、JIT `raw_full` 誤加約束 ⟹ 全部於生產輪**開跑前**修正重驗。
- **同輪實作修訂（僅欄位／管線）**：`16` 之 shard writer `outer_tuples` 定義修正（使總和 = 62⁶）＋ C9 區塊補
  `setup`（原簽名錯，C9 從未以舊碼成功）；`18` 之 merge 同欄位。證據 = 欄位級比對「windows 全等，僅
  `outer_tuples` 變」，總和 = **56,800,235,584 = 62⁶** ✓。
- **儀器**：聚合器 glob `16_shard_*of*.json` 誤收早期 1-pair smoke（`16_shard_01of3844.json`，03:35）為第 13 片；
  處置 = **移入 `data/smoke/` 保留（不刪）**。首版 J6（參考迴圈枚舉全 62² 域 ≡ 要慢引擎跑完 62⁴）6.5 min 後
  由操作員 SIGTERM（exit 143），log 已標 `SUPERSEDED` 並在檔頭寫「void / do not cite」。
- **紀律**：判決算術全整數（無 float／fastmath）；零新參數；只寫入本 O 目錄；第一至四輪已閉合記錄**一字未改**
  （`16`／`18` 之修訂僅及驗證管線與欄位，判定值零改動，且生產輪前之修正後兩支檢查已重跑 ALL OK）。

### 八.5 引擎成本表更正（同日 10:1x；實測取代推算）

§8.1 之表兩處更正，依登錄檔量測（`scratch/measure_engines.py` → `logs/18_engine_measure.out`）：

- **numpy CPU = 14.3–15.0 ms／group／核**（原記「21.5」係各段 profiling 相加之**推算**）⟹ 12 進程 ≈
  **5.0 h**，與 **JIT 1.280 ms／group（12 線程）⟹ 5.3 h** **實質等效**（每核 14.5 vs 15.4 ms；JIT 之優勢在
  **運維性**：單進程用盡 12 核、內建 range checkpoint、同一 artefact schema —— 唔係大幅提速）。
- **GPU = 2.84–2.90 ms／group**（chunk 64 與 128 **同速**）⟹ **撤回「3 GB VRAM 逼細 chunk」之歸因**；
  顯卡確實係 GTX 1060 **3 GB**（`nvidia-smi` = 3072 MiB ✓），但 VRAM 唔係瓶頸。可支持之歸因 = 小軸歸約、
  每 chunk 多次 kernel launch、算術強度低（未再深入 profile）。GPU 慢 **2.2×**。

**對判定值影響：零**（五窗極值、覆蓋、得勝配置與成本表無關）。首跑之 VRAM 行印錯檔已保留為
`logs/18_engine_measure_firstrun_vram_mislabel.out`（加註「無被引用」）。


---

## 九、2026-12-28 收尾輪（append-only）：register 入站裁定 ＋ 四件套補建 ＋ 文檔漂移審計（裁決輪，零新數值推導）

**入站（register，pid=O224，5 條 handed_off）**：O222×3 已回應（2026-09-30）；**O227**（2026-10-02T04:50:01）
與 **O220**（2026-10-02T20:14:52）懸空至今 ⟹ 本輪以 `handoff` 回執清零（ref = `docs/08_handoff_adjudication_20261228.md`）。
幽靈 handoff 掃描（`SESSION_START.md`＋`01_problem_record.md` 關鍵詞）＝ **0 條**。

**裁定**（詳 `docs/08`）：
- **O220 §H2**（(c) 語意層）：n=3 維持 🔴（22/15<2）；n=4「靜態 LHV 界 480/120 被超越」為真（512/120，五窗一致），
  但**非**非古典共享結構 —— M₄ 原係**序貫** correlator（`E4` 含 `s←s·h` 設定依賴更新）非 Bell scenario，
  480 之界不適用；(a)🔴(b)🔴 ⟹ 無相位、無張量因子。**⟹ (c) 🔴 → 🟡 partial**；新殘留 **`SQ1`**。
- **O227 3c 預言**：sign-blind 上限 `log₂60 = 5.906891` **一致**（本 O 60 軌道、類大小 2）；「若引入
  sign-sensitive 複相位層 ⟹ log₂120」在凍結庫存**前提不成立**（(a)🔴，須開門 (C)）⟹ 不可測；
  反事實下 log₂120 為計數恆等。**無矛盾**。

**審計（2026-12-28 重跑）**：`07_audit` **19/21 PASS**（FAIL = A1／A11 環境儀器）；`chain_audit` **CHAIN COMPLETE（0 failed）**；
`16_r5_manifest.sha256` 全 OK；新增 `scripts/19_doc_drift_audit.py` → **C1–C5（854 token、0 不可溯；95 引用 0 未解析）**。

**修正（append-only）**：`docs/04` 1212 → **1200**（ties）；`docs/07` ①MANIFEST.json 屬 O222 非本 O frozen
②`logs/17_check_g1.out` 補跑生成（exit 0，G1 ALL OK）。`docs/05` 之「\|E4\|=120 出現 9,450 次」本輪以
`build_e4` 重算確認 = 9450 ✓。

**四件套**：`problem_start.md`（新建）· `README.md`（新建）· 本檔 §九 · `final_result.md` §六；`01_problem_record.md` §十三。
狀態：🟡 partial（(a)🔴 (b)🔴 (c)🟡 (d)✅ (e)✅）；register 待承接 **0**。


---

## 十、2026-12-28 第六輪（append-only）：SQ1 序貫界（`docs/09`；腳本 `20_sq1_sequential_bound.py`）

**SQ1 問**：序貫模型族（同樣 causal order、響應可依賴較早設定之確定性 λ-模型）之正確古典界？

| # | 族 | 結果 |
|:-:|:--|:--|
| S1 | C0 static LHV（256 策略）| **480/120 = 4**（重算 ✓）|
| S2 | C_seq（記憶不限之序貫確定性）| **960/120 = 8 = 代數最大**（見證：r1=r2=r3=+1，r4 = +1 於 (0000)/(1111)，其餘 −1）；上界 8 項 × \|E4\| ≤ 1 |
| S3 | C_mem(m) 門檻 | **m\* = 2**（m=1 UNSAT、m=2 SAT；z3 5.0.0；見證獨立重算 M4 = 8 ✓）|
| S4 | C_2I（凍結 120 態群記憶、均勻 s、任意響應表）| K 基線 512/120 ✓ → 座標上升 **744/120 = 6.2**（argmax 軸；first8 軸 652/120）；**下界 only** |

**解讀**：序貫界 = 8（vacuous）⟹ 512/120 唔係違反；只需 1 bit 記憶（2 態）已飽和 ⟹ 超越靜態界純屬
「響應可依賴前面設定」之效應；K 非其自身記憶結構之最優（744 > 512）。
**判詞**：**(c) 🟡 → 🔴**（無多體非古典關聯；`docs/01` §九 第四筆 cross-ref）。**新殘留 SQ2**（C_2I 精確 max）。


---

## 十一、2026-12-28 第七輪（append-only）：SQ2 — C_2I 精確 max（`docs/10`；`21_sq2_c2i_exact.py`）

**化約**：±1 變數取 GF(2) 對數 ⟹ 「8 項全等於 coef」⟺ 960 條 GF(2) 線性方程（8×120；未知 960）⟹
SAT ⟺ M4 = 8 = 代數最大（整數 bitset 高斯消元，精確）。

| 項 | 結果 |
|:--|:--|
| T1 凍結軸 `argmax` | **UNSAT**（8 不可達）|
| T1 凍結軸 `first8` | **UNSAT** |
| T3 隨機軸 20 個 | **1/20 SAT** → 軸 **`[28,17,29,45,12,14,44,9]`** 見證 M4 = **960/120 = 8**（per-term ±120 ✓）|
| T4 ILS 固定軸下界 | argmax **784/120 = 6.5333**；first8 **744/120 = 6.2** |

**SQ2 答**：類界（軸可選）= **8（代數最大）** ⟹ ✅ 閉合；固定軸組 8 不可達（GF(2) UNSAT）⟹ **新殘留 SQ3**
（argmax：784/120 ≤ max < 8）。判詞不變：(a)🔴 (b)🔴 (c)🔴 (d)✅ (e)✅。


---

## 十二、2026-12-28 第八輪（append-only）：SQ3 — 固定軸組精確 max（`docs/11`；`22_sq3_fixed_axis_search.py`）

**化約**：`K(x) = wt(Ax+c)`（960 方程）、`M4_num = 960 − 2K`；rank(A)=**599**（兩個軸組）⟹ 餘維 361
⟹ SQ3 = coset-leader（syndrome decoding）。

| 項 | 結果 |
|:--|:--|
| U1 | rank 599／codim 361（argmax、first8 同）|
| U2 | 貪心＋ILS：**K = 80 ⟹ M4 = 800/120 = 20/3 = 6.666667**（兩軸組）；per-term 違反 argmax `[7,11,18,8,5,15,10,6]` |
| U3 | z3 PbLe：T=88/80/70 各 120 s 皆 unknown ⟹ 唔可行 |
| U4 | sy ndrome MITM wt≤4 無 ⟹ **K\* ≥ 5 ⟹ M4 ≤ 950/120** |
| 界 | **800/120 = 6.6667 ≤ max < 950/120 = 7.9167**（K*∈[5,80]）|

**SQ3 仍開放**（80 極可能 = K*，未證）。判詞不變：(a)🔴 (b)🔴 (c)🔴 (d)✅ (e)✅。


---

## 十三、2026-12-28 第八輪續（append-only）：SQ3 CP-SAT 雙界（`docs/12`；`23_sq3_cpsat.py`）

OR-tools CP-SAT：960 BoolVar ＋ 960 violation，`AddBoolXOr` 編碼，`Minimize(sum v)`，hint = K=80 見證。

| wall | obj | dual bound |
|--:|--:|--:|
| 300 s | 80 | 23 |
| 420 s | 80 | 23 |
| 540 s | 80 | **26** |

⟹ **K\* ∈ [26, 80]** ⟹ **M₄ ∈ [800/120, 908/120] = [6.6667, 7.5667]**（docs/11 之前為 [5,80]）。
判詞不變：(a)🔴 (b)🔴 (c)🔴 (d)✅ (e)✅；SQ3 🟡 仍開放。


---

## 十四、2026-12-28 SQ3 續（二）：判決查詢（`docs/13`；`24_sq3_cpsat_decision.py`）

判決式 CP-SAT（同 docs/12 編碼 ＋ `sum(v) ≤ T`）：`--bound 79 --time 540` → **UNKNOWN**。
背景長跑 3000 s（`proc_d2e3505f5e92`，logs/24_sq3_decision_T79_long.out）已啟動：
INFEASIBLE ⟹ K\*=80 ⟹ SQ3 閉合；FEASIBLE ⟹ 新見證 K≤79。K\*∈[26,80] 不變。


---

## 十五、2026-12-28 入站檢查（append-only）：register 推送至 O224 之發還／回執

`register.py status --pid O224`：**incoming 6、待承接 0**（5 條 handed_off 已回應；1 條 O222 handoff_receipt
2026-12-28T04:51:31 收悉）。近 14 日無新 handed_off 入站、無待承發還。
**處置**：O222 之 04:51 回執係接納 docs/08 之 (c)🟡 partial 並更新憲章 §7；但 SQ1（docs/09）後 (c) 已回 **🔴** ⟹
已發 handoff O224→O222（ref docs/01）：告知 (c)🔴、SQ1 閉（=8）、SQ2（類界 8）、SQ3（800/120 ≤ max ≤ 908/120）、
並請對賬憲章 §7（SQ1 已閉；B2 之離散值集子項=(d)✅）。無跨主題寫檔。


---

## 十六、2026-12-28 16:17 SQ3 長跑結果（append-only）

`24_sq3_cpsat_decision.py --bound 79 --time 3000` → **UNKNOWN**（wall 3000.5 s）。K*∈[26,80] 不變；SQ3 🟡 仍開放。
`s/data/24_sq3_decision.json` 已更新（time_limit_s 3000、wall_s 3000.5）。O222 R53 回執（15:40:53）收悉：(c)🔴 已對賬、
§7 更新、B2 收口 negative ⟹ 入站 7、待承接 0。


---

## 十七、2026-12-28 SQ3 續（三）：gauge 化約（`docs/14`；`25_sq3_gauge_reduction.py`）

GF(2) 消元：rank 599、nullity 361、120 條 `0=1`；`ker(A) → GF(2)^F` 同構 ⟹ 每個 x 有唯一 `x*_F=0` 代表，
`K` 不變 ⟹ min K = min over 599 變數系統（支撐 ≤4：`{1:121,2:361,3:359,4:119}`）。
奇偶引理：`A^T·1 = 0`、Σc=720≡0 ⟹ **K 恆偶**。
CP-SAT 599 變數 60 s：objective 80、**dual bound 65** ⟹ **K\* ∈ [65,80]**、M₄ ∈ [800/120, 830/120]（之前 26）。
1800 s 長跑背景中（logs/25_sq3_gauge_reduction_1800.out）。


---

## 十八、2026-12-28 晚 SQ3 gauge 化約長跑（append-only）

`25 --time 1800` → FEASIBLE、obj 80、**bound 70** ⟹ **K\* ∈ [70,80]**、M₄ ∈ [800/120, 820/120]。
因子圖單一連通分量、每變數 degree 4、min-fill treewidth ≤ 34；z3 300 s unknown。


---

## 十九、2026-12-28 晚 鬆弛檢查（append-only）

`26_sq3_lp_bound.py`：parity-polytope LP 最優值 **1.5**（12924 行，0.1 s）⟹ 鬆弛近乎無效；
CP-SAT 之 bound 65／70 係 SAT 式推理（唔係 LP/cut）。3600 s 長跑背景中。


---

## 二十、2026-12-28 晚 SQ3 3600 s 長跑（append-only）

`25 --time 3600 --workers 12` → FEASIBLE、obj 80、**bound 71** ⟹ K\* ∈ [71,80]、M₄ ∈ [800/120, 818/120]。
SAT 探針（Cadical195 + totalizer）T=79 背景跑。


---

## 二十一、2026-12-28 晚 SAT 探針結果（append-only）

`27 --bound 79`（Cadical195，6462 parity clauses ＋ totalizer → 476319 clauses）→ timeout 420，無決（exit 124）。
`--bound 80` 200 s 內亦搵唔到見證；`--enc seqcounter` 背景試中。


---

## 二十二、2026-12-28 晚 SAT／CMS 探針收尾（append-only）

`27 --bound 79 --enc seqcounter`（146462 clauses）→ timeout 480 無決；`28 --bound 80`（CMS，XOR native）→ timeout 150 無決。
⟹ 純 SAT 與 XOR-native 都唔掂；K\*∈[71,80] 不變。


---

## 二十三、2026-12-28 晚 由結論反推證書檢查（append-only）

`29`：ker(A^T) obstruction 120 條、min wt 14、不交 packing = 7（K ≥ 7）⟹ 對偶證書弱（LP 1.5、packing 7）。


---

## 二十四、2026-12-28 晚 SQ3 長期 daemon（append-only）

`scripts/30_sq3_daemon.py` ＋ systemd user service `o224-sq3.service`（enabled、Restart=always、`--chunk 1209600 --workers 10`）；
checkpoint `data/30_sq3_daemon_checkpoint.json`（bound 71 seeded）；開機自啟：Startup\wsl-start.vbs → systemd。
cron `e36152fbb3a2` 2027-02-28 10:00 檢查。

- 2026-12-28 22:30：`o224-sq3.service` workers 10 → **5**（已 reload/restart，log 顯示 workers=5）。


---

## 二十五、2026-12-28 深夜 收尾（append-only）

`31_sq3_z3_probe.py`（z3 正式化）→ unknown 300.0 s；`16_r5_manifest.sha256` 之 `scripts/README.md` 條目 re-baseline（sha256sum -c 全 OK）；
`07_audit` **19/21**（A1/A11 環境；A15/A16 復綠）。


---

## 二十六、2026-12-28 round 16–17：E5 更正 ＋ n = 5 攻擊（append-only）

- 更正：`10_e5.py` E5 loop 對 d、e 各多推一步 `h`（probe 空洞）；改正 → 2/2 PASS；`max|E5|` 仍 48/120、argmax 改 `(V00,V00,V01,V02,V00)`；`11_determinism` 3/3 PASS。
- `32_e5_global_attack.py` 5/5：分離恆等 12/12；池 k=3 272、k=4 336；heuristic 560/120；exact 一致。
- `33_e5_deep_search.py` 3/3：深搜 640/120；2-flip 局部最優。
- ⟹ `max|M5| ∈ [640, 768]/120`（未閉合）。docs/15。


---

## 二十七、2026-12-29 round 18：E5 續推（append-only）

`34_e5_search_round18.py` 4/4 PASS：池 k=5 → 384/120；長搜 357,832 restarts ＋ 290,164 kicks → 仍 640/120；3-flip 局部最優。界不變 [640, 768]/120。docs/15 §6。


---

## 二十八、2026-12-29 round 19：E5 精確 5-塊極大化（append-only）

`35_e5_block5_exact.py` 4/4 PASS：固定 primed 全枚舉 unprimed 62^5 → max 640/120；對稱 → 640/120；無改進、0 迭代。5-block 局部最優。docs/15 §7。


---

## 二十九、2026-12-29 round 20：E5 4-flip 精確 ＋ 池 k=6（append-only）

`36_e5_round20.py` 3/3 PASS：池 k=6 → 400/120；4-flip 全 210 子集 × 62⁴ 精確枚舉 → 無改進（1931 s）；界不變 [640, 768]/120。docs/15 §8。


---

## 三十、2026-12-30 round 21：E5 外層 8 維 ＋ 精確內層（append-only）

`37_e5_outer_exact_inner.py` 4/4 PASS：分離恆等 24/24；102,912 outer restarts（900 s）→ 640/120；外層局部最優。界不變 [640, 768]/120。docs/15 §9。


---

## 三十一、2026-12-30 round 22：E5 外層 2-塊／3-塊精確（append-only）

`38_e5_outer_block23.py` 3/3 PASS：2-塊（28×62²）→ 640、ties 28；3-塊（56×62³ = 13,346,368）→ 640、ties 56；無改進。界不變 [640, 768]/120。docs/15 §10。


---

## 三十二、2026-12-30 round 23：對稱被 tie rule 破壞（append-only）

`39_symmetry_tiebreak.py` 5/5 PASS：2I 軸作用 60 相異置換；tie 1,200/7,440；等變 mismatch 72,000/892,800（只有 10/120 g 有精確 τ）；最佳 tuple 之 120 個影像 count640 = 4/120、min 0 ⟹ 無對稱可用。docs/15 §11。


---

## 三十三、2026-12-30 round 24：vertex-outer 池 ＋ 飽和計數 ＋ 640 剖面（append-only）

`40_e5_round24.py` 4/4 PASS：Y1 vertex-outer 8 軸池 16,777,216 → 528/120；Y2 飽和 S 可達 16/16 但該點 |M5| = 192（符號相消）⟹ 768 之障礙係符號對齊非飽和；Y3 640 = F 304 + G 336；docs/15 §12。


---

## 三十四、2026-12-30 round 25：外層 SA ＋ 飽和集搜索（append-only）

`41_e5_round25.py` 2/3 PASS（1 FAIL 照錄）：Z1 外層 SA 88,102,000 提案 → 608/120；Z2 飽和集 S=16 max |M5| = 384；Z3 FAIL = heuristic 未及 640（非反證）。docs/15 §13。


---

## 三十五、2026-12-30 round 26：deficit 引理 ＋ d ≤ 7 區域（append-only）

`42_e5_round26.py` 4/4 PASS：AA1 deficit 引理（200k 樣本 max(M+16d)=768）；AA2 640 點 d=8 且 |M5|=Σ|E5|=640（完全對齊）；AA3 d≤7 區域 257,612 步×2,000 鏈 → max |M5|=432。⟹ >640 必須 d≤7。docs/15 §14。


---

## 三十六、2026-12-30 round 27：對齊飽和計數 A(x)、S48 碰撞統計（append-only）

`43_e5_round27.py` 4/4 PASS：AD1 S48 total 18,551,774、all-distinct 15,999,562（86.24%）；AD2 對齊飽和 A max = 12/16；AD3 signed deficit 恆等 ✓；AD4 640 D=8 ✓。docs/15 §15。


---

## 三十七、2026-12-30 round 28：碰撞假說否證、無碰撞上限（append-only）

`44_e5_round28.py` 4/4 PASS：AE4 640 tuple distinct 9/10；AE1 無碰撞 |M5| 上限 592；AE2 無碰撞 d=0（全 16 飽和、10 個全相異）⟹ 碰撞假說否證；AE3 d≤7 座標上升 560,d=13。docs/15 §16。


---

## 三十八、2026-12-31 round 29：6-塊精確枚舉 62⁶（append-only）

`45_e5_block6_exact.py`（6 shards）2/2 PASS：固定 (d,d′,e,e′) → 全 62⁶ = 56,800,235,584 → max **640**（argmax = incumbent）；docs/15 §17。
