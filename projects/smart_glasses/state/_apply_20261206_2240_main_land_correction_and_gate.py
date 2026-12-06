#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""★ 订正 + 新闸登记 落盘器 (★main 2026-12-06 22:4x·★) ★"""
import os
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LESSONS = os.path.join(HERE, "LESSONS.md")
DISPATCH = os.path.join(HERE, "dispatch_log.yaml")
CURRENT = os.path.join(HERE, "CURRENT_TASK.md")
ROUND = os.path.join(HERE, "ROUND_LOG_main_2026-12-06_2110_pair_ring_copper_gap.md")
RUN = "20261206_2240_main_diff_pair_gate"

CORRECTION = """

★★**【★追加式订正 · 2026-12-06 22:4x · main · ★把上一轮说过头的一句就地改掉·老字一字未删★】★★
★★**订正对象**: ★**「臂日志打的是 `间距=0.125` ⇒ ⇒ ★**路由器【知道】自己只留了 0.125 还是照布了, 没有一道闸拦它**」** ★★ ⇒ ★**这句是错的, 收回** ★
★★**为什么错 (★本机把 `_min_gap` 读穿了★)**: ★**`_min_gap()` 量的是【格心距】** (★它取两条网的 track 经过的格子集合, 找 8-邻域相邻的格子对, 距离 = 格距★) ⇒ ★**最小值 = 0.125×hypot(1,1) = 0.1768, 正交相邻 = 0.125** ⇒ ★**它不是铜-铜净距** ⇒ ★**铜宽 0.25mm 的线在 0.125 栅格上跨 2 格 ⇒ 中心距 0.364mm 的两条线其格子集合必然重叠/相邻 ⇒ ⇒ 「间距=0.125」只说明【两网用到了相邻格子】** ★ ★★ ⇒ ★**用同一口径量官方板: 也是 0.125** (★官方板真实铜净距 0.2500·臂 0.1140★) ⇒ ⇒ ★**⇒ 这个日志口径对「官方 0.25 / 臂 0.114」一视同仁 ⇒ ⇒ ⇒ ★★差分对间距至今【没有任何机器闸在管】★★** ★ ★★ ⇒ ★**所以真相是两条, 不能混成一条**: ★**(a) 臂的铜几何真的差了一倍 (0.1140 vs 0.2500, ★这是铜几何实测·成立★)** · ★**(b) 路由器日志里那个「间距=」测不出这件事 ⇒ ⇒ ⇒ 缺的正是【一道按铜几何判的闸】** ★ ★★ ⇒ ★**同口径的第二个订正**: ★**「臂 p 的日志间距没变 ⇒ ring 4 没生效」这个判读【不成立】** ⇒ ★**⇒ 臂 p 的判决必须看【终板铜净距】⇒ ⇒ 已建闸 `HW/check_diff_pair_copper_gap.py` 用它判** ★
★★**⇒ 已补建闸 (★main 2026-12-06 22:3x·★)★**: ★**`HW/check_diff_pair_copper_gap.py`** (★走 pcbnew API·★密集采样 0.02mm + 空间哈希 + **只比同层** ⇒ ★**真几何最小距离**★) ★★ **读数**: ★**官方板 0 红 (22 对·★它自己在 3 对 SRC 上恰好卡在 0.2000·判据带 1e-6 宽容·★) · 臂 trip020m 1 红 (`NET_USB_D_P_TYPEC|NET_USB_D_N_TYPEC` = 0.1000mm)** ★ ★★ **自测**: ★**rc=0 末行 `★ALL TESTS PASS` (★2 正向 + 2 反向 + 1 边界·★反向1: 判据抬到 0.30 ⇒ 官方板必须变红 (8 红)·反向2: 判据降到 0.10 ⇒ 臂 USB 对转绿·★证明闸不是恒绿也不是恒红★)** ★ ★★ **判决口径**: ★**臂 p 的验收线 = 「用本闸量臂 p 的终板 ⇒ USB 对铜净距 ≥ 0.20mm ⇒ 红项 = 0」** ★ ★★ ⇒ ★**⇒ 这道闸把「官方板是下限参照」变成了可执行的门** ★ ★
"""

DISPATCH_ITEM = """- agent: main
  at: 2026-12-06 22:4x
  brief: '★★[main 板那趟主线 · 订正 + 新建「差分对铜净距闸」· ISS-449] ★**① 订正上一轮说过头的一句**: ★**「路由器【知道】自己只留了 0.125 还是照布了, 没有一道闸拦它」⇒ 收回** ★★ (★本机把 `_min_gap()` 读穿: 它量的是【格心距代理量】(0.125 栅格上的 8-邻域相邻格) ⇒ ★**用同一口径量官方板也是 0.125** ⇒ ★**它对「官方 0.2500 / 臂 0.1140」一视同仁 ⇒ ⇒ ⇒ 差分对间距至今【没有任何机器闸在管】**) ★ ⇒ ★**真相分两条: (a) 臂的铜几何真的差了一倍 (实测·成立) · (b) 日志口径测不出这件事 ⇒ ⇒ 缺的正是【一道按铜几何判的闸】** ★ ★★ ★**② 同口径第二个订正**: ★**「臂 p 的日志间距没变 ⇒ ring 4 没生效」这个判读不成立** ⇒ ⇒ ★**臂 p 的判决必须看终板铜净距** ★ ★★ ★**③ 已补建闸 `HW/check_diff_pair_copper_gap.py`** (★pcbnew API · 密集采样 0.02mm + 空间哈希 + **只比同层** ⇒ 真几何最小距离·判据默认 0.20 带 1e-6 宽容★) ⇒ ★**读数: 官方板 0 红 (22 对) · 臂 trip020m 1 红 (`NET_USB_D_P_TYPEC|NET_USB_D_N_TYPEC` = 0.1000mm)** ★**自测 rc=0 末行 `★ALL TESTS PASS` (2 正向 + 2 反向 + 1 边界·反向1 判据抬到 0.30 ⇒ 官方板变红 8 对·反向2 判据降到 0.10 ⇒ 臂 USB 对转绿·★证明闸既不恒绿也不恒红★)** ★ ⇒ ★**⇒ 这道闸把「官方板是下限参照」变成可执行的门; 臂 p 的验收线 = 「本闸量臂 p 终板 ⇒ USB 对 ≥ 0.20mm 且红项 0」** ★ ★★ ★**④ 三臂仍在飞**: `trip020n` (优先名单再改序) PID 563649 · `trip020o` (`PCB_BUDGET_ESCALATE=1`) PID 563782 · `trip020p` (`PCB_PAIR_RING_MIN=4`) PID 566527 ⇒ ★**中途硬清单读数: n 15 通 / o 17 通 / p 18 通 (基线 h 9 · 臂 m 17)** ⇒ ★**终值预计 23:30~01:40** ★ ★★ ★**⑤ 订正已就地写进** `state/ROUND_LOG_main_2026-12-06_2110_pair_ring_copper_gap.md` + `state/LESSONS.md` L-94 + `state/CURRENT_TASK.md` + `state/issue_log.yaml` ISS-449 (★追加式·老字一字未删★) ★ ★★ ★**零写板 · 零落真源表 · 零外发 · 未替老板拍板 · 真板三证未动 (`611b869e…` / 4,940,213 B / 2026-11-06 07:07:17)** ★'
  brief_file: HW/check_diff_pair_copper_gap.py
  issue: ISS-449
  job: 'main webchat 会话 (★非 cron 队列·★main 自跑臂·★零撞车窗口: ISS-449 本就 fixing/owner=main★)'
  redispatch_zombie: false
  status_note: ★ISS-449 status/owner/verify_by 一律不动 (★本条只是追加式注记 + 台账记录·★) ★ 三臂在飞 trip020n / trip020o / trip020p (★沙盒·零写板★)
  task_name: main_iss449_diff_pair_gate_and_correction_20261206
"""

CURRENT_LINE = (
    "★★【本 job · main (webchat 会话) · 2026-12-06 22:4x · task_name main_iss449_diff_pair_gate_and_correction_20261206】★★ "
    "★**ISS-449 · 本轮两件实事: ① 订正我上一轮说过头的一句 ② 补建「差分对铜净距闸」** ★ "
    "★**① 【订正】** ★上一轮我写的「路由器【知道】自己只留了 0.125 还是照布了, 没有一道闸拦它」⇒ ★**收回** ★★ (★`_min_gap()` 量的是【格心距代理量】(0.125 栅格上的 8-邻域相邻格) ⇒ ★**同一口径量官方板也是 0.125** ⇒ ★**它测不出铜净距 ⇒ ⇒ ⇒ 差分对间距至今【没有任何机器闸在管】★) ⇒ ★**真相两条: (a) 臂的铜几何真的差了一倍 (0.1140 vs 0.2500·实测·成立) · (b) 日志口径测不出 ⇒ 缺的正是【按铜几何判的闸】** ★ ⇒ ★**同口径第二个订正: 「臂 p 日志间距没变 ⇒ ring 4 没生效」不成立 ⇒ 臂 p 必须看终板铜净距** ★ "
    "★**② 【新闸 `HW/check_diff_pair_copper_gap.py`】** ★pcbnew API · 密集采样 0.02mm + 空间哈希 + ★**只比同层**★ ⇒ 真几何最小距离 ⇒ ★**官方板 0 红 (22 对) · 臂 trip020m 1 红 (`NET_USB_D_P_TYPEC|NET_USB_D_N_TYPEC` = 0.1000mm)** · 自测 rc=0 末行 `★ALL TESTS PASS` (2 正向 + 2 反向 + 1 边界) ⇒ ★**⇒ 臂 p 的验收线 = 「本闸量终板 ⇒ USB 对 ≥ 0.20mm 且红项 0」** ★ "
    "★**③ 【三臂仍在飞】** ★`trip020n` 563649 · `trip020o` 563782 · `trip020p` 566527 ⇒ ★**中途硬清单读数 n 15 通 / o 17 通 / p 18 通 (基线 h 9 · 臂 m 17)** ⇒ ★**终值预计 23:30~01:40** ★ "
    "⇒ ★**落盘**: 订正已就地写进 `ROUND_LOG_main_2026-12-06_2110_pair_ring_copper_gap.md` + `LESSONS.md` L-94 + 本行 + `issue_log.yaml` (ISS-449 追加式) + `dispatch_log.yaml` (+1) ⇒ **零写板 · 零落真源表 · 零外发 · 未替老板拍板** ★"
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
    print(f"  ✅ {os.path.basename(path)}: +{len(new)-len(old)} 字符 · 老前缀逐字节不变")
    return True


def main():
    print("★ 订正 + 新闸登记 落盘 (★main 2026-12-06 22:4x·★)")
    changed = []
    if append_text(ROUND, "追加式订正 · 2026-12-06 22:4x", CORRECTION, RUN):
        changed.append("ROUND_LOG_2110 (+订正段)")
    if append_text(LESSONS, "追加式订正 · 2026-12-06 22:4x · main · ★把上一轮说过头的一句就地改掉", CORRECTION, RUN):
        changed.append("LESSONS.md (L-94 订正段)")
    old = open(DISPATCH, encoding="utf-8").read()
    if "main_iss449_diff_pair_gate_and_correction_20261206" in old:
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
        assert after[-1].get("task_name") == "main_iss449_diff_pair_gate_and_correction_20261206"
        print(f"  ✅ dispatch_log.yaml: {n_before} → {len(after)} 条 · yaml.safe_load 通过 · 老前缀逐字节不变")
        changed.append(f"dispatch_log.yaml ({n_before}→{len(after)})")
    if append_text(CURRENT, "main_iss449_diff_pair_gate_and_correction_20261206", CURRENT_LINE + "\n", RUN):
        changed.append("CURRENT_TASK.md (+1 行)")
    print(f"\n★落盘完成: {changed if changed else '无变化 (幂等)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
