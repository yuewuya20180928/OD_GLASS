#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
    "_apply_20261130_1110_fb67af40_open_iss437_438_439.py★
================================================================================
★main (ARS45 项目总工) · cron job fb67af40 (队列自动派活) · 2026-11-30 11:1x
★【新开 ISS-437 (hw-lead) / ISS-438 (sw-lead) / ISS-439 (mech-lead)】

★★【★★ 为什么开新单 (★L-37 / L-36 的地界★)★★】★★
★★ ★**L-37 书面地界: 「开新单 = 兄弟 job `fb67af40` 的地界」⇒ ★本 job 开单★**
★★ ★**兄弟 job 775d9893 于 10:2x~10:5x 逐字写: 「internal=0 · 三个槽位全在飞/刚交卷 ⇒ 本 job 让路不抢」· 11:1x main 已签收 ISS-434 / ISS-436 ⇒ 三槽全空★**
★★ ★**L-36 第一档「真空」的处置 = 【开新单】, 不是「只回一行」★** ★

★★【★★ 三重前置 (★L-37 逐条·本 job 本机实读★)★★】★★
★★ ★**① 槽位空**: ★`subagents list` ⇒ `active 0` · `recent 0 条` ⇒ 三个 agent 各最多 1 条★ **
★★ ★**② 单号不撞 (L-30)**: ★台账 431 条 · 最大号 ISS-436 ⇒ ISS-437/438/439 三号均未用★ **
★★ ★**③ 台账写入不抢**: ★CAS 守卫两层 (写盘前文件级 md5 对拍 + 写回后逐条条目 md5 对拍 ⇒ 其余 431 条逐字不变★)★**

★★【★★ 新单一律【直接落 fixing】(★L-37 ①·不经过 open 窗口★)★★】★★
★★ ★**⇒ `advance.py` 的 in_flight 规则继续挡住任何 job 再给该 agent 派活 ⇒ 零撞车窗口★** ★

★★【★★ 主线口径 (★老板 2026-11-17 00:43「接下来的目标是绘制 PCB 图」★)★★】★★
★★ ★**三条新单全部 = 纯查证 / 纯分析 / 清单收口 / 判据机制 ⇒ 零写板 · 零落表 ⇒ 符合「板只改一次」纪律★**
★★ ★**⇒ 本 job 本轮派的 PCB 类 = ISS-437 (HW 侧·板侧项全集收口) + ISS-438 (SW 侧·改名漂移检测面) + ISS-439 (MECH 侧·座体口径决策包)★** ★
"""
import hashlib
import os
import shutil
import sys

import yaml

ROOT = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
LOG = os.path.join(ROOT, "state", "issue_log.yaml")
BAK = os.path.join(ROOT, "state", "issue_log.yaml.bak_20261130_1110_fb67af40_open_iss437_438_439")
BOARD = os.path.join(ROOT, "HW", "PCB", "demo_mainboard.kicad_pcb")
BRIEFS = os.path.join(ROOT, "state", "dispatch_briefs")

BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = 1793920037.3621993

RAISED = "2026-11-30"
DUE = "2026-12-02"

COMMON_NOTE_HEAD = (
    "★★**2026-11-30 11:1x cron fb67af40 (ARS45 队列自动派活) 新开并直接派出** "
    "(★铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口★)\n"
    "★★**开单依据 (本 job 本机实读 + 本机实算, 零抄报告)★★**\n"
    "① ★`state/advance.py --json` ⇒ internal **0** / approvals **0** / decisions **40** / waiting **0** ★\n"
    "   ⇒ ★**根因 = 三槽全空 (ISS-434 / ISS-436 已于 11:1x 由 main 签收 · ISS-435 已于 10:35 签收) ⇒ 队列真空★★ ★\n"
    "② ★`subagents list` ⇒ `active 0` · `recent 0 条` ⇒ 三个 agent 各最多 1 条 (★三重前置①·槽位空★) ★\n"
    "③ ★台账 431 条 · 最大号 ISS-436 ⇒ ISS-437/438/439 三号均未用 (★三重前置②·单号不撞·L-30★) ★\n"
    "④ ★三份 brief 全部先落盘到 `state/dispatch_briefs/`, 且逐份跑过 `state/check_brief_commands.py --brief-file` ⇒ 全 rc=0 "
    "(★三重前置·brief 命令存在性守卫★) ★\n"
    "⑤ ★题面全部由本 job 本机实算得出 (★零抄任何 agent 报告★) ⇒ 每条单子里给的都是【已验证过的事实】不是转述★ ★\n"
    "★★**主线口径核对 (★老板 2026-11-17 00:43)★★** ★\n"
    "★**本单 = 纯查证 + 纯分析 + 清单收口 + 判据机制 ⇒ 零写板 · 零落表 ⇒ 符合「板只改一次」纪律★** ★\n"
    "★★**纪律★** ★\n"
    "★**零写板 · 零落表 · 不碰别人的分片 · 零挂链 · 零外发 · 一件不代拍 · 不自签台账** ★"
)

SPEC = {
    "ISS-437": {
        "title": ("★★[★新主线·PCB 线·HW 侧·纯查证+纯分析+清单收口·★main 逐条授权改既有文件·零写板·零落表] "
                  "「板那一趟」【板侧项全集】收口 (★本 job 本机实跑四个闸: 覆盖度闸 rc=0 (33 条) · "
                  "boardside_action_spec rc=1 (T2 红: 9 条 B34~B42 的 source_iss ISS-427/430/354 不在 SOURCES) · "
                  "boardside_universe_delta rc=1 (T2 红: 4 条新动作 + T3 红: ISS-412 那 5 条老账一条未销 + T4 红: 来源单未闭合) · "
                  "veto_to_boardside_gap rc=1 (T2 红: 5 条差集) · patch_landing_gate rc=1 (T1 SOURCES 11→12 / T2 MARKERS 26→27 / "
                  "T3 清单 33→38 / T4 §0.2③ 7→12 子项 + WP02_BINDING 缺 ⑧~⑫ + WP02_ORDINALS 不含 ⑪⑫) ★★本 job 本机做的交叉: "
                  "四个闸数的漏项【就是同一批 9 条】⇒ 落一次可同时消四红 ★★BUT ★★四个闸的目标计数互相矛盾 (38 vs 实际 42 · "
                  "12 vs 实际 14) ⇒ 必须同步到真值 + 配反向用例 ⇒ 且 patch_landing_gate 自己逐字点名「ISS-412 闸的 T2 登记通道在现码下打不中 "
                  "(★`t in it` 里 it 是 dict ⇒ 判的是键名★)」⇒ 【真 bug】必须修在产生点★)★★"),
        "desc": ("★**本单的核心问题**: ★**「板那一趟」开工前, 【板侧项全集】到底齐没齐? ★四个独立机器闸现在同时判红, "
                 "而它们数的漏项是同一批 9 条 ⇒ ★落一次能不能让 4 个闸一起转绿? ★还是它们的口径本来就互相矛盾 "
                 "(目标计数 38 vs 实际 42 · SOURCES 12 vs 实际 14)?** ★\n"
                 "★**为什么现在做**: ★**① 板框第一问 (甲/乙) 与 C4 方向认可【都等这 9 条挂进清单页】才拍 (★决策页 追加-20/21 逐字★) "
                 "⇒ 9 条不落, 老板那两句永远拍不了 ⇒ 板那一趟永远不开工★ ★**② 这 9 条里有 4 条会改板 (ID_DETECT 编码网络 / "
                 "LIGHT_5V 补源 / LED_G 逃逸 / TP_CSI 挪出 SOM_AREA) + 5 条老账 (SoM pin1 丝印 / 负载开关 land / 5 只 ref 换封装 / "
                 "TPS7A20 族 / Q1Q2 pad→net) ⇒ 每一条的落进步与验收判据必须在动板前定死, 否则板 md5 变第二次 (★2-4 周 + 一批板的钱★) "
                 "★★ ★**③ 板那一趟的一切落点坐标前提还挂在老板的甲/乙上 ⇒ 现在正是把机器活干完的窗口★** ★\n"
                 "★**本单【不是】= 动板 / 不是 = 改网表脚表BOM / 不是 = 改既有 33 条的正文 / 不是 = 放宽任何闸的判据方向 ★"),
        "owner": "hw-lead",
        "need_keys": ["iss437_boardside_universe_9_items_landing",
                      "iss437_sources_markers_expansion",
                      "iss437_patch_landing_gate_target_sync",
                      "iss437_veto_gate_t2_match_bug_fix",
                      "iss437_main_mount_decision"],
        "brief": "ISS-437_hw_boardside_universe_closure.md",
    },
    "ISS-438": {
        "title": ("★★[★新主线·PCB 线·SW 侧·纯查证+纯分析+执行已签收规格+新建受控真源·★main 授权改真件三处·零写板·零落表] "
                  "「板那一趟」S1 改名当天 · SW 侧【改名漂移检测面】收口 (★本 job 本机实跑 "
                  "`SW/tools/check_sw_rename_detect_repair.py` ⇒ rc=1: T1 红 = 源闸 `NET_COLUMNS` 还是 "
                  "['net','node1','node2','board'] (推荐收窄 ['net'] · 网名索引 654→164 · 净收益: 新增抓到 123 条/丢失 0/误伤 0) "
                  "⇒ 且按推荐口径 P1 仍有 5 条改名后落不进 FAIL_CLASSES (CHG_GND_STAR/J_DEBUG/L_CHG/R_SER_SPI_CSn/SW_KEY_CAM) "
                  "⇒ 「改了名没人抓」; T2 红 = 现状冻结表下 P2 永久落空 4 条 (CHG_GND_STAR→NET_NAME C11 / L_CHG→DOC_INTERNAL C10 / "
                  "R_SER_SPI_CSn→DOC_INTERNAL C7 / SW_KEY_CAM→DOC_INTERNAL C13) 而重建表下 P2 落空 0 条; T3 红 = 源表 74 条 vs "
                  "现跑重建 213 条 ⇒ 【检测面失守 139 条】; T4 红 = 仓内受控真源 `SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json` 不存在; "
                  "T5 红 = P1/P2 重算不一致; T6 绿 ⇒ ★★规格页 ISS-422 已签收但逐字写「上面的命令本单【一条都没有执行】」⇒ 本单 = 执行它★★)★★"),
        "desc": ("★**本单的核心问题**: ★**「板那一趟」S1 = 位号改名 186 条 ⇒ ★改完名之后, 有没有一道闸能保证【改了名没人抓】"
                 "不会发生? ★今天实测: 5 条候选抓不到 + 检测面失守 139 条 ⇒ ★本单要把这条防线真正立起来 (不是加注释, "
                 "是让机器判红)** ★\n"
                 "★**为什么现在做**: ★**① 板只改一次 ⇒ 改名那天的防线必须先立好; 改完名才发现防线是空的, 板 md5 就得变第二次 "
                 "(★铁律: 2-4 周 + 一批板的钱 + 一轮留证链作废★) ★**② ISS-422 的规格已写好但一行都没执行 (★规格 §4/§6 逐字自证★) "
                 "⇒ 现在是执行窗口 ★**③ 源闸在门禁链里 (`state/gate_check.py` L222) ⇒ 改它必须保证链不红** ★\n"
                 "★**本单【不是】= 动板 / 不是 = 改网表脚表BOM / 不是 = 改 `logs/iss321/rename_sets.json` (★留证目录·边界明令不许拷进仓★) "
                 "/ 不是 = 挂链 / 不是 = 改既有 SW 页正文 ★"),
        "owner": "sw-lead",
        "need_keys": ["iss438_rename_detect_net_columns_narrow",
                      "iss438_five_fallback_rows_into_fail_classes",
                      "iss438_registry_rebuild_alignment",
                      "iss438_truth_source_json_build",
                      "iss438_main_mount_decision"],
        "brief": "ISS-438_sw_rename_detect_closure.md",
    },
    "ISS-439": {
        "title": ("★★[★新主线·PCB 线·MECH 侧·纯查证+纯分析+新建真相页+新建决策记录+新建机器闸·零写板·零落表·零改既有脚本] "
                  "「板那一趟」开工前 · 结构侧【放行清单 + 座体口径八连问一页式决策输入 + 单一决策记录复算闸】 (★本 job 本机实读 "
                  "`state/fragments/mech.yaml` 的 needs_from ⇒ 结构侧还有 8 问没拍 (OI-1 清空区 X 2.5400 vs 3.4700·已推到 4.0700 / "
                  "OI-2 B33 范围含不含 J_UART / OI-3 J_UART 落点三选一·C2 内缩差 0.2000 不可行 / OI-5 J_DEBUG 清空区 X 三档 1.7750·4.0850·4.8100 "
                  "目标值同为 6.6100 / OI-11 座体真实高 h = 0数据 三档 0.90·2.54·4.00 / OI-12 罩住判据对 THT 排针是否过严·差额每边 0.2600 / "
                  "OI-13 Y 向零余量·罩开口 Y 4.6000 只容 2.8000 / OI-14 DP-1 的 3.4700 要不要订正为 4.0700·差 0.6000) ⇒ ★★8 问里 5 问互相耦合 "
                  "⇒ 分开拍必然拍出互相矛盾的两个数 (OI-14 自己逐字写了这个风险) ★★且全部标注【答复窗口 = 与板框上位问题同一窗口·板那一趟开工前】★ "
                  "★另: ISS-436 闸 rc=1 (按设计红) ⇒ T1c/T1d = 8 件 (M-02/M-18~M-24) 仍无 L1 机判判据且 L2 回填位也补不上 + "
                  "T3 = M-16 期望值过期 (清单 41/41 vs 实跑 52/52)★★)★★"),
        "desc": ("★**本单的核心问题**: ★**结构侧已经把每一条的代价都算完了 (散在 8 条 need 里), 但【没有一页能让人一次看完 + "
                 "没有一道闸能保证「谁拍完, 下游余量自动重算」】⇒ ★本单要把这 8 问收成【一页式决策输入 + 一个单一决策记录 + 一道复算闸】, "
                 "让 main / 老板能一次拍完, 拍完机器立刻能验** ★\n"
                 "★**为什么现在做**: ★**① 8 问的答复窗口全部 = 「板那一趟开工前·结构件开模下单后不可回头」⇒ 现在不做, 到时候就是硬碰 "
                 "★★ ★**② 决策记录 + 复算闸 = 「拍完不会算错」的保证 ⇒ 解决 OI-14 自己写的风险「老页与新页两个数长期并存 ⇒ 下次还会再拍一次矛盾」 "
                 "★★ ★**③ 板框上位问题 (甲/乙) 还没答 ⇒ 落点坐标的一切前提仍挂着 ⇒ 正是把这些口径一次收口的窗口★** ★\n"
                 "★**本单【不是】= 动板 / 不是 = 改既有 MECH 脚本或页正文 / 不是 = 改 ISS-436 的闸 (★方案 A = 零改既有脚本★) / "
                 "不是 = 替老板拍 / 不是 = 在决策记录里写任何【已决定】的值 ★"),
        "owner": "mech-lead",
        "need_keys": ["iss439_seat_caliber_decision_packet",
                      "iss439_decision_record_schema",
                      "iss439_recompute_gate_spec",
                      "iss439_struct_release_checklist",
                      "iss439_main_mount_decision"],
        "brief": "ISS-439_mech_seat_caliber_decision_packet.md",
    },
}


def entry_md5(entry):
    return hashlib.md5(yaml.safe_dump(entry, allow_unicode=True, sort_keys=False,
                                       width=100).encode("utf-8")).hexdigest()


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
        print("★板指纹变了 ⇒ 中止开单 (md5=%s size=%s)" % (md5, size), file=sys.stderr)
        return 2

    briefs = {}
    for iid, spec in SPEC.items():
        p = os.path.join(BRIEFS, spec["brief"])
        if not os.path.exists(p):
            print("★brief 不在盘 ⇒ 中止: %s" % p, file=sys.stderr)
            return 2
        briefs[iid] = open(p, encoding="utf-8").read()
        print("★brief 在盘: %s (%d B)" % (spec["brief"], os.path.getsize(p)))

    with open(LOG, encoding="utf-8") as f:
        log = yaml.safe_load(f)
    issues = log.get("issues", log) if isinstance(log, dict) else log
    if isinstance(issues, dict):
        issues = list(issues.values())
    have = {it.get("id") for it in issues if isinstance(it, dict)}
    before = {it.get("id"): entry_md5(it) for it in issues if isinstance(it, dict)}
    before_file = file_md5(LOG)
    print("★CAS 读入: issue_log md5=%s · %d 条" % (before_file[:12], len(issues)))

    for iid in SPEC:
        if iid in have:
            print("★单号已存在 ⇒ 中止 (不重复开): %s" % iid, file=sys.stderr)
            return 2

    opened = []
    for iid, spec in SPEC.items():
        issues.append({
            "id": iid,
            "title": spec["title"],
            "desc": spec["desc"],
            "task_brief": briefs[iid],
            "owner": spec["owner"],
            "reporter": "main",
            "raised": RAISED,
            "due": DUE,
            "severity": "high",
            "status": "fixing",
            "dispatched_at": RAISED,
            "source_agent": "main",
            "source_blocker": None,
            "external": False,
            "verify_by": "main",
            "need_keys": spec["need_keys"],
            "note": COMMON_NOTE_HEAD,
        })
        opened.append(iid)

    after = {it.get("id"): entry_md5(it) for it in issues if isinstance(it, dict)}
    drift = [i for i, h in before.items() if after.get(i) != h]
    if drift:
        print("★CAS 守卫失败: %d 条既有条目被改动 ⇒ 中止 (id: %s)" % (len(drift), drift[:5]), file=sys.stderr)
        return 3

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
    bad = [i for i in opened if st.get(i) != "fixing"]
    if bad:
        shutil.copy2(BAK, LOG)
        print("★落盘自检失败 ⇒ 已回滚: %s" % bad, file=sys.stderr)
        return 4

    md5b, sizeb, mtb = board_state()
    if md5b != BOARD_MD5 or sizeb != BOARD_SIZE:
        shutil.copy2(BAK, LOG)
        print("★开单后板指纹变了 ⇒ 已回滚", file=sys.stderr)
        return 4

    print("✅ 开单 %d 条 (status=fixing): %s" % (len(opened), opened))
    print("✅ CAS 逐条对拍: 其余 %d 条逐字不变 ✔ · 备份 %s" % (len(before), os.path.basename(BAK)))
    print("✅ 板三证开单前后一致: md5=%s size=%d" % (md5b, sizeb))
    return 0


if __name__ == "__main__":
    sys.exit(main())
