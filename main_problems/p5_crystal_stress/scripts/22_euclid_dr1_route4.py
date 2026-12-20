#!/usr/bin/env python3
"""
P5 殘留攻堅 — Euclid DR1-Foundation × 路線 4 (60 節點) 可行性 + 功率 (2026-11-12)
================================================================================
背景: Euclid DR1-Foundation 於 2026-11-12 發佈 (1,900 deg², ~900M 星系, IRSA TAP)。
本 script:
  (1) 天空份額 → 60 節點落入 footprint 期望 (Poisson)
  (2) 每節點樣本量 → 密度檢驗統計誤差 (星系數 N per 4.5° cap)
  (3) 60 節點「全節點真空」聲稱之可測性判定
  (4) 存取嘗試記錄 (IRSA TAP sync/async 超時; 官方「catalogs added incrementally」)
輸出: data/euclid_dr1_route4_20261114.json
"""
import os, json, math
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__)); CS = os.path.dirname(HERE)
DATA = os.path.join(CS, 'data')
SKY = 41252.96  # deg²
N_NODES = 60

def pois_p0(lam): return math.exp(-lam)

rows = {}
for label, area, n_gal in [("DR1-Foundation (2026-11-12)", 1900, 9.0e8),
                           ("DR1 Complete (2027-06-16, 預計)", 1900, 9.0e8),
                           ("DR4 wide (2029+, 預計)", 14000, 6.6e9)]:
    f = area / SKY
    exp_nodes = N_NODES * f
    cap45 = 2 * math.pi * (1 - math.cos(math.radians(4.5))) * (180/math.pi)**2   # deg²
    gal_per_node = n_gal * cap45 / area
    # 密度檢驗: 對比 footprint 平均密度 (泊松相對誤差)
    rel_err = 1/math.sqrt(gal_per_node) if gal_per_node > 0 else None
    # 要在單節點測到 DESI 式 −2.7% deficit @5σ 所需星系數
    n_need_5sigma = (5/0.027)**2
    rows[label] = {
        "area_deg2": area, "sky_fraction": round(f, 4),
        "expected_nodes_in_footprint": round(exp_nodes, 2),
        "p_zero_nodes": round(pois_p0(exp_nodes), 3),
        "cap_4_5deg_area_deg2": round(cap45, 1),
        "galaxies_per_node_cap": round(gal_per_node, 0),
        "poisson_rel_err_per_node": round(rel_err, 6) if rel_err else None,
        "n_galaxies_needed_for_2_7pct_5sigma": int(n_need_5sigma),
        "per_node_test_feasible": bool(gal_per_node and gal_per_node > n_need_5sigma),
    }
    print(f"{label}: {area} deg² ({100*f:.2f}% sky); E[nodes]={exp_nodes:.2f}; "
          f"gal/cap={gal_per_node:.2e}; need={n_need_5sigma:.0f}; per-node OK={rows[label]['per_node_test_feasible']}")

verdict = {
    "all_nodes_claim_testable_DR1": False,
    "reason_all_nodes": "60 節點聲稱需覆蓋全部節點；DR1 4.61% 天空 → 期望 2.76 個 (P(0)=6.3%)",
    "per_node_pilot_possible": True,
    "per_node_condition": "需至少一節點落入 footprint (P=93.7%) 且目錄可查",
    "access_status_20261112": {
        "irsa_tap_tables_present": True,
        "sync_top2_timeout_s": 120, "async_job": "28281902 → EXECUTING >2min, aborted",
        "notes": "IRSA DR1 頁面: catalogs 正 incremental 加入 (coming weeks); 首日不宜依賴",
    },
    "recommendation": "路線 4 里程碑改為 DR4 (14,000 deg², ~20 節點) / DR1 Complete 高階 clustering 產品; DR1-F 只做單節點 pilot (等目錄載入)",
}

out = {"p5_euclid_dr1_route4_20261114": {
    "release": {"date": "2026-11-12", "area_deg2": 1900, "galaxies": "~900M", "source": "ESA/COSMOS DR1 page + IRSA DR1 overview"},
    "rows": rows, "verdict": verdict}}
json.dump(out, open(os.path.join(DATA, 'euclid_dr1_route4_20261114.json'), 'w'), indent=2, ensure_ascii=False)
print("\n判定: 全 60 節點聲稱 DR1 不可測; 單節點 pilot 可行 (等目錄)")
print("已存 data/euclid_dr1_route4_20261114.json")