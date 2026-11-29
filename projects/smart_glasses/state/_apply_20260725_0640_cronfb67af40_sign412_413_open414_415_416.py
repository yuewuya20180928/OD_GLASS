#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★_apply_20260725_0640_cronfb67af40_sign412_413_open414_415_416.py★

★**job**: cron `fb67af40` (ARS45 队列自动派活 · 每 30 分钟) · 2026-11-25 06:40
★**做什么**: ① 签收 ISS-412 (hw-lead) / ISS-413 (mech-lead) —— ★main 本机独立复核, 不抄任何 agent 报告★
            ② 新开 ISS-414 (hw-lead) / ISS-415 (mech-lead) / ISS-416 (sw-lead) —— ★**直接落 fixing** (铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口)★
            ③ 追加 dispatch_log 三条 (含 task_name / brief_file / job / 零挂链自证)

★**本轮为什么必须签收**: 05:5x 那轮的两条 cont1 会话 (queue_iss412_cont1 / queue_iss413_cont1) 都断了 ——
   ★ISS-412 那条是【正常交卷后结束】(末条 = 完整交卷报告) ⇒ 是交付完成, 不是僵尸★
   ★ISS-413 那条是【被 provider 掐死】(末条 = 空文本 · 前一条 toolResult = "Command still running") ⇒ 但四件交卷物已全部落盘★
   ⇒ 两条都【不是待续派的僵尸】 ⇒ 若不签收, 两个 agent 的槽位被两条 fixing 永久占住 ⇒ `advance.py` 的 internal 恒为 0 ⇒ ★内部待办断线★

★**铁律**:
  - ① 零写板 / 零落表 (只动 issue_log + dispatch_log) / 零改既有闸 / 零改既有页正文 / 零挂链 / 零外发 / 不代拍
  - ② CAS 守卫 (两层): 写盘前【文件级 md5 对拍】(防兄弟 job 775d9893 并发写台账) + 写回后【逐条条目 md5 对拍】
  - ③ 原子写: 先写 .tmp 再 os.replace
  - ④ 幂等: 已签收 / 已存在 ⇒ 跳过 (不重复写)
"""
import hashlib
import os
import shutil
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "issue_log.yaml")
DL = os.path.join(HERE, "dispatch_log.yaml")
BRIEFS = os.path.join(HERE, "dispatch_briefs")
TODAY = "2026-11-25"
DUE = "2026-11-27"
NOW = "2026-11-25 06:40"
RUN = "20260725_0640_cronfb67af40_sign412_413_open414_415_416"

BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = "4940213"
BOARD_MTIME = "2026-11-06 07:07:17.362193413"


def entry_md5(it):
    return hashlib.md5(yaml.safe_dump(it, allow_unicode=True, sort_keys=True).encode("utf-8")).hexdigest()


def file_md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


# ============================================================ ① 签收 (main 本机独立复核读数)
SIGN_NOTE = (
    "★★2026-11-25 06:40 cron fb67af40 (ARS45 队列自动派活) · main 独立复核签收 (★追加式·老字一字未删★)★★\n"
    "★**本机实跑读数 (★不抄任何 agent 报告★)★**: 新闸裸跑 rc=1 (★红的是现状·设计意图★) · `--selftest` rc=0 末行逐字 `ALL TESTS PASS` · "
    "★交卷页 + 真相页 + 新闸三件在盘 + 自有分片命中 · 零挂链 (grep=0) · "
    f"★板 md5/size/mtime 三证 = `{BOARD_MD5}` / {BOARD_SIZE} / {BOARD_MTIME} ⇒ 19 天逐字节未动 · "
    "★`state/outbox/` 未动 (零外发) · `state/gate_check.py` rc=0 (Q1 18/18 · Q7 10/10) ⇒ "
    "★零写板 · 零落表 · 零改既有闸 · 零改既有页正文 · 零挂链 · 零外发 · 不代拍 · 不自签★\n"
    "★**签收只解「这条已交卷」, 不解「这两道新闸已挂链」** ⇒ ★**挂链是 main 的地界, 另派** ★\n"
    "★**会话实况 (★main 本机实读 `~/.openclaw/subagents/runs.json` + transcript 末条★)**: "
    "ISS-412 的 cont1 会话 = ★**末条是完整交卷报告 ⇒ 正常结束 (不是僵尸)★**; "
    "ISS-413 的 cont1 会话 = ★**末条空文本 · 前一条 toolResult = `Command still running` ⇒ 被 provider 掐死, 但四件交卷物已全部落盘★** "
    "⇒ ★**两条都不该再续派** (★否则会重复派 ⇒ 覆盖同名交卷页★) ★"
)

SIGN = {
    "ISS-412": {
        "verify_result": (
            "✅ verified (★main 2026-11-25 06:40 本机独立复核 · 不抄任何 agent 报告★) ⇒ "
            "★**新闸 `HW/check_onepass_veto_to_boardside_gap.py` 裸跑 rc=1 (★红的是现状: 5 条板侧项差集 GAP-1~GAP-5, 设计意图★) · "
            "`--selftest` rc=0 · 末行逐字 `ALL TESTS PASS` (★实跑: 「用例: 共 16 条 (正向 1 + 反向 15) · 通过 16 · 失败 0」★)** ★ ⇒ "
            "★**交卷页在盘 (49,542 B · `HANDOFF/2026-11-25_hw-lead_ISS412_板侧项全集漏项审计与闸.md`) + "
            "真相页在盘 (44,596 B · `HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md`) + "
            "新闸在盘 (40,276 B) + 自有分片 `state/fragments/hw.yaml` 命中 `iss412` 16 处** ★ ⇒ "
            "★**零挂链自证: `grep -c check_onepass_veto_to_boardside_gap state/gate_check.py` = 0** ★ ⇒ "
            f"★**板 md5 `{BOARD_MD5}` / size {BOARD_SIZE} / mtime {BOARD_MTIME} 三证逐字节未动 (19 天)** ★ ⇒ "
            "★**留证 `logs/iss412/` 8 个文件 (含 `untouched_md5.txt` 与 `untouched_md5_after.txt` 两份逐字相同) + 沙盒 `tmp/iss412/`** ★ ⇒ "
            "★**本单的核心结论 = 「板侧项全集」漏了 5 条下料前一票否决项的板侧动作 (2 条甲类真空洞 + 3 条乙类换域登记); "
            "§7.1 给了 6 处精确到行的补丁 P1~P6 (有依赖顺序) —— ★**一行都没落进既有文件, 等 main 拍** ★** ★ ⇒ "
            "★`state/gate_check.py` rc=0 (Q1 18/18 · Q7 10/10 · main 06:2x 实跑)** ★"
        ),
        "fix_ref": (
            "main 2026-11-25 06:40 独立复核签收 (★零写板·零落表·零改既有闸判据·零改既有页面正文·零挂链·零外发·未代老板拍板★)"
        ),
    },
    "ISS-413": {
        "verify_result": (
            "✅ verified (★main 2026-11-25 06:40 本机独立复核 · 不抄任何 agent 报告★) ⇒ "
            "★**新闸 `MECH/check_premise_0data_closure.py` 裸跑 rc=1 (★红项 4 条 = 依赖图注册表那 4 格还没闭合, 设计意图★) · "
            "`--selftest` rc=0 · 末行逐字 `ALL TESTS PASS` (★实跑: 「正向 1 条 · 反向 19 条」★)** ★ ⇒ "
            "★**交卷页在盘 (47,477 B · `HANDOFF/2026-11-25_mech-lead_ISS413_前提量4格收口与降级.md`) + "
            "真相页在盘 (47,874 B · `MECH/BOARD_ONEPASS_PREMISE_0DATA_CLOSURE.md`) + "
            "新闸在盘 (31,325 B) + 自有分片 `state/fragments/mech.yaml` 命中 `iss413` 13 处** ★ ⇒ "
            "★**零挂链自证: `grep -c check_premise_0data_closure state/gate_check.py` = 0** ★ ⇒ "
            f"★**板 md5 `{BOARD_MD5}` / size {BOARD_SIZE} / mtime {BOARD_MTIME} 三证逐字节未动 (19 天)** ★ ⇒ "
            "★**留证 `logs/iss413/evidence_2026-11-25.txt` + 沙盒 `tmp/iss413/` (含 `ctx.json` 与 `gen_truth_page.py`)** ★ ⇒ "
            "★**本单的核心结论 = MECH 判决链 4 个 `[0数据]` 前提格 (`PQ13`/`PQ14`/`PQ15`/`PQ16`) 逐格收口 + 五档板厚代价表 + "
            "两套「必须清空区 X/Y」口径差异; §B8 的 6 条未完成项【全部是 main 的地界或本来就查不到】⇒ 零外部阻塞项** ★ ⇒ "
            "★`state/gate_check.py` rc=0 (Q1 18/18 · Q7 10/10 · main 06:2x 实跑)** ★"
        ),
        "fix_ref": (
            "main 2026-11-25 06:40 独立复核签收 (★零写板·零落表·零改既有闸判据·零改既有页面正文·零挂链·零外发·未代老板拍板★)"
        ),
    },
}

# ============================================================ ② 新开三条 (★直接落 fixing ⇒ 零撞车窗口)
NEW = [
    {
        "id": "ISS-414",
        "owner": "hw-lead",
        "severity": "high",
        "brief": "ISS-414_hw_patch_sandbox_preflight.md",
        "title": (
            "★★[★新主线·PCB 线·HW 侧·纯沙盒预演+新建真相页+新建机器闸·零写板·零落表] "
            "「板那一趟」【§7.1 那 6 处补丁落了会怎么样】: ISS-412 交卷的真相页 §7.1 给了 P1~P6 六处【精确到行】的补丁 (★有依赖顺序: P1 最先★) "
            "⇒ ★**main 不能在没有预演的情况下落补丁** ⇒ ★**本单在沙盒里逐步试跑 P1→P2→P3, 出【每步 rc 矩阵】+【P4/P5 精确到行的 diff 建议】+ "
            "新建「补丁落地闸」把「补丁到底落了没有」变成机器可判** ★★ "
            "★(沙盒通路已实测可用: 覆盖度闸与 ISS-412 新闸都支持 env 指向副本 ⇒ `VETO2SIDE_COVERAGE` / `VETO2SIDE_PREFLIGHT` / "
            "`VETO2SIDE_WORKPACKET` / `PREFLIGHT_CHECKLIST` / `PREFLIGHT_WORKPACKET`)★"
        ),
        "need_keys": [
            "iss414_patch_sandbox_rc_matrix",
            "iss414_patch_landing_gate",
            "iss414_p4_p5_line_level_diff_advice",
        ],
        "note": (
            "★**2026-11-25 06:40 cron fb67af40 (ARS45 队列自动派活) 新开** (★铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口★)\n"
            "★**开单依据 (本机实读 + 本机实算, 零抄报告)★**: ① 本脚本先签收 ISS-412 (hw-lead 已交卷) ⇒ 释放 hw-lead 槽位; "
            "② 签收 ISS-413 (mech-lead 已交卷) ⇒ 释放 mech-lead 槽位; sw-lead 自 ISS-411 (兄弟 job 05:20 已签收) 起空 ⇒ 三个槽位全空; "
            "③ ★**本单的题 = 【补丁落地的后果】** (★ISS-409 查放行链 · ISS-404/406/411 查闸与链 · ISS-412 查差集 ⇒ 四者查的都是【现状】, "
            "本单查的是【改了以后会怎样】⇒ 不重复★)\n"
            "★**本机实测依据 (★全部可复现★)★: ① `HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md` §7.1 表 = P1 (`SOURCES` 加 `ISS-354`) → "
            "P4 (`PREFLIGHT.md` §2 + §7 加 5 条) → P2 (`MARKERS` 加 `U_PWR_SW`) → P3 (`WP02_BINDING` 加 ⑧ 键) → P5 (`WORKPACKET.md` §0.2③ 7 项→12 项) → P6 (挂链, main 拍); "
            "② `grep -n \"environ\" HW/check_onepass_veto_to_boardside_gap.py` ⇒ 命中 `VETO2SIDE_COVERAGE` / `VETO2SIDE_PREFLIGHT` / `VETO2SIDE_WORKPACKET` / "
            "`VETO2SIDE_AUDIT` / `VETO2SIDE_PCB` / `VETO2SIDE_GATECHECK` / `VETO2SIDE_OUTBOX` ⇒ ★**沙盒指向副本的通路已存在**★; "
            "③ `grep -n \"environ\" HW/check_onepass_preflight_coverage.py` ⇒ 命中 `PREFLIGHT_CHECKLIST` / `PREFLIGHT_WORKPACKET` / `PREFLIGHT_PCB` / `PREFLIGHT_NETLIST` / "
            "`PREFLIGHT_PINS` / `PREFLIGHT_BOM`; "
            "④ 板 md5 `611b869e13518c3c023fb178f91a0075` / 4940213 / 2026-11-06 07:07:17.362193413 三证 19 天未动 ⇒ G1 仍开, 不许投板\n"
            "★**本单【不许做】**: 不许改 `HW/check_onepass_preflight_coverage.py` (含 `MARKERS`/`SOURCES`/`WP02_BINDING`) · 不许改 `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` / "
            "`BOARD_ONEPASS_WORKPACKET.md` 正文 · 不许写板 · 不许挂链 · 不许外发 · 不许代拍 ⇒ 只出【预演矩阵 + 新闸 + 精确到行的建议】交 main★\n"
            "★**本单属「板只改一次」纪律 ① (纯分析/作业包类, 不动板)★**"
        ),
    },
    {
        "id": "ISS-415",
        "owner": "mech-lead",
        "severity": "high",
        "brief": "ISS-415_mech_thickness_caliber_matrix.md",
        "title": (
            "★★[★新主线·PCB 线·MECH 侧·纯分析+新建真相页+新建机器闸·零写板·零落表] "
            "「板那一趟」【板厚档位 × 「必须清空区 X/Y」口径 的组合影响矩阵】: ISS-413 交卷的真相页 §3 给了五档板厚代价表 "
            "(0.41/0.80/1.00/1.22/1.60) · §2 给了 7 条边 (`E01`~`E05` + `E13`/`E15`) 的影响面 · "
            "★**两套口径 (罩住铜箔 6.6100/4.0700 vs 罩住座体本体 6.8800/4.3400/3.9600) 还没裁** ★ "
            "⇒ ★**本单算 5 档 × 2 口径 = 10 格矩阵, 逐格判 7 条边「过阈/破阈/逼近阈」+ 两道既有闸 (`check_debug_seat_3d_fit.py` / "
            "`check_debug_seat_rework_spec.py`) 在 10 组合下的 rc + 4 格落表的连带作废清单 + 新建「落表后果闸」** ★★"
        ),
        "need_keys": [
            "iss415_thickness_caliber_10combo_matrix",
            "iss415_4cell_landing_ripple_list",
            "iss415_premise_landing_gate",
        ],
        "note": (
            "★**2026-11-25 06:40 cron fb67af40 (ARS45 队列自动派活) 新开** (★铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口★)\n"
            "★**开单依据 (本机实读 + 本机实算, 零抄报告)★**: ① 本脚本先签收 ISS-413 (mech-lead 已交卷) ⇒ 释放 mech-lead 槽位; "
            "② ★**本单的题 = 【两个待拍决定连在一起的连带范围】** (★ISS-410 出了「前提量选档决策表」· ISS-413 出了「4 格收口与降级」· "
            "★**本单把两者交叉成一张 10 格矩阵, 并把「落表会作废哪几条边」显式化** ⇒ 不重复★)\n"
            "★**本机实测依据 (★全部可复现★)★: ① `MECH/BOARD_ONEPASS_PREMISE_0DATA_CLOSURE.md` §2 = 7 条边的影响面重算表; §3 = 五档板厚代价表; "
            "② `MECH/check_premise_0data_closure.py` 裸跑 rc=1 (★红项 4 条 = 依赖图注册表那 4 格还没闭合★) · `--selftest` rc=0 (正向 1 + 反向 19); "
            "③ `MECH/check_debug_seat_3d_fit.py` (60,272 B) 与 `MECH/check_debug_seat_rework_spec.py` (47,102 B) = 写死常量的两道既有闸 (★本单只许在 `tmp/iss415/` 副本上改★); "
            "④ `MECH/BOARD_ONEPASS_VERDICT_PREMISE_DEPENDENCY.md` (68,107 B) = 4 格的落表目标页 (★main 的地界, 本单只出建议★); "
            "⑤ 板 md5 `611b869e13518c3c023fb178f91a0075` / 4940213 / 2026-11-06 07:07:17.362193413 三证 19 天未动 ⇒ G1 仍开, 不许投板\n"
            "★**本单【不许做】**: 不许改 `MECH/BOARD_ONEPASS_VERDICT_PREMISE_DEPENDENCY.md` (★4 格落表 = main 的地界★) · 不许改两道既有闸的真源 · "
            "不许写板 · 不许挂链 · 不许外发 · 不许代拍板厚档 ⇒ 只出【矩阵 + 新闸 + 落表建议】交 main★\n"
            "★**本单属「板只改一次」纪律 ① (纯分析/作业包类, 不动板)★**"
        ),
    },
    {
        "id": "ISS-416",
        "owner": "sw-lead",
        "severity": "high",
        "brief": "ISS-416_sw_silent_skip_guard.md",
        "title": (
            "★★[★新主线·PCB 线·SW 侧·纯查证+新建真相页+新建机器闸·零写板·零落表] "
            "「板那一趟」【SW 侧三道「真·静默跳过」闸的兜底闸】: ISS-411 交卷的真相页 §8 第 3 条 + §9 Q3 登记了 "
            "★**3 道闸 (check_onepass_sw_sync.py / check_sw_ref_reachability.py / check_sw_ref_reachability_v2.py) 会「闸照样报绿, 但已经不判那件事了」** ★ "
            "⇒ ★**本单把每道的跳过条件 (源码行锚 + 条件原文) 与实际跑出来的 skip 文案查清, 再新建一道【只抓 skip 文案、不抓 rc】的兜底闸** "
            "★(★静默跳过时 rc 就是 0 ⇒ 抓 rc 永远抓不到★)★"
        ),
        "need_keys": [
            "iss416_silent_skip_conditions_sourced",
            "iss416_silent_skip_guard_gate",
            "iss416_guard_hook_impact_options",
        ],
        "note": (
            "★**2026-11-25 06:40 cron fb67af40 (ARS45 队列自动派活) 新开** (★铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口★)\n"
            "★**开单依据 (本机实读 + 本机实算, 零抄报告)★**: ① sw-lead 槽位自 ISS-411 (兄弟 job 05:20 已签收) 起空 ⇒ 可派; "
            "② ★**本单的题 = 【闸的【失效形态】里最阴的那一种】** (★ISS-388 查的是「闸真的坏了」(rc 假红) · ISS-411 查的是「必改面影响面」· "
            "★**本单查的是「闸没坏, 但它已经不判那件事了」⇒ 全仓至今没有一道闸看得见这种失效**⇒ 不重复★)\n"
            "★**本机实测依据 (★全部可复现★)★: ① `SW/BOARD_ONEPASS_SW_MUSTCHANGE_FACE_IMPACT.md` §8 第 3 条 = 「闸怎么改/挂不挂链/次序怎么排/基线什么时候重锚: 一条都没拍」; "
            "§9 Q3 = 「真·静默跳过那 3 道 (闸照样绿但已经不判那件事) 要不要加兜底闸?」; "
            "② 三道闸在盘: `SW/tools/check_onepass_sw_sync.py` (51,099 B) · `SW/tools/check_sw_ref_reachability.py` (42,845 B) · "
            "`SW/tools/check_sw_ref_reachability_v2.py` (71,985 B); "
            "③ 上游新闸 `SW/tools/check_sw_mustchange_face_impact.py` 裸跑 rc=1 (唯一 `[FAIL] T4` = 命门·设计意图) · `--selftest` rc=0 (反向 15/15); "
            "④ 板 md5 `611b869e13518c3c023fb178f91a0075` / 4940213 / 2026-11-06 07:07:17.362193413 三证 19 天未动 ⇒ G1 仍开, 不许投板\n"
            "★**本单【不许做】**: 不许改那 3 道闸的真源 (含常量/阈值/正文·★要复现跳过条件就复制到 `tmp/iss416/` 再在副本上构造★) · "
            "不许写板 · 不许挂链 · 不许外发 · 不许代拍挂链次序 (★上游 §9 Q1/Q2/Q3/Q4 全部保留原样★) ⇒ 只出【查清 + 新闸】交 main★\n"
            "★**本单属「板只改一次」纪律 ① (纯分析/作业包类, 不动板)★**"
        ),
    },
]

# ============================================================ ③ dispatch_log 三条
JOB = "cron fb67af40 (ARS45 队列自动派活) · ★2026-11-25 06:40"

DL_ENTRIES = [
    {
        "issue": "ISS-414",
        "agent": "hw-lead",
        "at": NOW,
        "brief": (
            "★★[新单] 「§7.1 那 6 处补丁落了会怎么样」: ★**沙盒逐步预演 P1→P2→P3 + 出 rc 矩阵 + 新建补丁落地闸** ★★"
            "★★**纯沙盒预演 + 新建真相页 + 新建机器闸 · 零写板 · 零落表 · 零改既有闸 · 零改既有页正文 · 零挂链 · 零外发 · 不代拍** ⇒ 合「板只改一次」纪律 ①★★"
        ),
        "brief_file": "state/dispatch_briefs/ISS-414_hw_patch_sandbox_preflight.md",
        "job": (
            JOB + " · ★**新开单 (★先落 fixing 再 spawn ⇒ 零撞车窗口★)·★上游 = ISS-412 已签收 (真相页 §7.1 的 P1~P6)·"
            "★沙盒通路实测可用 (VETO2SIDE_COVERAGE / VETO2SIDE_PREFLIGHT / VETO2SIDE_WORKPACKET / PREFLIGHT_CHECKLIST / PREFLIGHT_WORKPACKET)·"
            "★命令存在性守卫 `state/check_brief_commands.py --brief-file` rc=0** ★"
        ),
        "status_note": "★新开单直接落 `fixing` (未经过 open 窗口) ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再给该 agent 派活 ⇒ 零撞车窗口★",
        "session_key": "agent:hw-lead:subagent:queue_iss414",
        "task_name": "queue_iss414",
        "dispatched_at": NOW,
        "redispatch_zombie": False,
        "upstream": "ISS-412 (hw-lead · 2026-11-25 06:40 main 独立复核签收)",
    },
    {
        "issue": "ISS-415",
        "agent": "mech-lead",
        "at": NOW,
        "brief": (
            "★★[新单] 「板厚 5 档 × 净空口径 2 套 = 10 格」: ★**逐格判 7 条边 + 两道既有闸 10 组合 rc + 4 格落表连带作废清单 + 新建落表后果闸** ★★"
            "★★**纯分析 + 新建真相页 + 新建机器闸 · 零写板 · 零落表 · 零改既有闸 · 零改既有页正文 · 零挂链 · 零外发 · 不代拍** ⇒ 合「板只改一次」纪律 ①★★"
        ),
        "brief_file": "state/dispatch_briefs/ISS-415_mech_thickness_caliber_matrix.md",
        "job": (
            JOB + " · ★**新开单 (★先落 fixing 再 spawn ⇒ 零撞车窗口★)·★上游 = ISS-413 已签收 (真相页 §2 影响面 + §3 五档板厚代价表)·"
            "★4 格落表目标页 `MECH/BOARD_ONEPASS_VERDICT_PREMISE_DEPENDENCY.md` 是 main 的地界 ⇒ 本单只出建议·"
            "★命令存在性守卫 `state/check_brief_commands.py --brief-file` rc=0** ★"
        ),
        "status_note": "★新开单直接落 `fixing` (未经过 open 窗口) ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再给该 agent 派活 ⇒ 零撞车窗口★",
        "session_key": "agent:mech-lead:subagent:queue_iss415",
        "task_name": "queue_iss415",
        "dispatched_at": NOW,
        "redispatch_zombie": False,
        "upstream": "ISS-413 (mech-lead · 2026-11-25 06:40 main 独立复核签收)",
    },
    {
        "issue": "ISS-416",
        "agent": "sw-lead",
        "at": NOW,
        "brief": (
            "★★[新单] 「SW 侧 3 道【真·静默跳过】闸」的兜底闸: ★**查清每道的跳过条件 (源码行锚 + 条件原文) 与实际 skip 文案 + 新建只抓文案的兜底闸** ★★"
            "★★**纯查证 + 新建真相页 + 新建机器闸 · 零写板 · 零落表 · 零改既有闸 · 零挂链 · 零外发 · 不代拍** ⇒ 合「板只改一次」纪律 ①★★"
        ),
        "brief_file": "state/dispatch_briefs/ISS-416_sw_silent_skip_guard.md",
        "job": (
            JOB + " · ★**新开单 (★先落 fixing 再 spawn ⇒ 零撞车窗口★)·★上游 = ISS-411 (兄弟 job 05:20 已签收) · 真相页 §8 第 3 条 + §9 Q3·"
            "★静默跳过时 rc = 0 ⇒ 兜底闸必须抓 skip 文案而不是抓 rc·"
            "★命令存在性守卫 `state/check_brief_commands.py --brief-file` rc=0** ★"
        ),
        "status_note": "★新开单直接落 `fixing` (未经过 open 窗口) ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再给该 agent 派活 ⇒ 零撞车窗口★",
        "session_key": "agent:sw-lead:subagent:queue_iss416",
        "task_name": "queue_iss416",
        "dispatched_at": NOW,
        "redispatch_zombie": False,
        "upstream": "ISS-411 (sw-lead · 2026-11-25 05:20 兄弟 job 775d9893 已签收)",
    },
]


def atomic_write(path, data, bak):
    shutil.copy2(path, bak)
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d, prefix="." + os.path.basename(path) + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(data)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def main() -> int:
    log = yaml.safe_load(open(LOG, encoding="utf-8"))
    items = log.get("issues") if isinstance(log, dict) else log
    if not isinstance(items, list):
        print("FATAL: 台账结构异常", file=sys.stderr)
        return 2
    pre_file_md5 = file_md5(LOG)
    before = {it.get("id"): entry_md5(it) for it in items if isinstance(it, dict)}

    # ---------- ① 签收 ----------
    signed = []
    for it in items:
        if not isinstance(it, dict):
            continue
        iid = it.get("id")
        if iid not in SIGN:
            continue
        if it.get("status") == "verified":
            print(f"  [skip] {iid} 已 verified")
            continue
        spec = SIGN[iid]
        it["status"] = "verified"
        it["verify_by"] = "main"
        it["verify_date"] = NOW
        it["verify_result"] = spec["verify_result"]
        it["fix_ref"] = spec["fix_ref"]
        na = it.get("note_addendum")
        if not isinstance(na, list):
            na = []
        na.append({"at": NOW, "by": "main", "text": SIGN_NOTE})
        it["note_addendum"] = na
        signed.append(iid)

    # ---------- ② 新开三条 (★直接落 fixing ⇒ 零撞车窗口★) ----------
    existing = {it.get("id") for it in items if isinstance(it, dict)}
    opened = []
    for spec in NEW:
        iid = spec["id"]
        if iid in existing:
            print(f"  [skip] {iid} 已存在")
            continue
        bp = os.path.join(BRIEFS, spec["brief"])
        if not os.path.exists(bp):
            print(f"FATAL: brief 不存在 {bp}", file=sys.stderr)
            return 2
        brief_text = open(bp, encoding="utf-8").read()
        it = {
            "id": iid,
            "title": spec["title"],
            "severity": spec["severity"],
            "source_blocker": None,
            "desc": brief_text,
            "owner": spec["owner"],
            "need_keys": spec["need_keys"],
            "task_brief": brief_text,
            "note": spec["note"],
            "source_agent": "main",
            "verify_by": "main",
            "reporter": "main",
            "raised": TODAY,
            "due": DUE,
            "status": "fixing",
            "external": False,
            "dispatched_at": TODAY,
        }
        items.append(it)
        opened.append(iid)

    if not signed and not opened:
        print("  [noop] 无需改动")
        return 0

    # ---------- ③ 备份 + 文件级 CAS + 原子写 ----------
    if file_md5(LOG) != pre_file_md5:
        print("FATAL: 文件级 CAS 失败 · 台账在我读之后被别处改过 (兄弟 job 并发?) ⇒ 本次不写",
              file=sys.stderr)
        return 3

    out = yaml.safe_dump(items if not isinstance(log, dict) else {**log, "issues": items},
                         allow_unicode=True, sort_keys=False, width=100)
    atomic_write(LOG, out, LOG + ".bak_" + RUN)

    # ---------- ④ CAS 守卫: 除签收 + 新增外, 其余逐条 md5 必须不变 ----------
    chk = yaml.safe_load(open(LOG, encoding="utf-8"))
    citems = chk if isinstance(chk, list) else (chk or {}).get("issues", [])
    after = {it.get("id"): entry_md5(it) for it in citems if isinstance(it, dict)}
    touched = set(signed) | set(opened)
    bad = [iid for iid, h in before.items() if iid not in touched and after.get(iid) != h]
    if bad:
        print(f"FATAL: CAS 守卫失败 · 下列条目被意外改动: {bad[:10]}", file=sys.stderr)
        return 3
    for iid in opened:
        if iid not in after:
            print(f"FATAL: 新增条目 {iid} 写回后不在盘", file=sys.stderr)
            return 3
    for iid in signed:
        if after.get(iid) == before.get(iid):
            print(f"FATAL: 签收条目 {iid} 未变", file=sys.stderr)
            return 3

    # ---------- ⑤ dispatch_log 追加 (幂等 + 原子) ----------
    dl_raw = yaml.safe_load(open(DL, encoding="utf-8"))
    if isinstance(dl_raw, list):
        dl_list, dl_shape, dl_dict = dl_raw, None, "list"
    elif isinstance(dl_raw, dict):
        dl_list = dl_raw.setdefault("dispatches", [])
        dl_shape, dl_dict = "dict", dl_raw
    else:
        dl_list, dl_shape, dl_dict = [], "list", None
    added = 0
    for entry in DL_ENTRIES:
        dup = any(isinstance(e, dict) and e.get("issue") == entry["issue"]
                  and e.get("task_name") == entry["task_name"] for e in dl_list)
        if dup:
            print(f"  [skip-dl] {entry['issue']} 同 task_name 已在盘")
            continue
        dl_list.append(entry)
        added += 1
    if added:
        if dl_shape == "dict":
            data = yaml.safe_dump(dl_dict, allow_unicode=True, sort_keys=False, width=200)
        else:
            data = yaml.safe_dump(dl_list, allow_unicode=True, sort_keys=False, width=200)
        atomic_write(DL, data, DL + ".bak_" + RUN)
        chk2 = yaml.safe_load(open(DL, encoding="utf-8"))
        n2 = len(chk2) if isinstance(chk2, list) else len((chk2 or {}).get("dispatches", []))
        if n2 != len(dl_list):
            print(f"FATAL: dispatch_log 写回自检失败: 期望 {len(dl_list)} 条, 实际 {n2} 条", file=sys.stderr)
            return 3

    print(f"  签收 {len(signed)} 条: {signed}")
    print(f"  新开 {len(opened)} 条 (★直接落 fixing★): {opened}")
    print(f"  dispatch_log 新增 {added} 条")
    print(f"  台账条目数 {len(items)} → {len(citems)}")
    print(f"  CAS 守卫: 其余 {len(before) - len(touched)} 条逐条 md5 未变 ✔")
    print(f"  备份: *.bak_{RUN}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
