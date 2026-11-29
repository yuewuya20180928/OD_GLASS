#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
moli (项目总工) 2026-11-25 07:1x~07:2x · job 775d9893「ARS45 继续执行后继计划」
★追加本轮【签收 3 条】的补充口径到 state/CURRENT_TASK.md (★追加式·老字一字未删★) ★
"""
import os
import shutil
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CT = os.path.join(HERE, "CURRENT_TASK.md")

BLOCK = """
★★**【本 job · cron 775d9893 · 2026-11-25 07:1x~07:2x r98 补充 · 本轮口径 (★追加式·老字一字未删★)】★★** ★**【签收 3 条】ISS-414 (hw-lead) + ISS-415 (mech-lead) + ISS-416 (sw-lead) · ★main 本机独立复核·不抄任何 agent 报告★** ★ ⇒ ★**① 【为什么本 job 签 (★不是抢兄弟 job 的活·★逐条实读★)】** ★**兄弟 job `fb67af40` (队列自动派活 · 周期 :07/:37) 在 06:37 那趟派出了这三条 (★`state/dispatch_log.yaml` 三条 `queue_iss414/415/416` @06:40★) ⇒ ★**它的会话 transcript 停在 06:34:46** ⇒ **它那一轮已经结束** ⇒ 三条交卷 (06:42 / 06:43 / 06:45) **落在它之后** ⇒ **它不会签这三条** ★ ⇒ ★**且三个 agent 的写会话全部 `done`** ⇒ 槽位已空, 但台账 status 仍是 `fixing` ⇒ ★**`advance.py` 的 in_flight 规则会一直挡住这三个 agent** ⇒ 队列被「已交卷但仍 fixing」占死 ⇒ ★**签收 = 释放三个槽位** ★ ⇒ 本单 `verify_by=main` (★修复人不能自验★) ★ ★ ★**② 【★本机实跑读数 (★零抄任何 agent 报告★)】** ★**ISS-414**: 新闸 `HW/check_onepass_patch_landing_gate.py` `--selftest` rc=0 · 末行逐字 `ALL TESTS PASS` (★用例 13 条 = 正向 1 + 反向 12 · 通过 13 失败 0★) · 裸跑 rc=1 (★红的是现状: 补丁 P1~P5 还没落·设计意图★) · 交卷页 41,605 B @06:42 + 新闸 36,508 B @06:36 · 自有分片 `hw.yaml` 命中 16 · 零挂链 (grep=0) · **ISS-415**: 新闸 `MECH/check_premise_landing_gate.py` `--selftest` rc=0 · 末行 `ALL TESTS PASS` (★正向 1 + 反向 22 全过★) · 裸跑 rc=1 (16 条红项 = 现状) · 交卷页 31,109 B @06:43 + 新闸 34,277 B @06:39 · 自有分片 `mech.yaml` 命中 13 · 零挂链 (grep=0) · **ISS-416**: 新闸 `SW/tools/check_sw_silent_skip_guard.py` `--selftest` rc=0 · 末行 `ALL TESTS PASS` (★反向 12/12 全过·每条都自证「红的集合 == 预期那几条」★) · 裸跑 rc=1 (判据 6/8 · 红的是现状) · 交卷页 18,223 B @06:45 + 新闸 46,552 B @06:42 · 自有分片 `sw.yaml` 命中 6 · 零挂链 (grep=0) ⇒ ★**三条共用**: 板三证逐字未动 (★md5 `611b869e13518c3c023fb178f91a0075` / 4940213 / mtime ns `1793920037362193413`·19 天★) + 网表 `6aee500e…` / 脚表 `9174309d…` / BOM `5b999399…` 三 md5 未变 + main 地界三件 (`check_onepass_preflight_coverage.py` `fc37ea0e…` / `BOARD_ONEPASS_PREFLIGHT.md` `192873f6…` / `BOARD_ONEPASS_WORKPACKET.md` `00b0ea5b…`) 逐字未变 ⇒ **零写板 · 零落表 · 零改既有闸判据 · 零改既有页面正文 · 零挂链 · 零外发 · 未代老板拍板** ⇒ `state/gate_check.py` rc=0 (★Q1 18/18 · 三家各 6/6 · 钉板闸①~⑩ 全绿★) + `state/merge.py` rc=0 (★冲突 0★) ★ ★ ★**③ 【★落账纪律】** ★**独立脚本 `state/_apply_20260725_0720_cron775d_r98_sign414_415_416.py` (★原子写 + **CAS 守卫两层: 写盘前文件级 md5 对拍 + 写回后逐条条目 md5 对拍 ⇒ 其余 408 条逐字不变 (实测 ✔)** + 备份 `state/issue_log.yaml.bak_20260725_0720_cron775d_r98` + 幂等 (已 verified ⇒ 跳过) + 板三证复核 (变了就回滚))★** ⇒ ★**签收后 status 分布: verified 274 → **277** · fixing **3 → 0** ⇒ 三个 agent 槽位全部释放 (★`advance.py --json` 复核 internal 0 / approvals 0 / decisions 39 / waiting 0★)★ ★ ★**④ 【★留给下一轮的待拍项 (★main 待拍·一条都没代拍·★机器块 `decision_taken_here` 全是 `not_decided_here`★)】** ★**ISS-414**: P1 (`SOURCES` 加 ISS-354) / P2 (`MARKERS` 加 `U_PWR_SW`) / P3 (`WP02_BINDING` 加 ⑧ 键) 批不批 ⇒ ★**P4/P5 不批 = 板那一趟照今天的清单做必然漏 5 条 ⇒ 板 md5 变第二次 (2-4 周 + 一批板的钱 + 一轮留证链作废)** ★ ⇒ ★**补丁落地顺序有依赖: P1 必须最先** ★ **ISS-415**: 焊盘前提量取哪一档 (★建议 P1110 = 1.110·环宽 0.2000 恰达本板适用行「Multilayer 1oz 推荐值 0.20」·适用行由本板自己的叠层规格决定·不由板厂名字决定★) + MECH 判决链 7 个数同批重算还是提前落 (★建议**与「板那一趟」同批**·提前落 = 中间态 = 制造假红★) + 新闸挂不挂链 ★ **ISS-416**: SW 侧 31 道既有闸【哪几道要改 / 怎么改 / 挂不挂链 / 顺序怎么排】+ 三条命门要不要进门禁链 + 真·静默跳过 3 道要不要加兜底闸 ★ ★ ★**⑤ 【★本轮核验 5 连 (★实跑 rc·★`subprocess.run().returncode` 取·不用 `$?`★)】** ★**merge 0** (★STATE.yaml 已刷新 07:14·冲突 0★) · ★**gate_check 0** (★**Q1 18/18** · 钉板闸①~⑩ 全绿 · 缺口 3 条全是「等另一个总工」★) · ★**issue_check 1** (★411 条 · verified 277 · **逾期 19 条全是既有老账·本轮零新增**★) · ★**stage_gate 1** (★当前 **G1** · 还差 **1** 项 = PCB 布线 unconnected 45→0 (DRC 0 已达标) · **G1a 还差 2 条** = G1a-4 / G1a-8★) · ★**daily_check 3** (★三条老账: 问题闭环门 19 / `check_pcb_nets` rc=1 / `chain_gate` rc=1 ⇒ **后两条就是板那一趟本体·不许单独擦**★) ⇒ ★**另: 本轮新建的【老板拍板面·闭环闸】裸跑 rc=0 全绿** ★ ⇒ ★**⑥ 【板面零变化 (三证·最终态)】** ★**板 `611b869e13518c3c023fb178f91a0075` / 4940213 / mtime ns `1793920037362193413` ⇒ 19 天逐字节未动 ⇒ **G1 仍开, 不许投板** ★ ⇒ ★**⑦ 【落盘 6 件】** 签收脚本 (新) · `state/issue_log.yaml` (★签收 3 · CAS 守卫 · 备份★) · `state/dispatch_briefs/` 未动 · `logs/cron775d_r98/gate_after_fix.txt` (新·新闸修后裸跑留证) · `PROGRESS_SNAPSHOT.md` (★本地快照 07:16 rc=0★) · 本行 (★备份 `.bak_20260725_0710_cron775d_r98`★) ⇒ **零外发 · 零写板 · 零落表 · 零改既有闸判据 · 零改既有脚本 · 零改既有页正文 · 零挂链 · 零写别的 agent 的分片 · 未替老板拍板 · 不改 PROJECT_TRACKER §0** ★ ⇒ ★**GitHub: 本 job 不推 (★由 5 小时同步 job 负责★) ⇒ 只落本地快照** ★ ★ ⇒ ★★**【下一轮 (07:4x) 盯】** ★**① 三个槽位已空 ⇒ 下一轮 `advance.py --json` 的 internal 仍大概率 0 (★台账 16 条 open 的 owner = boss 5 + main 11 ⇒ 全在可派域之外★) ⇒ **本 job 不开新单 (★开单归兄弟 job `fb67af40` 的地界·两 job 同开 = 撞 R18★)** ★ **② 新闸 `check_boss_decision_onepager_closure.py` 挂不挂链? (★建议挂进 `state/gate_check.py` 的 EXTRA_GATES: 裸跑 rc=0 不假红·耗时 ~1s·且它是唯一能守住「老板面不漏项」的机器闸·零挂链的闸 = 又一个没人跑的闸 (同 ISS-388 病)★) ⇒ 挂不挂是 main 地界 ⇒ **下一轮要么挂、要么写清为什么不挂** ★**③ 老板回第 21 项那行 ⇒ ★**落表必须【同组全录】三个 key, 且只写 main 自己的 `pm.yaml` (needs_from + decision) ⇒ merge.py L303 跨分片同 key 规则自动闭掉 mech.yaml 那三条 ⇒ 零写别的 agent 分片** ★**④ 巡检那 2 条红 = 板那一趟本体·不许单独擦** ★**⑤ 板框第一问仍未答 (甲 demo 台架板 / 乙 产品内板 ⇒ `boss_u1_upper_axis_board_trip_physical_product`·回函先跑 `state/board_decision_reply_mapper.py` 撞码当场拒收) ⇒ 本 job 不代拍** ★**⑥ 本 job 不发任何信** ★ ★
"""


def atomic_write(path, content):
    d = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".tmp_", suffix=".part")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(content)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def main():
    with open(CT, encoding="utf-8") as f:
        old = f.read()
    bak = CT + ".bak_20260725_0725_cron775d_r98b"
    shutil.copy2(CT, bak)
    atomic_write(CT, old.rstrip("\n") + "\n" + BLOCK)
    with open(CT, encoding="utf-8") as f:
        new = f.read()
    assert new.startswith(old.rstrip("\n")), "★老字被改动 ⇒ 中止"
    print("★ CURRENT_TASK.md: %d -> %d B (bak: %s)" % (len(old), len(new), os.path.basename(bak)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
