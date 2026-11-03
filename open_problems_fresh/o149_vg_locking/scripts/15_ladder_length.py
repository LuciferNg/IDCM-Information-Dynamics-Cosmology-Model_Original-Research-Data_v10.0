#!/usr/bin/env python3
"""O149 script 15 — 階梯長度先驗化：受抑制元素普查
=====================================================
目標: 檢查「階梯長度 = 2」係唔係由結構推出 (而非觀測反推)。

關鍵檢查: CKM 有幾多個獨立受抑制量? 若 k-ladder 2 級要對應
「受抑制量數目」, 兩者必須一致。用 PDG CKM 矩陣全部 9 元素普查。
"""
import math, json, os
import mpmath as mp
mp.mp.dps = 40
PI = mp.pi
F=[0,1,1,2,3,5,8,13,21,34,55,89,144]
def w(n): return 2*mp.sin(PI*n/88)
def beat(a,b): return abs(w(a)-w(b))

floor_loose = float(mp.sin(PI/176))
floor_tight = float(mp.sin(PI/176)/mp.cos(3*PI/176))

print("="*84)
print("1. CKM 全部元素 vs v_g floor")
print("="*84)
# PDG 2024 絕對值 (central)
CKM = {
 "V_ud": 0.97373, "V_us": 0.22501, "V_ub": 0.00369,
 "V_cd": 0.22100, "V_cs": 0.98740, "V_cb": 0.04182,
 "V_td": 0.00860, "V_ts": 0.04150, "V_tb": 0.99915,
}
print(f"  floor (loose) = sin(π/176) = {floor_loose:.6f}")
print(f"  floor (tight) = {floor_tight:.6f}")
print()
under=[]
for k,v in CKM.items():
    flag = "🔴 <floor" if v < floor_loose else ""
    print(f"  |{k}| = {v:.6f}  {flag}")
    if v < floor_loose: under.append(k)
print()
print(f"  ⟹ < floor 嘅元素: {under}  (共 {len(under)} 個)")

print()
print("="*84)
print("2. 獨立性分類")
print("="*84)
print("""  CKM 么正矩陣 3×3, 獨立參數 = 4 (θ₁₂, θ₂₃, θ₁₃, δ)。
  「元素」同「角」唔係全部獨立:
    |V_ub| ≈ sinθ₁₃  (同一參數, §17 已證)
    |V_td| ≈ sinθ₁₃ × 某組合 (與 θ₁₂,θ₂₃,δ 相關但唔等於 sinθ₁₃)
    |V_ts| ≈ |V_cb|
  數法:
    (i)  元素層: |V_ub|, |V_td| 兩個 < floor
    (ii) 角層:   sinθ₁₃ 一個 < floor
    (iii) 數值層: sinθ₁₃, |V_ub|, |V_td| 三個 < floor (但首兩個係同一參數)
  ⟹ 「受抑制量數目」冇唯一答案 — 取決於數法 (1/2/3)。""")

print()
print("="*84)
print("3. 各 m 嘅階梯預言 vs 受抑制數目")
print("="*84)
print("  m  | 級數 | 各級 g_k        | <floor 數 | 對應")
for m in (0,3,6):
    vals=[]
    for k in range(2, 40):
        if k+m >= len(F): break
        s,d = 43-k, F[k+m]
        if d<=0 or (s-d)%2: continue
        a=(s-d)//2
        if a<1 or a+d>44: continue
        vals.append((k, float(beat(44-k,44-k+1)/beat(a,a+d))))
    n_under = sum(1 for _,v in vals if v < floor_loose)
    vtxt = ", ".join(f"k{k}={v:.5f}" for k,v in vals[:5])
    print(f"  {m}  | {len(vals):4d} | {vtxt:<40} | {n_under:9d} |")
print()
print("  觀測: 元素層 2 個 (V_ub, V_td) / 角層 1 個 / 數值層 3 個")
print("  ⟹ m=6 給 2 個 <floor 值; m=3 給 3 個; m=0 給更多")
print()
print("  ⚠️ 但 m=6 嘅 2 個值 (k=2,3) 都對應 V_ub sector (sinθ₁₃ 同 |V_ub|),")
print("     唔包括 V_td。所以『2 級 ↔ 2 個受抑制元素』係錯配:")
print("       m=6 2 級 = 1 個元素 (V_ub) 嘅 2 種表示")
print("       觀測 2 個元素 = V_ub + V_td")
print("     ⟹ V_td 係 k-ladder 未覆蓋嘅第三個受抑制量 → docs §十 #2 已標 🔴")

print()
print("="*84)
print("4. 判定")
print("="*84)
print("""  「階梯長度 = 2」先驗化 失敗（本輪）:
    - 結構給 k=2,3 (2 級) 係 N_d=44 + m=6 嘅算術後果 ✅
    - 但「為何係 2 級而非 3 級」冇得到獨立結構理由:
        * 觀測受抑制量數目冇唯一答案 (1/2/3 視乎數法)
        * m=6 嘅 2 級對應「1 參數 2 表示」, 唔係「2 個元素」
        * V_td (0.0086 < floor) 未被覆蓋 → 若嚴格按元素數, 應該 3 級
    ⟹ 「階梯長度=2」仍然係觀測/表示選擇嘅輸入, 未能純先驗化。
    ⟹ 反而暴露一個更清晰嘅缺口: V_td 應該佔第三級, 但 k-ladder 第三級由
       Fib 邊界禁止 (k=4 → F₁₀=55>39)。呢個「禁止」同「V_td 存在」嘅張力
       就係第三機制問題嘅本質。""")

out = os.path.join(os.path.dirname(__file__), "..", "data", "15_ladder_length.json")
with open(out,"w") as f:
    json.dump({"floor_loose":floor_loose,"floor_tight":floor_tight,
               "ckm_under_floor":under,
               "counting":{"element":2,"angle":1,"numeric":3},
               "m_levels":{m:{"n":len([1 for k in range(2,40) if k+m<len(F)
                                      and F[k+m]>0 and (43-k-F[k+m])%2==0
                                      and (43-k-F[k+m])//2>=1
                                      and (43-k-F[k+m])//2+F[k+m]<=44]),
                                "n_under_floor":sum(1 for k in range(2,40) if k+m<len(F)
                                      and F[k+m]>0 and (43-k-F[k+m])%2==0
                                      and (43-k-F[k+m])//2>=1
                                      and (43-k-F[k+m])//2+F[k+m]<=44
                                      and float(beat(44-k,44-k+1)/beat((43-k-F[k+m])//2,(43-k-F[k+m])//2+F[k+m]))<floor_loose)}
                           for m in (0,3,6)},
               "verdict":"ladder length 2 not prior-derived; V_td is the missing 3rd level"},
              f, indent=2)
print(f"\n結果: {out}")