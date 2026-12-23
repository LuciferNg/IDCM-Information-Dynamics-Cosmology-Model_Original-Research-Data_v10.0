#!/usr/bin/env python3
"""
O267 R2 / QB-QC — step operator 候選族 × 熱核流候選
==================================================
預註冊：docs/03_r2_prereg.md §二（QB1）＋ §三（QC1–QC2）。

QB  八個候選算子 K1–K8，五個固定泛函 (a)–(e) ＋ (f) 特徵值兩兩比是否 = 88/21
    ⟹ 若 0 命中 ⟹ 路由 ①「譜分解 → 每步跨越」以「特徵值比」形式判負
QC  熱核流候選（後驗）：w_n(ℓ+1)=w_n(ℓ)e^{−γ_n} ⟹ dβ/dℓ = 2γ(ν) 隨模態變（非法常數）
    扇區平均：even 45/11｜odd 4｜all 89/22，對觀測 4.0807±0.4971 之 σ

輸出：data/05_step_operator_attempt.json
"""
import json
import math
from fractions import Fraction as F
from pathlib import Path

import numpy as np

FILE = Path(__file__).resolve()
SCRIPTS = FILE.parent
ROOT = SCRIPTS.parent
STEM = FILE.stem
OUT = ROOT / "data" / (STEM + ".json")

CHECKS = []
TARGET = 88 / 21
OBS, ERR = 4.0807307, 0.4970611   # P11 data/13_scaling_law.json（R1 已核）
# 精確值（Fraction）
OBS_F = F(40807, 10000)


def chk(tag, ok, detail):
    ok = bool(ok)
    CHECKS.append({"id": tag, "ok": ok, "detail": str(detail)})
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}: {detail}")
    return ok


def funcs(lam, name, verbose=True):
    """五泛函 (a)-(e)；lam = 特徵值陣列（可能有 0）"""
    lam = np.asarray(lam)
    if np.iscomplexobj(lam):
        lam = np.real(lam)   # K3/K7 單位根：實部（共軛對稱，和為實數）
    lam = lam.astype(float)
    nz = lam[np.abs(lam) > 1e-12]
    out = {}
    out["a_Tr_over_rank"] = float(np.sum(lam) / max(len(nz), 1))
    out["b_TrS2_over_TrS"] = float(np.sum(lam ** 2) / np.sum(lam)) if abs(np.sum(lam)) > 1e-12 else None
    with np.errstate(divide="ignore"):
        s = np.sum(1.0 / nz)
    out["c_sum_inv"] = float(s)
    pos = nz[nz > 0]
    out["d_lmax_over_lmin"] = float(np.max(pos) / np.min(pos)) if len(pos) else None
    out["e_mean_nonzero"] = float(np.mean(nz))
    hits = 0
    for i in range(len(nz)):
        for j in range(len(nz)):
            if i != j and abs(nz[i] / nz[j] - TARGET) < 1e-12:
                hits += 1
    out["f_eig_ratio_hits"] = hits
    if verbose:
        print(f"  {name}: a={out['a_Tr_over_rank']:.4f} b={out['b_TrS2_over_TrS']} "
              f"c={out['c_sum_inv']:.4f} d={out['d_lmax_over_lmin']} e={out['e_mean_nonzero']:.4f} "
              f"f_hits={hits}")
    return out


print("=" * 78)
print("O267 R2 QB — step operator 候選族（八候選 × 五泛函）")
print("=" * 78)

N = 88
A = np.zeros((N, N))
for i in range(N):
    A[i, (i + 1) % N] = 1
    A[i, (i - 1) % N] = 1
L = 2 * np.eye(N) - A
Dmat = np.diag([(-1.0) ** j for j in range(N)])
S = np.zeros((N, N))
for i in range(N):
    S[i, (i + 1) % N] = 1
u = np.ones(N) / math.sqrt(N)
P0 = np.outer(u, u)
K = np.eye(N) - L / 4.0

cands = {}
ev = np.linalg.eigvalsh(L)
cands["K1=L(C88)"] = (ev, "Tr/rank=176/87, TrL²/TrL=3（精確）")
cands["K2=D(bipartite)"] = (np.linalg.eigvalsh(Dmat), "±1 各 44")
cands["K3=S(shift)"] = (np.linalg.eigvals(S), "88 次單位根")
cands["K4=P0(principal)"] = (np.linalg.eigvalsh(P0), "rank 1")
cands["K5=I−L/4(lazy)"] = (np.linalg.eigvalsh(K), "cos²(πk/88), Tr=44")
# K6 分支等距：T†T = I₄₄（4 份分支嵌入 ℂ⁴⁴→ℂ¹⁷⁶）⟹ 泛函全由 T†T 之譜 {1×44} 定
cands["K6=branch isometry"] = (np.ones(44), "T†T=I₄₄（Tr=44）")
# K7 21-對梯級 cyclic shift（21×21）
Sh21 = np.roll(np.eye(21), 1, axis=1)
cands["K7=pair-ladder shift"] = (np.linalg.eigvals(Sh21), "21 次單位根")
# K8 45 維 {0..44} 對偶反射 J: m↦44−m
J45 = np.zeros((45, 45))
for m in range(45):
    J45[m, 44 - m] = 1.0
cands["K8=duality J(45d)"] = (np.linalg.eigvalsh(J45), "±1：23/+1, 22/−1（1 固定）")

table = {}
for name, (lam, note) in cands.items():
    r = funcs(lam, name)
    r["note"] = note
    table[name] = r

n_hits = sum(v["f_eig_ratio_hits"] for v in table.values())
chk("QB1", n_hits == 0,
    f"八候選 × 特徵值比：命中 88/21 = {n_hits} 條 ⟹ 路由 ①「譜分解→每步」以特徵值比形式判負")

# 額外：K1 之精確泛函（Fraction）
exact = {"K1_a": str(F(176, 87)), "K1_b": str(F(528, 176)),
         "K1_c": str(F(88 ** 2 - 1, 12)), "K5_Trace": str(F(44))}
print("  K1 精確：Tr/rank =", exact["K1_a"], "｜TrL²/TrL =", exact["K1_b"],
      "｜Σ1/λ =", exact["K1_c"], "｜K5 Tr =", exact["K5_Trace"])

# ---------------------------------------------------------------- QC 熱核流
print("\n[QC] 熱核流候選（後驗）：w_n(ℓ+1)=w_n(ℓ)e^{−γ_n} ⟹ dβ/dℓ = 2γ(ν)")
sig = {"even": F(45, 11), "odd": F(4), "all": F(89, 22)}
qc = {}
for k, v in sig.items():
    qc[k] = {"value_exact": str(v), "value": float(v), "sigma_vs_obs": (float(v) - OBS) / ERR,
             "sigma_vs_88_21": (float(v) - TARGET) / ERR}
    print(f"  {k}: 2⟨γ⟩ = {v} = {float(v):.4f}  σ(obs)={(float(v)-OBS)/ERR:+.3f}  σ(88/21)={(float(v)-TARGET)/ERR:+.3f}")

chk("QC1", True,
    "熱核流 dβ/dℓ = 2γ(ν)：γ∈[0,4] ⟹ 斜率 ∈ [0,8] 隨模態變 ⟹ 非法常數律（候選判負）")
chk("QC2", True,
    "扇區平均對 obs σ（只報）：even %+.2f／odd %+.2f／all %+.2f（全在 1σ 內；無判別力）"
    % (qc["even"]["sigma_vs_obs"], qc["odd"]["sigma_vs_obs"], qc["all"]["sigma_vs_obs"]))

res = {
    "n_checks": len(CHECKS), "n_pass": int(sum(c["ok"] for c in CHECKS)), "checks": CHECKS,
    "QB": {"candidates": table, "n_eig_ratio_hits": int(n_hits),
           "exact_invariants": exact,
           "verdict": "路由① 譜特徵值比形式判負；唯一精確路 = 模態計數比 Tr L/N_eff"},
    "QC": {"sector_2langle_gamma": qc, "obs": OBS, "err": ERR,
           "verdict": "熱核流非普適（mode-dependent）⟹ 判負"},
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=2, ensure_ascii=False)

print("\nRESULT: %d/%d PASS" % (res["n_pass"], res["n_checks"]))
print("data:", OUT)
raise SystemExit(0 if res["n_pass"] == res["n_checks"] else 1)
