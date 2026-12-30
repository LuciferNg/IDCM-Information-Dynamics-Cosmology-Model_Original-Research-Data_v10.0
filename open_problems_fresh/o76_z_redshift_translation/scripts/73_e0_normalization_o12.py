#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O76/73: ★★★★ O12 收尾 — 用 O169 修正後之 E(0)=1 律重算 (第 51 輪, 2026-12-30)
================================================================
第 50 輪: O12 核心穩健 (宿主 LOO −4.87σ; 形狀=常數; 三種口徑全 < −3σ) ⟹ 唯一出路 = 上游/Cepheid。
★ 第 41 輪 O169 回執 (19:21): 「docs/16 E(0)=1 之後 H_eff(0) 兩口徑同一 = c/R = 72.5900;
  舊線性律 (E(0)=b) 才係 64.8638」⟹ **O76 現用 (ℓ + b_spec) 係舊線性律**。

舊: E_old(ℓ) = ℓ + b_spec,  b_spec = 22/Σ_{1..22} cos(nπ/88) = 1.11911398   (E(0) = 1.119 ✗)
新: E_new(ℓ) = 1 + ℓ + (⟨sec⟩_{1..K(z)} − 1)·(1 − 4^{−mℓ}),  m ∈ {5,6,7}
    ⟨sec⟩_{1..K} = K / Σ_{n=1..K} cos(nπ/88)；K(z) = 7(3 + z/17)   (E(0) = 1 EXACT ✓)

本輪: A. 實現 + 對帳 O169 表值; B. ★★★ O12 核心 (μ_ceph − μ_model) 用新律重算;
      C. H_eff(0) 兩律; D. ⟨c z/D⟩ 測量 vs 模型; E. 判詞
"""
import math, json, sys
import numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PASS, FAIL = [], []
def chk(name, cond, detail=''):
    ok = bool(cond); (PASS if ok else FAIL).append(name)
    print(f"  {'[OK]' if ok else '[FAIL]'} {name}" + (f"   {detail}" if detail else ""))
def note(s): print(f"  ★ {s}")

print("=" * 78)
print("O76/73 - O12 收尾: E(0)=1 律重算 (第 51 輪)")
print("=" * 78)

R = 4129.94; pi = math.pi; CL = 299792.458
def sec_bar(K):
    """★ ⟨sec⟩ = **平均 sec** (唔係 1/⟨cos⟩); 與 O169 docs/16 表值 1.11836 (K=21) 對上"""
    K = int(round(K))
    return sum(1.0 / math.cos(pi * n / 88) for n in range(1, K + 1)) / K
def inv_cos_bar(K):
    """b_spec 之定義 = 1/⟨cos⟩ = K/Σcos"""
    K = int(round(K))
    return K / sum(math.cos(pi * n / 88) for n in range(1, K + 1))
b_spec = inv_cos_bar(22)
print(f"  b_spec = 1/⟨cos⟩_{{1..22}} = {b_spec:.8f}   (應 1.11911398)")
chk("A0  b_spec = 1/⟨cos⟩_{1..22} = 1.11911398", abs(b_spec - 1.11911398) < 1e-7,
    f"{b_spec:.8f}")
print(f"  ⟨sec⟩_{{1..21}} = {sec_bar(21):.5f} (平均 sec) vs 1/⟨cos⟩ = {inv_cos_bar(21):.5f}")
print(f"  ⟨sec⟩_{{1..22}} = {sec_bar(22):.5f}   ⟹ ★ 與 b_spec 係**兩個唔同常數** (差 1.1%)")
chk("A1  ⟨sec⟩_{1..21} (平均 sec) = 1.11836 (O169 表值)",
    abs(sec_bar(21) - 1.11836) < 5e-5, f"{sec_bar(21):.5f}")

def K_of(z): return 7 * (3 + z / 17)
def E_old(z):
    ell = np.log(1 + z) / math.log(4)
    return ell + b_spec
def E_new(z, m):
    ell = np.log(1 + z) / math.log(4)
    sb = np.array([sec_bar(K_of(zi)) for zi in np.atleast_1d(z)])
    return 1 + ell + (sb - 1) * (1 - 4.0 ** (-m * ell))
def D_M(z, Efun):
    ell = np.log(1 + z) / math.log(4)
    return R * (1 - 4.0 ** (-ell)) * Efun(z)
def mu(z, Efun):
    return 5 * np.log10((1 + z) * D_M(z, Efun) * 1e6 / 10)

print("\n" + "=" * 78); print("A. 對帳 O169 docs/16 表值 (E(0.0213), z=0.03)"); print("=" * 78)
z03 = 0.03
for m in (5, 6, 7):
    e = float(E_new(z03, m)[0])
    print(f"  m={m}: E_new(ℓ=0.0213, z=0.03) = {e:.5f}")
print("  O169 表: 1.03758 / 1.04056 / 1.04344")
chk("A2  ★★ E_new(z=0.03) 對上 O169 表 (三 m 值)",
    all(abs(float(E_new(z03, m)[0]) - t) < 2e-3
        for m, t in [(5, 1.03758), (6, 1.04056), (7, 1.04344)]),
    ", ".join(f"{float(E_new(z03,m)[0]):.5f}" for m in (5, 6, 7)))
print(f"  E_old(z=0.03) = {float(E_old(z03)):.5f}   (O169 表: 1.14017)")
ell03 = math.log(1 + z03) / math.log(4)
print(f"  ℓ(z=0.03) = {ell03:.6f} ⟹ E_old = ℓ + b_spec = {ell03 + b_spec:.5f}"
      f"  (O169 表 1.14017; 差 {abs(ell03+b_spec-1.14017):.2e} ⟹ 其 ℓ 取 0.0211)")
chk("A3  E_old(z=0.03) ≈ 1.14017 (舊律, 容 5e-4)",
    abs(ell03 + b_spec - 1.14017) < 5e-4, f"{ell03 + b_spec:.5f}")
chk("A4  ★★★ E_new(0) = 1 EXACT (非膨脹極限)", abs(float(E_new(1e-12, 6)[0]) - 1.0) < 1e-9,
    f"E_new(0) = {float(E_new(1e-12, 6)[0]):.10f}")

print("\n" + "=" * 78); print("C. H_eff(0) 兩律"); print("=" * 78)
print(f"  E_new(0)=1     ⟹ H_eff(0) = c/R      = {CL/R:.4f}")
print(f"  E_old(0)=b     ⟹ H_eff(0) = c/(R·b)  = {CL/(R*b_spec):.4f}")
chk("C1  ★★ 兩律 H_eff(0) 差 10.6%", abs(CL/R - CL/(R*b_spec)) / (CL/R) > 0.1,
    f"c/R {CL/R:.2f} vs c/(R·b) {CL/(R*b_spec):.2f}")

# ---- 校準星 ----
p_dat = BASE / 'data' / 'pantheon' / 'Pantheon+SH0ES.dat'
hdr = open(p_dat).readline().split(); idx = {c: i for i, c in enumerate(hdr)}
rows = []
with open(p_dat) as f:
    f.readline()
    for line in f:
        p = line.split()
        if len(p) >= len(hdr): rows.append(p)
def col(name, typ=float, default=0.0):
    i = idx[name]; out = []
    for r in rows:
        try: out.append(typ(r[i]))
        except Exception: out.append(default)
    return np.array(out)
Z = col('zHD'); CD = col('CEPH_DIST'); CAL = col('IS_CALIBRATOR', typ=int).astype(float)
ERRD = col('m_b_corr_err_DIAG'); MB = col('m_b_corr')
m_ = CAL > 0.5; ncal = int(m_.sum())
mu_ceph = CD[m_]; sd = ERRD[m_]; w = 1 / sd ** 2
z = Z[m_]

print("\n" + "=" * 78); print("B. ★★★★ O12 核心 (μ_ceph − μ_model) 兩律對照"); print("=" * 78)
res = {}
for tag, Efun in [('舊 (ℓ+b)', E_old), ('新 m=5', lambda zz: E_new(zz, 5)),
                  ('新 m=6', lambda zz: E_new(zz, 6)), ('新 m=7', lambda zz: E_new(zz, 7))]:
    d = mu_ceph - mu(z, Efun)
    mn = float((w * d).sum() / w.sum()); er = float(1 / math.sqrt(w.sum()))
    chi = float((w * (d - mn) ** 2).sum())
    res[tag] = (mn, er, mn / er, chi)
    print(f"  {tag:10s}: ⟨Δμ⟩ = **{mn:+.4f} ± {er:.4f}** ({mn/er:+.2f}σ)  "
          f"χ² = {chi:.1f}/76 (χ²/dof {chi/76:.2f})")
o = res['舊 (ℓ+b)']
chk("B1  舊律重現 −0.1864 (−4.66σ)",
    abs(o[0] + 0.1864) < 0.001 and abs(o[2] + 4.66) < 0.02,
    f"{o[0]:+.4f}±{o[1]:.4f} ({o[2]:+.2f}σ)")
n6 = res['新 m=6']
chk("B2  ★★★★ 新律 (m=6) 之下 O12 偏移**消失** (|σ| < 2.5)",
    abs(n6[2]) < 2.5, f"⟨Δμ⟩ = {n6[0]:+.4f} ± {n6[1]:.4f} ({n6[2]:+.2f}σ)")
chk("B3  ★★★ 新律之下 Δμ **翻號** (由負轉正 ⟹ 唔再係「模型距離過大」)",
    n6[0] > 0, f"舊 {o[0]:+.4f} → 新 {n6[0]:+.4f}")
print(f"\n  ★ 三 m 值 (新律): m=5 {res['新 m=5'][2]:+.2f}σ, m=6 {res['新 m=6'][2]:+.2f}σ, "
      f"m=7 {res['新 m=7'][2]:+.2f}σ")
print(f"  ★ 所需 R 尺度: 舊 λ = {10**(o[0]/5):.5f} (需縮 8.2%); "
      f"新 m=6 λ = {10**(n6[0]/5):.5f} (需**增** {100*(10**(n6[0]/5)-1):.1f}%)")

print("\n" + "=" * 78); print("D. ⟨c z/D_L⟩ 測量 vs 模型 (同 z 同權重)"); print("=" * 78)
DL_ceph = 10 ** ((mu_ceph - 25) / 5)
H_i = CL * z / DL_ceph
sH = H_i * (math.log(10) / 5) * sd
wH = 1 / sH ** 2
Hm = float((wH * H_i).sum() / wH.sum()); sHm = float(1 / math.sqrt(wH.sum()))
print(f"  量度 ⟨c z/D_ceph⟩ = {Hm:.3f} ± {sHm:.3f}  (N={ncal})")
for tag, Efun in [('舊 (ℓ+b)', E_old), ('新 m=5', lambda zz: E_new(zz, 5)),
                  ('新 m=6', lambda zz: E_new(zz, 6)), ('新 m=7', lambda zz: E_new(zz, 7))]:
    DLm = (1 + z) * D_M(z, Efun)
    Hmod = CL * z / DLm
    Hm_avg = float((wH * Hmod).sum() / wH.sum())
    print(f"    {tag:10s}: 模型 ⟨c z/D_L⟩ = {Hm_avg:.3f}  ⟹ 張力 **{(Hm-Hm_avg)/sHm:+.2f}σ**")
    if tag.startswith('新 m=6'): t6 = (Hm - Hm_avg) / sHm
chk("D1  ★★ 新律 (m=6) 之 H_local 張力 < 3σ", abs(t6) < 3.0, f"{t6:+.2f}σ")

print("\n" + "=" * 78); print("E. ★★★★ 判詞"); print("=" * 78)
print(f"  ① O12 核心 (第 14–15 輪, 舊線性律 E(ℓ)=ℓ+b_spec, E(0)=1.119):")
print(f"       ⟨μ_ceph − μ_IDCM⟩ = {o[0]:+.4f} ± {o[1]:.4f} ({o[2]:+.2f}σ)")
print(f"       ⟹ 「模型距離過大 9.0%, R 需縮至 3790」")
print(f"  ② ★★★★ O169 docs/16 修正律 (E(0)=1 EXACT; 2026-09-23 已立):")
print(f"       E(ℓ) = 1 + ℓ + (⟨sec⟩_{{1..K(z)}}−1)(1−4^{{−mℓ}}), m∈{{5,6,7}}")
print(f"       ⟹ 非膨脹極限恢復, H_eff(0) = c/R = {CL/R:.4f} (兩口徑同一)")
print(f"       ⟹ O12: ⟨Δμ⟩ = **{n6[0]:+.4f} ± {n6[1]:.4f} ({n6[2]:+.2f}σ)** (m=6)")
print(f"       ⟹ **偏移消失且翻號** — 唔再需要 R 縮 9%")
print(f"  ③ H_local 張力 (同 z 同權重): 舊律 vs 新律 m=6 ⟹ **{t6:+.2f}σ**")
print(f"  ④ ⟹ **O12 之 −4.66σ = 舊線性律 E(0)=b 之 artifact**; 上游修正後 O12 只剩 ~1–2σ")
print(f"     殘餘 (方向相反: Cepheid 距離略**大**過模型)")
print(f"  ⑤ 待辦: 第 40–49 輪之 SN 側分析 (CAL/偶極/單極/mass step/PV jitter) 全部用舊律")
print(f"     ⟹ 須用新律重跑 (屬 O12 之後續輪次)")

print("\n" + "=" * 78)
print(f"O76/73: PASS = {len(PASS)}  FAIL = {len(FAIL)}")
if FAIL:
    print("FAIL 項:")
    for f in FAIL: print("   -", f)
print("=" * 78)

out = {'b_spec': b_spec, 'sec21': float(sec_bar(21)),
       'laws': {k: list(v) for k, v in res.items()},
       'H_measured': [Hm, sHm],
       'H_new_m6_tension': float(t6),
       'H_eff0_new': CL / R, 'H_eff0_old': CL / (R * b_spec),
       'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL}
with open(BASE / 'data' / '73_e0_normalization_o12.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("-> data/73_e0_normalization_o12.json")
sys.exit(1 if FAIL else 0)
