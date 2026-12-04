#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261204_0700_main_iss448_takeover_notes.py
=====================================================================
main 2026-12-04 07:0x · ISS-448 记账: ① dispatch_log 追加「main 代做 J-1」一条
                              ② issue_log 的 ISS-448 条目追加 note_addendum (★不改 status/owner/既有字段·★)
-----------------------------------------------------------------------
纪律: ① 追加式 (老条目一字未删) ② 原子写 (tmp + os.replace) ③ 幂等 ④ 写完 yaml.safe_load 回读自证
用法: python3 state/_apply_20261204_0700_main_iss448_takeover_notes.py
"""
from __future__ import annotations
import os, shutil, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, ".."))
DLOG = os.path.join(PROJ, "state", "dispatch_log.yaml")
ILOG = os.path.join(PROJ, "state", "issue_log.yaml")
TASK = "iss448_j1_main_takeover"
NOTE_KEY = "note_addendum_2026-12-04_0700_main"

D_ENTRY = {
    "agent": "main",
    "at": "2026-12-04 06:5x",
    "brief": (
        "★★[ISS-448 · ★★main 代做 J-1★★] ★**两趟 hw-lead 子会话都死在「overlay 怎么挂进生成器」这一步 (★第 1 趟 13m44s/429.7k 零产出·第 2 趟 23m57s/605.5k 只落 3 个骨架 + 74KB 探针·★) ⇒ main 自己接手** ★"
        "★**关键突破 = 生成器自带 `PCB_SKIP_ROUTE=1` (★≈10 秒出板·跳过布线·★) ⇒ 把「改得对不对」从 3 小时里拆出来秒级验证★** ★"
        "★★实施 (★全部在 tmp/ 副本·零写板·零落表·★)★★: ① `tmp/iss448/gen_pcb_netlist_board_iss448.py` = 真件副本 + 3 处沙盒补丁 (★D1 上拉改挂 VDD_1V8_IO / PROJ 钉死真项目根 / sys.path 加 state/·★) ② `PCB_PART_POS` = ISS-447 的 20 个官方锚点 + `R_LED_G:102.15,60.30` (★D5 挪位·★) ⇒ 21 钉位 ③ 臂脚本 = ISS-447 的 run_arm_fix.sh 逐字复制改 5 处 + nohup 后台包装★ "
        "★★dry-run 验证 (★秒级·★)★★: 生成器自检「判定: 全过 (板子与网表 100% 一致) · 缺失 0 · 多余 0」+ 板上实测 R_PU_ID0/1 pad2=VDD_1V8_IO + R_LED_G@(102.15,60.30) + 新增件铜箔 0 重叠 + 真板三证未动★★ "
        "★★06:45 启后台布线 (PID 154099 · TAG=iss448_cond · 日志 logs/iss448/01_arm_route.log) ⇒ 10:20 一次性 cron `e89fb32e` 派 J-2 判 J1~J4★★"
    ),
    "brief_file": "state/dispatch_briefs/BOARDTRIP_STEP05_CONDITIONAL_SANDBOX_ARM_2_2026-12-04.md",
    "issue": "ISS-448",
    "job": "main webchat 会话 (★非 cron 队列·main 的板那趟主线·★)",
    "redispatch_zombie": False,
    "status_note": (
        "★★**★纠正一条我 06:5x 给老板的裁决 (★main 本机实测·★)★★**: ★**「板面差异 5 条」里有 3 条 (B02_C_VBUS_GND / B11_Q_PG_LAND / B32_V2_NET_RENAME) 是【11-06 那块板没按最新网表重出】造成的, 不是设计缺陷** ★ ⇒ ★**重出臂板实测: C_VBUS_GND 不在板上 (生成器按 board=MAIN_PCB 过滤·路由日志实测「404/513 行进板」) + Q_PG pad1=PWR_GOOD/pad2=BAT_SW/pad3=PWR_ON + D_ESD_USB_D.pad1=NET_USB_D_P_TYPEC** ★ ⇒ ★**真正要板面动作的只剩 B07/B08 (ESD 3脚+挪位·要等 V-2 落表侧)·本轮不做并标注判决范围** ★ ★"
        "★★**本轮沙盒覆盖范围** ★: ★**{D1 板面那半, D5 板面那半, 布局修正 21 钉位} + 现有网表内容 (重出)** ⇒ ★**B07/B08 / D2 / D6 / D7 / D3 / P2 35 条本轮不做 ⇒ 逐条写明「没做 + 为什么 + 影响面」⇒ D2 (LIGHT_5V 在必须布通里) 与 D6 要进敏感度表 (老板拍后需重跑)** ★ ★"
        "★★**零写板 · 零落表 · 零改既有闸判据 · 零挂链 · 零外发 · 未代拍 · 不自签台账 · 沙盒只落项目盘 tmp/★★"
    ),
    "task_name": TASK,
    "child_session_key": "★无 (★main 代做·★)",
    "run_id": "★无 (★main 代做·后台布线 PID 154099·★)",
}

I_NOTE = (
    "★★**追加式注记 (★main 2026-12-04 07:0x·零代签·status/owner 一律不动·★)★★**\n"
    "① ★**两趟 hw-lead 子会话都在「overlay 挂不进生成器」这一步被 compaction 掐死** (★第 1 趟 13m44s/429.7k tokens 零产出·第 2 趟 23m57s/605.5k tokens 只落 3 个骨架 + 1 个 74KB 探针·★) ⇒ ★**J-1 由 main 代做** ★ (★owner 仍记 hw-lead·verify_by 仍记 main·★)\n"
    "② ★**main 的关键突破 = 生成器自带 `PCB_SKIP_ROUTE=1` (≈10 秒出板) ⇒ 验证从 3 小时里拆出来** ★ ⇒ ★**06:45 已启后台布线** (★PID 154099 · TAG=iss448_cond · 日志 logs/iss448/01_arm_route.log · 板副本 tmp/iss448/iss448_cond.kicad_pcb·★) ⇒ ★**10:20 一次性 cron `e89fb32e-efde-4b81-8063-7f3957ad78f9` 派 J-2 判 J1~J4** ★ (★任务书 state/dispatch_briefs/BOARDTRIP_STEP05_CONDITIONAL_SANDBOX_ARM_J2_2026-12-04.md·★)\n"
    "③ ★**纠正一条我 06:5x 的裁决**: ★**「板面差异 5 条」里有 3 条 (B02 / B11 / B32) 是【11-06 那块板没按最新网表重出】造成的 ⇒ 重出即自动满足 ⇒ 真正要板面动作的只剩 B07/B08** ★ ⇒ ★**⇒ 「板那一趟」的第一件事不是「补差异」而是「按落完表的网表重出板」·差异自己会少一大半** ★\n"
    "④ ★**本轮沙盒覆盖 = {D1 板面那半, D5 板面那半, 布局修正 21 钉位} + 现有网表内容** ⇒ ★**B07/B08 / D2 / D6 / D7 / D3 / P2 35 条不做 ⇒ 判决范围据此标注 (D2/D6 进敏感度表)★**\n"
    "⑤ ★**真板三证未动** (★板 `611b869e13518c3c023fb178f91a0075` / 4,940,213 B / `2026-11-06 07:07:17.362193413` + 三张真源表 + 真件生成器 `e6e7e0b3…`·★) ⇒ ★**G1 仍开·不许投板** ★"
)

def atomic_write_yaml(path, data):
    text = yaml.safe_dump(data, allow_unicode=True, sort_keys=True, width=100)
    d = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".iss448_takeover_", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)
    except Exception:
        if os.path.exists(tmp): os.unlink(tmp)
        raise

def main() -> int:
    # ---- dispatch_log ----
    with open(DLOG, encoding="utf-8") as f:
        dl = yaml.safe_load(f)
    if not isinstance(dl, list):
        print("FATAL: dispatch_log 结构异常"); return 2
    before = len(dl)
    has = any(isinstance(e, dict) and e.get("task_name") == TASK for e in dl)
    if not has:
        shutil.copy2(DLOG, DLOG + ".bak_20261204_0700_main_iss448_takeover")
        dl.append(dict(D_ENTRY))
        atomic_write_yaml(DLOG, dl)
    with open(DLOG, encoding="utf-8") as f:
        dl2 = yaml.safe_load(f)
    if len(dl2) != before + (0 if has else 1):
        print(f"FATAL: dispatch_log 条数不对 {before} -> {len(dl2)}"); return 2
    print(f"OK: dispatch_log {before} -> {len(dl2)} 条")

    # ---- issue_log ----
    with open(ILOG, encoding="utf-8") as f:
        il = yaml.safe_load(f)
    rows = il if isinstance(il, list) else il.get("issues", il.get("rows", []))
    if not isinstance(rows, list):
        print("FATAL: issue_log 结构异常"); return 2
    tgt = None
    for r in rows:
        if isinstance(r, dict) and r.get("id") == "ISS-448":
            tgt = r; break
    if tgt is None:
        print("FATAL: 没找到 ISS-448"); return 2
    if NOTE_KEY in tgt:
        print("IDEMPOTENT: ISS-448 的注记已在 ⇒ 不重复写")
    else:
        shutil.copy2(ILOG, ILOG + ".bak_20261204_0700_main_iss448_takeover")
        tgt[NOTE_KEY] = I_NOTE
        atomic_write_yaml(ILOG, il)
        with open(ILOG, encoding="utf-8") as f:
            il2 = yaml.safe_load(f)
        rows2 = il2 if isinstance(il2, list) else il2.get("issues", il2.get("rows", []))
        again = [r for r in rows2 if isinstance(r, dict) and r.get("id") == "ISS-448"]
        if len(again) != 1 or NOTE_KEY not in again[0]:
            print("FATAL: ISS-448 注记回读失败"); return 2
        print(f"OK: issue_log {len(rows)} -> {len(rows2)} 条 · ISS-448 注记已在盘 (status={again[0].get('status')} owner={again[0].get('owner')} verify_by={again[0].get('verify_by')})")
    return 0

if __name__ == "__main__":
    sys.exit(main())
