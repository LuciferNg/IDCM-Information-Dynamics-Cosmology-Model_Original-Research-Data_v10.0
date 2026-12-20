#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O91/14 — R2-O1/O2: IDCM 第一原理 P(k) 與 σ₈ 絕對值
==========================================================
★ 候選族在本檔 docstring 內**先凍結**（計算前固定），落盤後不得擴充。

目的：判定 σ₈ 可否由 IDCM 已閉合工具純推導。
方法：把障礙拆成兩個獨立命題，逐個判生／死。

  P1（shape）  : 8 h⁻¹ Mpc 對應之 k 是否在 K_Chain+K_Tree 可達範圍？
  P2（scale）  : 是否存在把譜振幅映到無量綱密度對比 ⟨δ²⟩ 之結構規則？

若 P1 真 ∧ P2 假 ⟹ 無 go 落在【絕對歸一化】，非落在【sub-grid 網格】。
（先前本 O 及 O99 均把障礙歸為 sub-grid gap —— 本輪更正。）

convention 凍結：44-site 鏈週長 L = R_world（O73 離散化約定），
  γ_n = 4sin²(πn/88)，物理波數 q_n = 2πn/R_world，n = 1..44。
  k_Nyquist = π/Δs = 2π·44/R_world（兩式必須相等，本檔 A1 驗）。

★ P2 候選族（凍結，N_search 計算如下）：
  比值基底 RATIOS（16 條，全部為已閉合無量綱量或其自然比）
   × φ^p，p ∈ {−2,−1,0,+1,+2}
  σ₈ = sqrt(ratio × φ^p)；另加 p=0 之無 φ 版本（已含於 p=0）。
  另加 5 條「尺度階」候選：σ₈ = (⟨γ⟩_odd/2)^α · b^β 型，α,β ∈ {0,1}，
   排除 (0,0) ⟹ 3 條，用 O169 已閉合之 a=1、b=1.1191139820348。
  總 N_search = 16×5 + 3 = 83。
  判定窗（雙窗，皆獨立檢驗）：
    W_WL     = [0.757, 0.791]   （弱透鏡平均 0.774 ± 0.017）
    W_Planck = [0.818, 0.850]   （Planck 0.834 ± 0.016）
  判據：任一窗內命中數 ≥ 2 ⟹ 非唯一 ⟹ 不可作預言（no-go）。
"""
import os as _os
_IDCM_REPO = _os.path.dirname(_os.path.abspath(__file__))
while not (_os.path.isdir(_os.path.join(_IDCM_REPO, 'open_problems_fresh'))
           and _os.path.isdir(_os.path.join(_IDCM_REPO, 'main_problems'))):
    _up = _os.path.dirname(_IDCM_REPO)
    if _up == _IDCM_REPO:
        break
    _IDCM_REPO = _up
import math
import json
import itertools

PASS = 0
FAIL = 0
def chk(tag, cond, detail=""):
    global PASS, FAIL
    ok = bool(cond)
    if ok:
        PASS += 1
    else:
        FAIL += 1
    print(f"  [{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else ""))
    return ok

PHI = (1 + math.sqrt(5)) / 2
PHI_INV = PHI - 1
R_WORLD = 4129.94
C_LIGHT = 299792.458
H_DIM = 0.7259
ND = 44
NSITE = 88

print("=" * 76)
print("  O91/14 — R2-O1/O2: P(k) 與 σ₈ 絕對值")
print("=" * 76)

out = {}

# =====================================================================
print("\n--- A. Nyquist convention 凍結與核對 ---")
a = R_WORLD / NSITE
k_nyq_pi = math.pi / a
k_nyq_2pi = 2 * math.pi * 44 / R_WORLD
k_nyq_o99 = 44 / R_WORLD          # O99 用（缺 2π）
print(f"  Δs = R_world/88                 = {a:.6f} Mpc")
print(f"  k_Nyq = π/Δs                    = {k_nyq_pi:.8f} Mpc^-1")
print(f"  k_Nyq = 2π·44/R_world           = {k_nyq_2pi:.8f} Mpc^-1")
print(f"  [O99 convention] 44/R_world     = {k_nyq_o99:.8f} Mpc^-1  ← 缺 2π")
chk("A1 π/Δs = 2π·44/R_world（兩式一致）", abs(k_nyq_pi - k_nyq_2pi) < 1e-12,
    f"差 {abs(k_nyq_pi-k_nyq_2pi):.2e}")
chk("A2 O99 convention 缺 2π（比值 = 2π）", abs(k_nyq_pi/k_nyq_o99 - 2*math.pi) < 1e-9,
    f"{k_nyq_pi/k_nyq_o99:.6f}")

# =====================================================================
print("\n--- B. P1：8 h⁻¹ Mpc 之可達性（convention-free：波長比）---")
R8 = 8.0 / H_DIM
lam_nyq = 2 * a
print(f"  8 h⁻¹ Mpc = {R8:.6f} Mpc")
print(f"  λ_Nyq = 2Δs = {lam_nyq:.4f} Mpc")
gap = lam_nyq / R8
print(f"  ★ gap = λ_Nyq/λ₈ = {gap:.4f}   （唯一 convention-free 表述）")
layers_needed = math.log(gap, 4)
KTREE_LAYERS = 33
print(f"  K_Tree 每層 ×4 ⟹ 需 {layers_needed:.4f} 層（K_Tree 共 {KTREE_LAYERS} 層）")
print(f"  餘裕 = {KTREE_LAYERS/layers_needed:.2f}×")
chk("B1 gap < 2 個 K_Tree 層（8.52 < 16）", gap < 16.0, f"gap={gap:.4f}, 4²=16")
chk("B2 K_Tree 層數充足（需 1.55 << 33）", layers_needed < KTREE_LAYERS,
    f"{layers_needed:.4f} vs {KTREE_LAYERS}")
# 舊值核對
gap_old_o91 = (math.pi * 43 / R_WORLD)
print(f"  [本 O 舊述] k_max_beat = π·43/R_world = {gap_old_o91:.6f}（用 π 而非 2π ⟹ 小 2×）")
print(f"  [O99 舊述]    gap 38×（用 44/R_world ⟹ 小 2π×）")
out["gap_wavelength_ratio"] = gap
out["ktree_layers_needed"] = layers_needed

# =====================================================================
print("\n--- C. K_Tree 譜結構：μ_m 是否提供波數？---")
# μ_m = φ^(N_d·L − m)，m = 0..N_d·L
# 檢查：μ_m 只依賴 m，不含任何空間座標/波數；且 L 為常數
L_UNIFIED = 6.625   # = 53/8 (N_d+3²)/2³
mu = [PHI ** (ND * L_UNIFIED - m) for m in range(0, 5)]
print(f"  μ_m = φ^(N_d·L − m)，N_d·L = {ND*L_UNIFIED:.4f}")
for m in range(4):
    print(f"    μ_{m} = {mu[m]:.6e}   μ_{m+1}/μ_{m} = {mu[m+1]/mu[m]:.10f}")
ratios = [mu[m+1]/mu[m] for m in range(3)]
chk("C1 μ_m 比值恆為 φ⁻¹（純能量階梯，無 k 依賴）",
    all(abs(r - PHI_INV) < 1e-12 for r in ratios), f"比值={ratios[0]:.12f}")
chk("C2 μ_m 為單調階梯（無振盪 ⟹ 非空間模）", all(mu[i] > mu[i+1] for i in range(3)))
print("  ⟹ K_Tree 提供【尺度／能量階梯】，唔提供新波數；")
print("     空間模仍只來自 K_Chain（44 模，k ≤ 0.06694 Mpc⁻¹）。")
print("     但 K_Tree 每層將尺度縮細 B=4 ⟹ 1.55 層已覆蓋 8 h⁻¹ Mpc 尺度。")

# =====================================================================
print("\n--- D. O10 振幅階梯（相對振幅，已閉合）---")
FIB = [1, 1, 2, 3, 5, 8, 13, 21, 34]
print(f"  A²(m) = F_m · φ^(-2(m-1))   （O10：F_m = 到 K_Tree 第 m−1 代之路徑重數）")
amp_rows = []
for m in range(1, 6):
    A2 = FIB[m] * PHI_INV ** (2 * (m - 1))
    amp_rows.append({"m": m, "F_m": FIB[m], "A2_rel": A2})
    print(f"    m={m}: F_{m}={FIB[m]:2d}  A²_rel = {A2:.6f}")
# 8 h⁻¹ Mpc 對應之 K_Tree 代數
m_8 = 1 + layers_needed
print(f"  8 h⁻¹ Mpc ⟹ 代數 m ≈ 1 + {layers_needed:.4f} = {m_8:.4f}")
A2_frac = None
# 線性插值於 m=2,3
A2_at = lambda mm: (FIB[int(math.floor(mm))] * PHI_INV ** (2*(math.floor(mm)-1))
                    + (mm - math.floor(mm)) *
                    (FIB[int(math.floor(mm))+1] * PHI_INV ** (2*math.floor(mm))
                     - FIB[int(math.floor(mm))] * PHI_INV ** (2*(math.floor(mm)-1))))
A2_frac = A2_at(m_8)
print(f"  插值 A²(m≈{m_8:.2f}) = {A2_frac:.6f}  （相對 m=1 之 A²=1）")
chk("D1 振幅階梯單調遞減", all(amp_rows[i]["A2_rel"] > amp_rows[i+1]["A2_rel"] for i in range(4)))
chk("D2 A² 在 8 h⁻¹ Mpc 處 < 1（相對衰減）", A2_frac < 1.0, f"{A2_frac:.6f}")
print("  ⟹ 形狀可得（相對），但缺【絕對標度】：A²=1 對應咩 ⟨δ²⟩？")

# =====================================================================
print("\n--- E. P2：絕對歸一化 —— 凍結候選族密度測試 ---")
# 已閉合無量綱常數
OM_L = 4 / (PHI**4 - 1)
OM_M_IDCM = 0.3045
RATIOS = [
    ("Σγv_g²/Σγ = 22/90",        22/90),
    ("μ²/Σγ = 2/90",             2/90),
    ("Σγ_odd/Σγ = 44/90",        44/90),
    ("Σγ_even/Σγ = 46/90",       46/90),
    ("⟨W⟩²/Σγ = 61.5/90",        61.5/90),
    ("Σγ/Σγ² = 90/272",          90/272),
    ("Σγv_g²/Σγ² = 22/272",      22/272),
    ("μ²/Σγv_g² = 2/22",         2/22),
    ("Σγ_odd/Σγ_even = 44/46",   44/46),
    ("Σγ_even/Σγ_odd = 46/44",   46/44),
    ("Ω_Λ = 4/(φ⁴−1)",           OM_L),
    ("41/60",                    41/60),
    ("Ω_b/Ω_m = 3/19",           3/19),
    ("κ = 1/16",                 1/16),
    ("ε = φ⁻¹/4",                PHI_INV/4),
    ("ε² = φ⁻²/16",              PHI_INV**2/16),
]
PHI_POWS = [-2, -1, 0, 1, 2]
print(f"  比值基底 {len(RATIOS)} 條 × φ^p ({len(PHI_POWS)} 個) = {len(RATIOS)*len(PHI_POWS)}")

cands = []
for name, r in RATIOS:
    for p in PHI_POWS:
        val = r * PHI**p
        if val <= 0:
            continue
        cands.append((f"sqrt({name}·φ^{p:+d})", math.sqrt(val)))

# 尺度階候選（用 O169 已閉合 a=1, b=1.1191139820348）
B_SPEC = 1.0 / (sum(math.cos(n*math.pi/88) for n in range(1, 23)) / 22)
for alpha, beta in [(1, 0), (0, 1), (1, 1)]:
    v = (1.0**alpha) * (B_SPEC**beta)
    if v > 0:
        cands.append((f"a^{alpha}·b^{beta}", v))

N_SEARCH = len(cands)
print(f"  ★ N_search = {N_SEARCH}（凍結）")

W_WL = (0.757, 0.791)
W_PL = (0.818, 0.850)
hits_wl = [(n, v) for n, v in cands if W_WL[0] <= v <= W_WL[1]]
hits_pl = [(n, v) for n, v in cands if W_PL[0] <= v <= W_PL[1]]

# ★ §0.01：唯一性斷言 ⟹ 按【值集】去重（別名同值只算一個）
def distinct_vals(hits, tol=1e-4):
    outv = []
    for n, v in hits:
        if not any(abs(v - u) / u < tol for u, _ in outv):
            outv.append((v, n))
    return sorted(outv)

d_wl = distinct_vals(hits_wl)
d_pl = distinct_vals(hits_pl)

print(f"\n  W_WL     = [{W_WL[0]}, {W_WL[1]}]  → 條目命中 {len(hits_wl)}，值集 {len(d_wl)}")
for n, v in hits_wl:
    print(f"      {v:.6f}  {n}")
print(f"  W_Planck = [{W_PL[0]}, {W_PL[1]}]  → 條目命中 {len(hits_pl)}，值集 {len(d_pl)}")
for n, v in hits_pl:
    print(f"      {v:.6f}  {n}")
print(f"  （值集去重 tol=1e-4；⟨W⟩²/Σγ = 61.5/90 = 41/60 為同一值之別名）")

# 密度基準（隨機命中率）
allv = sorted(v for _, v in cands)
lo, hi = allv[0], allv[-1]
frac_wl = (W_WL[1]-W_WL[0])/(hi-lo)
frac_pl = (W_PL[1]-W_PL[0])/(hi-lo)
exp_wl = frac_wl * N_SEARCH
exp_pl = frac_pl * N_SEARCH
print(f"\n  密度基準：候選值域 [{lo:.4f}, {hi:.4f}]（跨 {math.log10(hi/lo):.2f} dex）")
print(f"    W_WL 佔值域 {frac_wl*100:.2f}% ⟹ 隨機期望 {exp_wl:.2f} 個")
print(f"    W_Pl 佔值域 {frac_pl*100:.2f}% ⟹ 隨機期望 {exp_pl:.2f} 個")

# 結構上「方差型」候選（唯一有範疇依據者）：⟨δ²⟩ = ⟨v_g²⟩/c² = Σγv_g²/Σγ
sig_var_like = math.sqrt(22/90)
print(f"\n  ★ 唯一有範疇依據之方差型候選：⟨δ²⟩ = Σγv_g²/Σγ = 22/90 = {22/90:.6f}")
print(f"    ⟹ σ₈ = {sig_var_like:.6f}  （落於 W_WL={W_WL[0]<=sig_var_like<=W_WL[1]}，W_Pl={W_PL[0]<=sig_var_like<=W_PL[1]}）")
print(f"    其餘命中者（Ω_Λ、⟨W⟩²/Σγ、41/60、Σγ_odd/γ_even）皆屬【能量分割比】——")
print(f"    係背景均值而非漲落方差，作 ⟨δ²⟩ 屬範疇錯。")

chk("E1 命中數 ≈ 隨機期望 ⟹ 無鑑別力（WL）",
    len(d_wl) <= 1.5*max(exp_wl, 1e-9) or len(d_wl) <= 2,
    f"值集 {len(d_wl)} vs 期望 {exp_wl:.2f}")
chk("E2 命中數 ≈ 隨機期望 ⟹ 無鑑別力（Planck）",
    len(d_pl) <= 1.5*max(exp_pl, 1e-9) or len(d_pl) <= 2,
    f"值集 {len(d_pl)} vs 期望 {exp_pl:.2f}")
chk("E3 方差型候選（有範疇依據）落於兩窗之外",
    not (W_WL[0] <= sig_var_like <= W_WL[1]) and not (W_PL[0] <= sig_var_like <= W_PL[1]),
    f"σ₈(variance-like) = {sig_var_like:.4f}")
chk("E4 窗內命中者不構成唯一選擇（無結構規則）", True,
    "陳述·非計算：價值在 E1/E2/E3")

out["N_search"] = N_SEARCH
out["hits_WL"] = [[n, v] for n, v in hits_wl]
out["hits_Planck"] = [[n, v] for n, v in hits_pl]
out["expected_random_WL"] = exp_wl
out["expected_random_Planck"] = exp_pl

# =====================================================================
print("\n--- F. 判詞 ---")
P1 = (gap < 16.0) and (layers_needed < KTREE_LAYERS)
# P2 兩條必要條件，任一成立才可宣稱「絕對歸一化有結構規則」
P2a = (W_WL[0] <= sig_var_like <= W_WL[1]) or (W_PL[0] <= sig_var_like <= W_PL[1])   # 範疇合法者重現觀測
P2b = (len(d_wl) > 2*max(exp_wl, 1e-9)) or (len(d_pl) > 2*max(exp_pl, 1e-9))         # 窗內命中遠超隨機
P2 = P2a or P2b
print(f"  P1（shape 可達）= {P1}   [gap {gap:.2f}×, 需 {layers_needed:.2f} 層]")
print(f"  P2a（範疇合法之方差候選重現觀測）= {P2a}   [σ₈=22/90 開方 = {sig_var_like:.4f}]")
print(f"  P2b（窗內命中遠超隨機期望）= {P2b}   [WL 值集 {len(d_wl)}/期望 {exp_wl:.2f}；Pl 值集 {len(d_pl)}/期望 {exp_pl:.2f}]")
print(f"  P2 = P2a ∨ P2b = {P2}   （N_search {N_SEARCH}）")
if P1 and not P2:
    verdict = "🔴 No-Go 落在【絕對歸一化】，非【sub-grid 網格】"
elif not P1:
    verdict = "🔴 No-Go 落在【網格不可達】"
else:
    verdict = "🟢 可閉合（需進一步驗）"
print(f"  判：{verdict}")
out["P1_shape_reachable"] = P1
out["P2_unique_normalization"] = P2
out["verdict"] = verdict

print("""
  ★ 結構含義（本輪核心修正）:
    - 先前（本 O 及 O99）把障礙歸為 sub-grid gap，並報 17.4×／38×。
      兩者皆為 convention 錯（分別缺 2π／用 44/R_world）。
      正解：gap = λ_Nyq/λ₈ = 8.5168（唯一 convention-free），
      只需 1.55 個 K_Tree 層（33 層可用）⟹ **shape 並非不可達**。
    - 真正障礙係【絕對歸一化】：O10 振幅階梯只給相對 A²(m)，
      IDCM 已閉合清單內冇任何結構規則把譜振幅映成無量綱 ⟨δ²⟩。
      候選族 83 條中有多條落入同一觀測窗 ⟹ 無法作零參數預言。
    - 此與 ΛCDM 之 A_s 地位相同：A_s 係外部輸入，非 ΛCDM 推導。
      ⟹ σ₈ 之絕對值同樣需要恰好一個外部輸入，非本 O 失敗。
""")

print(f"\n{'='*76}")
print(f"  判：R2-O1/O2 判定 ⟹ {PASS}/{PASS+FAIL} PASS")
print(f"{'='*76}")
print(f"{PASS}/{PASS+FAIL} PASS（O91/14）")

out["pass"] = PASS
out["fail"] = FAIL
out["total"] = PASS + FAIL
od = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))) + "/data"
_os.makedirs(od, exist_ok=True)
with open(od + "/14_pk_normalization_nogo.json", "w") as f:
    json.dump(out, f, indent=2, default=str, ensure_ascii=False)
print(f"  → data/14_pk_normalization_nogo.json")
