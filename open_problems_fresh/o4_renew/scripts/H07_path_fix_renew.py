#!/usr/bin/env python3
"""
H07_path_fix_renew.py — o4_renew scripts 路徑參數化 (audit-verify 2026-11-05)
=============================================================================
H01 只修 o4_fib_motivation/scripts。本 script 修 o4_renew/scripts 自身:
  9 支 scripts 仍含 /tmp/*.fits (5+2 處) 及舊鏡像 /home/wsl/Projects/IDCM/IDCM-v10.0/ 路徑

symlink 已備 (o4_renew/data/maps/*, data/a5_nodes{,_true}.txt)
備份: 每檔 .pre-pathfix2
"""
import os
import re
import shutil
import glob
import sys

APPLY = '--apply' in sys.argv   # 預設 dry-run, 要 --apply 才寫入

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, '..', 'data'))

HELPER = """# --- audit-verify 2026-11-05: 路徑參數化 (H07) ---
import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_DATA = _os.path.join(_HERE, '..', 'data')
_MAPS = _os.path.join(_DATA, 'maps')
_DT = lambda n: _os.path.join(_DATA, n)
_MP = lambda n: _os.path.join(_MAPS, n)
# --- end path fix ---
"""

OFR = r"""/home/wsl/Projects/IDCM/IDCM-v10\.0/open_problems_fresh"""

RULES = [
    # /tmp maps
    (r"""['"]/tmp/(smica2|nilc|commander)\.fits['"]""", r"""_MP('\1.fits')"""),
    # a5_nodes (舊鏡像)
    (r"""['"]/home/wsl/Projects/IDCM/IDCM-v10\.0/main_problems/p4_cmb_cold_spot/data/(a5_nodes(?:_true)?\.txt)['"]""",
     r"""_MP('\1')"""),
    # o4_renew/data/* 或 o4_fib_motivation/data/*
    (r"""['"]""" + OFR + r"""/o4_renew/data/([^'"]+)['"]""", r"""_DT('\1')"""),
    (r"""['"]""" + OFR + r"""/o4_fib_motivation/data/([^'"]+)['"]""", r"""_DT('\1')"""),
    # 其餘 open_problems_fresh 絕對路徑 → 由 BASE (=open_problems_fresh) 相對
    (r"""['"]""" + OFR + r"""['"]""", r"""_OPF"""),
    (r"""['"]""" + OFR + r"""/([^'"]+)['"]""", r"""_os.path.join(_OPF, '\1')"""),
]

EXTRA = """_OPF = _os.path.normpath(_os.path.join(_HERE, '..', '..'))
"""


def inject(src):
    lines = src.split('\n')
    idx = None
    for i, ln in enumerate(lines):
        if re.match(r'^\s*(import |from \S+ import )', ln):
            idx = i
            break
    block = HELPER + EXTRA
    if idx is None:
        return block + src
    return '\n'.join(lines[:idx]) + '\n' + block + '\n'.join(lines[idx:])


def main():
    files = sorted(glob.glob(os.path.join(HERE, '*.py')))
    print("=" * 72)
    print("H07: o4_renew scripts 路徑參數化")
    print("=" * 72)
    total = 0
    for f in files:
        name = os.path.basename(f)
        if name.startswith('H0'):          # 審計工具自身 (docstring 提及路徑, 非真調用)
            print(f"  -- {name}: 跳過 (審計工具, docstring only)")
            continue
        src = open(f, encoding='utf-8').read()
        if '_DT = lambda' in src:
            print(f"  -- {name}: 已參數化, 跳過")
            continue
        n = 0
        for pat, rep in RULES:
            src, k = re.subn(pat, rep, src)
            n += k
        if n == 0:
            print(f"  -- {name}: 0 處")
            continue
        src = inject(src)
        if not APPLY:
            print(f"  [DRY-RUN] {name}: {n} 處 將改寫 (加 --apply 執行)")
            total += n
            continue
        shutil.copy2(f, f + '.pre-pathfix2')
        open(f, 'w', encoding='utf-8').write(src)
        total += n
        print(f"  ✅ {name}: {n} 處")
    print(f"\n總計 {total} 處")

    print("\n=== 殘留檢查 (排除 H0* 工具) ===")
    left = 0
    for f in files:
        if os.path.basename(f).startswith('H0'):
            continue
        src = open(f, encoding='utf-8').read()
        for pat, _ in RULES:
            for m in re.finditer(pat, src):
                print(f"  ❌ {os.path.basename(f)}: {m.group(0)[:80]}")
                left += 1
    print(f"  殘留: {left}")
    return 0 if left == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())