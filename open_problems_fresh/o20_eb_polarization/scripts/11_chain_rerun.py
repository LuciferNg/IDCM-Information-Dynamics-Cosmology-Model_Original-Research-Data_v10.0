#!/usr/bin/env python3
"""
O20-11: 全鏈重跑決定性核（兩跑 byte-identical）
=================================================
範圍: 推導鏈 01–07 ＋ 09（canon 狀態支）。
排除: 98/99（驗證層）、10/11（審計層自身）—— 自含動態計數，逐跑必變，屬設計。

做法: 對每支跑兩次（cwd = 本 O 目錄），捕捉 stdout → sha256；跑前後對 data/*.json 取 sha256。
判定: 兩跑 stdout 相同 ＋ 產物 sha256 前後相同 ⟹ 零漂移。

輸出: data/11_chain_rerun.json ＋ logs/11/<script>_r{1,2}.txt
stdout: 決定性（禁時間戳／耗時）。
"""
import os
import re
import json
import glob
import hashlib
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
O20 = os.path.dirname(HERE)
DATA = os.path.join(O20, "data")
LOGS = os.path.join(O20, "logs", "11")
CHAIN = ["01_polarization_peaks.py", "02_raw_ee_analysis.py", "03_ee_structural_formula.py",
         "04_final_closure.py", "05_b_lensing.py", "06_phase_analysis.py",
         "07_chiral_phase_closure.py", "09_canonical_state.py",
         # 2026-12-26 殘留攻堅輪新增（RE1/RE2/RE3/RE4/RE5/RE7）
         "12_te_pair_structure.py", "13_ee_amplitude.py", "14_phase_generating_form.py",
         "15_bb_lensing_structure.py", "16_external_precision.py",
         # 第三輪：RE11（階梯起源）＋ RE9（±77 偏差）
         "17_ladder_origin.py",
         # 第三輪下：RE14 窗條件
         "18_ladder_window.py",
         # 第三輪末：RE13（sub-bin 精度）＋ RE9（pair 統計）
         "19_re13_re9_subbin.py",
         # 第三輪末：RE15 去配對化 lattice alignment
         "20_re15_lattice_alignment.py",
         # 第三輪末：RE14 收尾（聲學相位）
         "21_re14_acoustic_phase.py",
         # 第四輪：RE10 收尾（幅度包絡）
         "22_re10_amplitude_envelope.py",
         # 第四輪：RE9 漂移診斷
         "23_re9_drift_diagnosis.py",
         # 第四輪：RE16（聲學週期 / 相位漂移）
         "24_re16_acoustic_period.py",
         # 第五輪：RE13 高 ℓ（SPT-3G D1 2025 / ACT DR6 binning_20）
         "25_re13_highell.py",
         "26_re13_act_dr6_b20.py",
         # 第五輪續：RE17 共享偏移（77 vs ℓ_A/4）
         "27_re17_offset.py",
         # 第六輪：RE18 判別（估計器／噪聲模型／跨譜）
         "28_re18_discrimination.py",
         # 第七輪：RE19 TE 殘差結構 + CR30 譜間散度
         "29_re19_te_structure.py",
         # 第八輪：RE20 ΛCDM 自身之 d(k) ＋ 加權版
         "30_re20_lcdm_dk.py",
         "31_re20b_weighted.py",
         # 第九輪：RE21 d(k) 可導出性（no-go）
         "32_re21_derive_dk.py",
         # 第十輪：RE22 O83 入站（A3′ 對映 / A3″ 裁定）
         "33_o83_cross_check.py",
         # 第十一輪：RE12 BB lensing 觀測錨
         "34_re12_bb_template_fit.py",
         # 第十二輪：全鏈一致性 sweep（四件套 ＋ 三向對賬 ＋ 撤回標記）
         "35_fourpiece_sweep.py"]
EXCLUDED = ["98_independent_verify.py", "99_master_verify.py", "10_audit_verify.py",
            "11_chain_rerun.py"]


def sha(b):
    return hashlib.sha256(b).hexdigest()[:16]


def run(script):
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    p = subprocess.run([sys.executable, os.path.join(HERE, script)],
                       cwd=O20, capture_output=True, env=env, timeout=900)
    return p.returncode, p.stdout


def json_hashes():
    out = {}
    # [判據修正 2026-12-26 v4] 原 glob 只認 `[0-9][0-9]_*.json` ⟹ 只比對 1 份 canon 檔，
    # 其餘 8 份推導產物（polarization_*.json 等）完全唔入漂移判定（覆蓋缺口）。
    # 改為全部 data/*.json，僅排除驗證層／審計層（自含動態計數，逐跑必變）。
    for j in sorted(glob.glob(os.path.join(DATA, "*.json"))):
        b = open(j, "rb").read()
        if re.search(r"[a-z]+_(verify|audit|rerun)", os.path.basename(j)):
            continue
        out[os.path.basename(j)] = sha(b)
    return out


os.makedirs(LOGS, exist_ok=True)
checks = []


def chk(cid, name, ok, expected=None, actual=None):
    checks.append({"id": cid, "name": name, "pass": bool(ok),
                   "expected": expected, "actual": actual})
    line = f"[{'PASS' if ok else 'FAIL'}] {cid} {name}"
    if expected is not None:
        line += f" | expected={expected} actual={actual}"
    print(line)


print("=" * 66)
print("O20-11 全鏈重跑決定性核")
print("=" * 66)
print("鏈: " + ", ".join(CHAIN))
print("排除（設計）: " + ", ".join(EXCLUDED))

before = json_hashes()
rows = []
for sc in CHAIN:
    rc1, o1 = run(sc)
    rc2, o2 = run(sc)
    open(os.path.join(LOGS, sc.replace(".py", "_r1.txt")), "wb").write(o1)
    open(os.path.join(LOGS, sc.replace(".py", "_r2.txt")), "wb").write(o2)
    same = o1 == o2
    stem = sc.split("_")[0]
    chk(f"RR{stem}", f"{sc} 兩跑 stdout byte-identical", same,
        sha(o1), sha(o2))
    chk(f"RC{stem}", f"{sc} 兩跑 rc == 0", rc1 == 0 and rc2 == 0, [0, 0], [rc1, rc2])
    rows.append({"script": sc, "stdout_sha_r1": sha(o1), "stdout_sha_r2": sha(o2),
                 "rc": [rc1, rc2], "identical": same})

# ── 產物漂移：以「兩趟全鏈」為判據（唔用 before/after 跨輪，因為本輪可能改過腳本）──
mid = json_hashes()
for sc in CHAIN:
    run(sc)          # 第三趟 = 第二輪全鏈
after = json_hashes()
drift = {k: [mid.get(k), after.get(k)] for k in set(mid) | set(after)
         if mid.get(k) != after.get(k)}
chk("DR1", "全鏈第二輪產物 JSON sha256 與第一輪相同（零漂移）", drift == {}, {}, drift)
print(f"    [info] 本輪開始時快照（腳本修訂前後可比對）: {before}")
print(f"    [info] 第一輪全鏈後快照: {mid}")

passed = sum(1 for c in checks if c["pass"])
total = len(checks)
out = {"kind": "chain_rerun", "total": total, "passed": passed, "checks": checks,
       "chain": CHAIN, "excluded": EXCLUDED, "rows": rows,
       "artifacts_before": before, "artifacts_after": after}
with open(os.path.join(DATA, "11_chain_rerun.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print("-" * 66)
print(f"RERUN RESULT: {passed}/{total} PASS")
if passed != total:
    for c in checks:
        if not c["pass"]:
            print("  FAIL: " + c["id"] + " " + c["name"])