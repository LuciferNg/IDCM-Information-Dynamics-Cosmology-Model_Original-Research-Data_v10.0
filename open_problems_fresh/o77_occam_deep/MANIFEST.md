# O77 — MANIFEST（腳本 ↔ 產物 ↔ 檢核數）

> 存在理由（`idcm-audit-verify` §2.7.19）：檔名縮寫（`l1_reproducibility.json` 對應
> `04_l1_reproducibility.py`）令「前綴啟發法」失效 ⟹ 以本表作接駁層，**唔改名**。
> `scripts/06_audit_verify.py` 之 A1 直接讀本表（`MANIFEST` dict）驗證產物存在性。

| 腳本 | 層 | canonical 產物 | 檢核數 |
|:-----|:--:|:---------------|:-------|
| `01_occam_verification.py` | L1 | `data/01_occam_verification.out` | 19 項（BBN/A_s/冷斑 部分已失效，見腳本 docstring） |
| `02_docs_crosscheck.py` | L1 | `data/02_docs_crosscheck.out` | 34 項（期望值抄自文檔 ⟹ 自我確認，不作外部證據） |
| `03_recanonical_recompute.py` | L1 | `data/03_recanonical.out`、`.json` | **11/11 PASS**（現行權威重算） |
| `08_wq_residual_attack.py` | L1 | `data/08_wq_residual_attack.out`、`.json` | **4/4 PASS**（WQ1/WQ3/WQ5/WQ7 殘留攻堅） |
| `04_l1_reproducibility.py` | L1-閘 | `data/l1_reproducibility.out`、`.json` | **4/4** 兩跑 byte-identical |
| `l2_independent_verify.py` | L2 | `data/l2_independent_verify.out`、`.json` | **50 keys**, IDENT **8/8** 精確 |
| `l3_doc_crosscheck.py` | L3 | `data/l3_doc_crosscheck.out`、`.json` | **15/15** claims（期望值只來自 L2） |
| `09_four_piece_pollution_audit.py` | 四件套閘 | `data/09_four_piece_audit.out`、`.json` | **A–G 8/8**（污染 + 更新度） |
| `10_backup_parity_audit.py` | 備份閘 | `data/10_backup_parity_audit.out`、`.json` | **9/9**（E: 備份對等 + 完備性/時序/章節次序） |
| `06_audit_verify.py` | audit | `data/06_audit.out`、`.json` | **A1–A12** |
| `run_chain.sh` | driver | — | 依序跑上列 7 支 |

## 四層職責（互不代替）

```
L1  產出數字       可 import、可讀檔
L2  獨立重算       ★ 禁 import L1、禁讀 docs、禁抄期望值
L3  文檔核對       ★ 唯讀 doc；期望值只可來自 L2 `_derive`
audit 全鏈閘       ★ 清單/水位/斷鏈/禁區/四件套/register
```

## 兩跑一致性

`run_chain.sh` 內 `04_l1_reproducibility.py` 對 `01/02/03` 各跑兩次，剝除耗時行後比 stdout sha256。
`04` 自身與 `06_audit_verify.py` 不入 L1 跑集（自身參照 + 檔案寫入者）。
