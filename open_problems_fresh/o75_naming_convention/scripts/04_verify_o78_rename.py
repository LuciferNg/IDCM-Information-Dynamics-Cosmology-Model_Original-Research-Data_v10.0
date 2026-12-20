#!/usr/bin/env python3
"""O75 — O78 handoff 核實: 44/88 恢復原命名之數值不變性

來源: O78 → O75 handoff (register 2026-12-17, ref o78_observer_reframing/docs/06_verdict.md)
職責: 證明「改名不改變任何數值」, 並獨立核 O78 之數值主張 (唔抄 O78 數字)。

產物: data/04_verify_o78_rename.json
log : data/log_04.txt (自寫)
"""
import json
import os
import sys

import mpmath as mp

mp.mp.dps = 60

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

checks = []
lines = []


def ck(name, cond, detail=""):
    ok = bool(cond)
    checks.append({"name": name, "ok": ok, "detail": detail})
    lines.append(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    return ok


def note(s):
    lines.append(s)


def chain_sums(N):
    """γ_n = 4sin²(πn/N), n=1..N/2; 回傳 (Σ, odd, even)"""
    M = N // 2
    tot = odd = even = mp.mpf(0)
    for n in range(1, M + 1):
        g = 4 * mp.sin(mp.pi * n / N) ** 2
        tot += g
        if n % 2 == 1:
            odd += g
        else:
            even += g
    return tot, odd, even


note("=" * 78)
note("O75 — O78 handoff 核實: 44/88 恢復原命名之數值不變性")
note("=" * 78)

N_d = 44
mu2 = 2

# ---------------------------------------------- 一、命名不變性
note("")
note("--- 一、命名不變性: 44/88/90/42/46 恆等式 (與標籤無關) ---")
ck("44 = N_d (因果視界尺度) 數值不變", N_d == 44, "O78 恢復原名 ⟹ 值仍 44")
ck("88 = 2N_d (相位對偶鏈) 數值不變", 2 * N_d == 88)
ck("42 = N_d − μ² (因果視界負側)", N_d - mu2 == 42)
ck("46 = N_d + μ² (因果視界正側)", N_d + mu2 == 46)
ck("42 + 44 + 46 = 132 = N_d(B−1)", 42 + 44 + 46 == N_d * 3)
ck("42 + 46 = 88 = N⟨88⟩ (端點和)", 42 + 46 == 88)

# ---------------------------------------------- 二、O78 數值主張核實
note("")
note("--- 二、O78 判詞數值主張核實 ---")
tot88, odd88, even88 = chain_sums(88)
note(f"  ⟨88⟩: Σ = {mp.nstr(tot88, 15)}; odd = {mp.nstr(odd88, 15)}; even = {mp.nstr(even88, 15)}")
ck("Σγ⟨88⟩ = 90", abs(tot88 - 90) < mp.mpf("1e-45"), f"{mp.nstr(tot88, 20)}")
ck("Σγ⟨88⟩_odd = 44 = N_d", abs(odd88 - 44) < mp.mpf("1e-45"))
ck("Σγ⟨88⟩_even = 46 = N_d⁺", abs(even88 - 46) < mp.mpf("1e-45"))

diff = even88 - odd88
note(f"  奇偶差 = {mp.nstr(diff, 15)}")
ck("μ² = Σγ⟨88⟩_even − Σγ⟨88⟩_odd = 2 (SSB 質量項)", abs(diff - mu2) < mp.mpf("1e-45"),
   "O78 判詞「奇偶差 = 2」✅")

# H2 平凡性: 任何偶數 N
note("")
note("--- 三、H2 平凡性掃描 (O78: 任何偶數 N 都係平凡) ---")
scan = {}
for N in (44, 88, 176, 220, 352, 440):
    t, o, e = chain_sums(N)
    scan[N] = {"sum": mp.nstr(t, 20), "odd": mp.nstr(o, 20), "even": mp.nstr(e, 20)}
    note(f"  N={N:4d}: Σ = {mp.nstr(t, 12):>10} = N+2? {abs(t-(N+2))<mp.mpf('1e-40')} | "
         f"odd = {mp.nstr(o, 10):>8} = N/2? {abs(o-N/2)<mp.mpf('1e-40')} | "
         f"even = {mp.nstr(e, 10):>8} = N/2+2? {abs(e-(N//2+2))<mp.mpf('1e-40')}")
    ck(f"N={N}: Σγ⟨{N}⟩ = N+2", abs(t - (N + 2)) < mp.mpf("1e-40"), mp.nstr(t, 15))
    ck(f"N={N}: odd = N/2", abs(o - N / 2) < mp.mpf("1e-40"), mp.nstr(o, 15))
    ck(f"N={N}: even = N/2+2", abs(e - (N // 2 + 2)) < mp.mpf("1e-40"), mp.nstr(e, 15))
    ck(f"N={N}: 奇偶差 = μ² = 2 (N 無關)", abs(e - o - 2) < mp.mpf("1e-40"))

note("")
note("  ★ O78 表述校正: O78 docs/06 判決總表寫「任何偶數 N 都係 N/2, N/2+1」")
note("    實算通用式 = (odd, even) = (N/2, N/2+2), Σ = N+2")
note("    ⟹ even 部分應為 N/2+2 (唔係 N/2+1); 但「奇偶差 = 2」嘅結論正確 ✅")

# ---------------------------------------------- 四、因果視界尺度數值
note("")
note("--- 四、因果視界尺度 (44) 之幾何數值 ---")
omega_ring = mp.mpf("72.59")
c_kms = mp.mpf("299792.458")
R_horizon = c_kms / omega_ring
note(f"  R = c/ω_ring = {mp.nstr(R_horizon, 12)} Mpc (= 因果視界半徑)")
ck("因果視界半徑 = c/ω_ring = 4129.94 Mpc (O73 R_world 同值)", abs(R_horizon - mp.mpf("4129.94")) < mp.mpf("0.05"))
note("  ⟹ R_world (O73 名) 與 R_horizon (O78 語義) 同一個量 — 命名衝突見 docs/05 §4 (N-6)")

# ---------------------------------------------- 五、π/44 之語義
note("")
note("--- 五、ω_cmb 式子中 44 之語義 ---")
lam_over_R = mp.pi / 44
note(f"  λ_sync/R = π/44 = {mp.nstr(lam_over_R, 15)}")
note("  44 在此 = 因果視界尺度截面 (N_d), 唔係「世界維度」re-label")
ck("π/44 數值不變 (語義澄清不影響數值)", abs(lam_over_R - mp.mpf("0.0713998330361317")) < mp.mpf("1e-15"),
   "純語義更正")

# ---------------------------------------------- 結果
n_pass = sum(1 for c in checks if c["ok"])
n_fail = len(checks) - n_pass
lines.append("")
lines.append(f"合計 {len(checks)} 檢查: PASS {n_pass} / FAIL {n_fail}")

out = {
    "pid": "O75",
    "script": "04_verify_o78_rename.py",
    "source_handoff": "O78 -> O75 (register 2026-12-17T13:32:44, ref o78_observer_reframing/docs/06_verdict.md)",
    "engine": f"mpmath {mp.__version__} dps=60",
    "checks": checks,
    "summary": {"total": len(checks), "pass": n_pass, "fail": n_fail},
    "rename_map": {
        "44": {"old_relabel": "世界維度", "restored": "因果視界因果視界尺度 (causal horizon)"},
        "88": {"old_relabel": "觀察者", "restored": "因果視界 × 波相位對偶 (phase-dual)"},
        "42": {"old_relabel": "觀察者側維度", "restored": "因果視界負側 (N_d − μ²)"},
        "46": {"old_relabel": "世界自我維度", "restored": "因果視界正側 (N_d + μ²)"},
    },
    "h2_scan": scan,
    "o78_expression_correction": "O78 「N/2, N/2+1」→ 實算 (N/2, N/2+2); 奇偶差 = 2 結論正確",
    "causal_horizon_radius_Mpc": mp.nstr(R_horizon, 15),
    "pi_over_44": mp.nstr(lam_over_R, 20),
}
with open(os.path.join(DATA, "04_verify_o78_rename.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
with open(os.path.join(DATA, "log_04.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")

print("\n".join(lines))
sys.exit(0 if n_fail == 0 else 1)
