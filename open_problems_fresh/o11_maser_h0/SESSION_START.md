# O11 新 Session 啟動文件 — Maser H₀ 偏移

## 本 O 現行狀態 (2026-12-26)

- **狀態**: 🟢 已閉合 (2026-08-20; 2026-12-26 現行律重算完成)
- **核心結論**: 「Maser +1.80% 偏移」= 統計漲落 (0.44–0.48σ) + peculiar velocity 模型依賴，非結構效應
- **現行律** (O169 docs/16 低 ℓ 修正): χ²(5) = 6.023 (1.205/dof) m=6; H_eff(0) = 72.59; MC null p=0.303
- **舊律** (E=1+2φ⁻¹ℓ, 2026-09-15 被 O169 證偽) 數字已作廢，見 `docs/01_new_law_recompute.md`
- **scripts**: 01–16 (01–10 舊律歷史 + 推導; 11–15 現行律重算 + 殘留攻堅; 16 registry)
- **docs**: 10 份 — 01_new_law_recompute / 02_o79_handoff_reply / 03_rms_smoothing_angle_closure /
  **04–08 推導過程 (對應 scripts 01–08)** / 09_audit_chain / 10_script_doc_registry
- **殘留**: `O11/rms-smoothing-angle` 2026-12-26 closed (negative) — 14.5669° 不可推導
  (217 結構表達式 0 命中)；結構側替代: ℓ=12=B·N_gen (θ=15°) → ε⁵/8 至 −1.28% 🟡

## 所需 Skills

1. `theoretical-physics-validation` (核心, 防數字遊戲)
2. `web-access-protocol` (輔助, 下載文獻)

## 前置資料

```
H₀_idcm = 72.59
TRGB = ×(1−κφ⁻¹) = 69.78 ✅ (0.03%)
Miras = ×(1+κφ⁻¹/4) = 73.29 ✅ (0.01%)
SH0ES = ×(1+φ⁻¹/100) = 73.04 ✅ (0.00%)
Maser = 73.9 = +1.80% 未鎖定
κ = 1/16, φ⁻¹ = 0.618
```

## 啟動 Prompt

```
開 O11 Maser H₀ 專案: /home/wsl/Projects/IDCM/IDCM-v10.0/open_problems_fresh/o11_maser_h0/

任務: 鎖定 Maser H₀ 偏移公式 (+1.80%)

背景: TRGB/Miras/SH0ES 已閉合 (κφ⁻¹ 家族)。Maser +1.80% 未鎖定。
Maser 係「純幾何」方法 (NGC 4258) — 同距離階梯方法唔同。

步驟:
1. 文獻: NGC 4258 幾何距離 → H₀ 最新值 (2026)
2. 1.80% 結構搜索: φ/ε/κ 組合
3. 機制: Maser 幾何投影層 = 邊個結構?
4. 閉合: 公式 → 預測

載入 skills: theoretical-physics-validation
鐵律: 禁止數字遊戲 — 公式要有結構來源
誠實: 如果 1.80% 冇結構組合 → 🟡 記錄
最後: 雙重驗證 + 更新 01_problem_record + README
```

## 常見坑

1. Maser H₀ 最新值可能更新咗 (73.9 係舊值) — 先查文獻
2. 1.80% 好細 — 要同 κφ⁻¹ 家族比較, 唔好亂撞
3. NGC 4258 幾何距離方法: 幾何投影 = IDCM 邊個層?

---

## ⚠️ O169 修正點 (2026-09-15) — 待本 O 重驗

**修正點** (上游 O169):

- 伸長定律 `E = 1 + 2φ⁻¹ℓ` **已證偽** (DESI DR2 D_M×6 排除 4.88σ) → `E(ℓ) = ℓ + 1.11911398` (= ⟨γ⟩_odd/2·ℓ + 1/⟨v_g⟩_{1..22}); `δ(ℓ) = −φ⁻³(ℓ−1/2)`, `C = 1−2φ⁻¹ = −(√5−2)`

**問題** (本 O 受影響點):

- `final_result.md:19` — Mendeleev: D_app(ℓ) = (44−44/4^ℓ)(R_H/44)(1+2φ⁻¹ℓ)
- `scripts/01_structural_search.py:58`, `scripts/10_derivation_audit.py:101,171`, `02_closure_record.md:37`

**狀態**: [x] 已重驗 ✅ (2026-12-26)
> 只加註, 未改本 O 結論檔 (01_problem_record.md / docs/ / final_result.md); 重驗後由本 O 自行寫入。

### ✅ 處理狀況 (2026-12-26, 本 O session)

- **已重驗** — 用 O169 docs/16 現行律 (低 ℓ 修正):
  `E(ℓ) = 1 + ℓ + (⟨sec⟩_{1..K(z)}−1)(1−4^{−mℓ})`, m∈{5,6,7}, K(z)=nint(21+7z/17)
- **重算結果** (scripts/12, mpmath dps=40):
  χ²(5 排 NGC4258) 5.001 → **6.023 (1.205/dof)** (m=6; m=5 5.788, m=7 6.262);
  χ²(6) 265.6 → 269.9; NGC 4258 σ +16.14 → +16.25;
  H_eff(0) 72.59 ✓ 恢復; H_eff 加權平均 72.63 → 72.45;
  MCP fit IDCM 75.75 → 76.00 (1σ 73.50–79.25)
- **MC null** (scripts/13): N=1e5, seed=20260820 → p=0.303 唔顯著 ✅
- **O79 handoff (2026-12-17)**: 已回執 — 其線性律 (ℓ+1.1191) 用錯域 (只適用 ℓ≥0.3);
  數字正確但非 maser 適用律
- **MCP 協方差**: 來源無公開 covariance matrix (Table 1 對角誤差) — 無可加
- **NGC 4258 排除正當性**: 三模型 (ΛCDM 22.5σ / IDCM舊 16.14σ / IDCM現行 16.25σ)
  全部 >16σ → peculiar velocity 主導; 正當性 CONDITIONAL (MCP full likelihood 含 σpec 下仍在樣本內)
- **寫入位置**: `docs/01_new_law_recompute.md`, `02_closure_record.md` §10,
  `01_problem_record.md` §更正 + 時序索引 rows 16–21, `final_result.md`, `README.md`
- 舊 scripts 01–10 保留 (歷史); 現行律 scripts = 11, 12, 13
