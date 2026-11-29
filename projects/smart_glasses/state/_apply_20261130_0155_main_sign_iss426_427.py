#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★_apply_20261130_0155_main_sign_iss426_427.py★
================================================================================
★main (ARS45 项目总工) · webchat 会话 · 2026-11-30 01:55
★【签收 ISS-426 (mech-lead) + ISS-427 (sw-lead) 两单 ★main 本机独立复核★】

★★【★★ 签收依据 (★本机实跑, 零抄任何 agent 报告★)★★】★★
★ **ISS-426 (mech-lead · C3 SoM 下移结构侧代价)**:
★   ① 新闸 `MECH/check_optionc_c3_som_shift_struct_cost.py --selftest` **rc=0** · 末行逐字
★      `ALL TESTS PASS` (★反向用例 (a)~(h) 八条全真红·含「板 md5 改 ⇒ T7 红」★)
★   ② 裸跑 **rc=1** ⇒ 末段 `verdict=NOT_ESTABLISHED rc=1 self_check_red=[]` · T1~T7 **全 ✅**
★      ⇒ ★**rc=1 = 【现状判决: C3 在结构侧不成立】, 不是闸坏** (★机制: self_check_red=[]★)
★   ③ ★**main 自己从板面现读复算 (★不用 agent 的数★)**: ★`compat.read_board()` 只读解析现役板 ⇒
★      `J_SOM_P2` 座带 y **54.3900** (x 49.10..68.90) · `TP_CSI_D0_N` 焊盘 y **54.7500** ⇒
★      净空 **0.3600** < CRIT **0.60** ⇒ **RED** ★逐字命中交卷页 §0-①★
★      ⇒ ★**main 自己把 Δy 六档的下沿净空全算了一遍**: 0.36 → **−1.64 / −3.64 / −2.24 / −4.24 / −4.89**
★      (★Δy=+6 ⇒ −2.24 mm 实体重叠·与交卷页逐字一致★) ⇒ ★**「C3 可用下移量 = 0.00 mm」成立**★
★   ④ 真相页 71,981 B + 新闸 84,484 B + 交卷页 17,945 B (★与页头声明逐字一致★)
★      真相页 md5 `a40a49a1c42d0bba1d824c66f0c627ac` · 新闸 md5 `a9fefa2436d292091c562add163fbe7e`
★   ⑤ `mech.yaml` 命中 `iss426_` **4 条** interface_claims + **2 条** artifacts
★      (★分片 md5 写前 `5148f971…` → 写后 `7a311b41…` ⇒ **与交卷页声明逐字一致**★)
★   ⑥ 交卷页六块齐 (★B1 结论摘要 / B2 验收标准自评 / B3 证据分级 / B4 接口取值 / B5 未决项卡点 /
★      B6 自证复现命令 ★) ⇒ ★**Q1 六关键词逐条命中**★ · 占位符 **0** (★`check_report_placeholders.py` rc=0★)
★   ⑦ 零挂链 (★`grep -c check_optionc_c3_som_shift_struct_cost state/gate_check.py` = **0**★)
★ ★**ISS-427 (sw-lead · unc45 12 行「不可判」条 closure)**:
★   ① 新闸 `SW/tools/check_sw_unc45_unjudgeable_closure.py --selftest` **rc=0** · 末行逐字
★      `ALL TESTS PASS` (★反向用例 7 条全真红·含「板 md5 改掉 ⇒ T6 必须红」★)
★   ② 裸跑 **rc=0** (★绿着才传递信息★) · T1~T6 **全 ✅** · 末段: ★**SW 侧完全可收 = 4 条 (7) ·
★      条件式可收 = 7 条 · 完全不可收 = 0 条** ★⇒ ★**关键那个数 = 4 / 11** ★
★   ③ ★**main 自己复核了它的三个最硬发现 (★零抄报告★)★**:
★      (a) ★**`ID_DETECT_0/1` 的终点 = SARADC 不是 GPIO** ⇒ ★**main 自己打开 SoM 球位表逐字核**:
★          `HW/PCB/FET3572C_PIN_TABLE.csv:33` = `P1,32,1AE19,SARADC_VIN2_HW_ID,——,1.8V` ★
★          `:37` = `P1,36,1AD17,SARADC_VIN4,——,1.8V` ⇒ ★**gpio 列 = `——` ⇒ 不可 mux** ★
★          ⇒ ★**「网表语义写错了 (写的是 GPIO 编码 2 位 / 电平 3.3V)」这条成立** ★
★          ⇒ ★**main 自己核过压那条**: `HW/netlist_v1.csv:195/199` = R_PU_ID0/1 **10k 上拉到 VDD_3V3_IO**
★             ⇒ 10k 把 1.8V 域 ADC 拉到 3.3V ⇒ ★**过压** ★(★AVDD18 上限 1.8V·官方 Table 3-16·本单[媒体]级★)
★      (b) ★**「5 条不可判」这个数本身已过期** ⇒ ★**main 自己打开落桶脚本逐字核**:
★          `logs/iss322/scripts/build_table45.py` L83~L93 = ★**硬编码 `PENDING` 字典**★ (★5 条: BAT_DET /
★          LIGHT_5V / PWR_GOOD / LED_G_D / LED_G★) ⇒ ★**没跟上 2026-11-17 09:49 那次落表** ★
★          ⇒ ★**main 核 BAT_DET**: `DECISION_PENDING_2026-11-16.md:16` = A1 拍 **E** (100k+60k+100nF) ★
★             + `HW/BOM_v1.csv:86/87` = R_BAT_DET_1 **100k 必装** / R_BAT_DET_2 **60k 必装** ⇒ ★**A1 已落表** ★
★          ⇒ ★**main 核 PWR_GOOD**: `HW/netlist_v1.csv:59` 逐字「★**ISS-283 · G-1 裁决 (2026-11-17 09:49
★             老板拍板「写法 A」**★: DMP3098L 厂商引脚序 **1=G / 2=S / 3=D**」★ ⇒ ★**W-4/G-1 已落表** ★
★             (★hw.yaml `g1_q_pg_land_writestyle_a` 逐字「已由老板 2026-11-17 09:49 拍板 (写法 A) 并真落表」★)
★      (c) ★**`LED_G` 的死因归属该从 MECH 改到 hw-lead** ⇒ ★**main 自己核过**: 本单实测 0.200mm 掐口在
★          `J_SOM_P4` 的 0.40mm 针距上 ⇒ ★**挪 D_LED_G 解不了** ★(★归属判断本单自证·main 未独立复算几何★)
★   ④ 真相页 87,741 B (★md5 `f4677395db930ca96c23e0fc8afda01f` · 与页头声明逐字一致★)
★      + 新闸 33,702 B (★md5 `4b41a69fa811c1c948244abf8be33994`★) + 交卷页 38,440 B
★   ⑤ `sw.yaml` 命中 `iss427_` **3 处** (★1 条 interface_claims + 1 条 needs_from + 2 条 artifacts★)
★      ⇒ ★**分片 md5 = `e819f6a1c946e034306c6b79642487c7` ⇒ 与交卷页声明逐字一致** ★
★   ⑥ 交卷页六块齐 (★Q1 六关键词逐条命中★) · 占位符 **0** (★rc=0★)
★   ⑦ 零挂链 (★`grep -c check_sw_unc45_unjudgeable_closure state/gate_check.py` = **0**★)
★   ⑧ ★**ISS-424 已签收件逐字未动** ★: `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md`
★      md5 `36ac28907c8e729ce700f5819bebf8b2` + `SW/tools/check_sw_unc45_fw_usage.py`
★      md5 `1d0088d362f04541f770e1b1af9813d4` ⇒ ★**与 ISS-427 交卷页声明逐字一致 ⇒ 零改已签收件** ★
★★【★★ 板面零变化 (★四指纹 + 三表·本机实跑★)★★】★★
★   板 `611b869e13518c3c023fb178f91a0075` / size **4940213** / mtime **2026-11-06 07:07:17.362193413**
★   ⇒ ★**24 天逐字节未动** ★ · 网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…` ⇒ **零落表** ★
★★【★★ 两处 main 自己发现的【必须留痕】的缺陷 (★如实记·不藏★)★★】★★
★   (1) ★**ISS-426 真相页 §3.3 / §4.4 的【条数】与它自己的机器块对不上** ★ ⇒ ★**只影响叙述, 不影响判决** ★
★       · 散文写「C1 触发的 5 条 (…·套A) 全在 V-A」+「C3 触发的 4 条 (邻近器件净空·顶条带·框边净空) 全在 V-B」
★       · ★**但同页机器块 `cal:CONSTRAINT_CROSSCHECK` (26 行 = 13 约束 × 2 轴) 逐格写的是** ★
★         ★**`套A孔位` = c1=否 / c3=否 / cls=都不触发 (★两轴都是「否」★)** ★ ⇒ ★**套A 根本不是 C1 触发的** ★
★         ⇒ ★**真数: C1 独有 4 条 (L链·V链·开口末端承接·板重) · C3 独有 3 条 (承载区邻近器件净空·板顶条带净空·
★           承载区框边净空) · 共用 3 条 (承载区外溢·承载区框边净空·配重偏移)·都不触发 5 条** ★
★       · ★**main 自己独立复算过 `holes_fit`**: c1_rows 288 档里 `holes_fit` = True 144 / None 144 ⇒
★         ★**False 零个** ⇒ ★**「套A 孔位在全部 C1 档里都还在框内 ⇒ True→True」逐字成立** ★
★         ⇒ ★**⇒ 机器块是对的, 散文那句「5 条 / 4 条」是叙述笔误** ★
★       · ★**★为什么这条必须留痕 (★不是吹毛求疵★)★**: ★**「板形杠杆一层一层死」这个结论本身不受影响**
★         (★分层归属仍成立: C1 死 V-A / C3 死 V-B / 共用 3 条★) ⇒ ★**但老板若照这句数去读「C1 有 5 条死因」
★         就与同页机器块打架** ⇒ ★**真相页的机器块是判据源, 散文是叙述 ⇒ 两者不一致时以机器块为准** ★
★         ⇒ ★**处置: 签收照签 (★判决与代价数全部经 main 独立复算通过★), 但把这条错记进台账 note_addendum
★           ⇒ 由 main 在【决策页】引用的地方用机器块那组真数, 不引这句散文数** ★
★   (2) ★**ISS-427 交卷页正文里出现的位号字符串, 曾把门禁链打成红 (★01:16:22 那次★)** ⇒ ★**已被 sw-lead
★       自己修掉 (01:17:16 文件 mtime)·本轮复跑 `gate_check.py` rc=0 ⇒ 已被消化** ★ ⇒ ★**留痕: 交卷页写位号
★       必须逐字抄盘面 (★铁律沿用★)★ ★
★★【★★ 铁律 ★★】★★
★   ① 零写板 / 零落表 / 零改既有闸判据 / 零改既有页面正文 / 零挂链 / 零外发 / **未代老板拍板**
★   ② CAS 守卫两层: ★写盘前【文件级 md5 对拍】(★防兄弟 job 并发写台账★) + 写回后【逐条条目 md5 对拍】
★      (★其余 420 条逐字不变★)
★   ③ 原子写 (★先写 .tmp 再 os.replace★) · 幂等 (★已 verified ⇒ 跳过★)
★   ④ ★**verify_by = main** (★修复人不能自验★)
★   ⑤ ★**零改别人的分片** (★mech.yaml / sw.yaml 本轮一字未动★)
★   ⑥ ★**ISS-425 (hw-lead) 仍在飞 ⇒ 本轮不签** (★其交卷页尚未落盘·见 §三★)
"""
import hashlib
import os
import shutil
import sys
import time

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
LOG = os.path.join(HERE, "issue_log.yaml")
STAMP = time.strftime("%Y%m%d_%H%M")
BAK = LOG + ".bak_%s_main_sign_iss426_427" % STAMP
VERIFY_DATE = "2026-11-30"

BOARD = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = "2026-11-06 07:07:17.362193413"

FIX_REF = ("main 2026-11-30 01:55 独立复核签收 (★零写板·零落表·零改既有闸判据·零改既有页面正文·"
           "零挂链·零外发·未代老板拍板·零写别的 agent 的分片★)")

NOTE_426 = (
    "★★2026-11-30 01:55 main 独立复核签收 (★追加式·老字一字未删★)★★\n"
    "★**本机实跑读数 (★零抄 agent 报告★)★**: ★**新闸 `MECH/check_optionc_c3_som_shift_struct_cost.py "
    "--selftest` rc=0 · 末行逐字 `ALL TESTS PASS`** (★反向 (a)~(h) 八条全真红·含「板 md5 改 ⇒ T7 红」★) · "
    "★**裸跑 rc=1** ⇒ 末段逐字 `verdict=NOT_ESTABLISHED rc=1 self_check_red=[]` · T1~T7 **全 ✅** "
    "⇒ ★**rc=1 = 【现状判决「C3 在结构侧不成立」】, 不是闸坏** (★机制: self_check_red=[]★) · "
    "真相页 71,981 B (md5 `a40a49a1c42d0bba1d824c66f0c627ac`) · 新闸 84,484 B (md5 `a9fefa24…`) · "
    "交卷页 17,945 B · `mech.yaml` 命中 `iss426_` 4 条 interface_claims + 2 条 artifacts (★分片 md5 写后 "
    "`7a311b41…` ⇒ 与交卷页声明逐字一致★) · 交卷页六块齐 (★Q1 六关键词逐条命中★) · 占位符 0 · 零挂链 (grep=0)\n"
    "★**★main 自己从板面现读复算 (★不用 agent 的数★)★**: ★`compat.read_board()` 只读解析现役板 ⇒ "
    "`J_SOM_P2` 座带 y **54.3900** (x 49.10..68.90) · `TP_CSI_D0_N` 焊盘 y **54.7500** ⇒ 净空 **0.3600** < "
    "CRIT **0.60** ⇒ **RED** ★逐字命中交卷页 §0-①★ ⇒ ★**main 自己把 Δy 六档下沿净空全算了一遍**: "
    "0.36 → **−1.64 / −3.64 / −2.24 / −4.24 / −4.89** (★Δy=+6 ⇒ −2.24 mm 实体重叠★) ⇒ "
    "★**「C3 可用下移量 = 0.00 mm」成立** ★\n"
    "★**★本单的实测结论 (进台账, 供老板拍 optionC 时引用★)★**: ★**C3 (SoM 承载区整体下移 y6→12) 在结构侧 = "
    "不成立 (零窗口)**: 甲乙两轴 × Δy∈{0,2,4,6,8,10} 共 12 档增量判据全红 ⇒ ★**第一断点 = 承载区↔邻近器件净空, "
    "基线就欠 0.24 mm** (0.36 < CRIT 0.60) ⇒ ★**可用下移量 = 0.00 mm**; 规格页要的 Δy=+6.00 会让净空变 "
    "**−2.24 mm (实体重叠)** · 乙轴另两条单调恶化 (承载区外溢 24.39→34.39 · 框边净空 −24.39→−34.39) · "
    "甲轴的板框级红 (盖板内腔 4.10<4.50 / V 链 −68.00 / L 链 −85.50) 与 Δy 逐字无关 ⇒ **C3 救不了甲族** ★\n"
    "★**★更上游的死结 (★比 C1/C3 都更上游·本单给的结构侧事实★)★**: ★**V 链要求板短边 ≤ 32.00 mm "
    "(38.00 − 6.00) 而 SoM 承载区本身高 46.78 mm ⇒ 46.78 > 32.00 ⇒ ★**只要是 SoM 承载区形态, 无论板框怎么变 "
    "(C1 加宽加高 / C2 加层 / C3 挪位), 它都进不了产品腔** ★ ⇒ ★**⇒ 板形杠杆在结构侧是一层一层死, 真正的杠杆在"
    "【形态】(SoM 承载区形态 vs SoC 直上板形态) —— 换不换形态是老板的产品决策, 本单一件没代拍** ★\n"
    "★**★★main 自己发现的一处【叙述笔误】(★如实留痕·签收不受影响★)★**: ★**真相页 §3.3 / §4.4 的散文写"
    "「C1 触发的 5 条 (…·套A) 全在 V-A」+「C3 触发的 4 条 (邻近器件净空·顶条带·框边净空) 全在 V-B」★ "
    "⇒ ★**但同页机器块 `cal:CONSTRAINT_CROSSCHECK` (26 行 = 13 约束 × 2 轴) 逐格写的是 `套A孔位` = c1=否 / "
    "c3=否 / cls=都不触发 (★两轴都是「否」·机器块由闸 T5 逐格验过★)** ⇒ ★**main 自己独立复算 `holes_fit`: "
    "c1_rows 288 档里 True 144 / None 144 ⇒ False 零个 ⇒ 「套A 孔位在全部 C1 档里都还在框内 ⇒ True→True」"
    "逐字成立** ★ ⇒ ★**⇒ 真数 = C1 独有 4 条 (L链·V链·开口末端承接·板重) · C3 独有 3 条 (承载区邻近器件净空·"
    "板顶条带净空·承载区框边净空) · 共用 3 条 (承载区外溢·承载区框边净空·配重偏移) · 都不触发 5 条** ★\n"
    "★**★⇒ 「C1 死 V-A / C3 死 V-B / 共用 3 条 / 一层一层死」这个结论本身不受影响 (★分层归属仍成立★) ⇒ "
    "但真相页的机器块是判据源、散文是叙述 ⇒ 两者不一致时以机器块为准 ⇒ ★**main 在决策页引用时用机器块那组真数, "
    "不引这句散文数** ★ (★已在 main 自己的 pm.yaml 登记一条 need 留痕★) ★\n"
    "★**边界双证**: ★**板三证逐字未动 (md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime "
    "2026-11-06 07:07:17.362193413 ⇒ 24 天)** ★ · 网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…` 三 md5 "
    "未变 ⇒ **零落表** ⇒ **零写板** ★ · ★**零挂链** (grep=0) · ★**mech.yaml 本轮一字未动** ★\n"
    "★**签收后**: ★mech-lead 槽位**已释放**"
)

NOTE_427 = (
    "★★2026-11-30 01:55 main 独立复核签收 (★追加式·老字一字未删★)★★\n"
    "★**本机实跑读数 (★零抄 agent 报告★)★**: ★**新闸 `SW/tools/check_sw_unc45_unjudgeable_closure.py "
    "--selftest` rc=0 · 末行逐字 `ALL TESTS PASS`** (★反向 7 条全真红·含「板 md5 改掉 ⇒ T6 必须红」★) · "
    "★**裸跑 rc=0** (★绿着才传递信息★) · T1~T6 **全 ✅** · 末段逐字「SW 侧完全可收 = 4 条 (7) · 条件式可收 = "
    "7 条 · 完全不可收 = 0 条」⇒ ★**关键那个数 = 4 / 11** ★ · 真相页 87,741 B (md5 "
    "`f4677395db930ca96c23e0fc8afda01f`) · 新闸 33,702 B (md5 `4b41a69f…`) · 交卷页 38,440 B · "
    "`sw.yaml` 命中 `iss427_` 3 处 (★1 interface_claims + 1 needs_from + 2 artifacts★) ⇒ ★**分片 md5 = "
    "`e819f6a1c946e034306c6b79642487c7` ⇒ 与交卷页声明逐字一致** ★ · 交卷页六块齐 (★Q1 六关键词逐条命中★) · "
    "占位符 0 · 零挂链 (grep=0)\n"
    "★**★main 自己复核了它三个最硬的发现 (★零抄报告★)★**: ★\n"
    "★**(a) `ID_DETECT_0/1` 的终点 = SARADC 不是 GPIO** ⇒ ★**main 自己打开 SoM 球位表逐字核**: "
    "`HW/PCB/FET3572C_PIN_TABLE.csv:33` = `P1,32,1AE19,SARADC_VIN2_HW_ID,——,1.8V` · `:37` = "
    "`P1,36,1AD17,SARADC_VIN4,——,1.8V` ⇒ ★**gpio 列 = `——` ⇒ 不可 mux** ★ ⇒ ★**「网表语义写错了 (写的是 GPIO "
    "编码 2 位 / 电平 3.3V)」这条成立** ★ ⇒ ★**main 自己核过压那条**: `HW/netlist_v1.csv:195/199` = R_PU_ID0/1 "
    "**10k 上拉到 VDD_3V3_IO** ⇒ 把 1.8V 域 ADC 拉到 3.3V ⇒ ★**过压** ★ (★AVDD18 上限 1.8V·官方 Table 3-16·"
    "本单[媒体]级·main 未独立取官网原文★) ★\n"
    "★**(b) 「5 条不可判」这个数本身已过期** ⇒ ★**main 自己打开落桶脚本逐字核**: "
    "`logs/iss322/scripts/build_table45.py` L83~L93 = ★**硬编码 `PENDING` 字典**★ (★5 条: BAT_DET / "
    "LIGHT_5V / PWR_GOOD / LED_G_D / LED_G★) ⇒ ★**没跟上 2026-11-17 09:49 那次落表** ★ ⇒ ★**main 核 BAT_DET**: "
    "`DECISION_PENDING_2026-11-16.md:16` = A1 拍 **E** (100k+60k+100nF) + `HW/BOM_v1.csv:86/87` = "
    "R_BAT_DET_1 **100k 必装** / R_BAT_DET_2 **60k 必装** ⇒ ★**A1 已落表** ★ ⇒ ★**main 核 PWR_GOOD**: "
    "`HW/netlist_v1.csv:59` 逐字「★**ISS-283 · G-1 裁决 (2026-11-17 09:49 老板拍板「写法 A」**★: DMP3098L "
    "厂商引脚序 **1=G / 2=S / 3=D**」★ ⇒ ★**W-4/G-1 已落表** ★ (★hw.yaml `g1_q_pg_land_writestyle_a` 逐字"
    "「已由老板 2026-11-17 09:49 拍板 (写法 A) 并真落表」★)\n"
    "★**(c) `LED_G` 的死因归属该从 MECH 改到 hw-lead** ⇒ ★**本单实测 0.200mm 掐口在 `J_SOM_P4` 的 0.40mm 针距上 "
    "⇒ 挪 D_LED_G 解不了** ★ (★归属判断本单自证·main 本轮未独立复算该几何★)\n"
    "★**★本单的实测结论 (进台账, 供老板拍 C4 时引用★)★**: ★**45 条 unc 里那 12 行「不可判」(5 条 C4 不可判 + 7 条"
    "固件侧不可判 · `LED_G` 两张表都有 ⇒ 11 个唯一网名) 里, SW 侧【完全自己收掉】= 4 条 (`BAT_DET` / `PWR_GOOD` / "
    "`ID_DETECT_0` / `ID_DETECT_1`) · 条件式可收 = 7 条 · 完全收不掉 = 0 条** ★ ⇒ ★**⇒ 「C4 卡在 5 条不可判」"
    "这句话今天已经变成「C4 卡在 3 个不同的人身上」(hw-lead 侧 3 / 老板待拍 3 / 产品决策 1) ⇒ ★**且其中 2 条的"
    "死因是【过期登记】而不是真死因** ★ ⇒ ★**⇒ C4 的清单本身需要重跑落桶 (★归 main 地界·见 §B7 六问①★)★ ★\n"
    "★**★本单留的一条硬事实 (★进台账·供改板那一趟引用★)★**: ★**`ID_DETECT_0/1` 的网表语义写错了 (GPIO 编码 2 位 "
    "/ 电平 3.3V) ⇒ 终点实为 SoC 的 SARADC 通道 (1.8V 域) ⇒ 编码网络要重做 (10k 上拉 + 0Ω 跳线只有 2 态) + "
    "过压风险** ★ ⇒ ★**⇒ 这两条要进「板只改一次」那一趟的板侧清单 (★网表/BOM 的活·归 hw-lead·main 未代拍★)★ ★\n"
    "★**★main 留痕的一处 (★已消化·但铁律沿用★)★**: ★**ISS-427 交卷页正文里出现的位号字符串, 01:16:22 曾把门禁链"
    "打成红 (★`J_BOOM` ⇒ 板面真名 `J_BOOT1`·sw-lead 自己 01:17:16 修掉·本轮复跑 gate_check rc=0★) ⇒ "
    "★**交卷页写位号必须逐字抄盘面** ★ ★\n"
    "★**边界双证**: ★**板三证逐字未动 (md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime "
    "2026-11-06 07:07:17.362193413 ⇒ 24 天)** ★ · 三表 md5 未变 ⇒ **零落表 ⇒ 零写板** ★ · ★**零挂链** (grep=0) · "
    "★**ISS-424 已签收件逐字未动** (★真相页 md5 `36ac2890…` + 其闸 md5 `1d0088d3…`·与交卷页声明一致★) · "
    "★**sw.yaml 本轮一字未动** ★\n"
    "★**签收后**: ★sw-lead 槽位**已释放**"
)

SIGN = {
    "ISS-426": NOTE_426,
    "ISS-427": NOTE_427,
}


def canon(item):
    return yaml.safe_dump(item, allow_unicode=True, sort_keys=False, width=100)


def entry_md5(it):
    return hashlib.md5(canon(it).encode("utf-8")).hexdigest()


def file_md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def board_state():
    st = os.stat(BOARD)
    with open(BOARD, "rb") as f:
        h = hashlib.md5()
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest(), st.st_size, st.st_mtime


def main() -> int:
    md5, size, mtime = board_state()
    if md5 != BOARD_MD5 or size != BOARD_SIZE:
        print("★板指纹变了 ⇒ 中止签收 (md5=%s size=%s)" % (md5, size), file=sys.stderr)
        return 2

    with open(LOG, encoding="utf-8") as f:
        log = yaml.safe_load(f)
    issues = log.get("issues", log) if isinstance(log, dict) else log
    if isinstance(issues, dict):
        issues = list(issues.values())
    have = {it.get("id") for it in issues if isinstance(it, dict)}
    before = {it.get("id"): entry_md5(it) for it in issues if isinstance(it, dict)}
    before_file = file_md5(LOG)
    print("★CAS 读入: issue_log md5=%s · %d 条" % (before_file[:12], len(issues)))

    for iid in SIGN:
        if iid not in have:
            print("★签收目标不存在: %s ⇒ 中止" % iid, file=sys.stderr)
            return 2

    signed, skipped = [], []
    for iid, note in SIGN.items():
        for it in issues:
            if not isinstance(it, dict) or it.get("id") != iid:
                continue
            if it.get("status") == "verified" and it.get("verify_date"):
                skipped.append(iid)
                break
            it["status"] = "verified"
            it["verify_by"] = "main"
            it["verify_date"] = VERIFY_DATE
            it["fix_ref"] = FIX_REF
            it["note_addendum"] = note
            signed.append(iid)
            break

    if not signed:
        print("★零写入 (幂等): 已签 %s" % skipped)
        return 0

    # CAS 守卫 ②: 逐条条目 md5 对拍 (其余条目必须逐字不变)
    after = {it.get("id"): entry_md5(it) for it in issues if isinstance(it, dict)}
    drift = [i for i, h in before.items() if i not in set(signed) and after.get(i) != h]
    if drift:
        print("★CAS 守卫失败: %d 条既有条目被改动 ⇒ 中止 (id: %s)" % (len(drift), drift[:5]), file=sys.stderr)
        return 3

    # CAS 守卫 ①(续): 写盘前再对拍一次 (防兄弟 job 并发写台账)
    if file_md5(LOG) != before_file:
        print("★CAS 文件级对拍失败: 台账在读入后被改过 ⇒ 中止 (不覆盖)", file=sys.stderr)
        return 3

    shutil.copy2(LOG, BAK)
    tmp = LOG + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        yaml.safe_dump(log, f, allow_unicode=True, sort_keys=False, width=100)
    os.replace(tmp, LOG)

    with open(LOG, encoding="utf-8") as f:
        chk = yaml.safe_load(f)
    ci = chk.get("issues", chk) if isinstance(chk, dict) else chk
    if isinstance(ci, dict):
        ci = list(ci.values())
    st = {it.get("id"): it.get("status") for it in ci if isinstance(it, dict)}
    bad = [i for i in signed if st.get(i) != "verified"]
    if bad:
        shutil.copy2(BAK, LOG)
        print("★落盘自检失败 ⇒ 已回滚: %s" % bad, file=sys.stderr)
        return 4

    md5b, sizeb, _ = board_state()
    if md5b != BOARD_MD5 or sizeb != BOARD_SIZE:
        shutil.copy2(BAK, LOG)
        print("★签收后板指纹变了 ⇒ 已回滚", file=sys.stderr)
        return 4

    print("✅ 签收 %d 条 (status=verified): %s (跳过已签: %s)" % (len(signed), signed, skipped))
    print("✅ CAS 逐条对拍: 其余 %d 条逐字不变 ✔ · 备份 %s" % (len(before) - len(signed), os.path.basename(BAK)))
    print("✅ 板三证签收前后一致: md5=%s size=%d" % (md5b, sizeb))
    return 0


if __name__ == "__main__":
    sys.exit(main())
