#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""[PRIO] 逐网名对拍 (臂 vs 臂 z 基线) —— 口径与 state/.verify/20261212_0430_main/ad_ae_prio_early_read_0435.txt 同
只读日志, 零写板。输出: 完成数 / 可比数 / 修好 / 弄坏 / 两边都失败 / 净变化。
"""
import re, sys, os, json, time

BASE = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses/logs/iss449"
LINE = re.compile(r"\[\s*PRIO\s*\]\s+(\S+)\s+ok=(True|False)")

def parse(tag):
    p = os.path.join(BASE, tag, "01_arm_route.log")
    out = {}
    order = []
    with open(p, "r", errors="replace") as f:
        for ln in f:
            m = LINE.search(ln)
            if m:
                net, ok = m.group(1), m.group(2) == "True"
                if net not in out:
                    out[net] = ok
                    order.append(net)
    return out, order

def compare(arm_tag, base_tag="iss449f1g_trip020z"):
    a, aorder = parse(arm_tag)
    b, border = parse(base_tag)
    fixed, broke, both_fail, both_ok, cmp_nets = [], [], [], [], []
    for n in aorder:
        if n not in b:
            continue
        cmp_nets.append(n)
        if a[n] and not b[n]:
            fixed.append(n)
        elif (not a[n]) and b[n]:
            broke.append(n)
        elif (not a[n]) and (not b[n]):
            both_fail.append(n)
        else:
            both_ok.append(n)
    return {
        "arm": arm_tag,
        "arm_prio_done": len(aorder),
        "base_prio_done": len(border),
        "comparable": len(cmp_nets),
        "fixed": fixed,
        "broke": broke,
        "both_fail": both_fail,
        "both_ok": both_ok,
        "net": len(fixed) - len(broke),
        "log_mtime": time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(os.path.join(BASE, arm_tag, "01_arm_route.log")))),
        "order": aorder,
    }

if __name__ == "__main__":
    tags = sys.argv[1:] or ["iss449f1g_trip020ad", "iss449f1g_trip020ae"]
    res = []
    for t in tags:
        r = compare(t)
        res.append(r)
        print("=== %s ===" % t)
        print("  [PRIO] 已完成 %d / 基线 %d · 可比 %d · log mtime %s" % (r["arm_prio_done"], r["base_prio_done"], r["comparable"], r["log_mtime"]))
        print("  修好(%d): %s" % (len(r["fixed"]), r["fixed"]))
        print("  弄坏(%d): %s" % (len(r["broke"]), r["broke"]))
        print("  两边都失败(%d): %s" % (len(r["both_fail"]), r["both_fail"]))
        print("  ★净变化 = %+d" % r["net"])
    # 集合A 命中
    SET_A = {"CARRIER_BOARD_EN", "CSI_D0_D3_P", "I2C_B_SCL", "LED_B", "LED_G"}
    for r in res:
        got = [n for n in SET_A if n in r["order"]]
        ok = [n for n in got if n not in r["both_fail"] and n not in r["broke"]]
        print("  ★集合A: 已轮到 %d/5 (顺序位次 %s) · 通 %d/5 -> %s" % (
            len(got), [r["order"].index(n) for n in got if n in r["order"]], len(ok), ok))
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prio_pairwise.json"), "w"), ensure_ascii=False, indent=1)
