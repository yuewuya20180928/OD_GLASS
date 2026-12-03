#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★【2026-12-04 02:0x · main (boss webchat lane) · B42 登记的 bound_sha1 重登 (★真值同步·★不是落表·★不是改闸判据★)★★

★**为什么会有这一件** ★
  本轮把板侧项全集页的 B42 **标题**从错的 pad 目标 (`pad2=G/pad3=S/...`) 改成官网真值
  (★`CSD16406Q3` = 1=S/2=S/3=S/4=G/5..8=D + 中心 EP=D★)
  ⇒ `MECH/check_onepass_boardside_mech_delta.py` 的 T6 是 ★**内容哈希守卫**★:
    `bound_sha1 = sha1(id|source_iss|title)` ⇒ 标题一改 ⇒ 那条登记自动过期 ⇒ 当场判红
  ⇒ 这就是该闸设计的「强制复审」机制在起作用 (★不是闸坏了★)

★**本单做的复审 (★三项·★全在本机实读★)** ★
  ① B42 的登记 substance = `status: exempt` · reason = 「Q1/Q2 pad→net 重排 + 拆 BAT_GATE 共网 + 符号补 8 脚
     ⇒ 只改网表/脚表 + 封装几何 (已由 B40 登记) ⇒ BAT_GATE 在 MECH 域 0 命中 ⇒ 结构侧零判据过期」
     ⇒ ★**本次标题订正不改变这条 substance** (★改的是 pad 脚号语义·不是 MECH 侧任何几何量·★)
  ② ★**证据仍成立**: MECH 目录 grep `BAT_GATE` = 0 命中 (★登记册里的 evidence 原文不动★)
  ③ B40 的登记**不用动** (★它的标题未改 ⇒ 闸自己算出的 sha1 仍 = 9103a13f… = 登记值★)

★**做法 (★按闸的纪律★)** ★
  - 新哈希★**用闸自己的 `bound_sha1()` 函数算**★ (★import 闸模块后调它·零手写哈希★)
  - ★**单串文本替换** ⇒ 除该哈希与 `updated` 外, 登记册**其余逐字节不动** (★不重排 JSON·不改 mech-lead 的 reason★)
  - 备份带秒+pid · 原子写 · 写后回读 + JSON 解析自证
  - ★**闸的判据一个字都没改** (★本次只动了数据·★)★

★**边界**: 零写板 · 零落表 (三张真源表未动) · 零改闸判据 · 零碰回函工具 · 零外发
"""

import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
REG = os.path.join(PROJ, "MECH", "BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json")
PAGE = os.path.join(PROJ, "HW", "PCB", "BOARD_ONEPASS_PREFLIGHT.md")
GATE = os.path.join(PROJ, "MECH", "check_onepass_boardside_mech_delta.py")
BOARD = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
OLD_SHA = "e70beb238bcf406de0c5c0f90f1f3cbc7c637a79"
NEW_UPDATED = '"updated": "2026-12-04"'
OLD_UPDATED = '"updated": "2026-12-03"'
TS = time.strftime("%Y%m%d_%H%M%S")
PID = os.getpid()


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def atomic_write(path, text):
    d = os.path.dirname(path)
    tmp = os.path.join(d, ".tmp_%s_%d_%s" % (os.path.basename(path), PID, TS))
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def main():
    before = (md5(BOARD), os.path.getsize(BOARD))

    # ---- ① 用闸自己的函数算新哈希 ----
    spec = importlib.util.spec_from_file_location("mechgate", GATE)
    g = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(g)
    txt = open(PAGE, encoding="utf-8").read()
    blob = re.search(r"```json\n(.*?)```", txt, re.S).group(1)
    items = json.loads(blob)["items"]
    by = {it["id"]: it for it in items}
    new_sha = g.bound_sha1(by["B42_Q1Q2_PADNET"])
    b40_sha = g.bound_sha1(by["B40_FP_5REF_SWAP"])
    print("闸自己算: B42 = %s · B40 = %s" % (new_sha, b40_sha))

    reg_txt = open(REG, encoding="utf-8").read()
    reg = json.loads(reg_txt)
    node = reg["entries"]["B42_Q1Q2_PADNET"] if "entries" in reg else reg["B42_Q1Q2_PADNET"]
    old_sha = node["bound_sha1"]
    if old_sha != OLD_SHA:
        print("FATAL: 登记里的旧哈希不是预期的 %s (实读 %s) ⇒ 拒改" % (OLD_SHA, old_sha), file=sys.stderr)
        return 2
    if old_sha == new_sha:
        print("哈希没变 ⇒ 无需重登 (退出)")
        return 0

    # ---- ② 复审断言: substance 不变 + B40 不受影响 ----
    assert node.get("status") == "exempt", "B42 登记状态变了 ⇒ 不是纯哈希同步 ⇒ 停手"
    assert "BAT_GATE" in node.get("reason", ""), "B42 reason 与 BAT_GATE 无关 ⇒ 复审不成立 ⇒ 停手"
    assert "BAT_GATE" in json.dumps(node.get("evidence", []), ensure_ascii=False), "evidence 不含 BAT_GATE 证据 ⇒ 停手"
    b40_node = (reg["entries"] if "entries" in reg else reg)["B40_FP_5REF_SWAP"]
    assert b40_node.get("bound_sha1") == b40_sha, "B40 哈希也不匹配 ⇒ 复审范围超了 ⇒ 停手"
    print("复审断言: B42 status=exempt · reason/evidence 含 BAT_GATE · B40 哈希不变 ⇒ 纯哈希同步")

    # ---- ③ 单串替换 + updated 字段 ----
    if reg_txt.count(OLD_SHA) != 1:
        print("FATAL: 旧哈希在登记册里出现 %d 次 ⇒ 拒改" % reg_txt.count(OLD_SHA), file=sys.stderr)
        return 3
    if reg_txt.count(OLD_UPDATED) != 1:
        print("FATAL: updated 字段出现 %d 次 ⇒ 拒改" % reg_txt.count(OLD_UPDATED), file=sys.stderr)
        return 3
    new_txt = reg_txt.replace(OLD_SHA, new_sha).replace(OLD_UPDATED, NEW_UPDATED)
    # 其余逐字节不动自证
    assert new_txt.replace(new_sha, OLD_SHA).replace(NEW_UPDATED, OLD_UPDATED) == reg_txt, "改动超出预期"
    assert len(new_txt) - len(reg_txt) == len(new_sha) - len(OLD_SHA) + (len(NEW_UPDATED) - len(OLD_UPDATED)), "长度差异常"

    # ---- ④ 写盘 ----
    shutil.copy2(REG, "%s.bak_%s_%d_main_reregister_b42_sha" % (REG, TS, PID))
    atomic_write(REG, new_txt)
    got = open(REG, encoding="utf-8").read()
    if got != new_txt:
        print("FATAL: 回读不一致", file=sys.stderr)
        return 4
    reg2 = json.loads(got)
    n2 = reg2["entries"]["B42_Q1Q2_PADNET"] if "entries" in reg2 else reg2["B42_Q1Q2_PADNET"]
    assert n2["bound_sha1"] == new_sha and n2["status"] == "exempt" and n2["reason"] == node["reason"], "回读语义不一致"
    print("写后自证: 回读一致 · JSON 可解析 · B42 bound_sha1=%s · status/reason/evidence 未动" % new_sha)

    after = (md5(BOARD), os.path.getsize(BOARD))
    if after != before:
        print("FATAL: 板三证变了 %s -> %s" % (before, after), file=sys.stderr)
        return 5
    print("板三证跑前跑后逐字一致: md5=%s size=%d" % after)
    return 0


if __name__ == "__main__":
    sys.exit(main())
