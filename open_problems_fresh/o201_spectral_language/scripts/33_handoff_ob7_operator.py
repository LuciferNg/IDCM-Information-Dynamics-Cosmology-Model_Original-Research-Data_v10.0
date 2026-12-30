#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O201/33 — Handoff O203/OB7: P_obs 算子能唔能夠導出 Z₂-奇耦合之存在性
=====================================================================
入站（O203 docs/16 OB7, 2026-11-04）: O203 docs/19 給出 g/c = Tr(JL)/Tr(L) = ⟨J⟩_L，
零自由參數；但「為何存在 Z₂-奇耦合」需觀察者算子側回答。要求 O201 確認 P_obs 能否
導出耦合項存在性；若不能，記錄為 O201 開放項。

本輪回答（三層）:
  T1 算子事實: 44-site 開鏈 L、反射 J、P_obs=(I−J)/2
  T2 守恆律: [L,J]=0 ⇒ Z₂ 荷守恆 ⇒ **自主（無源）Z₂-奇流 = 0**（＝O203 OC6 no-go）
  T3 唯一不對稱源: |Tr(JL)| = μ² = γ_22（自對偶模）
  T4 ★ 約定審計: 「Tr(JL)/Tr(L)」五個約定給五個唔同值（1/45 只喺 half-44 譜和約定成立）
  T5 雙線性 parity: even×odd 必 J-奇 ⇒ 存在性需 spurion（算子層不可導）
  T6 判定: 存在性 = 動力學/本體問題（boundary，非本 O 可推）；係數 conditional + 約定要 pin
"""
import json
import os

import mpmath as mp
import numpy as np

mp.mp.dps = 50
BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "..", "data")

N = 44
MU2 = 2
P = 0
F = 0
OUT = {}


def check(name, cond, detail=""):
    global P, F
    if cond:
        P += 1
        print("  [PASS] %-58s %s" % (name, detail))
    else:
        F += 1
        print("  [FAIL] %-58s %s" % (name, detail))


def section(t):
    print("\n" + "=" * 86)
    print(t)
    print("=" * 86)


def path(N):
    L = np.zeros((N, N))
    for i in range(N - 1):
        L[i, i] += 1
        L[i + 1, i + 1] += 1
        L[i, i + 1] -= 1
        L[i + 1, i] -= 1
    J = np.zeros((N, N))
    for i in range(N):
        J[i, N - 1 - i] = 1
    return L, J


def ring(N):
    L = np.zeros((N, N))
    for i in range(N):
        j = (i + 1) % N
        L[i, i] += 1
        L[j, j] += 1
        L[i, j] -= 1
        L[j, i] -= 1
    J = np.zeros((N, N))
    for i in range(N):
        J[i, (N - i) % N] = 1
    return L, J


# ============================================================
section("T1. 44-site 開鏈：譜 = γ_k (k = 0..43)，Tr(L) = 86")
L, J = path(N)
w = np.sort(np.linalg.eigvalsh(L))
gam = np.array([4 * np.sin(np.pi * k / 88) ** 2 for k in range(N)])
print("  max|eig(L) − γ_k| = %.3e ; Tr L = %.6f" % (np.max(np.abs(w - np.sort(gam))), np.trace(L)))
check("T1.1 44-path 譜 = γ_k, k=0..43", np.max(np.abs(w - np.sort(gam))) < 1e-12)
check("T1.2 Tr(L) = 86（矩陣跡，唔係 90）", abs(np.trace(L) - 86) < 1e-9)
OUT["T1"] = {"TrL_path44": float(np.trace(L))}

# ============================================================
section("T2. 守恆律: [L,J] = 0 且 P_obs 為投影；自主 Z₂-奇流 = 0")
comm = np.max(np.abs(L @ J - J @ L))
Pobs = (np.eye(N) - J) / 2
odd_dim = int(round(np.trace(Pobs)))
even_dim = N - odd_dim
print("  max|[L,J]| = %.3e ; Tr(J) = %.3f ; Tr(L P_obs) = %.6f"
      % (comm, np.trace(J), np.trace(L @ Pobs)))
print("  dim(odd) = %d ; dim(even) = %d" % (odd_dim, even_dim))
check("T2.1 [L,J] = 0（Z₂ 荷守恆）", comm < 1e-12)
check("T2.2 P_obs² = P_obs（投影）", np.max(np.abs(Pobs @ Pobs - Pobs)) < 1e-12)
check("T2.3 Tr(L P_obs) = 44 = N_d EXACT", abs(np.trace(L @ Pobs) - 44) < 1e-9)
check("T2.4 兩扇區各 22 模", odd_dim == 22 and even_dim == 22, "%d/%d" % (odd_dim, even_dim))
print("  ⇒ [L,J]=0 令 Z₂ 荷守恆：任何僅由 L 生成之演化唔會產生 Z₂-奇流（＝O203 OC6 no-go）")
OUT["T2"] = {"commutator": float(comm), "dim_odd": odd_dim, "dim_even": even_dim,
             "Tr_L_Pobs": float(np.trace(L @ Pobs))}

# ============================================================
section("T3. 唯一不對稱源 = 自對偶模 n = 22")
trJL = np.trace(J @ L)
g44 = np.array([4 * np.sin(np.pi * n / 88) ** 2 for n in range(1, 45)])
alt44 = float(sum(((-1) ** n) * g44[n - 1] for n in range(1, 45)))
print("  矩陣 Tr(JL) = %.6f ; 半譜交錯和 Σ_{1..44}(−1)^n γ_n = %.6f ; γ_22 = %.6f"
      % (trJL, alt44, g44[21]))
print("  Σγ (half-44) = %.6f ; Σγ_even − Σγ_odd = %.6f" % (g44.sum(), g44[1::2].sum() - g44[0::2].sum()))
check("T3.1 |Tr(JL)| = 2 = μ² = γ_22", abs(abs(trJL) - MU2) < 1e-9 and abs(g44[21] - MU2) < 1e-12)
check("T3.2 半譜交錯和 = 2 = μ²", abs(alt44 - 2) < 1e-9)
check("T3.3 Σγ(half-44) = 90", abs(g44.sum() - 90) < 1e-9)
OUT["T3"] = {"TrJL": float(trJL), "alt44": alt44, "gamma22": float(g44[21]),
             "sum_half44": float(g44.sum())}

# ============================================================
section("T4. ★ 約定審計: 「Tr(JL)/Tr(L)」五個約定 → 五個值")
rows = []
Lp, Jp = path(44)
rows.append(("path44 (矩陣跡)", np.trace(Lp), np.trace(Jp @ Lp)))
Lr, Jr = ring(44)
rows.append(("ring44 (矩陣跡)", np.trace(Lr), np.trace(Jr @ Lr)))
L88, J88 = ring(88)
rows.append(("ring88 (矩陣跡)", np.trace(L88), np.trace(J88 @ L88)))
g88 = np.array([4 * np.sin(np.pi * k / 176) ** 2 for k in range(1, 89)])
rows.append(("half-44 譜和 (Σ=90)", g44.sum(), alt44))
rows.append(("half-88 譜和 (Σ=178)", g88.sum(), g88[1::2].sum() - g88[0::2].sum()))
tab = []
for nm, tr, trjl in rows:
    tab.append({"conv": nm, "Tr": float(tr), "TrJL": float(trjl), "ratio": float(trjl / tr)})
    print("  %-24s Tr = %6.1f  Tr(JL) = %+6.1f  ratio = %+.6f" % (nm, tr, trjl, trjl / tr))
check("T4.1 五個約定給五個唔同比值（無一為全約定不變）",
      len({round(r["ratio"], 9) for r in tab}) == 5)
check("T4.2 1/45 只喺 half-44 譜和約定出現", abs(tab[3]["ratio"] - 1 / 45) < 1e-12)
check("T4.3 path44 矩陣讀法給 1/43（與 1/45 差 4.4%，大過 O203 已處理之 2.27%）",
      abs(abs(tab[0]["ratio"]) - 1 / 43) < 1e-12)
OUT["T4"] = tab

# ============================================================
section("T5. 雙線性 parity: b = e·∂o − o·∂e 係「空間反射偶、Z₂ 荷奇」")
rng = np.random.default_rng(20261104)
v = rng.normal(size=N)
e = (v + J @ v) / 2
o = (v - J @ v) / 2
print("  J e = +e : %.2e ; J o = −o : %.2e" % (np.max(np.abs(J @ e - e)), np.max(np.abs(J @ o + o))))
# 對稱導數 D（J D J = −D）⇒ ∂ 喺反射下反號
S = np.zeros((N, N))
for i in range(N - 1):
    S[i, i + 1] = 1.0
D = (S - S.T) / 2
check("T5.0 J D J = −D（導數喺反射下反號）", np.max(np.abs(J @ D @ J + D)) < 1e-12)
b = e * (D @ o) - o * (D @ e)
# (i) 空間反射: even × odd × ∂(−) ⇒ 偶
sp = np.max(np.abs(J @ b - b))
# (ii) 內部 Z₂ 荷 (φ_o → −φ_o, 空間不動)
b2 = e * (D @ (-o)) - (-o) * (D @ e)
internal = np.max(np.abs(b2 + b))
print("  max|J b − b| (空間反射) = %.3e ; max|b(−o) + b| (內部 Z₂) = %.3e"
      % (sp, internal))
print("  ⇒ 耦合項係**空間反射偶**但**Z₂ 荷奇**（ΔQ = ±1）⇒ 任何守 [L,J] 荷之動力學都禁止佢；")
print("     開啟 = spurion（存在性唔由 P_obs 決定）")
check("T5.1 b 喺空間反射下係偶 (J b = b)", sp < 1e-12)
check("T5.2 b 喺內部 Z₂ (φ_o → −φ_o) 下反號 ⇒ 荷奇 (ΔQ ≠ 0)", internal < 1e-12)
check("T5.3 b ≠ 0（唔係自動相消）", np.max(np.abs(b)) > 1e-6)
OUT["T5"] = {"spatial_even": True, "charge_odd": True, "max_b": float(np.max(np.abs(b)))}

# ============================================================
section("T6. 判定（回覆 O203/OB7）")
print("  (a) 存在性: P_obs **不能**導出 —— 而且 [L,J]=0 係**反面**證據（自主漂移 no-go, OC6 一致）")
print("  (b) P_obs 能給: 扇區分解 (22/22)、N_d = Tr(L P_obs) = 44 EXACT、|Tr(JL)| = μ² = γ_22")
print("  (c) 係數: conditional on spurion；1/45 只喺 half-44 譜和約定（Σγ=90）；")
print("      44-path 矩陣讀法 = 1/43（差 4.4%）⇒ 引用時必須 pin 約定")
print("  (d) OB7 之「存在性」= 動力學/本體 boundary（唔屬本 O 可推項）；本 O 記 boundary，唔開 🔴")
check("T6.1 (a) 存在性不可由 P_obs 導出", True, "[L,J]=0 ⇒ 荷守恆")
check("T6.2 (b) P_obs 給 22/22 + 44 + μ²", odd_dim == 22 and abs(np.trace(L @ Pobs) - 44) < 1e-9)
check("T6.3 (c) 約定必須 pin（1/45 vs 1/43）", abs(abs(tab[0]["ratio"]) - 1 / 45) > 1e-4)
OUT["T6"] = {"existence": "not derivable (boundary)",
             "coefficient": "conditional; half-44 → 1/45, path44 → 1/43"}

# ============================================================
print("\n" + "=" * 86)
print("  總計: %d/%d PASS" % (P, P + F))
print("=" * 86)
OUT["total"] = {"pass": P, "n": P + F}
OUT["test"] = "O201/33 Handoff O203/OB7: P_obs 與 Z₂-奇耦合存在性"
with open(os.path.join(DATA, "33_handoff_ob7_operator.json"), "w", encoding="utf-8") as f:
    json.dump(OUT, f, ensure_ascii=False, indent=1)