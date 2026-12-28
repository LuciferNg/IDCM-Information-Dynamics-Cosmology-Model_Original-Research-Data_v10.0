# O227 — R2–R12 續推索引（2026-12-28）

> 由 `data/*.json` 機械讀出（零手抄）。狀態：R1 partial；各輪 verdict 如下。

| 輪 | PASS | 腳本 | data | 文檔 | 判決 |
|:--|:--|:--|:--|:--|:--|
| R2 | **7/7** | `scripts/08_r2_stabiliser.py` | `data/08_r2_stab.json` | `docs/04_r2_stabiliser_structure.md` | N-c 關：右穩定子 N = 頂點穩定子預像（階 10）⟹ 12 行 |
| R3 | **4/4** | `scripts/09_r3_resolution.py` | `data/09_r3_resolution.json` | `docs/05_r3_resolution_profile.md` | 解析度側寫 r(k)；lex 18（52 讀）／block 19（45 讀）達 60 |
| R4 | **4/4** | `scripts/10_r4_design_order.py` | `data/10_r4_design_order.json` | `docs/06_r4_design_order.md` | N-e 答：設計次序 5 對 / 15 讀達 60；R3 概括撤回 |
| R5 | **4/4** | `scripts/11_r5_minimality.py` | `data/11_r5_minimality.json` | `docs/07_r5_minimality.md` | N-f 收窄：每對 ≤2 fresh bits ⟹ k≥3；3≤k_min≤5 |
| R6 | **6/6** | `scripts/12_r6_minimal_lambda.py` | `data/12_r6_minimal_lambda.json` | `docs/08_r6_minimal_lambda.md` | λ 最小性：12 站點不足；λ = 60 = |A₅| |
| R7 | **5/5** | `scripts/13_r7_split_parity.py` | `data/13_r7_split_parity.json` | `docs/09_r7_split_parity.md` | N-g 關：重數必偶；對級三分 744/1500/1600 |
| R8 | **4/4** | `scripts/14_r8_normaliser.py` | `data/14_r8_normaliser.json` | `docs/10_r8_normaliser.md` | N-h 關：無分裂 ⟺ h_a 正規化 N |
| R9 | **4/4** | `scripts/15_r9_b_control.py` | `data/15_r9_b_control.json` | `docs/11_r9_b_control.md` | N-i 收窄：(2,8) 由 b 單獨決定；F = 20 face + 10 edge |
| R10 | **6/6** | `scripts/16_r10_structure.py` | `data/16_r10_structure.json` | `docs/12_r10_structure.md` | N-i′ 四否證；column 和全 0；hx 階 5/3/4 |
| R11 | — | — | — | `docs/13_rounds_index.md` | 整合（索引 ＋ 四件套補 R2–R10 段） |
| R12 | **5/5** | `scripts/17_r12_minpairs.py` | `data/17_r12_minpairs.json` | `docs/14_r12_minpairs.md` | N-f 再收窄：4 對 / 12 讀達 60；k_min ∈ {3,4} |
| R13 | **3/3** | `scripts/18_r13_repro.py` | `data/18_r13_repro.json` | `docs/15_r13_repro.md` | 可重現性審計：10 腳本重跑、30 artefact 全同 |
| R14 | **4/4** | `scripts/19_r14_F_column.py` | `data/19_r14_F_column.json` | `docs/16_r14_F_column.md` | N-i′ 關：F = 含 face 之讀出欄類（32 欄類，無混合） |
| R15 | **5/5** | `scripts/20_r15_pbound.py` | `data/20_r15_pbound.json` | `docs/17_r15_pbound.md` | N-b：p* = LHV 界之定義恆等；凍結域 p ≤ 4√2/15（差 15/8） |
| R17 | **3/3** | `scripts/21_r17_depth3.py` | `data/21_r17_depth3.json` | `docs/18_r17_depth3.md` | N-f 未決：depth-3 見證側寫 4→16→48；max-d2 第三方全掃 39–43 |
| R18 | **3/3** | `scripts/22_r18_fastsearch.py` | `data/22_r18_fastsearch.json` | `docs/19_r18_fastsearch.md` | 第二 48 見證；快速評估器（無 hit 一致）；576k 樣本 ＋ 260 重啟 → 最佳 48 |
| R19 | **3/3** | `scripts/23_r19_probe_relax.py` | `data/23_r19_probe_relax.json` | `docs/20_r19_probe_relax.md` | 放寬 probe：n=4..8 → 16/32/48/60/60；6-probe 天花板 48 係探針族性質 |
| R20 | **3/3** | `scripts/24_r20_hitting.py` | `data/24_r20_hitting.json` | `docs/21_r20_hitting.md` | 化歸三重覆蓋：LP 3/2、爬山 over=8、MILP 1500s 未決 |
| R21 | **4/4** | `scripts/25_r21_classes.py` | `data/25_r21_classes.json` | `docs/22_r21_classes.md` | 192 欄 = 16 類 × 12（6 頂點對 + 10 面心對）；分離集 min 90，打包 1 |
| R22 | **4/4** | `scripts/26_r22_orbit_exhaust.py` | `data/26_r22_orbit_exhaust.json` | `docs/23_r22_orbit_exhaust.md` | **N-f 關**：orbit 窮舉 0/16,560 延伸 ⟹ k_min = 4 |

## 開放項（R12 末）

- **N-i′**：`F` = 20 face + 10 edge 之判準（四路否證）。
- **N-f**：k=3 是否可達 60（現況 3 未達、4 已達；3 ≤ k_min ≤ 4）。
- **N-b**：機制判準 `p* = 1/√2`（門 C/T 缺席）。
- R1 遺留：`B5c` 否證保留 FAIL、`S4a-orig` 保留 FAIL、AG1 缺口。

---

## 開放項（R22 末）— 無

N 系列全關：N-c（R2）· N-e（R4）· N-g（R7）· N-h（R8）· N-i′（R14）· N-b（R15）· **N-f（R22）**。
R1 遺留：`B5c` 否證保留 FAIL、`S4a-orig` 保留 FAIL、AG1 缺口（歷史，非未決）。
