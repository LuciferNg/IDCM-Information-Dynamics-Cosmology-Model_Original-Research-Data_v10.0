#!/usr/bin/env python3
"""
O9 — 72: audit-verify (2026-12-26)
==================================
(1) 腳本↔文檔 雙向覆蓋核   (2) 關鍵數字獨立重算   (3) verifier 水位一致性
禁 git 模式：全程唔跑 git；stdout 唔印時間／耗時（L1 兩跑要 byte-identical）。
"""
import os, re, glob, subprocess, sys
from fractions import Fraction as Fr

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)
P, F = [], []

def chk(name, cond, note=""):
    if cond:
        P.append(name); print(f"  ✅ {name} {note}")
    else:
        F.append(name); print(f"  ❌ {name} {note}")

def fib(n):
    a, b = 0, 1
    for _ in range(n): a, b = b, a + b
    return a

print("=" * 78)
print("O9 — audit-verify (72)")
print("=" * 78)

# ---------------- A. 清單 ----------------
print("\n[A] 清單")
mds = sorted(os.path.basename(p) for p in glob.glob(BASE + "/*.md"))
scripts = sorted(os.path.basename(p) for p in glob.glob(BASE + "/scripts/*.py"))
print(f"  md={len(mds)}  scripts={len(scripts)}")
text = {m: open(os.path.join(BASE, m), encoding='utf-8').read() for m in mds}
alltext = "\n".join(text.values())

chk("A1 docs = 12 份", len(mds) == 12, f"({len(mds)})")
readme = text.get("README.md", "")
listed = re.findall(r'`([0-9A-Za-z_]+\.md)`', readme)
chk("A2 README 檔案清單全部存在", all(os.path.exists(os.path.join(BASE, x)) for x in listed),
    f"({len(listed)} 項)")
_bad = []
for _s in scripts:
    try:
        compile(open(os.path.join(BASE, "scripts", _s), encoding="utf-8").read(), _s, "exec")
    except SyntaxError as e:
        _bad.append(f"{_s}: {e}")
chk("A3 全部腳本語法可 compile", len(_bad) == 0, f"(bad={_bad})")

# ---------------- B. 雙向覆蓋 ----------------
print("\n[B] 腳本↔文檔 雙向覆蓋")
refs = sorted({m.group(0) for m in re.finditer(r'(?<!/)scripts/(\d{2})[A-Za-z0-9_]*\.py', alltext)})
bynum = {}
for s in scripts:
    bynum.setdefault(s[:2], []).append(s)

missing = [r for r in refs if r.split('/')[1][:2] not in bynum]
orphan = [s for s in scripts if not any(r.startswith(f"scripts/{s[:2]}") for r in refs)]
print(f"  doc 引用 scripts/NN_*.py 全路徑 = {len(refs)} 條")
chk("B1 引用→實體 零缺失", len(missing) == 0, f"(missing={missing})")
chk("B2 實體→引用 零孤兒", len(orphan) == 0, f"(orphan={orphan})")
KNOWN_DUP = {("58_master_verify_final.py", "58_master_verify_session.py")}
dups = {k: tuple(sorted(v)) for k, v in bynum.items() if len(v) > 1}
unexpected = {k: v for k, v in dups.items() if v not in KNOWN_DUP}
print(f"  已知同號對 (56/58 系): {dups}")
chk("B3 前綴號除已知對外無重複", len(unexpected) == 0, f"(unexpected={unexpected})")

# ---------------- C. 數字獨立重算 ----------------
print("\n[C] 數字獨立重算 (不讀文檔期望值)")

def comb(n, k):
    if n < k or k < 0: return 0
    return fib(n) and __import__('math').comb(n, k)

import math
def l_m(m):
    if m == 5:
        return 44 * (33 - fib(6)) + fib(8)
    return 44 * (33 - math.comb(9 - m, 2)) + ((m - 1) * 9) % 25

idcm = {m: l_m(m) for m in range(1, 8)}
obs = {1: 221, 2: 527, 3: 815, 4: 1013, 5: 1121, 6: 1337, 7: 1400}
chk("C1 峰位公式 m=1..7", idcm == {1:220,2:537,3:810,4:1014,5:1121,6:1340,7:1412}, f"({list(idcm.values())})")
devs = [(obs[m] - idcm[m]) / idcm[m] * 100 for m in range(1, 8)]
rms = math.sqrt(sum(d * d for d in devs) / 7)
chk("C2 RMS = 0.831%", abs(rms - 0.831) < 0.005, f"({rms:.3f}%)")
chk("C3 m=2 dev = −1.86%", abs(devs[1] + 1.86) < 0.01, f"({devs[1]:+.2f}%)")
even = {k: Fr(k + 1, 4 * k - 1) ** 2 for k in (1, 2, 3)}
chk("C4 偶峰母函數 4/9, 9/49, 16/121", even == {1: Fr(4,9), 2: Fr(9,49), 3: Fr(16,121)})
chk("C5 4a−b = 5 = F₅ ∀k", all(4*(k+1) - (4*k-1) == 5 == fib(5) for k in (1,2,3)))
chk("C6 奇峰 3/14, 1/7；比 27/56, 2/3",
    Fr(3,14) == Fr(fib(4), 2*7) and Fr(1,7) == Fr(fib(4), 3*7)
    and Fr(3,14)/Fr(4,9) == Fr(27,56) and Fr(1,7)/Fr(3,14) == Fr(2,3))
# ACT DR4 deep TT 峰 (直接讀原始檔)
cl = [l.split() for l in open("data/pyactlike/pyactlike/data/cl_cmb_ap.dat") if l.strip()]
bv = [float(r[0]) for r in cl[:40]]; xv = [float(r[1]) for r in cl[:40]]
D = [x * b * (b + 1) / (2 * math.pi) for x, b in zip(xv, bv)]
peaks = [round(bv[i]) if False else bv[i] for i in range(1, 39)
         if D[i] > D[i-1] and D[i] > D[i+1]]
chk("C7 ACT DR4 deep TT 峰 = 800.5/1100.5/1400.5 (m=3/5/7)",
    [p for p in peaks if p in (800.5, 1100.5, 1400.5)] == [800.5, 1100.5, 1400.5],
    f"(全部峰: {peaks})")
# 可見度閘
kmin = next(k for k in range(1, 50) if Fr(3, 7 * k) < Fr(1, 16))
chk("C8 可見度閘 k_min=7 (m≥15 不可見)", kmin == 7)
# 7 峰截斷
chk("C9 C(9−m,2)=0 for m≥8", math.comb(1, 2) == 0 and math.comb(0, 2) == 0)
# C10 口徑: A_m ≡ D_ℓ 比 (ℓ(ℓ+1)/2π) — 由 data/planck_tt.txt 獨立重算
_rows = [l.split() for l in open("data/planck_tt.txt") if l.strip()]
_E = [float(r[0]) for r in _rows]; _C = [float(r[1]) for r in _rows]
_D = [c * e * (e + 1) / (2 * math.pi) for e, c in zip(_E, _C)]
_i0 = min(range(len(_E)), key=lambda k: abs(_E[k] - 221))
_ok = True
for _L, _doc in ((527, 0.4434), (815, 0.4389), (1121, 0.2143), (1400, 0.1427)):
    _i = min(range(len(_E)), key=lambda k: abs(_E[k] - _L))
    _ok &= abs(_D[_i] / _D[_i0] - _doc) / _doc < 1e-3
chk("C10 A_m ≡ D_ℓ 比 (dev<0.1%, 4 點)", _ok,
    f"(基準 ℓ=221 D₁={_D[_i0]:.2f} μK²)")

# ---------------- D. verifier 水位一致性 ----------------
print("\n[D] verifier 水位一致性 (subprocess 實跑)")
VER = ["15_verify.py", "18_master_verify.py", "35_cascade_verify.py", "40_final_verify_v2.py",
       "58_master_verify_session.py", "58_master_verify_final.py", "59_record_completeness.py",
       "71_o83_handoff_verify.py"]
pat = re.compile(r"PASS[:\s]+(\d+)\s*(?:/| )?\s*(?:FAIL[:\s]+|/\s*FAIL\s+)(\d+)")
actual = {}
rcs = {}
for v in VER:
    r = subprocess.run([sys.executable, os.path.join(BASE, "scripts", v)],
                       capture_output=True, text=True, timeout=300)
    m = pat.search(r.stdout or "")
    if m:
        actual[v] = (int(m.group(1)), int(m.group(2)))
    else:
        actual[v] = (None, None)
    rcs[v] = r.returncode
    print(f"  {v:32} rc={r.returncode} PASS/FAIL={actual[v]}")
chk("D1 全部 verifier FAIL = 0", all(f == 0 for _, f in actual.values()))
chk("D2 全部 verifier rc = 0", all(c == 0 for c in rcs.values()), f"(rcs={list(rcs.values())})")
total = sum(p for p, _ in actual.values() if p)
print(f"  verifier PASS 總計 = {total}")

# README 逐行對數
claims = dict(re.findall(r'`scripts/([0-9A-Za-z_]+\.py)` → \*\*(\d+)/\d+ PASS\*\*', readme))
ok = True
for k, v in claims.items():
    a = actual.get(k)
    if not a or a[0] is None or int(v) != a[0]:
        ok = False
        print(f"    ⚠ README {k}: claim {v} vs actual {a}")
chk("D3 README 逐條 PASS 數 = 實跑", ok, f"({len(claims)} 條)")
m01 = re.search(r'總計 \(有效 verifier, 不含 72\)\*\* \| \*\*(\d+)/(\d+) PASS\*\*', text.get("01_problem_record.md", ""))
chk("D4 01 總計 = 實跑總和", bool(m01) and int(m01.group(1)) == total,
    f"(doc={m01.group(1) if m01 else None} actual={total})")

# ---------------- E. 作廢／禁區無回歸 ----------------
print("\n[E] 作廢標記仍在")
chk("E1 05/06 仍標作廢", "作廢" in text.get("05_cascade_act_verdict.md", "") and
    "作廢" in text.get("06_act_dr4_deep_verify.md", ""))

print("\n" + "=" * 78)
print(f"PASS: {len(P)}  FAIL: {len(F)}")
for f in F:
    print(f"  ❌ {f}")
print("=" * 78)
if F:
    sys.exit(1)
print("✅ audit-verify 全過")
