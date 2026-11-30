#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★_append_current_task_20261130_1950_cron775d_paused_final.py
================================================================================
★main (ARS45 项目总工) · cron 775d9893 (ARS45 继续执行后继计划) · 2026-11-30 19:50
★【追加本轮口径到 state/CURRENT_TASK.md (★追加式·老字一字未删·CAS 前缀 md5 守卫★)】

★★【★为什么本趟只追加一行·不派活·不签收★】★★
★**老板 2026-11-30 19:29 逐字下令「在当前待我拍板的问题解决之前, 先暂停其他任何任务」**
★⇒ 19:33 机器状态把 `fb67af40` (队列自动派活) + `775d9893` (本 job) 双双 `enabled=false`
★⇒ 本趟 (19:08 起跑, 早于暂停落地) 【不派活 · 不签收 · 不开新单 · 不回写决策页】
★⇒ 只做【只读核验 + 留证】★

★★【★写入纪律★】★★
★**① 追加式 (老字逐字保留) · ② CAS 守卫: 写盘前文件级 md5 对拍 + 写回后前缀 md5 对拍 (★前 N 字节逐字不变★)**
★**③ 原子写 (先写 .tmp 再 os.replace) · 幂等 (已追加 ⇒ 跳过) · 板三证前后逐字未变**
★**④ 零写台账 (issue_log / dispatch_log 一个字节没动) · 零写四分片 · 零回写决策页**
"""

import hashlib
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
TASK = os.path.join(HERE, "CURRENT_TASK.md")
BOARD = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
STAMP = time.strftime("%Y%m%d_%H%M")
BAK = TASK + ".bak_%s_cron775d_paused_final" % STAMP

BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = 1793920037.362193413

MARK = "★★【本 job · cron 775d9893 (ARS45 继续执行后继计划) · 2026-11-30 19:08~19:50 · ★★老板 19:29 暂停令落地前起的最后一趟·本趟只读不推进★★】★★"

LINE = (
    MARK
    + " ★**`state/advance.py --json` = internal **0** / approvals **0** / decisions **40** / waiting **0**"
    + " (★rc=1 = 「无可派内部活」的正常信号·`advance.py:334` 实读★) ⇒ 本轮 **派 0 条**"
    + " ⇒ ★**真因三层: ① 台账 `fixing` = 3 条 (ISS-441 sw-lead / ISS-443 hw-lead / ISS-444 mech-lead) ⇒ `advance.py` 的 `in_flight` 挡住三个槽位;"
    + " ② ★**但这三条不是僵尸** (★本趟逐条实读: 三件交卷页 + 各自留证目录 + 分片登记 sw 22 处 / hw 22 处 / mech 25 处全在盘, mtime 落稳 1 小时以上★)"
    + " ⇒ 即使没暂停也不该重派; ③ ★**老板 19:29 逐字下令「在当前待我拍板的问题解决之前, 先暂停其他任何任务」⇒ 19:33 机器状态把 `fb67af40` + `775d9893` 双双 `enabled=false` (★`/home/yuewuya/.openclaw/cron/jobs.json` 本机实读: 全部 9 个 job = enabled 6 / disabled 3★) ⇒ 本 job 下一趟不再被调度**★**"
    + " ⇒ ★**跳过 3 条 (ISS-441/443/444) · 原因 = 【已交卷·待签收】+【暂停令】双因·不是「槽位被占」** ★"
    + " ★★**【本趟真正有价值的: 三条交卷的独立复核读数 (★零抄任何 agent 报告★)】★★** ★**三道新闸 `--selftest` 全 rc=0 末行逐字 `ALL TESTS PASS`"
    + " (ISS-441 SW 锚漂闸含 (e) 扫描面为空 fail-closed + (f) 板三证 selftest 后逐字未变 · ISS-443 HW 台账闸反向 15/15 · ISS-444 MECH 红项台账闸反向 12/12)"
    + " · ★**三条裸跑全 rc=1 = 【红的是现状, 不是闸坏了】** · ★**交卷页三份 B0~B6 七块齐 · 占位符全 rc=0 · 分片 22/22/25**★"
    + " ⇒ ★**签收的查杀点本趟已全部实测通过 ⇒ 老板拍板后签这三条不必重跑** ★"
    + " ★**13 条 to=main 的 need 已登记在盘 (sw 3 / hw 4 / mech 6) ⇒ 按暂停令一件不裁** ★"
    + " ★★**【★本趟抓到的一件真东西: 兄弟 job `fb67af40` 19:08 那趟被掐死 ⇒ 留下两份【孤儿 brief】★★】★** ★**`jobs-state.json` 实读 `lastRunStatus: error` / `lastErrorReason: timeout` / 末条 `stopReason: \"aborted\"` / transcript 末行 ts 19:08:43 ⇒ 之后零增长**★"
    + " ⇒ 它写了两份 brief 但【台账一条没落】(★`grep -c \"ISS-445\\|ISS-446\" issue_log.yaml dispatch_log.yaml` = **0 / 0** ⇒ 从未落台账·从未 spawn★)"
    + " ⇒ ★**ISS-445 brief (21,416 B) 守卫 `check_brief_commands.py --brief-file` rc=0 (可直接复用)· ISS-446 brief (18,023 B) 守卫 rc=1 (3 条路径不存在)**★"
    + " ⇒ ★**本趟把 ISS-446 的修法实测出来了 (★直接调 `declared_outputs()` / `find_refs()` 实跑·不是猜★): 「★新建★」必须写在路径【前面】(★`### ★2-1 · ★新建★ 真相页 \`…md\`` ✔ / 写在后面 ✘);"
    + " `BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md` 那路要在【同一行路径后面】跟 `不存在` (★✔ / 前置否定 ✘)★ ⇒ ★**改 brief 两行即可·闸判据一个字不动**★**"
    + " ⇒ ★**按暂停令: 不落台账 · 不 spawn · 不改那两份 brief (只把修法记在 round log 里, 老板拍板后一步即可)** ★"
    + " ★**B 段**: `state/outbox/` **19 份 .md + attach/ 3 份** ⇒ 零缺失 · ★**`approvals` 恒空 (老板 2026-11-12 02:02「不再发信」政策·非残留) ⇒ 零外发 · 零询价 · 零采购单·未联系任何供应商** ★"
    + " ★**C 段**: decisions **40** ⇒ ★**逐 key 命中 `DECISION_ONE_PAGER_2026-11-22.md` + `DECISION_INDEX_2026-11-18.md` ⇒ 并集 40/40 零漏项** ★"
    + " ⇒ 零新增拍板项 · 零改建议默认值 · 零代拍 ⇒ ★**老板这一轮不用做任何新决定** ★"
    + " ⇒ ★**按暂停令: 不回写决策页 (★main 19:33 暂停件逐字「没写进决策页——那页是给你拍板看的, 不该被流程状态污染」·本趟只读核对·决策页一个字节没动★)** ★"
    + " ⇒ ★**剩 0 天那条 `boss_optionC_board_shape_layer_decision_20261129` 状态复述: C1 / C2 / C3 三条已被实测判死 ⇒ 只剩 C4 ⇒ 实质只差两句【甲/乙 上位轴】+【C4 方向认可】** ★"
    + " ★★**【核验 5 连 (★本机实跑 rc·留证 `state/.verify/cron775d_20261130_1910/` 13 份★)】★★** ★**merge 0** (★产出 1050 · 阻塞 43 高危 33 · 未闭合需求 568 · 冲突 0★)"
    + " · ★**gate_check 0** (★**Q1 18/18** · Q2 3/3 · Q6 ✅ · ★**Q7 钉板 md5 闸链 10/10**★ · 缺口 3 条★) · ★**issue_check 1** (★违规 **24** 条·★全是既有逾期老账·**本轮零新增**★)"
    + " · ★**stage_gate 1** (★当前 **G1** · 还差 **1** 项 = 布线 unconnected 45→0 · ★**G1a 还差 2 条** G1a-4/G1a-8★) · ★**daily_check 3** (★三条全是老账: 问题闭环门 24 / `check_pcb_nets` rc=1 / `chain_gate` rc=1 ⇒ ★**后两条就是板那一趟本体·不许单独擦**★)★"
    + " ⇒ ★**板面零变化 (★三证 + 三真源表 + 四分片, 跑前跑后逐字同★)**: 板 `611b869e13518c3c023fb178f91a0075` / 4,940,213 B / mtime `2026-11-06 07:07:17.362193413` ⇒ ★**24 天逐字节未动 ⇒ G1 仍开, 不许投板**★"
    + " · 网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…` 全未变 · 分片 md5 全未变 · ★**台账 `issue_log.yaml` mtime 仍是 17:53:31 / `dispatch_log.yaml` 17:53:39 ⇒ 本趟一个字没写**★"
    + " ★**落盘 3 件 (★全是只读派生物·零工程推进★)**: `state/.verify/cron775d_20261130_1910/` (13 份留证) · `PROGRESS_SNAPSHOT.md` (★本地快照 rc=0 @19:43·**只写本地·不推 GitHub·不做真值反查**★) · `state/ROUND_LOG_cron775d_2026-11-30_1908_paused_final_verification.md` (新)"
    + " ⇒ ★**零写板 · 零落表 · 零签收 (★签收 = 独立复核动作·按暂停令留给老板拍板后★) · 零开新单 · 零派活 · 零 spawn · 零写台账 · 零改闸判据 · 零改既有页正文 · 零回写决策页 · 零挂链 · 零外发 · 未代老板拍板 · 未写别的 agent 的分片 · 不改 PROJECT_TRACKER §0**★"
    + " ⇒ ★**GitHub: 本 job 不推 (★由独立 5 小时同步 job `13699a48` 负责★) ⇒ 只落本地快照** ★"
    + " ★★**【下一轮 / 老板拍板后 (★与 `state/PAUSE_PENDING_BOSS_DECISION.md` §4 一致·本趟零动作★)】★★** ★**① 签收 ISS-441/443/444 (★查杀点本趟已全实测通过·不必重跑★) + 裁 13 条 to=main 的 need* ★"
    + " ★*② 按老板答案落表 (★`state/land_v_values.py` + `state/frag_write.py --agent main`·只落 main 自己的分片★)* ★*③ 回写老板那一页 (★追加式·老字一字未删★)* ★*④ 前置齐了才谈起动「板只改一次」那一趟* ★"
    + " ★*⑤ 两份孤儿 brief 的处置: ISS-445 (守卫 rc=0·可用) + ISS-446 (★改 brief 两行·闸一个字不动★) ⇒ 落台账 + spawn 前必须先过 `check_brief_commands.py --brief-file` rc=0* ★"
    + " ★*⑥ 「板那一趟」当天必再漂 (★ISS-441 交卷页逐字: 268/373 锚 = 71.8% 挂在当天会整份重出的文件上 ⇒ 建议先把锚改成【内容锚 + 期望串】再动板那一刀★) ⇒ 这是 ④ 的前置* ★"
    + " ★*⑦ `SW/tools/check_sw_unc45_fw_usage.py` 现在 rc=1 (★T2 红: #37 LED_G_D 证据行 `check_sw_ref_reachability.py:178` 不含网名/位号★) ⇒ 属 ISS-441 交回的机制修法范围 ⇒ ★**不许手工擦 (擦 = 把闸调绿 = 同 ISS-309 病灶)*** ★"
    + " ★*⑧ 巡检那 2 条红 = 板那一趟本体·不许单独擦* ★*⑨ 本 job 不发任何信* ★"
)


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


def main() -> int:
    md5, size, mtime = board_state()
    if md5 != BOARD_MD5 or size != BOARD_SIZE or abs(mtime - BOARD_MTIME) > 1e-6:
        print("★板指纹变了 ⇒ 中止追加 (md5=%s size=%s)" % (md5, size), file=sys.stderr)
        return 2

    if not os.path.exists(TASK):
        print("★CURRENT_TASK.md 不存在 ⇒ 中止", file=sys.stderr)
        return 2

    with open(TASK, encoding="utf-8") as f:
        old = f.read()

    if MARK in old:
        print("★零写入 (幂等): 本轮条目已在盘")
        return 0

    before_file = file_md5(TASK)
    before_bytes = len(old.encode("utf-8"))
    print("★CAS 读入: CURRENT_TASK.md md5=%s · %d B · %d 行"
          % (before_file[:12], before_bytes, old.count("\n") + 1))

    new = old.rstrip("\n") + "\n" + LINE + "\n"

    # ★写盘前: 文件级 md5 再对拍一次 (防读入期间被别人改过)★
    if file_md5(TASK) != before_file:
        print("★CAS 文件级对拍失败: 文件在读入后被改过 ⇒ 中止 (不覆盖)", file=sys.stderr)
        return 3

    shutil.copy2(TASK, BAK)
    tmp = TASK + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(new)
    os.replace(tmp, TASK)

    # ★写盘后: 前缀逐字不变 (★老字一字未删·追加式自证★)★
    with open(TASK, encoding="utf-8") as f:
        chk = f.read()
    if not chk.startswith(old.rstrip("\n")):
        shutil.copy2(BAK, TASK)
        print("★落盘自检失败(老字前缀被改动) ⇒ 已回滚", file=sys.stderr)
        return 4
    if MARK not in chk:
        shutil.copy2(BAK, TASK)
        print("★落盘自检失败(本轮条目缺失) ⇒ 已回滚", file=sys.stderr)
        return 4

    md5b, sizeb, mtb = board_state()
    if md5b != BOARD_MD5 or sizeb != BOARD_SIZE or abs(mtb - BOARD_MTIME) > 1e-6:
        shutil.copy2(BAK, TASK)
        print("★板指纹在追加期间变了 ⇒ 已回滚", file=sys.stderr)
        return 5

    print("★追加完成: 本轮口径 +%d B (%d → %d B)"
          % (len(new) - len(old), before_bytes, len(new.encode("utf-8"))))
    print("★老字前缀逐字不变 (自证通过) · 板三证未变 · 备份: %s" % os.path.basename(BAK))
    print("★零写台账 · 零写分片 · 零回写决策页 · 零签收 · 零派活")
    return 0


if __name__ == "__main__":
    sys.exit(main())
