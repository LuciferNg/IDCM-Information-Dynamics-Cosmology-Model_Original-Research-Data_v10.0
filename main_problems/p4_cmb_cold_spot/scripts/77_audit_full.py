#!/usr/bin/env python3
"""
77 — P4 全鏈審計（audit-verify）
=================================
檢查六類:
  A 腳本 → 數據：每個被 doc 引用的 script 存在；每個 script 寫出的 data 存在且非空
  B 文檔 → 腳本/數據：doc 內引用的檔名存在
  C 數字漂移：已撤回的 σ 值是否仍在未標記的段落
  D 輸入身份：三個節點檔之圖身份
  E 孤立資產：data/ 內無任何腳本引用者
  F 四件套一致性：README / final_result / 01 / SESSION_START 之 verdict
輸出：每項 PASS / FAIL，並寫 data/audit_77.txt
"""
import os, re, json, math
import numpy as np
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
O = os.path.dirname(HERE)
DATA = os.path.join(O, "data")
DOCS = os.path.join(O, "docs")
REPO = os.path.dirname(os.path.dirname(O))   # IDCM-v10.0--It-From-Beat

res = []
def chk(tag, ok, msg):
    res.append((tag, bool(ok), msg))
    print(("[PASS] " if ok else "[FAIL] ") + tag + " — " + msg)

# ---------- 收集 ----------
scripts = sorted(f for f in os.listdir(HERE) if f.endswith(".py"))
docs = sorted(f for f in os.listdir(DOCS) if f.endswith(".md"))
root_md = [f for f in ["README.md", "final_result.md", "01_problem_record.md", "SESSION_START.md"]
           if os.path.exists(os.path.join(O, f))]

def read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()

# ---------- A 腳本 → 數據 ----------
print("\n=== A 腳本 → 數據 ===")
writes = defaultdict(set)   # script -> {dat}
for s in scripts:
    t = read(os.path.join(HERE, s))
    for m in re.finditer(r'(?:savetxt|np\.save|open)\(\s*os\.path\.join\([^)]*?"([\w.\-]+\.(?:txt|npy|json|fits))"', t):
        writes[s].add(m.group(1))
    for m in re.finditer(r'"data/([\w.\-]+\.(?:txt|npy|json|fits))"', t):
        writes[s].add(m.group(1))

# 豁免（可審：每項須在此列明理由，並於輸出印計數）
EXEMPT = {
    ("74_profiles.py", "profiles.txt"): "SUPERSEDED — 74 全解析度版超時被殺；由 74b_profiles_fast.py 取代（profiles_74b.txt）",
    ("77_audit_full.py", "audit_77.txt"): "自指 — 本檔於檢查後才寫出",
    ("81_closeout_l1.py", "closeout_l1.txt"): "closeout driver 自指 — 由 81 驅動 77 時該檔尚未寫出",
    ("82_closeout_l2l3.py", "closeout_l2.txt"): "closeout 工具（非生產者）",
    ("82_closeout_l2l3.py", "closeout_l3.txt"): "closeout 工具（非生產者）",
}
n_allow = 0
missing_out = []
for s, ds in sorted(writes.items()):
    for f in sorted(ds):
        p = os.path.join(DATA, f)
        if (s, f) in EXEMPT:
            n_allow += 1
            continue
        if not os.path.exists(p):
            missing_out.append((s, f))
        elif os.path.getsize(p) == 0:
            missing_out.append((s, f + " (空檔)"))
chk("A1 腳本宣稱輸出之檔案存在且非空", not missing_out,
    (f"缺失/空檔 {len(missing_out)}: " + "; ".join(f"{s}→{f}" for s, f in missing_out) if missing_out else "全部存在")
    + f" [exempt={n_allow}]")

# ---------- B 文檔引用 ----------
print("\n=== B 文檔 → 腳本/數據 ===")
bad_ref = []
refcnt = defaultdict(int)
for dfile in docs + root_md:
    p = os.path.join(DOCS, dfile) if dfile in docs else os.path.join(O, dfile)
    t = read(p)
    for m in re.finditer(r'((?:[\w.\-]+/)+)?(\d{2,3}[ab]?_\w+\.py)', t):
        pref, fn = m.group(1) or "", m.group(2)
        refcnt[fn] += 1
        if pref:
            base = O if pref.split("/")[0] in ("scripts", "docs", "data") else REPO
            if not os.path.exists(os.path.join(base, pref + fn)):
                bad_ref.append((dfile, pref + fn))
        elif not os.path.exists(os.path.join(HERE, fn)):   # 裸檔名 → 須在本 O scripts/
            bad_ref.append((dfile, fn))
    for m in re.finditer(r'\b(data/)?([\w.\-]+\.(?:txt|npy|json))\b', t):
        fn = m.group(2)
        if f in ("README.md", "final_result.md", "SESSION_START.md", "01_problem_record.md"):
            continue
        if os.path.exists(os.path.join(DATA, fn)):
            refcnt[fn] += 1
chk("B1 文檔引用之腳本全部存在", not bad_ref,
    f"斷鏈 {len(bad_ref)}: " + "; ".join(f"{d}→{s}" for d, s in bad_ref) if bad_ref else "全部存在")

# ---------- C 數字漂移 ----------
print("\n=== C 數字漂移（已撤回 σ）===")
RETRACTED = ["3.49", "3.61", "3.69"]
MARK = ["撤回", "作廢", "已降級", "RETRACTED", "🔴"]
live = []
for dfile in docs:
    t = read(os.path.join(DOCS, dfile))
    head = "\n".join(t.split("\n")[:14])
    marked = any(k in head for k in MARK)
    for v in RETRACTED:
        if v + "σ" in t or v + " sigma" in t:
            if not marked:
                live.append((dfile, v))
chk("C1 已撤回 σ 值只出現在有撤回 banner 之文檔", not live,
    f"未標記 {len(live)}: " + "; ".join(f"{d}:{v}σ" for d, v in live) if live else "全部已標記")

# ---------- D 輸入身份 ----------
print("\n=== D 節點檔身份 ===")
def graph_id(path):
    d = np.loadtxt(path)
    if d.ndim == 1:
        return None
    ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
    V = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])
    n = len(V)
    D = np.array([[math.degrees(math.acos(max(-1, min(1, float(np.dot(V[i], V[j])))))) for j in range(n)] for i in range(n)])
    np.fill_diagonal(D, 999)
    E = [(i, j) for i in range(n) for j in range(i+1, n) if D[i, j] <= 28.0]
    deg = np.zeros(n, int)
    for i, j in E:
        deg[i] += 1; deg[j] += 1
    return dict(n=n, E=len(E), deg=sorted(set(deg.tolist())), NN=float(D.min()))

ids = {}
for f in ["a5_nodes.txt", "a5_nodes_true.txt", "a5_nodes_rid.txt"]:
    p = os.path.join(DATA, f)
    if os.path.exists(p):
        ids[f] = graph_id(p)
        print(f"  {f}: {ids[f]}")
canon = ids.get("a5_nodes.txt", {})
chk("D1 正典 a5_nodes.txt = RID (60v/120e/deg4/NN 26.0913)",
    canon.get("n") == 60 and canon.get("E") == 120 and canon.get("deg") == [4] and abs(canon.get("NN", 0)-26.091319) < 1e-3,
    str(canon))
rid = ids.get("a5_nodes_rid.txt", {})
chk("D2 a5_nodes_rid.txt 名副其實（= RID 身份）",
    rid.get("n") == 60 and rid.get("E") == 120 and rid.get("deg") == [4],
    f"實測 {rid}" if rid else "缺失")

# ---------- E 孤立資產 ----------
print("\n=== E 孤立資產 ===")
allpy = "\n".join(read(os.path.join(HERE, s)) for s in scripts)
allmd = "\n".join(read(os.path.join(DOCS, d)) for d in docs) + "\n".join(read(os.path.join(O, f)) for f in root_md)
orphans = []
for f in sorted(os.listdir(DATA)):
    p = os.path.join(DATA, f)
    if not os.path.isfile(p):
        continue
    if f.endswith((".npy",)) or f.endswith(".fits"):
        continue          # 大資產另計
    if f not in allpy and f not in allmd:
        orphans.append(f)
LEGACY = {"o7_multiscale_gradient.txt": "O7 遺留數據（跨 O 帶入，原 O 已結案）",
          "o7_seam_topological_bits.txt": "同上"}
orphans = [f for f in orphans if f not in LEGACY]
chk("E1 data/ 無孤立 txt", not orphans,
    (f"孤立 {len(orphans)}: {orphans}" if orphans else "無孤立")
    + f" [legacy={len(LEGACY)}: {sorted(LEGACY)}]")

# ---------- G 換錯圖殘留 ----------
print("\n=== G 換錯圖殘留 ===")
BAD_GRAPH = ["truncated dodecahedron", "Truncated dodecahedron", "十邊形", "degree 3"]
MARK_G = ["撤回", "作廢", "換錯圖", "非 IDCM 選圖", "不得引用", "🔴"]
live_g = []
for dfile in docs:
    t = read(os.path.join(DOCS, dfile))
    head = "\n".join(t.split("\n")[:24])
    if any(k in head for k in BAD_GRAPH) and not any(m in head for m in MARK_G):
        live_g.append(dfile)
chk("G1 宣稱 truncated dodecahedron 為真圖之文檔已標記", not live_g,
    f"未標記 {len(live_g)}: {live_g}" if live_g else "全部已標記")

# ---------- H 跨 O 正典身份 ----------
print("\n=== H 跨 O 正典身份（只讀）===")
o137 = os.path.join(REPO, "open_problems_fresh/o137_cy3_topological_resonance/data/a5_nodes_unit.npy")
h_msg = "O137 檔案缺失（跳過）"
ok_h = True
if os.path.exists(o137):
    arr = np.load(o137)
    dd = np.loadtxt(os.path.join(DATA, "a5_nodes.txt"))
    ra, dec = np.radians(dd[:, 0]), np.radians(dd[:, 1])
    Vc = np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)] for a, b in zip(ra, dec)])
    diffs = []
    for v in Vc:
        j = int(np.argmin([np.linalg.norm(v - a) for a in arr]))
        diffs.append(math.degrees(math.acos(max(-1, min(1, float(np.dot(v, arr[j])))))))
        if np.linalg.norm(v - arr[j]) > np.linalg.norm(v + arr[j]):
            diffs[-1] = 180 - diffs[-1]
    ok_h = max(diffs) < 1e-4
    h_msg = f"a5_nodes.txt vs O137 a5_nodes_unit.npy: max 角差 {max(diffs):.2e}° (n={len(arr)})"
chk("H1 正典節點 ≡ O137 節點（跨 O 只讀核對）", ok_h, h_msg)

# ---------- F 四件套一致性 ----------
print("\n=== F 四件套 verdict 一致性 ===")
verdicts = {}
for f in root_md:
    t = read(os.path.join(O, f))
    head = "\n".join(t.split("\n")[:20])
    m = re.findall(r'(\d\.\d+)\s*σ', head)
    verdicts[f] = m
print("  四件套首 20 行內 σ:", json.dumps(verdicts, ensure_ascii=False))
stale26 = [f for f, vs in verdicts.items() if any(v.startswith("2.6") for v in vs)]
chk("F1 四件套不含已撤回之 2.6σ（源自 S1）", not stale26,
    f"仍寫 2.6σ: {stale26}" if stale26 else "一致")

# ---------- N 負控制（檢查器自身正確性） ----------
print("\n=== N 負控制 ===")
def _c1_fires(text):
    head = "\n".join(text.split("\n")[:14])
    marked = any(k in head for k in MARK)
    return any(v + "σ" in text for v in RETRACTED) and not marked

def _g1_fires(text):
    head = "\n".join(text.split("\n")[:24])
    return any(k in head for k in BAD_GRAPH) and not any(m in head for m in MARK_G)

neg = [
    ("N1 撤回 σ 偵測器", _c1_fires("# doc\n結論 3.69σ\n"), True),
    ("N2 撤回 σ 已標記則不誤報", _c1_fires("> 🔴 撤回\n# doc\n3.69σ\n"), False),
    ("N3 換錯圖偵測器", _g1_fires("# doc\n真圖 = truncated dodecahedron, degree 3\n"), True),
    ("N4 換錯圖已標記則不誤報", _g1_fires("> 🔴 換錯圖\n# doc\ntruncated dodecahedron\n"), False),
]
negok = all(got == want for _, got, want in neg)
for name, got, want in neg:
    print(f"  {name}: got={got} want={want} {'✓' if got == want else '✗'}")
chk("N1-N4 負控制（偵測器能轉紅且不誤報）", negok, f"{sum(g==w for _,g,w in neg)}/{len(neg)} 符合預期")

# ---------- 匯總 ----------
print("\n" + "="*60)
npass = sum(1 for _, ok, _ in res if ok)
nfail = len(res) - npass
print(f"總計 {len(res)} 項: PASS {npass} / FAIL {nfail}")
print("="*60)
for tag, ok, msg in res:
    if not ok:
        print(f"  🔴 {tag}: {msg}")

with open(os.path.join(DATA, "audit_77.txt"), "w") as f:
    f.write("# 77 — P4 全鏈審計\n\n")
    for tag, ok, msg in res:
        f.write(("[PASS] " if ok else "[FAIL] ") + tag + " — " + msg + "\n")
    f.write(f"\n總計 {len(res)}: PASS {npass} / FAIL {nfail}\n")
    f.write("\n## 節點檔身份\n")
    for k, v in ids.items():
        f.write(f"- {k}: {v}\n")
print("\nwrote data/audit_77.txt")