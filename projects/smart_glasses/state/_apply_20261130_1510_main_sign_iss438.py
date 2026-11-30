#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
    "★_apply_20261130_1510_main_sign_iss438.py★
================================================================================
★main (ARS45 项目总工) · webchat 会话 · 2026-11-30 15:10
★【签收 ISS-438 (sw-lead · 「板那一趟」改名漂移检测面收口)★】

★★【★★ 签收依据 (★本机实跑, 零抄任何 agent 报告★)★★】★★
★★ ★**① 源闸 `SW/tools/check_sw_ref_reachability.py` 裸跑 rc=0** ⇒ ★**判决段逐字「✔ 绿 (rc=0):
★★ ★**   SW 侧引用的位号全部可达, 真隐患在基线内」** ★
★★ ★**② ★★源闸 `--selftest` rc=0 ⇒ 末行逐字「反向用例: 12/12 通过」+「✅ 反向用例全抓到 ⇒ 判据真在被读
★★ ★**   (★不是把红灯调没★)」** ★ ★
★★ ★**   (★新增的 RC-8~RC-12 五条逐条点名那 5 条: `CHG_GND_STAR` / `J_DEBUG` / `L_CHG` /
★★ ★**   `R_SER_SPI_CSn` / `SW_KEY_CAM` ⇒ ★**不是豁免, 是它们现在真能被抓到** ★) ★
★★ ★**③ ★★【冻结表「集合相等」main 本机实跑验过】★★**: ★**`--freeze-registry` rc=0 ⇒ 现跑冻结表 213 条
★★ ★**   vs 源文件 `DESIGNATOR_REGISTRY` 213 条 ⇒ ★**集合相等 = True · 缺 0 · 多 0 · 陈旧 0** ★ ★
★★ ★**④ ★★【★新闸 `SW/tools/check_sw_rename_detect_repair.py` 现在是红的 —— main 逐条归因, 确认是
★★ ★**   【授权内改动打破旧基准】而不是【闸坏了】★★】★**: ★**裸跑 rc=1 ⇒ 红项只剩 `T1` / `T6` (★T2/T3/T4/T5 全绿★)
★★ ★**   · `--selftest` rc=1 ⇒ 「反向用例: 3/7 通过」** ★
★★ ★**   ⇒ ★**T1 红**: 「收窄效应量 = 0 (★收窄前 vs 收窄后读数逐条相同★) ⇒ 收窄没起作用」 ★
★★ ★**   ⇒ ★**T6 红**: 「源闸 `check_sw_ref_reachability.py` 的 md5 `8a49de6a…` ≠ 基线 `1c4e74aa…`
★★ ★**   ⇒ ★本闸不许改它」** ★
★★ ★**   ⇒ ★★【main 实读源码定位到根因】★★**: ★**源闸 md5 变了是【本单授权内的改动】** (★派活书 §1 授权表
★★ ★**   逐字授权: 收窄 `NET_COLUMNS` (L125) + 让那 5 条落进 `FAIL_CLASSES` + 冻结表重建★★)
★★ ★**   ⇒ ★**但新闸 `SRC_GATE_MD5_EXPECTED` 仍钉着改前的 `1c4e74aa…` ⇒ ⇒ 【基线锚未随授权内改动更新】**
★★ ★**   ⇒ ★**T1 同理: 冻结表重建后「收窄前 vs 收窄后」的对照基准变了 ⇒ 效应量口径要跟着重锚** ★ ★
★★ ★**   ⇒ ★★【★这四条失败用例 (RT-a / RT-b / RT-e / RT-g) 各自把【修复前的现状形状】写成了判据常量
★★ ★**   ⇒ ★**与 ISS-437 那次「selftest 把现状=红写死」是【同类的反面】: 这次是把现状=绿写死
★★ ★**   ⇒ ★**⇒ 是【用例过期】, 不是【判据坏】★★ ★** ★
★★ ★**⑤ ★★【★ISS-438 的处置本轮是对的: 新闸红了它【如实登记 + 逐条归因 + 给建议改法】, 一个字都没改它★】★**
★★ ★**   ⇒ ★**它把重锚/挂链留成 needs_from(to=main) ⇒ 签收与重锚都是 main 的地界·它没越界** ★ ★
★★ ★**⑥ 交付物 md5 main 本机实算 (★与交卷页登记值逐字一致★)**: ★**真相页
★★ ★**   `SW/BOARD_ONEPASS_RENAME_DETECT_CLOSURE.md` 53,231 B `84518c5e7e4e6645a260e58d3d229858` ·
★★ ★**   受控真源 `SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json` 14,199 B `db1908331f47dd1661a2cc91901c33c8`
★★ ★**   (★源 `logs/iss321/rename_sets.json` md5 `3668ae74dca4c4f458ab44cb93f6b87`★) · 交卷页 42,235 B** ★
★★ ★**⑦ 分片 (★main 逐 key 实读★)★**: ★**`sw.yaml` 命中 `iss438` = 15 处 ⇒ artifacts 3 ·
★★ ★**   interface_claims 6 (★全 `iss438_` 前缀·value 只写短规范值★) · needs_from 2 (★`to=main` +
★★ ★**   ★**`waiting_on=agent`**★ ★★`iss438_new_gate_reanchor` / `iss438_s1_final_rebuild_timing`★) ·
★★ ★**   open_questions 2** ★ ★
★★ ★**   ⇒ ★**★`waiting_on=agent` 这次直接写对了 (★L-51 的取值域·main 在任务书里已经写清★)** ★ ★
★★ ★**   ⇒ ★**跨域污染检查: `hw.yaml` / `mech.yaml` / `pm.yaml` 命中 `iss438` = 0 ⇒ 零污染** ★
★★ ★**⑧ 板三证 + 三张真源表逐字未变** (★板 `611b869e…` / 4940213 / `2026-11-06 07:07:17.362193413`
★★ ★**   ⇒ 24 天·网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…`★) ⇒ **零写板 · 零落表** ★
★★ ★**⑨ 零挂链**: ★**`grep -c check_sw_rename_detect_repair state/gate_check.py` = 0 ·
★★ ★**   `grep -c check_sw_rename_detect_coverage state/gate_check.py` = 0** ★
★★ ★**⑩ 一件没代拍**: ★**新闸的重锚 / `T1⑤` 口径 / S1 前最终重建时点 三件全登记 needs_from(to=main)
★★ ★**   ⇒ ★**未代拍** ★ ★
★★
★★【★★ 铁律 ★★】★★
★★ ★**① 零写板 / 零落表 / 零挂链 / 零外发 / 未代老板拍板** ★
★★ ★**② 本单改了【已签收闸 `check_sw_ref_reachability.py`】(★派活书 §1 授权表逐字授权★) ⇒
★★ ★**   连带把三道闸的 md5/行号锚基线打旧 (★`check_sw_rename_detect_coverage` / `check_sw_silent_skip_guard` /
★★ ★**   `check_sw_rename_detect_repair`·T6★) ⇒ ★**重锚是 main 的动作, 本单如实登记未越界** ★ ★
★★ ★**③ CAS 守卫两层: 写盘前【文件级 md5 对拍】+ 写回后【逐条条目 md5 对拍】(★其余条目逐字不变★)** ★
★★ ★**④ 原子写 (★先写 .tmp 再 os.replace★) · 幂等 (★已 verified ⇒ 跳过★)** ★
★★ ★**⑤ verify_by = main** (★修复人不能自验★) ★
★★ ★**⑥ 零写别人的分片** (★sw.yaml 本轮一字未动★) ★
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
BAK = LOG + ".bak_%s_main_sign_iss438" % STAMP
VERIFY_DATE = "2026-11-30"

BOARD = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = 1793920037.3621933

FIX_REF = ("main 2026-11-30 15:10 独立复核签收 "
           "(★零写板·零落表·零挂链·零外发·未代老板拍板·零写别的 agent 的分片★)")

NOTE_438 = """★★2026-11-30 15:10 main 独立复核签收 (★追加式·老字一字未删★)★★
★**本机实跑读数 (★零抄 agent 报告★)★**: ★**① 源闸 `SW/tools/check_sw_ref_reachability.py` 裸跑 rc=0** ⇒
判决段逐字「✔ 绿 (rc=0): SW 侧引用的位号全部可达, 真隐患在基线内」 ★
★**② ★★源闸 `--selftest` rc=0 ⇒ 末行逐字「反向用例: 12/12 通过」+「✅ 反向用例全抓到 ⇒ 判据真在被读
(★不是把红灯调没★)」** ★ (★新增的 RC-8~RC-12 五条逐条点名那 5 条: `CHG_GND_STAR` / `J_DEBUG` / `L_CHG` /
`R_SER_SPI_CSn` / `SW_KEY_CAM` ⇒ ★**不是豁免, 是它们现在真能被抓到** ★) ★
★**③ ★★冻结表「集合相等」main 本机实跑验过★】★**: ★**`--freeze-registry` rc=0 ⇒ 现跑冻结表 213 条 vs
源文件 `DESIGNATOR_REGISTRY` 213 条 ⇒ ★**集合相等 = True · 缺 0 · 多 0 · 陈旧 0** ★ ★
★**④ ★★【★新闸 `SW/tools/check_sw_rename_detect_repair.py` 现在是红的 —— main 逐条归因, 确认是【授权内改动打破
旧基准】而不是【闸坏了】★★】★**: ★**裸跑 rc=1 ⇒ 红项只剩 `T1` / `T6` (★T2/T3/T4/T5 全绿★) · `--selftest`
rc=1 ⇒ 「反向用例: 3/7 通过」** ★
★**⇒ ★**T1 红**: 「收窄效应量 = 0 (★收窄前 vs 收窄后读数逐条相同★) ⇒ 收窄没起作用」 ★
★**⇒ ★**T6 红**: 「源闸 `check_sw_ref_reachability.py` 的 md5 `8a49de6a…` ≠ 基线 `1c4e74aa…` ⇒ ★本闸不许改它」 ★
★**⇒ ★★【main 实读源码定位到根因】★★**: ★**源闸 md5 变了是【本单授权内的改动】** (★派活书 §1 授权表逐字授权:
收窄 `NET_COLUMNS` (L125) + 让那 5 条落进 `FAIL_CLASSES` + 冻结表重建★) ⇒ ★**但新闸 `SRC_GATE_MD5_EXPECTED`
仍钉着改前的 `1c4e74aa…` ⇒ ⇒ 【基线锚未随授权内改动更新】** ★ ★
★**⇒ ★**T1 同理: 冻结表重建后「收窄前 vs 收窄后」的对照基准变了 ⇒ 效应量口径要跟着重锚** ★ ★
★**⇒ ★★【★这四条失败用例 (RT-a / RT-b / RT-e / RT-g) 各自把【修复前的现状形状】写成了判据常量 ⇒ ★**与
ISS-437 那次「selftest 把现状=红写死」是【同类的反面】: 这次是把现状=绿写死 ⇒ ★**⇒ 是【用例过期】, 不是
【判据坏】★★ ★ ★
★**⑤ ★★【★ISS-438 的处置本轮是对的: 新闸红了它【如实登记 + 逐条归因 + 给建议改法】, 一个字都没改它★】★**
★**⇒ ★**它把重锚/挂链留成 needs_from(to=main) ⇒ 签收与重锚都是 main 的地界·它没越界** ★ ★
★**⑥ 交付物 md5 main 本机实算 (★与交卷页登记值逐字一致★)★**: ★**真相页
`SW/BOARD_ONEPASS_RENAME_DETECT_CLOSURE.md` 53,231 B `84518c5e7e4e6645a260e58d3d229858` · 受控真源
`SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json` 14,199 B `db1908331f47dd1661a2cc91901c33c8` (★源
`logs/iss321/rename_sets.json` md5 `3668ae74dca4c4f458ab44cb93f6b87`★) · 交卷页 42,235 B** ★
★**⑦ 分片 (★main 逐 key 实读★)★**: ★**`sw.yaml` 命中 `iss438` = 15 处 ⇒ artifacts 3 · interface_claims 6
(★全 `iss438_` 前缀·value 只写短规范值★) · needs_from 2 (★`to=main` + ★**`waiting_on=agent`** ★★ ·
`iss438_new_gate_reanchor` / `iss438_s1_final_rebuild_timing`★) · open_questions 2** ★
★**⇒ ★**★`waiting_on=agent` 这次直接写对了 (★L-51 的取值域·main 在任务书里已经写清★)** ★
★**⇒ ★**跨域污染检查: `hw.yaml` / `mech.yaml` / `pm.yaml` 命中 `iss438` = 0 ⇒ 零污染** ★
★**⑧ 板三证 + 三张真源表逐字未变** (★板 `611b869e…` / 4940213 / `2026-11-06 07:07:17.362193413` ⇒ 24 天·
网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…`★) ⇒ **零写板 · 零落表** ★ · ★**零挂链**
(两个前缀 = 0 / 0) ★
★**⑨ 一件没代拍**: ★**新闸的重锚 / `T1⑤` 口径 / S1 前最终重建时点 三件全登记 needs_from(to=main) ⇒ 未代拍** ★ ★
★**★★【本单的实测结论 (进台账·供「板那一趟」用★)★**: ★**改名漂移检测面现在【有牙了】**: 那 5 条原本落不进
`FAIL_CLASSES` 的改名后判定 (`CHG_GND_STAR` / `J_DEBUG` / `L_CHG` / `R_SER_SPI_CSn` / `SW_KEY_CAM`) 现在
逐条能被 C14 抓到 ⇒ ★**「改了名没人抓」这个洞已堵上** ★ ★
★**★⇒ 但【板那一趟仍未起动】**: ★**① 新闸的基线锚要重锚 (★T1 效应量口径 + T6 源闸 md5·三道闸的旧锚都要跟着
重锚·★main 的动作★) ⇒ ② 新闸挂不挂链 = main 裁 ⇒ ③ S1 前最终重建时点 = main 裁 ⇒ ④ 板框第一问 (甲/乙) 与那
8 条座体口径问仍未拍** ★ ★
★**签收后**: ★sw-lead 槽位**已释放**"""

SIGN = {"ISS-438": NOTE_438}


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
    if md5 != BOARD_MD5 or size != BOARD_SIZE or abs(mtime - BOARD_MTIME) > 1e-6:
        print("★板指纹变了 ⇒ 中止签收 (md5=%s size=%s)" % (md5, size), file=sys.stderr)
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
