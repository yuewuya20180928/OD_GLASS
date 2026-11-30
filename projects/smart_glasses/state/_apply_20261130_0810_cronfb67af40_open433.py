#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261130_0810_cronfb67af40_open433.py
===============================================================
★★【2026-11-30 08:1x · cron fb67af40 (ARS45 队列自动派活) · 新开 ISS-433 并落 fixing】★★

★★**铁律⑩-i (先落 fixing 再 spawn ⇒ 零撞车窗口)**: ★
  ★新单【直接落 `fixing`】(★不经过 `open` 窗口★) ⇒ ★`state/advance.py` 的 `in_flight` 规则
  ★继续挡住任何 job 再给 sw-lead 派活 ⇒ ★零撞车窗口 (★L-36 / L-37★)★

★★**开单依据 (★本 job 本机实读 + 本机实算, 零抄任何 agent 报告★)★★:
  ① ★`state/advance.py --json` ⇒ internal **0** / approvals **0** / decisions **40** / waiting **0** ★
     ⇒ ★**根因 = 三个槽位被占满 (hw-lead ISS-431 · mech-lead ISS-432) + sw-lead 名下 open=0 (真空)★**
  ② ★**兄弟 job `775d9893` 于 07:48 已把 ISS-431/432 各派一条 (★runId `297d0766` / `ec001bf9`★
     ★taskName `advance_iss431_cont1` / `advance_iss432_cont1`★ · runTimeoutSeconds=7200★
     ★★两会话此刻【真在飞】(★transcript mtime 07:50:52 / 07:50:46★) ⇒ ★★本 job 绝不重复派★★ ★
  ③ ★**ISS-428 于 07:50 被 main 签收 (fixing → verified) ⇒ sw-lead 名额【已释放】** ★
     ⇒ ★★sw-lead = 0 fixing / 0 open / 无运行会话 ⇒ ★★唯一可派槽位★★ ★
  ④ ★**L-37 书面地界**: ★兄弟 job `775d9893` 逐字写「★**开新单 = 兄弟 job `fb67af40` 的地界**★」
     ⇒ ★**本 job 让路不抢, 本单在此开** ★ (★兄弟 job 同一轮自己也写「本 job 不开新单」★) ★
  ⑤ ★**题面 = 本 job 本机实算出的真矛盾 (★非转述★)**: ★
     ★C4 45 行表 (★`logs/iss428/c4_bucket_table_45.json`★) 判 24 条「不可布」, 其中 22 条死因 =
     ★「几何不可布 (布局级) — P/N 顺序翻转」; ★★但用 ISS-420 官方锚点臂的实测读数交叉核对:
     ★★那 22 条里有 7 行 + `LED_G_D` 共 **8 条**在臂里【已经连通】⇒ ★★「不可布」这个桶对这 8 条
     ★★【在新几何下不成立】★★ ⇒ ★★且【C4 表 45 行里没有任何一个字段记着「这行是按哪一版几何算的」】★★ ★
     ★★⇒ 本单 = 【纯查证 + 纯分析 + 新建真相页 + 新建机器闸·零写板·零落表·零改既有闸判据·不代拍】★★ ★

★★**写回方式**: 原子写 (`.tmp` + `os.replace`) + ★**CAS 守卫两层** ★
  ★① 写盘前文件级 md5 对拍 (★有人并发写盘 ⇒ 直接 ABORT·不抢写★) ★
  ★② 写回后逐条条目 md5 对拍 ⇒ ★其余 426 条逐字未变★ ★

★★**备份**: `state/issue_log.yaml.bak_20261130_0810_cronfb67af40_open433` ★
"""

import hashlib
import os
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "issue_log.yaml")
BAK = LOG + ".bak_20261130_0810_cronfb67af40_open433"
BRIEF = os.path.join(HERE, "dispatch_briefs",
                     "ISS-433_sw_c4_45row_table_geometric_premise_staleness.md")

# ★★写盘前基线 (★本 job 08:0x 实测·★有人改过台账就 ABORT·不覆盖★)★★
EXPECTED_MD5 = "3c66db01133d2e23557f28230bc8f6ab"


def fmd5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def entry_md5(entry):
    return hashlib.md5(
        yaml.safe_dump(entry, allow_unicode=True, sort_keys=True, width=100).encode("utf-8")
    ).hexdigest()


def main():
    # ---------- ① 写盘前文件级 md5 对拍 (★并发写守卫★) ----------
    got = fmd5(LOG)
    if got != EXPECTED_MD5:
        sys.stderr.write(
            "★ABORT: issue_log.yaml md5 %s != 预期 %s (★有人并发写盘·不抢写·不覆盖★)\n"
            % (got, EXPECTED_MD5))
        return 2

    with open(LOG, encoding="utf-8") as f:
        log = yaml.safe_load(f)
    issues = log.get("issues") or []

    # ---------- ② 取号前扫已用号 (L-30) ----------
    used = set()
    for it in issues:
        iid = str(it.get("id") or "")
        if iid.startswith("ISS-"):
            used.add(int(iid[4:]))
    new_id = max(used) + 1
    while new_id in used:
        new_id += 1
    assert new_id == 433, "★取号结果与预期不符: ISS-%d" % new_id
    assert ("ISS-%d" % new_id) not in used, "★ISS-%d 已用★" % new_id
    print("★取号: ISS-%d (★max 已用 = ISS-%d·★扫已用号 %d 个★)" % (new_id, max(used), len(used)))

    # ---------- ③ 其余 426 条的逐条 md5 基线 (写回后要对拍) ----------
    before = {str(it.get("id")): entry_md5(it) for it in issues}
    n_before = len(issues)

    # ---------- ④ 读 brief 全文 (★task_brief 必须与 brief 文件逐字一致·否则守卫判旧文本★) ----------
    with open(BRIEF, encoding="utf-8") as f:
        brief_text = f.read()
    assert len(brief_text) > 3000, "★brief 文本过短·疑似读错文件★"
    print("★brief 全文: %d B" % len(brief_text.encode("utf-8")))

    note = (
        "★★**2026-11-30 08:1x cron fb67af40 (ARS45 队列自动派活) 新开并直接派出** "
        "(★铁律⑩-i: 先落 fixing 再 spawn ⇒ 零撞车窗口★)\n"
        "★★**开单依据 (本 job 本机实读 + 本机实算, 零抄报告)**★★\n"
        "① ★`state/advance.py --json` ⇒ internal **0** / approvals **0** / decisions **40** / waiting **0** ★\n"
        "   ⇒ ★**根因 = 三个槽位被占满 (hw-lead ISS-431 / mech-lead ISS-432) + sw-lead 名下 open=0 (真空)★** ★\n"
        "② ★**兄弟 job `775d9893` 于 07:48 已把 ISS-431/432 各派一条** "
        "(★runId `297d0766` / `ec001bf9` · taskName `advance_iss431_cont1` / `advance_iss432_cont1` "
        "· runTimeoutSeconds=7200 · 两会话此刻真在飞·transcript mtime 07:50:52 / 07:50:46★) "
        "⇒ ★**本 job 绝不重复派 (一个 agent 一个写会话)** ★\n"
        "③ ★**ISS-428 于 07:50 被 main 签收 (fixing → verified) ⇒ sw-lead 名额已释放** ★\n"
        "   ⇒ ★**sw-lead = 0 fixing / 0 open / 无运行会话 ⇒ 唯一可派槽位** ★\n"
        "④ ★**L-37 书面地界**: 兄弟 job `775d9893` 逐字写「★**开新单 = 兄弟 job `fb67af40` 的地界**★」\n"
        "   ⇒ ★**本 job 让路不抢, 本单在此开** (★兄弟 job 同一轮自己也写「本 job 不开新单」★) ★\n"
        "⑤ ★**题面 = 本 job 本机实算出的真矛盾 (非转述)** ★\n"
        "   ★★C4 45 行表 (`logs/iss428/c4_bucket_table_45.json`) 判 24 条「不可布」, 其中 22 条死因 =\n"
        "   ★★「几何不可布 (布局级) — P/N 顺序翻转」; ★★但用 ISS-420 官方锚点臂的实测读数交叉核对:\n"
        "   ★★那 22 条里有 7 行 + `LED_G_D` 共 **8 条**在臂里【已经连通】⇒ ★★「不可布」这个桶对这 8 条\n"
        "   ★★【在新几何下不成立】★★ ⇒ ★★且 C4 表 45 行里【没有任何一个字段记着「这行是按哪一版几何算的」】★★ ★\n"
        "   ★★⇒ 本单 = 【纯查证 + 纯分析 + 新建真相页 + 新建机器闸·零写板·零落表·零改既有闸判据·不代拍】★★ ★\n"
        "★★**本单 = 纪律 ① 的纯分析/作业包类 ⇒ 合「板只改一次」铁律 (★板侧动作全留到那一趟一次做完★)** ★\n"
        "★★**派活前守卫**: ★`python3 state/check_brief_commands.py --brief-file "
        "state/dispatch_briefs/ISS-433_sw_c4_45row_table_geometric_premise_staleness.md` ⇒ **rc=0** ★"
    )

    new_433 = {
        "id": "ISS-433",
        "title": (
            "★★[★新主线·PCB 线·SW 侧·纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表·零改既有闸判据] "
            "「板那一趟」C4 45 行表的【几何前提过期】审计 "
            "(★ISS-424 §6 Q-D「22 条『不可布』, 老板认的是哪一版几何?」至今无人答★ "
            "★★本 job 本机实算: 官方锚点臂实测有 8 条「C4 判不可布」的网在臂里【已连通】"
            "⇒ 「不可布」这个桶对这 8 条在新几何下不成立; 且 C4 表 45 行【无任何字段记几何版本】★★)★★"
        ),
        "desc": (
            "★**本单的核心问题**: ★**「C4 45 行表里那 24 条『不可布』, 它们的死因写的是【几何级 P/N 顺序翻转】"
            "⇒ ★但【几何】这一版到底还成不成立? ⇒ 老板拍板的 45 行终稿该怎么重算?」** ★\n"
            "★**为什么现在问**: ★**① ISS-424 §6 的 Q-D 逐字问「高速腿的 22 条『不可布』, 老板认的是哪一版几何?」"
            "⇒ 至今没人答 (★ISS-428 交卷页全文 grep「Q-D / 几何版本」= 0 命中★) ★**"
            "② 板那一趟没开工 (★板框第一问甲/乙未答 ⇒ 落点坐标一切前提仍挂着★) ⇒ 正是把「桶值口径」定下来的窗口 "
            "⇒ 带着一版过期的几何结论进那一趟 = 白打一块板 + md5 变第二次 ★**"
            "③ 「板只改一次」⇒ 本单【纯分析】, 板侧动作全留到那一趟一次做完 ★**"
        ),
        "task_brief": brief_text,
        "owner": "sw-lead",
        "reporter": "main",
        "raised": "2026-11-30",
        "due": "2026-12-02",
        "severity": "high",
        "status": "fixing",
        "dispatched_at": "2026-11-30",
        "source_agent": "main",
        "source_blocker": None,
        "external": False,
        "verify_by": "main",
        "need_keys": [
            "iss433_c4_geometry_version_field_spec",
            "iss433_c4_vs_arm_crosscheck_table",
            "iss433_geometry_candidate_recommendation",
            "iss433_main_patch_suggestions",
        ],
        "note": note,
    }

    issues.append(new_433)
    log["issues"] = issues

    # ---------- ⑤ 备份 + 原子写 ----------
    shutil.copy2(LOG, BAK)
    tmp = LOG + ".tmp_20261130_0810"
    with open(tmp, "w", encoding="utf-8") as f:
        yaml.safe_dump(log, f, allow_unicode=True, sort_keys=False, width=100)
    os.replace(tmp, LOG)

    # ---------- ⑥ 写回后逐条条目 md5 对拍 (★CAS 第二层★) ----------
    with open(LOG, encoding="utf-8") as f:
        log2 = yaml.safe_load(f)
    issues2 = log2.get("issues") or []
    assert len(issues2) == n_before + 1, "★条数不对: %d != %d" % (len(issues2), n_before + 1)
    after = {str(it.get("id")): entry_md5(it) for it in issues2}
    changed = [k for k, v in before.items() if after.get(k) != v]
    print("★写回后逐条 md5 对拍: 其余 %d 条中变了 %d 条 %s" % (n_before, len(changed), changed[:5]))
    if changed:
        sys.stderr.write("★ABORT: 有 %d 条老条目被改动 (CAS 失败) ⇒ 回滚\n" % len(changed))
        shutil.copy2(BAK, LOG)
        return 2

    assert "ISS-433" in after, "★新增条目缺失★"
    st = [it for it in issues2 if it.get("id") == "ISS-433"][0]
    print("★ISS-433 落盘: owner=%s status=%s due=%s severity=%s"
          % (st.get("owner"), st.get("status"), st.get("due"), st.get("severity")))
    print("★台账最终态: verified %d / open %d / fixing %d (★fixing=3 ⇒ advance.py 的 in_flight "
          "会挡住这三个 agent·★sw-lead 名额已被 ISS-433 占用·零撞车窗口★)"
          % (sum(1 for i in issues2 if i.get("status") == "verified"),
             sum(1 for i in issues2 if i.get("status") == "open"),
             sum(1 for i in issues2 if i.get("status") == "fixing")))
    print("★备份: %s" % os.path.basename(BAK))
    return 0


if __name__ == "__main__":
    sys.exit(main())
