#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261204_0613_main_log_dispatch_iss448_arm2.py
=====================================================================
main 2026-12-04 06:12 · 往 `state/dispatch_log.yaml` 追加两条:
  (1) ISS-448 第 1 趟 (06:2x 派的那次) 的结局 = ★compaction 掐死 · 零产出★
  (2) ISS-448 第 2 趟 (J-1) 的派活记账
-----------------------------------------------------------------------
纪律: ① 追加式 (★老条目一字未删★) ② 原子写 (tmp + os.replace) ③ 幂等 (★已登记就跳过★)
      ④ 写完立刻 `yaml.safe_load` 回读自证 (★铁律⑩-k-4★) ⑤ 散文标量里的 `: ` 由 safe_dump 自动加引号
用法: python3 state/_apply_20261204_0613_main_log_dispatch_iss448_arm2.py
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
TASK_1 = "boardtrip_step05_cond_arm_iss448"
TASK_2 = "boardtrip_step05_cond_arm2_iss448"

ENTRY_1_CLOSED = {
    "agent": "hw-lead",
    "at": "2026-12-04 07:0x",
    "brief": (
        "★★[ISS-448 第 1 趟 · 结局登记] ★**跑满 13m44s / 429.7k tokens 后被 compaction 掐死, 盘上零产出**★ "
        "(★tmp/iss448/ 里只有 main 06:0x 抽的 items42.json + logs/iss448/ 空 · 没有板副本 · 没有交卷页 · "
        "state/fragments/hw.yaml 里 iss448_ 前缀 key = 0 条 · mtime 停在 12-04 00:40·★) ⇒ "
        "★**它最后一条 transcript 还在侦察 (Now let me check for existing footprint geometry truth sources and the components table.) ⇒ 一个文件都没写**★ "
        "⇒ ★**零交付 ⇒ 本趟判「未交卷」(★不是僵尸, 是真死·★) ⇒ ISS-448 保持 status=fixing, 由 main 续派第 2 趟**★"
    ),
    "brief_file": "state/dispatch_briefs/BOARDTRIP_STEP05_CONDITIONAL_SANDBOX_ARM_2026-12-04.md",
    "issue": "ISS-448",
    "job": "main webchat 会话 (★非 cron 队列·main 的板那趟主线·★)",
    "redispatch_zombie": False,
    "status_note": (
        "★**死因 (main 判, 三条)★**: ① ★**侦察优先 ⇒ 写盘为零** ⇒ 上下文被侦察吃满 ⇒ compaction ⇒ 工作全蒸发★ "
        "② ★**单趟 scope 超一个上下文窗口** (★板面内容 42 条 + 布局 + 布线(单臂 ≈3h) + fresh DRC + 4 项判决 = ≥4h·★) "
        "③ ★**布线那 3 小时就在生成器的一次运行里** ⇒ 必须从一开始就后台跑, 不能串行等★ "
        "⇒ ★**第 2 趟的三条新纪律**: D-a 写盘优先 (10 分钟内落 3 个骨架文件) · D-b 侦察预算 (不许整读大文件) · D-c 本趟只做 J-1 (不许判 J1~J4)★"
    ),
    "task_name": TASK_1,
    "child_session_key": "agent:hw-lead:subagent:493c312c-590e-4c2b-b799-d59ea03c298e",
    "run_id": "79629965-3af7-4424-93f2-4fbf12c8d8d7",
    "outcome": "★未交卷 (零产出 · compaction 掐死)★",
}

ENTRY_2 = {
    "agent": "hw-lead",
    "at": "2026-12-04 07:1x",
    "brief": (
        "★★[main 板那趟主线 · 第 0.5 步 · 第 2 趟 (J-1) · ★条件模式★ 零写板沙盒臂] "
        "★★本趟只做 J-1: 板面内容 overlay (★生成器副本 + overlay 模块·零落表★) + 布局修正 (★PCB_PART_POS 环境变量★) "
        "+ ★把「生成 → 链 → clrfix → 拷回项目盘」启动成【后台任务】★ + 交卷页骨架 (★判决行留空★)★★ "
        "★**本趟不判 J1~J4 (★下一趟 J-2 判: 链产物 + fresh DRC + J1~J4·★) ⇒ 判决不许本趟写**★ ★★"
        "★**D1~D7 一律按【建议默认值·暂定值】用 (老板尚未拍板·due 12-05) ⇒ 全部读数带【条件性】标注 ⇒ 零代拍**★ ★★ "
        "★**板面差异 5 条 + G1a-4 两条的裁决 (main 06:5x 逐条实读)**: ① B02 C_VBUS_GND 从主板拿掉 (板侧) "
        "② B11 Q_PG 重画 3 根线 (pad1=PWR_GOOD / pad2=BAT_SW / pad3=PWR_ON) ③ B32 只改 D_ESD_USB_D.pad1 一处 "
        "(★R_SER_USB_D_P.pad1 与 J_SOM_P1.pin92 的网表行本来就是旧名·不许改★) "
        "④ B07/B08 老板 12-01 09:19 已拍 (W-2=补 · arch=2 三脚双通道 · C1=TPD2EUSB30DRTR) ⇒ 板面那半做 (3 焊盘 land + 挪到 J_USB_C ≤3.0mm) "
        "⑤ 臂板目标读数 = C1 焊盘级等价 (缺失0/多余0/同号异网0/非法NC0) ⇒ 全部是【板侧】动作 ⇒ 零落表★ ★★"
    ),
    "brief_file": "state/dispatch_briefs/BOARDTRIP_STEP05_CONDITIONAL_SANDBOX_ARM_2_2026-12-04.md",
    "issue": "ISS-448",
    "job": "main webchat 会话 (★非 cron 队列·main 的板那趟主线·★与兄弟 lane 5bd48f25 不同 lane★)",
    "redispatch_zombie": False,
    "status_note": (
        "★**续派第 2 趟 (★第 1 趟 compaction 掐死·零产出·★)** ⇒ "
        "★**ISS-448 仍 status=fixing (owner=hw-lead · verify_by=main) ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再派 hw-lead ⇒ 零撞车窗口**★ · "
        "★runTimeoutSeconds=7200 (★J-1 不含布线·布线在后台··)★ · "
        "★新任务书 = 追加式 delta (★老的两本逐字继续有效·冲突以新书为准★)·★含【上一趟的侦察结论】省重查★ · "
        "★三条新纪律 = 写盘优先 / 侦察预算 / 本趟只做 J-1★ · "
        "★零写板 · 零落表 · 零改既有闸判据 · 零挂链 · 零外发 · 未代拍 · 不自签台账 · 沙盒只落项目盘 tmp/★"
    ),
    "task_name": TASK_2,
    "child_session_key": "agent:hw-lead:subagent:403f825c-a022-4ab1-92e2-059a194acec2",
    "run_id": "0d3f952d-0db4-40d7-a743-1c82991b8d49",
}


def atomic_write_yaml(path: str, data) -> None:
    text = yaml.safe_dump(data, allow_unicode=True, sort_keys=True, width=100)
    d = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".dispatch_iss448_arm2_", suffix=".tmp")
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

    have = {e.get("task_name") for e in data if isinstance(e, dict)}
    todo = []
    if TASK_1 not in have:
        todo.append(dict(ENTRY_1_CLOSED))
    if TASK_2 not in have:
        todo.append(dict(ENTRY_2))
    if not todo:
        print("IDEMPOTENT: 两条都已登记 ⇒ 不重复写")
        return 0

    before = len(data)
    bak = LOG + ".bak_20261204_0613_main_dispatch_iss448_arm2"
    shutil.copy2(LOG, bak)
    print(f"备份: {bak}")

    data.extend(todo)
    atomic_write_yaml(LOG, data)

    with open(LOG, encoding="utf-8") as f:
        again = yaml.safe_load(f)
    if not isinstance(again, list) or len(again) != before + len(todo):
        print(f"FATAL: 回读条数 {len(again) if isinstance(again, list) else 'n/a'} != {before + len(todo)}")
        return 2
    names = [e.get("task_name") for e in again[-len(todo):]]
    if TASK_1 not in names or TASK_2 not in names:
        print(f"FATAL: 回读末几条内容不对: {names}")
        return 2
    print(f"OK: dispatch_log {before} → {len(again)} 条 · 末两条 task_name={names}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
