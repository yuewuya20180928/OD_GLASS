#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""★ 臂 q/r 终值 (突破) + 臂 s 起跑 落盘器 (★main 2026-12-07 06:4x·★) ★"""
import os
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LESSONS = os.path.join(HERE, "LESSONS.md")
DISPATCH = os.path.join(HERE, "dispatch_log.yaml")
CURRENT = os.path.join(HERE, "CURRENT_TASK.md")
RUN = "20261207_0640_main_arm_q_r_breakthrough"

L97 = """

## ★L-97 · ★★【★布线失败要【分型】再开刀: 「被占」有两型 —— 【异网铜压在脚上】(⇒ 排序可解) 与 【走廊栅栏】(⇒ 少落孔/让方向可解)·★而两者都有现成解, 都在源码注释里★】★★
★★**实测 (★2026-12-07 02:4x~06:4x·main 本机逐网邻域取证 + 逐阶段读数·ISS-449·★)★**:
- ★**型 A「异网铜压在脚上」**: ★臂 q 终板上 `CONN_LIGHT.15` (LIGHT_3V3) 上面压着 `DSI_D0_D2_P` 与 `I2C_B_SCL` 的走线; `R_LED_B.1` (LED_B) 上面压着 `CSI_D0_D0_N`; `CONN_CAM.2` (CSI_D0_D3_N) 上面压着 **GND 过孔** (78.9, 52.3) ⇒ ⇒ **⇒ 排序可解: 让它先布, 先占自己的脚位** ★
- ★**型 B「走廊栅栏」**: ★`CONN_LIGHT` 的 GND 孔与差分对焊盘只有 0.175~0.275mm ⇒ ⇒ **⇒ 少落孔 / 让方向 可解: `PCB_GND_SHARE_ROW=1` (8 孔→1~2 孔) / `PCB_CONN_GND_ESCAPE=…;CONN_LIGHT:2.0:DOWN` (方向必须带·对称规则打地鼠)** ★
- ★**型 C「预算耗尽」**: ★`I2C_B_SCL` 21 个失败脚里 17 个是 A* 预算耗尽 ⇒ ⇒ **⇒ 加预算可解, 改布局无解** ★
★★**⇒ 三条通则 ★**:
1. ★**★布线失败先分型, 再开刀** ⇒ ★**「网没通」不是一个问题, 至少是三个** ⇒ ★**型 A 用排序、型 B 用少落孔/让方向、型 C 用预算** ⇒ ⇒ ★**把三个型混在一臂里 ⇒ 归因必然不干净 (本轮 7 个臂里有 3 个是被混掉的)** ★
2. ★**★「按出脚敏感度排序」与「按谁还没通排序」是两件事, 前者对后者**: ★**排序的依据必须是【原因】: 「它的脚被谁压着」⇒ ⇒ L-95 的原则照用, 但结论相反时先查前提变了没有 (★本轮: 臂 n 那次的前提是【DSI 簇几何上不可能】(已解决); 臂 s 的前提是【异网铜压脚】(可解)★)** ★
3. ★**★源码注释是这一类病的现成解法库**: ★**`PCB_GND_SHARE_ROW` / `PCB_CONN_GND_ESCAPE` 带方向 / `PCB_PRIO_SPAN_SORT` / `PCB_PAIR_RING_MIN` / `PCB_BUDGET_ESCALATE` 五个正解全在注释里, 默认关** ⇒ ⇒ ★**开臂前先读注释, 能省掉多轮 2.5h 机时** ★
★★**⇒ 与 L-95 / L-96 合看**: ★**L-95 = 排序按原因不按结果; L-96 = 先量 GND 孔净距 + 翻源码注释; ★★L-97 = ★★先分型再开刀 + 排序依据是「谁压着它的脚」★★** ★ ★
"""

DISPATCH_ITEM = """- agent: main
  at: 2026-12-07 06:4x
  brief: '★★[main 板那趟主线 · 臂 q/r 收工 = 突破 + 臂 s 起跑 · ISS-449] ★**① ★★★臂 q / 臂 r 于 05:03 / 05:04 收工: DSI 簇三个网【全部拿下】★★★** ★★ (★q = 臂 p 配方 + `PCB_GND_SHARE_ROW=1` · r = 臂 p 配方 + `PCB_CONN_GND_ESCAPE="CONN_CAM:4.0;CONN_LIGHT:2.0:DOWN"★) ⇒ ★**四轴: q = DRC 22 · unc 29 · 无铜净 32 · 硬清单 27/29 · 甲口径「必须布通」32 行 · 甲口径不通 6 个** ★ / ★**r = DRC 13 · unc 29 · 无铜净 34 · 硬清单 27/29 · 甲口径必须布通 32 行 · 不通 6 个** ★ ⇒ ⇒ ★**臂 p 的 8 个不通 → 两臂都只剩 6 个 (★DSI_D0_CK_N/P + DSI_D0_D0_N 三网全部通了★) ⇒ ⇒ ⇒ `CONN_LIGHT` 的 GND 孔栅栏确实是根因, 两把刀都独立验证** ★ ⇒ ★**⇒ 我此前「DSI 簇几何上不通 ⇒ 要老板裁结构件」的预判【被推翻】** ★ ★★ ★**② 剩余 6 个的分型 (逐网邻域取证, 臂 q 终板)**: ★**型 A「异网铜压在脚上」**: `CONN_LIGHT.15`(LIGHT_3V3) 压着 `DSI_D0_D2_P`+`I2C_B_SCL` 的走线 · `R_LED_B.1`(LED_B) 压着 `CSI_D0_D0_N` · `CONN_CAM.2`(CSI_D0_D3_N) 压着 **GND 过孔** ⇒ ★**⇒ 排序可解** ★ · ★**型 C「预算耗尽」**: `I2C_B_SCL` ⇒ 加预算可解 ★ ★★ ★**③ 臂 s 已起跑 (★相对臂 r 单变量★)**: ★**优先名单按【出脚敏感度】重排 (★7 个被压脚的排最前: CSI_D0_D3_P;LIGHT_3V3;CSI_D0_D3_N;LED_B;CARRIER_BOARD_EN;I2C_B_SCL;LED_G·★排序由新工具 `tmp/iss449/rank_hard_nets_by_escape.py` 实算·★不是随手排★) PID 617083** ★ ★★ ★**④ 离闸还差**: ★**unc 29 (官方板 45 · 闸要 0) · 硬清单 27/29 · DRC 最佳臂 p 10 (官方板 0)** ⇒ ⇒ ★**⇒ 「45→0」这条闸 = 超越官方板 16 条以上 ⇒ ⇒ 逐簇收, 仍非一日之功** ★ ★★ ★**⑤ 铁律**: ★`state/LESSONS.md` **L-97** (★布线失败先分型: 「异网铜压脚」用排序 / 「走廊栅栏」用少落孔+让方向 / 「预算耗尽」用预算 · ★排序依据是【谁压着它的脚】不是【谁还没通】· ★开臂前先读源码注释★) ★ ★**⑥ 全文**: `state/ROUND_LOG_main_2026-12-07_0640_arm_q_r_breakthrough.md` ★ ★★ ★**零写板 · 零落真源表 · 零外发 · 未替老板拍板 · 真板三证未动 (`611b869e…` / 4,940,213 B / 2026-11-06 07:07:17)** ★'
  brief_file: state/ROUND_LOG_main_2026-12-07_0640_arm_q_r_breakthrough.md
  issue: ISS-449
  job: 'main webchat 会话 (★非 cron 队列·★main 自跑臂·★零撞车窗口: ISS-449 本就 fixing/owner=main★)'
  redispatch_zombie: false
  status_note: ★ISS-449 status/owner/verify_by 一律不动 (★本条只是追加式注记 + 台账记录·★) ★ 臂 trip020s 在飞 (★沙盒·零写板★)
  task_name: main_iss449_arm_q_r_breakthrough_20261207
"""

CURRENT_LINE = (
    "★★【本 job · main (webchat 会话) · 2026-12-07 06:4x · task_name main_iss449_arm_q_r_breakthrough_20261207】★★ "
    "★**ISS-449 · 本轮: DSI 簇突破 + 臂 s 起跑** ★ "
    "★**① 【突破】** ★臂 q (05:04 收) / 臂 r (05:03 收) ⇒ ★**DSI_D0_CK_N / DSI_D0_CK_P / DSI_D0_D0_N 三网全部拿下** ★ ⇒ ★**臂 p 的 8 个不通 → 两臂都只剩 6 个** ⇒ ⇒ ⇒ **`CONN_LIGHT` 的 GND 孔栅栏确实是根因, 两把刀独立验证** ⇒ ⇒ ⇒ ★**我此前「DSI 簇几何上不通·要老板裁结构件」的预判被推翻** ★ ⇒ ★**四轴: q = DRC 22 · unc 29 · 硬清单 27/29 · 甲口径必须布通 32 行 / r = DRC 13 · unc 29 · 硬清单 27/29 · 甲口径必须布通 32 行** ★ "
    "★**② 【剩余 6 个已分型】** ★型 A「异网铜压在脚上」(★`CONN_LIGHT.15` 压着 `DSI_D0_D2_P`+`I2C_B_SCL` · `R_LED_B.1` 压着 `CSI_D0_D0_N` · `CONN_CAM.2` 压着 GND 过孔·⇒ 排序可解★) · 型 C「预算耗尽」(`I2C_B_SCL`·⇒ 加预算可解★) ⇒ ⇒ ★**⇒ 臂 s = 臂 r 配方 + 优先名单按【出脚敏感度】重排 (7 个被压脚的排最前·排序由新工具 `tmp/iss449/rank_hard_nets_by_escape.py` 实算)·PID 617083 已起跑** ★ "
    "★**③ 【离闸还差】** ★unc 29 (官方板 45 · 闸要 0) · 硬清单 27/29 · DRC 最佳臂 p 10 (官方板 0) ⇒ ⇒ 「45→0」= 超越官方板 16 条以上 ⇒ 逐簇收 ★ "
    "★**④ 【铁律】** ★`state/LESSONS.md` **L-97** (★布线失败先分型再开刀 · 排序依据是「谁压着它的脚」· 开臂前先读源码注释★) ⇒ ★**落盘**: `ROUND_LOG_main_2026-12-07_0640_arm_q_r_breakthrough.md` + L-97 + `issue_log.yaml` (ISS-449 追加式) + `dispatch_log.yaml` (+1) + 本行 ⇒ **零写板 · 零落真源表 · 零外发 · 未替老板拍板** ★"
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
    print("★ 臂 q/r 突破 + 臂 s 落盘 (★main 2026-12-07 06:4x·★)")
    changed = []
    if append_text(LESSONS, "★L-97 ·", L97, RUN):
        changed.append("LESSONS.md (+L-97)")
    old = open(DISPATCH, encoding="utf-8").read()
    if "main_iss449_arm_q_r_breakthrough_20261207" in old:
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
        assert after[-1].get("task_name") == "main_iss449_arm_q_r_breakthrough_20261207"
        print(f"  ✅ dispatch_log.yaml: {n_before} → {len(after)} 条 · yaml.safe_load 通过 · 老前缀逐字节不变")
        changed.append(f"dispatch_log.yaml ({n_before}→{len(after)})")
    if append_text(CURRENT, "main_iss449_arm_q_r_breakthrough_20261207", CURRENT_LINE + "\n", RUN):
        changed.append("CURRENT_TASK.md (+1 行)")
    print(f"\n★落盘完成: {changed if changed else '无变化 (幂等)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
