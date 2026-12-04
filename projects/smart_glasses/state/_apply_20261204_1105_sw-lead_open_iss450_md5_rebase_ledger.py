#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261204_1105_sw-lead_open_iss450_md5_rebase_ledger.py
=====================================================================
sw-lead 2026-12-04 11:0x · 开 ISS-450 =「板那一趟」SW 侧板 md5 重锚清单漏登记
-----------------------------------------------------------------------
★**干什么**: ★**往 `state/issue_log.yaml` 追加一条 status=fixing 的 ISS-450 (owner=sw-lead · verify_by=main)**
  ⇒ ★**目的**: SW 域【板 md5 引用面清账】的清单 (ISS-372 §1) 与 §2 闸账, 在 11-23 交卷之后
    【又长出了新的 SW 侧引用面】(main 12-03/12-04 新写的几页 + 两道新闸硬钉了板 md5)
    ⇒ ★**机器实测**: `python3 SW/tools/check_sw_board_md5_rebase_readiness.py` rc=1
      · H1 红: ★**12 处**盘上命中没进 §1 清单 (SW/BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md:51/223/236/341
        + SW/BOARD_ONEPASS_C4_GEOMETRY_VERSION_MECHANISM.md:332
        + SW/BOARD_ONEPASS_RENAME_DETECT_CLOSURE.md:24/54/311/389/484
        + SW/BOARD_ONEPASS_TRUTH_PAGE_ANCHOR_DRIFT.md:35/45)
      · H4 红: ★**2 道** SW 闸硬钉板 md5 但没进 §2 账
        (SW/tools/check_c4_geometry_premise.py 类A + SW/tools/check_truth_page_anchor_drift.py 类A)
      ⇒ ★**后果**: ★**板那一趟板 md5 一改, 这 12 处 + 这 2 道闸就会漏改 ⇒ 漏改的那几处会变成
        「假现状值」/「假红闸」⇒ ★**板只改一次的前提被破坏** ★
  ⇒ ★**纪律**: ① 追加式 (★老字一字未删★) ② 原子写 (tmp + os.replace★) ③ 幂等 (★已存在就跳过★)
    ④ 写完立刻 `yaml.safe_load` 回读自证 ⑤ verify_by ≠ owner (★自己修的必须别人验★)

用法: python3 state/_apply_20261204_1105_sw-lead_open_iss450_md5_rebase_ledger.py [--dry-run]
"""
from __future__ import annotations

import os
import shutil
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, ".."))
LOG = os.path.join(PROJ, "state", "issue_log.yaml")

ISS_ID = "ISS-450"

ENTRY = {
    "id": ISS_ID,
    "title": "「板那一趟」SW 侧板 md5 重锚清单漏登记 (H1 12 处 + H4 2 道闸) ⇒ 板 md5 一改就漏改 ⇒ 假现状值/假红闸",
    "desc": (
        "SW 域【板 md5 引用面清账】清单 (SW/BOARD_ONEPASS_SW_MD5_REBASE_READINESS.md §1 MANIFEST) "
        "与 §2 闸账, 是 ISS-372 (2026-11-23) 交卷时的快照 ⇒ ★**之后 SW 侧又长出了新的板 md5 引用面**★ "
        "(main 12-03/12-04 新写的 C4 几何页 / 改名页 / 锚漂移页 + 两道新闸硬钉板 md5) "
        "⇒ ★**清单没跟上 ⇒ 机器闸直接判红**★。\n"
        "★**机器实测 (本单亲手实跑, 可一条命令复算)**: \n"
        "  python3 SW/tools/check_sw_board_md5_rebase_readiness.py  ⇒ rc=1 (7 条判据里 5 条通过)\n"
        "  · H1 红: ★**12 处**盘上命中没进 §1 清单 ⇒\n"
        "      SW/BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md:51 / :223 / :236 / :341\n"
        "      SW/BOARD_ONEPASS_C4_GEOMETRY_VERSION_MECHANISM.md:332\n"
        "      SW/BOARD_ONEPASS_RENAME_DETECT_CLOSURE.md:24 / :54 / :311 / :389 / :484\n"
        "      SW/BOARD_ONEPASS_TRUTH_PAGE_ANCHOR_DRIFT.md:35 / :45\n"
        "  · H4 红: ★**2 道** SW 闸硬钉了板 md5 但没进 §2 闸账 ⇒\n"
        "      SW/tools/check_c4_geometry_premise.py (类A·.py 内 32 位字面量)\n"
        "      SW/tools/check_truth_page_anchor_drift.py (类A·.py 内 32 位字面量)\n"
        "★**为什么是最高优先级**: ★**「板只改一次」的前提就是【所有前置一次查清】** ⇒ 清单漏了 ⇒ "
        "板那一趟改完板 md5 ⇒ 这 12 处变成【假现状值】(写着旧 md5 却不改) + 这 2 道闸变成【假红】⇒ "
        "★**板只改一次就变成板改两次**★。\n"
        "★**本单要做什么**: ① 用闸自己的扫描函数 (scan_refs / detect_pinned_gates) 现算出缺口 ⇒ "
        "② 把 12 处逐处补进 §1 MANIFEST (每处必须带【三类归属】+【处置】+ 备注, ★H2 会逐条验★) ⇒ "
        "③ 把 2 道闸补进 §2 闸账 (★H4/H5 逐条验★) ⇒ ④ 闸裸跑 rc=0 + --selftest 仍全绿 ⇒ "
        "⑤ 板面零写板自证 (md5/mtime/size 三项前后逐字节相同) ⇒ ⑥ 交 main 验。"
    ),
    "owner": "sw-lead",
    "reporter": "sw-lead",
    "source_agent": "sw-lead",
    "raised": "2026-12-04",
    "due": "2026-12-11",
    "status": "fixing",
    "severity": "high",
    "external": False,
    "verify_by": "main",
    "source_blocker": "ISS-449",
    "need_keys": [],
    "brief_file": "state/dispatch_briefs/WEEKLY_WINDOW_2026-12-04_sw-lead.md",
    "dispatched_at": "2026-12-04 11:0x",
    "dispatched_by": "sw-lead 周交付窗口 (2026-12-04) · 项目总工 moli 派",
    "fix_ref": "SW/tools/check_sw_board_md5_rebase_readiness.py (H1/H4) + SW/BOARD_ONEPASS_SW_MD5_REBASE_READINESS.md#§1-MANIFEST + logs/iss450/",
    "note": (
        "★★**开单依据 (★2026-12-04 本机亲手实跑·零抄任何 agent 报告★)★★**\n"
        "① ★**触发路径**: sw-lead 2026-12-04 周交付窗口把 SW 域闸全部裸跑一遍做体检 ⇒ "
        "`check_sw_board_md5_rebase_readiness.py` rc=1 ⇒ 读出 H1 12 处漏登记 + H4 2 道闸漏在册 ⇒ "
        "★**这道闸是 ISS-372 sw-lead 自己交的, 现在红在 sw-lead 自己名下 ⇒ 该由 sw-lead 自己修, 不推给别人**★\n"
        "② ★**这条红为什么之前没人知道**: ★**该闸零挂链** (不在 state/gate_check.py 里) ⇒ 门禁链看不到 ⇒ "
        "★**红的传播链断在【零挂链】这一层** ⇒ 这也正是 ISS-441 同款病 (真相页锚漂移没人管) 的镜像 ★\n"
        "③ ★**零写板 / 零落表 / 零改既有闸判据 / 零挂链 / 零外发 / 不代老板拍板** ⇒ "
        "★**只改 SW 域两件 (清账页的机器块 + 本闸的机器块) ⇒ 不碰板、不碰网表、不碰别人分片**★\n"
        "④ ★**verify_by=main** ⇒ ★**自己修的必须别人验** ⇒ sw-lead 不自签本条台账 ★\n"
        "⑤ ★**证据等级**: 缺口清单 = [实测] (本机实跑 rc=1 的逐条点名) · "
        "「板那一趟会漏改」的后果 = [推算] (依据: 板 md5 改后 = 引用面全部失配, 逐字可查) ★"
    ),
}


def atomic_write_yaml(path: str, data: dict) -> None:
    text = yaml.safe_dump(data, allow_unicode=True, sort_keys=True, width=100)
    d = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".iss450_", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except Exception:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def main() -> int:
    dry = "--dry-run" in sys.argv
    with open(LOG, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    issues = data.get("issues")
    if not isinstance(issues, list):
        print("FATAL: issue_log.yaml 结构异常 (issues 不是 list)")
        return 2

    existing = [i for i in issues if isinstance(i, dict) and i.get("id") == ISS_ID]
    if existing:
        print(f"IDEMPOTENT: {ISS_ID} 已存在 (status={existing[0].get('status')}) ⇒ 不重复写")
        return 0

    bak = LOG + ".bak_20261204_1105_sw-lead_open_iss450"
    if not dry:
        shutil.copy2(LOG, bak)
        print(f"备份: {bak}")

    issues.append(dict(ENTRY))
    if dry:
        print("DRY-RUN: 未落盘")
        return 0

    atomic_write_yaml(LOG, data)

    with open(LOG, encoding="utf-8") as f:
        again = yaml.safe_load(f)
    got = [i for i in again["issues"] if isinstance(i, dict) and i.get("id") == ISS_ID]
    if len(got) != 1:
        print(f"FATAL: 回读 {ISS_ID} 命中 {len(got)} 条 (期望 1)")
        return 2
    e = got[0]
    for k in ("id", "title", "owner", "status", "verify_by", "source_blocker", "due", "fix_ref"):
        if k not in e:
            print(f"FATAL: 回读缺字段 {k}")
            return 2
    if e.get("status") != "fixing" or e.get("owner") != "sw-lead" or e.get("verify_by") == e.get("owner"):
        print("FATAL: 状态/责任人/验证分离字段不对")
        return 2
    print(f"OK: {ISS_ID} 已落 status=fixing owner=sw-lead verify_by=main")
    print(f"台账条数: {len(again['issues'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
