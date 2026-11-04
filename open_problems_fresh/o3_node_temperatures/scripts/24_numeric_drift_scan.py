#!/usr/bin/env python3
"""
24_numeric_drift_scan.py — O3 數字漂移/斷鏈掃描 (2026-09-11 audit-verify)
==========================================================================
skill idcm-audit-verify §3.1⑦ 反向覆蓋:
  docs 內每個 4+ 有效位小數 → 必須可追溯至 data/ 或已登記衍生值。
  UNTRACEABLE = 潛在斷鏈 (需 ALLOW 或修正)。

池來源 (只放 L1 生產者/原始數據, 排除本掃描自身輸出):
  data/node_temps.txt (T/l/b/hop)
  data/bfs_distances.txt
  data/*.log (L1 跑出嘅 log)
  已登記衍生量 (由 node_temps 重算: mean/std/min/max/冷熱/比例/Welch...)

陷阱處理:
  - U+2212 歸一為 '-'
  - e-記法先歸一; |exp|>400 視為 hex/ID 碎片, 不轉換
  - 池用 [-+]?\\d+\\.\\d+ (寬), doc 用 \\d+\\.\\d{3,} (窄, 保留符號)
  - 排除分數式 a/b (由 L3 字串 claim 覆蓋)
  - 排除審計自身報告檔
"""
import os, re, math
import numpy as np

O3 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SELF = os.path.basename(__file__)

def norm(t):
    return t.replace('\u2212', '-')

ENOT = re.compile(r'([-+]?\d+(?:\.\d+)?)[eE]([-+]?\d+)')
def enot_fix(t):
    def rep(m):
        try:
            e = int(m.group(2))
        except ValueError:
            return m.group(0)
        if abs(e) > 400:
            return m.group(0)  # hex/ID 碎片
        return f"{float(m.group(1)) * (10.0 ** e):.12g}"
    return ENOT.sub(rep, t)

# ---------- 1. 建池 ----------
pool = []
def put(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return
    if math.isfinite(f):
        pool.append(f)

# 原始數據
rows = []
for line in open(os.path.join(O3, 'data/node_temps.txt')):
    if line.startswith('#') or not line.strip():
        continue
    p = line.split()
    rows.append((int(p[0]), int(p[1]), float(p[2]), float(p[3]), float(p[4]), int(p[5])))
T = np.array([r[2] for r in rows]); C = np.array([r[1] for r in rows])
B = np.array([r[4] for r in rows]); H = np.array([r[5] for r in rows])
for r in rows:
    for v in r:
        put(v)
for line in open(os.path.join(O3, 'data/bfs_distances.txt')):
    if line.startswith('#') or not line.strip():
        continue
    for v in line.split():
        put(v)

# 衍生量 (由 node_temps 重算, 每個都係 headline)
ZERO_E = {10, 12, 19, 22, 23, 25, 28, 32, 37, 40, 45, 46}
HIGH4 = [10, 22, 25, 32]
absT = np.abs(T)
derived = {
    'mean': T.mean(), 'std': T.std(ddof=1), 'std_pop': T.std(),
    'min': T.min(), 'max': T.max(), 'median': np.median(T),
    'skew': float(((T - T.mean())**3).mean() / T.std()**3),
    'kurt': float(((T - T.mean())**4).mean() / T.std()**4 - 3),
    'cold_mean': T[C == 1].mean(), 'hot_mean': T[C == 0].mean(),
    'cold_hot_diff': T[C == 1].mean() - T[C == 0].mean(),
    'ze_mean': absT[sorted(ZERO_E)].mean(), 'other48_mean': absT[[i for i in range(60) if i not in ZERO_E]].mean(),
    'ratio12': absT[sorted(ZERO_E)].mean() / absT[[i for i in range(60) if i not in ZERO_E]].mean(),
    'high4_mean': absT[HIGH4].mean(),
    'high34_mean': absT[[i for i in range(60) if abs(B[i]) >= 20 and i not in HIGH4]].mean(),
    'ratio_high': absT[HIGH4].mean() / absT[[i for i in range(60) if abs(B[i]) >= 20 and i not in HIGH4]].mean(),
    'gal8_mean': absT[[i for i in sorted(ZERO_E) if abs(B[i]) < 20]].mean(),
    'gal14_mean': absT[[i for i in range(60) if abs(B[i]) < 20 and i not in ZERO_E]].mean(),
    'gal8_ratio': absT[[i for i in sorted(ZERO_E) if abs(B[i]) < 20]].mean() / absT[[i for i in range(60) if abs(B[i]) < 20 and i not in ZERO_E]].mean(),
    'gal_all_mean': absT[np.abs(B) < 20].mean(), 'high_all_mean': absT[np.abs(B) >= 20].mean(),
}
for k, v in derived.items():
    put(v)

# L1 logs (生產者輸出) — 排除審計/工具自身 (skill 陷阱: 池只可放 L1 生產者)
for fn in sorted(os.listdir('/tmp/l1_runs')):
    if fn.endswith('.log') and not fn.startswith(('20_', '21_', '23_', '24_')):
        txt = norm(open('/tmp/l1_runs/' + fn, encoding='utf-8', errors='replace').read())
        for m in re.finditer(r'[-+]?\d+\.\d+', enot_fix(txt)):
            put(m.group(0))
# raw 重跑 logs (2026-11-04 p14 symlink 鏈)
for fn in ('raw_05.log', 'raw_06.log', 'raw_11.log', 'raw_19.log', 'raw_15_full.log', 'raw_13_full.log'):
    p = '/tmp/' + fn
    if os.path.exists(p):
        txt = norm(open(p, encoding='utf-8', errors='replace').read())
        for m in re.finditer(r'[-+]?\d+\.\d+', enot_fix(txt)):
            put(m.group(0))
# 階段收尾 L1 兩跑 logs + summary (持久於 data/stage_closeout)
_sd = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'stage_closeout')
if os.path.isdir(_sd):
    for fn in sorted(os.listdir(_sd)):
        if fn.endswith('.r1.log') or fn == 'summary.json':
            txt = norm(open(os.path.join(_sd, fn), encoding='utf-8', errors='replace').read())
            for m in re.finditer(r'[-+]?\d+\.\d+', enot_fix(txt)):
                put(m.group(0))
            for m in re.finditer(r'\b\d{2,4}\b', txt):
                put(m.group(0))

print(f"池: {len(pool)} 個數值 (原始+衍生+L1 log)")

# ---------- 2. 掃 docs ----------
DOCS = ['01_problem_record.md', '02_results.md', '03_red_flag_galactic_plane.md',
        '04_high4_node45_study.md', '05_hallucination_check_report.md',
        '06_antipodal_temp_check.md', 'README.md', 'final_result.md']
NUM = re.compile(r'[-+]?\d+\.\d{3,}')
def hit(v, tol=0.005):
    for p in pool:
        if p == 0:
            if abs(v) < 1e-12:
                return True
            continue
        if abs(v - p) / abs(p) <= tol:
            return True
    return False

def is_pval(txt, start):
    """p 值 / 統計量: Monte-Carlo 不可 bit-trace, 用絕對容差 0.03"""
    pre = txt[max(0, start-40):start]
    return ('p=' in pre) or ('p =' in pre) or ('P=' in pre) or ('p |' in pre) or ('Permutation' in pre)

def hit_p(v):
    return any(abs(v - p) <= 0.03 for p in pool)

# ALLOW: 已明文標註之歷史值/跨記錄引用 (skill §3.4 規則 1)
# 值 = (doc 內必須存在嘅標記字串, 理由)
ALLOW_DOC_MARK = {
    '01_problem_record.md': ('producer 已失', '舊 script 22_smica_smoothed.py 相關 r=-0.244 歷史引用'),
}

untraceable = []
allowed = []
total = 0
for fn in DOCS:
    p = os.path.join(O3, fn)
    if not os.path.exists(p):
        continue
    txt = enot_fix(norm(open(p, encoding='utf-8').read()))
    # 移除分數 a/b 同 markdown 連結
    txt = re.sub(r'\d+/\d+', ' ', txt)
    for m in NUM.finditer(txt):
        tok = m.group(0)
        v = float(tok)
        total += 1
        ok = hit_p(v) if is_pval(txt, m.start()) else hit(v)
        if not ok:
            # 已標註豁免 (doc 內有明文 marker)
            if fn in ALLOW_DOC_MARK and ALLOW_DOC_MARK[fn][0] in txt:
                allowed.append((fn, tok))
                continue
            ctx = txt[max(0, m.start()-50):m.end()+30].replace('\n', ' ')
            untraceable.append((fn, tok, ctx))

print(f"doc 數值 token: {total}")
print(f"UNTRACEABLE: {len(untraceable)}")
print(f"已標註豁免: {len(allowed)}")
from collections import Counter
cnt = Counter(u[0] for u in untraceable)
for fn, n in cnt.items():
    print(f"  {fn}: {n}")
print("\n樣本 (前 25):")
for fn, tok, ctx in untraceable[:25]:
    print(f"  [{fn}] {tok}  …{ctx[-60:]}")