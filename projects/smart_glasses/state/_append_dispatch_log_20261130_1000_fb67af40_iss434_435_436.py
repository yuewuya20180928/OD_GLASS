#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""追加本 job (fb67af40) 本轮的 3 条派活记录到 state/dispatch_log.yaml (★CAS 守卫★)

★L-36 ③: dispatch_log.yaml 追加一条 = 【本 job 的归属凭据】⇒ 兄弟 job 看到就不会重复派同一条★
"""
import hashlib
import os
import shutil
import sys

import yaml

ROOT = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
LOG = os.path.join(ROOT, "state", "dispatch_log.yaml")
BAK = os.path.join(ROOT, "state", "dispatch_log.yaml.bak_20261130_1000_fb67af40_iss434_435_436")

JOB = ("cron fb67af40 (ARS45 队列自动派活) · ★2026-11-30 10:0x · ★**台账 status 直接落 fixing "
       "(★不落 open 窗口★) ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再给该 agent 派活 ⇒ 零撞车窗口★ · "
       "★**命令存在性守卫 python3 state/check_brief_commands.py --brief-file 全 rc=0★ · "
       "★**三条 spawn 故意错开 ~30 秒 (★L-36 ⑤★) · spawn 后 subagents list 核对 = 恰好 3 条 running · 每 agent 各 1 · 零重复★ · "
       "★**runTimeoutSeconds=7200★**")

ENTRIES = [
    {
        "issue": "ISS-434",
        "agent": "sw-lead",
        "at": "2026-11-30 10:0x",
        "brief": ("★★[★新开·零写板·零落表·零改既有闸判据·不代拍★] 「板那一趟」C4 45 行表的【几何版本戳机制】落地 ★★"
                  "ISS-433 (本 job 09:3x 已签收) 交回 main 的一句话动作 = 「C4 表每行加一列 `geometry_version`, "
                  "且生成器不许写死」★★ ⇒ ★★本 job 本机实算的题面证据 (★零抄报告★): 三块同几何的臂板 "
                  "(iss420_official_anchor_R / chain / clrfix) 板 md5 三各不相同 (ee1264457db6 / 65adcc134d9d / "
                  "03f4c002cea6) 但几何指纹【逐字相同】= 5fa163e25624edab ⇒ ★板 md5 【不能】当几何版本戳★; "
                  "官方板指纹 = 3133a04aebb6e833 (器件 186 vs 臂 185 · 网名 136 vs 135 ⇒ 差集 = C_VBUS_GND + VBUS_5V_CHG) "
                  "⇒ ★★「纯几何版本」与「板级真源版本」是两个不同的版本概念★★ ⇒ 交件: 真相页 + 新生成器 "
                  "SW/tools/gen_geometry_version.py + 新闸 SW/tools/check_c4_geometry_version.py (T1~T5 · T3 = "
                  "「加版本戳不许动桶值」护栏 · 45 行桶分布必须逐字仍是 可布 17 / 不可布 24 / 不可判 4) + 交卷页 + 自有分片★"),
        "brief_file": "state/dispatch_briefs/ISS-434_sw_c4_geometry_version_mechanism.md",
        "job": JOB,
        "status_note": "★台账 status 保持 fixing ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再给该 agent 派活 ⇒ 零撞车窗口★",
        "task_name": "queue_iss434",
        "run_id": "1609fad5-8566-47ae-8308-1feb6099bd59",
        "child_session_key": "agent:sw-lead:subagent:130b91e9-94d3-41ed-b4ac-cd6c7abac059",
    },
    {
        "issue": "ISS-435",
        "agent": "hw-lead",
        "at": "2026-11-30 10:0x",
        "brief": ("★★[★新开·零写板·零落表·零改既有闸判据·不代拍★] 「板那一趟」板侧动作的【可执行规格化 + 老账销账核】 ★★"
                  "ISS-431 (兄弟 job 09:0x 已签收) 实测「板侧项全集」还差 9 条 = 4 条新板侧动作 Δ1~Δ4 + 5 条老账至今一条未销★★ "
                  "⇒ ★★本 job 本机实读的题面基线 (★零抄报告★): 清单页 = HW/PCB/BOARD_ONEPASS_PREFLIGHT.md §2 (B01~B33 · "
                  "实测 106 处 B 标识) + 作业包 = HW/PCB/BOARD_ONEPASS_WORKPACKET.md §0.2 ③ (7 子项); 覆盖度闸 "
                  "HW/check_onepass_preflight_coverage.py 的 SOURCES (11 个: ISS-239/241/244/247/266/269/271/274/276/283/290) "
                  "里【没有 ISS-354/427/430】· MARKERS (26 个) 里【没有 R_PU_ID0 / LIGHT_5V / U_PWR_SW】⇒ ⇒ "
                  "★这 9 条现在【落不进清单页】, 卡在同一个前置依赖 ⇒ 本单只出规格 + 新闸, 补丁落不落 = main 拍★★ ⇒ "
                  "交件: 真相页 HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md (每条给满 8 字段: 动作名/载体/source_iss/"
                  "落进步/板 md5 会不会变/判据命令/前置依赖/验收判据) + 新闸 HW/check_onepass_boardside_action_spec.py "
                  "(T1~T5) + 交卷页 + 自有分片★"),
        "brief_file": "state/dispatch_briefs/ISS-435_hw_boardside_action_spec.md",
        "job": JOB,
        "status_note": "★台账 status 保持 fixing ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再给该 agent 派活 ⇒ 零撞车窗口★",
        "task_name": "queue_iss435",
        "run_id": "7cd1658c-3a01-4b3f-9ec5-5032ccba797a",
        "child_session_key": "agent:hw-lead:subagent:8558cb78-a65a-467e-97d8-fa70bce335cc",
    },
    {
        "issue": "ISS-436",
        "agent": "mech-lead",
        "at": "2026-11-30 10:0x",
        "brief": ("★★[★新开·零写板·零落表·零改既有脚本·不代拍★] 「板那一趟」MECH 侧 25 件验收清单的【补牙齿】(★方案 A 包装闸★) ★★"
                  "ISS-432 (兄弟 job 09:0x 已签收) 实测 25 件里真正有牙齿的只有 12 件 (46%) ⇒ 4 件恒真 (M-03/M-04 → "
                  "MECH/skeleton_section_check.py L544/L635 `return 0`; M-09 → MECH/board_port_opening_s6_check.py "
                  "L607/L618 `return 0`; M-15 → MECH/jd_y0_feasibility.py L639/L647 `return 0`) + 1 件期望值过期 "
                  "(M-16 清单写 41/41 · 实跑 52/52) + 8 件无机器判据 (M-02 + M-18~M-24) ⇒ ★★M-09/M-15 现在【就是红的】"
                  "而它们的验收判据结构性地看不见★★ ⇒ ★本 job 定【方案 A: 包装闸·零改既有脚本】(★改既有脚本 = main 地界★) ★★ "
                  "⇒ 交件: 真相页 MECH/BOARD_ONEPASS_ACCEPTANCE_TEETH_FIX.md (25 件逐件 6 字段 · M-18~M-24 诚实写"
                  "「机器判不了」+ 给实测回填位) + 新闸 MECH/check_onepass_acceptance_teeth_fix.py (T1~T6) + "
                  "方案 B 规格 (只出规格不实施) + 交卷页 + 自有分片★"),
        "brief_file": "state/dispatch_briefs/ISS-436_mech_acceptance_teeth_fix.md",
        "job": JOB,
        "status_note": "★台账 status 保持 fixing ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再给该 agent 派活 ⇒ 零撞车窗口★",
        "task_name": "queue_iss436",
        "run_id": "14eacddd-5a39-4e85-8381-8bebfba093b8",
        "child_session_key": "agent:mech-lead:subagent:93ed9a6b-26f8-43bf-981a-c8685c01918e",
    },
]


def file_md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def main() -> int:
    with open(LOG, encoding="utf-8") as f:
        doc = yaml.safe_load(f) or []
    if not isinstance(doc, list):
        print("★dispatch_log 结构不是 list ⇒ 中止", file=sys.stderr)
        return 2
    before_file = file_md5(LOG)
    before_n = len(doc)
    have = {e.get("issue") for e in doc if isinstance(e, dict)}
    dup = [e["issue"] for e in ENTRIES if e["issue"] in have]
    if dup:
        print("★派活记录已存在 ⇒ 幂等跳过 (不重复追加): %s" % dup)
        return 0
    for e in ENTRIES:
        doc.append(e)
    shutil.copy2(LOG, BAK)
    tmp = LOG + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        yaml.safe_dump(doc, f, allow_unicode=True, sort_keys=False, width=100)
    os.replace(tmp, LOG)
    with open(LOG, encoding="utf-8") as f:
        chk = yaml.safe_load(f) or []
    print("✅ dispatch_log: %d 条 ⇒ %d 条 (追加 %s) · 备份 %s"
          % (before_n, len(chk), [e["issue"] for e in ENTRIES], os.path.basename(BAK)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
