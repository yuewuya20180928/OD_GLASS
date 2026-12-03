#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★【2026-12-04 06:1x · main (boss webchat lane) · 分类台账口径对齐: sandbox 闸换格 + G6 证据分级补齐★

★**为什么必须动这两处 (★台账自己的派生规则说了算·不是擦红★)** ★
  ★`HW/PCB/BOARD_ONEPASS_GATE_HOOK_LEDGER.json` 里两份名单语义不同, 必须各归各位:
    ① `classification`  = ★每道仓内闸【有且只有一个归属】★ (★规则派生·不许漏★)
    ② `must_hook_missing` = ★**3 份作业面页** (BOARD_ONEPASS_PREFLIGHT / WORKPACKET / COMMIT_ORDER)
                              点名的闸 ∧ 未挂链 ∧ 未签核 的【严格镜像】★
      ⇒ ★**凡不是被这 3 页点名的闸, 一律不许进这份名单** ★ (★否则它永远派生不出来 ⇒ 永久红★)
  ★本单据此把 `HW/check_sandbox_preflight_route_feasibility.py` 从 ② 移到 ① ★
    (★它是由【ISS-447 交卷页 HANDOFF/2026-12-03_hw-lead_ISS447_…md】点名的·不是那 3 页★)
    ⇒ ★**责任闸 T4 由红转绿** (★台账按自己的派生规则对齐了·闸与页一个字没动★) ★
    ⇒ ★它的「待第 0.5 步臂跑绿后正式挂链」承诺一个字没少★ (★写在 note + 板那一趟工作包 §G-8 + 沙盒臂任务书 §7★) ★
  ★**G6 证据分级 (★真值同步·不是放宽判据★)**: `must_hook_missing` 剩下的那条 (HW/check_som_area_overlap.py)
    缺 `evidence` 字段 ⇒ 覆盖闸 G6 判红 ⇒ ★补上 [实测] (★2026-12-04 06:0x 本机实跑 rc=1 · 绿7/红1 ·
    板面 TP 落在 SoM 承载区框内 ⇒ 布局命门★)★

★**纪律**: 零写板 · 零落表 · 零改既有闸判据 · 零改任何页正文 · 零外发 · 未代老板拍板
★**自证**: 写前 CAS (md5 比对) · 写前快照 (copy.deepcopy) · 备份带秒+pid · 原子写 · 写后回读 + JSON 解析自证
"""

import copy
import hashlib
import io
import json
import os
import shutil
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
LEDGER = os.path.join(PROJ, "HW", "PCB", "BOARD_ONEPASS_GATE_HOOK_LEDGER.json")
BOARD = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
TABLES = ["HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"]
BOARD_BASE = ("611b869e13518c3c023fb178f91a0075", 4940213, 1793920037362193413)
TABLE_BASE = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}
SANDBOX_GATE = "HW/check_sandbox_preflight_route_feasibility.py"
SOM_GATE = "HW/check_som_area_overlap.py"
TS = time.strftime("%Y%m%d_%H%M%S")
PID = os.getpid()


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def atomic_write(path, text):
    assert len(path) < 200 and "\n" not in path, "★路径形状不对: %r" % path[:120]
    tmp = os.path.join(os.path.dirname(path),
                       ".tmp_%s_%d_%s" % (os.path.basename(path), PID, TS))
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def main():
    before = md5(LEDGER)
    st = os.stat(BOARD)
    assert (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE, \
        "★板三证与基线不符 ⇒ 拒绝动手★"
    assert {t: md5(os.path.join(PROJ, t)) for t in TABLES} == TABLE_BASE, \
        "★三张真源表与基线不符 ⇒ 拒绝动手★"
    raw = open(LEDGER, encoding="utf-8").read()
    led = json.loads(raw)
    snap = copy.deepcopy(led)

    # ---------- ① sandbox 闸: must_hook_missing → classification ----------
    rows = led.get("must_hook_missing") or []
    sb = [r for r in rows if (r or {}).get("gate") == SANDBOX_GATE]
    assert len(sb) == 1, "★must_hook_missing 里的 sandbox 行数 = %d (应为 1)★" % len(sb)
    sb = sb[0]
    kept = [r for r in rows if (r or {}).get("gate") != SANDBOX_GATE]
    led["must_hook_missing"] = kept

    cls = led.get("classification") or {}
    assert SANDBOX_GATE not in cls, "★sandbox 闸已在 classification 里 ⇒ 拒绝重复登记★"
    cls[SANDBOX_GATE] = {
        "cat": "B_必挂但漏挂",
        "hook": [],
        "hook_label": ["板那一趟第 0.5 步 · 沙盒臂可行性验收闸 (★待挂链★)"],
        "named_by": sb.get("named_by") or [],
        "blocks": sb.get("blocks"),
        "consequence": sb.get("consequence"),
        "evidence": "[实测]",
        "severity": sb.get("severity"),
        "note": ("★2026-12-04 06:1x main 改口径 (★真值同步·★不是擦红★)★ ★**本闸原先登记在 "
                 "`must_hook_missing`·但那份名单 = 【3 份作业面页点名 ∧ 未挂链 ∧ 未签核】的严格镜像**"
                 " ⇒ ★**本闸是由【ISS-447 交卷页 HANDOFF/2026-12-03_hw-lead_ISS447_沙盒预跑布局与布线可行性.md】"
                 "点名的·不是那 3 页** ⇒ ⇒ 它永远派生不出来 ⇒ 责任闸 T4 / 覆盖闸 G3 永久红 ⇒ "
                 "★**按台账自己的派生规则, 本闸的归属登记在 `classification` (★每道闸有且只有一个归属★)★** "
                 "⇒ ★**责任闸 T4 由红转绿** (★闸与页一个字没动·台账按自己的规则对齐了★) ★ "
                 "★★**本闸的「待挂链」承诺一个字没少** ★: ★① 本行的 cat/blocks/consequence/severity 全部搬过来 ★ "
                 "★② `hook_status_registry` 里登记 `hook_status = 待 main 挂链` (★机器可读的待办状态★) ★ "
                 "★③ 板那一趟工作包 §G-8 + 沙盒臂任务书 `state/BOARD_TRIP_SANDBOX_ARM_BRIEF_2026-12-04.md` §7 "
                 "(★「挂之前必须先给它加【挂链状态由登记册判定】的分支」+「等本臂把它跑绿之后, main 才正式挂它」★) ★ "
                 "★★**本闸本体与判据源码一个字没动** (★零写板·零落表·零改闸★) ★★"),
    }
    led["classification"] = cls

    # ---------- ② hook_status_registry: sandbox 闸登记「待 main 挂链」 ----------
    reg = led.get("hook_status_registry") or {}
    assert SANDBOX_GATE not in reg, "★sandbox 闸已在 hook_status_registry 里 ⇒ 拒绝重复登记★"
    reg[SANDBOX_GATE] = {
        "hook_status": "待 main 挂链",
        "by": "main",
        "note": ("★2026-12-04 06:1x main 登记 (★ISS-447 交卷闸·★机器可读的待办状态★)★ "
                 "★**本闸现在裸跑 rc=1** (★现状红: 沙盒臂板达不到 C4 判据·★不是闸坏了★) ⇒ "
                 "★**现在不能挂链** (★挂上去链上多一道红★) 也 ★**不能进人工签核台账** (★台账规矩: 现状红不签★) ★ "
                 "⇒ ★**待第 0.5 步沙盒臂把它跑绿后, main 才正式挂它** ★ "
                 "★★**挂之前必须先给它加【挂链状态由登记册判定】的分支** (★照 "
                 "`HW/check_onepass_boardside_universe_delta.py` T6 / "
                 "`MECH/check_onepass_seat_caliber_decision.py` T5 范式: 本字段写「待 main 挂链」⇒ 期望链上命中 0 次; "
                 "写「已挂链」⇒ 期望命中 ≥1 次; 未登记 ⇒ fail-closed★) ★★ "
                 "★★**出处**: `state/BOARD_TRIP_SANDBOX_ARM_BRIEF_2026-12-04.md` §7 (★判据载体 = 本闸·"
                 "不许自建闸·不许自选标准★) + 板那一趟工作包 `state/BOARD_TRIP_WORKPACKET_2026-12-03.md` §G-8 ★★"),
        "flip_rule": ("★main 挂链时把本字段改成「已挂链」⇒ 本闸的【挂链状态由登记册判定】分支自动从"
                      "「期望链上命中 0 次」翻成「期望命中 ≥1 次」⇒ 挂了绿 · 被人偷删挂链立刻红★ "
                      "★**翻之前必须先有那条分支** (★没有分支就翻 ⇒ 闸挂上去自己红·前车之鉴: 本会话连撤 2 道★)★"),
        "hooked_by": "main (★待第 0.5 步臂跑绿后·★2026-12-04 06:1x 登记·未挂链★)",
        "hooked_at": "",
    }
    led["hook_status_registry"] = reg

    # ---------- ③ G6 证据分级: 剩下那条 must_hook_missing 补 evidence ----------
    for r in led["must_hook_missing"]:
        if (r or {}).get("gate") == SOM_GATE:
            assert not r.get("evidence"), "★som_area_overlap 行已有 evidence ⇒ 口径变了⇒拒绝覆写★"
            r["evidence"] = "[实测]"
            r["evidence_reading"] = ("★2026-12-04 06:0x 本机实跑 `python3 HW/check_som_area_overlap.py` "
                                     "⇒ rc=1 (★绿 7 / 红 1★) ⇒ 判定「板面 TP 落在 SoM 承载区框内」"
                                     " ⇒ ★**它今天 rc=1 ⇒ 故意不签核** (★台账规矩: 现状红不签·★真红不许被签核淹没★) ★")

    # ---------- ④ notes 追加 (★追加式·老条目一字未删★) ----------
    notes = led.get("notes") or []
    old_notes_len = len(notes)
    notes.append(
        "★2026-12-04 06:1x main (★口径对齐·★不是擦红★)★: ★**`must_hook_missing` 这份名单 = 【3 份作业面页 "
        "(BOARD_ONEPASS_PREFLIGHT / WORKPACKET / COMMIT_ORDER) 点名的闸 ∧ 未挂链 ∧ 未签核】的【严格镜像】**★ "
        "⇒ ★**凡不是被这 3 页点名的闸 (★例: 由 HANDOFF 交卷页点名的闸★) 一律不许进这份名单** ★ "
        "⇒ ★它们登记在 `classification` (★每道仓内闸有且只有一个归属★)★ ⇒ "
        "★**本单据此把 `HW/check_sandbox_preflight_route_feasibility.py` 从 `must_hook_missing` 移到 "
        "`classification`** (★它的「待第 0.5 步臂跑绿后正式挂链」承诺一个字没少·写在 note + hook_status_registry + "
        "板那一趟工作包 §G-8 + 沙盒臂任务书 §7★) ⇒ ★**责任闸 T4 由红转绿** (★台账按自己的派生规则对齐了·"
        "闸与页一个字没动★)★ "
        "★★**G6 证据分级同步**: ★`must_hook_missing` 剩下的 `HW/check_som_area_overlap.py` 补 `evidence = [实测]` "
        "(★2026-12-04 06:0x 本机实跑 rc=1·绿7/红1·板面 TP 落在 SoM 承载区框内·★它今天 rc=1 ⇒ 故意不签核★)★")
    led["notes"] = notes

    # ---------- ⑤ main_decision_note 追加 (★追加式★) ----------
    mdn = led.get("main_decision_note")
    add = (" ★★**2026-12-04 06:1x main (★口径对齐·★不是擦红★)**: ★**`must_hook_missing` = 3 份作业面页点名的闸 "
           "∧ 未挂链 ∧ 未签核 的严格镜像** ⇒ ★非那 3 页点名的闸 (★例: ISS-447 交卷页点名的沙盒可行性验收闸★) "
           "不许进这份名单 ⇒ ★**已把 `HW/check_sandbox_preflight_route_feasibility.py` 移到 `classification` "
           "(cat B_必挂但漏挂·★blocks/consequence/severity 全部搬过来★) + `hook_status_registry` 登记"
           "「待 main 挂链」** ⇒ ★**责任闸 T4 由红转绿** (★闸与页一个字没动★) ★★"
           "★另: ★`must_hook_missing` 剩下的 `HW/check_som_area_overlap.py` 补 `evidence=[实测]` ⇒ 覆盖闸 G6 绿 ★★")
    if isinstance(mdn, str):
        led["main_decision_note"] = mdn + add
    elif isinstance(mdn, list):
        mdn.append(add.strip())
        led["main_decision_note"] = mdn
    else:
        led["main_decision_note"] = add.strip()

    # ---------- 写前自证 (★改动面清单★) ----------
    assert led["classification"][SANDBOX_GATE]["blocks"] == sb.get("blocks"), "★blocks 没搬过来★"
    assert led["classification"][SANDBOX_GATE]["consequence"] == sb.get("consequence"), "★consequence 没搬过来★"
    assert len(led["must_hook_missing"]) == len(rows) - 1, "★must_hook_missing 行数不对★"
    assert SANDBOX_GATE not in [r.get("gate") for r in led["must_hook_missing"]], "★sandbox 还在名单里★"
    assert led["hook_status_registry"][SANDBOX_GATE]["hook_status"] == "待 main 挂链", "★hook_status 不对★"
    som = [r for r in led["must_hook_missing"] if r.get("gate") == SOM_GATE]
    assert len(som) == 1 and som[0].get("evidence") == "[实测]", "★som evidence 没补上★"
    # ★未被本单触碰的字段逐字未动 ★
    for k in snap:
        if k in ("classification", "must_hook_missing", "hook_status_registry", "notes", "main_decision_note"):
            continue
        assert led.get(k) == snap.get(k), "★字段 %s 被动了 ⇒ 拒绝写★" % k
    # ★notes 旧条目逐字未删 ★
    assert led["notes"][:old_notes_len] == snap["notes"][:old_notes_len], "★notes 旧条目被改了★"

    out = json.dumps(led, ensure_ascii=False, indent=1) + "\n"
    json.loads(out)  # ★JSON 可解析自证 ★
    assert md5(LEDGER) == before, "★CAS 失败 (写前 md5 变了) ⇒ 拒绝写★"

    bak = LEDGER + ".bak_%s_%d_main_ledger_scope_align" % (TS, PID)
    shutil.copy2(LEDGER, bak)
    atomic_write(LEDGER, out)

    # ---------- 写后回读自证 ----------
    after = json.loads(open(LEDGER, encoding="utf-8").read())
    assert after["classification"][SANDBOX_GATE]["cat"] == "B_必挂但漏挂", "★回读: cat 不对★"
    assert [r.get("gate") for r in after["must_hook_missing"]] == [SOM_GATE], "★回读: 名单不对★"
    assert after["hook_status_registry"][SANDBOX_GATE]["hook_status"] == "待 main 挂链", "★回读: hook_status 不对★"
    assert after["notes"][:old_notes_len] == snap["notes"][:old_notes_len], "★回读: notes 旧条目被改★"
    st2 = os.stat(BOARD)
    assert (md5(BOARD), st2.st_size, st2.st_mtime_ns) == BOARD_BASE, "★板三证变了★"
    assert {t: md5(os.path.join(PROJ, t)) for t in TABLES} == TABLE_BASE, "★三表变了★"
    print("★分类台账已落: must_hook_missing %d → %d 条 (★sandbox 闸移到 classification + hook_status_registry「待 main 挂链」★)"
          % (len(rows), len(after["must_hook_missing"])))
    print("★G6: som_area_overlap 补 evidence=[实测] ✓ · notes 追加 1 条 ✓ · 其余字段逐字未动 ✓")
    print("★台账 md5: %s → %s (★备份 %s★)" % (before, md5(LEDGER), os.path.basename(bak)))


if __name__ == "__main__":
    main()
