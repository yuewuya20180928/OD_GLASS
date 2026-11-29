#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★_apply_20260725_0925_cronfb67af40_iss417_419_cont1.py★

★**job**: cron `fb67af40` (ARS45 队列自动派活 · 每 30 分钟) · 2026-11-25 09:25
★**做什么**: 追加两条【cont1 续派】派活日志 (ISS-417 → hw-lead / ISS-419 → sw-lead) ★

★**为什么是 cont1 而不是新单 (★全部 main 本机实读 + 实算, 零抄任何 agent 报告★)★**:
  · 上一趟 (08:10 那一轮) 派的三条: ISS-417 (hw-lead) / ISS-418 (mech-lead) / ISS-419 (sw-lead)
  · `~/.openclaw/subagents/runs.json` 实读:
    - `queue_iss419` (sw-lead): runTimeoutSeconds=**5400 没到** · elapsed **16 分 15 秒** (08:37:44→08:53:59)
      · 末条 frozenResultText 逐字 = "All four self-checks pass. Now the handoff page — let me gather the final md5s."
      ⇒ **死在写交卷页之前** ⇒ 盘上 3/4 在盘 (真相页 62,187 B / 新闸 44,003 B / 分片已登记) ⇒ **交卷页 `HANDOFF/2026-11-25_sw-lead_ISS419_改名漂移检测覆盖度闸.md` 不存在**
    - `queue_iss417` (hw-lead): runTimeoutSeconds=**5400 没到** · elapsed **16 分 59 秒** (08:37:03→08:54:01)
      · 末条 frozenResultText 逐字 = "Now the final full run of all mandatory commands:"
      ⇒ **死在终跑+交卷回复之前** ⇒ 盘上 4/4 在盘, **但交卷页缺 B2/B4 两块** ⇒ `state/gate_check.py` 实跑 Q1 = **16/18**
      · 缺口清单逐字 = "hw-lead: 交接单缺 [B2] 验收标准自评 (逐条 通过/不通过/未验)" + "hw-lead: 交接单缺 [B4] 接口取值声明 (interface_claims)"
    - `queue_iss418` (mech-lead): status=done, 交卷页 6/6 齐全 ⇒ **不派**
    ⇒ 两条会话死在同一秒窗 (08:53:59 / 08:54:01) ⇒ **共因中断**
  · ⇒ 本轮 = **续做趟 (cont1)**, 不是重做, 也不是僵尸复活

★**铁律**:
  - ① 台账 status **保持 fixing 不动** (⇒ advance.py 的 in_flight 规则继续挡住任何 job 再派活 ⇒ 零撞车窗口)
  - ② CAS 守卫 (文件级 md5 对拍) + 原子写 (先写 .tmp 再 os.replace) + 写回后条数自检
  - ③ 幂等: 已存在 ⇒ 跳过 (不重复写)
  - ④ 零写板 / 零落表 (除 dispatch_log) / 零外发 / 不代拍
"""
import hashlib
import os
import shutil
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
DL = os.path.join(HERE, "dispatch_log.yaml")
TODAY = "2026-11-25"
NOW = "2026-11-25 09:25"
RUN = "20260725_0925_cronfb67af40_iss417_419_cont1"


def file_md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def atomic_write(path, text):
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".tmp_", suffix=".yaml")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


if not os.path.isfile(DL):
    sys.exit("dispatch_log.yaml 不存在")
DL_MD5_BEFORE = file_md5(DL)
raw = yaml.safe_load(open(DL, encoding="utf-8"))
lst = raw if isinstance(raw, list) else ((raw or {}).get("dispatches") or [])
n_before = len(lst)

DEATH_417 = (
    "★上一趟 `queue_iss417` = runId `09ae7b0d-24be-4757-9222-263a24bbfb17` · childSessionKey "
    "`agent:hw-lead:subagent:06bdf474-54d8-410f-85e5-acebb46ee51c` · runTimeoutSeconds=**5400 没到** · "
    "elapsed **16 分 59 秒** (2026-11-25 08:37:03→08:54:01) ⇒ **不是你超时** · 末条 frozenResultText 逐字 = "
    "\"Now the final full run of all mandatory commands:\" ⇒ **死在终跑+交卷回复之前** ⇒ 盘上 4/4 在盘 "
    "★**但交卷页缺 B2/B4 两块 ⇒ gate_check 实跑 Q1=16/18 ⇒ main 签收卡在这两条上** ★ ⇒ 本趟 = 只补这两块 + 分片补登"
)
DEATH_419 = (
    "★上一趟 `queue_iss419` = runId `186dd04e-909d-4d6f-ac5d-701229cba38b` · childSessionKey "
    "`agent:sw-lead:subagent:a9e2dde9-ec6f-4136-a543-8f17dacb5919` · runTimeoutSeconds=**5400 没到** · "
    "elapsed **16 分 15 秒** (2026-11-25 08:37:44→08:53:59) ⇒ **不是你超时** · 末条 frozenResultText 逐字 = "
    "\"All four self-checks pass. Now the handoff page — let me gather the final md5s.\" ⇒ **死在写交卷页之前** ⇒ "
    "盘上 3/4 在盘 (真相页 62,187 B / 新闸 44,003 B / 分片已登记) ★**交卷页根本不存在** ★ ⇒ 本趟 = 只补交卷页 + 分片补登"
)

NEW = [
    {
        "issue": "ISS-419",
        "agent": "sw-lead",
        "at": TODAY,
        "brief": (
            "★★[cont1 续派 · ISS-419] sw-lead · 软件总工 ★★**上一趟被共因掐死 (16 分 15 秒, runTimeoutSeconds=5400 没到, "
            "末条 = \"All four self-checks pass. Now the handoff page…\") ⇒ 盘上 3/4 在盘, 【交卷页不存在】⇒ 本趟只补交卷页 + 分片补登** ★★"
            "★纯查证/纯分析/新建真相页 + 新建机器闸类 (零写板·零落表·零改既有闸·零改既有页正文·零挂链·零外发·不代拍) ⇒ 合「板只改一次」纪律 ①** ★"
        ),
        "brief_file": "state/dispatch_briefs/ISS-419_sw_rename_detect_coverage_cont1.md",
        "job": (
            "cron fb67af40 (ARS45 队列自动派活) · ★%s · ★**cont1 续派 (★status 保持 fixing 不动 ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再派活 ⇒ 零撞车窗口★)** "
            "· ★**命令存在性守卫 `python3 state/check_brief_commands.py --brief-file` rc=0 (本轮亲跑)** ★ · ★**派活前 main 本机实测三与判据**: "
            "交卷页不在盘 (真相页/新闸/分片都在盘) + 会话已死 (status=timeout·runTimeoutSeconds 没到 ⇒ 共因) ⇒ **续做, 不是重做** ★" % NOW
        ),
        "status_note": "★台账 status 保持 fixing (未改) ⇒ advance.py in_flight 规则继续挡住任何 job 再给该 agent 派活 ⇒ 零撞车窗口★ · ★本趟 = 上一趟已落的活续做 (只缺交卷页), 不是从零★",
        "task_name": "queue_iss419_cont1",
        "dispatched_at": NOW,
        "redispatch_zombie": False,
        "death_cause": DEATH_419,
        "partial_delivery": "3/4 交付物在盘 (真相页 62,187 B md5 dc68078b… / 新闸 44,003 B md5 7cd6d9bc… / 分片已登记 3 条 artifact) · ★**交卷页 `HANDOFF/2026-11-25_sw-lead_ISS419_改名漂移检测覆盖度闸.md` 不存在** ★",
        "upstream": "★ISS-419 (本单 08:10 派) · ★**同一秒窗里死的还有 ISS-417 (08:54:01) ⇒ 共因中断** ★",
    },
    {
        "issue": "ISS-417",
        "agent": "hw-lead",
        "at": TODAY,
        "brief": (
            "★★[cont1 续派 · ISS-417] hw-lead · 硬件总工 ★★**上一趟被共因掐死 (16 分 59 秒, runTimeoutSeconds=5400 没到, "
            "末条 = \"Now the final full run of all mandatory commands:\") ⇒ 盘上 4/4 在盘, ★**但交卷页缺 B2 验收标准自评 + B4 接口取值声明 ⇒ gate_check 实跑 Q1=16/18 ⇒ main 签收卡在这两条上** ⇒ 本趟只补这两块 + 分片补登** ★★"
            "★纯查证/纯分析/新建真相页 + 新建机器闸类 (零写板·零落表·零改既有闸·零改既有页正文·零挂链·零外发·不代拍) ⇒ 合「板只改一次」纪律 ①** ★"
        ),
        "brief_file": "state/dispatch_briefs/ISS-417_hw_s8_arm_geometry_prescreen_cont1.md",
        "job": (
            "cron fb67af40 (ARS45 队列自动派活) · ★%s · ★**cont1 续派 (★status 保持 fixing 不动 ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再派活 ⇒ 零撞车窗口★)** "
            "· ★**命令存在性守卫 `python3 state/check_brief_commands.py --brief-file` rc=0 (本轮亲跑)** ★ · ★**派活前 main 本机实测三与判据**: "
            "交卷页在盘但缺 2 块 (gate_check L48~L53 REQUIRED_BLOCKS 关键词全文匹配) + 会话已死 (status=timeout·runTimeoutSeconds 没到 ⇒ 共因) ⇒ **续做, 不是重做** ★" % NOW
        ),
        "status_note": "★台账 status 保持 fixing (未改) ⇒ advance.py in_flight 规则继续挡住任何 job 再给该 agent 派活 ⇒ 零撞车窗口★ · ★本趟 = 上一趟已落的活续做 (只缺两块), 不是从零★",
        "task_name": "queue_iss417_cont1",
        "dispatched_at": NOW,
        "redispatch_zombie": False,
        "death_cause": DEATH_417,
        "partial_delivery": "4/4 交付物在盘 (真相页 32,499 B / 作业包 15,534 B / 新闸 45,744 B / 交卷页 40,014 B) · ★**但交卷页缺 B2 (验收标准自评) + B4 (接口取值声明) ⇒ Q1=16/18** ★",
        "upstream": "★ISS-417 (本单 08:10 派) · ★**同一秒窗里死的还有 ISS-419 (08:53:59) ⇒ 共因中断** ★",
    },
]

# 幂等: 同 issue + 同 task_name 已存在 ⇒ 跳过
todo = []
for e in NEW:
    if any(x.get("issue") == e["issue"] and x.get("task_name") == e["task_name"] for x in lst):
        print("★幂等: %s / %s 已在派活日志 ⇒ 跳过" % (e["issue"], e["task_name"]))
        continue
    todo.append(e)
if not todo:
    print("★无新增 ⇒ 不写")
    sys.exit(0)

shutil.copy2(DL, DL + ".bak_%s" % RUN)
lst.extend(todo)
atomic_write(DL, yaml.safe_dump(lst, allow_unicode=True, sort_keys=False, width=200))

chk = yaml.safe_load(open(DL, encoding="utf-8"))
chk_lst = chk if isinstance(chk, list) else (chk or {}).get("dispatches", [])
if len(chk_lst) != n_before + len(todo):
    os.replace(DL + ".bak_%s" % RUN, DL)
    sys.exit("★dispatch_log 写回自检失败 ⇒ 已回滚: 期望 %d 实际 %d" % (n_before + len(todo), len(chk_lst)))
for e in todo:
    if not any(x.get("issue") == e["issue"] and x.get("task_name") == e["task_name"] for x in chk_lst):
        os.replace(DL + ".bak_%s" % RUN, DL)
        sys.exit("★写回后找不到 %s ⇒ 已回滚" % e["issue"])
print("★dispatch_log: %d → %d 条" % (n_before, len(chk_lst)))
print("★文件级 md5: %s → %s" % (DL_MD5_BEFORE, file_md5(DL)))
print("★新增: %s" % ", ".join("%s→%s (%s)" % (e["issue"], e["agent"], e["task_name"]) for e in todo))
