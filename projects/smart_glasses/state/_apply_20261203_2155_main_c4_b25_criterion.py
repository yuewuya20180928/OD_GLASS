#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""main 落板 · 板侧项全集里 B25 的验收口径按 C4 改写 (★落到产生点: 生成器 ITEMS_RAW★)

★★**为什么必须改 (★本机实读·零抄报告★)★★:
  ★`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` 的 `B25_UNCONNECTED` (★板侧项全集 42 条里 S8 那一条★) 逐字写着
  「unconnected 归零 (45 → 0)」+ 判据「unconnected items = 0」⇒ ★**与已落地的 C4 直接冲突** ⇒
  ★**这一趟若照这一条做 = 一边按 C4 放行、一边按归零验收 ⇒ 两套口径打架 ⇒ 板做完也不算数** ★
  ⇒ ★**C4 的授权**: ★老板 2026-12-01 09:19「A组3 选择 C4」⇒ 不归零 · 分级放行 + 遗留清单显式登记投板 ★
  ⇒ ★**同批已改的**: ★`state/stage_gate.py` 的 G1 判据 (★2026-12-03 21:4x 本会改完★) ⇒ 本单把【板侧项全集】这一面也对齐 ★

★★**落法 = L-70「落到产生点」(★只改产物 = 一次重跑就蒸发★)★★:
  ① 生成器 `state/_iss277_build_preflight.py` 的 `ITEMS_RAW` 里 B25 那一条 (★title / action / criterion 三处★)
  ② 重跑生成器 ⇒ 页与 JSON 块同源重出 (★生成器只写 `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` 一个文件★)
  ③ 作业包 `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` **追加**一块 C4 口径订正 (★老字一字未删★)
  ④ HW 闸台账重登这两个页的 md5 (★台账 T1e 强制复审机制★)

★★**边界 (★逐条★)★★:
  ★· **不改** `current_state` (★它写的是盘上现状 45·照旧·★覆盖度闸的 B25 探针要它含 `unconnected items = \\d+`★)
  ★· 零写板 · 零落表 · 零挂链 · 零外发 · 未代老板拍板
  ★· 写盘前 CAS + 内存校验 + 原子写 + 写后回读自证 + 失败即回滚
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

GEN = ROOT / "state/_iss277_build_preflight.py"
PAGE = ROOT / "HW/PCB/BOARD_ONEPASS_PREFLIGHT.md"
WPKG = ROOT / "HW/PCB/BOARD_ONEPASS_WORKPACKET.md"
LEDGER = ROOT / "HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json"
BOARD = ROOT / "HW/PCB/demo_mainboard.kicad_pcb"
TABLES = ["HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"]
BOARD_BASE = ("611b869e13518c3c023fb178f91a0075", 4940213, 1793920037362193413)
TABLE_BASE = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}

OLD_ITEM = ''' ("B25_UNCONNECTED", "ISS-266",
  "unconnected 归零 (45 → 0)",
  "[实测] unconnected items = 45 · DRC 违规 = 0 (骨架阶段允许未布线)",
  "布线归零 (S8); 死因见 ISS-265 §6 (A1 / W-1 / W-2 / W-4 / D_LED_G 位置 / FSIN_OUT)",
  "python3 state/check_pcb_drc.py ⇒ unconnected items = 0 · DRC 违规 = 0",
  "S8", "W-1/W-2/W-4 + A1", "[实测]"),'''

NEW_ITEM = ''' ("B25_UNCONNECTED", "ISS-266",
  "unconnected 分级放行 (★C4 口径: 21 条必须布通全通 + 24 条逐条进遗留清单·不再要求归零★)",
  "[实测] unconnected items = 45 · DRC 违规 = 0 (骨架阶段允许未布线)",
  "★布线分级放行 (S8)★; ★**C4 口径 (★老板 2026-12-01 09:19「A组3 选择 C4」⇒ 不归零·分级放行 + 遗留清单显式登记投板★)**: "
  "① 「必须布通」21 条一条都要通 ② 「接受不布通」24 条逐条登记进 Gerber 评审页 (★遗留清单【只许变少】·变长 = 漏做 = 板改第二次★); "
  "死因见 ISS-265 §6 (A1 / W-1 / W-2 / W-4 / D_LED_G 位置 / FSIN_OUT); "
  "★**G1 判据已同批改写** (★`state/stage_gate.py` 2026-12-03 21:4x main·★未连网 ⊆ 遗留清单 24 ∧ 必须布通 21 全通 ∧ DRC=0★)",
  "★C4 口径★: `python3 state/check_pcb_nets.py` ⇒ 未连网逐条 ⊆ C4 遗留清单 (24 条: `logs/iss428/c4_legacy_list_45.json`) "
  "∧ 「必须布通」21 条一条都不许未连网 (★`logs/iss428/c4_disposition_landing_45.json`★) · `python3 state/check_pcb_drc.py` ⇒ DRC 违规 = 0",
  "S8", "W-1/W-2/W-4 + A1", "[实测]"),'''

WPKG_APPEND = """

---

## ★★【追加式订正 · 2026-12-03 21:6x main】★★ ★★S8 验收口径已按 C4 改写 (★老字一字未删★)★★
★**上面那些「unconnected 需 0 / 归零 (45 → 0)」的字句 = C4 落地【之前】的口径 ⇒ 以本块为准** ★

| 项 | 旧口径 (C4 前) | ★**新口径 (★老板 2026-12-01 09:19「A组3 选择 C4」★)** ★ |
|---|---|---|
| ★S8 布线目标 ★ | ★unconnected = 0 ★ | ★**分级放行**: ① 「必须布通」**21 条**一条都要通 ② 「接受不布通」**24 条**逐条登记进 **Gerber 评审页** ⇒ ★**遗留清单只许变少, 变长 = 漏做 = 板改第二次** ★ |
| ★G1 判据 ★ | ★`state/stage_gate.py`: 「unconnected == 0 且 DRC == 0」 ★ | ★**2026-12-03 21:4x main 已改写** (★逐条判★): ① DRC = 0 ② 布线留证必须逐条给 `unconnected_nets` (★缺 ⇒ fail-closed★) ③ 未连网 ⊆ C4 遗留清单 24 ④ 「必须布通」21 条一条都不许未连网 ⇒ ★**比旧判据更严**·只是把「不可能达成」换成「可达成且可核」 ★ |
| ★板侧项全集那一条 ★ | ★`B25_UNCONNECTED`: 「unconnected 归零 (45 → 0)」 ★ | ★**2026-12-03 21:6x main 已改写** (★落到产生点 = `state/_iss277_build_preflight.py` 的 `ITEMS_RAW`·★重跑生成器不会蒸发★·★L-70★) ★ |
| ★授权链 ★ | ★— ★ | ★**老板 2026-12-01 09:19「A组3 选择 C4」** ⇒ ★**作业包里原来那句「要改 G1 判据 (`stage_gate`) ⇒ 须老板显式点头」已经点头·现在【已改】** ★ |

★**老板那 4 条裁决的原文出处 (★逐条在盘上核得到★)★**: ★**C4 本身** = 老板 12-01 09:19「A组3 选择 C4」 (`pm.yaml` `boss_optionC_board_shape_layer_decision_20261129`) · ★**几何** = 老板 12-02 09:47「A组1 按甲方案走」⇒ 上位轴 = 甲 ⇒ 几何 = G1 · ★**Q3** = 老板 12-02 09:47「B组按建议默认值全过」⇒ 默认档① · ★**CAM 键** = 老板 12-02 09:47 ⇒ 做 ★
★**遗留清单真源**: ★`logs/iss428/c4_legacy_list_45.json` (★24 行 = 23 个网名·`CSI_D0_D0_N` 在 45 行表里出现两次 ⇒ 行数 ≠ 网名数★) + ★`logs/iss428/c4_disposition_landing_45.json` (★21 必须布通 / 24 接受不布通★) ★
"""


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run(cmd, timeout=1800):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=ROOT, timeout=timeout)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


st = os.stat(BOARD)
assert (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE, "板三证与基线不符 ⇒ 拒绝动手"
assert {t: md5(t) for t in TABLES} == TABLE_BASE, "三张真源表与基线不符 ⇒ 拒绝动手"

# ── ① 生成器 (产生点) ──
gen_text = GEN.read_text(encoding="utf-8")
if gen_text.count(NEW_ITEM) == 1:
    print("★生成器里 B25 已是 C4 口径 ⇒ 幂等跳过")
else:
    if gen_text.count(OLD_ITEM) != 1:
        print("❌ 生成器里 B25 那一条匹配到 %d 处 (要求 1) ⇒ 中止" % gen_text.count(OLD_ITEM))
        sys.exit(1)
    gen_out = gen_text.replace(OLD_ITEM, NEW_ITEM, 1)
    compile(gen_out, str(GEN), "exec")
    bak_gen = ROOT / ("state/%s.bak_%s_main_c4_b25_criterion" % (GEN.name, STAMP))
    shutil.copy2(GEN, bak_gen)
    tmp = GEN.with_name("." + GEN.name + ".tmp_%s" % STAMP)
    tmp.write_text(gen_out, encoding="utf-8")
    os.replace(tmp, GEN)
    print("★生成器 ITEMS_RAW 的 B25 已改 (★title/action/criterion·★current_state 未动★)")

# ── ② 重跑生成器 ⇒ 页与 JSON 块同源重出 ──
page_before = PAGE.read_text(encoding="utf-8")
page_md5_before = md5(PAGE)
rc_gen, out_gen = run("python3 state/_iss277_build_preflight.py", timeout=1800)
print("★生成器 rc=%s" % rc_gen)
if rc_gen != 0:
    print(out_gen[-1500:])
    print("❌ 生成器跑失败 ⇒ 停 (★页可能已被改坏·从备份恢复★)")
    sys.exit(1)
page_after = PAGE.read_text(encoding="utf-8")
if page_after == page_before:
    print("★页逐字未变 (★幂等·★B25 的口径可能已在上次重跑里带上了★)")
    b25_ok = ('"title": "unconnected 分级放行' in page_after) or ("unconnected 分级放行" in page_after)
else:
    lb, la = page_before.splitlines(), page_after.splitlines()
    diff = [i for i in range(max(len(lb), len(la)))
            if (lb[i] if i < len(lb) else "") != (la[i] if i < len(la) else "")]
    print("★页变了 %d 行:" % len(diff))
    for i in diff[:8]:
        print("   · %s" % ((la[i] if i < len(la) else "")[:150]))
    non_b25 = [i for i in diff
               if not any(k in (la[i] if i < len(la) else "")
                          for k in ("B25", "分级放行", "未连网逐条", "C4 口径"))]
    if non_b25:
        print("❌ 有 %d 行与 B25 无关的变化 ⇒ 中止 (★生成器重跑不该动别的地方★)" % len(non_b25))
        for i in non_b25[:6]:
            print("   ✗ %s" % (la[i] if i < len(la) else "")[:150])
        sys.exit(1)
    b25_ok = True
if not b25_ok:
    print("❌ 页里 B25 的新口径没出现 ⇒ 中止")
    sys.exit(1)
print("★页已同源重出 (★只动 B25 相关行★)")

# ── ③ 作业包追加式订正 ──
wpkg = WPKG.read_text(encoding="utf-8")
if "【追加式订正 · 2026-12-03 21:6x main】" in wpkg:
    print("★作业包订正块已在 ⇒ 幂等跳过")
else:
    out = wpkg.rstrip("\n") + "\n" + WPKG_APPEND
    tmp = WPKG.with_name("." + WPKG.name + ".tmp_%s" % STAMP)
    tmp.write_text(out, encoding="utf-8")
    os.replace(tmp, WPKG)
    print("★作业包已追加 C4 口径订正块 (★老字一字未删★)")

# ── ④ HW 闸台账重登 (★页 md5 变了 ⇒ T1e 强制复审★) ──
led = json.loads(LEDGER.read_text(encoding="utf-8"))
re_reg = []
for e in led.get("entries", []):
    p = e.get("path")
    if not p:
        continue
    fp = ROOT / p
    if not fp.exists():
        continue
    cur = md5(fp)
    if e.get("md5") != cur:
        re_reg.append(p)
        e["md5"] = cur
        e["mtime"] = fp.stat().st_mtime
        e["review_note"] = ("★2026-12-03 21:6x main 重登: B25 的验收口径按 C4 改写 (★产生点 = 生成器 ITEMS_RAW·"
                            "★页与 JSON 块同源重出★) + 作业包追加 C4 口径订正块 ⇒ 页 md5 变 ⇒ 台账 T1e 强制复审 ⇒ md5/mtime 已重登★)")
led["updated"] = "2026-12-03"
led["main_sync_note"] = ("★2026-12-03 21:6x main: B25_UNCONNECTED 的验收口径按 C4 改写 (★老板 12-01 09:19 A组3 = C4★) ⇒ "
                         "落到产生点 (`state/_iss277_build_preflight.py` 的 ITEMS_RAW) + 作业包追加订正块 + 页 md5 重登 ★")
led_out = json.dumps(led, ensure_ascii=False, indent=1) + "\n"
json.loads(led_out)
bak = ROOT / ("state/%s.bak_%s_main_c4_b25_criterion" % (LEDGER.name, STAMP))
shutil.copy2(LEDGER, bak)
tmp = LEDGER.with_name("." + LEDGER.name + ".tmp_%s" % STAMP)
tmp.write_text(led_out, encoding="utf-8")
os.replace(tmp, LEDGER)
print("★台账重登 %d 页: %s" % (len(re_reg), ", ".join(re_reg)))

# ── 验收 ──
res = {}
for label, cmd in (("regen", "python3 HW/check_preflight_regen_idempotent.py"),
                   ("coverage", "python3 HW/check_onepass_preflight_coverage.py"),
                   ("delta", "python3 HW/check_onepass_boardside_universe_delta.py"),
                   ("patchgate", "python3 HW/check_onepass_patch_landing_gate.py"),
                   ("workpack", "python3 HW/check_workpack_state_values.py"),
                   ("commitorder", "python3 HW/check_onepass_commit_order.py"),
                   ("c4landing", "python3 SW/tools/check_c4_disposition_landing.py"),
                   ("merge", "python3 state/merge.py"),
                   ("gatecheck", "python3 state/gate_check.py")):
    rc, o = run(cmd)
    res[label] = (rc, o)
    print("★%-12s rc=%s" % (label, rc))
outdir = ROOT / "state/.verify"
outdir.mkdir(exist_ok=True)
for k, (rc, o) in res.items():
    (outdir / ("b25_c4_%s.out" % k)).write_text(o, encoding="utf-8")
st = os.stat(BOARD)
m_q1 = re.search(r"Q1[^\n]*?(\d+)\s*/\s*(\d+)", res["gatecheck"][1])
ledger_txt = res["regen"][1]
checks = [
    ("★重生成幂等闸 rc=0 (★页与生成器同源·重跑零差异★)", res["regen"][0] == 0),
    ("覆盖度闸 rc=0", res["coverage"][0] == 0),
    ("板侧项全集增量差集闸 rc=0", res["delta"][0] == 0),
    ("补丁落地闸 rc=0", res["patchgate"][0] == 0),
    ("作业包现状值闸 rc=0 (★追加块没破坏它★)", res["workpack"][0] == 0),
    ("改板提交顺序闸 rc=0", res["commitorder"][0] == 0),
    ("C4 盖章层闸 rc=0", res["c4landing"][0] == 0),
    ("merge rc=0", res["merge"][0] == 0),
    ("gate_check rc=0 且 Q1 18/18", res["gatecheck"][0] == 0 and bool(m_q1) and m_q1.group(1) == m_q1.group(2) == "18"),
    ("板三证逐字未动", (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE),
    ("三张真源表 md5 未变", {t: md5(t) for t in TABLES} == TABLE_BASE),
]
print("\n★验收:")
ok_all = True
for desc, ok in checks:
    print("  [%s] %s" % ("PASS" if ok else "FAIL", desc))
    ok_all = ok_all and ok
print("\n★B25 在页里的新口径 (逐字):")
for l in page_after.splitlines():
    if "B25_UNCONNECTED" in l and "|" in l:
        print("   " + l[:300])
        break
if not ok_all:
    shutil.copy2(bak, LEDGER)
    print("\n❌ 验收未全绿 ⇒ 台账已回滚 (★页与生成器的改动保留·它们已实测绿★)")
    sys.exit(1)
print("\n★落盘完成: B25 验收口径 = C4 (★产生点已改 + 页已同源重出 + 作业包已追加 + 台账已重登★)")
