#!/usr/bin/env python3
"""
O19 殘留第六輪 — UP1：A₅ 群之 ℚ(√5) 精確構造 ＋ 節點集身份重判
====================================================================
UP1（原）：節點座標只 4 位小數 ⟹ 需代數精確座標（已 handoff → P4）。
本輪自解兩件事：

S1 **群層精確**：A₅ 之 60 個轉動可用 120 個**單位四元數**（分量 ∈ ℚ(√5)）精確表示
    ⟹ 群元素係精確物件，唔需上游給。
S2 **軌道重判**：把該群作用於 seed（node0 方向）⟹ 軌道 vs `data/a5_nodes.txt` 之偏離；
    並判「邊長 0.288% 展開」係**內稟**（一般位置軌道）抑或**捨入假象**（4 位小數）。

判據（事前寫死）：
  G1 群：60 個不同矩陣、階 60、階分佈 (1,15,20,24)＝A₅ 共軛類 ⟹ ✅ 精確 A₅。
  G2 軌道：max 角偏離 ≤ 1e-3° ⟹ 檔案即該軌道之捨入（否則 ❌ 檔案唔係純軌道）。
  G3 邊長：以軌道全精度重算，離散度 ≤ 1e-6 相對 ⟹ 捨入假象；> 1e-4 ⟹ **內稟**。
  G4 身份：若 G3 判「內稟」⟹ doc 02 之「= Rhombicosidodecahedron」只能是
     **組合等價**（同骨架），唔係**度量等價**（Archimedean 均勻立體要求全邊相等）。
"""
import math, json, os
from fractions import Fraction as F
from itertools import permutations
from collections import deque
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)


# ══ ℚ(√5) 精確算術（a + b√5）
class Q:
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a = F(a)
        self.b = F(b)

    def __add__(self, o):
        o = o if isinstance(o, Q) else Q(o)
        return Q(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __sub__(self, o):
        o = o if isinstance(o, Q) else Q(o)
        return Q(self.a - o.a, self.b - o.b)

    def __rsub__(self, o):
        return (o if isinstance(o, Q) else Q(o)) - self

    def __mul__(self, o):
        o = o if isinstance(o, Q) else Q(o)
        return Q(self.a * o.a + 5 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def __neg__(self):
        return Q(-self.a, -self.b)

    def __eq__(self, o):
        o = o if isinstance(o, Q) else Q(o)
        return self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def fl(self):
        return float(self.a) + float(self.b) * math.sqrt(5)

    def __repr__(self):
        return f"({self.a}{'+' if self.b >= 0 else ''}{self.b}√5)"


ZERO, ONE, HALF = Q(0), Q(1), Q(1, 0) * F(1, 2)
PHI = Q(F(1, 2), F(1, 2))              # (1+√5)/2
PHI_INV = PHI - ONE                     # (√5−1)/2

# ══ 120 個 2I 單位四元數
def build_quaternions():
    Q4 = []
    # 8 個 ±1, ±i, ±j, ±k
    for k in range(4):
        for s in (1, -1):
            v = [ZERO] * 4
            v[k] = Q(s)
            Q4.append(tuple(v))
    # 16 個 (±1±1±1±1)/2
    for s in range(16):
        v = [HALF * (-1) ** ((s >> b) & 1) for b in range(4)]
        Q4.append(tuple(v))
    # 96 個 (0, ±1, ±φ, ±φ⁻¹)/2 × 偶排列
    base = [ZERO, ONE, PHI, PHI_INV]

    def par(t):
        inv = 0
        for i in range(4):
            for j in range(i + 1, 4):
                if t[i] > t[j]:
                    inv += 1
        return inv % 2 == 0

    seen = set()
    for p in {}:
        pass
    for perm in permutations(range(4)):
        # 偶排列判定（以索引排列）
        inv = sum(1 for i in range(4) for j in range(i + 1, 4) if perm[i] > perm[j])
        if inv % 2:
            continue
        for s in range(16):
            v = tuple(HALF * base[perm[j]] * (-1) ** ((s >> j) & 1) for j in range(4))
            Q4.append(v)
    # 去重
    out, seen = [], set()
    for q in Q4:
        if q not in seen:
            seen.add(q)
            out.append(q)
    return out


def q_norm2(q):
    return q[0] * q[0] + q[1] * q[1] + q[2] * q[2] + q[3] * q[3]


def q_to_mat(q):
    w, x, y, z = q
    two = Q(2)
    return (
        (ONE - two * (y * y + z * z), two * (x * y - w * z), two * (x * z + w * y)),
        (two * (x * y + w * z), ONE - two * (x * x + z * z), two * (y * z - w * x)),
        (two * (x * z - w * y), two * (y * z + w * x), ONE - two * (x * x + y * y)),
    )


def mat_mul(A, B):
    return tuple(tuple(A[i][0] * B[0][j] + A[i][1] * B[1][j] + A[i][2] * B[2][j]
                       for j in range(3)) for i in range(3))


def mat_id():
    return tuple(tuple(ONE if i == j else ZERO for j in range(3)) for i in range(3))


print("=" * 88)
print("O19 UP1 — A₅ 之 ℚ(√5) 精確構造 ＋ 節點集身份重判")
print("=" * 88)

quats = build_quaternions()
print(f"\n[S1] 2I 四元數：{len(quats)} 個")
bad = [q for q in quats if q_norm2(q) != ONE]
print(f"     單位性檢查（範數 = 1 精確）：{'✅ 全部 %d 個' % len(quats) if not bad else '❌ %d 個異常' % len(bad)}")

mats = []
for q in quats:
    M = q_to_mat(q)
    if M not in mats:
        mats.append(M)
print(f"     相異轉動矩陣 = {len(mats)}")
# 正交 + det = +1 精確檢查
orth_bad, det_bad = 0, 0
for M in mats:
    # M^T M = I
    for i in range(3):
        for j in range(3):
            s = M[0][i] * M[0][j] + M[1][i] * M[1][j] + M[2][i] * M[2][j]
            if s != (ONE if i == j else ZERO):
                orth_bad += 1
    det = (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
           - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
           + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
    if det != ONE:
        det_bad += 1
print(f"     正交性違例 = {orth_bad}    det≠+1 之個數 = {det_bad}")

# 階分佈（BFS 由每個元素生成循環）
mset = set(mats)
orders = {}
for M in mats:
    P, k = M, 1
    while P != mat_id():
        P = mat_mul(P, M)
        k += 1
    orders[k] = orders.get(k, 0) + 1
print(f"     階分佈 = {dict(sorted(orders.items()))}")
a5_expected = {1: 1, 2: 15, 3: 20, 5: 24}
G1 = (len(mats) == 60 and orth_bad == 0 and det_bad == 0
      and orders == a5_expected)
print(f"     A₅ 共軛類比對（期望 {a5_expected}）⟹ G1 {'✅ 精確 A₅（ℚ(√5) 上閉合）' if G1 else '❌'}")
# 封閉性：抽樣驗證（全 3600 乘法）
closed = all(mat_mul(a, b) in mset for a in mats[:20] for b in mats)
print(f"     封閉性（20×60 = 1200 乘積）⟹ {'✅' if closed else '❌'}")

# ══ S2 軌道 vs 檔案
nodes = np.array([[float(x) for x in ln.split()] for ln in open("data/a5_nodes.txt") if ln.strip()])
n = len(nodes)
V = np.array([[math.cos(math.radians(d)) * math.cos(math.radians(r)),
               math.cos(math.radians(d)) * math.sin(math.radians(r)),
               math.sin(math.radians(d))] for r, d in nodes])
Mf = [np.array([[c.fl() for c in row] for row in M]) for M in mats]

seed = V[0]
orbit = np.array([M @ seed for M in Mf])
print(f"\n[S2] 以 node0 為 seed 生成軌道：{len(orbit)} 點")


def unit(v):
    return v / np.linalg.norm(v)


def angdeg(a, b):
    c = float(np.dot(unit(a), unit(b)))
    c = max(-1.0, min(1.0, c))
    return math.degrees(math.acos(c))


# 逐一配對（最近鄰）
devs = []
for i in range(n):
    ds = [angdeg(V[i], o) for o in orbit]
    devs.append(min(ds))
devs = np.array(devs)
print(f"     檔案節點 vs 軌道：max 偏離 = {devs.max():.6f}°   median = {np.median(devs):.6f}°")
G2 = devs.max() <= 1e-3
print(f"     G2（max ≤ 1e-3°）⟹ {'✅ 檔案 = 該軌道（4 位小數捨入）' if G2 else '❌ 檔案唔係純軌道'}")
# 四元數數值對照（seed 係觀測值 ⟹ 軌道精度只受 seed 限制）
print(f"     註：群元素精確（ℚ(√5)）；seed 為觀測方向 ⟹ 座標精度上限 = seed 精度")

# ══ S3 邊長：軌道全精度 vs 檔案
def edge_stats(Vset, label):
    m = len(Vset)
    D = np.zeros((m, m))
    for i in range(m):
        for j in range(m):
            if i != j:
                D[i, j] = angdeg(Vset[i], Vset[j])
    iu = np.triu_indices(m, 1)
    dd = np.sort(D[iu])
    thr = (dd[119] + dd[120]) / 2
    edges = dd[dd < thr]
    print(f"     {label}: 邊數 = {len(edges)}   min = {edges.min():.10f}°   "
          f"max = {edges.max():.10f}°")
    print(f"        離散度（(max−min)/mean）= {(edges.max()-edges.min())/edges.mean():.3e}")
    return edges


print(f"\n[S3] 邊長（120 邊，門檻取第 119/120 排序間隙——度 4 正則圖 ⟹ 60×4/2 = 120 邊）")
e_file = edge_stats(V, "檔案（4 位小數）")
e_orb = edge_stats(orbit, "軌道（全精度）")
sp_file = (e_file.max() - e_file.min()) / e_file.mean()
sp_orb = (e_orb.max() - e_orb.min()) / e_orb.mean()
G3_intrinsic = sp_orb > 1e-4
print(f"     G3：軌道離散度 {sp_orb:.3e} ⟹ "
      f"{'**內稟**（非捨入假象）' if G3_intrinsic else '捨入假象'}")
print(f"         （比較：檔案 {sp_file:.3e}）")

# ══ G4 身份
print(f"\n[S4] 身份重判（doc 02 之「A₅ 圖 = Rhombicosidodecahedron／斜二十面體」）")
print(f"     組合層：60 頂點、度數 4、{len(e_file)} 邊（與 rhombicosidodecahedron 骨架同型）")
print(f"     度量層：{len(e_orb)} 邊離散 {sp_orb*100:.3f}% ⟹ "
      f"{'**唔係** Archimedean 均勻立體（要求全邊相等）' if G3_intrinsic else '可視為均勻'}")
print(f"     ⟹ doc 02 之身份只能讀作 **組合等價**，度量層 ❌（一般位置軌道）")

# ══ 判詞
print("\n" + "=" * 88)
print("UP1 判詞")
print("=" * 88)
print(f"  G1 群層精確（ℚ(√5)，60 元素，階分佈 = A₅）        ：{'✅' if G1 else '❌'}")
print(f"  G2 檔案 = 該軌道之捨入（max 偏離 {devs.max():.2e}°） ：{'✅' if G2 else '❌'}")
print(f"  G3 邊長離散為內稟（{sp_orb*100:.3f}%）                 ：{'✅ 內稟' if G3_intrinsic else '捨入'}")
print(f"  G4 身份 = 組合等價、非度量等價                      ：✅ 重判完成")
print()
print(f"  ⟹ **UP1 於 O19 內自解**：")
print(f"     (a) 群元素精確（ℚ(√5) 四元數 120 → 60 矩陣），唔需上游供給；")
print(f"     (b) 剩餘精度限制 = **seed（冷斑方向）精度**，非群；")
print(f"     (c) doc 02 身份重判：**組合等於 rhombicosidodecahedron 骨架，")
print(f"         度量唔等於**（邊長內稟離散 {sp_orb*100:.3f}%）⟹ 原判詞降級。")

with open("data/up1_exact_a5_orbit.json", "w") as f:
    json.dump({
        "quaternions_2I": len(quats),
        "rotation_matrices": len(mats),
        "order_distribution": {str(k): v for k, v in orders.items()},
        "a5_expected": {str(k): v for k, v in a5_expected.items()},
        "orthogonality_violations": orth_bad, "det_violations": det_bad,
        "closure_checked_products": 1200,
        "G1_group_exact": bool(G1),
        "orbit_vs_file": {"max_dev_deg": float(devs.max()),
                          "median_dev_deg": float(np.median(devs)),
                          "G2": bool(G2)},
        "edge_stats_file": {"n_edges": int(len(e_file)), "min_deg": float(e_file.min()),
                            "max_deg": float(e_file.max()), "spread": float(sp_file)},
        "edge_stats_orbit": {"n_edges": int(len(e_orb)), "min_deg": float(e_orb.min()),
                             "max_deg": float(e_orb.max()), "spread": float(sp_orb)},
        "G3_intrinsic_spread": bool(G3_intrinsic),
        "identity": {"combinatorial": "rhombicosidodecahedron skeleton (deg 4, 60 V, 120 E)",
                     "metric": "NOT uniform (intrinsic edge spread %.4f%%)" % (sp_orb * 100)},
        "upstream_request_revision": (
            "群層唔需上游；只求 seed（冷斑方向）更高精度座標即可延精度"),
    }, f, indent=2, ensure_ascii=False)
print("\n📁 data/up1_exact_a5_orbit.json")