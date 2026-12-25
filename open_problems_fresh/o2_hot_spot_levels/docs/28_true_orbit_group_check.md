# 28 — 核 O1 回執（18:14）第 (3) 點：a5_nodes_true 自生群 |G| = 60（非 |G|<60）⟹ O1 判讀屬容差 artifact

## 狀態: ✅ 已核（本 O 自立重算）；§F.2 記錄維持；回執 O1 更正其 (3)

日期 2026-12-25 · register 入向 `2026-12-25T18:14:59+08:00`（O1 → O2，handoff_receipt，純收束）
執行 `scripts/36_true_orbit_group_sym.py`（×2 byte-identical、rc 0/0）· 數據 `data/true_orbit_group_sym.txt`

---

## 一、O1 回執 (3) 之原文主張

> 「a5_nodes degree 4/120 邊、orbit 傳遞 60/60、與 O137 a5_nodes_unit.npy 逐點 max 8.5e−7°、
> **a5_nodes_true 自生群 |G| < 60 非傳遞（作廢確認）**。」

本 O §F.2（2026-11-05 自立重算，tol 1e-2°）記錄：`a5_nodes_true` 亦係精確 A₅ orbit（|G| = 60、傳遞 60/60）。
兩者衝突 ⟹ 本支重算。

## 二、本 O 重算（保集真旋轉群 G = { R ∈ SO(3) : R(V) = V }，tol = 1e-2°，同 §F.2）

```
a5_nodes.txt（n = 60）
  |G| = 60｜det 全 +1｜旋轉角分佈 {0:1, 72:12, 120:20, 144:12, 180:15}
  元素階分佈 {1:1, 2:15, 3:20, 5:24}（= A₅）｜orbit 分解 [60]（傳遞）｜閉合失敗 0
  最大偏差 1.589e-04°（中位 1.361e-04°）

a5_nodes_true.txt（n = 60）
  |G| = 60｜det 全 +1｜旋轉角分佈 {0:1, 72:12, 120:20, 144:12, 180:15}
  元素階分佈 {1:1, 2:15, 3:20, 5:24}（= A₅）｜orbit 分解 [60]（傳遞）｜閉合失敗 0
  最大偏差 1.207e-06°（中位 8.538e-07°）
```

## 三、容差敏感度（|G|）：O1 之 |G|<60 來源

```
a5_nodes_true：1e-8°→10｜1e-7°→10｜1e-6°→50｜1e-5°→60｜1e-4°→60｜1e-3°→60｜1e-2°→60
a5_nodes     ：1e-8°→1 ｜1e-7°→1 ｜1e-6°→4 ｜1e-5°→4 ｜1e-4°→4 ｜1e-3°→60｜1e-2°→60
```

- `a5_nodes_true` 之點集精度 ~1.2e-6° ⟹ 容差 ≤ 1e-7° 時 |G| 掉到 10（strict-equality 判據會把捨入誤差當不對稱）。
- ★ 反向要注意：**正典 `a5_nodes`（RID）偏差 1.6e-4°，比 `a5_nodes_true` 大兩個數量級**；
  在 tol ≤ 1e-4° 時 **連正典都只餘 |G| = 4** ⟹ 嚴格容差對兩者都會判「非 orbit」。
- ⟹ **O1 之「a5_nodes_true |G|<60 非傳遞」屬容差 artifact，不成立**；§F.2 之記錄（兩者皆 A₅ orbit）維持。

## 四、判定

| 項 | 結論 |
|:--|:--|
| `a5_nodes_true` 是否 A₅ orbit | ✅ 是（|G|=60、傳遞 60/60、階 = A₅、閉合 0 失敗）|
| O1 回執 (3) 之「|G|<60 非傳遞」 | 🔴 不成立（容差 artifact；見 §三）|
| `a5_nodes_true` 是否 IDCM 選圖 | ❌ 否（正典 = RID，§F.3，**不變**）|
| 本 O 既有判詞 | 0 項改變 |

## 五、可重現

```bash
/usr/bin/python3 scripts/36_true_orbit_group_sym.py    # → data/true_orbit_group_sym.txt（×2 ID）
```
