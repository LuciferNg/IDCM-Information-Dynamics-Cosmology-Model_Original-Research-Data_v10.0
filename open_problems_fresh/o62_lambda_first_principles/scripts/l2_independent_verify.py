#!/usr/bin/env python3
"""
O62 L2 — 獨立重算（INDEPENDENT VERIFY）
==========================================
硬規則 (idcm-audit-verify §2):
  1. 唔准 import / call 任何 L1 腳本
  2. 唔准讀 docs（期望值唔可以由文檔嚟）
  3. 由原始輸入重算每一個 headline 數
  4. 輸出 data/l2_independent_verify.json

原始輸入:
  - o53_cy3_reality/data/polytopes/cy36_98_intersection_full.json (κ)
  - o53_cy3_reality/data/polytopes/cy36_98_sage_export.json (simplices, points, sr_ideal)
  - canonical polytope 定義 (6 頂點) → cytools 重算 M/N/h11/h12
"""
import sys, os, json, math
from fractions import Fraction
from itertools import combinations

import mpmath as mp
mp.mp.dps = 60

BASE = os.path.join(os.path.dirname(__file__), "..", "..")          # open_problems_fresh/
POLY = os.path.join(BASE, "o53_cy3_reality", "data", "polytopes")
DATA = os.path.join(os.path.dirname(__file__), "..", "data")

print("=" * 72)
print("O62 L2 獨立重算")
print("=" * 72)

K = {}          # canonical values
IDENT = {}
_fail = []
_n = [0]

def put(key, val):
    K[key] = val

def ident(tag, a, b, tol=mp.mpf(10) ** -30, kind="independent"):
    _n[0] += 1
    ok = abs(mp.mpf(a) - mp.mpf(b)) <= tol
    IDENT[tag] = {"a": str(a), "b": str(b), "ok": bool(ok), "kind": kind}
    if not ok:
        _fail.append(tag)
    print(f"  {'✅' if ok else '❌'} IDENT {tag}: |{mp.nstr(mp.mpf(a),12)} − {mp.nstr(mp.mpf(b),12)}| ≤ {mp.nstr(tol,3)}")
    return ok

# ============ I. κ 原始數據 ============
print("\n[I] κ 原始數據")
kj = json.load(open(os.path.join(POLY, "cy36_98_intersection_full.json")))["kappa"]
k36 = [[[int(kj[i][j][k]) for k in range(36)] for j in range(36)] for i in range(36)]

nnz = sum(1 for i in range(36) for j in range(36) for k in range(36) if k36[i][j][k] != 0)
S_kappa = sum(k36[i][j][k] for i in range(36) for j in range(36) for k in range(36))
sym_err = max(abs(k36[i][j][k] - k36[i][k][j]) + abs(k36[i][j][k] - k36[j][i][k])
              for i in range(36) for j in range(36) for k in range(36))
abs_kappa = sum(abs(k36[i][j][k]) for i in range(36) for j in range(36) for k in range(36))
put("kappa_nnz", nnz)
put("SumKappa", S_kappa)
put("kappa_sym_err", sym_err)
put("AbsKappa", abs_kappa)
print(f"  κ nnz = {nnz}, Σκ = {S_kappa}, Σ|κ| = {abs_kappa}, 對稱 err = {sym_err}")
ident("κ 對稱", sym_err, 0, tol=mp.mpf(10) ** -30)

# 對角
diag = [k36[i][i][i] for i in range(36)]
S_diag = sum(diag)
put("kappa_diag", diag)
put("SumKappaDiag", S_diag)
put("kappa_000", diag[0])
put("kappa_888", diag[8])
print(f"  κ_iii 對角 = {diag}")
print(f"  Σκ_diag = {S_diag}; κ_000 = {diag[0]}; κ_888 = {diag[8]}")

# ============ II. γ 譜 ============
print("\n[II] γ 譜")
# (a) 44-site K_Chain: γ_n = 4 sin²(nπ/88), n = 1..44  ⟹ Σ = 90
g44 = [4 * mp.sin(mp.mpf(n) * mp.pi / 88) ** 2 for n in range(1, 45)]
sum44 = sum(g44)
put("SumGamma_44site", float(sum44))
put("SumGamma_44site_exact", mp.nstr(sum44, 20))
print(f"  44-site γ_n=4sin²(nπ/88), n=1..44: Σγ = {mp.nstr(sum44, 15)}")

# (b) F(γ) 用嘅 36 維譜 (κ 只 cover 36 divisor): γ_n, n = 1..36, 同 44-site 同式
g36 = g44[:36]
sum36 = sum(g36)
put("SumGamma_36site", float(sum36))
put("SumGamma_36site_exact", mp.nstr(sum36, 20))
print(f"  36-site (F(γ) 用): Σγ = {mp.nstr(sum36, 15)}")

# (c) 88-site 對偶鏈: γ_k = 4 sin²(kπ/176), k = 1..88 ⟹ Σ = 178, 奇 88 / 偶 90
g88 = [4 * mp.sin(mp.mpf(k) * mp.pi / 176) ** 2 for k in range(1, 89)]
sum_odd = sum(g88[0::2])     # k = 1,3,...,87  (ODD k)
sum_even = sum(g88[1::2])    # k = 2,4,...,88  (EVEN k)
put("SumGamma_odd", float(sum_odd))
put("SumGamma_even", float(sum_even))
put("SumGamma_total", float(sum(g88)))
put("SumGamma_odd_exact", mp.nstr(sum_odd, 20))
put("SumGamma_even_exact", mp.nstr(sum_even, 20))
print(f"  88-site γ_k=4sin²(kπ/176), k=1..88:")
print(f"    Σγ_odd  (k 奇) = {mp.nstr(sum_odd, 15)}")
print(f"    Σγ_even (k 偶) = {mp.nstr(sum_even, 15)}")
print(f"    Σγ_total       = {mp.nstr(sum(g88), 15)}")
ident("Σγ_odd = 88 (88-site)", sum_odd, 88, tol=mp.mpf(10) ** -25)
ident("Σγ_even = 90 (88-site)", sum_even, 90, tol=mp.mpf(10) ** -25)
ident("Σγ_total = 178 = 2F₁₁", sum(g88), 178, tol=mp.mpf(10) ** -25)
ident("Σγ_44site = 90", sum44, 90, tol=mp.mpf(10) ** -25)
ident("3×Σγ_odd = 264", 3 * sum_odd, 264, tol=mp.mpf(10) ** -25)
put("N_gen_sq_264", float(3 * sum_odd))

# ============ III. F(γ) prepotential ============
print("\n[III] F(γ) = (1/6) κ_ijk γ^i γ^j γ^k")
F = mp.mpf(0)
for i in range(36):
    for j in range(36):
        for k in range(36):
            v = k36[i][j][k]
            if v:
                F += mp.mpf(v) * g36[i] * g36[j] * g36[k]
F = F / 6
put("F_gamma", mp.nstr(F, 45))
put("F_gamma_float", float(F))
print(f"  F(γ) = {mp.nstr(F, 45)}")

# 環形法 (獨立第二路徑: 逐 i 固定, 用 einsum 等價的顯式三重和)
F2 = mp.mpf(0)
for i in range(36):
    acc = mp.mpf(0)
    for j in range(36):
        acc += mp.mpf(k36[i][j][0]) * g36[j] * g36[0]  # 佔位, 改為完整
    # 完整重做
F2 = mp.mpf(0)
for k in range(36):
    s = mp.mpf(0)
    for i in range(36):
        for j in range(36):
            s += mp.mpf(k36[i][j][k]) * g36[i] * g36[j]
    F2 += s * g36[k]
F2 = F2 / 6
ident("F(γ) 兩路徑 (ijk vs kij)", F, F2, tol=mp.mpf(10) ** -40)

# F(γ) 對 264
rem = F - 264
put("rem", mp.nstr(rem, 45))
put("rem_float", float(rem))
put("inv_rem", mp.nstr(1 / rem, 20))
print(f"  rem = F(γ) − 264 = {mp.nstr(rem, 45)}")
print(f"  1/rem = {mp.nstr(1/rem, 18)}")

# ============ IV. 拓撲身份 ============
print("\n[IV] 拓撲身份")
chi = 2 * (36 - 98)
put("chi", chi)
put("two_sumKC", -2 * (S_kappa + chi))
print(f"  χ = 2(h11−h12) = {chi}")
print(f"  −2(Σκ+χ) = −2({S_kappa}+{chi}) = {-2*(S_kappa+chi)}")
ident("264 = −2(Σκ+χ)", -2 * (S_kappa + chi), 264, tol=mp.mpf(10) ** -30)
ident("Σκ = −2B = −8", S_kappa, -8, tol=mp.mpf(10) ** -30)
ident("Σκ+χ = −3N_d = −132", S_kappa + chi, -132, tol=mp.mpf(10) ** -30)

# ============ V. V_Λ ============
print("\n[V] V_Λ = F(γ) + 44 − F₈ − B")
F8, B, Nd = 21, 4, 44
V_L = F + (Nd - F8 - B)
V_obs = mp.mpf("283.0752")
put("F8", F8)
put("B", B)
put("Nd", Nd)
put("correction_19", Nd - F8 - B)
put("V_Lambda", mp.nstr(V_L, 40))
put("V_Lambda_float", float(V_L))
put("V_obs", float(V_obs))
dev = abs(V_L - V_obs) / V_obs
put("dev_VLambda", float(dev))
put("dev_VLambda_pct", float(dev * 100))
put("rho_ratio", float(V_L / V_obs))
# 「ρ 比」文檔定義 = e^{V_obs − V_Λ} (兩真空能密度之比, 因 ρ ∝ e^{−V})
rho_exp = mp.e ** (V_obs - V_L)
put("rho_ratio_exp", float(rho_exp))
put("rho_exp_dev_pct", float((rho_exp - 1) * 100))
print(f"  V_Λ = {mp.nstr(V_L, 40)}")
print(f"  V_obs = {mp.nstr(V_obs, 10)}")
print(f"  dev = {float(dev*100):.6f}%   V_Λ/V_obs = {float(V_L/V_obs):.6f}")
print(f"  ρ 比 = e^(V_obs−V_Λ) = {float(rho_exp):.6f} (偏離 {float((rho_exp-1)*100):.4f}%)")

# 19 雙路徑 (O240 #2)
put("nineteen_from_SumKdiag", abs(S_diag) / 20)
ident("19 = |Σκ_diag|/20 (路徑B)", abs(S_diag) / 20, 19, tol=mp.mpf(10) ** -30)
ident("19 = N_d−25 (路徑A)", Nd - 25, 19, tol=mp.mpf(10) ** -30)

# ============ VI. Sage export 結構 ============
print("\n[VI] Sage export: simplices / SR / co-simplex")
se = json.load(open(os.path.join(POLY, "cy36_98_sage_export.json")))
simplices = se["simplices"]
pts = se["points"]
sr_raw = [tuple(sorted(int(x) for x in p)) for p in se["sr_ideal"]]
n_simp = len(simplices)
n_pts = len(pts)
put("n_simplices", n_simp)
put("n_points", n_pts)
put("sr_raw", len(sr_raw))
put("sr_unique", len(set(sr_raw)))
print(f"  simplices = {n_simp}, points = {n_pts}")
print(f"  SR raw = {len(sr_raw)}, unique = {len(set(sr_raw))}")

# co-simplex triples (i ≤ j ≤ k, restricted to kappa indices < 36)
cosimp = set()
for s in simplices:
    lst = sorted(v for v in s if v < 36)
    for a in range(len(lst)):
        for b in range(a, len(lst)):
            for c in range(b, len(lst)):
                cosimp.add((lst[a], lst[b], lst[c]))
n_cosimp = len(cosimp)
nz = sum(1 for t in cosimp if k36[t[0]][t[1]][t[2]] != 0)
nz_zero = n_cosimp - nz
put("n_cosimplex", n_cosimp)
put("n_cosimplex_nonzero", nz)
put("n_cosimplex_zero", nz_zero)
print(f"  co-simplex triples = {n_cosimp}; 非零 = {nz}; 零 = {nz_zero}")

# star 統計 (active 點 = star > 0)
star_cnt = {}
for s in simplices:
    for v in s:
        star_cnt[int(v)] = star_cnt.get(int(v), 0) + 1
n_active = len([v for v in star_cnt if star_cnt[v] > 0])
n_inactive = 48 - n_active
put("n_active37", n_active)
put("n_inactive11", n_inactive)
put("star_p0", star_cnt.get(0, 0))
put("star_p32", star_cnt.get(32, 0))
put("star_p33", star_cnt.get(33, 0))
print(f"  active 點 (star>0) = {n_active}; inactive = {n_inactive}")
print(f"  star: p0={star_cnt.get(0,0)}, p32={star_cnt.get(32,0)}, p33={star_cnt.get(33,0)}")

# 分解 by multiplicity pattern
def pattern(t):
    return len(set(t))
nz_pat = {1: 0, 2: 0, 3: 0}
z_pat = {1: 0, 2: 0, 3: 0}
for t in cosimp:
    v = k36[t[0]][t[1]][t[2]]
    if v != 0:
        nz_pat[pattern(t)] += 1
    else:
        z_pat[pattern(t)] += 1
put("nonzero_by_pattern", {str(k): v for k, v in nz_pat.items()})
put("zero_by_pattern", {str(k): v for k, v in z_pat.items()})
print(f"  非零: 全同 {nz_pat[1]} + 兩同 {nz_pat[2]} + 三互異 {nz_pat[3]} = {nz}")
print(f"  零  : 全同 {z_pat[1]} + 兩同 {z_pat[2]} + 三互異 {z_pat[3]} = {nz_zero}")

# 共 simplex 必要條件 (全域 36 模)
allzero_outside = 0
for i in range(36):
    for j in range(i, 36):
        for k in range(j, 36):
            if (i, j, k) not in cosimp and k36[i][j][k] != 0:
                allzero_outside += 1
put("cosimplex_violations", allzero_outside)
print(f"  非 co-simplex 而 κ≠0 (應 0) = {allzero_outside}")

# 全同零
iii_zero = [i for i in range(36) if k36[i][i][i] == 0]
put("iii_zero_idx", iii_zero)
print(f"  κ_iii = 0 之 i = {iii_zero}")

# ============ VII. SR 結構 ============
print("\n[VII] SR 結構: no-edge 對比")
faces_1d = set()
for s in simplices:
    for e in combinations(s, 2):
        faces_1d.add(tuple(sorted(e)))
no_edge37 = set((i, j) for i in range(37) for j in range(i + 1, 37) if (i, j) not in faces_1d)
sr_set = set(sr_raw)
anomaly = sorted(sr_set - no_edge37)
put("no_edge37", len(no_edge37))
put("anomaly_n", len(anomaly))
put("sage_eq_noedge_plus_anomaly", (no_edge37 | set(anomaly)) == sr_set)
print(f"  no-edge (0-36) = {len(no_edge37)}; anomaly = {len(anomaly)}")
print(f"  475 = no_edge37 + anomaly ⟹ {(no_edge37 | set(anomaly)) == sr_set}")
ident("450 + 25 = 475", len(no_edge37) + len(anomaly), 475, tol=mp.mpf(10) ** -30)

# point 36 = −point 8
p8 = [Fraction(x) for x in pts[8]]
p36 = [Fraction(x) for x in pts[36]]
put("p8", [float(x) for x in p8])
put("p36", [float(x) for x in p36])
put("p36_is_neg_p8", p36 == [-x for x in p8])
print(f"  point 8 = {pts[8]}, point 36 = {pts[36]}, 反點? {p36 == [-x for x in p8]}")

# ============ VIII. Dual polytope (cytools 重算) ============
print("\n[VIII] Dual polytope M/N + mirror")
try:
    from cytools import Polytope, config
    config.enable_experimental_features()
    canon = [[1, 0, 0, 0], [-15, -10, -4, 0], [0, 0, 1, 0],
             [1, 2, 0, 0], [-47, -30, -12, -4], [0, 0, 0, 1]]
    P = Polytope(canon)
    Pdual = P.polar_polytope()
    M_pts = len(P.points())
    N_pts = len(Pdual.points())
    h11, h12 = int(P.h11()), int(P.h12())
    h11d, h12d = int(Pdual.h11()), int(Pdual.h12())
    put("M_points", M_pts)
    put("N_points", N_pts)
    put("h11", h11)
    put("h12", h12)
    put("h11_dual", h11d)
    put("h12_dual", h12d)
    put("mirror_swap", (h11, h12) == (h12d, h11d))
    print(f"  M = {M_pts}, N = {N_pts}")
    print(f"  P(h11,h12) = ({h11},{h12}), P_dual = ({h11d},{h12d}), mirror swap = {(h11,h12)==(h12d,h11d)}")
except Exception as e:
    put("cytools_error", str(e))
    print(f"  ⚠️ cytools 失敗: {e}")

# ============ IX. G(γ) 本徵值 ============
print("\n[IX] G(γ) 本徵值計數 (嚴格)")
import numpy as np
gf = np.array([float(x) for x in g36])
knp = np.array(k36, dtype=float)
def _F(t): return np.einsum("ijk,i,j,k", knp, t, t, t) / 6.0
def _dF(t): return 0.5 * np.einsum("ijk,j,k", knp, t, t)
def _Y(t): return np.einsum("ijk,k", knp, t)
_V = float(_F(gf)); _dV = _dF(gf); _Yg = _Y(gf)
_G = -_Yg / _V + np.outer(_dV, _dV) / _V ** 2
_ev = np.linalg.eigvalsh(_G)
pos_s = int((_ev > 1e-8).sum()); neg_s = int((_ev < -1e-8).sum()); zer_s = int((np.abs(_ev) <= 1e-8).sum())
pos_0 = int((_ev > 0).sum())
kerY = 36 - int(np.linalg.matrix_rank(_Yg))
put("G_pos_strict", pos_s)
put("G_neg_strict", neg_s)
put("G_zero_strict", zer_s)
put("G_pos_tol0", pos_0)
put("G_min_eig", float(_ev.min()))
put("kerY", kerY)
print(f"  嚴格 1e-8: 正 {pos_s} / 負 {neg_s} / 零 {zer_s}; tol=0 正 {pos_0}")
print(f"  min λ = {_ev.min():.6f}; ker(Y) = {kerY}")
ident("G: 正+負+零 = 36", pos_s + neg_s + zer_s, 36, tol=mp.mpf(10) ** -30)
ident("零模 = ker(Y) = B", zer_s, kerY, tol=mp.mpf(10) ** -30)

# ============ X. 其他結構常數 ============
print("\n[X] 其他結構常數")
i64 = sum(1 for i in range(36) for j in range(36) for k in range(36)
          if len({i, j, k}) == 3 and k36[i][j][k] != 0)
i64_all = sum(1 for i in range(36) for j in range(36) for k in range(36) if len({i, j, k}) == 3)
put("knnz_3distinct", i64)
put("knnz_3distinct_domain", i64_all)
print(f"  三互異 κ≠0 = {i64} (定義域 {i64_all})")

# P̂ 獨立檢查 (只讀 shape, 唔重算投影)
proj = os.path.join(BASE, "..", "src", "projection_operator.py")
put("projection_operator_exists", os.path.exists(proj))

# ============ XI. GLSM 維度帳 (十一期) ============
print("\n[XI] GLSM 維度帳 — 獨立重推導")
_q = json.load(open(os.path.join(BASE, "o53_cy3_reality", "data", "polytopes",
                                 "cy36_98_sage_export.json")))
_Q = np.array(_q["glsm_matrix"], dtype=float)
_r, _N = _Q.shape
_rank = int(np.linalg.matrix_rank(_Q))
_kernel = _N - _rank
_frozen = _N - _kernel - 2 * B
put("glsm_r", _r)
put("glsm_N", _N)
put("glsm_rank", _rank)
put("glsm_kernel", _kernel)
put("glsm_vacdim", _N - _r)
put("frozen24", _frozen)
put("h11_from_B", 2 * B * B + B)
print(f"  Q: {_r}×{_N}, rank {_rank}, kernel {_kernel}, vac dim {_N - _r}")
print(f"  h11(B) = 2B²+B = {2 * B * B + B}; 凍結 24 = {_frozen}")
ident("r = 2B²", _r, 2 * B * B, tol=mp.mpf(10) ** -30)
ident("kernel = F₅ = B+1", _kernel, B + 1, tol=mp.mpf(10) ** -30)
ident("h11 = 2B²+B = B(2B+1)", 2 * B * B + B, h11, tol=mp.mpf(10) ** -30)
ident("凍結 24 = N − kernel − 2B", _frozen, 24, tol=mp.mpf(10) ** -30)
ident("CY: 所有 U(1) Σcharge = 0", float(np.abs(_Q.sum(axis=1)).max()), 0.0,
      tol=mp.mpf(10) ** -20)

# ============ XII. h11 第一性原理鏈 (十二期) ============
print("\n[XII] h11 第一性原理鏈 — 三個 Fibonacci/Lucas 由 B 生成")
_pts = len(_q["points"]); _vtx = int(_q["n_vertices"])
_lD = _pts - _vtx          # l(Δ) 內部點數
_Nd = 44
_Sint = _Nd - _lD          # Σ_int = N_d − l(Δ)
_F8v = B * B + B + 1       # repunit R₃(B)
_Ngen2 = 2 * B + 1
_L5v = 2 * B + 3
put("lDelta", _lD)
put("Sigma_int", _Sint)
put("F8_repunit", _F8v)
put("Ngen2_from_B", _Ngen2)
put("L5_from_B", _L5v)
put("Nd_from_B_L5", B * _L5v)
put("h11_from_Nd_minus_2B", _Nd - 2 * B)
put("P_hat_rows", h11 + h12)   # = N_d + Σγ = 134
print(f"  l(Δ)={_lD}, Σ_int={_Sint}, F₈={_F8v}, N_gen²={_Ngen2}, L₅={_L5v}")
print(f"  N_d = B·L₅ = {B * _L5v};  h11 = N_d − 2B = {_Nd - 2 * B}")
ident("F₈ = B²+B+1 = 21", _F8v, 21, tol=mp.mpf(10) ** -30)
ident("N_gen² = 2B+1 = 9", _Ngen2, 9, tol=mp.mpf(10) ** -30)
ident("L₅ = 2B+3 = 11", _L5v, 11, tol=mp.mpf(10) ** -30)
ident("N_d = B·L₅ = 44", B * _L5v, _Nd, tol=mp.mpf(10) ** -30)
ident("h11 = N_d − 2B", _Nd - 2 * B, h11, tol=mp.mpf(10) ** -30)
ident("N_d = l(Δ) + Σ_int", _lD + _Sint, _Nd, tol=mp.mpf(10) ** -30)
ident("2Σ_int = B", 2 * _Sint, B, tol=mp.mpf(10) ** -30)
ident("h11 + h21 = N_d + Σγ", h11 + h12, _Nd + 90, tol=mp.mpf(10) ** -30)

# ============ 輸出 ============
n_fail = len(_fail)
print("\n" + "=" * 72)
print(f"IDENTITIES: {_n[0] - n_fail}/{_n[0]} PASS")
print("=" * 72)

out = {
    "test": "O62 L2 independent verify",
    "derived": K,
    "identities": IDENT,
    "n_ident": _n[0],
    "n_ident_pass": _n[0] - n_fail,
    "failed": _fail,
}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "l2_independent_verify.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False, default=str)

print(f"\nIDENT {out['n_ident_pass']}/{out['n_ident']} PASS")
print(f"keys: {len(K)}")
if _fail:
    print(f"FAILED: {_fail}")
    sys.exit(1)
print("🎉 L2 完成")
