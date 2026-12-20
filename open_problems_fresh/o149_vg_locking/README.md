# O149 — 群速度鎖定（CKM/PMNS 混合角由 K_Chain 色散結構先驗鎖定）

## 狀態：🟡 **partial — k-ladder 幾何骨架嚴格，剩 1 個後驗輸入；中等扇區確認搜索產物；V_td 已交 O259**

`v10.0/O149` · verdict `partial` · 建立 2026-09-05 · 最近收尾 2026-12-15

---

## 一句話

K_Chain 色散譜嘅 **beat 恆等式**（`beat(a,b) = 4·sin(dπ/176)·v_g((a+b)/2)`，946/946 獨立驗證 max err 5.35e-51）令全部混合角公式可代數化；受抑制扇區（sinθ₁₃、V_ub）由 **k-ladder 幾何規則**鎖定，並收斂為**精確閉式 + 單一離散參數 m=6**；中等扇區 11 條公式**確認係搜索產物**（無隱藏先驗規則）。

---

## 🟢 已閉合 / 嚴格結果

| 項 | 內容 | 文檔 |
|:--|:--|:--|
| 定理 1 | `beat(a,b) = 4 sin(dπ/176) v_g((a+b)/2)`，d=b−a；946/946，max err 5.35e-51 | §三、§十三 V1 |
| 定理 2 | Z₂ 對偶字典 `ω_n = 2v_g(44−n)`、`γ_n = 4v_g(44−n)²`；44/44 | §四 |
| 定理 3 | v_g floor：tight `sin(π/176)/cos(3π/176) = 0.017875`、loose `0.017849` | §五 |
| 定理 4 | k-ladder 精確閉式（60 dps 恆等 Δ<3e-62） | §十六 16.1 |
| k 範圍 | k∈{2,3} 由雙邊界夾出：下限 k≥2（k=1 → 對偶 (0,1) 出譜）、上限 k≤3（F_{k+6}≤43−k） | §二十 |
| m 候選 | C1（Pisano π(2)=3）∩ C2（邊界）⟹ m∈{0,3,6}，只有 m=6 命中 | §十八、§二十 |
| m=6 | 合法集中最短階梯（2 級；m=3→3 級、m=0→8 級） | §二十 20.4 |
| 獨立驗證 | `scripts/99` 25/25 PASS（mpmath 獨立 code path） | §十三 |

## 🟡 未閉合

| 項 | 內容 | 觸發器 |
|:--|:--|:--|
| k-ladder 覆蓋範圍 | 只覆蓋 V_ub sector（sinθ₁₃ 與 \|V_ub\| 兩種表示）；「2 級 ↔ 2 受抑制元素」係數字巧合 | 需要 sector 表示數之結構推導 |
| 階梯長度 = 2 | 未能先驗化（受抑制量數目隨數法為 1/2/3） | 同上 |
| 統計 | p_eff ≈ 4.22e-3（邊緣顯著，已雙重降級） | 需要樣本外獨立預言 |

## 🔴 未閉合

| 項 | 內容 | 去向 |
|:--|:--|:--|
| 中等扇區 9–11 角 | 確認搜索產物；分子 d 細係機制必然；分母兩個假信號已排除 | 需 K_chain 動力學（躍遷振幅／頂點守恆）而非譜幾何 |
| V_td 第三機制 | V_td（0.0086）< floor 但 k=4 被 Fib 邊界禁止（F₁₀=55>39） | **已 handoff → O259** |

---

## 📁 文檔索引

| 文檔 | 內容 |
|:--|:--|
| `docs/01_derivation_record.md` | 主推導記錄 §一–二十二（629 行） |
| `docs/02_scripts_manifest.md` | 腳本清冊（17 支 + 產物 + 文檔節對照） |
| `docs/03_audit_report.md` | 收尾審計報告（八步流程） |
| `01_problem_record.md` | 規則記錄 + §8 推導時序索引 T0–T19 |
| `SESSION_START.md` | session 續推記錄（七輪 + 收尾節） |
| `final_result.md` | 結果摘要（RESULT_TEMPLATE 格式） |
| `README.md` | 本檔 |

## 🔧 腳本水位

- **L1（正典支）**：18/18（`scripts/01`–`16`、`scripts/18`、`scripts/99`）
- **審計器**：`scripts/17_audit_verify.py` → `data/17_audit_verify.json`
- 每支自寫 `data/log_<NN>.txt`；16 支有 `data/<NN>_*.json`，`99` 為 doc-only（設計）

## 📌 Register

- `v10.0/O149` = `partial / partial`
- incoming handoff：O137（2026-11-06，CKM/PMNS 剩餘項）— 見 `SESSION_START.md` 收尾節
- outgoing handoff：O259（V_td 第三機制，2026-10-29）
