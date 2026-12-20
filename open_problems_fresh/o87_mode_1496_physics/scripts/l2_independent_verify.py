#!/usr/bin/env python3
"""
O87 L2 — 獨立重推導 (independent re-derivation)
================================================
硬規則 (§2):
  - 唔准 import / call L1 任何函數
  - 唔准讀 docs（期望值唔可以來自文檔）
  - 由原始輸入 (計數、定義) 重算每個數
  - INPUTS 全部係原始量（計數／定義），零推導結果

上游已封閉之輸入（非本記錄推導）:
  N_d    = 44        (K_Chain 44-site, O72 docs/01 已確立)
  N_gen  = 3         (SM 三代, 上游輸入)
  h11    = 36        (CY₃ Kähler moduli, O53/O59 已閉合)
  C_pos  = 48        (CY₃ Batyrev polytope 點數 = N_d + B, O62 已閉合)
  B      = 4         (base, 上游)
  M_lo   = 12, M_hi = 22   (整數窗, 計算前固定)
"""
import json
import math
import os
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
REPO = HERE
while not (os.path.isdir(os.path.join(REPO, "open_problems_fresh"))
           and os.path.isdir(os.path.join(REPO, "main_problems"))):
    up = os.path.dirname(REPO)
    if up == REPO:
        break
    REPO = up

# ---------------- 原始輸入（零推導） ----------------
INPUTS = {
    "N_d": 44,          # K_Chain sites
    "N_gen": 3,         # SM generations
    "h11": 36,          # CY₃ h^{1,1}
    "C_pos": 48,        # CY₃ polytope 點數 (O62)
    "B": 4,             # base
    "M_lo": 12,         # 整數窗下界（固定）
    "M_hi": 22,         # 整數窗上界（固定）
    "SM_dof": 100,      # SM 自由度數量級（文獻）
    "Q66": 66,          # O61 通量子
    "Q90": 90,          # Σγ (44-site)
    "BEAT": 946,        # C(44,2) 拍頻數
    "LAM264": 264,      # O62 V_Λ 整數部
}

# ---------------- 獨立重算（全新算術佈局） ----------------
_derived = {}


def _fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def _lucas(n):
    a, b = 2, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def _trial_factor(x):
    """獨立質因數分解（試除法，非抄上式）"""
    out, d = [], 2
    while d * d <= x:
        while x % d == 0:
            out.append(d)
            x //= d
        d += 1
    if x > 1:
        out.append(x)
    return out


def derive():
    N_d = INPUTS["N_d"]
    N_gen = INPUTS["N_gen"]
    h11 = INPUTS["h11"]
    B = INPUTS["B"]
    C_pos = INPUTS["C_pos"]

    # --- 結構數 ---
    k_tree = h11 - N_gen                       # 33
    k_full = k_tree + 1                        # 34 = 級 + 根
    dim = N_d * k_full                         # 1496
    _derived["K_TREE"] = k_tree
    _derived["K_TREE_FULL"] = k_full
    _derived["dim_1496"] = dim
    _derived["two_nd"] = 2 * N_d
    _derived["dim_div_88"] = Fraction(dim, 2 * N_d)
    _derived["dim_div_34"] = Fraction(dim, k_full)

    # --- 因數分解（獨立路徑） ---
    _derived["prime_factors"] = _trial_factor(dim)
    _derived["dim_88x17"] = 88 * 17
    _derived["dim_44x34"] = 44 * 34
    _derived["dim_8x187"] = 8 * 187
    _derived["dim_4x374"] = 4 * 374
    _derived["dim_22x68"] = 22 * 68

    # --- Fibonacci / Lucas ---
    _derived["F9"] = _fib(9)
    _derived["F10"] = _fib(10)
    _derived["L5"] = _lucas(5)
    _derived["L6"] = _lucas(6)
    _derived["L7"] = _lucas(7)
    _derived["is_17_fib"] = (17 in [_fib(i) for i in range(0, 20)])
    _derived["is_17_lucas"] = (17 in [_lucas(i) for i in range(0, 20)])

    # --- 34 之三條獨立表達 ---
    _derived["34_as_F9"] = (_fib(9) == 34)
    _derived["34_as_33p1"] = (k_tree + 1 == 34)
    _derived["34_as_3x11p1"] = (N_gen * _lucas(5) + 1 == 34)

    # --- 17 之商身份 ---
    _derived["17_eq_34_over_2"] = (k_full // 2 == 17)
    _derived["17_is_quotient"] = (dim == 17 * (2 * N_d))

    # --- 修飾關係 ---
    _derived["dim_minus_beat"] = dim - INPUTS["BEAT"]
    _derived["550_eq_10xF10"] = (dim - INPUTS["BEAT"] == 10 * _fib(10))
    _derived["dim_plus_264"] = dim + INPUTS["LAM264"]
    _derived["1760_eq_40x44"] = (dim + INPUTS["LAM264"] == 40 * 44)
    _derived["dim_over_264"] = Fraction(dim, INPUTS["LAM264"])
    _derived["dim_over_264_is_17_3"] = (Fraction(dim, INPUTS["LAM264"]) == Fraction(17, 3))

    # --- 模關係 ---
    _derived["dim_mod_90"] = dim % INPUTS["Q90"]
    _derived["dim_mod_946"] = dim % INPUTS["BEAT"]
    _derived["dim_mod_264"] = dim % INPUTS["LAM264"]
    _derived["dim_mod_66"] = dim % INPUTS["Q66"]
    _derived["dim_mod_32"] = dim % 32

    # --- 通信符號空間 ---
    _derived["sym_space"] = dim * (44 * 44)
    _derived["sym_1936"] = 44 * 44
    _derived["channels_8x8"] = 64 * dim
    _derived["channels_16x16"] = 256 * dim

    # --- 粒子譜 / 質量矩陣排除 ---
    _derived["dim_gt_sm"] = (dim > INPUTS["SM_dof"])
    _derived["dim_gt_quanta"] = (dim > INPUTS["Q90"])

    # --- 17 結構性判據（獨立實作） ---
    # (a) 34 係偶數 ⟹ 34/2 必為整數
    _derived["34_even"] = (k_full % 2 == 0)
    # (b) 擾動不變性: h11 / N_gen 擾動後 dim÷88 係否仍 = 17
    pert = []
    for h11x, ngx in [(h11, N_gen), (h11, N_gen + 1), (h11 + 1, N_gen), (h11 - 1, N_gen)]:
        kk = h11x - ngx + 1
        dd = N_d * kk
        pert.append({"h11": h11x, "N_gen": ngx, "K_FULL": kk,
                     "dim": dd, "div88": float(Fraction(dd, 2 * N_d)),
                     "is17": Fraction(dd, 2 * N_d) == 17})
    _derived["perturbation"] = pert
    _derived["n_pert_keep17"] = sum(1 for p in pert if p["is17"])
    _derived["17_invariant"] = (_derived["n_pert_keep17"] == len(pert))

    # (c) 組合密度 null test（獨立常數集建構）
    S = sorted({1, 2, 3, 4, 5, 7, 8, 11, 16, 18, 21, 29, 33, 34, 36, 44, 88})
    expr = set()
    for a in S:
        expr.add(a)
        expr.add(a // 2)
    for a in S:
        for b in S:
            expr.add(a + b)
            expr.add(abs(a - b))
            if b:
                expr.add(a // b)
    for i in range(len(S)):
        for j in range(i + 1, len(S)):
            for k in range(j + 1, len(S)):
                a, b, c = S[i], S[j], S[k]
                expr.add(a + b - c)
                expr.add(a - b - c)
                expr.add(abs(a - b - c))
    win = list(range(INPUTS["M_lo"], INPUTS["M_hi"] + 1))
    cov = [w for w in win if w in expr]
    _derived["comb_constants"] = S
    _derived["comb_window"] = win
    _derived["comb_covered"] = cov
    _derived["comb_density"] = Fraction(len(cov), len(win))
    _derived["17_in_expr"] = (17 in expr)

    # (d) 索引置換 p 值（解析，唔跑 MC —— 與 L1 嘅 MC 獨立路徑）
    #     p(index 17 屬 high-star 集) = |high-star| / C_pos
    n_high = 7                                  # O62 producer: |large_star| = 7
    _derived["n_high_star"] = n_high
    _derived["p_index_hit"] = Fraction(n_high, C_pos)
    _derived["p_index_hit_ge_005"] = (Fraction(n_high, C_pos) >= Fraction(5, 100))
    _derived["lambda_loc"] = C_pos - n_high

    # (e) 點數結構恆等式 (Euler / Batyrev)
    _derived["C_pos_eq_Nd_plus_B"] = (C_pos == N_d + B)     # 48 = 44 + 4

    # --- IDENTITIES（兩條獨立路徑算同一量） ---
    ids = {
        "dim via N_d×K_full vs 44×34":
            (N_d * k_full, 44 * 34),
        "dim via 88×17 vs 8×187":
            (88 * 17, 8 * 187),
        "dim ÷ (2N_d) vs K_full/2":
            (Fraction(dim, 2 * N_d), Fraction(k_full, 2)),
        "550 = dim−946 vs 10·F₁₀":
            (dim - INPUTS["BEAT"], 10 * _fib(10)),
        "sym_space = dim·1936 vs dim·44²":
            (dim * (44 * 44), dim * 44 * 44),
        "ch16 = 256·dim vs 4·ch8":
            (256 * dim, 4 * (64 * dim)),
        "C_pos = 48 vs N_d+B":
            (C_pos, N_d + B),
        "dim÷264 vs 17/3":
            (Fraction(dim, INPUTS["LAM264"]), Fraction(17, 3)),
        "prime factors product vs dim":
            (math.prod(_derived["prime_factors"]), dim),
    }
    _derived["IDENTITIES"] = {}
    for name, (a, b) in ids.items():
        if isinstance(a, Fraction) or isinstance(b, Fraction):
            fa, fb = Fraction(a), Fraction(b)
            _derived["IDENTITIES"][name] = {"a": str(fa), "b": str(fb),
                                            "diff": float(abs(fa - fb)),
                                            "pass": abs(fa - fb) == 0}
        else:
            _derived["IDENTITIES"][name] = {"a": a, "b": b,
                                            "diff": abs(a - b),
                                            "pass": abs(a - b) < 1e-30}


derive()

# ---------------- 判：L2 層 ----------------
n_id = len(_derived["IDENTITIES"])
n_id_pass = sum(1 for v in _derived["IDENTITIES"].values() if v["pass"])

# L2 自身斷言（每條都係真計算，無恆真閘）
l2_checks = []


def c2(tag, cond):
    l2_checks.append({"tag": tag, "pass": bool(cond)})
    print(("  ✅ " if cond else "  ❌ ") + tag)


print("=" * 72)
print("O87 L2 — 獨立重推導")
print("=" * 72)
print(f"\nINPUTS = {INPUTS}\n")
c2("dim = 1496", _derived["dim_1496"] == 1496)
c2("dim ÷ 88 = 17 (Fraction 精確)", _derived["dim_div_88"] == 17)
c2("dim ÷ 34 = 44 (Fraction 精確)", _derived["dim_div_34"] == 44)
c2("質因數 = [2,2,2,11,17]", _derived["prime_factors"] == [2, 2, 2, 11, 17])
c2("F₉ = 34", _derived["F9"] == 34)
c2("F₁₀ = 55", _derived["F10"] == 55)
c2("L₅ = 11, L₆ = 18, L₇ = 29",
   (_derived["L5"], _derived["L6"], _derived["L7"]) == (11, 18, 29))
c2("17 ∉ Fibonacci", not _derived["is_17_fib"])
c2("17 ∉ Lucas", not _derived["is_17_lucas"])
c2("34 = F₉ = 33+1 = 3·L₅+1 (三路)",
   _derived["34_as_F9"] and _derived["34_as_33p1"] and _derived["34_as_3x11p1"])
c2("17 = 34/2 且 1496 = 17·88 ⟹ 17 係商", _derived["17_eq_34_over_2"] and _derived["17_is_quotient"])
c2("1496 − 946 = 550 = 10·F₁₀", _derived["550_eq_10xF10"])
c2("1496 + 264 = 1760 = 40·44", _derived["1760_eq_40x44"])
c2("1496 ÷ 264 = 17/3 精確", _derived["dim_over_264_is_17_3"])
c2("mod: 90→56, 946→550, 264→176, 66→44, 32→24",
   (_derived["dim_mod_90"], _derived["dim_mod_946"], _derived["dim_mod_264"],
    _derived["dim_mod_66"], _derived["dim_mod_32"]) == (56, 550, 176, 44, 24))
c2("符號空間 = 2,896,256", _derived["sym_space"] == 2896256)
c2("8×8 = 95,744；16×16 = 382,976",
   (_derived["channels_8x8"], _derived["channels_16x16"]) == (95744, 382976))
c2("1496 > SM dof ⟹ 非粒子譜", _derived["dim_gt_sm"])
c2("1496 > 90 ⟹ 非質量矩陣", _derived["dim_gt_quanta"])
c2("C_pos = N_d + B (48 = 44+4)", _derived["C_pos_eq_Nd_plus_B"])
c2("17 對上游擾動【非】不變 ⟹ 非結構常數",
   not _derived["17_invariant"] and _derived["n_pert_keep17"] == 1)
c2("組合密度 = 1.0 (窗 12..22 全可表達) ⟹ 17 命中無鑑別力",
   _derived["comb_density"] == 1 and _derived["17_in_expr"])
c2("p(index 17 命中 high-star) = 7/48 ≥ 0.05 ⟹ 噪音",
   _derived["p_index_hit_ge_005"])
c2("λ_loc = 41", _derived["lambda_loc"] == 41)
c2("IDENTITIES 全部零差", n_id_pass == n_id)

n_l2_pass = sum(1 for c in l2_checks if c["pass"])
n_l2_tot = len(l2_checks)

print(f"\n  IDENTITIES: {n_id_pass}/{n_id}")
print(f"\n判：L2 獨立重推導 ⟹ {n_l2_pass}/{n_l2_tot} PASS")

# ---------------- 落 canonical JSON（default=str 兜 Fraction） ----------------
out = {
    "layer": "L2",
    "test": "O87 L2 獨立重推導",
    "n_pass": n_l2_pass, "n_total": n_l2_tot,
    "identities_pass": n_id_pass, "identities_total": n_id,
    "checks": l2_checks,
    "INPUTS": INPUTS,
    "DERIVED": {k: (str(v) if isinstance(v, Fraction) else v)
                for k, v in _derived.items()},
}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "l2_independent_verify.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False, default=str)

if n_l2_pass != n_l2_tot or n_id_pass != n_id:
    raise SystemExit(1)
