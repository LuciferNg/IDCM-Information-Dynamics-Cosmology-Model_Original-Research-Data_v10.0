# Euclid DR1-Foundation 對 P12 阻塞嘅評估 — 2026-11-15

> 觸發：2026-11-12 Euclid DR1-Foundation 發佈。問題：P12 原阻塞（60 節點 A₅ 獨立方向檢驗，
> 「需 Euclid DR1」）是否變得可推？
> 方法：官方 DR1 memo（EUCL-EST-ME-8-020 v1.3, 2026-09-22）＋ 本機既有覆蓋圖結果（O179
> `data/09_euclid_coverage.json`, nside=8192）＋ P5 `data/euclid_dr1_route4_20261114.json`。
> **全部數字有檔可查，無估算。**

## 一、DR1-Foundation 實際內容（官方 memo）

| 項 | DR1-Foundation（2026-11-12，已出） | 完整 DR1（2027 年中） |
|:--|:--|:--|
| 覆蓋 | WS **1900 deg²**（北 ~500 / 南 ~1400）＋ deep fields | 同區（無 reprocess） |
| 產品 | LE1 全部 ＋ WS LE2/LE3 **除 §3.2.7** | 加 **§3.2.7**（clustering / WL 高階產品）|
| 目錄 | >900M 星系、~15,000 強透鏡候選、>60M quasar 候選、>160M 光譜 | 加 shear（LensMC/MetaCal 類）＋ LE3 增值目錄 |
| Cluster catalog | **無**（LE3 增值目錄屬 §3.2.7） | 有 |
| WL / 暗物質示蹤 | **無** | 有 |

⟹ P12 兩個相關預言嘅數據需求：
「節點核心真空」需要星系團／星系密度目錄；「暗物質示蹤集中喺節點」需要 WL shear —— 後者要等 **2027-06**。

## 二、60 節點覆蓋實測（決定性）

由官方 coverage map（nside=8192；量得面積 2108.5 deg²）直接查 60 個 A₅ 節點：

| 節點 | RA | Dec | cov_frac |
|:-:|:--|:--|:-:|
| **34** | 226.75 | +74.16 | **1.000** |
| **58** | 93.29 | −35.74 | **1.000** |
| 其餘 58 個 | — | — | **0.000** |

- **覆蓋 2/60**（完全 2、部分 0）。
- 獨立核對（P5）：4.61% 天空 → E[nodes] = **2.76**，P(0 nodes) = 6.3% —— 同實測 2 一致。
- **DR1 Complete（2027-06）面積仍然係 1900 deg² → 仍然只有 2 個節點。**
- Euclid 全寬場 14,000 deg²（34% 天空）→ E[nodes] ≈ **20**，永遠唔會覆蓋全部 60 個。

⟹ **結構性結論：以 Euclid 做「60 節點」檢驗由一開始就不可行**（全天空目錄才做得到；
PSZ1/PSZ2/MCXC/Abell 已做過，DESI CluMPR 第 5 重已做）。

## 三、新解鎖嘅嘢：2 節點 pilot（探索性，非預註冊）

| 能力 | 狀態 | 條件 |
|:--|:--|:--|
| 星系密度 vs 節點核心（node 34/58） | 🟡 可做 | Euclid MER/PHZ 目錄 |
| 30M 星系 cap 4.5° 泊松噪聲 | ~0.02% | 非限制因素 |
| 真實限制 | **宇宙方差**（4.5° 尺度 σ_LSS ~10%）＋ mask 邊緣 | 效應 22%（PSZ1 4.5° 相對缺額）→ 2 節點合併約 **2–3σ**，唔會係 5σ |
| 星系團目錄 | 🔴 無（DR1-F 冇 cluster catalog） | 需自行 group finder 或用星系密度代替 |
| WL / 暗物質示蹤 | 🔴 無 | 2027-06 |
| 目錄可達性 | 🟢 已實測 | IRSA TAP 首日 timeout；**HATS partitions 可下載**（O179 11-13 已取得 node34 1.35M rows / 3.07 deg²、node58 26k rows / 0.060 deg²）|

⚠️ **面積陷阱**（O179 實測）：HATS partition 佔用面積 ≠ healpix 像素名義面積（node34 vs node58 差 51×），
密度必須用 occupied nside=4096 pixels 計。

## 四、判決

```
🔴 P12 原阻塞（60 節點 A₅ 獨立方向檢驗）: 未解除 —— 覆蓋 2/60，且 Euclid 全期最多 ~20 節點。
🟡 新增: 2 節點探索性 pilot（星系密度；無 cluster catalog、無 WL）；合併功效 ~2–3σ，非 5σ。
🔴 「暗物質示蹤集中喺節點」: 仍卡 —— 需 WL，等 2027-06 完整 DR1。
🟢 框架更正: 「60 節點」檢驗屬全天空目錄（已做 4 目錄 + DESI 第 5 重）；
   Euclid 角色 = 獨立 tracer 交叉驗證（2 → ~20 節點），唔係 60 節點載體。
```

## 五、Pilot 結果（已執行，2026-11-15 → docs/10）

2 節點 pilot 用 Euclid MER `skymap`（nside=64）星系密度：
- **node 34**（內圈可用 90%）：ratio ρ(0–4.5°)/ρ(6–9°) = **0.9992**，z = **−0.23** → **無凹陷**
- node 58：內圈只有 33% 可用（近邊界）→ 不採用（ratio 1.146, z=+2.14）
- 合併可用節點 n=1 → z = −0.23 ⟹ **NULL**（星系密度見唔到節點核心真空；唔可否證 docs/05，唔同 tracer）
- 詳 `docs/10_euclid_node_pilot.md`、`data/euclid_node_pilot.json`

## 六、建議下一步（未執行）

1. **pilot（可即刻做，1–2 日）**：node 34/58 各取 4.5° 內 Euclid 星系密度 vs 同 survey 隨機對照
   （mask-aware、occupied-area 校正）；報 2 節點合併 z，明確標「探索性、非預註冊」。
2. **正式檢驗**：等 r_d 全天空 cluster 目錄更新（eRASS1 / DESI DR2 cluster）或完整 DR1 WL。
3. P5 route-4 里程碑措辭由「60 節點」改為「全天空 N 節點 + Euclid 子樣本交叉」—— 已 register handoff。

---
*P12 docs/09 · 2026-11-15 · 來源：ESA memo EUCL-EST-ME-8-020 v1.3；O179 data/09_euclid_coverage.json；P5 data/euclid_dr1_route4_20261114.json*