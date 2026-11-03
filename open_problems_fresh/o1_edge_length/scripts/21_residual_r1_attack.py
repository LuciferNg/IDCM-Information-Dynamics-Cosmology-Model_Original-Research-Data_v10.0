#!/usr/bin/env python3
"""21_residual_r1_attack.py — O1R1 攻堅：37 個群角距離之 IDCM 物理身份
=====================================================================
問題：真 A₅ 群作用於冷斑得 37 個相異角距離（階2×15 / 階3×10 / 階5×12）。
      其餘 36 個（首階 26.091357° ≡ 120° 旋轉距離已知）有無 IDCM 物理身份？

方法（盲測鐵律：事前指定池，禁看到目標凑算子）：
  A. 由原始定義重建 37 個角距離（零硬編碼）
  B. 建立**事前指定**之無量綱結構池（γ 譜 / φ / Lucas / 幾何常數 / 已知耦合比）
  C. 對每個角距離，逐量檢驗 6 種「物理讀法」（cos θ, sin θ, cos²θ, θ/180, θ/90, 2sin²(θ/2)）
  D. **Null test**：隨機 37 個角距離 vs 同一池，計 base rate
  E. 判定：命中率必須顯著高於 base rate 才算有身份
"""
import os, math, random
from mpmath import mp, mpf, acos, cos, sin, sqrt, pi, degrees, radians

mp.dps = 40
_acos = acos
def acos(x):
    x = mpf(x)
    return _acos(max(mpf(-1), min(mpf(1), x)))

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
phi = (1 + sqrt(5)) / 2
ip = 1 / phi

# ══════════ A. 重建 37 個角距離（零硬編碼）══════════
verts = [(sx, sy, sz) for sx in (-1,1) for sy in (-1,1) for sz in (-1,1)]
for sx in (-1,1):
    for sy in (-1,1):
        verts.append((0, sx*ip, sy*phi)); verts.append((sx*ip, sy*phi, 0)); verts.append((sx*phi, 0, sy*ip))
V = [tuple(mpf(c)/sqrt(sum(mpf(x)**2 for x in v)) for c in v) for v in verts]
EDGE = min(degrees(acos(sum(a*b for a,b in zip(V[i],V[j])))) for i in range(20) for j in range(i+1,20))
adj = [[j for j in range(20) if j != i and abs(degrees(acos(sum(a*b for a,b in zip(V[i],V[j])))) - EDGE) < mpf("1e-30")] for i in range(20)]
fs = set()
for st in range(20):
    def dfs(p):
        if len(p)==5:
            if p[0] in adj[p[-1]]: fs.add(tuple(sorted(p)))
            return
        for w in adj[p[-1]]:
            if w in p or w < st: continue
            if len(p)>=2 and w in adj[p[-2]]: continue
            dfs(p+[w])
    dfs([st])
Fc = []
for f in sorted(fs):
    m = [sum(V[v][c] for v in f)/5 for c in range(3)]
    n = sqrt(sum(x*x for x in m)); Fc.append(tuple(x/n for x in m))

def rot(axis, a):
    nn = sqrt(sum(x*x for x in axis)); ax = [x/nn for x in axis]
    c, s = cos(a), sin(a); x, y, z = ax
    return [[c+x*x*(1-c), x*y*(1-c)-z*s, x*z*(1-c)+y*s],
            [y*x*(1-c)+z*s, c+y*y*(1-c), y*z*(1-c)-x*s],
            [z*x*(1-c)-y*s, z*y*(1-c)+x*s, c+z*z*(1-c)]]
def mv(M, v): return tuple(sum(M[i][j]*v[j] for j in range(3)) for i in range(3))
def mm(A, B): return [[sum(A[i][k]*B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def key(M): return tuple(tuple(mp.mpf(str(round(float(x),10))) for x in r) for r in M)

g1 = rot(Fc[0], 2*pi/5); g2 = rot(V[0], 2*pi/3)
I3 = [[mpf(1),mpf(0),mpf(0)],[mpf(0),mpf(1),mpf(0)],[mpf(0),mpf(0),mpf(1)]]
seen = {key(I3)}; group = [I3]; q = [I3]
while q:
    M = q.pop(0)
    for g in (g1, g2):
        N = mm(g, M); k = key(N)
        if k not in seen: seen.add(k); group.append(N); q.append(N)

v_cs = (cos(radians(mpf("-20.4373")))*cos(radians(mpf("48.2999"))),
        cos(radians(mpf("-20.4373")))*sin(radians(mpf("48.2999"))),
        sin(radians(mpf("-20.4373"))))
n = sqrt(sum(x*x for x in v_cs)); v_cs = tuple(x/n for x in v_cs)

def order_of(M):
    cur = M
    for k in range(1,7):
        if key(cur) == key(I3): return k
        cur = mm(cur, M)
    return -1

angs = {}   # order -> set of angle
for M in group:
    o = order_of(M)
    w = mv(M, v_cs); nw = sqrt(sum(x*x for x in w)); w = tuple(x/nw for x in w)
    a = degrees(acos(sum(p*q for p,q in zip(v_cs, w))))
    if a > mpf("0.01"):
        angs.setdefault(o, set()).add(mp.nint(a * mpf(10)**8))
ALL = sorted(x for s in angs.values() for x in s)
ALL = [mpf(x)/mpf(10)**8 for x in ALL]
print(f"37 個角距離：{len(ALL)} 個（階2 {len(angs.get(2,[]))} / 階3 {len(angs.get(3,[]))} / 階5 {len(angs.get(5,[]))}）")

# ══════════ B. 事前指定結構池（唔反解）══════════
POOL = {}
# B1. K_chain 譜 γ_n = 4sin²(πn/88) 之歸一化與組合
g_n = {k: 4*sin(pi*k/88)**2 for k in range(1, 45)}
Sg = sum(g_n.values())
for k in range(1, 45):
    POOL[f"γ_{k}/Σγ"] = g_n[k]/Sg
    POOL[f"γ_{k}/γ_max"] = g_n[k]/g_n[44]
# B2. φ 幂與 Lucas/Fibonacci 比
for k in range(1, 13):
    POOL[f"φ^-{k}"] = ip**k
L = [2,1]
for _ in range(14): L.append(L[-1]+L[-2])
for k in range(2, 14):
    POOL[f"L_{k}/L_{k+1}"] = mpf(L[k])/mpf(L[k+1])
    POOL[f"L_{k-1}/L_{k+1}"] = mpf(L[k-1])/mpf(L[k+1])
# B3. IDCM 已知無量綱結構比
POOL.update({"1/60":mpf(1)/60, "19/60":mpf(19)/60, "41/60":mpf(41)/60, "3/60":mpf(3)/60,
             "16/60":mpf(16)/60, "1/44":mpf(1)/44, "1/16":mpf(1)/16, "3/19":mpf(3)/19,
             "16/3":mpf(16)/3, "N_gen/N_d":mpf(3)/44, "B/N_d":mpf(4)/44})
# B4. 幾何基元（dodecahedron / A₅ 固有）
POOL.update({"cos(π/5)":cos(pi/5), "cos(2π/5)":cos(2*pi/5), "cos(π/3)":cos(pi/3),
             "cos(π/4)":cos(pi/4), "1/√5":1/sqrt(5), "2/√5":2/sqrt(5),
             "cos36°":cos(radians(mpf(36))), "sin36°":sin(radians(mpf(36)))})
print(f"結構池：{len(POOL)} 個事前指定無量綱量")

# ══════════ C. 6 種物理讀法 ══════════
READS = {
    "cos θ":      lambda t: cos(radians(t)),
    "sin θ":      lambda t: sin(radians(t)),
    "cos²θ":      lambda t: cos(radians(t))**2,
    "sin²θ":      lambda t: sin(radians(t))**2,
    "θ/180":      lambda t: t/180,
    "2sin²(θ/2)": lambda t: 2*sin(radians(t)/2)**2,
}
TOL = mpf("1e-6")

def scan(angles):
    """回傳 [(angle, read, poolkey, poolval, rel)] 命中清單"""
    hits = []
    for t in angles:
        for rn, rf in READS.items():
            val = rf(t)
            if val < 0 or val > 1: continue
            for pk, pv in POOL.items():
                if pv == 0: continue
                rel = abs(val - pv)/abs(pv)
                if rel < TOL:
                    hits.append((t, rn, pk, pv, rel))
    return hits

real = scan(ALL)
print(f"\n═══ 真角距離命中：{len(real)} 個 ═══")
seen_pairs = set()
for t, rn, pk, pv, rel in real:
    k = (rn, pk)
    if k in seen_pairs: continue
    seen_pairs.add(k)
    print(f"  θ={mp.nstr(t,10):>12}°  {rn:>11} = {pk:<16} (rel {mp.nstr(rel,3)})")

# ══════════ D. Null test（隨機 37 個角，同池同讀法）══════════
random.seed(20261104)
N_TRIAL = 2000
real_unique = len(set((rn, pk) for _, rn, pk, _, _ in real))
null_counts = []
for _ in range(N_TRIAL):
    rnd = [mpf(random.uniform(1, 179)) for _ in range(len(ALL))]
    h = scan(rnd)
    null_counts.append(len(set((rn, pk) for _, rn, pk, _, _ in h)))
null_counts.sort()
null_mean = mpf(sum(null_counts))/len(null_counts)
null_med = null_counts[len(null_counts)//2]
null_p95 = null_counts[int(len(null_counts)*0.95)]
ge = sum(1 for c in null_counts if c >= real_unique)
p_val = mpf(ge)/len(null_counts)
print(f"\n═══ Null test（{N_TRIAL} 次隨機 {len(ALL)} 角）═══")
print(f"  真命中（去重 read×pool）: {real_unique}")
print(f"  Null: mean={mp.nstr(null_mean,4)}  median={null_med}  p95={null_p95}  max={max(null_counts)}")
print(f"  p = {mp.nstr(p_val, 4)}（命中數 ≥ 真值之隨機比例）")

# ══════════ E. 判定 ══════════
print("\n" + "=" * 78)
if p_val < mpf("0.01") and real_unique > null_p95:
    print(f"判定：🟡 命中顯著（p={mp.nstr(p_val,3)} < 0.01 且 > p95={null_p95}）⟹ 需逐項核身份")
else:
    print(f"判定：🔴 **37 個角距離無 IDCM 物理身份**")
    print(f"      命中 {real_unique} 個，Null 中位 {null_med}、p95 {null_p95}、p={mp.nstr(p_val,3)}")
    print(f"      ⟹ 命中數落在隨機預期內；角距離全部由 δ2/δ3/δ5 × 群元素階決定（純幾何量）")
    print(f"      ⟹ 無獨立於幾何之物理讀法 ⟹ O1R1 應判「無物理身份」而非「未推導」")
print("=" * 78)

# ══════════ F. 首階殼層逐個列出（供人工核）═════════
print("\n首階殼層（θ < 60°）逐個：")
for t in ALL:
    if t < 60:
        print(f"  {mp.nstr(t, 12):>16}°   cosθ={mp.nstr(cos(radians(t)),10)}  cos²θ={mp.nstr(cos(radians(t))**2,10)}")