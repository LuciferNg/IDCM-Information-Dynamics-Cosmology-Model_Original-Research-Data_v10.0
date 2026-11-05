# O2 — 熱斑等級驗證 (Fibonacci Hot Spot Levels)

## 狀態: 🟡 部分閉合 (F₆ ✅, F₇ 🟡, F₈ 🔴)

## 結論
Planck 三地圖 (SMICA/NILC/Commander) 確認 F₆=277.7μK 熱斑 @ (157.8°,-70.3°), 1.0° 平滑, 三方法 0.3% 一致; F₇=353.1μK 候選 @ (0.2°,-37.9°), 0.5° 平滑, 0.06% 一致; F₈=631μK 未見。冷斑 F₅=-144.7μK (3°平滑, F₅=150 嘅 3.5%)。高階模態→更細尺度 (F₅@3.0°, F₆@1.0°, F₇@0.5°)。

## 關鍵公式
- 等級標度: Fₙ = Fib(n) × 30.03 μK (F₃=60.1, F₄=90.1, F₅=150.2, F₆=240.3, F₇=390.4, F₈=630.7)
- 平滑: FWHM→σ: σ = FWHM/(2√(2ln2))
- BFS ladder: 6-level 模型 χ²/dof = 0.54 (觀測振幅 < 預測, 網絡衰減)
- 冷斑（口徑分列，2026-11-06 更正，回應 O171）:
  · 理論振幅（spectral，ε_φ=(√5−1)/8）: 5ε_φ⁵/8·T_CMB = **150.0 μK**（Fibonacci 標度 F₅ = 150.2）
  · 理論振幅（spatial，ε_ring=13/86）: **134.45 μK**
  · 觀測: **−134.19 μK @4.17°** FWHM（SMICA）／−124.6 μK @5.0° FWHM
  ⟹ 冷斑屬 spatial ⟹ 用 ε_ring：dev **0.19%**；若用 ε_φ 則 dev 11.8%
  ⟹ 舊記「0.11%✅」實為 F₅=150.2 對 5ε⁵/8·T=149.82 之**內部算術一致**，非觀測吻合 —— 措辭作廢
- F₆ 觀測/理論 = 277.7/240.3 = 1.157
- F₇ 觀測/理論 = 353.1/390.4 = 0.905

## 關鍵結果
- 三地圖 60-node correlation: SMICA↔NILC 0.9994, SMICA↔Commander 0.9970, NILC↔Commander 0.9948
- 拓撲方向: 熱節點 +9.1μK vs 冷節點 -11.5μK, gap +20.59μK;
  **GRF null（正確）z = +2.24σ**（null SD 9.19μK）｜permutation null z = +1.80σ（p=0.0337）
  ⟹ 兩 null 同判「未達 5σ」；宇宙方差此處反而略窄（見 `docs/07`、`scripts/19`）
- Wiener filter: 37.5% noise reduction
- 文獻: Hou et al. 2009 (WMAP 5yr) 低 variance + 大尺度結構關聯一致
- 幻覺檢查: 60/60 獨立重算通過 (08-16) + 2026-09-09 獨立核對 143/143 + 跨文檔 23/23 + 補充 16/16 (見 independent_audit_20260909.md)

## F7 前景診斷 (2026-10-20 補充, append-only)
六重 model-free 測試全過 → **F7 l=0° caveat 已拆, 真延展 CMB 結構**:
- T1 三地圖 0.5° = 353.0/353.1/353.2 (spread 0.06%)
- T2 多尺度: 353.0→235.4→78.5 (ratio 0.5/3.0=4.50 <5, 延展)
- T3 annulus 1-3°: peak-bg=+328.9μK > 3σ(252.2)
- T4 最近 A5 節點 #51 = 8.25° (O5 預期 8-9°)
- T5 |b|=37.9° 高緯
- T6 徑向 FWHM≈1.5° >> beam 0.5° (單峰平滑衰減, 排除點源)
詳見 docs/06_f7_foreground_diagnosis.md; scripts/14,15。F7 維持 🟡 候選
(仍需獨立 catalogue / 頻道殘餘圖先升至 ✅), O2 狀態維持 partial。

## 依賴
O2 ← cmb_cold_spot (冷斑 F₅ 閉合) → O_next (F₈ 搜索 / 尺度階梯-K_chain 閉合)

## ⚠️ 上游輸入身份（2026-11-06 修正，取代 11-04 caveat）

`a5_nodes.txt` = **精確 A₅ orbit**（保集旋轉群 |G|=60：72°×12 / 120°×20 / 144°×12 / 180°×15；orbit 傳遞 60/60），
圖 = **RID**（120 邊 / degree 4），即 IDCM 選圖（O217：88 = 2N_d → 唯一 (E=120, tri=20, mono=32)）。
11-04「非真 A₅ orbit」與 P4 `docs/54` §1.2「`a5_nodes_true` 偏差 21.4° 不是 orbit」**兩者判據有誤**：
以特定定向之 A₅ 子群作基準，而非點集自身之對稱群。δ3 四群／邊長 0.29% 分裂 = chiral 偏轉 2.6722° 之結構後果。
`a5_nodes_true.txt` 亦為合法 A₅ orbit（degree 3 / 90 邊），但**非** IDCM 選圖 ⟹ 本 O 節點結論**回歸 RID 正典**（`01_problem_record.md §F`）。

## 驗證四數（2026-11-06 RID 回歸後終值）
L1 **15/15 byte-identical**（01–08, 09c, 10–15, 19；各跑 2 次，rc 全 0）· L2 **53 keys**（原始 FITS 獨立重算）· L3 **15/15 claims** · audit **25 PASS / 0 FAIL / 0 WARN**（×2 identical）· 負控制 **4 注入全咬**（rc≠0）
作廢工件（不入跑集，保留歷史）：`17_true_orbit_coloring.py`、`18_crosscheck_coloring_vs_p4.py` ＋ `o2_true_*` 資料檔
