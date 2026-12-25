# O5 輸入數據 provenance（README_input）

> 建立 2026-12-25（path-hygiene 2026-10-02 舊方法移交處理之一；append-only 新檔）
> 目的：記錄 O5 所有外部輸入之來源、指紋、位置（「輸入係乜」可審計）

## 1. 原始 CMB 全圖（唯讀外部輸入）

Scripts 透過 `RAW_DIR = _IDCM_REPO + '/main_problems/p14_global_routing_table/data/planck_pr3'`
讀取（_IDCM_REPO = repo 根，由 `__file__` 自動上尋）：

| 檔 | md5 | 大小 | nside / npix | 用途 |
|:--|:--|--:|:--|:--|
| `smica2.fits` | `ee2fc49a2eb70c2eca0d582e4aae5d05` | 2013.3 MB | 2048 / 50,331,648 | SMICA 主圖（field 0；RING）|
| `nilc.fits` | `59150071035f9ae32aa2cf0b53d911b0` | 1610.7 MB | 2048 / 50,331,648 | NILC 交叉驗證（field 0；NESTED → reorder）|
| `commander.fits` | `ec4430ebe4938e50ef8274e990e6f8ff` | 1610.7 MB | 2048 / 50,331,648 | Commander 交叉驗證（field 0；NESTED → reorder）|

- 相同副本（md5 逐一核對一致）：`open_problems_fresh/o4_fib_motivation/data/maps/smica2.fits`；
  `open_problems_fresh/o2_hot_spot_levels/data/maps/{nilc,commander}.fits`。
- **歷史（已修）**：2026-08-17 起 scripts 讀 `/tmp/smica2.fits` 等（tmp symlink）；WSL 重啟清 /tmp ⟹
  2026-12-25 發現 `/tmp/*.fits` 全失。已改讀上述 repo 內路徑（見 `../scripts/02/05/06/08/09/11/14`）。
- **重獲取**（若 repo 副本再失）：Planck Legacy Archive PR3 IQU 圖
  `COM_CMB_IQU-smica_2048_R3.00_full.fits`、`COM_CMB_IQU-nilc_2048_R3.00_full.fits`、
  `COM_CMB_IQU-commander_2048_R3.00_full.fits`。

## 2. 平滑 cache（派生）

`data/smooth_cache/smica2_smooth{0.5,1.0,1.5,2.0,3.0,4.0,4.17,5.0,7.0,10.0}.fits`
＋ `nilc2_smooth4.17.fits`、`commander_smooth4.17.fits`
— 由 raw 經 `hp.smoothing` + `hp.remove_dipole` 派生（float32 儲存；精度核對見 AUDIT_20260911 F3）。

## 3. 文獻目錄

`data/catalogs/`（7 篇論文 PDF + txt，2026-08-17 下載）：vielva2004、cruz2005（正確 ID astro-ph/0405341）、
cruz2006/2007/2008、gurzadyan2014、planck2013、planck2015xvi、hou2009。
萃取值 → `data/literature_catalog.json`。

## 4. 節點表（共享輸入）

`../cmb_cold_spot/data/a5_nodes.txt`（60 行 RA/Dec，md5 `2dcffb473cd34fa2eac54ff12f64dbe4`；
= HEAD 內容，= O137 chiral 60-orbit；判定見 `REGISTER_INBOUND_20261225.md`）。
