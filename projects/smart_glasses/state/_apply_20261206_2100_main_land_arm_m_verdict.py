#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★ ISS-449 · 臂 m 判决 + 臂 l 事故 落盘器 (★main 2026-12-06 21:0x·★) ★

★**落三处 (★追加式·老字一字未删★)** ★
  ① `state/LESSONS.md`        → ★**L-93** (★正在被 bash 执行的脚本不许原地改★) ★
  ② `state/dispatch_log.yaml` → ★一条 main 自己的臂跑记录 ★
  ③ `state/CURRENT_TASK.md`   → ★一行本轮口径 ★

★**零写板 · 零落真源表 · 零外发 · 未替老板拍板** ★
"""

import os
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LESSONS = os.path.join(HERE, "LESSONS.md")
DISPATCH = os.path.join(HERE, "dispatch_log.yaml")
CURRENT = os.path.join(HERE, "CURRENT_TASK.md")
RUN = "20261206_2100_main_arm_m_verdict"

L93 = """

## ★L-93 · ★★【★正在被 bash 执行的脚本文件, 一律不许原地改 ⇒ 每个臂一个独立副本, 副本落盘后不再动它★】★★
★★**实测 (★2026-12-06 16:4x~20:5x·main 自己踩的坑·ISS-449 板那一趟·★)★**: ★**16:4x** 我用 python **原地改写** `tmp/iss449/run_arm_trip020.sh` (★为了加一个新臂的 case★) ⇒ ★**bash 是「边跑边读脚本文件」的** ⇒ ★**臂 `trip020l` (★15:27 起跑★) 的父 bash 在 16:4x 就因【字节偏移错位】报 `syntax error near unexpected token '('` 而死** ⇒ ⇒ ★**它的 python 路由器子进程一直跑到 19:39 才结束, 但【没人收链、没人收口】⇒ ⇒ 该臂的终值永久丢失** ★
★**⇒ 为什么难发现**: ★**臂的 `00_nohup.out` 里那行语法错误被埋在日志中间** ★ · ★**而 `ps` 里 python 子进程还在跑 ⇒ 我在 19:19 还以为它活着** ★ ⇒ ★**⇒ 「ps 里有 python 进程」不等于「臂活着」 ⇒ 必须看【父 bash 的存活 + nohup.out 的错误行】** ★
★★**⇒ 三条通则 ★**:
1. ★**★正在被 bash 执行的脚本文件 = 只读** ⇒ ★**要加新臂 ⇒ 复制一份 `run_arm_<tag>.sh` 独立副本再改副本** ⇒ ★**副本落盘后一律不再动它** ★
2. ★**★改脚本的时间点 = 【所有在跑的臂都收工之后】** ⇒ ★**实在要改 ⇒ 先 `cp` 副本, 改副本, 让新臂用副本** ★
3. ★**★收工判据要加一条**: ★**臂的完成标志 = 【父 bash 退出 + 链日志在盘 + 终板在盘】三件齐**, ★**不是「python 进程没了」** ★ ⇒ ★**⇒ 本轮 `trip020k` (主动砍, 留痕) 与 `trip020l` (意外读坏, 终值丢) 两种死法, 都必须当场写留痕文件** ★
★★**⇒ 与 L-91 / L-92 合看**: ★**L-91 = 先量清水平再定目标; L-92 = 死结要拆成「哪一头可以动」; ★★L-93 = ★★动手改东西之前先想「会不会把在跑的东西弄坏」★★** ★ ★
"""

DISPATCH_ITEM = """- agent: main
  at: 2026-12-06 21:0x
  brief: '★★[main 板那趟主线 · 臂 m 收工判决 + 臂 l 事故自曝 · ISS-449] ★**① 臂 `trip020m` (顺序刀 + 几何刀叠加) 收工: 硬清单 29 网里有铜 27 (基线臂 h = 21 / 官方板 = 20) · unc 36 (44 / 45) · 无铜净 33 (41 / 46) · DRC 18 (23 / 0) · C4 甲口径「必须布通」27 行 · 硬清单实测不通 9 个 · 段数 4944** ★★ ⇒ ★**本项目第一次有臂在甲口径上把硬清单从 20 推到 27, 且四轴全面超过官方板 (除 DRC)** ★ ★★ ★**② 剩余 9 个已分簇**: ★**DSI 簇 3 个 (`DSI_D0_CK_N` `DSI_D0_CK_P` `DSI_D0_D0_N`) + CSI_D3 簇 2 个 (`CSI_D0_D3_N` `CSI_D0_D3_P`) = 几何嫌疑; `CARRIER_BOARD_EN` + `LED_B` + `LED_G` = 邻域待取证; `I2C_B_SCL` = 唯一预算型 (21 失败脚里 17 个预算耗尽) ⇒ 要加预算不是改布局** ★ ★★ ★**③ ★自曝: 臂 `trip020l` 的终值是我自己弄丢的** ★★: ★**16:4x 我用 python 原地改写 `tmp/iss449/run_arm_trip020.sh` ⇒ bash 边跑边读 ⇒ 臂 l 的父 bash 当场因字节偏移错位报 `syntax error` 而死 ⇒ 它的 python 子进程跑到 19:39 才结束但无人收链 ⇒ 终值永久丢失** ★ ⇒ ★**新规矩: 每个臂一个独立脚本副本, 副本落盘后不再动它 (已写成 L-93); 且「臂完成」= 父 bash 退出 + 链日志在盘 + 终板在盘, 不是「python 进程没了」** ★ ⇒ ★**代价自陈: 「顺序刀单独」的终值不可得 ⇒ 归因拆分只能靠 n/o 两臂补** ★ ★★ ★**④ 臂 k 于 19:2x 主动终止 (三臂并行把单臂拖慢到基线 2.3 倍 + 它信息量最低) · 留痕 `logs/iss449/iss449f1g_trip020k/99_terminated_by_main.txt`** ★ ★★ ★**⑤ 新起两臂 (各相对臂 m 只加一个变量 ⇒ 单变量对拍)**: ★**`trip020n` = 优先名单再改序 (臂 m 仍不通的 9 个排最前) PID 563649** ★ · ★**`trip020o` = `PCB_BUDGET_ESCALATE=1` (只对预算耗尽的失败网重试·预算×6) PID 563782** ★ ⇒ ★**两臂都用臂 m 的完整配方作基线 · 且各用独立脚本副本** ★ ★★ ★**⑥ B1~B6 全文 `state/ROUND_LOG_main_2026-12-06_2050_arm_m_verdict.md` · 铁律 `state/LESSONS.md` L-93** ★ ★★ ★**零写板 · 零落真源表 · 零外发 · 未替老板拍板 · 真板三证未动 (`611b869e…` / 4,940,213 B / 2026-11-06 07:07:17)** ★'
  brief_file: state/ROUND_LOG_main_2026-12-06_2050_arm_m_verdict.md
  issue: ISS-449
  job: 'main webchat 会话 (★非 cron 队列·★main 自跑臂·★零撞车窗口: ISS-449 本就 fixing/owner=main★)'
  redispatch_zombie: false
  status_note: ★ISS-449 status/owner/verify_by 一律不动 (★本条只是追加式注记 + 台账记录·★) ★ 两臂在飞 trip020n / trip020o (★沙盒·零写板★)
  task_name: main_iss449_arm_m_verdict_20261206
"""

CURRENT_LINE = (
    "★★【本 job · main (webchat 会话) · 2026-12-06 21:0x · task_name main_iss449_arm_m_verdict_20261206】★★ "
    "★**ISS-449 · 本轮两件实事** ★ "
    "★**① 【臂 m 收工 = 甲口径硬清单 20/29 → 27/29】** ★ `trip020m` (顺序刀 `PCB_PRIO_SPAN_SORT=0` + 几何刀「10 只 `C_AC_CSI_*` y 58.5→60.1」叠加) 收工: "
    "硬清单有铜 **27** (基线 h 21 / 官方板 20) · unc **36** (44 / 45) · 无铜净 **33** (41 / 46) · DRC 18 (23 / 0) · 段数 4944 ⇒ "
    "★**本项目第一次有臂在甲口径上把硬清单从 20 推到 27, 四轴全面超过官方板 (除 DRC)** ★ ★ 剩余 9 个已分簇: ★**DSI 簇 3 + CSI_D3 簇 2 (几何嫌疑) · `CARRIER_BOARD_EN` + `LED_B` + `LED_G` (邻域待取证) · `I2C_B_SCL` (唯一预算型 ⇒ 加预算不是改布局)** ★ ★ "
    "★**② ★自曝: 臂 l 的终值是我改脚本时弄丢的★】** ★ 16:4x 我用 python 原地改写 `run_arm_trip020.sh` ⇒ ★**bash 边跑边读 ⇒ 臂 l 父 bash 当场 `syntax error` 而死 ⇒ python 子进程跑到 19:39 但无人收链 ⇒ 终值永久丢失** ★ "
    "⇒ ★**新规矩 (L-93): 每个臂一个独立脚本副本, 副本落盘后不再动它; 且「臂完成」= 父 bash 退出 + 链日志在盘 + 终板在盘, 不是「python 进程没了」** ★ ★ "
    "★**③ 【新起两臂】** ★ `trip020n` = 优先名单再改序 (臂 m 仍不通的 9 个排最前) PID 563649 · `trip020o` = `PCB_BUDGET_ESCALATE=1` (专打预算型簇) PID 563782 ⇒ ★**各相对臂 m 只加一个变量 ⇒ 单变量对拍; 两臂都用独立脚本副本** ★ ⇒ "
    "★**下一轮盯: ① 两臂终值 (≈2.5~3h 机时 + 链 20min) ② 臂 m 的 DRC 18 条 (唯一还红在官方板之下的轴; ★上轮实测 clrfix 反而把 21 抬到 23/24 ⇒ clrfix 本身可能在破坏 DRC★) ③ DSI/CSI_D3 簇的邻域取证 ④ 离「unc 0」还差 36 条 ⇒ 闸要超越官方板 9 条以上 ⇒ 最终可能要老板裁闸或裁甲口径 (main 不代拍)** ★ "
    "⇒ ★**落盘**: `state/ROUND_LOG_main_2026-12-06_2050_arm_m_verdict.md` (B1~B6) + `state/LESSONS.md` L-93 + `state/issue_log.yaml` (ISS-449 追加式注记·走 `state/issue_edit.py`) + "
    "`state/dispatch_log.yaml` (+1) + `state/CURRENT_TASK.md` (+1 行) ⇒ **零写板 · 零落真源表 · 零外发 · 未替老板拍板 · 零写别的 agent 的分片** ★"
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
    print(f"  ✅ {os.path.basename(path)}: +{len(new)-len(old)} 字符 · 老前缀 {len(old)} 字符逐字节不变 · 备份 {os.path.basename(bak)}")
    return True


def main():
    print("★ ISS-449 · 臂 m 判决 + 臂 l 事故 落盘 (★main 2026-12-06 21:0x·★)")
    changed = []

    if append_text(LESSONS, "★L-93 ·", L93, RUN):
        changed.append("LESSONS.md (+L-93)")

    old = open(DISPATCH, encoding="utf-8").read()
    if "main_iss449_arm_m_verdict_20261206" in old:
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
        assert after[-1].get("task_name") == "main_iss449_arm_m_verdict_20261206"
        print(f"  ✅ dispatch_log.yaml: {n_before} → {len(after)} 条 · yaml.safe_load 通过 · 老前缀逐字节不变 · 备份 {os.path.basename(bak)}")
        changed.append(f"dispatch_log.yaml ({n_before}→{len(after)})")

    if append_text(CURRENT, "main_iss449_arm_m_verdict_20261206", CURRENT_LINE + "\n", RUN):
        changed.append("CURRENT_TASK.md (+1 行)")

    print(f"\n★落盘完成: {changed if changed else '无变化 (幂等)'}")
    print("★零写板 · 零落真源表 · 零外发 · 未替老板拍板")
    return 0


if __name__ == "__main__":
    sys.exit(main())
