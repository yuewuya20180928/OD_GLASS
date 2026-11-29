#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20260725_0720_cron775d_r98_sign414_415_416.py
================================================================================
★cron 775d9893 (ARS45 继续执行后继计划) · 2026-11-25 07:2x · 签收 3 条★

★**做什么**: 签收 ISS-414 (hw-lead) / ISS-415 (mech-lead) / ISS-416 (sw-lead)
            —— ★**main 本机独立复核, 不抄任何 agent 报告**★

★**为什么本 job 签收 (★不是抢兄弟 job 的活★)**:
  ★ 兄弟 job `fb67af40` (队列自动派活 · :07/:37) 在 **06:37** 那趟派出了这三条, 它的会话
    transcript 停在 06:34:46 ⇒ **它这一轮已经结束** ⇒ 三条交卷 (06:42/06:43/06:45) 落在
    它之后 ⇒ **它不会签这三条**
  ★ 三个 agent 的写会话**全部 `done`** ⇒ 槽位已空, 但台账 status 仍是 `fixing`
    ⇒ ★**`advance.py` 的 in_flight 规则会一直挡住这三个 agent** ⇒ 队列被"已交卷但仍 fixing"占死
    ⇒ ★**签收 = 释放槽位** ★
  ★ 三条都是 PCB 线·纯分析类·零写板 ⇒ 合「板只改一次」纪律 ①

★**铁律**:
  ① 零写板 / 零落表 (只动 issue_log) / 零改既有闸 / 零改既有页正文 / 零挂链 / 零外发
  ② CAS 守卫 (两层): ★写盘前【文件级 md5 对拍】(★防兄弟 job 并发写台账★) + 写回后
     【逐条条目 md5 对拍】(★其余 408 条逐字不变★)
  ③ 原子写: 先写 .tmp 再 os.replace
  ④ 幂等: 已 verified ⇒ 跳过 (不重复写)
  ⑤ ★**verify_by 必须是 main** (★修复人不能自验★)
"""
import hashlib
import os
import shutil
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
LOG = os.path.join(HERE, "issue_log.yaml")
NOW = "2026-11-25 07:2x"

BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME_NS = 1793920037362193413


def entry_md5(it):
    return hashlib.md5(yaml.safe_dump(it, allow_unicode=True, sort_keys=True).encode("utf-8")).hexdigest()


def file_md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def sha(path):
    with open(path, "rb") as f:
        h = hashlib.md5()
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ★★本机实跑读数 (★零抄任何 agent 报告★) ★★
SIGN = {
    "ISS-414": {
        "verify_result": (
            "✅ verified (★main 2026-11-25 07:1x 本机独立复核 · 不抄任何 agent 报告★) ⇒ "
            "★**新闸 `HW/check_onepass_patch_landing_gate.py` `--selftest` rc=0 · 末行逐字 `ALL TESTS PASS` "
            "(★用例共 13 条 = 正向 1 + 反向 12 · 通过 13 失败 0★)** ★ · "
            "★**裸跑 rc=1 (★红的是现状: 补丁 P1~P5 还没落 ⇒ 新闸 T1/T2/T3 红·设计意图★)** ★ · "
            "★**交卷页在盘 `HANDOFF/2026-11-25_hw-lead_ISS414_补丁沙盒预演与落地闸.md` (41,605 B)** ★ · "
            "★**真相页在盘 `HW/PCB/BOARD_ONEPASS_PATCH_SANDBOX_PREFLIGHT.md`** ★ · "
            "★**新闸在盘 `HW/check_onepass_patch_landing_gate.py` (36,508 B)** ★ · "
            "★**自有分片 `state/fragments/hw.yaml` 命中 iss414 = 16** ★ · "
            "★**零挂链自证: `grep -c check_onepass_patch_landing_gate state/gate_check.py` = 0** ★ · "
            "★**板三证逐字未动: md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / "
            "mtime ns `1793920037362193413` (★19 天·与本轮开工前逐字相同★)** ★ + "
            "★**网表 `6aee500e…` / 脚表 `9174309d…` / BOM `5b999399…` 三 md5 未变** ★ + "
            "★**main 地界三件 (`HW/check_onepass_preflight_coverage.py` = `fc37ea0e…` / "
            "`BOARD_ONEPASS_PREFLIGHT.md` = `192873f6…` / `BOARD_ONEPASS_WORKPACKET.md` = `00b0ea5b…`) "
            "逐字未变 (★本单只出建议·零落表★)** ★ ⇒ "
            "★**零写板 · 零落表 · 零改既有闸判据 · 零改既有页面正文 · 未代老板拍板** ★ ⇒ "
            "★**`state/gate_check.py` rc=0 (Q1 18/18 · hw-lead 6/6 · 钉板闸①~⑩ 全绿) + "
            "`state/merge.py` rc=0 (冲突 0) + 板三证未动** ★"
        ),
        "fix_ref": (
            "main 2026-11-25 07:2x 独立复核签收 (★零写板·零落表·零改既有闸判据·零改既有页面正文·"
            "零挂链·零外发·未代老板拍板★)"
        ),
        "note_addendum": (
            "★★2026-11-25 07:2x cron 775d9893 (ARS45 继续执行后继计划) · main 独立复核签收 "
            "(★追加式·老字一字未删★)★★\n"
            "★**本机实跑读数 (★不抄任何 agent 报告★)★: 新闸 `--selftest` rc=0 · 末行逐字 "
            "`ALL TESTS PASS` (用例 13 条 = 正向 1 + 反向 12 · 通过 13 失败 0) · 裸跑 rc=1 "
            "(★红的是现状: 补丁还没落, 设计意图★) · 交卷页 41,605 B @06:42 + 新闸 36,508 B @06:36 · "
            "自有分片 hw.yaml 命中 16 · 零挂链 (grep=0) · 板三证逐字未动 (19 天) · "
            "网表/脚表/BOM 三 md5 未变 · main 地界三件 md5 未变 · gate_check rc=0 (Q1 18/18 · "
            "hw-lead 6/6) · merge rc=0 (冲突 0)\n"
            "★**★签收理由 (★为什么本 job 签·不是抢兄弟 job 的活★)★: 兄弟 job `fb67af40` "
            "(队列自动派活) 在 06:37 那趟派出本单, 它的会话 transcript 停在 06:34:46 ⇒ 它那一轮已结束 "
            "⇒ 本单交卷 (06:42) 落在它之后 ⇒ 它不会签本单 ⇒ 且三个 agent 写会话全 `done` 但台账 "
            "仍 `fixing` ⇒ `advance.py` 的 in_flight 规则会一直挡住这三个 agent ⇒ "
            "★**签收 = 释放三个槽位** ★ ⇒ 本单 verify_by=main (修复人不能自验)\n"
            "★**留给下一轮的 3 条 (★main 待拍·一条都没代拍★)★: ① P1 (`SOURCES` 加 ISS-354) 批不批 "
            "② P2 (`MARKERS` 加 `U_PWR_SW`) 批不批 ③ P3 (`WP02_BINDING` 加 ⑧ 键) 批不批 "
            "⇒ ★**P4/P5 (改清单页 §2 + §7 与作业包 §0.2③) 不批 = 板那一趟照今天的清单做必然漏 5 条 "
            "⇒ 板 md5 变第二次 (2-4 周 + 一批板的钱 + 一轮留证链作废)** ★ "
            "⇒ 真相页 §7.1 已给出 6 处精确到行的补丁 · ★**补丁落地顺序有依赖: P1 必须最先** ★"
        ),
    },
    "ISS-415": {
        "verify_result": (
            "✅ verified (★main 2026-11-25 07:1x 本机独立复核 · 不抄任何 agent 报告★) ⇒ "
            "★**新闸 `MECH/check_premise_landing_gate.py` `--selftest` rc=0 · 末行逐字 `ALL TESTS PASS` "
            "(★正向 1 条 · 反向 22 条·全部通过★)** ★ · "
            "★**裸跑 rc=1 (★红的是现状: 16 条红项·★红的是现状, 不是闸故障★)** ★ · "
            "★**交卷页在盘 `HANDOFF/2026-11-25_mech-lead_ISS415_板厚口径组合矩阵与落表闸.md` (31,109 B)** ★ · "
            "★**新闸在盘 `MECH/check_premise_landing_gate.py` (34,277 B)** ★ · "
            "★**自有分片 `state/fragments/mech.yaml` 命中 iss415 = 13** ★ · "
            "★**零挂链自证: `grep -c check_premise_landing_gate state/gate_check.py` = 0** ★ · "
            "★**板三证逐字未动: md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / "
            "mtime ns `1793920037362193413` (★19 天·与本轮开工前逐字相同★)** ★ + "
            "★**网表 `6aee500e…` / 脚表 `9174309d…` / BOM `5b999399…` 三 md5 未变** ★ ⇒ "
            "★**零写板 · 零落表 · 零改既有闸判据 · 零改既有页面正文 · 未代老板拍板** ★ ⇒ "
            "★**`state/gate_check.py` rc=0 (Q1 18/18 · mech-lead 6/6 · 钉板闸①~⑩ 全绿) + "
            "`state/merge.py` rc=0 (冲突 0) + 板三证未动** ★"
        ),
        "fix_ref": (
            "main 2026-11-25 07:2x 独立复核签收 (★零写板·零落表·零改既有闸判据·零改既有页面正文·"
            "零挂链·零外发·未代老板拍板★)"
        ),
        "note_addendum": (
            "★★2026-11-25 07:2x cron 775d9893 (ARS45 继续执行后继计划) · main 独立复核签收 "
            "(★追加式·老字一字未删★)★★\n"
            "★**本机实跑读数 (★不抄任何 agent 报告★)★: 新闸 `--selftest` rc=0 · 末行逐字 "
            "`ALL TESTS PASS` (正向 1 + 反向 22 全过) · 裸跑 rc=1 (16 条红项 = 现状·非闸故障) · "
            "交卷页 31,109 B @06:43 + 新闸 34,277 B @06:39 · 自有分片 mech.yaml 命中 13 · "
            "零挂链 (grep=0) · 板三证逐字未动 (19 天) · 网表/脚表/BOM 三 md5 未变 · "
            "gate_check rc=0 (Q1 18/18 · mech-lead 6/6) · merge rc=0 (冲突 0)\n"
            "★**★签收理由 (★不是抢兄弟 job 的活★)★: 兄弟 job `fb67af40` 在 06:37 那趟派出本单, "
            "它的会话 transcript 停在 06:34:46 ⇒ 它那一轮已结束 ⇒ 本单交卷 (06:43) 落在它之后 ⇒ "
            "它不会签本单 ⇒ 且 mech-lead 写会话已 `done` 但台账仍 `fixing` ⇒ "
            "★**签收 = 释放槽位** ★ ⇒ 本单 verify_by=main (修复人不能自验)\n"
            "★**留给下一轮的 3 条 (★main 待拍·一条都没代拍★)★: ① 焊盘前提量最终取哪一档 "
            "(P1010=1.010 / P1110=1.110 / P1218=1.218) —— ★**建议 P1110 (环宽 0.2000 恰达本板适用行"
            "「Multilayer 1oz 推荐值 0.20」·适用行由本板自己的叠层规格决定·不由板厂名字决定**★ "
            "② MECH 判决链 7 个数同批重算还是提前落 (★建议**与「板那一趟」同批**·提前落 = 中间态 = "
            "制造假红★) ③ 新闸挂不挂 `state/gate_check.py` ⇒ 挂链是 main 的地界\n"
            "★**不拍的后果**: 前提量被顺手改动 ⇒ 7 个数当场作废 ⇒ 5 道闸对它完全盲 ⇒ "
            "结构件按旧数出件 ⇒ 装配干涉 ⇒ 板改第二次 (2-4 周 + ¥4-8K 级·金额不代估)"
        ),
    },
    "ISS-416": {
        "verify_result": (
            "✅ verified (★main 2026-11-25 07:1x 本机独立复核 · 不抄任何 agent 报告★) ⇒ "
            "★**新闸 `SW/tools/check_sw_silent_skip_guard.py` `--selftest` rc=0 · 末行逐字 "
            "`ALL TESTS PASS` (★反向用例 12/12 全通过·每条都自证「红的集合 == 预期那几条」★)** ★ · "
            "★**裸跑 rc=1 (★判据结果 6/8 通过·★红的是现状: SW08_ESD_USB_D 板面距离 47.99 mm "
            "等 2 条·设计意图★)** ★ · "
            "★**交卷页在盘 `HANDOFF/2026-11-25_sw-lead_ISS416_静默跳过兜底闸.md` (18,223 B)** ★ · "
            "★**新闸在盘 `SW/tools/check_sw_silent_skip_guard.py` (46,552 B)** ★ · "
            "★**自有分片 `state/fragments/sw.yaml` 命中 iss416 = 6** ★ · "
            "★**零挂链自证: `grep -c check_sw_silent_skip_guard state/gate_check.py` = 0** ★ · "
            "★**板三证逐字未动: md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / "
            "mtime ns `1793920037362193413` (★19 天·与本轮开工前逐字相同★)** ★ + "
            "★**网表 `6aee500e…` / 脚表 `9174309d…` / BOM `5b999399…` 三 md5 未变** ★ ⇒ "
            "★**零写板 · 零落表 · 零改既有闸判据 · 零改既有页面正文 · 未代老板拍板** ★ ⇒ "
            "★**`state/gate_check.py` rc=0 (Q1 18/18 · sw-lead 6/6 · 钉板闸①~⑩ 全绿) + "
            "`state/merge.py` rc=0 (冲突 0) + 板三证未动** ★"
        ),
        "fix_ref": (
            "main 2026-11-25 07:2x 独立复核签收 (★零写板·零落表·零改既有闸判据·零改既有页面正文·"
            "零挂链·零外发·未代老板拍板★)"
        ),
        "note_addendum": (
            "★★2026-11-25 07:2x cron 775d9893 (ARS45 继续执行后继计划) · main 独立复核签收 "
            "(★追加式·老字一字未删★)★★\n"
            "★**本机实跑读数 (★不抄任何 agent 报告★)★: 新闸 `--selftest` rc=0 · 末行逐字 "
            "`ALL TESTS PASS` (反向 12/12 全过) · 裸跑 rc=1 (判据 6/8 · 红的是现状) · "
            "交卷页 18,223 B @06:45 + 新闸 46,552 B @06:42 · 自有分片 sw.yaml 命中 6 · "
            "零挂链 (grep=0) · 板三证逐字未动 (19 天) · 网表/脚表/BOM 三 md5 未变 · "
            "gate_check rc=0 (Q1 18/18 · sw-lead 6/6) · merge rc=0 (冲突 0)\n"
            "★**★签收理由 (★不是抢兄弟 job 的活★)★: 兄弟 job `fb67af40` 在 06:37 那趟派出本单, "
            "它的会话 transcript 停在 06:34:46 ⇒ 它那一轮已结束 ⇒ 本单交卷 (06:45) 落在它之后 ⇒ "
            "它不会签本单 ⇒ 且 sw-lead 写会话已 `done` 但台账仍 `fixing` ⇒ "
            "★**签收 = 释放槽位** ★ ⇒ 本单 verify_by=main (修复人不能自验)\n"
            "★**留给下一轮的 (★main 待拍·一条都没代拍★)★: SW 侧 31 道既有闸【哪几道要改 / 怎么改 / "
            "挂不挂链 / 顺序怎么排】+ 三条命门 (`check_onepass_sw_sync.py` / "
            "`check_sw_ref_reachability.py` / `check_sw_ref_reachability_v2.py`) 要不要进门禁链 + "
            "真·静默跳过 3 道 (静默放行) 要不要加兜底闸 ⇒ 账已出齐 (真相页 §3/§4/§5 + 交卷页) ⇒ "
            "★**机器块 `decision_taken_here` = `not_decided_here`** ★"
        ),
    },
}


def atomic_write(path, content):
    d = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".tmp_issue_log_", suffix=".part")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(content)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def main():
    board = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
    if sha(board) != BOARD_MD5 or os.stat(board).st_size != BOARD_SIZE \
            or os.stat(board).st_mtime_ns != BOARD_MTIME_NS:
        print("★板指纹与基线不符 ⇒ 零写盘退出")
        return 2

    # ---------- CAS 守卫 ①: 文件级 md5 对拍 ----------
    before_md5 = file_md5(LOG)
    with open(LOG, encoding="utf-8") as f:
        doc = yaml.safe_load(f)
    issues = doc["issues"]
    before_entries = {it.get("id"): entry_md5(it) for it in issues if isinstance(it, dict)}
    print("★CAS 读入: %s md5=%s · %d 条" % (os.path.basename(LOG), before_md5[:12], len(issues)))

    changed = []
    skipped = []
    for it in issues:
        if not isinstance(it, dict):
            continue
        iid = it.get("id")
        if iid not in SIGN:
            continue
        if it.get("status") in ("verified", "closed"):
            skipped.append(iid)
            continue
        s = SIGN[iid]
        it["status"] = "verified"
        it["verify_by"] = "main"
        it["verify_date"] = NOW
        it["verify_result"] = s["verify_result"]
        it["fix_ref"] = s["fix_ref"]
        # ★note_addendum: 追加式 (★老字一字未删★) ⇒ 列表则追加, 字符串则换行追加
        na = s["note_addendum"]
        old = it.get("note_addendum")
        if old is None:
            it["note_addendum"] = na
        elif isinstance(old, list):
            old.append(na)
        elif isinstance(old, str):
            it["note_addendum"] = old.rstrip("\n") + "\n" + na
        else:
            it["note_addendum"] = [old, na]
        changed.append(iid)

    if not changed:
        print("★三条均已 verified ⇒ 幂等跳过 (签收: %s)" % (skipped or "无"))
        return 0
    print("★签收: %s · 跳过(已 verified): %s" % (changed, skipped or "无"))

    # ---------- CAS 守卫 ①(续): 写盘前再对拍一次 (★防并发★) ----------
    if file_md5(LOG) != before_md5:
        print("★写盘前台账被第三方改动 ⇒ 零写盘退出 (★请下一轮重跑★)")
        return 3

    backup = LOG + ".bak_20260725_0720_cron775d_r98"
    shutil.copy2(LOG, backup)

    atomic_write(LOG, yaml.safe_dump(doc, allow_unicode=True, sort_keys=True, width=100))

    # ---------- CAS 守卫 ②: 逐条条目 md5 对拍 (★其余条目必须逐字不变★) ----------
    with open(LOG, encoding="utf-8") as f:
        doc2 = yaml.safe_load(f)
    after_entries = {it.get("id"): entry_md5(it) for it in doc2["issues"] if isinstance(it, dict)}
    drift = [iid for iid, m in before_entries.items()
             if iid not in SIGN and after_entries.get(iid) != m]
    if drift:
        print("★★非目标条目被改动 %d 条 ⇒ 立刻回滚: %s" % (len(drift), drift[:5]))
        shutil.copy2(backup, LOG)
        return 3
    print("★CAS 逐条对拍: 其余 %d 条逐字不变 ✔" % (len(before_entries) - len(SIGN)))

    # ---------- 板三证复核 ----------
    if sha(board) != BOARD_MD5 or os.stat(board).st_size != BOARD_SIZE \
            or os.stat(board).st_mtime_ns != BOARD_MTIME_NS:
        print("★★板指纹变了 ⇒ 立刻回滚")
        shutil.copy2(backup, LOG)
        return 3
    print("★板三证复核: %s / %d / %s (零写板)" % (BOARD_MD5, BOARD_SIZE, BOARD_MTIME_NS))
    print("★落盘完成 · 备份: %s" % os.path.basename(backup))
    return 0


if __name__ == "__main__":
    sys.exit(main())
