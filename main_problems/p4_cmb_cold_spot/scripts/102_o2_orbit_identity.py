#!/usr/bin/env python3
"""
102 — 保集旋轉群檢定（v2，修正幀構造）
========================================
v1 以 Kabsch(SVD) 建 R 會出現 det 抖動與去重誤併（canonical RID 只得 |G|=4，假陰性）。
v2 改為**正交幀映射**：由 (u0,u1) 與其像 (w0,w1) 直接寫出 R = F @ Eᵀ，det 必為 +1，無優化。

方法
  ① 對每點算 59 距離排序向量（旋轉不變簽名）
  ② p0 之像 q 須同簽名
  ③ p0 最近鄰 p1 之像 r 須在 q 同距離殼且同簽名
  ④ 幀 E = [u0, u1⊥, u0×u1⊥]，F = [w0, w1⊥, w0×w1⊥]，R = F @ Eᵀ
  ⑤ 全 60 點驗證落回集合（tol 1e-3°）⟹ R ∈ G
  ⑥ 報 |G|、角譜、傳遞性；並判兩點集是否互為旋轉像

輸出: data/o2_orbit_identity.txt
"""
import numpy as np, os, math
from collections import Counter

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
L = []
def P(s=""):
    L.append(s); print(s)


def load(name):
    d = np.loadtxt(os.path.join(D, name))
    ra, dec = np.radians(d[:, 0]), np.radians(d[:, 1])
    return np.array([[math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)]
                     for a, b in zip(ra, dec)])


def geometry(V):
    """Dm：對角 = inf（方便取最近鄰）；S：對角 = 0 之排序距離（旋轉不變簽名）
       注意：若 S 用 inf 對角，inf−inf = nan 會令所有簽名比對恆 False（實測踩過）。"""
    # ★ 必須用**弧長**（大圓角）而非弦長：弦長 2sin(θ/2) 在 26° 時差 0.87%，
    #   直接印「度」會把 26.0913° 誤報成 25.8665°（實測踩過）。
    Dm = 2 * np.arcsin(np.clip(np.linalg.norm(V[:, None, :] - V[None, :, :], axis=2) / 2, 0, 1))
    n = len(V)
    S = np.sort(np.where(np.eye(n, dtype=bool), 0.0, Dm), axis=1)
    np.fill_diagonal(Dm, np.inf)
    return Dm, S


def frame(u0, u1):
    e1 = u1 - np.dot(u1, u0) * u0
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(u0, e1)
    return np.column_stack([u0, e1, e2])          # 右手正交


def rotations_preserving(V, tol=math.radians(6e-3)):   # 6e-3° ≈ 1e-4 rad，容納檔案精度
    Dm, S = geometry(V)
    n = len(V)
    key = [tuple(np.round(S[i], 9)) for i in range(n)]
    nn1 = int(np.argmin(Dm[0]))
    d01 = float(Dm[0, nn1])
    G = []
    # 簽名只作候選剪枝，且用容差比對（四捨五入 tuple 會被 1e-16 級誤差打散）
    def sig_eq(i, j):
        return np.abs(S[i] - S[j]).max() < 1e-5      # 5.7e-4°，容納 0.0001° 級偏差
    for q in range(n):
        if not sig_eq(q, 0):
            continue
        # 殼容差須大於檔案坐標精度（~5e-7 rad），否則同一殼被拆開、候選漏掉
        cand = [r for r in range(n) if r != q and abs(Dm[q, r] - d01) < 1e-5
                and sig_eq(r, nn1)]
        for r in cand:
            E = frame(V[0], V[nn1])
            F = frame(V[q], V[r])
            R = F @ E.T
            W = V @ R.T
            dif = np.linalg.norm(W[:, None, :] - V[None, :, :], axis=2)
            if dif.min(axis=1).max() < tol:
                if not any(np.abs(R - X).max() < 1e-5 for X in G):   # 併同（檔案精度 ~1e-6 rad）
                    G.append(R)
                    S_map = dif.argmin(axis=1)
                    perm.append(S_map)
    return G


perm = []


def spectrum(G):
    out = []
    for R in G:
        c = (np.trace(R) - 1) / 2
        out.append(round(math.degrees(math.acos(max(-1, min(1, c)))), 2))
    return Counter(out)


def orbit_size(perm, n):
    """用置換群算 orbit（比幾何重複對位快且嚴）"""
    seen = {0}
    stack = [0]
    while stack:
        i = stack.pop()
        for sm in perm:
            j = int(sm[i])
            if j not in seen:
                seen.add(j); stack.append(j)
    return len(seen)


STD = {0.0: 1, 72.0: 12, 120.0: 20, 144.0: 12, 180.0: 15}

def is_group(G, tol=1e-4):
    """封閉性＋單位元＋逆元（矩陣範數容差，容納檔案精度）"""
    if not G:
        return False, {}
    I = np.eye(3)
    has_I = any(np.abs(R - I).max() < tol for R in G)
    closed = True
    for R1 in G:
        for R2 in G:
            P_ = R1 @ R2
            if not any(np.abs(P_ - X).max() < tol for X in G):
                closed = False
                break
        if not closed:
            break
    inv = all(any(np.abs(R.T - X).max() < tol for X in G) for R in G)
    return (has_I and closed and inv), {"I": has_I, "closed": closed, "inv": inv}


P("# 102 — 保集旋轉群檢定（v2，正交幀法；距離用大圓弧長）\n")
res = {}
for name in ("a5_nodes.txt", "a5_nodes_true.txt"):
    perm.clear()
    V = load(name)
    G = rotations_preserving(V)
    _, S_ = geometry(V)
    sp = spectrum(G)
    got = {float(a): c for a, c in sp.items()}
    orb = orbit_size(perm, len(V)) if perm else 0
    P(f"## {name}（{len(V)} 點）\n")
    P(f"- |G| = **{len(G)}**")
    P("- 角譜：" + "、".join(f"{a:g}°×{c}" for a, c in sorted(sp.items())))
    P(f"- 最近殼：{math.degrees(S_[0][1]):.4f}°（與 docs/54 對照值）")
    P(f"- orbit 大小（由點 0）：**{orb}/{len(V)}**")
    grp, detail = is_group(G)
    P(f"- 群公理（單位元／封閉／逆元）：**{'成立 ✅' if grp else '不成立 🔴'}** {detail}")
    P(f"- A5 標準譜比對：**{'相符 ✅' if (len(G) == 60 and got == STD and orb == 60 and grp) else '不符 🔴'}**")
    P("")
    res[name] = (len(G), got, orb)

# 兩點集是否互為旋轉像（存在 R 使 A@Rᵀ = B）
A, B = load("a5_nodes.txt"), load("a5_nodes_true.txt")
DA, SA = geometry(A)
DB, SB = geometry(B)
nnA = int(np.argmin(DA[0]))
nnB = int(np.argmin(DB[0]))
found = None
for q in range(len(B)):
    for r in range(len(B)):
        if q == r or abs(DB[q, r] - DA[0, nnA]) > 1e-6:
            continue
        R = frame(B[q], B[r]) @ frame(A[0], A[nnA]).T
        dif = np.linalg.norm((A @ R.T)[:, None, :] - B[None, :, :], axis=2)
        if dif.min(axis=1).max() < math.radians(1e-3):
            found = R; break
    if found is not None:
        break
P("## 兩點集是否旋轉等價\n")
P(f"- ∃R: A·Rᵀ = B ⟹ **{'是 ✅' if found is not None else '否 🔴'}**")

open(os.path.join(D, "o2_orbit_identity.txt"), "w").write("\n".join(L) + "\n")
print("\nwrote data/o2_orbit_identity.txt")