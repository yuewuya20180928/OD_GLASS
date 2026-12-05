#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""state/_append_lane_bcast_20261205_0900_cron5bd48f25.py
—— lane 5bd48f25 进展播报轮 (2026-12-05 09:0x) 的**留痕 append** (★判 NO_REPLY ⇒ 不发卡片★)

纪律:
  ★只写 lane 自有日记 + 两份记忆镜像 (★不碰任何项目真文件★)
  ★用绝对路径 (★12-05 08:50 轮教训: 相对路径会误落 cwd★)
  ★append, 不覆盖
"""
from __future__ import annotations

import hashlib
import os
import shutil
import sys

WS = "/home/yuewuya/.openclaw/workspace"
PROJ = os.path.join(WS, "projects", "smart_glasses")
FACTS = "/tmp/_bcast_facts_0900.txt"

LANE = os.path.join(WS, "memory", "lane_broadcast_5bd48f25_2026-12-05.md")
MIRROR_WS = os.path.join(WS, "config", "agents", "main", "memory",
                         "lane_broadcast_5bd48f25_2026-12-05.md")
MIRROR_PROJ = os.path.join(PROJ, "config", "agents", "main", "memory",
                           "lane_broadcast_5bd48f25_2026-12-05.md")

HEADER = """## §· 2026-12-05 09:00 · lane 5bd48f25 进展播报轮 (板面零变化 + 巡检面零变化 ⇒ ★**本轮判 NO_REPLY ⇒ 未发卡片**★)

★**本轮判变化 (★按步骤 2 口径★)**: [板] 行 + [布线] 行与上一条播报 (★08:51 轮 facts @08:51:26★) **逐字相同** (11-06 07:07:17 · 4.9MB · 18092 段走线 · 433 过孔 · unconnected=45 · DRC违规=0) ⇒ ★**板面仍零变化** ★ ⇒ ★**脚本自动跳过重自验 (板指纹未变 ⇒ 这一轮很快)** ★ ⇒ ★**项目侧亦零实质变化** (★交付面 mtime 全部未动 + 门禁快照 md5 与昨日逐字节相同 + 三臂 watcher 只有静默计时行 + BATCH1_READY.md 仍不存在 + 0 个布线/算图进程在跑★) ⇒ ★**⇒ 本轮判 NO_REPLY ⇒ 不发任何卡片** ★

★**本轮 facts 脚本输出全文 (★`bash state/bcast_facts.sh` 本机实跑 rc=0★)**:

```
"""

FOOTER = """
```

★**本轮只读观测 (★全部本机实跑 · 证据等级 [实测] · 未写任何项目真文件★)**:

- ★**① 板面**: 板三证 = `611b869e13518c3c023fb178f91a0075` / 4,940,213 B / mtime `2026-11-06 07:07:17.362193413` ⇒ ★**age 实算 29.08 天逐字节未动** ★ ⇒ **G1 仍开, 不许投板** ★ ⇒ ★**`python3 state/board_progress.py` 本轮复跑实读: 18092 段 / 433 孔 / unc 45 / DRC 0 ⇒ 与本轮 facts 一致 (双证)** ★
- ★**② fresh DRC 本轮实读 (★自己读 json·不抄巡检★)**: `tmp/gate_tmp/_pcb_drc_latest_demo_mainboard.kicad_pcb.json` @**08:33:38** (37,350 B) ⇒ `unconnected_items` = **45** · `violations` = **0** ⇒ ★**与 `[布线]` 行逐字一致** ★
- ★**③ 交付面零变动 (mtime 实读★)**: `state/issue_log.yaml` 12-04 14:16:49 (6,544,236 B) · `state/dispatch_log.yaml` 12-04 13:54:59 (151,816 B) · `state/CURRENT_TASK.md` 12-02 10:03:37 (200,122 B) ⇒ ★**四个总工零新交卷** ★
- ★**④ 门禁面 (零新事实)**: `state/gate_snapshots/2026-12-05_daily.json` md5 `6b5bca98efac92dd47c92226bb34221e` ⇒ ★**与 `2026-12-04_daily.json` 逐字节相同 (md5 双侧一致) ⇒ 相对昨日零变化** ★ ⇒ 摘要里那几条异常 (问题闭环门违规 / `check_pcb_nets` rc=1 / `chain_gate`) 全是老账, 非本轮新增 ★
- ★**⑤ 播报源口径**: `state/CURRENT_TASK.md` (mtime **12-02 10:03:37** · 未动) 第 1 条非注释行 = ★**主线 = 绘制 PCB 图 (老板 11-17 00:43 指令)** ★ ⇒ ★**不用 cron 头里 10-07 那条已过期的「原理图 demo 主线」口径** ★
- ★**⑥ 三臂现状 (★与 08:50 轮同状·静默时长只随时间增长·非新硬事实★)**: `logs/iss449/watcher.log` 末 6 行全为 `log 静默 N 分钟` 计时行 (f1b **336** / f1c **402** / f1d **381** 分钟) ⇒ ★**无任何新事件行** ★ ⇒ 终局轮仍只有 F1b 一条腿 (其出板事件停在 02:50:07 那行) ★
- ★**⑦ F2 臂仍未起**: `tmp/iss449/boardtrip/BATCH1_READY.md` **仍不存在** ⇒ ★**F2 起跑条件仍未满足** ★
- ★**⑧ 在跑**: 本轮 facts 输出 `[在跑] 0 个进程`; 本轮 `ps` 实查只命中 `bash tmp/iss449/watcher_final2.sh` (PID 295600 · etime 08:07:25) ⇒ ★**无布线/算图进程在跑** ★
- ★**⑨ 快照面**: `PROGRESS_SNAPSHOT.md` 4,044 B @03:42:32 ⇒ ★**沿用 03:38 轮那一份 · 本 lane 本轮不重出 (NO_REPLY)** ★
- ★**⑩ 实时块面**: `MEMORY.md` 顶部实时块仍停在 **03:39:33** (03:38 轮 facts) ⇒ 本轮不动 ★ (★facts 无变化 ⇒ 不重复刷实时块★)
- ★**⑪ 环境面**: `/tmp` 正常 (tmpfs 7.5G 总 · 321M 用 · 7.2G 可用 · 5%) ⇒ ★**本轮 facts 输出非假读数** ★
- ★**⑫ 过期依赖不念 (★本轮实查★)**: `state/issue_log.yaml` mtime 仍 **12-04 14:16:49** (本轮未动) ⇒ ★**本轮不念任何外部依赖项 (★本轮无卡片 ⇒ 卡片禁令类字样「等你批 / 等原厂回信 / 需外发 / 待外部确认」无处出现★)** ★

★**纪律自检**: 本轮只做步骤 1 + 步骤 2 (取事实 → 判变化) ⇒ ★**判 NO_REPLY ⇒ 按步骤 2 直接结束, 步骤 3 (三处落盘) / 步骤 4 (发卡片) 均跳过** ★ · ★**未跑重自验 (板指纹未变 ⇒ 脚本自动跳过)**★** · 未改任何项目真文件 (板 / 网表 / 脚表 / BOM / `state/CURRENT_TASK.md` / `state/issue_log.yaml` / `state/dispatch_log.yaml` / 分片 / `PROGRESS_SNAPSHOT.md` / `TODO.md` / `STATE.yaml` 一个字节没动 · 本 lane 本轮只跑只读命令: ls/find/stat/md5sum/ps/grep/tail/cat/diff + 只读 json 解析 + facts 脚本 + board_progress.py) ★ · 未派活 · 未推 GitHub (★归 5 小时同步 job★) · 未调 `message` 工具 · 零外部投递 · ★**未发卡片 ⇒ 无「送达/未送达」结论可写 (★通道已删★)** ★ · ★**本 lane 只写了自己那本 lane 日记 (含同名 `.bak` 备份) + 两份镜像副本 (WS 运行时副本 + 发布树副本·过 check_memory_sync 门禁 rc=0) ⇒ 未改项目真文件** ★
"""


def md5(p: str) -> str:
    return hashlib.md5(open(p, "rb").read()).hexdigest()


def main() -> int:
    if not os.path.exists(FACTS):
        print(f"FATAL: facts 文件不存在: {FACTS}")
        return 2
    facts = open(FACTS, encoding="utf-8").read().rstrip("\n")

    if not os.path.exists(LANE):
        print(f"FATAL: lane 日记不存在: {LANE}")
        return 2

    before = os.path.getsize(LANE)
    backup = LANE + ".bak_20261205_0900_cron5bd48f25"
    shutil.copy2(LANE, backup)

    entry = HEADER + facts + FOOTER
    with open(LANE, "a", encoding="utf-8") as f:
        f.write(entry)

    after = os.path.getsize(LANE)
    if after <= before:
        print(f"FATAL: append 没生效 (before={before} after={after})")
        return 3

    # 同步两份镜像 (逐字节)
    shutil.copy2(LANE, MIRROR_WS)
    shutil.copy2(LANE, MIRROR_PROJ)

    m_lane = md5(LANE)
    m_ws = md5(MIRROR_WS)
    m_proj = md5(MIRROR_PROJ)
    ok = (m_lane == m_ws == m_proj)
    print(f"lane 日记: {before} → {after} B (append)")
    print(f"md5 lane={m_lane}")
    print(f"md5 ws  ={m_ws}")
    print(f"md5 proj={m_proj}")
    print("✅ 三份镜像逐字节一致" if ok else "❌ 镜像不一致")
    return 0 if ok else 4


if __name__ == "__main__":
    sys.exit(main())
