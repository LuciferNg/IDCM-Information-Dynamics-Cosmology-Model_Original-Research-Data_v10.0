# O206 — 逐模式頻率 (Per-Mode Frequency: Breaking the Common-Frequency Degeneracy)

## 狀態: 🟡 partial — Reopened + audit-verify r2 完成（2026-11-04；L1 30 scripts/172 checks PASS 165 + 誠實 FAIL 7 ｜ L2 27/27 ｜ L3 28/28 ｜ 主體 verdict=partial 不變；CSSG-v3 承接；宇宙預算已移交 O215）

## 結論
逐模式頻率 f(n) 假說已**證偽**（驗證標準或然分支 2 達成——缺口唔喺頻率層）；
`m = M₀·|Δm|^α`（0.5872 = 1.80×）係最佳連續 2-參數近似但**非零參數公式**，且**正交於形狀因素 C_f**（P=0.127）；
**正確框架 = O137 Decoupling `m = M₀·γ_n·C_f`**——CSSG-v3 閉合（κ_ijk = 18·I₉，9/9 閉合，max Δ 2.02%，t Δ0.43%）；
O206 簇結構 = A₅ 模式分配**偽影**（物理 assignment 下水平回 1.000）。
**Reopen 收錄**（docs/44, 2026-10-11）：O237/U5 體驗層 → 本體論（測量機制 O206↔O212 🔴 open）；P9 kchain −ω_n 反粒子扇區（接納）。
**Reopen 推導**（docs/45,46, 2026-10-11）：−ω_n = W88(44+n)（cos 譜負半）⟹ 反粒子質量恆等結構必然 + 87 = 2N_d−1；體驗層閉合（Im P 投影讀數結構——P²=P 讀數穩定、ker P = 41/60、Σγ=90 EXACT）。
**⚠️ C_f 降級修正**（docs/45 §七 + docs/46 §七, 2026-10-11）：C_f 已降級為數值後驗（O64 closeout）——反粒子恆等改 **C_f 無關論證**（γ 偶函數）；體驗層階級改用 **|Δm| csc² 閉式**（O209 L4 結構預言），v1 嘅 C_f 池論證（含 PDG cyclic E4a）已修正。
**⚠️「負頻譜」字眼撤回**（docs/45 §七 + docs/44 §6, 2026-10-11）：**IDCM 88-site 物理譜冇負頻率**（γ_n、ω_n 全非負，唯一零點 n=88=真空）——±ω_n 只係 P9 A3 嘅 Galois closure 代數鏡像，非物理譜成員；反粒子對稱正確基礎 = **γ_n = γ_{88−n} 譜內鏡像**。
**✅ O238 交接收據**（docs/47, 2026-10-11）：CSSG-v2 docs/22「好 78 倍」= 混標度結論（freeze v2 下 c=1270→1088.3/b=4180→4990.9 ⟹ RMS 0.0076→0.0833），docs/22 原文保留需 scheme 審計；O206-OPEN-4 裁決輸入——A₅ 唯一共線（R²=0.992 p=0.00015）⟹ **A₅ 模式分配維持、CSG 網格挑戰被拒**。
**✅ audit-verify 完成**（2026-10-27，`01_problem_record.md` §十三）：L1 30 scripts/172 checks（PASS 165 + 誠實 FAIL 7，data 28/28 sha256 決定性）；L2 27/27（獨立重推導，解析閉式 vs 矩陣）；L3 28/28（6 檔 100%）；路徑衛生 CLEAN；四件套補齊（root `01_problem_record.md` 搬遷 + `README.md` 新建）；新增 `scripts/run_chain.sh`、`l2_independent_verify.py`、`l3_doc_crosscheck.py`、`data/MANIFEST.json`（135 files）。**無新物理結論。**
**✅ audit-verify r2**（2026-11-04，`01_problem_record.md` §十五）：L1 30 scripts/172 checks（PASS 165 + 誠實 FAIL 7）｜ L2 **29/29**（新增 Σγ=2N+2 恆等，N=2..200 違例 0）｜ L3 28/28 ｜ **L3b 41 份文檔全覆蓋**（1,066 數字、ORPHAN 0、本地引用斷鏈 0）；register handoff 14 條 incoming 全數處置（3 條正式交付 O38/O215/O171）；**本 O 重算**：α 池子移除 Σγ=90 → P 0.4175→**0.5090**（「α 不可辨識」不變且更強）；開放問題清單 `docs/48`。
**✅ 測量機制閉合**（docs/49, 2026-11-04）：讀數 = S·u(n)；費米 S↔C_f 完全簡併（設計矩陣 rank 1）、玻色 m=S√γ 無簡併 ⟹ 連續 dof = 0+1+0 = **1** ≡ O212（雙路徑獨立支撑）；ker P=41/60 無讀數。🟢 診斷性閉合。A2 Σm_ν → handoff O57；A4 α=φ² → handoff O239。

## 關鍵公式
- |Δm| 零參數閉式：`V_nm = (1/178)[csc²(π(n+m)/178) − csc²(π(n−m)/178)]`（n+m 奇）
- 冪律（已降級）：`m = M₀·|Δm|^α`, α = 2.633254, RMS = 0.5872
- 正確框架（CSSG-v3 承接）：`m = M₀·γ_n·C_f`, κ_ijk = 18·δ_ij·δ_jk, C_f(gen1) = 18/5
- 玻色塔：`m_n = M₀√γ_n` ∈ [1.99, 55.80] MeV（m₇ = 13.8002 ✓ O204）
- 奇 detent 結構排除：`γ_n = γ_(N−n)` 反 parity ⟹ 質量梯必住偶 detent
- 簇 = 偽影：物理 assignment 下殘餘因子 ≈ 1（max 1.0202）

## 依賴
O51 → O159 → O169 → O180 → O203 → O136 → O206 → CSSG-v3
（O137 → O54 → O144 → O206 → CSSG-v2 對照 → CSSG-v3）
移交：O136（|Δm| 降級）、O156（sector 分離結構理由）、O204（玻色塔確認）、O162（色差）、O57/CSSG-v3（Σm_ν）、O207（玻色塔盲測）、O215（宇宙預算 3/60,16/60,41/60）
