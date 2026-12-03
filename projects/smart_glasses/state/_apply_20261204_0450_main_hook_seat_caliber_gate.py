#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★【2026-12-04 04:5x · main (boss webchat lane) · 把 MECH 座体口径闸正式挂进链 (★并按登记册协议「两处写」★)★★

★**为什么挂这一道 (★不是「挂得多一点」·★)★** ★
  ★**本闸判的是【座体口径 8 条全拍 + 余量重算】⇒ 板那一趟的 `B15` (★拆调试口/UART 两个开口★) 与 `B33` (★排针 land 1.27mm·★) 都吃它的结论** ★
  ⇒ ★**⇒ 不挂 = 又一个没人跑的闸 (★ISS-388 病·★) ⇒ 且它现在【没人跑、没人在签核台账、登记册里连分类条目都没有】⇒ 是仓里最典型的「没人跑」件** ★
  ⇒ ★**本闸自己原来也有「零挂链 ⇒ 链上命中必须 0 次」的硬判据 ⇒ 直接挂上去它自己红 ⇒ 先按 universe_delta 的 T6 范式给它加【挂链状态由登记册登记】分支 (★已做·★自测 RT-12/13/14 三条反向用例全过★)** ★

★**登记册协议 (★notes[2]·★)★**: ★**main 挂链后必须【两处写】: ① state/gate_check.py ② 本台账 must_hook_missing 里删掉那一条** ★
  ⇒ ★**本闸不在 `must_hook_missing` 里 (★它不是「页面点名的闸」·★) ⇒ ② 无需删** ⇒ ★**但 G3 要求「仓内每道闸在 classification 里恰好一条归属」⇒ 本闸原来【没有条目】⇒ 本轮补上 (cat=A_已挂链)** ★
  ⇒ ★**另: `hook_status_registry` 补一条 (★照前两道的形状·★) ⇒ 本闸 T5 期望从「命中 0 次」翻成「命中 ≥1 次」** ★

★**纪律**: 文本级插入 (★除插入点外其余逐字节不动★) · 备份带秒+pid · 原子写 · 写后回读 + JSON 解析自证 · 零写板 · 零落表 · 零改闸判据 (★只加了分支·★) · 零外发
"""

import hashlib
import io
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
LEDGER = os.path.join(PROJ, "HW", "PCB", "BOARD_ONEPASS_GATE_HOOK_LEDGER.json")
GATE_CHECK = os.path.join(PROJ, "state", "gate_check.py")
GATE = os.path.join(PROJ, "MECH", "check_onepass_seat_caliber_decision.py")
BOARD = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
REL = "MECH/check_onepass_seat_caliber_decision.py"
TS = time.strftime("%Y%m%d_%H%M%S")
PID = os.getpid()


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def atomic_write(path, text):
    assert len(path) < 200 and "\n" not in path, "★路径形状不对 (★疑似把内容当路径传★): %r" % path[:120]
    d = os.path.dirname(path)
    tmp = os.path.join(d, ".tmp_%s_%d_%s" % (os.path.basename(path), PID, TS))
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


LEDGER_CLS_ANCHOR = """ "classification": {
  "HW/check_board_comparable_gate.py": {
"""
LEDGER_CLS_NEW = """ "classification": {
  "MECH/check_onepass_seat_caliber_decision.py": {
   "cat": "A_已挂链",
   "hook": ["EXTRA_GATES"],
   "hook_label": ["MECH 座体口径拍板闸"],
   "named_by": ["HW/PCB/BOARD_ONEPASS_PREFLIGHT.md §1 坐标帧声明 / B15_SVC_PORT_SPLIT 座体开口"],
   "note": "★2026-12-04 04:5x main 挂链★ 本闸判的是【座体口径 8 条全拍 + 余量重算】⇒ 板那一趟的 B15 (拆调试口/UART 两个开口) 与 B33 (排针 land 1.27mm) 都吃它的结论 ⇒ 不挂 = 又一个没人跑的闸 (ISS-388 病) ⇒ ★本闸 T5 原写死「零挂链 ⇒ 链上命中必须 0 次」⇒ 挂上去自己红 ⇒ 已按 HW/check_onepass_boardside_universe_delta.py 的 T6 范式加【挂链状态由登记册登记】分支 (★判据方向未松·★) ⇒ 裸跑 rc=0 · 自测 14/14 (★新增 RT-12/13/14 三条分支★)"
  },
  "HW/check_board_comparable_gate.py": {
"""

LEDGER_REG_ANCHOR = """   "hooked_at": "2026-12-03 21:37"
  }
 },
 "updated": "2026-12-04",
"""
LEDGER_REG_NEW = """   "hooked_at": "2026-12-03 21:37"
  },
  "MECH/check_onepass_seat_caliber_decision.py": {
   "hook_status": "已挂链",
   "by": "main",
   "note": "★2026-12-04 04:5x main 挂链★ 本闸 T5 原写死「零挂链 ⇒ state/gate_check.py 里本闸名必须 0 次」⇒ 挂上去自己红 ⇒ 已按 HW/check_onepass_boardside_universe_delta.py 的 T6 范式加【挂链状态由登记册登记】分支 (★判据方向未松: 「待 main 挂链 ⇒ 必须 0 次」这条期望一字未动·★) ⇒ 登记册翻成「已挂链」⇒ 本闸 T5 期望命中 ≥1 次 ⇒ 挂了绿 · 被人偷删挂链立刻红 ★",
   "flip_rule": "★main 挂链时把本字段改成「已挂链」⇒ 本闸 T5 自动从「期望命中 0 次」翻成「期望命中 ≥1 次」⇒ 挂了不红 · 被人偷删挂链立刻红★",
   "hooked_by": "main (★2026-12-04 04:5x·★T5 已加登记册驱动分支·★自测 RT-12/13/14 三条反向用例全过★)",
   "hooked_at": "2026-12-04 04:5x"
  }
 },
 "updated": "2026-12-04",
"""

GATE_CHECK_ANCHOR = """EXTRA_GATES = [
    # ★2026-12-03 22:3x main 挂链 (★绿闸 + 无自断言零挂链⇒挂了不会自己红★·★页判据页缺口收口★)
    (os.path.join(PROJ, "HW/check_optionc_c3_som_shift_geometry.py"), "optionC C3 SoM 下移几何闸 (★读 OPTIONC_C3_SOM_SHIFT_GEOMETRY / S8 预筛 等 3 页★)", ()),
"""
GATE_CHECK_NEW = """EXTRA_GATES = [
    # ★★2026-12-04 04:5x main 挂链 (★绿闸 + 已加【挂链状态由登记册登记】分支⇒挂了不会自己红★)★★
    #   ★**为什么必须挂**: 本闸判的是【座体口径 8 条全拍 + 余量重算】⇒ 板那一趟的 B15 (拆调试口/UART 两个开口)
    #     与 B33 (排针 land 1.27mm) 都吃它的结论 ⇒ 不挂 = 又一个没人跑的闸 (ISS-388 病)
    #   ★**挂之前先给它加分支**: 它 T5 原写死「零挂链 ⇒ 链上命中必须 0 次」⇒ 直接挂上去它自己红
    #     ⇒ 已按 universe_delta 的 T6 范式改成【状态由登记册登记】(★自测 RT-12/13/14 三条反向用例全过★)
    (os.path.join(PROJ, "MECH", "check_onepass_seat_caliber_decision.py"), "MECH 座体口径拍板闸 (★座体 8 条全拍 + 余量重算 + 挂链状态自证★)", ()),

    # ★2026-12-03 22:3x main 挂链 (★绿闸 + 无自断言零挂链⇒挂了不会自己红★·★页判据页缺口收口★)
    (os.path.join(PROJ, "HW/check_optionc_c3_som_shift_geometry.py"), "optionC C3 SoM 下移几何闸 (★读 OPTIONC_C3_SOM_SHIFT_GEOMETRY / S8 预筛 等 3 页★)", ()),
"""


def main():
    before = (md5(BOARD), os.path.getsize(BOARD))

    lt = open(LEDGER, encoding="utf-8").read()
    gt = open(GATE_CHECK, encoding="utf-8").read()

    # ---- CAS: 写前 md5 ----
    cas = (md5(LEDGER), md5(GATE_CHECK))
    print("CAS: ledger=%s gate_check=%s" % cas)

    # ---- 插入点唯一性自证 ----
    for name, txt, anchor in (("ledger.cls", lt, LEDGER_CLS_ANCHOR),
                               ("ledger.reg", lt, LEDGER_REG_ANCHOR),
                               ("gate_check", gt, GATE_CHECK_ANCHOR)):
        n = txt.count(anchor)
        if n != 1:
            print("FATAL: 锚点 %s 命中 %d 次 (≠1) ⇒ 拒改" % (name, n), file=sys.stderr)
            return 2
    print("锚点唯一性: 3 处各命中 1 次 ✔")

    # ---- 内存构造 + 校验 ----
    lt_new = lt.replace(LEDGER_CLS_ANCHOR, LEDGER_CLS_NEW).replace(LEDGER_REG_ANCHOR, LEDGER_REG_NEW)
    gt_new = gt.replace(GATE_CHECK_ANCHOR, GATE_CHECK_NEW)
    if lt_new == lt or gt_new == gt:
        print("FATAL: 替换后内容没变 ⇒ 拒写", file=sys.stderr)
        return 3
    # ① JSON 可解析 + 新条目在位 + 老条目没丢
    try:
        j = json.loads(lt_new)
    except Exception as e:  # noqa: BLE001
        print("FATAL: 新登记册 JSON 解析失败, 未写盘: %s" % e, file=sys.stderr)
        return 4
    cls = j.get("classification") or {}
    reg = j.get("hook_status_registry") or {}
    if REL not in cls or cls[REL].get("cat") != "A_已挂链":
        print("FATAL: classification 新条目不在位 ⇒ 拒写", file=sys.stderr)
        return 4
    if reg.get(REL, {}).get("hook_status") != "已挂链":
        print("FATAL: hook_status_registry 新条目不在位 ⇒ 拒写", file=sys.stderr)
        return 4
    old_cls = set(json.loads(lt).get("classification") or {})
    if not old_cls <= set(cls):
        print("FATAL: 老的 classification 条目丢了 ⇒ 拒写", file=sys.stderr)
        return 4
    old_reg = set(json.loads(lt).get("hook_status_registry") or {})
    if not old_reg <= set(reg):
        print("FATAL: 老的 hook_status_registry 条目丢了 ⇒ 拒写", file=sys.stderr)
        return 4
    print("内存校验: JSON 可解析 · 新条目在位 (A_已挂链 + hook_status=已挂链) · 老条目 %d/%d 全在"
          % (len(old_cls), len(old_reg)))

    # ---- 写前再 CAS ----
    if (md5(LEDGER), md5(GATE_CHECK)) != cas:
        print("FATAL: CAS 失败(写前被改) ⇒ 拒写", file=sys.stderr)
        return 5

    # ---- 备份 + 原子写 ----
    shutil.copy2(LEDGER, "%s.bak_%s_%d_main_hook_seat_caliber" % (LEDGER, TS, PID))
    shutil.copy2(GATE_CHECK, "%s.bak_%s_%d_main_hook_seat_caliber" % (GATE_CHECK, TS, PID))
    shutil.copy2(GATE, "%s.bak_%s_%d_main_gate_hookstatus" % (GATE, TS, PID))
    atomic_write(LEDGER, lt_new)
    atomic_write(GATE_CHECK, gt_new)

    # ---- 写后回读自证 ----
    if open(LEDGER, encoding="utf-8").read() != lt_new:
        print("FATAL: 登记册回读不一致", file=sys.stderr)
        return 6
    if open(GATE_CHECK, encoding="utf-8").read() != gt_new:
        print("FATAL: gate_check 回读不一致", file=sys.stderr)
        return 6
    j2 = json.loads(open(LEDGER, encoding="utf-8").read())
    print("写后自证: 登记册回读一致 · JSON 可解析 · 条目数 classification %d / registry %d"
          % (len(j2.get("classification") or {}), len(j2.get("hook_status_registry") or {})))
    print("gate_check 里本闸命中 %d 次" % open(GATE_CHECK, encoding="utf-8").read().count("check_onepass_seat_caliber_decision"))

    after = (md5(BOARD), os.path.getsize(BOARD))
    if after != before:
        print("FATAL: 板三证变了 %s -> %s" % (before, after), file=sys.stderr)
        return 7
    print("板三证跑前跑后逐字一致: md5=%s size=%d" % after)
    return 0


if __name__ == "__main__":
    sys.exit(main())
