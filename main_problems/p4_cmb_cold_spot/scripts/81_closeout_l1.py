#!/usr/bin/env python3
"""
81 — 階段性收尾 L1：現行正典鏈兩跑 byte-identical
====================================================
範圍（現行正典，見 final_result.md 證據鏈）:
  67 面鄰接/五邊形結構 | 69 根依賴 | 70 著色無關 S2/S3 | 71 邊長兩筒 S7
  72 三統計量聯合 | 76 SNR 會計 | 77 全鏈審計 | 78 RID 正典重建 | 79 E/B 模態

排除:
  80（繪圖，非數字生產者）| 81（本檔）| 33-41/44/44b/74（已標 SUPERSEDED）

輸出: data/stage_closeout/<NN>.r1.log / .r2.log + closeout_l1.txt
"""
import hashlib, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
O = os.path.dirname(HERE)
OUT = os.path.join(O, "data", "stage_closeout")
os.makedirs(OUT, exist_ok=True)
PY = "/usr/bin/python3"

SCRIPTS = [
    "67_face_adjacency.py",
    "69_root_dependence.py",
    "70_coloring_free.py",
    "71_edge_bands.py",
    "72_three_coloring_free.py",
    "76_snr_accounting.py",
    "77_audit_full.py",
    "78_rid_canonical.py",
    "79_eb_modes.py",
]

env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
rows = []
for s in SCRIPTS:
    p = os.path.join(HERE, s)
    if not os.path.exists(p):
        rows.append((s, "MISSING", "", "", "", ""))
        print(f"[MISSING] {s}", flush=True)
        continue
    digests = []
    codes = []
    for r in (1, 2):
        t0 = time.time()
        pr = subprocess.run([PY, p], cwd=O, env=env, capture_output=True, text=True,
                            timeout=3600)
        out = pr.stdout + pr.stderr
        logf = os.path.join(OUT, f"{s.split('_')[0]}.r{r}.log")
        with open(logf, "w") as f:
            f.write(out)
        digests.append(hashlib.md5(pr.stdout.encode()).hexdigest())
        codes.append(pr.returncode)
        print(f"  {s} r{r}: rc={pr.returncode} {time.time()-t0:.0f}s "
              f"md5={digests[-1][:12]}", flush=True)
    same = digests[0] == digests[1]
    rows.append((s, "SAME" if same else "DIFF", digests[0], digests[1],
                 str(codes[0]), str(codes[1])))
    print(f"[{'PASS' if same and codes == [0, 0] else 'FAIL'}] {s}", flush=True)

npass = sum(1 for r in rows if r[1] == "SAME" and r[4] == "0" and r[5] == "0")
lines = ["# L1 階段性收尾（兩跑 byte-identical）", ""]
lines.append("| 腳本 | 判定 | md5(r1) | md5(r2) | rc1 | rc2 |")
lines.append("|:--|:--|:--|:--|:--|:--|")
for r in rows:
    lines.append(f"| {r[0]} | {r[1]} | {r[2][:16]} | {r[3][:16]} | {r[4]} | {r[5]} |")
lines += ["", f"RESULT: L1 {npass}/{len(SCRIPTS)}"]
with open(os.path.join(O, "data", "closeout_l1.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print(f"\nRESULT: L1 {npass}/{len(SCRIPTS)}")