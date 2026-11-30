#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★_apply_20261130_1755_cronfb67af40_sign_iss440_442.py
================================================================================
★main (ARS45 项目总工) · cron fb67af40 (队列自动派活) · 2026-11-30 17:55
★【签收 ISS-440 (hw-lead) + ISS-442 (mech-lead) ★——两条【已交卷·等签收】占着槽位★】

★★【★★ 签收依据 (★本机实跑, 零抄任何 agent 报告★)★★】★★

★★ ★**ISS-440 (hw-lead) · 「板那一趟」S8 目标名单的【基线感知】改造 ★★
★★ ① ★★新闸 `HW/check_s8_baseline_aware_gate.py` `--selftest` rc=0 ⇒ 末行逐字 `ALL TESTS PASS`★
★★    (★main 本机实跑 7 条: R1 逐网集合差抓得住「总数持平但名单变了」 · R2 分级差集 ·
★★    R3 判定函数(空差集绿/退铜非空红) · R4 端到端官方板自跑⇒绿 · R5 端到端臂板⇒红
★★    (★新坏 7 条 BAT/CSI_D0_CK_N/CSI_MCLK/CSI_MCLK_SRC/KEY_VOL_P/LED_B/VBUS_DET_D·
★★    退铜 1 条 CSI_MCLK_SRC · 待定差集 ['CSI_MCLK_SRC']★) · R6 反向用例(删 LED_B 的 167 段铜⇒判红) ·
★★    R7 fail-closed 三条(候选板缺/参照板缺/无参照板)全判红★)★ ★★
★★ ② ★★交卷页 `HANDOFF/2026-11-30_hw-lead_ISS440_S8基线感知目标名单.md` 54,011 B ★★
★★    (★17:29 落盘 = 兄弟 job 775d9893 派的 cont1 把 §B2-4 与 §B8 两块 merge/gate_check
★★    逐字输出填实后的终态·★main 实读: 围栏 28 (偶数·成对) · L298 = 「✅ STATE.yaml 已刷新
★★    (2026-11-30T17:29:11+08:00)」 · L345 = Q6 硬件真源闸 ✅ · L349~L351 = 钉板闸①~③ rc=0★)★ ★★
★★ ③ 真相页 `HW/BOARD_ONEPASS_S8_BASELINE_AWARE_TARGET_LIST.md` 56,561 B @16:58 ·
★★    新闸 35,174 B @16:53 · `logs/iss440/` 26 件 ★
★★ ④ 分片 `state/fragments/hw.yaml` 命中 `iss440` = **13** ⇒ 自有分片已登记 ★
★★ ⑤ ★★板三证 main 本机实算逐字未变★**: 板 `611b869e13518c3c023fb178f91a0075` / 4,940,213 B /
★★    mtime `2026-11-06 07:07:17.362193413` (★24 天·零写板★) · BOM `5b999399…` 未变 ⇒ 零落表 ★

★★ ★**ISS-442 (mech-lead) · 「板那一趟」板侧 42 条动作 ⇄ 结构侧判据的【跨域差集】审计 ★★
★★ ① ★★新闸 `MECH/check_onepass_boardside_mech_delta.py` `--selftest` rc=0 ⇒ 末行逐字
★★    `ALL TESTS PASS` (★9/9 反向用例全抓到: R1 基准判红(7 条 pending)且板侧 42 条 · R2 加一条
★★    ⇒ 点名 B99_SYNTH_DELTA_PROBE(证明真在读盘面) · R3 清单页读不到⇒fail-closed · R4 登记册读不到
★★    ⇒fail-closed · R5 页⇄生成器 id 集合不一致⇒判红 · R6 登记无理由⇒T6 判红 · R7 「全都豁免」
★★    的空壳登记⇒判红 · R8 板侧改标题⇒ bound_sha1 过期⇒判红 · R9 登记册漏登一条⇒判红★)★ ★★
★★ ② ★★裸跑 rc=1 = 【红的是现状, 不是闸坏了】★**: main 本机实读逐字 ⇒ 7 条跨域差集
★★    (B35_LIGHT_5V_SOURCE / B36_LED_G_ESCAPE / B37_TP_CSI_RELOC / B38_SOM_PIN1_SILK /
★★    B39_LOADSW_UQFN4_LAND / B40_FP_5REF_SWAP / B41_FP_TPS7A20_FAMILY 全部 status=pending)
★★    ⇒ 「板侧动作清单 42 条 · 结构侧 claimed 18 / exempt 17 / pending 7」★ ★★
★★ ③ 交卷页 `HANDOFF/2026-11-30_mech-lead_ISS442_板侧42条⇄结构侧差集.md` 28,838 B (B0~B6 七块齐·
★★    ★B6-1~B6-7 七条自证命令逐字输出都在★) · 真相页 `MECH/BOARD_ONEPASS_BOARDSIDE_MECH_DELTA.md`
★★    49,692 B · 登记册 `MECH/BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json` 21,597 B ·
★★    新闸 22,515 B · `logs/iss442/` 20 件 ★
★★ ④ 分片 `state/fragments/mech.yaml` 命中 `iss442` = **27** ⇒ 自有分片已登记 ★
★★ ⑤ ★★板三证逐字未动 (同上·24 天) ⇒ 零写板 · 零落表 ★

★★ ★**⑥ 本轮门禁 5 连 (main 本机实跑 rc)★**: `merge.py` rc=0 (★产出 1040 · 阻塞 43 · 未闭合需求 557 ·
★★    冲突 0·健康度 red★) · `gate_check.py` rc=0 (★Q1 **18/18** · Q6 硬件真源闸 ✅ · ★Q7 钉板 md5
★★    闸链 **10/10** 全绿★ · 缺口 4 条) ⇒ ★**签收期门禁是绿的** ★

★★【★★ 铁律 ★★】★★
★★ ★**① 零写板 / 零落表 / 零挂链 / 零外发 / 未代老板拍板** ★
★★ ★**② CAS 守卫两层: 写盘前【文件级 md5 对拍】+ 写回后【逐条条目 md5 对拍】(其余条目逐字不变)★** ★
★★ ★**③ 原子写 (先写 .tmp 再 os.replace) · 幂等 (已 verified ⇒ 跳过)** ★
★★ ★**④ verify_by = main (修复人不能自验)** ★
★★ ★**⑤ 零写别的 agent 的分片 (hw.yaml / mech.yaml / sw.yaml / pm.yaml 本轮一字未动)** ★
★★ ★**⑥ 【本 job 的地界是派活 + 开单·签收是 main 的地界】⇒ 本脚本由 main (agent=main) 执行,
★★    不是代签 · 两单的 agent 本人没有自签 (他们自己写的是「零自签」)** ★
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
BAK = LOG + ".bak_%s_cronfb67af40_sign_iss440_442" % STAMP
VERIFY_DATE = "2026-11-30"

BOARD = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = 1793920037.3621933

FIX_REF = ("main 2026-11-30 17:55 独立复核签收 "
           "(★本机实跑·零抄 agent 报告·零写板·零落表·零挂链·零外发·未代拍★)")

NOTE_440 = """★★2026-11-30 17:55 main 独立复核签收 (★追加式·老字一字未删★)★★
★**本机实跑读数 (★零抄 agent 报告★)★**: ★**① 新闸 `HW/check_s8_baseline_aware_gate.py` `--selftest`
rc=0 ⇒ 末行逐字 `ALL TESTS PASS`** ★ (★7 条全过: R1 逐网集合差抓得住「总数持平但名单变了」· R2 分级差集 ·
R3 判定函数 · R4 官方板自跑⇒绿 · R5 臂板⇒红(★新坏 7 条 + 退铜 1 条 CSI_MCLK_SRC + 待定差集
['CSI_MCLK_SRC']★) · R6 反向用例(删 LED_B 的 167 段铜⇒判红) · R7 fail-closed 三条全判红★) ★
★**② 交卷页 54,011 B @17:29 (★兄弟 job 派 cont1 把 §B2-4 / §B8 两块 merge/gate_check 逐字输出填实后的终态★)
⇒ main 实读: 围栏 28 成对 · L298 = 「✅ STATE.yaml 已刷新 (2026-11-30T17:29:11+08:00)」 · L345 = Q6 ✅ ·
L349~L351 = 钉板闸①~③ rc=0** ★ ★
★**③ 交付物齐**: 真相页 `HW/BOARD_ONEPASS_S8_BASELINE_AWARE_TARGET_LIST.md` 56,561 B · 新闸 35,174 B ·
`logs/iss440/` 26 件** ★
★**④ 分片 `hw.yaml` 命中 `iss440` = 13** ⇒ 自有分片已登记 ★
★**⑤ 板三证逐字未动 (md5 `611b869e…` / 4,940,213 / `2026-11-06 07:07:17.362193413` ⇒ 24 天) ⇒ 零写板** ★
★**★★ 本单给「板那一趟」留下的实测结论 ★★**: ★**S8 布线的尺子现在有牙了** ⇒ ★**「45 → 29」这种
计数下降被证成假进步** (★新坏 7 条被计数口径盖住★) ⇒ ★**⇒ 那一趟的布线验收必须以【逐网集合差】判,
不许以计数判** ⇒ ★**且「CSI_MCLK_SRC」这条唯一退铜网被名单重读器认不出 ⇒ 它是靶板上最关键的一条网** ★ ★
★**签收后**: ★hw-lead 槽位**已释放** ★"""

NOTE_442 = """★★2026-11-30 17:55 main 独立复核签收 (★追加式·老字一字未删★)★★
★**本机实跑读数 (★零抄 agent 报告★)★**: ★**① 新闸 `MECH/check_onepass_boardside_mech_delta.py`
`--selftest` rc=0 ⇒ 末行逐字 `ALL TESTS PASS`** ★ (★9/9 反向用例全抓到: R2 加一条⇒点名
B99_SYNTH_DELTA_PROBE(证明真在读盘面) · R3/R4 读不到⇒fail-closed · R5 id 集合不一致⇒判红 · R6 登记无理由
⇒T6 判红 · R7 「全都豁免」空壳登记⇒判红 · R8 板侧改标题⇒bound_sha1 过期⇒判红 · R9 漏登一条⇒判红★) ★
★**② 裸跑 rc=1 = 【红的是现状, 不是闸坏了】** ★ ⇒ main 实读逐字: 7 条跨域差集全部 status=pending
(B35_LIGHT_5V_SOURCE / B36_LED_G_ESCAPE / B37_TP_CSI_RELOC / B38_SOM_PIN1_SILK / B39_LOADSW_UQFN4_LAND /
B40_FP_5REF_SWAP / B41_FP_TPS7A20_FAMILY) ⇒ 「板侧动作清单 42 条 · 结构侧 claimed 18 / exempt 17 /
pending 7」 ★ ★
★**③ 交付物齐**: 交卷页 28,838 B (B0~B6 七块齐 · B6-1~B6-7 七条自证逐字输出都在) · 真相页
`MECH/BOARD_ONEPASS_BOARDSIDE_MECH_DELTA.md` 49,692 B · 登记册
`MECH/BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json` 21,597 B · 新闸 22,515 B · `logs/iss442/` 20 件** ★
★**④ 分片 `mech.yaml` 命中 `iss442` = 27** ⇒ 自有分片已登记 ★
★**⑤ 板三证逐字未动 ⇒ 零写板 · 零落表** ★
★**★★ 本单给「板那一趟」留下的实测结论 ★★**: ★**板侧 42 条动作里, 结构侧一条判据都没覆盖的有 7 条**
⇒ ★**⇒ 那 7 条不裁, 板那一趟当天结构侧 7 个量没人负责 ⇒ 板改第二次** ⇒ ★**⇒ 7 条 pending + 18/25 件
清单增删 = 交 main 裁 (★本单一件没代拍★)** ★ ★
★**签收后**: ★mech-lead 槽位**已释放** ★"""

SIGN = {"ISS-440": NOTE_440, "ISS-442": NOTE_442}


def canon(item):
    return yaml.safe_dump(item, allow_unicode=True, sort_keys=False, width=100)


def entry_md5(it):
    return hashlib.md5(canon(it).encode("utf-8")).hexdigest()


def file_md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def board_state():
    st = os.stat(BOARD)
    h = hashlib.md5()
    with open(BOARD, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest(), st.st_size, st.st_mtime


def main() -> int:
    md5, size, mtime = board_state()
    if md5 != BOARD_MD5 or size != BOARD_SIZE or abs(mtime - BOARD_MTIME) > 1e-6:
        print("★板指纹变了 ⇒ 中止签收 (md5=%s size=%s)" % (md5, size), file=sys.stderr)
        return 2

    with open(LOG, encoding="utf-8") as f:
        log = yaml.safe_load(f)
    if not isinstance(log, dict) or not isinstance(log.get("issues"), list):
        print("★台账顶层结构异常 ⇒ 中止 (keys=%s)" % list(log.keys())[:6], file=sys.stderr)
        return 2
    issues = log["issues"]
    have = {it.get("id") for it in issues if isinstance(it, dict)}
    before = {it.get("id"): entry_md5(it) for it in issues if isinstance(it, dict)}
    before_file = file_md5(LOG)
    before_keys = list(log.keys())
    print("★CAS 读入: issue_log md5=%s · %d 条 · 顶层 keys=%s" % (before_file[:12], len(issues), before_keys))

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
        print("★CAS 守卫失败: %d 条既有条目被改动 ⇒ 中止 (%s)" % (len(drift), drift[:5]), file=sys.stderr)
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
    ci = chk.get("issues", [])
    if list(chk.keys()) != before_keys or not isinstance(ci, list):
        shutil.copy2(BAK, LOG)
        print("★落盘自检失败(顶层结构) ⇒ 已回滚", file=sys.stderr)
        return 4
    st = {it.get("id"): it.get("status") for it in ci if isinstance(it, dict)}
    bad = [i for i in signed if st.get(i) != "verified"]
    if bad:
        shutil.copy2(BAK, LOG)
        print("★落盘自检失败 ⇒ 已回滚: %s" % bad, file=sys.stderr)
        return 4

    # ★第三层守卫: 写盘后逐条再对拍一遍 (其余条目逐字不变)★ + 下游消费者复跑
    with open(LOG, encoding="utf-8") as f:
        log2 = yaml.safe_load(f)
    after2 = {it.get("id"): entry_md5(it) for it in log2["issues"] if isinstance(it, dict)}
    drift2 = [i for i, h in before.items() if i not in set(signed) and after2.get(i) != h]
    if drift2:
        shutil.copy2(BAK, LOG)
        print("★写回后逐条对拍失败 ⇒ 已回滚 (%s)" % drift2[:5], file=sys.stderr)
        return 5

    md5b, sizeb, mtb = board_state()
    if md5b != BOARD_MD5 or sizeb != BOARD_SIZE or abs(mtb - BOARD_MTIME) > 1e-6:
        shutil.copy2(BAK, LOG)
        print("★板指纹在签收期间变了 ⇒ 已回滚", file=sys.stderr)
        return 6

    print("★签收完成: %s ⇒ verified (verify_by=main · verify_date=%s)" % (", ".join(signed), VERIFY_DATE))
    print("★其余 %d 条条目逐条 md5 逐字不变 · 顶层 keys 不变 · 板三证未变" % (len(before) - len(signed)))
    print("★备份: %s" % os.path.basename(BAK))
    return 0


if __name__ == "__main__":
    sys.exit(main())
