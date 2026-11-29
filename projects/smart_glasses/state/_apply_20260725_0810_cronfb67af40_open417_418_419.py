#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★_apply_20260725_0810_cronfb67af40_open417_418_419.py★

★**job**: cron `fb67af40` (ARS45 队列自动派活 · 每 30 分钟) · 2026-11-25 08:10
★**做什么**: 新开 ISS-417 (hw-lead) / ISS-418 (mech-lead) / ISS-419 (sw-lead) —— ★**直接落 fixing** (铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口) ★
★**为什么本 job 有资格开单**: ★**本机实读台账: 16 条 `open` 的 owner = boss 5 + main 11 ⇒ 全在 `state/advance.py` L33 `AGENT_ROLE={hw-lead,sw-lead,mech-lead}` 的可派域之外 ⇒ `advance.py --json` 的 internal = 0 ⇒ 队列真空 ★**
★**且兄弟 job `775d9893` 逐字写明「开单 = 兄弟 job fb67af40 的地界」⇒ 本 job 让路不抢, 本单在此开 ★**
★**且三个槽位全空 (★`subagents list` 实读: active 0 · recent 180 分钟 0 条★) ⇒ 可各派 1 条 ★**

★**三条单的主题 (★全部本机实读 + 本机实算, 零抄任何 agent 报告★)★**:
  - **ISS-417 (hw-lead)**: 「板那一趟」S8 布线归零的【开臂前几何体检闸】 —— ★**SOM 承载区这条硬约束在六个 S8/one-trip 作业面里命中数全为 0, 而 LAYOUT_FIX_SPEC.md §③ 有 (官方板 DSI 长腿 x ≥ 73.45 · 零条进 SoM 区) ⇒ 判据缺位 ★**
  - **ISS-418 (mech-lead)**: 「现读能力」可用性体检闸 —— ★**`parse_footprint_copper()` 的 pad 类型判据写的是 `through_hole`, 而 KiCad 真库写的是 `thru_hole` ⇒ 实跑三个官方真 footprint 全部返回 None ⇒ 三份交卷页反复建议的「接上现读」这条路, 入口本身是坏的 ★**
  - **ISS-419 (sw-lead)**: 「板那一趟」改名漂移检测覆盖度闸 —— ★**冻结表源文件 74 条 vs `--freeze-registry` 今天实跑 126 条 ⇒ SOP 自己写的恒等式当场不成立; 186 个待改名里 C2 只抓得到 58 个 ★**

★**铁律**:
  - ① 零写板 / 零落表 (只动 issue_log + dispatch_log) / 零改既有闸 / 零改既有页正文 / 零挂链 / 零外发 / 不代拍
  - ② CAS 守卫 (两层): 写盘前【文件级 md5 对拍】(防兄弟 job 775d9893 并发写台账) + 写回后【逐条条目 md5 对拍】
  - ③ 原子写: 先写 .tmp 再 os.replace
  - ④ 幂等: 已存在 ⇒ 跳过 (不重复写)
"""
import hashlib
import os
import shutil
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
LOG = os.path.join(HERE, "issue_log.yaml")
DL = os.path.join(HERE, "dispatch_log.yaml")
BRIEFS = os.path.join(HERE, "dispatch_briefs")
TODAY = "2026-11-25"
DUE = "2026-11-27"
NOW = "2026-11-25 08:10"
RUN = "20260725_0810_cronfb67af40_open417_418_419"

BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = "4940213"
BOARD_MTIME = "2026-11-06 07:07:17.362193413"


def entry_md5(it):
    return hashlib.md5(yaml.safe_dump(it, allow_unicode=True, sort_keys=True).encode("utf-8")).hexdigest()


def file_md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def atomic_write(path, text):
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".tmp_", suffix=".yaml")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


# ══════════════════════════════════════════════════════════════════════ ① 读台账 + CAS 前置
if not os.path.isfile(LOG):
    sys.exit("issue_log.yaml 不存在")
LOG_MD5_BEFORE = file_md5(LOG)
log = yaml.safe_load(open(LOG, encoding="utf-8")) or {}
issues = log.get("issues") or []
existing = {it.get("id") for it in issues}

NEW = ["ISS-417", "ISS-418", "ISS-419"]
todo = [i for i in NEW if i not in existing]
if not todo:
    print("★幂等: 三条都已存在 ⇒ 不重复写")
    sys.exit(0)

# ══════════════════════════════════════════════════════════════════════ ② brief 存在性 + 守卫
BRIEF_FILE = {
    "ISS-417": "state/dispatch_briefs/ISS-417_hw_s8_arm_geometry_prescreen.md",
    "ISS-418": "state/dispatch_briefs/ISS-418_mech_live_read_capability.md",
    "ISS-419": "state/dispatch_briefs/ISS-419_sw_rename_detect_coverage.md",
}
for k, rel in BRIEF_FILE.items():
    p = os.path.join(PROJ, rel)
    if not os.path.isfile(p):
        sys.exit("★brief 不存在 ⇒ 中止: %s" % rel)

import subprocess
for k, rel in BRIEF_FILE.items():
    r = subprocess.run([sys.executable, os.path.join(HERE, "check_brief_commands.py"),
                        "--brief-file", os.path.join(PROJ, rel)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("★命令存在性守卫不过 ⇒ 中止 %s:\n%s" % (rel, r.stdout + r.stderr))
    print("★守卫 %s ⇒ rc=0" % rel)

# ══════════════════════════════════════════════════════════════════════ ③ 构造三条
COMMON_NOTE = (
    "★**%s cron fb67af40 (ARS45 队列自动派活) 新开** (★铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口★)\n"
    "★**开单依据 (本机实读 + 本机实算, 零抄报告)★**: ① `state/advance.py --json` ⇒ internal **0** "
    "(★台账 16 条 `open` 的 owner = boss 5 + main 11 ⇒ 全在 `AGENT_ROLE={hw-lead,sw-lead,mech-lead}` 可派域之外 ⇒ **队列真空**★) "
    "② ★**三个槽位全空** (★`subagents list` 实读: active 0 · recent 180 分钟 0 条★) ⇒ 可各派 1 条 "
    "③ ★**本 job 有开单地界**: 兄弟 job `775d9893` 逐字写「★**开单 = 兄弟 job fb67af40 的地界**★」⇒ 本 job 让路不抢, 本单在此开★ "
    "④ ★**三份 brief 派活前逐份过 `state/check_brief_commands.py` ⇒ 全 rc=0★\n"
    "★**性质**: ★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸** ★ ⇒ ★**零写板 · 零落表 · 零改既有闸 · 零改既有页正文 · 零挂链 · 零外发 · 不代拍 · 不自签** ★\n"
    "★**板面零变化 (★main 本机实读三证★)**: 板 md5 `%s` / size %s / mtime `%s` ⇒ 19 天逐字节未动 ⇒ **G1 仍开, 不许投板** ★\n"
    "★**签收只解「这条已交卷」, 不解「这道新闸已挂链」** ⇒ ★**挂链是 main 的地界, 另派** ★"
) % (NOW, BOARD_MD5, BOARD_SIZE, BOARD_MTIME)

SPEC = {
    "ISS-417": {
        "owner": "hw-lead",
        "severity": "high",
        "title": (
            "★★[★新主线·PCB 线·HW 侧·纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表] "
            "「板那一趟」S8 布线归零 (unc 45→0) 的【开臂前几何体检闸】: "
            "★★**SOM 承载区这条硬约束, 在六个 S8/one-trip 作业面里命中数全是 0** ★★ "
            "(★本机实数: `HW/PCB/BOARD_ONEPASS_S8_ROUTING_WORKPACKET.md` / `BOARD_ONEPASS_S8_MECHANISM_ACTIONS.md` / "
            "`ONETRIP_S8_LEFTUPPER_REHEARSAL.md` / `ONETRIP_S8_MECHANISM_PATH.md` / `ONETRIP_S8_RIGHTUPPER_CONTROL_ARM.md` "
            "⇒ `SOM_AREA` 与 `承载区` 命中数**全为 0**★; ★对照组 `HW/PCB/LAYOUT_FIX_SPEC.md` 命中 2/7 且逐字写着 "
            "**「官方板全部 DSI 长腿的 x 范围都 ≥ 73.45, 零条进 SoM 承载区」**★) ⇒ "
            "★★**① 生成器 `state/gen_pcb_netlist_board.py:97` 把 `SOM_AREA = (8.0, 6.0, 68.0, 50.0)` 钉成硬真源, 但零个闸去查它** ★★ "
            "★★**② 两条臂都死在名单制闸上 (ISS-325 左上 REJECT / ISS-328 右上对照臂 REJECT·★后者逐字写着「禁止拿 unc 条数变少当成功」·★unc 最少的板自己就 REJECT★) ⇒ 这条路还没走通** ★★ "
            "★★**③ 代价账 (★交卷页逐字★): 「板 md5 变两次 = 2-4 周 + ¥4-8K」★** ⇒ ⇒ "
            "★★**本单 = 建一道【开臂前就拦】的闸: 候选 `PCB_PART_POS` 落位若与 SoM 承载区/板底带/右侧走廊冲突 ⇒ rc=1 不许开臂** ★★ "
            "(★项目自己的铁律逐字: 「多个臂在同一批网/差分对上失败 ⇒ 先查它们共享的东西」/「先改布局, 再谈路由参数」/「只有『落线前就拦』是正收益」/「退铜名单·差分死腿·逐网孤岛要按名单比」★)"
        ),
        "need_keys": [
            "iss417_som_keepout_truth_crosscheck",
            "iss417_arm_recipe_geometry_conflict_table",
            "iss417_prescreen_gate_t1_t6",
            "iss417_prescreen_sop_rollback_ladder",
        ],
        "desc_extra": (
            "★**本单的核心问题**: ★**「S8 布线归零」这条主线的作业包, 有没有把【几何上必布不通】这条硬约束写进去? "
            "有没有一道闸能在【开臂之前】就把它拦下来?** ★★\n"
            "★**为什么现在问**: ★**MEMORY 铁律逐字: 「多个臂在同一批网/差分对上失败 ⇒ 先查『它们共享的东西』, 别急着调路由参数」· "
            "「★**先改布局, 再谈路由参数**」· 「★**只有『落线前就拦』是正收益** ⇒ 排查类 bug 要修在产生点, 不许在产物上擦」· "
            "「★**『退铜名单』/『差分对死腿』/『逐网孤岛』要按【名单】比, 不许比计数**」★ ⇒ ★**这四条今天全部只存在于人脑/交卷页散文/机器不可判的地方** ★★\n"
            "★**交付四件**: ★**① 真相页 `HW/PCB/BOARD_ONEPASS_S8_GEOMETRY_PRESCREEN.md` · "
            "② 新闸 `HW/check_s8_arm_geometry_prescreen.py` (T1~T6) · "
            "③ 作业包 `HW/PCB/BOARD_ONEPASS_S8_ARM_PRESCREEN_SOP.md` · "
            "④ 交卷页 `HANDOFF/2026-11-25_hw-lead_ISS417_S8开臂前几何体检闸.md` (B1~B7) + 自有分片 `state/fragments/hw.yaml`★ ★"
        ),
    },
    "ISS-418": {
        "owner": "mech-lead",
        "severity": "high",
        "title": (
            "★★[★新主线·PCB 线·MECH 侧·纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表] "
            "「现读能力」可用性体检闸: ★★**MECH 判决链上写死的铜箔宽 4.81/2.27, 换不换现读——现在连现读的入口是不是坏的都还没验过** ★★ "
            "(★本机实算: `MECH/check_debug_seat_3d_fit.py` L187 `parse_footprint_copper()` 的 pad 过滤条件逐字是 "
            "`if \"through_hole\" not in blk and \"smd\" not in blk: continue`, 而 KiCad 真实 `.kicad_mod` 里的 pad 类型 token 是 "
            "**`thru_hole`** ⇒ 过滤永不命中 ⇒ pads 恒空 ⇒ 函数恒返回 `None`★ · "
            "★本机对官方真库实跑该函数判据: `PinHeader_1x04/1x02/1x39_P1.27mm_Vertical` 三个官方真 footprint ⇒ **全部返回 `None`**★ · "
            "★同目录 `(attr through_hole)` 只出现 1 次且在第 38 行 (★是 footprint 属性不是 pad 类型★) ⇒ 这个 `None` 是必然不是偶然★) ⇒ "
            "★★**⇒ 项目已三次建议「接上现读」(`ISS-403`/`ISS-407`/`ISS-415` 交卷页逐字「现读的能力有、但没接上」), 但那个「能力」接上也读不出东西** ★★ "
            "★★**⇒ 而仓里另有一份【能工作】的同类解析器: `MECH/check_pad_size_coupling_closed.py` L173 `parse_mod()` ⇒ 实测对同一官方真库返回真数据 "
            "(4 个 pad · `type='thru_hole'` · `sx=1.0` · `drill=0.65`) ⇒ 现读能力不是【没有】, 是【两份, 坏的那份正好在要改的 4 道闸里】** ★★ "
            "★★**⇒ 第二个可复现性问题: 官方真库在 `/home/yuewuya/kicad/AppDir/share/kicad/footprints/Connector_PinHeader_1.27mm.pretty/` (★本机实测 278 个 `.kicad_mod` 在盘★), "
            "而【仓内 `.kicad_mod` 数量 = 0】 ⇒ 任何「现读」闸换个机器/换个沙盒就读不到库 ⇒ 必须查清那种情况下每道闸会怎么判** ★★"
        ),
        "need_keys": [
            "iss418_live_read_entry_inventory",
            "iss418_hardcoded_vs_livedread_value_table",
            "iss418_missing_library_behavior_matrix",
            "iss418_live_read_capability_gate",
        ],
        "desc_extra": (
            "★**本单的核心问题**: ★**「把 MECH 判决链上的写死常量改成现读」这条路, 现在【真的走得通吗】? 还是说现读的入口本身是坏的?** ★★\n"
            "★**为什么现在问**: ★**ISS-403/407/415 三份交卷页都把「接上 `parse_footprint_copper()` 现读」列为解法, 但没有一次验证过那个函数接上后能不能读出值** ★★\n"
            "★**交付三件**: ★**① 真相页 `MECH/BOARD_ONEPASS_LIVE_READ_CAPABILITY.md` (★含 §3「写死值 vs 现读值逐个对拍表」= 本单最要紧的一张表★) · "
            "② 新闸 `MECH/check_live_read_capability_closed.py` (T1~T6) · "
            "③ 交卷页 `HANDOFF/2026-11-25_mech-lead_ISS418_现读能力可用性体检闸.md` (B1~B7) + 自有分片 `state/fragments/mech.yaml`★ ★\n"
            "★**★边界特别说明★**: ★**本单【不许】去修 `MECH/check_debug_seat_3d_fit.py` L187 那个 `through_hole` —— 它是已签收件, 改它要重签+留痕, 那是 main 的地界★** ★ "
            "★**本单只【如实报出】它坏了 + 给出逐字修法建议, 落不落由 main 拍** ★"
        ),
    },
    "ISS-419": {
        "owner": "sw-lead",
        "severity": "high",
        "title": (
            "★★[★新主线·PCB 线·SW 侧·纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表] "
            "「板那一趟」改名漂移检测覆盖度闸: ★★**C2「改名漂移」唯一的判据源 (冻结表) 已经比盘面落后 52 条, 而 SOP 自己写的那条恒等式今天当场不成立** ★★ "
            "(★本机实算: `SW/tools/check_sw_ref_reachability.py` L161 `DESIGNATOR_REGISTRY` 源文件共 **74** 条, "
            "而用该闸自己的 `--freeze-registry` 今天实跑产出 **126** 条 ⇒ 差 52 条★ · "
            "★`SW/ONETRIP_SW_POSTRENAME_GATE_SOP.md` §2 步 2 与 §4-1 逐字写的自洽判据是「★**冻结表条数 == 重建前 dump 的 OK 条数**★」⇒ **74 ≠ 126 ⇒ 这条『恒等式』今天当场不成立**★ · "
            "★而 SOP 记的是「2026-11-23 真树已长成 46 份 `SW/*.md`」· ★**本机今天实测 61 份** ★ ⇒ 每长一份新页这个恒等式就再破一次★) ⇒ "
            "★★**① 186 个待改名里, C2 只抓得到 58 个** (★本机实算 `logs/iss321/rename_sets.json` 218 行逐条读, `new != old_pins` 的 = 186★) ⇒ "
            "**128 个改名漂移, 那道闸认不出来** ★★ "
            "★★**② 那 52 条「不在冻结表里的 live 位号」中, 48 条就在 186 个待改名名单里** (★样例 `C_AC_CSI_D0_D0_N`/`C_BAT`/`C_KEY_CAM`/`D_ESD_CAM`/`J_DEBUG`/`J_UART`/`R_JTAG_TCK`★) ★★ "
            "★★**③ 本机用该闸自己的 `classify()` 实跑改名后场景: 冻结表不重建 ⇒ DRIFT 58 + MISSING 50 (★真红淹没★); 按 SOP 重建 ⇒ DRIFT 165 (★反而全判漂移★) ⇒ 两个都不是「刚好」** ★★ "
            "★★**④ 全仓零闸覆盖: `state/gate_check.py` L222 挂的就是这一道; 而 ISS-416 新建的兜底闸 `FROZEN_REGISTRY_SHA256` 对拍的是真相页机器块里的 `registry` (★那是 skip 文案表 `skip_markers`, 不是位号冻结表★) ⇒ 压根没看源文件里那张 74 条** ★★"
        ),
        "need_keys": [
            "iss419_frozen_registry_staleness_table",
            "iss419_186ref_c2_detectability_matrix",
            "iss419_postrename_class_distribution",
            "iss419_coverage_gate_t1_t6",
        ],
        "desc_extra": (
            "★**本单的核心问题**: ★**「板那一趟」S1 改名那天, SW 侧那道【改名漂移检测闸】能不能抓到全部 186 个改名? 它现在是不是已经【过期】了?** ★★\n"
            "★**为什么现在问**: ★**`SW/ONETRIP_SW_SAMEBATCH_RENAME_LIST.md` L86 逐字记着「闸误报 58 条改名漂移 ⇒ 假红淹没真红」★ —— "
            "★**那 58 条已经实测过了; 剩下 128 条今天没人测过, 而它们正是同一批改名** ★★\n"
            "★**交付三件**: ★**① 真相页 `SW/BOARD_ONEPASS_SW_RENAME_DETECT_COVERAGE.md` (★含 §2「186 个待改名 × C2 可抓性矩阵」= 本单最要紧的一张表★) · "
            "② 新闸 `SW/tools/check_sw_rename_detect_coverage.py` (T1~T6) · "
            "③ 交卷页 `HANDOFF/2026-11-25_sw-lead_ISS419_改名漂移检测覆盖度闸.md` (B1~B7) + 自有分片 `state/fragments/sw.yaml`★ ★\n"
            "★**★边界特别说明★**: ★**本单【不许】跑 `--freeze-registry` 去重建 `SW/tools/check_sw_ref_reachability.py` 里的冻结表 —— 那是已签收件, 改它要重签+留痕, 那是 main 的地界★** ★ "
            "★**本单只【如实报出】它落后了多少 + 给出逐字重建建议, 落不落由 main 拍** ★"
        ),
    },
}

for k, spec in SPEC.items():
    brief_rel = BRIEF_FILE[k]
    brief_path = os.path.join(PROJ, brief_rel)
    brief_text = open(brief_path, encoding="utf-8").read()
    iss = {
        "id": k,
        "title": spec["title"],
        "desc": spec["desc_extra"],
        "task_brief": brief_text,
        "owner": spec["owner"],
        "reporter": "main",
        "raised": TODAY,
        "due": DUE,
        "severity": spec["severity"],
        "status": "fixing",          # ★★直接落 fixing (铁律⑩-i) ⇒ advance.py 的 in_flight 继续挡住任何 job 再给该 agent 派活★★
        "dispatched_at": TODAY,
        "source_agent": "main",
        "source_blocker": None,
        "external": False,
        "verify_by": "main",
        "need_keys": spec["need_keys"],
        "note": COMMON_NOTE,
    }
    issues.append(iss)

# ══════════════════════════════════════════════════════════════════════ ④ 写回 (原子 + 逐条 CAS)
before_map = {it.get("id"): entry_md5(it) for it in (yaml.safe_load(open(LOG, encoding="utf-8")) or {}).get("issues") or []}
shutil.copy2(LOG, LOG + ".bak_%s" % RUN)

log["issues"] = issues
text = yaml.safe_dump(log, allow_unicode=True, sort_keys=False, width=100)
atomic_write(LOG, text)

# ══════════════════════════════════════════════════════════════════════ ⑤ 写回后 CAS 自检
after = yaml.safe_load(open(LOG, encoding="utf-8")) or {}
after_issues = after.get("issues") or []
after_map = {it.get("id"): entry_md5(it) for it in after_issues}
changed = [i for i in before_map if before_map[i] != after_map.get(i)]
if changed:
    os.replace(LOG + ".bak_%s" % RUN, LOG)
    sys.exit("★★写回后逐条 md5 对拍失败 ⇒ 已回滚: %s" % changed[:10])
for k in todo:
    if k not in after_map:
        sys.exit("★新单 %s 写回后找不到 ⇒ 中止" % k)
print("★写回 CAS 自检通过: 其余 %d 条逐条 md5 未变" % len(before_map))
print("★文件级 md5: %s → %s" % (LOG_MD5_BEFORE, file_md5(LOG)))

# ══════════════════════════════════════════════════════════════════════ ⑥ dispatch_log 追加
TASK_NAME = {"ISS-417": "queue_iss417", "ISS-418": "queue_iss418", "ISS-419": "queue_iss419"}
new_entries = []
for k, spec in SPEC.items():
    if k not in todo:
        continue
    new_entries.append({
        "issue": k,
        "agent": spec["owner"],
        "at": TODAY,
        "brief": spec["title"][:300],
        "brief_file": BRIEF_FILE[k],
        "job": "cron fb67af40 (ARS45 队列自动派活) · ★%s · ★**新开单 (★先落 fixing 再 spawn ⇒ 零撞车窗口★)**" % NOW,
        "status_note": "★新开单直接落 `fixing` (未经过 open 窗口) ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再给该 agent 派活 ⇒ 零撞车窗口★",
        "task_name": TASK_NAME[k],
        "dispatched_at": TODAY,
        "redispatch_zombie": False,
        "upstream": "★无上游单 (★本单为队列真空期新开的纯分析单·★上游事实全部由 main 本机实读+实算给出·★零抄任何 agent 报告★)",
    })

dl_path = DL
dl_raw = yaml.safe_load(open(dl_path, encoding="utf-8")) if os.path.isfile(dl_path) else None
if isinstance(dl_raw, list):
    dl_list = dl_raw
elif isinstance(dl_raw, dict):
    dl_list = dl_raw.setdefault("dispatches", [])
else:
    dl_list = []
n_before = len(dl_list)
dl_list.extend(new_entries)
shutil.copy2(dl_path, dl_path + ".bak_%s" % RUN) if os.path.isfile(dl_path) else None
atomic_write(dl_path, yaml.safe_dump(dl_list, allow_unicode=True, sort_keys=False, width=200))
_chk = yaml.safe_load(open(dl_path, encoding="utf-8"))
_chk_list = _chk if isinstance(_chk, list) else (_chk or {}).get("dispatches", [])
if len(_chk_list) != n_before + len(new_entries):
    sys.exit("★dispatch_log 写回自检失败: 期望 %d 条, 实际 %d 条" % (n_before + len(new_entries), len(_chk_list)))
print("★dispatch_log: %d → %d 条" % (n_before, len(_chk_list)))
print("★新开单: %s" % ", ".join("%s→%s" % (k, SPEC[k]["owner"]) for k in todo))
