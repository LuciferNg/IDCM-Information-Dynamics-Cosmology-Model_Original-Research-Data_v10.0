#!/usr/bin/env python3
"""
O10 81: ℓ_D 可測性鑑定（R2 殘留攻堅）  2026-12-26
====================================================
問題：ℓ_D = 9055 係 2 參數 fit（slope ＋ intercept）落 4 個峰 → 結構化係問錯問題抑或真有約束？

做四件事（全部由 planck_tt.txt 之 binned D_ℓ ± σ 重算，唔用文檔現成數字）：
  A. σ(A_m) —— 比率誤差傳播（分子分母各自有誤差）
  B. χ²(ℓ_D) 1 參數掃描（全部結構常數鎖死：3ε、33/34、Fibonacci 階梯）
       → ℓ_D 最佳值 ＋ Δχ²=1 之 1σ 區間
  C. 2 參數變體（整體因子 f 放自由）→ profile ℓ_D（揭示 slope／intercept 簡併）
  D. 阻尼形式鑑別：exp[−(ℓ/ℓ_D)^p]，p ∈ {1, 3/2, 2}，各 1 參數 → χ²_min 比較

判準：若 σ(ℓ_D) > 候選間距 ⟹ 結構化不可判（非本 O 可閉）；若 σ 夠窄 ⟹ 列候選排除表。
跑法：cd open_problems_fresh/o10_peak_amplitudes && /usr/bin/python3 scripts/81_lD_identification.py
"""
import os as _os
_IDCM_REPO = _os.path.dirname(_os.path.abspath(__file__))
while not (_os.path.isdir(_os.path.join(_IDCM_REPO, 'open_problems_fresh'))
           and _os.path.isdir(_os.path.join(_IDCM_REPO, 'main_problems'))):
    _up = _os.path.dirname(_IDCM_REPO)
    if _up == _IDCM_REPO:
        break
    _IDCM_REPO = _up
# ─────────────────────────────────────────────────────────────────────────────
import os, math, json
from fractions import Fraction

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DD = os.path.join(HERE, "data")
PLANCK_TXT = _IDCM_REPO + "/open_problems_fresh/o9_high_ell_peaks/data/planck_tt.txt"

phi = (1 + 5 ** 0.5) / 2
eps = phi ** -1 / 4
M = 33
CH = []
def chk(name, ok, detail=""):
    CH.append({"name": name, "ok": bool(ok), "detail": detail})
    print(f"  {'✅' if ok else '❌'} {name}" + (f" — {detail}" if detail else ""))
    return bool(ok)

# ── 數據 ────────────────────────────────────────────────────────────────────
rows = []
for line in open(PLANCK_TXT):
    p = line.split()
    if len(p) >= 3:
        try:
            rows.append((int(float(p[0])), float(p[1]), float(p[2])))
        except ValueError:
            pass
C = {r[0]: r[1] for r in rows}
E = {r[0]: r[2] for r in rows}
ell_all = sorted(C)

def at(target, tol=30):
    b = min(ell_all, key=lambda l: abs(l - target))
    return b if abs(b - target) <= tol else None

PEAKS = [(1, 221, Fraction(1, 1)), (2, 527, Fraction(1, 1)), (3, 815, Fraction(1, 1)),
         (5, 1121, Fraction(1, 2)), (7, 1409, Fraction(1, 3))]
# 對齊：m=1→ℓ=221（基準 A₁=1）、m=2→527、m=3→815、m=5→1121、m=7→1409；
#      Π（Fibonacci 階梯）= 1, 1, 1, 1/2, 1/3（見 05_prime_peaks_closure §1.4）。

base = at(221)
D1, S1 = C[base] * base * (base + 1) / (2 * math.pi), E[base] * base * (base + 1) / (2 * math.pi)

print("=" * 78)
print("A. 比率 A_m 與其誤差（Planck binned；☞ 全部由檔案重算）")
print("=" * 78)
print(f"  基準 ℓ={base}: D₁ = {D1:.2f} ± {S1:.2f} μK²")
data = []   # (m, ℓ, Π, A_obs, σ_A)
for m, lt, Pi in PEAKS[1:]:
    l = at(lt)
    Dl, Sl = C[l] * l * (l + 1) / (2 * math.pi), E[l] * l * (l + 1) / (2 * math.pi)
    A = Dl / D1
    sA = A * math.sqrt((Sl / Dl) ** 2 + (S1 / D1) ** 2)
    data.append((m, l, float(Pi), A, sA))
    print(f"  m={m} ℓ={l}: D={Dl:.2f} ± {Sl:.2f}  A={A:.5f} ± {sA:.5f}  (相對誤差 {sA/A*100:.3f}%)  Π={Pi}")

SOL = 3 * eps * (M / (M + 1))     # 結構前因子

# ── B. 1 參數 χ² 掃描 ───────────────────────────────────────────────────────
print()
print("=" * 78)
print("B. χ²(ℓ_D)：1 參數（3ε、33/34、Fibonacci 階梯 全部鎖死）")
print("=" * 78)
def chi2_1p(lD, p=1.5):
    s = 0.0
    for m, l, Pi, A, sA in data:
        mu = SOL * Pi * math.exp(-(l / lD) ** p)
        s += ((A - mu) / sA) ** 2
    return s

grid = [i * 25 for i in range(120, 1600)]      # 3000 … 40000
best = min(grid, key=chi2_1p)
lo, hi = None, None
c_best = chi2_1p(best)
for v in grid:
    if chi2_1p(v) - c_best <= 1.0:
        lo = v if lo is None else min(lo, v)
        hi = v if hi is None else max(hi, v)
print(f"  ℓ_D 最佳 = {best}   χ²_min = {c_best:.3f}  (dof = 4−1 = 3)")
print(f"  1σ 區間 (Δχ²≤1) = [{lo}, {hi}]")
print(f"  χ²(9055) = {chi2_1p(9055):.3f}   χ²(8976 = 88×34×3) = {chi2_1p(8976):.3f}   χ²(9147) = {chi2_1p(9147):.3f}")
OUT_B = {"lD_best": best, "chi2_min": c_best, "sigma_lo": lo, "sigma_hi": hi,
         "chi2_9055": chi2_1p(9055), "chi2_8976": chi2_1p(8976), "chi2_9147": chi2_1p(9147)}
chk("B1 χ²_min/dof 合理（<2，模型唔差）", c_best / 3 < 2.0, f"χ²_min={c_best:.3f} / dof 3")
chk("B2 1σ 區間寬度 ≫ 候選間距（9055 vs 8976 = 79）",
    (hi - lo) > 2 * abs(9055 - 8976), f"寬度 {hi-lo} vs 候選距 79")

# ── C. 2 參數（整體因子 f 自由）─────────────────────────────────────────────
print()
print("=" * 78)
print("C. 2 參數 profile：整體因子 f 自由（= 舊 2 參數 fit 之 intercept 自由度）")
print("=" * 78)
def chi2_2p(lD, p=1.5):
    # μ = f·Π·exp[...]；f 之最佳值 = Σ(w μ0 A)/Σ(w μ0²)
    num = den = 0.0
    for m, l, Pi, A, sA in data:
        g = Pi * math.exp(-(l / lD) ** p)
        w = 1 / sA ** 2
        num += w * g * A
        den += w * g * g
    f = num / den
    s = 0.0
    for m, l, Pi, A, sA in data:
        mu = f * Pi * math.exp(-(l / lD) ** p)
        s += ((A - mu) / sA) ** 2
    return s, f

best2, f2 = None, None
for v in grid:
    c, f = chi2_2p(v)
    if best2 is None or c < best2[1]:
        best2 = (v, c)
        f2 = f
lo2 = hi2 = None
for v in grid:
    if chi2_2p(v)[0] - best2[1] <= 1.0:
        lo2 = v if lo2 is None else min(lo2, v)
        hi2 = v if hi2 is None else max(hi2, v)
print(f"  ℓ_D 最佳 = {best2[0]}   χ²_min = {best2[1]:.3f} (dof 2)   最佳 f = {f2:.5f}")
print(f"  f 之結構值 3ε×33/34 = {SOL:.5f}（差 {(f2/SOL-1)*100:+.3f}%）")
print(f"  1σ 區間 (Δχ²≤1) = [{lo2}, {hi2}]")
OUT_C = {"lD_best": best2[0], "chi2_min": best2[1], "f_best": f2,
         "f_structural": SOL, "sigma_lo": lo2, "sigma_hi": hi2}
chk("C1 放自由 1 個整體因子後，ℓ_D 之 1σ 區間崩塌式變寬（簡併實證）",
    (hi2 - lo2) > (hi - lo), f"{lo2}–{hi2} vs 1 參數 {lo}–{hi}")
chk("C2 2 參數最佳 f 與結構值 3ε×33/34 一致（<1%）", abs(f2 / SOL - 1) < 0.01,
    f"f={f2:.5f} vs {SOL:.5f}")

# ── C2. 正確誤差模型：共同歸一化 = nuisance（吸收 D₁ 誤差），逐峰獨立誤差 = D_m only ──
print()
print("=" * 78)
print("C2. 正確誤差模型（共同歸一化 N 自由 ＋ 逐峰獨立誤差，唔含 D₁ 之共同項）")
print("=" * 78)
data2 = []
for m, l, Pi, A, sA in data:
    Dl = C[l] * l * (l + 1) / (2 * math.pi)
    Sl = E[l] * l * (l + 1) / (2 * math.pi)
    s_indep = A * (Sl / Dl)          # 只留逐峰獨立部分（共同 D₁ 誤差 → 由 N 吸收）
    data2.append((m, l, Pi, A, s_indep))
    print(f"  m={m} ℓ={l}: A={A:.5f} ± {s_indep:.5f}（獨立部分 {s_indep/A*100:.2f}%；共同項 2.84% 已入 N）")

def chi2_shape(lD, p=1.5):
    num = den = 0.0
    for m, l, Pi, A, s in data2:
        g = Pi * math.exp(-(l / lD) ** p)
        w = 1 / s ** 2
        num += w * g * A
        den += w * g * g
    N = num / den
    c = sum(((A - N * Pi * math.exp(-(l / lD) ** p)) / s) ** 2 for m, l, Pi, A, s in data2)
    return c, N

best_s = None
for v in grid:
    c, N = chi2_shape(v)
    if best_s is None or c < best_s[1][0]:
        best_s = (v, (c, N))
lo_s = hi_s = None
for v in grid:
    if chi2_shape(v)[0] - best_s[1][0] <= 1.0:
        lo_s = v if lo_s is None else min(lo_s, v)
        hi_s = v if hi_s is None else max(hi_s, v)
print(f"  ℓ_D 最佳 = {best_s[0]}   χ²_min = {best_s[1][0]:.3f} (dof 2)   N = {best_s[1][1]:.5f}")
print(f"  N vs 結構前因子 3ε×33/34 = {SOL:.5f}（差 {(best_s[1][1]/SOL-1)*100:+.3f}%）")
print(f"  1σ 區間 (Δχ²≤1) = [{lo_s}, {hi_s}]  ⟹ 寬度 {hi_s - lo_s}")
OUT_C2 = {"lD_best": best_s[0], "chi2_min": best_s[1][0], "N_best": best_s[1][1],
          "sigma_lo": lo_s, "sigma_hi": hi_s, "width": hi_s - lo_s}
chk("C2a 形狀（4 峰）單獨約束 ℓ_D：1σ 區間仍 ≫ 候選間距",
    (hi_s - lo_s) > 2 * abs(9055 - 8976), f"[{lo_s}, {hi_s}] 寬度 {hi_s-lo_s} vs 候選距 79")

# ── F. 需要幾多精度才可分辨候選（Fisher 型閉式）────────────────────────────
print()
print("=" * 78)
print("F. 要分辨兩個 ℓ_D 值，逐峰相對精度需達幾多（Δχ²=1 閉式）")
print("=" * 78)
def mu_vec(lD, N=None):
    if N is None:
        N = SOL
    return [N * float(Pi) * math.exp(-(l / lD) ** 1.5) for m, l, Pi, A, s in data2]

def r_req(a, b):
    ma, mb = mu_vec(a, best_s[1][1]), mu_vec(b, best_s[1][1])
    return math.sqrt(sum(((x - y) / A) ** 2 for (x, y), (m, l, Pi, A, s) in zip(zip(ma, mb), data2)))

PAIRS = [(9055, 8976), (9055, 9147), (9055, 7225), (9055, 12550), (9055, 5850), (9055, 15000)]
OUT_F = {}
for a, b in PAIRS:
    r = r_req(a, b)
    OUT_F[f"{a}_vs_{b}"] = r
    print(f"  {a} vs {b}: 需要逐峰相對精度 r ≤ {r*100:.4f}%（現時獨立部分 1.4–1.9%）")
cur = max(s / A for m, l, Pi, A, s in data2)
chk("F1 分辨 9055 vs 8976（候選間距 79）所需精度 ≪ 現有精度（差 >10×）",
    r_req(9055, 8976) < cur / 10,
    f"r_req={r_req(9055,8976)*100:.4f}% vs 現有 {cur*100:.2f}%")

# ── D. 阻尼形式鑑別 ─────────────────────────────────────────────────────────
print()
print("=" * 78)
print("D. 阻尼形式：exp[−(ℓ/ℓ_D)^p]，p ∈ {1, 3/2, 2}（各 1 參數，其餘鎖死）")
print("=" * 78)
OUT_D = {}
for p in (1.0, 1.5, 2.0):
    bp = min(grid, key=lambda v: chi2_1p(v, p))
    OUT_D[str(p)] = {"lD_best": bp, "chi2_min": chi2_1p(bp, p)}
    print(f"  p={p}: ℓ_D 最佳 = {bp}   χ²_min = {chi2_1p(bp,p):.3f}")
b15 = OUT_D["1.5"]["chi2_min"]
chk("D1 p=3/2 係三者中最佳（或並列）",
    OUT_D["1.5"]["chi2_min"] <= min(OUT_D["1.0"]["chi2_min"], OUT_D["2.0"]["chi2_min"]) + 1e-9,
    str({k: round(v["chi2_min"], 2) for k, v in OUT_D.items()}))
chk("D2 三種形式之 χ² 差 < 1（形式本身唔可鑑別）",
    max(v["chi2_min"] for v in OUT_D.values()) - b15 < 1.0,
    f"max−min = {max(v['chi2_min'] for v in OUT_D.values()) - b15:.3f}")

# ── 候選排除表 ──────────────────────────────────────────────────────────────
print()
print("=" * 78)
print("E. 候選排除表（對照 1σ 區間）")
print("=" * 78)
CANDS = {
    "9055（原 fit）": 9055, "8976 = 88×34×3": 88 * 34 * 3, "9147（無 33/34 fit）": 9147,
    "2992×3 = 88×34×3": 2992 * 3, "44²×φ³": 44 ** 2 * phi ** 3, "90×F₁₅": 90 * 610,
    "33²×φ⁴": 33 ** 2 * phi ** 4, "88×φ⁴×4": 88 * phi ** 4 * 4,
}
excl = {}
for k, v in CANDS.items():
    inside = (lo is not None and lo <= v <= hi)
    excl[k] = {"value": v, "inside_1sigma": inside, "chi2": chi2_1p(v)}
    print(f"  {k:26s} = {v:9.2f}   χ²={chi2_1p(v):8.3f}   {'IN 1σ' if inside else '排除 (>1σ)'}")
OUT_E = excl

# ── 總結判定 ────────────────────────────────────────────────────────────────
verdict = ("ℓ_D 不可判：1σ 區間寬度 ≫ 任何候選間距 ⟹ ℓ_D 之結構化唔可以由現有 4 峰決定"
           if (hi - lo) > 2 * abs(9055 - 8976) else
           "ℓ_D 有約束：1σ 區間可分辨候選")
print()
print("=" * 78)
print("判定：" + verdict)
print("=" * 78)

npass = sum(1 for c in CH if c["ok"])
print(f"\n總結: {npass}/{len(CH)} PASS")
for c in CH:
    if not c["ok"]:
        print(f"  ❌ {c['name']} — {c['detail']}")

OUT = {"date": "2026-12-26", "data_SNR": [{"m": m, "ell": l, "Pi": Pi, "A": A, "sigma_A": sA}
                                          for m, l, Pi, A, sA in data],
       "D1": D1, "S1": S1, "SOL": SOL, "B_1param": OUT_B, "C_2param": OUT_C,
       "D_forms": OUT_D, "E_candidates": OUT_E, "verdict": verdict,
       "checks": CH, "n_pass": npass, "n_total": len(CH)}
os.makedirs(DD, exist_ok=True)
with open(os.path.join(DD, "81_lD_identification.json"), "w") as f:
    json.dump(OUT, f, indent=2, ensure_ascii=False)
print("已儲存: data/81_lD_identification.json")
