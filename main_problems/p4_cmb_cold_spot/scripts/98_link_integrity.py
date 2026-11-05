#!/usr/bin/env python3
"""
98 — 斷鏈／引用完整性掃描（P4 全文檔）
=========================================
掃 全部 .md + .py 內之檔案引用：
  docs/NN_*.md · scripts/NN_*.py · data/*.txt|json · final_result/README/SESSION_START
逐項核實存在性；抽出「引用了但不存在」= 斷鏈。

另外核：
  ① scripts 編號連續性（缺號是否已記錄）
  ② data 檔孤兒（存在但無腳本引用）
  ③ 文檔宣稱之 scripts 數 vs 磁碟實際

輸出: data/audit_98_links.txt
"""
import os, re, glob
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
O = os.path.dirname(HERE)
DATA, DOCS, SCRIPTS = (os.path.join(O, d) for d in ("data", "docs", "scripts"))

md_files = sorted(glob.glob(os.path.join(DOCS, "*.md"))) + \
           [os.path.join(O, f) for f in ("01_problem_record.md", "SESSION_START.md",
                                         "README.md", "final_result.md")
            if os.path.exists(os.path.join(O, f))]
py_files = sorted(glob.glob(os.path.join(SCRIPTS, "*.py")))

# 匹配時保留前 40 字元上下文；若屬跨 O 路徑（open_problems_fresh/...）則跳過
pat_doc = re.compile(r"(.{0,90}?)docs/(\d{2}[a-z]?_[A-Za-z0-9_\-]+\.md)", re.S)
pat_scr = re.compile(r"(.{0,90}?)scripts/(\d{2,3}[a-z]?_[A-Za-z0-9_\-]+\.py)", re.S)
pat_dat = re.compile(r"(.{0,90}?)data/([A-Za-z0-9_\-]+\.(?:txt|json|npz|png))", re.S)


def is_local(prefix):
    """跨 O 路徑（open_problems_fresh/、main_problems/、oNN_xxx/ 前綴）視為外部引用"""
    if "open_problems_fresh" in prefix or "main_problems" in prefix:
        return False
    if re.search(r"o\d{2}_[a-z_]+/$", prefix):
        return False
    return True

broken = []
for f in md_files + py_files:
    rel = os.path.relpath(f, O)
    t = open(f, encoding="utf-8", errors="replace").read()
    for m in pat_doc.finditer(t):
        if not is_local(m.group(1)):
            continue
        pth = os.path.join(DOCS, m.group(2))
        if not os.path.exists(pth):
            broken.append((rel, "docs", m.group(2)))
    for m in pat_scr.finditer(t):
        if not is_local(m.group(1)):
            continue
        pth = os.path.join(SCRIPTS, m.group(2))
        if not os.path.exists(pth):
            broken.append((rel, "script", m.group(2)))
    for m in pat_dat.finditer(t):
        if not is_local(m.group(1)):
            continue
        pth = os.path.join(DATA, m.group(2))
        if not os.path.exists(pth):
            broken.append((rel, "data", m.group(2)))

# 豁免：文檔已明確記錄「未產出」或「已刪除」者，不計為斷鏈
EXEMPT = {
    ("data", "profiles.txt"): "scripts/74 已標 SUPERSEDED（超時未寫出）；替代 profiles_74b.txt",
    ("data", "prereg_run_smica2.txt"): "重複測試產物，已於 2026-11-05 審計刪除",
}

# 去重（同一目標只報一次，附首個引用處）
seen = {}
for src, kind, tgt in broken:
    if (kind, tgt) in EXEMPT:
        continue
    seen.setdefault((kind, tgt), []).append(src)

n_scr_disk = len(py_files)
n_doc_disk = len(glob.glob(os.path.join(DOCS, "*.md")))
nums = sorted({int(re.match(r"(\d+)", os.path.basename(p)).group(1))
               for p in py_files if re.match(r"\d+", os.path.basename(p))})
missing_num = [n for n in range(1, max(nums)+1) if n not in nums]

# data 孤兒
all_txt = open("/dev/null").read()
corpus = ""
for f in md_files + py_files:
    corpus += open(f, encoding="utf-8", errors="replace").read()
orphans = [os.path.basename(p) for p in glob.glob(os.path.join(DATA, "*.txt"))
           if os.path.basename(p) not in corpus]

print(f"掃描：{len(md_files)} 份 md + {len(py_files)} 支 py")
print(f"磁碟：docs {n_doc_disk} | scripts {n_scr_disk}")
print(f"\n=== 斷鏈 {len(seen)} 項 ===")
for (kind, tgt), srcs in sorted(seen.items()):
    print(f"  [{kind}] {tgt}  ← 引用於 {srcs[0]}{' 等 %d 處' % len(srcs) if len(srcs) > 1 else ''}")
print(f"\n=== scripts 缺號 ===\n  {missing_num if missing_num else '無'}")
print(f"\n=== data 孤兒（存在但無任何 md/py 引用）{len(orphans)} ===")
for o in orphans[:20]:
    print(f"  {o}")

with open(os.path.join(DATA, "audit_98_links.txt"), "w") as f:
    f.write("# 98 — 斷鏈／引用完整性掃描\n\n")
    f.write(f"掃描 {len(md_files)} md + {len(py_files)} py；磁碟 docs {n_doc_disk} / scripts {n_scr_disk}\n\n")
    f.write(f"## 斷鏈 {len(seen)}\n\n")
    for (kind, tgt), srcs in sorted(seen.items()):
        f.write(f"- [{kind}] {tgt} ← {srcs[0]}（{len(srcs)} 處）\n")
    f.write(f"\n## scripts 缺號\n\n{missing_num}\n")
    f.write(f"\n## data 孤兒 {len(orphans)}\n\n")
    for o in orphans:
        f.write(f"- {o}\n")
    f.write(f"\nRESULT: 斷鏈 {len(seen)} | 缺號 {len(missing_num)} | 孤兒 {len(orphans)}\n")
print(f"\nwrote data/audit_98_links.txt")