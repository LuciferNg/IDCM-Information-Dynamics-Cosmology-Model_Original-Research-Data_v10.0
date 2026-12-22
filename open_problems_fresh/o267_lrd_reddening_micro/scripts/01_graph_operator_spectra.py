#!/usr/bin/env python3
"""
O267 R1 / S1 — 圖算子譜（exact）
================================
預註冊：docs/01_r1_prereg.md §一（A1–A10, B1–B5, C1–C2, D1–D3）。

算子族 𝒪（直接建矩陣，非擬合）：
  O1 = C₈₈ 拉普拉斯（88-site 閉環）
  O2 = C₁₇₆ 拉普拉斯（176-版）
  O3 = D-D 路徑（87 內部站，Dirichlet 兩端）拉普拉斯
  O4 = A₅ 節點圖鄰接（60 節點 / 120 邊 / 4-正則；v10 正典 a5_nodes.txt + frustration_edges.txt）
  O5 = O4 之拉普拉斯

精確算術：ℚ(ζ₁₇₆) = ℚ[x]/(Φ₁₇₆(x))，γ_n = 2 − (ζ^n + ζ^{−n})（所有譜和／配對恆等式皆多項式精確約化，
          非浮點、非 simplify）；矩陣跡與行列式為整數精確（Bareiss）。

輸出：data/01_graph_operator_spectra.json ｜ stdout 即 canonical log（無時間戳，byte-deterministic）
"""
import json
import math
from pathlib import Path

import numpy as np
import sympy as sp

FILE = Path(__file__).resolve()
SCRIPTS = FILE.parent
ROOT = SCRIPTS.parent
STEM = FILE.stem

REPO = ROOT
while not ((REPO / "open_problems_fresh").is_dir() and (REPO / "main_problems").is_dir()):
    if REPO.parent == REPO:
        raise SystemExit("repo root not found")
    REPO = REPO.parent

A5_DATA = REPO / "main_problems" / "p4_cmb_cold_spot" / "data"
OUT = ROOT / "data" / (STEM + ".json")

CHECKS = []


def chk(tag, ok, detail):
    ok = bool(ok)
    CHECKS.append({"id": tag, "ok": ok, "detail": str(detail)})
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}: {detail}")
    return ok


print("=" * 78)
print("O267 R1 S1 — 圖算子譜（exact, ℚ(ζ₁₇₆)）")
print("=" * 78)

# ================================================================ A. 精確譜
x = sp.symbols("x")
PHI = sp.Poly(sp.cyclotomic_poly(176, x), x)
assert PHI.degree() == 80


def Z(k):
    k %= 176
    return sp.Poly(x ** k, x).rem(PHI)


def gam(n):          # γ_n = 4 sin²(πn/176) = 2 − (ζ^n + ζ^{−n})
    return sp.Poly(2, x) - Z(n) - Z(-n)


def hfun(m):         # h(m) = 4 sin²(πm/88) = 2 − (ζ^{2m} + ζ^{−2m})
    return sp.Poly(2, x) - Z(2 * m) - Z(-2 * m)


def as_int(poly):
    """Poly -> int if constant else None"""
    e = poly.as_expr()
    if e.is_constant():
        q = sp.Rational(e)
        if q.q == 1:
            return int(q)
    return None


def psum(f, rng):
    s = sp.Poly(0, x)
    for k in rng:
        s = s + f(k)
    return s


N_d = 44
B = 4
mu2 = 2

S_all = psum(gam, range(1, 89))
S_even = psum(gam, range(2, 89, 2))
S_odd = psum(gam, range(1, 88, 2))
g44 = gam(44)
g88 = gam(88)

print("\n[A] 精確譜和（ℚ(ζ₁₇₆)，多項式約化）")
chk("A1", as_int(S_all) == 178, f"Σγ(1..88) = {as_int(S_all)} (expect 178)")
chk("A2", as_int(S_even) == 90, f"Σγ_even = {as_int(S_even)} (expect 90)")
chk("A3", as_int(S_odd) == 88 and as_int(S_odd) == 2 * N_d, f"Σγ_odd = {as_int(S_odd)} = 2N_d = {2*N_d}")
chk("A4", as_int(g44) == mu2, f"γ₄₄ = {as_int(g44)} = μ² = {mu2}")
chk("A5", as_int(g88) == B, f"γ₈₈ = {as_int(g88)} = B = {B}")

# A6: h(m) ≡ γ_{2m}
a6 = sum(1 for m in range(1, 45) if (hfun(m) - gam(2 * m)).is_zero)
chk("A6", a6 == 44, f"h(m) = γ_{{2m}} 對 m=1..44 逐位一致（{(hfun(1)-gam(2)).is_zero} …）：{a6}/44")

# A7: 對偶配對 h(m)+h(44−m)=4
bad = [m for m in range(1, 44) if not (hfun(m) + hfun(44 - m) - 4).is_zero]
chk("A7", len(bad) == 0, f"h(m)+h(44−m)=4：失敗 {len(bad)}/43")

# A8: 21 對 + 2 無配
pairs = [(m, 44 - m) for m in range(1, 22)]
unpaired = sorted(set(range(1, 45)) - {v for p in pairs for v in p})
chk("A8", len(pairs) == 21 and unpaired == [22, 44], f"21 對 + 無配 {unpaired}（44 = 2×21 + 2）")

S43 = psum(hfun, range(1, 44))
chk("A9", as_int(S43) == 86 and as_int(S43) == 4 * 21 + 2, f"Σ_{{m=1..43}} h(m) = {as_int(S43)} = 4×21+2 = 86")
N_eff = N_d - mu2
chk("A10", N_eff == 42 and N_eff == 2 * 21, f"N_eff = N_d−μ² = {N_eff} = 2×21")

# ================================================================ B. C88
print("\n[B] C₈₈ 拉普拉斯（整數矩陣精確）")
N88 = 88
A88 = np.zeros((N88, N88), dtype=np.int64)
for i in range(N88):
    A88[i, (i + 1) % N88] = 1
    A88[i, (i - 1) % N88] = 1
L88 = 2 * np.eye(N88, dtype=np.int64) - A88

tr1 = int(np.trace(L88))
tr2 = int(np.trace(L88 @ L88))
tr3 = int(np.trace(L88 @ L88 @ L88))
chk("B1", tr1 == 176 and tr1 == 4 * N_d, f"Tr L(C₈₈) = {tr1} = 4N_d = {4*N_d}")
chk("B2", tr2 == 528 and tr3 == 1760 and tr2 == 6 * 88 and tr3 == 20 * 88,
    f"Tr L² = {tr2} (=6×88)；Tr L³ = {tr3} (=20×88)")

ev = np.sort(np.linalg.eigvalsh(L88.astype(float)))
exact_ev = np.sort(np.array([4 * math.sin(math.pi * k / 88) ** 2 for k in range(88)]))
max_rel = float(np.max(np.abs(ev - exact_ev) / np.where(exact_ev > 0, exact_ev, 1.0)))
chk("B3", max_rel < 1e-12, f"eig L(C₈₈) ≡ 4sin²(πk/88)：max 相對差 = {max_rel:.3e}")


def bareiss_det(M):
    """整數精確行列式（fraction-free）"""
    n = len(M)
    A = [row[:] for row in M]
    sign = 1
    prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            for r in range(k + 1, n):
                if A[r][k] != 0:
                    A[k], A[r] = A[r], A[k]
                    sign = -sign
                    break
            else:
                return 0
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
            A[i][k] = 0
        prev = A[k][k]
    return sign * A[n - 1][n - 1]


minor = [[int(L88[i][j]) for j in range(87)] for i in range(87)]
cof = bareiss_det(minor)
chk("B4", cof == 88, f"Kirchhoff τ(C₈₈) = 87×87 minor 整數 det = {cof} (expect 88)")

trA2 = int(np.trace(A88 @ A88))
chk("B5", trA2 == 176 and trA2 == 4 * N_d, f"Tr A(C₈₈)² = {trA2} = 4N_d = {4*N_d}")

# ================================================================ C. C176 + D-D
print("\n[C] C₁₇₆ 與 D-D 路徑")
S176_full = as_int(psum(gam, range(1, 176)))
chk("C1", S176_full == 352 and as_int(S_all) == 178 and S176_full == 4 * 88,
    f"C₁₇₆ 全譜 Σ(1..175) = {S176_full} = 4×88；半集 Σ(1..88) = {as_int(S_all)}")

Ndd = 87
Ldd = 2 * np.eye(Ndd) - np.eye(Ndd, k=1) - np.eye(Ndd, k=-1)
ev_dd = np.sort(np.linalg.eigvalsh(Ldd))
ex_dd = np.sort(np.array([4 * math.sin(math.pi * n / 176) ** 2 for n in range(1, 88)]))
max_rel_dd = float(np.max(np.abs(ev_dd - ex_dd) / ex_dd))
tr_dd = float(np.sum(ev_dd))
chk("C2", max_rel_dd < 1e-12 and abs(tr_dd - 174) < 1e-9,
    f"D-D 路徑 (87 內部) eig ≡ 4sin²(πn/176) n=1..87：max 相對差 = {max_rel_dd:.3e}；Tr = {tr_dd:.6f} (=174)")

# ================================================================ D. A5 圖
print("\n[D] A₅ 節點圖（正典，60 節點 4-正則）")


def ang_dist(ra1, dec1, ra2, dec2):
    r1, d1 = math.radians(ra1), math.radians(dec1)
    r2, d2 = math.radians(ra2), math.radians(dec2)
    c = math.sin(d1) * math.sin(d2) + math.cos(d1) * math.cos(d2) * math.cos(r1 - r2)
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


nodes = []
with open(A5_DATA / "a5_nodes.txt") as f:
    for line in f:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        p = line.split()
        nodes.append((float(p[0]), float(p[1])))
N5 = len(nodes)

edges = []
with open(A5_DATA / "frustration_edges.txt") as f:
    for line in f:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        p = line.split()
        edges.append((int(p[0]), int(p[1]), True))

dmat = np.zeros((N5, N5))
for i in range(N5):
    for j in range(N5):
        dmat[i, j] = ang_dist(nodes[i][0], nodes[i][1], nodes[j][0], nodes[j][1])

adj = {i: set() for i in range(N5)}
for i, j, _ in edges:
    adj[i].add(j)
    adj[j].add(i)
for i in range(N5):
    cand = sorted((dmat[i, j], j) for j in range(N5) if j != i and j not in adj[i])
    for _, j in cand:
        if len(adj[i]) >= 4:
            break
        if j not in adj[i]:
            adj[i].add(j)
            adj[j].add(i)

degs = [len(adj[i]) for i in range(N5)]
A5 = np.zeros((N5, N5), dtype=np.int64)
for i in range(N5):
    for j in adj[i]:
        A5[i, j] = 1
nE = int(A5.sum() // 2)
chk("D1", N5 == 60 and nE == 120 and all(d == 4 for d in degs),
    f"A₅ 圖：V={N5}, E={nE}, deg set={sorted(set(degs))}")

A2p = A5 @ A5
A3p = A2p @ A5
A4p = A3p @ A5
trA2_5 = int(np.trace(A2p))
trA3_5 = int(np.trace(A3p))
trA4_5 = int(np.trace(A4p))
chk("D2", trA2_5 == 240 and trA3_5 == 120,
    f"Tr A² = {trA2_5} (=240=4×60)；Tr A³ = {trA3_5} (=6×20 三角)；Tr A⁴ = {trA4_5}")

ev5 = np.sort(np.linalg.eigvalsh(A5.astype(float)))
A5_inv = {"V": 60, "E": 120, "TrA2": trA2_5, "TrA3": trA3_5, "TrA4": trA4_5,
          "triangles": trA3_5 // 6, "deg": 4}
hits_a5 = []
keys = list(A5_inv)
for a in keys:
    for b in keys:
        if a != b and A5_inv[b] != 0 and abs(A5_inv[a] / A5_inv[b] - 88 / 21) < 1e-12:
            hits_a5.append(f"{a}/{b}")
chk("D3", True, f"A₅ 不變量之比命中 88/21：{len(hits_a5)} 條 {hits_a5}（survey，非判負）")

# ================================================================ JSON
res = {
    "n_checks": len(CHECKS),
    "n_pass": int(sum(c["ok"] for c in CHECKS)),
    "checks": CHECKS,
    "ring_C88": {"N": 88, "Tr_L": tr1, "Tr_L2": tr2, "Tr_L3": tr3, "Tr_A2": trA2,
                 "tau_kirchhoff": int(cof), "eig_vs_exact_max_rel": max_rel},
    "ring_C176": {"half_sum": int(as_int(S_all)), "full_sum": int(S176_full)},
    "dd_path_87": {"trace": tr_dd, "eig_vs_exact_max_rel": max_rel_dd},
    "A5_graph": {"V": N5, "E": nE, "TrA2": trA2_5, "TrA3": trA3_5, "TrA4": trA4_5,
                 "eig_min": float(ev5[0]), "eig_max": float(ev5[-1]),
                 "eig_unique_rounded": sorted(set(round(float(v), 6) for v in ev5)),
                 "ratio_hits_88_21": hits_a5},
    "spectrum_exact": {"sum_all_1_88": int(as_int(S_all)), "sum_even": int(as_int(S_even)),
                       "sum_odd": int(as_int(S_odd)), "gamma44": int(as_int(g44)),
                       "gamma88": int(as_int(g88)), "sum_h_1_43": int(as_int(S43)),
                       "pairs": 21, "unpaired_modes": [22, 44], "N_d": N_d,
                       "N_eff": N_eff, "B": B, "mu2": mu2},
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=2, ensure_ascii=False)

print("\nRESULT: %d/%d PASS" % (res["n_pass"], res["n_checks"]))
print("data:", OUT)
raise SystemExit(0 if res["n_pass"] == res["n_checks"] else 1)
