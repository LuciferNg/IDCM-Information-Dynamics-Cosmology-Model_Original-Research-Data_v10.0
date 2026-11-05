#!/usr/bin/env python3
"""
90 — SO 數據可用性監測（配合 docs/58 預註冊，不修改凍結檔）
==============================================================
用途：定期檢查 SO/ACT 數據門戶，判斷 docs/58 之預註冊檢驗是否已可執行。

判據（對應 docs/58 §七 覆蓋規則）：
  READY ⟺ 存在**巡天級 coadd**（非單次 depth-one）且含 ≥150 GHz 之溫度圖
  NOT_READY ⟺ 只有 depth-one 單次地圖（≈1% 天空，無法覆蓋 60 節點）

輸出: data/so_data_watch.txt（每次執行 append，保留歷史）
"""
import os, sqlite3, subprocess, sys, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
O = os.path.dirname(HERE)
DATA = os.path.join(O, "data")
DB = "/tmp/mapcat.db"
URL = ("https://object-arbutus.alliancecan.ca/"
       "f620008d8888477e9fc9e5dca514fbc3:sodacan-public/maps/act/mapcat.db")
PY = "/usr/bin/python3"


def fetch():
    if os.path.exists(DB):
        os.remove(DB)
    r = subprocess.run(["curl", "-sL", "--max-time", "180", "-o", DB, URL],
                       capture_output=True, text=True)
    return os.path.exists(DB) and os.path.getsize(DB) > 1000


def main():
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [f"## {ts}"]
    if not fetch():
        lines.append("  FETCH FAILED（網絡或 URL 變更）")
        verdict = "UNKNOWN"
    else:
        size = os.path.getsize(DB)
        con = sqlite3.connect(DB)
        cur = con.cursor()
        def n(t):
            try:
                return cur.execute(f"select count(*) from {t}").fetchone()[0]
            except Exception:
                return -1
        nd, nc1, nc2 = n("depth_one_maps"), n("atomic_map_coadds"), n("depth_one_coadds")
        freqs = []
        try:
            freqs = sorted({r[0] for r in cur.execute(
                "select distinct frequency from depth_one_maps") if r[0] is not None})
        except Exception:
            pass
        lines.append(f"  mapcat.db {size/1e6:.1f} MB")
        lines.append(f"  depth_one_maps={nd} | atomic_map_coadds={nc1} | depth_one_coadds={nc2}")
        lines.append(f"  頻率: {freqs}")
        n_coadd = max(nc1, 0) + max(nc2, 0)
        if n_coadd > 0:
            verdict = "READY（有 coadd，需再核天空覆蓋 ≥50% 與 ℓ<100 靈敏度）"
        else:
            verdict = "NOT_READY（只有 depth-one 單次地圖 ≈1% 天空）"
        con.close()
    lines.append(f"  VERDICT: {verdict}")
    with open(os.path.join(DATA, "so_data_watch.txt"), "a") as f:
        f.write("\n".join(lines) + "\n\n")
    print("\n".join(lines))
    print(f"\nappended → data/so_data_watch.txt")


if __name__ == "__main__":
    main()