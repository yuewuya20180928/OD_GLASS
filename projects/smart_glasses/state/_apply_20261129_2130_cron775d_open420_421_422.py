#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★_apply_20261129_2130_cron775d_open420_421_422.py★

★**job**: cron `775d9893` (ARS45 继续执行后继计划) · 2026-11-29 21:3x
★**做什么**: 新开 ISS-420 (hw-lead) / ISS-421 (mech-lead) / ISS-422 (sw-lead)
            ★**本 job 有开单地界**: 兄弟 job `fb67af40` (队列自动派活) 自 2026-11-25 09:24 起
            ★**零派活 4 天** (★三槽位被 ISS-417/418/419 三条「已交卷未签收」的 fixing 占死;
            ★**本 job 21:1x 已把那三条签收 ⇒ 槽位释放 ⇒ 但三个 agent 名下 open = 0 ⇒ 队列真空★)
            ★**且兄弟 job 今天 20:42 那趟被 Token Plan 限额掐死 (4 连 rate_limit_error) ⇒ 派活链本身已断**
            ★⇒ ⇒ 本 job 按「兄弟 job 让路不抢」的老规矩代开这 3 条 (★三域各一条, 纯分析/闸类·零写板★)

★**三条单的性质 (★全部合「板只改一次」纪律 ①: 纯查证/纯分析/新建真相页/新建机器闸/沙盒预演·零写板★)**:
  - ISS-420 → hw-lead   : 官方锚点臂 (把 20 个 DSI lane 器件钉回官方板坐标) 的可布通性预演 + 名单制闸判决
                          ★**直接冲 G1 缺的 1 项 (unc 45→0)★**
  - ISS-421 → mech-lead : 判决链「库缺失 ⇒ 假绿」fail-closed 化 + 绝对库路径 17 处治理方案
  - ISS-422 → sw-lead   : 改名漂移检测的「检测面修复方案」(NET_COLUMNS 收窄后果计量) + 改名后自证机制

★**铁律**:
  - ① 零写板 / 零落表 / 零改既有闸 / 零改既有页正文 / 零挂链 / 零外发 / 未代老板拍板
  - ② CAS 守卫: 除这 3 条新增外, 其余全部条目逐条 yaml 序列化 md5 必须逐字不变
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
DUE = "2026-12-01"

NEW = [
    {
        "id": "ISS-420",
        "owner": "hw-lead",
        "severity": "high",
        "brief_file": "ISS-420_hw_s8_official_anchor_rehearsal.md",
        "title": ("★★[★新主线·PCB 线·HW 侧·纯分析+新建机器闸+沙盒预演·零写板·零落表] 「板那一趟」S8 布线归零 (unc 45→0) 的"
                  "【官方锚点臂 · 可布通性预演 + 名单制闸判决】★★ (★本机实读: ISS-417 (main 11-29 21:1x 已签收) 实测"
                  "『盘上 7 个配方全部撞 T4 (DSI lane 端子 x < 73.45) ⇒ 现盘不许开臂』+『同一判据跑官方板 20 个 lane 端子"
                  "x 全 ≥ 75.70 ⇒ 阻塞冲突 = 0 ⇒ 判据不过紧』★ ⇒ ★**「左上臂 / 右上臂」两条已交卷臂 (ISS-325 / ISS-328) 都是"
                  "REJECT, 根因是【DSI lane 端子被钉进 SoM 承载区 x 覆盖】, 不是路由参数**★ ⇒ ★**而 `LAYOUT_FIX_SPEC.md` §3 方案 A"
                  "的 20 个坐标 (x 75.70..122.30) 正好越过 T4 红线 (x ≥ 73.45) 且 lane 交叉 45→0 ⇒ 盘上 53+ 个臂脚本"
                  "【没有一个】跑过这条配方 ⇒ 它今天仍是纸上方案, 零实跑**★ ⇒ ★**本单要回答: 官方锚点臂这条路走完, 还差什么**★)"),
        "desc": ("★**本单的核心问题**: ★**「官方锚点臂 (把 10 个 `R_SEL_*` + 10 个 `TP_DSI_*` 钉回官方板坐标) 这条路, "
                 "现在到底还差什么才能把 unconnected 45 归零?」** ★\n"
                 "★**为什么现在问**: ★**上一趟 ISS-417 已把「不许开臂」的原因钉死 (盘上 7 个配方全撞 T4) ⇒ 现在该问的不是"
                 "「为什么开不了臂」(已答完), 而是「官方锚点臂跑完还差什么」** ★\n"
                 "★**交付四件**: ★**① 真相页 `HW/PCB/BOARD_ONEPASS_S8_OFFICIAL_ANCHOR_REHEARSAL.md` (含 §3「还差什么」清单 + "
                 "§4 三方案实跑对照) · ② 新闸 `HW/check_s8_official_anchor_rehearsal.py` (T1~T6 + `--selftest` ≥6 条反向用例) · "
                 "③ 作业包 `HW/PCB/BOARD_ONEPASS_S8_OFFICIAL_ANCHOR_SOP.md` (逐字执行顺序 + 三档回滚 + 那一趟要同批做的清单) · "
                 "④ 自有分片 `state/fragments/hw.yaml`** ★"),
        "need_keys": ["iss420_official_anchor_arm_reading", "iss420_lane_cross_recheck",
                      "iss420_remaining_gap_list", "iss420_rehearsal_gate_t1_t6"],
        "note": ("★**2026-11-29 21:3x cron 775d9893 (ARS45 继续执行后继计划) 新开** (★铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口★)\n"
                 "★**开单依据 (本机实读 + 本机实算, 零抄报告)★**: ① `state/advance.py --json` ⇒ internal **0** (★台账 16 条 `open` 的 "
                 "owner = boss 5 + main 11 ⇒ 全在 `AGENT_ROLE={hw-lead,sw-lead,mech-lead}` 可派域之外 ⇒ **队列真空**★) ② ★**三个槽位"
                 "本轮刚释放**: ★**ISS-417/418/419 三条已于 11-29 21:1x 由 main 独立复核签收 (fixing → verified) ⇒ 它们自 11-25 08:1x "
                 "起占死槽位 4 天, 致兄弟 job `fb67af40` 零派活 4 天 (★今天 20:42 那趟还被 Token Plan 限额掐死★)** ⇒ ★**本 job 按"
                 "「让路不抢」的老规矩代开这 3 条** ③ ★**本单的性质 = 纯分析 + 新建闸 + 沙盒预演 ⇒ 零写板·零落表·零改既有闸·零挂链** ⇒ "
                 "合「板只改一次」纪律 ① ★④ ★**前序闸已就位**: `HW/check_s8_arm_geometry_prescreen.py` (ISS-417, 已签收) + "
                 "`state/compare_arm_official.py` (名单制闸) + `HW/check_board_frame_caliber.py` ⇒ ★**本单只许调用, 不许改** ★\n"
                 "★**性质**: ★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸 + 沙盒预演** ★ ⇒ ★**零写板 · 零落表 · 零改既有闸 · "
                 "零改既有页正文 · 零挂链 · 零外发 · 不代拍 · 不自签** ★"),
    },
    {
        "id": "ISS-421",
        "owner": "mech-lead",
        "severity": "high",
        "brief_file": "ISS-421_mech_gate_failclosed_libpath.md",
        "title": ("★★[★新主线·PCB 线·MECH 侧·纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表] 「板那一趟」的"
                  "【MECH 侧判决链库缺失 fail-closed 化 + 绝对库路径治理】★★ (★本机实读: ISS-418 (main 11-29 21:1x 已签收) 实测"
                  "『库路径指向不存在目录时, `MECH/check_debug_seat_3d_fit.py` 与 `MECH/check_debug_seat_rework_spec.py` 仍 rc=0 "
                  "末行 PASS (假绿 2/4)』+『17 个 live .py 硬写同一条绝对库路径 ⇒ 换机器 ⇒ MECH 侧照绿 / HW 侧变红』+『写死值 4.81/2.27 "
                  "与现读实算值差 = 0 ⇒ 「对」是因为没人核对过』★ ⇒ ★**⇒ 4 道闸里 2 道在没装 KiCad 的机器上照报绿 = 空头支票; "
                  "而判据的稳定性依赖本机路径**★ ⇒ ★**本单要回答: 闸在库缺失时是不是在假装自己判过了 + 那 2 道假绿闸怎么改才 "
                  "fail-closed (给 main 拿去签重签) + 17 处绝对路径怎么收**★)"),
        "desc": ("★**本单的核心问题**: ★**「MECH 判决链在【库缺失】的时候, 是不是在假装自己判过了? 那 2 道假绿闸 + 17 处硬写的"
                 "绝对库路径, 现在该怎么处置?」** ★\n"
                 "★**为什么现在问**: ★**ISS-418 已把病灶查清 (main 11-29 21:1x 已签收): 4 道闸里 2 道缺库仍 rc=0 PASS = 假绿; "
                 "写死值本身是对的 (差 = 0) 但对的原因是没人核对过; 17 个 live .py 硬写同一条绝对路径 ⇒ 今天的绿灯换个机器就变红灯** ★\n"
                 "★**交付三件**: ★**① 真相页 `MECH/BOARD_ONEPASS_GATE_FAILCLOSED_AND_LIBPATH_GOVERNANCE.md` (含全仓闸"
                 "「库缺失 ⇒ 真绿/假绿/fail-closed」逐道实测表 + 19 格对拍表 + 17 处路径清单与三方案收敛 + 2 道假绿闸的逐字改法清单) · "
                 "② 新闸 `MECH/check_gate_failclosed_and_libpath.py` (T1~T6 + `--selftest` ≥6 条反向用例) · ③ 自有分片 "
                 "`state/fragments/mech.yaml`** ★\n"
                 "★**★main 的 6 条裁决已写进 brief (§0)★**: Q1 不改成每次现读 ⇒ 改做【写死值 == 现读值】对拍闸 · Q2 死函数留着但补调用点 · "
                 "Q3 要 fail-closed 但【本单不改那两道已签收闸】⇒ 改做【闸 fail-closed 自检闸】 · Q4 要治理但【本单不批量改那 17 个文件】 · "
                 "Q5 不挂链 · Q6 issue_log 订正由 main 自己做"),
        "need_keys": ["iss421_gate_missing_lib_matrix", "iss421_hardcoded_vs_livedread_19cells",
                      "iss421_absolute_libpath_17_list", "iss421_failclosed_selfcheck_gate_t1_t6"],
        "note": ("★**2026-11-29 21:3x cron 775d9893 (ARS45 继续执行后继计划) 新开** (★铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口★)\n"
                 "★**开单依据 (本机实读 + 本机实算, 零抄报告)★**: ① `state/advance.py --json` ⇒ internal **0** (★台账 16 条 `open` 的 "
                 "owner = boss 5 + main 11 ⇒ 全在可派域之外 ⇒ **队列真空**★) ② ★**三个槽位本轮刚释放** (★ISS-417/418/419 三条已于 "
                 "11-29 21:1x 由 main 独立复核签收 ⇒ 它们自 11-25 起占死槽位 4 天, 致兄弟 job 零派活 4 天★) ⇒ ★**本 job 代开这 3 条** ★\n"
                 "★**性质**: ★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸** ★ ⇒ ★**零写板 · 零落表 · 零改既有闸判据 · 零改那 17 个含绝对路径的"
                 "文件 · 零改既有页正文 · 零挂链 · 零外发 · 不代拍 · 不自签** ★"),
    },
    {
        "id": "ISS-422",
        "owner": "sw-lead",
        "severity": "high",
        "brief_file": "ISS-422_sw_rename_detect_repair_spec.md",
        "title": ("★★[★新主线·PCB 线·SW 侧·纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表] 「板那一趟」改名漂移检测的"
                  "【检测面修复方案 + 闸侧改名后自证机制】★★ (★本机实读: ISS-419 (main 11-29 21:1x 已签收) 实测『冻结表 74 条 vs "
                  "现跑 --freeze-registry 126/206 条 ⇒ 差 52/132 条』+『186 个待改名里 C2 抓不到 128 条』+『改名后落不进任何 FAIL 桶 "
                  "128 条 (P1)』★ ⇒ ★**机制已定位到一行**: `SW/tools/check_sw_ref_reachability.py` L125 `NET_COLUMNS = (\"net\", "
                  "\"node1\", \"node2\", \"board\")` ⇒ **位号列被当成网名列** ⇒ 182/186 个旧名被当网名 ⇒ P1 场景静默放过 128 条 ★ ⇒ "
                  "★**⇒ 真正的缺陷不是「冻结表旧」而是「网名提取把位号列算成了网名」⇒ 收窄之后会变成什么样, 今天没人算过**★ ⇒ "
                  "★**本单要回答: 把那行收窄之后 SW 侧逐条变成什么样 + 缺的那块检测面怎么补**★)"),
        "desc": ("★**本单的核心问题**: ★**「S1 改名那天, SW 侧那道【改名漂移检测闸】怎么才能真的抓到全部 186 个改名? 它缺的"
                 "那块检测面, 具体补什么?」** ★\n"
                 "★**为什么现在问**: ★**ISS-419 已量化了病灶 (main 11-29 21:1x 已签收) ⇒ 本单不再重复测覆盖率 ⇒ 本单是【把改完之后"
                 "SW 侧会变成什么样, 逐条量出来, 让 main 拿去拍】** ★\n"
                 "★**交付三件**: ★**① 真相页 `SW/BOARD_ONEPASS_SW_RENAME_DETECT_REPAIR_SPEC.md` (§2 收窄前 vs 收窄后逐条后果表 + "
                 "§3 那 4 条永久落空的逐条判据 + §4 冻结表重建的时点规格 + §5 源表新鲜度判据 + §6 仓内真源的路径/格式/接口规格) · "
                 "② 新闸 `SW/tools/check_sw_rename_detect_repair.py` (T1~T6 + `--selftest` ≥6 条反向用例) · ③ 自有分片 "
                 "`state/fragments/sw.yaml`** ★\n"
                 "★**★main 的 7 条裁决已写进 brief (§0)★**: Q1 重建时机 = S1 之前一次建到位 (本单不重建) · Q2 放【改名前】 · Q3 要收窄但"
                 "【本单不改那行】⇒ 改做【收窄后果计量闸】 · Q4 要豁免但本单只出建议名单 · Q5 要补但本单不改 SOP 正文 · Q6 不挂链 · "
                 "Q7 仓内真源本单只出规格不建文件"),
        "need_keys": ["iss422_narrow_netcolumns_consequence_table", "iss422_four_permanent_miss_judgements",
                      "iss422_freeze_rebuild_timing_spec", "iss422_repo_truth_source_interface_spec"],
        "note": ("★**2026-11-29 21:3x cron 775d9893 (ARS45 继续执行后继计划) 新开** (★铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口★)\n"
                 "★**开单依据 (本机实读 + 本机实算, 零抄报告)★**: ① `state/advance.py --json` ⇒ internal **0** (★队列真空·台账 16 条 "
                 "`open` 的 owner 全在可派域之外★) ② ★**三个槽位本轮刚释放** (★ISS-417/418/419 已于 11-29 21:1x 签收 ⇒ 致兄弟 job "
                 "自 11-25 09:24 起零派活 4 天★) ⇒ ★**本 job 代开这 3 条** ★\n"
                 "★**性质**: ★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸** ★ ⇒ ★**零写板 · 零落表 · 零改既有闸判据 · 零重建冻结表 · "
                 "零改既有页正文 · 零挂链 · 零外发 · 不代拍 · 不自签** ★"),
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
        print(f"三条均已存在 ⇒ 零写入 (幂等) · 跳过: {skipped}")
        return 0

    bak = LOG + ".bak_20261129_2130_cron775d_open420_421_422"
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
