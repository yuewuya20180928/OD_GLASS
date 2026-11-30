#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
    "★_apply_20261130_0750_cron775d_sign_iss428.py★
================================================================================
★main (ARS45 项目总工) · cron job 775d9893 (继续执行后继计划) · 2026-11-30 07:5x
★【签收 ISS-428 (sw-lead · C4 45 行表死因源去硬编码 + 45 行终稿桶值)★】

★★【★★ 签收依据 (★本机实跑, 零抄任何 agent 报告★)★★】★★
★★ ★**① 交卷页 15 件交付物 · 6 个关键件 md5 逐条对拍【全中】** ★
★★ ★**  `SW/BOARD_ONEPASS_C4_BUCKET_SOURCE_DEDUP.md`   97,552 B  md5 `6f994fe577824825968fb22be7a9b9a0`★**
★★ ★**  `SW/tools/build_c4_bucket_table.py`            38,857 B  md5 `f8452c871dff44531b501f0a6dab1666`★**
★★ ★**  `SW/tools/check_sw_unc45_unjudgeable_closure.py`35,705 B  md5 `d4c09ac57a26b516e86f6166e9c3dbcd`★**
★★ ★**  `logs/iss428/c4_bucket_table_45.md`             12,904 B  md5 `c3bf03188afb645e775c6411ef744386`★**
★★ ★**  `logs/iss428/c4_bucket_table_45.json`           81,766 B  md5 `e44a1db4c3cc1bd656353db604a89470`★**
★★ ★**  `logs/iss428/c4_deadcause_before_after.md`      10,820 B  md5 `4a0149bfc7f77346f52fca59f22fe762`★**
★★ ★**⇒ 全部与交卷页 B1-2 表里登记的值【逐字一致】(★main 本机 md5sum 实算, 不是抄页★)★** ★
★★ ★**② 新闸 `SW/tools/check_sw_unc45_unjudgeable_closure.py` 裸跑 rc=0** ⇒ ★**T1~T6 全 ✅** ★
★★ ★**③ 老闸 `SW/tools/check_sw_unc45_fw_usage.py` 裸跑 rc=0** ⇒ ★**T1~T6 全 ✅** (★T1 表 45 行覆盖度绿·
★★ ★**  T3 阳性对照 BAT_DET V1/V2/V3 = 183/183/183 命中 ⇒ 扫法有效·T6 板三证逐字未变★) ★
★★ ★**④ 生成器 `SW/tools/build_c4_bucket_table.py --selftest` rc=0** ⇒ 末行逐字 `ALL TESTS PASS` ★
★★ ★**  (★反向用例 8 条全真红: 抽 BAT_DET 落表行⇒端点探针读出·抹 PWR_GOOD 裁决⇒未裁决探针读出·
★★ ★**  q3 标已答⇒已答探针读出·抽 KEY_CAM⇒落表完整性自检红·ISS-424 机器块少一行⇒覆盖度红·
★★ ★**  legacy PENDING 扩到 6 条⇒后侧死因数纹丝不动·删板面 D_LED_G 坐标⇒未锁探针读出·
★★ ★**  追加块与逐条表桶值打架⇒冲突被检出★)★** ★
★★ ★**⑤ ★★main 自己从机器产物现算的数 (★不用交卷页的数★)★★**: ★**`logs/iss428/c4_bucket_table_45.json`
★★ ★**  `table` 45 行 ⇒ `bucket_c4` 分布 = ★**可布 17 / 不可布 24 / 不可判 4**★ ★
★★ ★**  ⇒ ⇒ 「还有几条真死因」= ★**4 条**★ (★不是硬编码口径的 5 条★) ★
★★ ★**⑥ ★★交卷页 B0 的核心结论本机可复算**: ★**死因源 = 4 个只读查询面 (已落表网表行 / 已落表 BOM 行 /
★★ ★**  板面已锁坐标 / need 键答没答 + 已签收真相页) ⇒ 零写死字典** ⇒ ★**`logs/iss322/scripts/build_table45.py`
★★ ★**  一个字未改 (★只被 `ast` 只读解析出 legacy PENDING 5 键做基线对比★)** ★
★★ ★**⑦ 分片 `state/fragments/sw.yaml` 命中 ISS-428 共 6 处** (★真相页·生成器·机器产物·闸 diff·交卷 5 问·
★★ ★**  扫描范围登记·零写板自证) ★
★★ ★**⑧ 板三证签收前后一致**: ★**md5 `611b869e13518c3c023fb178f91a0075` / size `4940213` /
★★ ★**  mtime `1793920037.3621933`** (★与 ISS-427 签收时的基线逐字相同 ⇒ 本单零写板★) ★
★★ ★**⑨ 零挂链 (★grep 命中 0★) · 零改 ISS-424 / ISS-427 两份已签收页正文 · 零外发 · 一件没代拍**
★★ ★**  (`c4_disposition` 45/45 全空 ⇒ 老板未拍的一件没代拍★)** ★
★★ ★**⑩ ★★本单怎么活下来的 (★本 job 本机实读·零抄★)★★**: ★**上一趟 (session `70fe0370`) 02:38 死于 compaction 后静默·
★★ ★**  上一趟 cont1 (session `e11fd6b3`) 04:05 死于【gateway reload】· 两者都没交卷 ★**
★★ ★**  ⇒ 04:03~04:35 之间 gateway 重启 ⇒ 被重载打断的会话恢复后把交付物陆续落盘 (★交卷页 mtime 04:33:18★)
★★ ★**  ⇒ 04:33~04:36 又有一批会话被统一 reap ⇒ ★**本单因此【交付物齐但台账停在 fixing】⇒ 本轮补签收** ★
★★【★★ 铁律 ★★】★★
★★ ★**① 零写板 / 零落表 / 零改既有闸判据 / 零改既有页面正文 / 零挂链 / 零外发 / 未代老板拍板** ★
★★ ★**② CAS 守卫两层: 写盘前【文件级 md5 对拍】+ 写回后【逐条条目 md5 对拍】(★其余条目逐字不变★)** ★
★★ ★**③ 原子写 (★先写 .tmp 再 os.replace★) · 幂等 (★已 verified ⇒ 跳过★)** ★
★★ ★**④ verify_by = main** (★修复人不能自验★) ★
★★ ★**⑤ 零写别人的分片** (★sw.yaml 本轮一字未动★) ★
"""
import hashlib
import os
import shutil
import sys
import time

import yaml

ROOT = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
LOG = os.path.join(ROOT, "state", "issue_log.yaml")
BAK = os.path.join(ROOT, "state", "issue_log.yaml.bak_20261130_0750_cron775d_sign_iss428")
BOARD = os.path.join(ROOT, "HW", "PCB", "demo_mainboard.kicad_pcb")

BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = 1793920037.3621933

VERIFY_DATE = "2026-11-30"
FIX_REF = ("main 2026-11-30 07:5x 独立复核签收 "
           "(★零写板·零落表·零改既有闸判据·零改既有页面正文·零挂链·零外发·未代老板拍板·零写别的 agent 的分片★)")

SIGN = {
    "ISS-428": (
        "★★2026-11-30 07:5x main 独立复核签收 (★追加式·老字一字未删★)★★\n"
        "★**本机实跑读数 (★零抄 agent 报告★)★**: ★**① 交卷页 15 件交付物 · 6 个关键件 md5 逐条对拍全中"
        "(真相页 97,552 B `6f994fe5…` · 生成器 38,857 B `f8452c87…` · 更新后的闸 35,705 B `d4c09ac5…` · "
        "45 行 md 12,904 B `c3bf0318…` · 45 行 json 81,766 B `e44a1db4…` · 死因前后对比 10,820 B `4a0149bf…`)★**\n"
        "★**② 新闸 `SW/tools/check_sw_unc45_unjudgeable_closure.py` 裸跑 rc=0 ⇒ T1~T6 全 ✅ (★T5 阳性对照 BAT_DET 命中 163 行⇒扫法有效·T6 板三证+网表/脚表/BOM+ISS-424 页 md5 逐字未变★)**\n"
        "★**③ 老闸 `SW/tools/check_sw_unc45_fw_usage.py` 裸跑 rc=0 ⇒ T1~T6 全 ✅ (★T1 表 45 行==实测 unc 45 条·T3 阳性对照 183/183/183·T6 板 md5 611b869e… 未变★)**\n"
        "★**④ 生成器 `SW/tools/build_c4_bucket_table.py --selftest` rc=0 · 末行逐字 `ALL TESTS PASS` (★反向 8 条全真红★)**\n"
        "★**⑤ ★★main 自己从机器产物现算**: ★**`logs/iss428/c4_bucket_table_45.json` 的 `table` 45 行 ⇒ `bucket_c4` 分布 = "
        "★**可布 17 / 不可布 24 / 不可判 4**★ ⇒ ⇒ 「还有几条真死因」= ★**4 条**★ (★不是 legacy 硬编码口径的 5 条★)**\n"
        "★**⑥ 死因源已去硬编码**: ★**改成 4 个只读查询面 (已落表网表行 / 已落表 BOM 行 / 板面已锁坐标 / need 键答没答 + 已签收真相页) "
        "⇒ `logs/iss322/scripts/build_table45.py` 一个字未改 (★只被 `ast` 只读解析出 legacy 5 键做基线★)**\n"
        "★**⑦ 分片 `state/fragments/sw.yaml` 命中 6 处 · 交卷页 33,919 B (04:33:18) · 零挂链 · 零改 ISS-424/ISS-427 已签收页正文**\n"
        "★**⑧ 板三证签收前后一致: md5 `611b869e13518c3c023fb178f91a0075` / size `4940213` / mtime `1793920037.3621933` (★零写板★)**\n"
        "★**⑨ 一件没代拍**: ★**`c4_disposition` 45/45 全空 (★老板未拍的一件没替★)**\n"
        "★**⑩ 本单为何停在 fixing**: ★**上一趟 02:38 死于 compaction 后静默 · cont1 04:05 死于 gateway reload ⇒ "
        "恢复后把交付物陆续落盘 (交卷页 04:33:18) ⇒ 但 04:33~04:36 一批会话被统一 reap ⇒ 台账没来得及签 ⇒ 本轮补签**\n"
        "★**⇒ 对老板的影响**: ★**C4 那张清单的「真死因」从 5 条收敛到 4 条 ⇒ ★**待拍板从 4 句减到 4 句里少 1 句归属变化"
        "(★4 条 = `SPI_SCLK_BOOT`/`SPI_MOSI_BOOT`/`SPI_MISO_BOOT` 等老板拍 Q3 + `KEY_CAM` 等产品拍 CAM 键做不做·其中 3 条旧登记已过期★)**"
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
