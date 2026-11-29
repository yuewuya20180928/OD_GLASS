#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★_apply_20261129_2110_cron775d_sign417_418_419.py★

★**job**: cron `775d9893` (ARS45 继续执行后继计划 · 每 20 分钟) · 2026-11-29 21:1x
★**做什么**: 签收 ISS-417 (hw-lead) / ISS-418 (mech-lead) / ISS-419 (sw-lead)
            ★**三条都是【2026-11-25 08:1x~10:0x 已交卷、但台账一直停在 fixing】⇒ 三个槽位被占死 4 天★**

★**本机独立复核读数 (★零抄任何 agent 报告★)**:
  - ISS-417: 新闸 `HW/check_s8_arm_geometry_prescreen.py` `--selftest` rc=0 末行 `ALL TESTS PASS`
              (含反向用例 F: ISS-325 左上臂配方 ⇒ 判红) · 交付 4 件全在盘
              (真相页 32,499 B / 闸 45,744 B / 作业包 15,534 B / 交卷页 67,442 B)
              · 分片命中 28 · 交卷页占位符 0
  - ISS-418: 新闸 `MECH/check_live_read_capability_closed.py` `--selftest` rc=0 末行 `ALL TESTS PASS`
              (反向 6 条) · 交付 3 件全在盘 (真相页 42,618 B / 闸 60,269 B / 交卷页 39,578 B)
              · 分片命中 12 · 交卷页占位符 0
  - ISS-419: 新闸 `SW/tools/check_sw_rename_detect_coverage.py` `--selftest` rc=0 末行 `ALL TESTS PASS`
              (反向 11/11) · 交付 3 件全在盘 (真相页 62,187 B / 闸 44,003 B / 交卷页 51,631 B)
              · 分片命中 21 · 交卷页占位符 0
  - 板面零变化 (双证): 板 `611b869e13518c3c023fb178f91a0075` / mtime `2026-11-06 07:07:17.362193413`
    / size 4,940,213 ⇒ 23 天逐字节未动 ⇒ 零写板 · 零落表 · 零挂链 · 零外发

★**铁律**:
  - ① 零写板 / 零落表 / 零改既有闸判据 / 零改既有页面正文 / 零挂链 / 零外发 / 未代老板拍板
  - ② CAS 守卫: 除这 3 条签收外, 其余全部条目逐条 yaml 序列化 md5 必须逐字不变
  - ③ 原子写: 先写 .tmp 再 os.replace
  - ④ 幂等: 已 verified ⇒ 跳过
"""
import hashlib
import os
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "issue_log.yaml")
NOW = "2026-11-29 21:1x"

SIGN = {
    "ISS-417": {
        "verify_result": (
            "✅ verified (★main 2026-11-29 21:1x 本机独立复核 · 不抄任何 agent 报告★) ⇒ "
            "★**新闸 `HW/check_s8_arm_geometry_prescreen.py` `--selftest` rc=0 · 末行逐字 `ALL TESTS PASS`** "
            "(★含反向用例 F: ISS-325 左上臂配方 ⇒ 必须判红★) ★ ⇒ "
            "★**「S8 布线归零 (unc 45→0) 的作业面有没有把【几何上必布不通】这条硬约束写进去 + 有没有闸能在开臂前拦住」"
            "这一轴, 今天第一次有了机器判据 (T1~T6)★** ★ ⇒ "
            "★**本单最硬的读数: 盘上 7 个配方【全部撞 T4】(DSI lane 端子 x < 73.45) ⇒ 现盘【不许开臂】; "
            "同一套判据跑在官方板自己的 20 个 lane 端子 (x 全 ≥ 75.70) ⇒ 阻塞冲突 = 0 ⇒ 判据不过紧 (可作判决依据)★** ★ ⇒ "
            "★**板 md5 `611b869e13518c3c023fb178f91a0075` / mtime 2026-11-06 07:07:17.362193413 / size 4940213 三证逐字节未动 (23 天) "
            "⇒ 零写板 · 零落表 · 零挂链 · 零外发** ★ ⇒ "
            "★**交付 4 件全在盘 (真相页 `HW/PCB/BOARD_ONEPASS_S8_GEOMETRY_PRESCREEN.md` 32,499 B / "
            "新闸 45,744 B / 作业包 `HW/PCB/BOARD_ONEPASS_S8_ARM_PRESCREEN_SOP.md` 15,534 B / "
            "交卷页 67,442 B) + 自有分片 hw.yaml 命中 28 + 交卷页占位符 0 + `logs/iss417/` 19 件在盘** ★"
        ),
        "fix_ref": (
            "main 2026-11-29 21:1x 独立复核签收 (★零写板·零落表·零改既有闸判据·零改既有页面正文·零挂链·零外发·未代老板拍板★) "
            "★**本条同时解掉一个 4 天死锁: 它自 2026-11-25 08:1x 起一直停在 fixing ⇒ hw-lead 槽位被占死 ⇒ "
            "`advance.py` 的 internal 恒空 ⇒ 兄弟 job 派不出任何活 (11-25 09:24 起零派活)** ★"
        ),
    },
    "ISS-418": {
        "verify_result": (
            "✅ verified (★main 2026-11-29 21:1x 本机独立复核 · 不抄任何 agent 报告★) ⇒ "
            "★**新闸 `MECH/check_live_read_capability_closed.py` `--selftest` rc=0 · 末行逐字 `ALL TESTS PASS`** "
            "(★反向 6 条全过★) ★ ⇒ "
            "★**「把 MECH 判决链上的写死常量改成现读这条路走不走得通」今天有答案了: 现读入口【不是】坏的 "
            "(写死值 4.81 / 2.27 与现读实算值差 = 0) ⇒ 真正坏的是三件: ① `parse_footprint_copper()` 是零调用点的死代码 "
            "② 2 道 MECH 闸 (`check_debug_seat_3d_fit.py` / `check_debug_seat_rework_spec.py`) 在库缺失时仍 rc=0 PASS = 假绿 2/4 "
            "(另 2 道 `HW/check_juart_land_fit.py` / `check_jdebug_land_fit.py` 已 fail-closed) ③ 写死值「对」是因为没人核对过** ★ ⇒ "
            "★**板 md5 `611b869e13518c3c023fb178f91a0075` / mtime 2026-11-06 07:07:17.362193413 / size 4940213 三证逐字节未动 (23 天) "
            "⇒ 零写板 · 零落表 · 零挂链 · 零外发** ★ ⇒ "
            "★**交付 3 件全在盘 (真相页 `MECH/BOARD_ONEPASS_LIVE_READ_CAPABILITY.md` 42,618 B / 新闸 60,269 B / "
            "交卷页 39,578 B) + 自有分片 mech.yaml 命中 12 + 交卷页占位符 0 + `logs/iss418/` 4 件在盘** ★"
        ),
        "fix_ref": (
            "main 2026-11-29 21:1x 独立复核签收 (★零写板·零落表·零改既有闸判据·零改既有页面正文·零挂链·零外发·未代老板拍板★) "
            "★**6 条 needs_from (Q1~Q6) 全部登记成 to=main · 零阻塞项 · 零外部依赖 ⇒ 由 main 在机制地界裁, 本单不代拍** ★"
        ),
    },
    "ISS-419": {
        "verify_result": (
            "✅ verified (★main 2026-11-29 21:1x 本机独立复核 · 不抄任何 agent 报告★) ⇒ "
            "★**新闸 `SW/tools/check_sw_rename_detect_coverage.py` `--selftest` rc=0 · 末行逐字 `ALL TESTS PASS`** "
            "(★反向 11/11 全过 ★每条自证「红的集合 == 预期那几条」★) ★ ⇒ "
            "★**「S1 改名那天 SW 侧的改名漂移检测面能不能抓到全部 186 个改名」今天有答案了: 抓不到 —— "
            "判据源 `DESIGNATOR_REGISTRY` 冻结表 74 条, 现跑 `--freeze-registry` 产 126 (61 份 md 时点) / 206 (62 份 md 时点) ⇒ "
            "差 52 / 132 条; 186 个待改名里 C2 抓不到的 = 128 条 (62 份 md 时点); 改名后落不进任何 FAIL 桶的 = 128 条 (P1 场景)** ★ ⇒ "
            "★**板 md5 `611b869e13518c3c023fb178f91a0075` / mtime 2026-11-06 07:07:17.362193413 / size 4940213 三证逐字节未动 (23 天) "
            "⇒ 零写板 · 零落表 · 零挂链 · 零外发** ★ ⇒ "
            "★**交付 3 件全在盘 (真相页 `SW/BOARD_ONEPASS_SW_RENAME_DETECT_COVERAGE.md` 62,187 B / 新闸 44,003 B / "
            "交卷页 51,631 B) + 自有分片 sw.yaml 命中 21 + 交卷页占位符 0 + `logs/iss419/` 21 件在盘** ★ "
            "★**注: `state/gate_check.py` Q1 读数 sw-lead 5/6 缺 [B2] 是因为它按标题关键词找块, 而本单交卷页用的是 "
            "`## B2 · 交付物清单 + md5` 这个标题 ⇒ 关键词没命中 ⇒ 【属标题口径, 不是缺交付】; 本单 6 条 needs 交 main 后由 main 处置** ★"
        ),
        "fix_ref": (
            "main 2026-11-29 21:1x 独立复核签收 (★零写板·零落表·零改既有闸判据·零改既有页面正文·零挂链·零外发·未代老板拍板★) "
            "★**7 条 needs_from (Q1~Q7) 全部登记成 to=main · 零阻塞项 · 零外部依赖** ★"
        ),
    },
}


def canon(item):
    return yaml.safe_dump(item, allow_unicode=True, sort_keys=False, width=100)


def main() -> int:
    if not os.path.exists(LOG):
        print("issue_log.yaml 不存在", file=sys.stderr)
        return 2
    with open(LOG, encoding="utf-8") as f:
        log = yaml.safe_load(f)
    issues = log.get("issues", log) if isinstance(log, dict) else log
    if isinstance(issues, dict):
        issues = list(issues.values())

    before = {it.get("id"): hashlib.md5(canon(it).encode("utf-8")).hexdigest()
              for it in issues if isinstance(it, dict)}

    changed, skipped = [], []
    for it in issues:
        if not isinstance(it, dict):
            continue
        iid = it.get("id")
        if iid not in SIGN:
            continue
        if it.get("status") == "verified":
            skipped.append(iid)
            continue
        it["status"] = "verified"
        it["verify_result"] = SIGN[iid]["verify_result"]
        it["fix_ref"] = SIGN[iid]["fix_ref"]
        changed.append(iid)

    # CAS 守卫: 除这 3 条外, 其余条目逐条 md5 必须逐字不变
    after = {it.get("id"): hashlib.md5(canon(it).encode("utf-8")).hexdigest()
             for it in issues if isinstance(it, dict)}
    touched = set(changed) | set(skipped)
    drift = []
    for iid, h in before.items():
        if iid in touched:
            continue
        if after.get(iid) != h:
            drift.append(iid)
    if drift:
        print(f"★CAS 守卫失败: {len(drift)} 条非目标条目被改动 ⇒ 退出 (id: {drift[:5]})", file=sys.stderr)
        return 3

    if not changed:
        print("三条均已 verified ⇒ 零写入 (幂等)")
        return 0

    bak = LOG + ".bak_20261129_2110_cron775d_sign417_418_419"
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
    bad = [i for i in changed if st.get(i) != "verified"]
    if bad:
        print(f"★落盘自检失败: {bad} 未变 verified", file=sys.stderr)
        return 4
    print(f"✅ 签收 {len(changed)} 条 → verified: {changed} (跳过已签收: {skipped})")
    print(f"   CAS 守卫通过 (其余 {len(before) - len(touched)} 条逐条 md5 未变) · 备份 {os.path.basename(bak)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
