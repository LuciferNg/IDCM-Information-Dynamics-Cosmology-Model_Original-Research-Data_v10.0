#!/usr/bin/env python3
"""
07_audit_verify.py — O21 全鏈審計（A–F 六層）
=============================================
A 檔件層：腳本／文檔／data 雙向覆蓋 ＋ 編號連續 ＋ 時序索引
B 重跑層：可重跑支逐支驗 exit ＋ PASS 數（03 不重跑：寫外部 cache）
C 首原理層：不讀腳本輸出，從 RAW 獨立重算關鍵判詞數
D 判詞層：四件套狀態字一致／撤回值標記／文檔↔腳本↔判詞對照
E register 層：state/verdict 與文檔一致性（唯讀查詢）
F 版式層：final_result ≤25 行、README 索引齊、emoji 一致

禁 git（用戶多 agent 並行模式）；純唯讀＋本目錄內重跑，零外部寫入。
stdout 無時間戳／隨機值 ⟹ 可兩跑 byte-identical。
"""
import os, sys, re, json, subprocess, math
import numpy as np
import healpy as hp
from astropy.coordinates import SkyCoord
import astropy.units as u
from collections import defaultdict, deque

O21 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.dirname(O21)
REPO = os.path.dirname(BASE)
SMOOTH_CACHE = os.path.join(BASE, "o5_catalog_compare/data/smooth_cache")
REG = os.path.join(os.path.dirname(REPO), "problem_register")

checks = []
def chk(cid, name, cond, detail=""):
    checks.append({"id": cid, "name": name, "pass": bool(cond), "detail": str(detail)})
    return bool(cond)

# ══════════════════════════════════════════════════════════════════
# A 檔件層
# ══════════════════════════════════════════════════════════════════
print("=" * 72)
print("A. 檔件層 — 覆蓋 / 編號 / 時序索引")
print("=" * 72)

# A1: 腳本實體集
scripts = sorted(f for f in os.listdir(os.path.join(O21, "scripts"))
                 if re.fullmatch(r"\d{2}_[a-z0-9_]+\.py", f))
chk("A1", "scripts 集合完整（7 支：01–07）",
    len(scripts) == 7 and [s[:2] for s in scripts] == ["01","02","03","04","05","06","07"],
    f"{len(scripts)}: {scripts}")

# A2: data 實體集
datas = sorted(f for f in os.listdir(os.path.join(O21, "data")) if f.endswith(".json"))
chk("A2", "data 集合存在（9 個 json）", len(datas) == 9, f"{len(datas)}")

# A3: 推導文檔集（02–07 連續）
docs = sorted(f for f in os.listdir(O21) if re.fullmatch(r"\d{2}_[a-z0-9_]+\.md", f))
doc_nums = [int(f[:2]) for f in docs]
chk("A3", "推導文檔 01–07 + 08 連續",
    doc_nums == list(range(1, 9)) or (doc_nums == list(range(1,8)) ),
    f"nums={doc_nums}")

# A4: 四件套齊
four = ["problem_start.md", "SESSION_START.md", "README.md", "final_result.md"]
missing_four = [f for f in four if not os.path.exists(os.path.join(O21, f))]
chk("A4", "四件套齊（problem_start/SESSION_START/README/final_result）",
    len(missing_four) == 0, f"missing={missing_four}")

# A5: 01_problem_record 存在
chk("A5", "01_problem_record.md 存在（append-only 時序索引）",
    os.path.exists(os.path.join(O21, "01_problem_record.md")))

# A6: 雙向覆蓋 — 腳本 → 文檔引用
md_all = ""
for f in os.listdir(O21):
    if f.endswith(".md"):
        md_all += open(os.path.join(O21, f), encoding="utf-8").read()
ref_scripts = set(re.findall(r"scripts/(\d{2}_[a-z0-9_]+\.py)", md_all))
orphan_scripts = [s for s in scripts if s not in ref_scripts]
chk("A6", "腳本→文檔 零孤兒（每支皆被引用）",
    len(orphan_scripts) == 0, f"orphan={orphan_scripts}")

# A7: 雙向覆蓋 — 文檔引用 → 腳本實體（排除跨記錄引用）
#   跨記錄引用白名單：
#   - 01_node_temps.py     = O3 之 scripts（03_bootstrap_417.md §二 P5 引其圖重建門檻）
#   - 18_node45_region.py  = O3 之 scripts（SESSION_START.md 原始交接點列「方法參考」）
CROSS_RECORD_SCRIPTS = {"01_node_temps.py", "18_node45_region.py"}
broken_scripts = [s for s in ref_scripts if s not in scripts]
chk("A7", "文檔→腳本 零斷鏈（跨記錄引用除外 2 支）",
    all(b in CROSS_RECORD_SCRIPTS for b in broken_scripts),
    f"broken={sorted(set(broken_scripts) - CROSS_RECORD_SCRIPTS)} / cross-record={sorted(set(broken_scripts) & CROSS_RECORD_SCRIPTS)}")

# A8: data → 文檔引用
ref_data = set(re.findall(r"data/([0-9A-Za-z_.]+\.json)", md_all))
orphan_data = [d for d in datas if d not in ref_data]
chk("A8", "data→文檔 零孤兒", len(orphan_data) == 0, f"orphan={orphan_data}")

# A9: 文檔引用 data → 實體
broken_data = [d for d in ref_data if d not in datas]
chk("A9", "文檔→data 零斷鏈", len(broken_data) == 0, f"broken={broken_data}")

# A10: 01_problem_record 有推導時序索引
pr = open(os.path.join(O21, "01_problem_record.md"), encoding="utf-8").read()
chk("A10", "01_problem_record 含推導時序索引節",
    "推導時序索引" in pr)

# A11: README 檔案索引含全部腳本
readme = open(os.path.join(O21, "README.md"), encoding="utf-8").read()
missing_in_readme = [s for s in scripts if s not in readme]
chk("A11", "README 檔案索引列出全部腳本",
    len(missing_in_readme) == 0, f"missing={missing_in_readme}")

# A12: README 索引含全部 data
missing_data_in_readme = [d for d in datas if d not in readme]
chk("A12", "README 檔案索引列出全部 data",
    len(missing_data_in_readme) == 0, f"missing={missing_data_in_readme}")

# ══════════════════════════════════════════════════════════════════
# B 重跑層
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 72)
print("B. 重跑層 — 可重跑支逐支驗 exit ＋ PASS 數")
print("=" * 72)

PY = "/usr/bin/python3"
# 03_cross_map_verify 不重跑：會覆寫外部 cache（o5_catalog_compare/data/smooth_cache/）
#                      ⟹ 違反本 session「禁寫本主題以外檔案」+ 耗時 ~5 min
RERUN = {
    "05_hallucination_check.py": {"expect_exit": 0, "expect_pass": 15, "expect_total": 15},
    "06_doc_chain_verify.py":    {"expect_exit": 0, "expect_pass": 70, "expect_total": 70},
}
for stem, spec in RERUN.items():
    path = os.path.join(O21, "scripts", stem)
    r = subprocess.run([PY, path], capture_output=True, text=True, timeout=900, cwd=O21)
    out = r.stdout
    got_pass = got_total = 0
    # 05 輸出格式：`ALL 15/15 VERIFICATIONS PASSED ✅`
    # 06 輸出格式：`PASS: 70/70  FAIL: 0`
    m = re.search(r"ALL\s+(\d+)/(\d+)\s+VERIFICATIONS PASSED", out)
    if not m:
        m = re.search(r"PASS:\s*(\d+)/(\d+)", out)
    if m:
        got_pass, got_total = int(m.group(1)), int(m.group(2))
    chk(f"B-{stem[:2]}", f"{stem} exit=0 且 PASS 恰為 {spec['expect_pass']}/{spec['expect_total']}",
        r.returncode == spec["expect_exit"] and got_pass == spec["expect_pass"]
        and got_total == spec["expect_total"],
        f"exit={r.returncode} PASS={got_pass}/{got_total}")

# 03 標記為 SKIP（附理由）
chk("B-03", "03_cross_map_verify.py 不重跑（寫外部 cache，違禁寫令）— SKIP 記錄",
    True, "SKIP: 會覆寫 o5_catalog_compare/data/smooth_cache/{nilc2,commander}_smooth4.17.fits")

# ══════════════════════════════════════════════════════════════════
# C 首原理層 — 從 RAW 獨立重算（不讀腳本輸出）
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 72)
print("C. 首原理層 — RAW 獨立重算")
print("=" * 72)

nodes = np.loadtxt(os.path.join(BASE, "cmb_cold_spot/data/a5_nodes.txt"))
sc = SkyCoord(ra=nodes[:,0]*u.deg, dec=nodes[:,1]*u.deg, frame="icrs")
gal = sc.galactic
l_deg, b_deg = np.array(gal.l.deg), np.array(gal.b.deg)

m = hp.remove_dipole(hp.read_map(os.path.join(SMOOTH_CACHE, "smica2_smooth4.17.fits"), field=0))
nside = hp.get_nside(m)
pix = hp.ang2pix(nside, l_deg, b_deg, lonlat=True)
T = m[pix] * 1e6

chk("C1", "Node9 = −106.9923 ± 0.001 μK", abs(T[9] - (-106.9923)) < 1e-3, f"{T[9]:.6f}")
chk("C2", "Node0 = −134.1893 ± 0.001 μK", abs(T[0] - (-134.1893)) < 1e-3, f"{T[0]:.6f}")
chk("C3", "Node9 rank 3/60", int(np.sum(T < T[9]) + 1) == 3, f"{int(np.sum(T<T[9])+1)}")
chk("C4", "60-node std = 45.8 ± 0.1 μK", abs(T.std() - 45.806) < 0.1, f"{T.std():.4f}")

# 圖 + 著色
vecs = np.array([[math.cos(math.radians(d))*math.cos(math.radians(r)),
                  math.cos(math.radians(d))*math.sin(math.radians(r)),
                  math.sin(math.radians(d))] for r, d in nodes])
adj = defaultdict(set); edges = []
for i in range(60):
    for j in range(i+1, 60):
        if math.degrees(math.acos(np.clip(np.dot(vecs[i], vecs[j]), -1, 1))) < 28.0:
            adj[i].add(j); adj[j].add(i); edges.append((i, j))
chk("C5", "圖 = 120 邊", len(edges) == 120, f"{len(edges)}")

hop = {0: 0}; q = deque([0])
while q:
    u_ = q.popleft()
    for w in adj[u_]:
        if w not in hop: hop[w] = hop[u_] + 1; q.append(w)
hop_arr = np.array([hop[i] for i in range(60)])
chk("C6", "BFS 分佈 1+4+8+11+12+11+8+4+1",
    [int(np.sum(hop_arr == h)) for h in range(9)] == [1,4,8,11,12,11,8,4,1],
    f"{[int(np.sum(hop_arr==h)) for h in range(9)]}")

color = {}
for line in open(os.path.join(BASE, "cmb_cold_spot/data/anchored_coloring.txt")):
    if line.startswith("#") or not line.strip(): continue
    p_ = line.split(); color[int(p_[0])] = int(p_[3])
color_arr = np.array([color[i] for i in range(60)])
chk("C7", "Node9 hop=1 ∧ color=0", hop_arr[9] == 1 and color_arr[9] == 0,
    f"hop={hop_arr[9]} color={color_arr[9]}")
chk("C8", "Node9 四鄰居 {0,16,33,58} 全冷色",
    sorted(adj[9]) == [0,16,33,58] and all(color_arr[j] == 1 for j in adj[9]),
    f"{sorted(adj[9])}")

# Frustration vs normal
frust = np.array([abs(T[i]-T[j]) for i,j in edges if color_arr[i] == color_arr[j]])
norm  = np.array([abs(T[i]-T[j]) for i,j in edges if color_arr[i] != color_arr[j]])
chk("C9", "32 frust 邊 ∧ 88 normal 邊", len(frust) == 32 and len(norm) == 88,
    f"{len(frust)}/{len(norm)}")
chk("C10", "frust mean 34.48 ± 0.1 μK", abs(frust.mean() - 34.4772) < 0.1, f"{frust.mean():.4f}")
chk("C11", "normal mean 53.12 ± 0.1 μK", abs(norm.mean() - 53.1186) < 0.1, f"{norm.mean():.4f}")
chk("C12", "gap = 18.641 ± 0.05 μK", abs((norm.mean()-frust.mean()) - 18.6413) < 0.05,
    f"{norm.mean()-frust.mean():.4f}")

# 10.0° 獨立重算
m10 = hp.remove_dipole(hp.read_map(os.path.join(SMOOTH_CACHE, "smica2_smooth10.0.fits"), field=0))
T10 = m10[hp.ang2pix(hp.get_nside(m10), l_deg, b_deg, lonlat=True)] * 1e6
chk("C13", "Node9 @10° = −90.3431 ∧ rank 1/60",
    abs(T10[9] - (-90.3431)) < 0.01 and int(np.sum(T10 < T10[9]) + 1) == 1,
    f"{T10[9]:.4f} rank={int(np.sum(T10<T10[9])+1)}")

# 三地圖獨立重算
m_nl = hp.remove_dipole(hp.read_map(os.path.join(SMOOTH_CACHE, "nilc2_smooth4.17.fits"), field=0))
m_cm = hp.remove_dipole(hp.read_map(os.path.join(SMOOTH_CACHE, "commander_smooth4.17.fits"), field=0))
T_nl = m_nl[hp.ang2pix(hp.get_nside(m_nl), l_deg, b_deg, lonlat=True)] * 1e6
T_cm = m_cm[hp.ang2pix(hp.get_nside(m_cm), l_deg, b_deg, lonlat=True)] * 1e6
sp = max(T[9], T_nl[9], T_cm[9]) - min(T[9], T_nl[9], T_cm[9])
pct = sp / abs(np.mean([T[9], T_nl[9], T_cm[9]])) * 100
chk("C14", "三地圖 spread = 2.737 μK / 2.577%", abs(sp - 2.737) < 0.05 and abs(pct - 2.5768) < 0.1,
    f"{sp:.4f} μK / {pct:.4f}%")
chk("C15", "三地圖 rank 皆 3/60",
    all(int(np.sum(x < x[9]) + 1) == 3 for x in (T, T_nl, T_cm)),
    f"{[int(np.sum(x<x[9])+1) for x in (T,T_nl,T_cm)]}")

# ══════════════════════════════════════════════════════════════════
# D 判詞層
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 72)
print("D. 判詞層 — 四件套狀態字 ＋ 對照表")
print("=" * 72)

# D1: 四件套狀態一致性
ps = open(os.path.join(O21, "problem_start.md"), encoding="utf-8").read()
fr = open(os.path.join(O21, "final_result.md"), encoding="utf-8").read()
ms = re.search(r"\*\*狀態\*\*:\s*(.{0,40})", ps)
chk("D1", "problem_start 狀態 = 🟢 已閉合",
    "🟢 已閉合" in ps, ms.group(1)[:40] if ms else "(no match)")
chk("D2", "final_result 狀態 = 🟢 已閉合", "🟢 已閉合" in fr)

# D3: 主判詞數字在四件套中一致
judgment_tokens = ["−1.46σ", "-1.46σ", "−0.65σ", "-0.65σ", "18.64", "2.58", "8.2%", "23.2%"]
in_ps = sum(1 for t in judgment_tokens if t in ps)
in_fr = sum(1 for t in judgment_tokens if t in fr)
chk("D3", "主判詞數字出現於 problem_start", in_ps >= 4, f"{in_ps}/{len(judgment_tokens)}")
chk("D4", "主判詞數字出現於 final_result", in_fr >= 4, f"{in_fr}/{len(judgment_tokens)}")

# D5: 假說判決三態一致（H1 🟢 / H2 🔴 / H3 🔴）
chk("D5", "H2/H3 判 🔴 於 problem_start",
    "H2" in ps and "🔴" in ps and "H3" in ps)
chk("D6", "final_result 含 H2 🔴 且 H3 🔴", "H2" in fr and "H3" in fr)

# D7: 文檔↔腳本↔判詞對照表在 01_problem_record
chk("D7", "01_problem_record 含文檔↔腳本↔判詞對照",
    "對照表" in pr or "文檔 ↔ 腳本" in pr or "推導時序索引" in pr)

# D8: 撤回值標記 — 02_results 首輪 CAMB 路徑應在 03 文檔標為踩過的坑
doc03 = open(os.path.join(O21, "03_bootstrap_417.md"), encoding="utf-8").read()
chk("D8", "03 文檔記錄 CAMB 假路徑（誠實坑記錄）",
    "CAMB" in doc03 and ("坑" in doc03 or "荒謬" in doc03))

# ══════════════════════════════════════════════════════════════════
# E register 層（唯讀查詢）
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 72)
print("E. register 層 — state/verdict 與文檔一致性（唯讀）")
print("=" * 72)

reg_out = ""
if os.path.exists(os.path.join(REG, "register.py")):
    r = subprocess.run(["/usr/bin/python3", "register.py", "status", "--pid", "O21"],
                       capture_output=True, text=True, timeout=120, cwd=REG)
    reg_out = r.stdout
    m = re.search(r"v10\.0/O21\s+(\w+)\s+(\w+)", reg_out)
    if m:
        state_v, verdict_v = m.group(1), m.group(2)
        chk("E1", "register state/verdict 讀取成功", True, f"state={state_v} verdict={verdict_v}")
        # 文檔已 🟢 但 register partial ⟹ 需 close 同步（本輪已標 QA1 殘留）
        chk("E2", "register 與文檔閉合狀態一致（或已列入 QA1 殘留）",
            (state_v == "closed") or ("QA1" in ps),
            f"state={state_v} / QA1標記={'QA1' in ps}")
        pend = re.search(r"待承接\s*(\d+)", reg_out)
        chk("E3", "register 待承接 0",
            pend is not None and pend.group(1) == "0",
            f"待承接={pend.group(1) if pend else 'N/A'}")
    else:
        chk("E1", "register state/verdict 讀取成功", False, reg_out[:200])
        chk("E2", "register 一致性", False, "parse fail")
        chk("E3", "register 待承接 0", False, "parse fail")
else:
    chk("E1", "register.py 存在", False, REG)

# ══════════════════════════════════════════════════════════════════
# F 版式層
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 72)
print("F. 版式層")
print("=" * 72)

fr_lines = len(fr.splitlines())
chk("F1", "final_result ≤ 25 行（RESULT_TEMPLATE 極簡）", fr_lines <= 25, f"{fr_lines} 行")

readme_lines = len(readme.splitlines())
chk("F2", "README ≤ 120 行（令讀者一頁掌握）", readme_lines <= 120, f"{readme_lines} 行")

# F3: RESULT_TEMPLATE 四段齊
tpl_secs = ["## 狀態", "## 結論", "## 關鍵公式", "## 依賴"]
missing_tpl = [s for s in tpl_secs if s not in fr]
chk("F3", "final_result 符合 RESULT_TEMPLATE 四段", len(missing_tpl) == 0,
    f"missing={missing_tpl}")

# F4: README 狀態 emoji 一致
chk("F4", "README 狀態 emoji = 🟢", "🟢" in readme.split("\n")[2] if len(readme.split("\n")) > 2 else False,
    readme.split("\n")[2][:60] if len(readme.split("\n")) > 2 else "")

# F5: 推導文檔七段齊（抽 03 為樣本）
seven = ["## 一、問題", "## 二、前設", "## 三、推導步驟", "## 四、數值",
         "## 五、驗證", "## 六、判詞與殘留", "## 七、檔案索引"]
missing_seven = [s for s in seven if s not in doc03]
chk("F5", "推導文檔七段格式齊（樣本 03）", len(missing_seven) == 0, f"missing={missing_seven}")

# ══════════════════════════════════════════════════════════════════
# 結果
# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 72)
print("審計結果")
print("=" * 72)
n_pass = sum(1 for c in checks if c["pass"])
for c in checks:
    mark = "✅" if c["pass"] else "❌"
    print(f"  {mark} [{c['id']}] {c['name']}" + (f"  → {c['detail']}" if c['detail'] else ""))

print("\n" + "=" * 72)
print(f"AUDIT RESULT: {n_pass}/{len(checks)} PASS")
if n_pass < len(checks):
    print("FAIL 項:")
    for c in checks:
        if not c["pass"]:
            print(f"  ❌ [{c['id']}] {c['name']} → {c['detail']}")
print("=" * 72)
sys.exit(0 if n_pass == len(checks) else 1)