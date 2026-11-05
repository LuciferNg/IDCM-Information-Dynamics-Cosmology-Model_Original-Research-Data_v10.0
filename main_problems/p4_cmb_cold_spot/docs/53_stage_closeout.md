# 53 — P4 階段性收尾（stage closeout）

## 狀態: 🟡 **partial — 保留開放** · 四數 L1 9/9 · L2 29/29 · L3 31/31 · audit 10/10

日期 2026-11-05 · register `P4` verdict = `partial`（唔升、唔封死）

---

## 一、四數（本輪全鏈重跑，非引用舊輪）

```
L1     9/9    現行正典鏈各跑兩次，stdout byte-identical（rc 全 0）
L2     29/29  零 import 生產腳本，mpmath dps=50 由第一原理重算
L3     31/31  27 條 doc claim + 4 份四件套狀態行
audit  10/10  scripts/77（A1 B1 C1 D1 D2 E1 G1 H1 F1 + 負控制 N1–N4 4/4）
```

### L1 明細（兩跑 md5）

| 腳本 | 判定 | md5（r1 = r2） |
|:--|:--:|:--|
| 67_face_adjacency | SAME | 2d876c917d0edb69 |
| 69_root_dependence | SAME | bcc2d354f01420dd |
| 70_coloring_free | SAME | fac29b426ce640d5 |
| 71_edge_bands | SAME | 71a6e14c2fa355dd |
| 72_three_coloring_free | SAME | 832e532a512b0eaf |
| 76_snr_accounting | SAME | ad1216b9a7d982cf |
| 77_audit_full | SAME | 0f4c7e22ff0f26b9（見 amendment）|
| 78_rid_canonical | SAME | f2e4b0c4ebbb96fe |
| 79_eb_modes | SAME | 4593324a54422a8a |

**排除並列明**：80（繪圖，非數字生產者）、81/82（closeout 工具）、33–41/44/44b/74（已標 SUPERSEDED）。

**L1 amendment（收尾內發生，已留痕）**：首跑 77 報 A1 FAIL ——「81→closeout_l1.txt 未存在」，
屬 **自指陷阱**（driver 在其後才寫檔），非生產者缺失。處置：77 之 EXEMPT 加入 closeout 工具
（逐條列理由）→ 77 重跑兩次，md5 `0f4c7e22…` 相同、10/10 PASS。原值存
`data/closeout_l1_pre_amendment.txt`。

### L2 摘要（29 key，dps=50）

| 類 | 樣本 |
|:--|:--|
| 方程辨識 | φ 滿足 x²−x−1=0；**φ⁻¹ = 0.618 滿足 IDCM 方程 x²+x−1=0**（易錯點，見 §五）|
| RID 幾何 | 標準座標 NN = 2·asin(1/R) = 25.878637°；正典 NN 26.091319°；最大角距 174.659949°；180−max = 5.34° |
| 拓撲 | V=60 / E=120 / F=62 = 20Δ+30□+12⬠ / Euler 2 / degree 4 |
| φ 結構 | 五邊形 對角/邊弦長比 = 1.6180337 = φ（誤差 2.6e−7）|
| 尺度 | R8 4.17° FWHM → σ；σ=2° ⟹ ℓ ≈ 67.5；2N_d = 88 |
| 觀測 | 5ε⁵/8·T_cmb = 150 μK；S7 z = 2.20；S2+S3 = 2.51σ；Bonferroni(56) = 0.672 |
| 通道比 | E/T = 0.009014（≈111×）|

### L3 摘要（31 claim）

27 條跨 7 份現行 doc（34/46/48/49/50/51/52）+ 4 份四件套狀態行，**全部在場且與 L2 一致**。

---

## 二、結論（只列最終式）

```
真圖      = Rhombicosidodecahedron
            V=60, E=120, F=62 (20Δ+30□+12⬠), degree 4, χ=2, NN 26.091319° 單值
            ≡ O137 a5_nodes_unit.npy（max 角差 8.54e−7°）
            = RH 偏離鏡面 2.6722° 之 chiral 60-orbit

五邊形    對角/邊 弦長比 = φ = 1.618034（球面精確，6 位）
          等邊 26.1664°、等角 112.316°、內角和 561.580°

四邊形    30 個，每個恰好 2 角屬五邊形 A、2 角屬五邊形 B
          4 邊 = 2 鄰五邊形 + 2 鄰三角形（交替）

觀測      S2 五邊形面 = +2.02σ | S3 五邊形對角線（φ）= +2.03σ | S7 五邊形邊 = +2.20σ
          S4 四邊形對角線（√2 對照）= −0.11σ
          聯合（S2+S3）= 2.51σ ；p = 0.0120 ；Bonferroni(56) = 0.673 ⟹ 不顯著

非溫度    E 模態 0.34σ（rms 0.399 μK vs T 44.26 μK ⟹ 本質小 111×，無法檢驗）
          B 模態 0.68σ（乾淨 ⟹ 支持 T 信號非系統誤差）
```

**判定：φ/√2 方向分界成立（三個 φ 統計量全正、√2 對照為負，五數據集一致），
但強度僅 2.0–2.2σ，經 56 次多重比較校正後不顯著。5σ 在現有數據下已證不可達。**

---

## 三、保留開放項（一件都冇消失）

| 碼 | 項 | 狀態 | 承接入口 |
|:--|:--|:--|:--|
| **SG1** | 5σ（宇宙方差天花板）| 🔴 機制已證死：單邊 SNR = 0.26，60 條平均後 z ≈ 2.2；達 5σ 需信號 ×3.6 或樣本 ×6.4（圖只有 120 條邊）| `docs/50` §六、`docs/52` §五 |
| **OR1** | 與 S2/S3 正交的 φ 統計量 | 🟡 可推：目前三個統計量（面／對角線／邊）皆測五邊形，r(S2,S7)=0.702 | `docs/49` §七 |
| **EG1** | O182 88-格之其他著色無關統計量 | 🟡 待協調：同源性已由 MD5 + 定義確認 | `docs/48`、register handoff 2026-11-05 04:05 |
| **ER1** | 邊長兩筒比 26.1664/26.0914 = 1.00288 之結構意義 | ⚪️ 未推 | `data/rid_vs_others.txt`、`docs/51` §二 |
| **LD1** | CMB 透鏡勢通道 | 🔴 三渠道 404（PLA×3、IRSA 無地圖、LAMBDA）| `docs/50` §7.1a |
| **ND1** | 下一代數據（SO DR1 / LiteBIRD）| ⚪️ 2026–27 / 2030s | `docs/50` §七 |

**已關閉而不再列為開放**：面心溫度（已初測無差異，🔴）、9 模式（quadrature 誤差 O(1)–O(10)）、
全圖 Voronoi（方向相反）、角平分線（不含 φ）、域壁方向性（等向）、沿線剖面（幾何 null z≈0.5）。

---

## 四、重開觸發器（可觀測事件）

| 碼 | 觸發器 |
|:--|:--|
| SG1 | 任何**降低宇宙方差**的全天空 CMB 圖發布（SO DR1 / LiteBIRD / CMB-HD）⟹ 重算 S2/S3/S7 聯合與 Bonferroni |
| OR1 | 發現**新的 φ-bearing 幾何結構**且與五邊形面/邊/對角線正交（|r| < 0.3）⟹ 併入聯合 |
| EG1 | O182 提供 88-格之著色無關統計量規格（或其 `docs/08` 更新）⟹ 交叉驗證 |
| ER1 | K_chain / K_tree 譜推導出 1.00288 的結構來源 ⟹ 由 ⚪️ 升 🟡/🟢 |
| LD1 | Planck lensing map 從任一公開渠道可取得（PLA/IRSA/Zenodo/LAMBDA）⟹ 同節點統計 |
| ND1 | 上述任何數據集正式發布並可下載 |

---

## 五、邊界與發還

| 項 | 說明 |
|:--|:--|
| 本 O 可寫範圍 | 只 `main_problems/p4_cmb_cold_spot/`（本輪 0 越界，見 §六）|
| 跨 O 修正 | 只經 register handoff（本輪 4 條：O182 / O4 / O1-edge / O83，全部回執）|
| 跨版本 | v11 M17 未動（只文字引用，register 硬閘擋跨版本 handoff）|
| 真圖身份／唯一性 | 屬 O137 / O217，P4 不重推（`docs/35` 責任矩陣）|
| 檢查器易錯點（本輪實錄）| **`x²+x−1=0` 之正根係 φ⁻¹ = 0.618，唔係 φ = 1.618**（φ 屬 x²−x−1=0）。L2 首跑 4 個 FAIL 全部源自此，非文檔錯 |
| 自指陷阱（本輪實錄）| 審計器把 closeout driver 當生產者 ⟹ A1 假 FAIL；豁免須逐條列理由並留 amendment |

---

## 六、產物清單（本輪新增／改動）

| 類 | 檔 |
|:--|:--|
| 腳本 | `77_audit_full.py`（EXEMPT 增列）· `81_closeout_l1.py` · `82_closeout_l2l3.py` |
| 數據 | `data/closeout_l1.txt`（+`_pre_amendment`）· `closeout_l2.txt` · `closeout_l3.txt` · `stage_closeout/*.log`（18 份）|
| 文檔 | `docs/53_stage_closeout.md`（本檔）· `docs/52_nonthermal_readability.md` · `docs/51_audit_20261105.md` |
| 圖 | `figures/p4_smica_network.png` · `figures/p4_eb_panels.png` |
| 四件套 | `final_result.md` · `README.md` · `SESSION_START.md`（append）· `01_problem_record.md`（append）|

---

## 七、範圍核實

```
git status --short p4_cmb_cold_spot/  → 只有本 O
git show --name-only HEAD（前一 commit）→ 非 P4 檔案 0
register check → HARD DRIFT 0 / REF-MISSING 0 / STATUS-DRIFT 0 / PID-NO-FOLDER 0
```