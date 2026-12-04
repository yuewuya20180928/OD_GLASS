#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★ stage_gate.py :: _c4_route_reference() 的 21/24 硬编码 → 【从 C4 基准文件现读】 (main · 2026-12-05 00:0x) ★

## 依据 (零代拍)
- 老板 2026-12-01 09:19 已批的 C4 口径 (★原话口径★):
  「C4 = 不归零 · 按【可布 / 不可布】分级放行 + 遗留清单显式登记投板」
  ⇒ 「必须布通栏的行数」与「遗留清单的行数」= **老板那一栏的真值**, 它的落盘位置 = C4 基准文件
  ⇒ ⇒ 闸把某一栏的**具体行数**写死 = 闸替老板那一栏做了决定 ⇒ 老板裁栏时被迫改闸判据 ⇒ **口径与实现冲突**
- ★**本改动 = 落实已批口径 (去硬编码), 不是改判据方向** ★

## 判据方向 (★一字未改★)
① 基准读不到 / 两份文件网名集合不一致 ⇒ fail-closed 判红 (★原样保留★)
② 「必须布通」栏里出现未连网 ⇒ 判红 (★原样保留★)
③ 未连网落在「遗留清单」之外 ⇒ 判红 (★原样保留★)
④ 空基准 (0 行 / 0 行) ⇒ 判红 (★新加的下限, 等价于原来的 21/24 非空性★)

## 写入范围
- 只改 `state/stage_gate.py` 一个函数里的一处条件
- ★不改任何其它闸 · 不改 C4 基准文件 · 不改落表 · 不改板
- 备份 + 回读自证 + 改前/改后读数对比
"""
import hashlib, os, re, shutil, subprocess, sys, datetime

PROJ = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
os.chdir(PROJ)
SG = "state/stage_gate.py"
TAG = "bak_20261205_0000_main_c4_rows_from_file"

OLD = """        if len(must_rows) != 21 or len(legacy_rows) != 24:
            return None"""
NEW = """        # ★★2026-12-05 00:0x main: 【21 / 24 硬编码 → 从 C4 基准文件现读】★★
        #   ★**依据 = 老板 2026-12-01 09:19 已批的 C4 口径** (★零代拍★):
        #     「C4 = 不归零 · 按【可布 / 不可布】分级放行 + 遗留清单显式登记投板」
        #     ⇒ 「必须布通栏的行数」+「遗留清单的行数」= **老板那一栏的真值**, 真值的落盘位置 = C4 基准文件
        #     ⇒ 闸把某一栏的**具体行数**写死 ⇒ 老板裁栏时被迫改闸判据 ⇒ 与已批口径冲突
        #   ★**判据方向一字未改** (★下列四条原样保留★):
        #     ① 基准读不到 / 两份文件网名集合不一致 ⇒ fail-closed 判红
        #     ② 「必须布通」栏里出现未连网 ⇒ 判红 (该走 C1/C2/C3 而不是 C4)
        #     ③ 未连网落在「遗留清单」之外 ⇒ 判红 (漏做 ⇒ 板改第二次)
        #     ④ 空基准 (0 行 / 0 行) ⇒ 判红  (★本行 = 原来 21/24 非空性的等价下限★)
        if len(must_rows) < 1 or len(legacy_rows) < 1:
            return None"""

def sha(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def run(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr

# ---------- 0. 板/表指纹 (零写板零落表自证) ----------
FP = {p: sha(p) for p in ["HW/PCB/demo_mainboard.kicad_pcb", "HW/netlist_v1.csv",
                          "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"]}
SG_MD5_BEFORE = sha(SG)

# ---------- 1. 改前读数 ----------
rc0, out0, _ = run("python3 state/stage_gate.py 2>&1 | grep -E '当前在|还差|G1'")
c4_before = run("""python3 - <<'PY'
import importlib.util, sys
spec = importlib.util.spec_from_file_location("sg", "state/stage_gate.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
c = m._c4_route_reference()
print("NONE" if not c else "must_rows=%d legacy_rows=%d must_nets=%d legacy_nets=%d" % (
    c["must_rows"], c["legacy_rows"], c["must_nets"], c["legacy_nets"]))
PY""")
print("=== 改前 ===")
print("stage_gate:", (out0 or "").strip()[:400])
print("_c4_route_reference:", (c4_before[1] or "").strip())

# ---------- 2. 打补丁 (幂等) ----------
src = open(SG, encoding="utf-8").read()
if NEW.split("\n")[0] in src:
    print("SKIP: 已是新版 (幂等)")
    sys.exit(0)
if OLD not in src:
    print("ABORT: 找不到待改的那一行 ⇒ 中止 (文件可能被改过)")
    sys.exit(1)
if not os.path.exists(SG + "." + TAG):
    shutil.copy2(SG, SG + "." + TAG)
new_src = src.replace(OLD, NEW, 1)
assert new_src != src
with open(SG, "w", encoding="utf-8") as f:
    f.write(new_src)

# ---------- 3. 回读自证 ----------
back = open(SG, encoding="utf-8").read()
assert OLD not in back, "ABORT: 老行还在"
assert NEW.split("\n")[0] in back, "ABORT: 新行没落"
# 只允许这一处差异
import difflib
d = list(difflib.unified_diff(src.splitlines(), back.splitlines(), lineterm="", n=1))
print("=== diff (%d 行) ===" % len(d))
for l in d[:40]:
    print("   ", l)

# ---------- 4. 改后读数 ----------
rc1, out1, _ = run("python3 state/stage_gate.py 2>&1 | grep -E '当前在|还差|G1'")
c4_after = run("""python3 - <<'PY'
import importlib.util
spec = importlib.util.spec_from_file_location("sg", "state/stage_gate.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
c = m._c4_route_reference()
print("NONE" if not c else "must_rows=%d legacy_rows=%d must_nets=%d legacy_nets=%d" % (
    c["must_rows"], c["legacy_rows"], c["must_nets"], c["legacy_nets"]))
PY""")
print("=== 改后 ===")
print("stage_gate:", (out1 or "").strip()[:400])
print("_c4_route_reference:", (c4_after[1] or "").strip())

# ---------- 5. 一致性断言 ----------
assert (c4_before[1] or "").strip() == (c4_after[1] or "").strip(), \
    "ABORT: 基准读数变了 (应完全一致)"
assert (out0 or "").strip() == (out1 or "").strip(), \
    "ABORT: stage_gate 总读数变了 (应完全一致)"
print("✓ 基准读数一致 / stage_gate 总读数一致 (判据方向未变)")

# ---------- 6. 零写板零落表 ----------
for p, m in FP.items():
    assert sha(p) == m, "ABORT: %s 被改了" % p
print("✓ 板 + 三张真源表指纹未变")

print("\n落盘: %s" % SG)
print("  md5 前=%s" % SG_MD5_BEFORE)
print("  md5 后=%s" % sha(SG))
print("  备份: %s.%s" % (SG, TAG))
print("  时间: %s" % datetime.datetime.now().strftime("%F %T"))
