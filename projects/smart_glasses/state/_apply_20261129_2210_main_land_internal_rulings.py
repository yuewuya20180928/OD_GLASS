#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261129_2210_main_land_internal_rulings.py
================================================================================
★main · 2026-11-29 22:0x · 把【internal 机制地界】的裁决落进台账 (pm.yaml answers)★
★ + 追加式订正 ISS-418 条目里那条被引三次的错误前提★

★**为什么本轮做这件 (★不是替老板拍板·是 main 自己的地界★)**:
  ★ ISS-418 交回的 6 条 need (to=main) 与 ISS-417 交回的 5 条 need (to=main) 全部是
    ★**机制级问题** (判据口径 / 挂不挂链 / 死函数怎么办 / 要不要另开单) ⇒ 归 main 地界
  ★ ★**但它们的裁决只写进了【派活 brief 的 §0】, 没落进 pm.yaml 的 answers 段** ⇒
    ★ ★**merge.py 按精确 key 配对 needs_from × answers ⇒ 一条都没闭上 ⇒ 台账上仍挂 11 条** ★
    ★ (★这是 L-32 的同型复发: 【裁决在文档里 ≠ 裁决在台账里】★)
  ★ ⇒ 本脚本把裁决按【need 的逐字 key】写进 pm.yaml (main 自己的分片) ⇒ 台账真闭合

★**铁律**:
  ① 零写板 (板三证开工前后逐字相同) · 零落表 (网表/脚表/BOM 三 md5 未变)
  ② CAS 守卫两层 (pm.yaml: 写前文件级 md5 对拍 + 写后逐条 key/条目 md5 对拍)
     (issue_log.yaml: 同上 + 备份 + 只许追加式)
  ③ 幂等守卫命中 ⇒ 逐字比对 value ⇒ 相同才跳过, 不同 ⇒ 撞名 ⇒ 报错退出 (★L-28★)
  ④ 键必须从 needs_from 逐字抄 (★L-32★) ⇒ 本脚本先读真 key, 不写死
  ⑤ 只写 main 自己的分片 (pm.yaml) + main 自己的台账 (issue_log.yaml) ⇒ 零写别的 agent 分片
  ⑥ 未答的 need 一条都不碰 (★iss417_q5 条件式待机器判决 ⇒ 保持 pending★)
"""
import hashlib
import os
import shutil
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import frag_write  # noqa: E402

PM = os.path.join(HERE, "fragments", "pm.yaml")
LOG = os.path.join(HERE, "issue_log.yaml")
BOARD = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
STAMP = "20261129_2210_main_land_internal_rulings"

BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME_NS = 1793920037362193413

TABLES = ("HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv")
TABLE_MD5 = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def entry_md5(obj):
    return hashlib.md5(yaml.safe_dump(obj, allow_unicode=True, sort_keys=True).encode("utf-8")).hexdigest()


def board_guard(stage):
    st = os.stat(BOARD)
    ok = (md5(BOARD) == BOARD_MD5 and st.st_size == BOARD_SIZE
          and st.st_mtime_ns == BOARD_MTIME_NS)
    print("  板三项[%s]: %s / %d / %s ⇒ %s"
          % (stage, md5(BOARD)[:8], st.st_size, st.st_mtime_ns,
             "OK 未动" if ok else "★★动了★★"))
    return ok


def table_guard(stage):
    for rel, exp in TABLE_MD5.items():
        got = md5(os.path.join(PROJ, rel))
        flag = "OK" if got == exp else "★★变了★★"
        print("  三表[%s]: %s %s ⇒ %s" % (stage, os.path.basename(rel), got[:8], flag))
        if got != exp:
            return False
    return True


# ==================================================================================
# ★★A 段: pm.yaml answers 落账 (★key 从 needs_from 逐字抄, 不写死★)
# ==================================================================================
# ★ value/ref 的内容 = 2026-11-29 21:3x 三条 brief 的 §0 裁决 (ISS-418 六条) + 本轮
# ★ 新裁的 ISS-417 四条 (q1/q2/q3/q4)。★q5 条件式 ⇒ 不落 ⇒ 保持 pending★
ANSWERS = {
    # ---------------- ISS-418 六条 (裁决已写在 ISS-421 brief §0) ----------------
    "iss418_q1_hardcoded_to_live_read": (
        "mech-lead",
        "★main 裁 (2026-11-29 21:3x · internal 机制地界 · 非老板拍板): 【不改成每次现读】"
        "⇒ 理由: 19 格对拍表 12 格库派生差 = 0 ⇒ 现在改它 = 零收益的改动量; 且『每次现读』"
        "会把 4 道闸的 rc 绑到【本机装了哪个 KiCad 版本】上 ⇒ 判据不再稳定 ⇒ 反而更坏。"
        "★改做: 【保留写死值 + 新建一条『写死值 == 现读值』的持续对拍闸】(★由 ISS-421 交付 "
        "MECH/check_gate_failclosed_and_libpath.py ⇒ 差 ≠ 0 时自动判红★)。"
        "★边界: 本轮零改那 4 道已签收闸。",
        "ISS-421 brief §0 Q1 · ISS-418 交卷页 B7.1 Q1 · 真相页 MECH/BOARD_ONEPASS_LIVE_READ_CAPABILITY.md",
    ),
    "iss418_q2_dead_live_read_function": (
        "mech-lead",
        "★main 裁 (2026-11-29 21:3x · internal 机制地界): 【留着, 但不许继续零调用】"
        "⇒ 理由: 它能用且读数准 (4.81 / 2.27 / 49.26 逐位对) ⇒ 删掉 = 扔掉唯一能用的库件读入入口; "
        "而零调用点 = 一份没人验证过的读数 (★L-38: 从没被调用过的函数, 正确性是零证据★)。"
        "★改做: 【在 ISS-421 新闸里给它补一个真实调用点, 并由闸证明它读的数与写死值逐位相同】。"
        "★边界: 它所在文件 MECH/check_debug_seat_3d_fit.py 是已签收件 ⇒ 本轮零改 "
        "(★改它要重签 + 留痕 = main 地界, 不许 agent 顺手改★)。",
        "ISS-421 brief §0 Q2 · ISS-418 交卷页 B7.1 Q2 · MECH/BOARD_ONEPASS_LIVE_READ_CAPABILITY.md",
    ),
    "iss418_q3_false_green_gates_failclosed": (
        "mech-lead",
        "★main 裁 (2026-11-29 21:3x · internal 机制地界): 【要 fail-closed, 但本轮不改那两道"
        "已签收闸】⇒ 理由: 改 MECH/check_debug_seat_3d_fit.py / MECH/check_debug_seat_rework_spec.py "
        "= 改已签收件 ⇒ 要重签 + 留痕 ⇒ 那是 main 的地界, 而不该由 agent 顺手改。"
        "★改做: 【ISS-421 新建一道『闸 fail-closed 自检闸』: 把『全仓闸在库缺失时是否都判红』做成"
        "机器可判的表 ⇒ 并能自动点名那 2 道假绿闸 (★缺库仍 rc=0 末行 PASS★) ⇒ 供 main 拿去签那两道的重签】。"
        "★机制留证: 前者 KICAD_LIB 常量在但从未被引用, 后者源码里连一个库路径常量都没有。",
        "ISS-421 brief §0 Q3 · ISS-418 交卷页 B7.1 Q3 + B3-4 缺库实跑表",
    ),
    "iss418_q4_absolute_lib_path_governance": (
        "mech-lead",
        "★main 裁 (2026-11-29 21:3x · internal 机制地界): 【要治理, 但本轮不批量改那 17 个 live "
        ".py】⇒ 理由: 17 次改动 ⇒ 每次都要跑它各自的闸 ⇒ 风险面 ≫ 收益面; 而治理方案本身可以先被机器判出来。"
        "★改做: 【ISS-421 只出【收敛方案三选一 (可覆盖常量 / 环境变量 / 相对仓根) + 各自代价 + "
        "一道【治理前/后对照】新闸】+ 逐文件逐行清单 ⇒ 治理落地由 main 排窗口一次做完】。"
        "★事实: 17 处硬写同一条绝对路径 ⇒ 换机器 ⇒ MECH 侧 2 道闸照绿 / HW 侧 2 道闸变红 ⇒ "
        "今天的绿灯换个机器就变红灯 (★不是稳定判据★)。",
        "ISS-421 brief §0 Q4 · ISS-418 交卷页 B7.1 Q4 + 真相页 §4.1/§4.3",
    ),
    "iss418_q5_new_gate_hook_decision": (
        "mech-lead",
        "★main 裁 (2026-11-29 21:3x · internal 机制地界): 【不挂 state/gate_check.py】"
        "⇒ 理由: 挂进去今天就恒红 (裸跑 rc=1 · T1/T4 FAIL) ⇒ 恒红的闸不传递信息 ⇒ 反而淹没真红 (★L-29★)。"
        "★改做: 【ISS-418 新闸写死零挂链, 并在交卷页写明『它今天为什么是红的 / 什么时候能转绿』】。"
        "★自证: 本轮亲跑 grep -c check_live_read_capability_closed state/gate_check.py = 0。",
        "ISS-421 brief §0 Q5 · ISS-418 交卷页 B7.1 Q5 · 闸 T6.hook 自证",
    ),
    "iss418_q6_issue_log_premise_correction": (
        "mech-lead",
        "★main 裁 (2026-11-29 21:3x · internal 机制地界): 【main 自己订正, 不归你】⇒ 理由: "
        "state/issue_log.yaml 是 main 的台账 ⇒ agent 不许写。"
        "★已落 (2026-11-29 22:1x · 本脚本): 在 state/issue_log.yaml 的 ISS-418 条目【追加式】写 "
        "note_addendum ⇒ 把派活单那条错前提逐字订正为 (★pad 过滤条件是 thru_hole 不是 through_hole "
        "⇒ 三个官方真 footprint 实跑全部返回真值 ⇒ 「现读入口是坏的」不成立★); 真病灶 = "
        "parse_footprint_copper() 零调用点 + 2 道闸缺库仍判绿。★老字一字未删。",
        "ISS-421 brief §0 Q6 · ISS-418 交卷页 B7.1 Q6 · 本脚本 2026-11-29 22:1x 落盘",
    ),
    # ---------------- ISS-417 五条中的四条 (★本轮 22:0x 新裁★) ----------------
    "iss417_q1_arm_coords": (
        "hw-lead",
        "★main 裁 (2026-11-29 22:0x · internal 机制地界 · 非老板拍板): 【方向已定 = 官方锚点臂】"
        "⇒ 依据: ISS-417 已证盘上 7 个配方【全部撞 T4 (DSI lane 端子 x < 73.45) ⇒ 不许开臂】; "
        "而同一套判据跑在官方板自己的 20 个 lane 端子 (x 全 ≥ 75.70) ⇒ 阻塞冲突 = 0 ⇒ 判据不过紧 "
        "⇒ ⇒ 只有『把 10 个 R_SEL_* + 10 个 TP_DSI_* 钉回官方板坐标』这条配方能过 T4。"
        "★**最终坐标集不由人拍** ⇒ 由 ISS-420 在沙盒真跑 + 名单制闸 (state/compare_arm_official.py) "
        "判决给出 ⇒ 那才是机器判据。★本轮零写板。",
        "ISS-417 交卷页 B7 Q1 + 真相页 HW/PCB/BOARD_ONEPASS_S8_GEOMETRY_PRESCREEN.md §4-3 · "
        "新闸 HW/check_s8_arm_geometry_prescreen.py (--selftest ALL TESTS PASS · 含反向 F) · "
        "ISS-420 brief §1",
    ),
    "iss417_q2_spec_anchor": (
        "hw-lead",
        "★main 裁 (2026-11-29 22:0x · internal 机制地界): 【能改, 但不在本轮改】⇒ "
        "HW/PCB/LAYOUT_FIX_SPEC.md 是已签收页 ⇒ 改正文要重签 + 留痕 ⇒ 归入『板那一趟』同批改 "
        "(★那趟本来就要重出作业包/清单 ⇒ 单独改一次 = 多一次重签留痕★)。"
        "★只改锚点 (:84 → 本机实读在 :97) 不改值 (值逐字一致 = (8.0, 6.0, 68.0, 50.0)) ⇒ 零板面影响。",
        "ISS-417 交卷页 B7 Q2 · 真相页 BOARD_ONEPASS_S8_GEOMETRY_PRESCREEN.md (T1b) · "
        "生成器 state/gen_pcb_netlist_board.py L97",
    ),
    "iss417_q3_j1_caliber": (
        "hw-lead",
        "★main 裁 (2026-11-29 22:0x · internal 机制地界 · 判据校准, 不是偏好): "
        "【采信『J1 (落位矩形与名义 SoM 承载区重叠) 只记录不阻塞 / J2 (真实 SoM 实体 J_SOM_P1..P4) 阻塞』】"
        "⇒ 依据: 同一判据跑官方板自己的 20 个 lane 端子 ⇒ 阻塞冲突 = 0 ⇒ 判据不过紧 "
        "(★若 J1 也阻塞 ⇒ 官方板自己被判红 ⇒ 这道闸就变成恒红, 失去信息★)。"
        "★边界: 这是判据口径 (main 地界), 已裁; ★**你若要 J1 也阻塞 ⇒ 那是改判据 ⇒ 告诉我 ⇒ "
        "我按『官方板自测必须 0 冲突』重新校准后再改** ⇒ 绝不静默改判据。",
        "ISS-417 交卷页 B7 Q3 + B4-3 判据校准自证 (官方板自测 0 阻塞) + "
        "HW/PCB/LAYOUT_FIX_SPEC.md:64 (承载区外形只作装配参考不是铜)",
    ),
    "iss417_q4_lane_crossing": (
        "hw-lead",
        "★main 裁 (2026-11-29 22:0x · internal 机制地界): 【要做成机器闸, 但不另开单 ⇒ 并进 ISS-420 的 T2】"
        "⇒ 理由: ISS-420 的新闸 T2 就是【按 LAYOUT_FIX_SPEC.md §2.2 位序判据重算 lane 交叉数, 目标 = 0】"
        "⇒ 另开一条 = 重复一条 + 多一次跨 agent 口径漂移风险。"
        "★ISS-417 当初没做是越权 (它不属于那三条带 + x 红线) ⇒ 现在授权 = 由 ISS-420 承担。",
        "ISS-417 交卷页 B7 Q4 + HW/PCB/LAYOUT_FIX_SPEC.md:149 (lane 交叉数 = 45 硬约束) · "
        "ISS-420 brief 交付② T2",
    ),
    # ★iss417_q5_rsel_d3p ⇒ **刻意不落** ⇒ 保持 pending (★条件式: 等 ISS-420 机器判决★)
}


def land_pm_answers():
    print("=" * 96)
    print("★ A 段 · pm.yaml answers 落账 (★key 从 needs_from 逐字抄★)")
    print("=" * 96)
    # ① 读真 key (★不许写死★) ⇒ 确认每条目标 need 都在某分片的 needs_from 里且 to=main
    want = set(ANSWERS.keys())
    found = {}
    for aid, fn in (("hw", "hw.yaml"), ("mech", "mech.yaml"),
                    ("sw", "sw.yaml"), ("pm", "pm.yaml")):
        p = os.path.join(HERE, "fragments", fn)
        d = yaml.safe_load(open(p, encoding="utf-8")) or {}
        for n in (d.get("needs_from") or []):
            if isinstance(n, dict) and str(n.get("key")) in want:
                found[str(n.get("key"))] = (aid, n.get("to"), str(n.get("item"))[:70])
    missing = want - set(found)
    if missing:
        print("★★下列 need key 在任何分片的 needs_from 里【找不到】⇒ 拒绝落账: %s" % sorted(missing))
        return None
    for k in sorted(want):
        aid, to, item = found[k]
        flag = "OK" if to == "main" else "★★to != main★★"
        print("  %-46s 在 %-5s to=%-6s %s | %s" % (k[:46], aid, to, flag, item))

    # ② 幂等守卫 (★L-28: 命中 ⇒ 逐字比对 value ⇒ 不同 ⇒ 撞名 ⇒ 报错退出★)
    before_md5 = md5(PM)
    before = yaml.safe_load(open(PM, encoding="utf-8")) or {}
    have = {}
    for a in (before.get("answers") or []):
        if isinstance(a, dict):
            have.setdefault(str(a.get("key")), []).append(a)
    todo = {}
    for k, (to, value, ref) in ANSWERS.items():
        if k in have:
            old = have[k][0]
            if str(old.get("value")) == value:
                print("  ✔ %-46s 已在位且 value 逐字相同 ⇒ 幂等跳过" % k[:46])
                continue
            print("★★%s 已在位但 value 不同 ⇒ 撞名 ⇒ 报错退出 (★L-28★)" % k)
            return None
        todo[k] = (to, value, ref)
    if not todo:
        print("  ⇒ 无需新增 (全部已在位)")
        return {"added": 0, "before_md5": before_md5}

    # ③ 备份 + 原子写 (走 frag_write 的原子写入口)
    shutil.copy2(PM, PM + ".bak_%s" % STAMP)
    frag_write.update_fragment("main", lambda d: [
        d.setdefault("answers", []).append({"key": k, "to": v[0], "value": v[1], "ref": v[2]})
        for k, v in todo.items()])

    # ④ 写后复核 (★fail-closed: 不在位就退出★)
    after = yaml.safe_load(open(PM, encoding="utf-8")) or {}
    ks = [str(a.get("key")) for a in (after.get("answers") or []) if isinstance(a, dict)]
    dups = len(ks) - len(set(ks))
    miss = [k for k in todo if k not in ks]
    print("  落盘后: answers=%d · 重复 key=%d · 本次新增在位=%s" % (len(ks), dups, not miss))
    if miss or dups:
        print("★★复核失败 ⇒ 回滚: %s" % miss)
        shutil.copy2(PM + ".bak_%s" % STAMP, PM)
        return None
    # ★其余条目逐条 md5 未变 (★CAS 守卫②★)
    before_map = {str(a.get("key")): entry_md5(a) for a in (before.get("answers") or [])
                  if isinstance(a, dict)}
    after_map = {str(a.get("key")): entry_md5(a) for a in (after.get("answers") or [])
                 if isinstance(a, dict)}
    drift = [k for k in before_map if k not in todo and after_map.get(k) != before_map[k]]
    print("  CAS 逐条对拍: 其余 %d 条 answers 逐字不变 ⇒ %s"
          % (len(before_map), "OK" if not drift else "★★漂移 %s" % drift[:5]))
    if drift:
        shutil.copy2(PM + ".bak_%s" % STAMP, PM)
        return None
    return {"added": len(todo), "before_md5": before_md5, "keys": sorted(todo)}


# ==================================================================================
# ★★B 段: issue_log.yaml ISS-418 条目【追加式】订正错误前提★★
# ==================================================================================
ISS418_CORRECTION = (
    "★★2026-11-29 22:1x main 追加式订正 (★老字一字未删★)★★\n"
    "★**本条 title / desc / task_brief 里引了三次的那条前提, 本机实读【不成立】** ⇒ "
    "★**逐字正确版**: `MECH/check_debug_seat_3d_fit.py` 的 pad 过滤条件逐字是 "
    "`if \"thru_hole\" not in blk and \"smd\" not in blk:` (★是 KiCad 真 token `thru_hole`, "
    "不是 `through_hole`★) ⇒ **对官方真库实跑三个 footprint "
    "(PinHeader_1x04/1x02/1x39_P1.27mm_Vertical) 全部返回真值, 零个 None** ⇒ "
    "★**「现读入口是坏的」站不住 ⇒ 「MECH 判决链写死常量改成现读」这条路走得通** ★\n"
    "★**真病灶是另两条**: ① `parse_footprint_copper()` 是**能用的死代码** (★AST 全仓扫调用点 = 0★) "
    "② `MECH/check_debug_seat_3d_fit.py` + `MECH/check_debug_seat_rework_spec.py` "
    "**缺库时仍 rc=0 末行 PASS = 假绿** ⇒ 门禁链上一道新闸 `MECH/check_live_read_capability_closed.py` "
    "(★--selftest rc=0 末行 ALL TESTS PASS★) 专查这件事 ⇒ **main 已就 ISS-418 交回的 6 条 need "
    "全部裁完 (internal 机制地界, 非老板拍板) 并落进 pm.yaml answers** ⇒ "
    "★**本次订正只改【前提陈述】, 不改本条 status / owner / 任何板侧判据** ★"
)


def fix_iss418_premise():
    print("=" * 96)
    print("★ B 段 · issue_log.yaml ISS-418 条目【追加式】订正错误前提")
    print("=" * 96)
    before_md5 = md5(LOG)
    doc = yaml.safe_load(open(LOG, encoding="utf-8"))
    issues = doc["issues"]
    before_map = {str(it.get("id")): entry_md5(it) for it in issues if isinstance(it, dict)}
    target = None
    for it in issues:
        if isinstance(it, dict) and it.get("id") == "ISS-418":
            target = it
            break
    if target is None:
        print("★★找不到 ISS-418 条目 ⇒ 零写盘退出")
        return None
    old = target.get("note_addendum")
    if old and "22:1x main 追加式订正" in str(old):
        print("  ✔ 订正块已在位 ⇒ 幂等跳过")
        return {"added": 0}
    # ★追加式 (★老字一字未删★): 字符串 ⇒ 换行追加; 列表 ⇒ append; 无 ⇒ 新建
    if old is None:
        target["note_addendum"] = ISS418_CORRECTION
    elif isinstance(old, list):
        old.append(ISS418_CORRECTION)
    else:
        target["note_addendum"] = str(old).rstrip("\n") + "\n" + ISS418_CORRECTION
    print("  订正块字数: %d" % len(ISS418_CORRECTION))

    # CAS 守卫①: 写盘前再对拍一次 (★防兄弟 job 并发写台账★)
    if md5(LOG) != before_md5:
        print("★★写盘前台账被第三方改动 ⇒ 零写盘退出")
        return None
    shutil.copy2(LOG, LOG + ".bak_%s" % STAMP)

    def atomic_write(path, content):
        d = os.path.dirname(path) or "."
        fd, tmp = tempfile.mkstemp(dir=d, prefix=".tmp_issue_log_", suffix=".part")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(content)
            os.replace(tmp, path)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)

    atomic_write(LOG, yaml.safe_dump(doc, allow_unicode=True, sort_keys=True, width=100))

    # CAS 守卫②: 逐条条目 md5 对拍 (★其余条目逐字不变★)
    doc2 = yaml.safe_load(open(LOG, encoding="utf-8"))
    after_map = {str(it.get("id")): entry_md5(it) for it in doc2["issues"] if isinstance(it, dict)}
    drift = [k for k in before_map if k != "ISS-418" and after_map.get(k) != before_map[k]]
    print("  CAS 逐条对拍: 其余 %d 条逐字不变 ⇒ %s"
          % (len(before_map) - 1, "OK" if not drift else "★★漂移 %s" % drift[:5]))
    if drift:
        shutil.copy2(LOG + ".bak_%s" % STAMP, LOG)
        return None
    hit = any(isinstance(it, dict) and it.get("id") == "ISS-418"
              and "22:1x main 追加式订正" in str(it.get("note_addendum"))
              for it in doc2["issues"])
    print("  复核: 订正块在位 ⇒ %s" % ("OK" if hit else "★★不在位⇒回滚"))
    if not hit:
        shutil.copy2(LOG + ".bak_%s" % STAMP, LOG)
        return None
    return {"added": 1, "before_md5": before_md5}


def main():
    print("=" * 96)
    print("★ main · 2026-11-29 22:0x · 落 internal 机制地界裁决 (零写板 · 零落表 · 零外发)")
    print("=" * 96)
    if not board_guard("开工前"):
        return 2
    if not table_guard("开工前"):
        return 2

    a = land_pm_answers()
    if a is None:
        print("★A 段失败 ⇒ 零写盘退出")
        return 3
    print("★A 段: 新增 answers %d 条 (keys=%s)" % (a["added"], a.get("keys", [])))

    b = fix_iss418_premise()
    if b is None:
        print("★B 段失败 ⇒ 已回滚 issue_log")
        return 3
    print("★B 段: 订正块 %d 处" % b["added"])

    if not board_guard("收工"):
        return 3
    if not table_guard("收工"):
        return 3
    print("★ 落盘完成 · 备份: pm.yaml.bak_%s / issue_log.yaml.bak_%s" % (STAMP, STAMP))
    return 0


if __name__ == "__main__":
    sys.exit(main())
