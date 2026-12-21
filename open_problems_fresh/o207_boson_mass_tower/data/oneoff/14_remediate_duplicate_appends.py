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
"""
O207 緊急修復 — 移除重複 append（scripts/13 遞歸執行 scripts/12 造成）
================================================================
損害: 5 個外部 O 的 SESSION_START 各被重複 append ~151 次 09-22 移交塊。
修復: 保留 [原文] + [第一份移交塊], 刪除其餘重複。
備份: 存 O207/data/backup/ (唔喺外部目錄留垃圾)。
================================================================
"""
import os, shutil, sys

BASE = '/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh'
BACKUP = os.path.join(BASE, 'o207_boson_mass_tower', 'data', 'backup')
os.makedirs(BACKUP, exist_ok=True)

MARKER = '\n---\n\n# 移交跟進（append-only；2026-09-22 記錄，以上原文一字不刪）'

targets = ['o82_mass_generation', 'o85_su12_breaking', 'o86_sm_gr_coupling',
           'o137_cy3_topological_resonance', 'o204_wfield_constitution']

for t in targets:
    path = os.path.join(BASE, t, 'SESSION_START.md')
    txt = open(path, encoding='utf-8').read()
    n_before = txt.count(MARKER)
    if n_before == 0:
        print(f'  {t}: 無 09-22 塊, skip')
        continue
    # 備份 (只備份第一次遇到嘅損害版本)
    bpath = os.path.join(BACKUP, f'{t}_SESSION_START.damaged_{n_before}x.md')
    if not os.path.exists(bpath):
        shutil.copy2(path, bpath)
    parts = txt.split(MARKER)
    # parts[0] = 原文; parts[1:] = 重複塊 (每塊內容相同)
    original = parts[0]
    block_body = parts[1] if len(parts) > 1 else ''
    # 驗證所有塊內容一致 (除最後一塊可能結尾少 newline)
    uniq = set(p.strip() for p in parts[1:])
    if len(uniq) != 1:
        print(f'  ⚠️ {t}: 塊內容不一致 ({len(uniq)} 種), 保守處理: 保留第一份')
    fixed = original + MARKER + block_body
    open(path, 'w', encoding='utf-8').write(fixed)
    n_after = fixed.count(MARKER)
    print(f'  {t}: {n_before} → {n_after} (原文 {len(original)} chars 保留, 塊 {len(block_body)} chars)')

print('\n修復完成。備份喺 o207_boson_mass_tower/data/backup/')