#!/usr/bin/env python3
"""
O22 audit-verify — A–F 六層全鏈審計
========================================
A 檔件層: 腳本/文檔/data 雙向覆蓋、四件套齊、推導文檔存在、時序索引
B 重跑層: 逐支重跑 scripts/01,02,99 (生產/驗證支; 98 為審計支不重跑)
C 首原理層: 獨立重算核心統計 (不讀 results.json)
D 判詞層: 四件套狀態字一致、撤回值標記
E 版式層: final_result 行數、README 行數、編號連續性

規則: 禁 git; stdout 禁時間戳/隨機值; 兩跑 byte-identical
"""

import os
import re
import glob
import json
import math
import subprocess
import numpy as np
from scipy.stats import spearmanr

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.dirname(OUT)

checks = []
def chk(name, cond, detail=""):
    checks.append((name, bool(cond), detail))

# ═══════════════ A. 檔件層 ═══════════════
print("=" * 66)
print("A. 檔件層")
print("=" * 66)

scripts = sorted(os.path.basename(p) for p in glob.glob(f"{OUT}/scripts/*.py"))
data = sorted(os.path.basename(p) for p in glob.glob(f"{OUT}/data/*"))
mds = sorted(os.path.basename(p) for p in glob.glob(f"{OUT}/*.md"))
logs = sorted(os.path.basename(p) for p in glob.glob(f"{OUT}/logs/*"))

EXPECT_SCRIPTS = {"01_antipodal_correlation.py", "02_cross_map_verification.py",
                  "98_doc_audit.py", "99_verify.py", "97_audit_verify.py"}
chk("A1 scripts 集合 == 預期", set(scripts) == EXPECT_SCRIPTS,
    f"({len(scripts)} 支: {sorted(set(scripts) ^ EXPECT_SCRIPTS) or 'exact'})")

EXPECT_DATA = {"results.json", "cross_map_results.json"}
chk("A2 data 集合 == 預期", set(data) == EXPECT_DATA,
    f"({len(data)} 份: {sorted(set(data) ^ EXPECT_DATA) or 'exact'})")

EXPECT_MD = {"problem_start.md", "SESSION_START.md", "README.md", "final_result.md",
             "01_problem_record.md", "02_results.md", "03_derivation.md"}
chk("A3 四件套＋索引＋推導文檔齊", set(mds) == EXPECT_MD,
    f"({len(mds)} 份: {sorted(set(mds) ^ EXPECT_MD) or 'exact'})")

# 雙向覆蓋: 文檔引用 scripts ↔ 實體
all_md_txt = ""
for m in mds:
    all_md_txt += open(f"{OUT}/{m}").read()
ref_scripts = set(re.findall(r'scripts/(\d+[A-Za-z0-9_]*\.py)', all_md_txt))
# 上游腳本白名單（引別記錄腳本：O3 scripts/17_antipodal_pairs.py）
UPSTREAM = {"17_antipodal_pairs.py"}
orphan_scripts = set(scripts) - ref_scripts - {"97_audit_verify.py"}  # 審計支自身豁免
broken_scripts = ref_scripts - set(scripts) - UPSTREAM
chk("A4a 無孤兒腳本", not orphan_scripts, f"({sorted(orphan_scripts) or 'none'})")
chk("A4b 無斷鏈腳本引用", not broken_scripts,
    f"({sorted(broken_scripts) or 'none'}; 上游豁免 {len(UPSTREAM)})")

# data 雙向覆蓋（檔名可無數字前綴：results.json / cross_map_results.json）
ref_data = set(re.findall(r'data/([A-Za-z0-9_.]+\.json)', all_md_txt))
orphan_data = set(data) - ref_data
broken_data = ref_data - set(data)
chk("A5a 無孤兒 data", not orphan_data, f"({sorted(orphan_data) or 'none'})")
chk("A5b 無斷鏈 data 引用", not broken_data, f"({sorted(broken_data) or 'none'})")

# logs 覆蓋
EXPECT_LOGS = {f"{os.path.splitext(s)[0]}.txt" for s in scripts if s != "97_audit_verify.py"}
chk("A6 每支生產/驗證支有 log", EXPECT_LOGS <= set(logs),
    f"({sorted(EXPECT_LOGS - set(logs)) or 'all present'})")

# 時序索引
rec_txt = open(f"{OUT}/01_problem_record.md").read()
chk("A7 01 含推導時序索引", "推導時序索引" in rec_txt)
seq_rows = re.findall(r'^\|\s*(\d+)\*?\s*\|\s*(2026-\d\d-\d\d)\s*\|', rec_txt, re.M)
chk("A8 時序索引 ≥6 步且步號連續", len(seq_rows) >= 6 and [int(r[0]) for r in seq_rows] == list(range(1, len(seq_rows)+1)),
    f"({len(seq_rows)} 步)")

# 推導文檔七段
deriv_txt = open(f"{OUT}/03_derivation.md").read()
SEVEN = ["問題陳述", "前設", "推導步驟", "數值", "驗證", "判詞與殘留", "檔案索引"]
missing_seg = [s for s in SEVEN if s not in deriv_txt]
chk("A9 推導文檔七段齊", not missing_seg, f"(缺: {missing_seg or 'none'})")

# ═══════════════ B. 重跑層 ═══════════════
print("\n" + "=" * 66)
print("B. 重跑層（顯式列支，禁 glob；98 為審計支不重跑）")
print("=" * 66)

RERUN = ["01_antipodal_correlation.py", "02_cross_map_verification.py", "99_verify.py"]
for s in RERUN:
    r = subprocess.run(["/usr/bin/python3", f"{OUT}/scripts/{s}"],
                       capture_output=True, text=True, timeout=900, cwd=OUT)
    out = r.stdout + r.stderr
    chk(f"B {s} exit 0", r.returncode == 0, f"(rc={r.returncode})")
    m = re.search(r'✅ 通過:\s*(\d+)', out)
    if m:
        chk(f"B {s} PASS 數 >0", int(m.group(1)) > 0, f"({m.group(1)} PASS)")
    else:
        # 01/02 無 PASS tally，改核關鍵輸出存在
        chk(f"B {s} 輸出完整", "30 對" in out or "ρ=" in out or "=== 基本統計" in out)

# ═══════════════ C. 首原理層（不讀 results.json）═══════════════
print("\n" + "=" * 66)
print("C. 首原理獨立重算（不讀任何 JSON 輸出）")
print("=" * 66)

# 幾何
nodes = []
for line in open(f"{BASE}/cmb_cold_spot/data/a5_nodes.txt"):
    ra, dec = map(float, line.split())
    nodes.append((ra, dec))
V = np.array([[math.cos(math.radians(d))*math.cos(math.radians(r)),
               math.cos(math.radians(d))*math.sin(math.radians(r)),
               math.sin(math.radians(d))] for r, d in nodes])

temps, colors, lats, hops = {}, {}, {}, {}
for line in open(f"{BASE}/o3_node_temperatures/data/node_temps.txt"):
    if line.startswith('#') or not line.strip(): continue
    p = line.split()
    i = int(p[0]); colors[i] = int(p[1]); temps[i] = float(p[2]); lats[i] = float(p[4]); hops[i] = int(p[5])

pairs, ang_all = [], []
for i in range(60):
    for j in range(i+1, 60):
        a = math.degrees(math.acos(np.clip(float(V[i] @ V[j]), -1, 1)))
        if a > 170:
            pairs.append((i, j)); ang_all.append(a)

ti = np.array([temps[i] for i, j in pairs])
tj = np.array([temps[j] for i, j in pairs])
rho, pv = spearmanr(ti, tj)

chk("C1 對徑對數 = 30", len(pairs) == 30, f"({len(pairs)})")
chk("C2 角距離全 174.66°", all(abs(a - 174.66) < 0.01 for a in ang_all),
    f"(min={min(ang_all):.2f}, max={max(ang_all):.2f})")
chk("C3 全部同色", all(colors[i] == colors[j] for i, j in pairs))
chk("C4 全部 hop 和=8", all(hops[i] + hops[j] == 8 for i, j in pairs))
chk("C5 Spearman ρ = -0.300111", abs(rho - (-0.300111234705228)) < 1e-9, f"(recomputed {rho:.12f})")
chk("C6 Spearman p = 0.107109", abs(pv - 0.10710942260432398) < 1e-9, f"(recomputed {pv:.12f})")
chk("C7 |ΔT| mean = 55.9872", abs(np.abs(ti-tj).mean() - 55.98724666666667) < 1e-6,
    f"({np.abs(ti-tj).mean():.6f})")
chk("C8 |ΔT| median = 38.6240", abs(np.median(np.abs(ti-tj)) - 38.624) < 1e-6,
    f"({np.median(np.abs(ti-tj)):.6f})")
chk("C9 |ΔT| max = 178.6643", abs(np.abs(ti-tj).max() - 178.6643) < 1e-4,
    f"({np.abs(ti-tj).max():.4f})")
chk("C10 T×T 負/正 = 19/11", int((ti*tj < 0).sum()) == 19 and int((ti*tj > 0).sum()) == 11,
    f"({int((ti*tj<0).sum())}/{int((ti*tj>0).sum())})")
chk("C11 T_sum mean = -2.4990", abs((ti+tj).mean() - (-2.498993333334)) < 1e-6,
    f"({(ti+tj).mean():.6f})")
chk("C12 T_sum std = 55.7020", abs((ti+tj).std() - 55.70196281251935) < 1e-6,
    f"({(ti+tj).std():.6f})")

# 高緯/銀河盤
mh = np.array([abs(lats[i]) >= 20 and abs(lats[j]) >= 20 for i, j in pairs])
mg = np.array([abs(lats[i]) < 20 and abs(lats[j]) < 20 for i, j in pairs])
rh = spearmanr(ti[mh], tj[mh])[0]; rg = spearmanr(ti[mg], tj[mg])[0]
chk("C13 高緯 19 對 ρ=-0.271930", int(mh.sum()) == 19 and abs(rh - (-0.2719298245614035)) < 1e-9, f"({int(mh.sum())}, {rh:.12f})")
chk("C14 銀河盤 11 對 ρ=+0.209091", int(mg.sum()) == 11 and abs(rg - 0.20909090909090913) < 1e-9, f"({int(mg.sum())}, {rg:.12f})")
chk("C15 一高一低 0 對", int((~mh & ~mg).sum()) == 0, f"({int((~mh & ~mg).sum())})")

# 端點
chk("C16 #10 = -11.6796", abs(temps[10] - (-11.6796)) < 1e-4, f"({temps[10]:.4f})")
chk("C17 #25 = +10.3534", abs(temps[25] - 10.3534) < 1e-4, f"({temps[25]:.4f})")
chk("C18 #22 = -23.6316", abs(temps[22] - (-23.6316)) < 1e-4, f"({temps[22]:.4f})")
chk("C19 #32 = -4.1348", abs(temps[32] - (-4.1348)) < 1e-4, f"({temps[32]:.4f})")
chk("C20 #0 (冷斑) = -134.1893", abs(temps[0] - (-134.1893)) < 1e-4, f"({temps[0]:.4f})")
chk("C21 #57 = +8.2073", abs(temps[57] - 8.2073) < 1e-4, f"({temps[57]:.4f})")

# ═══════════════ D. 判詞層 ═══════════════
print("\n" + "=" * 66)
print("D. 判詞層")
print("=" * 66)

fr_txt = open(f"{OUT}/final_result.md").read()
ps_txt = open(f"{OUT}/problem_start.md").read()
rd_txt = open(f"{OUT}/README.md").read()
res_txt = open(f"{OUT}/02_results.md").read()

# Unicode 正規化（U+2212 減號 / U+FF0B 全角加號 ⟹ ASCII），確保跨文檔字形差異不造成假 FAIL
def norm(t):
    return t.translate(str.maketrans({"−": "-", "＋": "+", "–": "-", "—": "-"}))
fr_n, ps_n, rd_n, res_n = norm(fr_txt), norm(ps_txt), norm(rd_txt), norm(res_txt)

chk("D1 final_result 狀態 🟢 已閉合", "🟢 已閉合" in fr_txt)
chk("D2 problem_start 狀態 🟢", "🟢 已閉合" in ps_txt)
chk("D3 README 狀態 🟢", "🟢 已閉合" in rd_txt)
chk("D4 02_results 狀態 ✅ 完成", "✅ 完成" in res_txt)
chk("D5 四件套 ρ 值一致 (-0.3001)", all("-0.300" in t for t in [fr_n, ps_n, rd_n, res_n]))
chk("D6 四件套 p 值一致 (0.1071)", all("0.1071" in t for t in [fr_n, ps_n, rd_n, res_n]))
chk("D7 四件套 19/11 一致", ("19 負 / 11 正" in fr_n and "19 / 11" in ps_n
                            and "19 負 / 11 正" in rd_n and "19/11" in res_n))
chk("D8 四件套高緯/銀河盤一致", all(("-0.27" in t and ("0.21" in t or "0.209" in t))
                                  for t in [fr_n, ps_n, rd_n, res_n]))
chk("D9 02_results 記錄 max 對 = 9↔54", "178.66" in res_n and "9↔54" in res_n,
    f"(178.66={'178.66' in res_n}, 9↔54={'9↔54' in res_n})")
chk("D10 99_verify 62/62 記錄", "62/62" in fr_n and "62/62" in ps_n and "62/62" in res_n)
chk("D11 98_doc_audit 91/91 記錄", "91/91" in ps_n and "91/91" in rd_n and "91/91" in res_n)

# ═══════════════ E. 版式層 ═══════════════
print("\n" + "=" * 66)
print("E. 版式層")
print("=" * 66)

n_fr = len(fr_txt.splitlines())
n_rd = len(rd_txt.splitlines())
chk("E1 final_result 行數 ≤25", n_fr <= 25, f"({n_fr} 行)")
chk("E2 README 行數 ≤95", n_rd <= 95, f"({n_rd} 行)")

md_nums = sorted({int(os.path.basename(m).split('_')[0]) for m in mds
                  if re.match(r'\d\d_', os.path.basename(m))})
chk("E3 root 文檔編號連續 (01,02,03)", md_nums == [1, 2, 3], f"({md_nums})")

# 決定性: 生產/驗證支 log 齊（排除審計支自身 log —— 活計數陷阱）
prod_logs = [l for l in logs if not l.startswith("97_audit_verify")]
chk("E4 生產/驗證支 log 齊 4 份（排除審計支自身）", len(prod_logs) == 4,
    f"({len(prod_logs)} 份: {sorted(prod_logs)})")
chk("E5 審計支自身 log 存在（兩跑對照）",
    os.path.exists(f"{OUT}/logs/97_audit_verify_a.txt"), "(a/b 兩跑)")

# ═══════════════ 結果 ═══════════════
print("\n" + "=" * 66)
npass = sum(1 for _, ok, _ in checks if ok)
for name, ok, det in checks:
    print(f"  {'[PASS]' if ok else '[FAIL]'} {name} {det}")
print("=" * 66)
print(f"AUDIT RESULT: {npass}/{len(checks)} PASS")
if npass != len(checks):
    print("FAIL 項:")
    for name, ok, det in checks:
        if not ok: print(f"  - {name} {det}")
raise SystemExit(0 if npass == len(checks) else 1)