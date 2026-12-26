# O21 推導四 — 三地圖交叉驗證（SMICA × NILC × Commander）

> **推導次序**: 4／5 ｜ **腳本**: `scripts/03_cross_map_verify.py` ｜ **數據**: `data/cross_map_verified.json`
> 本檔按七段格式：問題 → 前設 → 推導步驟 → 數值 → 驗證 → 判詞與殘留 → 檔案索引

---

## 一、問題

Node 9 之 −106.99 μK 是否**真實 CMB 結構**，抑或 Planck component-separation 方法之 artifact？

IDCM skill §12 判據：**只在單一 component-separation 方法出現之結構係 separation artifact，非 CMB 物理** ⟹ 必須跨方法驗證。若三方法（SMICA／NILC／Commander）一致，則屬真實結構；若只有 SMICA 出現，則 H3（前景／artifact）成立。

---

## 二、前設（附來源）

| # | 前設 | 來源 |
|:-:|:---|:---|
| P1 | SMICA 4.17° 平滑地圖（RING） | `o5_catalog_compare/data/smooth_cache/smica2_smooth4.17.fits` |
| P2 | NILC 原始 I-map（**NESTED** ordering） | PLA `COM_CMB_IQU-nilc_2048_R3.00_full.fits`（下載 1536 MB）→ `/tmp/nilc.fits` |
| P3 | Commander 原始 I-map（**NESTED** ordering） | PLA `COM_CMB_IQU-commander_2048_R3.00_full.fits`（下載 1536 MB）→ `/tmp/commander.fits` |
| P4 | 60 節點座標（ICRS → Galactic） | `cmb_cold_spot/data/a5_nodes.txt` |
| P5 | 判據門檻（skill §12） | spread <5% = 🟢🟢 確認；5–20% = 🟡 邊緣；>20% = 🔴 無效 |

**關鍵前設（skill 明文坑）**：NILC／Commander 為 **NESTED** ordering，必須 `hp.read_map(..., nest=True)` → `hp.reorder(..., n2r=True)` 才可 `hp.smoothing`。若漏 reorder，像素值錯 10×（skill 記錄：Commander 熱點讀 −114.5 而非 +428.0）。

---

## 三、推導步驟（逐式）

**步驟 1 — NILC／Commander 讀取（含 NESTED → RING）**

```
m_nilc_raw = hp.read_map("/tmp/nilc.fits", field=0, nest=True)
m_nilc_raw = hp.reorder(m_nilc_raw, n2r=True)          # NESTED → RING（必須）
m_cmd_raw  = hp.read_map("/tmp/commander.fits", field=0, nest=True)
m_cmd_raw  = hp.reorder(m_cmd_raw, n2r=True)
```

原始 std：NILC 108.7 μK、Commander 334.5 μK（Commander 高 std 反映其 NESTED 大尺度結構；平滑後回落）。

**步驟 2 — 統一平滑至 4.17° FWHM + remove_dipole**

```
σ_rad = radians(4.17°) / (2√(2 ln 2)) = 1.7708° = 0.030910 rad
∀ map ∈ {NILC, Commander}:
   m_smooth = hp.smoothing(m_raw, sigma=σ_rad)
   m_final  = hp.remove_dipole(m_smooth)
```

SMICA 已存在預平滑 cache（同 4.17° 口徑），只做 `remove_dipole`。

平滑後 std：SMICA 44.3／NILC 44.2／Commander 45.0 μK ⟹ 三圖同尺度同統計量級 ✅

**步驟 3 — 60 節點抽值**

```
∀ map:  pix = hp.ang2pix(nside=2048, l_gal, b_gal, lonlat=True)
        T_j = m_final[pix_j] × 1e6          # μK
```

**步驟 4 — 判據計算**

```
spread(map set, node k) = max(T_k) − min(T_k)
spread_pct = spread / |mean(T_k)| × 100
rank_k(map) = #{j : T_j < T_k} + 1
corr(map_A, map_B) = Pearson over 60 nodes
```

**步驟 5 — 結果 cache 化**

平滑後地圖寫入 `o5_catalog_compare/data/smooth_cache/nilc2_smooth4.17.fits`、`commander_smooth4.17.fits`（供重跑免再 smooth 2×2 GB）。

---

## 四、數值（現行 canon）

**Node 9 @ 4.17° 三地圖**：

| 地圖 | Node 9 (μK) | Node 0 (μK) | Rank 9 | Rank 0 | 60-node σ |
|:---|:---:|:---:|:---:|:---:|:---:|
| **SMICA** | **−106.992** | −134.189 | 3/60 | 1/60 | 45.806 |
| **NILC** | **−107.211** | −134.088 | 3/60 | 1/60 | 45.624 |
| **Commander** | **−104.474** | −133.322 | 3/60 | 1/60 | 46.022 |
| **Spread** | **2.737 μK = 2.58%** | 0.867 μK = 0.65% | — | — | — |

**判據判定**：
- Node 9 spread = **2.58% < 5%** ⟹ **🟢🟢 三地圖一致**
- Node 0 spread = **0.65% < 5%** ⟹ **🟢🟢 三地圖一致**
- Rank 一致性：三圖皆 Node 9 = 3/60、Node 0 = 1/60 ⟹ 排序完全一致 ✅

**60 節點相關性**：

| Pair | r |
|:---|:---:|
| SMICA × NILC | **0.9993** |
| SMICA × Commander | **0.9975** |
| NILC × Commander | **0.9951** |

三對相關皆 > 0.995 ⟹ 三方法重建之天空溫度場實質同一（此亦係 NESTED→RING 修正正確之驗證：若漏 reorder，skill 記錄相關係跌至 −0.144）。

---

## 五、驗證

| 檢查 | 方法 | 結果 |
|:---|:---|:---|
| SMICA node9 | `06_doc_chain_verify.py` C1 | −106.9923 vs −106.9923 ✅ |
| SMICA node0 | C2 | −134.1893 ✅ |
| NILC node9 | C3 從平滑 cache 重讀 | −107.2108 ✅ |
| NILC node0 | C4 | −134.0877 ✅ |
| Commander node9 | C5 | −104.4736 ✅ |
| Commander node0 | C6 | −133.3224 ✅ |
| Rank 一致 | C7/C8/C9 | 三圖皆 3/60 ✅ |
| Spread μK | C10: 2.74 ± 0.05 | 2.7372 ✅ |
| Spread % | C11: 2.58 ± 0.1 | 2.5768 ✅ |
| 相關 SM×NL | C12: ≥0.9993 | 0.9993 ✅ |
| 相關 SM×CM | C13: ≥0.9975 | 0.9975 ✅ |
| 相關 NL×CM | C14: ≥0.9951 | 0.9951 ✅ |

**與 O5 首輪對照**（`o5_catalog_compare` `11_node9_crossmap.py`，3.0° 平滑）：

| 尺度 | SMICA | NILC | Commander | spread |
|:---|:---:|:---:|:---:|:---:|
| O5 @ 3.0° | −110.6 | −110.8 | −107.9 | 2.6% |
| **本輪 @ 4.17°** | **−106.992** | **−107.211** | **−104.474** | **2.58%** |

兩尺度 spread 一致（2.6% vs 2.58%）⟹ 跨尺度穩健 ✅

---

## 六、判詞與殘留

**判詞**: Node 9 之 −106.99 μK 在 SMICA／NILC／Commander **三獨立 component-separation 方法**下一致（spread **2.58%**，rank 3/60 三圖相同，60 節點相關 ≥0.9951）⟹ **真實 CMB 結構**，非 separation artifact。**H3（前景污染）🔴 排除**。

**殘留**: 無。NILC／Commander 4.17° 平滑版本已 cache 化（`o5_catalog_compare/data/smooth_cache/`），重跑無需再下載或再 smooth。

**注意（依賴外部）**：`/tmp/nilc.fits` 與 `/tmp/commander.fits` 為 symlink → `o2_hot_spot_levels/data/maps/`。WSL 重啟清 `/tmp` 後需重建 symlink 或從 PLA 重新下載（命令見 `README.md` §重跑指令）。

---

## 七、檔案索引

- 腳本：`scripts/03_cross_map_verify.py`
- 數據：`data/cross_map_verified.json`
- 首輪快照（僅 SMICA，已被本輪取代）：`data/cross_map.json`
- 輸出 cache（外部目錄，唯讀寫入）：`o5_catalog_compare/data/smooth_cache/nilc2_smooth4.17.fits`、`commander_smooth4.17.fits`
- 輸入來源：PLA `COM_CMB_IQU-nilc_2048_R3.00_full.fits`、`COM_CMB_IQU-commander_2048_R3.00_full.fits`（各 1536 MB）
- 核對：`scripts/06_doc_chain_verify.py`（C1–C14）
- 報告：`02_results.md` §4、`final_result.md`、`problem_start.md` §二（缺口 3）

---

## 附註 — 方法邊界（2026-12-26 收尾輪 append，原文未改）

**⚠️ 「三獨立」措辭範圍收窄**：本檔 §一／§六 稱 SMICA／NILC／Commander 為「三獨立 component-separation 方法」。此措辭在**算法層**正確（三者用不同 component-separation 原理），但在**數據源層不獨立** —— 三者皆源自**同一 Planck 頻率數據集**（Planck PR3 HFI/LFI 頻段圖）。

⟹ 三地圖一致（spread 2.58%）所能排除者僅為：
- ✅ **component-separation 算法 artifact**（單一方法之方法論偏差）
- ❌ **不能排除 Planck 儀器共同系統誤差**（頻段校準、beam、mask、gain 等）—— 此類誤差對三方法**同向**貢獻，相關性 0.995+ 本身即其表徵（見 O23 `XM1`：三圖同源 Planck ⟹ 共同系統誤差不可用此法排除）

**判詞影響**：H3 之判定由「前景污染 🔴 排除」收窄為「**separation artifact 🔴 排除；Planck 共同系統誤差 ⚪ 未排除**」。主判詞（H1 透明框架 🟢 / H2 拓撲 🔴）**不受影響** —— 因兩者皆為 node 9 溫度之統計性質判定，與數據源獨立性無關。

**承接之殘留**：O23 審計輪（2026-12-26）之 `XM3` 項明確列「屬 O19／O21 域」⟹ 本記錄承接為 **QA6**（見 `problem_start.md` §四）：以非 Planck 數據（WMAP／SPT-3G／ACT DR6）獨立重驗 node 9 之冷溫度。