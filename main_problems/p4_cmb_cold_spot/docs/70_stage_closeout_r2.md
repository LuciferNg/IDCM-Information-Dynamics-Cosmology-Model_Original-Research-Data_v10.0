# 70 — P4 階段性收尾（第二輪，2026-11-06）

## 狀態: 🟡 **partial** —— verdict 唔升、開放項一件都冇消失（4 項，全部帶觸發器）

日期 2026-11-06 · 全鏈重跑 · register `v10.0/P4`

---

## 一、四數（本輪全鏈重跑，未引用舊輪）

```
L1    24/24   正典鏈每支跑兩次，stdout byte-identical（rc 全 0）
L2    29/29   mpmath dps=50，零 import 生產腳本，由第一原理重算
L3    18/18（scripts/97）+ 31/31（scripts/82）= 49 條文檔 claim 交叉核
audit 10/10   scripts/77（負控制 N1–N4 4/4），兩跑皆 10/10
```

### 1.1 L1 明細（`data/audit_97_l1_full.txt`）

| 腳本 | md5(r1=r2) | 腳本 | md5(r1=r2) |
|:--|:--|:--|:--|
| 67_face_adjacency | `2d876c917d0e` | 87_raw_frequency_sed | `7f493b036400` |
| 69_root_dependence | `bcc2d354f014` | 88_chirality_mirror | `4db1557fcb97` |
| 70_coloring_free | `fac29b426ce6` | 89_prereg_pipeline | `d28c114ba6b7` |
| 71_edge_bands | `71a6e14c2fa3` | 91_high_ell | `a78a36fb44d2` |
| 72_three_coloring_free | `832e532a512b` | 92_er2_highlat | `c63e6f8d7ef6` |
| 76_snr_accounting | `ad1216b9a7d9` | 93_or1_orthogonal | `2f1c06be64f9` |
| 77_audit_full | `bf005df32e88` | 94_mask_tradeoff | `ba80ce94cb56` |
| 78_rid_canonical | `f2e4b0c4ebbb` | 95_nodes_vs_edges | `f57439fc3cac` |
| 79_eb_modes | `4593324a5442` | 96_midpoint_stats | `3c780561a9ca` |
| 84_why_rid_vs_trunc | `10501a53b5d6` | 98_link_integrity | `194620c7b16f` |
| 85_grf_vs_perm | `41105504a6fe` | 99_o182_eg1_verify | `d86d2c32c0f1` |
| 86_grf_second_path | `c0177043ed64` | 100_why_no_5sigma | `c7536730c90d` |

**排除並列明理由**：`80`（圖檔生成，非數字生產者）· `81`/`82`（收尾驅動器／檢查器本身）·
`90`（SO 監測，網絡下載非決定性）· `02–66` 中已標 SUPERSEDED 或已被上列取代者。

---

## 二、結論（只列最終式）

```
真圖         = RID（A₅ 精確 orbit）：V=60 · E=120 · F=62（20Δ+30□+12⬠）· degree 4
五邊形       ：對角/邊 = φ = 1.618034（球面精確）；邊 26.1664°、內角 112.316°、內角和 561.580°
T/P 分割     ：長邊 60 ≡ O182 之 P 類（五邊形邊）；補集 60 = T 類（三角邊）
CMB 信號     ：GRF null 下全部 φ 統計量 ~1σ（2D 0.88–1.03σ）
5σ 上限      ：N≈443（×7.4）或信號 ×2.72；四條加顯著性之路算術上限 < 2σ（`docs/69`）
```

---

## 三、保留開放項（4，一件未消失）

| 碼 | 項 | 狀態 | 重開觸發器（可觀測事件）|
|:--|:--|:--|:--|
| **SG1** | 5σ 天花板 | 🔴 機制證死（單邊 SNR 0.26；需信號 ×2.72 或 N≈443）| SO DR1 / LiteBIRD / CMB-HD **全天空**圖出現 |
| **LD1** | CMB 透鏡勢 | 🔴 三渠道 404（PLA / IRSA / LAMBDA）| 任一公開渠道可取得 lensing map |
| **CI1** | 預註冊檢驗 | 🔒 已凍結（SHA256 `55d820e4…`）| SO DR1 coadd 公開（`scripts/90` 監測中）|
| **ND1** | 下一代數據 | ⚪ 待發布 | 2026–27（SO）／2030s（LiteBIRD）|

**已關閉（本階段前）**：OR1（正交統計量結構不可能）· EG1（O182 交付＋no-go）·
ER1（屬 O137）· ER2（完成）· 以及 12 條方法路線（見 `final_result` §已撤回）。

---

## 四、本階段新增（2026-11-05 → 11-06）

| 產物 | 內容 |
|:--|:--|
| `docs/63` | OR1：正交 φ 統計量**結構上不可能**（所有統計量皆同一 60 維向量之投影）|
| `docs/64` | 銀河遮罩權衡：最優 `\|b\|>10°`（z 1.84→2.39），**限制來自節點數非塵埃** |
| `docs/65` | 讀節點 vs 讀邊線：中點真獨立（r=+0.087）但自身 ≤0.83σ |
| `docs/66` | 第二輪全鏈審計（L1 12/12 · L3 10/10）|
| `docs/67` | O182 交付審核：EG1 四項獨立重現，**no-go 成立 ⟹ S1/S5 永久關閉** |
| `docs/68` | 第三輪全鏈審計：捉到 **script 99 RNG 未播種**（同一碼三個答案）|
| `docs/69` | 技術備忘：為何 N=60 不能出 5σ（六條路算術上限）|
| `scripts/97–100` | 全鏈 L1+L3 驅動／斷鏈掃描／EG1 覆核／5σ 備忘 |

---

## 五、邊界與發還

```
本階段寫入範圍      只 main_problems/p4_cmb_cold_spot/ ＋ 用戶明示之 v10 root README P4 欄目
非 P4 檔案          除上述 README 外 0；外部 O 只讀（O182 docs 核對）
handoff             入向 7 條全部處理；出向 2 條（docs/67 回執 O182、docs/54 更正 O4）
register            HARD DRIFT 0 · REF-MISSING 0 · STATUS-DRIFT 0 · PID-NO-FOLDER 0
二次項              P4/true-orbit-downstream → **retracted**（前提已被 docs/54 否證）
```

---

## 六、產物清單

| 類 | 檔 |
|:--|:--|
| 收尾 | `docs/70`（本檔）· `docs/68` · `docs/66` |
| 權威結論 | `docs/69` · `docs/67` · `docs/63` · `docs/55` · `docs/54` |
| 四件套 | `final_result.md` · `01_problem_record.md` · `SESSION_START.md` · `README.md` |
| 工具 | `scripts/97`（L1+L3）· `98`（斷鏈）· `99`（EG1）· `100`（5σ 備忘）|
| 數據 | `data/audit_97_l1_full.txt` · `audit_97_l3.txt` · `closeout_l2.txt` · `why_no_5sigma.txt` |

---

## 七、可重現

```bash
/usr/bin/python3 scripts/97_full_chain_audit.py --full   # L1 24/24 + L3 18/18
/usr/bin/python3 scripts/82_closeout_l2l3.py             # L2 29/29 + L3 31/31
/usr/bin/python3 scripts/77_audit_full.py                # audit 10/10
/usr/bin/python3 scripts/98_link_integrity.py            # 斷鏈 0
```