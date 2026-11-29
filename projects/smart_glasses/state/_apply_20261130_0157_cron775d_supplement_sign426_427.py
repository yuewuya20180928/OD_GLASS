#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★_apply_20261130_0157_cron775d_supplement_sign426_427.py★
================================================================================
★main · cron 775d9893 · 2026-11-30 01:5x · 【签收补充块 (★追加式·不覆盖别的主 job 已写的签收记录★)】★

★**为什么有这一块**: ★**同一时刻有另一个 main job (`state/_apply_20261130_0155_main_sign_iss426_427.py`) 先把 ISS-426 / ISS-427 签收落盘**
⇒ ★**本 job 的签收脚本幂等跳过 (「跳过已签」) ⇒ 本 job 独有的复核事实没进台账** ⇒ ★**本块把那些事实【追加】到这两条的 `note_addendum` 末尾 (★不覆盖、不删改★)** ★

★**追加的内容 (★本机实跑, 零抄任何 agent 报告★)**:
  ★ ISS-426: ★**闸 `--selftest` rc=0 末行逐字 `ALL TESTS PASS` (反向 (a)~(h) 八条全真红) · 裸跑 rc=1 = 现状判决「C3 在结构侧【不成立】(无窗口)」**
    · 真相页 71,981 B / 新闸 84,484 B / 交卷页 17,945 B / `mech.yaml` 880,827 B / 零挂链★
  ★ ISS-427: ★**闸 `--selftest` rc=0 末行逐字 `ALL TESTS PASS` (反向 (a)~(f) 六条全真红) · 裸跑 rc=0 (T1~T6 全绿)** · 真相页 87,741 B /
    新闸 33,702 B / `sw.yaml` 859,054 B / 交卷页 38,440 B (md5 逐字核对一致) / 零挂链★
  ★ **★本 job 另落的一处 (追加式·老字一字未删·带自动回滚守卫)★**: ★**ISS-427 §5 建议追加块已落进 ISS-424 已签收页**
    ⇒ md5 `36ac28907c8e729ce700f5819bebf8b2` (119,999 B) → ★**`8d40e575f3802e5016eada6aa78986ff` (136,139 B)** ★
    ⇒ ★**落地前后 `SW/tools/check_sw_unc45_fw_usage.py` 都 rc=0 (T1 45 行覆盖度仍绿 · T3 阳性对照 169/169/169)** ★
    ⇒ ★**main 对 ISS-427 §B5-11 的点头 (口径自洽修正·非代拍): 以 ISS-424 §4-1 判据为准 ⇒ 4 行 (`SPI_SCLK_BOOT` `SPI_MOSI_BOOT`
    `SPI_MISO_BOOT` `KEY_CAM`) 的桶值方向「可布 → 不可判」予以采纳; ★但 4 行最终值仍是老板的 (等 `q3_storage_and_audio` 与「CAM 键做不做」拍完按条件式改回)★
    ⇒ `c4_disposition` 一律留空 = 老板未拍 ★
  ★ **板三证 (两单共用)**: md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime 2026-11-06 07:07:17.362193413 ⇒ ★**逐字节未动 (24 天)** ★

★**铁律**: ① 只许改 ISS-426 / ISS-427 两条的 `note_addendum` (★其余条目逐条 md5 必须不变 ★) ② 原子写 ③ 幂等
"""
import hashlib
import os
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "issue_log.yaml")

SUPP = {
    "ISS-426": (
        "\n\n★★★【★2026-11-30 01:5x 补充块 · cron 775d9893 (ARS45 继续执行后继计划) · 独立复核读数 + 后续派活★】★★★\n"
        "★**本机实跑读数 (★零抄任何 agent 报告★)★**: ★**新闸 `MECH/check_optionc_c3_som_shift_struct_cost.py --selftest` rc=0 · "
        "末行逐字 `ALL TESTS PASS`** (★反向 (a)~(h) 八条全真红·含零挂链自证 (g)·含「顶条带照抄 3.56 ⇒ T6 红」(h)★) · "
        "★**裸跑 rc=1** ⇒ ★**红的是现状判决本身: 「C3 在结构侧【不成立】(无窗口)」** (★机制: 承载区↔邻近器件净空 与 承载区外溢 "
        "两档同时红 ⇒ 板框/腔体是上游约束 ⇒ 结构侧无任何手段能让它转绿★) · 真相页 "
        "`MECH/BOARD_ONEPASS_OPTIONC_C3_SOM_SHIFT_STRUCT_COST.md` 71,981 B · 新闸 84,484 B · 交卷页 17,945 B · "
        "`mech.yaml` 880,827 B · 零挂链 (`grep -c` = 0) ★\n"
        "★**★后续派活 (★main 2026-11-30 01:5x 已落台账★)★**: ★**ISS-429 (owner=mech-lead · severity=high · due 2026-12-02)** —— "
        "★**C2 (加内层 8→10 铜层 / 6→8 内层) 的结构侧代价** (板厚档 → 腔体/检修口净空 → ISS-126 联动) + 关掉过期待拍项 `iss324` + "
        "核对 `SOM_AREA` 重叠 ★ ⇒ ★**理由: C1 (ISS-423) 与 C3 (本单) 都被结构侧判死 ⇒ 老板 optionC 的板形杠杆只剩 C2, 而 C2 的规格原文"
        "「层数 4→6」与板面实测 8 铜层冲突 ⇒ 代价至今没人算过** ★\n"
        "★**另立 ISS-430 (owner=hw-lead)**: ★**`SOM_AREA` 真源框 (y→56.00) 与 `TP_CSI_*` 焊盘带 (54.75..55.65) 重叠 1.25 mm "
        "(本单交卷页 B6-6 逐字登记) ⇒ 改它 = 动板 = 硬红线 ⇒ 排进「板那一趟」** ★\n"
        "★**板三证**: md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime 2026-11-06 07:07:17.362193413 ⇒ ★**逐字节未动 (24 天)** ★"
    ),
    "ISS-427": (
        "\n\n★★★【★2026-11-30 01:5x 补充块 · cron 775d9893 (ARS45 继续执行后继计划) · 独立复核读数 + 追加块落地 + 后续派活★】★★★\n"
        "★**本机实跑读数 (★零抄任何 agent 报告★)★**: ★**新闸 `SW/tools/check_sw_unc45_unjudgeable_closure.py --selftest` rc=0 · "
        "末行逐字 `ALL TESTS PASS`** (★反向 (a)~(f) 六条全真红·含「板 md5 改掉 ⇒ T6 必须红」与两条端到端变异✓★) · ★**裸跑 rc=0 · "
        "T1~T6 全绿** (★T1 = 12 行 (5+7) / 11 个唯一网名与真相页 §2/§3 一致 · T5 = 阳性对照 BAT_DET 实测命中 163 行 ⇒ 零引用结论可信★) · "
        "真相页 87,741 B / md5 `f4677395db930ca96c23e0fc8afda01f` · 新闸 33,702 B / md5 `4b41a69fa811c1c948244abf8be33994` · "
        "`sw.yaml` 859,054 B / md5 `e819f6a1c946e034306c6b79642487c7` · 交卷页 38,440 B / md5 `492284ea6843502393f5df7296031882` · "
        "零挂链 ★\n"
        "★**★★本 job 另落的一处 (★追加式·老字一字未删·带自动回滚守卫·★main 地界 = 已签收件★)★★★**: "
        "★**ISS-427 §5 建议追加块已落进 ISS-424 已签收页** (`SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md`) ⇒ "
        "md5 `36ac28907c8e729ce700f5819bebf8b2` (119,999 B) → ★**`8d40e575f3802e5016eada6aa78986ff` (136,139 B)** ★ ⇒ "
        "★**落地前后 `python3 SW/tools/check_sw_unc45_fw_usage.py` 都 rc=0** (★落地前 T1~T6 全绿 · 落地后 T1 45 行覆盖度仍绿 · "
        "T3 阳性对照 169/169/169★) ⇒ ★**没触发回滚** ★\n"
        "★**★main 对 ISS-427 §B5-11 的点头 (★口径自洽修正·★不是替老板拍板★)★**: ★**ISS-424 §4-1 判据 (「两侧任一没结论 ⇒ 不可判」) 与 "
        "§4-2 现值 (ISS-322 落桶原样复跑) 本不自洽 ⇒ 裁定以 §4-1 为准 ⇒ 4 行 (`SPI_SCLK_BOOT` `SPI_MOSI_BOOT` `SPI_MISO_BOOT` "
        "`KEY_CAM`) 的桶值方向「可布 → 不可判」予以采纳** ★ ⇒ ★**但这 4 行的最终值仍是老板的: 4 行全带条件式 ⇒ 老板拍 "
        "`q3_storage_and_audio` (Q3 启动存储档 · due 2026-10-27 已逾期) 与「CAM 键做不做」后 ⇒ sw-lead 按条件式改回并更新本闸常量** ★ ⇒ "
        "★**`c4_disposition` 一律留空 = 老板未拍** ★\n"
        "★**★后续派活 (★main 2026-11-30 01:5x 已落台账★)★**: ★**ISS-428 (owner=sw-lead · severity=high · due 2026-12-02)** —— "
        "★**死因源去硬编码** (★`logs/iss322/scripts/build_table45.py` L83~L93 的硬编码 `PENDING` 字典是「5 条不可判」继续骗人的病根 ⇒ "
        "新生成器 `SW/tools/build_c4_bucket_table.py` + 45 行终稿桶值 (4 行带条件式) + 本闸 ISS-424 页 md5 常量更新 + 追加块落地后复核★) ★\n"
        "★**板三证**: md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime 2026-11-06 07:07:17.362193413 ⇒ ★**逐字节未动 (24 天)** ★"
    ),
}

MARK = "2026-11-30 01:5x 补充块 · cron 775d9893"


def canon(item):
    return yaml.safe_dump(item, allow_unicode=True, sort_keys=False, width=100)


def main() -> int:
    with open(LOG, encoding="utf-8") as f:
        log = yaml.safe_load(f)
    issues = log.get("issues", log) if isinstance(log, dict) else log
    if isinstance(issues, dict):
        issues = list(issues.values())

    before = {it.get("id"): hashlib.md5(canon(it).encode("utf-8")).hexdigest()
              for it in issues if isinstance(it, dict)}
    touched, skipped = [], []
    for it in issues:
        if not isinstance(it, dict):
            continue
        iid = it.get("id")
        if iid not in SUPP:
            continue
        cur = it.get("note_addendum") or ""
        if MARK in cur:
            skipped.append(iid)
            continue
        it["note_addendum"] = cur.rstrip("\n") + SUPP[iid]
        touched.append(iid)

    after = {it.get("id"): hashlib.md5(canon(it).encode("utf-8")).hexdigest()
             for it in issues if isinstance(it, dict)}
    allowed = set(touched)
    drift = [i for i, h in before.items() if i not in allowed and after.get(i) != h]
    if drift:
        print(f"★CAS 守卫失败: {len(drift)} 条既有条目被改动 ⇒ 退出 (id: {drift[:5]})", file=sys.stderr)
        return 3
    if not touched:
        print(f"★零写入 (幂等) · 跳过已补: {skipped}")
        return 0

    bak = LOG + ".bak_20261130_0157_cron775d_supplement"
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
    got = {it.get("id"): (it.get("note_addendum") or "") for it in ci if isinstance(it, dict)}
    bad = [i for i in touched if MARK not in got.get(i, "")]
    if bad:
        print(f"★落盘自检失败: {bad}", file=sys.stderr)
        return 4
    print(f"✅ 补充块已追加: {touched} (跳过已补: {skipped})")
    print(f"   CAS 守卫通过 (其余 {len(before) - len(touched)} 条逐条 md5 未变) · 备份 {os.path.basename(bak)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
