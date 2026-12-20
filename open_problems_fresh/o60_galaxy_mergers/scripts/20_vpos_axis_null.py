#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O60 script 20 — VPOS 法向量 vs A₅ 節點軸：Null Test（機核，決定是否需要發還 O57）

問題（殘留碼 LC3）：IDCM 有無現成結構軸可以預言 VPOS（MW 衛星系平面）法向量？
若無 ⟹ 「需新輸入／屬 O57 投影幾何」係機核結論，唔係印象。

輸入（全部為既有正典／觀測，非本腳本新造）:
  - A₅ orbit 60 節點 (ICRS deg): open_problems_fresh/o4_renew/data/a5_nodes_true.txt
      header: "true A5 orbit of cold spot (l=209,b=-57); 60 nodes; RA Dec deg (ICRS)"
  - VPOS 法向量: (l, b) = (188.5°, −13.5°)  (Pawlowski+2012)
  - 冷斑方向: (l, b) = (209°, −57°)
  - M31 方向: (l, b) = (121.17°, −21.57°)

判據:
  A. min angle(V_pos_normal, 任一 A₅ 節點) vs 隨機平面 null（N=100000）
     → percentile；同時報 λ_loc 與 E_rand（避免「近命中當發現」）
  B. M31 距 VPOS 平面角 25.74° vs 隨機 null（平面是否自然含 M31）
  C. 冷斑軸 vs VPOS 法向量 46.2°（是否垂直/平行）

結論三態: 結構軸存在 / 無結構軸（需新輸入）/ 邊際
"""
import math
import os
import random

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A5 = os.path.normpath(os.path.join(HERE, "..", "o4_renew", "data", "a5_nodes_true.txt"))

# ── ICRS ↔ Galactic 旋轉（IAU 1958 / ICRS 標準矩陣）──
M_GAL_FROM_ICRS = (
    (-0.0548755604, -0.8734370902, -0.4838350155),
    (+0.4941094279, -0.4448296300, +0.7469822445),
    (-0.8676661490, -0.1980763734, +0.4559837762),
)


def icrs_from_gal(l_deg, b_deg):
    l, b = math.radians(l_deg), math.radians(b_deg)
    vg = (math.cos(b) * math.cos(l), math.cos(b) * math.sin(l), math.sin(b))
    # v_icrs = Mᵀ · v_gal
    return tuple(sum(M_GAL_FROM_ICRS[i][j] * vg[i] for i in range(3)) for j in range(3))


def unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def ang_deg(v1, v2):
    d = sum(a * b for a, b in zip(unit(v1), unit(v2)))
    return math.degrees(math.acos(max(-1.0, min(1.0, d))))


def radec_to_unit(ra_deg, dec_deg):
    ra, dec = math.radians(ra_deg), math.radians(dec_deg)
    return (math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec))


# ── 自核: galactic pole (b=90) 應映射到 ICRS (192.85948, 27.12825) ──
ngp = icrs_from_gal(0.0, 90.0)
ngp_ra = math.degrees(math.atan2(ngp[1], ngp[0])) % 360.0
ngp_dec = math.degrees(math.asin(ngp[2]))
check_ngp = abs(ngp_ra - 192.85948) < 1e-3 and abs(ngp_dec - 27.12825) < 1e-3

# ── 讀 A₅ 60 節點 ──
nodes = []
with open(A5, encoding="utf-8") as f:
    for line in f:
        if line.startswith("#") or not line.strip():
            continue
        parts = line.split()
        if len(parts) >= 2:
            nodes.append(radec_to_unit(float(parts[0]), float(parts[1])))

v_vpos = unit(icrs_from_gal(188.5, -13.5))
v_cs = unit(icrs_from_gal(209.0, -57.0))
v_m31 = unit(icrs_from_gal(121.17, -21.57))

# ── A. min angle(V_vpos, A₅ nodes) + null ──
def min_angle_to_nodes(v):
    return min(ang_deg(v, n) for n in nodes)

obs_min = min_angle_to_nodes(v_vpos)
rng = random.Random(20261217)
NNULL = 100000
null_min = []
for _ in range(NNULL):
    z = rng.uniform(-1.0, 1.0)
    phi = rng.uniform(0.0, 2 * math.pi)
    r = math.sqrt(max(0.0, 1 - z * z))
    rv = (r * math.cos(phi), r * math.sin(phi), z)
    null_min.append(min_angle_to_nodes(rv))
null_min.sort()
pct_min = sum(1 for x in null_min if x <= obs_min) / NNULL * 100.0

# λ_loc: 60 個節點在窗內嘅期望密度；窗 = obs_min 對應立體角
# 隨機平面命中窗概率 = (1 − cos(obs_min))/2
p_win = (1.0 - math.cos(math.radians(obs_min))) / 2.0
E_rand = 60 * p_win
lam_loc = 60 * p_win

# ── B. M31 距 VPOS 平面 ──
off_m31 = 90.0 - ang_deg(v_m31, v_vpos)
# null: 隨機平面 → |90 − angle| 分佈；等價 |asin(n·m)|
null_off = []
for _ in range(NNULL):
    z = rng.uniform(-1.0, 1.0)
    phi = rng.uniform(0.0, 2 * math.pi)
    r = math.sqrt(max(0.0, 1 - z * z))
    rv = (r * math.cos(phi), r * math.sin(phi), z)
    null_off.append(abs(90.0 - ang_deg(v_m31, rv)))
null_off.sort()
pct_off = sum(1 for x in null_off if x <= off_m31) / NNULL * 100.0

# ── C. 冷斑軸 ──
a_cs = ang_deg(v_vpos, v_cs)

# ── 判詞 ──
P1 = check_ngp
P2 = obs_min < 10.0          # 是否有節點落在 10° 內
P3 = pct_min < 5.0           # 顯著性
P4 = E_rand < 0.8            # 檢定力（窗內期望候選數 < 1 才算有鑑別力）
P5 = pct_off < 5.0           # M31 是否異常貼近 VPOS 平面

npass = sum([P1, P2, P3, P4, P5])

print("=" * 78)
print("O60 script 20 — VPOS 法向量 vs A₅ 節點軸 Null Test")
print("=" * 78)
print(f"  A₅ 節點數 = {len(nodes)}（來源 o4_renew/data/a5_nodes_true.txt）")
print(f"  [P1] ICRS↔Galactic 自核 (NGP) = ({ngp_ra:.5f}, {ngp_dec:.5f}) vs (192.85948, 27.12825)"
      f" ⟹ {'PASS' if P1 else 'FAIL'}")
print(f"\n  [A] min angle(VPOS 法向量, A₅ 節點) = {obs_min:.2f}°")
print(f"      null (N={NNULL}) 中位 = {null_min[NNULL // 2]:.2f}°, "
      f"5% 分位 = {null_min[int(0.05 * NNULL)]:.2f}°")
print(f"      percentile = {pct_min:.2f}% ⟹ {'顯著' if P3 else '唔顯著'}"
      f"（判據: <5%）")
print(f"      λ_loc = E_rand = {E_rand:.3f} 候選（窗內期望；<0.8 才有鑑別力）"
      f" ⟹ {'有' if P4 else '無'}鑑別力")
print(f"  [B] M31 距 VPOS 平面 = {off_m31:.2f}°；null percentile = {pct_off:.2f}%"
      f" ⟹ {'異常貼近' if P5 else '與隨機無異'}")
print(f"  [C] VPOS 法向量 vs 冷斑軸 = {a_cs:.2f}°（0/90 皆非）")
print(f"\n  判：A₅ 節點能否預言 VPOS 法向量 = "
      f"{'可以（結構軸存在）' if (P2 and P3 and P4) else '不可以（無結構軸）'}")
print(f"  ⟹ LC3 發還依據：{'不成立（已有結構軸）' if (P2 and P3 and P4) else '成立（真需 O57 投影幾何）'}")
print(f"\n判：{npass}/5 PASS")
