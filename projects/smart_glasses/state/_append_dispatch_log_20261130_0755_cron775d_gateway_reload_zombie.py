#!/usr/bin/env python3
# ★★2026-11-30 07:5x main (cron 775d9893): 把【网关重载批量掐杀后的僵尸 fixing 回收 · cont1】两条追加进 dispatch_log.yaml
#   ★**为什么追加 (★零抄任何 agent 报告·本 job 本机实读★)**:
#     2026-11-30 04:05:32 一次 **gateway reload** ⇒ 整批会话被打断 (★mech-lead e352ce29 的首条 user 消息逐字写
#     「Your previous turn was interrupted by a gateway reload」★) ⇒ 04:33~04:36 又有一批会话被统一 reap
#     ⇒ ISS-431: run `queue_iss431` 起 04:04:15 · 止 04:05:32 ⇒ **被重载打断·一件交付物都没落**
#     ⇒ ISS-432: runs.json 里 **没有任何 ISS-432 的 run 记录** ⇒ **spawn 根本没发生** (fb67af40 在 04:03
#                先落 fixing (铁律⑩-i) ⇒ 04:04:15 派了 ISS-431 ⇒ 04:05:32 重载 ⇒ 432 没轮到)
#     ⇒ 两条的台账 status 都卡在 fixing ⇒ advance.py 的 internal 段只列 status=open ⇒ **队列 job 永远看不见 ⇒ 只有本 job 能收**
#   ★**为什么 status 保持 fixing (★不落 open★)**: 铁律⑩-i ⇒ 零撞车窗口 ⇒ advance.py 看不见 ⇒ 任何 job 都不会重复派
#   ★**铁律**: 只 append 本文件自己的两条 ⇒ 零改他人条目 (★不重排全文件·不 yaml.dump 重写★)
#   ★**YAML 纪律 (★L-41★)**: 含 ": " (冒号+空格) 的散文标量必须用单引号包起来 ⇒ 否则 yaml.safe_load 直接 ScannerError
import io
import os
import shutil
import sys

import yaml

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dispatch_log.yaml")
BAK = LOG + ".bak_20261130_0755_cron775d_gateway_reload_zombie"

ENTRY_431 = """- issue: ISS-431
  agent: hw-lead
  at: '2026-11-30 07:4x'
  brief: '★★[续跑 cont1 · gateway reload 批量掐杀后的僵尸 fixing 回收] 上一趟 spawn (run `queue_iss431` · runs.json id 0c89b781-009b-446c-a81b-e8b610e16494) 于 2026-11-30 04:04:15 起 · 04:05:32 死掉 (★gateway reload ⇒ 整批会话被打断·不是超时·不是 compaction★) ⇒ ★**它连一次 tool_use 都没跑完 ⇒ 一件交付物都没落**⇒ 本趟从零做 ★★纯查证 + 纯分析 + 新建真相页 + 新建机器闸 + 给 main 的补丁建议 (零写板·零落表·零改既有闸·零改既有页正文·零挂链·零外发·不代拍) ⇒ 合「板只改一次」纪律 ①★★'
  brief_file: state/dispatch_briefs/ISS-431_hw_boardside_universe_delta.md
  job: 'cron 775d9893 (ARS45 继续执行后继计划) · ★2026-11-30 07:4x · ★**status 保持 fixing (★不落 open★) ⇒ advance.py 的 internal 段看不见 ⇒ 队列 job fb67af40 只派 open 单 ⇒ 僵尸 fixing 只有本 job 能收** ★ · ★**命令存在性守卫 python3 state/check_brief_commands.py --brief-file rc=0** ★ · ★**三与判据实测: 无 transcript 在盘 + 零产物 (HW/check_onepass_boardside_universe_delta.py 不在盘 · HANDOFF 无 ISS-431 交卷页 · state/fragments/hw.yaml 命中 0 · 无新真相页) ⇒ 判「不在飞」** ★ · ★**runTimeoutSeconds=7200 (上一趟只跑 77 秒 ⇒ 死因不是超时)★** ★'
  status_note: ★台账 status 保持 fixing ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再给该 agent 派活 ⇒ 零撞车窗口★
  task_name: advance_iss431_cont1
  dispatched_at: 2026-11-30 07:4x
  redispatch_zombie: true
  carried_over_from: '★★上一趟 04:04:15 由兄弟 job fb67af40 派 (run 记录 taskName=queue_iss431) ⇒ 04:05:32 死于 gateway reload ⇒ 按 state/ZOMBIE_FIXING_WATCHLIST.md 的「续派三前置」: (a) hw-lead 名下无活的写会话 (三与判据实测: 三家 agent 的 session 文件 30 分钟内零改动 · subagents active=0) 通过 (b) 复用同一份 brief + 开头补「上一趟被重载打断 · 零交付物 · 从零做 · 先落盘后汇报」说明 通过 (c) status 保持 fixing 不落 open 通过** ★'
"""

ENTRY_432 = """- issue: ISS-432
  agent: mech-lead
  at: '2026-11-30 07:4x'
  brief: '★★[续跑 cont1 · 上一趟【从未真正起来】的僵尸 fixing 回收] 上一趟【没有跑起来】 (★本 job 本机实读 `~/.openclaw/subagents/runs.json`: 【无任何 ISS-432 的 run 记录】·只有同批的 `queue_iss431` 一条·起 04:04:15·止 04:05:32★) ⇒ ★**兄弟 job fb67af40 在 04:03 先把本单落成 fixing (铁律⑩-i 先落 fixing 再 spawn) ⇒ 04:04:15 派了 ISS-431 ⇒ 04:05:32 gateway reload 把会话池打断 ⇒ ISS-432 的 spawn 根本还没发生** ⇒ ★**落盘的东西一件都没有**★ (MECH/check_onepass_acceptance_teeth.py 不在盘 · HANDOFF 无 ISS-432 交卷页 · state/fragments/mech.yaml 命中 0 · 无新真相页) ⇒ 本趟从零做 ★★纯查证 + 纯分析 + 新建真相页 + 新建机器闸 + 给 main 的补丁建议 (零写板·零落表·零改既有脚本·零改既有闸·零改既有页正文·零挂链·零外发·不代拍) ⇒ 合「板只改一次」纪律 ①★★'
  brief_file: state/dispatch_briefs/ISS-432_mech_acceptance_criterion_teeth.md
  job: 'cron 775d9893 (ARS45 继续执行后继计划) · ★2026-11-30 07:4x · ★**status 保持 fixing (★不落 open★) ⇒ advance.py 的 internal 段看不见 ⇒ 队列 job fb67af40 只派 open 单 ⇒ 僵尸 fixing 只有本 job 能收** ★ · ★**命令存在性守卫 python3 state/check_brief_commands.py --brief-file rc=0** ★ · ★**三与判据实测: 无 transcript 在盘 + 零产物 ⇒ 判「不在飞」** ★ · ★**runTimeoutSeconds=7200** ★'
  status_note: ★台账 status 保持 fixing ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再给该 agent 派活 ⇒ 零撞车窗口★
  task_name: advance_iss432_cont1
  dispatched_at: 2026-11-30 07:4x
  redispatch_zombie: true
  carried_over_from: '★★上一趟由兄弟 job fb67af40 于 04:03 落成 fixing (taskName=queue_iss432) ⇒ 但 spawn 从未发生 (runs.json 无记录) ⇒ 2026-11-30 04:05:32 gateway reload 打断会话池 ⇒ 按 state/ZOMBIE_FIXING_WATCHLIST.md 的「续派三前置」: (a) mech-lead 名下无活的写会话 (三与判据实测: 三家 agent 的 session 文件 30 分钟内零改动 · subagents active=0) 通过 (b) 复用同一份 brief + 开头补「上一趟从未起来 · 零交付物 · 从零做 · 先落盘后汇报」说明 通过 (c) status 保持 fixing 不落 open 通过** ★'
"""


def main():
    if not os.path.exists(LOG):
        print("FAIL: dispatch_log.yaml 不存在")
        return 2
    before_n = None
    with io.open(LOG, encoding="utf-8") as f:
        txt = f.read()
    # ★**幂等**: 已有同 task_name 的条目就不重复追加 ★
    if "advance_iss431_cont1" in txt or "advance_iss432_cont1" in txt:
        print("SKIP: cont1 条目已在盘 (幂等)")
        return 0
    # ★**写前自证**: 现读一遍 yaml.safe_load (★追加后还要再验一次★)
    pre = yaml.safe_load(txt)
    pre_n = len(pre) if isinstance(pre, list) else len((pre or {}).get("dispatches", []))
    if not txt.endswith("\n"):
        txt += "\n"
    shutil.copy2(LOG, BAK)
    with io.open(LOG, "w", encoding="utf-8") as f:
        f.write(txt + ENTRY_431 + ENTRY_432)
    # ★**写后自证**: yaml.safe_load 必须能解析 (★散文标量含「冒号+空格」会把整份 YAML 炸掉⇒L-41★) ★
    with io.open(LOG, encoding="utf-8") as f:
        after_txt = f.read()
    try:
        post = yaml.safe_load(after_txt)
    except Exception as e:
        shutil.copy2(BAK, LOG)
        print("FAIL: 写后 yaml.safe_load 解析失败 ⇒ 已回滚: %s" % e, file=sys.stderr)
        return 3
    post_n = len(post) if isinstance(post, list) else len((post or {}).get("dispatches", []))
    if post_n != pre_n + 2:
        shutil.copy2(BAK, LOG)
        print("FAIL: 条目数不对 (期望 %d · 实际 %d) ⇒ 已回滚" % (pre_n + 2, post_n), file=sys.stderr)
        return 4
    print("OK: dispatch_log.yaml %d → %d 条 (+2) · yaml.safe_load 通过 · 备份 %s"
          % (pre_n, post_n, os.path.basename(BAK)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
