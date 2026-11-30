#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
    "_apply_20261130_0900_cron775d_sign_iss431_432.py★
================================================================================
★main (ARS45 项目总工) · cron job 775d9893 (继续执行后继计划) · 2026-11-30 09:0x
★【签收 ISS-431 (hw-lead) + ISS-432 (mech-lead) —— ★这两单是本 job 自己派出去的★】

★★【★★ 地界说明 (★本机实读·零抄★)★★】★★
★★ ★**本 job (775d9893) 于 07:48/08:0x 派了 ISS-431(hw-lead) / ISS-432(mech-lead)**
★★ ★**⇒ 签收归本 job 地界 (★ISS-433 是兄弟 job fb67af40 派的 ⇒ 本 job 不碰它的台账★)** ★
★★ ★**本轮 advance.py internal = 0 (三个总工名下无 open 单) ⇒ 本 job 本轮【不新派】, 只签收** ★

★★【★★ 签收依据 (★全部 main 本机实跑, 零抄 agent 报告★)★★】★★
★★ ★**① ISS-431 新闸 `HW/check_onepass_boardside_universe_delta.py --selftest` rc=0**
★★ ★**   ⇒ 末行逐字 `ALL TESTS PASS` · 反向用例 15/15 通过 (★含反向⑨「SOURCES 加了 ISS-427/ISS-430
★★ ★**   后 T4b 必须转绿」★)★** ★
★★ ★**② ISS-431 新闸裸跑 rc=1** ⇒ ★**T1/T5/T6/T7 ✅ · T2/T3/T4 ❌ (★红的是现状: 「板侧项全集」漏了
★★ ★**   4 条新板侧动作 + 5 条老账 ⇒ 板那一趟照 §2+§0.2③ 做会漏做 ⇒ 板 md5 变第二次★)★** ★
★★ ★**③ ISS-432 新闸 `MECH/check_onepass_acceptance_teeth.py --selftest` rc=0**
★★ ★**   ⇒ 末行逐字 `ALL TESTS PASS` · ★反向用例 4/4 全部通过 (★每类都真能把它打红/打绿★)★** ★
★★ ★**④ ISS-432 新闸裸跑 rc=1** ⇒ ★**T4/T5/T6 ✅ · T2 红 6 件 (M-03/M-04/M-05/M-05b/M-09/M-15
★★ ★**   「stdout 判红但 rc=0」) · T3 红 12 件 (恒真断言/缺命令) ★** ★
★★ ★**⑤ 零挂链**: ★**`grep -c` 两道新闸名在 `state/gate_check.py` 里 = 0 / 0 (★挂不挂是 main 的地界★)★** ★
★★ ★**⑥ 板三证签收前后一致**: ★**md5 `611b869e13518c3c023fb178f91a0075` / size `4940213` /
★★ ★**   mtime `1793920037.3621933` (★与 ISS-428 签收时的基线逐字相同 ⇒ 两单零写板★)★** ★
★★ ★**⑦ 三张真源表逐字未变**: ★**网表 `6aee500e60ba0732f83a9cf557ba90ab` · 脚表
★★ ★**   `9174309df1ec9411ac8e8d9e80ee386a` · BOM `5b9993992405904a60ac96a020b375d8`★** ★
★★ ★**⑧ 分片只动自己的**: ★**`state/fragments/hw.yaml` (08:06:24) 命中 `iss431` 15 处 ·
★★ ★**   `state/fragments/mech.yaml` (08:05:00) 命中 `iss432` 9 处 · pm.yaml (02:30) / sw.yaml (08:42)
★★ ★**   命中 `iss431|iss432` = 0 / 0 (★零跨域污染★)★** ★
★★ ★**⑨ 交卷页 B1~B6 块齐全 (★grep 命中 30 行 / 27 行★) · 交付物 md5 main 本机实算** ★
★★ ★**⑩ 一件没代拍**: ★**ISS-431 的 8 问 / ISS-432 的 10 问全部登记在 needs_from(★to=main★)· 板框三选一
★★ ★**   未拍 · 验收判据方案 A/B 未选 · 新闸挂不挂未决 ⇒ ★老板的活一件没替★** ★

★★【★铁律★】★★
★ **① 零写板 / 零落表 / 零改既有闸判据 / 零改既有页面正文 / 零挂链 / 零外发 / 未代老板拍板** ★
★ **② CAS 守卫两层: 写盘前【文件级 md5 对拍】+ 写回后【逐条条目 md5 对拍】(★其余条目逐字不变★)** ★
★ **③ 原子写 (★先写 .tmp 再 os.replace★) · 幂等 (★已 verified ⇒ 跳过★)** ★
★ **④ verify_by = main** (★修复人不能自验★) ★
★ **⑤ 零写别人的分片** (★sw.yaml / pm.yaml 本轮一字未动★) ★
"""
import hashlib
import os
import shutil
import sys

import yaml

ROOT = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
LOG = os.path.join(ROOT, "state", "issue_log.yaml")
BAK = os.path.join(ROOT, "state", "issue_log.yaml.bak_20261130_0900_cron775d_sign_iss431_432")
BOARD = os.path.join(ROOT, "HW", "PCB", "demo_mainboard.kicad_pcb")

BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = 1793920037.3621933

VERIFY_DATE = "2026-11-30"
FIX_REF = ("main 2026-11-30 09:0x 独立复核签收 "
           "(★零写板·零落表·零改既有闸判据·零改既有页面正文·零挂链·零外发·未代老板拍板·零写别的 agent 的分片★)")

SIGN = {
    "ISS-431": (
        "★★2026-11-30 09:0x main 独立复核签收 (★追加式·老字一字未删★)★★\n"
        "★**本机实跑读数 (★零抄 agent 报告★)★**: ★**① 新闸 `HW/check_onepass_boardside_universe_delta.py --selftest` "
        "rc=0 · 末行逐字 `ALL TESTS PASS` · 反向用例 15/15 通过 (★含反向⑨「SOURCES 加了 ISS-427/ISS-430 后 T4b 必须转绿」★)**\n"
        "★**② 同闸裸跑 rc=1 ⇒ T1/T5/T6/T7 ✅ · T2/T3/T4 ❌ (★红的是现状: 「板侧项全集」漏了 4 条新板侧动作 + 5 条老账 "
        "⇒ 板那一趟照 §2+§0.2③ 做会漏做 ⇒ 板 md5 变第二次★)**\n"
        "★**③ 零挂链: `grep -c` 新闸名在 `state/gate_check.py` 里 = 0 (★挂不挂是 main 的地界★)**\n"
        "★**④ 板三证签收前后一致: md5 `611b869e13518c3c023fb178f91a0075` / size `4940213` / mtime `1793920037.3621933` (★零写板★)**\n"
        "★**⑤ 三张真源表逐字未变: 网表 `6aee500e…` / 脚表 `9174309d…` / BOM `5b999399…`**\n"
        "★**⑥ 分片只动自己的: `state/fragments/hw.yaml` (08:06:24) 命中 `iss431` 15 处; pm.yaml / sw.yaml 命中 = 0 (★零跨域污染★)**\n"
        "★**⑦ 交付物 md5 main 本机实算: 真相页 `HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA.md` 60,104 B `0da04083…` · "
        "闸 `HW/check_onepass_boardside_universe_delta.py` 47,062 B `7deed00f…` · "
        "交卷页 `HANDOFF/2026-11-30_hw-lead_ISS431_板侧项全集增量差集.md` 48,249 B `e1f4f0c9…`**\n"
        "★**⑧ 交卷页 B1~B6 块齐全 (★grep 命中 30 行★)**\n"
        "★**⑨ 一件没代拍: 8 问全登记 needs_from(to=main) · 补丁落不落 / 落盘顺序 / Δ1~Δ4 修法 / 新闸挂不挂 全部留给老板**\n"
        "★**⑩ 对老板的影响**: ★**「板那一趟」的板侧项全集比 ISS-412 老账多 9 条 (4 条新动作 + 5 条老账未销) ⇒ "
        "★板侧动作清单必须一次收齐, 否则「板只改一次」破功 ⇒ ★这 9 条是「板那一趟」开工前必须并进同一份清单的前置**"
    ),
    "ISS-432": (
        "★★2026-11-30 09:0x main 独立复核签收 (★追加式·老字一字未删★)★★\n"
        "★**本机实跑读数 (★零抄 agent 报告★)★**: ★**① 新闸 `MECH/check_onepass_acceptance_teeth.py --selftest` "
        "rc=0 · 末行逐字 `ALL TESTS PASS` · ★反向用例 4/4 全部通过 (★每类都真能把它打红/打绿★)**\n"
        "★**② 同闸裸跑 rc=1 ⇒ T4/T5/T6 ✅ · T2 红 6 件 (M-03/M-04/M-05/M-05b/M-09/M-15 「stdout 判红但 rc=0」) · "
        "T3 红 12 件 (恒真断言 / 缺命令) ★**\n"
        "★**③ 零挂链: `grep -c` 新闸名在 `state/gate_check.py` 里 = 0 (★挂不挂是 main 的地界★)**\n"
        "★**④ 板三证签收前后一致: md5 `611b869e13518c3c023fb178f91a0075` / size `4940213` / mtime `1793920037.3621933` (★零写板★)**\n"
        "★**⑤ 三张真源表逐字未变: 网表 `6aee500e…` / 脚表 `9174309d…` / BOM `5b999399…`**\n"
        "★**⑥ 分片只动自己的: `state/fragments/mech.yaml` (08:05:00) 命中 `iss432` 9 处; pm.yaml / sw.yaml 命中 = 0 (★零跨域污染★)**\n"
        "★**⑦ 交付物 md5 main 本机实算: 真相页 `MECH/BOARD_ONEPASS_ACCEPTANCE_CRITERION_TEETH.md` 55,590 B `62d699e2…` · "
        "闸 `MECH/check_onepass_acceptance_teeth.py` 39,865 B `7bf339a1…` · "
        "交卷页 `HANDOFF/2026-11-30_mech-lead_ISS432_验收判据牙齿审计.md` 42,937 B `9fbc1ab1…`**\n"
        "★**⑧ 交卷页 B1~B6 块齐全 (★grep 命中 27 行★)**\n"
        "★**⑨ 一件没代拍: 10 问全登记 needs_from(to=main) · 恒真闸走方案 A(包装闸)还是 B(加 --strict) / M-16 期望值改不改 / "
        "板框三选一 未拍 / 新闸挂不挂 未决**\n"
        "★**⑩ 对老板的影响**: ★**MECH 侧 25 件验收清单里真正有牙齿的只有 12 件 (46%) ⇒ 「验收命令 + 期望值」里 "
        "★4 件恒真 (跑绿即通过) + 1 件期望值过期 ⇒ ★板那一趟的「验收清单」目前不能当关卡用 ⇒ 必须先补牙齿再开板**"
    ),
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
        print("★板指纹变了 ⇒ 中止签收 (md5=%s size=%s mtime=%s)" % (md5, size, mtime), file=sys.stderr)
        return 2

    with open(LOG, encoding="utf-8") as f:
        log = yaml.safe_load(f)
    issues = log.get("issues", log) if isinstance(log, dict) else log
    if isinstance(issues, dict):
        issues = list(issues.values())
    have = {it.get("id") for it in issues if isinstance(it, dict)}
    before = {it.get("id"): entry_md5(it) for it in issues if isinstance(it, dict)}
    before_file = file_md5(LOG)
    print("★CAS 读入: issue_log md5=%s · %d 条" % (before_file[:12], len(issues)))

    for iid in SIGN:
        if iid not in have:
            print("★签收目标不存在: %s ⇒ 中止" % iid, file=sys.stderr)
            return 2

    signed, skipped = [], []
    for iid, note in SIGN.items():
        for it in issues:
            if not isinstance(it, dict) or it.get("id") != iid:
                continue
            if it.get("status") == "verified" and it.get("verify_date"):
                skipped.append(iid)
                break
            it["status"] = "verified"
            it["verify_by"] = "main"
            it["verify_date"] = VERIFY_DATE
            it["fix_ref"] = FIX_REF
            it["note_addendum"] = note
            signed.append(iid)
            break

    if not signed:
        print("★零写入 (幂等): 已签 %s" % skipped)
        return 0

    after = {it.get("id"): entry_md5(it) for it in issues if isinstance(it, dict)}
    drift = [i for i, h in before.items() if i not in set(signed) and after.get(i) != h]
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
    bad = [i for i in signed if st.get(i) != "verified"]
    if bad:
        shutil.copy2(BAK, LOG)
        print("★落盘自检失败 ⇒ 已回滚: %s" % bad, file=sys.stderr)
        return 4

    md5b, sizeb, mtb = board_state()
    if md5b != BOARD_MD5 or sizeb != BOARD_SIZE:
        shutil.copy2(BAK, LOG)
        print("★签收后板指纹变了 ⇒ 已回滚", file=sys.stderr)
        return 4

    print("✅ 签收 %d 条 (status=verified): %s (跳过已签: %s)" % (len(signed), signed, skipped))
    print("✅ CAS 逐条对拍: 其余 %d 条逐字不变 ✔ · 备份 %s" % (len(before) - len(signed), os.path.basename(BAK)))
    print("✅ 板三证签收前后一致: md5=%s size=%d mtime=%s" % (md5b, sizeb, mtb))
    return 0


if __name__ == "__main__":
    sys.exit(main())
