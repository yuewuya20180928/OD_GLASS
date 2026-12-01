#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_probe_20261201_v2_尺子1.py —— ★**沙盒探针**★ (★真盘只读·零写板·零落表★)
干什么:
  复现「V-2 = 1 / arch=2」落表后的【网表侧】状态 ⇒ 跑 `state/check_netlist.py` (尺子1) ⇒ 看它到底哪一项红
  ★**为什么要探**: 2026-12-01 真跑落表器时, 落表后「尺子1 rc=1 · 1 项不通过」但落表器只打了尾 ⇒ 不知道是哪一项
  ★**探针做法**: 沙盒 = 复制落表器自测用的那批文件 ⇒ 在沙盒里把 3 行 ESD 块换上去 + 重生成 ⇒ 再跑尺子1
  ★**真盘一律不动** (★本脚本只读真盘 + 只写沙盒★)
"""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.chdir(ROOT)

SBX = os.path.join(ROOT, "state", ".verify", "probe_v2_20261201")


def main():
    spec = importlib.util.spec_from_file_location("landv", os.path.join(HERE, "land_v_values.py"))
    m = importlib.util.module_from_spec(spec)
    sys.modules["landv"] = m          # ★dataclass 装饰器要能从 sys.modules 找到本模块★
    spec.loader.exec_module(m)

    if os.path.isdir(SBX):
        shutil.rmtree(SBX)
    for rel in m.SELFTEST_FILES + ["state/check_netlist.py"]:
        src = os.path.join(ROOT, rel)
        dst = os.path.join(SBX, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not os.path.exists(src):
            print("★沙盒缺文件 (跳过): %s" % rel)
            continue
        shutil.copy2(src, dst)
    print("★沙盒: %s" % SBX)

    # 1) 读真源 + 换块
    ro = m.v2_read_source(SBX)
    if ro.get("errors"):
        print("★沙盒真源读失败:", ro["errors"][:3])
        return 2
    gp = os.path.join(SBX, "state", "gen_netlist.py")
    txt = open(gp, encoding="utf-8").read()
    old = ro["block"]
    new = m.v2_dual3_block("TPD2EUSB30DRTR", "[官网]")
    if txt.count(old) != 1:
        print("★沙盒里旧块匹配 %d 次 ⇒ 中止" % txt.count(old))
        return 2
    open(gp, "w", encoding="utf-8").write(txt.replace(old, new))
    print("★沙盒: 3 行 ESD 块已换上去 (★真盘未动★)")

    # 2) 重生成
    for g in ("gen_netlist.py", "gen_kicad_net.py", "gen_netlist_pins.py", "gen_bom.py"):
        p = os.path.join(SBX, "state", g)
        r = subprocess.run([sys.executable, p], cwd=SBX, capture_output=True, text=True)
        print("   ★重生成 %s rc=%d %s" % (g, r.returncode, (r.stderr or "")[-200:] if r.returncode else ""))

    # 3) 跑尺子1
    p = os.path.join(SBX, "state", "check_netlist.py")
    r = subprocess.run([sys.executable, p, "--csv", os.path.join(SBX, "HW", "netlist_v1.csv")],
                       cwd=SBX, capture_output=True, text=True)
    print("\n===== 尺子1 (沙盒 · 3 行 ESD 落表后) =====")
    print(r.stdout[-6000:])
    if r.stderr:
        print("STDERR:", r.stderr[-1500:])
    print("rc=%d" % r.returncode)

    # 4) 对照: 沙盒回退成 2 行 (把 note 改回去 + 重生成) ⇒ 尺子1 应绿 ⇒ 证明红是 3 行带来的
    txt2 = open(os.path.join(SBX, "state", "gen_netlist.py"), encoding="utf-8").read()
    open(os.path.join(SBX, "state", "gen_netlist.py"), "w", encoding="utf-8").write(txt2.replace(new, old))
    for g in ("gen_netlist.py", "gen_kicad_net.py", "gen_netlist_pins.py", "gen_bom.py"):
        subprocess.run([sys.executable, os.path.join(SBX, "state", g)], cwd=SBX, capture_output=True, text=True)
    r2 = subprocess.run([sys.executable, p, "--csv", os.path.join(SBX, "HW", "netlist_v1.csv")],
                        cwd=SBX, capture_output=True, text=True)
    print("\n===== 尺子1 (沙盒 · 回退成 2 行) =====")
    print(r2.stdout[-2500:])
    print("rc=%d" % r2.returncode)
    return 0


if __name__ == "__main__":
    sys.exit(main())
