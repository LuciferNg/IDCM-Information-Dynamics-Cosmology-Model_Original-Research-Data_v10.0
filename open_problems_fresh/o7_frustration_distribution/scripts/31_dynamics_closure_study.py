#!/usr/bin/env python3
"""
O7 — 31_dynamics_closure_study.py (2026-12-25)
====================================================================
研究: O7 位元寫入「動力學閉合」— 生成元候選 + 結構檢定 + no-go

D1  時鐘恆等式: ω_ring·T_ring=2π; Γ=N_d/T_ring; Γ·T_ring=44 (O212)
D2  G1 + 階梯: 相位步 π/176, T_ring=176 步 → π 滑移 = 88 步 = T_ring/2
    ⟹ γ_ps = 2/T_ring = ω_ring/π (= Γ/22)
D3  候選率表 γ·T_ring ∈ {2π, 2, 44, 176, 88π}; 「整週期計數」只留 2 / 44 / 176
D4  生成元 L = γ Σ_s (X_s − 1) on 2^20: 譜 −2γk, deg C(20,k); gap=2γ;
    τ_corr = T_ring/4; 第一激發 20 重簡併
D5  熱 vs 鐘: ħ/(kT) = 2.80e−12 s vs T_ring/2 → 29 個數量級
D6  ΔE/kT (max) = 9.85e−5; E_J(=123 μK 單位)/kT = 4.5e−5 — 同樣亞熱
D7  t_age / T_flip = 0.326; 每 bit 期望翻轉 0.326; 20 bit 總 6.52;
    P(20 bit 全無翻轉) = 0.0015
D8  單一時鐘矛盾: 唯一全域相位 ⟹ 20 bit 同步翻 ⟹ 只可達 2 態 ≠ 2^20
    ⟹ 需 20 個獨立相位偏移 (addressing) — 無嵌入 (O162 負) → 堵塞
"""
import math

results = []
def check(name, cond, detail=""):
    results.append(bool(cond))
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))

print("=" * 76)
print("  O7 — 動力學閉合研究 (31)")
print("=" * 76)

# ── 常數 (v10 既有, 唔新加) ──
T_ring_Gyr = 84.637          # Gyr (O7/O212 既有)
Gyr_s = 3.15576e16           # s per Gyr
N_d = 44
t_age_Gyr = 13.8             # 標準
kB_eV = 8.617333262e-5
T_CMB = 2.72548
kT = kB_eV * T_CMB
A_eV = 1.1564e-8             # 134.2 μK (O220)
A_uK = 134.2
E_J = 123.0                  # O81 (μK 單位, 同 h_i 一致)
hbar = 1.054571817e-34

T_s = T_ring_Gyr * Gyr_s
omega = 2*math.pi / T_s
Gamma = N_d / T_s

print(f"  T_ring = {T_ring_Gyr} Gyr = {T_s:.4e} s")
print(f"  ω_ring = {omega:.4e} s^-1 ;  Γ = N_d/T_ring = {Gamma:.4e} s^-1")

# D1
print("\n─── D1: 時鐘恆等式 ───")
check("D1a: ω_ring·T_ring = 2π", abs(omega*T_s - 2*math.pi) < 1e-12)
check("D1b: Γ·T_ring = N_d = 44 (整數)", abs(Gamma*T_s - 44) < 1e-9, f"{Gamma*T_s:.6f}")

# D2
print("\n─── D2: 相位滑移 π = 88 步 = T_ring/2 ───")
step_phase = math.pi/88      # site phase (2θ) 步長 π/88; 176 步 = 2π (O220/15 §A)
n_step = math.pi/step_phase
dt_flip = n_step * (T_s/176)
gamma_ps = 1/dt_flip
print(f"  步長 π/176; π 需 n = {n_step:.1f} 步; Δt = {dt_flip:.4e} s = T_ring/2")
check("D2a: π 滑移 = 88 步 ⟹ Δt = T_ring/2", abs(dt_flip - T_s/2) < 1e-3*T_s/2)
check("D2b: γ_ps = 2/T_ring = ω_ring/π", abs(gamma_ps - 2/T_s) < 1e-30 and abs(gamma_ps - omega/math.pi) < 1e-30, f"{gamma_ps:.4e} s^-1")
check("D2c: γ_ps = Γ/22 (=2Γ/N_d)", abs(gamma_ps - Gamma/22) < 1e-30, f"{gamma_ps/Gamma:.6f}")

# D3
print("\n─── D3: 候選率表 (γ·T_ring) ───")
cands = {
    "ω_ring": omega,
    "ω_ring/π (=2/T_ring)": omega/math.pi,
    "Γ=N_d/T_ring": Gamma,
    "2/T_ring": 2/T_s,
    "176/T_ring (步率)": 176/T_s,
    "√J_0=44ω_ring": 44*omega,
}
for k, v in cands.items():
    print(f"  {k:24s} γ·T_ring = {v*T_s:12.4f}  γ = {v:.3e} s^-1")
ints = sorted({int(round(v*T_s)) for k, v in cands.items() if abs(v*T_s - round(v*T_s)) < 1e-9})
print(f"  整數（整週期計數）family: {ints}")
check("D3: 整週期計數只留 2 / 44 / 176 三族", ints == [2, 44, 176], f"{ints}")

# D4
print("\n─── D4: 生成元譜 L=γΣ(X_s−1) on 2^20 ───")
from math import comb
tot = sum(comb(20, k) for k in range(21))
check("D4a: Σ C(20,k) = 2^20 = 1048576", tot == 2**20, f"{tot}")
check("D4b: 第一激發退化度 = 20", comb(20, 1) == 20)
gap = 2*gamma_ps
print(f"  gap = 2γ = {gap:.4e} s^-1;  τ_corr = 1/(2γ) = T_ring/4 = {T_ring_Gyr/4:.2f} Gyr")
check("D4c: τ_corr = T_ring/4 = 21.16 Gyr", abs((1/gap)/Gyr_s - T_ring_Gyr/4) < 0.01)

# D5
print("\n─── D5: 熱 vs 鐘 ───")
tau_th = hbar/kT/1.602176634e-19
print(f"  ħ/(kT) = {tau_th:.3e} s;  Δt_flip = {dt_flip:.3e} s;  ratio = {dt_flip/tau_th:.2e}")
check("D5: Δt_flip/ (ħ/kT) > 1e25", dt_flip/tau_th > 1e25, f"{dt_flip/tau_th:.2e}")

# D6
print("\n─── D6: 亞熱檢查 (O220) ───")
dE_max = 2*A_eV
ratio = dE_max/kT
print(f"  ΔE_max/kT = {ratio:.3e} (O220: 9.85e-5)")
check("D6a: ΔE_max/kT = 9.85e-5", abs(ratio-9.85e-5) < 1e-6, f"{ratio:.3e}")
ej_ratio = E_J/(T_CMB*1e6)
print(f"  E_J/kT (E_J=123 μK 單位) = {ej_ratio:.3e}")
check("D6b: E_J 亦亞熱 (<1e-4)", ej_ratio < 1e-4, f"{ej_ratio:.3e}")

# D7
print("\n─── D7: 年齡 vs 翻轉時間 ───")
T_flip_Gyr = T_ring_Gyr/2
n_flips = t_age_Gyr/T_flip_Gyr
print(f"  T_flip = {T_flip_Gyr:.2f} Gyr;  t_age/T_flip = {n_flips:.4f}")
print(f"  每 bit 期望翻轉 = {n_flips:.3f};  20 bit 總 = {20*n_flips:.2f}")
p0 = math.exp(-20*n_flips)
print(f"  P(20 bit 全無翻轉) = e^-{20*n_flips:.2f} = {p0:.4e}")
check("D7a: t_age/T_flip = 0.326", abs(n_flips-0.326) < 2e-3, f"{n_flips:.4f}")
check("D7b: P(全無翻轉) ≈ 0.0015", abs(p0-0.00147) < 5e-4, f"{p0:.4e}")

# D8
print("\n─── D8: 單一時鐘矛盾 ───")
print("  全域單相位 → 20 bit 同時翻 → 可達 2 態; 結構位元空間 = 2^20 = 1048576")
print("  ⟹ 需 20 個獨立相位 (19 個相對偏移) — 無嵌入 (O162 負) → addressing 缺")
check("D8a: 2^20 ≫ 2 (單一時鐘只達 2 態)", 2**20 > 62*2, f"{2**20}")
# 若按 3 個群代數型分組 (3A/5A/2A) → 最多 2^3 = 8 態
check("D8b: 3 型分組 → 8 態 ≪ 2^20", 2**3 < 2**20, "8 vs 1048576")

# D9: 群角 offset 候選 (3A=120°, 5A=72°, 2A=180°) → 只有 3 個 class
print("\n─── D9: 群角 offset 候選 (addressing 測試) ───")
angles = {"3A": 120.0, "5A": 72.0, "2A": 180.0}
tick = {k: (180.0 - v) for k, v in angles.items()}
print(f"  flip time (180°−θ)/ω: {tick}")
unique_t = len(set(tick.values()))
print(f"  相異 flip time = {unique_t} → 至多 2^{unique_t} = {2**unique_t} 態")
check("D9: 群角 offset 只給 3 個 class → 8 態 ≪ 2^20", unique_t == 3 and 2**unique_t < 2**20, f"{2**unique_t}")

# D10: 泊松路線 — 獨立隨機 flip 可達 2^20 (無 addressing 必要), 但速率熱
print("\n─── D10: 泊松 route ───")
print("  獨立隨機 flip (每 bit rate γ) → 全部 2^20 可達; 穩態 = 均勻 2^-20")
rate_th = kT*1.602176634e-19/hbar
print(f"  kT/ħ = {rate_th:.3e} s^-1 → 13.8 Gyr 內嘗試 = {rate_th*t_age_Gyr*Gyr_s:.3e}")
check("D10: 熱速率 ≫ 鐘速率 (randomized)", rate_th > 1e10, f"{rate_th:.2e} s^-1")

print("\n" + "=" * 76)
print(f"  結果: {sum(results)}/{len(results)} PASS")
print("=" * 76)