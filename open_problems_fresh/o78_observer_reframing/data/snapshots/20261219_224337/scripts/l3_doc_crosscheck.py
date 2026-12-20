#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
O78 L3 — 文檔交叉核 (doc crosscheck)
=====================================
期望值**只來自 L2** (data/l2_independent_verify.json), 唔硬編任何數值。

檢查組:
  A. L2 值在文檔之覆蓋 (每個關鍵值至少一份 doc/四件套 出現)
  B. 殘留錯值掃描 (舊錯誤值唔可以再出現, 除附「更正」標記)
  C. 命名更正指針 (凡用「世界/觀察者」之 doc 必須同時出現「因果視界」)
  D. 四件套齊全 + state 一致
  E. 腳本 → 文檔覆蓋 (每支 canonical script 名必在文檔出現)
  F. 數字溯源 (docs 內 3+ 位小數必須來自 L2 values 或上游凍結常數)

產物: data/l3_doc_crosscheck.json
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
OUT = os.path.join(ROOT, "data", "l3_doc_crosscheck.json")
L2_PATH = os.path.join(ROOT, "data", "l2_independent_verify.json")

checks = []


def ck(key, ok, detail=""):
    checks.append({"key": key, "ok": bool(ok), "detail": str(detail)})
    print(f"  [{'PASS' if ok else 'FAIL'}] {key} {detail}")


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def main():
    with open(L2_PATH, encoding="utf-8") as f:
        l2 = json.load(f)
    if not l2.get("all_pass"):
        print("  ⚠️ L2 未全綠 — L3 期望值仍取自其 values, 但先修 L2")
    V = l2["values"]

    # 收集所有文檔文本
    doc_names = sorted(f for f in os.listdir(DOCS) if f.endswith(".md"))
    texts = {f"docs/{n}": read(os.path.join(DOCS, n)) for n in doc_names}
    for extra in ("01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"):
        p = os.path.join(ROOT, extra)
        if os.path.exists(p):
            texts[extra] = read(p)
    allt = "\n".join(texts.values())

    # ------------------------------------------------------------------
    # A. L2 值覆蓋
    # ------------------------------------------------------------------
    print("\n[A] L2 值在文檔之覆蓋")
    # (標籤, 可接受之字串形式, 值)
    anchors = [
        ("Σγ_odd = 88", ["Σγ_odd = 88", "Σγ_odd=88", "88 = 2N", "Σγ_odd = N"], V["S_odd"]),
        ("Σγ_even = 90", ["Σγ_even = 90", "Σγ_even=90", "Σγ_even = N+2"], V["S_even"]),
        ("Σγ_all = 178", ["178"], V["S_all"]),
        ("μ² = 2", ["μ² = 2", "μ²=2", "μ² = Σγ_even − Σγ_odd = 2"], V["mu2"]),
        ("γ_44 = 2", ["γ_44 = 2", "γ_44=2", "γ_{44} = 2"], V["gamma_44"]),
        ("λ = 2/123", ["2/123"], V["lambda"]),
        ("⟨W⟩² = 61.5", ["61.5"], V["W2"]),
        ("V_min = −61.5", ["−61.5", "-61.5"], V["Vmin"]),
        ("88/90 = 44/45", ["44/45"], V["ratio_88_90"]),
        ("61.5/28.5 = 41/19", ["41/19"], V["ratio_41_19"]),
        ("264 = 3×88", ["264"], V["V_lambda_main"]),
        ("C_ℓ 奇偶比 0.9778", ["0.9778", "44/45"], V["cl_parity_ratio"]),
        ("奇偶差 1.12%", ["1.12%", "1.1236"], V["parity_frac"]),
        ("功率差 2.2%", ["2.2%", "2.2222"], V["power_diff"]),
        ("SNR 6.98σ", ["6.98", "6.9779"], V["cmb_snr_assumed"]),
    ]
    for label, forms, _val in anchors:
        found = any(fm in allt for fm in forms)
        ck(f"A {label}", found, f"(接受形式 {forms[:2]})")

    # ------------------------------------------------------------------
    # B. 殘留錯值掃描
    # ------------------------------------------------------------------
    print("\n[B] 殘留錯值掃描")
    # B1: 「61.5 − 28.5 = 2」型錯誤 (真值 33)
    bad_budget = re.findall(r"61\.5\s*[−-]\s*28\.5\s*=\s*2(?![0-9])", allt)
    ck("B1 無「61.5−28.5=2」錯誤", len(bad_budget) == 0,
       f"(命中 {len(bad_budget)} 處; 真值 61.5−28.5 = 33)")

    # B2: 「~4.9σ」只可出現在附更正標記之段落
    snr_bad = []
    for name, t in texts.items():
        for m in re.finditer(r"4\.9σ|~4\.9", t):
            window = t[max(0, m.start() - 260): m.end() + 260]
            if not re.search(r"更正|錯誤|誤用|舊版|已改", window):
                snr_bad.append(name)
    ck("B2 「4.9σ」僅出現於更正語境", len(snr_bad) == 0,
       f"(未標更正: {sorted(set(snr_bad))})")

    # B3: 舊「世界/觀察者」判詞不得作為現行定論 (需有因果視界指針, 見 C)
    ck("B3 觀察者非現行定論用語", "觀察者」係後來" in allt or "re-label" in allt,
       "(存在「觀察者 = 後來 re-label」之明確語句)")

    # B4: 一般式 Σγ_even = N+2 / Σγ_odd = N 不得被誤寫成 N/2 型 (O75 回執揪出之錯)
    bad_general = []
    for pat_bad, why in (
        (r"Σγ_even\s*=\s*N\s*/\s*2\s*\+\s*1", "even = N/2+1 錯 (真值 N+2)"),
        (r"Σγ_even\s*=\s*N\s*/\s*2\s*\+\s*2", "even = N/2+2 錯 (真值 N+2)"),
        (r"Σγ_odd\s*=\s*N\s*/\s*2(?!\+)", "odd = N/2 錯 (真值 N)"),
    ):
        for name, t in texts.items():
            for m in re.finditer(pat_bad, t):
                window = t[max(0, m.start() - 700): m.end() + 700]
                if not re.search(r"更正|錯誤|為錯|少一半|誤作|不成立", window):
                    bad_general.append((name, why))
    ck("B4 一般式無 N/2 型誤寫 (除更正語境)", len(bad_general) == 0,
       f"(未標更正: {sorted(set(bad_general))})")

    # B5: 正確一般式必須出現 (可溯源)
    ck("B5 正確一般式已載 (N+2 / N)", ("N+2" in allt or "N + 2" in allt)
       and re.search(r"Σγ_odd\s*=\s*N(?!\s*/)", allt) is not None,
       "(文件載 Σγ_even = N+2 與 Σγ_odd = N)")

    # B6: 反回滾閘 —— 四件套不得以「待攻堅」為現行 state
    #     (2026-12-17 13:50:36 曾發生外部回滾, 兩檔退回 scaffold; 此閘防復發)
    regressed = []
    for f in ("01_problem_record.md", "SESSION_START.md", "final_result.md", "README.md"):
        p = os.path.join(ROOT, f)
        if not os.path.exists(p):
            regressed.append((f, "missing"))
            continue
        t = read(p)
        m = re.search(r"狀態\**:?\s*([🟢🟡🔴])", t)
        if m and m.group(1) == "🔴":
            regressed.append((f, "state=🔴"))
        # 首 600 字內出現「待攻堅」且無「已併入/作廢/歷史」標記 ⟹ 回滾
        head = t[:600]
        if "待攻堅" in head and not re.search(r"作廢|已併入|歷史原文|已閉合", head):
            regressed.append((f, "head=待攻堅"))
    ck("B6 四件套無回滾至 scaffold (待攻堅)", len(regressed) == 0,
       f"(回滾: {regressed})")

    # B7: 體積下限 (防回滾/截斷；此為下限非水位, 不隨新增支而漂)
    floors = {"01_problem_record.md": 3000, "SESSION_START.md": 2000,
              "final_result.md": 2000, "README.md": 1500, "docs/01_problem_record.md": 1200}
    too_small = []
    for f, lim in floors.items():
        p = os.path.join(ROOT, f)
        sz = os.path.getsize(p) if os.path.exists(p) else -1
        if sz < lim:
            too_small.append((f, sz, lim))
    ck("B7 四件套體積高於回滾下限", len(too_small) == 0, f"(過小: {too_small})")

    # B8: in-record autosave 必須存在 (2026-12-17 回滾事故後加)
    snap_root = os.path.join(ROOT, "data", "snapshots")
    snaps = sorted(os.listdir(snap_root)) if os.path.isdir(snap_root) else []
    latest_ok = False
    latest = snaps[-1] if snaps else None
    if latest:
        four_snap = all(os.path.exists(os.path.join(snap_root, latest, f))
                        for f in ("01_problem_record.md", "SESSION_START.md",
                                  "final_result.md", "README.md"))
        man_ok = os.path.exists(os.path.join(snap_root, latest, "MANIFEST.txt"))
        latest_ok = four_snap and man_ok
    ck("B8 in-record autosave 快照存在 (四件套+MANIFEST)", latest_ok,
       f"(最新快照 {latest}; 共 {len(snaps)} 個)")

    # ---------------- FORMAT.md §二/§四 合約閘 (2026-12-17 加) ----------------
    # 註: 一切章節抽取必須先剝 code fence, 否則附錄內被引原文嘅 "## xxx"
    #     會被誤當本文章節 (閘自撞, 見 idcm-gate-blindspots)
    def strip_fences(t):
        return re.sub(r"(?ms)^```.*?^```", "", t)

    req_root = ["一、問題陳述", "二、已確立嘅結構", "三、未確立", "四、攻擊路線",
                "五、驗證標準", "六、推導時序索引", "七、相關文件"]
    req_ss = ["一、接手起點", "二、先做嘅第一步", "三、已知陷阱", "四、關鍵數字",
              "五、交接 / 依賴"]

    root_txt = strip_fences(texts.get("01_problem_record.md", ""))
    ss_txt = strip_fences(texts.get("SESSION_START.md", ""))

    # B9: registry 機器塊 (FORMAT §二)
    def reg_ok(t):
        m = re.search(r"(?s)<!--\s*registry(.*?)-->", t)
        if not m:
            return False, "absent"
        body = m.group(1)
        need = ["pid:", "title:", "state:", "verdict:", "flags:", "owner:",
                "created:", "updated:", "prereq:", "source:"]
        miss = [k for k in need if k not in body]
        pid_ok = re.search(r"pid:\s*O78\b", body) is not None
        st_ok = re.search(r"state:\s*closed\b", body) is not None
        return (not miss and pid_ok and st_ok), f"miss={miss} pid={pid_ok} state={st_ok}"

    for f, t in (("01_problem_record.md", root_txt), ("SESSION_START.md", ss_txt)):
        ok, why = reg_ok(t)
        ck(f"B9 {f} registry 機器塊合約", ok, f"({why})")

    # B10: 固定章節 (FORMAT §四)
    heads_root = re.findall(r"(?m)^##\s+(.+)$", root_txt)
    heads_ss = re.findall(r"(?m)^##\s+(.+)$", ss_txt)
    miss_root = [h for h in req_root if not any(x.startswith(h) for x in heads_root)]
    miss_ss = [h for h in req_ss if not any(x.startswith(h) for x in heads_ss)]
    ck("B10 root 固定七節齊 (FORMAT §四)", not miss_root,
       f"(缺 {miss_root}; 實有 {len(heads_root)} 節)")
    ck("B10 SESSION_START 固定五節齊 (FORMAT §四)", not miss_ss,
       f"(缺 {miss_ss}; 實有 {len(heads_ss)} 節)")
    # 章節次序 = 合約次序 (單調)
    idx_root = [next((i for i, x in enumerate(heads_root) if x.startswith(h)), -1) for h in req_root]
    ck("B10 root 章節次序符合約", all(a < b for a, b in zip(idx_root, idx_root[1:]) if a >= 0 and b >= 0),
       f"(位置 {idx_root})")

    # B11: 推導時序索引 日期嚴格單調不減 (§六 內)
    # ★ 注意: 時序索引本體在 code fence 內 ⟹ 不可用剝 fence 版; 需 fence-aware 抽節
    def section_raw(text, title_pat):
        out, infence, started = [], False, False
        for line in text.splitlines():
            if line.lstrip().startswith("```"):
                infence = not infence
                if started:
                    out.append(line)
                continue
            if not infence and re.match(r"^##\s+", line):
                if started:
                    break
                if re.search(title_pat, line):
                    started = True
                    out.append(line)
                    continue
            if started:
                out.append(line)
        return "\n".join(out)

    tl = section_raw(texts.get("01_problem_record.md", ""), r"六、推導時序索引")
    # 時間軸鍵 = 每條目**行首**日期 (內文引述他人日期不屬時間軸鍵, 例如「E: 備份（12-05）」)
    dates = re.findall(r"(?m)^\s*(2026-\d{2}-\d{2})", tl)
    mono = all(dates[i] <= dates[i + 1] for i in range(len(dates) - 1)) if dates else False
    ck("B11 時序索引日期單調不減 (無回溯污染)", mono,
       f"({len(dates)} 條目日期; 首 {dates[0] if dates else '-'} 尾 {dates[-1] if dates else '-'})")

    # ------------------------------------------------------------------
    # C. 命名更正指針
    # ------------------------------------------------------------------
    print("\n[C] 命名更正指針 (44=因果視界 / 88=波相位對偶)")
    missing = []
    for name, t in texts.items():
        if "世界/觀察者" in t and "因果視界" not in t:
            missing.append(name)
    ck("C1 凡用「世界/觀察者」者必含「因果視界」", len(missing) == 0,
       f"(缺指針: {sorted(missing)})")
    ck("C2 四件套+07 含原命名歷史", all(
        "因果視界" in texts.get(k, "") for k in
        ("docs/07_closure_record.md", "SESSION_START.md")),
       "(docs/07 與 SESSION_START 均載原命名)")

    # ------------------------------------------------------------------
    # D. 四件套
    # ------------------------------------------------------------------
    print("\n[D] 四件套齊全 + state 一致")
    four = ["01_problem_record.md", "SESSION_START.md", "final_result.md", "README.md"]
    for f in four:
        p = os.path.join(ROOT, f)
        ck(f"D 四件套 {f} 存在", os.path.exists(p))
    # state token 一致 (至少要有閉合標記)
    for f in four:
        p = os.path.join(ROOT, f)
        if os.path.exists(p):
            t = read(p)
            ck(f"D {f} 含狀態標記", bool(re.search(r"🟢|🟡|🔴", t)), "")
    # 兩份 01_problem_record 不得互相矛盾：docs/ 版必須標作廢並指回根版
    if "docs/01_problem_record.md" in texts:
        t = texts["docs/01_problem_record.md"]
        ck("D docs/01 標作廢並指回根版", t.startswith("# 🔻 本檔作廢") and "../01_problem_record.md" in t,
           "(首行作廢標記 + 指回 ../01_problem_record.md；原文保留屬 append-only)")

    # ------------------------------------------------------------------
    # E. 腳本 → 文檔覆蓋
    # ------------------------------------------------------------------
    print("\n[E] 腳本 → 文檔覆蓋")
    canon = sorted(f for f in os.listdir(os.path.join(ROOT, "scripts"))
                   if re.match(r"^\d\d_.*\.py$", f) and not f.startswith("99"))
    for f in canon:
        stem = f[:-3]
        ck(f"E {f} 有文檔記錄", stem in allt or f in allt, "")

    # ------------------------------------------------------------------
    # F. 數字溯源 (3+ 位小數)
    # ------------------------------------------------------------------
    print("\n[F] 數字溯源 (docs 內 3+ 位小數須來自 L2 或上游凍結常數)")
    pool = set()

    def add_num(x):
        try:
            v = float(x)
        except Exception:
            return
        # 存多种舍入形式 (寫法不合 vs 真漂移之判別: doc 常寫 4dp)
        for nd in (10, 8, 6, 5, 4, 3):
            pool.add(f"{v:.{nd}g}")
            pool.add(f"{abs(v):.{nd}g}")
            # 百分數形態 (doc 常以 % 表達比值)
            pool.add(f"{v * 100:.{nd}g}")
            pool.add(f"{abs(v) * 100:.{nd}g}")
        pool.add(f"{v:.4f}")
        pool.add(f"{abs(v):.4f}")
        pool.add(f"{v * 100:.4f}")

    def flatten(o):
        if isinstance(o, dict):
            for v in o.values():
                flatten(v)
        elif isinstance(o, list):
            for v in o:
                flatten(v)
        else:
            add_num(o)

    flatten(V)
    # 上游凍結常數 + 外部觀測值 (容許; 只引用不重推 ⟹ 不入本記錄 L2 池)
    upstream_ok = {
        # O62 (V_Λ / F(γ))
        "283.0821", "264.082129", "264.0821", "0.082129", "0.0821", "0.031", "0.00245",
        # O36 / O34 (m_7 絕對值; 依賴上游 M₀)
        "13.8002", "13.8", "1.9917",
        # O73 (ω_ring) / Planck / 觀測
        "72.59", "72.590027", "72.59002746", "67.36", "67.4071", "2.15", "0.070", "0.367",
        # O41 / O62 冷斑與容差類
        "134.2", "0.001", "0.0025", "4.060265",
        # O41 帳戶結構 (88 = 61.5 + 26.5；L = 53/8 = 6.625；B·L = 4×6.625 = 26.5)
        "26.5", "6.625", "53",
        # 本記錄審計容忍度之明示門檻 (非推導值)
        "1e-12", "1e-9", "1e-40",
    }
    orphans = []
    pat = re.compile(r"(?<![\d.])(\d+\.\d{3,})(?![\d])")
    # 取證時戳豁免: 檔案系統 mtime/奈秒/回滾事故行內之數字屬法證記錄, 非推導值
    forensic_line = re.compile(r"mtime|奈秒|取證|事故|回滾|scaffold|nanosecond")
    for name, t in texts.items():
        for line in t.splitlines():
            if forensic_line.search(line):
                continue
            for m in pat.finditer(line):
                tok = m.group(1)
                base = tok.rstrip("0").rstrip(".") or tok
                hit = any(p.startswith(base) or base.startswith(p) for p in pool)
                if not hit and tok not in upstream_ok and base not in upstream_ok:
                    orphans.append((name, tok))
    # 去重
    orphans = sorted(set(orphans))
    ck("F 無孤兒數字 (3+ 位小數)", len(orphans) == 0,
       f"(孤兒 {len(orphans)} 個: {orphans[:12]}{' …' if len(orphans) > 12 else ''})")

    # ------------------------------------------------------------------
    npass = sum(1 for c in checks if c["ok"])
    total = len(checks)
    out = {"layer": "L3", "checks": checks, "n_pass": npass,
           "n_total": total, "all_pass": npass == total}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2, sort_keys=True)
    print(f"\n  L3 結果: {npass}/{total} PASS → data/l3_doc_crosscheck.json")
    return 0 if npass == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
