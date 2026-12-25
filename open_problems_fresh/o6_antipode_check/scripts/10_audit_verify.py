#!/usr/bin/env python3
"""
10_audit_verify.py — O6 全鏈 audit-verify (2026-12-25)
=======================================================
本主題對話內未審計腳本 / 未檢查文檔之全鏈一致核對:
  A 檔案清單 + 覆蓋 (scripts / data / docs)
  B 重跑日誌 claims (06 23/23, 07 77/77, 08 97/97, 09 19/19, 重跑決定性)
  C 結構獨立重算 (a5_nodes) + anchor 0↔57 著色 60/60 (原 inline 檢查, 今入 script)
  D data 檔內容 / 文檔關鍵數字
  E 四件套同步狀態
  F register 帳目
  G 路徑衛生

用法: /usr/bin/python3 scripts/10_audit_verify.py
"""
import os
import re
import json
import hashlib
import math
import numpy as np
from collections import defaultdict, deque

# ── path prelude (repo root from __file__) ──
import os as _os
_IDCM_REPO = _os.path.dirname(_os.path.abspath(__file__))
while not (_os.path.isdir(_os.path.join(_IDCM_REPO, 'open_problems_fresh'))
           and _os.path.isdir(_os.path.join(_IDCM_REPO, 'main_problems'))):
    _up = _os.path.dirname(_IDCM_REPO)
    if _up == _IDCM_REPO:
        break
    _IDCM_REPO = _up
# ────────────────────────────────────────────

BASE = _IDCM_REPO + "/open_problems_fresh"
ROOT = os.path.join(BASE, "o6_antipode_check")
SCRIPTS = os.path.join(ROOT, "scripts")
DATA = os.path.join(ROOT, "data")
NODES = os.path.join(BASE, "cmb_cold_spot/data/a5_nodes.txt")
REG = os.path.normpath(os.path.join(_IDCM_REPO, "..", "problem_register", "register.jsonl"))
HYG = os.path.join(_IDCM_REPO, "path_hygiene_audit_20261002", "hygiene_full_tree.json")

passes, fails = [], []


def chk(name, cond, detail=""):
    if bool(cond):
        passes.append(name)
        print(f"  [PASS] {name} {detail}")
    else:
        fails.append(name)
        print(f"  [FAIL] {name} {detail}")


def rd(p):
    with open(p, encoding="utf-8", errors="ignore") as f:
        return f.read()


print("=" * 70)
print("O6 audit-verify (2026-12-25) — 全鏈一致 / 無漂移核對")
print("=" * 70)

# ============ A. 檔案清單 + 覆蓋 ============
print("\n### A. 檔案清單 + 覆蓋 ###")
scripts = sorted(f for f in os.listdir(SCRIPTS) if f.endswith(".py"))
chk("A1 scripts 數 = 15", len(scripts) == 15, f"(got {len(scripts)}: {scripts})")
expected_scripts = [
    "01_antipode_region.py", "02_neighbors.py", "03_sign_analysis.py",
    "04_scale_test.py", "05_theory_check.py", "06_verify.py",
    "07_hallucination_check.py", "08_audit_independent.py",
    "09_p4_handoff_verify.py", "10_audit_verify.py", "11_regen_4p17_cache.py",
    "12_residual_signflip.py", "13_residual_phase_test.py",
    "14_new1_scalepairs.py", "15_phase_smallscale.py",
]
chk("A2 必需 scripts 全在", all(s in scripts for s in expected_scripts),
    f"(missing {[s for s in expected_scripts if s not in scripts]})")

docs_name = ["01_problem_record.md", "02_results.md", "03_derivation.md",
             "04_residual_20261225.md", "05_new1_robustness_20261226.md",
             "06_phase_smallscale_20261226.md",
             "README.md", "SESSION_START.md", "final_result.md",
             "REGISTER_INBOUND_20261225.md", "PATH_HYGIENE_HANDOFF_20261225.md"]
chk("A3 docs 11 檔全在", all(os.path.exists(os.path.join(ROOT, d)) for d in docs_name),
    f"(missing {[d for d in docs_name if not os.path.exists(os.path.join(ROOT, d))]})")

data_expected = [
    "antipode_region.txt", "antipode_neighbors.txt", "sign_analysis.txt",
    "scale_test.txt", "theory_check.txt",
    "s06_rerun_20261225.txt", "s07_rerun_20261225.txt",
    "s08_audit_run_20260911.txt", "s08_audit_rerun_20261225.txt",
    "s09_p4_handoff_verify_20261225.txt", "s10_rerun_determinism_20261225.txt",
    "s10_audit_verify_20261225.txt",
    "s12_signflip_20261225.txt", "s13_phase_test_20261225.txt",
    "s14_new1_scalepairs_20261226.txt",
    "s15_smallscale_20261226.txt",
]
chk("A4 data 檔全在", all(os.path.exists(os.path.join(DATA, d)) for d in data_expected),
    f"(missing {[d for d in data_expected if not os.path.exists(os.path.join(DATA, d))]})")
chk("A4b audit_cache 再生檔在", os.path.exists(os.path.join(DATA, "audit_cache/SMICA_4.17_regen.fits")))

all_md = "\n".join(rd(os.path.join(ROOT, d)) for d in docs_name)
miss_script = [s for s in expected_scripts if s not in all_md]
chk("A5 每個 script 都在文檔提及", not miss_script, f"(missing {miss_script})")
miss_data = [d for d in data_expected if d not in all_md] + \
            ([] if "SMICA_4.17_regen.fits" in all_md else ["SMICA_4.17_regen.fits"])
chk("A6 每個 data 檔都在文檔提及", not miss_data, f"(missing {miss_data})")

# ============ B. 重跑日誌 claims ============
print("\n### B. 重跑日誌 claims ###")
t06 = rd(os.path.join(DATA, "s06_rerun_20261225.txt"))
t07 = rd(os.path.join(DATA, "s07_rerun_20261225.txt"))
chk("B1 06 重跑 = 23 通過 0 失敗", "23 通過, 0 失敗" in t06)
chk("B2 07 重跑 = 77 通過 0 失敗", "77 通過, 0 失敗" in t07)

s08a = rd(os.path.join(DATA, "s08_audit_run_20260911.txt"))
s08b = rd(os.path.join(DATA, "s08_audit_rerun_20261225.txt"))
chk("B3a s08 (09-11) PASS=97 FAIL=0",
    s08a.count("[PASS]") == 97 and s08a.count("[FAIL]") == 0)
chk("B3b s08 (12-25 rerun) PASS=97 FAIL=0",
    s08b.count("[PASS]") == 97 and s08b.count("[FAIL]") == 0)
chk("B4 s08 兩跑 byte-identical", s08a == s08b,
    f"(sha {hashlib.sha256(s08a.encode()).hexdigest()[:12]})")

t09 = rd(os.path.join(DATA, "s09_p4_handoff_verify_20261225.txt"))
chk("B5 s09 19 PASS 0 FAIL", t09.count("[PASS]") == 19 and t09.count("[FAIL]") == 0)

tdet = rd(os.path.join(DATA, "s10_rerun_determinism_20261225.txt"))
chk("B6 01-05 重跑 5/5 byte-identical", tdet.count("identical=True") == 5,
    f"(count {tdet.count('identical=True')})")

# ============ C. 結構獨立重算 + anchor 0↔57 ============
print("\n### C. 結構獨立重算 (a5_nodes) ###")
nodes = np.array([tuple(map(float, l.split())) for l in open(NODES) if l.strip()])
chk("C1 節點 60", len(nodes) == 60)
vecs = np.array([[math.cos(math.radians(d)) * math.cos(math.radians(r)),
                  math.cos(math.radians(d)) * math.sin(math.radians(r)),
                  math.sin(math.radians(d))] for r, d in nodes])
adj = defaultdict(set)
for i in range(60):
    for j in range(i + 1, 60):
        a = math.degrees(math.acos(np.clip(np.dot(vecs[i], vecs[j]), -1, 1)))
        if a < 28.0:
            adj[i].add(j)
            adj[j].add(i)
E = sum(len(adj[i]) for i in range(60)) // 2
chk("C2 邊 120 / degree {4}", E == 120 and {len(adj[i]) for i in range(60)} == {4},
    f"(E={E}, deg={sorted({len(adj[i]) for i in range(60)})})")


def bfs_color(root):
    col = {root: 1}
    q = deque([root])
    while q:
        u = q.popleft()
        for w in adj[u]:
            if w not in col:
                col[w] = 1 - col[u]
                q.append(w)
    return col


c0 = bfs_color(0)
c57 = bfs_color(57)
hop = {0: 0}
q = deque([0])
while q:
    u = q.popleft()
    for w in adj[u]:
        if w not in hop:
            hop[w] = hop[u] + 1
            q.append(w)
chk("C3 hop[57]=8", hop[57] == 8, f"(got {hop[57]})")
chk("C4 color[57]=1 (冷色)", c0[57] == 1, f"(got {c0[57]})")
same = sum(1 for i in range(60) if c0[i] == c57[i])
chk("C5 anchor 0↔57 著色一致 60/60", same == 60, f"(got {same}/60)")
ang = math.degrees(math.acos(np.clip(np.dot(vecs[0], vecs[57]), -1, 1)))
chk("C6 對徑角 174.66°", abs(ang - 174.66) < 0.05, f"(got {ang:.4f})")
pairs = [(i, j) for i in range(60) for j in range(i + 1, 60)
         if math.degrees(math.acos(np.clip(np.dot(vecs[i], vecs[j]), -1, 1))) > 170]
chk("C7 對徑對 30", len(pairs) == 30, f"(got {len(pairs)})")
chk("C8 對徑對全同色 30/30",
    sum(1 for i, j in pairs if c0[i] == c0[j]) == 30)
chk("C9 對徑對 hop 和=8 30/30",
    sum(1 for i, j in pairs if hop[i] + hop[j] == 8) == 30)

# ============ D. data 內容 / 文檔數字 ============
print("\n### D. data 內容 / 文檔數字 ###")
tr = rd(os.path.join(DATA, "antipode_region.txt"))
chk("D1 region mean +0.20 / z_mean -0.01", "mean=+0.20" in tr and "z_mean=-0.01" in tr)
tn = rd(os.path.join(DATA, "antipode_neighbors.txt"))
chk("D2 nbr_mean +23.71", "nbr_mean=+23.71" in tn)
ts = rd(os.path.join(DATA, "sign_analysis.txt"))
chk("D3 Fisher p 0.1205 / odds 2.591", "p=0.1205" in ts and "odds=2.591" in ts)
tsc = rd(os.path.join(DATA, "scale_test.txt"))
chk("D4 T57 8 尺度列", "T57: -5.76 -36.37 -15.37 +4.78 +8.21 +6.19 +2.60 +5.46" in tsc)
tt = rd(os.path.join(DATA, "theory_check.txt"))
chk("D5 |dT| 56.0 / z +1.31 / rank 14 / spearman -0.224",
    "|dT|_mean=56.0" in tt and "z_vs_random=+1.31" in tt and
    "node57_absT_rank=14/60" in tt and "spearman_absT_hop: r=-0.224, p=0.0853" in tt)

t01 = rd(os.path.join(ROOT, "01_problem_record.md"))
tfr = rd(os.path.join(ROOT, "final_result.md"))
treadme = rd(os.path.join(ROOT, "README.md"))
tss = rd(os.path.join(ROOT, "SESSION_START.md"))
chk("D6 關鍵數字 61.7% / 174.66 在 01_problem_record",
    "61.7%" in t01 and "174.66" in t01)
chk("D7 final_result 有 97/97 同 19/19",
    "97/97" in tfr and "19/19" in tfr)

# ============ E. 四件套同步 ============
print("\n### E. 四件套同步 ###")
chk("E1 01_problem_record 狀態 🟢 已閉合", "🟢 已閉合" in t01)
chk("E2 final_result 狀態 🟢 已閉合", "🟢 已閉合" in tfr)
chk("E3 README 狀態 🟢 已閉合", "🟢 已閉合" in treadme)
chk("E4 SESSION_START 有 2026-12-25 狀態同步節", "狀態同步 (2026-12-25" in tss)
chk("E5 四件套全部提及 10_audit_verify",
    all("10_audit_verify" in t for t in [t01, tfr, treadme, tss]),
    f"({['01_problem_record','final_result','README','SESSION_START']} miss="
    f"{[n for n,t in zip(['01','fr','rm','ss'],[t01,tfr,treadme,tss]) if '10_audit_verify' not in t]})")
chk("E6 四件套全部提及 2026-12-25",
    all("2026-12-25" in t for t in [t01, tfr, treadme, tss]))
chk("E7 README 有列 09/10/11 scripts + 2 新文檔",
    all(s in treadme for s in ["09_p4_handoff_verify.py", "10_audit_verify.py",
                                "11_regen_4p17_cache.py",
                                "REGISTER_INBOUND_20261225.md",
                                "PATH_HYGIENE_HANDOFF_20261225.md"]))
chk("E8 01_problem_record 有 §十", "## 十、" in t01)

# ============ F. register 帳目 ============
print("\n### F. register 帳目 ###")
rows = [json.loads(l) for l in open(REG, encoding="utf-8") if l.strip()]
inb = [r for r in rows if r.get("target_pid") == "O6"]
chk("F1 入站 2 條", len(inb) == 2, f"(got {len(inb)})")
chk("F2 兩條均來自 P4", all(r.get("pid") == "P4" for r in inb))
answered = []
for r in inb:
    a = any((r2.get("pid") == "O6") and (r2.get("target_pid") == "P4") and
            (r2.get("ts") >= r["ts"]) and
            (r2.get("kind") in ("handed_off", "handoff_receipt", "handoff_withdrawn"))
            for r2 in rows)
    answered.append(a)
chk("F3 兩條入站均已回應", all(answered), f"({answered})")
pend = [r for r, a in zip(inb, answered) if not a]
chk("F4 待承接 = 0", not pend, f"({len(pend)})")
chk("F5 GHOST HANDOFF 補賬 note 存在",
    any(r.get("pid") == "O6" and "GHOST HANDOFF" in (r.get("note") or "") for r in rows))
rcpt = [r for r in rows if r.get("pid") == "O6" and r.get("kind") == "handoff_receipt"
        and r.get("target_pid") == "P4"]
chk("F6 O6→P4 handoff_receipt 事件 = 2", len(rcpt) == 2, f"(got {len(rcpt)})")

# ============ G. 路徑衛生 ============
print("\n### G. 路徑衛生 ###")
ghost = 0
for s in scripts:
    if s == "10_audit_verify.py":   # 自排除: 本檔含掃描用字面値
        continue
    ghost += rd(os.path.join(SCRIPTS, s)).count("/home/wsl/Projects/IDCM/IDCM-v10.0")
chk("G1 scripts ghost path 0 命中", ghost == 0, f"(got {ghost})")
chk("G2 scripts 全部有 _IDCM_REPO prelude",
    all("_IDCM_REPO" in rd(os.path.join(SCRIPTS, s)) for s in scripts))
tpath = rd(os.path.join(ROOT, "PATH_HYGIENE_HANDOFF_20261225.md"))
chk("G3 PATH_HYGIENE 有 已接納 + 已處理", "已接納" in tpath and "已處理" in tpath)
treg = rd(os.path.join(ROOT, "REGISTER_INBOUND_20261225.md"))
chk("G4 REGISTER_INBOUND 有 closed-superseded + 19/19",
    "closed-superseded" in treg and "19/19" in treg)
cache_o3 = os.path.join(DATA, "audit_cache/cache_o3")
chk("G5 cache_o3 symlink dir 8 entries",
    os.path.isdir(cache_o3) and len(os.listdir(cache_o3)) == 8)
try:
    hj = json.load(open(HYG, encoding="utf-8"))
    f6 = [x for x in hj.get("findings", []) if "o6_antipode_check" in x.get("file", "")]
    n_absent = sum(1 for x in f6 if x.get("kind") == "ABS_OUTSIDE")
    chk("G6 原審計 17 ghost-tree call sites", n_absent == 17, f"(got {n_absent})")
except Exception as e:
    chk("G6 原審計 17 ghost-tree call sites", False, f"(read err {e})")

# ============ 匯總 ============
print("\n" + "=" * 70)
print(f"AUDIT-VERIFY 結果: {len(passes)} PASS / {len(fails)} FAIL (共 {len(passes) + len(fails)} 項)")
if fails:
    print("FAIL: " + ", ".join(fails))
    raise SystemExit(1)
print("✅ audit-verify 全綠 — 全鏈一致無漂移")
