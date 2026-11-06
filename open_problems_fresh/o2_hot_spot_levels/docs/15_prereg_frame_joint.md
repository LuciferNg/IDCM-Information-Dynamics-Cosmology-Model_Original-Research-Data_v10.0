# 15 — 預註冊：frame × GRF 聯合 null（Procedure Spec，凍結）

## 狀態: 🔒 **凍結規格（先於執行）** · 凍結時間見 `data/prereg_frame_joint_spec.txt` · 執行腳本 `scripts/27_frame_joint_null.py`

本檔只定**程序**，不定結論。任何執行前修改都令本檔作廢（執行時以 `spec_sha256` 核對，不一致即 rc=1）。

---

## 一、要回答嘅問題（單一、可判死）

`docs/13` 之 `p_frame = 0.0393` 係「**同一片天空內換 frame**」之 null —— 佢冇計宇宙方差。
本程序問：**計入宇宙方差（GRF）× frame 搜索之聯合 look-elsewhere 後，O2 節點族訊號 `S_V` 之 p 值為何？**

---

## 二、統計量（一句，凍結）

```
S_V(k, φ) = mean(T[hot]) − mean(T[cold])          對固定 60-節點 orbit 與 BFS 錨定著色
T_obs 之觀測值 = S_V(k=0, φ=0) 於真 SMICA 圖
M = max over (k, φ) ∈ 60 × 360 之 S_V
```

## 三、Null 生成（凍結）

1. 取 SMICA（nside 2048）降採樣至 **nside 512**，`hp.anafast(lmax=1023)` → `C_ℓ^raw`（含 beam 前之觀測譜，與 `scripts/19` 同法）
2. 每個 realization：`hp.synfast(C_ℓ^raw, nside=512, lmax=1023)` → 加回 pipeline 之兩步：`hp.remove_dipole` → 5.0° FWHM 高斯平滑
3. **N = 200 realizations，seed = 20261108**（`hp.synfast(..., verbose=False)` 前 `np.random.seed`，全域固定）
4. 每個 realization 上跑**同一個** 21,600 配置掃描（旋轉矩陣與真圖完全共用，只換 T 圖），記 `M_GRF`

## 四、判決規則（凍結，不得事後改）

```
p_joint = #{M_GRF ≥ 20.593 μK} / N        （20.593 = 真圖觀測配置值，精確至 1e-3）
```

| 結果 | 判詞 |
|:--|:--|
| `p_joint ≥ 0.05` | 🔴 **節點族訊號在全域 look-elsewhere 下不可宣稱**（O2 主結論降為「無顯著結構訊號」）|
| `0.01 ≤ p_joint < 0.05` | 🟡 **弱相容**（不得寫成 σ 宣稱，只寫 p）|
| `p_joint < 0.01` | 🟢 保留節點族主張，並須於 `final_result` 標明「唯一存活之 O2 統計主張」|

**注意**：本程序**不得**用於事後選擇性報告（例如只報 `M` 之某分位）。必須報 `p_joint` 本身。

## 五、明示限制（寫入結果時必須一併寫出）

1. GRF 用**觀測** `C_ℓ`（含真實 realisation 之偶然低功率）⟹ 屬「以數據為先驗」之 null，非純理論先驗。
2. 只掃 60 錨點 × 360 方位角（手性固定）；反手性另由 `scripts/26` 之 robustness 表處理，不併入本 p。
3. 尺度固定 5.0° FWHM（正典）；其他尺度屬 `scripts/26` robustness，不併入本 p。
4. `nside 512` 對 5° 平滑足夠（ℓ_eff ≈ 10 ≪ 512）但唔覆蓋 ℓ>1023。

## 六、與 `docs/13` 之關係

```
docs/13：p_frame = 0.0393（同一天空、換 frame；無宇宙方差）
本檔  ：p_joint         （GRF × frame；含宇宙方差）
預期方向：p_joint ≥ p_frame（多一層自由度 ⟹ 只會更寬鬆）
若 p_joint < p_frame ⟹ 表示 GRF 實現之 max 分佈意外偏窄，須記錄為異常並檢查
```

---

## 七、凍結識別（凍結後追加，**不動 §二–§四** ⟹ spec_sha256 保持有效）

```
spec_sha256 = 1f369ec1652c3b586666619c0597e3781deb6cf09e62e45ff5a2609c0cc56016
doc_sha256(凍結時) = 171d2067885dbbbe7ad5775995c979de3ce4e667fb7f19f620d5305df2db47ae
```
本節於凍結 commit 之後追加；§二–§四 逐字未改 ⟹ 執行閘 G1 重算結果不變（已驗證）。
