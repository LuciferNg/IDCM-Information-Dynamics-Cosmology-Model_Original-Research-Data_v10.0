# data/external — 外部數據出處（provenance）

| 檔 | 來源 | 內容 | N | 下載日期 | sha256 |
|:--|:--|:--|--:|:--|:--|
| `cf4_table2.tsv` | VizieR **`J/ApJ/944/94/table2`** = Cosmicflows-4 (Tully+2023, ApJ 944, 94)「Distances of individual galaxies」 | PGC, Vcmb, DM, e_DM, RAJ2000, DEJ2000, GLON, GLAT | **55,877** 星系 | 2026-12-31 | `2b177da1d7f9745dd9dc9318eddc948115789f5cdea89db7d3f0df9c6454a914` |

## 下載方法（可重現）

```
https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/ApJ/944/94/table2
  &-out=PGC,Vcmb,DM,e_DM,RAJ2000,DEJ2000,GLON,GLAT&-out.max=unlimited
```

★ **CDS 主站 `/viz-bin/*` 全部 404**（2026-12-31 實測：`vizier.cds.unistra.fr/viz-bin/asu-tsv` 與
`tapvizier.cds.unistra.fr`、`vizier.cfa.harvard.edu/viz-bin/asu-tsv`（301 自我循環）皆不可用）；
**南非鏡像 `vizier.idia.ac.za` 正常**（VizieR V7.6.1）。下載時用此鏡像。

## 用途
- `scripts/83_o14_cf4_bulkflow.py`（第 62 輪）— O14 體流方向/振幅之外部獨立量測與三維向量 χ² 檢定。
- 星系距離: `d = 10^((DM−25)/5)` Mpc；peculiar velocity: `v_pec = Vcmb − H0·d`；
  σ² = (H0·σ_d)² + 250²，σ_d = d·(ln10/5)·e_DM；加權最小二乘擬合 `v_pec = a0 + B·n̂`（n̂ 由 GLON/GLAT）。

| `des_dovekie_hd.csv` | GitHub `des-science/DES-SN5YR` → `4_DISTANCES_COVMAT/DES-Dovekie_HD.csv`（DES-Dovekie，取代 SN5YR） | CID, IDSURVEY, zHD, zHEL, MU, MUERR, MUERR_VPEC, MUERR_SYS, PROBIA_BEAMS | **1,820** SN | 2026-12-31 | `2f57019d783eaa976df80a41b0054171a2d994ee9808d715ce850c2df5720aaf` |
| `des_dovekie_stat_sys.npz` | 同上 → `STAT+SYS.npz` | `nsn`=1820、`cov` = **逆協方差** packed upper triangle (1,657,110 = 1820·1821/2) | 1,820×1,820 | 2026-12-31 | `ffd3124b32148b1372bd95fda9299269f0352a9f8eee02d416c610e38495463b` |

### ⚠️ DES-Dovekie 三個坑（官方 README 已載，但易漏）
1. **`.npz` 存嘅係【逆協方差】**（4_DISTANCES_COVMAT/README.md 原句：「the Covariance Matrices provided here are
   _inverse_ covariance matrices」）⟹ unpack packed upper triangle 之後要 `np.linalg.inv` 才係協方差；
   用錯 ⟹ sqrt(diag) 6.06 vs MUERR 0.165（比 36.8）、χ² 爆到 1.7e6。
2. **`MU` 係距離模數**（= 5log10 d_L + 25），而 Pantheon+ `m_b_corr` 係**視星等** ⟹ 兩者零點相差
   **19.34 mag**（殘差中位 −0.0283 vs −19.3682）。聯合擬合必須每邊各自常數欄，唔可以共用。
3. **協方差欄序對齊 `*_HD.csv`**，唔係 `*_Metadata.csv`（README 明言）。

### 下載指令
```
curl -sL https://raw.githubusercontent.com/des-science/DES-SN5YR/main/4_DISTANCES_COVMAT/DES-Dovekie_HD.csv
curl -sL https://raw.githubusercontent.com/des-science/DES-SN5YR/main/4_DISTANCES_COVMAT/STAT%2BSYS.npz
```

## 用途（追加）
- `scripts/85_o5_des_dovekie.py`（第 64 輪）— O5 高 z 樣本：DES 單獨 / Pantheon+ 去重 / 聯合（whitening + SVD）。

| `csp_catalog.tsv` | VizieR **`J/AJ/154/211/catalog`** = CSP DR3 (Krisciunas+2017, AJ 154, 211) | SN, z, T(Bmax), Tpeak, Dm15(B), Dm15(tem)1, Nopt, NIR | **134** SN（z 0.0037–0.0835）| 2026-12-31 | `8551deba2b7361d13e6629694b60916bbdc110a036394a19b82e1dd20f9a6143` |
| `csp_optphot.tsv` | 同上 → `OptPhot` | SN, JD, B/V/g/r/i ± err（光學時序，2,760 點）| 134 SN | 2026-12-31 | `c06953e7062d27c4105e44e4f73a27282560917efe7cd20558874d45d170bd07` |
| `csp_irphot.tsv` | 同上 → `IRPhot` | SN, JD, Y/J/H ± err（NIR 時序，2,443 點）| 118 SN | 2026-12-31 | `1be1799daacc5c916648711b7d8428bd96c5eac2836726f40163a2fd1aa131b7` |

### ⚠️ CSP 三個坑（實測）
1. **`table5`／`table6` 唔係 SN 光度** —— 佢哋係每個 SN 之**二次標準星**表（ID = secondary standard number，每 SN 多達 38 行）。
   要 SN 本身之峰值 ⟹ 用時序表 `OptPhot`／`IRPhot`，在 `|MJD − Tpeak| ≤ 12` 日內取最亮點。
2. **JD vs MJD**：時序給 **JD**（2453249.79），catalog `Tpeak`／`T(Bmax)` 給 **MJD**（53234.72）
   ⟹ `MJD = JD − 2400000.5`（差 2.4e6 日，唔換就一個峰值都取唔到）。
3. **欄名帶 `mag` 後綴**：`Bmag`／`e_Bmag`／`Ymag`…（用 `'B'` 查 hx 得 None）。

### 下載指令
```
curl -s "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/AJ/154/211/catalog&-out=SN,z,T(Bmax),Tpeak,Dm15(B),Dm15(tem)1,Nopt,NIR&-out.max=unlimited"
curl -s "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/AJ/154/211/OptPhot&-out=SN,JD,Bmag,e_Bmag,Vmag,e_Vmag,gmag,e_gmag,rmag,e_rmag,imag,e_imag&-out.max=unlimited"
curl -s "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/AJ/154/211/IRPhot&-out=SN,JD,Ymag,e_Ymag,Jmag,e_Jmag,Hmag,e_Hmag&-out.max=unlimited"
```

## 用途（追加）
- `scripts/86_o8_csp_nir.py`（第 65 輪）— O8：CSP DR3 光學 vs NIR 殘差 + Δm15 標準化 + 顏色相關檢定。

## 第 67 輪（O6）新增 — QSO 發射紅移 ＋ DLA 吸收系

| 檔 | 來源 | 欄 | 樣本 | 入庫 | sha256 |
|:--|:--|:--|--:|:--|:--|
| `dr16q_raw.tsv` | VizieR **`J/ApJS/250/8`** = SDSS **DR16Q**（Lyke+2020, ApJS 250, 8） | SDSS, z, r_z, QSO, Class | **994,974** 行（46 MB） | ✗ **留碟唔上傳**（`.gitignore`）| `d60eb150b887671e40d8476bcf53b5eba8eb62e31e5559b44da1fca56221df78` |
| `dr16q_z.npz` | 同上精簡 | `z` (float32), `qso` (int8) | 994,974 列（3.2 MB） | ✓ | `e3928d94716ae4cb3962a42af0c5c24f9c026f1e4b950cacc03ba599b344c260` |
| `dla_raw.tsv` | VizieR **`J/A+A/547/L1`** = SDSS-III **DR9 DLA**（Noterdaeme+2012, A&A 547, L1） | zqso, zabs, logNHI, CNR, BI | **12,081**（z 1.951–5.343；logN(HI) ≥ 20）| ✓ | `4b9bead7eb0a040274523066442e85c214924895f01849ab7fb593ffbee25652` |

```
curl -s "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/ApJS/250/8&-out=SDSS,z,r_z,QSO,Class&-out.max=unlimited"
curl -s "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=J/A+A/547/L1&-out=zqso,zabs,logNHI,CNR,BI&-out.max=unlimited"
```
★ 坑：DR16Q 之 `r_z` 係**旗標字串**（例 `PIPE`）唔係誤差；z 有極少數負值（−0.0106）⟹ 用 `0.3<z<5` 作主樣本。
★ 數據政策：raw 46 MB 留碟唔上傳（`.gitignore`），精簡 `.npz` 入庫（政策：`.npz` 要上傳）。

## 用途（追加）
- `scripts/87_o6_external.py`（第 67 輪）— O6：錨定統計量（距最近階比例 vs 平移 null）＋ 功率檢定 ＋ 週期掃描。
