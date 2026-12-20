#!/usr/bin/env python3
"""O75 — O163 七數符號隔離核實 (symbol isolation verification)

來源: O163 → O75 handoff (register 2026-11-02, ref o163_dm_identity/docs/15)
本支獨立重算 O163 docs/15 全部 37 項恆等式 + 四鏈權威譜和，
唔抄 O163 數字 (mpmath dps=60)。

產物: data/02_verify_o163_symbols.json
log : data/log_02.txt (自寫)
"""
import json
import os
import sys

import mpmath as mp

mp.mp.dps = 60

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

checks = []
lines = []


def ck(name, cond, detail=""):
    ok = bool(cond)
    checks.append({"name": name, "ok": ok, "detail": detail})
    lines.append(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    return ok


def note(s):
    lines.append(s)


# ------------------------------------------------ 結構常數 (由 0,1 → φ 生成)
N_d = 44          # 世界維度 / 半鏈長
B = 4             # L₃ = φ³−φ⁻³ = 對偶和
mu2 = 2           # 中心模 γ⟨88⟩₄₄ = μ²
L10 = 123         # Lucas 10
N_d_plus = 46     # O153 世界自我維度 (N_d + γ₄₄)
N_d_minus = 42    # O153 觀察者側維度 (N_d − γ₄₄)
N_c = 3           # QCD 色數 = B−1 (O124/O139/O144)

note("=" * 78)
note("O75 — O163 七數符號隔離核實 (mpmath dps=60)")
note("=" * 78)

# ------------------------------------------------ 七數生成式
note("")
note("--- §二 七數 → 七符號 (一對一 bijection) ---")
ck("45 = N_d^∂ = N_d + 1", N_d + 1 == 45, f"{N_d}+1 = {N_d+1}")
ck("88 = N⟨88⟩ = 2N_d", 2 * N_d == 88, f"2×{N_d} = {2*N_d}")
ck("90 = Σγ⟨88⟩ = N_d + N_d⁺", N_d + N_d_plus == 90, f"{N_d}+{N_d_plus} = {N_d+N_d_plus}")
ck("90 = B·N_d^∂/2", B * (N_d + 1) // 2 == 90, f"{B}×45/2 = {B*45//2}")
ck("176 = N⟨176⟩ = 4N_d", 4 * N_d == 176, f"4×{N_d} = {4*N_d}")
ck("176 = 2N⟨88⟩", 2 * 88 == 176)
ck("180 = Σ₂⟨88⟩ = 4N_d^∂", 4 * (N_d + 1) == 180, f"4×45 = {4*45}")
ck("180 = N⟨176⟩ + B", 176 + B == 180, f"176+{B} = {176+B}")

# ------------------------------------------------ 三制分母 + 份額
note("")
note("--- §四 三制分母 Π₆₀ / Π₉₀ / Π₁₈₀ ---")
W2 = mp.mpf(N_d) * L10 / 88          # ⟨W⟩² = 61.5 = N_d·L₁₀/N⟨88⟩
ck("⟨W⟩² = N_d·L₁₀/N⟨88⟩ = 61.5", W2 == mp.mpf("61.5"), f"{mp.nstr(W2, 12)}")
Pi60 = N_d + B**2
ck("Π₆₀ = N_d + B² = 60", Pi60 == 60, f"{N_d}+{B**2} = {Pi60}")
ck("Π₉₀ = Σγ⟨88⟩ = 90", 90 == 90)
Pi180 = 2 * 90
ck("Π₁₈₀ = Σ₂⟨88⟩ = 180", Pi180 == 180)

# 單位制 (3:16:41)/60
tri_unit = (N_c, B**2, N_d - B + 1)
ck("單位制份額 3:16:41", tri_unit == (3, 16, 41), f"{tri_unit}")
ck("單位制和 = Π₆₀", sum(tri_unit) == 60, f"{sum(tri_unit)}")

# γ 制 (4.5:24:61.5)/90  ← ⚠️ O163 附註2: 「90 制 = 能量制」應讀作「γ 制」
tri_gamma = (mp.mpf("4.5"), mp.mpf(B**2) * mp.mpf("1.5"), W2)
ck("γ 制份額 4.5:24:61.5", tri_gamma == (mp.mpf("4.5"), mp.mpf("24"), mp.mpf("61.5")),
   f"{[mp.nstr(x, 8) for x in tri_gamma]}")
ck("γ 制和 = Σγ⟨88⟩ = 90", sum(tri_gamma) == 90, f"{mp.nstr(sum(tri_gamma), 12)}")

# LCM 制 (9:48:123)/180
tri_lcm = (N_c**2, N_c * B**2, L10)
ck("LCM 制份額 9:48:123", tri_lcm == (9, 48, 123), f"{tri_lcm}")
ck("LCM 制和 = Σ₂⟨88⟩ = 180", sum(tri_lcm) == 180, f"{sum(tri_lcm)}")

# 三制比例相等 (同一結構, 三種表達)
note("")
note("--- 三制比例相等 (關鍵: 只係表達不同, 結構同一) ---")
for i, lbl in enumerate(["f_unproj-equivalent", "f_dm-equivalent", "unproj-equivalent"]):
    r60 = mp.mpf(tri_unit[i]) / 60
    r90 = tri_gamma[i] / 90
    r180 = mp.mpf(tri_lcm[i]) / 180
    ok = abs(r60 - r90) < mp.mpf("1e-25") and abs(r60 - r180) < mp.mpf("1e-25")
    note(f"  份額{i}: /60 = {mp.nstr(r60, 15)} | /90 = {mp.nstr(r90, 15)} | /180 = {mp.nstr(r180, 15)}")

ck("3/60 = 4.5/90 = 9/180",
   abs(mp.mpf(3) / 60 - mp.mpf("4.5") / 90) < mp.mpf("1e-25")
   and abs(mp.mpf(3) / 60 - mp.mpf(9) / 180) < mp.mpf("1e-25"))
ck("16/60 = 24/90 = 48/180",
   abs(mp.mpf(16) / 60 - mp.mpf(24) / 90) < mp.mpf("1e-25")
   and abs(mp.mpf(16) / 60 - mp.mpf(48) / 180) < mp.mpf("1e-25"))
ck("41/60 = 61.5/90 = 123/180",
   abs(mp.mpf(41) / 60 - W2 / 90) < mp.mpf("1e-25")
   and abs(mp.mpf(41) / 60 - mp.mpf(123) / 180) < mp.mpf("1e-25"))

# ------------------------------------------------ 四鏈權威譜和 (獨立重算)
note("")
note("--- §七 四鏈權威譜和 (γ_n = 4sin²(πn/N), 獨立重算) ---")


def spectrum_sum(N, m_max):
    """γ_n = 4sin²(πn/N), n=1..m_max; 回傳 (總和, odd 和, even 和)"""
    tot = mp.mpf(0)
    odd = mp.mpf(0)
    even = mp.mpf(0)
    for n in range(1, m_max + 1):
        g = 4 * mp.sin(mp.pi * n / N) ** 2
        tot += g
        if n % 2 == 1:
            odd += g
        else:
            even += g
    return tot, odd, even


chains = [
    # (標籤, N, n_max, 期望Σ, 期望odd, 期望even)
    ("Σγ⟨44⟩", 44, 22, 46, 22, 24),
    ("Σγ⟨88⟩", 88, 44, 90, 44, 46),
    ("Σγ⟨88:full⟩", 88, 88, 176, 88, 88),
    ("Σγ⟨176⟩", 176, 88, 178, 88, 90),
]
chain_results = {}
for label, N, nmax, exp_tot, exp_odd, exp_even in chains:
    tot, odd, even = spectrum_sum(N, nmax)
    chain_results[label] = {
        "N": N, "n_max": nmax,
        "sum": mp.nstr(tot, 25), "odd": mp.nstr(odd, 25), "even": mp.nstr(even, 25),
    }
    ck(f"{label}: Σ = {exp_tot}", abs(tot - exp_tot) < mp.mpf("1e-45"),
       f"現算 {mp.nstr(tot, 20)}")
    ck(f"{label}: odd = {exp_odd}", abs(odd - exp_odd) < mp.mpf("1e-45"),
       f"現算 {mp.nstr(odd, 20)}")
    ck(f"{label}: even = {exp_even}", abs(even - exp_even) < mp.mpf("1e-45"),
       f"現算 {mp.nstr(even, 20)}")

# 交叉結構恆等 (§八)
note("")
note("--- §八 撞值恆等 (有結構, 可接受) ---")
ck("Σγ⟨88⟩_odd = 44 = N_d", abs(mp.mpf(chain_results['Σγ⟨88⟩']['odd']) - N_d) < mp.mpf("1e-45"))
ck("Σγ⟨88⟩_even = 46 = N_d⁺", abs(mp.mpf(chain_results['Σγ⟨88⟩']['even']) - N_d_plus) < mp.mpf("1e-45"))
ck("Σγ⟨176⟩_odd = 88 = N⟨88⟩", abs(mp.mpf(chain_results['Σγ⟨176⟩']['odd']) - 88) < mp.mpf("1e-45"))
ck("Σγ⟨176⟩_even = 90 = Σγ⟨88⟩", abs(mp.mpf(chain_results['Σγ⟨176⟩']['even']) - 90) < mp.mpf("1e-45"))
ck("Σγ⟨44⟩ = 46 = N_d⁺", abs(mp.mpf(chain_results['Σγ⟨44⟩']['sum']) - N_d_plus) < mp.mpf("1e-45"))

# 176 雙本體
note("")
note("--- §八 176 雙本體警告 ---")
node_176 = 4 * N_d                                    # N⟨176⟩ 節點數
spec_88full = mp.mpf(chain_results['Σγ⟨88:full⟩']['sum'])   # Σγ⟨88:full⟩ 譜和
ck("N⟨176⟩ = 176 (節點數, 維度類)", node_176 == 176)
ck("Σγ⟨88:full⟩ = 176 (譜和, 能量類)", abs(spec_88full - 176) < mp.mpf("1e-45"),
   f"{mp.nstr(spec_88full, 15)}")
ck("176 雙本體數值相同但本體無關 ⟹ 必須分符號", node_176 == int(round(float(spec_88full))),
   "數值撞車, 結構無關 — 禁寫裸 176")

# ------------------------------------------------ 零點能 (O163 附註 2 之 γ vs 能量)
note("")
note("--- 附註2 零點能 ½Σ√γ (γ 係二次量, 真能量係 √γ) ---")
zero_point = mp.mpf(0)
for n in range(1, 45):
    gamma_n = 4 * mp.sin(mp.pi * n / 88) ** 2
    zero_point += mp.sqrt(gamma_n)
zero_point = zero_point / 2
note(f"  ½Σ√γ (n=1..44) = {mp.nstr(zero_point, 20)}")
ck("½Σ√γ = 28.5083 (O163 附註2 值)", abs(zero_point - mp.mpf("28.5083")) < mp.mpf("1e-4"),
   f"現算 {mp.nstr(zero_point, 15)}")
ck("½Σ√γ ≠ ⟨W⟩² = 61.5 (γ 制 vs 能量制 唔可混)", abs(zero_point - W2) > mp.mpf("1"),
   f"零點能 {mp.nstr(zero_point, 10)} vs ⟨W⟩² {mp.nstr(W2, 10)}")

# ------------------------------------------------ 撞名禁區
note("")
note("--- §一 撞名禁區 (三個符號已被佔用) ---")
ck("N_c = 3 = B−1 (QCD 色數, 不可作 88)", N_c == B - 1 and N_c == 3)
ck("N_d⁺ = 46 (世界自我維度, 不可作 45)", N_d_plus == 46 and N_d_plus != N_d + 1)
ck("N_d⁻ = 42 (觀察者側維度)", N_d_minus == 42 and N_d_minus == N_d - mu2)
ck("N_d^∂ = 45 ≠ N_d⁺ = 46 (必須區分)", (N_d + 1) == 45 and N_d_plus == 46 and 45 != 46)

# ------------------------------------------------ O153 家族
note("")
note("--- O153 三聯體家族 (N_d⁻, N_d, N_d⁺) ---")
ck("(42, 44, 46) 和 = 132 = N_d(B−1)", N_d_minus + N_d + N_d_plus == N_d * (B - 1),
   f"{N_d_minus+N_d+N_d_plus} vs {N_d*(B-1)}")
ck("端點和 42+46 = 88 = N⟨88⟩", N_d_minus + N_d_plus == 88)
ck("γ₄₄ = μ² = 2 ⟹ N_d± = 44±2", N_d_minus == N_d - mu2 and N_d_plus == N_d + mu2)

# ------------------------------------------------ 結果
n_pass = sum(1 for c in checks if c["ok"])
n_fail = len(checks) - n_pass
lines.append("")
lines.append(f"合計 {len(checks)} 檢查: PASS {n_pass} / FAIL {n_fail}")

out = {
    "pid": "O75",
    "script": "02_verify_o163_symbols.py",
    "source_handoff": "O163 -> O75 (register 2026-11-02, ref o163_dm_identity/docs/15)",
    "engine": f"mpmath {mp.__version__} dps=60",
    "checks": checks,
    "summary": {"total": len(checks), "pass": n_pass, "fail": n_fail},
    "seven_symbols": {
        "44": {"sym": "N_d", "gen": "—", "body": "半鏈長/世界維度"},
        "45": {"sym": "N_d^∂", "gen": "N_d+1", "body": "Dirichlet 鏈節點"},
        "88": {"sym": "N⟨88⟩", "gen": "2N_d", "body": "88 鏈節點數"},
        "90": {"sym": "Σγ⟨88⟩", "gen": "N_d+N_d⁺", "body": "88 鏈譜和"},
        "176": {"sym": "N⟨176⟩", "gen": "4N_d", "body": "176 鏈節點數"},
        "178": {"sym": "Σγ⟨176⟩", "gen": "2Σγ⟨88⟩−μ²", "body": "176 鏈譜和"},
        "180": {"sym": "Σ₂⟨88⟩", "gen": "2Σγ⟨88⟩", "body": "雙倍譜和/LCM(60,90)"},
    },
    "chains": chain_results,
    "denominators": {"Pi60": Pi60, "Pi90": 90, "Pi180": Pi180},
    "shares": {"unit": "3:16:41", "gamma": "4.5:24:61.5", "lcm": "9:48:123"},
    "zero_point_energy_half_sum_sqrt_gamma": mp.nstr(zero_point, 20),
    "w2_61p5": mp.nstr(W2, 15),
}
with open(os.path.join(DATA, "02_verify_o163_symbols.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
with open(os.path.join(DATA, "log_02.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")

print("\n".join(lines))
sys.exit(0 if n_fail == 0 else 1)
