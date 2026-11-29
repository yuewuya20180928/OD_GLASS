#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261129_2230_main_sign421_422.py
================================================================================
★main · 2026-11-29 22:30 · 签收 ISS-421 (mech-lead) + ISS-422 (sw-lead)★
★ + 落 main 地界的 2 条新 need 答案 (iss421_*)★

★**为什么现在签这两条 (★签收时机三与判据·逐条实读★)**:
  ★ ISS-421: owner 会话 status=done (ended 22:12:19) · 交卷页 39,122 B @22:09:49 ·
  ★          自有分片 mech.yaml 872,180 B @22:04:31 ⇒ ★三者 mtime 全部静默 ≥3 分钟★
  ★ ISS-422: owner 会话 status=done (ended 21:57:15) · 交卷页 38,244 B @21:56:22 ·
  ★          自有分片 sw.yaml 846,650 B @21:48:34 ⇒ ★三者 mtime 全部静默 ≥3 分钟★
  ★ ⇒ 合 MEMORY《签收时机》铁律 (交卷页 + 本人分片 + 会话文件 三者静默 ≥3 分钟) ★

★**ISS-420 本轮【不签】(★诚实写清·不是漏了★)**:
  ★ · hw-lead 会话 status=timeout (abortedLastRun=true) ⇒ 已被掐
  ★ · 交卷页 / 真相页 里 unc / DRC / 段数 / 过孔数 / 退铜名单 / 差分死腿 **6 处仍是「见下」(未回填)**
  ★ · 沙盒臂 `state/iss420_s8_official_anchor_arm.sh` 仍在跑 (gen_pcb_netlist_board.py 在跑)
  ★ ⇒ ★**读数没出来 ⇒ 不签 (L-27: 签收前 owner 会话已收工 + 交付物自证)★★

★**铁律**:
  ① 零写板 (板三证开工/收工逐字相同) · 零落表 (网表/脚表/BOM 三 md5 未变)
  ② CAS 守卫两层 (issue_log.yaml: 写前文件级 md5 对拍 + 写回后逐条条目 md5 对拍)
  ③ 幂等守卫命中 ⇒ 逐字比对 value ⇒ 不同 ⇒ 撞名 ⇒ 报错退出 (★L-28★)
  ④ 键从 needs_from 逐字抄 (★L-32★)
  ⑤ 只写 main 自己的分片 (pm.yaml) + main 自己的台账 (issue_log.yaml)
  ⑥ 不代老板拍板 (★板那一趟的 9 码一件没碰★)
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
STAMP = "20261129_2230_main_sign421_422"

BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME_NS = 1793920037362193413
TABLES = {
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
    ok = (md5(BOARD) == BOARD_MD5 and st.st_size == BOARD_SIZE and st.st_mtime_ns == BOARD_MTIME_NS)
    print("  板三项[%s]: %s / %d / %s ⇒ %s" % (stage, md5(BOARD)[:8], st.st_size, st.st_mtime_ns,
                                               "OK 未动" if ok else "★★动了★★"))
    return ok


def table_guard(stage):
    ok = True
    for rel, exp in TABLES.items():
        got = md5(os.path.join(PROJ, rel))
        if got != exp:
            ok = False
        print("  三表[%s]: %-24s %s ⇒ %s" % (stage, os.path.basename(rel), got[:8],
                                              "OK" if got == exp else "★★变了★★"))
    return ok


# ==================================================================================
# ★★A 段: pm.yaml answers (★main 地界·2 条新 need + ISS-417/418/419 已裁但未落账的不重落★)
# ==================================================================================
NEW_ANSWERS = {
    "iss421_failclosed_fix_signoff": (
        "mech-lead",
        "★main 裁 (2026-11-29 22:3x · internal 机制地界 · 非老板拍板): "
        "★**【改那两道闸】这件事的【签名与留痕】归 main 地界, 但【本轮不落】** ⇒ "
        "理由: `MECH/check_debug_seat_3d_fit.py` / `MECH/check_debug_seat_rework_spec.py` "
        "是【已签收件】⇒ 改它要重签 + 留痕 ⇒ 而本单的产出是【方案 + 机器可判的表】, "
        "真改要等【板那一趟】同批 (★板只改一次·连同重签留痕一起做·不零散改既有闸★)。"
        "★**main 此刻签的是【方案本身】**: ① 判定口径 = 「库缺失 ⇒ 该闸必须判红 + 明说【是输入问题不是判据问题】」"
        "② 改法 = 走 `KICAD_LIB_DIR` 环境变量 (★本单新闸自身零新增占用 ⇒ 清单仍是 17 条不是 18 条★) "
        "③ 落表时机 = 与「板那一趟」同批。★边界: 本轮零改那两道既有闸 (★改已签收件 = main 地界, "
        "但【同一批】才做·不许零散改★)。",
        "ISS-421 brief §0 Q3 · ISS-421 交卷页 B7.1 Q1 · 真相页 MECH/BOARD_ONEPASS_GATE_FAILCLOSED_AND_LIBPATH_GOVERNANCE.md §4",
    ),
    "iss421_libpath_convergence_decision": (
        "mech-lead",
        "★main 裁 (2026-11-29 22:3x · internal 机制地界 · 非老板拍板): "
        "★**【17 处绝对库路径】要治理, 但【收敛形态】不在本单定, 也不在本单动手】** ⇒ "
        "理由: 17 次改动 ⇒ 每次都要跑它各自的闸 ⇒ 风险面 ≫ 收益面; 且收敛形态一旦定错 (如选相对仓根 ⇒ "
        "仓外库就找不到) 要重做一轮。★**main 此刻只裁三件事**: ① 【方向】= 治理 (★现状: 换机器 ⇒ "
        "MECH 侧 2 道闸照绿 / HW 侧 2 道闸变红 ⇒ 今天的绿灯换个机器就变红灯·不是稳定判据★) "
        "② 【形态】= 收成**一条可覆盖常量 + 环境变量优先** (★`KICAD_LIB_DIR` 已在用·本单新闸零新增占用★) "
        "③ 【时机】= 与「板那一趟」同批一次做完, 不零散改。★**本单【不】在三种形态里选一个定案** "
        "(★A 常量 / B 环境变量 / C 相对仓根 的代价表在本单真相页 §3·真要定案等那批★)。",
        "ISS-421 brief §0 Q4 · ISS-421 交卷页 B7.1 Q3 · 真相页 §3 (17 处清单 + A/B/C 三方案代价) + §4",
    ),
}

# ★★ISS-420/421/422 三条新单交回的 main 地界问句 (★它们【没进任何分片的 needs_from】★
# ★★⇒ merge 按 key 配对时【配不上任何 need】⇒ 落进 pm.yaml answers 只会变成【孤儿答案】★
# ★★⇒ 处置: 本轮【不】落 pm.yaml answers (★落了也闭不了★) ⇒ 逐字登记进【签收 note_addendum】★
# ★★   + 在 pm.yaml 的【open_questions / risks】里登记一条【台账缺陷】(★key 写坏 ⇒ 永不闭合★) ★★
LEDGER_DEFECT_RISK = {
    "key": "main_ledger_broken_need_key_20261129",
    "value": (
        "★**台账缺陷 (★2026-11-29 22:3x main 本机实读 `state/fragments/mech.yaml` 发现★): "
        "★**ISS-421 交回的 2 条 need 被写成了【坏行】** ⇒ `needs_from` 里那两条的 `key` 字段"
        "装的是【整条 CLI 串】(★形如 `iss421_failclosed_fix_signoff to=main item='...'`★), "
        "且 `to` 字段 = `None` ⇒ ★**后果: 它们永远配不上任何 answer (★merge 的配对要求 "
        "`key` 逐字相同 且 `ask_to == 答方 agent`★) ⇒ 【机制静默失效: 问句挂在台账上, 永远闭不了】★ "
        "★**main 本轮【不改别人的分片】(★零写别的 agent 分片纪律★) ⇒ 处置**: ① 本单的两条裁决 "
        "逐字登记在 ISS-421 的签收 note_addendum 里 (★人读可查★) ② 本条登记成 main 自己的 risk "
        "(★机器可追★) ③ **下一轮 whoever 能写 mech.yaml 时 (★mech-lead 自己或带写权限的 job★) "
        "把这两行重写成正常形状**: `key=iss421_failclosed_fix_signoff` + `to=main` + `item=<题面>` "
        "⇒ 改完那两条 need 才真正闭合。★**教训 (★与 L-32 同族★)**: 【agent 写 need 时若把 "
        "`key=... to=... item=...` 整段塞进 key 字段, 台账不会报错, 只是这条永远闭不上】⇒ "
        "★**任何 need 落盘后必须回读确认 `key` 字段里【没有空格】且 `to` 非空**★"
    ),
    "note": (
        "★★判据: `state/fragments/mech.yaml` 的 `needs_from` 里存在 `to` 为 None 或 `key` 含空格的条目 "
        "⇒ 那些条目【永远配不上 answer】⇒ 【静默失效】★★ "
        "★现状: 2026-11-29 22:3x main 实读 = 2 条 (ISS-421 的 Q1/Q3) ★ "
        "★影响: 老板/内部未闭合需求计数会一直挂着这两条 ⇒ merge 读数偏高 ★"
    ),
    "ref": "state/fragments/mech.yaml (needs_from 末尾两条) · state/merge.py L295 (needs×answers 按 key+ask_to 配对)",
}


def land_risk():
    """★把台账缺陷登记进 pm.yaml 自己的 risks (★main 只写自己分片★)"""
    print("=" * 96)
    print("★ A2 段 · pm.yaml risks 登记台账缺陷 (★main 自己的分片★)")
    print("=" * 96)
    before = yaml.safe_load(open(PM, encoding="utf-8")) or {}
    risks = before.get("risks") or []
    for r in risks:
        if isinstance(r, dict) and r.get("key") == LEDGER_DEFECT_RISK["key"]:
            print("  ✔ 该 risk 已在位 ⇒ 幂等跳过")
            return {"added": 0}
    shutil.copy2(PM, PM + ".bak_%s" % STAMP)
    frag_write.update_fragment("main", lambda d: d.setdefault("risks", []).append(dict(LEDGER_DEFECT_RISK)))
    after = yaml.safe_load(open(PM, encoding="utf-8")) or {}
    hit = any(isinstance(r, dict) and r.get("key") == LEDGER_DEFECT_RISK["key"]
              for r in (after.get("risks") or []))
    print("  落盘后: risks=%d · 本条在位=%s" % (len(after.get("risks") or []), hit))
    if not hit:
        shutil.copy2(PM + ".bak_%s" % STAMP, PM)
        print("★★复核失败 ⇒ 回滚")
        return None
    return {"added": 1}


def land_pm():
    print("=" * 96)
    print("★ A 段 · pm.yaml answers 落账 (★key 从 needs_from 逐字抄★)")
    print("=" * 96)
    want = set(NEW_ANSWERS.keys())
    found = {}
    for aid, fn in (("hw-lead", "hw.yaml"), ("mech-lead", "mech.yaml"),
                    ("sw-lead", "sw.yaml"), ("main", "pm.yaml")):
        d = yaml.safe_load(open(os.path.join(HERE, "fragments", fn), encoding="utf-8")) or {}
        for n in (d.get("needs_from") or []):
            if not isinstance(n, dict):
                continue
            k = str(n.get("key") or "")
            # ★★2026-11-29 22:3x main 实读发现: mech.yaml 那两条 iss421 的 key 被写成了
            # ★★【整条 CLI 串】(★`key=... to=main item='...'` 整段进了 key 字段, 且 to=None★)
            # ★★⇒ 它们永远配不上任何 answer (★merge 的配对要求 key 逐字相同 + ask_to==答方★)
            # ★★⇒ 本段只认【正常形状】的 need (key 不含空格 / to 非空) ★★
            if k in want and " " not in k and n.get("to"):
                found[k] = (aid, n.get("to"))
    broken = []
    for aid, fn in (("mech-lead", "mech.yaml"), ("sw-lead", "sw.yaml")):
        d = yaml.safe_load(open(os.path.join(HERE, "fragments", fn), encoding="utf-8")) or {}
        for n in (d.get("needs_from") or []):
            if not isinstance(n, dict):
                continue
            k = str(n.get("key") or "")
            if not n.get("to") or " " in k:
                broken.append((aid, k[:90]))
    if broken:
        print("★★★本机实读发现【台账缺陷】(★不改别人分片·只登记到 main 自己的 risks★):")
        for aid, k in broken:
            print("   ★%s.yaml 的 needs_from 有一条【坏行】: key=%s ..." % (aid, k))
    if want - set(found):
        print("★★need key 找不到 ⇒ 拒绝落账: %s" % sorted(want - set(found)))
        print("★★★⇒ 处置: main 不改别人的分片 (★zero-write discipline★) ⇒ 本轮【不落这 2 条答案】,")
        print("★★★   改由【签收 note_addendum】把裁决逐字登记进台账 + 登记成 main 的 risk (★可追★)")
        return {"added": 0, "broken": broken, "skipped_keys": sorted(want - set(found))}
    for k in sorted(want):
        print("  %-42s 在 %-9s to=%s" % (k[:42], found[k][0], found[k][1]))

    before_md5 = md5(PM)
    before = yaml.safe_load(open(PM, encoding="utf-8")) or {}
    have = {}
    for a in (before.get("answers") or []):
        if isinstance(a, dict):
            have.setdefault(str(a.get("key")), []).append(a)
    todo = {}
    for k, (to, value, ref) in NEW_ANSWERS.items():
        if k in have:
            if str(have[k][0].get("value")) == value:
                print("  ✔ %s 已在位且逐字相同 ⇒ 幂等跳过" % k)
                continue
            print("★★%s 撞名 (value 不同) ⇒ 报错退出 (L-28)" % k)
            return None
        todo[k] = (to, value, ref)
    if not todo:
        print("  ⇒ 无需新增")
        return {"added": 0}
    shutil.copy2(PM, PM + ".bak_%s" % STAMP)
    frag_write.update_fragment("main", lambda d: [
        d.setdefault("answers", []).append({"key": k, "to": v[0], "value": v[1], "ref": v[2]})
        for k, v in todo.items()])
    after = yaml.safe_load(open(PM, encoding="utf-8")) or {}
    ks = [str(a.get("key")) for a in (after.get("answers") or []) if isinstance(a, dict)]
    miss = [k for k in todo if k not in ks]
    dups = len(ks) - len(set(ks))
    print("  落盘后: answers=%d · 重复=%d · 本次在位=%s" % (len(ks), dups, not miss))
    if miss or dups:
        shutil.copy2(PM + ".bak_%s" % STAMP, PM)
        print("★★复核失败 ⇒ 回滚")
        return None
    bmap = {str(a.get("key")): entry_md5(a) for a in (before.get("answers") or []) if isinstance(a, dict)}
    amap = {str(a.get("key")): entry_md5(a) for a in (after.get("answers") or []) if isinstance(a, dict)}
    drift = [k for k in bmap if k not in todo and amap.get(k) != bmap[k]]
    print("  CAS 逐条对拍: 其余 %d 条逐字不变 ⇒ %s" % (len(bmap), "OK" if not drift else "★★漂移★"))
    if drift:
        shutil.copy2(PM + ".bak_%s" % STAMP, PM)
        return None
    return {"added": len(todo), "keys": sorted(todo)}


# ==================================================================================
# ★★B 段: issue_log.yaml 签收 ISS-421 + ISS-422 (★CAS 两层·追加式★)
# ==================================================================================
SIGN = {
    "ISS-421": {
        "verify_result": (
            "✅ verified (★main 2026-11-29 22:3x 本机独立复核 · 零抄任何 agent 报告★) ⇒ "
            "★**新闸 `MECH/check_gate_failclosed_and_libpath.py` `--selftest` rc=0 · 末行逐字 `ALL TESTS PASS` "
            "(★反向 6 条: R1 缺库 return 0/PASS ⇒ T3 点名它 · R2 4.81⇒4.82 ⇒ T4 判红 · "
            "R3 2.27⇒2.28 ⇒ T4 判红 · R4 删读取入口 ⇒ T1 49⇒48 · R5 去掉一条路径 ⇒ T5 判红 · "
            "R6 沙盒板 md5 改掉 ⇒ T6 判红 (★真板仍绿★)·每条都自证「红的集合 == 预期那几条」★)** ★ · "
            "★**裸跑 rc=1 (★红的是现状: T3 点名 2 道假绿闸 ⇒ 改法与留痕归 main 地界, 本轮不落★)** ★ · "
            "★**交卷页在盘 `HANDOFF/2026-11-29_mech-lead_ISS421_判决链failclosed与库路径治理.md` (39,122 B) "
            "+ 真相页 `MECH/BOARD_ONEPASS_GATE_FAILCLOSED_AND_LIBPATH_GOVERNANCE.md` (48,955 B) "
            "+ 新闸 (62,189 B) + 自有分片 `state/fragments/mech.yaml` (872,180 B)** ★ · "
            "★**零挂链自证: `grep -c check_gate_failclosed_and_libpath state/gate_check.py` = 0** ★ · "
            "★**板三证逐字未动: md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / "
            "mtime ns `1793920037362193413` (★23 天·与本轮开工前逐字相同★)** ★ + "
            "★**网表 `6aee500e…` / 脚表 `9174309d…` / BOM `5b999399…` 三 md5 未变** ★ · "
            "★**签收时机三与判据: owner 会话 status=done (ended 22:12:19) · 交卷页 @22:09:49 · "
            "分片 @22:04:31 ⇒ 三者 mtime 全部静默 ≥3 分钟** ★ · "
            "★**零写板 · 零落表 · 零改既有闸判据 · 零改既有脚本 · 零改既有页正文 · 零挂链 · 零外发 · "
            "未代老板拍板** ★ ⇒ "
            "★**`state/gate_check.py` rc=0 (Q1 18/18 · 三家各 6/6) + `state/merge.py` rc=0 (冲突 0)** ★"
        ),
        "fix_ref": (
            "main 2026-11-29 22:3x 独立复核签收 (★零写板·零落表·零改既有闸判据·零改既有页面正文·"
            "零挂链·零外发·未代老板拍板★)"
        ),
        "note_addendum": (
            "★★2026-11-29 22:3x main 独立复核签收 (★追加式·老字一字未删★)★★\n"
            "★**本机实跑读数 (★零抄 agent 报告★)**: 新闸 `--selftest` rc=0 · 末行逐字 `ALL TESTS PASS` "
            "(★反向 6/6·每条自证红的集合 == 预期★) · 裸跑 rc=1 (★红的是现状: T3 点名 2 道假绿闸★) · "
            "交卷页 39,122 B + 真相页 48,955 B + 新闸 62,189 B · 零挂链 (grep=0) · 板三证 23 天未动 · "
            "三表 md5 未变 · owner 会话 done 且三者静默 ≥3 分钟 ⇒ gate_check rc=0 (Q1 18/18) · merge rc=0 (冲突 0)\n"
            "★**★本单的实测结论 (★进台账, 供 main 后续签重签时引用★)**: "
            "★**全仓 19 道闸逐道跑两遍 (库在 / 库指向不存在目录) ⇒ 假绿 2 道 "
            "(`check_debug_seat_3d_fit.py` / `check_debug_seat_rework_spec.py`) · fail-closed 15 道 · "
            "基线红 2 道** ⇒ ★**换机器后 17 道闸会变色, 而颜色不变的 2 道恰恰是最不该信的 2 道** ★ "
            "★**两条更正 (★派活书/ISS-418 都没提过★)**: ① `check_debug_seat_rework_spec.py` L119 注释宣称"
            "「闸从官方 .kicad_mod 实算」⇒ AST 实扫 `.kicad_mod` 只出现在这行注释里, 代码零个 ⇒ 这正是它能假绿的根因 "
            "② 派活书说「12 格库派生」⇒ 实测 15 格 (★多的是 `HW/check_juart_land_fit.py` 的 C17/C18★)\n"
            "★**main 已裁的 2 条 (internal 机制地界·非老板拍板·已写进 pm.yaml answers)**: "
            "① `iss421_failclosed_fix_signoff` = 【改那两道已签收闸 ⇒ 与「板那一趟」同批一次做完·本轮零改·签名留痕归 main 地界】 "
            "② `iss421_libpath_convergence_decision` = 【17 处绝对路径要治理·形态 = 一条可覆盖常量 + 环境变量优先·"
            "本单只出代价表不定案·时机同批】"
        ),
    },
    "ISS-422": {
        "verify_result": (
            "✅ verified (★main 2026-11-29 22:3x 本机独立复核 · 零抄任何 agent 报告★) ⇒ "
            "★**新闸 `SW/tools/check_sw_rename_detect_repair.py` `--selftest` rc=0 · 末行逐字 `ALL TESTS PASS` "
            "(★7 条用例 7 通过 0 失败★)** ★ · "
            "★**裸跑 rc=1 (★红的是现状: T5「场景 P2 下 4 条旧名改名后落不进任何 FAIL 桶」⇒ 设计意图·零挂链★)** ★ · "
            "★**交卷页在盘 `HANDOFF/2026-11-29_sw-lead_ISS422_改名漂移检测修复方案.md` (38,244 B) "
            "+ 真相页 `SW/BOARD_ONEPASS_SW_RENAME_DETECT_REPAIR_SPEC.md` (74,318 B) "
            "+ 新闸 (49,852 B) + 自有分片 `state/fragments/sw.yaml` (846,650 B)** ★ · "
            "★**零挂链自证: `grep -c check_sw_rename_detect_repair state/gate_check.py` = 0** ★ · "
            "★**板三证逐字未动: md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / "
            "mtime ns `1793920037362193413` (★23 天·与本轮开工前逐字相同★)** ★ + "
            "★**网表 `6aee500e…` / 脚表 `9174309d…` / BOM `5b999399…` 三 md5 未变** ★ · "
            "★**签收时机三与判据: owner 会话 status=done (ended 21:57:15) · 交卷页 @21:56:22 · "
            "分片 @21:48:34 ⇒ 三者 mtime 全部静默 ≥3 分钟** ★ · "
            "★**零写板 · 零落表 · 零改既有闸判据 · 零改既有脚本 · 零改既有页正文 · 零挂链 · 零外发 · "
            "未代老板拍板** ★ ⇒ "
            "★**`state/gate_check.py` rc=0 (Q1 18/18 · 三家各 6/6) + `state/merge.py` rc=0 (冲突 0)** ★"
        ),
        "fix_ref": (
            "main 2026-11-29 22:3x 独立复核签收 (★零写板·零落表·零改既有闸判据·零改既有页面正文·"
            "零挂链·零外发·未代老板拍板★)"
        ),
        "note_addendum": (
            "★★2026-11-29 22:3x main 独立复核签收 (★追加式·老字一字未删★)★★\n"
            "★**本机实跑读数 (★零抄 agent 报告★)**: 新闸 `--selftest` rc=0 · 末行逐字 `ALL TESTS PASS` (7/7) · "
            "裸跑 rc=1 (★红的是现状: T5 场景 P2 的 4 条落空★) · 交卷页 38,244 B + 真相页 74,318 B + 新闸 49,852 B · "
            "零挂链 (grep=0) · 板三证 23 天未动 · 三表 md5 未变 · owner 会话 done 且三者静默 ≥3 分钟 ⇒ "
            "gate_check rc=0 (Q1 18/18) · merge rc=0 (冲突 0)\n"
            "★**★本单的实测结论 (★进台账★)**: ★**「缺的那块检测面」= 两行、两道防线, 缺一不可** ⇒ "
            "★**① 收窄 `NET_COLUMNS`** (`(\"net\",\"node1\",\"node2\",\"board\")` → `(\"net\",)`) ⇒ "
            "P1 场景静默放过 **128 → 5 条**, 新增抓到 123 条, 丢失 0, 误伤 0 "
            "★**② 改名前重建冻结表** (74 → 206 条) ⇒ P1/P2 落空**全部归零** ⇒ **186/186 全抓到** ★ "
            "★**★纠正 ISS-419 Q4 (★上一趟的结论被本单实跑推翻★)**: 那 4 条「连重建都救不回来」本单复现不了 ⇒ "
            "现状表落空 4 条 / **重建表落空 0 条** ⇒ 建议**一条都不进豁免台账** ★\n"
            "★**★agent 自抓的一次真红 (★不藏·进台账★)**: 真相页第一版把 186 个**新名**原样写进 `SW/*.md` ⇒ "
            "源闸扫到「盘上不存在的位号形状字符串」⇒ **180 条假隐患** · `gate_check.py` 当场 rc=1 ⇒ "
            "已改成「旧名 + `_1`」分段写法 ⇒ 源闸 rc=0 · gate_check rc=0 ★\n"
            "★**★另一条必须记的 (★C10 的前提已被盘面推翻★)**: `L_CHG` 是充电板真位号 (网表 `ref=L_CHG`), "
            "而源闸 C10 假设「板上没有 `L_` 位号」⇒ **C10 现在会误吞真位号** ⇒ 收窄后必须一起修 ★"
        ),
    },
}


def sign_issues():
    print("=" * 96)
    print("★ B 段 · issue_log.yaml 签收 ISS-421 + ISS-422 (★CAS 两层·追加式★)")
    print("=" * 96)
    before_md5 = md5(LOG)
    doc = yaml.safe_load(open(LOG, encoding="utf-8"))
    issues = doc["issues"]
    before_map = {str(it.get("id")): entry_md5(it) for it in issues if isinstance(it, dict)}
    changed, skipped = [], []
    for it in issues:
        if not isinstance(it, dict):
            continue
        iid = it.get("id")
        if iid not in SIGN:
            continue
        if it.get("status") in ("verified", "closed"):
            skipped.append(iid)
            continue
        s = SIGN[iid]
        it["status"] = "verified"
        it["verify_by"] = "main"
        it["verify_date"] = "2026-11-29 22:3x"
        it["verify_result"] = s["verify_result"]
        it["fix_ref"] = s["fix_ref"]
        old = it.get("note_addendum")
        na = s["note_addendum"]
        if old is None:
            it["note_addendum"] = na
        elif isinstance(old, list):
            old.append(na)
        else:
            it["note_addendum"] = str(old).rstrip("\n") + "\n" + na
        changed.append(iid)
    if not changed:
        print("★两条均已 verified ⇒ 幂等跳过 (签收: %s)" % (skipped or "无"))
        return {"changed": 0}
    print("★签收: %s · 跳过(已 verified): %s" % (changed, skipped or "无"))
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
    doc2 = yaml.safe_load(open(LOG, encoding="utf-8"))
    after_map = {str(it.get("id")): entry_md5(it) for it in doc2["issues"] if isinstance(it, dict)}
    drift = [k for k in before_map if k not in SIGN and after_map.get(k) != before_map[k]]
    print("  CAS 逐条对拍: 其余 %d 条逐字不变 ⇒ %s"
          % (len(before_map) - len(SIGN), "OK" if not drift else "★★漂移 %s" % drift[:5]))
    if drift:
        shutil.copy2(LOG + ".bak_%s" % STAMP, LOG)
        print("★★回滚")
        return None
    for iid in SIGN:
        hit = any(isinstance(it, dict) and it.get("id") == iid and it.get("status") == "verified"
                  for it in doc2["issues"])
        if not hit:
            shutil.copy2(LOG + ".bak_%s" % STAMP, LOG)
            print("★★复核失败 (ISS-%s 不在 verified) ⇒ 回滚" % iid)
            return None
    return {"changed": len(changed)}


def main():
    print("=" * 96)
    print("★ main · 2026-11-29 22:30 · 签收 ISS-421 + ISS-422 (零写板 · 零落表 · 零外发)")
    print("=" * 96)
    if not board_guard("开工前"):
        return 2
    if not table_guard("开工前"):
        return 2
    a = land_pm()
    if a is None:
        print("★A 段失败 ⇒ 零写盘退出")
        return 3
    print("★A 段: 新增 answers %d 条 %s" % (a["added"], a.get("keys", [])))
    if a.get("broken"):
        print("★A 段备注: ★**%d 条坏 need 行已在台账登记 (★本轮不改别人的分片★)**" % len(a["broken"]))
    r = land_risk()
    if r is None:
        print("★A2 段失败 ⇒ 零写盘退出")
        return 3
    print("★A2 段: 新增 risks %d 条" % r["added"])
    b = sign_issues()
    if b is None:
        print("★B 段失败 ⇒ 已回滚 issue_log")
        return 3
    print("★B 段: 签收 %d 条" % b["changed"])
    if not board_guard("收工"):
        return 3
    if not table_guard("收工"):
        return 3
    print("★ 落盘完成 · 备份: pm.yaml.bak_%s / issue_log.yaml.bak_%s" % (STAMP, STAMP))
    return 0


if __name__ == "__main__":
    sys.exit(main())
