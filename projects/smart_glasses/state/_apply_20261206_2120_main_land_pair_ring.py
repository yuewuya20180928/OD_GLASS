#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""★ ISS-449 · 差分对走廊「格距≠铜净距」根因 落盘器 (★main 2026-12-06 21:2x·★) ★"""
import os
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LESSONS = os.path.join(HERE, "LESSONS.md")
DISPATCH = os.path.join(HERE, "dispatch_log.yaml")
CURRENT = os.path.join(HERE, "CURRENT_TASK.md")
RUN = "20261206_2120_main_pair_ring"

L94 = """

## ★L-94 · ★★【★格距 ≠ 铜净距: 差分对走廊用【格数】判合法 ⇒ 在 0.125 栅格上比 DRC 判据松了整整一格★】★★
★★**实测 (★2026-12-06 21:0x·main 本机逐段量几何·臂 trip020m 的 18 条 DRC 违规·★)★**:
- ★**官方板**: ★所有差分对的铜-铜净距 = **0.2500mm** (★`NET_USB_D_P_TYPEC`↔`NET_USB_D_N_TYPEC` 与 `CSI_D0_CK_P`↔`_N` 都精确 0.25★) ★
- ★**臂 trip020h/m**: ★USB 两腿最近铜-铜净距 = **0.1140mm** ⇒ ★臂日志自己就打的是 `[PAIR] … 间距=0.125` ⇒ ★**路由器【知道】自己只留了 0.125 还是照布了** ★
- ★**链与 clrfix 都不是元凶**: ★raw 路由输出 / chain s1_straight / s2_combo / final_chain / clrfix 终板 ⇒ ★**五个阶段的净距全是 0.1140** ⇒ ★**问题在路由期就在, 不是后处理改坏的** ★
★★**根因 (★代码级·★`state/gen_pcb_routing.py`★)**: ★差分对走廊的 `ring` 是【**格数**】(★栅格 0.125mm★) ⇒ ★`ring 2` = 格距 0.25mm ⇒ ★但铜-铜净距 = 0.25 − 0.125(半宽) − 0.125(半宽) = **0.0mm** ⇒ ★而 A* 的判据比的是【格距】(★0.25 ≥ CLEAR 0.2 ✔★) ⇒ ★**比 DRC 判的【铜净距】松了整整一格** ⇒ ⇒ **布线期就放行了 DRC 会红的几何** ⇒ ★代码注释写的「2 格 = 0.50mm」与实际换算【对不上】(★2 格 = 0.25mm★) ★
★★**⇒ 三条通则 ★**:
1. ★**★「格距 ≥ 判据」不等于「铜净距 ≥ 判据」⇒ ★凡是【用格距做几何合法性判断】的地方, 都必须换算成铜净距再判** ⇒ ★**差分对走廊的最小 ring 应当由 `(w_P/2 + w_N/2 + CLEAR + 余量) / 栅格` 算出来, 而不是写死格数** ★
2. ★**★判「A 与 B 是不是同一工艺」要找【规范量】, 不是【风格量】**: ★**段数 = 风格 (切法) · 差分对净距 = 规范** ⇒ ★**臂与官方板的真正差异就在后者 (0.114 vs 0.250)** ⇒ ★**⇒ 这才是 L-91 那条「别拿有差异但不区分质量的量去判」的正面例证** ★
3. ★**★路由器自己打出来的 `间距=` 就是判决书**: ★**臂日志里 `间距=0.125` 明摆着低于 DRC 判据 0.2, 却没人拦 ⇒ ★⇒ 凡是日志里出现【低于判据的读数】, 都必须当缺陷处理, 不能当「读数」放过** ★
★★**⇒ 配套修法 (★已落地·★env 门控·★默认逐位不变★)**: ★`state/gen_pcb_routing.py` 新增 `PCB_PAIR_RING_MIN` (★默认 2 ⇒ profiles 仍是 (2,4,6,8) ⇒ 既有臂逐位可复现★) ⇒ ★臂 `trip020p` 设 **4** ⇒ ★格距 0.5mm ⇒ 铜净距 0.25mm ⇒ **与官方板逐位一致** ⇒ ★那 8 条 USB DRC 违规应当消失 ★
★★**⇒ 与 L-91 / L-92 / L-93 合看**: ★**L-91 = 先量清水平再定目标; L-92 = 死结拆成「哪一头可以动」; L-93 = 别弄坏在跑的东西; ★★L-94 = ★★判几何要用【铜净距】, 判工艺要用【规范量】★★** ★ ★
"""

DISPATCH_ITEM = """- agent: main
  at: 2026-12-06 21:2x
  brief: '★★[main 板那趟主线 · 差分对走廊「格距≠铜净距」根因 + 臂 p · ISS-449] ★**① 本机逐段量几何 (★官方板 vs 臂 trip020m·★5 个阶段全量★): 官方板所有差分对铜-铜净距 = **0.2500mm** (USB 与 CSI_D0_CK 都精确 0.25) ⇒ 臂 = **0.1140mm** ⇒ ★臂日志自己打的就是 `[PAIR] … 间距=0.125` ⇒ 路由器【知道】只留了 0.125 还是照布了** ★★ ★**② 链与 clrfix 都不是元凶**: raw / chain s1_straight / s2_combo / final_chain / clrfix 终板 ⇒ **五个阶段净距全是 0.1140** ⇒ 问题在路由期就在 ★★ ★**③ 根因 (代码级)**: 差分对走廊 `ring` 是【格数】(栅格 0.125mm) ⇒ `ring 2` = 格距 0.25mm ⇒ 但铜净距 = 0.25-0.125-0.125 = 0.0 ⇒ 而 A* 判的是【格距】(0.25 ≥ CLEAR 0.2 ✔) ⇒ **比 DRC 判的铜净距松了整整一格** ⇒ 代码注释「2 格 = 0.50mm」与实际换算对不上 (2 格 = 0.25mm) ⇒ ⇒ ★**臂 m 的 18 条 DRC 里那 8 条 USB 差分对自撞 (0.1000/0.1140/0.1250mm) 就是这么来的** ★ ★★ ★**④ 修法已落地 (env 门控·默认逐位不变)**: `state/gen_pcb_routing.py` 新增 `PCB_PAIR_RING_MIN` (默认 2 ⇒ profiles 仍 (2,4,6,8) ⇒ 既有臂逐位可复现) ⇒ ★**臂 `trip020p` = 臂 m 配方 + `PCB_PAIR_RING_MIN=4` ⇒ 格距 0.5mm ⇒ 铜净距 0.25mm ⇒ 与官方板逐位一致 ⇒ 那 8 条 USB DRC 违规应当消失** PID 566527 ⇒ ★**另两臂在飞: `trip020n` (优先名单再改序) PID 563649 · `trip020o` (`PCB_BUDGET_ESCALATE=1`) PID 563782** ⇒ ★**三臂各用自己的独立脚本副本 (L-93 新规矩)** ★ ★★ ★**⑤ 铁律**: `state/LESSONS.md` **L-94** (★格距 ≠ 铜净距 / 判工艺要用规范量而不是风格量 / 日志里低于判据的读数必须当缺陷处理★) ★ ★★ ★**⑥ 全文**: `state/ROUND_LOG_main_2026-12-06_2110_pair_ring_copper_gap.md` ★ ★★ ★**零写板 · 零落真源表 · 零外发 · 未替老板拍板 · 真板三证未动 (`611b869e…` / 4,940,213 B / 2026-11-06 07:07:17)** ★'
  brief_file: state/ROUND_LOG_main_2026-12-06_2110_pair_ring_copper_gap.md
  issue: ISS-449
  job: 'main webchat 会话 (★非 cron 队列·★main 自跑臂·★零撞车窗口: ISS-449 本就 fixing/owner=main★)'
  redispatch_zombie: false
  status_note: ★ISS-449 status/owner/verify_by 一律不动 (★本条只是追加式注记 + 台账记录·★) ★ 三臂在飞 trip020n / trip020o / trip020p (★沙盒·零写板★)
  task_name: main_iss449_pair_ring_copper_gap_20261206
"""

CURRENT_LINE = (
    "★★【本 job · main (webchat 会话) · 2026-12-06 21:2x · task_name main_iss449_pair_ring_copper_gap_20261206】★★ "
    "★**ISS-449 · 本轮一件实事: 差分对 DRC 的根因锁死了** ★ "
    "★**① 【实测】** ★官方板所有差分对铜-铜净距 = **0.2500mm** (USB 与 CSI_D0_CK 都精确 0.25) ⇒ 臂 trip020h/m = **0.1140mm** ⇒ ★**臂日志自己打的就是 `间距=0.125`** ⇒ ★**链与 clrfix 都不是元凶 (raw/s1/s2/final/clrfix 五个阶段净距全是 0.1140)** ★ "
    "★**② 【根因·代码级】** ★差分对走廊 `ring` 是【**格数**】(栅格 0.125mm) ⇒ `ring 2` = 格距 0.25mm ⇒ ★**但铜净距 = 0.25−0.125−0.125 = 0.0** ⇒ 而 A* 判的是【格距】(0.25 ≥ CLEAR 0.2 ✔) ⇒ ★**比 DRC 判的铜净距松了整整一格** ⇒ 代码注释「2 格 = 0.50mm」与实际换算对不上 ⇒ ⇒ ★**臂 m 那 18 条 DRC 里 8 条 USB 差分对自撞 (0.1000/0.1140/0.1250mm) 就是这么来的** ★ "
    "★**③ 【修法·env 门控·默认逐位不变】** ★`state/gen_pcb_routing.py` 新增 `PCB_PAIR_RING_MIN` (默认 2 ⇒ profiles 仍 (2,4,6,8)) ⇒ ★**臂 `trip020p` = 臂 m 配方 + `PCB_PAIR_RING_MIN=4` ⇒ 格距 0.5mm ⇒ 铜净距 0.25mm ⇒ 与官方板逐位一致** PID 566527 ⇒ ★**另两臂在飞: `trip020n` (优先名单再改序) 563649 · `trip020o` (`PCB_BUDGET_ESCALATE=1`) 563782** ⇒ ★**三臂各用独立脚本副本 (L-93 新规矩)** ★ "
    "★**④ 【下一轮盯】** ★① 三臂终值 (n/o/p 各自单变量 ⇒ 与臂 m 对拍) ② n 若赢 ⇒ 硬清单再上台阶; p 若赢 ⇒ DRC 18 → 应当大降 ③ o 打 `I2C_B_SCL` 那一簇预算型 ④ 离「unc 0」仍差 36 条 ⇒ 闸要超越官方板 9 条以上 ⇒ 最终可能要老板裁闸或裁甲口径 (main 不代拍) ★ "
    "⇒ ★**落盘**: `state/ROUND_LOG_main_2026-12-06_2110_pair_ring_copper_gap.md` + `state/LESSONS.md` L-94 + `state/issue_log.yaml` (ISS-449 追加式注记·走 `state/issue_edit.py`) + "
    "`state/dispatch_log.yaml` (+1) + `state/CURRENT_TASK.md` (+1 行) + 路由器新增 env 门控 (★默认逐位不变★) ⇒ **零写板 · 零落真源表 · 零外发 · 未替老板拍板** ★"
)


def append_text(path, marker, text, backup_tag):
    old = open(path, encoding="utf-8").read()
    if marker in old:
        print(f"  ⏭ {os.path.basename(path)}: 已含 {marker} ⇒ 幂等跳过")
        return False
    bak = f"{path}.bak_{backup_tag}"
    shutil.copy2(path, bak)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(text)
    new = open(path, encoding="utf-8").read()
    assert new.startswith(old), f"★{os.path.basename(path)}: 老前缀被改动 ⇒ 中止★"
    assert len(new) > len(old), f"★{os.path.basename(path)}: 没追加进去 ⇒ 中止★"
    print(f"  ✅ {os.path.basename(path)}: +{len(new)-len(old)} 字符 · 老前缀逐字节不变 · 备份 {os.path.basename(bak)}")
    return True


def main():
    print("★ ISS-449 · 差分对走廊根因 落盘 (★main 2026-12-06 21:2x·★)")
    changed = []
    if append_text(LESSONS, "★L-94 ·", L94, RUN):
        changed.append("LESSONS.md (+L-94)")
    old = open(DISPATCH, encoding="utf-8").read()
    if "main_iss449_pair_ring_copper_gap_20261206" in old:
        print("  ⏭ dispatch_log.yaml: 已含本条 ⇒ 幂等跳过")
    else:
        before = yaml.safe_load(old)
        n_before = len(before)
        bak = f"{DISPATCH}.bak_{RUN}"
        shutil.copy2(DISPATCH, bak)
        with open(DISPATCH, "a", encoding="utf-8") as fh:
            fh.write(DISPATCH_ITEM)
        new = open(DISPATCH, encoding="utf-8").read()
        assert new.startswith(old), "★dispatch_log: 老前缀被改动 ⇒ 中止★"
        try:
            after = yaml.safe_load(new)
        except Exception as e:
            shutil.copy2(bak, DISPATCH)
            print(f"  ★★dispatch_log 追加后 YAML 解析失败 ({type(e).__name__}) ⇒ ★已从备份回滚★")
            raise SystemExit(1)
        assert len(after) == n_before + 1, f"★dispatch_log: 条数 {n_before} → {len(after)} ≠ +1 ⇒ 中止★"
        assert after[-1].get("task_name") == "main_iss449_pair_ring_copper_gap_20261206"
        print(f"  ✅ dispatch_log.yaml: {n_before} → {len(after)} 条 · yaml.safe_load 通过 · 老前缀逐字节不变")
        changed.append(f"dispatch_log.yaml ({n_before}→{len(after)})")
    if append_text(CURRENT, "main_iss449_pair_ring_copper_gap_20261206", CURRENT_LINE + "\n", RUN):
        changed.append("CURRENT_TASK.md (+1 行)")
    print(f"\n★落盘完成: {changed if changed else '无变化 (幂等)'}")
    print("★零写板 · 零落真源表 · 零外发 · 未替老板拍板")
    return 0


if __name__ == "__main__":
    sys.exit(main())
