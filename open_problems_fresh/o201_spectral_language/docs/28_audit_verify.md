# O201/28 — Audit-verify（全 O 審計）

> 執行: `/usr/bin/python3 audit/run_all.py` · 2026-11-02
> 範圍: 26 支 script（方程）· 27 份 docs（內容）· data/ 26 JSON · final_result / SESSION_START / README

## 〇、四數（權威）

```
L1    26/26   每支 script 跑兩次, stdout byte-identical, rc=0/0
L2    76/76   獨立重算 (零 import scripts、零讀 docs; 只由 γ_n 定義 + 已註冊錨)
L3    76/76   doc 宣稱↔L1 計數 + 關鍵數字對賬 + 跨檔一致性
A1    43/43   stale 值掃描 + 反向鏈 (script↔doc 一對一) + 全鏈計數
audit 221/221  FAIL 0 · WARN 0
```

執行時間 2m54s（L1 佔 2m）；exit 0。

## 一、★ 真缺陷（8 項，已修；原文保留）

| # | 位置 | 缺陷 | 處置 |
|:-:|:--|:--|:--|
| 1 | docs/10 頭部 | 自檢 **42/42**，現行 scripts/09 = **44/44**（S4 μ² 約定修正 +2 checks）| 頭部加「★ 見文末更正」＋文末更正段 |
| 2 | docs/11 頭部 | **36/36** → 現行 **38/38** | 同上 |
| 3 | docs/21 頭部 | **8/8** → 現行 **12/12**（scripts/20 擴充）| 同上 |
| 4 | docs/22 頭部 | **10/10** → 現行 **9/9**（v2 群論 check 合併）| 同上 |
| 5 | SESSION_START | **節號重複**：兩個 §十一（Session 6 / Session 7）、兩個 §十二（獨立審計 / Session 8）| Session 7–10 重編為 §十三–§十六，加「原誤編」註 |
| 6 | final_result 頭 | `Scripts (23 個)` 實際 26 | 改 26 |
| 7 | final_result 頭 | `文檔 (26 份)` 實際 27（後加 docs/27）| 改 27（本文件加入後 → 28）|
| 8 | 6 份推導 doc（13–16, 19, 22）| 缺「零新常數」明示聲明 | 頭部補一行 |

另 2 項標註（非缺陷）：
- docs/25 頭部「42× 缺口」未標非結構 → 加「★ 42× 非結構，見 §六」。
- K(0) = 21 用 **n = 1..21**（排除零模 n=0）；若含零模則 22。script 16 與 docs/17 已寫明
  「n=1..21」，但**排除零模之理由未成文** → 本審計列為 coverage note（見 §三）。

## 二、各層方法（可重現）

**L1**：對 `scripts/[0-9][0-9]_*.py` 逐支跑兩次（timeout 600s），比較 stdout bytes
＋ rc。任何不同即 FAIL。26/26 位元相同 ⇒ 全部 deterministic（含 58-check 審計腳本）。

**L2**：`audit/l2_independent.py` — **零 import** scripts、**零讀** docs。只由
`γ_n = 4sin²(πn/88)` 與已註冊錨（δ = −1.6396465838e-4、h = 0.67407、Planck ω_b/ω_c）
重算 76 個量，逐鍵對 data/*.json（容差 rel 1e-12，精確恆等式 1e-40）：
- 譜恆等式：γ₁/γ₂₂/γ₄₄、Σγ = 90、Σ_odd = 44、Σ_even = 46、配對律、半譜加權
- 新閉式：ZP = (cot+1)/2、ZB = sin(π/88)+sin(π/44)、Δ = (cot−56)/2、Δ 分解（殘差 1.9e-12）
- 結構：κ 閘門 = 3、60 = 44+16、60 = 41Σγ/⟨W⟩²、123 = 3×41、16/3、Φ(352) = 160
- 殘餘族：r44/r33/r25、N = {70,92,118}、ℓ_Nyq、b_req dev、K(0)
- 數域：deg Q(ζ176) = 80 / 40 / 20、e vs φ⁻²、μ_logN、F(γ) 264.082129232580

**L3**：`audit/l3_doc_claims.py` — 19 份 doc 嘅 PASS 計數逐份對 L1 總計；7 份無計數嘅
doc 檢查 script 引用；28 條關鍵數字 presence；3 條數值 parse 對 data；跨檔：508/508、
26 scripts、28 docs、data 26、README 列、SESSION_START 節號、problem_record S10。

**A1**：`audit/a1_stale_claims.py` — 6 組已被取代值（δ/2、1/45、6.5、78/12、1/(2·60)、
42×）逐個 occurrence 要求 ±260 字內有更正語；反向鏈每 script 恰由一份 doc 認領；
零新常數紀律（推導類 02–22 必須明示，23/24/27 審計/裁定類豁免）。

## 三、Coverage 邊界（明示）

1. **L2 唔覆蓋** 需要外部原始檔嘅量（O62 κ 張量 → F(γ)；Planck 譜）。F(γ) 只核對
   data/08 已記錄嘅獨立重算值（264.082129232580245），非本輪重跑 36³ 張量。
2. **L3 係抽樣對賬**：每份 doc 2–6 條關鍵宣稱，非逐字全覆蓋；統計性文字（「大量」「主要」）不檢。
3. **A1 stale 窗 = ±260 字**：更正語若距原文超過此窗會被誤報為 stale（本輪 1 次，已手核）。
4. **K(0) 約定**：n ≥ 1（排除零模）。docs/17 與 script 16 一致寫 n=1..21；理由（零模 = 凝聚
   方向、非傳播模）**未成文** — 建議後續在 docs/17 補一句，屬 🟡 文檔完備性，不影響數值。
5. **L1 只檢 stdout**：stderr 若有 warning 不會被抓（本輪全 0 行 stderr 除 mpmath 無關輸出）。
6. **R5 已於 S11 解除**：F(γ) 由原始 36³ κ 張量三路重算（docs/33）；本節 §三.1 之「未重跑」只描述
   S10 當時狀態，現行覆蓋見 §七。

## 四、全鏈一致性（register）

```
register.py check → HARD DRIFT: 0 · CROSS-VER-BACKPUSH: 0
O201 狀態: closed / closed
outgoing handoff: O163 ×3 (docs/24, 25, 27) · O116 · O215 · O214 · O39 · O203 · O168
```

## 五、結論

- 26 支 script 方程全部 deterministic，76 個關鍵量由零獨立重算一致，75 條 doc 宣稱對賬一致，
  15 組已被取代值全部有更正語境。
- 8 項缺陷全部屬**記錄層**（計數 stale / 節號撞 / header 未更新 / 紀律聲明缺失），
  **冇一項係推導或數值錯誤**。
- 本 O 狀態：**閉合、剩餘 🔴 = 0、audit 221/221**。
## 七、S11 追加審計（2026-11-02，R1–R6 攻堅後）

```
L1    32/32   每支 script 兩跑 stdout byte-identical，rc = 0/0（新增 27–32）
L2    76/76   獨立重算（覆蓋不變；R5 令 F(γ) 由「只核註冊值」升為「三路重建」）
L3    83/83   doc 宣稱 ↔ L1（新增 6 份 doc：29–34）
A1    49/49   stale 值 / script↔doc 反向鏈 / 全鏈計數（scripts 32、docs 34）
audit 240/240  FAIL 0 · WARN 0      exit 0
```

旁證：32 scripts 內部 **594/594** check（S10 之 508 ＋ S11 新增 86）；docs 34；data 32 JSON；
register `HARD DRIFT 0` · `CROSS-VER-BACKPUSH 0`。

### 本輪記錄層變動

| 項 | 內容 |
|:--|:--|
| 新增 scripts | 27–32（R1/R4/R3/R5/R2/R6），全部 exit 0、兩跑位元相同 |
| 新增 docs | 29–34（每項一 doc）|
| 更新計數 | scripts 26→32、內部 508→594、docs 28→34、data 26→32 |
| L3 覆蓋 | PAIRS 由 19 對增至 25 對；docs 編號連續性檢 01..34；SESSION_START §十九 檢 |
| A1 覆蓋 | stale 掃描窗不變（±260 字）；反向鏈 32/32；README 32 scripts 594/594 |
| 語義修正 | C1 headline（86.6% → 65.4% [46.2, 80.6]）；`N = 60` 唔升格；`N_gen` 恆等式 |

### 判定

- 方程層：32 支 script 全 deterministic；新增 86 check 全 PASS（0 FAIL）。
- 文件層：34 份 doc 全對賬；反向鏈無孤兒；stale 掃描 0 命中。
- 結論層：R1/R4/R5/R6 ✅、R3 🔒（負面）、R2 ✅內部＋🟡外部；剩餘 🔴 = 0。
## 八、S12 追加審計（2026-12-31，handoff 處理後）

```
L1    33/33   每支 script 兩跑 stdout byte-identical，rc = 0/0（新增 33）
L2    76/76   獨立重算（不變）
L3    84/84   doc 宣稱 ↔ L1（新增 1 對：docs/35 ↔ scripts/33）
A1    50/50   stale / 反向鏈 / 全鏈計數（scripts 33、docs 36）
audit 243/243  FAIL 0 · WARN 0      exit 0
```

旁證：33 scripts 內部 **613/613**；docs 36；data 33 JSON。
`register check`：O201 命中 **0**；全局 HARD DRIFT 20 / REF-MISSING 17 全屬其他 pid（M4/O140/O142 等），與本 O 無關。

### 本輪記錄層變動

| 項 | 內容 |
|:--|:--|
| 新增 script | 33（OB7 回覆：P_obs 與 Z₂-奇耦合）19/19 |
| 新增 docs | 35（OB7）、36（P1 + O163）|
| 計數 | scripts 32→33、內部 594→613、docs 34→36、data 32→33 |
| register | 3 條 `handoff_receipt`（O203 / P1 / O163）；待承接 2→0 |
| stale 掃描 | docs/35 之 `1/45` 兩處加明「= C_energy，非 Ω_b h²」後通過 |