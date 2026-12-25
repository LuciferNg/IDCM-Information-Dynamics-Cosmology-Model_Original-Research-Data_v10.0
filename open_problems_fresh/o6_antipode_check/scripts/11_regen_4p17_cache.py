#!/usr/bin/env python3
"""
11_regen_4p17_cache.py — O6: 由 o26 2GB 原圖重建 4.17° SMICA 平滑圖
====================================================================
2026-12-25 audit-verify 輪: 把 2026-09-11 用的一次性 pipeline 固化成腳本
（之前只以 inline 方式跑，冇 script 留存）。

Pipeline (同 O3 01_node_temps.py 之正典):
  raw SMICA (nside 2048, field 0) → hp.smoothing(sigma=FWHM/2.355) → hp.remove_dipole → float32

用法:
  /usr/bin/python3 scripts/11_regen_4p17_cache.py [out_path]
  默認 out = data/audit_cache/SMICA_4.17_regen.fits (--check 只讀比對, 唔寫)
"""
import os
import sys
import hashlib
import numpy as np
import healpy as hp

# ── path prelude (repo root from __file__; 同 2026-12-05 path-fix 標準) ──
import os as _os
_IDCM_REPO = _os.path.dirname(_os.path.abspath(__file__))
while not (_os.path.isdir(_os.path.join(_IDCM_REPO, 'open_problems_fresh'))
           and _os.path.isdir(_os.path.join(_IDCM_REPO, 'main_problems'))):
    _up = _os.path.dirname(_IDCM_REPO)
    if _up == _IDCM_REPO:
        break
    _IDCM_REPO = _up
# ────────────────────────────────────────────────────────────────────────

BASE = _IDCM_REPO + "/open_problems_fresh"
RAW = os.path.join(BASE, "o26_node57_region/data/smica_iqu_2048.fits")
DEFAULT_OUT = os.path.join(BASE, "o6_antipode_check/data/audit_cache/SMICA_4.17_regen.fits")


def main():
    args = sys.argv[1:]
    check_only = "--check" in args
    args = [a for a in args if a != "--check"]
    out = args[0] if args else DEFAULT_OUT

    m = hp.read_map(RAW, field=0)
    print(f"raw: nside={hp.get_nside(m)}, std={m.std()*1e6:.2f} uK, finite={np.isfinite(m).all()}")
    sigma = np.radians(4.17) / (2 * np.sqrt(2 * np.log(2)))
    ms = hp.remove_dipole(hp.smoothing(m, sigma=sigma))
    ms = ms.astype(np.float32)
    print(f"smooth: std={ms.std()*1e6:.3f} uK")

    if check_only:
        ref = hp.read_map(DEFAULT_OUT, field=0)
        same = ref.shape == ms.shape and np.allclose(ref, ms, atol=1e-12)
        print(f"check vs {DEFAULT_OUT}: allclose={same}")
        if os.path.exists(DEFAULT_OUT):
            print("ref sha256", hashlib.sha256(open(DEFAULT_OUT, 'rb').read()).hexdigest()[:16])
        return 0 if same else 1

    hp.write_map(out, ms, overwrite=True)
    print(f"saved {out}")
    if os.path.exists(out):
        print("sha256", hashlib.sha256(open(out, 'rb').read()).hexdigest()[:16])
    return 0


if __name__ == "__main__":
    sys.exit(main())
