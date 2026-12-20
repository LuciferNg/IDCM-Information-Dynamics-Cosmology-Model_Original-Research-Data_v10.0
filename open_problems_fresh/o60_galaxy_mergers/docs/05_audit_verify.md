# O60 記錄 05 — 全鏈審計報告（L1／L2／L3／audit）

> 審計日期：2026-12-17　｜　範圍：O60 全目錄（只讀其他 O）
> 觸發：用戶 8 步收尾令（腳本齊全性／audit-verify／數字無漂移／handoff／四件套／殘留）

---

## 1. 四數水位（現算，非寫死）

| 層 | 結果 | 判據 |
|:--|:--|:--|
| **L1** | **20/20** | 20 支 `scripts/[0-9][0-9]_*.py` 各跑兩次，stdout sha256 byte-identical，全 exit 0 |
| **L2** | **85 keys** | `scripts/l2_independent_verify.py`：零 import L1、零讀 doc，由原始量重算 |
| **L3** | **61/61 PASS** | `scripts/l3_doc_crosscheck.py`：期望值**只**來自 L2 JSON |
| **audit** | **16/16 PASS** | `scripts/audit_verify.py`：A1–A16 閘 |

## 2. 審計閘表（A1–A16）

| # | 閘 | 內容 | 結果 |
|:-:|:--|:--|:--|
| A1 | L1 可重現性 | 20 支雙跑 hash identical ＋ exit 0 | ✅ 20/20 |
| A2 | L2 產物完整 | `data/l2_independent_verify.json` 可解析，85 keys | ✅ |
| A3 | L3 全 PASS | `data/l3_doc_crosscheck.json` n_fail = 0 | ✅ 61/61 |
| A4 | 四件套存在 | `01_problem_record`／`SESSION_START`／`README`／`final_result` | ✅ 4/4 |
| A5 | 狀態行同步 | 四份皆含 🟡（部分閉合） | ✅ |
| A6 | 水位一致 | L1／L2 keys／L3／audit 四數在四份齊全 | ✅ |
| A7 | README→docs | 引用全部存在，dangling = 0 | ✅ |
| A8 | docs→README | 未被表列之 docs = 0 | ✅ |
| A9 | data JSON 完整性 | 全部可 `json.load`（捉截斷檔） | ✅ |
| A10 | 腳本↔log | 20 支皆有 `_a`/`_b` log；驗證層 3 支不入 L1；孤兒腳本 0 | ✅ |
| A11 | README 行數 | ≤ 59 | ✅ 43 |
| A12 | final_result 零歷史 | 無日期戳／舊值／⚠️ 更正／撤回／箭頭對照 | ✅ |
| A13 | 幽靈交接 | 四件套無「移交／待本 O／待處理」標記 | ✅ |
| A14 | register | O60 `state = closed`，入站 handoff = **0** | ✅ |
| A15 | 引用斷鏈 | 四件套＋docs 內 `docs/`／`scripts/`／`data/` 引用全在（跨記錄豁免 5 條） | ✅ |
| A16 | prepatch 備份 | `data/prepatch_20261217/` 4 檔（append-only 未污染證據） | ✅ |

## 3. 本輪審計發現並修正之漂移

### E1 — f_star 常數漂移（真漂移，已修）

- **症狀**：`scripts/10_merger_mass_ladder.py` 用 `f_star = 0.034`（捨入值），而 `scripts/11`／`19` 用
  正典 `1/L₇ = 1/29 = 0.034483`。同記錄內兩支腳本對同一常數取不同值。
- **後果**：`docs/03` 抄了 0.034 一側 → M_tot 1.47e10／1.18e10、質量比 0.25；
  正典應為 1.45e10／1.16e10、比值 0.2417（→0.24）。
- **處置**：scripts/10 改為 `F_STAR = 1.0/29.0`（並印出正典值＋質量比）；
  `docs/03` append §N 勘誤 E1（原文不動）；四件套全部改用 1.45e10／0.24。
- **判詞影響**：無。LKH/GSE/Sgr 仍全落 d≈4.4 級；比值仍落論文 0.2–0.3 窗。
- **d 級不變**：d = 4.38 / 4.38 / 4.43（兩種 f_star 下四捨五入同值）。

### E2 — L2 自身單位錯（審計器 bug，已修）

- **症狀**：L2 首版 `kpc_m = Mpc_to_km/1000` 得 3.0857e16（km/kpc 誤當 m/kpc），
  令 M31 g_bar 差 1000×，表面「揭發」χ²/dof = 14.98、外圈跌 51%。
- **處置**：改 `kpc_m = Mpc_to_km*1e3/1000` 並加 assert 對 3.0857e19 核對。
- **教訓（歸型）**：屬 **① 載體 bug**，非 ③ 真結果。首跑差異常先歸型再判，唔可以當發現報。
- 修後 L2 與 L1 完全一致（χ²/dof = 1.041、外圈跌 6.63%）。

### E3 — 觀測下跌 vs IDCM 下跌兩欄並列（方法差異，非漂移）

- `docs/02` 上文表列 MC 擾動均值（V_IDCM(25)=221、(125)=207、跌 7%），
  現行 best-fit 為 219.9／205.4／跌 6.6%。已 append §N 數值正典化 E1 兩欄並列。
- 觀測下跌 23.14% 不受方法影響。

## 4. problem_register 入站／出站

- 入站：`target_pid == "O60"` 事件 = **0 條**（含全 kind 掃描：handed_off／handoff_withdrawn／note）。
- 幽靈交接掃描：四件套 grep「移交／handoff／待本 O／修正點」= **0 命中**。
- 外來 note（`target_pid=None` 且內文含 O60）= **0 條**。
- 出站：**1 條**（`handed_off` → **O57**，ref = `docs/06_handoff_O57_vpos_projection.md`，2026-12-17T13:38:48）。
  內容為 LC3（VPOS 投影幾何）之三態請求；O60 已在 ② 節附機核排除清單，避免 O57 重算。
- **回執**：本主題**零待承接**（入站 0）；出站 1 條待 O57 判詞，不影響 O60 state。

## 5. 殘留／新開放問題（本主題內，未越界）

見 `01_problem_record.md` §殘留清單（碼 GA1／KB2／LC3／MD4／NE5／PF6／QG7／RH8）。
其中 LC3（VPOS 投影幾何）屬上游 **O57** 範圍，已在本記錄標明依賴，未自行處理。

## 6. 審計結論

- 全鏈一致，無漂移殘留（E1 已修並傳播到三份下游文檔）。
- L1／L2／L3／audit 四數齊備且四件套同步。
- 判詞維持 **🟡 部分閉合**：質量階梯合併規則 ✅、合併時鐘候選 🟡、M31 內圈 RAR 🟢、VPOS 🔴。

---

## 7. 追加 E4 — VPOS 軸機核（`scripts/20_vpos_axis_null.py`，本輪新增）

**目的**：殘留碼 LC3 要發還上游 O57（投影幾何）之前，先自砌一次 —— 確認 IDCM 手上**現成**結構軸
能否預言 VPOS 法向量。禁憑印象宣告「需新輸入」。

**做法**：取 A₅ orbit 正典 60 節點（`o4_renew/data/a5_nodes_true.txt`，ICRS），
與 VPOS 法向量 (l,b)=(188.5°,−13.5°) 做 min-angle，再對 10⁵ 隨機平面取 null。

| 量 | 值 | 判讀 |
|:--|:--|:--|
| ICRS↔Galactic 自核（NGP） | (192.85948, 27.12825) vs 標準值 | ✅ 座標轉換無誤 |
| min angle(VPOS 法向量, A₅ 節點) | **8.84°** | — |
| null 中位 / 5% 分位 | 10.56° / 3.32° | — |
| percentile | **35.47%** | ❌ 唔顯著（判據 <5%） |
| λ_loc = E_rand | **0.357** | ✅ <0.8，有鑑別力（真命中會睇得見） |
| M31 距 VPOS 平面 | 25.74°，null percentile 43.42% | ❌ 與隨機無異 |
| VPOS 法向量 vs 冷斑軸 | 46.22° | 既非 0° 亦非 90° |

**判詞**：A₅ 節點軸**不能**預言 VPOS 法向量（有鑑別力之下仍無命中）。
故 LC3 之「需 O57 1D→3D 投影幾何」係**機核結論**，非印象推諉。
`scripts/20` 自檢 3/5 PASS（P1 座標自核、P2/P3/P5 皆為否定性命題，FAIL 即「無結構軸」）。

**影響**：本結果屬否定性結果（不升格任何預言）；判詞維持 🔴 VPOS 未解，
並把 LC3 由「疑似可自理」收窄為「確證非本記錄範圍」。
