#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O82 08 — 獨立精確重算（收尾② audit-verify 正典支）
=====================================================
目的：把 O82 全部可算 claim 由零重算一次（精確／50 dps），並對「不可算」者
逐條標明其身份（前提 / 聲明 / 後驗），唔准再用字面 True 冒充 PASS。

本支取代 01–07 嘅 PASS 計數作為水位：
  01–07 合計 109 條 check，其中 53 條係無條件字面 True（AST 現算，見 S6），
  其餘 56 條多為「關鍵字在文檔中出現」型弱檢。詳 docs/05_closeout_audit_20261219.md。

分節：
  S1 譜和（精確，sympy 級數和）
  S2 代數恆等式（精確）
  S3 數值譜與 PDG 偏差（mpmath 50 dps）
  S4 結構因子身份（Lucas/Fibonacci 精確）
  S5 耦合前提診斷：局部頂點目錄（環上精確重疊積分）
  S6 舊支「字面 True」普查（AST 現算）
"""
import os
import json
import ast
from fractions import Fraction

import sympy as sp
from mpmath import mp, mpf, sin as msin, pi as mpi, sqrt as msqrt

mp.dps = 50
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
DATA = os.path.join(BASE, "data")
os.makedirs(DATA, exist_ok=True)

OUT = {}
rows = []
npass = 0
ntotal = 0


def check(name, cond, detail="", tag=None):
    global npass, ntotal
    ntotal += 1
    ok = bool(cond)
    npass += ok
    print(f"[{'PASS' if ok else 'FAIL'}] {name} | {detail}")
    rows.append({"check": name, "ok": ok, "detail": detail, "tag": tag})
    return ok


# ══════════════════════════════════════════════════════════════
print("=" * 78)
print("S1 譜和（精確）")
print("=" * 78)
k = sp.symbols("k", integer=True, positive=True)
j = sp.symbols("j", integer=True, positive=True)

s44 = sp.nsimplify(sp.simplify(sp.summation(4 * sp.sin(sp.pi * k / 88) ** 2, (k, 1, 44))))
s_even = sp.nsimplify(sp.simplify(sp.summation(4 * sp.sin(sp.pi * (2 * j) / 176) ** 2, (j, 1, 44))))
s_odd = sp.nsimplify(sp.simplify(sp.summation(4 * sp.sin(sp.pi * (2 * j - 1) / 176) ** 2, (j, 1, 44))))
c44 = sp.nsimplify(sp.simplify(sp.summation(sp.cos(sp.pi * j / 44), (j, 1, 44))))

check("S1a 44-site 譜和 Σγ = 90（精確）", s44 == 90, f"sympy={s44}")
check("S1b 88-site dual 偶支 Σγ_even = 90（精確）", s_even == 90, f"sympy={s_even}")
check("S1c 88-site dual 奇支 Σγ_odd = 88（精確）", s_odd == 88, f"sympy={s_odd}")
check("S1d Σ_{j=1..44} cos(πj/44) = −1（精確輔助式）", c44 == -1, f"sympy={c44}")
check("S1e μ² ≡ Σγ_even − Σγ_odd = 2（精確）", s_even - s_odd == 2, f"{s_even}−{s_odd}={s_even - s_odd}")

OUT["S1"] = {"s44": str(s44), "s_even": str(s_even), "s_odd": str(s_odd), "cos44": str(c44)}

# ══════════════════════════════════════════════════════════════
print("=" * 78)
print("S2 代數恆等式（精確）")
print("=" * 78)
w, kap, c0 = sp.symbols("omega_n kappa c", positive=True)

dE = sp.simplify(-(kap * w) ** 2 / w)
check("S2a g_n=κω_n ⟹ ΔE_n = −κ²ω_n（代數，恰等）", sp.simplify(dE + kap ** 2 * w) == 0, f"ΔE={dE}")

# 反向唯一性：要求 pole 質量 = m_n = M₀ω_n，則耦合常數 c 被強制
M0s = sp.symbols("M_0", positive=True)
creal = sp.symbols("c", real=True)
sol = sp.solve(sp.Eq(-(creal * w) ** 2 / w, -(M0s * w)), creal)
check("S2b pole=m_n ⟹ c²=M₀ ⟹ c=±√M₀（唯一，正根由 κ>0 選定）",
      sorted(map(str, sol)) == ["-sqrt(M_0)", "sqrt(M_0)"], f"solve={sol}")

mu2 = Fraction(s_even - s_odd, 1)
lam = Fraction(2, 123)
Wsq = mu2 / (2 * lam)
Vmin = -mu2 ** 2 / (4 * lam)
check("S2c ⟨W⟩² = μ²/(2λ) = 123/2 = 61.5（精確有理）", Wsq == Fraction(123, 2), f"{Wsq}")
check("S2d V_min = −μ⁴/(4λ) = −123/2 = −61.5（精確有理）", Vmin == Fraction(-123, 2), f"{Vmin}")
check("S2e λ = 2/123 = 2 ÷ [3(N_d−dim_ℂ)]，N_d=44, dim_ℂ=3", Fraction(2, 3 * (44 - 3)) == lam, "3·41=123")

OUT["S2"] = {"Wsq": str(Wsq), "Vmin": str(Vmin), "lam": str(lam), "c_solve": [str(s) for s in sol]}

# ══════════════════════════════════════════════════════════════
print("=" * 78)
print("S3 數值譜與 PDG 偏差（mpmath 50 dps；PDG 值為外部凍結輸入）")
print("=" * 78)
M0 = mpf("27.900915")          # O38/O34 標度錨（唯一有量綱輸入）
ND = 88


def gam(n):
    return 4 * msin(n * mpi / ND) ** 2


def om(n):
    return 2 * msin(n * mpi / ND)


# 外部凍結輸入（PDG 2024）
PDG = {"e": mpf("0.51099895000"), "mu": mpf("105.6583755"), "tau": mpf("1776.86")}

m7 = M0 * om(7)
m1 = M0 * om(1)
sin_ratio = msin(mpi / 88) / msin(7 * mpi / 88)
m_e = M0 * gam(1) * Fraction(18, 5)
m_mu = M0 * gam(7) * Fraction(31, 2)
m_tau = M0 * gam(20) * 37
a_scale = M0 / msqrt(mpf("61.5"))
E_nyq = M0 * om(44)

check("S3a m₇ = M₀·2sin(7π/88) = 13.8002 MeV（文檔值）", abs(m7 - mpf("13.8002")) < mpf("1e-4"), f"{mp.nstr(m7, 12)}")
check("S3b m₁ = M₀·2sin(π/88) = 1.9917 MeV（文檔值）", abs(m1 - mpf("1.9917")) < mpf("1e-4"), f"{mp.nstr(m1, 12)}")
check("S3c sin(π/88)÷sin(7π/88) = 0.144324（文檔值）", abs(sin_ratio - mpf("0.144324")) < mpf("1e-6"), f"{mp.nstr(sin_ratio, 12)}")
check("S3d m_e ÷ PDG 偏差 = +0.16%（文檔值）", abs((m_e / PDG["e"] - 1) * 100 - mpf("0.163807")) < mpf("1e-5"), f"{mp.nstr(m_e, 10)} MeV, dev {(m_e / PDG['e'] - 1) * 100}%")
check("S3e m_μ ÷ PDG 偏差 = +0.13%（文檔值）", abs((m_mu / PDG["mu"] - 1) * 100 - mpf("0.133010")) < mpf("1e-5"), f"{mp.nstr(m_mu, 10)} MeV, dev {(m_mu / PDG['mu'] - 1) * 100}%")
check("S3f m_τ ÷ PDG 偏差 = −0.34%（文檔值，負號已記）", abs((m_tau / PDG["tau"] - 1) * 100 + mpf("0.339089")) < mpf("1e-5"), f"{mp.nstr(m_tau, 10)} MeV, dev {(m_tau / PDG['tau'] - 1) * 100}%")
check("S3g a = M₀÷√61.5 = 3.5578 MeV（文檔值）", abs(a_scale - mpf("3.5578")) < mpf("1e-4"), f"{mp.nstr(a_scale, 10)}")
check("S3h Nyquist E = M₀·ω₄₄ = 2M₀ = 55.80183 MeV（文檔 55.80）", abs(E_nyq - mpf("55.80")) < mpf("0.01"), f"{mp.nstr(E_nyq, 10)}")
check("S3i 三合一 A_n = √γ_n = ω_n（n=1..44 逐點 50 dps）",
      all(abs(msqrt(gam(n)) - om(n)) < mpf("1e-45") for n in range(1, 45)), "44/44")

OUT["S3"] = {
    "M0": str(M0), "m7": mp.nstr(m7, 15), "m1": mp.nstr(m1, 15),
    "sin_ratio": mp.nstr(sin_ratio, 15),
    "m_e": mp.nstr(m_e, 15), "m_mu": mp.nstr(m_mu, 15), "m_tau": mp.nstr(m_tau, 15),
    "dev_e_pct": mp.nstr((m_e / PDG["e"] - 1) * 100, 10),
    "dev_mu_pct": mp.nstr((m_mu / PDG["mu"] - 1) * 100, 10),
    "dev_tau_pct": mp.nstr((m_tau / PDG["tau"] - 1) * 100, 10),
    "a_scale": mp.nstr(a_scale, 12), "E_nyq": mp.nstr(E_nyq, 12),
}

# ══════════════════════════════════════════════════════════════
print("=" * 78)
print("S4 投影因子結構身份（Lucas/Fibonacci 精確整數）")
print("=" * 78)


def luc(n):
    a, b = 1, 3
    for _ in range(n - 1):
        a, b = b, a + b
    return a


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


L = {i: luc(i) for i in range(0, 12)}
F = {i: fib(i) for i in range(0, 12)}
check("S4a L₆ = 18 且 F₅ = 5 ⟹ L₆/F₅ = 18/5 = 3.6（m_e 因子）",
      L[6] == 18 and F[5] == 5 and Fraction(L[6], F[5]) == Fraction(18, 5), f"L₆={L[6]}, F₅={F[5]}")
check("S4b N_d − L₄ = 44 − 7 = 37（m_τ 因子）", 44 - L[4] == 37, f"L₄={L[4]}")

# 15.5 = 31/2：掃簡單池，列出唯一命中
pool = {"N_d": 44, "B": 4, "dimC": 3, **{f"L{i}": v for i, v in L.items()}, **{f"F{i}": v for i, v in F.items()}}
hits = []
for nm, v in pool.items():
    for nm2, v2 in pool.items():
        for sign in (1, -1):
            val = Fraction(sign * v + v2, 2) if sign == 1 else Fraction(v - v2, 2)
            if val == Fraction(31, 2) and nm != nm2:
                hits.append(f"({nm}{'+' if sign == 1 else '−'}{nm2})÷2")
hits = sorted(set(hits))
check("S4c m_μ 因子 15.5 = 31/2 之結構身份不唯一（池內 ≥2 個互不相容寫法 ⟹ 非結構強逼）",
      len(hits) >= 2, f"命中 {len(hits)} 個: {hits}")
print("       ⚠ 標記：命中全部係【後驗】—— 記錄原文只寫『(Nd−E_proj)』，E_proj 未定義；")
print("         多於一個候選即證明「身份不唯一」，按結構強逼 ≫ 數值吻合，不准升格為推導。")

OUT["S4"] = {"L": {str(i): v for i, v in L.items()}, "F": {str(i): v for i, v in F.items()},
             "hits_15_5": hits}

# ══════════════════════════════════════════════════════════════
print("=" * 78)
print("S5 耦合前提診斷：88-ring 局部頂點目錄（精確三角）")
print("=" * 78)
N = 88


def vertex_W_phi2(kk):
    """uniform W × |φ|² 之環上重疊和（φ 歸一化）"""
    return sum(Fraction(1, N) for _ in range(N))


def vertex_W_dphi2(kk):
    """uniform W × |∂φ|² 之環上重疊和 = (2 sin(πk/N))² = γ_k"""
    return 4 * sp.sin(sp.pi * kk / N) ** 2


def vertex_W_phi_dphi(kk):
    """uniform W × φ ∂φ 之環上重疊和 = |e^{iδ}−1| = 2 sin(πk/N) = ω_k"""
    delta = 2 * sp.pi * kk / N
    return sp.sqrt(sp.simplify(2 - 2 * sp.cos(delta)))


v1 = [vertex_W_phi2(n_) for n_ in (1, 7, 20, 44)]
v2 = [sp.simplify(vertex_W_dphi2(n_)) for n_ in (1, 7, 20, 44)]
v3 = [sp.simplify(vertex_W_phi_dphi(n_)) for n_ in (1, 7, 20, 44)]
om_k = [sp.simplify(2 * sp.sin(sp.pi * n_ / N)) for n_ in (1, 7, 20, 44)]
# sqrt(2−2cosδ) = 2sin(δ/2) 恰等：以平方核（δ∈(0,2π) 正值域）
v3_sq_ok = all(
    sp.simplify((2 - 2 * sp.cos(2 * sp.pi * n_ / N)) - (2 * sp.sin(sp.pi * n_ / N)) ** 2) == 0
    for n_ in (1, 7, 20, 44)
)

check("S5a V1 = W·|φ|²（uniform W）⟹ g_k 與 k 無關（質量譜唔可能出 sin(nπ/88)）",
      len(set(v1)) == 1, f"g_k={v1[0]} 對 k=1,7,20,44 全部相同")
check("S5b V2 = W·|∂φ|² ⟹ g_k = γ_k = ω_k²（差一次方，代 ΔE=−g²/ω 得 ∝ω³）",
      [sp.simplify(x) for x in v2] == [sp.simplify(x ** 2) for x in om_k], f"g_k={v2}")
check("S5c V3 = W·(φ ∂φ) ⟹ |g_k| = 2sin(πk/88) = ω_k 恰等（唯一一導數頂點）",
      v3_sq_ok, f"|g_k|²={[sp.simplify(x) for x in v3]}")
# O36 所述積分 Q_n ∝ ∫|φ_n|²φ_n：實算（偶 n 恰 0；奇 n ∝ 1/n）
x = sp.symbols("x", positive=True)
I3 = {}
for nn in range(1, 9):
    I3[nn] = sp.simplify(sp.integrate(sp.sin(nn * sp.pi * x / 88) ** 3, (x, 0, 88)))
check("S5d O36 理由式 ∫₀^L sin³(nπx/L)dx：偶 n 恰為 0、奇 n ∝ 1/n（非 ∝ sin(nπ/88)）",
      all(abs(float(I3[2 * m])) < 1e-20 for m in range(1, 5)) and abs(float(I3[1]) - 3 * float(I3[3])) < 1e-15,
      f"n=1: {sp.nsimplify(I3[1])}, n=2: {I3[2]}, n=3: {sp.nsimplify(I3[3])}, 3·I(3)=I(1)")

OUT["S5"] = {
    "V1_g": [str(v) for v in v1],
    "V2_g": [sp.nsimplify(v).__str__() for v in v2],
    "V3_g": [sp.nsimplify(v).__str__() for v in v3],
    "omega": [sp.nsimplify(v).__str__() for v in om_k],
    "I3": {str(nn): str(sp.nsimplify(I3[nn])) for nn in I3},
    "verdict": "V1 模式無關 / V2 ∝ω² / V3 ∝ω 恰等 / O36 理由式不成立",
}

# ══════════════════════════════════════════════════════════════
print("=" * 78)
print("S6 舊支「無條件字面 True」普查（AST 現算，非手數）")
print("=" * 78)
legacy = {}
total_true = 0
total_calls = 0
for fn in sorted(os.listdir(HERE)):
    if not fn.endswith(".py") or not fn[:2].isdigit() or fn[:2] in ("08", "09"):
        continue
    src = open(os.path.join(HERE, fn), encoding="utf-8").read()
    tree = ast.parse(src)
    calls = 0
    trues = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "check":
            calls += 1
            if len(node.args) >= 2 and isinstance(node.args[1], ast.Constant) and node.args[1].value is True:
                trues += 1
    legacy[fn[:2]] = {"check_calls": calls, "literal_true": trues}
    total_true += trues
    total_calls += calls
print(f"   逐支: {json.dumps(legacy, ensure_ascii=False)}")
check("S6a 01–07 字面 True 靜態總數 = 54（收尾前狀態；執行期 check 數 = 109）", total_true == 54, f"AST 現算 = {total_true}")
check("S6b 01–07 check() 呼叫點靜態數 = 92（迴圈展開後執行期 = 109）", total_calls == 92, f"AST 現算 = {total_calls}")
check("S6c 本支（08）零字面 True（新閘不得沿用舊型）",
      legacy.get("08", {"literal_true": 0})["literal_true"] == 0, "自核")

OUT["S6"] = {"legacy": legacy, "literal_true_total": total_true, "call_sites_total": total_calls}

# ══════════════════════════════════════════════════════════════
print("=" * 78)
print(f"判：{npass}/{ntotal} PASS")
print("=" * 78)

OUT["summary"] = {"npass": npass, "ntotal": ntotal, "checks": rows}
with open(os.path.join(DATA, "08_exact_reverification.json"), "w", encoding="utf-8") as f:
    json.dump(OUT, f, ensure_ascii=False, indent=1, default=str)

# 本支自寫 log（唔靠 driver 重定向，避免雙寫者）
with open(os.path.join(DATA, "log_08.txt"), "w", encoding="utf-8") as f:
    for r in rows:
        f.write(f"[{'PASS' if r['ok'] else 'FAIL'}] {r['check']} | {r['detail']}\n")
    f.write(f"=== 總計: {npass}/{ntotal} PASS ===\n")

print(f"=== 總計: {npass}/{ntotal} PASS ===")
raise SystemExit(0 if npass == ntotal else 1)
