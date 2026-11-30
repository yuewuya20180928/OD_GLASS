#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
    "★_apply_20261130_1230_main_sign_iss437.py★
================================================================================
★main (ARS45 项目总工) · webchat 会话 · 2026-11-30 12:30
★【签收 ISS-437 (hw-lead · 「板那一趟」板侧项全集收口)★】

★★【★★ 签收依据 (★本机实跑, 零抄任何 agent 报告★)★★】★★
★★ ★**① 五个板侧闸裸跑 main 本机实跑 ⇒ 全 rc=0** ★
★★ ★**   `HW/check_onepass_boardside_action_spec.py` rc=0 (★ISS-435 的闸★) ★
★★ ★**   `HW/check_onepass_boardside_universe_delta.py` rc=0 (★ISS-431 的闸★) ★
★★ ★**   `HW/check_onepass_patch_landing_gate.py` rc=0 (★落地闸·ISS-414 的闸★) ★
★★ ★**   `HW/check_onepass_veto_to_boardside_gap.py` rc=0 (★否决项差集闸·ISS-412 的闸★) ★
★★ ★**   `HW/check_onepass_commit_order.py` rc=0 (★「板只改一次」提交时序守卫·ISS-280 的闸★) ★**
★★ ★**② 五个闸的 `--selftest` main 本机实跑 ⇒ 全 rc=0** ★
★★ ★**   前四个末行逐字 `ALL TESTS PASS` · ★**第五个 (`commit_order`) 收尾措辞是
★★ ★**   「通道反向用例全抓到 ⇒ 判据真在被读 (★不是把红灯调没★)」—— ★**那是该闸本来的收尾风格
★★ ★**   (★它从来就不打 `ALL TESTS PASS`★) ⇒ rc=0 + 通道用例 10/10 + 合计 21/21 ⇒ 判据在读** ★ ★
★★ ★**③ ★★【★本单最要紧的一条: 它改了【既有闸的判据逻辑】, main 逐行验过是【修 bug】不是【调没红灯】★★】★**: ★
★★ ★**   `HW/check_onepass_veto_to_boardside_gap.py` 的 `_action_covered()`: ★**老写法
★★ ★**   `all(t in it for t in toks)` 里 `it` 是 dict ⇒ ★`t in it` 判的是【字典的键名】(id / text)
★★ ★**   ⇒ ★**探针 token 永远打不中 ⇒ 「§2 逐条表」这条登记通道形同虚设** ★ ⇒ ★**落完 9 条它照样红
★★ ★**   ⇒ ★**这不是「现状红」, 是【闸坏了】★★** ★
★★ ★**   ⇒ ★**修法**: ★**改成按【条目内容】判命中 (`it["text"]`) — ★**与
★★ ★**   `HW/check_onepass_boardside_universe_delta.py` 的 `_action_covered` 同一口径** ★
★★ ★**   ⇒ ★**判据方向一字未动 (★匹配不上 ⇒ 仍红★) · 只把「拿什么去匹配」从【键名】改成【条目内容】★★** ★
★★ ★**   ⇒ ★**配了双向用例: R16 正向 (5 条老账动作的 token 落在条目内容里 ⇒ T2 转绿) +
★★ ★**   R17 反向 (删掉清单页里的 B42_Q1Q2_PADNET ⇒ T2 当场判红) ★** ★
★★ ★**   ⇒ ★**main 本机复跑 R16/R17 两条都 PASS** ⇒ ★**这是真修, 不是把红灯调没** ★ ★
★★ ★**④ ★★【ISS-437 自曝的四处偏差, main 逐条独立验过★】★★**: ★
★★ ★**① 题面写的 `SOURCES` 11 → 14 不完整 ⇒ 真值 16**: ★**main 实读覆盖度闸 selftest 输出逐字
★★ ★**   「42 条 item 的 source_iss 全在 SOURCES (16 个来源单) 里: ✔」⇒ 16 属实** ★
★★ ★**② 清单页是【生成器产物】⇒ 只改页会被钉板闸⑩打红**: ★**main 实跑
★★ ★**   `HW/check_preflight_regen_idempotent.py` rc=0 ⇒ 末段逐字「✅ rc=0: ★★页与生成器同源 · 重跑零差异
★★ ★**   · 来源全在册 · 必需项在场★★」⇒ ★**9 条确实长在生成器里 (`state/_iss277_build_preflight.py`)· 不是手改** ★ ★
★★ ★**③ 落地闸 T3 的「5 条新条目 source_iss=ISS-354」是【全局】口径 ⇒ 与 9 条真值矛盾**
★★ ★**   (★B34/B35/B36 真源 = ISS-427 · B37 = ISS-430★) ⇒ 改成按前缀各自记期望来源单
★★ ★**   (`NEW_ITEM_SOURCE_BY_PREFIX`) ⇒ ★**判据方向一字未动, 反而更严 (从「5 条同一个号」变成
★★ ★**   「9 条逐个对号」)** ★ ⇒ ★**main 实跑落地闸 selftest ⇒ 16 条用例全过 (★含 R15「清单页 §2 少
★★ ★**   B42_ 那条 ⇒ T3 判红」★) ⇒ 更严这件事有机器证据** ★ ★
★★ ★**④ 两处已签收闸的 `--selftest` 把【现状 = 红】写死进了用例**: ★**ISS-437 把现状修绿后它们必然过期
★★ ★**   ⇒ 按 L-47 修 (★只改【现状断言】与【夹具】, 判据一字未动★) ⇒ ★**main 复跑: delta 闸 selftest rc=0 +
★★ ★**   落地闸 selftest rc=0 ⇒ 两处不再是红的 selftest** ★ ★
★★ ★**⑤ ★★【main 另查: 覆盖度闸 selftest 里的 P6 判红是不是闸坏? —— 不是★】★★**: ★**main 读到
★★ ★**   它的 P6 在【反向用例】里判红 (★「落表台账链断了 / 不唯一 ⇒ 判红」+「链上 5307ecda8e91 的前驱不唯一
★★ ★**   = ['0123456789ab', '611b869e1351'] ⇒ 判红」★) ⇒ ★**那是它【故意制造坏现场】验证 fail-closed 的用例★
★★ ★**   ⇒ ★**不是闸坏·也不是现状红** ★ ★
★★ ★**⑥ 清单页 33 → 42 条**: ★**main 实读 `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` ⇒ 42 个
★★ ★**   `"B\d\d_*"` 条目 (★B34_ID_DETECT_ENC … B42_Q1Q2_PADNET★) ⇒ 与交卷页逐字一致** ★
★★ ★**⑦ 作业包 §0.2③ ⑦ → ⑫**: ★**main 实读 `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` 第 47 行逐字含
★★ ★**   ⑧ `ID_DETECT_0`/`ID_DETECT_1` 编码网络重做 / ⑨ 4 个 SoM 座加 pin-1 丝印 / ⑩ 两只必装负载开关
★★ ★**   换 UQFN-4 / ⑪ 5 个 ref 换最终 OPN 真封装 / ⑫ `Q1`/`Q2` pad->net 重排 ⇒ ★**追加到位, ①~⑦ 一字未动** ★ ★
★★ ★**⑧ 交付物 md5 main 本机实算 (★与交卷页 §B1-2 表逐字一致★)**: ★**真相页 54,559 B `0e220c15…` ·
★★ ★**   交卷页 33,545 B · 清单页 128,637 B `ee7cb44f…` · 生成器 `state/_iss277_build_preflight.py`
★★ ★**   86,326 B `cd0ed413…` · 作业包 228,790 B `c8094be7…` · 覆盖度闸 49,317 B `a385ac4c…` ·
★★ ★**   落地闸 38,369 B `a8df0ad1…` · 否决闸 48,400 B `ca418ce6…` · 增量差集闸 50,921 B `3231707e…` ·
★★ ★**   增量差集真相页 73,358 B `d657cb28…` · 自有分片 909,561 B `cd4c889d…`** ★ ★
★★ ★**⑨ 板三证签收前后一致**: ★**md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 /
★★ ★**   mtime `2026-11-06 07:07:17.362193413` (★24 天未动★) · 网表 `6aee500e…` · 脚表
★★ ★**   `9174309d…` · BOM `5b999399…` 三 md5 逐字未变 ⇒ 零落表 ⇒ 零写板** ★
★★ ★**⑩ 分片隔离**: ★**`hw.yaml` 命中 `iss437` 13 处 · `mech.yaml` / `pm.yaml` / `sw.yaml` 命中 = 0
★★ ★**   ⇒ 零跨域污染** ★
★★ ★**⑪ 零挂链**: ★**`grep -c` 两个前缀 = 0 / 0** ★
★★ ★**⑫ ★★【★闸全绿 ≠ 可开工 —— 这一格 agent 自己认了, main 认★】★★**: ★**ISS-437 交卷页 §6 逐字登记
★★ ★**   「★**还没做完的 13 条**★」⇒ ★**闸全绿只等于【清单齐】, 不等于【能开工】** ⇒ ★**结构侧未放行
★★ ★**   (★13 条待拍 / 待排期·要落责任人与时限★) ⇒ ★**「板只改一次」那一趟仍未起动** ★ ★
★★ ★**⑬ 一件没代拍**: ★**5 条问句全登记 needs_from(to=main) · 板框三选一未拍 · 13 条待拍未落责任人** ★
★★
★★【★★ 铁律 ★★】★★
★★ ★**① 零写板 / 零落表 / 零挂链 / 零外发 / 未代老板拍板** ★
★★ ★**② 本单改了既有闸的【匹配逻辑】(★veto 闸 T2★) —— ★**这不是「零改既有闸判据」, 但它是
★★ ★**   【修真 bug】(★老写法判的是 dict 键名 ⇒ 那条通道 100% 打不中★) ⇒ ★**按 L-40 (误报要修闸不修产物)
★★ ★**   + L-47 (假红修在产生点) ⇒ main 已逐行验过判据方向未动 + 双向用例 R16/R17 逐条复跑通过** ★ ★
★★ ★**③ CAS 守卫两层: 写盘前【文件级 md5 对拍】+ 写回后【逐条条目 md5 对拍】(★其余条目逐字不变★)** ★
★★ ★**④ 原子写 (★先写 .tmp 再 os.replace★) · 幂等 (★已 verified ⇒ 跳过★)** ★
★★ ★**⑤ verify_by = main** (★修复人不能自验★) ★
★★ ★**⑥ 零写别人的分片** (★hw.yaml 本轮一字未动★) ★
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
BAK = LOG + ".bak_%s_main_sign_iss437" % STAMP
VERIFY_DATE = "2026-11-30"

BOARD = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = 1793920037.3621933

FIX_REF = ("main 2026-11-30 12:30 独立复核签收 "
           "(★零写板·零落表·零挂链·零外发·未代老板拍板·零写别的 agent 的分片★)")

NOTE_437 = """★★2026-11-30 12:30 main 独立复核签收 (★追加式·老字一字未删★)★★
★**本机实跑读数 (★零抄 agent 报告★)★**: ★**五个板侧闸裸跑全 rc=0** (★`check_onepass_boardside_action_spec`
/ `check_onepass_boardside_universe_delta` / `check_onepass_patch_landing_gate` /
`check_onepass_veto_to_boardside_gap` / `check_onepass_commit_order`★) · ★**五个闸的 `--selftest` 全 rc=0**
(★前四个末行逐字 `ALL TESTS PASS`; ★**第五个 `commit_order` 收尾措辞是「通道反向用例全抓到 ⇒ 判据真在被读
(★不是把红灯调没★)」—— 那是它本来的收尾风格 (★它从来就不打 `ALL TESTS PASS`★) ⇒ rc=0 + 通道用例 10/10 +
合计 21/21**)★ ★
★**★本单最要紧的一条: 它改了【既有闸的判据逻辑】, main 逐行验过是【修 bug】不是【调没红灯】★★】★:
★**`HW/check_onepass_veto_to_boardside_gap.py` 的 `_action_covered()`: 老写法 `all(t in it for t in toks)` 里
`it` 是 dict ⇒ ★`t in it` 判的是【字典的键名】(id / text) ⇒ ★**探针 token 永远打不中 ⇒ 「§2 逐条表」这条
登记通道形同虚设** ★ ⇒ ★**落完 9 条它照样红 ⇒ 这不是「现状红」, 是【闸坏了】** ★ ⇒ ★**修法**: 改成按
【条目内容】判命中 (`it["text"]`) — ★**与 `HW/check_onepass_boardside_universe_delta.py` 的 `_action_covered`
同一口径** ★ ⇒ ★**判据方向一字未动 (★匹配不上 ⇒ 仍红★) · 只把「拿什么去匹配」从【键名】改成【条目内容】** ★
⇒ ★**配了双向用例: R16 正向 (5 条老账动作的 token 落在条目内容里 ⇒ T2 转绿) + R17 反向 (删掉清单页里的
B42_Q1Q2_PADNET ⇒ T2 当场判红) ⇒ ★**main 本机复跑 R16/R17 两条都 PASS ⇒ 这是真修, 不是把红灯调没** ★ ★
★**★ISS-437 自曝的四处偏差, main 逐条独立验过★】★: ★**① 题面写的 `SOURCES` 11 → 14 不完整 ⇒ 真值 16**
(★main 实读覆盖度闸 selftest 输出逐字「42 条 item 的 source_iss 全在 SOURCES (16 个来源单) 里: ✔」⇒ 16 属实★) ·
★**② 清单页是【生成器产物】⇒ 只改页会被钉板闸⑩打红** (★main 实跑 `HW/check_preflight_regen_idempotent.py`
rc=0 ⇒ 末段逐字「✅ rc=0: ★★页与生成器同源 · 重跑零差异 · 来源全在册 · 必需项在场★★」⇒ ★**9 条确实长在
生成器里 (`state/_iss277_build_preflight.py`)· 不是手改**★) · ★**③ 落地闸 T3 的「5 条新条目
source_iss=ISS-354」是【全局】口径 ⇒ 与 9 条真值矛盾** (★B34/B35/B36 真源 = ISS-427 · B37 = ISS-430★)
⇒ 改成按前缀各自记期望来源单 (`NEW_ITEM_SOURCE_BY_PREFIX`) ⇒ ★**判据方向一字未动, 反而更严 (从「5 条同一个号」
变成「9 条逐个对号」)** ★ ⇒ ★**main 实跑落地闸 selftest ⇒ 16 条用例全过 (★含 R15「清单页 §2 少 B42_ 那条 ⇒
T3 判红」★) ⇒ 更严这件事有机器证据** ★ · ★**④ 两处已签收闸的 `--selftest` 把【现状 = 红】写死进了用例**
(★ISS-437 把现状修绿后它们必然过期 ⇒ 按 L-47 修 (★只改【现状断言】与【夹具】, 判据一字未动★) ⇒ ★**main 复跑:
delta 闸 selftest rc=0 + 落地闸 selftest rc=0 ⇒ 两处不再是红的 selftest**★) ★
★**★main 另查: 覆盖度闸 selftest 里的 P6 判红是不是闸坏? —— 不是★】★: ★**main 读到它的 P6 在【反向用例】里
判红 (★「落表台账链断了 / 不唯一 ⇒ 判红」+「链上 5307ecda8e91 的前驱不唯一 = ['0123456789ab', '611b869e1351']
⇒ 判红」★) ⇒ ★**那是它【故意制造坏现场】验证 fail-closed 的用例 ⇒ 不是闸坏·也不是现状红** ★ ★
★**清单页 33 → 42 条**: ★**main 实读 `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` ⇒ 42 个 `"B\\d\\d_*"` 条目
(★B34_ID_DETECT_ENC … B42_Q1Q2_PADNET★) ⇒ 与交卷页逐字一致** ★
★**作业包 §0.2③ ⑦ → ⑫**: ★**main 实读 `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` 第 47 行逐字含 ⑧ `ID_DETECT_0`/
`ID_DETECT_1` 编码网络重做 / ⑨ 4 个 SoM 座加 pin-1 丝印 / ⑩ 两只必装负载开关换 UQFN-4 / ⑪ 5 个 ref 换最终 OPN
真封装 / ⑫ `Q1`/`Q2` pad->net 重排 ⇒ ★**追加到位, ①~⑦ 一字未动** ★ ★
★**交付物 md5 main 本机实算 (★与交卷页 §B1-2 表逐字一致★)**: ★**真相页 54,559 B `0e220c15…` · 交卷页 33,545 B ·
清单页 128,637 B `ee7cb44f…` · 生成器 `state/_iss277_build_preflight.py` 86,326 B `cd0ed413…` ·
作业包 228,790 B `c8094be7…` · 覆盖度闸 49,317 B `a385ac4c…` · 落地闸 38,369 B `a8df0ad1…` ·
否决闸 48,400 B `ca418ce6…` · 增量差集闸 50,921 B `3231707e…` · 增量差集真相页 73,358 B `d657cb28…` ·
自有分片 909,561 B `cd4c889d…`** ★ ★
★**板三证签收前后一致** (md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime
`2026-11-06 07:07:17.362193413` ⇒ 24 天) · 网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…`
三 md5 逐字未变 ⇒ **零落表** ⇒ **零写板** ★ · ★**分片隔离: `hw.yaml` 命中 `iss437` 13 处 ·
`mech.yaml` / `pm.yaml` / `sw.yaml` 命中 = 0 ⇒ 零跨域污染** ★ · ★**零挂链** (两个前缀 = 0 / 0) ★
★**★★【★闸全绿 ≠ 可开工 —— 这一格 agent 自己认了, main 认★】★★**: ★**ISS-437 交卷页 §6 逐字登记「★**还没做完的
13 条**★」⇒ ★**闸全绿只等于【清单齐】, 不等于【能开工】** ⇒ ★**结构侧未放行 (★13 条待拍 / 待排期·要落责任人
与时限★) ⇒ ★**「板只改一次」那一趟仍未起动** ★ ★
★**一件没代拍**: ★**5 条问句全登记 needs_from(to=main) · 板框三选一未拍 · 13 条待拍未落责任人** ★
★**签收后**: ★hw-lead 槽位**已释放**"""

SIGN = {"ISS-437": NOTE_437}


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
