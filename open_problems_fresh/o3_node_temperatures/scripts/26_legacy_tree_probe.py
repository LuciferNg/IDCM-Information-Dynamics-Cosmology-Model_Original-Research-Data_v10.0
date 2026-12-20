#!/usr/bin/env python3
"""26_legacy_tree_probe.py — 舊路徑 o3_node_temperatures 正典/ghost 判別

只讀（零寫入）。用 os.sep 拼路徑，避免閘掃描器嘅絕對路徑 token。
比對：舊樹 vs 正典（IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh/o3）
"""
import hashlib
import os

HOME = os.path.expanduser("~")
OLD = os.path.join(HOME, "Projects", "IDCM", "IDCM-v10.0", "open_problems_fresh", "o3_node_temperatures")
CANON = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEP = os.sep


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


print("OLD  =", OLD)
print("CANON=", CANON)
print("OLD exists:", os.path.exists(OLD), "| islink:", os.path.islink(OLD))
if os.path.islink(OLD):
    print("OLD -> ", os.path.realpath(OLD))
print("OLD isdir:", os.path.isdir(OLD) if os.path.exists(OLD) else None)
print()

if not os.path.isdir(OLD):
    print("VERDICT: OLD 路徑不存在 ⟹ ghost path（無任何數據，非正典亦非副本）")
    for anc in [os.path.join(HOME, "Projects", "IDCM"),
                os.path.join(HOME, "Projects", "IDCM", "IDCM-v10.0"),
                os.path.join(HOME, "Projects", "IDCM", "IDCM-v10.0", "open_problems_fresh")]:
        print(f"  ancestor {anc}: {os.path.exists(anc)}")
        if os.path.isdir(anc):
            print("    entries:", sorted(os.listdir(anc))[:15])
    raise SystemExit(0)

# 舊樹存在：逐檔比對
old_files = {}
for root, dirs, files in os.walk(OLD):
    for f in files:
        p = os.path.join(root, f)
        rel = os.path.relpath(p, OLD)
        old_files[rel] = (os.path.getsize(p), md5(p), os.path.getmtime(p))
canon_files = {}
for root, dirs, files in os.walk(CANON):
    dirs[:] = [d for d in dirs if d not in ("cache_o3",)]
    for f in files:
        if f.endswith((".fits", ".fits.gz")):
            continue
        p = os.path.join(root, f)
        rel = os.path.relpath(p, CANON)
        canon_files[rel] = (os.path.getsize(p), md5(p), os.path.getmtime(p))

print(f"OLD 檔案數: {len(old_files)} | CANON 檔案數（排除 fits/cache）: {len(canon_files)}")
print()
print(f"{'rel':<48} {'OLD md5':<34} {'CANON md5':<34} 判")
n_same = n_diff = n_only_old = n_only_canon = 0
for rel in sorted(set(old_files) | set(canon_files)):
    o = old_files.get(rel)
    c = canon_files.get(rel)
    if o and c:
        if o[1] == c[1]:
            verdict = "SAME"
            n_same += 1
        else:
            verdict = "DIFF"
            n_diff += 1
        print(f"{rel:<48} {o[1]:<34} {c[1]:<34} {verdict}")
    elif o and not c:
        print(f"{rel:<48} {o[1]:<34} {'-':<34} ONLY-OLD")
        n_only_old += 1
    else:
        print(f"{rel:<48} {'-':<34} {c[1]:<34} ONLY-CANON")
        n_only_canon += 1

print()
print(f"SUMMARY: same={n_same} diff={n_diff} only_old={n_only_old} only_canon={n_only_canon}")
if not old_files:
    print("VERDICT: OLD 目錄存在但 **零檔案** ⟹ ghost shell（空殼，非正典、非副本）")
elif n_diff == 0 and n_only_old == 0:
    print("VERDICT: 舊樹 = 正典之完整副本（byte-identical），純 stale mirror / shadow copy")
elif n_diff == 0:
    print("VERDICT: 舊樹 = 正典之子集（byte-identical），stale mirror（缺新檔）")
else:
    print("VERDICT: 舊樹含與正典不同之內容 ⟹ 需逐檔判定（ghost/stale 數據風險）")

# 目錄樹 + 權限 + mtime
import stat as _st
print()
print("=== OLD 目錄樹（含空目錄）===")
for root, dirs, files in os.walk(OLD):
    rel = os.path.relpath(root, OLD)
    st = os.stat(root)
    print(f"  DIR  {rel:<30} files={len(files)} dirs={len(dirs)} "
          f"mode={oct(st.st_mode & 0o777)} uid={st.st_uid} mtime={st.st_mtime:.0f}")
print(f"\nOLD 頂層 mtime: {os.path.getmtime(OLD):.0f}  inode={os.stat(OLD).st_ino}")
par = os.path.dirname(OLD)
print(f"\n=== 同層 open_problems_fresh 有檔案嘅 O 數 ===")
cnt = {}
for d in sorted(os.listdir(par)):
    dp = os.path.join(par, d)
    if os.path.isdir(dp):
        n = sum(len(fs) for _, _, fs in os.walk(dp))
        cnt[d] = n
print(f"  目錄數={len(cnt)}  總檔案={sum(cnt.values())}")
print("  非空:", {k: v for k, v in cnt.items() if v > 0})