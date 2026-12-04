#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261204_0610_main_open_iss448_cond_sandbox_arm.py
=====================================================================
main 2026-12-04 06:1x · 开 ISS-448 =「板那一趟」第 0.5 步 · ★条件模式★ 零写板沙盒验证臂
-----------------------------------------------------------------------
★**干什么**: ★**往 `state/issue_log.yaml` 追加一条 status=fixing 的 ISS-448 (owner=hw-lead · verify_by=main)**
  ⇒ ★**目的 = 零撞车窗口** (★advance.py 的 in_flight 规则会挡住任何 job 再派 hw-lead·★)
  ⇒ ★**纪律**: ① 追加式 (★老字一字未删★) ② 原子写 (tmp + os.replace★) ③ 幂等 (★已存在就跳过★)
  ④ 写完立刻 `yaml.safe_load` 回读自证 (★铁律⑩-k-4: 台账是机器读的文件·追加后必须自证★)
  ⑤ 落表内容只写「开工登记」· ★**不含任何老板决策值 (★七条暂定值绝不进台账★)**

用法: python3 state/_apply_20261204_0610_main_open_iss448_cond_sandbox_arm.py [--dry-run]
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

ISS_ID = "ISS-448"
BRIEF = "state/dispatch_briefs/BOARDTRIP_STEP05_CONDITIONAL_SANDBOX_ARM_2026-12-04.md"

NEED_KEYS = [
    "boss_boardtrip_id_detect_code_table_20261204",
    "boss_boardtrip_light5v_source_and_esd_20261204",
    "boss_boardtrip_som_pin1_silk_20261204",
    "boss_boardtrip_tp_csi_reloc_method_20261204",
    "boss_boardtrip_led_g_escape_method_20261204",
    "boss_boardtrip_opn_package_map_5refs_20261204",
    "boss_boardtrip_q1q2_padnet_target_20261204",
]

ENTRY = {
    "id": ISS_ID,
    "title": "「板那一趟」第 0.5 步 · ★条件模式★ 零写板沙盒验证臂 (板面内容 + 布局修正 + D1~D7 暂定值 + 布线 同批 ⇒ 用既有闸判 J1~J4)",
    "desc": (
        "在副本上把「板面内容 (甲组) + 布局修正 + 老板的 D1~D7」一起做掉并布线, "
        "再用既有闸 HW/check_sandbox_preflight_route_feasibility.py 判 J1~J4 "
        "(J1 = 21 条「必须布通」一条都不许未连网 / J2 = fresh DRC 违规 = 0 / "
        "J3 = 清单外零铜不退化 / J4 = 真板三证跑前跑后逐字节不变)。"
        "★**D1~D7 一律按【建议默认值·暂定值】用 (老板尚未拍板) ⇒ 全部读数带【条件性】标注 ⇒ 零代拍★**"
    ),
    "owner": "hw-lead",
    "reporter": "main",
    "source_agent": "main",
    "raised": "2026-12-04",
    "due": "2026-12-05",
    "status": "fixing",
    "severity": "high",
    "external": False,
    "verify_by": "main",
    "source_blocker": "ISS-447",
    "need_keys": list(NEED_KEYS),
    "brief_file": BRIEF,
    "dispatched_at": "2026-12-04 06:1x",
    "dispatched_by": "main webchat 会话 (★非 cron 队列·★main 的板那趟主线·★与兄弟 lane 5bd48f25 不同 lane★)",
    "fix_ref": BRIEF,
    "note": (
        "★★**开单依据 (★main 06:0x 本机实读 + 本机实算·零抄任何 agent 报告★)★★**\n"
        "① ★**老板的 7 条还没回** ⇒ `state/advance.py --json` 实读 decisions = 7 (★decision 全空·due 2026-12-05·to=boss★) "
        "⇒ ★**板那一趟不动** ★\n"
        "② ★**但「21/21 可不可达」不依赖老板回不回** ⇒ 它依赖【板面内容 + 布局 + 布线】这个组合 ⇒ "
        "★**⇒ 本臂用建议默认值当暂定值跑 ⇒ 得到条件性判决 ⇒ 老板回话时手里有依据 ⇒ 而不是干等** ★\n"
        "③ ★**本臂零写板 · 零落表 · 零代拍** ⇒ ★**跑出来的东西没有一处会变成「已决定的板」** ⇒ "
        "★**老板真值一到, 只有受影响的那几条需要重跑 (增量)** ★\n"
        "④ ★**判据载体已就位** ⇒ `HW/check_sandbox_preflight_route_feasibility.py` main 06:0x 实跑: "
        "`--selftest` rc=0 末行逐字 `ALL TESTS PASS` (★含 v44/v46/v47 三个实测坏臂板回归 3/3 判红★) + 裸跑 rc=1 (★红的是现状·不是闸坏了★) "
        "⇒ ★**⇒ 验收器不用另建, 直接用它判 J1~J4** ★\n"
        "⑤ ★**任务书**: " + BRIEF + " (★`python3 state/check_brief_commands.py --brief-file` rc=0★) · "
        "★**既有 brief `state/BOARD_TRIP_SANDBOX_ARM_BRIEF_2026-12-04.md` 逐字继续有效, 本任务书只加一条 delta = 条件模式 + 敏感度表 + 分片并发规避** ★\n"
        "⑥ ★**槽位纪律**: 先落 fixing 再 spawn ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再派 hw-lead ⇒ 零撞车窗口 ★\n"
        "⑦ ★**边界**: 零写板 · 零落表 (★三张真源表 + pm.yaml decisions 段·★) · 零改既有闸判据 · 零挂链 · 零外发 · 未代拍 · "
        "零改 C4 桶值 / 零改「必须布通」清单 / 零往遗留清单里加东西 · 不自签本台账 · 沙盒只落项目盘 tmp/ · 臂板只作读数用 (★不许出 Gerber★)"
    ),
}


def atomic_write_yaml(path: str, data: dict) -> None:
    text = yaml.safe_dump(data, allow_unicode=True, sort_keys=True, width=100)
    d = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".iss448_", suffix=".tmp")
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

    # 备份
    bak = LOG + ".bak_20261204_0610_main_open_iss448"
    if not dry:
        shutil.copy2(LOG, bak)
        print(f"备份: {bak}")

    issues.append(dict(ENTRY))
    if dry:
        print("DRY-RUN: 未落盘")
        return 0

    atomic_write_yaml(LOG, data)

    # 回读自证 (★铁律⑩-k-4★)
    with open(LOG, encoding="utf-8") as f:
        again = yaml.safe_load(f)
    got = [i for i in again["issues"] if isinstance(i, dict) and i.get("id") == ISS_ID]
    if len(got) != 1:
        print(f"FATAL: 回读 {ISS_ID} 命中 {len(got)} 条 (期望 1)")
        return 2
    e = got[0]
    for k in ("id", "title", "owner", "status", "verify_by", "source_blocker", "due", "brief_file"):
        if k not in e:
            print(f"FATAL: 回读缺字段 {k}")
            return 2
    if e.get("status") != "fixing" or e.get("owner") != "hw-lead" or e.get("verify_by") == e.get("owner"):
        print("FATAL: 状态/责任人/验证分离字段不对")
        return 2
    print(f"OK: {ISS_ID} 已落 status=fixing owner=hw-lead verify_by=main need_keys={len(e['need_keys'])}")
    print(f"台账条数: {len(again['issues'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
