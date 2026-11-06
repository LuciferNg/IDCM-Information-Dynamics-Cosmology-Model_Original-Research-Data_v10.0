# P4 — cmb_cold_spot（CMB 大冷斑：拓撲干涉節點）

## 狀態: 🟡 **partial — 結構確定，CMB 統計信號 ~1σ（GRF null）；開放 5 項（4 等數據 · 1 等上游場模型）**

> ⚠️ **2026-11-05 修正**：原 2.51σ 為 **permutation null artifact**（該 null 固定節點值 ⟹ 抹掉宇宙方差）。
> 以 GRF null 重算（三條獨立路徑）得 **2D(S2+S3) = 0.88 ~ 1.03σ** ⟹ **與隨機不可區分**。
> 見 `docs/55_grf_null_correction.md`。儀器/方法雜訊已排除（差圖僅佔 1.7%）。

2026-11-06 階段收尾（第二輪）定稿 · register `P4` verdict = `partial` · 審計 `docs/68`（第三輪）· 收尾 `docs/70` · **先讀 `docs/69`**（為何 N=60 不能出 5σ）

---

**階段性收尾（2026-11-05 11:22）**：四數 `L1 9/9 · L2 29/29 · L3 31/31 · audit 10/10`；
**5 個開放碼（SG1/LD1/CI1/ND1/GF1）** 全部保留並帶重開觸發器；OR1／EG1／ER1／ER2／**OR2** 已關閉（見 `docs/63`／`67`／`62`／`61`／`73`）。
⚠️ **GF1 係唯一非「等數據」項**：缺全域場 `L(n̂)` ⟹ 一切 CMB 統計上限 = 60 dof（`docs/73` §3–4）。
報告 `docs/53_stage_closeout.md`。verdict 維持 `partial`，未封死。

**預註冊已凍結（2026-11-05）**：SO 四鏡全部上線（2026-10-22），但 **DR1 未公開**；
管線 `scripts/89_prereg_pipeline.py`（SHA256 `55d820e4…`）已凍結，判決規則寫死於 `docs/58`。
數據落地後只換輸入圖，其餘不得更動。

## 一句話

冷斑 (209°, −57°) 嘅**觀測事實**與 IDCM 選圖（**Rhombicosidodecahedron**，60v/120e/62f）已閉合；
帶 φ 嘅結構（五邊形面／對角線／邊）在 CMB 有五數據集一致的弱信號（2.0–2.2σ，聯合 2.51σ），
**但經 56 次多重比較校正後不顯著**。5σ 在現有數據下證明不可達（宇宙方差 + 60 節點固定）。

---

## 🟢 已閉合

| 項 | 內容 |
|:--|:--|
| 冷斑觀測 | (209°, −57°)、−134.19 μK、R8 = 4.17°（Planck ×4 + WMAP 一致）|
| 位置結構 | (180+L₇, −(44+F₇)) |
| 尺度 | ℓ = 44 = 2N_d（2%）|
| **真圖 = RID** | V=60/E=120/F=62（20Δ+30□+12⬠）、degree 4、χ=2、NN 26.091319° 單值 |
| 圖唯一性 | O217：8 腔室類唯一 ⟹ 頂點傳遞 ⟹ degree 4 ⟹ 唯一 RID 型 |
| **五邊形對角/邊 = φ = 1.618034** | 球面精確（6 位）；等邊 26.1664°、等角 112.316° |
| 四邊形結構 | 30 個四邊形 = 兩五邊形各佔 2 角之橋；4 邊 = 2 鄰五邊形 + 2 鄰三角形 |
| 非 artifact / 非前景 | 四 foreground 方法 + WMAP + 官方 mask（乾淨邊更強）|

## 🟡 弱信號（著色無關，穩健）

| 統計量 | z（五數據集） |
|:--|:--:|
| S2 五邊形面 | +2.02 ± 0.19 |
| S3 五邊形對角線（φ） | +2.03 ± 0.14 |
| S7 五邊形邊 vs 其他 | +2.20 ± 0.07 |
| S4 四邊形對角線（√2 對照） | −0.11 ± 0.07 |
| **S2 + S3 聯合** | **2.51σ**（p = 0.0120，Bonferroni(56) = 0.673）|

φ/√2 分界方向成立；chirality 必要（achiral 弱 2.1×）。

## 🔴 已撤回（不得引用）

3.69σ / 3.61σ / 3.49σ / 2.6σ（皆源自依賴 BFS 著色之 S1/S5，30 個等價著色）
· truncated dodecahedron 為真圖 · 「a5_nodes 非真 A₅ orbit」· ε⁵/8 = Planck RMS
· δ = 2.6722° 可反推 · 9 模式 · 全圖 Voronoi · 角平分線含 φ · 域壁等溫線 · 沿線剖面 · 信號尺度 = 2N_d

完整清單見 `docs/71`（腳本／文檔／產物對賬）· `final_result.md`。

---

## 責任邊界

| 命題 | 負責 |
|:--|:--|
| ① 真圖身份（RID + chiral 2.6722°） | **O137** `open_problems_fresh/o137_cy3_topological_resonance/docs/28_rh_vs_chiral_orbit.md` |
| ② 圖唯一性（4-正則 ⟹ RID） | **O217** `four_regular_necessity` |
| ③ CMB 對應 | **P4**（本 O）|

## 殘餘（全部需外部）

1. **5σ** — 宇宙方差硬牆；達標需信號 ×3.6 或樣本 ×6.4（圖只有 120 邊）⟹ 現有數據已榨乾
2. **SO DR1**（2026–27）/ **LiteBIRD**（2030s）
3. **Planck 透鏡勢** — 三渠道 404；ACT DR6 lensing 僅 40% 天空不適用
4. **O182 88-格其他統計量** — 需協調（同源性已確認）

---

## 檔案導航

```
final_result.md          # 現行結果（四態總表）
docs/34_rid_correction.md              # 換錯圖之權威修正
docs/46_pentagon_structure.md          # 五邊形/四邊形結構 + φ 精確
docs/48_root_dependence_retraction.md  # 3σ 撤回（根依賴）
docs/49_coloring_free_final.md         # 現行定稿（2.51σ）
docs/50_snr_hard_limit.md              # SNR 硬牆診斷
docs/51_audit_20261105.md              # 全鏈審計
docs/35_responsibility_coverage.md     # 責任矩陣
```

**已廢／歷史**：`docs/31`（最終判定）、`docs/32`（killer test）、`docs/42`/`43`/`45`（3.xσ，已加撤回 banner）、
`data/a5_nodes_true.txt`（truncated dodecahedron，換錯圖產物）

---

## 執行注意

- Python：`/usr/bin/python3`（`python3` 係 miniforge，缺 numpy）
- 全圖 2 GB：`main_problems/p14_global_routing_table/data/planck_pr3/{commander,smica2,sevem,nilc}.fits`
- WMAP：`data/external/wmap_ilc_9yr_v5.fits`（mK，×1e3）
- nside 64 快取**只可用於剖面形狀**，不可用於顯著度（像素化增噪，z 1.52 vs 1.40）
- `hp.ud_grade` 回 `MaskedArray` ⟹ 必須 `np.asarray(...)` 再 `np.save`（否則 128-byte 空檔）
- 統計量必須對**圖的自同構不變**：BFS 著色有 30 個等價解