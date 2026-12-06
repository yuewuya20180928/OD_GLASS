#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""★ 臂 n 终值 + 负收益教训 落盘器 (★main 2026-12-07 01:2x·★) ★"""
import os
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LESSONS = os.path.join(HERE, "LESSONS.md")
DISPATCH = os.path.join(HERE, "dispatch_log.yaml")
CURRENT = os.path.join(HERE, "CURRENT_TASK.md")
RUN = "20261207_0125_main_arm_n_verdict"

L95 = """

## ★L-95 · ★★【★优先级重排不能只按「谁还没通」⇒ 那是【负收益】: 几何上不可能的网提到最前 ⇒ 它占走廊 ⇒ 把本来能通的挤掉★】★★
★★**实测 (★2026-12-07 00:49~01:2x·main 本机读数·ISS-449·★)★**: ★**臂 `trip020n`** = 臂 m 的完整配方 (★顺序刀 + 几何刀★) + ★**「把臂 m 仍不通的 9 个硬清单网排到优先名单最前」** ★ ⇒ ★**结果全面差一档**: ★硬清单有铜 **27 → 25** (★相对基线 21·基线 +4·而臂 m 是 +6★) · ★unc 36 → 38 · 无铜净 33 → 40 · C4 甲口径「必须布通」27 → 24 行 · ★**只有 DRC 一项更好: 18 → 12**★ ⇒ ⇒ ★**⇒ 「把还没通的排最前」这个变量是负收益** ★
★★**机制 (★可解释★)**: ★**臂 m 仍不通的那 9 个 (★`DSI_D0_CK_N/P` `DSI_D0_D0_N` `CSI_D0_D3_N/P` `I2C_B_SCL` `LED_B` `LED_G` `CARRIER_BOARD_EN` `KEY_VOL_P`★) 在当前布局下【几何上就很难通】** ⇒ ★**把它们提到最前 ⇒ 它们照样通不了, 但它们【先占住了走廊】⇒ ⇒ 把原来能通的那几个 (臂 m 通·臂 n 不通: `BOOT_N` `CSI_D0_D1_N` `CSI_D0_D1_P` `KEY_VOL_M` `USB_CC1` 等) 挤掉了** ⇒ ⇒ ★**净损失 = 能通的被挤掉 − 挤不动的还是不通** ★
★★**⇒ 三条通则 ★**:
1. ★**★优先级排序的依据必须是【出脚敏感度】(★谁的地盘最容易被占·★谁先到谁得利★), 不是【谁还没通】(★那是【结果】不是【原因】★)** ⇒ ★**用结果去排序 ⇒ 负收益** ★
2. ★**★同一个问题换个轴看会得出相反结论 ⇒ 两轴都要报**: ★**臂 n 的 DRC 12 比臂 m 的 18 好 ( congested 少了), 但硬清单 25 比 27 差** ⇒ ★**⇒ 「哪个臂更好」这个问题必须【多轴并列】, 不能只挑一个轴宣布胜利** ⇒ ★**⇒ 臂 m 仍是晋级候选 (硬清单轴最好), 臂 n 的 DRC 轴更好 ⇒ ⇒ 下一臂要【两个都要】(臂 m 的顺序 + ring 4 ⇒ 正是臂 p)** ★
3. ★**★新闸 `HW/check_diff_pair_copper_gap.py` 实读**: ★**臂 n = 2 红 (USB 0.1000 + `CSI_D0_D2_P_SRC` 0.1750) · 臂 m = 1 红 (USB 0.1000) · 官方板 = 0 红** ⇒ ⇒ ★**臂 n 的 DRC 变好【不是】因为差分对间距变好 (USB 两臂都是 0.1000) ⇒ ⇒ 是别的拥挤减少了** ⇒ ⇒ ★**⇒ 差分对间距这一项【只由 ring 参数管】, 与排队无关** ★
★★**⇒ 与 L-91 / L-92 / L-93 / L-94 合看**: ★**L-91 = 先量清水平; L-92 = 死结拆成哪一头可动; L-93 = 别弄坏在跑的; L-94 = 判几何用铜净距; ★★L-95 = ★★排序按【原因】不按【结果】· 且要多轴并列下结论★★** ★ ★
"""

DISPATCH_ITEM = """- agent: main
  at: 2026-12-07 01:2x
  brief: '★★[main 板那趟主线 · 臂 n 终值 (负收益) + 臂 o/p 仍在飞 · ISS-449] ★**① 臂 `trip020n` 于 2026-12-07 00:49 收工 (★arm m 配方 + 「把臂 m 仍不通的 9 个硬清单网排到优先名单最前」★) ⇒ ★**终值: 硬清单有铜 25 (基线 h 21 / 臂 m 27) · unc 38 (44 / 36) · 无铜净 40 (41 / 33) · DRC 12 (23 / 18) · C4 甲口径「必须布通」24 行 (20 / 27) · 硬清单实测不通 11 个 (19 / 9)** ★ ⇒ ⇒ ★**⇒ 「把还没通的排最前」= 负收益: 几何上不可能的网提到最前 ⇒ 它占走廊 ⇒ 把本来能通的挤掉 (臂 m 通·臂 n 不通: `BOOT_N` `CSI_D0_D1_N` `CSI_D0_D1_P` `KEY_VOL_M` `USB_CC1` 等)** ★ ★★ ★**② 同轴并列看**: ★**臂 n 只有 DRC 一项比臂 m 好 (12 < 18), 其余全差** ⇒ ⇒ ★**⇒ 晋级仍是臂 m (硬清单轴最好); 而臂 n 的 DRC 轴更好 ⇒ ⇒ ★**⇒ 下一臂要两个都要 (臂 m 的顺序 + ring 4) ⇒ 正是臂 p** ★ ★★ ★**③ 新闸 `HW/check_diff_pair_copper_gap.py` 三方读数**: ★**臂 n 2 红 (USB 0.1000 + `CSI_D0_D2_P_SRC` 0.1750) · 臂 m 1 红 (USB 0.1000) · 官方板 0 红** ⇒ ⇒ ★**臂 n 的 DRC 变好【不是】因为差分对间距变好 ⇒ ⇒ 差分对间距这一项【只由 ring 参数管】, 与排队无关** ★ ⇒ ⇒ ★**臂 p (`PCB_PAIR_RING_MIN=4`) 是当前最有希望的那个: 中途硬清单 18 通 (三臂最好) + 它正是唯一动差分对间距的臂** ★ ★★ ★**④ 臂 o / 臂 p 仍在飞** (`trip020o` 20:46 起 · `trip020p` 21:13 起 · 途中硬清单 o 17 通 / p 18 通) ⇒ ★**终值预计 01:20~01:40** ★ ★★ ★**⑤ 铁律**: ★`state/LESSONS.md` **L-95** (★优先级重排不能只按「谁还没通」·要按【出脚敏感度】·且要多轴并列下结论★) ★ ★★ ★**⑥ 全文**: `state/ROUND_LOG_main_2026-12-07_0125_arm_n_verdict.md` ★ ★★ ★**零写板 · 零落真源表 · 零外发 · 未替老板拍板 · 真板三证未动 (`611b869e…` / 4,940,213 B / 2026-11-06 07:07:17)** ★'
  brief_file: state/ROUND_LOG_main_2026-12-07_0125_arm_n_verdict.md
  issue: ISS-449
  job: 'main webchat 会话 (★非 cron 队列·★main 自跑臂·★零撞车窗口: ISS-449 本就 fixing/owner=main★)'
  redispatch_zombie: false
  status_note: ★ISS-449 status/owner/verify_by 一律不动 (★本条只是追加式注记 + 台账记录·★) ★ 臂 trip020o / trip020p 仍在飞 (★沙盒·零写板★)
  task_name: main_iss449_arm_n_verdict_20261207
"""

CURRENT_LINE = (
    "★★【本 job · main (webchat 会话) · 2026-12-07 01:2x · task_name main_iss449_arm_n_verdict_20261207】★★ "
    "★**ISS-449 · 本轮: 臂 n 收工判决 (负收益) + 晋级判断** ★ "
    "★**① 【臂 n 终值 00:49】** ★臂 n = 臂 m 配方 + 「把臂 m 仍不通的 9 个排到优先名单最前」⇒ ★**硬清单有铜 25 (基线 h 21 / 臂 m 27) · unc 38 (44 / 36) · 无铜净 40 (41 / 33) · DRC 12 (23 / 18) · C4 甲口径必须布通 24 行 (20 / 27)** ⇒ ⇒ ★**⇒ 负收益: 几何上不可能的网提到最前 ⇒ 它占走廊 ⇒ 把本来能通的挤掉 (`BOOT_N` `CSI_D0_D1_N` `CSI_D0_D1_P` `KEY_VOL_M` `USB_CC1` 等)** ★ "
    "★**② 【晋级判断】** ★臂 n 只有 DRC 一项更好 (12 < 18) ⇒ ⇒ ★**晋级仍是臂 m (硬清单轴最好 27/29)**; ★**⇒ 下一臂要两个都要 (臂 m 的顺序 + ring 4) ⇒ 正是臂 p** ⇒ ★**臂 p 是当前最有希望的那个 (中途硬清单 18 通·三臂最好·且是唯一动差分对间距的臂)** ★ "
    "★**③ 【新闸三方读数】** ★`HW/check_diff_pair_copper_gap.py`: 臂 n 2 红 (USB 0.1000 + `CSI_D0_D2_P_SRC` 0.1750) · 臂 m 1 红 (USB 0.1000) · 官方板 0 红 ⇒ ⇒ ★**臂 n 的 DRC 变好不是差分对间距变好 ⇒ ⇒ 间距这项只由 ring 参数管, 与排队无关** ★ "
    "★**④ 【在飞】** ★臂 o (20:46 起·途中硬清单 17 通) · 臂 p (21:13 起·途中 18 通) ⇒ ★**终值预计 01:20~01:40** ⇒ ★**⇒ 收到后: 选晋级臂 (m 或 p) + 起下一臂攻 DSI 簇 (三臂三种配方都拿不下 ⇒ 几何/结构嫌疑坐实) + 给老板三档结论** ★ "
    "★**⑤ 【铁律】** ★`state/LESSONS.md` **L-95** (★优先级排序要按【出脚敏感度】不按【谁还没通】·且要多轴并列下结论★) ⇒ ★**落盘**: `ROUND_LOG_main_2026-12-07_0125_arm_n_verdict.md` + L-95 + `issue_log.yaml` (ISS-449 追加式) + `dispatch_log.yaml` (+1) + 本行 ⇒ **零写板 · 零落真源表 · 零外发 · 未替老板拍板** ★"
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
    print("★ 臂 n 终值 + L-95 落盘 (★main 2026-12-07 01:2x·★)")
    changed = []
    if append_text(LESSONS, "★L-95 ·", L95, RUN):
        changed.append("LESSONS.md (+L-95)")
    old = open(DISPATCH, encoding="utf-8").read()
    if "main_iss449_arm_n_verdict_20261207" in old:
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
        assert after[-1].get("task_name") == "main_iss449_arm_n_verdict_20261207"
        print(f"  ✅ dispatch_log.yaml: {n_before} → {len(after)} 条 · yaml.safe_load 通过 · 老前缀逐字节不变")
        changed.append(f"dispatch_log.yaml ({n_before}→{len(after)})")
    if append_text(CURRENT, "main_iss449_arm_n_verdict_20261207", CURRENT_LINE + "\n", RUN):
        changed.append("CURRENT_TASK.md (+1 行)")
    print(f"\n★落盘完成: {changed if changed else '无变化 (幂等)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
