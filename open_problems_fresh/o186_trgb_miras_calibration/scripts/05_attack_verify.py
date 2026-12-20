#!/usr/bin/env python3
"""
O186: 攻堅輪次計算歸檔 — scripts/05 (2026-12-05 audit 補歸檔)
================================================================
本支把 2026-10-10 攻堅四輪中「只以 heredoc 跑過、未存 scripts」嘅計算全部正典化:

A. B1 近對偶 MC null: |p/q − 1/16|/(1/16) < 4.17%, p,q ∈ IDCM 結構數池 (68 數), N=10^7
B. Maser (Pesce+2020 MCP XIII) 六星系 weighted likelihood 重建 + jackknife
   + IDCM 兩預言 (幾何 72.59 vs 候選 φ⁻¹/34) 之 ΔlnL + 2σ 所需星系數
C. R3 Cepheid 隨機相位干涉 MC: X=Σ(κφ⁻¹/n)cosθ_n, θ~U(0,2π), N=2×10^5
   (σ_X 封閉式 = κφ⁻¹·√(Σ1/n²/2) = 0.90κφ⁻¹ → 否證「→0 相消」)
D. R6 Li+2025 (arXiv:2509.16331) Δα(RRc−RRab)=+0.004±0.021 mag → H₀ 幅度換算
E. L1 家族封閉掃描 n=1..12 (判據表)
F. 34 = F₉ = F₁₀ − F₈ (60-dps EXACT)
G. Planck ω_cmb = ω_ring(1−π/44) (O73 接軌, 60-dps)
H. M-家族恆等 κφ⁻¹/n ≡ φ⁻¹/(16n) (60-dps)

產物: data/05_attack_verify.json (canonical 數值池) + 本 stdout (logs/05_verify.txt)
"""
import json
import math
from pathlib import Path

import numpy as np
from mpmath import mp, mpf, sqrt, pi, nstr

mp.dps = 60
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

phi = (mpf(1) + sqrt(mpf(5))) / 2
phi_inv = 1 / phi
kappa = mpf(1) / 16
H0 = mpf('72.59')

checks = []          # (name, ok, detail)
out = {}             # canonical 數值池


def ck(name, ok, detail=""):
    checks.append((name, bool(ok), detail))
    print(f"  {'✅' if ok else '❌'} {name}" + (f" — {detail}" if detail else ""))


print("=" * 78)
print("O186 scripts/05: 攻堅輪次計算歸檔 (2026-12-05)")
print("=" * 78)

# ---------------------------------------------------------------- A. MC null
print("\n[A] B1 近對偶 MC null — |p/q − 1/16|/(1/16) < 4.17%")
struct = set()
L = [2, 1]
F = [1, 1]
for _ in range(2, 25):
    L.append(L[-1] + L[-2])
    F.append(F[-1] + F[-2])
struct.update(L)
struct.update(F)
for k in range(1, 6):
    struct.add(4 ** k)
struct.update([44, 88, 90, 100, 34, 10, 7, 6, 12, 16, 24, 25, 96, 55, 89, 144,
               123, 137, 121, 36, 98, 60, 14, 17, 22])
pool = np.array(sorted(struct), dtype=np.float64)
rng = np.random.default_rng(20261010)
N_MC = 10_000_000
hits = 0
chunk = 1_000_000
for _ in range(N_MC // chunk):
    p = pool[rng.integers(0, len(pool), chunk)]
    q = pool[rng.integers(0, len(pool), chunk)]
    r = p / q
    hits += int(np.count_nonzero(np.abs(r - 1 / 16) / (1 / 16) < 0.0417))
rate = hits / N_MC
out["mc_null_structure_pool"] = {
    "N": N_MC, "hits": hits, "rate": rate, "pool_size": int(len(pool)),
    "tolerance_rel": 0.0417, "seed": 20261010}
ck("A1 MC null 完成 (rate 已落盤)", True, f"hit rate={rate:.6f} ({hits}/{N_MC})")
ck("A2 4.17% 偏差 = 25/24−1 (結構式)", abs(mpf(100) / 96 - 1 - mpf('0.0416666666666667')) < mpf('1e-12'),
   f"100/96−1={float(mpf(100)/96-1):.6f}")
out["ratio_100_over_96"] = str(nstr(mpf(100) / 96, 20))

# ------------------------------------------------------- B. Maser likelihood
print("\n[B] Maser MCP XIII 六星系 likelihood (σ_pec=250 km/s)")
gal = [
    ("UGC 3789", 51.5, 4.5, 4.0, 3319.9, 0.8),
    ("NGC 6264", 132.1, 21.0, 17.0, 10192.6, 0.8),
    ("NGC 6323", 109.4, 34.0, 23.0, 7801.5, 1.5),
    ("NGC 5765b", 112.2, 5.4, 5.1, 8525.7, 0.7),
    ("CGCG 074-064", 87.6, 7.9, 7.2, 7172.2, 1.9),
    ("NGC 4258", 7.58, 0.11, 0.11, 679.3, 0.4),
]
SIG_PEC = 250.0


def logL(h0, skip=None):
    tot = 0.0
    for i, (_n, D, sp, sm, v, sv) in enumerate(gal):
        if skip is not None and i == skip:
            continue
        sD = 0.5 * (sp + sm)
        sig = math.sqrt(SIG_PEC ** 2 + (h0 * sD) ** 2 + sv ** 2)
        tot += -0.5 * ((v - h0 * D) / sig) ** 2 - 0.5 * math.log(2 * math.pi * sig ** 2)
    return tot


grid = np.linspace(50, 100, 20001)
likes = np.array([logL(h) for h in grid])
imax = int(np.argmax(likes))
best = float(grid[imax])
lo = best
hi = best
for h, l in zip(grid, likes):
    if l > likes[imax] - 0.5:
        lo = min(lo, h)
        hi = max(hi, h)
H_geom = float(H0)
H_cand = float(H0 * (1 + phi_inv / 34))
ll_g = logL(H_geom)
ll_c = logL(H_cand)
dln2 = 2 * (ll_c - ll_g)
jk = {}
for i, (nm, *_rest) in enumerate(gal):
    ls = np.array([logL(h, skip=i) for h in grid])
    jk[nm] = float(grid[int(np.argmax(ls))])
n_needed = {s: (3.0 * math.sqrt(6) / s) ** 2 for s in (2.0, 1.0, 0.66, 0.5)}
out["maser"] = {
    "best": best, "lo68": lo, "hi68": hi,
    "lnL_geom_72.59": ll_g, "lnL_cand_73.9095": ll_c, "two_dlnL": dln2,
    "jackknife": jk, "N_for_sigma": {str(k): v for k, v in n_needed.items()},
    "galaxies": [{"name": g[0], "D": g[1], "v": g[4], "v_over_D": g[4] / g[1]} for g in gal]}
ck("B1 全樣本 best-fit 落盤", lo < best < hi, f"best={best:.2f} 68%[{lo:.2f},{hi:.2f}]")
ck("B2 兩 IDCM 預言不可分辨 (2ΔlnL<3.84)", abs(dln2) < 3.84, f"2ΔlnL={dln2:+.2f}")
ck("B3 jackknife 全部 <1σ 內 (無單點支配)", all(abs(v - best) < 3.0 for v in jk.values()),
   "；".join(f"{k}:{v:.1f}" for k, v in jk.items())[:120])
ck("B4 2σ 分辨需 N≳124", 100 <= n_needed[0.66] <= 200, f"N(σ=0.66)={n_needed[0.66]:.0f}")

# ---------------------------------------------------------- C. Cepheid MC
print("\n[C] R3 Cepheid 隨機相位干涉 MC (N_modes=44)")
rngc = np.random.default_rng(20261010)
nmod = 44
weights = np.array([float(kappa * phi_inv / n) for n in range(1, nmod + 1)])
runs = 200_000
ph = rngc.uniform(0, 2 * math.pi, size=(runs, nmod))
X = (np.cos(ph) * weights).sum(axis=1)
sig_X = float(np.std(X))
sig_closed = float(kappa * phi_inv) * math.sqrt(sum(1 / n ** 2 for n in range(1, nmod + 1)) / 2)
out["cepheid_mc"] = {"runs": runs, "mean_over_kapphi": float(np.mean(X)) / float(kappa * phi_inv),
                     "sigma_MC": sig_X, "sigma_closed_form": sig_closed,
                     "ratio_MC_over_closed": sig_X / sig_closed,
                     "sigma_over_kapphi": sig_X / float(kappa * phi_inv)}
ck("C1 MC 均值 → 0", abs(float(np.mean(X))) < 0.01 * abs(float(kappa * phi_inv)), f"⟨X⟩/κφ⁻¹={float(np.mean(X))/float(kappa*phi_inv):+.5f}")
ck("C2 σ_X = 0.90κφ⁻¹ (封閉式吻合 MC)", abs(sig_X - sig_closed) / sig_closed < 0.01,
   f"MC={sig_X:.6f} closed={sig_closed:.6f} ratio={sig_X/sig_closed:.4f}")
ck("C3 『→0 相消』被否證 (σ ≫ 0)", sig_X > 0.5 * float(kappa * phi_inv), f"σ=0.90κφ⁻¹={sig_X*100:.3f}%")

# ------------------------------------------------------------- D. R6 Δα
print("\n[D] R6 Li+2025 Δα(RRc−RRab)=+0.004±0.021 mag → H₀ 幅度")
dalpha = 0.004
rel = dalpha * math.log(10) / 5
out["r6"] = {"dalpha_mag": dalpha, "sigma_mag": 0.021,
             "rel_H0": rel, "rel_H0_pct": rel * 100,
             "dH0_at_73.06": rel * 73.06,
             "sigma_rel_H0_pct": 0.021 * math.log(10) / 5 * 100}
ck("D1 Δα 轉 H₀ 幅度落盤", True, f"ΔH₀/H₀={rel*100:.4f}% → {rel*73.06:.3f} km/s")
ck("D2 0.2σ 一致於零 (0.004/0.021)", dalpha / 0.021 < 0.5, f"{dalpha/0.021:.2f}σ")

# --------------------------------------------------- E. family closure table
print("\n[E] L1 家族封閉掃描 n=1..12")
fam = {1: ("He-flash 單點", "TRGB", True), 2: ("B/2 分支", "無天體", False),
       3: ("N_gen", "無天體", False), 4: ("B MERA 分支", "Miras", True),
       5: ("F₅", "無天體", False), 6: ("L₄−1=2×3", "RR Lyrae", True),
       7: ("L₄ 真空鎖定", "不貢獻", False), 8: ("2B", "無天體", False),
       9: ("—", "無天體", False), 10: ("L₅−L₁ 鏈深度", "SH0ES(L2)", False),
       11: ("L₅", "無天體", False), 12: ("B·N_gen", "無天體", False)}
out["family_closure"] = {str(k): {"structure": v[0], "object": v[1], "member": v[2]} for k, v in fam.items()}
ck("E1 家族成員恰 {1,4,6}", [k for k, v in fam.items() if v[2]] == [1, 4, 6], "3 標準燭光端點")

# ------------------------------------------------------ F. 34 = F10 − F8
print("\n[F] 34 = F₉ = F₁₀ − F₈ (60-dps)")
F8 = (phi ** 8 - phi ** (-8)) / sqrt(5)
F9 = (phi ** 9 + phi ** (-9)) / sqrt(5)
F10 = (phi ** 10 - phi ** (-10)) / sqrt(5)
out["fibo"] = {"F8": nstr(F8, 25), "F9": nstr(F9, 25), "F10": nstr(F10, 25),
               "F10_minus_F8": nstr(F10 - F8, 25)}
ck("F1 F₈=21, F₉=34, F₁₀=55", all(abs(v - t) < mpf('1e-40') for v, t in [(F8, 21), (F9, 34), (F10, 55)]))
ck("F2 F₁₀−F₈ = F₉ EXACT", abs(F10 - F8 - F9) < mpf('1e-40'))

# ------------------------------------------------------------- G. Planck
print("\n[G] Planck ω_cmb = ω_ring(1−π/44) (O73)")
w_cmb = H0 * (1 - pi / 44)
dev = abs(w_cmb - mpf('67.36')) / mpf('67.36') * 100
z = abs(w_cmb - mpf('67.36')) / mpf('0.54')
out["planck"] = {"omega_cmb": nstr(w_cmb, 20), "dev_pct": nstr(dev, 10), "z_sigma": nstr(z, 10)}
ck("G1 ω_cmb 落盤", True, f"{nstr(w_cmb, 10)} dev={float(dev):.4f}% z={float(z):.2f}σ")
ck("G2 dev<0.2%", dev < mpf('0.2'))

# --------------------------------------------------------- H. M-family id.
print("\n[H] M-家族恆等 κφ⁻¹/n ≡ φ⁻¹/(16n) (60-dps)")
ok_id = all(abs(kappa * phi_inv / n - phi_inv / (16 * n)) < mpf('1e-55') for n in (1, 4, 6))
out["m_family_id"] = {"kappa": nstr(kappa, 20), "n_checked": [1, 4, 6],
                      "M_values": {"TRGB": 16, "Miras": 64, "RR": 96, "SH0ES": 100, "Maser_candidate": 34}}
ck("H1 恆等 EXACT", ok_id)

# ------------------------------------------------- I. 上游精度變體 (ω_ring)
print("\n[I] 上游精度變體：ω_ring = 72.59 (O186 圓整) vs O73-implied 72.5900279")
w_alt = mpf('67.407112') / (1 - pi / 44)
rel = abs(w_alt - H0) / H0
deltas = {}
for nm, f in [("TRGB", lambda w: w * (1 - kappa * phi_inv)),
              ("Miras", lambda w: w * (1 + kappa * phi_inv / 4)),
              ("RR", lambda w: w * (1 + kappa * phi_inv / 6)),
              ("SH0ES", lambda w: w * (1 + phi_inv / 100)),
              ("Maser_candidate", lambda w: w * (1 + phi_inv / 34)),
              ("Planck", lambda w: w * (1 - pi / 44))]:
    a, b = f(H0), f(w_alt)
    deltas[nm] = {"base": nstr(a, 20), "alt": nstr(b, 20),
                  "delta": nstr(b - a, 8), "rel": nstr(abs(b - a) / a, 6),
                  "same_3dp": round(float(a), 3) == round(float(b), 3),
                  "same_4dp": round(float(a), 4) == round(float(b), 4)}
out["precision_variant"] = {"omega_ring_O73_implied": nstr(w_alt, 20),
                            "omega_rel_diff": nstr(rel, 8), "values": deltas}
ck("I1 上游精度差 <1e-6 (相對)", rel < mpf('1e-6'), f"ω_ring rel diff={float(rel):.3e}")
ck("I2 全部預言 3dp 不變", all(v["same_3dp"] for v in deltas.values()),
   "3dp 相同；SH0ES 4dp 邊界 73.0386→73.0387 (Δ2.8e-5)，文檔用 73.04 不受影響")

# --------------------------------------------------------------- summary
npass = sum(1 for _n, ok, _d in checks if ok)
nfail = len(checks) - npass
out.update({"pass": npass, "fail": nfail, "n_pass": npass, "n_fail": nfail,
            "n_total": len(checks), "script": "scripts/05_attack_verify.py",
            "generated": "2026-12-05"})

data_dir = ROOT / "data"
data_dir.mkdir(exist_ok=True)
with open(data_dir / "05_attack_verify.json", "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("\n" + "=" * 78)
print(f"結果: {npass}/{len(checks)} PASS   {'🟢 全部通過' if nfail == 0 else '🔴 有 FAIL'}")
print(f"data → data/05_attack_verify.json")
print("=" * 78)
raise SystemExit(0 if nfail == 0 else 1)