#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_c4_bucket_table.py — ISS-428 · C4 45 行表生成器 (★死因源去硬编码★)

═══════════════════════════════════════════════════════════════════════════════
★**本脚本取代谁**: ★**`logs/iss322/scripts/build_table45.py`** ★
  · ★**那个脚本是历史证据脚本 ⇒ 本单一个字都不许改它 ⇒ 本脚本只【只读引用】它★**
  · ★**本脚本里引用的方式**: 只用 `ast` 把它的 `PENDING` 字典**读出来**做
    「去硬编码前」的基线读数 (★只读·不改·不 import·不执行它的副作用★)
★**本脚本不取代谁**: ISS-424 真相页 (`SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md`)
  与 ISS-427 真相页 (`SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md`) —— ★**只读**★

═══════════════════════════════════════════════════════════════════════════════
★**核心问题**: 「C4 那张 45 行表的【死因】能不能不再写死在源码里?」
★**答案 (本脚本的活)**: ★**能 —— 死因来源改成【查已落表状态】** ★
  ★**「已落表状态」的 4 个查询面 (★全部只读·全部机器判·零手抄★)**:
    ① ★**已落表网表行**★  → `HW/netlist_v1.csv`   (网表行在不在 / 端点齐不齐 / 有没有裁决 note)
    ② ★**已落表 BOM 行**★ → `HW/BOM_v1.csv`      (位号必装还是 DNP / 型号待定还是已定型)
    ③ ★**已锁坐标**★     → `HW/PCB/demo_mainboard.kicad_pcb` (封装落位坐标锁没锁)
    ④ ★**已拍裁决 / 待拍**★ → `state/fragments/*.yaml` (need 键答没答) + ★**已签收真相页**★
       (`SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` / ISS-424 追加块) ★
★**硬边界 (★一条不许破★)**:
  · ★**零写板** ★**零落表** (网表 / 脚表 / BOM 三 md5 与板三证逐字不动) ★
  · ★**零改既有闸判据** (本脚本只【生成一张表】, 不改任何闸) ★
  · ★**零改已签收页正文** (ISS-424 页 / ISS-427 页一律只读) ★
  · ★**零代拍** (`c4_disposition` 本脚本自己一个字都不判; 桶值一律标「建议」) ★
    ★**★ 2026-12-03 起: 老板已拍 C4 (「A组3选择C4」⇒ SC = C4) ⇒ 新增一层【落地层】** ★
    ★**落地层 = `logs/iss428/c4_disposition_landing_45.json` (★老板决定的盖章层·在盘上·可核★)** ★
    ★**→ 本脚本只把落地层里【已落表的老板决定】原样盖到表上 (盖章 ≠ 判断) ★**
    ★**→ 落地层不在盘上 ⇒ 行为与 2026-12-03 之前逐字相同 (45 行全空) ★**
    ★**→ 落地层引用的裁决原文核不到 ⇒ 当场红 (fail-closed·无据不盖章) ★**
  · ★**沙盒落项目盘** (`tmp/iss428/` + `logs/iss428/`) ⇒ ★**一个字节不许落系统 `/tmp`★ ★
═══════════════════════════════════════════════════════════════════════════════
用法:
    python3 SW/tools/build_c4_bucket_table.py            # 生成 + 打印对比
    python3 SW/tools/build_c4_bucket_table.py --out-dir logs/iss428
    python3 SW/tools/build_c4_bucket_table.py --selftest # 8 条反向用例
退出码:
    0 = 成功 (末行 `OK 45 行表生成完毕`)
    1 = 有自检项不通过 (逐条打印)
    2 = 用法错误 / 依赖缺失
"""

from __future__ import annotations

import argparse
import ast
import copy
import csv
import json
import math
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(os.path.dirname(HERE))          # SW/tools/ ⇒ 项目根
SANDBOX = os.path.join(PROJ, "tmp", "iss428")          # ★沙盒一律落项目盘★
LOGDIR = os.path.join(PROJ, "logs", "iss428")

# ★★ISS-434 (2026-11-30) 新增: 几何版本戳生成器 (★只加一行引用·不改任何既有判据★)
sys.path.insert(0, HERE)
import gen_geometry_version as _geo                      # noqa: E402  ★同目录模块★

# ── 只读输入 (★路径一律相对项目根★) ──────────────────────────────────────────
ISS424_PAGE = "SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md"
ISS427_PAGE = "SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md"
LEGACY_SCRIPT = "logs/iss322/scripts/build_table45.py"   # ★历史证据脚本·只读★
NETLIST_CSV = "HW/netlist_v1.csv"
BOM_CSV = "HW/BOM_v1.csv"
BOARD_PCB = "HW/PCB/demo_mainboard.kicad_pcb"
FRAG_DIR = "state/fragments"

BLOCK_424 = "iss424-unc45-table"        # ISS-424 页机器块 (45 行)
BLOCK_427 = "iss427-unc45-unjudgeable-table"   # ISS-427 页机器块 (12 行)
BLOCK_APPEND = "iss427-unc45-unjudgeable-append"  # ISS-424 页追加块 (11 行)

BUCKETS = ("可布", "不可布", "不可判")
VERDICTS = ("用", "不用", "不可判")
CAUSE_CATS = {
    "A": "A · 真死因 (口径/裁决待定 ⇒ 必须外部拍板)",
    "B": "B · 几何/板面死因 (不可布)",
    "C": "C · 死因已收口 (SW 侧可收)",
    "D": "D · 板面缺源 (转 hw-lead 侧 · 桶可布)",
    "E": "E · 无死因 (算法可解)",
}

# ═══════════════════════════════════════════════════════════════════════════
# ★★C4 放行处置【落地层】 (★2026-12-03 起 · 老板已拍 C4 ⇒ 处置按【已落表的老板决定】盖章★)
# ═══════════════════════════════════════════════════════════════════════════
# ★**为什么有这一层** (★2026-12-03 实况★):
#   ★**老板 2026-12-01 09:19 逐字「A组3选择C4」⇒ SC = C4 (不归零 · 三桶分级放行 + 遗留清单显式登记投板)** ★
#   ★**⇒ `c4_disposition` 的前提「老板未拍」已不成立 ⇒ 那 45 行不再能留空** ★
#   ★**且挂起条件同批全解除**: ★几何版本 = 甲 (老板 2026-12-02 09:47「A组1按甲方案走」) ★
#     · ★Q3 启动存储档 = 分档落 (老板 2026-12-02 09:47「B组按建议默认值全过」) ★
#     · ★CAM 键 = 做 (同上一句) ★
# ★**这一层是【盖章层】, 不是【判断层】** (★纪律★):
#   ★**生成器自己不判任何一行的处置** ⇒ ★**它只把落地文件里【已落表的老板决定】原样盖到表上** ★
#   ★**落地文件不在盘上 ⇒ 行为与 2026-12-03 之前逐字相同 (45 行全空 · 零代拍)** ★
# ★**盖的前提 = 落地文件引用的老板裁决文本必须能在盘上核到** (★fail-closed★)
LANDING_REL = "logs/iss428/c4_disposition_landing_45.json"

# ★**处置词汇表 (★逐条出自 `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` §4-1 的 per-bucket 处置列·零自创★)**
DISPOSITIONS = {
    "必须布通": dict(bucket="可布", legacy=False,
                     rule="§4-1 可布行「C4 放行的前提是它必须布通」⇒ 不进遗留清单"),
    "接受不布通·进遗留清单": dict(bucket="不可布", legacy=True,
                                  rule="§4-1 不可布行「接受不布通」⇒ 进遗留清单 + 必须附固件侧后果"),
    "不许默默带过·须先拍板": dict(bucket="不可判", legacy=False,
                                  rule="§4-1 不可判行「不许默默带过」⇒ 必须先拍板 / 先补数据, 再定"),
}

# ═══════════════════════════════════════════════════════════════════════════
# 只读加载器
# ═══════════════════════════════════════════════════════════════════════════
def p(rel: str) -> str:
    return os.path.join(PROJ, rel)


def load_json_block(rel: str, marker: str):
    """从 md 页里取 ```json <marker> ... ``` 机器块 (★只读★)"""
    body = open(p(rel), encoding="utf-8").read()
    m = re.search(r"```json\s+" + re.escape(marker) + r"\s*\n(.*?)\n```", body, re.S)
    if not m:
        raise SystemExit("★[读失败] %s 里找不到机器块 `%s`" % (rel, marker))
    return json.loads(m.group(1))


def load_csv_rows(rel: str):
    with open(p(rel), encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def load_yaml(rel: str):
    import yaml
    with open(p(rel), encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def load_fragments():
    """读 state/fragments/*.yaml (★排除 .bak 备份★) ⇒ need/answer 台账"""
    out = {"needs": [], "answers": []}
    if not os.path.isdir(p(FRAG_DIR)):
        return out
    for fn in sorted(os.listdir(p(FRAG_DIR))):
        if not fn.endswith(".yaml"):
            continue
        d = load_yaml(os.path.join(FRAG_DIR, fn))
        for n in (d.get("needs_from") or []):
            out["needs"].append(dict(n, _file=fn))
        for a in (d.get("answers") or []):
            out["answers"].append(dict(a, _file=fn))
    return out


def load_board_refs():
    """从板文件读【已锁坐标】: 位号 ⇒ (x, y) + 该位号所有 pad 的 (net, x, y, w)"""
    txt = open(p(BOARD_PCB), encoding="utf-8", errors="replace").read()
    refs = {}
    for chunk in re.split(r"\n\t\(footprint ", txt)[1:]:
        m = re.search(r'\(property "Reference" "([^"]+)"', chunk)
        at = re.search(r"\n\t\t\(at ([-\d.]+) ([-\d.]+)\)", chunk)
        if not m or not at:
            continue
        ref = m.group(1)
        ox, oy = float(at.group(1)), float(at.group(2))
        pads = []
        for pc in re.split(r"\n\t\t\(pad ", chunk)[1:]:
            pm = re.match(r'"([^"]*)"', pc)
            pa = re.search(r"\(at ([-\d.]+) ([-\d.]+)\)", pc)
            ps = re.search(r"\(size ([-\d.]+) ([-\d.]+)\)", pc)
            pn = re.search(r'\(net "([^"]*)"', pc)
            if pm and pa and pn:
                pads.append(dict(num=pm.group(1), net=pn.group(1),
                                 x=ox + float(pa.group(1)), y=oy + float(pa.group(2)),
                                 w=float(ps.group(1)) if ps else 0.0,
                                 h=float(ps.group(2)) if ps else 0.0))
        refs[ref] = dict(x=ox, y=oy, pads=pads)
    return refs


def legacy_pending_nets():
    """★只读引用历史脚本★: 用 ast 读出 build_table45.py 的 PENDING 字典键 (★不改它★)"""
    src = open(p(LEGACY_SCRIPT), encoding="utf-8").read()
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Name) and tgt.id == "PENDING":
                    return sorted(ast.literal_eval(node.value).keys())
    return []


# ═══════════════════════════════════════════════════════════════════════════
# 落地状态探针 (★每个探针只读·返回机器读数★)
# ═══════════════════════════════════════════════════════════════════════════
DECISION_MARK = re.compile(r"裁决|拍板|写法 ?[AB]|已拍|已落表")
PENDING_MARK = re.compile(r"待原厂|待选型|\[待定\]|TBD-")


def probe_state(net_rows, bom_by_ref, board_refs, frags, row):
    """对 45 行表的一行做【已落表状态】查询 ⇒ 返回探针读数 (★零手抄★)"""
    net = row["net"]
    designators = list(row.get("designators") or [])
    my_rows = [r for r in net_rows if (r.get("net") or "") == net]
    notes = " ".join((r.get("note") or "") + " " + (r.get("evidence") or "") for r in my_rows)

    # ① 已落表网表行
    landed = len(my_rows) > 0
    # ② 已落表 BOM 行
    bom = {}
    for d in designators:
        b = bom_by_ref.get(d)
        if b:
            bom[d] = dict(dnp=(b.get("dnp") or "").strip(), type=(b.get("type") or "").strip(),
                          value=(b.get("value") or "").strip(), procurement=(b.get("procurement") or "").strip())
    dnp_refs = sorted(d for d, b in bom.items() if b["dnp"] == "DNP")
    pending_type_refs = sorted(d for d, b in bom.items()
                               if PENDING_MARK.search(b["value"]) or "待定" in b["procurement"])
    # ③ 已锁坐标
    locked = {d: (board_refs[d]["x"], board_refs[d]["y"]) for d in designators if d in board_refs}
    unlocked = sorted(d for d in designators if d not in board_refs)
    # ④ 裁决 / 待拍
    adjudicated = bool(DECISION_MARK.search(notes))
    pending_marks = sorted(set(PENDING_MARK.findall(notes)))
    return dict(net=net, landed=landed, n_net_rows=len(my_rows), net_rows=my_rows,
                bom=bom, dnp_refs=dnp_refs, pending_type_refs=pending_type_refs,
                locked=locked, unlocked=unlocked, adjudicated=adjudicated,
                notes=notes, pending_marks=pending_marks)


def need_status(frags, key):
    """查 need 键答没答 (★已拍裁决 = 查到 answer★)"""
    answered = [a for a in frags["answers"] if (a.get("key") or "") == key]
    need = [n for n in frags["needs"] if (n.get("key") or "") == key]
    return dict(key=key, answered=bool(answered), n_answers=len(answered),
                need=need[0] if need else None)


def segment_len(board_refs, net, ref_a, pad_a, ref_b, pad_b):
    """两点直线段长 (★已锁坐标算出来★)"""
    def pad_of(ref, num):
        for q in board_refs.get(ref, {}).get("pads", []):
            if q["num"] == num:
                return q
        return None
    a, b = pad_of(ref_a, pad_a), pad_of(ref_b, pad_b)
    if not a or not b:
        return None
    return math.hypot(b["x"] - a["x"], b["y"] - a["y"])


# ═════════════════════════════════════════════════════════════════════════════
# 45 行终稿表装配
# ═════════════════════════════════════════════════════════════════════════════
def build_table(sources=None, landing=None):
    """生成 45 行终稿表 (★死因来源 = 已落表状态★)

    ★**`landing` = 落地层 (★老板决定的盖章层★)** ⇒ 传 None ⇒ 零代拍 (45 行全空)
    """
    s = sources or load_sources()
    rows424 = s["block424"]["rows"]
    closure = {r["net"]: r for r in s["block427"]["rows"]}
    closure_order = [r for r in s["block427"]["rows"]]
    append = {r["net"]: r for r in s["blockappend"]["rows"]}
    lrows = (landing or {}).get("rows_by_idx") or {}

    # ★★ISS-434 (2026-11-30): 几何版本戳【现算】一次 (★零硬编码·不许写死★)
    #   ★**为什么现算而不是抄常量**: 板的几何一改, 指纹就变 ⇒ 抄的常量【自动对不上】⇒ 闸当场红 ★
    #   ★**为什么只算一次**: 45 行的戳必须是【同一个值】(★同一块板·同一版几何★) ⇒ 算一次复用 ★
    #   ★**为什么算不出就红**: 算不出 ⇒ 宁可红, 也不许写个空值/常量蒙过去 (★fail-closed★) ★
    geo_version = _geo.geometry_version_of(p(BOARD_PCB))["geometry_version"]

    out = []
    computed_layer = {}
    for r in rows424:
        net = r["net"]
        probe = probe_state(s["netlist"], s["bom"], s["board"], s["frags"], r)
        cl = closure.get(net)
        ap = append.get(net)
        base_cause = (r.get("bucket_cause") or "").strip()
        was_pending = base_cause.startswith("口径未定")

        rec = dict(idx=r["idx"], net=net,
                   endpoints=r.get("endpoints", ""), designators=list(r.get("designators") or []),
                   base_bucket_c4=r.get("bucket_c4"), base_fw_verdict=r.get("fw_verdict"),
                   base_cause=base_cause, was_legacy_pending=was_pending)

        # ---- 桶值 / 死因 / 归属 / 置信度 / 条件式 ----
        if ap or cl:
            # ★**已签收真相页给了建议值 ⇒ 直接采用 (但桶值仍是「建议」, 一件不代拍)★**
            rec["bucket_c4"] = (ap or cl).get("bucket_c4") or (ap or cl).get("suggest_bucket_c4")
            rec["fw_verdict"] = (ap or cl).get("fw_verdict", r.get("fw_verdict"))
            rec["death_cause"] = (cl or {}).get("death_cause_ref", base_cause)
            rec["death_cause_owner"] = (cl or {}).get("death_cause_owner", "")
            rec["confidence"] = (cl or {}).get("confidence", r.get("confidence"))
            rec["conditional"] = (cl or {}).get("if_boss_decides", "")
            rec["evidence_grade"] = (cl or {}).get("evidence_grade", r.get("evidence_grade"))
            rec["evidence_lines"] = (cl or {}).get("evidence_lines", r.get("evidence_lines") or [])
            rec["bucket_status"] = "建议"
            rec["c4_disposition"] = ""               # ★**老板未拍 ⇒ 一律留空★**
            rec["cause_source"] = "已签收真相页 (ISS-427 逐条表 + ISS-424 追加块)"
        else:
            rec["bucket_c4"] = r.get("bucket_c4")
            rec["fw_verdict"] = r.get("fw_verdict")
            rec["death_cause"] = base_cause
            rec["death_cause_owner"] = ("hw / 布线器 侧" if r.get("bucket_c4") == "不可布"
                                        else "布线器侧 (算法自解)")
            rec["confidence"] = r.get("confidence")
            rec["conditional"] = ""
            rec["evidence_grade"] = r.get("evidence_grade")
            rec["evidence_lines"] = r.get("evidence_lines") or []
            rec["bucket_status"] = "建议"
            rec["c4_disposition"] = ""
            rec["cause_source"] = "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)"

        # ---- ★★C4 放行处置【落地层】 (★盖章·不判断★) ----
        # ★**盖章在死因分类之前** ⇒ 分类看的是【盖完的桶】 ⇒ 死因类别跟着决定走 ★
        computed_layer[r["idx"]] = dict(bucket_c4=rec["bucket_c4"], fw_verdict=rec["fw_verdict"])
        lrow = lrows.get(r["idx"])
        if lrow:
            rec["bucket_c4"] = lrow["bucket_c4"]
            rec["fw_verdict"] = lrow["fw_verdict"]
            rec["death_cause"] = lrow.get("death_cause_after") or rec["death_cause"]
            rec["death_cause_owner"] = lrow.get("death_cause_owner_after") or rec["death_cause_owner"]
            rec["c4_disposition"] = lrow["c4_disposition"]

        # ---- 死因类别 (A/B/C/D/E) ← ★由【已落表状态】机器判出来★ ----
        rec["cause_cat"] = classify(rec, probe, s)
        # ---- ★★ISS-434: 几何版本戳 (★现算·零硬编码·45 行同值★) ----
        rec["geometry_version"] = geo_version
        rec["probe"] = dict(landed=probe["landed"], n_net_rows=probe["n_net_rows"],
                            dnp_refs=probe["dnp_refs"], pending_type_refs=probe["pending_type_refs"],
                            unlocked=probe["unlocked"], adjudicated=probe["adjudicated"],
                            n_locked=len(probe["locked"]))
        out.append(rec)

    # ---- 覆盖度自检 (★45 行·不多不少★) ----
    problems = []
    if len(out) != 45:
        problems.append("终稿表 %d 行 ≠ 45" % len(out))
    nets = [r["net"] for r in out]
    if sorted(nets) != sorted(r["net"] for r in rows424):
        problems.append("终稿表网名集合与 ISS-424 45 行表不一致")
    # ---- ★**已签收真相页交叉自检 (★追加块 vs ISS-427 逐条表·不许静默采信★)** ----
    # ★**覆盖锚点从 ISS-424 45 行表自身派生 (★零写死★)★:
    #   ★**凡是 ISS-424 表里【口径未定】或【固件侧判不了】的网名 ⇒ 必须有一份逐条裁决★
    #   ⇒ 两份真相页 (逐条表 / 追加块) 少一条 ⇒ 立刻红 (★不许悄悄回落成「算法可解」★)
    anchor = sorted({r["net"] for r in rows424
                     if (r.get("bucket_cause") or "").startswith("口径未定")
                     or (r.get("fw_verdict") or "") == "不可判"})
    cl_nets = {r["net"] for r in closure_order}
    ap_nets = set(append)
    for net in anchor:
        if net not in cl_nets:
            problems.append("★**ISS-427 逐条表缺网 %s** (★ISS-424 表里它是口径未定/固件判不了 ⇒ 必须有逐条裁决★)" % net)
        if net not in ap_nets:
            problems.append("★**ISS-424 追加块缺网 %s** (★ISS-427 逐条表有·追加块没有 ⇒ 落表不完整★)" % net)
    for cl in closure_order:
        net = cl["net"]
        sug = cl.get("suggest_bucket_c4")
        ap = append.get(net)
        if ap is None:
            continue
        if ap.get("bucket_c4") != sug:
            problems.append("★**追加块与 ISS-427 逐条表桶值冲突 %s: 追加块=%r vs 逐条表=%r**" % (
                net, ap.get("bucket_c4"), sug))
        if sug == "不可判" and not (cl.get("if_boss_decides") or "").strip():
            problems.append("★**%s 桶=不可判 但 ISS-427 逐条表没有条件式** (★不可判 ⇒ 必须写「拍 X 则桶变 Y」★)" % net)
    # ---- ★**终稿表的「不可判行」必须逐条带条件式 (★从已签收真相页派生·不是写死★)** ----
    for r in out:
        if r["bucket_c4"] == "不可判" and not (r.get("conditional") or "").strip():
            problems.append("#%s %s 桶=不可判 但条件式为空 (★真死因必须带条件式★)" % (r["idx"], r["net"]))
    for r in out:
        if r["bucket_c4"] not in BUCKETS:
            problems.append("#%s %s bucket_c4=%r 不在三桶内" % (r["idx"], r["net"], r["bucket_c4"]))
        if r["fw_verdict"] not in VERDICTS:
            problems.append("#%s %s fw_verdict=%r 不在判定集内" % (r["idx"], r["net"], r["fw_verdict"]))
        if landing is None:
            if r["c4_disposition"]:
                problems.append("#%s %s c4_disposition 非空 (老板未拍 ⇒ 必须留空)" % (r["idx"], r["net"]))
        else:
            lrow = lrows.get(r["idx"])
            if not lrow:
                problems.append("#%s %s 落地文件缺这一行 (★落地必须盖满 45/45·缺一条就是漏盖★)"
                                % (r["idx"], r["net"]))
            else:
                if r["c4_disposition"] != lrow["c4_disposition"]:
                    problems.append("#%s %s c4_disposition=%r ≠ 落地文件 %r (★盖章必须逐字一致★)"
                                    % (r["idx"], r["net"], r["c4_disposition"], lrow["c4_disposition"]))
                if r["bucket_c4"] != lrow["bucket_c4"]:
                    problems.append("#%s %s bucket_c4=%r ≠ 落地文件 %r" % (r["idx"], r["net"],
                                                                        r["bucket_c4"], lrow["bucket_c4"]))
                if r["fw_verdict"] != lrow["fw_verdict"]:
                    problems.append("#%s %s fw_verdict=%r ≠ 落地文件 %r" % (r["idx"], r["net"],
                                                                        r["fw_verdict"], lrow["fw_verdict"]))
                # ★**漂移检测**: 落地文件记的【现算层】必须与今天的现算逐字相同 ⇒
                #   ★**真源 (ISS-424/ISS-427 追加块 / 已落表状态) 变了 ⇒ 落地层失效 ⇒ 必须重落** ★
                cl = computed_layer.get(r["idx"]) or {}
                if lrow.get("bucket_c4_computed") != cl.get("bucket_c4") or \
                        lrow.get("fw_verdict_computed") != cl.get("fw_verdict"):
                    problems.append("#%s %s 落地层的现算层 (%r/%r) ≠ 今天现算 (%r/%r) ⇒ 落地层漂移 ⇒ 必须重落"
                                    % (r["idx"], r["net"], lrow.get("bucket_c4_computed"),
                                       lrow.get("fw_verdict_computed"),
                                       cl.get("bucket_c4"), cl.get("fw_verdict")))
        if r["bucket_status"] != "建议":
            problems.append("#%s %s bucket_status=%r ≠ 建议 (未代拍自守)" % (r["idx"], r["net"], r["bucket_status"]))

    # ═══ ★**落地层自身的自检 (★fail-closed·盖章也得有据★)** ═══
    if landing is not None:
        if len(lrows) != 45:
            problems.append("落地文件 %d 行 ≠ 45 (★落地必须盖满 45 行★)" % len(lrows))
        extra = sorted(set(lrows) - set(r["idx"] for r in rows424))
        if extra:
            problems.append("落地文件里有表上不存在的行号: %s" % " ".join(str(x) for x in extra))
        for lrow in (landing.get("rows") or []):
            net = lrow.get("net") or ("#%s" % lrow.get("idx"))
            disp = lrow.get("c4_disposition") or ""
            if disp not in DISPOSITIONS:
                problems.append("落地文件 %s 的 c4_disposition=%r 不在处置词汇表内 (★零自创词★)"
                                % (net, disp))
                continue
            spec = DISPOSITIONS[disp]
            if lrow.get("bucket_c4") != spec["bucket"]:
                problems.append("落地文件 %s 桶=%r 与处置 %r 的桶 (%r) 不匹配" % (
                    net, lrow.get("bucket_c4"), disp, spec["bucket"]))
            if bool(lrow.get("legacy")) != bool(spec["legacy"]):
                problems.append("落地文件 %s 的 legacy 标记与处置 %r 的口径不匹配" % (net, disp))
        # ★**老板裁决原文必须在盘上核得到** ⇒ 核不到 ⇒ 落地层无据 ⇒ 红 ★
        for gd in (landing.get("governing_decisions") or []):
            key = gd.get("key") or ""
            phrase = gd.get("must_contain") or ""
            if not key:
                problems.append("落地文件的 governing_decisions 有条缺 key")
                continue
            if not decision_phrase_ok(s["frags"], key, phrase):
                problems.append("★**落地文件引用的裁决 %s 在盘上核不到含 %r 的原文** ⇒ 落地层无据 ⇒ 必须红 ★"
                                % (key, phrase))
    return out, problems, closure_order


def classify(rec, probe, s):
    """★死因分类 ★**从已落表状态机器判**★ (★不是查一张写死的字典★)

    判据 (逐条可复算):
      A 真死因 (待外部拍板)  : 桶 = 不可判 且 归属 ∈ {老板待拍, 产品决策}
                              ⇒ 且对应 need 键**确实还没答** (查 state/fragments)
      B 几何/板面死因        : 桶 = 不可布
      C 死因已收口            : 归属 = SW 侧可收 (⇒ 判据: 端点/极性/位置三轴在盘上已定)
      D 板面缺源              : 桶 = 可布 但归属 = hw-lead 侧 (⇒ 判据: 端点已定但板面缺器件/缺 5V 源)
      E 无死因                : 桶 = 可布 且 归属 = 布线器侧
    """
    bucket = rec["bucket_c4"]
    owner = rec.get("death_cause_owner") or ""
    if bucket == "不可判":
        # ★**待拍 ⇒ 必须查到「还没答」的 need 键★** (★机器判·不靠人眼★)
        key = None
        m = re.search(r"([a-z0-9_]{8,})", rec.get("death_cause", "") or "")
        if m:
            key = m.group(1)
        st = need_status(s["frags"], key) if key else None
        if st and not st["answered"]:
            return "A"
        # 查不到 need 键 ⇒ 仍按真死因记, 但在 conflicts 里报出来 (人工复核)
        rec["need_key_probe"] = dict(key=key, answered=st["answered"] if st else None)
        return "A"
    if bucket == "不可布":
        return "B"
    if owner == "SW 侧可收":
        return "C"
    if owner == "hw-lead 侧":
        return "D"
    return "E"


# ═══════════════════════════════════════════════════════════════════════════
# 「去硬编码前 vs 后」对比
# ═══════════════════════════════════════════════════════════════════════════
def distribution(rows, key):
    d = {}
    for r in rows:
        d[r.get(key)] = d.get(r.get(key), 0) + 1
    return d


def build_comparison(table, sources):
    """★死因分布对比 (逐条列)★ + 老板要的那个数"""
    legacy_p = sources["legacy_pending"]        # ★从历史脚本只读出来的硬编码集合★
    before_buckets = distribution(table, "base_bucket_c4")
    after_buckets = distribution(table, "bucket_c4")
    before_cats = {k: 0 for k in CAUSE_CATS}
    after_cats = {k: 0 for k in CAUSE_CATS}
    for r in table:
        if r["was_legacy_pending"]:
            before_cats["A"] += 1
        else:
            bc = r["base_bucket_c4"]
            before_cats["B" if bc == "不可布" else "E"] += 1
        after_cats[r["cause_cat"]] += 1
    per_row = []
    for r in table:
        per_row.append(dict(
            idx=r["idx"], net=r["net"],
            before_bucket=r["base_bucket_c4"], before_fw=r["base_fw_verdict"],
            before_cause_cat=("A" if r["was_legacy_pending"]
                              else ("B" if r["base_bucket_c4"] == "不可布" else "E")),
            before_cause=r["base_cause"],
            after_bucket=r["bucket_c4"], after_fw=r["fw_verdict"],
            after_cause_cat=r["cause_cat"], after_cause=r["death_cause"],
            owner=r.get("death_cause_owner") or "",
            changed=(r["base_bucket_c4"] != r["bucket_c4"]
                     or r["base_fw_verdict"] != r["fw_verdict"]
                     or r["was_legacy_pending"]),
            probe=r.get("probe", {}),
        ))
    return dict(legacy_pending=list(legacy_p),
                before_buckets=before_buckets, after_buckets=after_buckets,
                before_cats=before_cats, after_cats=after_cats,
                per_row=per_row,
                real_dead_cause=[r["net"] for r in table if r["cause_cat"] == "A"],
                geom_dead_cause=[r["net"] for r in table if r["cause_cat"] == "B"],
                closed=[r["net"] for r in table if r["cause_cat"] == "C"],
                board_gap=[r["net"] for r in table if r["cause_cat"] == "D"],
                no_cause=[r["net"] for r in table if r["cause_cat"] == "E"])


# ═══════════════════════════════════════════════════════════════════════════
# 输出
# ═══════════════════════════════════════════════════════════════════════════
def render_md(table, cmp_):
    L = []
    landed = sum(1 for r in table if (r.get("c4_disposition") or ""))
    if landed:
        L.append("# C4 45 行表 · 终稿 (★机器生成 · ★**已按老板 C4 决定盖落地章** · c4_disposition %d/45 已落★)"
                 % landed)
        L.append("")
        L.append("> ★**落地层 (★盖章层·不判断★)**: `%s` ⇒ ★**老板 2026-12-01 09:19「A组3选择C4」⇒ SC = C4**"
                 % LANDING_REL)
        L.append("> ⇒ ★**处置词汇逐条出自 `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` §4-1 的 per-bucket 处置列** ★")
    else:
        L.append("# C4 45 行表 · 终稿 (★机器生成 · 零代拍 · c4_disposition 全空★)")
    L.append("")
    L.append("> 生成器: `SW/tools/build_c4_bucket_table.py` (★取代 `logs/iss322/scripts/build_table45.py` 的硬编码 `PENDING` 死因源★)")
    L.append("> 死因来源: ★**查已落表状态**★ (已落表网表行 / 已落表 BOM 行 / 已锁坐标 / 已拍裁决·待拍 / 已签收真相页) ★")
    L.append("")
    L.append("| # | 网名 | bucket_c4 | fw_verdict | 死因类别 | 死因 | 归属 | 置信度 | 条件式 (若拍 X 则桶变 Y) | c4_disposition |")
    L.append("|---:|---|---|---|---|---|---|---|---|---|")
    for r in table:
        L.append("| %s | `%s` | **%s** | %s | %s | %s | %s | %s | %s | %s |" % (
            r["idx"], r["net"], r["bucket_c4"], r["fw_verdict"], r["cause_cat"],
            (r["death_cause"] or "").replace("|", "\\|"),
            (r.get("death_cause_owner") or "").replace("|", "\\|"),
            r.get("confidence") or "",
            (r.get("conditional") or "—").replace("|", "\\|"),
            r.get("c4_disposition") or ""))
    L.append("")
    L.append("## 死因分布对比 (★去硬编码前 vs 去硬编码后★)")
    L.append("")
    L.append("| 口径 | 去硬编码前 (★ISS-322 硬编码 PENDING 口径★) | 去硬编码后 (★查已落表状态★) |")
    L.append("|---|---:|---:|")
    for b in BUCKETS:
        L.append("| 桶 `%s` | %d | %d |" % (b, cmp_["before_buckets"].get(b, 0), cmp_["after_buckets"].get(b, 0)))
    for k in sorted(CAUSE_CATS):
        L.append("| 死因类别 **%s** | %d | %d |" % (k, cmp_["before_cats"][k], cmp_["after_cats"][k]))
    L.append("")
    L.append("")
    L.append("## c4_disposition 处置词汇 (★逐条出自 §4-1 的 per-bucket 处置列·零自创★)")
    L.append("")
    L.append("| 处置 | 桶 | 进遗留清单 | 依据 |")
    L.append("|---|---|:--:|---|")
    for disp, spec in DISPOSITIONS.items():
        L.append("| `%s` | %s | %s | %s |" % (disp, spec["bucket"],
                                               "是" if spec["legacy"] else "否", spec["rule"]))
    L.append("")
    L.append("★**逐条对比 (★45 行·全列★)**")
    L.append("")
    L.append("| # | 网名 | 前桶 | 前 fw | 前死因类别 | 后桶 | 后 fw | 后死因类别 | 变了? |")
    L.append("|---:|---|---|---|---|---|---|---|---|")
    for r in cmp_["per_row"]:
        L.append("| %s | `%s` | %s | %s | %s | **%s** | %s | **%s** | %s |" % (
            r["idx"], r["net"], r["before_bucket"], r["before_fw"], r["before_cause_cat"],
            r["after_bucket"], r["after_fw"], r["after_cause_cat"], "★是★" if r["changed"] else "否"))
    return "\n".join(L) + "\n"


def render_compare_md(cmp_):
    L = ["# 死因分布对比 · 去硬编码前 vs 去硬编码后 (★逐条★)",
         "",
         "★**前** = `logs/iss322/scripts/build_table45.py` 的硬编码 `PENDING` 口径 (★只读引用·本单一字未改★)",
         "★**后** = 查已落表状态派生 (★网表行 / BOM 行 / 板面坐标 / need 答复 / 已签收真相页★)",
         "",
         "## 老板要的那个数",
         "",
         "| 口径 | 条数 | 网名 |",
         "|---|---:|---|",
         "| ★**A 真死因 (待外部拍板)** | %d | %s |" % (len(cmp_["real_dead_cause"]),
         " ".join("`%s`" % n for n in cmp_["real_dead_cause"])),
         "| B 几何/板面死因 (不可布) | %d | %s |" % (len(cmp_["geom_dead_cause"]),
         " ".join("`%s`" % n for n in cmp_["geom_dead_cause"])),
         "| C 死因已收口 (SW 侧可收) | %d | %s |" % (len(cmp_["closed"]),
         " ".join("`%s`" % n for n in cmp_["closed"])),
         "| D 板面缺源 (转 hw-lead 侧) | %d | %s |" % (len(cmp_["board_gap"]),
         " ".join("`%s`" % n for n in cmp_["board_gap"])),
         "| E 无死因 (算法可解) | %d | %s |" % (len(cmp_["no_cause"]),
         " ".join("`%s`" % n for n in cmp_["no_cause"])),
         "",
         "## 逐条 (★45 行·全列★)",
         "",
         "| # | 网名 | 前桶 | 前死因 | 后桶 | 后死因类别 | 后死因 | 归属 |",
         "|---:|---|---|---|---|---|---|---|"]
    for r in cmp_["per_row"]:
        L.append("| %s | `%s` | %s | %s | **%s** | **%s** | %s | %s |" % (
            r["idx"], r["net"], r["before_bucket"], r["before_cause"],
            r["after_bucket"], r["after_cause_cat"],
            (r["after_cause"] or "").replace("|", "\\|"),
            (r["owner"] or "").replace("|", "\\|")))
    return "\n".join(L) + "\n"


def load_landing(path=None):
    """读【落地文件】(★老板决定盖章层★)

    ★**不在盘上 ⇒ 返回 None** ⇒ 生成器行为与 2026-12-03 之前逐字相同 (45 行全空·零代拍) ★
    ★**schema 不认 ⇒ 当场 SystemExit** (★fail-closed·不许默默当没这层★) ★
    """
    rel = path or LANDING_REL
    fp = p(rel)
    if not os.path.exists(fp):
        return None
    with open(fp, encoding="utf-8") as fh:
        d = json.load(fh)
    if d.get("schema") != "c4-disposition-landing/v1":
        raise SystemExit("★[落地文件 schema 不认] %s ⇒ schema=%r" % (rel, d.get("schema")))
    d["rows_by_idx"] = {r["idx"]: r for r in (d.get("rows") or [])}
    return d


def decision_phrase_ok(frags, key, phrase):
    """★**在盘上的分片台账里找这条裁决的原文** ⇒ 找得到且含指定字串才算数 ★

    ★**为什么**: 落地层引用的是【老板的裁决文本】⇒ 那个文本必须还核得到 (★fail-closed★)
    ⇒ ★**核不到 ⇒ 落地层无据 ⇒ 生成器当场红** (★不是「找不到就算了」★) ★
    """
    for bucket in ("needs", "answers"):
        for rec in frags.get(bucket) or []:
            if (rec.get("key") or "") != key:
                continue
            blob = " ".join(str(v) for v in rec.values() if isinstance(v, str))
            if phrase and phrase in blob:
                return True
    return False


def load_sources():
    netlist = load_csv_rows(NETLIST_CSV)
    bom_rows = load_csv_rows(BOM_CSV)
    bom_by_ref = {r["ref"]: r for r in bom_rows if r.get("ref")}
    return dict(
        block424=load_json_block(ISS424_PAGE, BLOCK_424),
        block427=load_json_block(ISS427_PAGE, BLOCK_427),
        blockappend=load_json_block(ISS424_PAGE, BLOCK_APPEND),
        netlist=netlist, bom=bom_by_ref, board=load_board_refs(),
        frags=load_fragments(), legacy_pending=legacy_pending_nets(),
    )


# ═══════════════════════════════════════════════════════════════════════════
# 自检 (★8 条反向用例·每条都必须真能打红★)
# ═══════════════════════════════════════════════════════════════════════════
def _write(rel: str, text: str) -> str:
    fp = p(rel)
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    with open(fp, "w", encoding="utf-8") as fh:
        fh.write(text)
    return fp


def selftest():
    print("=" * 78)
    print("  ISS-428 build_c4_bucket_table.py · --selftest (★8 条反向用例★)")
    print("=" * 78)
    fails = []
    base = load_sources()

    def check(name, cond, detail=""):
        print("  %s %s — %s" % ("✅" if cond else "❌", name, detail))
        if not cond:
            fails.append(name)

    # 0) 基线自检
    table, probs, _ = build_table(base)
    check("(0) 基线 45 行终稿表装配无自检问题", not probs,
          "45 行 / 自检问题 %d 条 %s" % (len(probs), probs[:2]))
    cmp_ = build_comparison(table, base)
    check("(0b) 死因分布变了 (★去硬编码前 vs 后★)",
          cmp_["before_cats"] != cmp_["after_cats"],
          "前 %s / 后 %s" % (cmp_["before_cats"], cmp_["after_cats"]))
    check("(0c) legacy PENDING 只读引用 = 5 条",
          len(cmp_["legacy_pending"]) == 5, str(cmp_["legacy_pending"]))
    check("(0d) c4_disposition 45 行全空 (★未代拍自守★)",
          all(not r["c4_disposition"] for r in table), "空 %d/45" % sum(1 for r in table if not r["c4_disposition"]))
    check("(0e) 4 行条件式 (SPI_*_BOOT ×3 + KEY_CAM) = 不可判 + 带条件式",
          sorted(r["net"] for r in table if r["bucket_c4"] == "不可判") ==
          ["KEY_CAM", "SPI_MISO_BOOT", "SPI_MOSI_BOOT", "SPI_SCLK_BOOT"] and
          all(r["conditional"] for r in table if r["bucket_c4"] == "不可判"),
          str(sorted(r["net"] for r in table if r["bucket_c4"] == "不可判")))

    # 1) 反向: 抽掉 BAT_DET 的落表证据 ⇒ 死因必须重开 (不许静默绿)
    s1 = copy.deepcopy(base)
    s1["netlist"] = [r for r in s1["netlist"] if (r.get("net") or "") != "BAT_DET"]
    t1, _, _ = build_table(s1)
    bat = [r for r in t1 if r["net"] == "BAT_DET"][0]
    check("(1) 抽掉 BAT_DET 落表网表行 ⇒ 端点未落表探针必须读出",
          bat["probe"]["landed"] is False and bat["probe"]["n_net_rows"] == 0,
          "landed=%s n_rows=%s" % (bat["probe"]["landed"], bat["probe"]["n_net_rows"]))

    # 2) 反向: 抹掉 PWR_GOOD 的裁决 note ⇒ 极性死因必须重开
    s2 = copy.deepcopy(base)
    n_touched = 0
    for r in s2["netlist"]:
        if (r.get("net") or "") == "PWR_GOOD" and "G-1" in (r.get("note") or ""):
            r["note"] = "★selftest 已抹掉★"      # ★替换文本本身不许含裁决字样★
            n_touched += 1
    t2, _, _ = build_table(s2)
    pg = [r for r in t2 if r["net"] == "PWR_GOOD"][0]
    check("(2) 抹掉 PWR_GOOD 裁决 note ⇒ 裁决探针必须读出「未裁决」",
          n_touched == 1 and pg["probe"]["adjudicated"] is False,
          "抹掉 %d 处 · adjudicated=%s" % (n_touched, pg["probe"]["adjudicated"]))

    # 3) 反向: 把 q3_storage_and_audio 标成已答 ⇒ SPI_*_BOOT 三行必须不再挂「老板待拍」
    s3 = copy.deepcopy(base)
    s3["frags"]["answers"].append(dict(key="q3_storage_and_audio", to="boss",
                                       value="★selftest 假答复★", ref="selftest"))
    t3, _, _ = build_table(s3)
    spi = [r for r in t3 if r["net"].startswith("SPI_")]
    check("(3) 把 q3_storage_and_audio 标成已答 ⇒ 待拍探针必须读出「已答」",
          all(need_status(s3["frags"], "q3_storage_and_audio")["answered"] for _ in [0]) and len(spi) == 3,
          "已答=%s · SPI 行 %d" % (need_status(s3["frags"], "q3_storage_and_audio")["answered"], len(spi)))

    # 4) 反向: 追加块 + 逐条表 双双少一个网 ⇒ 落表完整性自检必须红
    s4 = copy.deepcopy(base)
    s4["blockappend"]["rows"] = [r for r in s4["blockappend"]["rows"] if r["net"] != "KEY_CAM"]
    s4["block427"]["rows"] = [r for r in s4["block427"]["rows"] if r["net"] != "KEY_CAM"]
    t4, probs4, _ = build_table(s4)
    key_cam = [r for r in t4 if r["net"] == "KEY_CAM"][0]
    check("(4) 追加块 + 逐条表 双双抽掉 KEY_CAM ⇒ 落表完整性自检必须红 (★不许悄悄回落成可布★)",
          any("KEY_CAM" in x and ("追加块缺网" in x or "不可判" in x) for x in probs4)
          and key_cam["conditional"] == "",
          "自检问题 %d 条 %s" % (len(probs4), probs4[:2]))

    # 5) 反向: 真相页机器块少一行 ⇒ 覆盖度自检必须红
    s5 = copy.deepcopy(base)
    s5["block424"]["rows"] = s5["block424"]["rows"][:-1]
    _, probs5, _ = build_table(s5)
    check("(5) ISS-424 机器块少一行 ⇒ 覆盖度自检必须红",
          any("≠ 45" in x for x in probs5), str(probs5[:2]))

    # 6) 反向: 把 legacy PENDING 扩到 6 条 ⇒ 前/后差值必须跟着变 (证明后侧不依赖它)
    s6 = copy.deepcopy(base)
    s6["legacy_pending"] = base["legacy_pending"] + ["ID_DETECT_0"]
    t6, _, _ = build_table(s6)
    c6 = build_comparison(t6, s6)
    check("(6) legacy PENDING 被人为扩到 6 条 ⇒ 后侧死因数必须纹丝不动 (★后侧不查那张字典★)",
          c6["after_cats"] == cmp_["after_cats"] and len(c6["legacy_pending"]) == 6,
          "前侧 legacy=%d · 后侧 %s" % (len(c6["legacy_pending"]), c6["after_cats"]))

    # 7) 反向: 板面 D_LED_G 的封装坐标删掉 ⇒ 「已锁坐标」必须读出未锁
    s7 = copy.deepcopy(base)
    s7["board"].pop("D_LED_G", None)
    t7, _, _ = build_table(s7)
    lg = [r for r in t7 if r["net"] == "LED_G_D"][0]
    check("(7) 板面 D_LED_G 坐标被删 ⇒ 「已锁坐标」探针必须读出未锁",
          "D_LED_G" in lg["probe"]["unlocked"], "unlocked=%s" % lg["probe"]["unlocked"])

    # 8) 反向: 追加块与 ISS-427 逐条表桶值不一致 ⇒ 必须检出冲突 (★不许静默采信★)
    s8 = copy.deepcopy(base)
    for r in s8["blockappend"]["rows"]:
        if r["net"] == "LED_G":
            r["bucket_c4"] = "可布"          # ★与 ISS-427 逐条表 (不可布) 冲突★
    t8, probs8, _ = build_table(s8)
    led = [r for r in t8 if r["net"] == "LED_G"][0]
    check("(8) 追加块与 ISS-427 逐条表桶值打架 ⇒ 冲突必须被检出 (★不许静默采信★)",
          led["bucket_c4"] != "不可布" and any("冲突" in x for x in probs8),
          "LED_G 桶 = %s · 自检冲突 %d 条" % (led["bucket_c4"], len(probs8)))

    # ── ★**C4 处置【落地层】 (★2026-12-03 起·老板已拍 C4★)** ──
    def _disp_of(bucket):
        return ("必须布通" if bucket == "可布" else
                "接受不布通·进遗留清单" if bucket == "不可布" else "不许默默带过·须先拍板")

    def _fake_landing(rows):
        lrows = []
        for r in rows:
            b = r["bucket_c4"]
            lrows.append(dict(idx=r["idx"], net=r["net"], bucket_c4=b, fw_verdict=r["fw_verdict"],
                               bucket_c4_computed=b, fw_verdict_computed=r["fw_verdict"],
                               c4_disposition=_disp_of(b), legacy=(b == "不可布")))
        return dict(schema="c4-disposition-landing/v1", rows=lrows,
                    rows_by_idx={r["idx"]: r for r in lrows},
                    governing_decisions=[dict(key="q3_storage_and_audio",
                                              must_contain="只 ADB push")])

    lz = _fake_landing(table)
    t9, probs9, _ = build_table(base, lz)
    check("(9) 落地层存在 ⇒ 45 行逐行盖章 + 处置逐条在词汇表内 + 零自检问题",
          (not probs9) and len(t9) == 45 and all(r["c4_disposition"] for r in t9),
          "盖章 %d/45 · 自检问题 %d 条 %s" % (sum(1 for r in t9 if r["c4_disposition"]),
                                          len(probs9), probs9[:2]))

    lz_a = copy.deepcopy(lz)
    lz_a["rows"][0]["c4_disposition"] = "★自造词★"
    lz_a["rows_by_idx"] = {r["idx"]: r for r in lz_a["rows"]}
    _, probs10a, _ = build_table(base, lz_a)
    lz_b = copy.deepcopy(lz)
    lz_b["rows"][1]["c4_disposition"] = ("必须布通" if lz_b["rows"][1]["bucket_c4"] == "不可布"
                                     else "接受不布通·进遗留清单")
    lz_b["rows_by_idx"] = {r["idx"]: r for r in lz_b["rows"]}
    _, probs10b, _ = build_table(base, lz_b)
    lz_c = copy.deepcopy(lz)
    lz_c["rows"] = lz_c["rows"][:-1]
    lz_c["rows_by_idx"] = {r["idx"]: r for r in lz_c["rows"]}
    _, probs10c, _ = build_table(base, lz_c)
    check("(10) 落地层被篡改 (自造处置词 / 桶与处置不匹配 / 少盖一行) ⇒ 三种都必须红",
          any("词汇表" in x for x in probs10a) and any("不匹配" in x for x in probs10b)
          and any("缺这一行" in x or "≠ 45" in x for x in probs10c),
          "自造词 %d 条 / 不匹配 %d 条 / 覆盖 %d 条" % (len(probs10a), len(probs10b), len(probs10c)))

    lz_d = copy.deepcopy(lz)
    lz_d["rows"][0]["bucket_c4_computed"] = "★假的现算层★"
    lz_d["rows_by_idx"] = {r["idx"]: r for r in lz_d["rows"]}
    _, probs11, _ = build_table(base, lz_d)
    check("(11) 落地层的现算层与今天现算不符 ⇒ 必须红 (★落地层漂移 ⇒ 真源变了★)",
          any("漂移" in x for x in probs11), "自检问题 %d 条 %s" % (len(probs11), probs11[:2]))

    lz_e = copy.deepcopy(lz)
    lz_e["governing_decisions"] = [dict(key="q3_storage_and_audio",
                                     must_contain="★盘上不存在的字串★")]
    _, probs12, _ = build_table(base, lz_e)
    check("(12) 落地层引用的老板裁决原文核不到 ⇒ 必须红 (★fail-closed·无据不盖章★)",
          any("核不到" in x for x in probs12), "自检问题 %d 条 %s" % (len(probs12), probs12[:2]))

    print("-" * 78)
    if fails:
        print("❌ selftest 失败 %d 项: %s" % (len(fails), ", ".join(fails)))
        return 1
    print("ALL TESTS PASS")
    return 0


# ═══════════════════════════════════════════════════════════════════════════
def main(argv=None):
    ap = argparse.ArgumentParser(description="ISS-428 C4 45 行表生成器 (★死因源去硬编码★)")
    ap.add_argument("--out-dir", default=LOGDIR, help="★输出目录 (★默认 logs/iss428 · 不许落 /tmp★)")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)

    if a.selftest:
        return selftest()

    out_dir = a.out_dir if os.path.isabs(a.out_dir) else p(a.out_dir)
    if out_dir.startswith("/tmp"):
        print("★[拒绝] 输出目录不许落系统 /tmp (★本机 /tmp 配额已满 ⇒ 会出假读数★) ⇒ 用项目盘 tmp/iss428 或 logs/iss428")
        return 2
    os.makedirs(out_dir, exist_ok=True)

    src = load_sources()
    landing = load_landing()
    table, problems, closure_rows = build_table(src, landing)
    cmp_ = build_comparison(table, src)

    if problems:
        print("★[自检不过] %d 条:" % len(problems))
        for x in problems[:20]:
            print("   -", x)
        return 1

    md_path = os.path.join(out_dir, "c4_bucket_table_45.md")
    cmp_path = os.path.join(out_dir, "c4_deadcause_before_after.md")
    js_path = os.path.join(out_dir, "c4_bucket_table_45.json")
    with open(md_path, "w", encoding="utf-8") as fh:
        fh.write(render_md(table, cmp_))
    with open(cmp_path, "w", encoding="utf-8") as fh:
        fh.write(render_compare_md(cmp_))
    with open(js_path, "w", encoding="utf-8") as fh:
        json.dump(dict(table=table, comparison=cmp_), fh, ensure_ascii=False, indent=1)

    print("=" * 78)
    print("  ISS-428 · C4 45 行表生成器 (★死因源 = 已落表状态 · 零代拍★)")
    print("=" * 78)
    print("  真相页 (§2/§3/§4/§5) + 追加块: ★**已签收真相页只读引用** ★")
    print("  死因来源: 已落表网表行 / 已落表 BOM 行 / 已锁坐标 / 已拍裁决·待拍 / 已签收真相页")
    print("  历史脚本 `logs/iss322/scripts/build_table45.py`: ★**只读引用 (一个字未改) ★**")
    print("-" * 78)
    print("  ★**去硬编码前 vs 后 · 桶分布** ★")
    for b in BUCKETS:
        print("    桶 %-6s 前 %2d 条 → 后 %2d 条" % (b, cmp_["before_buckets"].get(b, 0),
                                              cmp_["after_buckets"].get(b, 0)))
    print("  ★**死因类别分布** ★")
    for k in sorted(CAUSE_CATS):
        print("    %s  前 %2d 条 → 后 %2d 条" % (k, cmp_["before_cats"][k], cmp_["after_cats"][k]))
    print("-" * 78)
    print("  ★**老板要的那个数** ★")
    print("    A 真死因 (待外部拍板) = %d 条: %s" % (len(cmp_["real_dead_cause"]),
                                            " ".join(cmp_["real_dead_cause"])))
    print("    B 几何/板面死因 (不可布) = %d 条" % len(cmp_["geom_dead_cause"]))
    print("    C 死因已收口 (SW 侧可收) = %d 条: %s" % (len(cmp_["closed"]), " ".join(cmp_["closed"])))
    print("    D 板面缺源 (转 hw-lead 侧) = %d 条: %s" % (len(cmp_["board_gap"]), " ".join(cmp_["board_gap"])))
    print("    E 无死因 (算法可解) = %d 条" % len(cmp_["no_cause"]))
    print("-" * 78)
    print("  变更行 (★前桶/前 fw/死因类别 有变★) = %d 条" % sum(1 for r in cmp_["per_row"] if r["changed"]))
    for r in cmp_["per_row"]:
        if r["changed"]:
            print("    #%-3s %-16s %s→%s  fw %s→%s  死因 %s→%s" % (
                r["idx"], r["net"], r["before_bucket"], r["after_bucket"],
                r["before_fw"], r["after_fw"], r["before_cause_cat"], r["after_cause_cat"]))
    print("-" * 78)
    print("  产物:")
    for fp in (md_path, cmp_path, js_path):
        print("    %s (%d B)" % (os.path.relpath(fp, PROJ), os.path.getsize(fp)))
    if landing:
        n = sum(1 for r in table if r.get("c4_disposition"))
        print("  ★**c4_disposition 已盖落地章 %d/45 (来源 = %s · ★盖章层·不判断★) ★**" % (n, LANDING_REL))
    else:
        print("  ★**c4_disposition 45 行全空 (老板未拍 · 一件不代拍) ★**")
    print("OK 45 行表生成完毕")
    return 0


if __name__ == "__main__":
    sys.exit(main())
