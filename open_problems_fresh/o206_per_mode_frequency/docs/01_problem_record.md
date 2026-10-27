# ⚠️ 路徑指標 — 本檔已搬遷（2026-10-27）

> **性質**：路徑指標（path pointer），非記錄正文。
> **原因**：O-folder 慣例（skill `idcm-closeout` §1）要求 `01_problem_record.md` 放 **O 根目錄**；
> 本 O 原為 docs-only 形態（docs/01 = 正本）。2026-10-27 全 session 鏈 audit-verify 時，
> 按 §10-E.7 程序對齊慣例。

## 搬遷記錄

| 項 | 值 |
|:--|:--|
| 舊路徑 | `docs/01_problem_record.md` |
| 新路徑 | `01_problem_record.md`（O 根目錄） |
| 舊路徑 sha256 | `07c7995825401e318a58c31306c9a0321a97222f1e15a3c01cff478dfa42c0d4` |
| 新路徑 sha256（搬遷時） | `07c7995825401e318a58c31306c9a0321a97222f1e15a3c01cff478dfa42c0d4` |
| 字節改動 | **零**（byte-identical；`cp -p` 保留 mtime） |
| 原文行數 | 360 行（全部保留於新路徑） |
| 備份 | `/tmp/o206_audit/prepatch/docs_01_problem_record.md`（臨時） |

## 為何保留本指標而非靜靜刪除

`SESSION_START.md`、`RESULT.md`、`merged_o221/README.md` 內指向
`docs/01_problem_record.md` 嘅引用屬**歷史事實**（文檔歷史完整性規則：唔准改寫舊記錄）。
本指標令該等引用仍可解析，並指向新正本。

## 讀者指引

- **現行正本** → `../01_problem_record.md`（O 根目錄），sha256 起點見上表
- 本檔**唔會**再更新；任何新內容寫入根目錄正本