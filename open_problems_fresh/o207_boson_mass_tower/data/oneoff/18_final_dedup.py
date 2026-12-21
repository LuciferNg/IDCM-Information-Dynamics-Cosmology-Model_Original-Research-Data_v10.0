#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# ── 一次性跨記錄工具硬閘（2026-12-21）──────────────────────────────────────
# 本腳本只作歷史留痕，已移出 scripts/，唔應再進入任何自動鏈（audit/verify 掃
# scripts/NN_*.py 時會被自動執行 —— 2026-09-22 就是這樣令 5 個 O 各被 append 151 次）。
# 要真正執行，必須同時提供 --apply 與 --i-know-this-writes-other-records；
# 否則在任何檔案 I/O 之前直接結束（零寫入）。
import sys as _oneoff_sys
if not ({"--apply", "--i-know-this-writes-other-records"} <= set(_oneoff_sys.argv)):
    _oneoff_sys.exit("[oneoff gate] 一次性跨記錄工具：預設零寫入。\n"
                     "  如確需執行：--apply --i-know-this-writes-other-records")
# ──────────────────────────────────────────────────────────────────────────
"""O207 scripts/18 — 最終去重 (保留 [原文]+[首塊], 刪尾部重複) + 重複驗證。"""
import os, time

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh'
LOOSE = '# 移交跟進（append-only；2026-09-22 記錄，以上原文一字不刪）'
targets = ['o82_mass_generation', 'o85_su12_breaking', 'o86_sm_gr_coupling',
           'o137_cy3_topological_resonance', 'o204_wfield_constitution']

for o in targets:
    p = os.path.join(BASE, o, 'SESSION_START.md')
    txt = open(p, encoding='utf-8').read()
    n0 = txt.count(LOOSE)
    if n0 <= 1:
        print(f'  {o}: {n0} marker — 已乾淨')
        continue
    idx = txt.find(LOOSE)
    original = txt[:idx].rstrip('\n')
    parts = txt[idx + len(LOOSE):].split(LOOSE)
    first = parts[0]
    out = original + '\n\n' + LOOSE + first
    if not out.endswith('\n'):
        out += '\n'
    open(p, 'w', encoding='utf-8').write(out)
    print(f'  {o}: {n0} → {out.count(LOOSE)} marker (保留首塊 {len(first)} chars)')

print('\n(5 秒後重驗, 偵測並行寫入)')
time.sleep(5)
for o in targets:
    t = open(os.path.join(BASE, o, 'SESSION_START.md'), encoding='utf-8').read()
    print(f'  {o}: {t.count(LOOSE)} marker')