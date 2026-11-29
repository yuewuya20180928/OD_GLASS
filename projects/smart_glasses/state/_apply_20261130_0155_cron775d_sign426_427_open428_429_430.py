#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★_apply_20261130_0155_cron775d_sign426_427_open428_429_430.py★

★**job**: cron `775d9893` (ARS45 继续执行后继计划) · 2026-11-30 01:5x
★**做什么**:
  ① 签收 ISS-426 (mech-lead · C3 结构侧代价) + ISS-427 (sw-lead · unc45 不可判条 closure) 两条
     (★main 本机独立复核签收·零抄任何 agent 报告★)
  ② 新开 ISS-428 (sw-lead) / ISS-429 (mech-lead) / ISS-430 (hw-lead) 三条

★**签收依据 (★本机实跑, 零抄任何 agent 报告★)**:
  ★ ISS-426: ★**新闸 `MECH/check_optionc_c3_som_shift_struct_cost.py --selftest` rc=0 · 末行逐字 `ALL TESTS PASS`**
    (★反向 (a)~(h) 八条全真红·含零挂链自证 (g)★) · ★**裸跑 rc=1** ⇒ ★**红的是现状判决本身:
    「C3 在结构侧【不成立】(无窗口)」** (★机制: 承载区↔邻近器件净空 与 承载区外溢 两档同时红 ⇒ 结构侧无任何手段能让它转绿★)
    · 真相页 `MECH/BOARD_ONEPASS_OPTIONC_C3_SOM_SHIFT_STRUCT_COST.md` 71,981 B ·
    新闸 84,484 B · 交卷页 17,945 B · `mech.yaml` 880,827 B · 零挂链 ★
  ★ ISS-427: ★**新闸 `SW/tools/check_sw_unc45_unjudgeable_closure.py --selftest` rc=0 · 末行逐字 `ALL TESTS PASS`**
    (★反向 (a)~(f) 六条全真红·含「板 md5 改掉 ⇒ T6 必须红」与端到端变异✓★) · ★**裸跑 rc=0 · T1~T6 全绿** ·
    真相页 87,741 B / md5 `f4677395db930ca96c23e0fc8afda01f` · 新闸 33,702 B / md5 `4b41a69fa811c1c948244abf8be33994` ·
    `sw.yaml` 859,054 B / md5 `e819f6a1c946e034306c6b79642487c7` · 交卷页 38,440 B / md5 `492284ea6843502393f5df7296031882` ·
    零挂链 ★
  ★ **板三证**: md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime 2026-11-06 07:07:17.362193413
    ⇒ ★**逐字节未动 (24 天)** ★ · 三表 md5 未变 ⇒ ★**零写板 · 零落表** ★
  ★ **★main 本轮另落一处 (追加式·老字一字未删·带自动回滚守卫)★**:
    ★**ISS-427 的 §5 建议追加块已落进 ISS-424 已签收页** ⇒ md5 `36ac2890…` (119,999 B) → ★**`8d40e575f3802e5016eada6aa78986ff` (136,139 B)** ★
    ⇒ 落地前 `SW/tools/check_sw_unc45_fw_usage.py` rc=0 (T1~T6 全绿) · ★**落地后仍 rc=0 (T1 45 行覆盖度仍绿 · T3 阳性对照 169/169/169)** ★
    ⇒ ★**main 对 ISS-427 §B5-11 的点头 = 以 ISS-424 §4-1 判据为准 ⇒ 4 行 (SPI_*_BOOT ×3 + KEY_CAM) 方向「可布→不可判」采纳 (口径自洽修正·非代拍·4 行仍全带条件式)★**

★**新开 3 条的依据 (★本机实读, 零抄报告★)**:
  ① `state/advance.py --json` ⇒ internal **0** (三条在飞: ISS-425 hw-lead / ISS-426 mech-lead / ISS-427 sw-lead 都还在 fixing)
  ② ★**ISS-426 签收后 C3 结构侧判死 ⇒ 老板 optionC 只剩 C2 与 C4 ⇒ 而 C2 的规格原文「4→6」与板面实测 8 铜层冲突 ⇒ C2 的结构侧代价至今没人算过 ⇒ 这就是 ISS-429** ★
  ③ ★**ISS-427 签收后 C4 那张清单的 12 行全部有建议桶值 ⇒ 但「死因源写死在 `logs/iss322/scripts/build_table45.py` 的硬编码 PENDING 字典里」这个病根还在 ⇒ 这就是 ISS-428** ★
  ④ ★**ISS-426 交卷页 B6-6 登记的真源↔板面打架 (`SOM_AREA` y→56.00 vs `TP_CSI_*` 焊盘带 54.75..55.65 重叠 1.25 mm) ⇒ 改它 = 动板 ⇒ 必须排进「板那一趟」⇒ 这就是 ISS-430** ★

★**铁律**:
  ① 零写板 / 零落表 / 零改既有闸 / 零改既有页正文 / 零挂链 / 零外发 / 未代老板拍板
  ② CAS 守卫: 除这 2 条签收 + 3 条新增外, 其余全部条目逐条 yaml 序列化 md5 必须逐字不变
  ③ 原子写: 先写 .tmp 再 os.replace
  ④ 幂等: 已存在 ⇒ 跳过
"""
import hashlib
import os
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "issue_log.yaml")
BRIEFS = os.path.join(HERE, "dispatch_briefs")
RAISED = "2026-11-30"
DUE = "2026-12-02"
VERIFY_DATE = "2026-11-30"

# ==================================================================================
# ★★A 段: 签收 2 条 (★main 本机独立复核读数·零抄 agent 报告★)
# ==================================================================================
SIGN = {
    "ISS-426": {
        "fix_ref": ("main 2026-11-30 01:5x 独立复核签收 (★零写板·零落表·零改既有闸判据·零改既有页面正文·零挂链·零外发·"
                    "未代老板拍板★)"),
        "note_addendum": (
            "★★2026-11-30 01:5x main 独立复核签收 (★追加式·老字一字未删★)★★\n"
            "★**本机实跑读数 (★零抄 agent 报告★)★**: ★**新闸 `MECH/check_optionc_c3_som_shift_struct_cost.py --selftest` "
            "rc=0 · 末行逐字 `ALL TESTS PASS`** (★反向 (a)~(h) 八条全真红·含零挂链自证 (g)·含「顶条带照抄 3.56 ⇒ T6 红」(h)★) · "
            "★**裸跑 rc=1** ⇒ ★**红的是现状判决本身: 「C3 在结构侧【不成立】(无窗口)」** (★机制: 承载区↔邻近器件净空 与 "
            "承载区外溢 两档同时红 ⇒ 板框/腔体是上游约束 ⇒ 结构侧无任何手段能让它转绿★) · 真相页 "
            "`MECH/BOARD_ONEPASS_OPTIONC_C3_SOM_SHIFT_STRUCT_COST.md` 71,981 B · 新闸 84,484 B · 交卷页 17,945 B · "
            "`mech.yaml` 880,827 B · 零挂链 (`grep -c` = 0) ★\n"
            "★**★本单的实测结论 (进台账, 供老板拍 optionC 时引用)★**: ★**C3 (SoM 下移 y 6→12 + 顶条带 3.56→~9mm) 在结构侧 = 不成立** "
            "⇒ ★**与 ISS-423 的 C1 判死是同一类结论 (方向相反 / 上游约束, 不是窗口窄)** ★ ⇒ ★**⇒ 老板 optionC 的板形杠杆现在只剩 C2** "
            "(★而 C2 的规格原文「层数 4→6」与板面实测 8 铜层 (内层 6) 冲突 ⇒ 正确口径 = 加内层 8→10 / 6→8 ⇒ 结构侧代价至今没人算过 "
            "⇒ 已立 ISS-429 给 mech-lead★) ⇒ 其余只剩 C4 (分级放行·清单已通)** ★\n"
            "★**★两条必须转达的实测事实★**: ① ★**ISS-426 交卷页 B6-6 登记了一条真源↔板面打架: `SOM_AREA` 真源框 (y→56.00) 与 "
            "`TP_CSI_*` 焊盘带 (54.75..55.65) 重叠 1.25 mm** ⇒ ★**改 `state/gen_pcb_netlist_board.py` 的 `SOM_AREA` = 动板 (硬红线) "
            "⇒ main 已立 ISS-430 (owner=hw-lead) 排进「板那一趟」** ★ ② ★**「配重偏移」的机器阈值全仓没有 (M-B10 标 [0数据]) ⇒ "
            "本闸只给数不判红 (自造阈值 = 假闸) ⇒ 该阈值归 main → boss** ★\n"
            "★**边界双证**: ★**板三证逐字未动 (24 天)** ★ · 三表 md5 未变 ⇒ **零落表 ⇒ 零写板** ★\n"
            "★**签收后**: ★mech-lead 槽位**已释放** ⇒ ★**main 已派 ISS-429 (C2 加内层的结构侧代价 + 关掉过期待拍项 iss324 + 核对 SOM_AREA 重叠)** ★"),
    },
    "ISS-427": {
        "fix_ref": ("main 2026-11-30 01:5x 独立复核签收 (★零写板·零落表·零改既有闸判据·零改既有页面正文·零挂链·零外发·"
                    "未代老板拍板★)"),
        "note_addendum": (
            "★★2026-11-30 01:5x main 独立复核签收 (★追加式·老字一字未删★)★★\n"
            "★**本机实跑读数 (★零抄 agent 报告★)★**: ★**新闸 `SW/tools/check_sw_unc45_unjudgeable_closure.py --selftest` rc=0 · "
            "末行逐字 `ALL TESTS PASS`** (★反向 (a)~(f) 六条全真红·含「板 md5 改掉 ⇒ T6 必须红」与两条端到端变异✓★) · "
            "★**裸跑 rc=0 · T1~T6 全绿** (★T1 = 12 行 (5+7) / 11 个唯一网名与真相页 §2/§3 一致 · T5 = 阳性对照 BAT_DET 实测命中 163 行 ⇒ "
            "零引用结论可信★) · 真相页 `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` 87,741 B / md5 "
            "`f4677395db930ca96c23e0fc8afda01f` · 新闸 33,702 B / md5 `4b41a69fa811c1c948244abf8be33994` · `sw.yaml` 859,054 B / md5 "
            "`e819f6a1c946e034306c6b79642487c7` · 交卷页 38,440 B / md5 `492284ea6843502393f5df7296031882` · 零挂链 ★\n"
            "★**★本单的实测结论 (进台账, 供老板拍 C4 时引用)★**: ★**12 行 (5 条 C4 不可判 + 7 条固件侧不可判 · `LED_G` 两张表都出现 ⇒ "
            "11 个唯一网名) 里 SW 侧完全可收 = 4 条 (`BAT_DET` `PWR_GOOD` `ID_DETECT_0` `ID_DETECT_1`) · 条件式可收 = 7 条 · "
            "完全不可收 = 0 条 ⇒ 关键数 = 4 / 11** ★ ⇒ ★**⇒ C4 那张清单今天【不再是卡在 5 条不可判】, 它卡在 3 个不同的死因上: "
            "2 条【旧登记】+ 2 条【自研究新收】+ 5 条【真死因在别人手里】(hw-lead 2 条 / 老板 3 条 / 产品 1 条) ⇒ ⇒ 5 条 C4 不可判今天"
            "全部可以给出【建议桶值】, 只是其中 3 条带条件** ★ ⇒ ★**3 条旧登记的根因 = `logs/iss322/scripts/build_table45.py` L83~L93 用了一张"
            "硬编码 `PENDING` 字典, 死因写死在源码里 ⇒ 「5 条不可判」这个数继续骗人 ⇒ 已立 ISS-428 给 sw-lead 去硬编码** ★\n"
            "★**★自研究查实的两条 (★证据等级 [媒体]+[实测]★)★**: ★**`ID_DETECT_0` = `J_SOM_P1.pin32` = `SARADC_VIN2_HW_ID` · "
            "`ID_DETECT_1` = `J_SOM_P1.pin36` = `SARADC_VIN4` (SoM 引脚表 `gpio` 列 = `——` ⇒ 不可 mux) ⇒ 终点不是 GPIO 是 SoC 的 SARADC 通道** "
            "⇒ ★**死因从「零数据」变成「网表语义写错了 (GPIO/3.3V) + 编码网络要重做 (10k 上拉把 1.8V 域 ADC 拉到 3.3V = 过压, 官方 Table 3-16)」** "
            "⇒ ★**⇒ 板那一趟的板侧清单必须加: `R_PU_ID0/1` + `R_ID_JMP0/1` 的编码方案改 0~1.8V 分压码** ★\n"
            "★**★★main 本轮已落的一处 (★追加式·老字一字未删·带自动回滚守卫★)★★**: ★**ISS-427 §5 建议追加块已落进 ISS-424 已签收页** "
            "⇒ md5 `36ac28907c8e729ce700f5819bebf8b2` (119,999 B) → ★**`8d40e575f3802e5016eada6aa78986ff` (136,139 B)** ★ ⇒ "
            "落地前 `SW/tools/check_sw_unc45_fw_usage.py` rc=0 (T1~T6 全绿) · ★**落地后仍 rc=0 (T1 45 行覆盖度仍绿 · T3 阳性对照 169/169/169)** ★ "
            "⇒ ★**main 对 §B5-11 的点头 (★口径自洽修正·不是替老板拍板★): ISS-424 §4-1 判据与 §4-2 现值不自洽 ⇒ 以 §4-1 为准 ⇒ 4 行 "
            "(`SPI_SCLK_BOOT` `SPI_MOSI_BOOT` `SPI_MISO_BOOT` `KEY_CAM`) 的桶值方向「可布 → 不可判」予以采纳; ★**但这 4 行的最终值仍是老板的** "
            "(等 `q3_storage_and_audio` 与「CAM 键做不做」拍完 ⇒ 按条件式改回) ⇒ `c4_disposition` 一律留空 = 老板未拍 ★**\n"
            "★**★签收后派活**: ★**ISS-428 (sw-lead): 死因源去硬编码 (新生成器·老证据脚本一字不改) + 更新 ISS-427 闸的 ISS-424 页 md5 常量 + "
            "45 行终稿桶值 (4 行带条件式) + 交卷** ★\n"
            "★**边界双证**: ★**板三证逐字未动 (24 天)** ★ · 三表 md5 未变 ⇒ **零落表 ⇒ 零写板** ★\n"
            "★**签收后**: ★sw-lead 槽位**已释放** ⇒ ★**main 已派 ISS-428** ★"),
    },
}

# ==================================================================================
# ★★B 段: 新开 3 条
# ==================================================================================
NEW = [
    {
        "id": "ISS-428",
        "owner": "sw-lead",
        "severity": "high",
        "brief_file": "ISS-428_sw_c4_bucket_source_dedup.md",
        "title": ("★★[★新主线·PCB 线·SW 侧·纯查证+纯分析+新建真相页+新建机器闸+本闸常量更新·零写板·零落表] C4 45 行表的【死因源去硬编码】"
                  "(★`logs/iss322/scripts/build_table45.py` L83~L93 硬编码 PENDING 字典) + 追加块落地后复核 + 45 行终稿桶值★★"),
        "desc": ("★**本单的核心问题**: ★**「C4 那张 45 行表的【死因】能不能不再写死在源码里?」** ★\n"
                 "★**为什么现在问**: ★**ISS-427 (main 已签收) 实测出 5 条 C4「不可判」里有 3 条是【过期登记】 (`BAT_DET` ← A1=V-3 已落表 · "
                 "`PWR_GOOD` ← W-4=G-1 已落表 · `LED_G_D` ← main 11-25 裁「假设 B 位置不动」) ⇒ 根因 = 落桶脚本把死因写死在硬编码字典里 ⇒ "
                 "⇒ 「5 条不可判」这个数继续骗人 ⇒ 老板拍 C4 定稿时会被这个数误导** ★\n"
                 "★**本单还要做的两件 (★main 已落地的一块带来的收尾★)★**: ① ★**main 已把 ISS-427 §5 追加块落进 ISS-424 已签收页 "
                 "(新 md5 `8d40e575f3802e5016eada6aa78986ff` · 136,139 B · 落地前后 `SW/tools/check_sw_unc45_fw_usage.py` 都 rc=0) ⇒ "
                 "本单必须更新 `SW/tools/check_sw_unc45_unjudgeable_closure.py` 里钉的 ISS-424 页 md5 常量并复跑** ★ ② ★**产出 45 行终稿桶值** "
                 "(★4 行 `SPI_*_BOOT` ×3 + `KEY_CAM` 必须是「不可判 + 条件式」· 等老板拍 `q3_storage_and_audio` 与「CAM 键做不做」⇒ 一件不许代拍★) ★\n"
                 "★**交付四件**: ① 真相页 `SW/BOARD_ONEPASS_C4_BUCKET_SOURCE_DEDUP.md` ② 新生成器 `SW/tools/build_c4_bucket_table.py` "
                 "(★带 `--selftest` ≥6 条反向用例★ · ★`logs/iss322/scripts/build_table45.py` 是历史证据脚本 ⇒ 一个字不许改★) "
                 "③ 更新后的闸 (★只改 md5 常量这一处 ⇒ 贴 diff 证明★) ④ 交卷页 + 自有分片"),
        "need_keys": ["iss428_bucket_source_dedup", "iss428_45row_final_buckets",
                      "iss428_iss427_gate_const_update", "iss428_append_block_recheck"],
        "note": ("★**2026-11-30 01:5x cron 775d9893 (ARS45 继续执行后继计划) 新开** (★铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口★)\n"
                 "★**开单依据 (本机实读 + 本机实算, 零抄报告)★**: ① `state/advance.py --json` ⇒ internal **0** "
                 "② ★**ISS-427 (main 已签收) 的实测结论: 3 条「不可判」是过期登记 · 根因 = 硬编码 PENDING 字典** "
                 "③ ★**main 已把 ISS-427 §5 追加块落进 ISS-424 已签收页 (新 md5 `8d40e575f3802e5016eada6aa78986ff`) ⇒ 本闸常量必须更新** "
                 "④ ★**sw-lead 槽位刚释放 (ISS-427 01:25 交卷)**\n"
                 "★**性质**: ★**纯查证 + 纯分析 + 新建真相页 + 新建生成器 + 本闸常量更新** ★ ⇒ ★**零写板 · 零落表 · 零改既有闸判据 · "
                 "零改 ISS-424 已签收页正文 · 零固件改动 · 零挂链 · 零外发 · 不代拍 · 不自签** ★"),
    },
    {
        "id": "ISS-429",
        "owner": "mech-lead",
        "severity": "high",
        "brief_file": "ISS-429_mech_optionc_c2_layer_cost.md",
        "title": ("★★[★新主线·PCB 线·MECH 侧·纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表] 方案 C2 (★加内层 8→10 铜层 / 6→8 内层★) "
                  "的结构侧代价 (★板厚档 → 腔体/检修口净空 → ISS-126 联动★) + 关掉过期待拍项 `iss324` + 核对 `SOM_AREA` 重叠★★"),
        "desc": ("★**本单的核心问题**: ★**「按【加内层】这个正确口径算下去, 板厚档落在哪一档, 检修口净空还过不过 4.50, 腔体/承载区余量会不会被顶破?」** ★\n"
                 "★**为什么现在问 (★本机实读·零抄报告★)★**: ★**老板 optionC 待拍项 (due 2026-11-30 = 今天) 的选项集连变两次** ★ ⇒ "
                 "★**C1 (板加宽) 已由 ISS-423 判死 (结构侧) · C3 (SoM 下移) 已由 ISS-426 判死 (结构侧)** ★ ⇒ ★**⇒ 板形杠杆只剩 C2, "
                 "而 C2 的规格原文「层数 4→6」与板面实测 (8 铜层 = 6 内层, `HW/PCB/STACKUP.md:6`) 冲突 ⇒ 正确口径 = 加内层 8→10 / 6→8 "
                 "⇒ 结构侧代价至今没人算过 ⇒ 这就是本单** ★\n"
                 "★**★必须给老板的三个数 (★给数不拍板★)★**: ① ★**加 2 内层 ⇒ 成品板厚档 ⇒ 检修口净空 = ? (ISS-126 联动: 现行只有 4.90 那一档过, "
                 "1.22mm 档 4.48 破 4.50 硬要求) ⇒ 逐档算** ★ ② ★**加内层能不能让任何一条结构侧红线转绿 (若不能 ⇒ 就写「C2 在结构侧同样无窗口」)** ★ "
                 "③ ★**「不加内层 + 把 10 条 SRC 腿换到现有内层」的结构侧代价是不是 0 (⇒ 那就是老板的低成本选项)** ★\n"
                 "★**附带两件小事 (★main 地界: main 不写别人的分片 ⇒ 这两件由 mech-lead 自己动手★)★**: "
                 "Q2 ★**关掉自己分片里的过期待拍项 `iss324_d_led_g_placement_decision` (★位置半已被 main 2026-11-25 裁「假设 B」锁死 · "
                 "ISS-427 实测 `LED_G` 真死因在 `J_SOM_P4` 0.40mm 针距 ⇒ 归 hw-lead 逃逸策略 ⇒ 「落哪个点」的问法已失效★ ⇒ 保留 key 不删 + "
                 "标 closed + 写清理由与残余去向)** ★ Q3 ★**核对 `SOM_AREA` 真源框 (y→56.00) 与 `TP_CSI_*` 焊盘带 (54.75..55.65) 重叠 1.25 mm "
                 "的结构侧影响 (★只给数·不许改 `state/gen_pcb_netlist_board.py`★)** ★\n"
                 "★**交付四件**: ① 真相页 ② 新闸 (≥6 条反向用例的 `--selftest`) ③ 交卷页 B0~B6 (★标题逐字用 main 的 Q1 六关键词★) "
                 "④ 自有分片 (走 `state/frag_write.py` 原子写)"),
        "need_keys": ["iss429_c2_layer_thickness_impact", "iss429_iss126_clearance_link",
                      "iss429_close_iss324_stale_need", "iss429_som_area_overlap_struct_impact"],
        "note": ("★**2026-11-30 01:5x cron 775d9893 (ARS45 继续执行后继计划) 新开** (★铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口★)\n"
                 "★**开单依据 (本机实读 + 本机实算, 零抄报告)★**: ① `state/advance.py --json` ⇒ internal **0** "
                 "② ★**ISS-426 (main 已签收) 实测: C3 在结构侧【不成立】⇒ 老板 optionC 只剩 C2 与 C4** "
                 "③ ★**C2 的规格原文「层数 4→6」与板面实测 8 铜层冲突 (ISS-423 Q7 逐字指出)** ⇒ 正确口径没人算过代价 "
                 "④ ★**ISS-426 交卷页 B6-6 的真源↔板面打架 (SOM_AREA 重叠 1.25mm) 与过期待拍项 `iss324` 都指向 mech-lead**\n"
                 "★**性质**: ★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸 (+ 自己分片里的旧待拍项关闭)** ★ ⇒ ★**零写板 · 零落表 · "
                 "零改板框权威表 · 零改结构真源 · 零改既有闸判据 · 零挂链 · 零外发 · 不代拍 · 不自签** ★"),
    },
    {
        "id": "ISS-430",
        "owner": "hw-lead",
        "severity": "medium",
        "brief_file": "ISS-430_hw_som_area_overlap.md",
        "title": ("★★[★新主线·PCB 线·HW 侧·登记+纯查证+纯分析·零写板·零落表] `SOM_AREA` 真源框 (y→56.00) 与 `TP_CSI_*` 焊盘带 "
                  "(54.75..55.65) 重叠 1.25 mm ⇒ 排进「板那一趟」(★板只改一次★)★★"),
        "desc": ("★**本单的核心问题**: ★**「这 1.25 mm 重叠在【板面侧】到底是什么? 是 (a) 纯真源框画大了 (板面铜面没问题) 还是 (b) 板面上真有一块铜压在 "
                 "`TP_CSI_*` 焊盘带里? 修哪一边?」** ★\n"
                 "★**为什么现在问 (★本机实读·零抄报告★)★**: ★**ISS-426 (main 已签收) 交卷页 B6-6 逐字登记了这条真源↔板面打架** ★ ⇒ "
                 "★**改 `state/gen_pcb_netlist_board.py` 的 `SOM_AREA` = 动板 = 硬红线 ⇒ 必须排进「板那一趟」(★板只改一次: 位号改名 + 板侧同步 "
                 "B-1~B-8 + 布局修正 + 布线 45→0 + Gerber/投产包重出★) ⇒ 现在先把它算清楚, 别到那一趟才发现** ★\n"
                 "★**本单要交的**: ① 板面实读证据 (pad 坐标 + 铜面 + 真源框, 带图元锚/行号) ② 三个修法 (改真源 / 改板面 / 记成已知偏差) 的代价对照 "
                 "③ 落进「板那一趟」时要动哪几件产物的清单 ④ 交卷页 + 新闸 + 自有分片\n"
                 "★**★不许现在动板 (★硬红线★)★**: 本单只出「逐字改法建议 + 改完会动到哪几件产物」的清单 ⇒ 落到板面要等「板那一趟」★\n"
                 "★**★建议把 ISS-424/ISS-427 里那几条板侧动作 (5V 源 / `Q_PG` 三根线按写法 A 重画 / `ID_DETECT` 编码网络改 0~1.8V 分压码 / "
                 "`LED_G` 逃逸策略) 一并写成「板那一趟板侧清单」的同一份真源清单 (★这是建议, 拍不拍由 main/boss 定★)★"),
        "need_keys": ["iss430_som_area_overlap_board_side", "iss430_three_fix_options",
                      "iss430_reboard_trip_artifact_list"],
        "note": ("★**2026-11-30 01:5x cron 775d9893 (ARS45 继续执行后继计划) 新开** (★铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口★)\n"
                 "★**开单依据 (本机实读, 零抄报告)★**: ① `state/advance.py --json` ⇒ internal **0** "
                 "② ★**ISS-426 交卷页 B6-6 逐字登记 `SOM_AREA` 真源框 (y→56.00) 与 `TP_CSI_*` 焊盘带 (54.75..55.65) 重叠 1.25 mm** "
                 "③ ★**改它 = 动板 (硬红线) ⇒ 只能排进「板那一趟」⇒ 必须提前算清** "
                 "④ ★**hw-lead 槽位本轮仍被 ISS-425 (C3 板面侧, 在飞) 占着 ⇒ 本条先落台账排队, 下轮 advance.py 自动派**\n"
                 "★**性质**: ★**登记 + 纯查证 + 纯分析 (★排进「板那一趟」的板侧清单·不单独动板★)** ★ ⇒ ★**零写板 · 零落表 · 零改既有闸判据 · "
                 "零挂链 · 零外发 · 不代拍 · 不自签** ★"),
    },
]


def canon(item):
    return yaml.safe_dump(item, allow_unicode=True, sort_keys=False, width=100)


def main() -> int:
    with open(LOG, encoding="utf-8") as f:
        log = yaml.safe_load(f)
    issues = log.get("issues", log) if isinstance(log, dict) else log
    if isinstance(issues, dict):
        issues = list(issues.values())
    have = {it.get("id") for it in issues if isinstance(it, dict)}

    before = {it.get("id"): hashlib.md5(canon(it).encode("utf-8")).hexdigest()
              for it in issues if isinstance(it, dict)}

    signed, skipped_sign = [], []
    for iid, patch in SIGN.items():
        if iid not in have:
            print(f"★签收目标不存在: {iid} ⇒ 中止", file=sys.stderr)
            return 2
        for it in issues:
            if not isinstance(it, dict) or it.get("id") != iid:
                continue
            if it.get("status") == "verified" and it.get("verify_date"):
                skipped_sign.append(iid)
                continue
            it["status"] = "verified"
            it["verify_by"] = "main"
            it["verify_date"] = VERIFY_DATE
            it["fix_ref"] = patch["fix_ref"]
            it["note_addendum"] = patch["note_addendum"]
            signed.append(iid)
            break

    added, skipped = [], []
    for spec in NEW:
        if spec["id"] in have:
            skipped.append(spec["id"])
            continue
        bp = os.path.join(BRIEFS, spec["brief_file"])
        if not os.path.exists(bp):
            print(f"★brief 不存在: {bp} ⇒ 中止", file=sys.stderr)
            return 2
        with open(bp, encoding="utf-8") as f:
            brief_text = f.read()
        issues.append({
            "id": spec["id"],
            "title": spec["title"],
            "desc": spec["desc"],
            "task_brief": brief_text,
            "owner": spec["owner"],
            "reporter": "main",
            "raised": RAISED,
            "due": DUE,
            "severity": spec["severity"],
            "status": "open",
            "dispatched_at": None,
            "source_agent": "main",
            "source_blocker": None,
            "external": False,
            "verify_by": "main",
            "need_keys": spec["need_keys"],
            "note": spec["note"],
        })
        added.append(spec["id"])

    # CAS: 只允许签收的 2 条 + 新增的 3 条变化
    after = {it.get("id"): hashlib.md5(canon(it).encode("utf-8")).hexdigest()
             for it in issues if isinstance(it, dict)}
    allowed = set(signed) | set(added)
    drift = [i for i, h in before.items() if i not in allowed and after.get(i) != h]
    if drift:
        print(f"★CAS 守卫失败: {len(drift)} 条既有条目被改动 ⇒ 退出 (id: {drift[:5]})", file=sys.stderr)
        return 3

    if not signed and not added:
        print("★零写入 (幂等)")
        return 0

    bak = LOG + ".bak_20261130_0155_cron775d_sign_open"
    shutil.copy2(LOG, bak)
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
    bad += [i for i in added if st.get(i) != "open"]
    if bad:
        print(f"★落盘自检失败: {bad}", file=sys.stderr)
        return 4
    print(f"✅ 签收 {len(signed)} 条 (status=verified): {signed} (跳过已签: {skipped_sign})")
    print(f"✅ 新开 {len(added)} 条 (status=open): {added} (跳过已存在: {skipped})")
    print(f"   CAS 守卫通过 (其余 {len(before)} 条逐条 md5 未变) · 备份 {os.path.basename(bak)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
