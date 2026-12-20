# O82 — 質量生成（QFT 翻譯橋接）

> 狀態：🟡 **partial（2026-12-19 收尾審計；原 🟢 已收窄）**
> 正典：`01_problem_record.md`｜收尾審計：`docs/05_closeout_audit_20261219.md`

## 一句話

把 O36 嘅「二階微擾自能 ∝ 模態頻率」翻成 QFT 語言（Feynman 圖、Σ(p)、poles）。
**字典層完成、數值精確；推導層未完成**（前提 `g_n = κω_n` 未由 Lagrangian 導出、R5e 積分未做）。

## 四件套

| 檔 | 角色 |
|:--|:--|
| `01_problem_record.md` | 正典（含推導時序索引 §〇） |
| `SESSION_START.md` | session 入口（含入站 handoff 回執） |
| `README.md` | 本檔（索引＋重跑指令） |
| `final_result.md` | 收尾判詞 |

## scripts

| 支 | 內容 | 產物 | 權威性 |
|:--|:--|:--|:--|
| `01_translation_framework.py` | R1–R3 Feynman 規則／Σ(p) 形式／質量公式 | stdout only | 敘述 |
| `02_lagrangian_integration.py` | R4 O80＋O86 對接（11 條關鍵字存在性） | stdout only | 弱檢 |
| `03_renormalization.py` | R5a renormalization（13 check，12 條字面 True） | stdout only | ⚠️ 假綠 |
| `04_field_theorist_qa.py` | R5b 場論學家 QA（22 check，12 條字面 True） | stdout only | ⚠️ 假綠 |
| `05_higgs_comparison.py` | R5c Higgs 比較（16 check，全 16 條字面 True） | stdout only | ⚠️ 假綠 |
| `06_closure.py` | R5d 閉合記錄（17 check，11 條字面 True；缺口表已同步 register） | stdout only | 敘述 |
| `07_verification_audit.py` | V 數值驗證（30 check，3 條字面 True） | stdout only | 數值 |
| `08_exact_reverification.py` | **精確重算（sympy 精確＋mpmath 50 dps）** | `data/08_exact_reverification.json`、`data/log_08.txt` | ✅ 權威 |
| `09_audit_verify.py` | **記錄層審計（四件套／對位／狀態一致／假綠回歸）** | `data/09_audit_verify.json`、`data/log_09.txt` | ✅ 權威 |

## docs

| 檔 | 內容 |
|:--|:--|
| `docs/01_problem_record.md` | ⛔ 已作廢（併入根 `01_problem_record.md`，內容凍結） |
| `docs/02_renormalization.md` | R5a renormalization framework（13/13 字樣原文凍結） |
| `docs/03_qa.md` | R5b 場論學家 QA（22/22 字樣原文凍結） |
| `docs/04_comparison.md` | R5c SM Higgs vs IDCM（16/16 字樣原文凍結） |
| `docs/05_closeout_audit_20261219.md` | **八步收尾審計（權威；含假綠普查與判詞收窄）** |

## 重跑（workdir = 本目錄；09 必須排最後）

```bash
for f in scripts/[0-9][0-9]_*.py; do
  n=$(basename "$f" .py); /usr/bin/python3 "$f" > "data/log_${n:0:2}.txt" 2>&1
  echo "$n exit=$?"
done
/usr/bin/python3 scripts/09_audit_verify.py > data/log_09.txt 2>&1; echo "EXIT=$?"
```

## 地雷

- `A_n = √γ_n = ω_n` 係恆等式（44/44 逐點），**唔係**質量生成之推導。
- `g_n = κω_n` 係**前提**：三點頂點之單圈自能 p-無關，出唔到 `∝ ω_n`（08 S5）。
- O36 之 `∫|φ_n|²φ_n` 理由式不成立（偶 n = 0、奇 n ∝ 1/n）；`g_n ∝ A_n` 檢查係同式自比。
- `m_μ` 之 15.5 = 31/2 結構身份**不唯一**（簡單池 8 個寫法），不准當推導引用。
- 08 之前所有 PASS 計數含 54 條無條件 `True`；水位一律以 08／09 為準。
