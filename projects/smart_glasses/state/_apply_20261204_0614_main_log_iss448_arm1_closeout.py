#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261204_0614_main_log_iss448_arm1_closeout.py
=====================================================================
main 2026-12-04 06:14 · 往 `state/dispatch_log.yaml` 追加 ISS-448 第 1 趟的【结局登记】
  (★独立 task_name ⇒ 追加式 · 不改既有条目 · 幂等★)
纪律: ① 追加式 (老条目一字未删) ② 原子写 ③ 幂等 ④ 写完立刻 yaml.safe_load 回读自证
用法: python3 state/_apply_20261204_0614_main_log_iss448_arm1_closeout.py
"""
from __future__ import annotations
import os, shutil, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, ".."))
LOG = os.path.join(PROJ, "state", "dispatch_log.yaml")
TASK = "boardtrip_step05_cond_arm_iss448__closeout"

ENTRY = {
    "agent": "hw-lead",
    "at": "2026-12-04 07:2x",
    "brief": (
        "★★[ISS-448 第 1 趟 (★06:2x 派的那次·run_id 79629965-3af7-4424-93f2-4fbf12c8d8d7·★) 的结局登记] "
        "★**跑满 13m44s / 429.7k tokens 后被 compaction 掐死 ⇒ 盘上零产出 ⇒ 未交卷**★ "
        "(★tmp/iss448/ 里只有 main 06:0x 抽的 items42.json + logs/iss448/ 空 · 没有板副本 · 没有交卷页 · "
        "state/fragments/hw.yaml 里 iss448_ 前缀 key = 0 条 · mtime 停在 12-04 00:40·★) ⇒ "
        "★**它最后一条 transcript 还在侦察 ⇒ 一个文件都没写 ⇒ 全部工作蒸发**★"
    ),
    "brief_file": "state/dispatch_briefs/BOARDTRIP_STEP05_CONDITIONAL_SANDBOX_ARM_2026-12-04.md",
    "issue": "ISS-448",
    "job": "main webchat 会话 (★非 cron 队列·main 的板那趟主线·★)",
    "redispatch_zombie": False,
    "status_note": (
        "★**死因 (main 判, 三条)★**: ① ★**侦察优先 ⇒ 写盘为零** ⇒ 上下文被侦察吃满 ⇒ compaction ⇒ 工作全蒸发★ "
        "② ★**单趟 scope 超一个上下文窗口** (★板面内容 42 条 + 布局 + 布线(单臂 ≈3h) + fresh DRC + 4 项判决 = ≥4h·★) "
        "③ ★**布线那 3 小时就在生成器的一次运行里** ⇒ 必须从一开始后台跑, 不能串行等★ ⇒ "
        "★**续派第 2 趟 (J-1) 已于 07:1x 派出 (run_id 0d3f952d-0db4-40d7-a743-1c82991b8d49) ⇒ ISS-448 仍 status=fixing·owner=hw-lead·verify_by=main**★"
    ),
    "task_name": TASK,
    "child_session_key": "agent:hw-lead:subagent:493c312c-590e-4c2b-b799-d59ea03c298e",
    "run_id": "79629965-3af7-4424-93f2-4fbf12c8d8d7",
    "outcome": "★未交卷 (★零产出 · compaction 掐死·★)★",
    "outcome_at": "2026-12-04 07:0x",
}

def atomic_write_yaml(path, data):
    text = yaml.safe_dump(data, allow_unicode=True, sort_keys=True, width=100)
    d = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".dispatch_iss448_close_", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)
    except Exception:
        if os.path.exists(tmp): os.unlink(tmp)
        raise

def main() -> int:
    with open(LOG, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, list):
        print("FATAL: dispatch_log.yaml 结构异常 (不是 list)"); return 2
    for e in data:
        if isinstance(e, dict) and e.get("task_name") == TASK:
            print("IDEMPOTENT: closeout 条目已登记 ⇒ 不重复写"); return 0
    before = len(data)
    bak = LOG + ".bak_20261204_0614_main_iss448_arm1_closeout"
    shutil.copy2(LOG, bak); print(f"备份: {bak}")
    data.append(dict(ENTRY))
    atomic_write_yaml(LOG, data)
    with open(LOG, encoding="utf-8") as f:
        again = yaml.safe_load(f)
    if not isinstance(again, list) or len(again) != before + 1:
        print(f"FATAL: 回读条数不对"); return 2
    last = again[-1]
    if last.get("task_name") != TASK or "未交卷" not in str(last.get("outcome", "")):
        print("FATAL: 回读末条内容不对"); return 2
    print(f"OK: dispatch_log {before} → {len(again)} 条 · 末条 task_name={last.get('task_name')} outcome={last.get('outcome')}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
