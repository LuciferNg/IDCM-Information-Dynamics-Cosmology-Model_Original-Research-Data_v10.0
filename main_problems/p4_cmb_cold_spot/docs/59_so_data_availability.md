# 59 — SO 數據可用性實查（2026-11-05）— 預註冊未觸發

## 狀態: 🟡 **SO 已上線，但預註冊檢驗仍未可執行（NOT_READY）**

> 本檔**不修改** `docs/58`（已凍結）。僅記錄凍結後之數據可用性事實。

日期 2026-11-05 20:13 · scripts/90

---

## 一、查證結果

| 渠道 | 狀態 | 能否用於本預註冊 |
|:--|:--|:--|
| `data.simonsobservatory.org` | 已上線，列出 Hippo / Depth-1 / MapCat | — |
| **Hippo**（SO 核心數據湖）| 需 **API key**（SO identity service 註冊）| ❌ 未取得憑證 |
| **Depth-1** | 目前提供嘅係 **ACT** depth-one 地圖（SO 稱「為首次發布作準備」）| ❌ 單次觀測 ≈1% 天空 |
| **MapCat**（SODACAN bucket）| 可下載（294.3 MB SQLite）| 見下 |

### 1.1 MapCat 實測（2026-11-05 20:13）

```
depth_one_maps      = 31,261
atomic_map_coadds   = 0        ← 巡天級 coadd
depth_one_coadds    = 0        ← 同上
頻率                = f030, f040, f090, f150, f220
VERDICT             = NOT_READY
```

**兩張 coadd 表皆為 0 行** ⟹ 目錄中只有單次觀測地圖，**無任何巡天級合成圖**。

---

## 二、為何 NOT_READY（按 docs/58 §七 寫死之規則）

預註冊要求：
- 60 個節點分佈**全天**（|b| = 3.7°–76.8°，橫跨南北）
- 只採用兩端 ≥95% 有效積分之邊
- 有效節點 **< 40 ⟹ VOID(coverage)**

而 depth-one 地圖每次覆蓋 ≈1% 天空 ⟹ 單張圖最多覆蓋 0–2 個節點，組合 31,261 張亦需先做 coadd
（且 ACT 觀測區域不覆蓋全天）。**在無 coadd 之前，本檢驗必然 VOID。**

---

## 三、觸發條件（客觀、可自動檢查）

`docs/58` 之檢驗可執行 ⟺ **同時**滿足：

1. MapCat（或 Hippo）出現 **coadd** 條目（`atomic_map_coadds` 或 `depth_one_coadds` > 0）
2. 該 coadd 覆蓋 **≥ 50% 天空**（保證 ≥ 40 個節點有效）
3. 含 **f090 或 f150** 溫度圖（`docs/56` 證 CMB 主導且 dust 反號）
4. 有對應 beam 與 mask 產品

**自動監測**：`scripts/90_so_data_watch.py`（每次 append 至 `data/so_data_watch.txt`，保留歷史）。

---

## 四、現階段可以做與不可以做

| 可做 | 不可做 |
|:--|:--|
| 定期跑 `scripts/90` 監測（零成本）| 在 depth-one 上跑預註冊統計（必然 VOID）|
| 用 ACT DR6 公開 **bandpowers** 做獨立交叉檢查（但 ℓ<100 靈敏度差）| 用 ACT DR6.02 圖做 60 節點採樣（僅 ~40% 天空且低 ℓ 差）|
| 向 SO 申請 Hippo API key（若具合作者身份）| 假設「SO 上線 = 數據可用」|

---

## 五、時間線（已核實）

```
2025-03   SO LAT 首光
2026-01   SO 簡報：目標「first data release as early as this fall」
2026-08   SPIE：全系統運行，「initial science publications and data products advancing rapidly」
2026-10-22 官方公告：四鏡全部上線，進入科學運行
2026-11-05 本檔：SO 自有數據仍未公開；MapCat 僅 ACT depth-one，coadd 表空
```

**預期**：SO DR1 若於 2026 秋末至 2027 初發布，屆時跑 `scripts/90` 應見 coadd > 0，
即可按 `docs/58` 凍結管線執行（只換輸入圖）。
