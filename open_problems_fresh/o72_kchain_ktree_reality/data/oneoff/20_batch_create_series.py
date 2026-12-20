#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
⛔ 永久停寫版（2026-12-17 重寫）— 原檔存檔於 `20_batch_create_series.py.bak.20261217`
   原 sha256 = bba7f5a28020e5bd212f3eb8ef819a7ceab5eff71d29f0b6c35183e04ba3a23c

【事故】2026-12-17 13:50:36 本腳本（舊版）用 "w" 模式覆寫 o76–o87 共 24 檔
        （docs/01_problem_record.md + SESSION_START.md），摧毀其他 session 之
        已提交／未提交工作；需由 .git/objects 直讀 HEAD blob 還原（14 還原／9 相同／1 不可考）。

【本版設計原則 — 物理保證，非約定】
   ① 全檔**零寫入呼叫**：所有 open(...,"w")、os.makedirs、os.replace 已移除。
   ② `_install_write_blocker()` 於 **import 後第一件事** 執行，monkeypatch
      builtins.open / io.open / os.* / shutil.* / pathlib.Path.* 之寫入路徑 ⟹
      即使日後有人把寫入 code 貼回本檔，執行時亦會 raise WriteBlocked，**不可能落地**。
   ③ 任何 argv 組合（含舊逃生旗標 --i-know-this-overwrites-other-records）皆無法解鎖寫入。
   ④ 保留 SERIES 清單作 provenance；`--inventory` 只做**唯讀**現況列印。

用法：
   python3 20_batch_create_series.py               → 拒絕執行（exit 1）
   python3 20_batch_create_series.py --inventory   → 唯讀列印 24 個目標現況（exit 0）
"""
import builtins
import io
import os
import sys

# ══════════════════════════════════════════════════════════════════════════
# ① 寫入封鎖 —— 必須在任何其他邏輯之前安裝
# ══════════════════════════════════════════════════════════════════════════
class WriteBlocked(PermissionError):
    """本檔已永久停寫；任何寫入企圖皆為程式錯誤。"""


def _raise_write_blocked(*_a, **_k):
    raise WriteBlocked(
        "⛔ 本檔已永久停寫（2026-12-17 事故後重寫）："
        "禁止以本腳本寫入任何檔案。原邏輯見 20_batch_create_series.py.bak.20261217"
    )


_REAL_OPEN = builtins.open
_WRITE_CHARS = set("wax+")


def _guarded_open(file, mode="r", *a, **k):
    if any(c in mode for c in _WRITE_CHARS):
        raise WriteBlocked(
            f"⛔ 拒絕寫入：{file!r}（mode={mode!r}）— 本檔已永久停寫"
        )
    return _REAL_OPEN(file, mode, *a, **k)


def _install_write_blocker():
    setattr(builtins, "open", _guarded_open)
    setattr(io, "open", _guarded_open)
    # os 層
    for name in ("remove", "unlink", "rename", "replace", "rmdir", "mkdir",
                 "makedirs", "removedirs", "truncate"):
        if hasattr(os, name):
            setattr(os, name, _raise_write_blocked)
    # shutil 層
    try:
        import shutil
        for name in ("copy", "copy2", "copyfile", "copytree", "move", "rmtree"):
            if hasattr(shutil, name):
                setattr(shutil, name, _raise_write_blocked)
    except ImportError:
        pass
    # pathlib 層
    try:
        import pathlib
        for name in ("write_text", "write_bytes", "touch", "unlink", "mkdir",
                     "rename", "replace", "symlink_to", "hardlink_to"):
            if hasattr(pathlib.Path, name):
                setattr(pathlib.Path, name, _raise_write_blocked)
    except ImportError:
        pass


_install_write_blocker()

# ══════════════════════════════════════════════════════════════════════════
# ② Provenance：原移交清單（唯讀資料，永不寫出）
# ══════════════════════════════════════════════════════════════════════════
_IDCM_REPO = os.path.dirname(os.path.abspath(__file__))
while not (os.path.isdir(os.path.join(_IDCM_REPO, "open_problems_fresh"))
           and os.path.isdir(os.path.join(_IDCM_REPO, "main_problems"))):
    _up = os.path.dirname(_IDCM_REPO)
    if _up == _IDCM_REPO:
        break
    _IDCM_REPO = _up

BASE = os.path.join(_IDCM_REPO, "open_problems_fresh")

# (編號, slug, 標題, 來源, 前置, 定位, 優先度)
SERIES = [
    ("76", "z_redshift_translation", "z 紅移翻譯 (非膨脹紅移)",
     "O72 H6 (docs/12, 19)",
     "O51 (D_app), O73 (ω_ring), O72 (docs/01-19)",
     "IDCM 冇膨脹 → z 紅移點嚟? 建立 D_app(ℓ) ↔ 距離-紅移關係, 用 LCDM 語言解釋全部紅移觀測 (超新星, BAO, CMB)。",
     "★★★"),
    ("77", "occam_deep", "Occam 對照深化",
     "O72 H7 (docs/04, 12)",
     "O73 (ω_ring 鎖定), O72 (docs/04 Occam 表)",
     "ΛCDM 6 參數 ↔ IDCM 結構完整對照: 每個參數嘅 IDCM 對應/取代/缺口。加入 H1-H5 發現 (ω_ring 鎖定, 44 系樽頸)。",
     "★★"),
    ("78", "observer_reframing", "觀察者 re-framing (90/88 形而上學?)",
     "O72 H8 (docs/12)",
     "O72 (docs/13 H2 平凡發現)",
     "「世界/觀察者 90/88」係咪形而上學? 90/88 已證係平凡奇偶性質 (H2), re-framing 意義下降 — 純數學 re-framing (冇「觀察者」字眼) 定係放棄?",
     "★★"),
    ("79", "postdiction_vs_prediction", "post-diction vs blind prediction",
     "O72 H9 (docs/06, 12)",
     "O73 (7 預言), O72 (docs/06)",
     "所有 IDCM 閉合係 post-diction 定 blind prediction? 完整清單: 每個閉合係「閉合前已有預言」定「閉合後貼標籤」? O73 7 預言 (P1-P7) 嘅真實預言性。",
     "★★"),
    ("80", "wfield_lagrangian", "W-field Lagrangian (L_W ↔ QFT)",
     "O72 H10 (docs/12, 17, 18)",
     "O39 (SSB 勢), O62 (V_Λ), O72 (docs/17-18)",
     "W-field 嘅完整 Lagrangian: 由 O39 SSB 勢 V(W)=−μ²|W|²+λ|W|⁴ 出發, 建立 free+interaction 完整 QFT 語言 (kinetic, potential, gauge?)。",
     "★★"),
    ("81", "eom_unification", "EOM 統一 (free 定 sine-Gordon?)",
     "O72 場論學家 Q3 (docs/17)",
     "O39 (SSB), 調律者框架 (sine-Gordon), O72 (docs/17)",
     "場論學家 Q3: 兩個框架並存 (free lattice scalar + sine-Gordon 調律者), 冇統一 Lagrangian。統一 EOM/勢: free 定 sine-Gordon? 定係兩者不同極限?",
     "★★★"),
    ("82", "mass_generation", "質量生成翻譯 (γ_k ↔ 粒子質量, 1-loop 自能)",
     "O72 場論學家 Q8 (docs/17, 18)",
     "O54 (SM 質量閉合), O36 (質量生成 = 二階自能), O72 (docs/18)",
     "場論學家 Q8: 質量喺 QFT 係 Yukawa/Higgs 產生, γ_k 係 ring 模式頻率, 點解等於粒子質量? 需要完整 1-loop 自能計算 Σ(p), 由 Lagrangian 推導 m_e/m_μ/m_τ。",
     "★★★"),
    ("83", "correlator_cmb", "Correlator ⟨φφ⟩ ↔ C_ℓ",
     "O72 場論學家 Q5 (docs/17, 18)",
     "cmb_cl (C_ℓ 閉合), O72 (docs/18)",
     "場論學家 Q5: 譜 ≠ correlator。定義 ⟨φ(x)φ(y)⟩ (2-point function), 由 Lagrangian 推導 CMB C_ℓ, 唔係拼湊。",
     "★★★"),
    ("84", "vacuum_energy_unified", "真空能統一 (90/88/283.0821) + renormalization",
     "O72 場論學家 Q7 (docs/17)",
     "O39 (⟨W⟩²=61.5), O62 (V_Λ=283.0821), O72 (docs/17)",
     "場論學家 Q7: 90 (44-site 譜和), 88/90 (88-site 奇偶), 283.0821 (V_Λ), −61.5 (V_min) — 四個「能量」冇統一框架。建立 renormalization scheme, 統一真空能。",
     "★★"),
    ("85", "su12_breaking", "SU(12) → SM breaking chain",
     "O72 場論學家 Q6 (docs/17, 18)",
     "O59 (su(12)), O54 (CKM/PMNS), O53 (CY₃)",
     "場論學家 Q6: SU(12) 係 global 定 gauge? 冇 gauge boson。建立 SU(12) → SU(3)×SU(2)×U(1) breaking chain, gauge boson 質量 (Higgs 機制)。",
     "★★★"),
    ("86", "sm_gr_coupling", "SM × IDCM × GR 耦合 Lagrangian",
     "O72 場論學家 Q10 (docs/17, 18)",
     "O39 (SSB), O73 (ω_ring), O62 (V_Λ)",
     "場論學家 Q10 (致命): 冇 SM × IDCM × GR 耦合。建立 metric coupling, 定義 spacetime 身份 (FLRW 係 approximation?)。z 紅移 (O76) 係前置。",
     "★★★"),
    ("87", "mode_1496_physics", "1496 模式物理 (或者放棄)",
     "O72 H5 延伸 (docs/16)",
     "O61 (通量子 66/90), O72 (docs/16)",
     "1496 = 44×34 複合模式冇粒子譜對應 (SM ~100)。搵物理 (計算/通信?) 或者正式放棄「1496 有物理」claim。",
     "★★"),
]

TARGET_FILES = ("docs/01_problem_record.md", "SESSION_START.md")


# ══════════════════════════════════════════════════════════════════════════
# ③ 唯讀用途
# ══════════════════════════════════════════════════════════════════════════
def inventory():
    """唯讀列印 24 個目標檔現況（不開啟任何寫入）。"""
    print("=" * 78)
    print("O76–O87 移交目標現況（唯讀；本腳本永久停寫）")
    print("=" * 78)
    exist = miss = 0
    for num, slug, title, *_ in SERIES:
        d = os.path.join(BASE, f"o{num}_{slug}")
        print(f"\no{num}_{slug}  — {title}")
        for rel in TARGET_FILES:
            p = os.path.join(d, rel)
            if os.path.isfile(p):
                exist += 1
                with _REAL_OPEN(p, "r", encoding="utf-8", errors="replace") as f:
                    first = ""
                    for ln in f:
                        if ln.strip():
                            first = ln.strip()[:56]
                            break
                print(f"   ✓ {rel:<30} {os.path.getsize(p):>7} B  {first}")
            else:
                miss += 1
                print(f"   ✗ {rel:<30} （不存在）")
    print()
    print(f"合計：存在 {exist}｜不存在 {miss}｜總 {len(SERIES) * len(TARGET_FILES)}")
    print("本腳本未寫入任何檔案（寫入路徑已於 import 時封鎖）。")


def main(argv):
    if "--inventory" in argv:
        inventory()
        return 0
    print("⛔ 已永久停用：本檔曾覆寫 o76–o87 共 24 檔（2026-12-17 事故）。")
    print("   現版本零寫入能力：open(...,'w') / os.makedirs / os.replace 等已在 import 時封鎖。")
    print("   任何 argv（含 --i-know-this-overwrites-other-records）皆不能解鎖。")
    print("   要建新 O 系列：改用 problem_register/register.py + 人工 append。")
    print("   要睇 24 個目標現況（唯讀）：加 --inventory")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
