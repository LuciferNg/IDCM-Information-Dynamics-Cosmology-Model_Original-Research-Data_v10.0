# O224 `scripts/` — the complete script chain

Four groups, all inside this folder (nothing needed from outside except `data/` and `logs/`):

| group | files | role |
|:--|:--|:--|
| **judgment chain** (rounds 1–5) | `00_contract` … `11_determinism`, `12_n4_global`, `13_party_window`, `14_census_exact`, `15_anti_convention`, `16_windows_global`, `17_windows_global_gpu`, `18_windows_global_jit`, `07_audit` (A1–A16), `lib2i` | produce every artefact in `data/`; `07_audit.py` is the standing audit |
| **driver of record** | `run_chain.sh` (dry-run by default), `run_r4_shards.sh`, `run_r4_closeout.sh`, `run_r5_ranges.sh` | reproduce any round / the whole chain |
| **round 2–5 probes** | `probe_quant`, `probe_a4b`, `probe_axisfamily`, `probe_e4mask`, `probe_relax`, `probe_r7a_fix`, `probe_v8_debug`, `probe_anti_dbg`, `probe_r4`, `probe_r5`, `bench_r5`, `prof_r5`, `probe_gpu`, `probe_gpu2` | exploratory / diagnostic steps taken between rounds |
| **close-out tools** | `measure_engines.py`, `chain_audit.py` (+ archived `chain_audit_v1.py`) | engine-cost measurement, chain-completeness audit |

* `MIRROR_PROVENANCE.md` — sha256 provenance for the mirrored probe/launcher files.
* Full chain map, round table and known limits: `../docs/07_script_chain.md`.
* Probes are CWD-dependent (they `sys.path.insert(0,'scripts')`): run them from the O224 root,
  e.g. `/usr/bin/python3 scripts/probe_r4.py`.


**2026-12-28 新增**：`19_doc_drift_audit.py`（文檔數字／引用漂移審計：C1–C5）、
`20_sq1_sequential_bound.py`（SQ1：SO 序貫模型族古典界 — C0／C_seq／C_mem(m)／C_2I；`docs/09`）。

- **2026-12-28 再加**：`21_sq2_c2i_exact.py`（SQ2：C_2I 之 GF(2) 精確判 — argmax/first8 UNSAT；隨機軸 1/20 SAT 見證 M4=960/120=8；ILS 下界 784/120；`docs/10`）。

- **2026-12-28 再加**：`22_sq3_fixed_axis_search.py`（SQ3 固定軸組：rank 599／codim 361、ILS K=80→M4=800/120、syndrome MITM wt≤4 無；`docs/11`；歸檔 `22_…_v1.py` = SA 初版）。

- **2026-12-28 再加**：`23_sq3_cpsat.py`（SQ3 CP-SAT：obj 80、dual bound 26；`docs/12`）。

- **2026-12-28 再加**：`24_sq3_cpsat_decision.py`（SQ3 判決式 CP-SAT；`docs/13`）。

- **2026-12-28 再加**：`25_sq3_gauge_reduction.py`（SQ3 gauge 化約：ker(A) 361 維 → 599 變數系統；奇偶引理 K 恆偶；CP-SAT 60 s dual bound 65；`docs/14`）。

- **2026-12-28 再加**：`26_sq3_lp_bound.py`（SQ3 壓縮系統之 parity-polytope LP 鬆弛：最優值 1.5 ⟹ 鬆弛近乎無效；`docs/14` §4）。

- **2026-12-28 再加**：`27_sq3_sat_probe.py`（SQ3 SAT 探針：parity clauses＋totalizer，Cadical195；`docs/14` §5）。

- **2026-12-28 再加**：`28_sq3_cms_probe.py`（SQ3 CryptoMiniSat XOR-native 探針：T=80 150 s 無果；`docs/14` §7）。

- **2026-12-28 再加**：`29_sq3_obstruction_packing.py`（SQ3 對偶證書檢查：obstruction 120 條、min wt 14、packing 7；`docs/14` §8）。

- **2026-12-28 再加**：`30_sq3_daemon.py`（SQ3 長期 CP-SAT daemon＋checkpoint；systemd user service `o224-sq3.service`；`docs/14` §9）。

- **2026-12-28 再加**：`31_sq3_z3_probe.py`（SQ3 z3 Optimize 探針正式化 → unknown 300 s；`docs/14` §10）。

- **2026-12-28 round 16–17**：`32_e5_global_attack.py`（n=5 攻擊：E5 表、分離恆等、池內精確、heuristic 560/120）· `33_e5_deep_search.py`（深搜 → 640/120；2-flip 局部最優）；`10_e5.py` 更正（E5 read-then-advance；`docs/15`）。

- **2026-12-29 round 18**：`34_e5_search_round18.py`（池 k=5 → 384；長搜 640 不變；3-flip 局部最優；`docs/15` §6）。

- **2026-12-29 round 19**：`35_e5_block5_exact.py`（精確 5-塊極大化：兩個方向全 62^5 枚舉，皆 640/120；`docs/15` §7）。

- **2026-12-29 round 20**：`36_e5_round20.py`（池 k=6 → 400；4-flip 全 210 子集精確枚舉，無改進；`docs/15` §8）。

- **2026-12-30 round 21**：`37_e5_outer_exact_inner.py`（外層 8 維 ＋ 精確內層；102,912 restarts → 640；外層局部最優；`docs/15` §9）。

- **2026-12-30 round 22**：`38_e5_outer_block23.py`（外層 2-塊／3-塊精確，無改進；ties=1/塊；`docs/15` §10）。

- **2026-12-30 round 23**：`39_symmetry_tiebreak.py`（2I 軸作用 60 個相異置換；tie 1200/7440；等變 mismatch 72000/892800；orbit 640 只 4/120；`docs/15` §11）。

- **2026-12-30 round 24**：`40_e5_round24.py`（vertex-outer 8 軸池 16.7M → 528；飽和 S 可達 16/16 但 |M5|=192；640 剖面 F=304,G=336；`docs/15` §12）。

- **2026-12-30 round 25**：`41_e5_round25.py`（外層 SA 88M 提案 → 608；飽和集 S=16 max 384；Z3 FAIL 照錄；`docs/15` §13）。

- **2026-12-30 round 26**：`42_e5_round26.py`（deficit 引理；640 = d=8 飽和對齊；d≤7 區域 max 432；`docs/15` §14）。

- **2026-12-30 round 27**：`43_e5_round27.py`（S48 碰撞統計 86.24% 全相異；對齊飽和 A max 12/16；signed deficit 恆等；`docs/15` §15）。

- **2026-12-30 round 28**：`44_e5_round28.py`（碰撞假說否證：無碰撞 d=0；無碰撞 max 592；d≤7 座標上升 560；`docs/15` §16）。

- **2026-12-31 round 29**：`45_e5_block6_exact.py`（6-塊精確枚舉 62⁶ = 56.8e9，6 shards，max 640 = incumbent；`docs/15` §17）。
