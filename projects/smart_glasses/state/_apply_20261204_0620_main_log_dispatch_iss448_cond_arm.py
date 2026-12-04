#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261204_0620_main_log_dispatch_iss448_cond_arm.py
=====================================================================
main 2026-12-04 06:2x · 往 `state/dispatch_log.yaml` 追加 ISS-448 条件模式沙盒臂的派活记账
-----------------------------------------------------------------------
纪律: ① 追加式 (★老条目一字未删★) ② 原子写 (tmp + os.replace) ③ 幂等 (★已登记就跳过★)
      ④ 写完立刻 `yaml.safe_load` 回读自证 (★铁律⑩-k-4★) ⑤ 散文标量里的 `: ` 由 safe_dump 自动加引号
用法: python3 state/_apply_20261204_0620_main_log_dispatch_iss448_cond_arm.py
"""
from __future__ import annotations

import os
import shutil
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, ".."))
LOG = os.path.join(PROJ, "state", "dispatch_log.yaml")
TASK_NAME = "boardtrip_step05_cond_arm_iss448"

ENTRY = {
    "agent": "hw-lead",
    "at": "2026-12-04 06:2x",
    "brief": (
        "★★[main 板那趟主线 · 第 0.5 步 · ★条件模式★ 零写板沙盒验证臂] 在副本上把「板面内容 (甲组) + 布局修正 + "
        "老板的 D1~D7」一起做掉并布线, 再用【既有闸】HW/check_sandbox_preflight_route_feasibility.py 判 J1~J4 "
        "(J1 = 21 条「必须布通」一条都不许未连网 / J2 = fresh DRC 违规 = 0 / J3 = 清单外零铜不退化 / "
        "J4 = 真板三证跑前跑后逐字节不变) ⇒ ★**目的是在动真板之前, 把「必须布通 21 行」这个唯一的验收数字验出来 "
        "(★含「不可达」的判决★)** ★★ ★**D1~D7 一律按【建议默认值·暂定值】用 (老板尚未拍板·due 12-05) ⇒ "
        "全部读数带【条件性】标注 ⇒ 零代拍 (★暂定值只活在 tmp/ 沙盒配置里·不进 pm.yaml / issue_log·★) ⇒ "
        "老板真值一到只重跑受影响的增量 (交卷页必须给敏感度表)** ★★"
    ),
    "brief_file": "state/dispatch_briefs/BOARDTRIP_STEP05_CONDITIONAL_SANDBOX_ARM_2026-12-04.md",
    "issue": "ISS-448",
    "job": "main webchat 会话 (★非 cron 队列·★main 的板那趟主线·★与兄弟 lane 5bd48f25 不同 lane★)",
    "redispatch_zombie": False,
    "status_note": (
        "★台账 ISS-448 先落 status=fixing (owner=hw-lead · verify_by=main) ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再派 hw-lead ⇒ 零撞车窗口★ · "
        "★runTimeoutSeconds=10800 (3h) (★ISS-447 上一趟跑满 7200s 被掐·这次调大·★)★ · "
        "★brief 命令存在性守卫 python3 state/check_brief_commands.py --brief-file … rc=0★ · "
        "★既有 brief state/BOARD_TRIP_SANDBOX_ARM_BRIEF_2026-12-04.md 逐字继续有效·新任务书只加一条 delta★ · "
        "★零写板 · 零落表 · 零改既有闸判据 · 零挂链 · 零外发 · 未代拍 · 不自签台账 · 沙盒只落项目盘 tmp/★"
    ),
    "task_name": TASK_NAME,
    "child_session_key": "agent:hw-lead:subagent:493c312c-590e-4c2b-b799-d59ea03c298e",
    "run_id": "79629965-3af7-4424-93f2-4fbf12c8d8d7",
}


def atomic_write_yaml(path: str, data) -> None:
    text = yaml.safe_dump(data, allow_unicode=True, sort_keys=True, width=100)
    d = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".dispatch_iss448_", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except Exception:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def main() -> int:
    with open(LOG, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, list):
        print("FATAL: dispatch_log.yaml 结构异常 (不是 list)")
        return 2
    for e in data:
        if isinstance(e, dict) and e.get("task_name") == TASK_NAME:
            print(f"IDEMPOTENT: task_name={TASK_NAME} 已登记 ⇒ 不重复写")
            return 0

    before = len(data)
    bak = LOG + ".bak_20261204_0620_main_dispatch_iss448"
    shutil.copy2(LOG, bak)
    print(f"备份: {bak}")

    data.append(dict(ENTRY))
    atomic_write_yaml(LOG, data)

    with open(LOG, encoding="utf-8") as f:
        again = yaml.safe_load(f)
    if not isinstance(again, list) or len(again) != before + 1:
        print(f"FATAL: 回读条数 {len(again) if isinstance(again, list) else 'n/a'} != {before + 1}")
        return 2
    last = again[-1]
    if last.get("task_name") != TASK_NAME or last.get("issue") != "ISS-448":
        print("FATAL: 回读末条内容不对")
        return 2
    print(f"OK: dispatch_log {before} → {len(again)} 条 · 末条 task_name={last.get('task_name')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
