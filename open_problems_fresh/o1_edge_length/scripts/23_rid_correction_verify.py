#!/usr/bin/env python3
"""23_rid_correction_verify.py — a5_nodes = RID 身份獨立覆核（2026-11-05 P4 撤回後）

背景：O1 2026-11-04 曾判「a5_nodes.txt 非真 A₅ orbit」（MR2/MR3/MR4），
      P4 2026-11-05T02:06 (docs/34) 撤回；O2 §F.2 / O182 docs/08 / O137 docs/41 一致。
      本腳本做**獨立**覆核（零 import 其他 O 之腳本、零群定向假設）。

核實項（全部由座標直接算）：
  H1  a5_nodes 圖身份：n / degree 分佈 / 邊數（純組合，零浮點容差）
  H2  自生旋轉群 orbit 傳遞性（唔假設任何定向之 A₅ 子群）
  H3  a5_nodes vs O137 a5_nodes_unit.npy 逐點比對
  H4  a5_nodes_true（truncated dodecahedron）作廢確認
  H5  a5_nodes 距離殼 + 相異角距離數
  H6  3-fold θ 式 vs a5_nodes NN 偏差
"""
import os
import numpy as np
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P4 = os.path.join(BASE, "..", "..", "main_problems", "p4_cmb_cold_spot", "data")
O137 = os.path.join(BASE, "..", "o137_cy3_topological_resonance", "data")
O1 = os.path.join(BASE, "data")

THETA_120 = 26.0913571445   # L2 theta_120_deg（3-fold 式，δ3 = 15.108515743685）


def load_radec(path):
    pts = []
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        a = line.replace(",", " ").split()
        ra, dec = float(a[0]), float(a[1])
        r, d = np.radians(ra), np.radians(dec)
        pts.append([np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)])
    return np.array(pts)


def ang(X):
    U = X / np.linalg.norm(X, axis=1, keepdims=True)
    return np.degrees(np.arccos(np.clip(U @ U.T, -1, 1)))


def graph(X, tol=0.5):
    A = ang(X).copy()
    np.fill_diagonal(A, 999)
    nn = A.min(axis=1)
    adj = [set(np.where(A[i] < nn[i] + tol)[0].tolist()) - {i} for i in range(len(X))]
    degs = [len(a) for a in adj]
    edges = sum(degs) // 2
    return A, nn, adj, degs, edges


def kabsch(P0, Q0):
    H = P0.T @ Q0
    U_, S, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U_.T))
    return Vt.T @ np.diag([1, 1, d]) @ U_.T


def aut_orbit_size(X, tol_deg=0.01, n_nb=4):
    """自生旋轉群：p0 + n_nb 近鄰作基準 → 所有保集旋轉矩陣（唔假設定向）

    n_nb 須配合圖 degree：RID degree 4 ⟹ 4；truncated dodecahedron degree 3 ⟹ 3。
    （用錯 n_nb 會拉入非鄰居 ⟹ 基準退化 ⟹ 漏解，2026-12-25 O2 scripts/36 指出）
    """
    import itertools
    U = X / np.linalg.norm(X, axis=1, keepdims=True)
    A = ang(X)
    np.fill_diagonal(A, 999)
    nb = np.argsort(A[0])[:n_nb]
    src = np.vstack([U[0], U[nb]])
    mats = []
    for tgt0 in range(len(X)):
        tnb = np.argsort(A[tgt0])[:n_nb]
        for perm in itertools.permutations(tnb):
            dst = np.vstack([U[tgt0], U[list(perm)]])
            R = kabsch(src, dst)
            Y = U @ R.T
            D = np.degrees(np.arccos(np.clip(Y @ U.T, -1, 1)))
            if D.min(axis=1).max() < tol_deg:
                if not any(np.abs(R - Q).max() < 1e-9 for Q in mats):
                    mats.append(R)
    orb = set()
    for R in mats:
        orb.add(int(np.argmax(U @ (U[0] @ R.T))))
    return len(mats), len(orb)


def main():
    X = load_radec(os.path.join(P4, "a5_nodes.txt"))
    A, nn, adj, degs, edges = graph(X)
    n = len(X)

    print("=" * 70)
    print("H1  a5_nodes 圖身份（純組合）")
    print("=" * 70)
    print(f"  n = {n}")
    print(f"  degree 分佈 = { {d: degs.count(d) for d in sorted(set(degs))} }")
    print(f"  邊數 = {edges}")
    print(f"  NN mean = {nn.mean():.9f}  std = {nn.std():.2e}")

    print("\n" + "=" * 70)
    print("H2  自生旋轉群 orbit 傳遞性（唔假設定向）")
    print("=" * 70)
    g, orb = aut_orbit_size(X)
    # |G| 不報：基準（p0 + 4 近鄰）因 2 短 2 長退化 ⟹ 本搜尋只作「orbit 傳遞性」判定
    print(f"  orbit(0) = {orb}/{n}   （|G| 搜尋上界 {g}，基準退化 ⟹ 不作判定）")
    print(f"  ⟹ {'單一 orbit（傳遞 60/60）✅' if orb == n else '非連通 orbit'}")

    print("\n" + "=" * 70)
    print("H3  vs O137 a5_nodes_unit.npy 逐點")
    print("=" * 70)
    npz = os.path.join(O137, "a5_nodes_unit.npy")
    if os.path.exists(npz):
        U = np.load(npz)
        U = U / np.linalg.norm(U, axis=1, keepdims=True)
        Xn = X / np.linalg.norm(X, axis=1, keepdims=True)
        ang_ = np.degrees(np.arccos(np.clip(Xn @ U.T, -1, 1)))
        print(f"  shape = {U.shape}  逐點 max 角差 = {ang_.min(axis=1).max():.8f}°")
    else:
        print("  (缺檔)")

    print("\n" + "=" * 70)
    print("H4  a5_nodes_true 作廢確認")
    print("=" * 70)
    Xt = load_radec(os.path.join(P4, "a5_nodes_true.txt"))
    At, nnt, _, dt, et = graph(Xt, tol=7.0)   # NN 19.468 → 邊殼 26.091×2（degree 3）
    gt, orbt = aut_orbit_size(Xt, n_nb=3)   # degree 3 ⟹ 3 近鄰基準
    print(f"  n={len(Xt)}  degree 分佈={ {d: dt.count(d) for d in sorted(set(dt))} }  邊數={et}")
    print(f"  |G| = {gt}   orbit(0) = {orbt}/{len(Xt)}")
    print(f"  ⟹ {'✅ 精確 A₅ orbit（|G|=60, 傳遞 60/60）— 唔係 IDCM 選圖（P4 docs/34）' if orbt == len(Xt) else '非傳遞 orbit'}")
    print(f"  （圖 = degree { {d: dt.count(d) for d in sorted(set(dt))} }，邊 {et}；O2 §F.2 記 degree 3 / 90 邊）")

    print("\n" + "=" * 70)
    print("H5  a5_nodes 距離殼 + 相異角距離")
    print("=" * 70)
    v = np.round(A[A < 900].ravel(), 4)
    cnt = Counter(v.tolist())
    for k in sorted(cnt)[:6]:
        print(f"  {k:<10} ×{cnt[k]}")
    print(f"  相異角距離總數 = {len(cnt)}")
    print(f"  含 19.4682 ？ {19.4682 in cnt}")
    print(f"  含 29.9649 ？ {29.9649 in cnt}")

    print("\n" + "=" * 70)
    print("H6  3-fold θ 式 vs a5_nodes NN")
    print("=" * 70)
    d = abs(THETA_120 - nn.mean())
    print(f"  θ_120 = {THETA_120}   NN = {nn.mean():.9f}   偏差 = {d:.9f}°")
    print(f"  ⟹ {'3-fold 式成立 ✅' if d < 1e-4 else '偏差過大'}")
    print("=" * 70)


if __name__ == "__main__":
    main()
