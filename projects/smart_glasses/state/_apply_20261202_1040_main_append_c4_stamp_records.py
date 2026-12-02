#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261202_1040_main_append_c4_stamp_records.py
=================================================================================================
干什么 (★2026-12-02 10:4x main webchat 会话★):
  给「C4 45 行表几何版本戳刷新」这一刀补三处【追加式】记录 (★老字一字未删★):
    ① `SW/BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md` ← 追加块 (★订正闸里那行已过期的静态图例★)
    ② `state/LESSONS.md`                       ← L-64 (★闸的静态图例会过期 ⇒ 不许拿图例当读数★)
    ③ `state/ROUND_LOG_main_2026-12-02_1040_c4_geometry_stamp.md` (新建)

★★**硬边界**: 零写板 · 零改闸判据 · 零改权威表 · 零改台账 · 零改已签收页正文 (只追加) · 零外发 ★★
"""
from __future__ import annotations

import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.chdir(ROOT)

BOARD_REL = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")
PREMISE = "SW/BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md"
LESSONS = os.path.join("state", "LESSONS.md")
ROUNDLOG = "state/ROUND_LOG_main_2026-12-02_1040_c4_geometry_stamp.md"
TABLE = os.path.join("logs", "iss428", "c4_bucket_table_45.json")

MARK = "★2026-12-02 10:3x"

PREMISE_BLOCK = """

---

## ★★【★追加块 · ★★%s · main · ★★C4 45 行表【几何版本戳】已盖 ⇒ 订正闸里那行已过期的静态图例★★】★★

★**追加式 · ★上面每一行老字一字未删★★**

★**① 已落 (main 本机实跑 · 逐条可复现)★**:
- ★**权威表 `logs/iss428/c4_bucket_table_45.json` 已刷新** ⇒ 81,766 B md5 `e44a1db4c3cc1bd656353db604a89470` ⇒ ★**85,861 B md5 `bd14bb16f88a352bf8ff134172e2c004`★** (★备份 `.bak_20261202_1030_main_stamp_c4_geometry` 在盘★)
- ★**逐行逐字段 diff = 只多出 `geometry_version` 一列** ⇒ ★**既有 45 行的任何既有字段值零改动** ★
- ★**桶分布逐字不变**: 可布 `17` / 不可布 `24` / 不可判 `4` ★
- ★**`c4_disposition` 仍 45/45 全空** ⇒ ★**老板那一栏一件没代拍** ★
- ★**几何戳取值 = `5357485266f02bcdd03dbe7d4523084612f67d0e00d60d35c13165ff4e5f580b`** (★几何指纹 = 规范化钉位清单 sha256 · ★**现算·非手抄常量** · 与本页 §3-0 的 **G1** 行逐字一致★)
- ★**依据 = 老板 12-02 09:47 原话「A组1按甲方案走」** ⇒ ★**几何版本 = 甲 (`B160x100`)** ⇒ ★**本页 §3-4 那条「若板框第一问拍『甲』⇒ G1 继续有效; 若拍『乙』⇒ 整表作废重算」现在落在「甲」这一侧** ★
- ★**台账同批更新**: `state/issue_log.yaml` 的 ISS-428 加 `note_addendum_2` (★追加式·老字一字未删·`yaml.safe_load` 通过★) ⇒ ★**「钉 = 签收登记值」与「改 = 实际产物」同批** ★

★**② 闸读数 (本刀跑完自跑)★**:
| 闸 | rc | 读数 |
|---|---|---|
| ★`SW/tools/check_c4_geometry_version.py` (ISS-434) ★ | ★**0** ★ | ★**5/5 全绿** ★ (★T1 45/45 行带戳 · T2 取值 == 现算指纹 · T3 桶分布逐字不变 · T4 反向用例自抓 · T5 边界自证★) ⇒ ★**由【现状红】转【全绿】** ★ |
| ★`SW/tools/check_c4_geometry_premise.py` ★ | `1` | ★**T1 ✅ · T2 ✅ · T3 ❌ (12 行「C4 判不可布 但臂里已连通」· ★设计与改戳无关·桶值一字未动★) · T4 ✅ · T5 ✅** ★ |
| ★`SW/tools/check_sw_unc45_unjudgeable_closure.py` ★ | `1` | ★**T5 ❌ = 「声明 SW 侧零引用 但实测命中 N 行」** ★ ⇒ ★**该闸不读 C4 表** (★本机实读 `grep` 命中 0★) ⇒ ★**与本刀无关** ★ (★11-30 签收记录: 该闸 07:5x rc=0 · 08:36 后转 rc=1 ⇒ ★既有老红★) ★ |
| ★`state/gate_check.py` ★ | `0` | ★**钉板闸①~⑩ 全绿** ★ · 缺口 3 条 (★hw 300 / sw 77 / mech 185·各比落表前少 1 条 ⇒ ★**与落表同源的交叉核对命中**★) ★ |
| ★`state/merge.py` ★ | `0` | ★**冲突 0** ★ · 未闭合需求 `557 → 548` ★ |

★**③ ★★一条订正 (★本页 §4 的闸输出里有一行【静态图例】已经过期·必须就地标注★)★★**:
> ★**旧图例 (在 `check_c4_geometry_premise.py` 的打印里)**: 「★**今天 T1/T3 注定红** (★表里没有 `geometry_version` 列·T3 实测 12 行冲突★)」★★
> ★**今天的真读数**: ★**T1 已绿** (★45/45 行都带 `geometry_version`★) ⇒ ★**真正红的只有 T3** (★12 行桶值 vs 臂实测冲突·与本刀无关★) ★
> ⇒ ★★**⇒ 判红必须读【哪一条判据红】, 不许拿闸输出里的静态图例当读数** (★否则会把 T3 的红记成 T1 的红·并误判「加戳没生效」★) ⇒ 记 `state/LESSONS.md` **L-64** ★★
> ★**那行静态图例在闸源码里 (★签收件·main 不改它的正文★)** ⇒ ★**本条订正写在本页 = 就地标注 + 闸侧不改** ★

★**④ ★★还没做的 (★一件不代拍★)★★**:
- ★**45 行的 `c4_disposition` 仍 45/45 全空** ⇒ ★**那是老板的逐行处置** (★真相页 `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md`: 「`c4_disposition` = 放行处置 (★老板拍★) · 空着 = 未拍」⇒ ★**老板拍完才由 main 填**★) ★
- ★**几何版本戳闸【暂不挂链】** ⇒ ★**理由**: 板那一趟一旦改板 ⇒ 几何指纹就会变 ⇒ 挂上去的闸会在那一趟期间变红 ⇒ ★**恒红的闸不传递信息** (★同款理由 = ISS-419 / ISS-421 B9 Q6★) ⇒ ★**建议: 随「板那一趟」重生成 45 行表时一起挂** ★
""" % MARK

LESSONS_BLOCK = """

## ★L-64 · ★★【★闸输出里的【静态图例 / 说明行】会随状态过期 ⇒ 判红必须读【哪一条判据红】, 不许拿图例当读数★】★★
★★**实测 (★2026-12-02 10:3x, main 本机实跑★)★**: ★**`SW/tools/check_c4_geometry_premise.py` 的输出里有两行静态文字**:
① ★**「今天 T1/T3 注定红 (★表里没有 `geometry_version` 列·T3 实测 12 行冲突★)」** ★
② ★**「❌ 不通过 1 项 (★T1 = 表缺几何版本戳·T3 = 桶值与臂实测冲突★)」** ★
★★**实况**: ★**main 刚把权威 45 行表刷成带 `geometry_version` 戳的版本 (只加一列·既有字段零改动)** ⇒ ★**真读数 = T1 ✅ (45/45 行都带戳) · T2 ✅ · T3 ❌ (12 行冲突·与本刀无关) · T4 ✅ · T5 ✅** ⇒ ★**T1 已绿, 真正红的只有 T3** ★
★★ ⇒ ★**如果照那两行图例读, 会把 T3 的红误记成 T1 的红 ⇒ 还会得出「加戳没生效」的错误结论 ⇒ 进而可能去重做一遍已经做完的事** ★
★★ ⇒ ★**通则 (★与 L-63 / L-35 同族★)★**: ★**闸的读数分两层 = 【哪条判据红】(机器判) + 【这闸今天为什么红】(写死的说明)★ ⇒ 只有前者会随状态变, 后者不会 ⇒ 判红只认前者** ★
★★ ⇒ ★**修法**: ★**不改签收闸的正文 (★那不是 main 的地界★) ⇒ 改在【会被读到的那一页】就地追加订正块** (★本轮 = `SW/BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md` 追加块 + 本条 LESSONS★) ★ ★
★★ ⇒ ★**附带一条 (★接 L-48★)★**: ★**复核一个生成器 ⇒ 那个生成器有【写盘副作用】** ⇒ ★**本轮跑 `build_c4_bucket_table.py` 一律带 `--out-dir tmp/…` 在沙盒里跑, 绝不落在它默认的 `logs/iss428/`** ★ ★
"""

ROUND_BODY = """# ★★ROUND LOG · main (webchat 会话) · 2026-12-02 10:3x~10:4x · C4 45 行表【几何版本戳】刷新★★

★**触发**: 老板 12-02 09:47 原话「A组1按甲方案走」+「B组按建议默认值全过」(★落表由主线另一段会话 10:00~10:03 完成·本轮做独立复核 + 下一刀★)

## ★1 · 独立复核 (★不信任何脚本自报·逐条回读盘上实物★)

| 项 | 读数 |
|---|---|
| ★**板三证** ★ | md5 `611b869e13518c3c023fb178f91a0075` · 4,940,213 B · mtime `2026-11-06 07:07:17` ⇒ ★**26 天逐字节未动** ★ |
| ★**A组①** ★ | `boss_u1_upper_axis_board_trip_physical_product` = 甲 (B160×100 / 8 层 / 1.60) ✔ + U-1 随之落 ✔ + **OI-3 = `C3_rot90`** (main 地界裁决·依据 PACKET §A-1 建议默认值) ✔ |
| ★**B 组 7 件** ★ | Q3 分档(默认档①只 ADB push + 同批开放② SPI-NOR·音频先不做) · CAM 键 = 做(条件未触发⇒sw-lead 闸不动) · 按键 ①加具名脚 + 力度 3N · C_VBUS_GND = 下板(三个登记名同落) · DNP 口径 = 认 40 (11-25 已闭) · reboard 原子带 mtime/size · 板改第二次 = 老板本人 ✔ |
| ★**补回写 2 条** ★ | `iss260_boss_a3_arch_and_model` + `iss364_k2_d_esd_usb_d_2v3_pin` (★12-01 A组④ 已拍·同题另两个登记名★) ✔ |
| ★**待拍板面** ★ | `advance.py --json` ⇒ ★**decisions 34 → 21** (★本轮闭合 13 条★) · approvals 0 · internal 0 · waiting 0 ✔ |
| ★**结构侧** ★ | MECH 复算闸 rc=0 ⇒ ★**判决【全拍 (8/8)】** (★落表前是「待拍 1 条」·落表后转绿★) ★ |
| ★**三张真源表** ★ | 网表 `6aee500e…` · BOM `5b999399…` ⇒ ★**与落表台账链头值逐字一致** ★ |
| ★**门禁** ★ | merge rc=0 (冲突 0) · gate_check rc=0 (钉板闸①~⑩ 全绿) · 拍板面闭环闸 rc=0 (全绿) · issue_check rc=1 (违规 25 条·**与落表前逐字相同 ⇒ 本轮零新增**) · 阶段门 rc=1 (G1a 还差 1 条 = G1a-4 = 板面项) · daily_check rc=3 (三条全是老异常) ★ |

## ★2 · 本轮这一刀 (★C4 45 行表几何版本戳★)

- ★**权威表 `logs/iss428/c4_bucket_table_45.json`**: 81,766 B `e44a1db4…` ⇒ ★**85,861 B `bd14bb16…`** (★备份在盘★)
- ★**逐行逐字段 diff = 只多出 `geometry_version` 一列** ⇒ ★**既有 45 行零改动** ★ · 桶分布 `17/24/4` 不变 ★ · `c4_disposition` 仍 `45/45` 全空
- ★**几何戳 = `5357485266f02bcd…`** (= G1 = 甲档几何指纹 · **现算**)
- ★**台账同批更新**: ISS-428 加 `note_addendum_2` (追加式)
- ★**闸**: 几何版本戳闸 (ISS-434) ★**rc=0 · 5/5 全绿** ★ (由现状红转绿) · 几何前提闸 rc=1 (T3 12 行冲突·与本刀无关) · 不可判闭合闸 rc=1 (T5·既有老红·该闸不读 C4 表) · gate_check rc=0 · merge rc=0
- ★**零写板 · 零改闸判据 · 零改已签收页正文 (只追加) · 零外发 · 零 spawn**

## ★3 · 还差什么

- ★**老板侧**: ① ★**45 行 `c4_disposition` 逐行处置** (★真相页白纸黑字: 那是老板的栏★) ⇒ 一句「45 行按建议桶值全过」即可 ② ★**21 条不卡项** ③ ★**「板那一趟」现在起跑吗** (★一次性·不可回退★)
- ★**main 侧**: V-2 网表侧落表 (★随板那一趟第 1 步·**不许单独先落**★) ⇒ 板那一趟本体 (★位号改名 + B-1~B-8 + 布局修正 + 布线 45→0 + Gerber/投产包重出·同一趟做完★)
"""


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def append_once(path, block, marker):
    txt = open(path, encoding="utf-8").read()
    if marker in txt:
        print("★ %s 已含该块 ⇒ 不重复追加" % path)
        return False
    with open(path, "a", encoding="utf-8") as f:
        f.write(block)
    print("★ 已追加 %s (+%d B)" % (path, len(block.encode("utf-8"))))
    return True


def main():
    fp_before = (md5(BOARD_REL), os.stat(BOARD_REL).st_size, os.stat(BOARD_REL).st_mtime_ns)
    tab_md5 = md5(TABLE)
    print("★ 板三证 (前) = %s · size %d" % (fp_before[0], fp_before[1]))
    print("★ 权威表 md5 (前) = %s" % tab_md5)
    if tab_md5 != "bd14bb16f88a352bf8ff134172e2c004":
        raise SystemExit("★权威表 md5 不在预期值 ⇒ 中止")

    append_once(PREMISE, PREMISE_BLOCK, MARK + " · main · ★★C4 45 行表【几何版本戳】已盖")
    append_once(LESSONS, LESSONS_BLOCK, "## ★L-64 ·")
    if not os.path.exists(ROUNDLOG):
        with open(ROUNDLOG, "w", encoding="utf-8") as f:
            f.write(ROUND_BODY)
        print("★ 已建 %s" % ROUNDLOG)
    else:
        print("★ %s 已在盘" % ROUNDLOG)

    fp_after = (md5(BOARD_REL), os.stat(BOARD_REL).st_size, os.stat(BOARD_REL).st_mtime_ns)
    if fp_after != fp_before:
        raise SystemExit("★板三证变了 ⇒ 中止")
    if md5(TABLE) != tab_md5:
        raise SystemExit("★权威表被改了 ⇒ 中止")
    print("★ 板三证逐字未动 · 权威表 md5 未变")
    return 0


if __name__ == "__main__":
    sys.exit(main())
