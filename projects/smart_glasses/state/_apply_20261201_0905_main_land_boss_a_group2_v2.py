#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261201_0905_main_land_boss_a_group2_v2.py
=================================================================================================
干什么:
  老板 2026-12-01 08:56 逐字「A组2 按照你的建议来」⇒ 代录【结构侧座体口径八连问】(8 条里的 7 条)

★★**为什么有 v2 (★v1 自曝了三条错·不是拍脑袋改的★)**★★:
  v1 (`_apply_20261201_0905_main_land_boss_a_group2.py`) 在自证环节当场中止, 原因三条:
    ① ★**通道选错**: 我按「谁拍」分通道 ⇒ 把 OI-12 / OI-13 走了 decision 字段 ⇒ ★**但 mech.yaml 里这两条 need 的 `to` 是 `main`** ⇒
       merge.py 的闭合判据 (★「need 的 `to` 指定的那个 agent 的答案才算闭合」★) 判它们【没闭合】⇒ ★**通道必须按 need.to 选, 不是按谁拍★**
    ② ★**把 ISS-386 期的旧登记名当新 need 追加了答案** ⇒ 实读 pm.yaml 发现 ★**那 7 条 2026-11-24 09:3x 就已经由 main 答过了** ⇒ 我那是【同 key 双答案】⇒ 已从备份回滚 pm.yaml
    ③ ★**OI-3 (J_UART 落点三选一) 不该现在拍** ⇒ main 2026-11-24 的裁决 (iss386_oi3) 逐字写「★**落点裁决【先于】结构件出件, 但落点本身仍挂起 (等老板的甲/乙板框第一问)★**」
       ⇒ 而本机实读板框 Edge.Cuts = **160 × 100** (★= 甲 台架板档★) ⇒ 三个落点候选的坐标只在【甲】档成立 ⇒ 拍乙则整条重算 ⇒ ★**OI-3 挂起, 不代拍★**
  ⇒ v1 的落盘已按备份回滚 (pm.yaml 回滚 ⇒ 196 条 answers / 零重复); mech.yaml 与决策记录 JSON 的 v1 落盘由 v2 幂等覆盖

★★**本轮落的 7 条 (★建议默认值的唯一权威源 = `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md` §A-1 · mech-lead · 2026-11-30 12:24★)**★★:
  OI-1  = 4.0700                      (boss)     · 出件宽 = 铜箔 2.2700 + 2×0.9000 (路A 唯一两路都绿的候选)
  OI-2  = contains_juart              (main)     · B33 范围含 J_UART (★与 main 11-24 裁决同向★)
  OI-5  = 4.8100                      (main)     · 官方 THT 铜箔 X 向总展 (★与 main 11-24 裁决同值★)
  OI-11 = lock_4.0000                 (boss)     · h 定版 4.0000 ⇒ 罩开口 Y 需求 5.8000
  OI-12 = path_A_criterion_unchanged  (boss+main) · 判据口径不改 (★与 main 11-24「判据口径不改」同向★)
  OI-13 = path_B_widen_5.8000         (boss+main) · 不接受 Y 向零余量 ⇒ 罩开口 Y 放大到 5.8000 (★与 main 11-24 同向★)
  OI-14 = correct_4.0700_new_page_only (main)   · 订正块只落新页 + 机器块, 零改老页 ISS-377 (★与 OI-12=路A 耦合✓★)
  OI-3  = ★**留空待拍**★ ⇒ 结构侧闸读数 = 【待拍 (8 条中 1 条待拍)】⇒ 结构侧尚未放行 (★这是【如实】, 不是漏拍★)

★★**三条落表通道 (★各自判据不同·互不替代★)**★★:
  ① `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json` (ISS-439 单一决策记录) ⇒ 只改 selected / selected_by / decided_at
  ② `state/fragments/pm.yaml` 的 `answers` (官方写入口 `state/frag_write.py`·原子写) ⇒ 关 need.to == main 的 5 条
  ③ `state/fragments/mech.yaml` 的 3 条 need.to == boss 的 need 上写 decision / decided_at (项目总工代录老板原话·merge.py 判据)

★★**硬边界**: 零写板 (板三证跑前跑后逐字比对) · 零改闸判据 · 零改既有页正文 · 零外发 · 零 spawn · 零越权改别人的分片
"""
from __future__ import annotations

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

TAG = "bak_20261201_0915_main_land_a_group2_v2"
BOSS_STAMP = "2026-12-01T08:56+08:00"
MAIN_STAMP = "2026-12-01T09:15+08:00"
BOSS_ORIGINAL = "老板 2026-12-01 08:56 原话「A组2 按照你的建议来」"

# oid, need key, selected, 拍板方, 通道
DECISIONS = [
    ("OI-1",  "iss389_oi1_housing_width_window",         "4.0700",                       "boss",     "boss"),
    ("OI-2",  "iss389_oi2_b33_scope_window",              "contains_juart",               "main",     "main_answer"),
    ("OI-5",  "iss389_oi5_clearance_x_tier_window",        "4.8100",                       "main",     "main_answer"),
    ("OI-11", "iss389_oi11_seat_height_window",           "lock_4.0000",                  "boss",     "boss"),
    ("OI-12", "iss389_oi12_cover_criterion_window",        "path_A_criterion_unchanged",   "boss",     "main_answer"),
    ("OI-13", "iss389_oi13_y_zero_margin_window",          "path_B_widen_5.8000",          "boss",     "main_answer"),
    ("OI-14", "iss389_oi14_dp1_correction_window",         "correct_4.0700_new_page_only", "main",     "main_answer"),
]
HELD = ("OI-3", "iss389_oi3_juart_landing_window", "C3_rot90 / C2_rot90 / C1_rot270")

BOSS_NEEDS = {
    "iss389_oi1_housing_width_window": ("OI-1", "4.0700"),
    "iss389_oi11_seat_height_window": ("OI-11", "lock_4.0000"),
    "iss386_oi11_seat_height_h": ("OI-11", "lock_4.0000"),
}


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


def insert_decision_field(text, key, decision, decided_at):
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
    if any(ln.startswith("  decision:") for ln in lines[idx:j]):
        # ★幂等: v1 已经写过 ⇒ 逐字一致就跳过, 不一致就中止 (★绝不覆盖别人的内容★)
        cur = [ln for ln in lines[idx:j] if ln.startswith("  decision:")][0]
        if cur == ins.splitlines(True)[0]:
            return text
        raise SystemExit("★mech.yaml 的 %s 已有 decision 且与本脚本不一致 ⇒ 中止 (fail-closed)" % key)
    return "".join(lines[:j]) + ins + "".join(lines[j:])


def main():
    import yaml
    print("=" * 92)
    print("★ main 代录 · 老板 2026-12-01 08:56「A组2 按建议」⇒ 结构侧座体口径八连问落表 (v2 · 7/8)")
    print("=" * 92)

    fp_before = board_fp()
    print("\n[0] 板三证 (前) = md5 %s · size %d" % (fp_before["md5"], fp_before["size"]))

    dec_path = os.path.join(ROOT, DECISION_REL)
    with open(dec_path, encoding="utf-8") as f:
        dec = json.load(f)
    qmap = {q["key"]: q for q in dec["questions"]}

    for oid, key, sel, who, _ch in DECISIONS:
        q = qmap.get(key)
        if q is None:
            raise SystemExit("★决策记录里没有 %s ⇒ 中止" % oid)
        if sel not in q["options"]:
            raise SystemExit("★%s 的 %r 不在 options ⇒ 中止" % (oid, sel))
        if q.get("selected") and q["selected"] != sel:
            raise SystemExit("★%s 已被拍成 %r (本脚本要 %r) ⇒ 不覆盖 ⇒ 中止" % (oid, q["selected"], sel))

    mech_txt_before = open(MECH_FRAG, encoding="utf-8").read()
    mech_before = yaml.safe_load(mech_txt_before)
    pm_before = yaml.safe_load(open(PM_FRAG, encoding="utf-8"))

    # 需要回答的 need 集合 (按 mech.yaml 的 need.to 取)
    need_to = {n.get("key"): n.get("to") for n in (mech_before.get("needs_from") or [])}
    for oid, key, _s, _w, _c in DECISIONS:
        if need_to.get(key) != ("boss" if _c == "boss" else "main"):
            raise SystemExit("★%s (%s) 的 need.to=%r 与本脚本的通道假设不符 ⇒ 中止"
                             % (oid, key, need_to.get(key)))
    held_q = qmap.get(HELD[1])
    if held_q is None:
        raise SystemExit("★决策记录里没有 OI-3 ⇒ 中止")
    if held_q.get("selected"):
        print("   ⚠ OI-3 已有 selected=%r ⇒ 本脚本不再动它" % held_q["selected"])

    b1, b2, b3 = backup(dec_path), backup(MECH_FRAG), backup(PM_FRAG)
    print("[1] 备份 3 件 (★v1 那次的备份也在盘·不覆盖★)")

    # ---------- 通道① ----------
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
    q3 = qmap[HELD[1]]
    q3["selected"] = ""
    q3["selected_by"] = ""
    q3["decided_at"] = ""
    dec["notes"] = (
        "★落表记录 (项目总工代录 · 2026-12-01 09:15)★ 老板 2026-12-01 08:56 逐字「A组2 按照你的建议来」 ⇒ "
        "本记录 8 条里落 7 条, 取值全部 = `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md` §A-1 的【建议默认值】"
        "(★唯一权威源 · mtime 2026-11-30 12:24★)。"
        "★**订正一条**: `state/board_decision_reply_mapper.py` 里 OI-1 的 sugg 仍写 `3.4700` (★该文件 mtime 11-30 02:44 · 比 PACKET 旧★) "
        "⇒ PACKET 已把 OI-1 的建议改成 `4.0700` (★条件: OI-12 = 路A ★) ⇒ 本次按 `4.0700` 落 ⇒ ★**该 mapper 的 OI-1 sugg 已过期, 待订正**。"
        "★耦合核对 (★机器闸 T4 逐条✓★)**: OI-12 = 路A ⇒ OI-14 = correct_4.0700_new_page_only (★不是 withdraw★) + OI-1 = 4.0700; "
        "OI-11 = lock_4.0000 ⇒ 罩开口 Y 需求 5.8000 ⇒ OI-13 = path_B_widen_5.8000 (★两个死结同解★)。"
        "★**OI-3 留空 = 挂起, 不是漏拍**: main 2026-11-24 09:3x 的裁决 (need `iss386_oi3_juart_landing_dependency`) 逐字写"
        "「★**落点裁决【先于】结构件出件, 但落点本身仍挂起 (等老板的甲/乙板框第一问)★**」⇒ ★**本机实读板框 Edge.Cuts = 160 × 100** "
        "(★= 甲 台架板档★) ⇒ 三个落点候选的坐标只在【甲】档成立 ⇒ ★**拍乙则整条重算 ⇒ 本轮不代拍★** "
        "⇒ ★**老板回 A 组第 ① 项 (甲/乙) 后, OI-3 一句话落死 (PACKET 建议 C3_rot90; 若甲 ⇒ ISS-379 倾向 C2_rot90 也可行, 两值都绿, 板面未动 ⇒ 现在翻零代价)★**"
        "★代价已由老板一并认 (★随「按建议」一并生效★)**: OI-13 走放大路 ⇒ 罩外观缝 + 防水防尘 + 镜脚壁厚同批重做 (两件同批)。"
    )
    tmp = dec_path + ".tmp_main"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dec, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, dec_path)
    print("[2] 通道① 决策记录 JSON: 7 条 selected 已填 (OI-3 留空=挂起)")

    # ---------- 通道② ----------
    spec = importlib.util.spec_from_file_location("frag_write_mod", os.path.join(HERE, "frag_write.py"))
    fw = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fw)

    answers = []
    for oid, key, sel, who, _ch in DECISIONS:
        if _ch != "main_answer":
            continue
        boss_part = ("· ★**老板 2026-12-01 08:56 授权「A组2 按建议」★**" if who == "boss"
                     else ("· ★**老板 2026-12-01 08:56 授权「A组2 按建议」(共拍) + main 同链裁决★**" if who == "boss+main"
                           else "· main 同链裁决"))
        answers.append({
            "key": key,
            "to": "mech-lead",
            "value": ("★**%s = `%s`** ★ ⇒ ★依据 = `%s` §A-1 建议默认值 (★建议·非已决定·%s★)"
                      % (oid, sel, PACKET_REL, boss_part)),
            "ref": ("%s §A-1 · %s (%s) · 复算闸 MECH/check_onepass_seat_caliber_decision.py" % (PACKET_REL, DECISION_REL, oid)),
        })
    # ★★**to=boss 的两条 (OI-1 / OI-11) 不在这里加 answer** ⇒ merge.py 的闭合判据 = 「need 的 to 指定的那个 agent 的答案才算闭合」
    # ⇒ main 写的 answer 对 need.to=boss 而言是【foreign answer】⇒ 既闭合不了, 又会污染读数 ⇒ ★**只走通道③ (decision 字段)★**

    def mutate(d):
        for a in answers:
            d.setdefault("answers", []).append(a)

    fw.update_fragment("main", mutate)
    print("[3] 通道② pm.yaml answers: 追加 %d 条 (5 条 need.to=main 的闭合件 + 2 条 to=boss 的同值留痕)" % len(answers))

    # ---------- 通道③ ----------
    txt = mech_txt_before
    for key, (oid, sel) in BOSS_NEEDS.items():
        extra = " ★本条 = ISS-386 期 OI-11 的旧登记名 ⇒ 同一决定 (去重登记, 非新增拍板)★" if key.startswith("iss386") else ""
        decision = ("★**%s** ⇒ ★**%s = `%s`** ★ (★按 `%s` §A-1 建议默认值 ★)★ ⇒ 项目总工代录 (★通道③: 老板决策不走 agent 间配对★)"
                    % (BOSS_ORIGINAL, oid, sel, PACKET_REL)) + extra
        txt = insert_decision_field(txt, key, decision, BOSS_STAMP)
    tmp = MECH_FRAG + ".tmp_main"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(txt)
    os.replace(tmp, MECH_FRAG)
    print("[4] 通道③ mech.yaml: 3 条 need.to=boss 的 need 上各加 decision / decided_at")

    # ---------- 5. 自证 ----------
    mech_after = yaml.safe_load(open(MECH_FRAG, encoding="utf-8"))
    pm_after = yaml.safe_load(open(PM_FRAG, encoding="utf-8"))
    mb = {n.get("key"): n for n in (mech_before.get("needs_from") or [])}
    ma = {n.get("key"): n for n in (mech_after.get("needs_from") or [])}
    if set(mb) != set(ma):
        raise SystemExit("★mech.yaml 的 need 集合变了 ⇒ 中止")
    diff_keys = []
    for k, n in mb.items():
        n2 = ma[k]
        if n != n2:
            diff_keys.append(k)
            extra = set(n2) - set(n)
            if extra - {"decision", "decided_at"}:
                raise SystemExit("★mech.yaml 的 %s 多了不该有的字段 %s ⇒ 中止" % (k, extra))
    if set(diff_keys) != set(BOSS_NEEDS):
        raise SystemExit("★mech.yaml 改动的 need 集合 %s ≠ 预期 %s ⇒ 中止" % (sorted(diff_keys), sorted(BOSS_NEEDS)))
    keys_after = [a.get("key") for a in (pm_after.get("answers") or [])]
    dup = sorted({k for k in keys_after if keys_after.count(k) > 1})
    if dup:
        raise SystemExit("★pm.yaml 出现同 key 双答案 %s ⇒ 中止" % dup)
    if len(keys_after) != len(set(keys_after)):
        raise SystemExit("★pm.yaml answers 有重复 ⇒ 中止")
    print("[5] 自证: mech.yaml 只改了 %d 条 need (各 +2 字段) · pm.yaml 追加 %d 条 answer 且零重复"
          % (len(diff_keys), len(answers)))

    # ---------- 6. 验收线 ----------
    results = []
    rc, out = sh("python3 %s" % GATE)
    verdict = [ln.strip() for ln in out.splitlines() if "判决" in ln]
    pending = [ln.strip() for ln in out.splitlines() if "待拍" in ln]
    ok_gate = rc == 0 and any(("待拍" in v and "1 条" in v) for v in pending)
    results.append(("MECH 复算闸: rc=0 + 读数【待拍 8 条中 1 条 = OI-3 挂起】", ok_gate,
                    "rc=%d · %s" % (rc, verdict[-1] if verdict else "")))
    if not ok_gate:
        print(out[-4000:])

    rc2, out2 = sh("python3 %s --selftest" % GATE)
    last = [ln for ln in out2.splitlines() if ln.strip()][-1:] if out2.strip() else []
    results.append(("MECH 复算闸 --selftest (反向用例全抓到)", rc2 == 0, "rc=%d · %s" % (rc2, last[0] if last else "")))
    if rc2 != 0:
        print(out2[-3000:])

    rc3, out3 = sh("python3 state/merge.py")
    results.append(("merge.py (rc=0 + 无冲突 + 3 条 to=boss 已 answered)", rc3 == 0, "rc=%d" % rc3))
    if rc3 != 0:
        print(out3[-2000:])

    rc4, out4 = sh("python3 state/advance.py --json")
    try:
        adv = json.loads(out4)
        keys = [d["key"] for d in adv["decisions"]]
        gone = [k for k in BOSS_NEEDS if k not in keys]
        ok4 = len(gone) == len(BOSS_NEEDS)
        results.append(("advance.py: 3 条 to=boss 的 key 已离开老板清单", ok4,
                        "decisions %d 条 (原 40) · 已闭合 %s" % (len(adv["decisions"]), gone)))
    except Exception as e:  # noqa: BLE001
        results.append(("advance.py: 3 条 to=boss 的 key 已离开老板清单", False, "解析失败 %s" % e))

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
    results.append(("★板三证逐字未变 (零写板)", fp_after == fp_before,
                    "md5 %s · size %d" % (fp_after["md5"], fp_after["size"])))

    print("\n" + "=" * 92)
    for name, ok, detail in results:
        print("  %s %-62s %s" % ("✅" if ok else "❌", name, detail))
    print("=" * 92)
    bad = [n for n, ok, _d in results if not ok]
    if bad:
        print("★ 结论: ★**有 %d 条验收线红** ⇒ %s" % (len(bad), "; ".join(bad)))
        return 1
    print("★ 结论: ★**全绿** ⇒ 8 问落 7 条 (OI-3 挂起待甲/乙) · 零写板 · 零代拍")
    return 0


if __name__ == "__main__":
    sys.exit(main())
