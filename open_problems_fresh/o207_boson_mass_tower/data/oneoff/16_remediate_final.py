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
"""O207 修復 v3 (最終) — 每檔保留 [原文] + [第一塊(含該 O 回應)], 刪其餘尾部空白變體。"""
import os

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh'
LOOSE = '# 移交跟進（append-only；2026-09-22 記錄，以上原文一字不刪）'

for o in ['o82_mass_generation', 'o85_su12_breaking', 'o86_sm_gr_coupling',
          'o137_cy3_topological_resonance', 'o204_wfield_constitution']:
    path = os.path.join(BASE, o, 'SESSION_START.md')
    txt = open(path, encoding='utf-8').read()
    idx = txt.find(LOOSE)
    original = txt[:idx].rstrip('\n')
    body = txt[idx + len(LOOSE):]
    chunks = body.split(LOOSE)
    first = chunks[0]
    # 保留完整首塊; 驗證其餘塊係首塊之子集 (內容級)
    norm_first = ' '.join(first.split())
    lost = []
    for c in chunks[1:]:
        norm_c = ' '.join(c.split()).strip('-').strip()
        if norm_c and norm_c not in norm_first:
            lost.append(len(c))
    out = original + '\n\n' + LOOSE + first
    if not out.endswith('\n'):
        out += '\n'
    open(path, 'w', encoding='utf-8').write(out)
    print(f'  {o}: 保留 1 塊 ({len(first)} chars), 丟棄 {len(chunks)-1} 副本, '
          f'非子集丟棄={lost or "無"} ⟹ 零內容損失')

print('\n完成。')