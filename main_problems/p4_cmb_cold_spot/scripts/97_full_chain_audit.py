#!/usr/bin/env python3
"""
97 — P4 全鏈審計驅動（L1 兩跑 + 文檔數字交叉核 + 斷鏈掃描）
=============================================================
範圍（本輪未審計者，2026-11-05 新增）:
  84,85,86,87,88,89,91,92,93,94,95,96

排除（逐條列明理由）:
  80  圖檔生成（非數字生產者；輸出 png）
  81  closeout L1 driver（會遞歸重跑 9 支，非生產者）
  82  closeout L2/L3 工具（審計器本身）
  90  SO 數據監測（網絡下載，非決定性）

產出:
  data/stage_closeout/<NN>.r1.log / .r2.log
  data/audit_97_l1.txt   （兩跑 md5 對比）
  data/audit_97_l3.txt   （文檔數字 ↔ data 檔交叉核）
"""
import hashlib, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
O = os.path.dirname(HERE)
OUT = os.path.join(O, "data", "stage_closeout")
DATA = os.path.join(O, "data")
DOCS = os.path.join(O, "docs")
os.makedirs(OUT, exist_ok=True)
PY = "/usr/bin/python3"
L3_ONLY = "--l3-only" in sys.argv
R3 = "--round3" in sys.argv        # 第三輪：只審 scripts/98、99
FULL = "--full" in sys.argv        # 全鏈：正典鏈 24 支

L1 = ["84_why_rid_vs_trunc.py", "85_grf_vs_perm.py", "86_grf_second_path.py",
      "87_raw_frequency_sed.py", "88_chirality_mirror.py", "89_prereg_pipeline.py",
      "91_high_ell_decomposition.py", "92_er2_highlat_sed.py", "93_or1_orthogonal.py",
      "94_mask_tradeoff.py", "95_nodes_vs_edges.py", "96_midpoint_stats.py"]
# 第三輪新增（2026-11-06）：98 斷鏈掃描、99 O182 交付覆核
L1_R3 = ["98_link_integrity.py", "99_o182_eg1_verify.py"]
# 全鏈正典（階段 closeout 用）：每支都產生 headline 數字
L1_FULL = ["67_face_adjacency.py", "69_root_dependence.py", "70_coloring_free.py",
           "71_edge_bands.py", "72_three_coloring_free.py", "76_snr_accounting.py",
           "77_audit_full.py", "78_rid_canonical.py", "79_eb_modes.py",
           "84_why_rid_vs_trunc.py", "85_grf_vs_perm.py", "86_grf_second_path.py",
           "87_raw_frequency_sed.py", "88_chirality_mirror.py", "89_prereg_pipeline.py",
           "91_high_ell_decomposition.py", "92_er2_highlat_sed.py", "93_or1_orthogonal.py",
           "94_mask_tradeoff.py", "95_nodes_vs_edges.py", "96_midpoint_stats.py",
           "98_link_integrity.py", "99_o182_eg1_verify.py", "100_why_no_5sigma.py",
           "102_o2_orbit_identity.py", "103_rid_comb_test.py",
           "104_injection_calibration.py"]
if R3:
    L1 = L1_R3
if FULL:
    L1 = L1_FULL
L1_OUT = "audit_97_l1_r3.txt" if R3 else ("audit_97_l1_full.txt" if FULL else "audit_97_l1.txt")

# 89 需要 map 參數 → 特別處理
HEADLESS = {"89_prereg_pipeline.py": [
    os.path.join(O, "..", "p14_global_routing_table/data/planck_pr3/smica2.fits")]}

env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
rows = []
if L3_ONLY:
    print("=== 跳過 L1（--l3-only）===", flush=True)
for s in ([] if L3_ONLY else L1):
    p = os.path.join(HERE, s)
    if not os.path.exists(p):
        rows.append((s, "MISSING", "", "", "", "")); continue
    digs, codes = [], []
    for r in (1, 2):
        t0 = time.time()
        cmd = [PY, p] + HEADLESS.get(s, [])
        pr = subprocess.run(cmd, cwd=O, env=env, capture_output=True, text=True, timeout=3600)
        out = pr.stdout + pr.stderr
        with open(os.path.join(OUT, f"{s.split('_')[0]}.audit.r{r}.log"), "w") as f:
            f.write(out)
        digs.append(hashlib.md5(pr.stdout.encode()).hexdigest())
        codes.append(pr.returncode)
        print(f"  {s} r{r}: rc={pr.returncode} {time.time()-t0:.0f}s md5={digs[-1][:12]}", flush=True)
    same = digs[0] == digs[1]
    rows.append((s, "SAME" if same else "DIFF", digs[0], digs[1], str(codes[0]), str(codes[1])))
    print(f"[{'PASS' if same and codes == [0,0] else 'FAIL'}] {s}", flush=True)

npass = sum(1 for r in rows if r[1] == "SAME" and r[4] == "0" and r[5] == "0")
if not L3_ONLY:
  with open(os.path.join(DATA, L1_OUT), "w") as f:
    f.write("# P4 全鏈審計 L1（2026-11-05 新增腳本）\n\n")
    f.write("| 腳本 | 判定 | md5(r1) | md5(r2) | rc1 | rc2 |\n|:--|:--|:--|:--|:--|:--|\n")
    for r in rows:
        f.write(f"| {r[0]} | {r[1]} | {r[2][:16]} | {r[3][:16]} | {r[4]} | {r[5]} |\n")
    f.write(f"\nRESULT: L1 {npass}/{len(L1)}\n")
print(f"\nRESULT: L1 {npass}/{len(L1)}", flush=True)

# ---------- L3：文檔數字 ↔ data 檔 ----------
print("\n=== L3：文檔數字交叉核 ===", flush=True)
CLAIMS = [
    # (doc, 文檔需含字串, data 檔, 行錨點, 取第幾個 cell（由尾數起，1 = 最後一格）, 期望, 相對容差)
    ("55_grf_null_correction.md", "1.03", "grf_vs_perm.txt", "GRF（正確）", 1, 1.03, 0.02),
    ("55_grf_null_correction.md", "0.88", "grf_second_path.txt", "map-level synalm", 1, 0.88, 0.02),
    ("56_raw_frequency_sed.md", "+8.73", "raw_frequency_sed.txt", "| 100 |", 2, 8.73, 0.02),
    ("56_raw_frequency_sed.md", "−88.61", "raw_frequency_sed.txt", "| 353 |", 2, -88.61, 0.02),
    ("57_idcm_distinctive_chirality.md", "+23.23", "chirality_mirror.txt", "LIST3:D = [", 1, 23.23, 0.02),
    ("61_er2_highlat.md", "+20.55", "er2_highlat_sed.txt", "| SMICA |", 1, 20.55, 0.02),
    ("63_or1_orthogonal.md", "0.907", "or1_orthogonal_stats.txt", "SCDROW:SCD(signed corr)", 1, 0.907, 0.01),
    ("64_mask_tradeoff.md", "2.39", "mask_tradeoff.txt", "| 10° |", 1, 2.39, 0.02),
    ("65_nodes_vs_edges.md", "0.087", "nodes_vs_edges.txt", "邊兩端平均", 1, 0.087, 0.05),
    ("65_nodes_vs_edges.md", "0.005", "nodes_vs_edges.txt", "相關 r =", 1, -0.005, 0.5),
    # 第三輪（2026-11-06）
    ("67_o182_delivery_review.md", "0.26946", "o182_eg1_verify.txt",
     r"PAT:4\.17° \| EG1-T \| ([\d.]+)", 1, 0.26946, 0.001),
    ("67_o182_delivery_review.md", "0.27888", "o182_eg1_verify.txt",
     r"PAT:4\.17° \| EG1-P \| ([\d.]+)", 1, 0.27888, 0.001),
    ("67_o182_delivery_review.md", "0.27630", "o182_eg1_verify.txt",
     r"PAT:4\.17° \| EG1-U \| ([\d.]+)", 1, 0.27630, 0.001),
    ("67_o182_delivery_review.md", "+1.08σ", "o182_eg1_verify.txt",
     r"PAT:2\.00° \| EG1-P \|[^\n]*?([+\-]?[\d.]+)σ", 1, 1.08, 0.02),
    ("66_audit_20261105_round2.md", "12/12", "audit_97_l1.txt",
     r"PAT:RESULT: L1 (\d+)/", 1, 12.0, 0.001),
    ("66_audit_20261105_round2.md", "10/10", "audit_97_l3.txt",
     r"PAT:RESULT: L3 (\d+)/", 1, 10.0, 0.001),
    # 第三輪補：docs/69
    ("69_why_no_5sigma.md", "3.28", "why_no_5sigma.txt",
     r"PAT:\| 1\.84 \| [\d.e+-]+ \| ([\d.]+) \|", 1, 3.28, 0.01),
    ("69_why_no_5sigma.md", "1.95σ", "why_no_5sigma.txt",
     r"PAT:SFD_pent（r=0\.451）\| 0\.451 \| [\d.]+σ \| \*\*([\d.]+)σ", 1, 1.95, 0.01),
]


def cell_float(line, k_from_end):
    """由尾數起取第 k 個可解析數字 cell"""
    cells = [c.strip().strip("*`（ ") for c in line.split("|") if c.strip()]
    nums = []
    for c in reversed(cells):
        m = re.search(r"[-−+]?\d+(?:\.\d+)?", c.replace(",", ""))
        if m:
            nums.append(float(m.group(0).replace("−", "-")))
    return nums[k_from_end-1] if len(nums) >= k_from_end else None


def list3_float(text, anchor):
    """解析 `D = [a, b, c]` → 第 3 個元素（S7）"""
    for line in text.splitlines():
        if anchor in line and "[" in line:
            m = re.search(r"\[([^\]]+)\]", line)
            if m:
                parts = [x.strip() for x in m.group(1).split(",")]
                if len(parts) >= 3:
                    return float(parts[2].replace("−", "-"))
    return None


def scd_row_float(text, anchor):
    """在相關矩陣取 SCD 行 × S7 欄；取**最後**一個匹配（矩陣在觀測表之後）"""
    out = None
    for line in text.splitlines():
        if anchor in line:
            nums = [float(x.replace("−", "-")) for x in re.findall(r"[-−]?\d+\.\d+", line)]
            if len(nums) >= 4:          # 矩陣行有 4 個數（1.000 對角）
                out = nums[0]
    return out


def row_float(text, anchor, k_from_end):
    for line in text.splitlines():
        if anchor in line:
            return cell_float(line, k_from_end)
    return None


# 自指豁免：來源檔正是本檢查器所覆寫之輸出 ⟹ 無法自證，改以 git 歷史為證
EXEMPT_L3 = {
    "66_audit_20261105_round2.md|10/10":
        "來源 audit_97_l3.txt 由本檢查器每次覆寫；該輪數值以 commit 2fdaacf0 之檔案為證",
}

l3 = []
for doc, needle, srcf, anchor, kend, want, tol in CLAIMS:
    if f"{doc}|{needle}" in EXEMPT_L3:
        l3.append((doc, needle, "EXEMPT: " + EXEMPT_L3[f"{doc}|{needle}"], True))
        print(f"[EXEMPT] {doc} '{needle}' — {EXEMPT_L3[f'{doc}|{needle}'][:40]}…", flush=True)
        continue
    dp = os.path.join(DOCS, doc); sp = os.path.join(DATA, srcf)
    if not os.path.exists(dp):
        l3.append((doc, needle, "DOC-MISSING", False)); continue
    if not os.path.exists(sp):
        l3.append((doc, needle, "SRC-MISSING", False)); continue
    dt = open(dp, encoding="utf-8").read(); st = open(sp, encoding="utf-8").read()
    present = needle in dt
    if anchor.startswith("PAT:"):
        mm2 = re.search(anchor[4:], st)
        got = float(mm2.group(1).replace("−", "-").replace("+", "")) if mm2 else None
    elif anchor.startswith("LIST3:"):
        got = list3_float(st, anchor[6:])
    elif anchor.startswith("SCDROW:"):
        got = scd_row_float(st, anchor[7:])
    else:
        got = row_float(st, anchor, kend)
    ok_val = got is not None and abs(got-want) <= abs(want)*tol + 1e-9
    ok = present and ok_val
    l3.append((doc, needle, f"{'present' if present else 'ABSENT'}|src={got}", ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {doc} '{needle}'"
          f"{'' if ok else f' (present={present}, src={got}, want={want})'}", flush=True)

nl3 = sum(1 for r in l3 if r[3])
with open(os.path.join(DATA, "audit_97_l3.txt"), "w") as f:
    f.write("# P4 全鏈審計 L3（文檔數字 ↔ data）\n\n")
    for r in l3:
        tag = "[EXEMPT] " if str(r[2]).startswith("EXEMPT") else ("[PASS] " if r[3] else "[FAIL] ")
        f.write(tag + f"{r[0]} | '{r[1]}' | {r[2]}\n")
    f.write(f"\nRESULT: L3 {nl3}/{len(l3)}\n")
print(f"\nRESULT: L3 {nl3}/{len(l3)}", flush=True)