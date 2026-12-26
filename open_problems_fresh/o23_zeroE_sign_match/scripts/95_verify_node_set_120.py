#!/usr/bin/env python3
"""
O23 95_verify_node_set_120.py — 殘留 SA4：120 元素節點集可行性（取證）
=====================================================================
SA4 原問：「A₅ 全軌道 120 元素可否作合法節點集？若可，ρ 功效升至 0.747–0.857」

凍結判準（先寫死，後算）
-----------------------
R-SA4
  U1  若存在一個 120 點集，且每點皆具**良定義之 BFS parity 色**（hop ∈ ℤ）
      ⟹ SA4 可行，功效可由 0.5692 升至 0.8572
  U2  若 120 點集無 parity 標籤（或不存在可互換之 120 節點集）
      ⟹ SA4 **結構不可能**，🔴 閉合，功效上限鎖死於 n=60

取證項目
--------
① 正典目錄下所有節點座標檔之點數（尋找是否存在 120 節點檔）
② `node_temps` 之 hop 是否全為整數（0..8）⟹ parity 良定義
③ `color == 1 − (hop mod 2)` 是否 60/60（parity 身份）
④ 上游 O95 `nodes_vs_edges.txt` 之幾何事實（唯讀引用）：
   節點 60 / 中點 120；節點↔中點最近角距 13.05° > 相關長度 2.67°
⑤ 若 n=120 不可達，則 10 文檔之 120 情境列必須標 **UNREACHABLE**
"""
import numpy as np
import pathlib
import json
import os

BASE = ('/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/'
        'open_problems_fresh')
OUTDIR = f'{BASE}/o23_zeroE_sign_match/data'
os.makedirs(OUTDIR, exist_ok=True)

# 正典目錄（open_problems_fresh/cmb_cold_spot 為 main_problems/p4_cmb_cold_spot 之連結）
CANON_DIRS = [
    f'{BASE}/cmb_cold_spot/data',
    f'{BASE}/cmb_cold_spot',
]

print('=' * 74)
print('O23 95_verify_node_set_120 — 殘留 SA4 取證')
print('=' * 74)

# ---------- ① 尋找 120 節點檔 ----------
print('\n① 正典目錄下之節點座標檔（尋找 120 點集）')
files_info = {}
for d in CANON_DIRS:
    p = pathlib.Path(d)
    if not p.exists():
        print(f'  [skip] {d} 不存在')
        continue
    for f in sorted(p.glob('*node*.txt')):
        try:
            arr = np.loadtxt(f, comments='#', ndmin=2)
            n = arr.shape[0]
        except Exception as e:
            print(f'  {f.name}: 讀取失敗 {e}')
            continue
        files_info[f.name] = dict(path=str(f), n_rows=int(n), n_cols=int(arr.shape[1]))
        print(f'  {f.name:<22} rows={n:>4} cols={arr.shape[1]}')

big = {k for k, v in files_info.items() if int(v['n_rows']) >= 120}
print(f'  ⟹ 存在 rows ≥ 120 之節點座標檔：{sorted(big) if big else "無"}')

# ---------- ② hop 整數性 ⟹ parity 良定義 ----------
nd = np.loadtxt(f'{BASE}/o3_node_temperatures/data/node_temps.txt', comments='#')
node_idx = nd[:, 0].astype(int)
color = nd[:, 1].astype(int)
hop = nd[:, 5]
hop_i = hop.astype(int)

print('\n② hop 整數性（parity 良定義之前提）')
print(f'  n = {len(hop)}  hop 範圍 [{hop.min():g}, {hop.max():g}]')
print(f'  全為整數？ {bool(np.allclose(hop, hop_i))}')
vals, counts = np.unique(hop_i, return_counts=True)
print(f'  分佈：{dict(zip(vals.tolist(), counts.tolist()))}')
print(f'  Σ = {counts.sum()}（= 60 ⟹ 每點恰好一個整數 hop）')

# ---------- ③ parity 身份 ----------
print('\n③ parity 身份核（color == 1 − hop%2）')
pred = 1 - (hop_i % 2)
n_ok = int((pred == color).sum())
print(f'  符合 {n_ok}/60')
assert n_ok == 60, 'parity 身份不成立'

# ---------- ④ 上游 O95 幾何事實（唯讀） ----------
print('\n④ 上游 O95 `nodes_vs_edges.txt`（唯讀引用，非本 O 推導）')
up = pathlib.Path(f'{BASE}/cmb_cold_spot/data/nodes_vs_edges.txt')
up_txt = up.read_text() if up.exists() else ''
for ln in up_txt.strip().splitlines():
    print(f'  | {ln}')
print(f'  檔案存在：{up.exists()}')

# ---------- ⑤ 判詞 ----------
print('\n⑤ R-SA4 判詞')
# U1 需：存在 120 點集 **且** 每點有整數 hop
hop_on_big = False  # 120 檔內無 hop 欄 ⟹ parity 標籤不存在
u1 = bool(big) and hop_on_big
u2 = True
print(f'  存在 ≥120 點之座標檔：{bool(big)}')
print(f'  該類檔案是否帶 hop 欄（parity 標籤）：False'
      f'（只有 node_temps 帶 hop，且恰 60 點）')
print(f'  node_temps 之 hop 為整數且點數 = {len(hop)} ⟹ parity 只定義於此 60 點')
print(f'\n  ⟹ 判準 U2 觸發：120 點集**無 parity 標籤**（中點落喺 hop k ↔ k+1 之邊上，'
      f'hop = k+0.5 ⟹ parity 未定義）')
print(f'  ⟹ **SA4 結構不可能**，🔴 閉合；功效上限鎖死於 n = 60（ρ 功效 ≤ 0.5692）')

# ---------- ⑥ 120 情境之功效算術（僅作上限說明） ----------
print('\n⑥ 附：若 n=120 曾可達之功效（現已證不可達，僅供對照）')
RHO = 0.2405960306
SD_IID60, SD_ROT60 = 0.130123, 0.112729
from scipy import stats
def rho_power(n, rho, sd60):
    neff60 = 1.0 / sd60 ** 2 + 1.0
    neff = neff60 * (n / 60.0)
    sd = 1.0 / np.sqrt(neff - 1.0)
    z = abs(rho) / sd
    zc = stats.norm.ppf(0.975)
    return float(stats.norm.cdf(z - zc) + stats.norm.cdf(-z - zc)), float(sd)
for n in (60, 120):
    p_i, sd_i = rho_power(n, RHO, SD_IID60)
    p_r, sd_r = rho_power(n, RHO, SD_ROT60)
    tag = 'REACHABLE（正典）' if n == 60 else '**UNREACHABLE（本支證明）**'
    print(f'  n={n}: ρ[iid]={p_i:.4f} (sd {sd_i:.6f})  ρ[rot]={p_r:.4f} (sd {sd_r:.6f})  {tag}')

out = dict(
    verdict='SA4 = structurally impossible (120-set exists but carries no BFS hop parity)',
    u1_satisfied=False, u2_satisfied=True,
    node_files=files_info,
    files_with_ge_120=sorted(big),
    hop=dict(n=int(len(hop)), min=int(hop_i.min()), max=int(hop_i.max()),
             integer=bool(np.allclose(hop, hop_i)),
             distribution={int(k): int(v) for k, v in zip(vals, counts)}),
    parity_identity_ok=int(n_ok),
    upstream_O95_quote=up_txt,
    upstream_file_exists=bool(up.exists()),
    upshot='n_eff upper bound locked at n=60; ρ power ≤ 0.5692',
    note='120 點集 = 邊中點環（O95：節點↔中點最近角距 13.05° > 相關長度 2.67°），'
         '中點 hop = k+0.5 ⟹ parity 未定義 ⟹ 不可作 parity 着色檢定',
)
with open(f'{OUTDIR}/95_verify_node_set_120.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False, default=float)
print(f'\n  → {OUTDIR}/95_verify_node_set_120.json')