#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""main 新建 · Gerber 评审页 (★投板遗留清单的挂载处★) + 登记进 HW 闸台账

★★**这是什么 (★接 C4 那条 lane 的交办 item 1★)★★:
  ★C4 = 不归零 · 分级放行 + ★**遗留清单显式登记投板**★ (★老板 12-01 09:19「A组3 选择 C4」★)
  ⇒ ★**投板前必须有一页把「这 24 条为什么不布」摆出来给评审看** ⇒ ★**那页之前不存在** ⇒ ★**本单新建** ★
  ★**页内主体 = 逐条追加的登记表 (★那 24 条 + 终态收敛后的实际子集★) ⇒ 归类 `台账页`★

★★**硬边界★★: 零写板 · 零落表 · 零挂链 · 零外发 · 未代老板拍板
  ★· 页内容【从 `logs/iss428/c4_legacy_list_45.json` 程序化生成】⇒ 不手抄 ⇒ 不会抄错
  ★· 新页要登记进 `HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json` (★该登记册的 scope = HW 域全部 onepass 页·一页一条★)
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

PAGE = ROOT / "HW/PCB/BOARD_ONEPASS_GERBER_REVIEW.md"
LEGACY = ROOT / "logs/iss428/c4_legacy_list_45.json"
LANDING = ROOT / "logs/iss428/c4_disposition_landing_45.json"
LEDGER = ROOT / "HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json"
BOARD = ROOT / "HW/PCB/demo_mainboard.kicad_pcb"
TABLES = ["HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"]
BOARD_BASE = ("611b869e13518c3c023fb178f91a0075", 4940213, 1793920037362193413)
TABLE_BASE = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}

# ★ISS-433 T3 实测: 24 条里有 12 条在臂板上已经能连上 ⇒ 这一趟先试它们 ⇒ 遗留清单只许变短
TRY_FIRST = [
    "CSI_D0_D1_P", "CSI_D0_D3_N", "DSI_D0_D1_P_SRC", "DSI_D0_D1_P", "DSI_D0_D0_P_SRC",
    "DSI_D0_D0_P", "CSI_D0_D3_N_SRC", "DSI_D0_CK_P", "DSI_D0_D2_N", "LED_G_D",
    "DSI_D0_D2_N_SRC", "DSI_D0_D1_N_SRC",
]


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

legacy = json.loads(LEGACY.read_text(encoding="utf-8"))
landing = json.loads(LANDING.read_text(encoding="utf-8"))
rows = legacy.get("rows") or []
must_rows = [r for r in (landing.get("rows") or []) if r.get("c4_disposition") == "必须布通"]
assert len(rows) == 24, "遗留清单行数不是 24 ⇒ 中止"
assert len(must_rows) == 21, "必须布通行数不是 21 ⇒ 中止"
legacy_nets = sorted(set(str(r.get("net")) for r in rows))
must_nets = sorted(set(str(r.get("net")) for r in must_rows))
print("★读数: 遗留 %d 行 / %d 个网名 · 必须布通 %d 行 / %d 个网名"
      % (len(rows), len(legacy_nets), len(must_rows), len(must_nets)))
print("★★注意: 45 行表里 `CSI_D0_D0_N` 出现两次 ⇒ 行数 ≠ 网名数 (★别混用★)")

# ── 页内容 (★程序化生成★) ──
tbl = []
tbl.append("| # | 网名 | ★**处置** ★ | ★**死因** ★ | ★**归属** ★ | ★**固件侧后果** ★ | ★**先试布** ★ |")
tbl.append("|---:|---|---|---|---|---|:--:|")
for i, r in enumerate(rows, 1):
    net = str(r.get("net"))
    try_first = "★是★" if net in TRY_FIRST else "—"
    tbl.append("| %d | `%s` | %s | %s | %s | %s | %s |" % (
        i, net,
        str(r.get("c4_disposition") or ""),
        str(r.get("death_cause") or "").replace("|", "/")[:220],
        str(r.get("owner") or "").replace("|", "/")[:80],
        str(r.get("fw_impact") or "").replace("|", "/")[:160],
        try_first))

must_tbl = ["| # | 网名 | 处置 | 死因 |", "|---:|---|---|---|"]
for i, r in enumerate(must_rows, 1):
    must_tbl.append("| %d | `%s` | %s | %s |" % (
        i, str(r.get("net")), str(r.get("c4_disposition") or ""), str(r.get("death_cause") or "").replace("|", "/")[:180]))

machine = {
    "schema": "board-onepass-gerber-review/v1",
    "issue": "ISS-443 / ISS-431 / ISS-428 (★C4 落地后的遗留清单挂载处★)",
    "generated_by": "main",
    "generated_at": TS,
    "boss_decision": {
        "C4": "★老板 2026-12-01 09:19「A组3 选择 C4」⇒ 不归零 · 分级放行 + 遗留清单显式登记投板★",
        "geometry": "★老板 2026-12-02 09:47「A组1 按甲方案走」⇒ 上位轴 = 甲 ⇒ 几何 = G1★",
    },
    "rule": [
        "★**遗留清单只许变少, 不许变多** ⇒ 实际未布通 ⊆ 这 24 条 ⇒ 出现清单外的未连网 = 漏做 = 板 md5 变第二次★",
        "★**「必须布通」的 21 条一条都不许未布通** ⇒ 没布通 = 缺陷 (该走 C1/C2/C3 而不是 C4)★",
        "★**桶值是老板那一栏 (ISS-433 §7)** ⇒ 这一趟【不许改桶】·只许让实际未连网变成 24 的子集★",
        "★**先试那 12 条** (★ISS-433 T3 实测: 臂板里已经能连上★) ⇒ 布通则本清单当场少 12 条★",
    ],
    "legacy_rows": len(rows),
    "legacy_nets": len(legacy_nets),
    "must_route_rows": len(must_rows),
    "must_route_nets": len(must_nets),
    "try_first_nets": TRY_FIRST,
    "final_left_over_nets": None,
    "rows": [
        {
            "idx": i,
            "net": str(r.get("net")),
            "disposition": r.get("c4_disposition"),
            "death_cause": r.get("death_cause"),
            "owner": r.get("owner"),
            "fw_impact": r.get("fw_impact"),
            "try_first": str(r.get("net")) in TRY_FIRST,
            "routed_at_trip_end": None,
        }
        for i, r in enumerate(rows, 1)
    ],
}

page = """# BOARD_ONEPASS_GERBER_REVIEW · ★「板那一趟」投板评审页 + 投板遗留清单 (★C4 口径★)

> ★**这页是什么**: ★**C4 (不归零 · 分级放行) 落地后的【投板评审处】** ⇒ ★**凡「这 24 条为什么不布通」必须在这里显式登记**
> ★**不许默默带过** (★C4 的代价就是这一页★) ⇒ ★**投板前本页必须收口**: `final_left_over_nets` 填实际未布通的网名子集 ★
> ★**授权链 (★逐条在盘上核得到★)★**: ★**C4** = 老板 2026-12-01 09:19「A组3 选择 C4」⇒ 不归零 · 分级放行 + 遗留清单显式登记投板 · ★**几何** = 老板 2026-12-02 09:47「A组1 按甲方案走」⇒ 上位轴 = 甲 ⇒ 几何 = G1 ★
> ★**真源**: ★遗留清单 = `logs/iss428/c4_legacy_list_45.json` (★24 行 / 23 个网名★) · ★45 行处置层 = `logs/iss428/c4_disposition_landing_45.json` · ★G1 判据 = `state/stage_gate.py` (★2026-12-03 21:4x 改写为 C4 逐条判★) ★

## ★0 · 投板前必须逐条核 (★评审清单★)
1. ★**板三证**: 板 md5 / size / mtime 与「板那一趟」落盘时留证逐字一致 (★板只改一次 ⇒ 只许变一次★)
2. ★**DRC 违规 = 0** (★`python3 state/check_pcb_drc.py`★)
3. ★**未连网逐条 ⊆ 本页遗留清单 (24 条)** ⇒ 清单外出现 = **漏做** = 板 md5 变第二次 ⇒ **不许投板**
4. ★**「必须布通」21 条一条都不许未连网** (★§2 那张表★)
5. ★**Gerber + 投产包全套齐** (★32 个 Gerber 的生产文件齐 = C6★)
6. ★**本页 `final_left_over_nets` 已填** (★实际未布通的子集·★**只许比 24 条少**★) ⇒ 没填 = 评审没做完 = 不许投板

## ★1 · 投板遗留清单 (★24 行 / 23 个网名★ · 「先试布」= ★这 12 条臂板里已经能连上★)

%s

★**★行数 ≠ 网名数**: ★`CSI_D0_D0_N` 在 45 行表里出现两次 ⇒ ★**24 行 = 23 个网名** ⇒ ★**判「未连网 ⊆ 遗留清单」必须按【网名集合】比, 不能按行数比** ★

## ★2 · 「必须布通」21 条 (★一条都不许留在未连网里★)

%s

## ★3 · 规则 (★机器可判·不许改口径★)
- ★**遗留清单只许变少, 不许变多** ⇒ 实际未布通 ⊆ 这 24 条
- ★**桶值是老板那一栏 (ISS-433 §7)** ⇒ 这一趟**不许改桶**·只许让实际未连网变成 24 的子集
- ★**「先试那 12 条」优先** ⇒ 布通则清单当场少 12 条
- ★**这一页的 `final_left_over_nets` 与 `rows[].routed_at_trip_end` 在板那一趟收工时填** ⇒ ★**没填 = 不许投板** ★

## ★4 · 机器块 (★供闸/脚本读·★不许手抄★)

```json
%s
```
""" % ("\n".join(tbl), "\n".join(must_tbl), json.dumps(machine, ensure_ascii=False, indent=1))

if PAGE.exists():
    print("★Gerber 评审页已存在 ⇒ 幂等跳过 (★不覆盖·★要改就人工改★)")
else:
    tmp = PAGE.with_name("." + PAGE.name + ".tmp_%s" % STAMP)
    tmp.write_text(page, encoding="utf-8")
    os.replace(tmp, PAGE)
    print("★Gerber 评审页已新建: %s (%d B)" % (PAGE.name, PAGE.stat().st_size))

# ── 登记进 HW 闸台账 (★scope = HW 域全部 onepass 页 ⇒ 一页一条★) ──
led = json.loads(LEDGER.read_text(encoding="utf-8"))
pre_md5 = md5(LEDGER)
rel = "HW/PCB/BOARD_ONEPASS_GERBER_REVIEW.md"
fp = ROOT / rel
if any(e.get("path") == rel for e in led.get("entries", [])):
    print("★台账里已有该页 ⇒ 幂等跳过")
else:
    led["entries"].append({
        "path": rel,
        "mtime": fp.stat().st_mtime,
        "md5": md5(fp),
        "kind": "台账页",
        "kind_reason": "★页内主体 = 逐条追加的登记表 (★投板遗留清单 24 行 + 终态实际子集·★C4 的代价就是这一页★) ⇒ 台账页·不判对错 ⇒ 不受 T2 双向闭环约束★",
        "runner": "无人跑",
        "hook_state": "无闸读本页",
        "expire_condition": "★板那一趟收工时填 `final_left_over_nets` + `rows[].routed_at_trip_end` ⇒ 本页才收口★ ⇒ ★**投板前本页没填 = 不许投板**★",
        "evidence": "[实测]",
        "source_iss": "ISS-431 / ISS-443",
        "readers_running": [],
        "readers_any_source": [],
        "board_action_ids": [],
    })
    led["page_count"] = len(led["entries"])
    led["updated"] = "2026-12-03"
    led["main_sync_note"] = ("★2026-12-03 21:1x main: 新建 Gerber 评审页 (★C4 的遗留清单挂载处·★item 1 交办★) ⇒ "
                             "登记进本页登记册 (★scope = HW 域全部 onepass 页·一页一条★) · ★kind=台账页·不判对错·不受 T2 双向闭环约束★ ★")
    led_out = json.dumps(led, ensure_ascii=False, indent=1) + "\n"
    json.loads(led_out)
    if md5(LEDGER) != pre_md5:
        print("❌ CAS 失败 ⇒ 拒绝写")
        sys.exit(1)
    bak = ROOT / ("state/%s.bak_%s_main_add_gerber_review_page" % (LEDGER.name, STAMP))
    shutil.copy2(LEDGER, bak)
    tmp = LEDGER.with_name("." + LEDGER.name + ".tmp_%s" % STAMP)
    tmp.write_text(led_out, encoding="utf-8")
    os.replace(tmp, LEDGER)
    print("★台账已登记新页 (entries %d 条)" % len(led["entries"]))

# ── 验收 ──
res = {}
for label, cmd in (("ledger", "python3 HW/check_onepass_hw_gate_page_ledger.py"),
                   ("coverage", "python3 HW/check_onepass_preflight_coverage.py"),
                   ("delta", "python3 HW/check_onepass_boardside_universe_delta.py"),
                   ("regen", "python3 HW/check_preflight_regen_idempotent.py"),
                   ("merge", "python3 state/merge.py"),
                   ("gatecheck", "python3 state/gate_check.py")):
    rc, o = run(cmd)
    res[label] = (rc, o)
    print("★%-9s rc=%s" % (label, rc))
outdir = ROOT / "state/.verify"
outdir.mkdir(exist_ok=True)
for k, (rc, o) in res.items():
    (outdir / ("gerber_review_%s.out" % k)).write_text(o, encoding="utf-8")
st = os.stat(BOARD)
m_q1 = re.search(r"Q1[^\n]*?(\d+)\s*/\s*(\d+)", res["gatecheck"][1])
gap = re.search(r"❌ ★(\d+) 份判据页", res["ledger"][1])
checks = [
    ("★台账闸: md5 不一致 = 0", "登记册登记的 md5 与盘面不一致" not in res["ledger"][1]),
    ("★台账闸: 判据页缺口仍 26 条 (★新页 kind=台账页·不进 T2 缺口★)", bool(gap) and gap.group(1) == "26"),
    ("覆盖度闸 rc=0", res["coverage"][0] == 0),
    ("板侧项全集增量差集闸 rc=0", res["delta"][0] == 0),
    ("重生成幂等闸 rc=0", res["regen"][0] == 0),
    ("merge rc=0", res["merge"][0] == 0),
    ("gate_check rc=0 且 Q1 18/18", res["gatecheck"][0] == 0 and bool(m_q1) and m_q1.group(1) == m_q1.group(2) == "18"),
    ("板三证逐字未动", (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE),
    ("三张真源表 md5 未变", {t: md5(t) for t in TABLES} == TABLE_BASE),
    ("★新页占位符 = 0 (★final_left_over_nets 是【待填字段】不是占位符·但表格里不许有 TODO/TBD/XXX★)",
     not re.search(r"\bTODO\b|\bTBD\b|XXX", PAGE.read_text(encoding="utf-8"))),
]
print("\n★验收:")
ok_all = True
for desc, ok in checks:
    print("  [%s] %s" % ("PASS" if ok else "FAIL", desc))
    ok_all = ok_all and ok
if not ok_all:
    print("\n❌ 验收未全绿 (★页与台账保留·已实测读数在上面★)")
    sys.exit(1)
print("\n★落盘完成: Gerber 评审页已建 (★%d B·★24 行遗留 + 21 行必须布通 + 机器块★) + 已登记进 HW 闸台账"
      % PAGE.stat().st_size)
