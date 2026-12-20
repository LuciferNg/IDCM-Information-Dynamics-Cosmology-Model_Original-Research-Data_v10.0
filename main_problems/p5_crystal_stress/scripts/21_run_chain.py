#!/usr/bin/env python3
"""
P5 全鏈驅動器 (2026-11-12, audit-verify 新建)
=============================================
修 §3.1⑥ 覆蓋 gap: 舊主控 15_reverify_all 只跑 02,10-14,16 — 17/18/19/20 從未入鏈。
本 driver 覆蓋全部可運行 script；00/01 為歷史 dead-path (uhecrs/cmb_cold_spot 重組後斷),
明文排除 (見 01_problem_record L149-150)。

用法: python3 scripts/21_run_chain.py [--quick]   (--quick 跳過 17 全掃描, 只跑快鏈)
輸出: data/run_chain_summary.json
環境: 單線程 BLAS (skill §3.1⑥ WSL 互搶實測)
"""
import os, sys, json, time, subprocess

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

HERE = os.path.dirname(os.path.abspath(__file__))
CS = os.path.dirname(HERE)
QUICK = "--quick" in sys.argv

CHAIN = [
    ("02_o169_correction_reverify.py", "O169 伸長律 (#17)"),
    ("10_reverify_energy.py", "UHECR 能量尺度"),
    ("11_reverify_anisotropy.py", "Auger 各向異性 (數值復現; 統計構造見 20)"),
    ("12_reverify_cluster_vacuum.py", "星系團節點真空 (4 目錄)"),
    ("13_reverify_lrd_spectral.py", "譜結構 + LRD 標度"),
    ("14_reverify_predictions.py", "偏振/GRB/盲測 (7/9 — 盲測功效舊文檔 claim)"),
    ("16_reverify_doc_consistency.py", "文檔一致性"),
    ("18_blind_test_execute.py", "盲測執行 + 功效修正"),
    ("19_edge_band_prereg.py", "路線 1 edge-band 預註冊"),
    ("20_reaudit_statistics.py", "統計 re-audit (P12 handoff 驗收 + LEE)"),
    ("23_dual_symmetry_recompute.py", "雙重對稱 Fisher 重算"),
    ("22_euclid_dr1_route4.py", "Euclid DR1 路線 4 判定"),
    ("l2_independent_verify.py", "L2 獨立重推導 (§2.4)"),
    ("l3_doc_crosscheck.py", "L3 文檔交叉核 (§2.4)"),
    ("17_desi_dr2_vacuum.py", "DESI 第 5 重 (Phase A/B/C)"),
]
if QUICK:
    CHAIN = [c for c in CHAIN if c[0] != "17_desi_dr2_vacuum.py"]

summary = []
print("=" * 80); print("P5 全鏈驅動器 (2026-11-12)"); print("=" * 80)
for fn, desc in CHAIN:
    t0 = time.time()
    r = subprocess.run([sys.executable, os.path.join(HERE, fn)],
                       capture_output=True, text=True, cwd=CS)
    tail = (r.stdout or "").strip().splitlines()[-3:]
    ok = r.returncode == 0
    summary.append({"file": fn, "desc": desc, "rc": r.returncode, "pass": ok,
                    "sec": round(time.time()-t0, 1), "tail": tail})
    print(f"[{'PASS' if ok else 'FAIL'}] {fn} ({round(time.time()-t0,1)}s) — {desc}")
    for ln in tail: print("      " + ln)
    if not ok:
        print("      stderr: " + (r.stderr or "")[-300:])

n_ok = sum(1 for s in summary if s["pass"])
out = {"p5_run_chain_20261112": {"quick": QUICK, "n_pass": n_ok, "n_total": len(summary),
                                 "excluded_historical": ["00_master_verification.py", "01_doc_consistency_check.py"],
                                 "scripts": summary}}
json.dump(out, open(os.path.join(CS, 'data', 'run_chain_summary.json'), 'w'), indent=2, ensure_ascii=False)
print("=" * 80)
print(f"結果: {n_ok}/{len(summary)} PASS")
print("已存 data/run_chain_summary.json")