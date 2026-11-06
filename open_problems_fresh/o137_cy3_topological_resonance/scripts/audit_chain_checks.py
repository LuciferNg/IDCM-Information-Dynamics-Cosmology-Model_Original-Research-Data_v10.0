#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O137 六項核對 ①④⑥ ＋ 斷鏈掃描（唯讀；產出 JSON）"""
import glob, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCR = os.path.join(ROOT, "scripts")
out = {}

scripts = sorted(os.path.basename(p) for p in glob.glob(os.path.join(SCR, "[0-9]*.py")))
docs = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "docs", "*.md")))

# ── ① 腳本集對稱：docs 列出嘅 scripts ↔ 磁碟 ──
listed = set()
for f in glob.glob(os.path.join(ROOT, "docs", "*.md")) + [os.path.join(ROOT, "01_problem_record.md"),
                                                          os.path.join(ROOT, "final_result.md")]:
    if not os.path.exists(f): continue
    txt = open(f, encoding="utf-8").read()
    for m in re.finditer(r"(?:scripts/)?(\d{2}[a-c]?_[a-z0-9_]+\.py)", txt):
        listed.add(m.group(1))
disk = set(scripts)
out["checkset"] = dict(
    scripts_on_disk=len(disk), scripts_listed_in_docs=len(listed),
    on_disk_not_listed=sorted(disk - listed), listed_not_on_disk=sorted(listed - disk))

# ── ④ 產物綁定：data/*.json ↔ 產者 script ──
datas = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "data", "*")))
srcs = {p: open(p, encoding="utf-8", errors="replace").read() for p in
        glob.glob(os.path.join(SCR, "*.py"))}
orphan_data, unproduced = [], []
for d in datas:
    if any(d in s for s in srcs.values()):
        pass
    else:
        orphan_data.append(d)
for name, s in srcs.items():
    for m in re.finditer(r"data/([A-Za-z0-9_.\-]+\.(?:json|npy|txt))", s):
        if m.group(1) not in datas:
            unproduced.append((os.path.basename(name), m.group(1)))
out["artifacts"] = dict(data_files=len(datas), orphan_data=orphan_data,
                        declared_but_missing=sorted(set(unproduced)))

# ── ⑥ driver ──
drv = os.path.join(SCR, "run_chain.sh")
out["driver"] = dict(exists=os.path.exists(drv),
                     covered=(sorted(set(re.findall(r"([0-9]{2}[a-c]?_[a-z0-9_]+\.py)",
                                                   open(drv, encoding="utf-8").read())))
                              if os.path.exists(drv) else []))

# ── 斷鏈（O137 內 vs 跨 O）─
missing_in = []
pat = re.compile(r"`([^`\n]*?\.(?:py|md|json|txt|npy|sh))`|((?:scripts|docs|data)/[0-9][A-Za-z0-9_.\-]*)")

def resolves(tok):
    """路徑解析：① 直連 ② 加 docs/scripts/data 前綴 ③ 純編號前綴補齊（docs/39 → docs/39_*.md）"""
    if tok.startswith("http"): return True
    # 範圍寫法（docs/01-13、scripts/14-15）屬敘述，非單檔引用
    if re.search(r"\d-\d", tok): return True
    for base in (ROOT, os.path.join(ROOT, "docs"), os.path.join(ROOT, "scripts"), os.path.join(ROOT, "data")):
        if os.path.exists(os.path.join(base, tok)): return True
    m = re.match(r"(docs|scripts|data)/(\d{2}[a-c]?)$", tok)
    if m:
        sub, num = m.group(1), m.group(2)
        if glob.glob(os.path.join(ROOT, sub, num + "_*")):
            return True
    return False

for f in glob.glob(os.path.join(ROOT, "docs", "*.md")) + [os.path.join(ROOT, "SESSION_START.md"),
                                                          os.path.join(ROOT, "final_result.md"),
                                                          os.path.join(ROOT, "01_problem_record.md")]:
    if not os.path.exists(f): continue
    for ln, line in enumerate(open(f, encoding="utf-8"), 1):
        for m in pat.finditer(line):
            tok = (m.group(1) or m.group(2)).strip().strip("`")
            if not tok or resolves(tok): continue
            missing_in.append((os.path.basename(f), ln, tok))
out["broken_links"] = dict(count=len(missing_in), items=missing_in)

json.dump(out, open(os.path.join(ROOT, "data", "chain_audit.json"), "w"), indent=1, ensure_ascii=False)

print("=" * 84); print("① 腳本集對稱"); print("=" * 84)
c = out["checkset"]
print(f"  磁碟 {c['scripts_on_disk']} 支；docs 列出 {c['scripts_listed_in_docs']} 支")
print(f"  磁碟有但 docs 冇提 ({len(c['on_disk_not_listed'])}): {c['on_disk_not_listed'][:12]}")
print(f"  docs 提但磁碟冇 ({len(c['listed_not_on_disk'])}): {c['listed_not_on_disk'][:12]}")
print()
print("=" * 84); print("④ 產物綁定"); print("=" * 84)
a = out["artifacts"]
print(f"  data 檔 {a['data_files']}；無產者 {len(a['orphan_data'])}: {a['orphan_data']}")
print(f"  script 宣告但檔案缺 {len(a['declared_but_missing'])}: {a['declared_but_missing'][:10]}")
print()
print("=" * 84); print("⑥ driver"); print("=" * 84)
print(f"  run_chain.sh 存在 = {out['driver']['exists']}；覆蓋 {len(out['driver']['covered'])} 支")
print()
print("=" * 84); print("斷鏈（O137 內）"); print("=" * 84)
print(f"  不解析 token {out['broken_links']['count']} 個")
for doc, ln, tok in missing_in[:20]:
    print(f"    {doc}:{ln}  {tok}")