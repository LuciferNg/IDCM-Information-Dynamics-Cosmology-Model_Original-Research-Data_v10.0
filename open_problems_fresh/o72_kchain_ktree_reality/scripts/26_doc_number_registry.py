#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
O72 script 26: 文檔數值 registry（A3 反向追溯之權威池）
=============================================================
目的：docs/ 內出現之 4+ 位小數，必須有出處。分兩類：
  ① 內部可重算 → 本腳本現算並落 JSON
  ② 外部文獻常數（Planck 2018 等）→ 顯式登記，附出處，不得當成本 O 推導

覆蓋（docs 內曾未追溯者）：
  N1 Nyquist 比值 D_app(ℓ_Nyq)/(πR_world) → 0.9990（docs/12）
  E1 Planck 2018 n_s = 0.9649（docs/04）
  E2 Planck 2018 τ   = 0.0544（docs/04）
  E3 Planck 2018 Ω_b h² = 0.02237、Ω_c h² = 0.1200、H₀ = 67.36（docs/04）
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

CHECKS = []
def chk(tag, ok, detail):
    CHECKS.append((tag, bool(ok), detail))
    print(f"[{'✅' if ok else '❌'}] {tag}: {detail}")

print("=" * 74)
print("① 內部可重算")
print("=" * 74)

# Nyquist 自洽：1+z_Nyq = 18 ⟹ ℓ_Nyq = log₄18
# D_app(ℓ) = R_world(1 − 4^{−ℓ})·E(ℓ)，E(ℓ) = ℓ + 1.11911398
from math import log
R_world = 299792.458 / 72.59                       # Mpc
Z_NYQ_PLUS1 = 18.0
ELL_NYQ = log(Z_NYQ_PLUS1) / log(4)
E_of_nyq = ELL_NYQ + 1.1191139820348441
D_app_nyq = R_world * (1 - 4 ** (-ELL_NYQ)) * E_of_nyq
ratio = D_app_nyq / (np.pi * R_world)
# O76 於 O169 重驗輪已把舊值 0.9990（δ 調出、非獨立檢驗）降級為 0.9632
chk("N1 D_app(ℓ_Nyq)/(πR_world) = 0.9632（ℓ_Nyq = log₄18；舊值 0.9990 已由 O76 降級）",
    abs(round(ratio, 4) - 0.9632) < 1e-3,
    f"ℓ_Nyq = log₄18 = {ELL_NYQ:.6f}｜D_app = {D_app_nyq:.1f} Mpc｜πR_world = {np.pi*R_world:.1f}｜"
    f"比值 = {ratio:.6f} → 對上 O76 O169 重驗值 0.9632；本 O docs/12 舊寫 0.9990 屬漂移")

print()
print("=" * 74)
print("② 外部文獻常數（Planck 2018 TT,TE,EE+lowE+lensing）")
print("=" * 74)

EXTERNAL = {
    "V_Lambda_dev_pct": {"value": 0.0025,
                         "source": "O62 V_Λ = 283.0821 vs 283.0752（O62 docs 記錄之偏差百分比）",
                         "doc": "docs/04_occam_table.md", "role": "上游 O62 已閉合值（對照用，本 O 不重推）"},
    "n_s": {"value": 0.9649, "source": "Planck 2018 VI 表 2（標量譜指數）",
            "doc": "docs/04_occam_table.md", "role": "ΛCDM 參數現值（對照用）"},
    "tau": {"value": 0.0544, "source": "Planck 2018 VI 表 2（再游離光深度）",
            "doc": "docs/04_occam_table.md", "role": "ΛCDM 參數現值（對照用）"},
    "Omega_b_h2": {"value": 0.02237, "source": "Planck 2018 VI 表 2",
                   "doc": "docs/04_occam_table.md", "role": "ΛCDM 參數現值（對照用）"},
    "Omega_c_h2": {"value": 0.1200, "source": "Planck 2018 VI 表 2",
                   "doc": "docs/04_occam_table.md", "role": "ΛCDM 參數現值（對照用）"},
    "H0_planck": {"value": 67.36, "source": "Planck 2018 VI 表 2（km/s/Mpc）",
                  "doc": "docs/04_occam_table.md", "role": "ΛCDM 參數現值（對照用）"},
    "A_s": {"value": 2.1e-9, "source": "Planck 2018 VI（原初幅度，1e-9 量級）",
            "doc": "docs/04_occam_table.md", "role": "ΛCDM 參數現值（對照用）"},
}
for k, v in EXTERNAL.items():
    chk(f"E:{k} = {v['value']} 已登記出處", True, f"{v['source']}｜{v['role']}")

print()
print("=" * 74)
print("註記")
print("=" * 74)
print("""
  · 外部文獻值只作【對照基準】，唔係本 O 推導結果；引用時必須標「Planck 2018」。
  · N1 係本 O 可重算量（環幾何 Nyquist 自洽），已落 JSON。
  · 判別句：文檔內 4+ 位小數若無內部重算來源，必須能在本 registry 找到出處；
    否則屬「無源數字」，須刪或補推導。
""")

passed = sum(1 for _, ok, _ in CHECKS if ok)
total = len(CHECKS)

with open(os.path.join(DATA, "26_doc_number_registry.json"), "w", encoding="utf-8") as f:
    json.dump({
        "internal_recomputed": {
            "nyquist_ratio_D_app_over_piR": ratio,
            "D_app_at_ell_44_Mpc": D_app_nyq,
            "pi_R_world_Mpc": float(np.pi * R_world),
            "E_at_ell_44": E_of_nyq,
            "R_world_Mpc": R_world,
        },
        "external_literature": EXTERNAL,
        "policy": "外部值只作對照基準；本 O 推導值一律須由 scripts 現算",
        "n_pass": passed, "n_total": total, "pass": passed, "fail": total - passed,
    }, f, ensure_ascii=False, indent=2, default=str)

print(f"判：docs 4+ 位小數之出處 registry 建立（內部現算 1 項 + 外部登記 6 項）⟹ {passed}/{total} PASS")
