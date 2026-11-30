#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""追加本 job (cron 775d9893) 本轮对 ISS-438 的【续做派活】记录到 state/dispatch_log.yaml (★CAS 守卫★)

★为什么必须落这条 (★L-36 ③★): dispatch_log.yaml 追加一条 = 【本 job 的归属凭据】⇒ 兄弟 job fb67af40 看到就不会重复派同一条★
★为什么本轮派 ISS-438 而 advance.py 的 internal = 0 (★本机实读·零抄任何 agent 报告★):
  - advance.py --json ⇒ internal [] / approvals [] / decisions 40 / waiting [] (★16 条 open 的 owner = boss 5 + main 11 ⇒ 全在可派域之外⇒ 真空★)
  - 但台账 `fixing` 全量 = 1 条 = ISS-438 (sw-lead) ⇒ ★**它是【半交卷僵尸】不是【在飞】★**:
      · 上一趟会话 agent:sw-lead:subagent:90848a31 (runId 0fc33037) 13:36:58 末行 = 一段【以纯文本形式写出的 <invoke> 编辑块】⇒ 那一次编辑【没有真正执行】⇒ 旅程在那一行终止
      · 该 transcript 3,909,607 B @ 13:36 ⇒ 此刻已静止 50 分钟 (★本 job 14:2x 实读 mtime·零猜★) ⇒ 会话已死
      · 盘上已有: SW/tools/check_sw_ref_reachability.py (md5 8a49de6a…·裸跑 rc=0·selftest 12/12) + SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json (14,199 B @12:30) + tmp/iss438/gen_closure_page.py (34,650 B @13:36·还差最后一刀) + logs/iss438/ 3 件
      · 盘上【没有】: 真相页 SW/BOARD_ONEPASS_RENAME_DETECT_CLOSURE.md (不存在) + 交卷页 HANDOFF/2026-11-30_sw-lead_ISS438_改名漂移检测面收口.md (不存在) + state/fragments/sw.yaml 命中 iss438 = 0 条
      ⇒ ★**判「半交卷·不是空壳」⇒ 断点续做, 只补 3 件交卷凭据, 已落盘的一律复用, 一行不许重做** ★
  - ★**为什么是本 job 派而不是等兄弟 job**: ★兄弟 job fb67af40 14:0x 那趟在 14:09:58 写好了 cont1 任务书 (state/dispatch_briefs/ISS-438_sw_rename_detect_closure_cont1.md·11,825 B) ⇒ ★**但 14:14:43 那趟被 Aborted (末行 toolResult = 'Aborted') ⇒ 任务书写好了却没派出去** ⇒ ★**sw-lead 槽位从 13:36 空转到 14:2x = 50 分钟·零产出** ⇒ ★**本 job 直接补这一刀 (★补它 payload 缺的那一格·不是抢地界★)**
  - ★**零撞车窗口**: ★台账 status 保持 fixing ⇒ advance.py 的 internal 段看不见 ⇒ 任何 job 都不会再给 sw-lead 派活 ★
"""
import hashlib
import os
import shutil

import yaml

ROOT = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
LOG = os.path.join(ROOT, "state", "dispatch_log.yaml")
BAK = os.path.join(ROOT, "state", "dispatch_log.yaml.bak_20261130_1420_cron775d_iss438_cont1")

JOB = ("cron 775d9893 (ARS45 继续执行后继计划) · ★2026-11-30 14:2x · ★**续做派活 (★不是新开单★)** · "
       "★**依据: advance.py --json ⇒ internal 0 (★16 条 open 的 owner = boss 5 + main 11 ⇒ 全在可派域之外 ⇒ 队列真空★) "
       "⇒ 但台账 fixing 全量 = 1 条 = ISS-438 且其会话 13:36:58 已死 (★transcript 3,909,607 B @13:36·此刻静止 50 分钟★) "
       "⇒ 判【半交卷·不是空壳】(★L-44: 判有没有交卷只看盘上产物·不看会话 status★) ⇒ 兄弟 job fb67af40 14:0x 那趟 "
       "在 14:09:58 写好了 cont1 任务书却在 14:14:43 被 Aborted ⇒ 任务书写好了没派 ⇒ sw-lead 槽位空转 50 分钟 ⇒ 本 job 补这一刀★ · "
       "★**台账 status 保持 fixing ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再给 sw-lead 派活 ⇒ 零撞车窗口★ · "
       "★**命令存在性守卫 python3 state/check_brief_commands.py --brief-file rc=0 (★本轮先修了一处守卫误报: "
       "真相页那行把『★新建★』标记从路径【后面】挪到【前面】⇒ 闸的产出物识别窗口才框得住 ⇒ 修的是 brief 一行文字·闸判据一个字没动★)★ · "
       "★**spawn 后 subagents list 核对 = 恰好 1 条 running (advance_iss438_cont1) · sw-lead 单槽 · 零重复★**★")

ENTRIES = [
    {
        "issue": "ISS-438",
        "agent": "sw-lead",
        "at": "2026-11-30 14:2x",
        "brief": ("★★[★续做 cont1·★只补 3 件交卷凭据·★已落盘的一律复用一行不许重做★] 「板那一趟」S1 改名当天 · SW 侧【改名漂移检测面】收口 "
                  "★★上一趟 (11:30:54~13:36:58 · session agent:sw-lead:subagent:90848a31 · runId 0fc33037) 末行是一段【以纯文本形式写出的 "
                  "<invoke> 编辑块】⇒ 那一次编辑【没有真正执行】⇒ 旅程在那一行终止 ⇒ transcript 3,909,607 B @13:36 · 此刻已静止 50 分钟 ⇒ 会话已死★ ★★"
                  "盘上【已有·直接用不许重跑那 7 个慢闸】: SW/tools/check_sw_ref_reachability.py md5 8a49de6a… (★改前 1c4e74aa…★) · 裸跑 rc=0 · "
                  "--selftest rc=0 末行逐字「反向用例: 12/12 通过」· SW/ONETRIP_SW_TRUTH… 实际路径 SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json "
                  "(14,199 B @12:30) · tmp/iss438/gen_closure_page.py (34,650 B @13:36·还差最后一刀·上一趟死前正在补 §4-3) · logs/iss438/ 3 件 ★★"
                  "盘上【没有·本趟只补这 3 件】: ① 真相页 SW/BOARD_ONEPASS_RENAME_DETECT_CLOSURE.md (不存在) ② 交卷页 "
                  "HANDOFF/2026-11-30_sw-lead_ISS438_改名漂移检测面收口.md (不存在) ③ state/fragments/sw.yaml 命中 iss438 = 0 条 ★★"
                  "★**真相页 §2 的冻结表条数必须由 --freeze-registry 现跑算出来再对拍 (不许写死 213/74/126·L-38)★ · "
                  "★**七个 import 源闸的脚本前后 rc 对照表·超时的写「超时 rc=124」不许写成「红」★ · "
                  "★**§4-3 必须写完: 新闸 check_sw_rename_detect_repair.py 的 rc 变化逐条归因 (RT-a/RT-b/RT-e/RT-g 四条失效用例把【修复前的现状形状】写成了判据常量)★★ ★★"
                  "★**新闸今天红 (裸跑 rc=1 / --selftest rc=1 末行「反向用例: 3/7 通过」· T1 红 = 收窄效应量 = 0 · T6 红 = 源闸 md5 8a49de6a… ≠ 基线 1c4e74aa…) "
                  "且这是【本单的授权改动】导致的 ⇒ 但新闸是 ISS-422 的已签收交付物·不在本单授权表内 ⇒ sw-lead 不许改它 ⇒ "
                  "只许【如实登记】(真相页 §6 + 交卷页 + 一条 to=main / waiting_on=agent 的 need) + 给建议改法 (L-51: waiting_on 只许写 agent·写 main 会被 merge.py 判成等外部)★ ★★"
                  "零写板 · 零落表 · 零改授权表外的文件 · 零挂链 · 不代拍 · 零外发 · 不自签 issue_log ⇒ 合「板只改一次」纪律 ①★★"),
        "brief_file": "state/dispatch_briefs/ISS-438_sw_rename_detect_closure_cont1.md",
        "job": JOB,
        "status_note": "★台账 status 保持 fixing ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再给 sw-lead 派活 ⇒ 零撞车窗口★",
        "task_name": "advance_iss438_cont1",
        "run_id": "10ff9960-438e-410d-9add-8a3fbc26c218",
        "child_session_key": "agent:sw-lead:subagent:c1358204-db54-4a82-952e-567761d59a43",
        "redispatch_zombie": True,
        "carried_over_from": ("★上一趟 (cron fb67af40 · 2026-11-30 11:1x · taskName queue_iss438 · runId 0fc33037-e2c0-4f8a-8688-7fc3250076d6 · "
                               "childSessionKey agent:sw-lead:subagent:90848a31-2387-4008-801f-f946b8de5c88) 于 13:36:58 末行死 ⇒ "
                               "★**且它的续做任务书 (cont1) 是兄弟 job fb67af40 于 14:09:58 写好的, 但那趟 14:14:43 被 Aborted ⇒ 写好了没派**★ ⇒ "
                               "本趟 = 续做 + 派出去 (★只补 3 件·已落盘的不许重做★)★"),
    },
]


def main() -> int:
    with open(LOG, "r", encoding="utf-8") as f:
        raw_text = f.read()
    data = yaml.safe_load(raw_text)
    if isinstance(data, list):
        dl_list = data
    elif isinstance(data, dict):
        dl_list = data.setdefault("dispatches", [])
    else:
        raise SystemExit("dispatch_log.yaml 形状异常")

    before_md5 = hashlib.md5(raw_text.encode("utf-8")).hexdigest()
    before_n = len(dl_list)

    # 幂等: 同一 run_id 已存在 ⇒ 跳过
    for e in ENTRIES:
        for old in dl_list:
            if isinstance(old, dict) and old.get("run_id") == e["run_id"]:
                print("★幂等: run_id %s 已在 dispatch_log ⇒ 不重复追加" % e["run_id"])
                return 0

    shutil.copy2(LOG, BAK)

    chunk = yaml.safe_dump(ENTRIES, allow_unicode=True, sort_keys=False, width=200)
    if raw_text and not raw_text.endswith("\n"):
        chunk = "\n" + chunk
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(chunk)

    with open(LOG, "r", encoding="utf-8") as f:
        after_text = f.read()
    check = yaml.safe_load(after_text)
    check_list = check if isinstance(check, list) else (check or {}).get("dispatches", [])
    if len(check_list) != before_n + len(ENTRIES):
        raise SystemExit("写回自检失败: 期望 %d 条, 实际 %d 条" % (before_n + len(ENTRIES), len(check_list)))
    if check_list[-1].get("run_id") != ENTRIES[0]["run_id"]:
        raise SystemExit("写回自检失败: 末条 run_id 不符")

    # CAS 守卫: 前 before_n 条逐条逐字不变
    for i in range(before_n):
        if yaml.safe_dump(check_list[i], allow_unicode=True, sort_keys=False, width=200) != \
           yaml.safe_dump(dl_list[i], allow_unicode=True, sort_keys=False, width=200):
            raise SystemExit("CAS 守卫失败: 第 %d 条被改动" % i)

    print("✅ dispatch_log 追加 %d 条: %d ⇒ %d (前 %d 条逐条 md5 未变 · 备份 %s)"
          % (len(ENTRIES), before_n, len(check_list), before_n, os.path.basename(BAK)))
    print("   before_md5=%s → after_md5=%s" % (before_md5,
          hashlib.md5(after_text.encode("utf-8")).hexdigest()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
