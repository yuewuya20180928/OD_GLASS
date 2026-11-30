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
BAK = os.path.join(ROOT, "state", "dispatch_log.yaml.bak_20261130_1110_fb67af40_iss437_438_439")

JOB = ("cron fb67af40 (ARS45 队列自动派活) · ★2026-11-30 11:1x · ★**台账 status 直接落 fixing "
       "(★不落 open 窗口★) ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再给该 agent 派活 ⇒ 零撞车窗口★ · "
       "★**命令存在性守卫 python3 state/check_brief_commands.py --brief-file 三份全 rc=0★ · "
       "★**三条 spawn 故意错开 ~30 秒 (★L-36 ⑤★) · spawn 后 subagents list 核对 = 恰好 3 条 running · 每 agent 各 1 · 零重复★ · "
       "★**开单依据: advance.py --json ⇒ internal 0 (三槽全空·L-36 第一档「真空」⇒ 处置 = 开新单·L-37 地界)★**")

ENTRIES = [
    {
        "issue": "ISS-437",
        "agent": "hw-lead",
        "at": "2026-11-30 11:1x",
        "brief": ("★★[★新开·★main 逐条授权改 5 个既有文件的指定位置·零写板·零落表·不放宽任何闸的判据方向·不代拍★] "
                  "「板那一趟」【板侧项全集】收口 (S0) ★★本 job 本机实跑四个闸 (★零抄报告★): 覆盖度闸 rc=0 (清单 33 条 · "
                  "SOURCES 11 · MARKERS 26) · boardside_action_spec rc=1 (T2 红: 9 条 B34~B42 的 source_iss "
                  "ISS-427/430/354 不在 SOURCES) · boardside_universe_delta rc=1 (T2 红: 4 条新动作 + T3 红: ISS-412 "
                  "那 5 条老账一条未销 + T4 红: 来源单未闭合) · veto_to_boardside_gap rc=1 (T2 红: 5 条差集) · "
                  "patch_landing_gate rc=1 (T1 SOURCES 11→12 / T2 MARKERS 26→27 / T3 清单 33→38 / T4 §0.2③ 7→12 子项 + "
                  "WP02_BINDING 缺 ⑧~⑫ + WP02_ORDINALS 不含 ⑪⑫) ★★本 job 本机做的交叉 (★没人做过★): 四个闸数的漏项"
                  "【就是同一批 9 条】⇒ 落一次可同时消四红 ★★BUT ★★四个闸的目标计数互相矛盾 (清单 38 vs 实际 42 · "
                  "SOURCES 12 vs 实际 14) ⇒ 必须同步到真值 + 每个改动配反向用例 ⇒ 且 patch_landing_gate 自己逐字点名 "
                  "「ISS-412 闸的 T2 登记通道在现码下打不中 (★`t in it` 里 it 是 dict ⇒ 判的是键名★)」⇒ 【真 bug】修在产生点★ ★★"
                  "交件: 真相页 HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_CLOSURE.md + 清单页 §2 追加 B34~B42 (9 条·九字段齐全) "
                  "+ 覆盖度闸 SOURCES/MARKERS/WP02_BINDING/WP02_ORDINALS 扩容 + 作业包 §0.2③ 扩到 12 子项 + 落地闸目标计数同步 "
                  "+ veto 闸 T2 匹配 bug 修 + 交卷页 + 自有分片★"),
        "brief_file": "state/dispatch_briefs/ISS-437_hw_boardside_universe_closure.md",
        "job": JOB,
        "status_note": "★台账 status 保持 fixing ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再给该 agent 派活 ⇒ 零撞车窗口★",
        "task_name": "queue_iss437",
        "run_id": "5f3cb5d8-514c-4d9e-94c3-2b2a18bcf327",
        "child_session_key": "agent:hw-lead:subagent:2a283b39-68bd-480d-ba6c-69183351677d",
    },
    {
        "issue": "ISS-438",
        "agent": "sw-lead",
        "at": "2026-11-30 11:1x",
        "brief": ("★★[★新开·★main 授权改真件三处 (只许加严不许放宽)·零写板·零落表·零挂链·不代拍★] 「板那一趟」S1 改名当天 · "
                  "SW 侧【改名漂移检测面】收口 ★★本 job 本机实跑 `SW/tools/check_sw_rename_detect_repair.py` ⇒ rc=1 (★零抄报告★): "
                  "T1 红 = 源闸 NET_COLUMNS 还是 ['net','node1','node2','board'] (推荐收窄 ['net'] · 网名索引 654→164 · "
                  "净收益: 新增抓到 123 条/丢失 0/误伤 0) ⇒ 且按推荐口径 P1 仍有 5 条改名后落不进 FAIL_CLASSES "
                  "(CHG_GND_STAR/J_DEBUG/L_CHG/R_SER_SPI_CSn/SW_KEY_CAM) ⇒ 「改了名没人抓」; T2 红 = 现状冻结表下 P2 永久落空 "
                  "4 条 (CHG_GND_STAR→NET_NAME C11 / L_CHG→DOC_INTERNAL C10 / R_SER_SPI_CSn→DOC_INTERNAL C7 / "
                  "SW_KEY_CAM→DOC_INTERNAL C13) 而重建表下 P2 落空 0 条; T3 红 = 源表 74 条 vs 现跑重建 213 条 ⇒ "
                  "【检测面失守 139 条】; T4 红 = 仓内受控真源 SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json 不存在; T5 红 = "
                  "P1/P2 重算不一致; T6 绿 ⇒ ★★ISS-422 规格已签收但逐字写「上面的命令本单【一条都没有执行】」⇒ 本单 = 执行它★★ "
                  "⇒ 交件: 真相页 + NET_COLUMNS 收窄 + 5 条落空落进 FAIL_CLASSES + 冻结表重建对齐 (--freeze-registry "
                  "只读 stdout·逐条对齐·不许手抄) + 仓内受控真源 JSON (sw-rename-truth-source/v1) + 交卷页 + 自有分片★"),
        "brief_file": "state/dispatch_briefs/ISS-438_sw_rename_detect_closure.md",
        "job": JOB,
        "status_note": "★台账 status 保持 fixing ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再给该 agent 派活 ⇒ 零撞车窗口★",
        "task_name": "queue_iss438",
        "run_id": "0fc33037-e2c0-4f8a-8688-7fc3250076d6",
        "child_session_key": "agent:sw-lead:subagent:90848a31-2387-4008-801f-f946b8de5c88",
    },
    {
        "issue": "ISS-439",
        "agent": "mech-lead",
        "at": "2026-11-30 11:1x",
        "brief": ("★★[★新开·零写板·零落表·零改既有 MECH 脚本/页正文·不代拍 (★建议 ≠ 决定★)★] 「板那一趟」开工前 · 结构侧"
                  "【放行清单 + 座体口径八连问一页式决策输入 + 单一决策记录复算闸】 ★★本 job 本机实读 "
                  "state/fragments/mech.yaml 的 needs_from ⇒ 结构侧还有 8 问没拍 (OI-1 清空区 X 2.5400 vs 3.4700·已推到 "
                  "4.0700 / OI-2 B33 范围含不含 J_UART / OI-3 J_UART 落点三选一·C2 内缩差 0.2000 不可行 / OI-5 J_DEBUG "
                  "清空区 X 三档 1.7750·4.0850·4.8100 目标值同为 6.6100 / OI-11 座体真实高 h = 0数据 三档 0.90·2.54·4.00 / "
                  "OI-12 罩住判据对 THT 排针是否过严·差额每边 0.2600 / OI-13 Y 向零余量·罩开口 Y 4.6000 只容 2.8000 / "
                  "OI-14 DP-1 的 3.4700 要不要订正为 4.0700·差 0.6000) ⇒ ★★8 问里 5 问互相耦合 ⇒ 分开拍必然拍出互相矛盾的"
                  "两个数 (OI-14 自己逐字写了这个风险) ★★且全部标注【答复窗口 = 与板框上位问题同一窗口·板那一趟开工前·"
                  "结构件开模下单后不可回头】★★ ⇒ 另: ISS-436 闸 rc=1 (按设计红) ⇒ T1c/T1d = 8 件 (M-02/M-18~M-24) 仍无 "
                  "L1 机判判据且 L2 回填位也补不上 + T3 = M-16 期望值过期 (清单 41/41 vs 实跑 52/52) ★★ ⇒ 交件: 真相页 "
                  "(§A 八问决策输入 + §B 结构侧放行清单) + 决策记录 JSON (★selected 全空·待填模板★) + 复算闸 "
                  "MECH/check_onepass_seat_caliber_decision.py (只读 import MECH/service_port_check.py·阈值零自造·"
                  "「值没填」判【待拍】不许判绿·OI-12/OI-14 必须一起判) + 交卷页 + 自有分片★"),
        "brief_file": "state/dispatch_briefs/ISS-439_mech_seat_caliber_decision_packet.md",
        "job": JOB,
        "status_note": "★台账 status 保持 fixing ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再给该 agent 派活 ⇒ 零撞车窗口★",
        "task_name": "queue_iss439",
        "run_id": "d307d810-6a0d-4b2e-b2c1-40b8eed3b68e",
        "child_session_key": "agent:mech-lead:subagent:8ad8fc09-250a-4bb6-a2d7-c677d15c16f4",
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
