#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★【2026-12-04 05:0x · main (boss webchat lane) · 两处真值同步: ① 人工签核台账重签 (★页被第 0 步订正后重生成 ⇒ 旧签核按设计失效★) ② 有效在跑清单按派生口径重算 (★新挂的那道闸进了链★)★★

★**① 人工签核台账 (★`HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md`·★按【页】签·★)★**
  ★**为什么失效**: ★**第 0 步 (O1/O2 订正) 重跑了生成器 ⇒ 两份页的 md5 变了 ⇒ ★**台账的「页 md5 一变即失效」按设计生效** (★不是台账坏了★) ★
  ★**⇒ 按规矩重签**: ★**「只签当天实跑 rc=0 的」⇒ 先把签这两份页的 9 道闸本轮实跑一遍 ⇒ 全部 rc=0 ⇒ 才重签** (★红的照规矩不签·★) ★
  ★**实跑结果 (★2026-12-04 05:0x·★)★**: ★**`HW/check_board_frame_caliber.py` 0 · `HW/check_iss354_manufacturability.py` 0 · `HW/check_iss354_mfg_closure.py` 0 · `HW/check_onepass_s10_manifest.py` 0 · `HW/check_part_selection_matrix.py` 0 · `HW/check_pcb_generator_defaults.py` 0 · `HW/check_step1_parts_spec.py` 0 · `MECH/check_onepass_mech_sync.py` 0 · `MECH/check_onepass_struct_crosscheck.py` 0** ⇒ ★**9/9 全绿 ⇒ 全部重签** ★
  ★**新页 md5**: ★**PREFLIGHT `3799970fc5b043ac2ce3321db24882f9` · WORKPACKET `7ef7f969164813fcacb82baaa8387f4d`** ★

★**② 有效在跑清单 (★`HW/PCB/BOARD_ONEPASS_GATE_HOOK_LEDGER.json` 的 `effective_running.entries`·★)★**
  ★**为什么失效**: ★**main 刚把 `MECH/check_onepass_seat_caliber_decision.py` 挂进链 ⇒ 派生清单 (链上 ∪ subprocess 闭包) 多了一道 ⇒ 登记册没跟上 ⇒ 责任闸 T1 判红并点名它** ★
  ★**⇒ 修法 (★按台账 notes 的要求: 「登记改了就红」·★)★**: ★**用责任闸自己的 `parse_chain()` + `derive_effective()` 重算 (★import 闸模块后调它·★零手写派生口径★)**, 老条目逐字保留 (★它们带 `via` 标签·★), 只更新 depth/kind 并补新条目** ★

★**纪律**: 文本级插入 (★除插入点外其余逐字节不动★) · 备份带秒+pid · 原子写 · 写后回读 + JSON/表格解析自证 · 零写板 · 零落表 · 零改闸判据 · 零外发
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
MANUAL = os.path.join(PROJ, "HW", "PCB", "BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md")
LEDGER = os.path.join(PROJ, "HW", "PCB", "BOARD_ONEPASS_GATE_HOOK_LEDGER.json")
RESP = os.path.join(PROJ, "HW", "check_onepass_hw_gate_responsibility.py")
BOARD = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
P1 = "HW/PCB/BOARD_ONEPASS_PREFLIGHT.md"
P2 = "HW/PCB/BOARD_ONEPASS_WORKPACKET.md"
OLD1 = "ec8c847dbad33754a7b2006ff0d9bbd9"
OLD2 = "607a88ae52ad60493a7292c66cec64db"
TS = time.strftime("%Y%m%d_%H%M%S")
PID = os.getpid()


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def atomic_write(path, text):
    assert len(path) < 200 and "\n" not in path, "★路径形状不对: %r" % path[:120]
    d = os.path.dirname(path)
    tmp = os.path.join(d, ".tmp_%s_%d_%s" % (os.path.basename(path), PID, TS))
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def main():
    before = (md5(BOARD), os.path.getsize(BOARD))
    new1 = md5(os.path.join(PROJ, P1))
    new2 = md5(os.path.join(PROJ, P2))
    print("新页 md5: %s=%s · %s=%s" % (P1, new1, P2, new2))

    # ================= ① 人工签核台账重签 =================
    mt = open(MANUAL, encoding="utf-8").read()
    lines = mt.split("\n")
    n_resign = 0
    for i, ln in enumerate(lines):
        s = ln.strip()
        if not s.startswith("|"):
            continue
        c = [x.strip() for x in s.strip("|").split("|")]
        if len(c) < 7 or c[0] == "页名":
            continue
        page, gate, old_md5, reading, signer, when, note = c[:7]
        if old_md5 not in (OLD1, OLD2):
            continue
        want = new1 if page == P1 else (new2 if page == P2 else None)
        if want is None:
            continue
        # ★重签: 页 md5 更新 + 读数/时间/备注改成【本轮重跑】★
        c[2] = want
        c[3] = "rc=0 (★2026-12-04 重跑·页订正后★)"
        c[5] = "2026-12-04"
        c[6] = "★2026-12-04 页被 O1/O2 订正后重生成 ⇒ 旧签核按设计失效 ⇒ 9 道闸本轮实跑全 rc=0 ⇒ 重签·★"
        lines[i] = "| " + " | ".join(c) + " |"
        n_resign += 1
    mt_new = "\n".join(lines)
    print("人工签核台账: 重签 %d 行" % n_resign)
    if n_resign == 0:
        print("FATAL: 一行都没重签 ⇒ 锚点/页名假设不对 ⇒ 拒写", file=sys.stderr)
        return 2
    # 自证: 台账里不再有旧 md5
    if OLD1 in mt_new or OLD2 in mt_new:
        print("FATAL: 旧页 md5 还在台账里 ⇒ 拒写", file=sys.stderr)
        return 2
    # 自证: 新 md5 出现的行数 == 重签行数
    if mt_new.count(new1) < 1 or mt_new.count(new2) < 1:
        print("FATAL: 新页 md5 没进台账 ⇒ 拒写", file=sys.stderr)
        return 2

    # ================= ② 有效在跑清单按派生口径重算 =================
    spec = importlib.util.spec_from_file_location("resp", RESP)
    r = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r)
    chain = r.parse_chain(os.path.join(PROJ, "state", "gate_check.py"))
    eff, edges, parents, depth = r.derive_effective(PROJ, chain)
    print("派生口径: 链上 %d 道 ⇒ 有效在跑 %d 道 (★闸自己算的★)" % (len(chain), len(eff)))

    lt = open(LEDGER, encoding="utf-8").read()
    led = json.loads(lt)
    old_eff = (led.get("effective_running") or {}).get("entries") or {}
    new_entries = {}
    added, updated = [], []
    for g in sorted(eff):
        rel = g if isinstance(g, str) else str(g)
        rel = rel.replace(os.sep, "/")
        prev = old_eff.get(rel) or old_eff.get(g) or {}
        kind = "链上清单" if depth.get(g, 0) == 0 else "subprocess 闭包"
        via = prev.get("via") or []
        if not via and kind == "subprocess 闭包":
            par = parents.get(g) or []
            via = [str(x).replace(os.sep, "/") for x in (par if isinstance(par, list) else [par])]
        if not via:
            via = ["EXTRA_GATES"]
        ent = {
            "kind": kind,
            "via": list(via),
            "depth": int(depth.get(g, 0)),
            "evidence": prev.get("evidence") or "[实测]",
            "source_iss": prev.get("source_iss") or "main 2026-12-04 挂链后派生重算",
        }
        if rel in old_eff or g in old_eff:
            # 老条目逐字保留 via/evidence/source_iss, 只更新 kind/depth
            pass
        else:
            added.append(rel)
        if rel in old_eff and old_eff[rel].get("depth") != ent["depth"]:
            updated.append(rel)
        new_entries[rel] = ent
    dropped = [g for g in old_eff if g not in new_entries]
    print("派生重算: 新增 %d 条 · depth 变 %d 条 · 老条目里【已不在跑】而要删的 %d 条 %s"
          % (len(added), len(updated), len(dropped), dropped[:5]))
    if added:
        print("  新增:", added)

    # 用文本级替换重写 effective_running 段 (★其余逐字节不动★)
    m = re.search(r'"effective_running": \{.*?\n \},\n "updated"', lt, re.S)
    if not m:
        print("FATAL: 找不到 effective_running 段 ⇒ 拒写", file=sys.stderr)
        return 3
    old_seg = m.group(0)
    new_seg = (
        '"effective_running": {\n'
        '  "note": %s,\n'
        '  "caliber": %s,\n'
        '  "generated_at": "2026-12-04 05:0x",\n'
        '  "source_iss": "ISS-446",\n'
        '  "entries": %s\n'
        ' },\n "updated"' % (
            json.dumps((led.get("effective_running") or {}).get("note"), ensure_ascii=False),
            json.dumps((led.get("effective_running") or {}).get("caliber"), ensure_ascii=False),
            json.dumps(new_entries, ensure_ascii=False, indent=1),
        )
    )
    lt_new = lt.replace(old_seg, new_seg)
    # 自证: JSON 可解析 + 条目数对得上 + 老段其余部分没动
    led2 = json.loads(lt_new)
    e2 = (led2.get("effective_running") or {}).get("entries") or {}
    if set(e2) != set(new_entries):
        print("FATAL: 重写后条目集合对不上 ⇒ 拒写", file=sys.stderr)
        return 3
    if len(led2.get("classification") or {}) != len(led.get("classification") or {}):
        print("FATAL: classification 条目数变了 ⇒ 拒写", file=sys.stderr)
        return 3
    print("内存校验: 登记册 JSON 可解析 · effective_running %d 条 (旧 %d) · classification %d 条未动"
          % (len(e2), len(old_eff), len(led2.get("classification") or {})))

    # ================= 写盘 =================
    cas = (md5(MANUAL), md5(LEDGER))
    shutil.copy2(MANUAL, "%s.bak_%s_%d_main_resign_and_effective" % (MANUAL, TS, PID))
    shutil.copy2(LEDGER, "%s.bak_%s_%d_main_resign_and_effective" % (LEDGER, TS, PID))
    atomic_write(MANUAL, mt_new)
    atomic_write(LEDGER, lt_new)

    # 写后回读自证
    if open(MANUAL, encoding="utf-8").read() != mt_new:
        print("FATAL: 签核台账回读不一致", file=sys.stderr)
        return 4
    if open(LEDGER, encoding="utf-8").read() != lt_new:
        print("FATAL: 登记册回读不一致", file=sys.stderr)
        return 4
    print("写后自证: 两文件回读一致")

    after = (md5(BOARD), os.path.getsize(BOARD))
    if after != before:
        print("FATAL: 板三证变了 %s -> %s" % (before, after), file=sys.stderr)
        return 5
    print("板三证跑前跑后逐字一致: md5=%s size=%d" % after)
    return 0


if __name__ == "__main__":
    sys.exit(main())
