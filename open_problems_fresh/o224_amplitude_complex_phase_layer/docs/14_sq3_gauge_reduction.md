# O224 docs/14 — SQ3 續（三）：規範化（gauge）化約 → 599 變數系統，dual bound 26 → 65

> 接 `docs/13`（K\* ∈ [26, 80]）。本輪做 **GF(2) 規範化**：用 `ker(A)` 的 361 維 gauge 把 960 變數壓到 599，
> 再把 CP-SAT 跑喺壓縮系統上。腳本 `scripts/25_sq3_gauge_reduction.py`｜`data/25_sq3_gauge_reduction.json`｜
> `logs/25_sq3_gauge_reduction_60.out`、`logs/25_sq3_gauge_reduction_1800.out`。

## 0. 化約（精確 GF(2) 線性代數，無浮點）

- `rank(A) = 599`、`nullity = 361`（同 `docs/11` U1）；消元過程有 **120** 條 `0 = 1` 相依矛盾行 ⟹ 原系統 UNSAT（已知）。
- 設 `F` = 361 個自由列。因 `dim ker A = 361 = |F|` 且 `ker A → GF(2)^F` 之限製為單射 ⟹ **同構**。
  ⟹ 每個 x 有**唯一**代表 `x* = x + k`（k ∈ ker A）滿足 `x*_F = 0`，且 `K(x*) = K(x)`（`A k = 0`）。
  ⟹ `min_x K(x) = min_{z ∈ GF(2)^599} K_red(z)`，960 條方程變成 599 變數之方程。
- 壓縮後方程支撐大小分佈：`{1: 121, 2: 361, 3: 359, 4: 119}`（max 4）。
- **奇偶引理**（精確）：`u = 全 1` 時 `A^T u = 0`（每個變數出現於偶數條方程）且 `Σ c = 720 ≡ 0 (mod 2)`
  ⟹ `K(x) ≡ u·(Ax + c) = u·c ≡ 0 (mod 2)`，對**所有** x。⟹ K 必為偶數。
- `ker(A)` 之 nullspace 基（本輪 pivot 次序）重量分佈：`{4:120, 6:120, 8:119, 476:1, 480:1}`（次序依賴，僅記錄）。

## 1. 結果

| # | 項 | 結果 |
|:-:|:--|:--|
| G1 | rank／nullity／null 基重量 | 599／361；`{4:120, 6:120, 8:119, 476:1, 480:1}` |
| G2 | gauge 化約（200 seeded 隨機樣本＋K=80 見證）| ✅ `K(x*) = K(x)`、`x*_F = 0` |
| G3 | 壓縮系統等價（同樣本）| ✅ `K_red(z) = K(x)`；支撐 ≤ 4 |
| G4 | 奇偶引理 | ✅ `A^T u = 0`、`Σc mod 2 = 0` ⟹ **K 恆偶** |
| G5 | CP-SAT（599 變數；60 s；8 workers）| objective **80**，dual bound **65** |

```
K* ∈ [65, 80]  ⟹  M₄ ∈ [800/120, 830/120]      （之前：K* ∈ [26,80]）
```

**dual bound 由 26 升到 65（60 s）—— 26 係 960 變數系統 540 s 之值；壓縮後 60 s 就過。**

## 2. 備註

- CP-SAT 之 `BestObjectiveBound` 係合法對偶界。
- 壓縮唔改變問題（G2/G3 已核）；改善純粹係 gauge 冗餘移除後 solver 面對 599 而非 960 個決策變數。
- 1800 s 長跑已啟動（`logs/25_sq3_gauge_reduction_1800.out`），若閉合則 K\* = 80、SQ3 收。
- 判詞不變：(a)🔴 (b)🔴 (c)🔴 (d)✅ (e)✅；SQ3 🟡（K\* ∈ [65,80]）。


## 3. 長跑結果（2026-12-28 晚；append-only）

`25_sq3_gauge_reduction.py --time 1800`（8 workers）→ status FEASIBLE、objective **80**、**bound_K = 70**
（wall 1800.1 s；`logs/25_sq3_gauge_reduction_1800.out`；`data/25_sq3_gauge_reduction.json`）。

```
K* ∈ [70, 80]   ⟹   M₄ ∈ [800/120, 820/120]
```

- 趨勢：60 s → 65；1800 s → 70（每 30 倍時間 +5）；照此唔會短時間閉合。
- 壓縮系統之因子圖（本輪精確查）：**單一連通分量**；每個 z 變數 **degree = 4**（599×4 = 2396 = 121+722+1077+476）；
  min-fill／min-degree 消元 **treewidth ≤ 34**（≈2^34 態，plain DP 唔可行）。
- z3 `Optimize`（同壓縮系統，300 s）→ **unknown**（probe 於 scratch，未入 scripts）。
- 下一步 = 更長 CP-SAT、或對偶证书／cutting-plane；SQ3 🟡（K\* ∈ [70,80]）。


## 4. 鬆弛檢查（2026-12-28 晚；append-only）

`26_sq3_lp_bound.py`：parity-polytope LP（599＋960 變數；12924 行；HiGHS）→ **最優值 1.5**（0.1 s）。
⟹ 標準 parity-polytope 鬆弛**近乎無效**（比 0 好少少）⟹ CP-SAT 之 bound（65／70）**唔係 LP／cut 出嘅**，
而係 SAT 式推理（布爾傳播＋clause learning）⟹ 「加 cutting plane／SDP 鬆弛」唔係即時出路。


## 5. 3600 s 長跑（2026-12-28 晚；append-only）

`25_sq3_gauge_reduction.py --time 3600 --workers 12` → FEASIBLE、obj **80**、**bound_K = 71**（wall 3600.1 s）。

```
K* ∈ [71, 80]   ⟹   M₄ ∈ [800/120, 818/120]
```

趨勢：60 s→65、1800 s→70、3600 s→71（邊際遞減；照此唔會短時間閉合）。

SAT 探針：`scripts/27_sq3_sat_probe.py`（Cadical195＋totalizer，CNF 6462 parity clauses）→ 見 logs／下一節。


## 6. SAT 探針結果（2026-12-28 晚；append-only）

`27_sq3_sat_probe.py --bound 79`（Cadical195；6462 parity clauses ＋ totalizer → **476319 clauses**）→
`timeout 420` 被殺（exit 124，**無決**；`logs/27_sq3_sat_probe.out`）。
另測 `--bound 80`（應為 SAT，K=80 見證存在）→ 200 s 內亦搵唔到見證。
`--enc seqcounter`（CNF 較細，O(n·k)）背景試 → `logs/27_sq3_sat_probe_seqcounter.out`。
判讀：純 SAT（Cadical）＋ cardinality 編碼亦唔掂；totalizer 令 CNF 脹到 47 萬條。


## 7. SAT／CMS 探針收尾（2026-12-28 晚；append-only）

- `27_sq3_sat_probe.py --bound 79 --enc seqcounter`（146462 clauses）→ `timeout 480` 被殺（exit 124，**無決**）。
- `28_sq3_cms_probe.py --bound 80 --enc seqcounter`（CryptoMiniSat，XOR native、141600 clauses）→
  `timeout 150` 被殺（exit 124，**無決**）。
- 另：CMS（seqcounter）`--bound 80` 亦 150 s 無果。
- ⟹ 純 SAT（Cadical）與 XOR-native（CryptoMiniSat）都唔掂；連「應 SAT」之 T=80 都搵唔到見證。


## 8. 「由結論反推」檢查：對偶證書（obstruction packing）（2026-12-28 晚；append-only）

`29_sq3_obstruction_packing.py`（`data/29_sq3_obstruction_packing.json`）：
- `ker(A^T)` 消元基 361 條；其中 `u·c = 1` 之 **obstruction** 120 條；重量分佈 **min 14**（`{14:3, 16:5, 18:2, 22:6, 24:13, …}`）。
- 兩兩不交 obstruction 之貪心 packing = **7** ⟹ 只給 `K ≥ 7`（遠弱於 CP-SAT 之 71）。
- ⟹ 「由結論反推證書」無捷徑：LP 對偶 = 1.5（§4）、obstruction packing = 7 —— 兩類現成對偶證書都弱。


## 9. 長期 daemon（2026-12-28 晚；append-only）

`scripts/30_sq3_daemon.py`：SQ3 gauge 化約系統之**長期 CP-SAT daemon**（loop＋checkpoint）。
- checkpoint：`data/30_sq3_daemon_checkpoint.json`（bound／objective／best_z 見證／chunks／時間戳；原子寫）
- log：`logs/30_sq3_daemon.log`
- 起始 seed：bound = 71（docs/14 §5）、見證 K = 80（`data/22`）；每 chunk 加 `sum(v) ≥ lb`（巳證下界）＋ hint。
- systemd **user** service：`~/.config/systemd/user/o224-sq3.service`（enabled；`--chunk 1209600`＝14 日、`--workers 10`、`--save-every 300`；Restart=always）。
- 開機自啟路徑：Windows 登入 → Startup\`wsl-start.vbs`（既有，`wsl -d debian`）→ WSL systemd → user service。
- 兩個月後檢查：Hermes cron `e36152fbb3a2` → 2027-02-28 10:00。

- 2026-12-28 22:30 追加：`o224-sq3.service` 之 `--workers` 由 10 改 5（用戶指示減半）；daemon-reload + restart 已核（log：workers=5，checkpoint 載入 bound 71）。


## 10. 2026-12-28 收尾（append-only）

- `scripts/31_sq3_z3_probe.py`：z3 Optimize 探針正式化（前身 = scratch probe26_z3）→ **unknown**，wall 300.0 s（`logs/31_sq3_z3_probe.out`）。
- `data/16_r5_manifest.sha256`：`scripts/README.md` 條目 **re-baseline**（README 已 append rounds 19–30 行）→ `sha256sum -c` 全 OK。
- `scripts/07_audit.py` 重跑 → **19/21 PASS**（A1、A11 = 環境儀器；A15、A16 復綠）。
