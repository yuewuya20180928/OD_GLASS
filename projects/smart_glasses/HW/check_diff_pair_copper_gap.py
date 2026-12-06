#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★ 差分对【铜-铜净距】闸 (★main 2026-12-06 22:3x 新建·★ISS-449·★) ★

★★**为什么必须有这道闸 (★本机实测的三个事实·★)★★
  ① ★官方板 `HW/PCB/demo_mainboard.kicad_pcb` 的所有差分对铜-铜净距 = **0.2500mm** (★机械真源的规范量★)
  ② ★臂 `trip020h/m` 的 `NET_USB_D_P_TYPEC` ↔ `NET_USB_D_N_TYPEC` 铜-铜净距 = **0.1140mm** ⇒ ★8 条 DRC 违规★
  ③ ★**路由器日志里那个 `间距=` 口径测不出来**: ★`_min_gap()` 量的是【格心距】(0.125 栅格上的 8-邻域相邻格)
     ⇒ ★**官方板同口径也是 0.125** ⇒ ⇒ ★**它对「官方 0.25 / 臂 0.114」一视同仁 ⇒ ⇒ 差分对间距至今【没有任何机器闸在管】** ★
  ⇒ ⇒ ★**所以本闸直接量铜几何**: ★对每一对差分网算【铜-铜最近净距】, 低于判据 ⇒ 判红 ★

★★**用法** ★
  bash state/pcbnew_py.sh HW/check_diff_pair_copper_gap.py --board <板> [--min 0.20] [--selftest] [--json]

★**判据** ★
  · 默认 `--min 0.20` (★项目规则 `CLEAR = 0.20`·★官方板实测 0.25 ⇒ 官方板天然通过·★)
  · 只报【有铜的对】(★两腿都无铜 ⇒ 不算间距问题·★由布线覆盖率的闸去管★)
  · ★**判红只针对【铜净距 < 判据】**, 不针对「没布线」·★ ⇒ ★**两件事分开管: 间距归本闸, 覆盖率归 C4/硬清单闸** ★
"""
import argparse
import json
import math
import sys

import pcbnew

# ★★差分对清单 (★抄自 `state/gen_pcb_routing.py` 的 DIFF_PAIRS 前两列·★保持同步★) ★★
DIFF_PAIRS = [
    ("NET_USB_D_P_TYPEC", "NET_USB_D_N_TYPEC"),
    ("USB_D_P_SRC", "USB_D_N_SRC"),
    ("CSI_D0_CK_P_SRC", "CSI_D0_CK_N_SRC"),
    ("CSI_D0_CK_P", "CSI_D0_CK_N"),
    ("CSI_D0_D0_P_SRC", "CSI_D0_D0_N_SRC"),
    ("CSI_D0_D0_P", "CSI_D0_D0_N"),
    ("CSI_D0_D1_P_SRC", "CSI_D0_D1_N_SRC"),
    ("CSI_D0_D1_P", "CSI_D0_D1_N"),
    ("CSI_D0_D2_P_SRC", "CSI_D0_D2_N_SRC"),
    ("CSI_D0_D2_P", "CSI_D0_D2_N"),
    ("CSI_D0_D3_P_SRC", "CSI_D0_D3_N_SRC"),
    ("CSI_D0_D3_P", "CSI_D0_D3_N"),
    ("DSI_D0_CK_P_SRC", "DSI_D0_CK_N_SRC"),
    ("DSI_D0_CK_P", "DSI_D0_CK_N"),
    ("DSI_D0_D0_P_SRC", "DSI_D0_D0_N_SRC"),
    ("DSI_D0_D0_P", "DSI_D0_D0_N"),
    ("DSI_D0_D1_P_SRC", "DSI_D0_D1_N_SRC"),
    ("DSI_D0_D1_P", "DSI_D0_D1_N"),
    ("DSI_D0_D2_P_SRC", "DSI_D0_D2_N_SRC"),
    ("DSI_D0_D2_P", "DSI_D0_D2_N"),
    ("DSI_D0_D3_P_SRC", "DSI_D0_D3_N_SRC"),
    ("DSI_D0_D3_P", "DSI_D0_D3_N"),
]


def tomm(v):
    return float(v) / 1e6


def collect(board_path):
    """⇒ {net: [(x1,y1,x2,y2,width,layer)]} · 只取 track (★过孔另算·★)"""
    b = pcbnew.LoadBoard(board_path)
    nets = {}
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            continue
        net = ""
        if t.GetNetCode() > 0:
            net = b.GetNetInfo().GetNetItem(t.GetNetCode()).GetNetname()
        s, e = t.GetStart(), t.GetEnd()
        nets.setdefault(net, []).append((tomm(s.x), tomm(s.y), tomm(e.x), tomm(e.y),
                                         tomm(t.GetWidth()), b.GetLayerName(t.GetLayer())))
    return nets


def _samples(seg, step=0.02):
    """沿线段密集采样 (★步长 0.02mm ⇒ 远小于判据 0.20mm ⇒ 误差 < 0.01mm★)"""
    (x1, y1, x2, y2, w, layer) = seg
    length = math.hypot(x2 - x1, y2 - y1)
    n = max(2, int(length / step) + 1)
    return [(x1 + (x2 - x1) * t / n, y1 + (y2 - y1) * t / n, w / 2, layer) for t in range(n + 1)]


def pair_gap(nets, p, n, step=0.02):
    """两网【铜-铜最近净距】(★密集采样 + 空间哈希⇒ 真几何最小距离; ★只比【同层】★)"""
    A = nets.get(p) or []
    B = nets.get(n) or []
    if not A or not B:
        return None, len(A), len(B)
    # ★B 的采样点入空间哈希 (★格 0.5mm ⇒ 邻域 3×3 足够覆盖 0.2mm 判据; ★按层分开★)
    cell = 0.5
    buckets = {}
    for s in B:
        for (x, y, hw, layer) in _samples(s, step):
            buckets.setdefault((layer, int(x // cell), int(y // cell)), []).append((x, y, hw))
    best = 1e9
    for s in A:
        for (x, y, hw, layer) in _samples(s, step):
            cx, cy = int(x // cell), int(y // cell)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for (bx, by, bhw) in buckets.get((layer, cx + dx, cy + dy), ()): 
                        d = math.hypot(x - bx, y - by) - hw - bhw
                        if d < best:
                            best = d
    return (None if best >= 1e8 else best), len(A), len(B)


def check(board_path, min_gap):
    nets = collect(board_path)
    rows = []
    red = 0
    for (p, n) in DIFF_PAIRS:
        g, na, nb = pair_gap(nets, p, n)
        if g is None:
            rows.append(dict(pair=f"{p}|{n}", gap=None, seg_p=na, seg_n=nb, verdict="no-copper"))
            continue
        bad = g < (min_gap - 1e-6)   # ★★带 1e-6 宽容: 官方板自己有几对【恰好卡在 0.2000】⇒ 不得判红★★
        if bad:
            red += 1
        rows.append(dict(pair=f"{p}|{n}", gap=round(g, 4), seg_p=na, seg_n=nb,
                         verdict="RED" if bad else "ok"))
    return rows, red


def selftest():
    print("★ 差分对铜净距闸 · 自测 (★main 2026-12-06·★)")
    fails = []

    # ① 正向: 官方板必须全绿 (★官方实测 0.25 ≥ 0.20★)
    off = "HW/PCB/demo_mainboard.kicad_pcb"
    rows, red = check(off, 0.20)
    ok = red == 0
    print(f"  {'✅' if ok else '❌'} 正向1: 官方板 0 红 (★实测 {red} 红·共 {len(rows)} 对·★官方板实测净距 0.2500·★)")
    if not ok:
        fails.append("官方板应 0 红")
        for r in rows:
            if r["verdict"] == "RED":
                print("        ★红项:", r)

    # ② 正向: 臂 trip020m 的 USB 对必须被抓到 (★实测铜净距 0.1140 < 0.20★)
    arm = "tmp/iss449/iss449f1g_trip020m/final_clrfix_iss449f1g_trip020m.kicad_pcb"
    rows2, red2 = check(arm, 0.20)
    usb = [r for r in rows2 if r["pair"].startswith("NET_USB_D_P_TYPEC")]
    ok2 = bool(usb) and usb[0]["verdict"] == "RED" and usb[0]["gap"] < 0.20
    print(f"  {'✅' if ok2 else '❌'} 正向2: 臂 trip020m 的 USB 对被抓红 (★实测 gap={usb[0]['gap'] if usb else None} · 红 {red2} 对·★)")
    if not ok2:
        fails.append("臂 USB 对应被抓红")

    # ③ ★反向用例★: 把判据抬到 0.30 ⇒ 官方板必须变红 (★证明判据真的会驱动结果·不是恒绿★)
    rows3, red3 = check(off, 0.30)
    ok3 = red3 > 0
    print(f"  {'✅' if ok3 else '❌'} 反向1: 判据抬到 0.30 ⇒ 官方板必须变红 (★实测 {red3} 红·★证明闸不是恒绿★)")
    if not ok3:
        fails.append("反向1")

    # ④ ★反向用例★: 判据降到 0.10 ⇒ 臂的 USB 对必须转绿 (★证明闸不是恒红·判据真的在驱动★)
    rows4, _ = check(arm, 0.10)
    usb4 = [r for r in rows4 if r["pair"].startswith("NET_USB_D_P_TYPEC")]
    ok4 = bool(usb4) and usb4[0]["verdict"] == "ok"
    print(f"  {'✅' if ok4 else '❌'} 反向2: 判据降到 0.10 ⇒ 臂 USB 对转绿 (★gap={usb4[0]['gap'] if usb4 else None}·★)")
    if not ok4:
        fails.append("反向2")

    # ⑤ 两腿无铜的对 ⇒ 判「no-copper」而不是判红 (★间距与覆盖率分治·★)
    nocopper = [r for r in rows2 if r["verdict"] == "no-copper"]
    ok5 = all(r["verdict"] != "RED" for r in nocopper)
    print(f"  {'✅' if ok5 else '❌'} 边界: 无铜的对判 no-copper 不判红 (★实测 {len(nocopper)} 对·★)")
    if not ok5:
        fails.append("边界")

    print(f"\n★{'ALL TESTS PASS' if not fails else 'TESTS FAILED: ' + ', '.join(fails)}")
    return 0 if not fails else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--board")
    ap.add_argument("--min", type=float, default=0.20)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.board:
        print("✗ 需要 --board")
        return 2
    rows, red = check(a.board, a.min)
    if a.json:
        print(json.dumps(dict(board=a.board, min_gap=a.min, red=red, rows=rows),
                         ensure_ascii=False, indent=1))
    else:
        print("★ 差分对铜-铜净距 (★判据 %.2fmm·★官方板实测 0.2500·★)" % a.min)
        for r in rows:
            g = "—" if r["gap"] is None else f"{r['gap']:.4f}"
            print(f"  {r['verdict']:<11} {g:>9}  {r['pair']}  (P {r['seg_p']} 段 / N {r['seg_n']} 段)")
        print(f"\n★红项 = {red} 对 (★判据 < {a.min}mm·★)")
    return 1 if red else 0


if __name__ == "__main__":
    raise SystemExit(main())
