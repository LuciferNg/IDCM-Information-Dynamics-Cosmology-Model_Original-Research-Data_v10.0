# O79 — SESSION START

> **Session**: 2026-08-25 起 (由 O72 H9 移交)｜**前輪收尾**: 2026-12-17｜**本輪審計**: 2026-12-19
> **狀態**: 🟡 **部分閉合** — 預言性分類已閉合；A1 待上游 O11 重算
> **register**: `state=partial verdict=partial`（待承接 0，inbound handoff 0；已派 2 條）

---

## 定位

IDCM 全部閉合條目之預言性審計：逐條判定「閉合前已有書面預言 (blind prediction)」抑或「閉合後貼標籤 (post-diction)」，
並審計 O73 七個可證偽預言 (P1–P7) 之真實預言性。

判別框架：`A` TRUE blind 已確認｜`B` 真預言等數據｜`C` post→已轉可證偽｜`D` 純 post｜`E` 預言已撤銷。

## 現行狀態快照 (2026-12-17 重算 · 2026-12-19 覆核無變)

```
21 條目分類:  A 3 ｜ B 5 ｜ C 7 ｜ D 2 ｜ E 1 (B6 撤銷) ｜ 待重算 1 (A1)
事前書面預言 (A+B) = 8/21 (38%)
可證偽判準 (A+B+C) = 15/21 (71%)

O73 七預言:
  P4 CMB 全實驗 67.41      🟢 已驗證
  P5 θ* = 7π/2112          🟢 升級已驗證 (四實驗 <0.5σ; 原 4.76σ 係 decimal 錯位)
  P6 兩簇張力              🟢 已驗證
  P7 ω_ring 三重鎖定        🟢 已驗證 (重構後 dev +0.023%)
  P1 MCP 距離層            🟡 已重述為「距離符合 D_app(ℓ)」; 實證受 A1 污染
  P3 ngVLA                 🟡 H₀ 語言降級, 須改距離表述
  P2 NGC 4258 v_pec        🟡 定義衝突 (M25 262 vs 預言 130 km/s)
```

## ★ 2026-12-17 核心發現（上游漂移重算）

```
O169 (2026-09-15) 證偽舊伸長律 E = 1+2φ⁻¹ℓ (DESI DR2 D_M×6 排除 4.88σ)，
而本 O 之 A1 及 O11 scripts/03 Mendeleev 測試仍建基於該律。

O79 以現行律 E = ℓ + 1.11911398 獨立重算 (scripts/04, mpmath dps=50):
  χ²(5 星系, 排 NGC 4258): 舊律 5.001 (1.000/dof) → 現行律 21.779 (4.356/dof)
  χ²(6 星系):              舊律 265.594        → 現行律 709.304
  驗機: 舊律重算 265.59 ↔ O11 記錄 265.6 ; 5.001 ↔ O73 引用 5.02 (同一算法已證)

⟹ A1 由 🟢 TRUE blind 降為 🟡 待重算 (屬 O11)。
```

## 剩餘開放 (殘留台帳, 詳根檔 §六)

| # | 殘餘 | 級 | 歸屬 |
|:-:|:-----|:--:|:-----|
| KT1 | A1 新律 χ²(5)/dof=4.36 之 MC null + 協方差完備化 | 🔴 | O11 |
| KT2 | NGC 4258 v_pec 262 vs 130 定義裁決 | 🟡 | O11 / O73 |
| KT3 | Σm_ν 非 ΛCDM 判據 (KATRIN < 0.3 eV / 0νββ) | 🟡 | O71 |
| KT4 | Nyquist 餘 3.68% 張力 | 🟡 | O169 |
| KT5 | 上游改判即重跑 `scripts/04` | 🟡 | 本 O (方法債) |

## 已派 handoff

- **O79 → O11**：Mendeleev 測試用已證偽律；A1/B1 之 χ²(5)=1.00/dof 須以現行律重算 (4.356/dof)；NGC 4258 於兩律下皆 >16σ，排除理由須重論證
- **O79 → O76**：`docs/01_problem_record.md` 之註記狀態（派出時為未註記舊模板）；**2026-12-19 覆核：O76 docs/01 已於 2026-12-17 13:52 更新為 4844 B，載「核心閉合」×3 與 Pantheon χ² 2006 → 該 handoff 之故障描述已失效，保留作時序記錄，O76 端可自行關閉**

## 本輪審計 (2026-12-19)

### A. E: 2026-12-05 備份比對（唯讀，零寫入 E:）

```
E: 樹頂 mtime = 2026-12-06 02:40:06
E: 10 個檔案，全部存在於正典版；正典另多 10 個檔 (final_result / README /
   scripts/04-06 / data/04-07) —— E: 從未有過，非遺失
逐行包含性: docs/01_problem_record.md 0 缺行
            docs/01_closure_record.md 0 缺行 (append-only 紀律成立)
            01_problem_record.md 缺 2 行 (狀態行 🟢→🟡、標題「關鍵結果」→ 歷史節) —— 屬刻意取代
scripts/02 與 E: 逐 byte 完全相同；scripts/01、03 之差異全部為修正
  (mtime→content_date、O73 docs/03→13、硬編檔檢→動態 glob)、實質檢查 4/4 保留
★ E: SESSION_START.md sha256 = 198ce23d… = 2026-12-17 由 cache 追回之原文
  ⟹ 追回版獲獨立備份 byte-exact 證實
```

### B. 四件套污染審計（`scripts/06`）

揪出並修復 4 缺陷：①`01_problem_record.md` 狀態行 🟢 與 register `partial` 矛盾；②README/final_result 漏引 KT5；
③舊分類缺「已作廢·禁引用」護欄；④`final_result.md` 關鍵公式違 RESULT_TEMPLATE 規則 3（版本對照）。
備份缺口已補：pre-patch 備份 7 條（含 E: 證實之原文追回檔）。

## 驗證 (可重跑)

```bash
cd open_problems_fresh/o79_postdiction_vs_prediction
for s in scripts/0*.py; do /usr/bin/python3 "$s"; done
# 01 33/33 · 02 13/13 · 03 68/68 · 04 40/40 = 154/154 PASS  (05/06 審計支另計)
```

## 相關資源

```
- final_result.md              ★ 當前結果態 (零歷史)
- docs/01_closure_record.md    ★ 主審計 + §十三 上游漂移更正總表
- 01_problem_record.md         正典 (問題陳述 / 時序索引 / 現行判詞 §五 / 殘留 §六)
- docs/01_problem_record.md    ⚠️ 本檔作廢 (已併入根檔)
- O72 docs/06 P1-P8 · docs/12 H9 · docs/19 A4   來源移交
- O73 docs/11 P1-P7           7 預言原文 + 其後 4 輪上游更正
- O169                        舊伸長律證偽 (本輪根本上游)
- O167 docs/02                O73 P5 誤差 10× 修正來源
```
