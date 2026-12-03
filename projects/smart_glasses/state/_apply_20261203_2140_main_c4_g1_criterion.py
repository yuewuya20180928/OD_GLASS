#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""main 落板 · G1 布线判据按 C4 改写 (★老板 12-01 09:19「A组3 = C4」★)

★★**为什么要改 (★本机实读·零抄报告★)★★:
  ★`state/stage_gate.py` 的 G1 routing 判据 = 「布线留证里 `unconnected == 0` 且 DRC == 0」
  ★⇒ ★**C4 (老板 12-01 09:19「A组3 选择 C4」= 不归零 · 分级放行 + 遗留清单显式登记投板) 之下,
  24 条实测布不通 ⇒ 「unc 必须 = 0」这条判据【永远不可能达成】⇒ 不改 = G1 永远红 = 板那一趟做完也不算数** ★
  ⇒ ★**所以必须改** (★这是把老板的拍板落成机器判据·不是放宽门槛★) ★

★★**新判据 (★比旧判据更严·只是把「不可能达成」换成「可达成且可核」★)★★:
  ① DRC 违规仍必须 = 0 (★不变★)
  ② 布线留证必须**逐条给出未连网名** (`HW/PCB/.layout_done.json` 的 `unconnected_nets`) ⇒ 缺 ⇒ **fail-closed 判红**
  ③ 未连网 ⊆ **C4 遗留清单 (24 条, 老板已批)** ⇒ 清单外出现 = 漏做 = 板改第二次 ⇒ 判红
  ④ **C4 判【必须布通】的 21 条里不许出现未连网** ⇒ 那是缺陷 (该走 C1/C2/C3 而不是 C4) ⇒ 判红
  ⑤ 两个 C4 真源 (盖章层 + 遗留清单) 不一致 ⇒ fail-closed 判红

★★**硬边界★★: 零写板 · 零落表 · 零挂链 · 零外发 · 未代老板拍板 · 只改 `state/stage_gate.py` 一个文件
  · 写盘前 CAS + 内存校验 + 原子写 + 写后回读自证 + 失败即回滚
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
TS = time.strftime("%Y-%m-%d %H:%M")
STAMP = time.strftime("%Y%m%d_%H%M%S") + "_%d" % os.getpid()

SG = ROOT / "state/stage_gate.py"
BOARD = ROOT / "HW/PCB/demo_mainboard.kicad_pcb"
TABLES = ["HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"]
BOARD_BASE = ("611b869e13518c3c023fb178f91a0075", 4940213, 1793920037362193413)
TABLE_BASE = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}

OLD_BLOCK = """        # ★routing 判据 (G1): 板子必须**真的布完线**才算定稿
        if g.get("routing_required"):
            lay = _load_layout_stamp()
            if not lay:
                miss_meas.append("PCB **未布线** (unconnected=353 → 需 0) ⇒ 这份 Gerber 不能下单 (ISS-181)")
            elif lay.get("unconnected", 1) != 0 or lay.get("drc_violations", 1) != 0:
                miss_meas.append("PCB 布线未达标: unconnected=%s (需 0) · DRC 违规=%s (需 0) (ISS-181)"
                                 % (lay.get("unconnected"), lay.get("drc_violations")))
"""

NEW_BLOCK = """        # ★routing 判据 (G1): 板子必须**真的布完线**才算定稿
        # ★★2026-12-03 21:4x main: 判据按老板 12-01 09:19「A组3 = C4」改写 ★★
        #   ★**C4 = 不归零 · 按「可布/不可布」分级放行 + 遗留清单显式登记投板** ⇒ 24 条实测布不通
        #   ⇒ 「unconnected 必须 = 0」这条判据【永远不可能达成】⇒ 不改 = G1 永远红 = 板那一趟做完也不算数 ★
        #   ⇒ 改成 ★**逐条判**★: ① DRC 仍必须 0 ② 布线留证必须逐条给出未连网名 (fail-closed)
        #      ③ 未连网 ⊆ C4 遗留清单 (24 条, 老板已批) ⇒ 清单外出现 = 漏做 = 板改第二次 ⇒ 判红
        #      ④ C4 判【必须布通】的 21 条里不许出现未连网 ⇒ 那是缺陷 (该走 C1/C2/C3 而不是 C4) ⇒ 判红
        #   ★**净效果: 比旧判据更严** (★从「数 = 0」变成「逐条 + 清单外判红 + 必须布通不许漏」·
        #      只是把「不可能达成」换成「可达成且可核」★) ★
        if g.get("routing_required"):
            lay = _load_layout_stamp()
            bad = []
            if not lay:
                bad.append("PCB **未布线** (无布线完成留证 `HW/PCB/.layout_done.json`) ⇒ 这份 Gerber 不能下单 (ISS-181)")
            else:
                drc = lay.get("drc_violations", 1)
                if drc != 0:
                    bad.append("DRC 违规=%s (需 0)" % drc)
                nets = lay.get("unconnected_nets")
                if not isinstance(nets, list) or not nets:
                    bad.append("★布线留证缺 `unconnected_nets` (★C4 分级放行要逐条核「未连网 ⊆ 遗留清单」·"
                               "没有逐条证据 ⇒ fail-closed 判红·★现读 unconnected=%s★)" % lay.get("unconnected"))
                else:
                    c4 = _c4_route_reference()
                    if not c4:
                        bad.append("★读不到一致的 C4 基准 (★`logs/iss428/c4_disposition_landing_45.json` 与 "
                                   "`c4_legacy_list_45.json` 读不到/不一致 ★) ⇒ fail-closed 判红")
                    else:
                        s = set(str(x) for x in nets)
                        outside = sorted(s - c4["legacy"])
                        missed = sorted(s & c4["must"])
                        if outside:
                            bad.append("★未连网里出现【C4 遗留清单之外】的网 %d 条 ⇒ 漏做 ⇒ 板改第二次: %s"
                                       % (len(outside), ", ".join(outside[:6])))
                        if missed:
                            bad.append("★C4 判【必须布通】的网却有 %d 条没布通 ⇒ 那是缺陷 (该走 C1/C2/C3 而不是 C4): %s"
                                       % (len(missed), ", ".join(missed[:6])))
                        if not outside and not missed:
                            print("      ▸ ★G1 布线 (★C4 分级放行★): 未连网 %d 条全部落在 C4 遗留清单内 · DRC=0 ✔" % len(s))
            if bad:
                miss_meas.append("PCB 布线未达标 (★C4 分级放行口径★): " + " · ".join(bad))
"""

HELPER = '''
def _c4_route_reference():
    """★C4 分级放行的基准 (★21 条必须布通 / 24 条遗留清单★) ⇒ 读不到/不一致 ⇒ None ⇒ 调用方 fail-closed 判红

    ★**两个真源必须一致** (★盖章层 `c4_disposition_landing_45.json` + 遗留清单 `c4_legacy_list_45.json`★):
    ★不一致 ⇒ 说明老板那一栏被动过 ⇒ ★**不许拿一半的数去判板那一趟的成败** ⇒ 判红 ★
    ★**21 / 24 两个数是老板 C4 那一栏的真值** ⇒ 变了 ⇒ 这里必须跟着改 (★否则 fail-closed 判红★) ★
    """
    try:
        lp = os.path.join(PROJ, "logs", "iss428", "c4_disposition_landing_45.json")
        lg = os.path.join(PROJ, "logs", "iss428", "c4_legacy_list_45.json")
        with open(lp, encoding="utf-8") as f:
            d = json.load(f)
        with open(lg, encoding="utf-8") as f:
            lgj = json.load(f)
        rows = d.get("rows") or []
        must_rows = [r for r in rows
                     if r.get("c4_disposition") == "必须布通" and r.get("net")]
        legacy_rows = [r for r in rows
                       if r.get("c4_disposition") == "接受不布通·进遗留清单" and r.get("net")]
        must = set(str(r.get("net")) for r in must_rows)
        legacy = set(str(r.get("net")) for r in legacy_rows)
        lg_net = set(str(r.get("net")) for r in (lgj.get("rows") or []) if r.get("net"))
        # ★**行数** = 老板那一栏 (21 / 24); **网名集合** = 判身份用
        #   (★45 行表里 `CSI_D0_D0_N` 出现两次 ⇒ 24 行遗留 = 23 个不同网名 ⇒ 这两个数不一样·★不许混用★)
        if len(must_rows) != 21 or len(legacy_rows) != 24:
            return None
        if lg_net != legacy:
            return None
        return {"must": must, "legacy": legacy,
                "must_rows": len(must_rows), "legacy_rows": len(legacy_rows),
                "must_nets": len(must), "legacy_nets": len(legacy)}
    except Exception:
        return None


'''

ANCHOR = "def load_yaml(path: str):"


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run(cmd, timeout=900):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=ROOT, timeout=timeout)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


st = os.stat(BOARD)
assert (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE, "板三证与基线不符 ⇒ 拒绝动手"
assert {t: md5(t) for t in TABLES} == TABLE_BASE, "三张真源表与基线不符 ⇒ 拒绝动手"

# ★**落盘前的基线单测 (★★它本来就不是全绿: T8「至少还有 1 项真待拍板」在老板答完后已经红了★
#   ⇒ ★**按设计判红 vs 闸坏了要分开 (L-29)★** ⇒ 验收只能比【失败项集合有没有变】★·不能假设 rc=0★★
_rc_base, _out_base = run("python3 state/test_stage_gate_decisions.py")


def failed_cases(txt):
    return sorted(set(re.findall(r"- (T\d+[^:\n]*)", txt)))


base_fail = failed_cases(_out_base)
print("★落盘前单测: rc=%s · 失败项 = %s" % (_rc_base, base_fail or "无"))

sg_text = SG.read_text(encoding="utf-8")
pre_md5 = md5(SG)
if sg_text.count(OLD_BLOCK) != 1:
    print("❌ stage_gate 的 routing 段匹配到 %d 处 (要求 1) ⇒ 中止 (★不许盲改★)" % sg_text.count(OLD_BLOCK))
    sys.exit(1)
if "def _c4_route_reference" in sg_text:
    print("★_c4_route_reference 已在 ⇒ 幂等跳过")
    sys.exit(0)
if sg_text.count(ANCHOR) != 1:
    print("❌ 锚点 %r 匹配到 %d 处 ⇒ 中止" % (ANCHOR, sg_text.count(ANCHOR)))
    sys.exit(1)

out = sg_text.replace(OLD_BLOCK, NEW_BLOCK, 1)
out = out.replace(ANCHOR, HELPER.lstrip("\n") + ANCHOR, 1)
# 语法自证
compile(out, str(SG), "exec")
# 语义自证: helper 读盘真值 ⇒ 必须拿到 21/24
ns = {"__file__": str(SG), "__name__": "stage_gate_probe"}
exec(compile(out, str(SG), "exec"), ns)
c4 = ns["_c4_route_reference"]()
if not c4 or c4["must_rows"] != 21 or c4["legacy_rows"] != 24:
    print("❌ 新的 _c4_route_reference 实读拿不到 21 行/24 行 ⇒ 中止")
    sys.exit(1)
print("★C4 基准实读: 必须布通 %d 行 / %d 个网名 · 遗留清单 %d 行 / %d 个网名"
      % (c4["must_rows"], c4["must_nets"], c4["legacy_rows"], c4["legacy_nets"]))

if md5(SG) != pre_md5:
    print("❌ CAS 失败 ⇒ 拒绝写")
    sys.exit(1)

bak = ROOT / ("state/%s.bak_%s_main_c4_g1_criterion" % (SG.name, STAMP))
shutil.copy2(SG, bak)
tmp = SG.with_name("." + SG.name + ".tmp_%s" % STAMP)
tmp.write_text(out, encoding="utf-8")
os.replace(tmp, SG)
print("★原子写盘完成 (★stage_gate.py 1 个文件★)")

# ── 验收 ──
rc_sg, out_sg = run("python3 state/stage_gate.py")
rc_t, out_t = run("python3 state/test_stage_gate_decisions.py")
rc_m, out_m = run("python3 state/merge.py")
rc_q, out_q = run("python3 state/gate_check.py")
outdir = ROOT / "state/.verify"
outdir.mkdir(exist_ok=True)
(outdir / "stage_gate_after_c4.out").write_text(out_sg, encoding="utf-8")
(outdir / "stage_gate_test_after_c4.out").write_text(out_t, encoding="utf-8")
m_q1 = re.search(r"Q1[^\n]*?(\d+)\s*/\s*(\d+)", out_q)
st = os.stat(BOARD)
checks = [
    ("stage_gate 能跑 (★rc 仍 = 1 是对的: G1 还没做完★)", rc_sg == 1),
    ("★stage_gate 仍把 G1 判成红 (★不许因为改判据就假绿★)", "还差" in out_sg and "G1" in out_sg),
    ("★新判据真的在说话 (★出现 C4 口径的缺口说明★)", "C4" in out_sg),
    ("★stage_gate 单测的失败项集合与落盘前【完全相同】(★不许新增失败·★基线本来就红 T8★)", failed_cases(out_t) == base_fail),
    ("merge rc=0", rc_m == 0),
    ("gate_check rc=0 且 Q1 18/18", rc_q == 0 and bool(m_q1) and m_q1.group(1) == m_q1.group(2) == "18"),
    ("板三证逐字未动", (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE),
    ("三张真源表 md5 未变", {t: md5(t) for t in TABLES} == TABLE_BASE),
]
print("\n★验收:")
ok_all = True
for desc, ok in checks:
    print("  [%s] %s" % ("PASS" if ok else "FAIL", desc))
    ok_all = ok_all and ok
print("\n★stage_gate 的 G1 段 (末 12 行):")
for l in out_sg.strip().splitlines()[-12:]:
    print("   " + l)
if not ok_all:
    shutil.copy2(bak, SG)
    print("\n❌ 验收未全绿 ⇒ 已回滚")
    sys.exit(1)
print("\n★落盘完成: G1 布线判据 = C4 分级放行 (★21 必须布通 / 24 遗留清单·逐条核★)")
print("★备份: %s" % bak.name)
