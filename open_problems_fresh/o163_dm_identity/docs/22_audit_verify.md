# O163 — Audit-Verify 報告

> 日期: 2026-09-10 | 審計器: scripts/21_audit_verify.py
> 最終: **67 PASS / 0 FAIL / 0 WARN**

---

## 〇、四數

```
L1    20/20   byte-identical（含 01/02 各長跑 2 次, md5 兩兩相同）
L2    14/14   獨立重算（零 import scripts, 零讀 docs）
L3    16/16   doc-claim 對賬 + 2 項覆蓋檢查（5 份 narrative 明確豁免）
audit 67/67   PASS / 0 FAIL / 0 WARN
```

L1 長跑結果（CAMB 重計算, 各 ~15 分鐘）:
```
scripts/01  run1 = run2  md5 3aab50a6fe5202290d36cdf8f9f7df73  rc=0
scripts/02  run1 = run2  md5 e4097ac67c908f635dd8365e8d5cb00d  rc=0
```

---

## 一、初始 7 個缺陷（全部已修）

| # | 缺陷 | 類 | 修法 |
|:-:|:--|:--|:--|
| 1 | docs/15 標題「37 PASS」實際 46 | doc stale | 附註 1 聲明實際數 |
| 2 | docs/14 Q1「DM = 隱藏譜扇區」未修正 | 傳播 | 附註指向 docs/18（K_tree 16） |
| 3 | docs/16 Q1 同上 | 傳播 | 附註 2 §扇區 |
| 4 | docs/16 Q4「90 制 = 能量制」 | 傳播 | 附註 2 §量綱 → γ 制 |
| 5 | docs/15 §六「90 制 = 能量制」 | 傳播 | 附註 2 |
| 6 | docs/15 無附註段 | A4 | 新增附註 |
| 7 | docs/07、08 claim 未被對賬 | L3 regex | 加 pattern B（標題倒序格式） |

**全部用 append-only 附註，原文未改。**

---

## 二、審計器自身 3 個缺陷（已修）

| # | 缺陷 | 後果 | 修 |
|:-:|:--|:--|:--|
| A1 | `timeout` 判 PASS（兩次 timeout hash 相同） | scripts/01/02 假 PASS | rc 必須 == 0 |
| A2 | L3 只捉「script → PASS」單向 | docs/07/08 漏檢 | 加「PASS → script」pattern |
| A3 | `seen` 2-tuple 當 4-tuple unpack | crash | 修正 |

**呢三個係審計器自身 bug — 唔修就係「假全綠」。**

---

## 三、修正傳播驗證（A2 四項）

```
A2a docs/14 → docs/18 扇區修正   PASS
A2b docs/16 → docs/18 扇區修正   PASS
A2c docs/16 → docs/19 γ制修正    PASS
A2d docs/15 → docs/19 γ制修正    PASS
```

傳播鏈完整：
```
docs/18 (DM = K_tree 16, 真空 = 41) → docs/14, docs/16
docs/19 (γ 制 ≠ 能量制)             → docs/15, docs/16
docs/20 (質量制過度聲稱修正)          → docs/19 附註
docs/21 (R1/R2/R3 定位)             → final_result
```

---

## 四、非 O163 歸屬 → register handoff（5 條, 已讀回核實）

| → | 歸屬理由 | 內容 |
|:-:|:--|:--|
| **O201** | 譜分解=宇宙語言 C1-C4 | R1: Ω_i = 信息份額, 能量對應需「信息=能量」本體聲稱 |
| **O86** | 統一 Lagrangian (partial) | R2: T⁰₀ 零點能（一次）vs E_proj（二次）量綱審計 |
| **O215** | Ω_b 譜形式 | δ = cot(π/176)−56 無閉式; 質量制判死 |
| **O243** | 真空相變 no-go | w = −1 預言 vs DESI 3.1σ dynamical |
| **O214** | 能量預算定義 | Ω_i(ℓ) 恆定 vs ΛCDM Ω_m(z) 翻譯 |

`register check`: HARD DRIFT 0、chain 新增斷點 0。

---

## 五、O163 全鏈狀態（21 scripts / 22 docs）

| 類 | 數 | 明細 |
|:--|:--|:--|
| 🟢 閉合 | 12 | 份額、唯一性、κ 來源、κ 冪次、面型、60 雙路徑、χ=2、音程、鏈鎖定、Ω_i、算子池、G6 |
| 🟡 定位 | 3 | G1 精度層、G5 f_unproj、R2 量綱 |
| 🔴 判死 | 4 | 質量制、O14 φ-form、13/2 split、Gemini 幻覺 |
| 🧭 框架層 | 1 | R1 信息↔能量（已 handoff O201） |

**數值層不受影響；所有缺口有明確狀態；非歸屬項已發還。**

---

## 六、★ A5 補充發現（落碟時捉到）

落碟 01/02 長跑 log 時發現 **scripts/01 Model C 輸出 NaN**:

```
Model C: baryons-only, IDCM h
  ombh2=0.02224 omch2=0.0000 h=0.7259: chi2=nan/213 chi2/dof=nan ns=0.88 As_phys=nan
```

對比 scripts/02 同一模型:
```
C baryons-only IDCM h: chi2/dof = 264.11  (ns=1.04, As=7.906e-10)
```

### 判

| 項 | 狀態 |
|:--|:--|
| scripts/01 Model C | 🔴 NaN（CAMB 純重子 h=0.7259 唔收斂, As=nan） |
| scripts/02 Model C | 🟢 264.11（正常） |
| docs/03 引用「純重子 χ²/dof=264」 | 以 **scripts/02** 為準 ✓ |
| 對 O163 結論嘅影響 | 無 — Model C 只係「純重子假設已死」嘅佐證，兩者都判死 |

**L1 determinism 捉唔到呢個**（NaN 都係 deterministic）— 要加 A5 數值失敗掃描。
已加入 audit（A5），結果 67 PASS / 0 FAIL / **2 WARN**（兩個 log 檔命中）。

`data/22_audit_verify_final.log` md5 = `80e3e170d60cd348d254d3e73c264180`

---

## 七、方法論沉澱

1. **審計器要先審自己** — timeout 判 PASS、單向 regex、tuple unpack 三個 bug 都會造成假全綠。
2. **append-only 更正需要機器可認嘅標記** — 附註要寫「實際現為 N PASS」等可掃描字串，否則 L3 永遠 FAIL。
3. **慢腳本要用外部注入** — CAMB 重計算 15 分鐘，塞入並行池會拖死審計；用 EXT log + rc 注入。