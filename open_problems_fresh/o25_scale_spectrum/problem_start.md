# O25 — 問題起始狀態 (problem_start)

**狀態**: 🟢 已閉合（本檔為問題入口；活文檔時序索引見 `01_problem_record.md`）

**PID**: v10.0/O25 ｜ **建立**: 2026-08-17 ｜ **最後同步**: 2026-12-26 ｜ **前身**: O3 衍生問題 O3-5（`o3_node_temperatures`）

---

## 一、問題陳述（原始）

CMB 節點溫度信號隨平滑尺度嘅完整表徵（0.5°–15°，三地圖）：
信號衰減係咪有結構？有冇特定尺度（例如 3°–5°）信號最強？衰減係咪 φ／ε 尺度？

（起始 prompt：`SESSION_START.md`「任務」節 — 用 O3 交接嘅 `/tmp/cache_o3/` 30 檔平滑 cache，提取冷熱差 ＋ ΔE0 比例 ＋ 極端行為 per 尺度）

### 起始時嘅已知事實

| 量 | 值 | 來源 |
|:---|:---|:-----|
| 冷斑 node0 4.17° | −134.19 μK | O3 |
| 冷斑 node0 10° | −68.8 μK（衰減一半） | O3 |
| 對徑 node57 4.17° / 10° | +8.21 / +5.5 μK | O3 |
| 冷熱差 4.17° / 10° | −22.3 / −12.5 μK | O3 |
| ΔE0 比例（粗略 4 尺度） | 0.35–0.51 @ 3°–7° | O3 |
| 平滑 cache | SMICA/NILC/Commander × 10 尺度 = 30 檔 | O3 交接 |

**起始缺口**: 完整尺度譜未提取（只有 4 尺度）；衰減形式未定（單指數／冪律／雙指數）；ΔE0 尺度依賴未表徵；node9 大尺度行為未查；物理來源未評估。

---

## 二、閉合結果（對照起始缺口）

```
|ΔT(θ)| = 23.5·e^(−θ/0.667°) + 32.1·e^(−θ/8.32°) + 2.9 μK      BIC = −31.7 (勝單指數 +42.9)
主導權轉移：細尺度 #47 前景 → 中尺度 #0 冷斑 → 大尺度 #9 node9 (rank 1/60)
node9 大尺度冷區 → l=3 octupole 主導 (−30.0 μK @ 冷區中心, z=−2.04σ)，非 ISW supervoid
```

| 量 | 值 | 判定 |
|:---|:---|:-----|
| 冷熱差完整尺度譜 | 10 尺度 ＋ 7 延伸（0.3°–30°）× 3 地圖 | 🟢 |
| 衰減形式 | **雙指數** BIC=−31.7（win by +42.9 vs 單指數）| 🟢 |
| τ₁ | 0.667° = **2/3** = 44/66 = K_chain/K_tree（dev 0.15%，z=0.02σ）| 🟢 |
| τ₂ | 8.32° = **2×4.17°**（dev 0.19%）；17 尺度漂至 9.60 🟡 | 🟡 |
| ΔE0 比例 | **V 形**（數值可重現），最小值 5.0°（0.352），二次擬合 θ* = 6.13° | 🔴 **判否** — 只存在於組件分離地圖；raw HFI 100/143/217 GHz 方向相反（下游 O52 VERDICT_C）|
| ΔE0 大尺度 | 20° 回升 1.024（壓制消失）| 🔴 同上（並入 ΔE0 判否）|
| node9 @10° | −90.3 μK，**rank 1/60**（SMICA/NILC rank 1、Commander rank 2）| 🟢 |
| node9 區域 z | 10° −2.56σ ／ 15° −2.32σ ／ 20° −1.89σ | 🟢 |
| 全天空 20° 盤排名 | node9 **15/300**（z=−2.00σ）| 🟢 |
| 冷區中心 | **(197.74°, −20.26°)**，距 node9 18.89°、距冷斑 37.7° | 🟢 |
| 冷區中心模式 | **l=3 (octupole) 主導** −30.0 μK（z=−2.04σ）；減 l≤6 後完全消失（−2.1 μK）| 🟢 |
| l=3 軸 vs A₅ | 冷軸 (82.09°, +17.04°)；最近 node23 9.47°，**z=−0.18σ 冇對齊** | 🟢 判否 |
| 「熱環」真相 | 徑向峰 41–52°；**唔係 ISW supervoid 熱環**，係 l=3 冷熱邊界 | 🔴 原判修正 |
| 冷區中心 τ | 5 點線性 slope 1.20 μK/°，**τ≫33°**（非 K_tree 尺度）| 🟢 判否原假說 |
| Eridanus supervoid | 距冷區中心 29–42° ⟹ **排除同一結構** | 🟢 判否 |
| 單點極端性 | node9 單點 bootstrap z=0.06σ（唔顯著）；只有區域平均顯著 | 🟡 誠實邊界 |

**下游／外部**: E1 冷區中心 3D 空洞確認（DES/2MASS lensing）· E2 node9 冷帶 ISW 統計（Planck lensing）· E3 冷區中心 galaxy 欠密度（DESI/SDSS）— 三項只依賴外部數據，不構成 O25 未完成
**上游**: O3（溫度統計）· O5（第二冷結構 / NODE9_ANALYSIS）· O21（透明度框架）· O24（極端不對稱）· O26（對徑 r₀ 軸 106.06°）

---

## 三、驗證與文檔（最新 2026-12-26）

- 驗證（原輪）：`04_verify` **167/167** · `08_verify_supplement` **69/69** · `11_verify_discriminant` **9/9** · `17_verify_synthesis` **10/10** · `22_verify_final` **7/7** · `23_crosscheck` **15/15**（合計 277/277）
- 審計／裁定：`AUDIT_VERIFY_20261226.md` · `REGISTER_INBOUND_20261226.md`
- 結果全文：`final_result.md` · `02_results.md` · `03_supplement_large_scale.md` · `04_node9_literature.md` · `05_discriminant_tests.md` · `06_node9_synthesis.md` · `07_mode_structure.md` · `08_final_synthesis.md` · `09_verification.md`
- 輸入 provenance：raw 地圖唯讀 symlink 住 `data/raw_maps/`（`smica2.fits` 2.0 GB → `o2_hot_spot_levels/data/maps/smica2.fits`；`nilc.fits`/`commander.fits` 各 1.6 GB）；平滑 cache `data/smooth_cache_o3/`（30 檔，`scripts/rebuild_cache_o3.py` 生成）
- register：incoming **0**、待承接 **0**
- 四件套：`01_problem_record.md` · `SESSION_START.md` · `README.md` · `final_result.md`（＋ 本檔）

---

## 四、殘留現況（2026-12-26）

| # | 項 | 判定 | 歸屬 |
|:-:|:--|:--|:--|
| R1 | τ₂ 尺度依賴（10 尺度 8.32° vs 17 尺度 9.60°）| 🟡 未閉合（兩值各有結構支持：2×4.17 vs 15.11/φ）| 本 O |
| R2 | τ₁ = 2/3 = 44/66 嘅**結構導出**（現只係比例吻合）| 🟡 未導出 | 本 O |
| R3 | ΔE0 V 形 θ*=6.13° 結構來源 | ⚫ **自動消解**（V 形本身已由下游 O52 判為前景假象 ⟹ 無需結構導出）| — |
| R4 | #47 細尺度最冷（銀河盤 b=−8.6°）前景污染量化 | 🟡 部分（Welch 剔除後 p>0.08）| 本 O／前景分析 |
| E1 | 冷區中心 3D 空洞確認 | 🔴 需外部數據 | 外部（DES/2MASS lensing）|
| E2 | node9 冷帶 ISW 統計 | 🔴 需外部數據 | 外部（Planck lensing）|
| E3 | 冷區中心 galaxy 欠密度 | 🔴 需外部數據 | 外部（DESI/SDSS）|
| R5 | l=3 octupole 同 A₅ 晶格零對齊（z=−0.18σ）之**結構含義** | 🟡 已判否對齊；「為何 CMB 有 l=3 主宰而晶格不投影」未推 | 本 O |