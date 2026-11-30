#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★_apply_20261130_1800_cronfb67af40_open_iss443_444.py
================================================================================
★main (ARS45 项目总工) · cron fb67af40 (ARS45 队列自动派活) · 2026-11-30 18:00
★【新开 2 条 PCB 线单并直接派出: ISS-443 → hw-lead / ISS-444 → mech-lead】

★★【★★ 开单依据 (★本 job 本机实读 + 本机实算, 零抄任何 agent 报告★)★★】★★
★★ ★**① 队列状态 (本 job 本机实跑)★**: ★`state/advance.py --json` ⇒ internal **0** / approvals **0** /
★★   decisions **40** / waiting **0** ⇒ ★**没有一条 `open` 的内部活可派** ★
★★ ★**② 根因 (★本 job 本机实读台账★)**: ★`open` 的 16 条 owner = boss 5 + main 11 ⇒ 全在
★★   `AGENT_ROLE={hw-lead,sw-lead,mech-lead}` 可派域之外 ⇒ ★**队列真空** ★
★★ ★**③ ★★槽位状态 (★本 job 本机实跑★)★**: ★ISS-440 (hw-lead) 与 ISS-442 (mech-lead) 已交卷 ⇒
★★   ★**本 job 17:55 已独立复核签收 (fixing → verified)· 两个槽位释放** ★ · sw-lead 槽位 = ISS-441
★★   (★兄弟 job 17:2x 派的 cont2 仍在飞 ⇒ 真在飞 ⇒ 本单不碰 sw-lead★) ★
★★ ★**④ 地界 (★项目已定的规矩·不是本 job 现编的★)★**: ★兄弟 job `775d9893` 的多轮记录里逐字写着
★★   「★**开新单 = 兄弟 job `fb67af40` (ARS45 队列自动派活) 的地界** ★」⇒ ★**两 job 同开 = 同 agent 两条
★★   写会话 = 撞 R18 (分片合并丢 12%~38%)** ⇒ ★**本 job 开单, 兄弟 job 让路** ★
★★ ★**⑤ 本轮两条单的事实基础 (★全在「板那一趟」主线上·纯查证/纯分析/新建真相页+新建机器闸类·零写板★)★**:
★★   ★**ISS-443 (hw-lead)**: ★本 job 本机实算: HW 域 onepass 页 **33 个** (★`HW/BOARD_ONEPASS_*.md` 1 +
★★   `HW/PCB/BOARD_ONEPASS_*.md` 32★) ⇒ ★**其中 19 个不被任何 HW onepass 闸引用** (★逐页 basename 在
★★   `HW/check_onepass_*.py` + `HW/check_s8_*.py` 全源码 grep 命中 = 0★) ★ · ★**且
★★   `HW/check_onepass_gate_hook_coverage.py` 现在 rc=1** (★本 job 实跑: G1 红「页面点名的闸必须在
★★   【挂链表】或【人工签核台账】」 + G3 红「分类台账自洽」★) ⇒ ★**HW 域「零挂链 ⇒ 没人跑的闸」
★★   这条病 (ISS-388 同款) 至今没有一张覆盖面清单 ⇒ 板那一趟做完这些页过期了没人知道 ⇒ 板改第二次** ★
★★   ★**ISS-444 (mech-lead)**: ★本 job 本机实跑 `MECH/check_onepass_acceptance_teeth_fix.py` rc=1 ⇒
★★   ★**T1c 红 8 件 (M-02/M-18/M-19/M-20/M-21/M-22/M-23/M-24) 没有 L1 值层机判** · ★**T1d 红 L2 也补不上**
★★   (★M-18 = M-PRINT 回填位仍标『未测』⇒ 实测还没发生 · M-21 = 回填位没有机器标记 · M-23 = measurements
★★   段回填不全 (M-PRINT/M-FIT kind=推算 · M-WEIGHT 无条目)★) · ★**T2 红 4 件 (M-03/M-04/M-09/M-15)
★★   恒真断言 (rc=0 而 stdout 判红 ⇒ 假绿)** · ★**T3 红 M-16 期望值过期 (清单 41/41 vs 实跑现值
★★   52/52)** ⇒ ★**⇒ 结构侧准出链今天就带着 13+ 条红 ⇒ 板那一趟落地后能不能回绿今天没人说得清** ★
★★   ★**同族闸今天也红 (本 job 实跑 rc)**: `MECH/check_onepass_acceptance_teeth.py` rc=1 ·
★★   `MECH/check_premise_0data_closure.py` rc=1 (4 条红项) · `MECH/check_premise_landing_gate.py` rc=1 ·
★★   `MECH/check_premise_tier_decision.py` rc=1 ★ ★

★★【铁律】★★
★★ ★**① 【先落 fixing 再 spawn】(★铁律⑩-i: status 直接落 fixing ⇒ 未过 open 窗口 ⇒ advance.py 的
★★   in_flight 规则继续挡住任何 job 再派该 agent ⇒ 零撞车窗口★)** ★
★★ ★**② CAS 守卫三层: 写盘前【文件级 md5 对拍】+ 写回后【逐条条目 md5 对拍】+ 【顶层 keys 与
★★   issues 类型不变】⇒ 只 CAS 逐条 md5 不够 (顶层结构坏了它照样「逐条不变」)** ★
★★ ★**③ 原子写 (先写 .tmp 再 os.replace) · 幂等 (已存在 ⇒ 跳过) · 板三证前后逐字未变** ★
★★ ★**④ 零写板 / 零落表 / 零改既有闸判据 / 零挂链 / 未代老板拍板 / 零外发 / 零写别人的分片** ★
"""
import hashlib
import os
import shutil
import sys
import time

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
LOG = os.path.join(HERE, "issue_log.yaml")
DL = os.path.join(HERE, "dispatch_log.yaml")
STAMP = time.strftime("%Y%m%d_%H%M")
BAK = LOG + ".bak_%s_cronfb67af40_open_iss443_444" % STAMP
BAK_DL = DL + ".bak_%s_cronfb67af40_open_iss443_444" % STAMP

BOARD = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = 1793920037.3621933

DUE = "2026-12-02"
RAISED = "2026-11-30"
DISPATCH_BY = "cron fb67af40 (ARS45 队列自动派活)"

BRIEF_443 = os.path.join("state", "dispatch_briefs", "ISS-443_hw_gate_page_ledger_closure.md")
BRIEF_444 = os.path.join("state", "dispatch_briefs", "ISS-444_mech_acceptance_teeth_red_closure.md")

TITLE_443 = ("★★[★新主线·PCB 线·HW 侧·纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表·零改既有闸判据★] "
             "「板那一趟」HW 侧【闸 · 页 · 挂链台账】三方闭环清账 + 漏项闸 —— "
             "★**本 job 本机实算: HW 域 33 个 onepass 页里 19 个不被任何 HW onepass 闸引用 (逐页 basename 在 "
             "`HW/check_onepass_*.py` + `HW/check_s8_*.py` 全源码 grep 命中 = 0) ⇒ 且 "
             "`HW/check_onepass_gate_hook_coverage.py` 现在 rc=1 (G1 红『页面点名的闸必须在挂链表或人工签核台账』 + "
             "G3 红『分类台账自洽』) ⇒ ⇒ HW 域『零挂链 ⇒ 没人跑的闸』这条病 (ISS-388 同款) 至今没有覆盖面清单 "
             "⇒ 板那一趟做完这些页过期了没人知道 ⇒ 板改第二次** ★")

TITLE_444 = ("★★[★新主线·PCB 线·MECH 侧·纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表·零改既有闸判据★] "
             "「板那一趟」结构侧验收链的【现状值过期 + 8 件不可机判 + 4 件恒真】红项清账 + 归零作业包 —— "
             "★**本 job 本机实跑 `MECH/check_onepass_acceptance_teeth_fix.py` rc=1 ⇒ T1c 红 8 件 "
             "(M-02/M-18/M-19/M-20/M-21/M-22/M-23/M-24) 没有 L1 值层机判 · T1d 红 L2 也补不上 "
             "(M-18 = M-PRINT 回填位仍标『未测』⇒ 实测还没发生) · T2 红 4 件 (M-03/M-04/M-09/M-15) 恒真断言 "
             "⇒ 假绿 · T3 红 M-16 期望值过期 (清单 41/41 vs 实跑现值 52/52) ⇒ ⇒ 结构侧准出链今天就带着 13+ 条红 "
             "⇒ 板那一趟落地后能不能回绿今天没人说得清** ★")

NOTE_443 = """★★2026-11-30 18:00 cron fb67af40 (ARS45 队列自动派活) 新开并直接派出 (★铁律⑩-i: status 直接落 fixing ⇒ 未过 open 窗口 ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再派该 agent ⇒ 零撞车窗口★) ★★
★★**开单依据 (★本 job 本机实读 + 本机实算, 零抄任何 agent 报告★)★**: ★**① `state/advance.py --json` ⇒ internal 0 / approvals 0 / decisions 40 / waiting 0** ⇒ 队列真空 (★台账 16 条 open 的 owner = boss 5 + main 11 ⇒ 全在可派域之外★) ★
★★**② 槽位**: ★ISS-440 (hw-lead) 已交卷 ⇒ ★**本 job 17:55 独立复核签收 (fixing → verified) ⇒ hw-lead 槽位释放** ★ · sw-lead 槽位 = ISS-441 (★兄弟 job 17:2x 派的 cont2 仍在飞 ⇒ 真在飞 ⇒ 本单不碰 sw-lead★) ★
★★**③ 本单的事实基础 (★本 job 本机实算★)★**: ★**HW 域 onepass 页 33 个** (★`HW/BOARD_ONEPASS_*.md` 1 + `HW/PCB/BOARD_ONEPASS_*.md` 32★) ⇒ ★**其中 19 个不被任何 HW onepass 闸引用** (★逐页 basename 在 `HW/check_onepass_*.py` + `HW/check_s8_*.py` 全源码 grep 命中 = 0★) ★ · ★**`HW/check_onepass_gate_hook_coverage.py` 现在 rc=1** (★本 job 实跑: G1 红 + G3 红★) ★ ⇒ ★**HW 域「零挂链 ⇒ 没人跑的闸」这条病 (ISS-388 同款) 没有覆盖面清单 ⇒ 板改第二次风险** ★
★★**④ 地界**: ★**开新单 = 本 job 的地界** (★兄弟 job `775d9893` 多轮记录逐字★) ⇒ 零撞车 ★
★★**⑤ 纪律**: ★**纯查证 / 纯分析 / 新建真相页 + 新建机器闸类 ⇒ 零写板 · 零落表 · 零改既有闸判据 · 零挂链 · 未代拍** ⇒ 合「板只改一次」纪律 ① ★"""

NOTE_444 = """★★2026-11-30 18:00 cron fb67af40 (ARS45 队列自动派活) 新开并直接派出 (★铁律⑩-i: status 直接落 fixing ⇒ 未过 open 窗口 ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再派该 agent ⇒ 零撞车窗口★) ★★
★★**开单依据 (★本 job 本机实读 + 本机实算, 零抄任何 agent 报告★)★**: ★**① `state/advance.py --json` ⇒ internal 0 / approvals 0 / decisions 40 / waiting 0** ⇒ 队列真空 (★台账 16 条 open 的 owner = boss 5 + main 11 ⇒ 全在可派域之外★) ★
★★**② 槽位**: ★ISS-442 (mech-lead) 已交卷 ⇒ ★**本 job 17:55 独立复核签收 (fixing → verified) ⇒ mech-lead 槽位释放** ★ · sw-lead 槽位 = ISS-441 (★真在飞 ⇒ 本单不碰 sw-lead★) ★
★★**③ 本单的事实基础 (★本 job 本机实跑 rc★)★**: ★**`MECH/check_onepass_acceptance_teeth_fix.py` rc=1** ⇒ ★**T1c 红 8 件 (M-02/M-18/M-19/M-20/M-21/M-22/M-23/M-24) 无 L1 值层机判** · ★**T1d 红 L2 也补不上** (★M-18 = M-PRINT 回填位仍标『未测』⇒ 实测还没发生 · M-21 = 回填位没有机器标记 · M-23 = measurements 段回填不全 (M-PRINT/M-FIT kind=推算 · M-WEIGHT 无条目)★) · ★**T2 红 4 件 (M-03/M-04/M-09/M-15) 恒真断言 (rc=0 而 stdout 判红 ⇒ 假绿)** · ★**T3 红 M-16 期望值过期 (清单 41/41 vs 实跑现值 52/52)** ★ · 同族闸今天也红 (★`MECH/check_onepass_acceptance_teeth.py` rc=1 · `MECH/check_premise_0data_closure.py` rc=1 · `MECH/check_premise_landing_gate.py` rc=1 · `MECH/check_premise_tier_decision.py` rc=1★) ★ ⇒ ★**⇒ 结构侧准出链今天就带着 13+ 条红 ⇒ 板那一趟落地后能不能回绿今天没人说得清** ★
★★**④ 地界**: ★**开新单 = 本 job 的地界** (★兄弟 job `775d9893` 多轮记录逐字★) ⇒ 零撞车 ★
★★**⑤ 纪律**: ★**纯查证 / 纯分析 / 新建真相页 + 新建机器闸类 ⇒ 零写板 · 零落表 · 零改既有闸判据 · 零挂链 · 未代拍** ⇒ 合「板只改一次」纪律 ① ★
★★**⑥ 外发纪律 (★已写进任务书§3★)**: ★「实测还没发生」那一类不许挂成阻塞项 ⇒ 不许外发 ⇒ 自己网上查 + 标证据等级 + 查不到写降级方案 (★实测样件 / 选官网参数直接满足的替代型号 / 改设计路径绕开★) ★"""


def canon(item):
    return yaml.safe_dump(item, allow_unicode=True, sort_keys=False, width=100)


def entry_md5(it):
    return hashlib.md5(canon(it).encode("utf-8")).hexdigest()


def file_md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def board_state():
    st = os.stat(BOARD)
    h = hashlib.md5()
    with open(BOARD, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest(), st.st_size, st.st_mtime


def read_brief(rel):
    with open(os.path.join(PROJ, rel), encoding="utf-8") as f:
        return f.read()


def main() -> int:
    md5, size, mtime = board_state()
    if md5 != BOARD_MD5 or size != BOARD_SIZE or abs(mtime - BOARD_MTIME) > 1e-6:
        print("★板指纹变了 ⇒ 中止 (md5=%s size=%s)" % (md5, size), file=sys.stderr)
        return 2

    brief_443 = read_brief(BRIEF_443)
    brief_444 = read_brief(BRIEF_444)

    with open(LOG, encoding="utf-8") as f:
        log = yaml.safe_load(f)
    if not isinstance(log, dict) or not isinstance(log.get("issues"), list):
        print("★台账顶层结构异常 ⇒ 中止", file=sys.stderr)
        return 2
    issues = log["issues"]
    before = {it.get("id"): entry_md5(it) for it in issues if isinstance(it, dict)}
    before_file = file_md5(LOG)
    before_keys = list(log.keys())
    have = set(before)
    print("★CAS 读入: issue_log md5=%s · %d 条 · 顶层 keys=%s" % (before_file[:12], len(issues), before_keys))

    new_entries = []
    for iid, owner, title, note, brief, brief_file in (
        ("ISS-443", "hw-lead", TITLE_443, NOTE_443, brief_443, BRIEF_443),
        ("ISS-444", "mech-lead", TITLE_444, NOTE_444, brief_444, BRIEF_444),
    ):
        if iid in have:
            print("★已存在 ⇒ 跳过 (幂等): %s" % iid)
            continue
        new_entries.append({
            "id": iid,
            "title": title,
            "owner": owner,
            "status": "fixing",          # ★铁律⑩-i: 直接落 fixing ⇒ 不留 open 窗口 ⇒ 零撞车★
            "severity": "high",
            "due": DUE,
            "reporter": "main",
            "raised": RAISED,
            "verify_by": "main",
            "source_blocker": "ISS-404" if iid == "ISS-443" else "ISS-436",
            "dispatched_at": "2026-11-30 18:0x",
            "dispatched_by": DISPATCH_BY,
            "brief_file": brief_file,
            "task_brief": brief,
            "note": note,
        })
        issues.append(new_entries[-1])
        have.add(iid)

    if not new_entries:
        print("★零新增 (幂等)")
        return 0

    # ---- CAS 第二层: 其余条目逐条 md5 必须逐字不变 ----
    after = {it.get("id"): entry_md5(it) for it in issues if isinstance(it, dict)}
    drift = [i for i, h in before.items() if after.get(i) != h]
    if drift:
        print("★CAS 守卫失败: %d 条既有条目被改动 ⇒ 中止 (%s)" % (len(drift), drift[:5]), file=sys.stderr)
        return 3
    if file_md5(LOG) != before_file:
        print("★CAS 文件级对拍失败: 台账在读入后被改过 ⇒ 中止", file=sys.stderr)
        return 3

    shutil.copy2(LOG, BAK)
    tmp = LOG + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        yaml.safe_dump(log, f, allow_unicode=True, sort_keys=False, width=100)
    os.replace(tmp, LOG)

    # ---- CAS 第三层: 写回后逐条再对拍 + 顶层结构 ----
    with open(LOG, encoding="utf-8") as f:
        log2 = yaml.safe_load(f)
    if list(log2.keys()) != before_keys or not isinstance(log2.get("issues"), list):
        shutil.copy2(BAK, LOG)
        print("★落盘自检失败(顶层结构) ⇒ 已回滚", file=sys.stderr)
        return 4
    after2 = {it.get("id"): entry_md5(it) for it in log2["issues"] if isinstance(it, dict)}
    drift2 = [i for i, h in before.items() if after2.get(i) != h]
    if drift2:
        shutil.copy2(BAK, LOG)
        print("★写回后逐条对拍失败 ⇒ 已回滚 (%s)" % drift2[:5], file=sys.stderr)
        return 5
    st = {it.get("id"): it.get("status") for it in log2["issues"] if isinstance(it, dict)}
    bad = [e["id"] for e in new_entries if st.get(e["id"]) != "fixing"]
    if bad:
        shutil.copy2(BAK, LOG)
        print("★落盘自检失败(status) ⇒ 已回滚: %s" % bad, file=sys.stderr)
        return 4

    # ---- dispatch_log 追加 (list 形状, 追加式) ----
    dl_new = 0
    if os.path.exists(DL):
        with open(DL, encoding="utf-8") as f:
            dl_raw = yaml.safe_load(f)
        if isinstance(dl_raw, list):
            dl_list = dl_raw
        elif isinstance(dl_raw, dict):
            dl_list = dl_raw.setdefault("dispatches", [])
        else:
            dl_list = []
        dl_before = len(dl_list)
        for e in new_entries:
            dl_list.append({
                "issue": e["id"],
                "agent": e["owner"],
                "at": "2026-11-30 18:0x",
                "brief": ("★[新开并直接派出] " + e["title"])[:300],
            })
        dl_new = len(dl_list) - dl_before
        shutil.copy2(DL, BAK_DL)
        chunk = yaml.safe_dump(dl_list[dl_before:], allow_unicode=True, sort_keys=False, width=200)
        with open(DL, "a", encoding="utf-8") as f:
            if dl_before:
                with open(DL, encoding="utf-8") as g:
                    pass
            f.write(chunk)
        with open(DL, encoding="utf-8") as f:
            chk = yaml.safe_load(f)
        chk_list = chk if isinstance(chk, list) else (chk or {}).get("dispatches", [])
        if len(chk_list) != dl_before + dl_new:
            shutil.copy2(BAK_DL, DL)
            print("★dispatch_log 写回自检失败 ⇒ 已回滚", file=sys.stderr)
            return 6

    md5b, sizeb, mtb = board_state()
    if md5b != BOARD_MD5 or sizeb != BOARD_SIZE or abs(mtb - BOARD_MTIME) > 1e-6:
        shutil.copy2(BAK, LOG)
        print("★板指纹在开单期间变了 ⇒ 已回滚", file=sys.stderr)
        return 7

    print("★新开并直接派出 (status=fixing): %s" % ", ".join(e["id"] + " → " + e["owner"] for e in new_entries))
    print("★其余 %d 条条目逐条 md5 逐字不变 · 顶层 keys 不变 · 板三证未变" % len(before))
    print("★dispatch_log +%d 条 (list 形状追加式) · 备份: %s" % (dl_new, os.path.basename(BAK)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
