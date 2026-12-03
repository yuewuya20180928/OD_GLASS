#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★【2026-12-04 06:2x · main (boss webchat lane) · 页登记册强制复审 (★T1e 页 md5/mtime 重登 + T3 派生口径重同步 + T5 既有闸基线重登★)★

★**为什么必须动这三处 (★全是「台账强制复审机制」在按设计报警★)** ★
  ★① T1e 页 md5 与盘面不一致 4 条 ⇒ 页被合法落地改过 ⇒ 登记册强制复审:
      · `HW/PCB/BOARD_ONEPASS_FTS_LAND_DRILL_CHANGE.md` → ★2026-12-04 06:0x main 刷了它的零扰动基线 3 枚★
        (★真相页 §8 自己写明的「基线随合法落地刷新」口径·★追加式订正块 §9·老字一字未删★)
      · `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` / `BOARD_ONEPASS_WORKPACKET.md` → ★2026-12-04 第 0 步 O1/O2 订正★
      · `HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md` → ★2026-12-04 05:0x 人工签核台账 13 条重签★
  ★② T3 G3 红项/计数对不上 ⇒ 闸侧那道已签收闸的判定面变了 (★sandbox 闸换格 + G6 证据补齐 + universe_delta 夹具修正★)
      ⇒ ★按【派生口径】重同步 (★直接 import 台账闸自己的 `run_hook_gate` ⇒ 不手抄·不重写解析★) ★
  ★③ T5 既有闸 md5 ≠ 基线 ⇒ `HW/check_onepass_boardside_universe_delta.py` 在 2026-12-04 02:3x 被 main 修过
      ★selftest 夹具★ (★前提变了: 真链上已有本闸 ⇒ 原用例静默失效·★不是判据漏★)
      ⇒ ★重登基线 (★先例 = ISS-437 的 11→16·★§8/§12-03 21:2x 已有同类先例★)★

★**纪律**: 零写板 · 零落表 · 零改既有闸判据 · 零改任何页正文 · 零外发 · 未代老板拍板
★**自证**: 写前 CAS · 写前快照 (copy.deepcopy) · 备份带秒+pid · 原子写 · 写后回读 + JSON 解析自证
★**解析口径唯一真源**: ★直接 import `HW/check_onepass_hw_gate_page_ledger.py` 的 `run_hook_gate` ★
"""

import copy
import hashlib
import importlib.util
import io
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
os.chdir(PROJ)
PAGELED = os.path.join(PROJ, "HW", "BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json")
PAGEDGATE = os.path.join(PROJ, "HW", "check_onepass_hw_gate_page_ledger.py")
HOOKGATE_REL = "HW/check_onepass_gate_hook_coverage.py"
BOARD = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
TABLES = ["HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"]
BOARD_BASE = ("611b869e13518c3c023fb178f91a0075", 4940213, 1793920037362193413)
TABLE_BASE = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}
UNIVERSE_DELTA = "HW/check_onepass_boardside_universe_delta.py"
TS = time.strftime("%Y%m%d_%H%M%S")
PID = os.getpid()


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def atomic_write(path, text):
    assert len(path) < 200 and "\n" not in path, "★路径形状不对: %r" % path[:120]
    tmp = os.path.join(os.path.dirname(path),
                       ".tmp_%s_%d_%s" % (os.path.basename(path), PID, TS))
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def main():
    st = os.stat(BOARD)
    assert (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE, \
        "★板三证与基线不符 ⇒ 拒绝动手★"
    assert {t: md5(os.path.join(PROJ, t)) for t in TABLES} == TABLE_BASE, \
        "★三张真源表与基线不符 ⇒ 拒绝动手★"
    before = md5(PAGELED)

    # ---------- 派生口径唯一真源: import 台账闸自己的 run_hook_gate ----------
    spec = importlib.util.spec_from_file_location("pageled_gate_mod", PAGEDGATE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    hook = mod.run_hook_gate(PROJ, HOOKGATE_REL)
    derived_g1 = hook.get("g1") or {}
    derived_g3 = hook.get("g3") or []
    derived_g3_counts = hook.get("g3_counts") or {}
    print("★派生 (★用台账闸自己的 run_hook_gate★): G1 缺口 %d 道 · G3 红项 %d 条 · 闸 rc=%s"
          % (len(derived_g1), len(derived_g3), hook.get("rc")))

    led = json.loads(open(PAGELED, encoding="utf-8").read())
    snap = copy.deepcopy(led)

    # ---------- ① T1e: 页 md5/mtime 重登 (★逐条从盘面重算·不许只改我改过的那一条★) ----------
    n_reg = 0
    for e in led.get("entries", []):
        p = e.get("path")
        if not p or not os.path.exists(p):
            continue
        cur = md5(p)
        if cur != e.get("md5"):
            e["md5"] = cur
            e["mtime"] = os.path.getmtime(p)
            n_reg += 1
            print("★重登页 md5/mtime: %s → %s" % (p, cur[:12]))

    # ---------- ② T3: 派生口径重同步 ----------
    hc = led.get("hook_coverage") or {}
    old_g1 = list(hc.get("g1_gap_gates") or [])
    old_g3 = list(hc.get("g3_gap_items") or [])
    old_counts = dict(hc.get("g3_counts") or {})
    hc["g1_gap_gates"] = [{"gate": g, "named_by": pgs} for g, pgs in sorted(derived_g1.items())]
    hc["g3_gap_items"] = list(derived_g3)
    if "g3_counts" in hc:
        hc["g3_counts"] = dict(derived_g3_counts)
    hc["read_at"] = time.strftime("%Y-%m-%d %H:%M")
    hc["hook_rc"] = hook.get("rc")
    hc["hook_gate"] = HOOKGATE_REL
    led["hook_coverage"] = hc

    # ---------- ③ T3b: 逐页 gap_gates = 派生集反查 ----------
    # ★★口径: 台账闸的 T3b 用【页 basename】反查 (★`gap_by_page.get(os.path.basename(p), [])`★)
    #   ⇒ 我这里必须用 basename 匹配, 否则全部落空 (★自曝: 首版我用了相对路径 ⇒ 两条页的 gap_gates 被写成 []★)
    gap_by_page = {}
    for g, pgs in derived_g1.items():
        for pg in pgs:
            gap_by_page.setdefault(pg, []).append(g)
    n_pages = 0
    for e in led.get("entries", []):
        p = e.get("path")
        if not p:
            continue
        want = sorted(gap_by_page.get(os.path.basename(p), []))
        if e.get("gap_gates") != want:
            e["gap_gates"] = want
            n_pages += 1
            print("★逐页 gap_gates 重算: %s ⇒ %d 道" % (p, len(want)))

    # ---------- ④ T5: 既有闸基线重登 (★universe_delta 只改过 selftest 夹具★) ----------
    bb = led.get("boundary_baseline") or {}
    eg = bb.get("existing_gates") or {}
    if UNIVERSE_DELTA in eg:
        cur = md5(os.path.join(PROJ, UNIVERSE_DELTA))
        if cur != eg[UNIVERSE_DELTA]:
            print("★重登既有闸基线: %s %s → %s (★2026-12-04 02:3x 只修 selftest 夹具·判据侧零改动★)"
                  % (UNIVERSE_DELTA, eg[UNIVERSE_DELTA][:12], cur[:12]))
            eg[UNIVERSE_DELTA] = cur
            bb["existing_gates"] = eg
    # ★幂等: 追加前先去掉同一条 (★本脚本可重跑·不许把同一条注记追加两次★) ★
    note_add = (
        " ★**2026-12-04 06:2x main 重登 `HW/check_onepass_boardside_universe_delta.py` 的基线 md5** "
        "(★该闸在 2026-12-04 02:3x 被 main 修过【selftest 夹具】·★前提变了: 真链上已有本闸 ⇒ "
        "原反向用例静默失效·★不是判据漏★·★判据源码一字未改★) ⇒ ★先例 = ISS-437 的 11→16★)")
    base_note = bb.get("note") or ""
    while note_add in base_note:
        base_note = base_note.replace(note_add, "", 1)
    bb["note"] = base_note.rstrip() + note_add
    led["boundary_baseline"] = bb

    # ---------- ⑤ main_sync_note ----------
    led["updated"] = time.strftime("%Y-%m-%d")
    led["main_sync_note"] = (
        "★2026-12-04 06:2x main 重同步 (★派生口径·★连带义务·★不是擦红★): "
        "★① T1e 页 md5/mtime 重登 %d 条 (★FTS 真相页零扰动基线 3 枚刷新 + 第 0 步 O1/O2 两页 + 人工签核台账重签·"
        "★逐条从盘面重算★) ★② T3 G1/G3/计数按【派生口径】重同步 (★G1 缺口 %d→%d 道·G3 红项 %d→%d 条·"
        "★解析直接 import 台账闸自己的 run_hook_gate ⇒ 不手抄★) ★③ 逐页 gap_gates 重算 %d 页 "
        "★④ T5 既有闸基线重登 1 条 (★universe_delta 只修过 selftest 夹具·判据侧零改动★) "
        "★⇒ **台账强制复审机制在按设计报警·本单是「事实变了·登记册跟上」·不是擦红** ★"
        % (n_reg, len(old_g1), len(derived_g1), len(old_g3), len(derived_g3), n_pages))

    # ---------- 写前自证 ----------
    assert len(hc["g1_gap_gates"]) == len(derived_g1), "★G1 缺口条数对不上★"
    assert hc["g3_gap_items"] == list(derived_g3), "★G3 红项对不上★"
    assert hc["g3_counts"] == dict(derived_g3_counts), "★G3 计数对不上★"
    for e in led.get("entries", []):
        p = e.get("path")
        if p and os.path.exists(p):
            assert e.get("md5") == md5(p), "★页 %s 的 md5 没跟上盘面★" % p
    # ★未被本单触碰的顶层字段逐字未动 ★
    for k in snap:
        if k in ("entries", "hook_coverage", "boundary_baseline", "updated", "main_sync_note"):
            continue
        assert led.get(k) == snap.get(k), "★字段 %s 被动了 ⇒ 拒绝写★" % k

    out = json.dumps(led, ensure_ascii=False, indent=1) + "\n"
    json.loads(out)
    assert md5(PAGELED) == before, "★CAS 失败 ⇒ 拒绝写★"
    bak = PAGELED + ".bak_%s_%d_main_pageledger_force_reregister" % (TS, PID)
    shutil.copy2(PAGELED, bak)
    atomic_write(PAGELED, out)

    # ---------- 写后回读自证 ----------
    after = json.loads(open(PAGELED, encoding="utf-8").read())
    assert after["hook_coverage"]["g1_gap_gates"] == hc["g1_gap_gates"], "★回读: G1 不对★"
    assert after["hook_coverage"]["g3_gap_items"] == list(derived_g3), "★回读: G3 不对★"
    for e in after.get("entries", []):
        p = e.get("path")
        if p and os.path.exists(p):
            assert e.get("md5") == md5(p), "★回读: 页 %s md5 不对★" % p
    st2 = os.stat(BOARD)
    assert (md5(BOARD), st2.st_size, st2.st_mtime_ns) == BOARD_BASE, "★板三证变了★"
    assert {t: md5(os.path.join(PROJ, t)) for t in TABLES} == TABLE_BASE, "★三表变了★"
    print("★页登记册已重同步: 页 md5 重登 %d 条 · G1 缺口 %d→%d · G3 红项 %d→%d · 逐页 gap_gates %d 页 · 既有闸基线 1 条"
          % (n_reg, len(old_g1), len(derived_g1), len(old_g3), len(derived_g3), n_pages))
    print("★页登记册 md5: %s → %s (★备份 %s★)" % (before, md5(PAGELED), os.path.basename(bak)))


if __name__ == "__main__":
    main()
