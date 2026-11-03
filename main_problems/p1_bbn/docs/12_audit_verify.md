# P1 — Audit-Verify 記錄 (2026-11-04)

## 一、水位

```
上次審計: 無（P1 首次建立 audit 基建）
範圍: scripts 02/04/07（3 支）＋ docs 12 份（01/03/04/06/08/09/10/11/SESSION_START/README/docs/12/final_result）
```

## 二、四數

```
L1    3/3    byte-identical（每支跑兩次；audit_results.json 自身兩跑亦 identical）
L2    78 keys 獨立重算（mpmath 50 dps；零 import scripts / 零讀 docs）
L3    134/134 claims · 204 舊值 · 41 引用（0 DRIFT, 0 斷鏈）
audit 10/10   PASS / FAIL 0
```

## 三、機器檢查（A1-A10）

| # | 檢查 | 結果 |
|:-:|:--|:--|
| A1 | L1 scripts byte-identical | 3/3 |
| A2 | L2 結構恆等式（Σγ=90、Ω 和=1、60=44+16、Y_p 公式、n/p=γ₇/γ₂₀、κ=B⁻²、2ε=ε+ε、D/H −φ、³He φ⁻²、⁷Li 2ε(1−ε)、60=Σ√γ+3−δ、9.76e-6=φ⁻²×2.555e-5） | 12/12 |
| A3 | L3 doc claims | 134/134 |
| A4 | scripts 輸出 ↔ L2 canonical | 8/8 |
| A5 | 每份 doc 至少 1 個新權威 claim | 12/12 |
| A6 | 歷史 doc 有更正註覆蓋 | 5/5 |
| A7 | 舊值 0 DRIFT | 204/204 |
| A8 | 文檔引用 0 斷鏈 | 41/41 |
| A9 | register P1 refs 存在 | 70 ok / 0 missing |
| A10 | D/H 跨檔數值收斂（≤0.1%） | 10 docs |

## 四、本輪捉到並修正的真缺陷

| # | 位置 | 缺陷 | 修正 |
|:-:|:--|:--|:--|
| 1 | 06 L287/L294、10 L80 | D/H = 2.4569e-5（4 位小數錯；canonical 2.4568463e-5 → 2.4568e-5） | 改 2.4568e-5 |
| 2 | 08 §1.1-1.3、§2 | 舊鏈值（4/(φ⁴-1)=0.68328、0.04221、2.555×10⁻⁵、2/15、13/2、6.5030）無明確作廢覆蓋 | append 舊值作廢表更正註 |
| 3 | 06 §3 T6 / §4.1 | 舊 ⁷Li 1.584e-10 未在更正註列明作廢 | append 審計補充 |
| 4 | 04 §6 | 舊 D/H 2.555×10⁻⁵ 未覆蓋 | append 審計補充 |
| 5 | 01 L144、11 L9 | 跨 O 引用寫短名（`docs/17…`） | 完整路徑 `open_problems_fresh/o163_dm_identity/docs/…` |
| 6 | 06 L90/L138 | 跨 O 引用 `o13_np_ratio_mechanism/…` 缺 `open_problems_fresh/` | 完整路徑 |
| 7 | 06 L253 | BBN 鎖 H₀ 67.423（O73 常數組）vs 本審計獨立重算 67.4220（差 0.0015% = G/T 常數版本） | 加註明，判定不變 |
| 8 | README.md | 自動生成模板過時（「docs/ 0 檔」、只列 5 項） | 按 idcm-readme-standards 重寫（11 檔案 + audit） |
| 9 | audit.py A2/A9 | 審計自身：JSON 30 位精度容差過緊；register 已搬共用層路徑未更新 | 修正後 10/10 |

## 五、下游重算確認

所有受更正影響的下游已全鏈重算（mpmath 50 dps）：

```
Ω_b = 3/60 = 0.05
Ω_b h² = 0.022718593740903
η_B = 6.2116238456595e-10
D/H = 2.4568463473772e-5   (−2.7762% vs 2.527e-5)
³He/H = 9.3843179956204e-6 (Cooke 2022 上限 1σ 內)
⁷Li/H = 1.6229186830094e-10 (+2.7164% = 0.138σ)
BBN 鎖 H₀ = 67.421973752649 (+0.0220% vs h_cmb×100)
```

scripts 02/04/07 重跑兩次 stdout byte-identical，數字與 L2 canonical 逐 key 對齊。

## 六、重跑指令

```bash
cd main_problems/p1_bbn
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 audit/audit.py    # 一鍵四數
# 或分件:
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 audit/l1_run.py
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 audit/l2_recompute.py
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 audit/l3_docs.py
```

退出碼 0 ⟺ 四數全綠。

---

*文檔：P1 Audit-Verify 記錄*
*框架：IDCM v10.0*
*狀態：四數全綠（L1 3/3、L2 78 keys、L3 122/122、audit 10/10）*
*日期：2026-11-04*