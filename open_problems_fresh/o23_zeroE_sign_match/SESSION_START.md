# SESSION_START — O23 ΔE=0 符號匹配率

> **開始**: 2026-08-17
> **來源**: O3 衍生問題 O3-3

## 任務

檢驗 ΔE=0 節點符號匹配率 75% (9/12) vs 非 ΔE=0 58% (28/48) 有冇統計意義。

## 交接點 (從 O3)

- ΔE=0 節點: {10,12,19,22,23,25,28,32,37,40,45,46}
- 匹配率: 75% vs 58%, 整體 61.7%
- 混淆因素: ΔE=0 溫度細 (mean|T|=19.05), 容易 flip
- 已有: node_temps.txt + 著色

## 第一步

Fisher exact 2×2 + |T| 分層

---

## 現況（2026-12-26 第二輪：殘留攻堅後）

**狀態**：🟢 已閉合（register: `closed` / verdict `closed`）

**判詞一句**：ΔE=0 符號匹配率 75% vs 58% **無統計顯著差異**（Fisher two-sided p=0.340；
bootstrap P(≥75%)=0.236）；三地圖一致 75.0% ⟹ 非 artifact；
且 coloring = BFS parity 屬**上游 O3 §5 已閉合結果** ⟹ 匹配率測嘅係圖論標籤與溫度之巧合程度。

**第一輪（2026-12-26 上午）工作**：
1. 補齊格式缺口：`problem_start.md`、`README.md`、推導文檔 `03`–`06`、審計文檔 `07`、`logs/`
2. `results/` → `data/`（既有 2 份 JSON 零數值漂移）
3. 腳本改名 `99b/99c/99d` → `97_verify_extraction/98_verify_nilc_diff/99_final_crosscheck`
4. 新增 `98_doc_audit.py`、`99_flat_audit.py`
5. 五項更正（C1–C5）：全部**判詞零變動**
6. 全鏈重跑：`99_verify_all` 13/13、`99_final_crosscheck` 41/41，全 rc=0

**第二輪（2026-12-26 下午 殘留攻堅）工作**：
1. **CK1** 留一法（`08`）→ ✅ 閉合：|Δρ| 中位 **0.014234** < 0.02；LOO Fisher 顯著 **0/60**（三圖）
2. **QA2** 三重置換虛無 ＋ max-z FWER（`09`）→ 🟡 邊界：**0.091799／0.053695／0.150785**（全 > 0.05）
3. **SA1** 功效再核（`10`）→ 🔴 **降 🟡**：Fisher 2×2 功效 **0.1075** vs 連續 **0.5692**，「永久」撤回
4. **C6** 座標捨入溯源（`96`）：9/60 節點換 pixel，max ΔT 0.438797 μK，**符號不變**
5. **後驗假設否證**：低 |T| 易 match（AUC 0.540541，方向相反，p=0.70）
6. 五項新更正 C6–C10
7. **SA4 閉合（C11）**：`95_verify_node_set_120.py` 證唯一 120 點集係**邊中點環**、無 hop parity ⟹ 功效鎖死 n=60、ρ ≤ 0.5692（原列 🟡 新開，錯誤樂觀已撤回）
8. 審計：`99_verify_all` **13/13**、`99_final_crosscheck` **44/44**、`98_doc_audit` **65/65**、`99_flat_audit` **28/28** ＋ `--rerun` 決定性

**殘留現狀**：CK1 ✅ 閉合；QA2 🟡 閉合改邊界；SA1／QA3 🔴→🟡；SA2／SA3 由 C8 統一解釋；
XM1 🟡 已量化；**XM3 ✅ 閉合（O21 QA6 結案）**；**SA4 🔴 已閉合**；

**入站回執處理（2026-12-27T06:26:09，O21 → O23 `handoff_receipt`，回執類 ⟹ 待承接 0）**：
O21 以 WMAP 9yr ILC（**非 Planck**，SHA-256 逐位核）4.17° 重驗 node 9 — **5/5 PASS**
（rank 3/60 逐位相同、r(60)=0.9860、|ΔT9|=7.019 μK=0.153σ₆₀）⟹ Planck 共同系統誤差排除。
**本 O 已獨立重算 5 判據全部復現**；並交叉核 O21 之 Planck 向量 vs O3 `node_temps`：
r = **1.00000000**、max|Δ| = 0.000050 μK。XM3 由 🟢「已發還」→ ✅ **閉合**。
影響範圍：**無下游推導受影響**（本 O 判詞全用 Planck SMICA，XM3 屬方法邊界之解除）。
**SA5 ✅ 已閉合（第三輪）** ⟹ **本 O 內部可推項 = 0**。

**第三輪（2026-12-26 晚 SA5）工作**：
1. **SA5 → ✅ 閉合（C12）**：導出 $n_{\rm eff}=1+(n-1)\frac{\mathrm{Var}_{60}}{\sigma^2_{\rm sky}}\frac{\sum C_\ell(2\ell+1)}{\sum C_\ell(2\ell+1)w_\ell}$，
   $w_\ell=p^\top P_\ell p/n$（純幾何，與 CMB 無關）
2. 判據 S1 $|\Delta R|$ = **0.007912** ≤ 0.05 ✅、S3 $|\Delta n_{\rm eff}|$ = **0.9844** ≤ 5 ✅；
   S2 $\max_{\ell\le3}|w_\ell|$ = 0.047898 > 1e−2 🔴（21× 抑制，**判據不放寬**）
3. 分清兩個 n_eff：**線性** 86.1851／**秩** 79.6917（`09`/`10` 之 79.69 屬秩基準）
4. 機制：地圖 17.79% 方差落於 ℓ≤3，該帶 $\langle w\rangle=0.0378$（着色近全盲）⟹ 對 $X$ 無貢獻
5. 自捕兩錯：Legendre 遞迴索引對調（$w_\ell$ 爆至 1e80）、歸一化基準錯配（假 FAIL）

---

## Handoff 處理記錄

> 以 register ledger（`problem_register/register.jsonl`）按結構欄位精確篩選
> （`pid == "O23"` 及 `target_pid` 拆分後等值比，非 substring），並掃本目錄四件套
> 之 `移交|handoff|處置|待處理|待辦|TODO|待承接|已接納|已處理` 關鍵詞。

| 類型 | 條數 | 處置 | 日期 |
|:--|:--:|:--|:--|
| register 入站（`target_pid == O23`，他人發出） | **1** | O21 `handoff_receipt`（收訖回執，毋須行動）— 已讀全文並回收束回執 | 2026-12-26 |
| register 出向（`pid == O23`, `kind == handed_off`） | **2** | ① 收束回執 → O21（`--receipt`）② 資料更新 → O21（旋轉虛無方向修正，`--receipt`）均不計其待承接 | 2026-12-26 |
| 幽靈交接（文檔直 append 而 register 無對應事件） | **0** | 無 | 2026-12-26 |

### 入站詳情：O21 `handoff_receipt`（2026-12-26T17:16:51+08:00）

O21 主動讀取本 O `07_audit_verify_20261226.md` §XM3 及 `05_derivation_cross_map_verification.md`
§XM1，並回應：

1. **O21 承接 XM3 為其 `QA6`** — 已寫入 O21 `problem_start.md` §四 及
   `06_cross_map_verify.md` §附註—方法邊界。
2. **O21 同意本 O 之 XM1 邊界聲明**：SMICA／NILC／Commander 三者在**算法層獨立**，
   但**數據源層同源 Planck** ⟹ spread 2.58% 只排除 component-separation artifact，
   **Planck 共同系統誤差不可排除**（三圖相關 0.995+ 本身即其表徵）。
3. O21 主判詞（H1 透明框架 🟢、H2 拓撲 🔴）不受本 O 影響。
4. QA6 推進路徑（O21 提出）：ACT DR6 或 SPT-3G 90／150 GHz 圖 → 4.17° 平滑 →
   抽 node 9 → 比較是否仍為 −107 μK 量級。

**本 O 處置**：
- XM3 狀態由「需非 Planck 數據（無本 O 可執行路徑）」**更新為「O21 已承接為 QA6」** ⟹
  本 O 不再保留為自有殘留，改列「已發還（O21 承接）」。
- XM1（Planck 共同系統誤差）維持 🟡 方法邊界，並註明**O21 已獨立同意**（互證級 ①：
  兩側各自由三圖相關 0.995+ 與算法獨立性推出同一邊界，定義互不蘊含而結論相同）。
- 回送**收束回執**（`--receipt`）予 O21，內容為：確認 QA6 承接、確認 XM1 互證、
  本 O 現時水位（closed / verdict=closed）、聲明本 O 對 QA6 **零動作**（非本 O 域）。

### 「幽靈交接 = 0」之正向證據（三件並報）

1. **mtime**：`SESSION_START.md`／`01_problem_record.md` 之 mtime 皆由本 session 遷移／寫入產生，
   無他人 append 痕跡（他人 append 必更新 mtime）。
2. **塊標題／日期簽名**：全文所有節標題與日期皆對得上本 O 自身輪次
   （2026-08-17 建立、2026-08-20 分析、2026-12-26 遷移），無陌生簽名。
3. **register ledger**：`target_pid == O23` 且未回應之事件 **0 條**（本 O 全期只有 2 條自身事件：
   `registered` 2026-08-17、`conclusion` 2026-10-24）。

三件齊 ⟹ 判「幽靈交接 0 條」為**已證**（非「掃過冇命中」）。

### register 事件全文（本 O 僅 2 條）

| kind | ts | 內容摘要 |
|:--|:--|:--|
| `registered` | 2026-08-17T15:58:32+08:00 | O3 衍生（`o3_node_temperatures`） |
| `conclusion` | 2026-10-24T02:32:25+08:00 | ΔE=0 匹配率 75% vs 58% 無統計顯著（Fisher p=0.34）；coloring = BFS parity |
