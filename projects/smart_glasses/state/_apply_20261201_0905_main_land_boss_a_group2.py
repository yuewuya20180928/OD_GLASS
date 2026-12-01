#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261201_0905_main_land_boss_a_group2.py
=================================================================================================
干什么:
  老板 2026-12-01 08:56 逐字回函「A组2 按照你的建议来」
  ⇒ 代录【结构侧座体口径八连问】(OI-1 / OI-2 / OI-3 / OI-5 / OI-11 / OI-12 / OI-13 / OI-14) 的决定

★★**谁是这次拍板的来源 (逐字)**★★:
  · 老板 (2026-12-01 08:56): 「A组2 按照你的建议来」 ⇒ 对 A 组第 ② 项 (结构侧座体口径 8 问) 授权按【建议默认值】
  · 4 条 to=boss      (OI-1 / OI-11 / OI-12 / OI-13) ⇒ 老板授权, 项目总工代录
  · 6 条 to=main      (OI-2 / OI-3 / OI-5 / OI-12 / OI-13 / OI-14 的 main 半边) ⇒ 项目总工按同一份 PACKET 的建议默认值裁决
  ★★**建议默认值的唯一权威源 = `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md` §A-1 (mech-lead · 2026-11-30 12:24)**
  ⇒ ★★**不是** `state/board_decision_reply_mapper.py` 的 sugg (★那一版 mtime 11-30 02:44 · 比 PACKET 旧 ⇒ 它的 OI-1 建议还是 3.4700 · 已被 PACKET 改成 4.0700★)

★★**三条落表通道 (★各自的机器判据不同·不能混用★)**★★:
  ① `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json` (★ISS-439 的【单一决策记录】)
     ⇒ 只改每条 question 的 `selected` / `selected_by` / `decided_at` 三个字段 (★schema 就这三个 + options★)
     ⇒ 机器判据 = `MECH/check_onepass_seat_caliber_decision.py` (T1 格式 + T4 耦合 + T3 全链复算 + T5 边界)
  ② `state/fragments/pm.yaml` 的 `answers` (★main 自己的分片·官方写入口 `state/frag_write.py`★)
     ⇒ merge.py 判据 = 「need 的 `to` 指定的那个 agent 的答案才算闭合」 ⇒ to=main 的 6 条由 main 答 ⇒ 闭合
  ③ `state/fragments/mech.yaml` 的 3 条 to=boss 的 need 上写 `decision` / `decided_at` (★项目总工代录老板原话★)
     ⇒ merge.py 判据 = 「需求上带 `decision` 字段 = 老板已拍板 (原话) → 直接判 answered」 (★先例: iss324_d_led_g_placement_decision★)

★★**硬边界**★★:
  ★零写板 (板三证跑前跑后逐字比对) · 零改任何闸的判据逻辑 · 零改既有页正文 (只改决策记录模板的 3 个字段 + 分片台账)
  ★零外发 · 零 spawn · 零改别的 agent 的「内容」 (mech.yaml 只在 3 条 need 上加 2 个字段, 其余逐字节不动)
  ★fail-closed: 任一验收线红 ⇒ 脚本判红退出 (不吞错)
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.chdir(ROOT)

BOARD_REL = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")
DECISION_REL = os.path.join("MECH", "BOARD_ONEPASS_SEAT_CALIBER_DECISION.json")
PACKET_REL = "MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md"
GATE = "MECH/check_onepass_seat_caliber_decision.py"
MECH_FRAG = os.path.join("state", "fragments", "mech.yaml")
PM_FRAG = os.path.join("state", "fragments", "pm.yaml")

TAG = "bak_20261201_0905_main_land_a_group2"
BOSS_STAMP = "2026-12-01T08:56+08:00"
MAIN_STAMP = "2026-12-01T09:05+08:00"

BOSS_ORIGINAL = "老板 2026-12-01 08:56 原话「A组2 按照你的建议来」"

# ============================================================ 决定表 (★唯一真源 = PACKET §A-1 的建议默认值★)
# oid -> (need key, selected, 拍板方, 落表通道)
DECISIONS = [
    ("OI-1",  "iss389_oi1_housing_width_window",        "4.0700",                     "boss",     "boss"),
    ("OI-2",  "iss389_oi2_b33_scope_window",             "contains_juart",             "main",     "main_answer"),
    ("OI-3",  "iss389_oi3_juart_landing_window",         "C3_rot90",                   "main",     "main_answer"),
    ("OI-5",  "iss389_oi5_clearance_x_tier_window",       "4.8100",                     "main",     "main_answer"),
    ("OI-11", "iss389_oi11_seat_height_window",          "lock_4.0000",                "boss",     "boss"),
    ("OI-12", "iss389_oi12_cover_criterion_window",       "path_A_criterion_unchanged", "boss+main", "boss"),
    ("OI-13", "iss389_oi13_y_zero_margin_window",         "path_B_widen_5.8000",        "boss+main", "boss"),
    ("OI-14", "iss389_oi14_dp1_correction_window",        "correct_4.0700_new_page_only", "main",  "main_answer"),
]

# ★ISS-386 期同一问题的旧登记名 (★同一件事的第二个坑位·§A-1 是当前 8 问的权威版★)
# ★关闭它们是为了不留下「同一个数两个坑位」⇒ 不是新增决定, 是同决定的去重登记★
ISS386_ALIAS = {
    "iss386_oi2_b33_land_scope":                    ("OI-2",  "contains_juart",             "main"),
    "iss386_oi3_juart_landing_dependency":          ("OI-3",  "C3_rot90",                   "main"),
    "iss386_oi5_jdebug_clearance_x_pick_one":       ("OI-5",  "4.8100",                     "main"),
    "iss386_oi12_cover_criterion_too_strict":       ("OI-12", "path_A_criterion_unchanged", "boss+main"),
    "iss386_oi13_y_zero_margin":                   ("OI-13", "path_B_widen_5.8000",        "boss+main"),
    "iss386_oi14_iss377_dp1_gap":                  ("OI-14", "correct_4.0700_new_page_only", "main"),
}
# ★iss386_oi11_seat_height_h = to=boss ⇒ 走通道③ (decision 字段) ★
ISS386_BOSS_ALIAS = "iss386_oi11_seat_height_h"


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def board_fp():
    st = os.stat(BOARD_REL)
    return {"md5": md5(BOARD_REL), "size": st.st_size, "mtime_ns": st.st_mtime_ns}


def sh(cmd):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=ROOT)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def backup(path):
    dst = "%s.%s" % (path, TAG)
    shutil.copy2(path, dst)
    return dst


def load_yaml(path):
    import yaml
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


# ============================================================ 通道③: mech.yaml 的 need 上写 decision
def insert_decision_field(text, key, decision, decided_at):
    """★在 needs_from 里定位 `- key: <key>` 那一条, 在它的末尾插入 decision / decided_at 两个字段 ★
    ★**只动这一条的两行, 其余逐字节不动** (★不用 yaml.dump 整段重写 ⇒ 不碰别人的行★)"""
    lines = text.splitlines(keepends=True)
    target = "- key: %s\n" % key
    idx = None
    for i, ln in enumerate(lines):
        if ln == target:
            idx = i
            break
    if idx is None:
        raise SystemExit("★mech.yaml 找不到 need `- key: %s` ⇒ 中止 (fail-closed)" % key)
    j = idx + 1
    while j < len(lines) and not lines[j].startswith("- key: "):
        j += 1
    ins = "  decision: %s\n  decided_at: %s\n" % (
        json.dumps(decision, ensure_ascii=False), json.dumps(decided_at, ensure_ascii=False))
    return "".join(lines[:j]) + ins + "".join(lines[j:])


def main():
    import yaml
    print("=" * 90)
    print("★ main 代录 · 老板 2026-12-01 08:56「A组2 按建议」⇒ 结构侧座体口径八连问落表")
    print("=" * 90)

    # ---------- 0. 前置 ----------
    fp_before = board_fp()
    print("\n[0] 板三证 (前) = md5 %s · size %d · mtime_ns %d" % (
        fp_before["md5"], fp_before["size"], fp_before["mtime_ns"]))

    dec_path = os.path.join(ROOT, DECISION_REL)
    with open(dec_path, encoding="utf-8") as f:
        dec = json.load(f)

    # options 合法性预检 (★selected 必须逐字 ∈ options★)
    qmap = {q["key"]: q for q in dec["questions"]}
    for oid, key, sel, who, _ch in DECISIONS:
        q = qmap.get(key)
        if q is None:
            raise SystemExit("★决策记录里没有 %s (%s) ⇒ 中止" % (oid, key))
        if sel not in q["options"]:
            raise SystemExit("★%s 的 selected %r 不在 options %r ⇒ 中止" % (oid, sel, q["options"]))
        if q.get("selected"):
            print("   ⚠ %s 已有 selected=%r ⇒ 本脚本不覆盖已拍值" % (oid, q["selected"]))
            raise SystemExit("★已拍过的项不覆盖 ⇒ 中止 (fail-closed)")

    mech_before_txt = open(MECH_FRAG, encoding="utf-8").read()
    mech_before = yaml.safe_load(mech_before_txt)
    pm_before = load_yaml(PM_FRAG)

    # ---------- 1. 备份 ----------
    b1 = backup(dec_path)
    b2 = backup(MECH_FRAG)
    b3 = backup(PM_FRAG)
    print("[1] 备份 3 件: %s · %s · %s" % (os.path.basename(b1), os.path.basename(b2), os.path.basename(b3)))

    # ---------- 2. 通道①: 决策记录 JSON ----------
    for oid, key, sel, who, _ch in DECISIONS:
        q = qmap[key]
        q["selected"] = sel
        if who == "boss":
            q["selected_by"] = "boss (老板 2026-12-01 08:56 授权「A组2 按建议」)"
        elif who == "main":
            q["selected_by"] = "main (项目总工 2026-12-01 · 按 PACKET §A-1 建议默认值裁决)"
        else:
            q["selected_by"] = "main + boss (老板 2026-12-01 08:56 授权「A组2 按建议」+ main 同链裁决)"
        q["decided_at"] = BOSS_STAMP if who in ("boss", "boss+main") else MAIN_STAMP
    dec["notes"] = (
        "★落表记录 (项目总工代录 · 2026-12-01)★ 老板 2026-12-01 08:56 逐字「A组2 按照你的建议来」 ⇒ "
        "本记录 8 条全部取 `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md` §A-1 的【建议默认值】"
        "(★唯一权威源 · mtime 2026-11-30 12:24★)。"
        "★**订正一条**: `state/board_decision_reply_mapper.py` 里 OI-1 的 sugg 仍写 `3.4700` (★该文件 mtime 11-30 02:44 · 比 PACKET 旧★) "
        "⇒ PACKET 已把 OI-1 的建议改成 `4.0700` (★条件: OI-12 = 路A ★) ⇒ 本次按 `4.0700` 落 ⇒ ★**该 mapper 的 OI-1 sugg 已过期, 待订正**。"
        "★耦合核对**: OI-12 = 路A ⇒ OI-14 = correct_4.0700_new_page_only (★不是 withdraw ★) + OI-1 = 4.0700; "
        "OI-11 = lock_4.0000 ⇒ 罩开口 Y 需求 5.8000 ⇒ OI-13 = path_B_widen_5.8000 (★两个死结同解★); "
        "OI-3 = C3_rot90 (★路A + 放大路下 C2 亦可行 ⇒ 落点可一键翻成 C2_rot90 · 板面未动 ⇒ 现在翻零代价★)。"
        "★代价已由老板一并认**: OI-13 走放大路 ⇒ 罩外观缝 + 防水防尘 + 镜脚壁厚同批重做 (两件同批)。"
    )
    tmp = dec_path + ".tmp_main"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dec, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, dec_path)
    print("[2] 通道① 决策记录 JSON: 8 条 selected 已填 (OI-1=4.0700 / OI-2=contains_juart / OI-3=C3_rot90 / "
          "OI-5=4.8100 / OI-11=lock_4.0000 / OI-12=path_A_criterion_unchanged / OI-13=path_B_widen_5.8000 / "
          "OI-14=correct_4.0700_new_page_only)")

    # ---------- 3. 通道②: pm.yaml answers (官方写入口 frag_write) ----------
    spec = importlib.util.spec_from_file_location("frag_write_mod", os.path.join(HERE, "frag_write.py"))
    fw = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fw)

    answers = []
    for oid, key, sel, who, _ch in DECISIONS:
        if _ch != "main_answer":
            continue
        answers.append({
            "key": key,
            "to": "mech-lead",
            "value": "★**main 裁决 (2026-12-01)**: ★**%s = `%s`** ★ ⇒ ★依据 = `%s` §A-1 建议默认值 (★建议·非已决定·老板 2026-12-01 08:56 授权「A组2 按建议」★)"
                     % (oid, sel, PACKET_REL),
            "ref": "%s §A-1 · %s (OI-%s) · 复算闸 MECH/check_onepass_seat_caliber_decision.py" % (PACKET_REL, DECISION_REL, oid.split("-")[1]),
        })
    for alias, (oid, sel, who) in ISS386_ALIAS.items():
        answers.append({
            "key": alias,
            "to": "mech-lead",
            "value": "★**main 裁决 (2026-12-01)**: ★**%s = `%s`** ★ ★**本条 = ISS-386 期同一问题的旧登记名 ⇒ 与 ISS-389 期同一条决定 (不重复拍)★**"
                     % (oid, sel),
            "ref": "%s §A-1 (权威版) · %s · 本条为 ISS-386 期旧登记名 (去重登记, 非新增决定)" % (PACKET_REL, DECISION_REL),
        })

    def mutate(d):
        for a in answers:
            d.setdefault("answers", []).append(a)

    fw.update_fragment("main", mutate)
    print("[3] 通道② pm.yaml answers: 追加 %d 条 (6 条当前 need + 6 条 ISS-386 期旧登记名去重)" % len(answers))

    # ---------- 4. 通道③: mech.yaml 的 3 条 to=boss need 写 decision ----------
    boss_needs = {
        "iss389_oi1_housing_width_window": ("OI-1", "4.0700"),
        "iss389_oi11_seat_height_window": ("OI-11", "lock_4.0000"),
        ISS386_BOSS_ALIAS: ("OI-11", "lock_4.0000"),
    }
    txt = mech_before_txt
    for key, (oid, sel) in boss_needs.items():
        extra = ""
        if key == ISS386_BOSS_ALIAS:
            extra = " ★本条 = ISS-386 期 OI-11 的旧登记名 ⇒ 同一决定 (去重登记, 非新增拍板)★"
        decision = ("★**%s** ⇒ ★**%s = `%s`** ★ (★按 `%s` §A-1 建议默认值 ★)★ ⇒ 项目总工代录 (★通道③: 老板决策不走 agent 间配对★)"
                    % (BOSS_ORIGINAL, oid, sel, PACKET_REL)) + extra
        txt = insert_decision_field(txt, key, decision, BOSS_STAMP)
    tmp = MECH_FRAG + ".tmp_main"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(txt)
    os.replace(tmp, MECH_FRAG)
    print("[4] 通道③ mech.yaml: 3 条 to=boss need 上各加 decision / decided_at (OI-1 / OI-11 / ISS-386 期 OI-11 旧登记名)")

    # ---------- 5. 自证: 分片 diff (只允许该改的改了) ----------
    mech_after = yaml.safe_load(open(MECH_FRAG, encoding="utf-8"))
    pm_after = load_yaml(PM_FRAG)

    def need_map(fr):
        return {n.get("key"): n for n in (fr.get("needs_from") or [])}

    mb, ma = need_map(mech_before), need_map(mech_after)
    if set(mb) != set(ma):
        raise SystemExit("★mech.yaml 的 need 集合变了 ⇒ 中止")
    diff_keys = []
    for k, n in mb.items():
        n2 = ma.get(k)
        if n != n2:
            diff_keys.append(k)
            extra = set(n2) - set(n)
            if extra - {"decision", "decided_at"}:
                raise SystemExit("★mech.yaml 的 %s 多了不该有的字段 %s ⇒ 中止" % (k, extra))
    expect_mech = set(boss_needs)
    if set(diff_keys) != expect_mech:
        raise SystemExit("★mech.yaml 改动的 need 集合 %s ≠ 预期 %s ⇒ 中止" % (sorted(diff_keys), sorted(expect_mech)))
    if len(mech_before_txt) and open(MECH_FRAG, encoding="utf-8").read().count("- key: ") != mech_before_txt.count("- key: "):
        raise SystemExit("★mech.yaml 的条目数变了 ⇒ 中止")

    ab_before = {a.get("key") for a in (pm_before.get("answers") or [])}
    ab_after = {a.get("key") for a in (pm_after.get("answers") or [])}
    added = ab_after - ab_before
    if added != {a["key"] for a in answers}:
        raise SystemExit("★pm.yaml 新增的 answer key 集合不符 ⇒ 中止: %s" % sorted(added))
    print("[5] 自证: mech.yaml 只改了 %d 条 need (各 +2 字段) · pm.yaml 只追加了 %d 条 answer ⇒ 零越权改动"
          % (len(diff_keys), len(added)))

    # ---------- 6. 验收线 (fail-closed) ----------
    results = []

    rc, out = sh("python3 %s" % GATE)
    verdict = [ln for ln in out.splitlines() if "判决" in ln or "待拍" in ln or "全拍" in ln]
    results.append(("MECH 复算闸 裸跑 (★8/8 全拍 + 无几何冲突 + 边界完好)", rc == 0,
                    "rc=%d · %s" % (rc, " / ".join(verdict[-2:]) if verdict else out.strip().splitlines()[-1:])))
    if rc != 0:
        print(out[-3000:])

    rc2, out2 = sh("python3 %s --selftest" % GATE)
    last = [ln for ln in out2.splitlines() if ln.strip()][-1:] if out2.strip() else []
    results.append(("MECH 复算闸 --selftest (反向用例全抓到)", rc2 == 0,
                    "rc=%d · %s" % (rc2, last[0] if last else "")))
    if rc2 != 0:
        print(out2[-3000:])

    rc3, out3 = sh("python3 state/merge.py")
    results.append(("merge.py (分片合并 rc=0 + 无冲突)", rc3 == 0, "rc=%d" % rc3))
    if rc3 != 0:
        print(out3[-2000:])

    rc4, out4 = sh("python3 state/advance.py --json")
    try:
        adv = json.loads(out4)
        ndec = len(adv["decisions"])
        keys = [d["key"] for d in adv["decisions"]]
        gone = [k for k in ("iss389_oi1_housing_width_window", "iss389_oi11_seat_height_window",
                            ISS386_BOSS_ALIAS) if k not in keys]
        ok4 = len(gone) == 3
        results.append(("advance.py: 三条 to=boss 的 key 已离开老板清单", ok4,
                        "decisions %d 条 · 已闭合 %s" % (ndec, gone)))
    except Exception as e:  # noqa: BLE001
        results.append(("advance.py: 三条 to=boss 的 key 已离开老板清单", False, "解析失败 %s" % e))

    rc5, out5 = sh("python3 state/check_boss_decision_onepager_closure.py")
    ok5 = rc5 == 0 and "★ 全绿" in out5
    results.append(("拍板面闭环闸 (一页页/分片/回函工具三口径同源)", ok5, "rc=%d" % rc5))
    if not ok5:
        print(out5[-3000:])

    rc6, out6 = sh("python3 state/gate_check.py")
    results.append(("gate_check.py (Q1 18/18 + 钉板闸链)", rc6 == 0, "rc=%d" % rc6))
    if rc6 != 0:
        print(out6[-2000:])

    fp_after = board_fp()
    results.append(("★板三证逐字未变 (★零写板★)", fp_after == fp_before,
                    "md5 %s · size %d" % (fp_after["md5"], fp_after["size"])))

    print("\n" + "=" * 90)
    for name, ok, detail in results:
        print("  %s %-58s %s" % ("✅" if ok else "❌", name, detail))
    bad = [n for n, ok, _d in results if not ok]
    print("=" * 90)
    if bad:
        print("★ 结论: ★**有 %d 条验收线红** ⇒ %s" % (len(bad), "; ".join(bad)))
        return 1
    print("★ 结论: ★**全绿** ⇒ 结构侧座体口径八连问已落表 (8/8) · 零写板 · 零代拍")
    return 0


if __name__ == "__main__":
    sys.exit(main())
