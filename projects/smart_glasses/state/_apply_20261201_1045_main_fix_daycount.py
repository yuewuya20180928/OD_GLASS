#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261201_1045_main_fix_daycount.py —— ★**天数笔误就地订正 (26 → 25) + 留痕**★
背景: main 2026-12-01 09:19~10:1x 写的几处「板 26 天逐字节未动」⇒ ★**本机实算 = 25 天** (板 mtime 2026-11-06 07:07:17 → 12-01)
      ⇒ 数字算错 ⇒ 就地改 (★只改这个数字·其余一字未动★) + 在权威页追加一条订正留痕 (★不改决策内容★)
"""
from __future__ import annotations

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.chdir(ROOT)

TARGETS = [
    ("state/CURRENT_TASK.md", 2),
    ("DECISION_ONE_PAGER_2026-11-22.md", 1),
    ("state/PAUSE_PENDING_BOSS_DECISION.md", 1),
    ("state/ROUND_LOG_main_2026-12-01_1000_land_boss_a_group234.md", 1),
]

ONEPAGER_BLOCK = """

---

## ★★【★追加块 · ★★追加-31 · 2026-12-01 10:4x · main (webchat 会话) · ★★一条数字笔误的就地订正 + 播报卡重复投递说明★★】★★

★**★只改一个数字 + 说明一件事 · 一件没代拍 · 板面一律不动 ★**★

| # | 订正 | 机器证据 |
|---|---|---|
| ★**1** ★ | ★**main 在追加-29 / 暂停文件 §5 / §6 / CURRENT_TASK.md / round log 里写的「板 ★**26** 天逐字节未动」是 ★**笔误** ★ ⇒ ★**本机实算 = 25 天** ★ ⇒ ★**那 4 个文件里的 5 处「26 天」已就地改成「25 天」· 其余一字未动** ★ | ★`HW/PCB/demo_mainboard.kicad_pcb` mtime = `2026-11-06 07:07:17` ⇒ 到 `2026-12-01` = ★**25 天** ★ (★11 月 30 天 ⇒ 30−6+1 = 25★) ⇒ ★**播报卡里的「25 天」是对的, 是我写错** ★ |
| ★**2** ★ | ★**09:40 那条进展播报卡被投递了两次 (★同一轮·同一段文字·逐字相同★) ⇒ 不是两轮变化** ★ ⇒ ★**下一轮卡片会准** ★: 播报源 `state/CURRENT_TASK.md` 的 6 条待办已刷成当前真值 (★34 条 / SD-1·LS-1 已拍 / G1a-8 绿 / 零在飞 / V-2 排进板那一趟第 1 步 / 还差甲-乙 + B 组★) ⇒ `python3 state/board_progress.py` 已实跑复核 | ★`memory/2026-11-05.md` 末条只有一条 `## 进展播报 2026-12-01 09:40` ⇒ 同一轮 · ★**事实不变 (板指纹逐字节同 ⇒ 播报本就不该因【落表/回滚】这种 side 事件刷屏★)** ★ |
"""


def main():
    for path, expect in TARGETS:
        txt = open(path, encoding="utf-8").read()
        n = txt.count("26 天")
        if n != expect:
            print("★ %s: 「26 天」出现 %d 次 (预期 %d) ⇒ 只改能确认的 ⇒ 中止" % (path, n, expect))
            return 1
        new = txt.replace("26 天", "25 天")
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)
        print("★ %s: 「26 天」×%d → 「25 天」(★其余一字未动★)" % (path, n))

    p = "DECISION_ONE_PAGER_2026-11-22.md"
    txt = open(p, encoding="utf-8").read()
    if "追加-31 · 2026-12-01 10:4x" not in txt:
        with open(p, "a", encoding="utf-8") as f:
            f.write(ONEPAGER_BLOCK)
        print("★ 已追加 %s (追加-31)" % p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
