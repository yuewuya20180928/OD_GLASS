#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
    "_apply_20261130_0930_fb67af40_sign_iss433.py★
================================================================================
★main (ARS45 项目总工) · cron job fb67af40 (队列自动派活) · 2026-11-30 09:3x
★【签收 ISS-433 (sw-lead) —— ★这一单是本 job 自己 08:1x 派出去的★】

★★【★★ 地界说明 (★本机实读·零抄★)★★】★★
★★ ★**本 job (fb67af40) 于 2026-11-30 08:1x 派了 ISS-433 (sw-lead)**
★★ ★**⇒ 签收归本 job 地界 (★L-46「签收归派活方」★)**
★★ ★**兄弟 job 775d9893 于 09:0x 签收它自己派的 ISS-431/432 ⇒ 本 job 不碰那两条的台账★**
★★ ★**本轮 advance.py internal = 0 ⇒ 本 job 本轮【签收 + 开新单】(★L-37「开新单 = fb67af40 的地界」★)★**

★★【★★ 签收依据 (★全部 main 本机实跑, 零抄 agent 报告★)★★】★★
★★ ★**① ISS-433 新闸 `SW/tools/check_c4_geometry_premise.py --selftest` rc=0**
★★ ★**   ⇒ 末行逐字 `ALL TESTS PASS` · 反向用例 13 条 (a~j) 全过★** ★
★★ ★**② 同闸裸跑 rc=1** ⇒ ★**T2/T4/T5 ✅ · T1 ❌ (45/45 行缺 `geometry_version`) · T3 ❌ (12 行冲突)★**
★★ ★**   ⇒ rc 口径 = 「红的是现状, 不是闸坏了」★**
★★ ★**③ ★★main 本机【独立重写解析器】复算争议数 12 vs 8 —— 不复用 agent 任何代码★★**
★★ ★**   ⇒ 宽口径 (C4不可布 ∩ 臂里已连通) = 12 行/12 网名 · 窄口径 (再要求官方板零铜) = 8 行/8 网名**
★★ ★**   ⇒ 窄口径逐行 = idx3 CSI_D0_D1_P / idx13 CSI_D0_D3_N / idx22 DSI_D0_D1_P_SRC / idx24 DSI_D0_D0_P_SRC /**
★★ ★**      idx30 CSI_D0_D3_N_SRC / idx37 LED_G_D / idx38 DSI_D0_D2_N_SRC / idx39 DSI_D0_D1_N_SRC**
★★ ★**   ⇒ 与 agent 交卷页 §B2-3 的 12 条【逐条同集】· 与题面 §0-4 的「8 条」【逐条同集】⇒ 题面与交卷页【不冲突】★**
★★ ★**   ⇒ ★题面散文漏列 1 条 (`CSI_D0_D3_N_SRC`)·但题面的「7 行 P/N」计数【正确】★ ⇒ 缺陷在题面不在交卷件★**
★★ ★**④ 零挂链**: ★**`grep -c` 新闸名在 `state/gate_check.py` 里 = 0 (★挂不挂是 main 的地界★)★** ★
★★ ★**⑤ 板三证签收前后一致**: ★**md5 `611b869e13518c3c023fb178f91a0075` / size `4940213` /
★★ ★**   mtime `1793920037` (★与 ISS-428/431/432 签收时的基线逐字相同 ⇒ 零写板★)★** ★
★★ ★**⑥ 三张真源表逐字未变**: ★**网表 `6aee500e60ba0732f83a9cf557ba90ab` · 脚表
★★ ★**   `9174309df1ec9411ac8e8d9e80ee386a` · BOM `5b9993992405904a60ac96a020b375d8`★** ★
★★ ★**⑦ 分片只动自己的**: ★**`state/fragments/sw.yaml` (08:42:18) 命中 `iss433` 18 处 (artifacts 1 /
★★ ★**   interface_claims 11 / needs_from 4 / answers 2) · hw.yaml / mech.yaml / pm.yaml 命中 = 0 (★零跨域污染★)**
★★ ★**   ⇒ 且 agent 自报的「重复登记」已核销: 18 处逐条 key 各 1 条 (★artifact 只 1 条·无重复★)★** ★
★★ ★**⑧ 交卷页 B0~B6 块齐全 (★B1/B2/B3/B4/B5/B6 六块逐字命中★)** ★
★★ ★**⑨ 门禁**: ★**`state/merge.py` rc=0 · `state/gate_check.py` rc=0 · 【Q1 18/18】★★ ★
★★ ★**⑩ 交付物 md5 main 本机实算**: ★**真相页 `SW/BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md` 46,851 B
★★ ★**   `39ce5363…` · 闸 `SW/tools/check_c4_geometry_premise.py` 35,037 B `ec3405f9…` ·
★★ ★**   交卷页 `HANDOFF/2026-11-30_sw-lead_ISS433_C4几何前提过期审计.md` 35,208 B `c8222af3…`★** ★
★★ ★**⑪ 一件没代拍**: ★**「老板认哪一版几何」= 老板的事 · 板框第一问甲/乙未拍 · agent 只交
★★ ★**   【选项 + 建议默认值(G1·置信度中) + 条件式】⇒ `decision_taken_here = not_decided_here`★** ★

★★【★铁律★】★★
★ **① 零写板 / 零落表 / 零改既有闸判据 / 零改既有页面正文 / 零挂链 / 零外发 / 未代老板拍板** ★
★ **② CAS 守卫两层: 写盘前【文件级 md5 对拍】+ 写回后【逐条条目 md5 对拍】(★其余条目逐字不变★)** ★
★ **③ 原子写 (★先写 .tmp 再 os.replace★) · 幂等 (★已 verified ⇒ 跳过★)** ★
★ **④ verify_by = main** (★修复人不能自验★) ★
★ **⑤ 零写别人的分片 (★sw.yaml / hw.yaml / mech.yaml / pm.yaml 本轮一字未动★)** ★
★ **⑥ 只改 ISS-433 一条 ⇒ 其余 428 条逐字不变** ★
"""
import hashlib
import os
import shutil
import sys

import yaml

ROOT = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
LOG = os.path.join(ROOT, "state", "issue_log.yaml")
BAK = os.path.join(ROOT, "state", "issue_log.yaml.bak_20261130_0930_fb67af40_sign_iss433")
BOARD = os.path.join(ROOT, "HW", "PCB", "demo_mainboard.kicad_pcb")

BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = 1793920037.3621933

VERIFY_DATE = "2026-11-30"
FIX_REF = ("main 2026-11-30 09:3x 独立复核签收 "
           "(★零写板·零落表·零改既有闸判据·零改既有页面正文·零挂链·零外发·未代老板拍板·零写别的 agent 的分片★)")

NOTE = (
    "★★2026-11-30 09:3x main 独立复核签收 (★追加式·老字一字未删★)★★\n"
    "★**本机实跑读数 (★零抄 agent 报告★)★**: ★**① 新闸 `SW/tools/check_c4_geometry_premise.py --selftest` "
    "rc=0 · 末行逐字 `ALL TESTS PASS` · 反向用例 13 条 (a~j) 全过★**\n"
    "★**② 同闸裸跑 rc=1 ⇒ T2/T4/T5 ✅ · T1 ❌ (45/45 行缺 `geometry_version`) · T3 ❌ (12 行冲突) "
    "⇒ rc 口径 = 「红的是现状, 不是闸坏了」★**\n"
    "★**③ ★★main 本机【独立重写 pcbnew s-expr 解析器】复算争议数 12 vs 8 —— 零复用 agent 代码★**: "
    "宽口径 (C4不可布 ∩ 臂里已连通) = **12 行/12 网名** · 窄口径 (再要求官方板零铜) = **8 行/8 网名** "
    "(idx3 CSI_D0_D1_P / idx13 CSI_D0_D3_N / idx22 DSI_D0_D1_P_SRC / idx24 DSI_D0_D0_P_SRC / "
    "idx30 CSI_D0_D3_N_SRC / idx37 LED_G_D / idx38 DSI_D0_D2_N_SRC / idx39 DSI_D0_D1_N_SRC) ⇒ "
    "与交卷页 §B2-3 的 12 条【逐条同集】· 与题面 §0-4 的「8 条」【逐条同集】⇒ ★题面与交卷页【不冲突】★**\n"
    "★**③-b 题面散文漏列 1 条 (`CSI_D0_D3_N_SRC`)·但题面的「7 行 P/N」计数【正确】⇒ 缺陷在题面不在交卷件★**\n"
    "★**④ 零挂链: `grep -c` 新闸名在 `state/gate_check.py` 里 = 0 (★挂不挂是 main 的地界★)**\n"
    "★**⑤ 板三证签收前后一致: md5 `611b869e13518c3c023fb178f91a0075` / size `4940213` / mtime `1793920037` "
    "(★与 ISS-428/431/432 基线逐字相同 ⇒ 零写板★)**\n"
    "★**⑥ 三张真源表逐字未变: 网表 `6aee500e…` / 脚表 `9174309d…` / BOM `5b999399…`**\n"
    "★**⑦ 分片只动自己的: `state/fragments/sw.yaml` (08:42:18) 命中 `iss433` 18 处 (artifacts 1 / interface_claims 11 / "
    "needs_from 4 / answers 2); hw.yaml / mech.yaml / pm.yaml 命中 = 0 (★零跨域污染★) ⇒ agent 自报的「重复登记」已核销: "
    "18 处逐条 key 各 1 条 (★artifact 只 1 条·无重复★)**\n"
    "★**⑧ 交卷页 B0~B6 块齐全 (★B1/B2/B3/B4/B5/B6 六块逐字命中★)**\n"
    "★**⑨ 门禁: `state/merge.py` rc=0 · `state/gate_check.py` rc=0 · 【Q1 18/18】**\n"
    "★**⑩ 交付物 md5 main 本机实算: 真相页 `SW/BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md` 46,851 B `39ce5363…` · "
    "闸 `SW/tools/check_c4_geometry_premise.py` 35,037 B `ec3405f9…` · "
    "交卷页 `HANDOFF/2026-11-30_sw-lead_ISS433_C4几何前提过期审计.md` 35,208 B `c8222af3…`**\n"
    "★**⑪ 一件没代拍: 「老板认哪一版几何」= 老板的事 · 板框第一问甲/乙未拍 · 只交【选项 + 建议默认值(G1·置信度中) + 条件式】 "
    "⇒ `decision_taken_here = not_decided_here`**\n"
    "★**⑫ 对老板的影响**: ★**C4 那 24 条「不可布」里, 有 12 条在官方锚点臂里【已连通】⇒ 「不可布」这个桶对这 12 条"
    "【至少在新几何下不成立】⇒ 老板拍板的 45 行终稿【必须带几何版本戳】, 否则会拿着过期的几何结论进「板那一趟」** "
    "★**⇒ 交回 main 的一句话动作: 「C4 表每行加一列 `geometry_version`, 且生成器不许写死; 载体用几何指纹 sha256, "
    "不用板 md5 (★实测三块同几何的臂板板 md5 三各不相同·几何指纹完全相同⇒ 板 md5 会把同一版几何误判成三版★)」**"
)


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

    if "ISS-433" not in have:
        print("★签收目标不存在: ISS-433 ⇒ 中止", file=sys.stderr)
        return 2

    signed, skipped = [], []
    for it in issues:
        if not isinstance(it, dict) or it.get("id") != "ISS-433":
            continue
        if it.get("status") == "verified" and it.get("verify_date"):
            skipped.append("ISS-433")
            break
        it["status"] = "verified"
        it["verify_by"] = "main"
        it["verify_date"] = VERIFY_DATE
        it["fix_ref"] = FIX_REF
        it["note_addendum"] = NOTE
        signed.append("ISS-433")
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
    if st.get("ISS-433") != "verified":
        shutil.copy2(BAK, LOG)
        print("★落盘自检失败 ⇒ 已回滚", file=sys.stderr)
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
