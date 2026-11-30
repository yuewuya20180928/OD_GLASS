#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
    "★_apply_20261130_1035_main_sign_iss435.py★
================================================================================
★main (ARS45 项目总工) · webchat 会话 · 2026-11-30 10:35
★【签收 ISS-435 (hw-lead · 「板那一趟」板侧动作的可执行规格化 + 老账销账核)★】

★★【★★ 签收依据 (★本机实跑, 零抄任何 agent 报告★)★★】★★
★★ ★**① 新闸 `HW/check_onepass_boardside_action_spec.py --selftest` rc=0**
★★ ★**   ⇒ 末行逐字 `ALL TESTS PASS` · 反向用例 17/17 通过** ★
★★ ★**   (★反向⑬「一条 source_iss 改成 ISS-999 ⇒ T2 必须红并点名是哪一条」·
★★ ★**   反向⑭「板 md5 偏离基线 ⇒ T5 红」· 反向⑮「写到项目盘外 ⇒ T5 红」·
★★ ★**   反向⑯「网表 md5 偏离基线 ⇒ T5 红」· 反向⑰「规格页机器块缺失 ⇒ T1 红」★)★** ★
★★ ★**② 同闸裸跑 rc=1** ⇒ ★**T1=✔ T3=✔ T4=✔ T5=✔ / T2=❌** ★
★★ ★**   ⇒ ★**T2 红 = 【前置依赖未解】: 9 条的 source_iss (ISS-354 / ISS-427 / ISS-430)
★★ ★**   不在覆盖度闸 `HW/check_onepass_preflight_coverage.py` 的 SOURCES 里 (11 个) ⇒
★★ ★**   这 9 条落不进清单页 ⇒ 板那一趟看不见它们 ⇒ 会漏做 ⇒ 板 md5 变第二次** ★
★★ ★**   ⇒ ★**rc=1 = 【现状判决: 前置依赖未解】, 不是闸坏** (★机制: T1/T3/T4/T5 全绿·T2 单独红★) ★
★★ ★**③ ★★main 自己从机器产物现算的数 (★不用交卷页的数★)★★**: ★**真相页
★★ ★**   `HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md` 的机器块 JSON 实读 ⇒ `actions` = ★**9 条**★
★★ ★**   ⇒ 每条 16 个字段 (id / delta / origin / title / carriers / source_iss / step /
★★ ★**   step_detail / board_md5_changes / board_md5_reason / criterion_cmd /
★★ ★**   criterion_expect / preconditions / acceptance_cmd / acceptance_expect / evidence)**
★★ ★**   ⇒ 与闸 T1「9 条差集逐条 8 字段齐全 ✔」一致 (★16 字段 ⊇ 8 必填字段★) ★** ★
★★ ★**④ 交付物 md5 main 本机实算 (★与交卷页 B1-2 表逐字一致★)** ★
★★ ★**   `HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md` 77,736 B `8a909d6f1dd4bcb9c85b7ff635760851`★
★★ ★**   `HW/check_onepass_boardside_action_spec.py` 32,554 B `1e5feb9621758b1f7a93a4868eaa8e42`★
★★ ★**   `HANDOFF/2026-11-30_hw-lead_ISS435_板侧动作可执行规格化.md` 37,740 B `8e4c8af547a41d9395051cde223b05ea`★
★★ ★**   (★交卷页自列该页 md5 = 「自指 ⇒ 以收工时 md5sum 实读为准」★) ★** ★
★★ ★**⑤ 交卷页 B1~B6 六块齐全** (★grep `^## ` ⇒ B1 结论摘要 / B2 验收标准自评 / B3 证据分级 /
★★ ★**   B4 接口取值声明 / B5 未决项与卡点 / B6 自证复现命令 —— 6 块全中·无缺★) ★
★★ ★**⑥ 零挂链**: ★**`grep -c check_onepass_boardside_action_spec state/gate_check.py` = 0** ★
★★ ★**⑦ 板三证签收前后一致**: ★**md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 /
★★ ★**   mtime `2026-11-06 07:07:17.362193413` (★与 ISS-428/431/432/433 签收时的基线逐字相同★)★** ★
★★ ★**⑧ 三张真源表逐字未变**: ★**网表 `6aee500e60ba0732f83a9cf557ba90ab` · 脚表
★★ ★**   `9174309df1ec9411ac8e8d9e80ee386a` · BOM `5b9993992405904a60ac96a020b375d8` ⇒ 零落表** ★
★★ ★**⑨ 分片隔离**: ★**`hw.yaml` 命中 `iss435` 12 处 · `mech.yaml` / `pm.yaml` / `sw.yaml` 命中 = 0
★★ ★**   ⇒ 零跨域污染 (★本单只写自己的分片★) ★** ★
★★ ★**⑩ 一件没代拍**: ★**8 条问句全登记 needs_from(to=main) · 9 条 source_iss 加进 SOURCES
★★ ★**   的动作属 main 地界 · 「板那一趟」那 9 条何时补进清单页 = main 拍 · 未代拍★** ★
★★ ★**⑪ 本单的实测结论 (进台账·供「板那一趟」用★)★**: ★**ISS-431 实测的 9 条差集
★★ ★**   (4 条新板侧动作 Δ1~Δ4 + 5 条老账) 现在【全部写成 9 条 × 8 字段的可执行规格】⇒
★★ ★**   「板侧动作长什么样」这一格不再是未知数 ⇒ 但【它们能不能落进清单页】这一格仍红 ⇒
★★ ★**   卡点是覆盖度闸的 SOURCES 缺 ISS-354 / ISS-427 / ISS-430 三个来源单 (★补 SOURCES
★★ ★**   与 ISS-412 §7.1 的 P1 是同一个动作★) ⇒ ⇒ 「板只改一次」的前置【仍未满足】** ★ ★
★★【★★ 铁律 ★★】★★
★★ ★**① 零写板 / 零落表 / 零改既有闸判据 / 零改既有页面正文 / 零挂链 / 零外发 / 未代老板拍板** ★
★★ ★**② CAS 守卫两层: 写盘前【文件级 md5 对拍】+ 写回后【逐条条目 md5 对拍】(★其余条目逐字不变★)** ★
★★ ★**③ 原子写 (★先写 .tmp 再 os.replace★) · 幂等 (★已 verified ⇒ 跳过★)** ★
★★ ★**④ verify_by = main** (★修复人不能自验★) ★
★★ ★**⑤ 零写别人的分片** (★hw.yaml 本轮一字未动★) ★
"""
import hashlib
import os
import shutil
import sys
import time

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
LOG = os.path.join(HERE, "issue_log.yaml")
STAMP = time.strftime("%Y%m%d_%H%M")
BAK = LOG + ".bak_%s_main_sign_iss435" % STAMP
VERIFY_DATE = "2026-11-30"

BOARD = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = 1793920037.3621933

FIX_REF = ("main 2026-11-30 10:35 独立复核签收 "
           "(★零写板·零落表·零改既有闸判据·零改既有页面正文·零挂链·零外发·未代老板拍板·零写别的 agent 的分片★)")

NOTE_435 = """★★2026-11-30 10:35 main 独立复核签收 (★追加式·老字一字未删★)★★
★**本机实跑读数 (★零抄 agent 报告★)★**: ★**新闸 `HW/check_onepass_boardside_action_spec.py --selftest` rc=0 · 末行逐字
`ALL TESTS PASS` · 反向用例 17/17 通过** (★反向⑬「source_iss 改成 ISS-999 ⇒ T2 必须红并点名」·
反向⑭「板 md5 偏离基线 ⇒ T5 红」· 反向⑮「写到项目盘外 ⇒ T5 红」· 反向⑯「网表 md5 偏离基线 ⇒ T5 红」·
反向⑰「规格页机器块缺失 ⇒ T1 红」★) · ★**裸跑 rc=1** ⇒ **T1=✔ T3=✔ T4=✔ T5=✔ / T2=❌**
(★T2 红 = 【前置依赖未解】: 9 条的 source_iss ISS-354 / ISS-427 / ISS-430 不在覆盖度闸
`HW/check_onepass_preflight_coverage.py` 的 SOURCES (11 个) 里 ⇒ 这 9 条落不进清单页 ⇒ 板那一趟看不见它们
⇒ 会漏做 ⇒ 板 md5 变第二次★) ⇒ ★**rc=1 = 现状判决「前置依赖未解」, 不是闸坏** (★T1/T3/T4/T5 全绿·T2 单独红★) ★
★**★main 自己从机器产物现算 (★不用交卷页的数★)★**: ★**真相页 `HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md`
机器块 JSON 实读 ⇒ `actions` = 9 条 · 每条 16 个字段 (id/delta/origin/title/carriers/source_iss/step/
step_detail/board_md5_changes/board_md5_reason/criterion_cmd/criterion_expect/preconditions/
acceptance_cmd/acceptance_expect/evidence) ⇒ 与闸 T1「9 条差集逐条 8 字段齐全 ✔」一致 (16 字段 ⊇ 8 必填字段)★** ★
★**交付物 md5 main 本机实算 (★与交卷页 B1-2 逐字一致★)★**: ★**真相页 77,736 B `8a909d6f…` ·
闸 32,554 B `1e5feb96…` · 交卷页 37,740 B `8e4c8af5…` (★自指页·交卷页自己写「以收工时 md5sum 实读为准」★)★** ★
★**交卷页 B1~B6 六块齐全** · ★**零挂链** (`grep -c` = 0) · ★**板三证逐字未动**
(md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime `2026-11-06 07:07:17.362193413` ⇒ 24 天) ★
· 网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…` 三 md5 未变 ⇒ **零落表** ⇒ **零写板** ★
· ★**分片隔离: `hw.yaml` 命中 `iss435` 12 处 · `mech.yaml` / `pm.yaml` / `sw.yaml` 命中 = 0** (★零跨域污染★) ★
★**★本单的实测结论 (进台账·供「板那一趟」用★)★**: ★**ISS-431 实测的 9 条差集 (4 条新板侧动作 Δ1~Δ4 + 5 条老账)
现在【全部写成 9 条 × 8 字段的可执行规格】⇒ 「板侧动作长什么样」这一格不再是未知数 ⇒
但【它们能不能落进清单页】这一格仍红 ⇒ 卡点是覆盖度闸 SOURCES 缺 ISS-354 / ISS-427 / ISS-430
(★补 SOURCES 与 ISS-412 §7.1 的 P1 是同一个动作★) ⇒ ⇒ ★**「板只改一次」的前置【仍未满足】**★ ★
★**一件没代拍**: ★**8 条问句全登记 needs_from(to=main) · 9 条 source_iss 加进 SOURCES 的动作属 main 地界 ·
「板那一趟」那 9 条何时补进清单页 = main 拍 · 未代老板拍板★** ★
★**签收后**: ★hw-lead 槽位**已释放**"""

SIGN = {"ISS-435": NOTE_435}


def canon(item):
    return yaml.safe_dump(item, allow_unicode=True, sort_keys=False, width=100)


def entry_md5(it):
    return hashlib.md5(canon(it).encode("utf-8")).hexdigest()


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
