# 10 — 預註冊：阻挫邊中點 = 節點？（H5′）

## 狀態: 📥 **凍結待測**（本檔只含規格；結果另檔 append，不得改本檔）

日期 2026-11-06 · 依據 `docs/09` H5 之 1.94σ 觀察（**後驗發現，非獨立**）
凍結規格 hash：見 §五（`sha256` 記於 `data/prereg_h5_spec.txt`）

---

## 〇、先講清楚呢個預註冊「唔」等於乜

H5 係**在 SMICA 上先看到方向、後寫規格**（1.94σ）。因此：

```
本預註冊 ≠ 樣本外驗證。
同一片天空（SMICA/NILC/Commander 皆 Planck PR3）之不同分量分離方法
⟹ 對「宇宙方差」完全不獨立（只可排除方法/前景 artifact）。
真樣本外＝SO DR1 / ACT DR6 圖，或獨立探針（CMB 透鏡、LSS、21cm）。
⟹ 即使本輪在 SMICA 得 5σ，亦只可寫「非 artifact」，不可寫「5σ 發現」。
```

---

## 一、命題（凍結）

> **H5′**：RID 圖之**阻挫邊**（wall：兩端同色，共 32 條）之中點為 W-field 之**節點**
> ⟹ 該處 |T| 系統性**低於**非阻挫邊（non-wall：兩端異色，共 88 條）中點。

物理依據（待 O7 裁決，不影響規格）：O7「阻挫邊 = 相滑 π，ΔE = 2|h_i|」若指場符號反相，
則相位差 π ⟹ 場必在兩端之間過零 ⟹ 節點。若 O7 判 (a)（只指自旋對齊），則本命題失去結構依據，規格作廢（見 §四）。

---

## 二、統計量（凍結，不得改）

```
Q ≡ mean_{non-wall} |T_mid|  −  mean_{wall} |T_mid|        （單位 μK）
方向：Q > 0
```

取樣管線（與 `01_hot_node_mean.py` 完全一致，不得改）：

```
read_map(field=0) → remove_dipole → smoothing(σ = FWHM/(2√(2 ln2))), FWHM = 5.0°
→ ICRS(RA/Dec) → Galactic → healpy.ang2pix(nside=2048) 最近像素 → ×1e6 (μK)
幾何：a5_nodes.txt（RID 正典）＋ anchored_coloring.txt（正典）
      邊 = 節點角距 < 26.5°（得 120 條、degree 4）
      中點 = normalize(V_i + V_j)
      wall ⟺ color_i == color_j
```

**自我校驗閘（硬）**：同一管線下 S_V = mean(hot) − mean(cold) 必須重現 **+20.590 μK**（±0.05），否則 rc=1、不出數。

---

## 三、null 與判決（凍結）

```
null：GRF。C_ij = Σ_ℓ (2ℓ+1) C_ℓ P_ℓ(cos γ_ij) / 4π
      C_ℓ 由「同一張圖」nside 512、lmax 1023、同 5° 平滑後 anafast 取得（K²→μK² 已乘 1e12）
MC：N = 100000 draws，seed = 20261107（單一 seed，凍結）
z(Q) = (Q_obs − mean(Q_null)) / sd(Q_null)
```

判決門檻（IDCM 5σ 硬標準，凍結）：

| z(Q) | 判定 |
|:--:|:--|
| **≥ 5.0 且 Q > 0** | 通過（仍須見 §〇 樣本外條款）|
| 3.0 – 5.0 | 🟡 候選（不得宣稱閉合）|
| < 3.0 或 Q < 0 | 🔴 不成立 |

一致性檢查（次要，非判決）：NILC、Commander 之 Q 是否同號。
三圖**不得**當獨立實現合成 z（同一片天空）。

---

## 四、作廢條件（預先寫定）

1. 若 O7 裁決相滑為 (a)（只指自旋/顏色對齊，非場符號），本命題**失去結構依據** ⟹ 規格作廢，不得事後改方向再測。
2. 若自我校驗閘失敗（S_V 不重現 +20.590），本輪作廢。
3. 不得因為任何一圖結果而修改 Q、門檻、seed 或樣本選擇。

---

## 五、凍結

```
spec_sha256 = 18d78f31840cbb667e79834050fecfb9a4cb2382f3a1e61635e1f460f8abc3db
              （本檔 §一–§四 正規化後之 hash；同時記錄於 data/prereg_h5_spec.txt）
doc_sha256  = 22679292335e668895559e12f57fe958137047714f7f01cafabf84ace37a359a（全檔）
凍結時間 = 2026-11-06（commit bc75dc6f，先於測試）
驗證方式：scripts/22 執行時重算並比對，不一致即 rc=1
```

---

## 六、可重現

```bash
/usr/bin/python3 scripts/22_prereg_h5_test.py   # → data/prereg_h5_test.txt
```