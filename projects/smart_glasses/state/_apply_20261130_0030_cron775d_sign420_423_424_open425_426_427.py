#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★_apply_20261130_0030_cron775d_sign420_423_424_open425_426_427.py★

★**job**: cron `775d9893` (ARS45 继续执行后继计划) · 2026-11-30 00:3x
★**做什么**: ① 签收 ISS-420 (cont1) / ISS-423 / ISS-424 三条 (main 本机独立复核)
           ② 新开 ISS-425 (hw-lead) / ISS-426 (mech-lead) / ISS-427 (sw-lead) 三条

★**签收依据 (★本机实跑, 零抄任何 agent 报告★)**:
  ★ ISS-420 cont1: ★**main 本机重跑名单制闸**
    `python3 state/compare_arm_official.py tmp/iss420/clrfix/clrfix_final.kicad_pcb
     HW/PCB/demo_mainboard.kicad_pcb --drc-json tmp/iss420/clrfix/clrfix_final.kicad_pcb.drc.json
     tmp/iss420/official_board.drc.json --baseline-label 官方板`
    ⇒ ★**rc=1 · 判决 REJECT** · 读数逐条与交卷页 §B2-4 一致:
    unc 29 · DRC 1 · 退铜名单 1 (`CSI_MCLK_SRC`) · 差分死腿 0 · 逐网孤岛变多 7 ·
    段 4947 / 孔 659 · 零铜网 12 vs 24 · 差分单边零铜 6 vs 11 · parity True vs False ★
    ⇒ ★**另**: 项目盘 `chain/final_chain.kicad_pcb.drc.json` = 15 violations (边际净距修复**之前**) ·
    `clrfix_final` = 1 · `official_board` = 0 ⇒ ★**agent 报的「15 vs 1」差异属实** ★
  ★ ISS-423: ★**新闸 `--selftest` rc=0 末行逐字 `ALL TESTS PASS`** (★反向 (a)~(g) 七条全真红★) ·
    ★**裸跑 rc=1** (★红的是现状判决: 「C1 在结构侧 = 不成立」★) · 真相页 118,144 B · 新闸 60,239 B ·
    `mech.yaml` 命中 `iss423_` 4 条 · 交卷页 20,003 B · 零挂链 ★
  ★ ISS-424: ★**新闸 `--selftest` rc=0 末行逐字 `ALL TESTS PASS`** (★反向 (a)~(f) 六条全真红★) ·
    ★**裸跑 rc=0 · T1~T6 全绿** (★T1 = 表 45 行 == 实测 unc 45 条·网名多重集逐条一致★) ·
    真相页 119,999 B / 2,594 行 · 新闸 36,768 B · `sw.yaml` 命中 `iss424_` 2 条 · 交卷页 20,071 B ·
    零挂链 ★
  ★ **板三证**: md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime 2026-11-06 07:07:17.362193413
    ⇒ ★**逐字节未动 (24 天)** ★ · 三表 md5 未变 ⇒ ★**零写板 · 零落表** ★

★**新开 3 条的依据 (★本机实读, 零抄报告★)**:
  ① `state/advance.py --json` ⇒ internal **0** / approvals **0** / decisions **40** / waiting **0**
     ⇒ 台账 16 条 `open` 的 owner = boss 5 + main 11 ⇒ 全在可派域之外 ⇒ **队列真空**
  ② ★**三个槽位本轮刚释放** (hw-lead / mech-lead / sw-lead 的会话均已 ended) ⇒
  ③ ★**C1 刚被判死 (ISS-423) ⇒ 老板的 optionC (due 2026-11-30) 只剩 C2 (前提错) / C3 (从没算过) / C4 (待拍)**
     ⇒ ★**C3 = SoM 下移 y 6→12, 在【板面侧】(hw-lead) 与【结构侧】(mech-lead) 从来没有被判过一次**
  ④ ★**C4 的遗留清单还卡着 5 条「不可判」** (★ISS-424 交卷页 §B0 逐字★) ⇒ SW 侧能收的没收

★**铁律**:
  ① 零写板 / 零落表 / 零改既有闸 / 零改既有页正文 / 零挂链 / 零外发 / 未代老板拍板
  ② CAS 守卫: 除这 3 条签收 + 3 条新增外, 其余全部条目逐条 yaml 序列化 md5 必须逐字不变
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
# ★★A 段: 签收 3 条 (★main 本机独立复核读数·零抄 agent 报告★)
# ==================================================================================
SIGN = {
    "ISS-420": {
        "fix_ref": ("main 2026-11-30 00:3x 独立复核签收 (★零写板·零落表·零改既有闸判据·零改既有页面正文·零挂链·零外发·"
                    "未代老板拍板★)"),
        "note_addendum": (
            "★★2026-11-30 00:3x main 独立复核签收 (★追加式·老字一字未删★)★★\n"
            "★**本机实跑读数 (★零抄 agent 报告★)★**: ★**main 亲手重跑名单制闸** `python3 state/compare_arm_official.py "
            "tmp/iss420/clrfix/clrfix_final.kicad_pcb HW/PCB/demo_mainboard.kicad_pcb --drc-json "
            "tmp/iss420/clrfix/clrfix_final.kicad_pcb.drc.json tmp/iss420/official_board.drc.json --baseline-label 官方板` "
            "⇒ ★**rc=1 · 判决 REJECT** ⇒ 读数逐条与交卷页 §B2-4 一致: ★**unc 29 · DRC 1 · 退铜名单 1 (`CSI_MCLK_SRC`) · "
            "差分死腿 0 · 逐网孤岛变多 7 (BAT/CSI_D0_CK_N/CSI_MCLK/CSI_MCLK_SRC/KEY_VOL_P/LED_B/VBUS_DET_D) · 段 4947 / 孔 659 · "
            "零铜网 12 vs 24 · 差分单边零铜 6 vs 11 · parity 候选 True vs 官方 False** ★\n"
            "★**★主 agent 报的「项目盘 15 vs clrfix 1」差异经 main 实读复核属实★**: ★**`tmp/iss420/chain/final_chain.kicad_pcb.drc.json` "
            "= 15 violations (边际净距修复【之前】) · `tmp/iss420/clrfix/clrfix_final.kicad_pcb.drc.json` = 1 · "
            "`tmp/iss420/official_board.drc.json` = 0 · unconnected 三处都是 29 / 45 / 29** ★ ⇒ ★**`.kicad_pro` 已补拷到项目盘 "
            "(chain/ 与 clrfix/ 各 9,969 B) ⇒ 同板不同 .kicad_pro ⇒ DRC 15 vs 214 的说法成立** ★\n"
            "★**★★本单的实测结论 (进台账, 供后续签重签时引用)★**: ★**官方锚点臂 = unc 45 → 29 (不是 0) ⇒ 「靠官方锚点臂单独归零」"
            "这条路不成立** ★ · ★**自校准档② 逐字「输入是【路由产物】(3798 段) ⇒ 链已跑完但产物不能与官方板直接比」+「官方链的 stage-1 "
            "产物是 17022 段, 当前路由器只出 3798 段 ⇒ 路由器代码已漂移 ⇒ 两臂不同工艺」⇒ ⇒ **官方板 45 与本臂 29 不是同口径两个数, "
            "不许相减当改善** ★ ⇒ ★**⇒ G1 缺的 1 项 (PCB 布线 unc 45→0) 仍未闭合; 归零的唯一路径仍是方案 C = 老板拍** ★\n"
            "★**边界双证**: ★**板 md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime 2026-11-06 07:07:17.362193413 "
            "⇒ 逐字节未动 (24 天)** ★ · 网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…` ⇒ **零落表** ⇒ **零写板** ★\n"
            "★**签收后**: ★hw-lead 槽位**已释放** (★下一轮 `advance.py` 可派★)"),
    },
    "ISS-423": {
        "fix_ref": ("main 2026-11-30 00:3x 独立复核签收 (★零写板·零落表·零改既有闸判据·零改既有页面正文·零挂链·零外发·"
                    "未代老板拍板★)"),
        "note_addendum": (
            "★★2026-11-30 00:3x main 独立复核签收 (★追加式·老字一字未删★)★★\n"
            "★**本机实跑读数 (★零抄 agent 报告★)★**: ★**新闸 `MECH/check_optionc_c1_widen_feasibility.py --selftest` rc=0 · 末行逐字 "
            "`ALL TESTS PASS`** (★反向 (a)~(g) 七条全真红·含零挂链自证 (g)★) · ★**裸跑 rc=1** ⇒ ★**红的是现状判决本身: "
            "「C1 在结构侧 = 不成立」** (★机制: L 余 = 74.50 − pcb_l · V 余 = 32.00 − pcb_w · 斜率恒 −1.00 mm/mm ⇒ 板越大越红★) · "
            "真相页 `MECH/BOARD_ONEPASS_OPTIONC_C1_WIDEN_FEASIBILITY.md` 118,144 B · 新闸 60,239 B · 交卷页 20,003 B · "
            "`mech.yaml` 命中 `iss423_` 4 条 · 零挂链 ★\n"
            "★**★本单的实测结论 (进台账, 供老板拍 optionC 时引用)★**: ★**C1 (板加宽/加高) 在结构侧 = 不成立 (不是窗口窄, 是方向相反)** "
            "⇒ ★**甲族 (台架板 160×100): 加宽窗口零个 · V-A 腔体侧 144 档全红 (V 链 −68.00 / L 链 −85.50 与板厚无关) · V-B 装载侧 12 档全绿** ★ · "
            "★**乙族 (产品内板 60×30): 加宽窗口只有 `B_70x30` (板长 60→70.00 · 板宽保持 30.00 · 板厚 ≤1.00) · V-A 腔体侧 24 档绿 · "
            "V-B 装载侧 12 档全红 (承载区 Y 外溢 24.39mm)** ★ ⇒ ★**⇒ 老板 optionC 现在的真实选项只剩: C2 (前提错·板面实测 8 铜层不是「4→6」) / "
            "C3 (SoM 下移 y 6→12 · 从没被判过一次) / C4 (分级放行 · 清单还卡 5 条不可判)** ★ ⇒ ★**⇒ ISS-425 (hw) + ISS-426 (mech) "
            "两单正是为把 C3 的数算出来而开** ★\n"
            "★**★两条实测更正 (派活书没提过)★**: ① 「加高」在乙族一档都不成立 (Y=35 ⇒ V 链 −3.00) ② 加宽 10mm 有副作用: 开口末端距板端 "
            "0.59 → 10.59mm ⇒ 镜脚末端无结构承接; 甲族 X≥170 且 t=1.60 时板本身 50.32g 已重过整机预算下限 48.90g ★\n"
            "★**边界双证**: ★**板三证逐字未动 (24 天)** ★ · 三表 md5 未变 ⇒ **零落表 ⇒ 零写板** ★\n"
            "★**签收后**: ★mech-lead 槽位**已释放**"),
    },
    "ISS-424": {
        "fix_ref": ("main 2026-11-30 00:3x 独立复核签收 (★零写板·零落表·零改既有闸判据·零改既有页面正文·零挂链·零外发·"
                    "未代老板拍板★)"),
        "note_addendum": (
            "★★2026-11-30 00:3x main 独立复核签收 (★追加式·老字一字未删★)★★\n"
            "★**本机实跑读数 (★零抄 agent 报告·★注意 owner 会话 status=timeout 但交付物已全部落盘★)★**: ★**新闸 "
            "`SW/tools/check_sw_unc45_fw_usage.py --selftest` rc=0 · 末行逐字 `ALL TESTS PASS`** (★反向 (a)~(f) 六条全真红★) · "
            "★**裸跑 rc=0 · T1~T6 全绿** ⇒ ★**T1 = 「表 45 行 == 实测 unc 45 条, 网名多重集逐条一致」** · T3 = 阳性对照 BAT_DET "
            "V1/V2/V3 = 136/136/136 命中行 ⇒ 扫法有效 (零命中自证成立) · T4 = 高速腿 23 条逐条一致 · T5 = 三桶判据自守 · "
            "T6 = 板三证逐字未变** ★ · 真相页 `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` 119,999 B / 2,594 行 · "
            "新闸 36,768 B · 交卷页 20,071 B · `sw.yaml` 命中 `iss424_` 2 条 · 零挂链 ★\n"
            "★**★本单的实测结论 (进台账, 供老板拍 C4 时引用)★**: ★**45 条 unc 的固件侧判定 = 用 37 / 不用 1 (`FSIN_OUT`) / 不可判 7 "
            "(`ID_DETECT_0` `ID_DETECT_1` `SPI_SCLK_BOOT` `SPI_MOSI_BOOT` `SPI_MISO_BOOT` `LED_G` `KEY_CAM`)** ★ · "
            "★**C4 桶 = 可布 18 / 不可布 22 / 不可判 5 (`BAT_DET` `LED_G` `LED_G_D` `LIGHT_5V` `PWR_GOOD`)** ★ · "
            "★**23 条高速腿 = 不可布 22 + 可布 1** ★ ⇒ ★**⇒ C4 的清单现在还卡着 5 条「不可判」⇒ 老板今天拍 C4 时这 5 条只能留给遗留清单之外** ★ "
            "⇒ ★**⇒ ISS-427 (sw-lead) 正是为收这 5+7 条而开** ★\n"
            "★**★三条自曝 (交卷页 B6-1 · 本单如实留账)★**: ① 闸 T5 首版把【固件侧判定】与【布线可行性】混成一条 ⇒ 7 行假红 ⇒ 改成 R1/R2/R3 "
            "三轴分离 ② L1/L2 扫描器 V3 词干没转小写 ⇒ V3 恒 0 假绿 ③ L2 位号抽取只取网表 `ref` 列 ⇒ 漏掉只出现在 `node1/node2` 列的位号 "
            "(如 `D_LED_G`) ⇒ ★**⇒ 这三条已被 ISS-427 的 brief 点名继承** ★\n"
            "★**边界双证**: ★**板三证逐字未动 (24 天)** ★ · 三表 md5 未变 ⇒ **零落表 ⇒ 零写板** ★\n"
            "★**签收后**: ★sw-lead 槽位**已释放**"),
    },
}

# ==================================================================================
# ★★B 段: 新开 3 条
# ==================================================================================
NEW = [
    {
        "id": "ISS-425",
        "owner": "hw-lead",
        "severity": "high",
        "brief_file": "ISS-425_hw_optionc_c3_som_shift_board_geometry.md",
        "title": ("★★[★新主线·PCB 线·HW 侧·纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表] 「板那一趟」方案 C3 (SoM 下移 y 6→12) 的"
                  "【板面几何 / 布线可行域机器判决】★★ (★本机实读: 老板 optionC 待拍项 (due 2026-11-30) 的 C3 = 『SoM 下移 (y 6 → 12), "
                  "板顶条带从 3.56mm 加宽到 ~9mm』·`LAYOUT_FIX_SPEC.md` §方案C 逐字「SoM 座 (J_SOM_P1..P4) 要整体挪 ⇒ 改了会牵动 400 脚映射 "
                  "⇒ 风险最大」★ ⇒ ★**而 ISS-423 已把 C1 (板加宽) 在结构侧判死 ⇒ 老板手上只剩 C2 (前提错) / C3 (从没算过) / C4 (待拍)** ★ ⇒ "
                  "★**C3 正好打在真瓶颈上: `LAYOUT_FIX_SPEC.md` §0 逐字「45 条 unconnected 里 23 条是高速 DSI/CSI 腿, 全部要跨 SoM 主体 "
                  "⇒ 归零要板形/层数一起动」** ★ ⇒ ★**且官方锚点臂 (ISS-420, main 已签收) 实测 unc 45→29 但判决 REJECT + 自校准档② "
                  "『路由器代码已漂移 ⇒ 两臂不同工艺』⇒ ⇒ 本单必须走【几何自洽】路线, 不许拿臂读数反推可行性** ★ ⇒ "
                  "★**本单要回答: C3 在板面侧能不能让 23 条高速腿有路可走**★)"),
        "desc": ("★**本单的核心问题**: ★**「C3 = SoM 承载区整体下移 (y 6→12), 在【板面几何 / 布线可行域】这一侧能不能让 45 条 unconnected 里的 "
                 "23 条高速 DSI/CSI 腿有路可走? 能 ⇒ 窗口在哪几档? 不能 ⇒ 是哪条几何判据先断的?」** ★\n"
                 "★**为什么现在问**: ★**ISS-423 (main 已签收) 把 C1 在结构侧判死 ⇒ 老板 optionC (due 2026-11-30) 只剩 C3 还没有任何数** ★\n"
                 "★**交付四件**: ★**① 真相页 `HW/PCB/BOARD_ONEPASS_OPTIONC_C3_SOM_SHIFT_GEOMETRY.md` (§0 一句话 + §1 候选集定义 + "
                 "§2 逐档机器判决表 + §3 400 脚映射影响表 + §4 23 条高速腿的走廊账 + §5 与 C1 的对照 + §6 板顶条带 3.56/9 对拍 + "
                 "§7 给 main 的问句 + §8 证据分级与复现命令) · ② 新闸 `HW/check_optionc_c3_som_shift_geometry.py` (T1~T7 + "
                 "`--selftest` ≥6 条反向用例) · ③ 自有分片 `state/fragments/hw.yaml` (≥1 条 `iss425_` 前缀) · "
                 "④ 交卷页 `HANDOFF/2026-11-30_hw-lead_ISS425_*.md`** ★\n"
                 "★**★main 的 8 条裁决已写进 brief (§0)★**: Q1 派生档不改权威帧表 · Q2 只读复用既有闸 (ISS-417/ISS-420/名单制闸·阈值零漂移) · "
                 "Q3 库/真源缺失必须 fail-closed (ISS-418 假绿同款) · Q4 结论必须分两层 (上位轴 甲/乙 × 下位轴 Δy 档) · "
                 "Q5 板顶条带 3.56/9 必须用板面现读对拍 · Q6 400 脚映射影响必须给机器数 · Q7 新闸不挂链 · Q8 零写板"),
        "need_keys": ["iss425_c3_delta_y_candidate_set", "iss425_c3_per_tier_geometry_verdict",
                      "iss425_c3_400pin_mapping_impact", "iss425_c3_gate_t1_t7"],
        "note": ("★**2026-11-30 00:3x cron 775d9893 (ARS45 继续执行后继计划) 新开** (★铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口★)\n"
                 "★**开单依据 (本机实读 + 本机实算, 零抄报告)★**: ① `state/advance.py --json` ⇒ internal **0** (台账 16 条 `open` 的 owner = "
                 "boss 5 + main 11 ⇒ 全在可派域之外 ⇒ 队列真空) ② ★**hw-lead 槽位刚释放 (ISS-420 cont1 00:3x 已签收)** ③ ★**ISS-423 "
                 "已把 C1 在结构侧判死 ⇒ 老板 optionC 只剩 C3 无数 ⇒ C3 的板面侧是当前最大的未知** ④ ★**兄弟 job `fb67af40` 本轮未见冲突** "
                 "⇒ 撞 ISS 号与撞同一 agent 写会话的风险 = 0 ★\n"
                 "★**性质**: ★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸** ★ ⇒ ★**零写板 · 零落表 · 零改既有闸 · 零改既有页正文 · "
                 "零挂链 · 零外发 · 不代拍 · 不自签** ★"),
    },
    {
        "id": "ISS-426",
        "owner": "mech-lead",
        "severity": "high",
        "brief_file": "ISS-426_mech_optionc_c3_som_shift_struct_cost.md",
        "title": ("★★[★新主线·PCB 线·MECH 侧·纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表] 「板那一趟」方案 C3 (SoM 下移 y 6→12) 的"
                  "【结构侧代价 + 与 C1 的约束集合边界】★★ (★本机实读: 老板 optionC 待拍项 (due 2026-11-30) 的 C3 = 『SoM 下移 (y 6 → 12)』·"
                  "★**而 ISS-423 (main 已签收) 刚把 C1 (板加宽) 在结构侧判死: 甲族零窗口 (V-A 144 档全红, V 链 −68.00 / L 链 −85.50) · "
                  "乙族只有 `B_70x30` 一档且 V-B 装载侧 12 档全红 (承载区 Y 外溢 24.39mm)** ★ ⇒ ★**C3 动的是「板框内的承载区位置」不是「板框本身」"
                  "⇒ 撞的约束族与 C1 不同 (承载区上下净空 / 盖板内腔 / 配重 / 开口·镜腿末端承接 / 座体间相对净空) ⇒ 「C1 与 C3 是不是同一族」"
                  "只能靠约束集合逐条对拍来答** ★ ⇒ ★**且 ISS-423 B6 留的两条尾巴 (『开口末端承接』/『骨架·石墨截面』) 在 C1 这条路上已不适用 "
                  "⇒ 应当转挂到 C3** ★ ⇒ ★**本单要回答: C3 在结构侧要付什么代价 + 两轴上的结论为什么正好相反**★)"),
        "desc": ("★**本单的核心问题**: ★**「C3 = SoM 承载区整体下移 (y 6→12), 在【结构侧】要付什么代价? 哪条判据先断? 它和已经被判死的 C1 "
                 "(板加宽) 是不是同一族? 两者在甲/乙两轴上的结论为什么正好相反?」** ★\n"
                 "★**为什么现在问**: ★**ISS-423 已把 C1 判死 ⇒ 老板 optionC 只剩 C3 没有任何结构侧数字 ⇒ 而 C3 动的是承载区, 判据集与 C1 不同** ★\n"
                 "★**交付四件**: ★**① 真相页 `MECH/BOARD_ONEPASS_OPTIONC_C3_SOM_SHIFT_STRUCT_COST.md` (§0 一句话 + §1 候选集定义 + "
                 "§2 逐档机器判决表 + §3 约束集合对拍表 (C1 触发 / C3 触发 / 共用 / 都不触发) + §4 「为什么 C1 与 C3 结论相反」的机器解释 + "
                 "§5 顶条带净空对拍 + §6 ISS-423 两条尾巴的归属结论 + §7 给 main 的问句 + §8 证据分级与复现命令) · "
                 "② 新闸 `MECH/check_optionc_c3_som_shift_struct_cost.py` (T1~T7 + `--selftest` ≥6 条反向用例) · "
                 "③ 自有分片 `state/fragments/mech.yaml` (≥1 条 `iss426_` 前缀) · ④ 交卷页 `HANDOFF/2026-11-30_mech-lead_ISS426_*.md`** ★\n"
                 "★**★main 的 8 条裁决已写进 brief (§0)★**: Q1 派生档不改权威帧表 · Q2 只读复用 ISS-423 自己建的闸 (阈值零漂移·不许改它) · "
                 "Q3 库缺失必须 fail-closed · Q4 结论必须分两层 (上位轴 甲/乙 × 下位轴 Δy 档) · Q5 C1/C3 约束集合逐条对拍 · "
                 "Q6 顶条带只给结构侧净空判据 (布线结论归 hw-lead) · Q7 新闸不挂链 · Q8 零写板"),
        "need_keys": ["iss426_c3_delta_y_candidate_set", "iss426_c3_per_tier_struct_verdict",
                      "iss426_c1_c3_constraint_crosscheck", "iss426_c3_gate_t1_t7"],
        "note": ("★**2026-11-30 00:3x cron 775d9893 (ARS45 继续执行后继计划) 新开** (★铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口★)\n"
                 "★**开单依据 (本机实读 + 本机实算, 零抄报告)★**: ① `state/advance.py --json` ⇒ internal **0** (队列真空) "
                 "② ★**mech-lead 槽位刚释放 (ISS-423 00:3x 已签收)** ③ ★**C3 的结构侧代价与 C1 的板面侧几何必须同口径并行算出来, "
                 "否则老板手上还是只有半个 C3** ④ ★**本单同时是 ISS-423 B6 两条尾巴的承接单** ★\n"
                 "★**性质**: ★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸** ★ ⇒ ★**零写板 · 零落表 · 零改既有闸 (★ISS-423 自己那道闸只许只读调用★) · "
                 "零改既有页正文 · 零挂链 · 零外发 · 不代拍 · 不自签** ★"),
    },
    {
        "id": "ISS-427",
        "owner": "sw-lead",
        "severity": "high",
        "brief_file": "ISS-427_sw_unc45_unjudgeable_closure.md",
        "title": ("★★[★新主线·PCB 线·SW 侧·纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表] 「板那一趟」C4 遗留清单里那 5 条「不可判」+ "
                  "`ID_DETECT_0/1` 的【终点/极性/钉位三轴现读 + 自研究 + 建议桶值】★★ (★本机实读: 老板 optionC 待拍项 (due 2026-11-30) 的 "
                  "建议默认值 = C4 (不归零 · 45 条分级放行 + 遗留清单显式登记) ⇒ **C4 的产物就是那张清单** ⇒ ★**而 ISS-424 (main 已签收) 的 "
                  "C4 桶表逐字: 可布 18 / 不可布 22 / 不可判 5 (`BAT_DET` `LED_G` `LED_G_D` `LIGHT_5V` `PWR_GOOD`) · 死因 = "
                  "「ISS-322『口径未定』⇒ 终点 / 钉位 / 极性未拍板」** ★ ⇒ ★**另有固件侧不可判 7 条 (`ID_DETECT_0` `ID_DETECT_1` "
                  "`SPI_SCLK_BOOT` `SPI_MOSI_BOOT` `SPI_MISO_BOOT` `LED_G` `KEY_CAM`) · 其中 `ID_DETECT_0/1` 被列成「要不要问原厂」** ★ ⇒ "
                  "★**但老板 2026-11-12 02:02 政策 = 「不再发信, 全靠自己查资料」⇒ ⇒ 本单必须自研究 (证据等级 [官网]/[媒体]/[推算]/[0数据]) "
                  "不许写「等原厂回信」** ★ ⇒ ★**且三轴归属不同: 终点轴 (`BAT_DET`/`LIGHT_5V`/`LED_G_D`) 与极性轴 (`PWR_GOOD`) SW 侧可收 · "
                  "钉位轴 (`LED_G`/`LED_G_D` 的 `D_LED_G` 落位) 与存储档 (`SPI_*_BOOT`) 不在 SW 侧** ★ ⇒ ★**本单要回答: 这 5+7 条里 SW 侧能收几条**★)"),
        "desc": ("★**本单的核心问题**: ★**「ISS-424 刚交卷的 45 条 C4 遗留清单里 5 条落『不可判』, 另有 7 条固件侧判『不可判』—— 这 12 条里 "
                 "有几条是 SW 侧自己能收的? 收得了的给出【终点/极性/钉位】三轴现读判定 + 建议桶值 + 置信度; 收不了的逐条点名死因归属」** ★\n"
                 "★**为什么现在问**: ★**C4 是老板今天 (due 2026-11-30) 要拍的项 · C4 的产物就是那张清单 · 清单里只要还有「不可判」, "
                 "老板就没法把 C4 拍成定稿** ★\n"
                 "★**交付四件**: ★**① 真相页 `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` (§0 一句话 + §1 三轴判据定义 + "
                 "§2 5 条 C4 不可判逐条三轴判定表 + §3 7 条固件侧不可判逐条判定表 + §4 死因归属汇总表 + §5 45 行表建议追加块 (ready-to-paste) + "
                 "§6 自研究记录 + §7 给 main 的问句 + §8 证据分级与复现命令) · ② 新闸 `SW/tools/check_sw_unc45_unjudgeable_closure.py` "
                 "(T1~T6 + `--selftest` ≥6 条反向用例) · ③ 自有分片 `state/fragments/sw.yaml` (≥1 条 `iss427_` 前缀) · "
                 "④ 交卷页 `HANDOFF/2026-11-30_sw-lead_ISS427_*.md`** ★\n"
                 "★**★main 的 7 条裁决已写进 brief (§0)★**: Q1 自研究零外发 (不许写「等原厂回信」) · Q2 终点从真源现读推导不许猜 · "
                 "Q3 三轴分开判 (ISS-424 自曝过「两轴混成一条 ⇒ 7 行假红」的坑·不许重犯) · Q4 一件不许代拍 (只给建议桶值 + 置信度 + 条件式) · "
                 "Q5 不许改 ISS-424 已签收真相页正文 (只产追加块草案) · Q6 新闸不挂链 · Q7 零写板零落表"),
        "need_keys": ["iss427_unjudgeable_three_axis_table", "iss427_id_detect_selfresearch",
                      "iss427_deadcause_attribution", "iss427_c4_45row_append_block"],
        "note": ("★**2026-11-30 00:3x cron 775d9893 (ARS45 继续执行后继计划) 新开** (★铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口★)\n"
                 "★**开单依据 (本机实读 + 本机实算, 零抄报告)★**: ① `state/advance.py --json` ⇒ internal **0** (队列真空) "
                 "② ★**sw-lead 槽位刚释放 (ISS-424 00:3x 已签收)** ③ ★**C4 的清单卡着 5 条不可判 ⇒ 老板今天拍不了 C4 定稿** "
                 "④ ★**ISS-424 交卷页 §B6-2 逐字把这 5 条的死因逐条点名了 (终点未定义 / ESD 钉位 / `Q_PG.3` 极性 / `D_LED_G` 物理落位) ⇒ "
                 "⇒ 归属已经清楚, 只差 SW 侧能收的那部分** ★\n"
                 "★**性质**: ★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸** ★ ⇒ ★**零写板 · 零落表 · 零改既有闸 · 零改 ISS-424 已签收真相页正文 · "
                 "零固件改动 · 零挂链 · 零外发 · 不代拍 · 不自签** ★"),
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

    # CAS: 只允许签收的 3 条 + 新增的 3 条变化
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

    bak = LOG + ".bak_20261130_0030_cron775d_sign_open"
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
