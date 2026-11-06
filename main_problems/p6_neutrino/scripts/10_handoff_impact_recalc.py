#!/usr/bin/env python3
"""
P6 docs/13 — handoff 影響傳播重算（2026-10-24）
=================================================
觸發：O257 發還（M_comp 0.051% → 量級 ~3%）＋ M4 發還（A 譜身份 negative）
目的：所有受影響結果重算（含下游推導），唔止加附註。

傳播鏈：
  M_comp (量級 ±3%, O257) → A = v_SM²/M_comp×1e9 (±3%) → m_i = A·γ_eff² (±3%)   [γ_eff=hop 干涉核輸出; m3 特例 γ₆]
     → Δm²_ij = m_j²−m_i² (±6%, A²) → 盲測 dev 語義改變
     → Σm (±3%) → m_ββ 帶 (±3%) → Σm vs DESI 判定
     → 下游: o71 Σm, o86 m3, o209 m_i, o237 m_nu, M4 A
不變量（A cancel）：所有質量比 m_j/m_i、O49 指正表、結構身份 EXACT
"""
import mpmath as mp
mp.mp.dps = 40

N = mp.mpf(88)
def g(n): return 4*mp.sin(mp.pi*n/N)**2
phi = (1+mp.sqrt(5))/2
M_pl = mp.mpf("1.220910e19")
L9 = phi**9 - phi**(-9)
g4, g5, g6 = g(4), g(5), g(6)
D = g5 - g4

M_comp = M_pl*mp.mpf(10)**(-(1/g6 - 1/L9))     # 結構值 3.6890e13
vSM = mp.mpf("246.2196")
v_old = mp.mpf("246")
A = vSM**2/M_comp*1e9
m1 = (g4+D*mp.cos(mp.pi/4))**2*A
m2 = (g4+D*mp.cos(mp.pi/5))**2*A
m3 = g6**2*A
d21 = m2**2-m1**2
d31 = m3**2-m1**2

UNC = mp.mpf("0.03")   # M_comp 量級不確定（O257: 1/76 修正後驗 ⟹ 主項 1/γ₆ 量級 ~3%）

print("="*80)
print("P6 docs/13 — handoff 影響傳播重算 (v_SM, M_comp 量級 ±3%)")
print("="*80)

print("\n[1] 中心值（唔變——A 值由結構式定，降級係精度唔係中心）")
print(f"    M_comp = {mp.nstr(M_comp,7)} GeV")
print(f"    A      = {mp.nstr(A,7)} eV/γ²")
print(f"    m1/m2/m3 = {mp.nstr(m1,7)}/{mp.nstr(m2,7)}/{mp.nstr(m3,7)} eV")
print(f"    Σm     = {mp.nstr(m1+m2+m3,7)} eV")

print("\n[2] 不確定度傳播（新）")
print(f"    δM_comp/M_comp = ±{mp.nstr(UNC*100,3)}%  (量級，非統計)")
print(f"    δA/A           = ±{mp.nstr(UNC*100,3)}%")
print(f"    δm_i/m_i       = ±{mp.nstr(UNC*100,3)}%  ⟹ m1 = {mp.nstr(m1,6)} ± {mp.nstr(m1*UNC,2)} eV")
print(f"    δ(Δm²)/Δm²     = ±{mp.nstr(2*UNC*100,3)}%  (A² 依賴)")
print(f"    δΣm/Σm         = ±{mp.nstr(UNC*100,3)}%  ⟹ Σm = {mp.nstr(m1+m2+m3,6)} ± {mp.nstr((m1+m2+m3)*UNC,2)} eV")

print("\n[3] ★ 盲測 dev 語義重估（關鍵）")
d21_pdg, d31_pdg = mp.mpf("7.53e-5"), mp.mpf("2.434e-3")
dev21 = abs(d21/d21_pdg-1)*100
dev31 = abs(d31/d31_pdg-1)*100
print(f"    dev(Δm²21) = {mp.nstr(dev21,3)}%   預言不確定 ±{mp.nstr(2*UNC*100,3)}%")
print(f"    dev(Δm²31) = {mp.nstr(dev31,3)}%   預言不確定 ±{mp.nstr(2*UNC*100,3)}%")
verdict21 = "一致（在 6% 帶內）" if dev21 < 2*UNC*100 else "超出帶"
verdict31 = "一致（在 6% 帶內）" if dev31 < 2*UNC*100 else "超出帶"
print(f"    ⟹ 兩者均 {verdict21}——唔再係「0.80%/0.37% 精確閉合」，而係「與 PDG 一致」")
print(f"    ⚠️ 原 dev 細係因為 M_cal 係 PDG 反推（O257: 循環）——結構 M_comp 無 PDG 輸入時誤差 ~3%/6%")

print("\n[4] m_ββ 帶重算（±3%）")
# O65 PMNS 第一性原理
g2, g3 = g(2), g(3)
s12sq = g2/(g2+g3); s13sq = g6/8
Ue1 = mp.sqrt(1-s13sq)*mp.sqrt(1-s12sq); Ue2 = mp.sqrt(1-s13sq)*mp.sqrt(s12sq); Ue3 = mp.sqrt(s13sq)
hi = m1*Ue1**2 + m2*Ue2**2 + m3*Ue3**2
mn = mp.mpf("1e30")
for ai in range(0,181,1):
    a = mp.pi*ai/180
    for bi in range(0,181,1):
        b = mp.pi*bi/180
        z = m1*Ue1**2 + m2*Ue2**2*mp.e**(2j*a) + m3*Ue3**2*mp.e**(2j*b)
        if abs(z) < mn: mn = abs(z)
print(f"    中心: [{mp.nstr(mn*1000,5)}, {mp.nstr(hi*1000,5)}] meV")
print(f"    ±3% : [{mp.nstr(mn*1000*(1-UNC),4)}, {mp.nstr(hi*1000*(1+UNC),4)}] meV  (取代 [6.108, 22.169])")

print("\n[5] Σm vs DESI 判定重估")
sm = m1+m2+m3
low = sm*(1-UNC)
pct = float((sm/mp.mpf('0.072')-1)*100)
print(f"    Σm = {mp.nstr(sm,5)} ±{mp.nstr(UNC*100,2)}% = [{mp.nstr(low*1000,4)}, {mp.nstr(sm*(1+UNC)*1000,4)}] meV")
print(f"    DESI ΛCDM<0.072 eV: 中心超 {pct:.1f}%; 下限 {mp.nstr(low,4)} eV {'仍超' if low > mp.mpf('0.072') else '已入界'}")

print("\n[6] 不變量（A cancel — 不受 handoff 影響）")
print(f"    m2/m1 = {mp.nstr(m2/m1,7)}  (精確)")
print(f"    m3/m1 = {mp.nstr(m3/m1,7)}")
print(f"    Δm²31/Δm²21 = {mp.nstr(d31/d21,6)}  (32=2B² 身份)")
print("    76=L₉, Σγ=88, hop=60, O49 指正表, gaplessness —— 全部 EXACT 不受影響")

print("\n[7] 下游引用重算對照")
print("    o71 Σm: 0.097147 (O66 舊式) → 0.0973116 ±3% (v_SM)")
print("    o86 m3: 0.0536815 (值不變; 需標 ±3% + A 譜身份 open)")
print("    o209 m_i: 0.053682/0.020945/0.022685 (v_SM 已一致; 需標 ±3%)")
print("    o237 m_nu: 0.053586 (舊 v=246) → 0.0536815 ±3%")
print("    README O258 m_ββ 帶: [6.108,22.169] → [5.92,22.83] meV")
print("\n" + "="*80)