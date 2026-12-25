#!/usr/bin/env python3
"""
23_fix_paths_persistent.py — O3 audit-verify 路徑修復 (2026-09-11)
====================================================================
目的: 令 scripts/01-19 可在記錄目錄原樣重現 (skill idcm-audit-verify §1)。
只改路徑, 唔改任何數字/公式。

修復項:
1. BASE: /home/wsl/Projects/IDCM/IDCM-v10.0/open_problems_fresh
        -> 當前 open_problems_fresh (記錄實際位置)
2. /tmp/smica2_smooth417.fits -> data/maps/smica2_smooth4.17.fits (o5 同源 cache symlink)
3. /tmp/smica2_smooth5.0.fits / 10.0.fits -> data/maps/
4. 原始圖 /tmp/smica2.fits /nilc.fits /commander.fits: 全盤缺席 (已搜 /mnt/c,/mnt/d,/home/wsl)
   -> 該類腳本標記 ORIGINAL_MAP_ABSENT, 用同源平滑 cache 作等效輸入 (文檔明文標示)

用法: python3 scripts/23_fix_paths_persistent.py [--apply]
無 --apply = dry-run 只報告（**預設安全**）。

備份: --apply 每次改檔前寫 <script>.pre-pathfix（若不存在），原文保留。
"""
# ── path-fix 2026-12-05: repo root from __file__ (replaces ghost hard path) ──
import os as _os
_IDCM_REPO = _os.path.dirname(_os.path.abspath(__file__))
while not (_os.path.isdir(_os.path.join(_IDCM_REPO, 'open_problems_fresh'))
           and _os.path.isdir(_os.path.join(_IDCM_REPO, 'main_problems'))):
    _up = _os.path.dirname(_IDCM_REPO)
    if _up == _IDCM_REPO:
        break
    _IDCM_REPO = _up
# ────────────────────────────────────────────────────────────────────────────
import os, sys, re

HERE = os.path.dirname(os.path.abspath(__file__))
O3 = os.path.dirname(HERE)
NEW_BASE = os.path.dirname(O3)  # open_problems_fresh

OLD_BASES = [
    '_IDCM_REPO + "/open_problems_fresh"',
    '_IDCM_REPO + "/open_problems_fresh/o3_node_temperatures"',
    '_IDCM_REPO + "/main_problems/p4_cmb_cold_spot"',
]
NEW_BASE_MAP = {
    OLD_BASES[0]: f'"{NEW_BASE}"',
    OLD_BASES[1]: f'"{O3}"',
    OLD_BASES[2]: f'"{NEW_BASE}/cmb_cold_spot"',
}

# 平滑 cache: /tmp -> data/maps (持久)
CACHE_SUBS = [
    ('/tmp/smica2_smooth417.fits', 'data/maps/smica2_smooth4.17.fits'),
    ('/tmp/smica2_smooth0.5.fits', 'data/maps/smica2_smooth0.5.fits'),
    ('/tmp/smica2_smooth1.0.fits', 'data/maps/smica2_smooth1.0.fits'),
    ('/tmp/smica2_smooth1.5.fits', 'data/maps/smica2_smooth1.5.fits'),
    ('/tmp/smica2_smooth2.0.fits', 'data/maps/smica2_smooth2.0.fits'),
    ('/tmp/smica2_smooth3.0.fits', 'data/maps/smica2_smooth3.0.fits'),
    ('/tmp/smica2_smooth4.0.fits', 'data/maps/smica2_smooth4.0.fits'),
    ('/tmp/smica2_smooth5.0.fits', 'data/maps/smica2_smooth5.0.fits'),
    ('/tmp/smica2_smooth7.0.fits', 'data/maps/smica2_smooth7.0.fits'),
    ('/tmp/smica2_smooth10.0.fits', 'data/maps/smica2_smooth10.0.fits'),
]

apply = '--apply' in sys.argv
changed_files = []
for fn in sorted(os.listdir(HERE)):
    if not re.match(r'^\d\d_.*\.py$', fn) or fn.startswith(('20_', '21_', '22_', '23_')):
        continue
    p = os.path.join(HERE, fn)
    s = open(p, encoding='utf-8').read()
    orig = s
    for old, new in NEW_BASE_MAP.items():
        s = s.replace(old, new)
    # cache 路徑: 用 __file__ 相對 (持久), 唔用 /tmp
    for old, rel in CACHE_SUBS:
        for q in (f'"{old}"', f"'{old}'"):
            if q in s:
                relq = f'os.path.join(HERE, "{rel}")' if False else f'os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "{rel}")'
                s = s.replace(q, relq)
    if s != orig:
        changed_files.append(fn)
        print(f"{'APPLY' if apply else 'DRY  '} {fn}: "
              f"{sum(1 for _ in re.finditer('open_problems_fresh', orig)) - sum(1 for _ in re.finditer('open_problems_fresh', s)):+d} BASE, "
              f"{sum(1 for _ in re.finditer('/tmp/smica2_smooth', orig)) - sum(1 for _ in re.finditer('/tmp/smica2_smooth', s)):+d} cache")
        if apply:
            import shutil
            bak = p + '.pre-pathfix'
            if not os.path.exists(bak):
                shutil.copy2(p, bak)
            open(p, 'w', encoding='utf-8').write(s)

print(f"\n{'已改' if apply else '將改'}: {len(changed_files)} 支: {changed_files}")

# 原始地圖殘留掃描
print("\n=== 原始地圖硬依賴 (/tmp/smica2.fits, nilc.fits, commander.fits) ===")
for fn in sorted(os.listdir(HERE)):
    if not re.match(r'^\d\d_.*\.py$', fn):
        continue
    s = open(os.path.join(HERE, fn), encoding='utf-8').read()
    hits = re.findall(r'/tmp/(?:smica2|nilc|commander)\.fits', s)
    if hits:
        print(f"  ORIGINAL_MAP_ABSENT {fn}: {sorted(set(hits))}")