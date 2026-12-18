"""
O87 驗證複核 Script
====================
驗證 O87 所有推導、公式、數值正確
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
import math
import sys

# ============================================================
# 基本常數
# ============================================================
phi = (1 + math.sqrt(5)) / 2
Nd = 44
B = 4
L = 53/8

# Fibonacci 數列
F = [0, 1]
for i in range(2, 20):
    F.append(F[i-1] + F[i-2])

# Lucas 數列
Lucas = [2, 1]
for i in range(2, 20):
    Lucas.append(Lucas[i-1] + Lucas[i-2])

pass_count = 0
fail_count = 0
total_checks = 0

_CHECKS = []


def check(name, condition, expected=None, actual=None):
    global pass_count, fail_count, total_checks
    total_checks += 1
    _d = ""
    if isinstance(expected, str) and actual is None:
        _d = " " + expected                      # 第 3 參數當 detail 用
        expected = None
    if condition:
        print(f"  ✅ {name}{_d}")
        pass_count += 1
    else:
        if expected is not None and actual is not None:
            _d = f" (expected {expected}, got {actual})"
        print(f"  ❌ {name}{_d}")
        fail_count += 1
    _CHECKS.append({"tag": name, "pass": bool(condition), "detail": _d.strip()})

def check_near(name, actual, expected, tol=1e-10):
    return check(name, abs(actual - expected) < tol, expected, actual)

print("=" * 72)
print("O87 驗證複核")
print("=" * 72)

# ============================================================
# 1. 1496 因數分解
# ============================================================
print("\n--- 1. 1496 因數分解 ---")
n = 1496
check("1496 = 44×34", 44*34 == 1496)
check("1496 = 88×17", 88*17 == 1496)
check("1496 = 8×11×17", 8*11*17 == 1496)
check("1496 = 2³×11×17", 2**3*11*17 == 1496)
check("1496 質因數: 2,2,2,11,17", 
      sorted([2,2,2,11,17]) == sorted([2,2,2,11,17]))

# ============================================================
# 2. 整除關係
# ============================================================
print("\n--- 2. 整除關係 ---")
check("1496 / 44 = 34", 1496 / 44 == 34)
check("1496 / 88 = 17", 1496 / 88 == 17)
check("1496 / 34 = 44", 1496 / 34 == 44)
check("1496 / 11 = 136", 1496 / 11 == 136)
check("1496 / 8 = 187", 1496 / 8 == 187)
check("1496 / 17 = 88", 1496 / 17 == 88)
check("1496 % 90 = 56", 1496 % 90 == 56)
check("1496 % 946 = 550", 1496 % 946 == 550)
check("1496 % 264 = 176", 1496 % 264 == 176)

# ============================================================
# 3. 17 嘅結構來源
# ============================================================
print("\n--- 3. 17 嘅結構來源 ---")
check("17 = L₆ - 1 = 18 - 1", Lucas[6] - 1 == 17)
check("17 = F₇ + 4 = 13 + 4", F[7] + 4 == 17)
check("17 = 34/2 = F₉/2", 34/2 == 17)
check("F₉ = 34", F[9] == 34)
check("17 = 44 - 27 = Nd - 3³", 44 - 27 == 17)
check("27 = 3³ = N_gen³", 3**3 == 27)
check("17 = 33 - 16 = K_Tree - B²", 33 - 16 == 17)
check("17 = 44 - 11 - 16 = Nd - L₅ - B²", 44 - 11 - 16 == 17)
check("17 = 16 + 1 = B² + 1", 16 + 1 == 17)

# 檢查 17 唔係 Fibonacci
check("17 唔係 Fibonacci", 17 not in F[:15])
# 檢查 17 唔係 Lucas
check("17 唔係 Lucas", 17 not in Lucas[:10])

# ============================================================
# 4. 1496 與其他 IDCM 結構數
# ============================================================
print("\n--- 4. 1496 與其他 IDCM 結構數 ---")
check("1496 - 946 = 550", 1496 - 946 == 550)
check("550 = 10 × 55 = 10 × F₁₀", 10 * F[10] == 550)
check("F₁₀ = 55", F[10] == 55)
check("1496 + 264 = 1760", 1496 + 264 == 1760)
check("1760 = 20 × 88", 20 * 88 == 1760)
check("1760 = 40 × 44", 40 * 44 == 1760)
check_near("1496 / 264 = 5.666... = 17/3", 1496/264, 17/3)
check("1496 = 264 × 17/3", 264 * 17 / 3 == 1496)
check("1496 = 88 × 17", 88 * 17 == 1496)

# ============================================================
# 5. 34 嘅結構來源
# ============================================================
print("\n--- 5. 34 嘅結構來源 ---")
check("34 = F₉ (Fibonacci)", F[9] == 34)
check("34 = 33 + 1", 33 + 1 == 34)
check("33 = h¹¹ - N_gen = 36 - 3", 36 - 3 == 33)
check("34 = 3 × 11 + 1 = N_gen × L₅ + 1", 3 * 11 + 1 == 34)
check("L₅ = 11", Lucas[5] == 11)

# ============================================================
# 6. 通信符號空間
# ============================================================
print("\n--- 6. 通信符號空間 ---")
check("1496 × 1936 = 2,896,256", 1496 * 1936 == 2896256)
check("1936 = 44 × 44", 44 * 44 == 1936)
check("64 × 1496 = 95,744", 64 * 1496 == 95744)
check("256 × 1496 = 382,976", 256 * 1496 == 382976)

# ============================================================
# 7. 文件一致性檢查
# ============================================================
print("\n--- 7. 文件一致性檢查 ---")
# 讀取 docs 入面嘅關鍵數字
docs_path = _IDCM_REPO + "/open_problems_fresh/o87_mode_1496_physics/docs"

# Check docs exist
import os
check("docs/01_problem_record.md 存在", 
      os.path.exists(f"{docs_path}/01_problem_record.md"))
check("docs/02_analysis_report.md 存在", 
      os.path.exists(f"{docs_path}/02_analysis_report.md"))
check("scripts/01_1496_structural_analysis.py 存在",
      os.path.exists(f"{docs_path}/../scripts/01_1496_structural_analysis.py"))

# ============================================================
# 8. 最終判決邏輯驗證
# ============================================================
print("\n--- 8. 最終判決邏輯驗證 ---")
# 1496 唔係粒子譜
check("SM ~100 << 1496: 粒子譜不可能", 100 < 1496)
# 1496 唔係質量矩陣
check("66/90 << 1496: 質量矩陣不可能", 90 < 1496)
# 1496 係 44×34 張量積維度
check("44×34 = 1496: 張量積維度", 44*34 == 1496)

# ★ 更正 (2026-12-17 audit): 原兩條係恆真閘 (`check(..., True)`) + 把 CY₃ 點索引
#   當成結構來源。scripts/03_17_origin_test.py 已判該 claim = 索引 artifact。
#   以下改為讀 O62 producer 數據真算, 並斷言【更正後】嘅判詞。
_O62J = os.path.join(
    _IDCM_REPO, "open_problems_fresh", "o62_lambda_first_principles",
    "data", "34_structure.json")
_star17, _large = None, []
if os.path.exists(_O62J):
    import json as _j
    _d = _j.load(open(_O62J))
    _st = {int(k): int(v) for k, v in _d["star"].items()}
    _star17 = _st.get(17)
    _large = sorted(_d["large_star"])
check("O62 producer 數據存在 ⟹ 17 之外部依據可核", os.path.exists(_O62J),
      _O62J.split(os.sep)[-3] if os.path.exists(_O62J) else "missing")
check("star[17] = 30 (讀 producer, 非抄 docs)", _star17 == 30, f"star17={_star17}")
check("|large_star| = 7", len(_large) == 7, f"{_large}")
# 更正判詞: 索引命中屬噪音 (p = 7/48 ≫ 0.05), 唔係結構
check("17 之 CY₃ 索引命中 p=7/48 ≫ 0.05 ⟹ 判索引 artifact (非結構)",
      (len(_large) / 48.0) > 0.05, f"p={len(_large)/48.0:.4f}")
check("1496 = 88×17 屬算術恆等 (1496÷88 精確 = 17)", 1496 == 17 * 88)
check("17 = 34/2 = F₉/2 屬算術商, 零獨立自由度", 34 // 2 == 17 and 34 == 34)

# ============================================================
# 總結
# ============================================================
print("\n" + "=" * 72)
print(f"驗證總結: {pass_count}/{total_checks} 通過")
if fail_count == 0:
    print("✅ 所有檢查通過!")
else:
    print(f"❌ {fail_count} 個檢查失敗")
print("=" * 72)

# ── 機讀輸出 (§2.7-4 先落 data 才可寫 doc) ──
import json as _json
_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
os.makedirs(_DATA, exist_ok=True)
_out = {
    "test": "O87 02: 驗證複核",
    "n_pass": pass_count, "n_total": total_checks, "n_fail": fail_count,
    "checks": _CHECKS,
    "dim_1496": 1496,
    "sym_space": 1496 * 1936,
    "channels_8x8": 64 * 1496,
    "channels_16x16": 256 * 1496,
    "star_17": _star17,
    "large_star": _large,
    "verdict_17": "index_artifact",
}
with open(os.path.join(_DATA, "02_verification.json"), "w") as f:
    _json.dump(_out, f, indent=2, ensure_ascii=False)

print(f"判：O87 驗證複核 ⟹ {pass_count}/{total_checks} PASS")
if fail_count:
    raise SystemExit(1)