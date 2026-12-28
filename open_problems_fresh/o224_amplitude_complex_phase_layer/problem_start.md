# O224 — 問題起始狀態 (problem_start)

**狀態**: 🟡 partial — 五判項 (a)🔴 相位層不可能／(b)🔴 二分張量層不可能／(c)🔴 多體界（n=3 有界；n=4 靜態界被超越但序貫界 8 未被超越，SQ1 閉）／(d)✅ 值集量化／(e)✅ F1/F2 可操作化

**PID**: v10.0/O224 ｜ **建立**: 2026-09-30 ｜ **最後同步**: 2026-12-28 ｜ **上游**: O222（`docs/45` 憲章，唯讀）

---

## 一、問題陳述（原始）

由 O222 no-go 邊界憲章分流出之五項判決（皆要求 ✅ 可構造（附顯式構造）或 🔴 結構性不可能（附證明），
唔接受「未明」）：

```
(a) 相位擴張：可否由 K_chain ⊗ K_tree 生成非平凡相位因子群（U(1) 化）？最小代價幾何？
(b) 二分張量層：K_tree 之二分性可否作張量因式分解之源？核之單系統性係偶然定結構必然？
(c) B6：GHZ／Mermin／Klyshko 型多方非古典關聯 → 逐項機器內全量枚舉
(d) 離散值集 {0, 1/15, …, 1} 是否為 2I 表論之必然（連續角結構上是否不可得）
(e) F1/F2 判準之操作化：可達深度 > 1 之構造能否在凍結架構內出現
```

### 起始時嘅已知事實（凍結協定）

| 量 | 值 | 來源 |
|:---|:---|:-----|
| 群 | 2I（階 120；階譜 {1:1, 2:1, 3:20, 4:30, 5:24, 6:20, 10:24}）| O222 凍結設定（`data/frozen/04_b2_settings.json`）|
| 讀出 | `K[s][a] = sgn⟨u_a, R_s n₀⟩ ∈ {±1}`（120 × 62；62 軸 = 12 vertex ＋ 20 face ＋ 30 edge）| 同上 |
| 相關 | `C1[a][b]` 值集 15 帶號值、分母 {1,3,5,15} | O222 凍結表（`data/frozen/09_a2_correlation.json`）|
| h 表 | 62 個 h 值（單射）| `data/frozen/08_a2_h_table.json` |

**起始缺口**: 五項全 🔴 未決；無任何數值結論。

---

## 二、閉合結果（對照起始缺口）

| 判項 | 判詞 | 關鍵數 |
|:---|:---|:---|
| (a) 相位擴張 | **🔴** | `[2I,2I]=2I` ⟹ 無 1 維相位表；0/120 與自身逆共軛 ⟹ 全實特徵標；忠實 2 維表 FS ν = −1（四元數型）；讀出為實值符號 |
| (b) 二分張量層 | **🔴** | 62 讀出兩兩交換（0/1891 非交換對）；交換代數 = 12 點古典商；核之單系統性結構必然（2I ⊂ SU(2) 之忠實 2 維表 = 一個 qubit）|
| (c) 多體界 | **🔴** | n=3：全 62⁶ 精確 max `|Mermin₃| = 22/15 < 2` 🔴 有界；n=4：全 62⁸ 全域 `max M₄ = 512/120 = 64/15 = 4.2667 > 4`（靜態 LHV 界 480/120）；五窗（含最嚴 anti_str）全域極值全 ±512/120；**語意裁定：序貫 correlator，非 Bell scenario → 非非古典共享結構（docs/08 §1）；SQ1 閉：序貫界 = 8（代數最大）、只需 2 態記憶飽和（docs/09）⟹ (c) 回 🔴** |
| (d) 值集量化 | **✅** | 1/15 結構必然：60 Z₂ 軌道 ＋ 符號讀出宇稱 ⟹ 3844 分子 ≡ 0 (mod 8)；300 抽樣泛用軸 300/300；隨機 null 約 50% 失敗 |
| (e) F1/F2 判準 | **✅** | F1 操作化（5 物件校準集精確分離、6/6 v2）；F2 判兩超界值為偽；深度 = 1（決定性定理）；120→60 行為坍縮（log₂60 = 5.9069 bits）|

其餘已閉之量化結果（二至五輪）：`sign_rank(K) = 3` EXACT（R2）；E4 全 62⁴ off-grid 0、max|E4|=120；
E5 全 62⁵ off-grid 0、max|E5| = 48/120（n=5 OPEN）；n=4 全域閉合（R4）；五窗全域極值（R5）；
`eight`/`eight_anti` 第三輪界塌縮為 ±512/120；存在計數（規則無關）11,318/46,080 = 24.5616%。

---

## 三、驗證與文檔（最新 2026-12-28）

- 審計：`scripts/07_audit.py` **19/21 PASS**（2 FAIL = A1 預註冊 mtime 儀器／A11 O222 足跡歸因，皆環境）；
  `scripts/chain_audit.py` **CHAIN COMPLETE（0 failed）**；`scripts/19_doc_drift_audit.py` **C1–C5 5/5**；`data/16_r5_manifest.sha256` 全 OK
- 腳本：`scripts/` **56 支 py/sh**（判定鏈 20 ＋ driver 4 ＋ 探針 14 ＋ 工具 3 ＋ `19_doc_drift_audit.py` ＋ `20`–`24`（SQ1/SQ2/SQ3）＋ `25_sq3_gauge_reduction.py` `26_sq3_lp_bound.py` `27_sq3_sat_probe.py` `28_sq3_cms_probe.py` `29_sq3_obstruction_packing.py` `30_sq3_daemon.py` `31_sq3_z3_probe.py` ＋歸檔 `22_…_v1.py`）＋
  `scripts/README.md`、`scripts/MIRROR_PROVENANCE.md`
- 文檔：`docs/01`（五判決）、`docs/02`（findings）、`docs/03`（escape map）、`docs/04`（R2 殘留）、
  `docs/05`（R3）、`docs/06`（R4＋R5）、`docs/07`（script chain）、**`docs/08`（2026-12-28 收尾：handoff 裁定＋審計）**、`docs/09`（SQ1 序貫界）、`docs/10`（SQ2 C_2I 精確 max）、`docs/11`（SQ3 固定軸組）、`docs/12`（SQ3 CP-SAT 界）、`docs/13`（SQ3 判決查詢）、`docs/14`（SQ3 gauge 化約 → K*∈[71,80]；LP 鬆弛、SAT 探針、obstruction、daemon）
- register：incoming **7**（全部已回應／回執類）→ **待承接 0**；state partial
- 四件套：`problem_start.md`（本檔）· `SESSION_START.md` · `README.md` · `final_result.md`（＋ `01_problem_record.md` 時序索引）

---

## 四、殘留現況（2026-12-28）

| # | 項 | 判定 | 歸屬 |
|:-:|:--|:--|:--|
| **SQ1** | 序貫模型族之正確古典界 | ✅ 閉合 = **8（代數最大）**；只需 2 態記憶已飽和（m*=2）| `docs/09` |
| **SQ2** | C_2I 類界（軸可選）| ✅ 閉合 = **8（代數最大）**（GF(2) SAT；見證軸 [28,17,29,45,12,14,44,9]）| `docs/10` |
| **SQ3** | 固定軸組精確 max：**800/120 ≤ max ≤ 818/120**（K*∈[71,80]；gauge 化約 599 變數 CP-SAT bound 71；witness K=80；LP 1.5、packing 7、Cadical/CMS 無決）| 🟡 仍開放 | 本 O 續推（`docs/14`）；daemon `o224-sq3.service` 運行中 |
| — | (c) n=4 語意層 | ✅ 已裁定（docs/08 §1）；SQ1 後 (c) 回 🔴 | docs/01 §九 |
| — | 舊殘界（eight [320,512]／eight_anti [224,512]）| ✅ R5 已塌縮 | — |

跨主題：一切已結；O220／O227 兩封均為 terminal 回執（無新請求）。
