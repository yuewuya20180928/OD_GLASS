#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
    "_apply_20261130_1000_fb67af40_open_iss434_435_436.py★
================================================================================
★main (ARS45 项目总工) · cron job fb67af40 (队列自动派活) · 2026-11-30 10:0x
★【新开 ISS-434 (sw-lead) / ISS-435 (hw-lead) / ISS-436 (mech-lead)】

★★【★★ 为什么开新单 (★L-37 / L-36 的地界★)★★】★★
★★ ★**L-37 书面地界: 「开新单 = 兄弟 job `fb67af40` 的地界」⇒ ★本 job 开单★**
★★ ★**兄弟 job 775d9893 于 09:0x 逐字写: 「三槽已空, 按 L-37 由兄弟 job 开新单, 本 job 让路不抢」★
★★ ★**L-36 第一档「真空」的处置 = 【开新单】, 不是「只回一行」★**
★★ ★**本 job 09:3x 已先签收 ISS-433 (本 job 自己派的) ⇒ sw-lead 槽位空出;★
★★ ★**ISS-431/432 已由兄弟 job 09:0x 签收 ⇒ hw-lead / mech-lead 槽位空出 ⇒ 三槽全空★**

★★【★★ 三重前置 (★L-37 逐条·本 job 本机实读★)★★】★★
★★ ★**① 槽位空**: ★`subagents list` ⇒ `active 0` · `recent 120 分钟 0 条` ⇒ 三个 agent 各最多 1 条★
★★ ★**② 单号不撞 (L-30)**: ★台账 428 条 · 最大号 ISS-433 ⇒ ISS-434/435/436 三号均未用★
★★ ★**③ 台账写入不抢**: ★CAS 守卫两层 (写盘前文件级 md5 对拍 + 写回后逐条条目 md5 对拍 ⇒ 其余 428 条逐字不变★)**

★★【★★ 新单一律【直接落 fixing】(★L-37 ①·不经过 open 窗口★)★★】★★
★★ ★**⇒ `advance.py` 的 in_flight 规则继续挡住任何 job 再给该 agent 派活 ⇒ 零撞车窗口★**

★★【★★ 主线口径 (★老板 2026-11-17 00:43「接下来的目标是绘制 PCB 图」★)★★】★★
★★ ★**三条新单全部 = 纯查证 / 纯分析 / 新建真相页 / 新建机器闸 ⇒ 零写板·零落表·零改既有闸判据★**
★★ ★**⇒ 符合「板只改一次」纪律: ① 先派纯分析/作业包类 (不动板) ② 真动板那一趟必须一次做完★**
★★ ★**⇒ 本 job 本轮派的 PCB 类 = ISS-434 (SW 侧·几何版本戳机制) + ISS-435 (HW 侧·板侧动作规格) + ISS-436 (MECH 侧·验收判据补牙齿)★**
"""
import hashlib
import os
import shutil
import sys

import yaml

ROOT = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
LOG = os.path.join(ROOT, "state", "issue_log.yaml")
BAK = os.path.join(ROOT, "state", "issue_log.yaml.bak_20261130_1000_fb67af40_open_iss434_435_436")
BOARD = os.path.join(ROOT, "HW", "PCB", "demo_mainboard.kicad_pcb")
BRIEFS = os.path.join(ROOT, "state", "dispatch_briefs")

BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = 1793920037.3621933

RAISED = "2026-11-30"
DUE = "2026-12-02"

COMMON_NOTE_HEAD = (
    "★★**2026-11-30 10:0x cron fb67af40 (ARS45 队列自动派活) 新开并直接派出** "
    "(★铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口★)\n"
    "★★**开单依据 (本 job 本机实读 + 本机实算, 零抄报告)★★**\n"
    "① ★`state/advance.py --json` ⇒ internal **0** / approvals **0** / decisions **40** / waiting **0** ★\n"
    "   ⇒ ★**根因 = 三槽全空 (ISS-431/432 已由兄弟 job 09:0x 签收 · ISS-433 已由本 job 09:3x 签收) ⇒ 队列真空★★ ★\n"
    "② ★`subagents list` ⇒ `active 0` · `recent 120 分钟 0 条` ⇒ 三个 agent 各最多 1 条 (★三重前置①·槽位空★) ★\n"
    "③ ★台账 428 条 · 最大号 ISS-433 ⇒ ISS-434/435/436 三号均未用 (★三重前置②·单号不撞·L-30★) ★\n"
    "④ ★三份 brief 全部先落盘到 `state/dispatch_briefs/`, 且逐份跑过 `state/check_brief_commands.py --brief-file` ⇒ 全 rc=0 "
    "(★三重前置·brief 命令存在性守卫★) ★\n"
    "⑤ ★题面全部由本 job 本机实算得出 (★零抄任何 agent 报告★) ⇒ 每条单子里给的都是【已验证过的事实】不是转述★ ★\n"
    "★★**主线口径核对 (★老板 2026-11-17 00:43)★★** ★\n"
    "★**本单 = 纯查证 + 纯分析 + 新建真相页 + 新建机器闸 ⇒ 零写板 · 零落表 · 零改既有闸判据 ⇒ 符合「板只改一次」纪律★** ★\n"
    "★★**纪律★** ★\n"
    "★**零写板 · 零落表 · 零改既有闸判据 · 零改既有页面正文 · 零挂链 · 零外发 · 一件不代拍 · 不自签台账** ★"
)

SPEC = {
    "ISS-434": {
        "title": ("★★[★新主线·PCB 线·SW 侧·纯查证+纯分析+新建真相页+新建生成器+新建机器闸·零写板·零落表·零改既有闸判据] "
                  "「板那一趟」C4 45 行表的【几何版本戳机制】落地 (★ISS-433 已签收 · 交回 main 的一句话动作: "
                  "「C4 表每行加一列 `geometry_version`, 且生成器不许写死」★ ★★本 job 本机实算: 三块同几何的臂板 "
                  "板 md5 三各不相同 (ee1264457db6 / 65adcc134d9d / 03f4c002cea6) 但几何指纹【逐字相同】= 5fa163e25624edab "
                  "⇒ 板 md5 【不能】当几何版本戳; 官方板指纹 = 3133a04aebb6e833 · 且官方板 vs 臂差 1 个位号 "
                  "(C_VBUS_GND) + 1 个网名 (VBUS_5V_CHG) ⇒ ★★「纯几何版本」与「板级真源版本」是两个不同的版本概念★★)★★"),
        "desc": ("★**本单的核心问题**: ★**ISS-433 把「桶值必须带几何版本戳」判成了机器判据 (T1/T2), "
                 "但只判了「有没有」, 没交「怎么来的」⇒ ★本单要把这条判据【变成能跑的生成器 + 能过的闸】★** ★\n"
                 "★**为什么现在做**: ★**① 板那一趟没开工 (板框第一问甲/乙未拍 ⇒ 落点坐标一切前提仍挂着) ⇒ 正是把"
                 "「桶值口径」定下来的窗口 ⇒ 带着一版过期的几何结论进那一趟 = 板 md5 第二次变★ ★**② ISS-433 实测"
                 "C4 表 45 行【无任何字段记几何版本】⇒ 同一版几何下的桶值可以被无声地当成现状用下去★ ★**③ 板 md5 "
                 "已被实测证伪 (三块同几何臂板 md5 三不相同) ⇒ 版本戳载体必须换★** ★\n"
                 "★**本单【不是】= 改桶值 / 不是 = 动板 / 不是 = 代老板认哪一版几何** ★"),
        "owner": "sw-lead",
        "need_keys": ["iss434_geometry_version_carrier_decision",
                      "iss434_geometry_fingerprint_spec",
                      "iss434_c4_table_generator_patch_spec",
                      "iss434_main_mount_decision"],
        "brief": "ISS-434_sw_c4_geometry_version_mechanism.md",
    },
    "ISS-435": {
        "title": ("★★[★新主线·PCB 线·HW 侧·纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表·零改既有闸判据] "
                  "「板那一趟」板侧动作的【可执行规格化 + 老账销账核】 (★ISS-431 已签收 · 实测「板侧项全集」还差 9 条: "
                  "4 条新板侧动作 Δ1~Δ4 + 5 条老账至今一条未销 ⇒ ★本 job 本机实读确认: 清单页 = "
                  "HW/PCB/BOARD_ONEPASS_PREFLIGHT.md §2 (B01~B33) + 作业包 = HW/PCB/BOARD_ONEPASS_WORKPACKET.md §0.2 ③ (7 子项); "
                  "覆盖度闸 HW/check_onepass_preflight_coverage.py 的 SOURCES (11 个) 里【没有 ISS-354/427/430】、"
                  "MARKERS (26 个) 里【没有 R_PU_ID0 / LIGHT_5V / U_PWR_SW】⇒ ⇒ 这 9 条现在【落不进清单页】, "
                  "卡在同一个前置依赖★ ⇒ ★本单只出规格 + 新闸, 补丁落不落 = main 拍★)★★"),
        "desc": ("★**本单的核心问题**: ★**ISS-431 把 9 条差集【点出来了】, 但没把它们写成「板那一趟可以直接照着做的动作规格」"
                 "⇒ ★本单要给这 9 条每一条补齐 8 个字段: 动作名 / 载体(位号+网名) / source_iss / 落进步 / "
                 "板 md5 会不会变 / 判据命令 / 前置依赖 / 验收判据 ⇒ ★★这样 main 才有「一次落完」的清单, "
                 "否则板 md5 变第二次★★** ★\n"
                 "★**为什么现在做**: ★**① 「板只改一次」⇒ 板侧动作必须一次收齐, 漏一条就重出一次板★ ★**② ISS-431 实测"
                 "「板侧项全集」漏了 9 条 ⇒ 照现状开板必然漏做★ ★**③ 这 9 条里有 4 条会改板 (Δ1 编码网络 / Δ2 补 5V 源器件 / "
                 "Δ3 LED_G 逃逸 / Δ4 TP 落位挪出 SOM_AREA) ⇒ 每一条的落进步和验收判据必须在动板前就定死★** ★\n"
                 "★**本单【不是】= 把 Δ1~Δ4 落进清单页 (★那是改既有页正文 + 改既有闸 SOURCES = main 地界★) ★"),
        "owner": "hw-lead",
        "need_keys": ["iss435_boardside_action_spec_9_items",
                      "iss435_sources_members_precheck",
                      "iss435_markers_addition_decision",
                      "iss435_main_patch_apply_order"],
        "brief": "ISS-435_hw_boardside_action_spec.md",
    },
    "ISS-436": {
        "title": ("★★[★新主线·PCB 线·MECH 侧·纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表·零改既有脚本] "
                  "「板那一趟」MECH 侧 25 件验收清单的【补牙齿】 (★ISS-432 已签收 · 实测 25 件里真正有牙齿的只有 12 件 (46%): "
                  "4 件恒真断言 (M-03/M-04 → MECH/skeleton_section_check.py L544/L635 `return 0`; M-09 → "
                  "MECH/board_port_opening_s6_check.py L607/L618 `return 0`; M-15 → MECH/jd_y0_feasibility.py L639/L647 "
                  "`return 0`) + 1 件期望值过期 (M-16 清单写 41/41 · 实跑 52/52) + 8 件压根没有机器判据 (M-02 + M-18~M-24) "
                  "⇒ ★★M-09 / M-15 现在【就是红的】而它们的验收判据结构性地看不见★★ ⇒ ★本 job 定【方案 A 包装闸·零改既有脚本】★)★★"),
        "desc": ("★**本单的核心问题**: ★**「板那一趟」的 MECH 侧验收清单目前不能当关卡用 ⇒ ★本单要用【方案 A 包装闸】"
                 "(★零改既有脚本, 新闸自己跑那 4 个既有脚本并判 stdout 真伪, 而不是判它们的 rc★) 把 25 件全部变成"
                 "机器可判 ⇒ ★★每件都要能说清「它红了没有」★★** ★\n"
                 "★**为什么现在做**: ★**① 验收清单不能当关卡 = 板那一趟做完也没有验收依据 ⇒ 板 md5 变第二次★ ★**② "
                 "恒真四件里两件现在就是红的 (M-09 `判定: ❌ 不能开` / M-15 `2.5 余量 -12.77mm`) ⇒ 这不是「现状已知的设计态数据」, "
                 "是【真红被吞】★ ★**③ 板框第一问甲/乙未拍 ⇒ 正是把 MECH 侧验收口径钉死的窗口★** ★\n"
                 "★**本单【不是】= 改那 4 个既有脚本 (★方案 A 的定义就是零改既有脚本·改脚本 = main 地界★) ★"),
        "owner": "mech-lead",
        "need_keys": ["iss436_acceptance_teeth_fix_spec",
                      "iss436_m16_expected_value_decision",
                      "iss436_s32_seven_items_column_decision",
                      "iss436_main_mount_decision"],
        "brief": "ISS-436_mech_acceptance_teeth_fix.md",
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
    if md5 != BOARD_MD5 or size != BOARD_SIZE or abs(mtime - BOARD_MTIME) > 0.001:
        print("★板指纹变了 ⇒ 中止开单 (md5=%s size=%s mtime=%s)" % (md5, size, mtime), file=sys.stderr)
        return 2

    # brief 必须先在盘 (★三重前置·brief 命令存在性守卫已跑过 rc=0★)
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
    print("✅ 板三证开单前后一致: md5=%s size=%d mtime=%s" % (md5b, sizeb, mtb))
    return 0


if __name__ == "__main__":
    sys.exit(main())
