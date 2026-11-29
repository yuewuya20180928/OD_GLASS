#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★_apply_20261129_2340_cron775d_open423_424.py★

★**job**: cron `775d9893` (ARS45 继续执行后继计划) · 2026-11-29 23:4x
★**做什么**: 新开 ISS-423 (mech-lead) / ISS-424 (sw-lead)

★**为什么本 job 代开这 2 条 (★本机实读, 零抄任何 agent 报告★)**:
  ① `state/advance.py --json` ⇒ internal **0** / approvals **0** / decisions **40** / waiting **0**
  ② 台账 16 条 `open` 的 owner = boss 5 + main 11 ⇒ 全在 `AGENT_ROLE={hw-lead,sw-lead,mech-lead}` 可派域之外 ⇒ 队列真空
  ③ ★**hw-lead 槽位被 ISS-420 占住, 但它【不是僵尸 fixing】** ⇒ 它的沙盒臂 `state/iss420_s8_official_anchor_arm.sh`
     (★PID 2397445 · 23:38 仍在写 `logs/iss420/01_arm_route.log`·跑 A* 套链★) **仍在真跑**
     ⇒ ★**保持 fixing · 不重派 (重派 = 第二条臂 = 板面证据链污染) · 不签收 (交卷页 B2-4 六个读数还是「见下」)**
  ④ ★**mech-lead / sw-lead 两个槽位已于 22:3x 由 main 签收 ISS-421/422 释放** ⇒ 现在是真空
  ⑤ ★**兄弟 job `fb67af40` (队列自动派活) 23:2x 那趟明确让路** (★`state/ROUND_LOG_fb67af40_2026-11-29_2325.md` §0 逐字:
     「兄弟 job `775d9893` 此刻正在跑且其本轮计划里明确写着为 mech-lead / sw-lead 两条新单并派出 ⇒ 本 job 不新开单、不派活」★)
     ⇒ ★**本 job 代开这 2 条 ⇒ 撞 ISS 号与撞同一 agent 写会话 (R18) 的风险 = 0**

★**两条单的性质 (★全部合「板只改一次」纪律 ①: 纯查证/纯分析/新建真相页/新建机器闸·零写板★)**:
  - ISS-423 → mech-lead : 老板 optionC 待拍项 (due 2026-11-30) 里 C1 (板加宽/加高) 的【结构侧可行域机器判决】
                          ★**MECH 侧候选帧只有 3 个 (160×100 / 60×30 / 60×15)·没有任何加宽档 ⇒ C1 从来没被判过一次**
  - ISS-424 → sw-lead   : 45 条 unconnected 的【固件使用面全表 + 方案 C4 分级判据】
                          ★**今天只覆盖 9 条 (ISS-338)·剩 36 条 (含 23 条高速 DSI/CSI 腿) 一行读数都没有**

★**铁律**:
  - ① 零写板 / 零落表 / 零改既有闸 / 零改既有页正文 / 零挂链 / 零外发 / 未代老板拍板
  - ② CAS 守卫: 除这 2 条新增外, 其余全部条目逐条 yaml 序列化 md5 必须逐字不变
  - ③ 原子写: 先写 .tmp 再 os.replace
  - ④ 幂等: 已存在 ⇒ 跳过
"""
import hashlib
import os
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "issue_log.yaml")
BRIEFS = os.path.join(HERE, "dispatch_briefs")
RAISED = "2026-11-29"
DUE = "2026-12-02"

NEW = [
    {
        "id": "ISS-423",
        "owner": "mech-lead",
        "severity": "high",
        "brief_file": "ISS-423_mech_optionc_c1_widen_feasibility.md",
        "title": ("★★[★新主线·PCB 线·MECH 侧·纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表] 「板那一趟」方案 C1 (板加宽/加高) 的"
                  "【结构侧可行域机器判决】★★ (★本机实读: 老板 2026-11-29 22:5x 新登记的 optionC 待拍项 (due 2026-11-30) 里 C1 = "
                  "『板加宽 (x 方向 +10..20mm) 或加高』·原文自己写着『结构侧要确认边框』★ ⇒ ★**但 MECH 侧现役候选帧只有 3 个 "
                  "(B160x100 160×100 / F30A 60×30 / P60x15 60×15)·`MECH/board_frame_feasibility.py` L100~L133 的 FRAMES 里"
                  "没有任何加宽档 ⇒ 「加宽到多宽」在结构侧从来没有被判过一次★ ⇒ ★**且现役判决是「B160x100 36 档全红」"
                  "(V 链 −68.00 / L 链 −85.50 与板厚无关) ⇒ 「加宽」在结构侧是『板更大 ⇒ 链需求更大 ⇒ 更红』还是『存在某个加宽窗口能翻绿』"
                  "今天没人算过★ ⇒ ★**而 `MECH/BOARD_FRAME_DECISION_INPUT.md:131` 早就写过一句死穴: 『加宽本身在产品侧撞墙: "
                  "板宽 15mm 是结构约束 (镜腿宽度) ⇒ 草图板可以随便加, 产品板不能』⇒ 答案必然分【上位轴 甲/乙 × 下位轴 加宽档】两层★"
                  "⇒ ★**本单要回答: 老板拍 C1 之前必须有的那个结构侧数字**★)"),
        "desc": ("★**本单的核心问题**: ★**「方案 C1 (板加宽 x +10..20mm 或加高) 在结构侧到底成不成立? 加宽窗口在哪几档? "
                 "不成立的话是哪条判据先断的?」** ★\n"
                 "★**为什么现在问**: ★**老板的 optionC 待拍项 due 2026-11-30 (明天) · C1 的原文自己写着「结构侧要确认边框」· "
                 "而 MECH 侧从来没有加宽档的判决 ⇒ 老板手上没有 C1 的代价数** ★\n"
                 "★**交付四件**: ★**① 真相页 `MECH/BOARD_ONEPASS_OPTIONC_C1_WIDEN_FEASIBILITY.md` (§0 一句话 + §1 候选集定义 + "
                 "§2 逐档机器判决表 + §3 上位轴×下位轴两层结论 + §4 「越加越红」的机器验证 + §5 与 C3 的边界 + §6 给 main 的问句 + "
                 "§7 证据分级与复现命令) · ② 新闸 `MECH/check_optionc_c1_widen_feasibility.py` (T1~T6 + `--selftest` ≥6 条反向用例) · "
                 "③ 自有分片 `state/fragments/mech.yaml` (≥1 条 `iss423_` 前缀) · ④ 交卷页 `HANDOFF/2026-11-29_mech-lead_ISS423_*.md`** ★\n"
                 "★**★main 的 7 条裁决已写进 brief (§0)★**: Q1 派生档不改权威表 (`BOARD_FRAME_CALIBER.md` §2 cal:FRAMES = main 地界) · "
                 "Q2 只读复用 `MECH/board_frame_feasibility.py` 的判据来源 (阈值零漂移) · Q3 库缺失必须 fail-closed (ISS-418 假绿同款) · "
                 "Q4 结论必须分两层 (上位轴 × 下位轴) · Q5 C1 与 C3 的边界只给提示不代拍 · Q6 新闸不挂链 (恒红闸不传递信息) · "
                 "Q7 零写板 (板三证逐字不变)"),
        "need_keys": ["iss423_c1_widen_candidate_set", "iss423_c1_widen_verdict_table",
                      "iss423_two_axis_conclusion", "iss423_c1_widen_gate_t1_t6"],
        "note": ("★**2026-11-29 23:4x cron 775d9893 (ARS45 继续执行后继计划) 新开** (★铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口★)\n"
                 "★**开单依据 (本机实读 + 本机实算, 零抄报告)★**: ① `state/advance.py --json` ⇒ internal **0** (台账 16 条 `open` 的 "
                 "owner = boss 5 + main 11 ⇒ 全在可派域之外 ⇒ 队列真空) ② ★**hw-lead 被 ISS-420 占住且那是真在飞 (沙盒臂 23:38 仍在写) ⇒ "
                 "不碰** ③ ★**mech-lead / sw-lead 两个槽位 22:3x 签收 ISS-421/422 后空出** ④ ★**兄弟 job `fb67af40` 23:2x 那趟明确让路** "
                 "(`state/ROUND_LOG_fb67af40_2026-11-29_2325.md` §0) ⇒ ★**本 job 代开这 2 条** ★\n"
                 "★**性质**: ★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸** ★ ⇒ ★**零写板 · 零落表 · 零改既有闸 · 零改既有页正文 · "
                 "零挂链 · 零外发 · 不代拍 · 不自签** ★"),
    },
    {
        "id": "ISS-424",
        "owner": "sw-lead",
        "severity": "high",
        "brief_file": "ISS-424_sw_unc45_fw_usage_c4_grading.md",
        "title": ("★★[★新主线·PCB 线·SW 侧·纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表] 「板那一趟」45 条 unconnected 的"
                  "【固件使用面全表 + 方案 C4 分级判据】★★ (★本机实读: 老板 optionC 待拍项 (due 2026-11-30) 的 C4 = 『不归零, 把 45 条按"
                  "『可布 / 不可布』分级放行 (带遗留清单投板) ⇒ 必须在 Gerber 评审页显式登记』·main 的建议默认值 = C4 ★ ⇒ ★**但今天固件侧"
                  "只覆盖了 45 条里的 9 条** (`SW/ONETRIP_ZERO_COPPER_SINGLE_END_FW_USAGE.md` ISS-338 §2 = 9 行逐条引用表; 其 §0 逐字"
                  "『官方板 DRC unconnected_items = 45 条, 涉及 43 个网名』) ★ ⇒ ★**缺口 = 36 条, 其中 23 条是高速 DSI/CSI 腿 — "
                  "恰恰是「能不能放行」的分水岭, 而它们一行固件读数都没有★ ⇒ ★**且方法论现成: ISS-338 §1-4 逐字「为什么『SW/** 零引用』"
                  "≠『固件不用』』+ §1-3「不然『0 命中』可以是『扫错了』』⇒ 不许用 grep 没命中就说固件不用这种会假绿的写法★ "
                  "⇒ ★**本单要回答: C4 那张遗留清单的固件侧依据是什么**★)"),
        "desc": ("★**本单的核心问题**: ★**「如果老板拍 C4 (45 条不归零, 分级放行 + 遗留清单显式登记), 那份遗留清单的固件侧依据是什么? "
                 "45 条 unc 每一条: 固件到底用不用? 用了的话不布通会缺什么功能?」** ★\n"
                 "★**为什么现在问**: ★**C4 是 main 给老板的建议默认值 · C4 的产物就是一张清单 · 而这张清单今天缺 36 行 (含 23 条高速腿)** ★\n"
                 "★**交付四件**: ★**① 真相页 `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` (§0 一句话 + §1 今天的 unc 读数 (现跑 "
                 "fresh DRC 不许抄) + §2 逐条表 (网名/端点/域/引用形态/判定/置信度/证据等级) + §3 高速腿专表 + §4 C4 三桶判据 + 初步归桶 + "
                 "遗留清单可机读格式 + §5 零命中自证 + §6 给 main 的问句 + §7 证据分级与复现命令) · ② 新闸 "
                 "`SW/tools/check_sw_unc45_fw_usage.py` (T1~T6 + `--selftest` ≥6 条反向用例) · ③ 自有分片 `state/fragments/sw.yaml` "
                 "(≥1 条 `iss424_` 前缀) · ④ 交卷页 `HANDOFF/2026-11-29_sw-lead_ISS424_*.md`** ★\n"
                 "★**★main 的 7 条裁决已写进 brief (§0)★**: Q1 现跑 fresh DRC 复核 (不许抄 11-23 的旧数) · Q2 沿用 ISS-338 三层判据 + "
                 "零命中自证 · Q3 高速腿由功能语义判定不由 grep 判定 · Q4 给 C4 三桶判据 + 清单格式但不代拍分级 · Q5 新闸不挂链 · "
                 "Q6 零写板 · Q7 一件不许代拍 (分级 = 老板的活)"),
        "need_keys": ["iss424_unc_today_fresh_reading", "iss424_per_net_fw_usage_table",
                      "iss424_highspeed_leg_table", "iss424_c4_three_bucket_criteria"],
        "note": ("★**2026-11-29 23:4x cron 775d9893 (ARS45 继续执行后继计划) 新开** (★铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口★)\n"
                 "★**开单依据 (本机实读 + 本机实算, 零抄报告)★**: ① `state/advance.py --json` ⇒ internal **0** (队列真空·台账 16 条 `open` 的 "
                 "owner 全在可派域之外) ② ★**hw-lead 被 ISS-420 占住且那是真在飞 ⇒ 不碰** ③ ★**sw-lead 槽位 22:3x 签收 ISS-422 后空出** "
                 "④ ★**兄弟 job `fb67af40` 23:2x 那趟明确让路** ⇒ ★**本 job 代开这 2 条** ★\n"
                 "★**性质**: ★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸** ★ ⇒ ★**零写板 · 零落表 · 零改既有闸 · 零改既有页正文 · "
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

    after = {it.get("id"): hashlib.md5(canon(it).encode("utf-8")).hexdigest()
             for it in issues if isinstance(it, dict)}
    drift = [i for i, h in before.items() if after.get(i) != h]
    if drift:
        print(f"★CAS 守卫失败: {len(drift)} 条既有条目被改动 ⇒ 退出 (id: {drift[:5]})", file=sys.stderr)
        return 3

    if not added:
        print(f"两条均已存在 ⇒ 零写入 (幂等) · 跳过: {skipped}")
        return 0

    bak = LOG + ".bak_20261129_2340_cron775d_open423_424"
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
    bad = [i for i in added if st.get(i) != "open"]
    if bad:
        print(f"★落盘自检失败: {bad} 不是 open", file=sys.stderr)
        return 4
    print(f"✅ 新开 {len(added)} 条 (status=open): {added} (跳过已存在: {skipped})")
    print(f"   CAS 守卫通过 (其余 {len(before)} 条逐条 md5 未变) · 备份 {os.path.basename(bak)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
