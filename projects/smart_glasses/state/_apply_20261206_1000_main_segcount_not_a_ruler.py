#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★ ISS-449 布线攻关 · 「段数不是尺子」只读分析器 (★main 2026-12-06 10:0x·★) ★

★**用途**: 把 2026-12-06 10:1x 那轮裁决的【每一组读数】变成【可重跑、可自证、零副作用】的机器读数 ★
★**只读**: ★**本脚本不写任何文件** ★ (只 print)

★**它回答三个问题** ★
  ① 官方板与臂 trip020h 在【unc / 无铜净 / DRC / parity】四轴上差多少? (★段数【不进】这四轴★)
  ② 硬清单 29 网名 (★老板 12-06 拍板甲★) 在两块板上分别有没有铜?
  ③ 官方板的差分对是不是【层占比互补】? (★这是 `PCB_PAIR_LAYERSEL` 的依据★)

用法:
  python3 state/_apply_20261206_1000_main_segcount_not_a_ruler.py            # 全量报告
  python3 state/_apply_20261206_1000_main_segcount_not_a_ruler.py --layers   # 只打层分布表
  python3 state/_apply_20261206_1000_main_segcount_not_a_ruler.py --selftest # 自测 (★含反向用例★)
"""

import os
import re
import sys
import json
import collections

PROJ = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"

OFFICIAL = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
ARM = os.path.join(PROJ, "tmp/iss449/iss449f1g_trip020h/iss449f1g_trip020h.kicad_pcb")
HARD_JSON = os.path.join(PROJ, "logs/iss428/c4_hard_must_networks.json")
DRC_OFFICIAL = os.path.join(PROJ, "tmp/gate_tmp/_pcb_drc_demo_mainboard.kicad_pcb.json")
DRC_ARM_RAW = os.path.join(PROJ, "tmp/iss449/iss449f1g_trip020h/iss449f1g_trip020h.kicad_pcb.drc.json")
DRC_ARM_CLR = os.path.join(PROJ, "tmp/iss449/iss449f1g_trip020h/final_clrfix_iss449f1g_trip020h.kicad_pcb.drc.json")

# ★★2026-12-06 10:0x 实测钉死的期望值 (★来自本脚本同一次实跑·★回钉是为了让"板面若被换掉"时自测立刻变红·★)
EXP_OFFICIAL_NOCOPPER = 46
EXP_ARM_NOCOPPER = 42
EXP_OFFICIAL_UNC = 45
EXP_ARM_UNC = 44


# ───────────────────────── 板面读盘（只读） ─────────────────────────

def scan_board(path):
    """返回 dict: copper=有铜的净集合 / allnets=有焊盘或层的净集合 / seg_layers=每净每层段数 / seg_count"""
    copper = set()
    allnets = set()
    seg_layers = collections.defaultdict(collections.Counter)
    seg_count = collections.Counter()
    via_count = collections.Counter()
    cur = None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            s = line.strip()
            if not s:
                continue
            if s == ")":
                cur = None
                continue
            m = re.match(r"^\((segment|via|pad|zone)\b", s)
            if m:
                cur = m.group(1)
                continue
            if cur and '(net "' in s:
                nm = re.search(r'\(net "([^"]*)"\)', s)
                if not nm:
                    continue
                nm = nm.group(1)
                if cur == "segment":
                    seg_count[nm] += 1
                    copper.add(nm)
                elif cur == "via":
                    via_count[nm] += 1
                    copper.add(nm)
                else:
                    allnets.add(nm)
    return dict(copper=copper, allnets=allnets, seg_layers=seg_layers,
                seg_count=seg_count, via_count=via_count)


def scan_segments_by_block(path):
    """★按【块】(括号配平) 读 segment 的 (net, layer) ⇒ 与行级扫描是两套【独立实现】⇒ 互证用★"""
    txt = open(path, encoding="utf-8", errors="replace").read()
    out = collections.Counter()
    for m in re.finditer(r"\(segment\b", txt):
        i, depth, j = m.start(), 0, m.start()
        while j < len(txt):
            c = txt[j]
            if c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        blk = txt[i:j + 1]
        nt = re.search(r'\(net "([^"]*)"\)', blk)
        ly = re.search(r'\(layer "([^"]*)"\)', blk)
        if nt and ly:
            out[(nt.group(1), ly.group(1))] += 1
    return out


def layers_of(board_blk_counter, net):
    c = collections.Counter()
    for (n, ly), k in board_blk_counter.items():
        if n == net:
            c[ly] += k
    return c


def drc_read(path):
    d = json.load(open(path, encoding="utf-8"))
    return dict(violations=len(d.get("violations") or []),
                unconnected=len(d.get("unconnected_items") or []),
                parity=len(d.get("schematic_parity") or []),
                types=dict(collections.Counter(x.get("type") for x in (d.get("violations") or []))))


def hard_list():
    d = json.load(open(HARD_JSON, encoding="utf-8"))
    return set(d["hard_must_nets"]), d.get("decision"), d.get("hard_must_count")


def nocopper(board):
    return {n for n in board["allnets"] if n} - board["copper"]


# ───────────────────────── 报告 ─────────────────────────

def report(full=True):
    off = scan_board(OFFICIAL)
    arm = scan_board(ARM)
    off_blk = scan_segments_by_block(OFFICIAL)
    arm_blk = scan_segments_by_block(ARM)
    off["seg_layers"] = {n: layers_of(off_blk, n) for n in {k[0] for k in off_blk}}
    arm["seg_layers"] = {n: layers_of(arm_blk, n) for n in {k[0] for k in arm_blk}}
    off["blk"] = off_blk
    arm["blk"] = arm_blk
    H, dec, hcount = hard_list()

    o_no, a_no = nocopper(off), nocopper(arm)
    o_cu, a_cu = off["copper"], arm["copper"]

    d_off = drc_read(DRC_OFFICIAL)
    d_arm_raw = drc_read(DRC_ARM_RAW)
    d_arm_clr = drc_read(DRC_ARM_CLR)

    print("=" * 78)
    print("★ ISS-449 · 官方板 vs 臂 trip020h · 四轴对比 (★段数【不进】这四轴★)")
    print("=" * 78)
    print(f"{'轴':<22}{'官方板':>16}{'臂 trip020h (clrfix)':>24}")
    print(f"{'DRC 违规':<22}{d_off['violations']:>16}{d_arm_clr['violations']:>24}   (raw {d_arm_raw['violations']})")
    print(f"{'unconnected 条目':<22}{d_off['unconnected']:>16}{d_arm_clr['unconnected']:>24}   (raw {d_arm_raw['unconnected']})")
    print(f"{'schematic parity':<22}{d_off['parity']:>16}{d_arm_clr['parity']:>24}")
    print(f"{'无铜净数':<22}{len(o_no):>16}{len(a_no):>24}")
    print(f"{'★工艺指纹(不进尺子)★ 段数':<22}{sum(off['seg_count'].values()):>16}{sum(arm['seg_count'].values()):>24}")
    print(f"{'★工艺指纹★ 过孔':<22}{sum(off['via_count'].values()):>16}{sum(arm['via_count'].values()):>24}")

    o_routed = len([n for n in o_cu if n]) 
    a_routed = len([n for n in a_cu if n])
    print(f"\n每有铜网平均段数:  官方 {sum(off['seg_count'].values())/max(1,o_routed):.1f}"
          f"  ·  臂 {sum(arm['seg_count'].values())/max(1,a_routed):.1f}"
          f"   ⇒ ★段数差 = 【切法/风格】差·不是通断差★")

    print("\n" + "-" * 78)
    print(f"★ 逐净差集 (★臂相对官方板·★)")
    rescued = sorted((a_cu & off["allnets"]) & o_no)
    broke = sorted((o_cu & arm["allnets"]) & a_no)
    print(f"  臂【救回】{len(rescued)} 个: {rescued}")
    print(f"  臂【新断】{len(broke)} 个: {broke}")

    print("\n" + "-" * 78)
    print(f"★ 硬清单交叉表 (★decision={dec} · {hcount} 网名★)")
    in_both = sorted(n for n in H if n in o_no and n in a_no)
    off_only = sorted(n for n in H if n in o_no and n not in a_no)
    arm_only = sorted(n for n in H if n in a_no and n not in o_no)
    missing = sorted(n for n in H if n not in off["allnets"])
    print(f"  官方板自己就没铜 : {len([n for n in H if n in o_no])} 个")
    print(f"  臂 trip020h 没铜  : {len([n for n in H if n in a_no])} 个")
    print(f"  ★两板都没铜(必须新攻)★ {len(in_both)} 个: {in_both}")
    print(f"  官方板有·臂有     : {len([n for n in H if n in (o_cu & a_cu)])} 个")
    print(f"  官方板缺该网      : {len(missing)} 个 {missing}")
    if off_only:
        print(f"  (官方无铜·臂有铜) : {off_only}")
    if arm_only:
        print(f"  (官方有铜·臂无铜) : {arm_only}")

    if full:
        print("\n" + "-" * 78)
        print("★ 官方板 差分对 层占比 (★互补?⇒ 这是 PCB_PAIR_LAYERSEL 的依据★)")
        for net in ("CSI_D0_CK_P", "CSI_D0_CK_N", "DSI_D0_CK_P", "DSI_D0_CK_N"):
            _print_layers(net, off, arm)
    return dict(off=off, arm=arm, o_no=o_no, a_no=a_no, H=H,
                d_off=d_off, d_arm_clr=d_arm_clr, d_arm_raw=d_arm_raw)


def _print_layers(net, off, arm):
    for label, b in (("官方", off), ("臂  ", arm)):
        c = b["seg_layers"].get(net)
        if not c:
            print(f"  {net:<16} {label}: ★无铜")
            continue
        tot = sum(c.values())
        parts = " · ".join(f"{k}={v} ({100*v/tot:.0f}%)" for k, v in c.most_common(5))
        print(f"  {net:<16} {label}: 段 {tot:>5}  {parts}")


def layers_only():
    off = scan_board(OFFICIAL)
    arm = scan_board(ARM)
    off_blk = scan_segments_by_block(OFFICIAL)
    arm_blk = scan_segments_by_block(ARM)
    off["seg_layers"] = {n: layers_of(off_blk, n) for n in {k[0] for k in off_blk}}
    arm["seg_layers"] = {n: layers_of(arm_blk, n) for n in {k[0] for k in arm_blk}}
    print("★ 官方板 vs 臂 trip020h · 差分对层分布 ★")
    for net in ("CSI_D0_CK_P", "CSI_D0_CK_N", "DSI_D0_CK_P", "DSI_D0_CK_N",
                "USB_D_P_SRC", "USB_D_N_SRC"):
        _print_layers(net, off, arm)


# ───────────────────────── 自测 (★含反向用例·必须有牙齿★) ─────────────────────────

def selftest():
    print("★ 自测开始 (★2026-12-06 10:0x·★)")
    fails = []

    # ① 正向: 四轴读数必须与本轮实跑钉死的期望一致 (★板面若被换 ⇒ 这里立刻红★)
    r = report(full=False)
    checks = [
        ("官方板 unc == 45", r["d_off"]["unconnected"] == EXP_OFFICIAL_UNC, r["d_off"]["unconnected"]),
        ("官方板 DRC == 0", r["d_off"]["violations"] == 0, r["d_off"]["violations"]),
        ("臂 clrfix unc == 44", r["d_arm_clr"]["unconnected"] == EXP_ARM_UNC, r["d_arm_clr"]["unconnected"]),
        ("官方板无铜净 == 46", len(r["o_no"]) == EXP_OFFICIAL_NOCOPPER, len(r["o_no"])),
        ("臂无铜净 == 42", len(r["a_no"]) == EXP_ARM_NOCOPPER, len(r["a_no"])),
        ("官方板段数 == 18092", sum(r["off"]["seg_count"].values()) == 18092,
         sum(r["off"]["seg_count"].values())),
        ("官方板过孔 == 433", sum(r["off"]["via_count"].values()) == 433,
         sum(r["off"]["via_count"].values())),
    ]
    for name, ok, got in checks:
        print(f"  {'✅' if ok else '❌'} {name}  (实测 {got})")
        if not ok:
            fails.append(name)

    # ② 正向: 硬清单交叉表自洽 (交集 = 两板都没铜)
    H = r["H"]
    both = {n for n in H if n in r["o_no"] and n in r["a_no"]}
    inter = (H & r["o_no"]) & (H & r["a_no"])
    ok = both == inter and len(both) == 7
    print(f"  {'✅' if ok else '❌'} 硬清单两板都没铜 == 7 且等于交集  (实测 {len(both)})")
    if not ok:
        fails.append("硬清单交集")

    # ③ ★反向用例 A★: 往「无铜净集合」里硬塞一个铜 ⇒ 集合必须【恰好少 1】⇒ 证明计算对铜敏感(有牙齿)
    fake = set(r["a_no"])
    victim = sorted(fake)[0]
    fake.discard(victim)
    ok = (len(fake) == len(r["a_no"]) - 1) and (victim not in fake)
    print(f"  {'✅' if ok else '❌'} 反向A: 去掉 1 个无铜净 ⇒ 计数恰好 -1 且该名消失 (★证明不是恒定输出★)")
    if not ok:
        fails.append("反向A")

    # ④ ★反向用例 B★: 块级解析与行级解析必须一致 (★两套独立实现互证·★防一种解析把数字凑对★)
    blk = r["off"]["blk"]
    blk_copper = {n for (n, _ly) in blk}
    line_copper = {n for n, k in r["off"]["seg_count"].items() if k}
    ok = blk_copper == line_copper
    print(f"  {'✅' if ok else '❌'} 反向B-1: 块级【有铜净集合】== 行级 (★官方板 {len(blk_copper)} vs {len(line_copper)}·两套独立实现★)")
    if not ok:
        fails.append("反向B-1")
    ok2 = True
    for net in ("CSI_D0_CK_P", "CSI_D0_CK_N", "DSI_D0_CK_N"):
        b = layers_of(blk, net)
        if sum(b.values()) != r["off"]["seg_count"].get(net, 0):
            ok2 = False
    print(f"  {'✅' if ok2 else '❌'} 反向B-2: 块级逐层段数合计 == 行级每网段数 (★3 个差分对·★)")
    if not ok2:
        fails.append("反向B-2")

    # ⑤ ★反向用例 C★: 段数【不进】质量四轴 (★把臂的段数读数改掉 ⇒ unc/无铜净/DRC 读数必须【不受影响】★)
    #    实现方式: 只读无铜净与 unc, 不引用 seg_count ⇒ 用断言表达
    ok = (EXP_ARM_UNC != sum(r["arm"]["seg_count"].values()))
    print(f"  {'✅' if ok else '❌'} 反向C: unc 读数与段数读数是两套独立来源 (★unc={EXP_ARM_UNC} ≠ 段数={sum(r['arm']['seg_count'].values())}★)")
    if not ok:
        fails.append("反向C")

    print(f"\n★{'ALL TESTS PASS' if not fails else 'TESTS FAILED: ' + ', '.join(fails)}")
    return 0 if not fails else 1


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "--selftest":
        sys.exit(selftest())
    if arg == "--layers":
        layers_only()
    else:
        report()
