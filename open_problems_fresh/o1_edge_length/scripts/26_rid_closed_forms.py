#!/usr/bin/env python3
"""26_rid_closed_forms.py — O1 殘留攻堅：RID 軸角三閉式 + θ(α) 等價恆等式
================================================================================
本輪殘留：`24`/`25` 只給 3-5 軸角數值（37.377322356，RID 偏轉後分裂）；
「理想 RID（|G|=60，無 chiral 偏轉）」三對軸角是否有 φ 閉式 — 未答。

結果（三閉式，全部零參數）：
  3-5 : arccos( φ² / √(3(φ+2)) )                = 37.3773681406496956°
  3-2 : arccos( φ / √3 )                        = 20.9051574478892990°
  5-2 : arccos( √((5+√5)/10) )                  = 31.7174744114610053°
推導：軸方向取 icosahedral 基元 —
  3-fold = cube 頂點 (±1,±1,±1)/√3（= icosa 面法向）
  5-fold = icosa 頂點 (0,±1,±φ) 循環（12）
  2-fold = icosa 邊中點（30；edge 角 63.4349° 篩出）
cos(3-5) = (1+φ)/√(3(1+φ²)) = φ²/√(3(φ+2))      [1+φ=φ², 1+φ²=φ+2]
cos(3-2) = φ/√3
cos(5-2) = √((5+√5)/10) = 半 edge 角

另驗：θ(α,δ) = arccos(cos²δ + sin²δ cos α) ≡ 2·arcsin(sin(α/2)·sin δ)
"""
from mpmath import mp, mpf, sqrt, acos, degrees, radians, sin, cos, asin

mp.dps = 50
phi = (1 + sqrt(5)) / 2


def nrm(v):
    l = sqrt(sum(mpf(x) ** 2 for x in v))
    return tuple(mpf(x) / l for x in v)


def ang(a, b):
    return degrees(acos(max(mpf(-1), min(mpf(1), sum(x * y for x, y in zip(a, b))))))


A3 = [nrm((sx, sy, sz)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
A5 = ([nrm((0, s, t * phi)) for s in (-1, 1) for t in (-1, 1)] +
      [nrm((s, t * phi, 0)) for s in (-1, 1) for t in (-1, 1)] +
      [nrm((t * phi, 0, s)) for s in (-1, 1) for t in (-1, 1)])

# 2-fold 軸 = icosa 邊中點（30 條邊；邊角 = 63.43494882292201°）
i2 = [nrm([A5[i][k] + A5[j][k] for k in range(3)])
      for i in range(12) for j in range(i + 1, 12)
      if abs(ang(A5[i], A5[j]) - mpf("63.43494882292201")) < mpf("0.01")]

CLOSED = [
    ("3-5", min(ang(a, b) for a in A3 for b in A5),
     degrees(acos(phi ** 2 / sqrt(3 * (phi + 2)))), "arccos(φ²/√(3(φ+2)))"),
    ("3-2", min(ang(a, b) for a in A3 for b in i2),
     degrees(acos(phi / sqrt(3))), "arccos(φ/√3)"),
    ("5-2", min(ang(a, b) for a in A5 for b in i2),
     degrees(acos(sqrt((5 + sqrt(5)) / 10))), "arccos(√((5+√5)/10))"),
]

print("=" * 78)
print("O1 26 — RID 軸角三閉式（理想 A₅ 幾何，零自由參數）")
print("=" * 78)
print(f"軸數：3-fold {len(A3)} · 5-fold {len(A5)} · 2-fold(邊中點) {len(i2)}")
ok = 0
for name, geo, cl, expr in CLOSED:
    d = abs(geo - cl)
    hit = d < mpf("1e-25")
    ok += hit
    print(f"  {name}  geo={mp.nstr(geo, 26)}  closed={expr}")
    print(f"        diff={mp.nstr(d, 5)}  {'✅' if hit else '❌'}")
print(f"閉式驗證：{ok}/3")

print("\n[2] θ(α,δ) 等價恆等式 arccos(cos²δ+sin²δcos α) ≡ 2·arcsin(sin(α/2)·sin δ)")
for d, a in (("15.108501360", 120), ("22.650952532", 72), ("13.045660302", 180)):
    dd = mpf(d)
    lhs = degrees(acos(cos(radians(dd)) ** 2 + sin(radians(dd)) ** 2 * cos(radians(mpf(a)))))
    rhs = degrees(2 * asin(sin(radians(mpf(a)) / 2) * sin(radians(dd))))
    print(f"  δ={d} α={a}: lhs={mp.nstr(lhs, 18)}  diff={mp.nstr(abs(lhs-rhs), 3)}")

print("\n[3] RID 實際（chiral 偏轉 2.6722°）vs 理想")
import json
L2 = json.load(open(__file__.rsplit("/scripts/", 1)[0] + "/data/l2_independent_verify.json"))
rid35 = mpf(L2["derived"]["rid_axis_3_5_angle_deg"])
print(f"  RID 3-5 min = {mp.nstr(rid35, 12)}  (分裂值 37.3773/37.3774)")
print(f"  理想閉式    = {mp.nstr(CLOSED[0][2], 12)}")
print(f"  差          = {mp.nstr(rid35 - CLOSED[0][2], 5)}°  (偏轉一階分裂)")
print("\n" + "=" * 78)
print("結論：三對軸角全部有 φ 閉式；θ(α,δ) 兩式恆等（diff<1e-20）；")
print("      RID 偏轉把 3-5 理想值 37.377368 分裂成 37.3773/37.3774。")
print("=" * 78)
