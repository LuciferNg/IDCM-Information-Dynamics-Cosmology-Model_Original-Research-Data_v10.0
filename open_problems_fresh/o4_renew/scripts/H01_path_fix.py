#!/usr/bin/env python3
"""
H01_path_fix.py — O4 scripts 路徑參數化 (audit-verify 2026-11-05)
=================================================================
問題 (兩重斷鏈, 全部實測不存在):
  1. 17 處 /tmp/{smica2,nilc,commander}.fits  — WSL 重啟清 /tmp ⟹ 永久斷
  2. 15 處 /home/wsl/Projects/IDCM/IDCM-v10.0/main_problems/p4_cmb_cold_spot/data/a5_nodes.txt
     + ~20 處 .../o4_fib_motivation/data/*.txt  — 舊鏡像路徑, 已不存在

修法 (不動外部檔案, 只在 O4 內):
  - data/maps/{smica2,nilc,commander}.fits → symlink 至 main_problems/p14_global_routing_table/data/planck_pr3/
  - data/a5_nodes.txt → symlink 至 main_problems/p4_cmb_cold_spot/data/
  - scripts 注入 _DT()/_MP() helper, 相對自身位置解析 (repo 可搬遷)

只改 scripts/*.py, 每個檔先寫 .pre-pathfix 備份
"""
import os
import re
import shutil
import glob
import sys

APPLY = '--apply' in sys.argv   # O72 D3: 預設 dry-run, 要 --apply 才真正寫入

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, '..', '..', 'o4_fib_motivation', 'scripts'))

HELPER = """# --- audit-verify 2026-11-05: 路徑參數化 (原 /tmp + 舊鏡像硬編碼全數斷鏈) ---
import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_DATA = _os.path.join(_HERE, '..', 'data')
_MAPS = _os.path.join(_DATA, 'maps')
_DT = lambda n: _os.path.join(_DATA, n)   # data/<n>
_MP = lambda n: _os.path.join(_MAPS, n)   # data/maps/<n>
# --- end path fix ---
"""

RULES = [
    (r"""['"]/tmp/(smica2|nilc|commander)\.fits['"]""", r"""_MP('\1.fits')"""),
    (r"""['"]/home/wsl/Projects/IDCM/IDCM-v10\.0/main_problems/p4_cmb_cold_spot/data/a5_nodes\.txt['"]""",
     r"""_DT('a5_nodes.txt')"""),
    (r"""['"]/home/wsl/Projects/IDCM/IDCM-v10\.0/open_problems_fresh/o4_fib_motivation/data/([^'"]+)['"]""",
     r"""_DT('\1')"""),
]

def inject_helper(src):
    """插喺第一個 import/from 之前 (保持 shebang)"""
    lines = src.split('\n')
    idx = None
    for i, ln in enumerate(lines):
        if re.match(r'^\s*(import |from \S+ import )', ln):
            idx = i
            break
    if idx is None:
        return HELPER + src
    return '\n'.join(lines[:idx]) + '\n' + HELPER + '\n'.join(lines[idx:])

def main():
    files = sorted(glob.glob(os.path.join(SCRIPTS, '*.py')))
    print("=" * 72)
    print("H01: O4 scripts 路徑參數化" + ("" if APPLY else "  [DRY-RUN 預設]"))
    print("=" * 72)
    # 範圍確認 (O72 D3): 目標必須解析到 o4_fib_motivation/scripts
    _rp = os.path.realpath(SCRIPTS)
    print(f"  目標目錄: {_rp}")
    if not _rp.endswith(os.path.join('o4_fib_motivation', 'scripts')):
        print("  ❌ 範圍錯誤 — 中止 (目標不是 o4_fib_motivation/scripts)")
        return 2
    total_rules = 0
    changed = []
    for f in files:
        name = os.path.basename(f)
        src = open(f, encoding='utf-8').read()
        orig = src
        n_hits = 0
        for pat, rep in RULES:
            src, k = re.subn(pat, rep, src)
            n_hits += k
        if n_hits == 0:
            print(f"  -- {name}: 0 處 (無需改)")
            continue
        if '_DT = lambda' not in src:
            src = inject_helper(src)
        if not APPLY:
            print(f"  [DRY-RUN] {name}: {n_hits} 處 將改寫 (加 --apply 執行)")
            total_rules += n_hits
            changed.append((name, n_hits))
            continue
        shutil.copy2(f, f + '.pre-pathfix')
        open(f, 'w', encoding='utf-8').write(src)
        total_rules += n_hits
        changed.append((name, n_hits))
        print(f"  ✅ {name}: {n_hits} 處替換 + helper 注入")
    print(f"\n總計: {len(changed)} 支 scripts, {total_rules} 處路徑參數化")
    # 殘留檢查
    print("\n=== 殘留 hardcoded 檢查 ===")
    left = 0
    for f in files:
        src = open(f, encoding='utf-8').read()
        for pat, _ in RULES:
            for m in re.finditer(pat, src):
                print(f"  ❌ {os.path.basename(f)}: {m.group(0)}")
                left += 1
    print(f"  殘留: {left}")
    return 0 if left == 0 else 1

if __name__ == '__main__':
    raise SystemExit(main())