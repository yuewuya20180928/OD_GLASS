#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""★【2026-12-04 01:4x · 补跑: 上一个脚本里 RLOG 变量名撞车 ⇒ round log 与工作区记忆两件未落盘】
   ★LESSONS.md 那一件已在上一个脚本里成功追加 (L-71~L-74) ⇒ 本脚本【不重复追加】★"""

import hashlib
import io
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
WS = os.path.abspath(os.path.join(PROJ, "..", ".."))
RLOG_PATH = os.path.join(PROJ, "state", "ROUND_LOG_main_2026-12-04_0120_boardtrip_last_decisions.md")
MEM = os.path.join(WS, "memory", "2026-12-04.md")
LESSONS = os.path.join(PROJ, "state", "LESSONS.md")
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
    d = os.path.dirname(path)
    tmp = os.path.join(d, ".tmp_%s_%d_%s" % (os.path.basename(path), PID, TS))
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


RLOG_TEXT = """# ★★ROUND LOG · 2026-12-04 01:2x~01:4x · main (boss webchat lane) · 「板那一趟」开工前 7 条待拍板登记 ★★

★**一句话**: ★**把 42 条板侧项逐条核完 ⇒ 老板侧真阻塞 = 7 条 ⇒ 这 7 条【从来只列在页上、从来不是 need】⇒ 本轮真登记成 need (待拍板面 0 → 7) + 给老板一份「回『D1~D7 全过』即可」的一次确认件 + 独立复核出 3 条工作包缺陷 + 2 处清单页硬伤** ★

★**边界 (★跑前跑后逐字核对★)**: ★**零写板 · 零落表 (三张真源表 未动) · 零改既有闸判据 · 零碰回函工具 · 零外发 · 未代老板拍任何桶值** ★

---

## ★★1 · ★★本轮实跑的读数 (★全部本机实跑·零抄 agent 报告★)★★

| ★**项** ★ | ★**读数** ★ | ★**级别** ★ |
|---|---|---|
| ★板三证 (跑前 = 跑后) ★ | ★md5 `611b869e13518c3c023fb178f91a0075` · 4,940,213 B · mtime `2026-11-06 07:07:17.362193413` ★ | ★[实测] ★ |
| ★板侧项全集 ★ | ★`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` = **42 条 item** · 真字段 9 个 (★`changes_board_md5` 命中 **0**★) · 生成器 `state/_iss277_build_preflight.py` · 钉板闸 `HW/check_preflight_regen_idempotent.py` rc=0 ★ | ★[实测] ★ |
| ★42 条分类 ★ | ★甲(改板面) **30** · 乙(只改三张真源表) **6** · 丙(流程/交付/只核) **6** ★ | ★[实测] ★ |
| ★老板侧未解条数 ★ | ★**7 条** (★D1~D7★) · 另 2 条已解 (`B39` ← 12-01 `LS-1`; `B03` ← ISS-354 [官网] 判死 B 案) ★ | ★[实测] ★ |
| ★待拍板面 ★ | ★`advance.py --json` decisions **0 → 7** (★7 条全带 `due: '2026-12-05'`·剩 1 天★) · internal 0 · approvals 0 ★ | ★[实测] ★ |
| ★闭环闸 ★ | ★`state/check_boss_decision_onepager_closure.py` rc=0 ⇒ T0 口径同源 ✅ · **T1 覆盖 ✅ (7 条 key 都在一页纸的表格行里)** · T2 闭环 ✅ · T3b 可回 ✅ · T3 可回 ✅ · T0b ✅ ★ | ★[实测] ★ |
| ★merge / gate_check ★ | ★merge rc=0 · gate_check rc=0 (★Q1 18/18·钉板闸①~⑩ 全绿★) ★ | ★[实测] ★ |
| ★issue_check / stage_gate ★ | ★issue_check rc=1 (★违规 **24** 条·全既有老账·本轮零新增★) · stage_gate rc=1 (★G1 仍开·还差 1 项=布线 unc→0·正确红★) ★ | ★[实测] ★ |
| ★`advance.py` rc=1 ★ | ★**不是红灯** ⇒ 它的语义是 `return 0 if (internal or approvals) else 1` ⇒ rc=1 = 「没有内部活可派」★ | ★[实测] ★ |

---

## ★★2 · ★★独立复核出的 3 条 (★2 条是工作包自己的缺陷★★)★★

1. ★**工作包「板面内容/封装」那一组是空的** ⇒ ★**按 `changes_board_md5` 筛, 而该字段在 42 条 item 里不存在 (命中 0) ⇒ 那 30 条板面动作在页面上是「看不见的」** ⇒ ★**修法 = 按【产出对象】三分类 (甲/乙/丙) 并逐条列出 id (★工作包 §G-2★)** ★
2. ★**「门槛④ 遗留清单缩表」是【收工项】不是【开工门槛】** ⇒ ★**`final_left_over_nets` 的定义就是「收工时用实测未连网 ∩ 遗留清单填」⇒ 现在填 = 提前固化一个还没跑出来的数** ⇒ ★**★开工门槛只剩: 老板过目工作包 + 老板回这 7 条 (同一件事)★★** ★
3. ★**顺序复核 = 成立, 不改** ⇒ ★**落表侧 → 板面内容 → 布局 → 布线 → 交付物** (★板面内容不先落 ⇒ 布局修完也布不通; 布局修正净 −2 条 ⇒ 必须与板面内容同批; 中间态板一律不许拿去布线/验板/出 Gerber★) ★

---

## ★★3 · ★★2 处清单页硬伤 (★会让人照抄错·已登记成板那趟第 0 步★)★★

| ★**id** ★ | ★**清单页逐字 (错的)** ★ | ★**[官网] 真值** ★ | ★**后果** ★ |
|---|---|---|---|
| ★**O1** ★ | ★`B40`: `U_BATPROT = TPS3808G01DBVR ⇒ WSON-6 DSE 1.5x1.5` ★ | ★`U_BATPROT` = TI `BQ2970` = DSE/WSON-6 1.50×1.50 (1=NC/2=COUT/3=DOUT/4=VSS/5=BAT/6=V−) ; `U_SUPV` = TI `TPS3808G01` = SOT-23-6/DBV (1=RESET/2=GND/3=MR/4=CT/5=SENSE/6=VDD) ★ | ★电池保护 IC 脚号全错 ⇒ 装上不工作 ★ |
| ★**O2** ★ | ★`B42`: `pad2=G / pad3=S / pad4=G / pad5-8=D` ★ | ★`CSD16406Q3` = 1=S/2=S/3=S/**4=G**/5..8=D + 中心 EP=D (TI SLPS202B Top View 渲染复核) ★ | ★pad2 挂栅网 = 栅极接回源极 = ISS-354 `V-04` 原错 + 漏 pad1 ★ |

★**为什么不本轮直接改**: ★**两串错误文本同时被固化在三道闸的期望文本里** (`HW/check_onepass_veto_to_boardside_gap.py:842/846/886` · `HW/check_onepass_preflight_coverage.py:307/308` · `HW/check_onepass_patch_landing_gate.py:559`) ⇒ ★**单改页 ⇒ 闸当场打红 ⇒ 属「改既有闸判据」⇒ 本 lane 不单方面动** ⇒ ★**⇒ 归板那一趟【第 0 步】: 生成器 + 清单页 + 三道闸期望文本同批改, 判据方向一字不动 (★按 L-47★)** ★

---

## ★★4 · ★★本轮自曝并修掉的一次 (★L-72★)★★

★**我写进去的 7 个 `due: 2026-12-05` (裸标量) 被 YAML 读成 date 对象** ⇒ ★**`advance.py --json` 的 JSON 序列化崩 ⇒ 连带崩了闭环闸与 gate_check (★它们解析 advance 的输出★)** ⇒ ★**修法: 只改那 7 行加引号 (⇒ 读成字符串, 而 `days_to()`/`fromisoformat()` 都吃字符串) ⇒ 不改下游三个脚本** ⇒ ★**修完: advance rc=1 (常态语义) · closure rc=0 · merge rc=0 · gate_check rc=0 · issue_check rc=1 (24 条老账) · stage_gate rc=1 (G1 仍开)** ★

---

## ★★5 · ★★落盘件清单 ★★

| ★**文件** ★ | ★**动作** ★ |
|---|---|
| ★`state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md` ★ | ★**新建** (★老板一次确认件·7 条逐条 + 证据分级 + 建议默认值 + 不拍后果 + 若不回 main 怎么处置 + O1/O2 + 机器块·28,855 B★) ★ |
| ★`state/fragments/pm.yaml` ★ | ★**追加** 7 条 `needs_from` (★`to: boss`·`decision` 留空·文本插入·老字一字未删★) ⇒ needs_from 67 → 74 条 ★ |
| ★`DECISION_ONE_PAGER_2026-11-22.md` ★ | ★**追加** 一节 (★追加-33·表格行 7 行带 key ⇒ T1 覆盖得到★) ★ |
| ★`state/BOARD_TRIP_WORKPACKET_2026-12-03.md` ★ | ★**追加** §G (★独立复核 3 条 + 42 条分类 + 7 条 + O1/O2 + 门槛订正★) ★ |
| ★`state/BOARD_TRIP_BOSS_ONEPAGER_2026-12-04.md` ★ | ★**追加** 一段 (★指向新的 7 条页 + 门槛订正 + O1/O2★) ★ |
| ★`state/LESSONS.md` ★ | ★**追加** L-71 ~ L-74 (★87,686 字符 → 92,4xx 字符★) ★ |
| ★`state/_apply_20261204_0120_main_boardtrip_last_decisions.py` ★ | ★**新建** (★落盘器·CAS+备份+原子写+回读自证+YAML 内存校验+板三证前后比对★) ★ |
| ★`state/_apply_20261204_0130_main_fix_due_quote.py` ★ | ★**新建** (★自曝修法·只改那 7 行加引号★) ★ |
| ★`state/_apply_20261204_0140_main_roundlog_lessons.py` ★ | ★**新建** (★LESSONS 追加 + round log + 记忆★) ★ |
| ★`state/_apply_20261204_0145_main_roundlog_mem_retry.py` ★ | ★**新建** (★本脚本·补跑 round log 与记忆两件·变量名撞车修法★) ★ |

★**备份**: ★`state/fragments/pm.yaml.bak_20261204_012*_main_boardtrip_last_decisions` · `DECISION_ONE_PAGER_2026-11-22.md.bak_20261204_012*_…` · `state/BOARD_TRIP_WORKPACKET_2026-12-03.md.bak_…` · `state/BOARD_TRIP_BOSS_ONEPAGER_2026-12-04.md.bak_…` · `state/fragments/pm.yaml.bak_20261204_013*_main_fix_due_quote` · `state/LESSONS.md.bak_20261204_014*_main_add_l71_l74` ★

---

## ★★6 · ★★下一刀 (★等老板一句话★)★★

★**① 老板回 7 条** (★回「D1~D7 全过」即可 ⇒ 一页纸 `state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md`·★)★ ⇒ ★**main 逐条转录进对应 need 的 `decision`+`decided_at`+`decided_by` (★三个字段一起·L-87★) ⇒ 待拍板面 7 → 0** ★
★**② 老板过目工作包** (★`state/BOARD_TRIP_BOSS_ONEPAGER_2026-12-04.md`·★)★ ⇒ ★**与 ① 是同一件事** ★
★**③ 然后开板那一趟**: ★**第 0 步 = 修 O1/O2 (生成器+页+三道闸期望文本同批改·判据方向不动·四道闸全绿才算做完) ⇒ 落表侧 (V-2 ESD 3 脚 + C1 `TPD2EUSB30DRTR` + B04/B21/B24/B30 随批) ⇒ 板面内容 (甲组 30 条) ⇒ 布局修正 ⇒ 布线 45→0 ⇒ Gerber/投产包重出** ⇒ ★**中间态板一律不许拿去布线/验板/出 Gerber** ★
★**④ 并行机制活 (不卡开工)**: ★**MECH 的 [0数据] (座体真实高度 / LED 光孔) 要个数 ⇒ 若回数与假设冲突 ⇒ 板面要改 ⇒ 那时才重排** ★
"""

MEM_ADD = """
## §5 · 2026-12-04 01:2x~01:4x · 「板那一趟」开工前 7 条待拍板登记 (boss webchat lane)

- **42 条板侧项逐条核完** (`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md`, 生成器 `state/_iss277_build_preflight.py`) ⇒ **老板侧真阻塞 = 7 条** (D1 ID_DETECT 档位表 / D2 LIGHT_5V 5V 源 + D_ESD_LIGHT / D3 SoM 座 pin-1 丝印 / D4 TP_CSI 挪板 / D5 LED_G 逃逸换层 / D6 5ref+7×TPS7A20 的 OPN↔封装映射 / D7 Q1/Q2 OPN + pad→net) ⇒ 另 2 条已解 (`B39` ← 12-01 `LS-1`「负载开关 TPS22991RAA 追认」· `B03` ← ISS-354 [官网] 判死 B 案)。
- **机制洞堵上了**: 那 13 条 (11-30 追加-23 点名的) **从来只列在页上、从不是 need** ⇒ `advance.py --json` decisions 一直是 0 ⇒ 老板从没被要求拍过 ⇒ 本轮把 7 条真登记成 `to: boss` 的 need (`decision` 留空) ⇒ **待拍板面 0 → 7**。闭环闸 rc=0 (T1 覆盖 7/7) · merge 0 · gate_check 0 (Q1 18/18) · issue_check 24 条老账 · stage_gate G1 仍开。
- **独立复核 3 条**: ① 工作包「板面内容」那组按 `changes_board_md5` 筛, 而该字段在 42 条 item 里**不存在** (命中 0) ⇒ 那组是空的 ⇒ 改按【产出对象】三分类 (甲 30 / 乙 6 / 丙 6, 逐条 id 写进工作包 §G-2); ② 「门槛④ 遗留清单缩表」是**收工项**不是开工门槛 (`final_left_over_nets` 收工才填) ⇒ 开工门槛只剩「老板过目 + 回 7 条」; ③ 顺序 (落表侧→板面内容→布局→布线→交付物) 成立, 不改。
- **2 处清单页硬伤 (照抄就错)**: **O1** `B40` 把 `U_BATPROT` 的 OPN 写成 `U_SUPV` 的料号 (真件 TI `BQ2970` = DSE/WSON-6) ⇒ 电池保护 IC 脚号全错; **O2** `B42` 的 pad→net 目标 `pad2=G` ⇒ 官网 pin2=S ⇒ 栅极接回源极 (= ISS-354 V-04 原错)。两串错文本同时被固化进三道闸的期望文本 ⇒ 单改页会打红闸 ⇒ 归板那趟**第 0 步**同批修 (生成器+页+闸期望文本, 判据方向不动)。
- **自曝一次并修掉 (L-72)**: 我写的 `due: 2026-12-05` 被 YAML 读成 date 对象 ⇒ `advance.py --json` 崩 ⇒ 连带崩闭环闸与 gate_check ⇒ 修法 = 只给那 7 行加引号 (字符串), 不动下游三个脚本。
- **新铁律 L-71~L-74** 已写进项目自有文件 `projects/smart_glasses/state/LESSONS.md` (main 独占写, 无 job 重写)。
- **板三证跑前跑后逐字未动**: md5 `611b869e13518c3c023fb178f91a0075` / 4,940,213 B / mtime 2026-11-06 07:07:17 ⇒ **G1 仍开, 不许投板**; 零外发、零落表 (三张真源表未动)、零改闸判据、零碰回函工具、未代拍任何桶值。
- **要老板的一句话**: 回「D1~D7 全过」即可 (逐条建议默认值在 `state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md`)。
"""


def main():
    before = (md5(BOARD), os.path.getsize(BOARD))

    lt = open(LESSONS, encoding="utf-8").read()
    n_l71 = lt.count("## ★L-71 ·")
    if n_l71 != 1:
        print("FATAL: LESSONS.md 里 L-71 出现 %d 次 ⇒ 上一脚本可能重复追加 ⇒ 停手人工查" % n_l71, file=sys.stderr)
        return 2
    print("LESSONS.md 自证: L-71 恰好 1 次 (不重复追加) · 当前 %d 字符" % len(lt))

    if os.path.exists(RLOG_PATH):
        shutil.copy2(RLOG_PATH, "%s.bak_%s_%d_main_rlog_retry" % (RLOG_PATH, TS, PID))
    atomic_write(RLOG_PATH, RLOG_TEXT)
    assert open(RLOG_PATH, encoding="utf-8").read() == RLOG_TEXT, "round log 回读不一致"
    print("ROUND_LOG: 新建 %d B" % os.path.getsize(RLOG_PATH))

    os.makedirs(os.path.dirname(MEM), exist_ok=True)
    mt = open(MEM, encoding="utf-8").read() if os.path.exists(MEM) else ""
    if "## §5 · 2026-12-04 01:2x~01:4x" in mt:
        print("memory §5 已存在 ⇒ 跳过 (不重复追加)")
    else:
        atomic_write(MEM, mt + MEM_ADD)
        assert open(MEM, encoding="utf-8").read().startswith(mt[:200]), "memory 前缀自证失败"
        print("memory/2026-12-04.md: 追加 §5 (%d -> %d 字符)" % (len(mt), len(open(MEM, encoding='utf-8').read())))

    after = (md5(BOARD), os.path.getsize(BOARD))
    if after != before:
        print("FATAL: 板三证变了 %s -> %s" % (before, after), file=sys.stderr)
        return 3
    print("板三证跑前跑后逐字一致: md5=%s size=%d" % after)
    return 0


if __name__ == "__main__":
    sys.exit(main())
