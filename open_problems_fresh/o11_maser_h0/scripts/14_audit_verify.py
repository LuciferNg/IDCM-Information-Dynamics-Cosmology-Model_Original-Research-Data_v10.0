#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O11 scripts/14 — audit-verify (2026-12-26, 現行律狀態)
=====================================================
檢查:
 A. 檔案覆蓋 (scripts/ docs/ 存在 + 文檔引用 ↔ 實體 雙向)
 B. 現行律數字一致性 (docs 內數字 = 獨立重算)
 C. 舊律數字只留在歷史段 (被 §10 更正 / 標作廢)
 D. 斷鏈檢查 (文檔引 scripts/NN_*.py 全部存在)
 E. 時序索引完整 (01_problem_record rows 1–21 連續, 日期格式)
 F. four-piece sync (four docs 存在並有 2026-12-26 更正內容)
決定性: 無時間/隨機 (mpmath dps=40 重算)
"""
import os
import re
import math
import mpmath as mp
mp.mp.dps = 40
pi = mp.pi
c = mp.mpf('299792.458')
R = mp.mpf('4129.94')

PASS, FAIL = [], []
def chk(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(f"  {'[OK]' if cond else '[FAIL]'} {name}" + (f"   {detail}" if detail else ""))

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(fn):
    return open(os.path.join(BASE, fn), encoding='utf-8').read()

print("=" * 84)
print("O11 scripts/14 — audit-verify (現行律狀態, 2026-12-26)")
print("=" * 84)

# ---------- A. 檔案覆蓋 ----------
print("\n[A] 檔案覆蓋")
scripts = sorted(f for f in os.listdir(os.path.join(BASE, "scripts")) if f.endswith(".py"))
docs = sorted(f for f in os.listdir(os.path.join(BASE, "docs")) if f.endswith(".md"))
print(f"  scripts: {len(scripts)} → {scripts}")
print(f"  docs: {len(docs)} → {docs}")

chk("A1 scripts 11–16 存在 (現行律 + 殘留 + registry)",
    all(s in scripts for s in ["11_new_law_recompute.py",
                               "12_new_law_low_ell_recompute.py",
                               "13_mc_null_and_exclusion.py",
                               "14_audit_verify.py",
                               "15_rms_angle_structure.py",
                               "16_script_doc_registry.py"]))
chk("A2 docs 01–10 存在",
    all(x in docs for x in ["01_new_law_recompute.md", "02_o79_handoff_reply.md",
                            "03_rms_smoothing_angle_closure.md",
                            "04_structural_search_derivation.md",
                            "05_statistical_significance_derivation.md",
                            "06_mendeleev_test_derivation.md",
                            "07_model_dependence_derivation.md",
                            "08_final_verification_derivation.md",
                            "09_audit_chain.md",
                            "10_script_doc_registry.md"]))
chk("A3 scripts 01–16 齊 (16 支)", len(scripts) == 16, f"len={len(scripts)}")

# 文檔引用 ↔ 實體 (雙向)
all_docs = {}
for f in ["01_problem_record.md", "02_closure_record.md", "final_result.md",
          "README.md", "SESSION_START.md"]:
    all_docs[f] = rd(f)
for f in docs:
    all_docs["docs/" + f] = rd("docs/" + f)

refs = set()
for f, t in all_docs.items():
    for m in re.finditer(r"scripts/(\d{2})_[a-z0-9_]+\.py", t):
        refs.add(m.group(0))
missing_refs = sorted(r for r in refs
                      if not os.path.exists(os.path.join(BASE, r)))
chk("A4 文檔→腳本引用全部存在 (0 斷鏈)", len(missing_refs) == 0,
    f"refs={len(refs)} missing={missing_refs}")

orphan = [s for s in scripts if ("scripts/" + s) not in refs]
chk("A5 腳本全部有文檔引用 (0 孤兒)", len(orphan) == 0, f"orphan={orphan}")

# ---------- B. 現行律數字一致性 (獨立重算) ----------
print("\n[B] 現行律數字 → docs 對照 (mpmath dps=40)")
sec = {n: 1 / mp.cos(pi * n / 88) for n in range(1, 45)}
def bsec(K): return mp.fsum(sec[n] for n in range(1, K + 1)) / K
def Kz(z): return int(mp.nint(21 + 7 * mp.mpf(z) / 17))
def ell(z): return mp.log(1 + mp.mpf(z), 4)
def E_low(l, m, z): return 1 + l + (bsec(Kz(z)) - 1) * (1 - mp.mpf(4)**(-m * l))
def D_low(z, m):
    l = ell(z)
    return R * (1 - mp.mpf(4)**(-l)) * E_low(l, m, z)

gal = [("UGC 3789", '51.5', '4.0', '4.5', '3319.9', '0.8'),
       ("NGC 6264", '132.1', '17.0', '21.0', '10192.6', '0.8'),
       ("NGC 6323", '109.4', '23.0', '34.0', '7801.5', '1.5'),
       ("NGC 5765b", '112.2', '5.1', '5.4', '8525.7', '0.7'),
       ("CGCG 074-064", '87.6', '7.2', '7.9', '7172.2', '1.9'),
       ("NGC 4258", '7.58', '0.11', '0.11', '679.3', '0.4')]

chi2_5 = mp.mpf(0); chi2_6 = mp.mpf(0)
for name, D, elo, ehi, v, _ in gal:
    z = mp.mpf(v) / c
    err = (mp.mpf(elo) + mp.mpf(ehi)) / 2
    s = (D_low(z, 6) - mp.mpf(D)) / err
    chi2_6 += s**2
    if name != "NGC 4258":
        chi2_5 += s**2

def H_eff(z, m):
    dz = mp.mpf('1e-6')
    zz = mp.mpf(z)
    l1 = ell(zz); l2 = ell(zz + dz)
    D1 = R * (1 - mp.mpf(4)**(-l1)) * E_low(l1, m, zz)
    D2 = R * (1 - mp.mpf(4)**(-l2)) * E_low(l2, m, zz + dz)
    return c / ((D2 - D1) / dz)

h0 = float(H_eff('0', 6))
wsum = mp.mpf(0); hsum = mp.mpf(0)
for name, D, elo, ehi, v, _ in gal:
    z = mp.mpf(v) / c
    err = (mp.mpf(elo) + mp.mpf(ehi)) / 2
    w = 1 / err**2
    wsum += w; hsum += w * H_eff(z, 6)
h_avg = float(hsum / wsum)
s4258 = float((D_low(mp.mpf('679.3') / c, 6) - mp.mpf('7.58')) / mp.mpf('0.11'))

print(f"  重算: χ²(5)={float(chi2_5):.3f}  χ²(6)={float(chi2_6):.3f}  H_eff(0)={h0:.2f}  H_eff_avg={h_avg:.2f}  NGC4258σ={s4258:+.2f}")

closure = all_docs["02_closure_record.md"] + all_docs["docs/01_new_law_recompute.md"] + all_docs["final_result.md"]

chk("B1 χ²(5)=6.023 (1.205/dof)", abs(float(chi2_5) - 6.023) < 0.01 and "6.023" in closure,
    f"recomputed={float(chi2_5):.3f}")
chk("B2 χ²(6)=269.9", abs(float(chi2_6) - 269.9) < 0.3 and "269.9" in closure,
    f"recomputed={float(chi2_6):.2f}")
chk("B3 H_eff(0)=72.59", abs(h0 - 72.59) < 0.01 and "72.59" in closure)
chk("B4 H_eff 加權平均 72.45", abs(h_avg - 72.45) < 0.02 and "72.45" in closure,
    f"recomputed={h_avg:.2f}")
chk("B5 NGC4258 σ=+16.25", abs(s4258 - 16.25) < 0.05 and "16.25" in closure,
    f"recomputed={s4258:+.2f}")
chk("B6 MC null p=0.303", "0.303" in closure and "0.30285" in all_docs["docs/01_new_law_recompute.md"])

# ---------- C. 舊律數字 (歷史段但被 §10 更正) ----------
print("\n[C] 舊律數字只留在歷史段")
chk("C1 02_closure 有 2026-12-26 更正橫幅 + §10",
    "2026-12-26 更正" in all_docs["02_closure_record.md"] and "## 10." in all_docs["02_closure_record.md"])
chk("C2 01_problem_record 有 §更正 2026-12-26",
    "§更正 2026-12-26" in all_docs["01_problem_record.md"])
chk("C3 final_result 有作廢標記 (舊律已作廢)",
    "已作廢" in all_docs["final_result.md"],)
chk("C4 final_result 現行律數字 (6.023/1.205)", "6.023" in all_docs["final_result.md"] and "1.205" in all_docs["final_result.md"])
chk("C5 README 現行律 (6.023), 冇舊 '1.00/dof' claim",
    "6.023" in all_docs["README.md"] and "1.00/dof" not in all_docs["README.md"])
chk("C6 SESSION_START 已標 [x] 已重驗", "[x] 已重驗" in all_docs["SESSION_START.md"])
chk("C7 SESSION_START 有處理狀況節", "處理狀況" in all_docs["SESSION_START.md"])

# ---------- D. 斷鏈 (docs 引用文件) ----------
print("\n[D] 斷鏈檢查")
missing_files = []
for f, t in all_docs.items():
    for line in t.splitlines():
        # cross-record 引用豁免 (他記錄路徑: main_problems/… 或 p8_h0_tension/…)
        if "main_problems" in line or "p8_h0_tension" in line:
            continue
        for m in re.finditer(r"(?:docs/|scripts/)?([0-9]{2}_[A-Za-z0-9_]+\.(?:md|py))", line):
            tok = m.group(1)
            cand = [p for p in
                    [os.path.join(BASE, "docs", tok), os.path.join(BASE, "scripts", tok),
                     os.path.join(BASE, tok)] if os.path.exists(p)]
            if not cand:
                missing_files.append((f, tok))
uniq_missing = sorted(set(missing_files))
# 歷史引述白名單: 只可作「已修/不存在」之記錄出現 (同檔須有標記詞), 不可作活引用
_DEAD = {("02_" + "structural_search.md"), "02_closure_record.md"}
_MARK = ("已修", "從未存在", "不存在", "歷史引用", "懸空", "前綴錯", "真斷鏈")
uniq_missing = sorted({(f, t) for f, t in uniq_missing
                       if not (t in _DEAD and any(mk in all_docs[f] for mk in _MARK))})
print(f"  unresolved tokens: {len(uniq_missing)}")
for x in uniq_missing[:20]:
    print("   ", x)
chk("D1 無本地斷鏈 (0 unresolved)", len(uniq_missing) == 0)

# ---------- E. 時序索引 ----------
print("\n[E] 時序索引")
pr = all_docs["01_problem_record.md"]
rows = re.findall(r"^\|\s*(\d+)\s*\|\s*([0-9]{2}-[0-9]{2}[^|]*)\|", pr, re.M)
nums = [int(n) for n, _ in rows]
chk("E1 時序 rows 連續 1..23", nums == list(range(1, len(nums) + 1)) and max(nums) == 23,
    f"nums={nums[:3]}...{nums[-3:] if nums else ''} len={len(nums)}")
chk("E2 有時序 rows 16–21 (2026-09/12 事件)",
    all(i in nums for i in (16, 17, 18, 19, 20, 21)))

# ---------- F. 四件套 ----------
print("\n[F] 四件套同步")
chk("F1 01_problem_record / SESSION_START / README / final_result 存在",
    all(os.path.exists(os.path.join(BASE, f)) for f in
        ["01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"]))
chk("F2 四件套都有 2026-12-26 / 現行律 字樣",
    all(("2026-12-26" in all_docs[f] or "現行律" in all_docs[f]) for f in
        ["01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"]))

# ---------- G. 殘留閉合 (平滑角 14.5669°, 獨立重算) ----------
print("\n[G] 殘留閉合 — 平滑角 (scripts/15 獨立重算)")
d03 = all_docs.get("docs/03_rms_smoothing_angle_closure.md", "")
chk("G1 docs/03 在場 + 標題", "平滑角 14.5669" in d03)
chk("G2 01_problem_record 有 §殘留閉合 + 時序 row 22",
    "§殘留閉合 2026-12-26" in all_docs["01_problem_record.md"]
    and re.search(r"^\|\s*22\s*\|", all_docs["01_problem_record.md"], re.M) is not None)
chk("G3 final_result 有殘留閉合段", "殘留閉合" in all_docs["final_result.md"])
chk("G4 README/SESSION_START 提 docs/03",
    "03_rms_smoothing_angle_closure" in all_docs["README.md"]
    and "03_rms_smoothing_angle_closure" in all_docs["SESSION_START.md"])

# 獨立重算 ε⁵/8 與 RMS(ℓ) 偏差 (唔 import scripts/15)
try:
    import numpy as np
    TT = ("/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/"
          "open_problems_fresh/o171_a5_partition_theory/data/planck/"
          "COM_PowerSpect_CMB-TT-full_R3.01.txt")
    dd = np.loadtxt(TT)
    el, Dl = dd[:, 0], dd[:, 1]
    Tcmb = 2.7255e6
    Cl = Dl * 2 * np.pi / (el * (el + 1))
    msk = (el >= 2) & (el <= 2507)
    l, C = el[msk], Cl[msk]
    eps = (1 / ((1 + 5**0.5) / 2)) / 4
    tgt = eps**5 / 8
    def rmsf(deg):
        sig = math.radians(deg) / math.sqrt(8 * math.log(2))
        bl2 = np.exp(-l * (l + 1) * sig**2)
        return math.sqrt(np.sum((2 * l + 1) * C * bl2) / (4 * np.pi))
    dev15 = (rmsf(15.0) / Tcmb - tgt) / tgt * 100
    rms_417 = rmsf(4.17)
    dev417 = (rms_417 / Tcmb - tgt) / tgt * 100
    full = math.sqrt(np.sum((2 * l + 1) * C) / (4 * np.pi))
    print(f"  recompute: RMS(15°)={rmsf(15.0):.3f} μK dev={dev15:+.2f}% | "
          f"RMS(4.17°)={rms_417:.2f} μK dev={dev417:+.1f}% | full-sky={full:.4f} μK")
    chk("G5 dev(ℓ=12, θ=15°) = −1.28%", abs(dev15 + 1.28) < 0.03 and
        ("-1.28%" in d03 or "−1.28%" in d03),
        f"recomputed={dev15:+.2f}%")
    chk("G6 dev(4.17° P4管道) = +47.4%", abs(dev417 - 47.4) < 0.2 and "+47.4%" in d03,
        f"recomputed={dev417:+.1f}%")
    chk("G7 全天空 RMS = 110.7769 μK", abs(full - 110.7769) < 0.001)
    chk("G8 180/θ* = 12.3567 (ℓ=12 最近整數)", "12.3567" in d03)
except Exception as e:  # noqa: BLE001
    chk("G5-G8 平滑角獨立重算 (numpy/Planck 可讀)", False, str(e)[:80])

# ---------- H. 腳本↔文檔三向對賬 (docs 04–10 推導過程文檔) ----------
print("\n[H] 腳本↔文檔三向對賬")
_new_docs = ["04_structural_search_derivation.md",
             "05_statistical_significance_derivation.md",
             "06_mendeleev_test_derivation.md",
             "07_model_dependence_derivation.md",
             "08_final_verification_derivation.md",
             "09_audit_chain.md",
             "10_script_doc_registry.md"]
nosrc = [d for d in _new_docs
         if not re.search(r"scripts/[0-9]{2}", all_docs.get("docs/" + d, ""))]
chk("H1 docs 04–10 每份有腳本溯源", nosrc == [], f"無溯源={nosrc}")
_txt = "".join(all_docs.values())
_orph = [s for s in scripts if s not in _txt]
chk("H2 孤兒腳本 = 0 (16 支全被引用)", _orph == [], f"孤兒={_orph}")
_dref = set(re.findall(r"scripts/([0-9]{2}_[A-Za-z0-9_]+\.py)", _txt))
_miss = sorted(r for r in _dref if r not in scripts)
chk("H3 腳本斷鏈 = 0", _miss == [], f"缺失={_miss}")
_doc_refs = set(re.findall(r"docs/([0-9]{2}_[a-z_0-9]+\.md)", _txt))
_root_md = {f for f in os.listdir(BASE) if f.endswith(".md")}
_missd = sorted(r for r in _doc_refs
                if r not in docs and r not in _root_md and r not in _DEAD)
chk("H4 文檔斷鏈 = 0 (docs/NN 引用全存在)", _missd == [], f"缺失={_missd}")
chk("H5 scripts/01 懸空指引已修 (docs/04 出現於 docstring)",
    ("02_" + "structural_search.md") not in rd("scripts/01_structural_search.py")
    and "docs/04_structural_search_derivation.md" in rd("scripts/01_structural_search.py"))

print("\n" + "=" * 84)
print(f"AUDIT RESULT: {len(PASS)}/{len(PASS)+len(FAIL)} PASS")
if FAIL:
    print("FAIL:", FAIL)
print("=" * 84)
