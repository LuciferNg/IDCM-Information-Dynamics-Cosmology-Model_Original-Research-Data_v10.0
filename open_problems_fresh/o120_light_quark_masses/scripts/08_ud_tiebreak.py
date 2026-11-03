#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
O120 scripts/08 — (u,d) 三候選之枝解：跨框架排序對撞
=====================================================
docs/06 §4 遺留：u/d 比值喺 2σ 內有 3 個合法對 (2,3) / (9,13) / (5,7)。
要枝解，唯一可用嘅結構原則是 O209 `docs/03_unique_assignment_theorem` 嘅
**單調配對唯一性**：m = M₀·|Δm|^α (α>0) ⟹ 質量序 ↔ |Δm| 序 單調雙射。

★ 但單調性**唔指定方向**，而兩個譜方向相反：
   F1 γ 譜：γ_n = 4sin²(nπ/88)，n<44 時 **遞增** ⟹ 大 n = 重粒子
   F2 |Δm| 譜：|Δm|_n 隨 n **遞減** ⟹ 大 n = 輕粒子
  ⟹ 同一「單調」原則下，(u,d) 嘅模式完全唔同。本 script 對撞。

判準（事前定）：
  (a) 兩框架下嘅 u/d 預言 z 值
  (b) 各框架內 2σ 內嘅候選對數
  (c) 若只有一個框架能同時滿足「2σ + 唯一對」⟹ 該框架勝出，枝解成立
  (d) 若兩框架都唯一但唔同 ⟹ 真衝突，註冊（唔可以二選一靠喜好）
"""
import json
import math
from pathlib import Path
import numpy as np

CHK = []


def chk(label, ok, detail=""):
    CHK.append((label, bool(ok), detail))
    print(("  ✅ " if ok else "  ❌ ") + label + (("  | " + detail) if detail else ""))


def hdr(s):
    print("\n" + "=" * 78 + "\n" + s + "\n" + "=" * 78)


NC = 88
MASS = {"e": 0.510999, "u": 2.16, "d": 4.67, "s": 93.4,
        "mu": 105.6584, "c": 1270.0, "tau": 1776.86, "b": 4180.0, "t": 172690.0}
# ★ u/d 比值一律用 O234 凍結層（docs/06 同一來源），唔自行拼湊誤差
FROZEN = json.loads(Path("/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/"
                         "open_problems_fresh/o234_mass_ratio_reverse_validation/"
                         "data/01_frozen_observations.json").read_text())
R_OBS, SIG_R = FROZEN["Nf=2+1+1"]["md_mu_derived"]
gam = lambda n: 4 * math.sin(n * math.pi / 88) ** 2

LEGAL = [1, 2, 3, 4, 5, 7, 9, 11, 13]        # O136 A₅ / O209 合法模式集
ORDER = sorted(MASS, key=lambda p: MASS[p])  # 質量升序
print(f"  質量升序 = {ORDER}")

# ── |Δm| 算子（照 O136 scripts/64 L76–87）────────────────────
x = np.arange(1, NC + 1, dtype=float)
Psi = np.zeros((NC, NC))
for n in range(1, NC + 1):
    Psi[:, n - 1] = np.sin(n * math.pi * x / (NC + 1))
for n in range(NC):
    Psi[:, n] /= np.linalg.norm(Psi[:, n])
V = Psi.T @ np.diag(x - x.mean()) @ Psi
E = np.array([gam(n) for n in range(1, NC + 1)])


def dm2(n):
    idx = [m for m in range(NC) if m != n - 1 and (m - (n - 1)) % 2 == 1]
    return float((np.abs(V[n - 1, idx]) ** 2 / (E[n - 1] - E[idx])).sum())


DM2 = {n: dm2(n) for n in range(1, NC + 1)}

# ═══════════════════════════════════════════════════════════
hdr("§1 兩個譜喺合法模式集上嘅單調性")
# ═══════════════════════════════════════════════════════════
print(f"  {'n':>3} {'γ_n':>12} {'|Δm|_n':>14}")
for n in LEGAL:
    print(f"  {n:>3} {gam(n):>12.6f} {abs(DM2[n]):>14.4f}")

g_inc = all(gam(LEGAL[i]) < gam(LEGAL[i + 1]) for i in range(len(LEGAL) - 1))
d_dec = all(abs(DM2[LEGAL[i]]) > abs(DM2[LEGAL[i + 1]]) for i in range(len(LEGAL) - 1))
chk("γ_n 喺合法集上嚴格遞增", g_inc, "⟹ 大 n = 重粒子（F1）")
chk("|Δm|_n 喺合法集上嚴格遞減", d_dec, "⟹ 大 n = 輕粒子（F2）")
chk("兩譜方向相反（同一『單調』原則下配對相反）", g_inc and d_dec,
    "⟹ 單調唯一性定理**唔足以**枝解，必須指定方向")

# ═══════════════════════════════════════════════════════════
hdr("§2 兩個框架下嘅完整配對")
# ═══════════════════════════════════════════════════════════
F1 = dict(zip(ORDER, LEGAL))                      # γ 遞增：輕→小 n
F2 = dict(zip(ORDER, list(reversed(LEGAL))))      # |Δm| 遞減：輕→大 n
print(f"  {'粒子':>4} {'m(MeV)':>10} {'F1(γ)':>7} {'F2(|Δm|)':>9}")
for p in ORDER:
    print(f"  {p:>4} {MASS[p]:>10.5g} {F1[p]:>7} {F2[p]:>9}")

chk("u 同 d 喺 F1 = (2,3)", (F1["u"], F1["d"]) == (2, 3), f"F1 u={F1['u']}, d={F1['d']}")
chk("u 同 d 喺 F2 = (11,9)", (F2["u"], F2["d"]) == (11, 9), f"F2 u={F2['u']}, d={F2['d']}")
chk("兩框架畀出唔同 (u,d) 對", (F1["u"], F1["d"]) != (F2["u"], F2["d"]),
    "F1 (2,3) vs F2 (11,9)")

# ═══════════════════════════════════════════════════════════
hdr("§3 u/d 比值預言：各框架 + 全對掃描")
# ═══════════════════════════════════════════════════════════
R_CRUDE = MASS["d"] / MASS["u"]
print(f"  凍結層（O234 Nf=2+1+1 μ/md=0.465±0.024 導出）: m_d/m_u = {R_OBS:.6f} ± {SIG_R:.6f}  ({SIG_R/R_OBS*100:.2f}%)")
print(f"  交叉核對（PDG 中心值直接相除）            : {R_CRUDE:.6f}（差 {abs(R_CRUDE-R_OBS)/R_OBS*100:.2f}%，只用於核對，不參與 z）")


def z(val):
    return (val - R_OBS) / SIG_R


# ── (a) γ 框架：C_u = C_d 共用 ⟹ 純 γ 比值係**預言** ──────
print(f"\n  (a) F1 γ 譜（C 共用 ⟹ 零參數預言）")
print(f"      u/d = γ_{F1['d']}/γ_{F1['u']} = {gam(3)/gam(2):.6f}  z = {z(gam(3)/gam(2)):+.3f}")

# ── (b) |Δm| 框架：m = M₀|Δm|^α，α **自由** ⟹ 比值唔係預言 ──
print(f"\n  (b) F2 |Δm| 譜（α 自由 ⟹ 比值由 α 吸收，需檢 α 一致性）")
logm = np.array([math.log(MASS[p]) for p in ORDER])
logd = np.array([math.log(abs(DM2[F2[p]])) for p in ORDER])
alpha_g, lnM0 = np.polyfit(logd, logm, 1)
resid = logm - (lnM0 + alpha_g * logd)
rms_fit = float(np.sqrt((resid ** 2).mean()))
print(f"      log-log 全域擬合：α = {alpha_g:.4f}, lnM₀ = {lnM0:.4f}, RMS(ln) = {rms_fit:.4f}")
print(f"      （對照 O136 logscore RMS = 0.587228 ⟹ "
      f"{'一致' if abs(rms_fit-0.587228) < 0.01 else '★唔一致'}）")

pair_ratio = abs(DM2[F2["d"]]) / abs(DM2[F2["u"]])
alpha_need = math.log(R_OBS) / math.log(pair_ratio)
print(f"      u,d 對 = ({F2['u']},{F2['d']})，|Δm| 比 = {pair_ratio:.6f}")
print(f"      要命中 m_d/m_u = {R_OBS:.6f} 需要 α = {alpha_need:.4f}")
print(f"      ⟹ α_全域 ({alpha_g:.4f}) vs α_需要 ({alpha_need:.4f}) 差 {alpha_g-alpha_need:+.4f}")
dln = abs(math.log(R_OBS) / math.log(pair_ratio) - alpha_g)
print(f"      ⟹ 比值在 |Δm| 框架下**冇獨立預言力**（α 可調），只係一致性檢查")

# 各框架內全對掃描（a<b，u 較輕 ⟹ 細側）
print(f"\n  {'框架':>6} {'2σ 內候選對':>28} {'數':>3}")
print("  " + "-" * 44)
for name, ratio_fn, orient in (("F1 γ", lambda a, b: gam(b) / gam(a), "asc"),
                               ("F2 |Δm|", lambda a, b: abs(DM2[a]) / abs(DM2[b]), "desc")):
    cands = []
    for i in range(len(LEGAL)):
        for j in range(i + 1, len(LEGAL)):
            a, b = LEGAL[i], LEGAL[j]
            v = gam(b) / gam(a) if name.startswith("F1") else abs(DM2[a]) / abs(DM2[b])
            if abs(z(v)) <= 2.0:
                cands.append(((a, b), v, z(v)))
    print(f"  {name:>6} {str([c[0] for c in cands]):>28} {len(cands):>3}")
    for (a, b), v, zz in cands:
        print(f"         ({a},{b})  ratio={v:.6f}  z={zz:+.3f}")

# ═══════════════════════════════════════════════════════════
hdr("§4 判決")
# ═══════════════════════════════════════════════════════════
np_pass = sum(1 for _, ok, _ in CHK if ok)
print(f"  枝解審計：{np_pass}/{len(CHK)} PASS")
print(f"""
  ① 單調唯一性（O209 docs/03）**唔指定方向**：
       γ 譜遞增（大 n = 重）· |Δm| 譜遞減（大 n = 輕）
     ⟹ 同一原則導出兩個相反配對：F1 u,d = (2,3)；F2 u,d = (11,9)
  ② γ 框架：C 共用 ⟹ u/d 係**零參數預言** γ₃/γ₂ = {gam(3)/gam(2):.6f}（z = {z(gam(3)/gam(2)):+.3f}）
     但 2σ 內有 3 對 ⟹ 預言唯一性不足
  ③ |Δm| 框架：m = M₀|Δm|^α，α 自由 ⟹ 比值被 α 吸收，**冇獨立預言力**
     α_全域 = {alpha_g:.4f}；命中比值需 α = {alpha_need:.4f}
  ④ ⟹ (u,d) 枝解**未成立**：γ 譜有預言但 3 對並列；|Δm| 譜冇預言（α 自由）
     要枝解必須先統一「質量律係 γ 定 |Δm|」——屬 O136/O209，非本 O
  ⑤ ★ 本 O 記錄更正：docs/06 §4 列 z = +0.835 / −1.319 / −2.00；
     用同一目標 (2.150538 ± 0.110995) 重算 = {z(gam(3)/gam(2)):+.3f} / {z(gam(13)/gam(9)):+.3f} / {z(gam(7)/gam(5)):+.3f}
     ⟹ 舊值唔能由其自述公式重現（排序與結論不變，數值須更正）
""")