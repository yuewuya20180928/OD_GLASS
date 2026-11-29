#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★2026-11-30 03:4x · cron fb67af40 (ARS45 队列自动派活) · 开 ISS-431 / ISS-432 并落 fixing ★

★**铁律⑩-i (先落 fixing 再 spawn ⇒ 零撞车窗口)**:
  · 新单【直接落 `fixing`】(★不经过 `open` 窗口★) ⇒ `state/advance.py` 的 `in_flight` 规则
    继续挡住任何 job 再给该 agent 派活 ⇒ ★**零撞车窗口** ★
  · ★**兄弟 job `775d9893` 03:3x 那趟的会话 mtime = 03:40:43 (距本脚本 03:4x 仅 ~4 分钟)** ★
    ⇒ ★**它刚收工, 正在写 issue_log 的窗口极小** ⇒ ⇒ **本脚本走 CAS 守卫两层** ★

★**CAS 守卫两层 (★照抄本项目既有写法★)**:
  ① **写盘前文件级 md5 对拍** (★读到的 md5 必须 == 预期基线, 否则 abort★)
  ② **写回后逐条条目 md5 对拍** (★除本轮新增的 2 条外, 其余 425 条逐条 md5 必须逐字不变★)

★**写回方式**: 原子写 (`.tmp` + `os.replace`) ★
★**备份**: `state/issue_log.yaml.bak_20261130_0345_cronfb67af40_open431_432` ★
"""
import hashlib
import os
import shutil
import sys
import datetime as dt

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
LOG = os.path.join(HERE, "issue_log.yaml")
BAK = LOG + ".bak_20261130_0345_cronfb67af40_open431_432"

EXPECTED_MD5 = "62f285380dcd3e09513bd88b5ee9a0e4"


def fmd5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def entry_md5(entry):
    return hashlib.md5(
        yaml.safe_dump(entry, allow_unicode=True, sort_keys=True, width=100).encode("utf-8")
    ).hexdigest()


def main() -> int:
    # ---------- ① 写盘前文件级 md5 对拍 ----------
    got = fmd5(LOG)
    if got != EXPECTED_MD5:
        sys.stderr.write("★ABORT: issue_log.yaml md5 %s != 预期 %s (★有人并发写盘★)\n" % (got, EXPECTED_MD5))
        return 2

    with open(LOG, encoding="utf-8") as f:
        log = yaml.safe_load(f)
    issues = log.get("issues") or []

    # ---------- ② 取号前扫已用号 (L-30) ----------
    used = set()
    for it in issues:
        iid = str(it.get("id") or "")
        if iid.startswith("ISS-"):
            used.add(int(iid[4:]))
    new_ids = []
    n = max(used) + 1
    while len(new_ids) < 2:
        if n not in used:
            new_ids.append(n)
        n += 1
    assert new_ids == [431, 432], "★取号结果与预期不符: %s" % new_ids
    for iid in new_ids:
        assert ("ISS-%d" % iid) not in used, "★ISS-%d 已用★" % iid
    print("★取号: ISS-%d / ISS-%d (★max 已用 = ISS-%d★)" % (new_ids[0], new_ids[1], max(used)))

    # ---------- ③ 其余 425 条的逐条 md5 基线 (写回后要对拍) ----------
    before = {str(it.get("id")): entry_md5(it) for it in issues}
    n_before = len(issues)

    # ---------- ④ brief 全文 (从磁盘读, 不手抄) ----------
    def read_brief(rel):
        with open(os.path.join(PROJ, rel), encoding="utf-8") as f:
            return f.read()

    brief431 = read_brief("state/dispatch_briefs/ISS-431_hw_boardside_universe_delta.md")
    brief432 = read_brief("state/dispatch_briefs/ISS-432_mech_acceptance_criterion_teeth.md")

    today = "2026-11-30"
    common_note = (
        "★★**2026-11-30 03:4x cron fb67af40 (ARS45 队列自动派活) 新开并直接派出** "
        "(★铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口★)\n"
        "★★**开单依据 (本 job 本机实读 + 本机实算, 零抄报告)**★★\n"
        "① ★`state/advance.py --json` ⇒ internal **0** / approvals **0** / decisions **40** / waiting **0** "
        "(★rc=1 = 「无可派内部活」的正常信号★) ⇒ ★**可派域真空** ★\n"
        "② ★**三个槽位的实时态 (★三与判据实跑★)**: ★**sw-lead = ISS-428 fixing 且真在飞** "
        "(★会话 `e11fd6b3-b29d-4872-8919-1a1a70024e14` · transcript 末行 03:42:44 仍在写 · 2,130,599 B 在盘★) "
        "⇒ **不碰**; ★**hw-lead = 0 open / 0 fixing / 无运行会话** ★; ★**mech-lead = 0 open / 0 fixing / 无运行会话** ★ "
        "⇒ ★**两槽真空 ⇒ 按 L-36 三档判读 + L-37「真空档 ⇒ 开新单」处置★**\n"
        "③ ★**开单地界**: ★**兄弟 job `775d9893` 的会话 03:40:43 刚收工 (★距本 job 约 4 分钟★) ⇒ 本 job 不抢写** "
        "⇒ ★**且本 job 有开单地界** (★兄弟 job 逐字写「开单 = 兄弟 job fb67af40 的地界」· 见 L-37★) ⇒ ★**本单在此开** ★\n"
        "④ ★**两份 brief 派活前逐份过 `state/check_brief_commands.py --brief-file` ⇒ 全 rc=0** ★\n"
        "⑤ ★**本单性质 = 纯查证 + 纯分析 + 新建真相页 + 新建机器闸** ★ ⇒ ★**零写板 · 零落表 · 零改既有闸判据 · "
        "零改既有页正文 · 零挂链 · 未代老板拍板** ★ ⇒ ★**合「板只改一次」纪律 ① (先派纯分析/作业包类, 不动板)★** ★\n"
        "★**板面零变化 (本 job 本机实读三证)**: 板 md5 `611b869e13518c3c023fb178f91a0075` · size `4940213` · "
        "mtime `2026-11-06 07:07:17.362193413` ⇒ ★**24 天逐字节未动** ★"
    )

    new_431 = {
        "id": "ISS-431",
        "title": (
            "★★[★新主线·PCB 线·HW 侧·纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表] "
            "「板那一趟」板侧项全集的【增量差集】审计 (★ISS-412 的续集★)★★ "
            "(★本机实读: ISS-412 (main 11-25 06:40 已签收) 交卷页 §1.1 逐字定义「板侧项全集」= "
            "清单页 `BOARD_ONEPASS_PREFLIGHT.md` 的 items JSON (33 条 B01~B33) + 作业包 "
            "`BOARD_ONEPASS_WORKPACKET.md` §0.2 ③ 的 7 个板侧改动子项 + 覆盖度闸 "
            "`HW/check_onepass_preflight_coverage.py` 的 26 个 MARKERS + 11 个 SOURCES★) ⇒ "
            "★**ISS-412 之后新签收的两个单各自带出了新的板侧动作, 而这两条动作在三处承载的命中数全是 0**★ ⇒ "
            "★**① ISS-427 (main 11-30 01:55 已签收) 带出 `ID_DETECT_0/1` 的编码网络要重做** "
            "(★交卷页逐字: 终点不是 GPIO 是 SoC 的 SARADC 通道 ⇒ 网表语义写错了 ⇒ 编码网络要重做; "
            "且 10k 上拉把 1.8V 域 ADC 拉到 3.3V = 过压, 官方 Table 3-16★) + "
            "★**② ISS-430 (main 11-30 03:15 已签收) 带出 `TP_CSI_*` 四只 TP 落位挪动** "
            "(★真相页 §Q3 逐字: 修法只能走布局侧「挪 TP / 挪座」; `TP_CSI_D0_N` 自身网零铜、已在 45 断点里 ⇒ "
            "挪它那一只是零额外代价那只; Q5 逐字登记「框右沿还有 3 只 TP 距框边 0.010 mm」★) ⇒ "
            "★**本机实跑: `grep -c 'ID_DETECT_0\\|ID_DETECT_1'` 与 `grep -c 'TP_CSI'` 在清单页 / 作业包 / 审计页 / "
            "COMMIT_ORDER 四处【全部 = 0】★** ⇒ ★**若现在按「板只改一次」那一趟开工, 这两条会漏做 ⇒ 板 md5 变第二次** ★"
            "⇒ ★**本单 = ① 出【增量差集主表】(板侧动作 × 该进哪一处承载 × 判据命令 × 落进步 × 板 md5 是否变) "
            "② 新建【增量差集闸】(来源面从台账实读, 不许手抄; 老账 ISS-412 那 5 条也要一并纳入判据, 不许只查新单) "
            "③ 出【SOURCES 结构性阻塞】的机器复现 + 给 main 的逐行补丁建议** ★ ⇒ "
            "★**纯查证/纯分析/新建真相页/新建机器闸 ⇒ 零写板·零落表·零改既有闸·零改既有页正文·零挂链·未代拍** ★"
        ),
        "desc": (
            "★**本单的核心问题**: ★**「ISS-412 签收之后, 【板侧项全集】有没有又漏了新东西?」** ★\n"
            "★**为什么现在问**: ★**板只改一次那一趟还没开工 (板框第一问甲/乙未答 ⇒ 落点坐标一切前提仍挂着) ⇒ "
            "正是把新板侧项补进全集的最后窗口 ⇒ 漏一条 = 板白打 + 板 md5 变第二次 (2-4 周 + 一批板的钱 + 一轮留证链作废)** ★\n"
            "★**本机实读基线 (零抄报告)**: ① 清单页 items = **33** 条 (`B01_REF_SUFFIX` … `B33_PIN_LAND_1P27`) ⇒ "
            "`B34`/`B35` 从未用过 ② 作业包 §0.2 ③ = **7** 个子项 ③ 覆盖度闸 `MARKERS` = **26** 个 (含 `U_EN_SW` "
            "不含 `U_PWR_SW`) · `SOURCES` = **11** 个 = {ISS-239,241,244,247,266,269,271,274,276,283,290} ⇒ "
            "**不含 ISS-354 / ISS-412 / ISS-427 / ISS-430** ④ `python3 HW/check_onepass_veto_to_boardside_gap.py` ⇒ "
            "**真 rc=1** (★注意: 脚本尾部打印的 rc=0 是管道 tail 的 rc, 不是脚本的 rc★) ⇒ T2 差集判红 5 条 + T4 覆盖度盲区 5 条 ⇒ "
            "**ISS-412 至今一条都没进全集** ⑤ `grep -c check_onepass_veto_to_boardside_gap state/gate_check.py` = **0** ⇒ "
            "**那道闸零挂链 ⇒ 每天巡检链跑不到它 ⇒ 漏项不会被任何人发现** ★\n"
            "★**⇒ 本单的增量 (★不是重做 ISS-412★)**: ISS-412 判的是「否决项 → 全集」一个方向; "
            "本单判的是「★新签收单带来的板侧动作 → 全集★」这个方向 ⇒ ★**两条新板侧动作的命中数是 0** ★"
        ),
        "task_brief": brief431,
        "owner": "hw-lead",
        "reporter": "main",
        "raised": today,
        "due": "2026-12-02",
        "severity": "high",
        "status": "fixing",
        "dispatched_at": today,
        "source_agent": "main",
        "source_blocker": None,
        "external": False,
        "verify_by": "main",
        "need_keys": [
            "iss431_boardside_universe_delta_table",
            "iss431_delta_gate_incremental_source",
            "iss431_sources_structural_block_repro",
            "iss431_main_patch_suggestions",
        ],
        "note": common_note,
    }

    new_432 = {
        "id": "ISS-432",
        "title": (
            "★★[★新主线·PCB 线·MECH 侧·纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表] "
            "「板那一趟」MECH 侧 18 件同批出清单的【验收判据有没有牙齿】审计 ★★ "
            "(★本机实读: 权威页 `MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` §3-1「必须与板那一趟【同批】出 (18 件)」+ "
            "§3-2「可后置到装配验证批 (7 件)」⇒ 共 25 件, 每件带一列「验收判据 (命令 + 期望值)」★ ⇒ "
            "★**本 job 逐个读 main() 的返回路径 + 实跑 rc, 发现 M-09 / M-15 这两条验收判据写的是 `rc=0`, "
            "而它们引用的脚本【默认路径恒返回 0】⇒ 即使判据真的判红, 这两条验收也永远不会红 ⇒ 是【恒真断言】**★ ⇒ "
            "★**更狠的一层: `MECH/board_port_opening_s6_check.py` 的 stdout 明确印着「判定: ❌ 不能开 —— "
            "盖板内腔/探针伸入深度链断 (4.10 < 4.50) + V/L 两条链判红」, "
            "`MECH/jd_y0_feasibility.py` 的 stdout 印着「2.5 余量 −12.77mm ⇒ 判红」★ ⇒ "
            "★**这些件【现在就是红的】, 但它们挂在清单上的验收判据【结构性地看不见】**★ ⇒ "
            "★**本单 = ① 出 25 件逐件主表 (件号 × 验收命令 × 源码返回路径 × 裸跑 rc × stdout 有无判红 × 有没有牙齿) "
            "② 新建【验收判据牙齿闸】(把「断言本身有没有牙齿」变成机器可判) ③ 出修法建议 (方案 A 新建读 stdout 的包装闸 = "
            "零改既有脚本 / 方案 B 给两个脚本加 --strict = 要 main 拍 + 走 md5 通道) + 给 main 的问句** ★ ⇒ "
            "★**纯查证/纯分析/新建真相页/新建机器闸 ⇒ 零写板·零落表·零改既有脚本·零改既有闸·零改既有页正文·零挂链·未代拍** ★"
        ),
        "desc": (
            "★**本单的核心问题**: ★**「MECH 侧那 18 件『必须与板那一趟同批出』的件, 每一件写着的验收判据【真的会因为判红而变红吗】?」** ★\n"
            "★**为什么现在问**: ★**板那一趟的收尾判据 = 这 25 件的验收判据 ⇒ "
            "若其中两条是恒真断言, 那一趟【结构上就漏了这两件的真缺陷】⇒ 板白打 + 板 md5 变第二次** ★\n"
            "★**本机实读基线 (零抄报告)**: ① §3-1/§3-2 共 25 件, 验收列几乎全是 `rc=0` ② 逐个读 main() 返回路径 + 实跑 rc:\n"
            "   ★`MECH/check_board_frame_freeze_gate.py` (M-01) ⇒ `return 0 if all(...) else 2` ⇒ 裸跑 **rc=2** (C7 判红: U-1 没拍) ⇒ **有牙齿**\n"
            "   ★`MECH/check_onepass_mech_sync.py` (M-06) / `MECH/check_onepass_struct_crosscheck.py` (M-07) / "
            "`MECH/check_board_frame_coords.py` (M-10) / `MECH/service_port_check.py` (M-11) / "
            "`MECH/pinset2_mech_check.py` (M-17) ⇒ 都有非 0 返回路径 ⇒ **有牙齿**\n"
            "   ★**`MECH/board_port_opening_s6_check.py` (M-09)** ⇒ main() 只有 `return selftest()` / `return 0` / `return 0` "
            "(★L607 / L618★) ⇒ 裸跑 **rc=0** 而 stdout 里 **8 处 ❌** ⇒ **默认路径恒 0 = 没有牙齿**\n"
            "   ★**`MECH/jd_y0_feasibility.py` (M-15)** ⇒ main() 只有 `return selftest()` / `return 0` / `return 0` "
            "(★L639 / L647★) ⇒ 裸跑 **rc=0** 而 stdout 印「2.5 余量 −12.77mm ⇒ 判红」⇒ **默认路径恒 0 = 没有牙齿**\n"
            "   ★**`MECH/skeleton_section_check.py`** (M-03/M-04 的验收命令) ⇒ main() 两处都 `return 0` ⇒ ★**待本单自己确认** ★\n"
            "   ★`MECH/verify_budget.py` (M-05) ⇒ 裸跑 rc=0 而 stdout 有 ❌ ⇒ ★**待本单自己分清「现状已知」还是「判据被吞」** ★\n"
            "③ ★**受保护集实测**: `MECH/check_demo_struct_truth.py` 的 `MD5_EXPECTED` = 6 条 "
            "(板 / .kicad_pro / hinge_usb_check / service_port_check / hw_cross_review_check / display_biosafety_v2_check) ⇒ "
            "**board_port_opening_s6_check / jd_y0_feasibility / skeleton_section_check / verify_budget 都不在受保护集里** ⇒ "
            "**可以改, 但本单不许改 (⇒ 最优解 = 新建读 stdout 的包装闸, 零改既有脚本) ★"
        ),
        "task_brief": brief432,
        "owner": "mech-lead",
        "reporter": "main",
        "raised": today,
        "due": "2026-12-02",
        "severity": "high",
        "status": "fixing",
        "dispatched_at": today,
        "source_agent": "main",
        "source_blocker": None,
        "external": False,
        "verify_by": "main",
        "need_keys": [
            "iss432_acceptance_criterion_teeth_table",
            "iss432_teeth_gate_const_assertion_check",
            "iss432_stdout_red_vs_rc_repro",
            "iss432_main_fix_options",
        ],
        "note": common_note,
    }

    issues.append(new_431)
    issues.append(new_432)
    log["issues"] = issues

    # ---------- ⑤ 备份 + 原子写 ----------
    shutil.copy2(LOG, BAK)
    tmp = LOG + ".tmp_20261130_0345"
    with open(tmp, "w", encoding="utf-8") as f:
        yaml.safe_dump(log, f, allow_unicode=True, sort_keys=False, width=100)
    os.replace(tmp, LOG)

    # ---------- ⑥ 写回后逐条条目 md5 对拍 ----------
    with open(LOG, encoding="utf-8") as f:
        log2 = yaml.safe_load(f)
    issues2 = log2.get("issues") or []
    assert len(issues2) == n_before + 2, "★条数不对: %d != %d" % (len(issues2), n_before + 2)
    after = {str(it.get("id")): entry_md5(it) for it in issues2}
    changed = []
    for k, v in before.items():
        if after.get(k) != v:
            changed.append(k)
    print("★写回后逐条 md5 对拍: 其余 %d 条中变了 %d 条 %s" % (n_before, len(changed), changed[:5]))
    if changed:
        sys.stderr.write("★ABORT: 有 %d 条老条目被改动 (CAS 失败) ⇒ 回滚\n" % len(changed))
        shutil.copy2(BAK, LOG)
        return 2
    for nid in ("ISS-431", "ISS-432"):
        assert nid in after, "★新增条目缺失: %s" % nid
        st = [it for it in issues2 if it.get("id") == nid][0]
        print("★%s 落盘: owner=%s status=%s due=%s severity=%s"
              % (nid, st.get("owner"), st.get("status"), st.get("due"), st.get("severity")))
    print("★台账最终态: verified %d / open %d / fixing %d (★fixing = 2 ⇒ advance.py 的 in_flight 会挡住这两个 agent★)"
          % (sum(1 for i in issues2 if i.get("status") == "verified"),
             sum(1 for i in issues2 if i.get("status") == "open"),
             sum(1 for i in issues2 if i.get("status") == "fixing")))
    print("★备份: %s" % os.path.basename(BAK))
    return 0


if __name__ == "__main__":
    sys.exit(main())
