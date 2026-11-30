#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""★2026-11-30 10:35 main (webchat 会话): 把 ISS-436 的【僵尸 fixing 回收 · cont1】追加进 dispatch_log.yaml

★★【为什么追加 (★零抄任何 agent 报告·main 本机实读·★)★★]:
  · ISS-436 (mech-lead) 由兄弟 job fb67af40 于 10:0x 派出 ⇒ run `queue_iss436`
  · ★**但那一趟的 spawn 被掐死了**: session `b517ac10-89e4-4920-adab-08dec4e67e5d`
    · sessions status = **timeout** (终态 ⇒ 不在飞)
    · transcript 末行 timestamp = **2026-11-30T01:54:47Z** (= 本机 09:54:47) ⇒ 静默 40 分钟
  · ★**三与判据实测**: ① transcript 在盘 (635,100 B) ② 末行 09:54:47 静默 ⇒ 死
    ③ 产物: ★**真相页 + 新闸已在盘 (09:48 / 09:50) + 分片已登记 5 处** ⇒ **不是空壳, 是「半交卷」**
  · ★**唯一缺的**: 交卷页 `HANDOFF/2026-11-30_mech-lead_ISS436_验收清单补牙齿.md` 不在盘
    + `logs/iss436/` 无机器读数留证 (★只有 `tmp/iss436/` 沙盒证据在 ⇒ 沙盒不是留证位★)
  · ★**⇒ 这是 L-44 那条新形状**: 「进程状态」≠「交付物状态」⇒ 三件里两件已在盘 ⇒ 本趟【只补交卷页 + 留证】
    ⇒ 【不许重做真相页与新闸】(★重做会打乱已核过的 md5★)
  · ★**死因形状**: 上一趟 09:44 起 · 09:54:47 死 ⇒ 只跑了 **约 10 分钟** ⇒ 与「跑太久被掐」不同形
    ⇒ 但仍按 L-41/铁律⑩-k-3 把 runTimeoutSeconds 给到 **7200** (2 小时) + 加「每做完一件立刻落盘」纪律

★★【为什么 main (webchat) 直接派 (★不是抢兄弟 job 的地界·★)★★]:
  · ★**兄弟 job fb67af40 的 payload 里【没有签收步骤也没有僵尸回收步骤】**(★本机实读: 全文 0 次「签收」·
    0 次「verified」· 0 次「issue_log」· 6 次「fixing」——「fixing」只出现在「派过的不重复派」那条规则里★)
    ⇒ ★**⇒ 按它自己的 payload, 它下一趟 (10:37) 只会「看队列 → 派 open 单」, 看不见这条 fixing 单**
  · ★**⇒ 而 `state/advance.py` 的 internal 段只列 status=open ⇒ fixing 单对它不可见**
    ⇒ ★**⇒ 若 main 不收, ISS-436 会永远卡在 fixing, 且【交卷页永远补不上】**
    ⇒ ★**⇒ main 在【交卷页缺】这个具体缺口上直接续派, 是补它的 payload 缺的那一格, 不是抢它的地界**
  · ★**status 保持 fixing (★不落 open★)** ⇒ advance.py 的 internal 段看不见 ⇒ 任何 job 都不会重复派 ⇒ 零撞车窗口

★★【YAML 纪律 (★L-41★)★]: 含 ": " (冒号+空格) 的散文标量必须用单引号包起来 ⇒ 否则 yaml.safe_load 直接 ScannerError
"""
import io
import os
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "dispatch_log.yaml")
BAK = LOG + ".bak_20261130_1035_main_iss436_cont1"

ENTRY = """- issue: ISS-436
  agent: mech-lead
  at: '2026-11-30 10:35'
  brief: '★★[续跑 cont1 · 半交卷僵尸 fixing 回收] 上一趟 spawn (run `queue_iss436`) 的 session `b517ac10-89e4-4920-adab-08dec4e67e5d` 于 2026-11-30 09:54:47 死于 `timeout` (★sessions status = timeout 终态·transcript 末行 = 2026-11-30T01:54:47Z·静默 40 分钟★) ⇒ ★**不是空壳: 是【半交卷】—— 真相页 `MECH/BOARD_ONEPASS_ACCEPTANCE_TEETH_FIX.md` (60,919 B @ 09:48) + 新闸 `MECH/check_onepass_acceptance_teeth_fix.py` (44,522 B @ 09:50) + `mech.yaml` 登记 5 处 全部已在盘** ⇒ ★**唯一缺的 = 交卷页 `HANDOFF/2026-11-30_mech-lead_ISS436_验收清单补牙齿.md` 不在盘 + `logs/iss436/` 无机器读数留证 (★沙盒 `tmp/iss436/` 不是留证位★)** ⇒ 本趟【只补交卷页 + 补留证】, ★**真相页与新闸一律不许重做** (★重做会打乱已核过的 md5★) ★★纯查证 + 纯分析 (零写板·零落表·零改既有脚本·零改既有闸·零挂链·零外发·不代拍) ⇒ 合「板只改一次」纪律 ①★★'
  brief_file: state/dispatch_briefs/ISS-436_mech_acceptance_teeth_fix.md
  job: 'main (webchat 会话) · ★2026-11-30 10:35 · ★**为什么 main 直接派 (★本机实读·零抄★)★**: 兄弟 job fb67af40 的 payload 全文 0 次「签收」/0 次「verified」/0 次「issue_log」⇒ 它下一趟只做「看队列→派 open 单」⇒ 看不见这条 fixing 单 ⇒ 而 advance.py 的 internal 段只列 status=open ⇒ fixing 单对它不可见 ⇒ 若不收则永远卡 fixing 且交卷页永远补不上 ⇒ main 在【交卷页缺】这一格直接续派 = 补它的 payload 缺的那一格, 不是抢地界** ★ · ★**命令存在性守卫 `python3 state/check_brief_commands.py --brief-file state/dispatch_briefs/ISS-436_mech_acceptance_teeth_fix.md` ⇒ rc=0** ★ · ★**三与判据实测: ① transcript 在盘 (635,100 B) ② 末行 09:54:47 静默 40 分钟 ⇒ 死 ③ 产物 = 真相页 + 新闸 + 分片登记 5 处 全在盘 ⇒ 判「半交卷·不是空壳」** ★ · ★**runTimeoutSeconds=7200 (2 小时) + brief 里加「每做完一件立刻落盘」纪律 (★上一趟就是死之前没写完交卷页才丢的★)** ★'
  status_note: ★台账 status 保持 fixing ⇒ advance.py 的 internal 段看不见 ⇒ 任何 job 都不会重复派该 agent ⇒ 零撞车窗口★
  task_name: queue_iss436_cont1
  run_id: 5e3fca3d-7629-40ad-802b-bece2382f50d
  child_session_key: 'agent:mech-lead:subagent:a8c4d339-87be-4161-80a0-a64e1ec5c15a'
  redispatch_zombie: true
  carried_over_from: '★★上一趟 10:0x 由兄弟 job fb67af40 派 (run `queue_iss436`) ⇒ 09:54:47 死于 timeout ⇒ 按 L-44「判有没有交卷只看盘上产物」: 三件里两件已在盘 ⇒ 本趟只补交卷页 + 留证, 真相页/新闸不许重做** ★'
"""


def main() -> int:
    with open(LOG, "r", encoding="utf-8") as f:
        txt = f.read()
    if "queue_iss436_cont1" in txt:
        print("SKIP: marker 已存在 (幂等)")
        return 0
    shutil.copy2(LOG, BAK)
    before_len = len(txt)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(ENTRY)
    with open(LOG, "r", encoding="utf-8") as f:
        txt2 = f.read()
    if "queue_iss436_cont1" not in txt2:
        print("FAIL: 追加未落盘", file=sys.stderr)
        return 2
    if not txt2.startswith(txt):
        shutil.copy2(BAK, LOG)
        print("FAIL: 老字被改动 ⇒ 已回滚", file=sys.stderr)
        return 3
    # ★**追加后立刻自证可解析 (★L-41·台账是机器读的文件★)** ★
    try:
        data = yaml.safe_load(txt2)
    except Exception as exc:
        shutil.copy2(BAK, LOG)
        print("FAIL: yaml.safe_load 解析失败 ⇒ 已回滚: %s" % exc, file=sys.stderr)
        return 4
    items = data if isinstance(data, list) else list(data.values())
    print("OK: 已追加 %d 字节 · 备份 %s · yaml.safe_load 通过 · 条数 %d"
          % (len(txt2) - before_len, os.path.basename(BAK), len(items)))
    print("末条: issue=%s agent=%s task_name=%s"
          % (items[-1].get("issue"), items[-1].get("agent"), items[-1].get("task_name")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
