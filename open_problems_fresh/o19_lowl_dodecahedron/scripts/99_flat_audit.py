#!/usr/bin/env python3
"""
O19 flat 記錄審計（F1–F7 推導文檔層 ＋ 覆蓋 ＋ 溯源 ＋ 決定性）
================================================================
本支屬「審計層」，不列入 F4 腳本↔文檔覆蓋判據（自身永遠無推導文檔引用），
亦不列入 data 產物 producer 清單。排除理由於 F4 段 print。

用法:
  /usr/bin/python3 scripts/99_flat_audit.py            # 靜態檢查（快）
  /usr/bin/python3 scripts/99_flat_audit.py --rerun    # 加全鏈重跑決定性（慢）
"""
import os, re, sys, glob, hashlib, subprocess

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)

AUDIT_SELF = "99_flat_audit.py"          # 本支；F4 排除
AUDIT_LAYER = {"99_verify.py", "99_audit.py", "99_doc_audit.py", AUDIT_SELF}

checks = []
def chk(name, ok, detail=""):
    checks.append({"name": name, "pass": bool(ok), "detail": detail})
    print(f"  {'[PASS]' if ok else '[FAIL]'} {name}" + (f" :: {detail}" if detail else ""))

# ── 期望清單（寫死，唔用 len(glob)）──────────────────────────
DERIV_DOCS = [
    "02_derivation_a5_graph_topology.md",
    "03_derivation_60deg_triangle_identity.md",
    "04_derivation_cl_pointfield.md",
    "06_derivation_so3_alignment.md",
    "07_derivation_voronoi_partition.md",
    "08_derivation_geodesic_feathering.md",
    "09_derivation_coldspot_crossscale.md",
    "11_derivation_residual_attack.md",
    "12_derivation_axis_and_class_nogo.md",
    "13_derivation_erratum_and_cl6.md",
    "14_derivation_qa7_ridge.md",
    "15_derivation_cl7_high_ell.md",
    "16_derivation_qa7_ridge_mechanism.md",
    "17_derivation_up1_a5_orbit_identity.md",
]
NUMBERED_DOCS = ["01_problem_record.md"] + DERIV_DOCS[:3] + ["05_handover.md"] + DERIV_DOCS[3:7] + \
                ["10_audit_verify_20261226.md"] + DERIV_DOCS[7:]
FOUR_PIECE = ["problem_start.md", "SESSION_START.md", "README.md", "final_result.md"]
RAW_DATA = [
    "raw/COM_PowerSpect_CMB-TT-full_R3.01.txt",
    "raw/COM_PowerSpect_CMB-base-plikHM-TTTEEE-lowl-lowE-lensing-minimum-theory_R3.01.txt",
]
SCRIPTS_EXPECTED = [
    "01_a5_node_analysis.py", "02_deep_analysis.py", "03_master_closure.py",
    "03_planck_comparison.py", "04_voronoi_closure.py", "05_final_closure.py",
    "06_feathering_closure.py", "07_probe_env.py", "08_residual_cl_zeroparam.py",
    "09_residual_so3_null.py", "10_residual_cs_theorems.py",
    "11_axis_canonical_so2.py", "12_residual_cl5_family_scan.py",
    "13_erratum_and_cl6.py", "14_so3_axis_gate.py", "15_qa7_ridge_modes.py",
    "16_cl7_high_ell_detectability.py",
    "17_qa7_low_ell_map.py", "18_qa7_ridge_band_localization.py",
    "19_up1_exact_a5_orbit.py", "20_up1b_symmetry_group.py",
    "99_verify.py", "99_audit.py", "99_doc_audit.py", AUDIT_SELF,
]

print("=" * 70)
print("O19 FLAT RECORD AUDIT")
print("=" * 70)

# ══ A. 清冊 ══════════════════════════════════════════════════
print("\n[A] 清冊")
missing = [d for d in NUMBERED_DOCS + FOUR_PIECE if not os.path.exists(d)]
chk("A1 期望文檔全部存在", not missing, f"missing={missing}" if missing else "all present")

scripts_now = sorted(os.path.basename(p) for p in glob.glob("scripts/*.py"))
chk("A2 scripts 集合 == 期望", scripts_now == sorted(SCRIPTS_EXPECTED),
    f"now={scripts_now}" if scripts_now != sorted(SCRIPTS_EXPECTED) else f"n={len(scripts_now)}")

# F2 編號連續（由期望清單導出 01..N；N 隨記錄增長，禁寫死）
nums = sorted({int(m.group(1)) for f in os.listdir(BASE)
               if (m := re.match(r"^(\d{2})_", f)) and f.endswith(".md")})
exp_nums = sorted({int(f[:2]) for f in NUMBERED_DOCS if re.match(r"^\d{2}_", f)})
chk(f"F2 編號連續 01..{exp_nums[-1]:02d}（無缺號無重號）", nums == exp_nums,
    f"nums={nums} exp={exp_nums}")

# ══ B. 推導文檔層 F1–F7 ══════════════════════════════════════
print("\n[B] 推導文檔層 F1–F7")
chk("F1 推導文檔集合齊", all(os.path.exists(d) for d in DERIV_DOCS),
    f"n_expected={len(DERIV_DOCS)}")

all_docs = [f for f in os.listdir(BASE) if f.endswith(".md")]
refs = {}          # doc -> set(script basenames)
for d in all_docs:
    txt = open(d, encoding="utf-8").read()
    refs[d] = set(re.findall(r"scripts/([0-9]{2}[A-Za-z0-9_]*\.py)", txt))

# F3 文檔→腳本 斷鏈
broken = sorted({(d, s) for d, ss in refs.items() for s in ss if not os.path.exists(os.path.join("scripts", s))})
chk("F3 文檔引用腳本全部存在（斷鏈 0）", not broken, f"broken={broken}" if broken else "0 broken")

# F4 腳本→推導文檔 覆蓋（排除審計層，print 排除清單）
deriv_refs = set().union(*[refs[d] for d in DERIV_DOCS]) if DERIV_DOCS else set()
orphans = sorted(set(scripts_now) - deriv_refs - AUDIT_LAYER)
print(f"       F4 排除審計層（自身，無推導文檔引用）: {sorted(AUDIT_LAYER)}")
chk("F4 每支生產支被至少一份推導文檔引用（孤兒 0）", not orphans, f"orphans={orphans}" if orphans else "0 orphan")

# F5 README 索引齊
readme = open("README.md", encoding="utf-8").read()
miss5 = [d for d in NUMBERED_DOCS + FOUR_PIECE if d not in readme]
chk("F5 全部文檔列於 README 索引", not miss5, f"missing={miss5}" if miss5 else "all indexed")

# F6 01_problem_record §索引 齊
rec = open("01_problem_record.md", encoding="utf-8").read()
miss6 = [d for d in NUMBERED_DOCS + FOUR_PIECE if d not in rec]
chk("F6 全部文檔列於 01_problem_record §索引", not miss6, f"missing={miss6}" if miss6 else "all indexed")

# F7 每份推導文檔有「檔案索引」段
miss7 = [d for d in DERIV_DOCS if "檔案索引" not in open(d, encoding="utf-8").read()]
chk("F7 每份推導文檔有檔案索引段", not miss7, f"missing={miss7}" if miss7 else "all present")

# ══ C. data 溯源 ════════════════════════════════════════════
print("\n[C] data 溯源")
datas = sorted(os.path.basename(p) for p in glob.glob("data/*"))
dref = set()
for d in all_docs:
    # 只計**相對**引用（`data/xxx`）；外部絕對路徑（如 /home/wsl/data/planck/… 之 .fits
    # 按政策留碟唔入庫）不得計入，故用 negative lookbehind 排除 "/" 與詞字元
    dref |= set(re.findall(r"(?<![/\w])data/([A-Za-z0-9_.]+)",
                           open(d, encoding="utf-8").read()))
d_orphans = sorted(set(datas) - dref)
chk("C1 每份 data 被至少一份文檔具名引用（孤兒 0）", not d_orphans,
    f"orphans={d_orphans}" if d_orphans else f"0 orphan (n={len(datas)})")
# 自身產物排除（本支寫於檢查之後 ⟹ 首跑必不存在）；print 理由，禁改期望值
SELF_OUT = {"99_flat_audit.json"}
print(f"       C2 排除本支自身產物（檢查後才寫）: {sorted(SELF_OUT)}")
d_broken = sorted(dref - set(datas) - SELF_OUT)
chk("C2 文檔引用 data 全部存在（斷鏈 0）", not d_broken, f"broken={d_broken}" if d_broken else "0 broken")
chk("C3 data/ 無 .py 檔", not glob.glob("data/*.py"), "clean")
# C4 權威原始數據在庫（E1 erratum 之可回溯性）
raw_missing = [r for r in RAW_DATA if not os.path.exists(os.path.join("data", r))]
chk("C4 權威原始觀測檔在庫（E1 可回溯）", not raw_missing,
    f"missing={raw_missing}" if raw_missing else f"n={len(RAW_DATA)}")
for r in RAW_DATA:
    p = os.path.join("data", r)
    if os.path.exists(p):
        nline = sum(1 for _ in open(p, encoding="utf-8", errors="ignore"))
        chk(f"C4b {os.path.basename(r)} 行數 > 1000", nline > 1000, f"{nline} lines")

# ══ D. 數字獨立重算（首原理，唔讀 data）════════════════════
print("\n[D] 數字獨立重算（首原理）")
import math
a = 26.0913
delta = a / (2 * math.pi)
chk("D1 δ = a/2π", abs(delta - 4.1526) < 5e-4, f"{delta:.6f}")
ar = math.radians(a)
cosA = (math.cos(ar) - math.cos(ar) ** 2) / math.sin(ar) ** 2
A = math.degrees(math.acos(max(-1, min(1, cosA))))
chk("D2 球面三角形內角", abs(A - 61.7607) < 5e-3, f"{A:.4f}")
chk("D3 球面超額 = 3A−180", abs(3 * A - 180 - 5.2820) < 1e-2, f"{3*A-180:.4f}")
chk("D4 60° = 180/3（平面）", 180 / 3 == 60.0, "60.0")
chk("D5 60°/63.4349 比", abs(60 / 63.4349 - 0.94584) < 1e-4, f"{60/63.4349:.6f}")
chk("D6 ℓ(r_node) = 180/δ", abs(180 / delta - 43.3468) < 5e-3, f"{180/delta:.4f}")
chk("D7 44+16 = 60", 44 + 16 == 60, "60")
chk("D8 20+30+12 = 62", 20 + 30 + 12 == 62, "62")
chk("D9 Euler 60−120+62", 60 - 120 + 62 == 2, "2")
chk("D10 阻挫 20Δ+12⬠", 20 + 12 == 32, "32")

# 審計否證三項（本輪新增，防後人重蹈）
w44_l0_4 = math.exp(-44 * 45 / (2 * 4 ** 2))
chk("D11 ℓ₀=4 下 w(44) ≈ 0（循環性）", w44_l0_4 < 1e-20, f"w(44)={w44_l0_4:.3e}")
l0_theory = 180 / (math.pi * delta)
chk("D12 理論 ℓ₀ ≈ 13.8 ≠ 4（ℓ₀ 屬擬合）", abs(l0_theory - 13.80) < 0.05, f"ℓ₀_theory={l0_theory:.2f} vs used 4")
planck = {2:1.0, 3:3.60, 4:6.11, 5:5.00, 6:6.01, 7:5.24, 8:5.65, 9:5.12, 10:5.36}
a5 = {2:1.0000, 3:1.7530, 4:7.9943, 5:0.4992, 6:5.9332, 7:0.3233, 8:1.5151, 9:0.0228, 10:0.0136}
sat = sum(1 for l in a5 if abs((a5[l] - planck[l]) / planck[l]) > 0.9)
chk("D13 判據飽和項 ≥3（χ² 上限效應）", sat >= 3, f"{sat}/9 項 |dev|>0.9")
pcl = {2:168,3:605,4:1026,5:840,6:1010,7:880,8:950,9:860,10:900}
perr = {2:212,3:176,4:175,5:157,6:150,7:140,8:130,9:120,10:110}
chi_sig = sum(((a5[l]*pcl[2] - pcl[l]) / perr[l]) ** 2 for l in range(2, 11)) / 9
chk("D14 Planck σ 加權 χ²/dof ≈ 23.4", abs(chi_sig - 23.39) < 0.1, f"χ²/dof={chi_sig:.2f}")

# ══ E. 決定性（--rerun）════════════════════════════════════
if "--rerun" in sys.argv:
    print("\n[E] 全鏈重跑決定性")
    import tempfile
    nonident = []
    for s in sorted(SCRIPTS_EXPECTED):
        if s == AUDIT_SELF:
            print(f"       E 排除 {s}（審計自身）")
            continue
        logp = os.path.join("logs", s.replace(".py", ".txt"))
        if not os.path.exists(logp):
            nonident.append((s, "no archived log"))
            continue
        r = subprocess.run([sys.executable, os.path.join("scripts", s)],
                           capture_output=True, text=True, timeout=900)
        new = r.stdout
        old = open(logp, encoding="utf-8").read()
        if new != old:
            nonident.append((s, "stdout differs"))
    chk("E1 全鏈重跑 stdout byte-identical", not nonident, f"diff={nonident}" if nonident else "identical")
else:
    print("\n[E] 全鏈重跑決定性 — 略過（加 --rerun 啟用；存檔 logs/ 已為第一跑）")

# ══ 結果 ════════════════════════════════════════════════════
npass = sum(1 for c in checks if c["pass"])
ntot = len(checks)
print("\n" + "=" * 70)
print(f"AUDIT RESULT: {npass}/{ntot} PASS")
print("=" * 70)

import json
os.makedirs("data", exist_ok=True)
with open("data/99_flat_audit.json", "w", encoding="utf-8") as f:
    json.dump({"total": ntot, "passed": npass, "checks": checks}, f, indent=2, ensure_ascii=False)
sys.exit(0 if npass == ntot else 1)