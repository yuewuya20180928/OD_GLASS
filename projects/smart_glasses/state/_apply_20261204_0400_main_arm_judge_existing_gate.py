#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★【2026-12-04 04:0x · main (boss webchat lane) · 第 0.5 步任务书【判据载体改为既有闸】★★

★**本轮查实 (★全部本机实读·★)★** ★
  ★**`HW/check_sandbox_preflight_route_feasibility.py` (★ISS-447 新闸·★已由 main 签收 32/32·★)就是第 0.5 步的验收器** ★
  - ★**T1** = 21 条「必须布通」逐条点名, 一条都不许未连网 ⇒ ★**= J1** ★
  - ★**T5** = DRC 违规数 (与 0 比对) ⇒ ★**= J2** ★
  - ★**T3** (差分对单边零铜对数 = 0) + ★**T4** (零铜网数) + ★**T6** (未连网 ⊆ C4 遗留清单) + ★**T10** (退铜名单为空) + ★**T11** (差分死腿名单为空) ⇒ ★**= J3** (★「不许靠砍铜换分数」的全套守卫★) ★
  - ★**T7** = 零写板 / 零落表自证 (★板三证 + 三张真源表 md5 前后逐字相同★) ⇒ ★**= J4** ★
  - ★**T2** = 12 条「先试布」逐条点名 (★只报不判红·★) · ★**T9** = fail-closed (★输入读不到 ⇒ 判红并明说【是输入问题不是判据问题】★) ⇒ ★**白送** ★
  - ★**C4 真源现读 (★`c4_bucket_table_45.json` 的 `c4_disposition` 字段·★不写死·★) ⇒ 对任何臂板都适用** ★
  - ★**CLI**: ★**`--board <臂板> --drc <fresh DRC json> --route-log <布线器日志> [--compare-board <基线臂板> --compare-drc <基线 DRC>]`** ★
  - ★**实测**: ★**裸跑 rc=1 ⇒ 现状红 (★「这版臂板达不到 C4 判据」·★不是闸坏了★) ⇒ 现在不能挂链 (★挂上链上多一道红★) 也不能进人工签核台账 (★台账规矩: 现状红不签·★)** ★

★**⇒ 因此任务书要改两处 (★追加式·★)★** ★
  ① ★**§3 判决口径表: J1~J4 改成【既有闸的 T 编号 + 一一对应】+ 给出确切命令行 ⇒ ★**⇒ 执行方不许另建一套标准** ★
  ② ★**§4 交卷清单第 5 件: 从「自建闸 (本臂专用)」改成「用既有闸的判决输出」★ ★
  ③ ★**并登记「挂链前置条件」: 臂把现状红转绿后, main 才挂它 ⇒ 挂之前必须先给它加【挂链状态由登记册判定】的分支 (★照 `check_onepass_boardside_universe_delta.py` 的 T6 范式·★) ⇒ ★**否则挂上去它自己红 (★这坑我已经踩过一次: 上轮挂 2 道当场撤回·★)** ★

★**★顺带清掉「真缺口 1 道」的前置条件 ★**: ★**`HW/check_onepass_gate_hook_coverage.py` 与 `HW/check_onepass_hw_gate_responsibility.py` 现在都红, 点名的「真缺口 1 道」就是这道闸 ⇒ ⇒ 它在臂跑绿之后可被 main 正式挂链 ⇒ ⇒ 那条红届时自动闭合 ⇒ ⇒ 本轮只登记路径, 不动它 (★它现在 rc=1 是诚实的现状红★)** ★

★**纪律**: 追加式 · 备份带秒+pid · 原子写 · 写后回读自证 · 零写板 · 零落表 · 零改闸判据 · 零挂链 · 零外发
"""

import hashlib
import io
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
WS = os.path.abspath(os.path.join(PROJ, "..", ".."))
BRIEF_PATH = os.path.join(PROJ, "state", "BOARD_TRIP_SANDBOX_ARM_BRIEF_2026-12-04.md")
RLOG_PATH = os.path.join(PROJ, "state", "ROUND_LOG_main_2026-12-04_0300_trip_21of21_risk.md")
MEM_PATH = os.path.join(WS, "memory", "2026-12-04.md")
BOARD = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
TS = time.strftime("%Y%m%d_%H%M%S")
PID = os.getpid()


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def atomic_write(path, text):
    assert len(path) < 200 and "\n" not in path, "★路径形状不对 (★疑似把内容当路径传★): %r" % path[:120]
    d = os.path.dirname(path)
    tmp = os.path.join(d, ".tmp_%s_%d_%s" % (os.path.basename(path), PID, TS))
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


BRIEF_SECTION = """
---

## ★★7 · ★★【★2026-12-04 04:0x · main 补正: 判据载体 = 【既有闸】, 不许另建标准 (★)★★】★★

★**★本轮查实: `HW/check_sandbox_preflight_route_feasibility.py` (★ISS-447 新闸·★已由 main 独立复核签收 32/32·★) 就是本臂的验收器 ★★** ⇒ ★**⇒ 不许自建闸·不许自选标准·直接用它判** ★

| ★**本臂判据** ★ | ★**对应既有闸的 T 编号** ★ | ★**内容** ★ |
|---|---|---|
| ★**J1** ★ | ★**T1** ★ | ★**21 条「必须布通」逐条点名 ⇒ 一条都不许未连网** ★ |
| ★**J2** ★ | ★**T5** ★ | ★**DRC 违规数 (与 0 比对)** ★ |
| ★**J3** ★ | ★**T3 + T4 + T6 + T10 + T11** ★ | ★**差分对单边零铜对数 = 0 · 零铜网数 · 未连网 ⊆ C4 遗留清单 (清单外 = 判红) · 退铜名单为空 · 差分死腿名单为空 ⇒ ★★「不许靠砍铜换分数」的全套守卫★★** ★ |
| ★**J4** ★ | ★**T7** ★ | ★**零写板 / 零落表自证 (★板三证 + 三张真源表 md5 前后逐字相同★)** ★ |
| ★**(白送)** ★ | ★**T2 / T9** ★ | ★**T2 = 12 条「先试布」逐条点名 (只报不判红) · T9 = fail-closed (★输入读不到 ⇒ 判红 + 明说【是输入问题不是判据问题】·★)** ★ |

★**★确切命令行 (★照它自己的 CLI·★)★** ★
```
python3 HW/check_sandbox_preflight_route_feasibility.py \\
    --board    <本臂终板 .kicad_pcb> \\
    --drc      <本臂 fresh DRC json> \\
    --route-log <本臂布线器日志> \\
    --compare-board <基线臂板> \\
    --compare-drc   <基线臂板 fresh DRC json> \\
    --json
```
★**基线臂板 = ISS-447 两臂** (★`tmp/iss447/chain/final_chain.kicad_pcb` = 修正臂 · `tmp/iss447/ctrl_chain/final_chain.kicad_pcb` = 对照臂·★) ⇒ ★**用途 = 对比「不退化」** ★
★**★它现读 C4 真源 (★`c4_bucket_table_45.json` 的 `c4_disposition` 字段·★不写死·★) ⇒ 对任何臂板都适用 ⇒ ★**不许在臂里另抄一份 C4 清单** ★

★**★★交卷第 5 件改成 (★)★**: ★**不是「自建闸」, 而是「交既有闸的判决输出 (★`--json` 全量·★)」+ ★**若既有闸有覆盖不到的口径, 另附读数表说明 (★但不许改动既有闸的判据★)** ★

★**★★挂链前置条件 (★登记·★)★**: ★**这道闸现在裸跑 rc=1 (★现状红: 「这版臂板达不到 C4 判据」·★不是闸坏了★) ⇒ ⇒ 现在既不能挂链 (★挂上去链上多一道红★) 也不能进人工签核台账 (★台账规矩: 现状红不签·★)** ⇒ ★**⇒ 等本臂把它跑绿之后, main 才正式挂它 ⇒ ★★而挂之前必须先给它加【挂链状态由登记册判定】的分支 (★照 `HW/check_onepass_boardside_universe_delta.py` 的 T6 范式: 登记册写「待 main 挂链」⇒ 期望链上命中 0 次; 写「已挂链」⇒ 期望 ≥1 次; 未登记 ⇒ fail-closed★)★★** ⇒ ★**★否则挂上去它自己红 (★这坑 main 上轮踩过: 挂 2 道当场撤回·★)★★ ★
★**★顺带: 「真缺口 1 道」的前置条件就是这个 ★**: ★**`HW/check_onepass_gate_hook_coverage.py` 与 `HW/check_onepass_hw_gate_responsibility.py` 现在都红, 点名的「真缺口 1 道」就是这道闸 ⇒ ⇒ 本臂把它跑绿 + main 加好挂链分支 + 正式挂上 ⇒ ⇒ 那条红届时自动闭合 ⇒ ⇒ 本轮只登记路径, 不动它 (★它现在 rc=1 是诚实的现状红·★)** ★
"""

RLOG_ADD = """
★**★补记 (★04:0x 判据载体改为既有闸·★)★**: ★**查实 `HW/check_sandbox_preflight_route_feasibility.py` (★ISS-447 新闸·★已签收 32/32·★) 就是第 0.5 步的验收器**: ★**T1 = J1 (21 条必须布通逐条点名·一条都不许未连网) · T5 = J2 (DRC) · T3+T4+T6+T10+T11 = J3 (★差分单边零铜 / 零铜网数 / 未连网 ⊆ C4 遗留 / 退铜名单 / 差分死腿 ⇒ 「不许靠砍铜换分数」全套守卫★) · T7 = J4 (零写板零落表自证) · T2/T9 白送 (先试布逐条点名 / fail-closed)** ★ ⇒ ★**C4 真源现读 (`c4_bucket_table_45.json`·不写死) ⇒ 对任何臂板都适用** ★ ⇒ ★**CLI**: `--board --drc --route-log --compare-board --compare-drc --json` (★基线臂板 = ISS-447 两臂·★) ★ ⇒ ★**⇒ 任务书 §7 已改: 判据载体 = 既有闸, 不许自建闸/不许自选标准/不许在臂里另抄 C4 清单** ★
★**★并登记「真缺口 1 道」的闭合路径 ★**: ★**`HW/check_onepass_gate_hook_coverage.py` 与 `HW/check_onepass_hw_gate_responsibility.py` 现在都红, 点名的「真缺口 1 道」就是这道闸 ⇒ 它现在裸跑 rc=1 是【现状红】(★不是闸坏了·★) ⇒ ⇒ 现在不挂 (★挂上链上多一道红★) 也不签 (★台账规矩: 现状红不签·★) ⇒ ⇒ ★**闭合路径: 本臂跑绿 → main 加【挂链状态由登记册判定】分支 (★照 universe_delta 的 T6 范式·★) → 正式挂上 → 那条红自动闭合** ★ (★上轮挂 2 道当场撤回的坑: 挂之前没加这个分支★) ★
"""

MEM_ADD = """
- **第 0.5 步判据载体 = 既有闸 (04:0x)**: `HW/check_sandbox_preflight_route_feasibility.py` (ISS-447 新闸, 已签收 32/32) **就是那一臂的验收器** ⇒ T1=J1 (21 条必须布通逐条点名) · T5=J2 (DRC) · T3+T4+T6+T10+T11=J3 (差分单边零铜 / 零铜网数 / 未连网 ⊆ C4 遗留 / 退铜名单 / 差分死腿 ⇒ 「不许靠砍铜换分数」全套守卫) · T7=J4 (零写板零落表自证) · T2/T9 白送; **C4 真源现读** (`c4_bucket_table_45.json`·不写死) ⇒ 对任何臂板都适用; CLI = `--board --drc --route-log --compare-board --compare-drc --json` (基线臂板 = ISS-447 两臂) ⇒ **任务书 §7 已改: 不许自建闸/不许自选标准/不许在臂里另抄 C4 清单**。
- **「真缺口 1 道」的闭合路径**: `HW/check_onepass_gate_hook_coverage.py` 与 `HW/check_onepass_hw_gate_responsibility.py` 现在都红, 点名的「真缺口 1 道」就是这道闸 ⇒ 它现在裸跑 rc=1 是**现状红** (不是闸坏了) ⇒ 现在不挂 (挂上链上多一道红) 也不签 (台账规矩: 现状红不签) ⇒ **闭合路径 = 本臂跑绿 → main 加【挂链状态由登记册判定】分支 (照 universe_delta 的 T6 范式) → 正式挂上 → 那条红自动闭合** (上轮挂 2 道当场撤回的坑: 挂之前没加这个分支)。
"""


def main():
    before = (md5(BOARD), os.path.getsize(BOARD))

    bt = open(BRIEF_PATH, encoding="utf-8").read()
    if "## ★★7 · ★★【★2026-12-04 04:0x" not in bt:
        shutil.copy2(BRIEF_PATH, "%s.bak_%s_%d_main_add_s7" % (BRIEF_PATH, TS, PID))
        atomic_write(BRIEF_PATH, bt + BRIEF_SECTION)
        assert open(BRIEF_PATH, encoding="utf-8").read().startswith(bt[:200]), "任务书前缀自证失败"
    print("任务书: %s · %d B" % ("§7 已追加" if "## ★★7 · ★★【★2026-12-04 04:0x" in open(BRIEF_PATH, encoding='utf-8').read() else "跳过", os.path.getsize(BRIEF_PATH)))

    rt = open(RLOG_PATH, encoding="utf-8").read()
    if "★补记 (★04:0x 判据载体改为既有闸" not in rt:
        shutil.copy2(RLOG_PATH, "%s.bak_%s_%d_main_add_judge" % (RLOG_PATH, TS, PID))
        atomic_write(RLOG_PATH, rt + RLOG_ADD)
        assert open(RLOG_PATH, encoding="utf-8").read().startswith(rt[:200]), "round log 前缀自证失败"
    print("ROUND_LOG: %s · %d B" % ("补记已追加" if "★补记 (★04:0x 判据载体改为既有闸" in open(RLOG_PATH, encoding='utf-8').read() else "跳过", os.path.getsize(RLOG_PATH)))

    mt = open(MEM_PATH, encoding="utf-8").read() if os.path.exists(MEM_PATH) else ""
    if "第 0.5 步判据载体 = 既有闸 (04:0x)" not in mt:
        atomic_write(MEM_PATH, mt + MEM_ADD)
        assert open(MEM_PATH, encoding="utf-8").read().startswith(mt[:200]), "memory 前缀自证失败"
    print("memory: %s" % ("已追加" if "第 0.5 步判据载体 = 既有闸 (04:0x)" in open(MEM_PATH, encoding='utf-8').read() else "跳过"))

    after = (md5(BOARD), os.path.getsize(BOARD))
    if after != before:
        print("FATAL: 板三证变了 %s -> %s" % (before, after), file=sys.stderr)
        return 2
    print("板三证跑前跑后逐字一致: md5=%s size=%d" % after)
    return 0


if __name__ == "__main__":
    sys.exit(main())
