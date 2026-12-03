#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ISS-412 · hw-lead · 「板只改一次」【板侧改动全集 vs 下料前一票否决项】漏项审计闸
=================================================================================================
派活: state/dispatch_briefs/ISS-412_hw_veto_to_boardside_gap_audit_cont1.md (项目总工 2026-11-25)
真相页: HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md (★机器块 = 本闸的注册表★)

★**本闸守的是「板侧项全集有没有漏掉一票否决项的板侧动作」, 不是板** ⇒ ★**零写板 · 零落表 ·
   零改既有闸判据 · 零改既有页正文 · 零挂链** ★

★**为什么需要它 (★本闸的命门判据★)**:
  ★「板只改一次」= 板 md5 全生命周期只许变 1 次 ⇒ 板侧要改的东西必须【一次做完】
  ★⇒ 「板侧项全集」必须【全集】; 而今天的全集 = 清单页 §2 逐条表 (33 条) + 作业包 §0.2③ (7 子项)
  ★⇒ 下料前一票否决项 (V-1/V-2/V-3/V-3b/V-3c) 里有 5 条板侧动作【不在全集里】
  ★⇒ 「闸全绿 ⇒ 可以动板」这个推论今天是假的 ⇒ 本闸专门把这条差集点出来

★**★现状必红 (★红的是现状, 不是闸故障★)**: T2 (差集) / T4 (盲区点名) 在今天都是红 ⇒ 裸跑 rc=1
★⇒ ★**本闸【零挂链】**: 它【不挂进】`state/gate_check.py` ⇒ 挂不挂由 main 拍 (★本单不代拍★)

五条判据:
  T1 否决项集合自洽 (fail-closed) : ★**从预检页按标题行【实读】出每条否决项** ★ ⇒ 读不到 / 读出 0 条 ⇒ 判红
                                    ⇒ 与真相页注册表【双向】对拍 (多一条 / 少一条 ⇒ 都红)
  T2 差集判红 (★命门★)            : ★**每条否决项的板侧动作必须落进「板侧项全集」(§2 逐条表 / §0.2③ /
                                     26 个 MARKERS), 否则【点名】哪一条差集** ★
  T3 差集项 4 字段齐全            : 板侧动作 · 判据命令 (脚本真实存在) · 落在哪一步 (S1~S13) · 会不会让板 md5 变
  T4 覆盖度闸的盲区点名 (★题眼★)  : ① 不带位号 (丝印/标注类) ⇒ 位号标记法抓不到 ② 带新位号但不在 MARKERS 里
                                     ③ 同位号 · 不同动作 ⇒ 标记串命中也抓不到
  T5 零挂链 + 板指纹自证           : 本闸名在 state/gate_check.py 里出现 0 次 · 板 md5/size/mtime 逐字相同 ·
                                     state/outbox/ 未动

退出码: 0 = 全过 · 1 = 有不通过项 (★现状必红★) · 2 = 用法错
用法:
  python3 HW/check_onepass_veto_to_boardside_gap.py            # 主模式 (★现状 rc=1★)
  python3 HW/check_onepass_veto_to_boardside_gap.py --selftest  # 反向用例 (★正向 ≥1 + 反向 ≥6★)

★**自检用 env 覆盖 (★让 --selftest 能换到临时副本★)**:
  VETO2SIDE_PREFLIGHT   预检页       (默认 = PROJ/HW/PCB/BOARD_ONEPASS_PREFLIGHT.md)
  VETO2SIDE_WORKPACKET  作业包页     (默认 = PROJ/HW/PCB/BOARD_ONEPASS_WORKPACKET.md)
  VETO2SIDE_AUDIT       真相页       (默认 = PROJ/HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md)
  VETO2SIDE_COVERAGE    覆盖度闸源码 (默认 = PROJ/HW/check_onepass_preflight_coverage.py)  ★只读, 用来取
                                     MARKERS / SOURCES / WP02_BINDING 三个常量 ★
  VETO2SIDE_PCB         板文件       (默认 = PROJ/HW/PCB/demo_mainboard.kicad_pcb)
  VETO2SIDE_GATECHECK   门禁链文件   (默认 = PROJ/state/gate_check.py)
  VETO2SIDE_OUTBOX      outbox 目录  (默认 = PROJ/state/outbox)

★**★本闸只读 (★从不写项目盘★)**: 本脚本【只 open(..., "r")】读项目文件; --selftest 的所有反向用例
   都在【临时副本】上做 (★临时副本写在项目沙盒 tmp/iss412/ 下, 不写系统 /tmp·★本机 /tmp 用户配额已打满★)
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)

GATE_NAME = "check_onepass_veto_to_boardside_gap"

PREFLIGHT = os.environ.get("VETO2SIDE_PREFLIGHT") or os.path.join(PROJ, "HW", "PCB", "BOARD_ONEPASS_PREFLIGHT.md")
WORKPACKET = os.environ.get("VETO2SIDE_WORKPACKET") or os.path.join(PROJ, "HW", "PCB", "BOARD_ONEPASS_WORKPACKET.md")
AUDIT = os.environ.get("VETO2SIDE_AUDIT") or os.path.join(PROJ, "HW", "PCB", "BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md")
COVERAGE = os.environ.get("VETO2SIDE_COVERAGE") or os.path.join(PROJ, "HW", "check_onepass_preflight_coverage.py")
PCB = os.environ.get("VETO2SIDE_PCB") or os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
GATECHECK = os.environ.get("VETO2SIDE_GATECHECK") or os.path.join(PROJ, "state", "gate_check.py")
OUTBOX = os.environ.get("VETO2SIDE_OUTBOX") or os.path.join(PROJ, "state", "outbox")

STEPS = ["S%d" % i for i in range(1, 14)]
# ★**§0.2 ③ 那一行在作业包里的定位 (★用固定锚点, 不靠行号·★行号会漂★)** ★
WP02_3_ANCHOR = "板侧改动清单 (★一次做完, 板 md5 只变一次★)"
# ★**否决项标题行的实读正则 (★按标题行读, 不许手抄清单★)** ★
VETO_HEADING_RE = re.compile(r"^###\s*★(V-[0-9A-Za-z]+)\s*·", re.M)


def read_text(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def parse_preflight_items(text):
    """★从预检页 §7 的 JSON 块抽 items (★与既有覆盖度闸同法★)"""
    if not text:
        return None
    m = re.search(r"```json\s*(\{.*?\})\s*```", text, re.S)
    if not m:
        return None
    try:
        data = json.loads(m.group(1))
    except Exception:
        return None
    items = data.get("items")
    return items if isinstance(items, list) else None


def parse_veto_headings(text):
    """★【实读】预检页里的否决项标题行 ⇒ 集合 (★读不到 / 0 条 ⇒ 上层判红★)"""
    if not text:
        return []
    return sorted(set(VETO_HEADING_RE.findall(text)))


def parse_wp02_3(text):
    """★【实读】作业包 §0.2 ③ 那一行 (★板侧改动清单·7 子项的来源★)"""
    if not text:
        return ""
    for line in text.split("\n"):
        if WP02_3_ANCHOR in line:
            return line
    return ""


def parse_audit_registry(text):
    """★从真相页抽机器块 (★注册表 = 否决项 → 板侧动作 / 差集项 4 字段★)"""
    if not text:
        return None
    m = re.search(r"```json\s*(\{.*?\})\s*```", text, re.S)
    if not m:
        return None
    try:
        data = json.loads(m.group(1))
    except Exception:
        return None
    if data.get("schema") != "board-veto-to-boardside-gap/v1":
        return None
    return data


def parse_coverage_constants(text):
    """★从既有覆盖度闸【源码】里取 MARKERS / SOURCES / WP02_BINDING 三个常量 (★只读, 不 import★
       ★用 AST 取字面量 ⇒ 多行 + 行内注释都不怕 (★正则会被注释里的括号骗★)★)"""
    if not text:
        return None
    try:
        tree = ast.parse(text)
    except Exception:
        return None
    found = {}
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        for tgt in node.targets:
            if isinstance(tgt, ast.Name) and tgt.id in ("MARKERS", "SOURCES", "WP02_BINDING"):
                try:
                    found[tgt.id] = ast.literal_eval(node.value)
                except Exception:
                    return None
    for k in ("MARKERS", "SOURCES", "WP02_BINDING"):
        if k not in found:
            return None
    found["SOURCES"] = set(found["SOURCES"])
    return found


def board_fingerprint(path):
    if not os.path.exists(path):
        return None
    st = os.stat(path)
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return {
        "md5": h.hexdigest(),
        "size": st.st_size,
        "mtime": st.st_mtime,
    }


def outbox_digest(root):
    """★outbox 递归清单 digest (★任一件被动过 ⇒ digest 变★)"""
    if not os.path.isdir(root):
        return None, 0
    lines = []
    for dp, dn, fn in os.walk(root):
        for f in fn:
            p = os.path.join(dp, f)
            try:
                with open(p, "rb") as fh:
                    h = hashlib.md5(fh.read()).hexdigest()
            except Exception:
                continue
            lines.append("%s  %s" % (h, os.path.relpath(p, root)))
    lines.sort(key=lambda s: s.split("  ", 1)[1])
    blob = "\n".join(lines) + "\n"
    return hashlib.md5(blob.encode("utf-8")).hexdigest(), len(lines)


# ==============================================================================
# 五条判据
# ==============================================================================
def check_T1(veto_ids, registry):
    """★否决项集合自洽 (fail-closed)★"""
    ok, bad = True, []
    if not veto_ids:
        return False, ["     ❌ 预检页里按标题行读不出任何否决项 (★fail-closed: 读不到 ≠ 算过★)"]
    if registry is None:
        return False, ["     ❌ 真相页的机器块读不出来 (或 schema 不对) ⇒ 无注册表 ⇒ 判红"]
    reg_ids = sorted({str(v.get("id")) for v in registry.get("veto_items", [])})
    missing = [v for v in veto_ids if v not in reg_ids]
    extra = [v for v in reg_ids if v not in veto_ids]
    if missing:
        ok = False
        bad.append("预检页里的否决项 %s 【不在注册表里】⇒ 没被登记 ⇒ 漏项" % missing)
    if extra:
        ok = False
        bad.append("注册表里的否决项 %s 【预检页里没有】⇒ 注册表过期 / 手抄 ⇒ 判红" % extra)
    # ★非板侧项必须带理由 (★「非板侧项 + 理由」是 brief 明确允许的唯一出口★) ★
    for v in registry.get("veto_items", []):
        disp = str(v.get("disposition", "")).strip()
        if disp == "non_board_side":
            if not str(v.get("reason", "")).strip():
                ok = False
                bad.append("否决项 %s 被登记为「非板侧项」但【没有理由】⇒ 判红" % v.get("id"))
        elif disp != "boardside":
            ok = False
            bad.append("否决项 %s 的 disposition=%r 既不是 boardside 也不是 non_board_side ⇒ 判红"
                       % (v.get("id"), disp))
    for nb in registry.get("non_board_side", []):
        if not str(nb.get("reason", "")).strip():
            ok = False
            bad.append("非板侧项 %s 没有理由 ⇒ 判红" % nb.get("id"))
    return ok, ["     否决项集合 (按标题行实读 %d 条: %s): %s"
                % (len(veto_ids), ",".join(veto_ids), "✔" if ok else "❌")] + \
           ["     ❌ %s" % b for b in bad]


def _action_covered(action, item_blob, wp02_3, markers):
    """★一个板侧动作有没有被登记进「板侧项全集」★
       登记通道 = ① §2 逐条表 (item 文本里出现全部探针 token) ② 作业包 §0.2③ ③ 26 个 MARKERS
       ★covered_by_item 非空 ⇒ 指定的清单 item 必须真的存在 (★不许登记一个不存在的 item★)★"""
    toks = [str(t) for t in action.get("probe_tokens", []) if str(t).strip()]
    covered_by = str(action.get("covered_by_item") or "").strip()
    if covered_by:
        hit = [it["id"] for it in item_blob if it["id"] == covered_by]
        if hit:
            return True, "§2 清单 item=%s" % covered_by
        return False, "登记指向的清单 item=%s 【不存在】" % covered_by
    if not toks:
        return False, "没有探针 token ⇒ 无法判定"
    for it in item_blob:
        # ★★ISS-437 · 2026-11-30 (hw-lead): 修【真 bug】 ★★
        #   ★**病根**: 老写法 `all(t in it for t in toks)` 里 `it` 是一个 dict ⇒ ★`t in it` 判的是
        #     【字典的键名】(id / text) ⇒ ★探针 token 永远打不中 ⇒ ★**§2 逐条表这条登记通道形同虚设**★
        #     ⇒ ★★落完 9 条它照样红 (★这【不是】现状红, 是闸坏了★) ★★
        #   ★**修法 (★按 L-40 误报修闸不修产物 + L-47 假红修在产生点★)**: ★改成按【条目内容】判命中★
        #     ⇒ `it["text"]` = 该 item 的完整 JSON (★与 `HW/check_onepass_boardside_universe_delta.py`
        #       的 `_action_covered` 同一口径★) ★
        #   ★**方向纪律**: ★判据方向一字未动 (★匹配不上 ⇒ 仍红★) · 只把「拿什么去匹配」从
        #     【键名】改成【条目内容】· ★且配了反向用例 (★删掉任一新条目 ⇒ 当场判红·见 --selftest R16/R17★) ★★
        blob = str(it.get("text") or "")
        if all(t in blob for t in toks):
            return True, "§2 清单 %s" % it.get("id")
    if all(t in wp02_3 for t in toks):
        return True, "作业包 §0.2③"
    if all(t in markers for t in toks):
        return True, "26 个 MARKERS"
    return False, "§2 清单 / §0.2③ / 26 MARKERS 三处都找不到"


def check_T2(registry, item_blobs, wp02_3, markers):
    """★差集判红 (★本闸的命门★)★"""
    ok, bad = True, []
    gaps = []
    for action in registry.get("actions", []):
        aid = str(action.get("id"))
        covered, where = _action_covered(action, item_blobs, wp02_3, markers)
        if not covered:
            ok = False
            gaps.append(action)
            bad.append("★差集★ 否决项 %s 的板侧动作 [%s] 未进「板侧项全集」(%s) ⇒ 板那一趟会漏做"
                       % (",".join(action.get("veto_refs", [])) or "?",
                          action.get("boardside_action", "?")[:40], where))
    return ok, ["     差集: %d 条板侧动作没进全集 (甲=真空洞 / 乙=换域登记): %s"
                % (len(gaps), "✔" if not gaps else "❌")] + \
           ["     ❌ %s" % b for b in bad], gaps


def check_T3(gaps, registry):
    """★差集项必须带齐 4 个字段 + 判据命令引用的脚本真实存在 + step 合法★"""
    ok, bad = True, []
    by_id = {str(a.get("id")): a for a in registry.get("actions", [])}
    for action in gaps:
        aid = str(action.get("id"))
        if not str(action.get("boardside_action", "")).strip():
            ok = False
            bad.append("差集项 %s 缺【板侧动作】" % aid)
        cmd = str(action.get("criterion_cmd", "")).strip()
        if not cmd:
            ok = False
            bad.append("差集项 %s 缺【判据命令】" % aid)
        scripts = [str(s) for s in action.get("criterion_scripts", []) if str(s).strip()]
        if not scripts:
            ok = False
            bad.append("差集项 %s 的判据命令没有列出判据脚本" % aid)
        for s in scripts:
            p = s if os.path.isabs(s) else os.path.join(PROJ, s)
            if not os.path.exists(p):
                ok = False
                bad.append("差集项 %s 的判据脚本在盘上不存在: %s" % (aid, s))
        st = str(action.get("step", "")).strip()
        if st not in STEPS:
            ok = False
            bad.append("差集项 %s 的 step=%r 不在 S1~S13" % (aid, st))
        cm = action.get("changes_board_md5")
        if not isinstance(cm, bool):
            ok = False
            bad.append("差集项 %s 的 changes_board_md5 必须是 true/false (★不许留空★)" % aid)
        elif cm is True and st in ("S9", "S11", "S12", "S13"):
            ok = False
            bad.append("差集项 %s 声明会改板 md5, 但 step=%s 是台账/放行步 (不改板面) ⇒ 自相矛盾"
                       % (aid, st))
    return ok, ["     差集项 4 字段 (板侧动作/判据命令/落进步/板 md5 是否变) 齐全: %s"
                % ("✔" if ok else "❌")] + ["     ❌ %s" % b for b in bad]


def check_T4(gaps, markers):
    """★覆盖度闸的盲区点名 (★题眼★)
       ★三类盲区可【同时】成立 (★一条差集项可以既带新位号·又有同位号命中别的动作★):
         ① no_refdes_marker_blind      : 不带位号 (丝印/标注类) ⇒ 26 个 MARKERS 天然抓不到
         ② new_refdes_not_in_MARKERS   : 带位号但该位号不在 MARKERS 里
         ③ same_marker_different_action: 该位号在 MARKERS 里, 但标记串命中的【是别的动作】⇒ 仍抓不到
       ★注册表里声明的 blind_class 必须与本闸【算出来】的逐字一致 (★声明与实况不符 ⇒ 判红·不许糊弄★)★"""
    ok, bad = True, []
    lines = []
    for action in gaps:
        refdes = [str(r) for r in action.get("refdes", []) if str(r).strip()]
        klasses = []
        if not refdes:
            klasses.append("no_refdes_marker_blind")
        else:
            missing = [r for r in refdes if r not in markers]
            present = [r for r in refdes if r in markers]
            if missing:
                klasses.append("new_refdes_not_in_MARKERS")
            if present:
                klasses.append("same_marker_different_action")
        if not klasses:
            klasses.append("【未声明 refdes ⇒ 盲区类型无法判定】")
        declared = action.get("blind_class")
        if isinstance(declared, str):
            declared = [declared]
        declared = sorted(str(d) for d in (declared or []))
        if declared != sorted(klasses):
            ok = False
            bad.append("盲区 [%s] 的注册表声明 blind_class=%s 与本闸实算 %s 不一致 ⇒ 判红"
                       % (action.get("gap_id", action.get("id")), declared, sorted(klasses)))
        ok = False
        gid = action.get("gap_id", action.get("id"))
        detail = {
            "no_refdes_marker_blind": "位号标记法盲区 (不带位号 ⇒ 26 个 MARKERS 天然抓不到)",
            "new_refdes_not_in_MARKERS": "新位号未进标记集 (%s 不在 26 个 MARKERS 里)"
                                        % ",".join(r for r in refdes if r not in markers),
            "same_marker_different_action": "同位号 · 不同动作 (%s 在标记集里, 但标记串命中的【是别的动作】)"
                                            % ",".join(r for r in refdes if r in markers),
        }
        for k in klasses:
            lines.append("     ❌ 盲区: [%s] %s ⇒ %s" % (gid, k, detail.get(k, k)))
            bad.append("盲区 [%s] ⇒ %s" % (gid, detail.get(k, k)))
    return ok, ["     覆盖度闸盲区: %d 条差集项落在 MARKERS 视野外: %s"
                % (len(gaps), "✔" if not gaps else "❌")] + lines + \
           ["     ❌ %s" % b for b in bad]


def check_T5(registry, gatecheck_text, fp, ob_digest, ob_count):
    """★零挂链 + 板指纹自证 + outbox 未动★"""
    ok, bad = True, []
    if gatecheck_text is None:
        ok = False
        bad.append("state/gate_check.py 读不到 ⇒ 判红")
    else:
        n = gatecheck_text.count(GATE_NAME)
        if n != 0:
            ok = False
            bad.append("本闸名在 state/gate_check.py 里出现 %d 次 ⇒ 挂链了 ⇒ 本单纪律是【零挂链】" % n)
    base = (registry or {}).get("baselines", {})
    if fp is None:
        ok = False
        bad.append("板文件读不到 ⇒ 判红")
    else:
        if fp["md5"] != base.get("board_md5"):
            ok = False
            bad.append("板 md5 变了: %s (基线 %s)" % (fp["md5"], base.get("board_md5")))
        if fp["size"] != base.get("board_size"):
            ok = False
            bad.append("板 size 变了: %s (基线 %s)" % (fp["size"], base.get("board_size")))
    if ob_digest is None:
        ok = False
        bad.append("state/outbox/ 读不到 ⇒ 判红")
    else:
        want = (base.get("outbox_manifest") or {})
        if want.get("digest") and ob_digest != want.get("digest"):
            ok = False
            bad.append("state/outbox/ 被动了: digest=%s (基线 %s)" % (ob_digest, want.get("digest")))
        if want.get("file_count") and ob_count != want.get("file_count"):
            ok = False
            bad.append("state/outbox/ 文件数变了: %d (基线 %s)" % (ob_count, want.get("file_count")))
    return ok, ["     零挂链: state/gate_check.py 里本闸名出现 %s 次"
                % (0 if gatecheck_text is None else gatecheck_text.count(GATE_NAME))] + \
           ["     板指纹: md5=%s size=%s" % (fp["md5"] if fp else "?", fp["size"] if fp else "?")] + \
           ["     outbox: %s 件 digest=%s" % (ob_count, ob_digest)] + \
           ["     ❌ %s" % b for b in bad]


# ==============================================================================
# 主模式
# ==============================================================================
def run_main():
    preflight_text = read_text(PREFLIGHT)
    wp_text = read_text(WORKPACKET)
    audit_text = read_text(AUDIT)
    cov_text = read_text(COVERAGE)
    gatecheck_text = read_text(GATECHECK)

    print("=" * 96)
    print("★ISS-412 · 「板侧改动全集 vs 下料前一票否决项」漏项审计闸 ★")
    print("★真相页: HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md (机器块 = 注册表) ★")
    print("★★红的是【现状】(5 条板侧动作没进板侧项全集), 不是闸故障 ★★")
    print("=" * 96)

    veto_ids = parse_veto_headings(preflight_text)
    registry = parse_audit_registry(audit_text)
    items = parse_preflight_items(preflight_text)
    wp02_3 = parse_wp02_3(wp_text)
    cov = parse_coverage_constants(cov_text)

    results = []
    ok_all = True

    # T1
    ok, lines = check_T1(veto_ids, registry)
    results.append(("T1 否决项集合自洽 (fail-closed)", ok, lines))
    ok_all = ok_all and ok

    # T2
    if items is None:
        ok, lines, gaps = False, ["     ❌ 预检页 §7 的 JSON 块读不出来 ⇒ 无从查覆盖 ⇒ 判红"], []
    elif cov is None:
        ok, lines, gaps = False, ["     ❌ 覆盖度闸源码读不出 MARKERS/SOURCES/WP02_BINDING ⇒ 判红"], []
    else:
        item_blobs = [{"id": str(it.get("id")), "text": json.dumps(it, ensure_ascii=False)}
                      for it in items]
        markers = [str(m) for m in cov.get("MARKERS", [])]
        ok, lines, gaps = check_T2(registry or {}, item_blobs, wp02_3, markers)
    results.append(("T2 差集判红 (★命门★)", ok, lines))
    ok_all = ok_all and ok

    # T3
    ok, lines = check_T3(gaps, registry or {})
    results.append(("T3 差集项 4 字段齐全", ok, lines))
    ok_all = ok_all and ok

    # T4
    markers = [str(m) for m in (cov or {}).get("MARKERS", [])]
    ok, lines = check_T4(gaps, markers)
    results.append(("T4 覆盖度闸盲区点名 (★题眼★)", ok, lines))
    ok_all = ok_all and ok

    # T5
    fp = board_fingerprint(PCB)
    ob_digest, ob_count = outbox_digest(OUTBOX)
    ok, lines = check_T5(registry or {}, gatecheck_text, fp, ob_digest, ob_count)
    results.append(("T5 零挂链 + 板指纹自证", ok, lines))
    ok_all = ok_all and ok

    for name, ok, lines in results:
        print("\n【%s】 %s" % (name, "✔ 通过" if ok else "❌ 不通过"))
        for l in lines:
            print(l)

    print("\n" + "-" * 96)
    if ok_all:
        print("✅ 全部通过 —— 板侧项全集已含全部下料前一票否决项的板侧动作")
    else:
        print("❌ 不通过 —— ★★板侧项全集漏了否决项的板侧动作 ⇒ 板那一趟照 §2+§0.2③ 做会漏做 ⇒ 板 md5 变第二次★★")
        print("   ⇒ 补丁建议见真相页 §7.1 (P1~P6) · ★由 main 拍, 本闸零挂链★")
    print("-" * 96)
    return 0 if ok_all else 1


# ==============================================================================
# 反向用例 (--selftest)
# ==============================================================================
def _sandbox():
    """★沙盒放项目 tmp/iss412/ 下 (★不写系统 /tmp·★本机 /tmp 用户配额已打满★) ★"""
    d = os.path.join(PROJ, "tmp", "iss412", "_selftest")
    if os.path.isdir(d):
        shutil.rmtree(d)
    os.makedirs(d)
    return d


def _mk_fixture(sandbox, name, preflight=None, workpacket=None, audit=None,
                coverage=None, gatecheck=None, pcb=None, outbox=None):
    """★做一份【临时副本】并返回 (env 覆盖字典) ★"""
    env = {}
    files = {}
    if preflight is not None:
        p = os.path.join(sandbox, name + "_preflight.md")
        with open(p, "w", encoding="utf-8") as f:
            f.write(preflight)
        files["VETO2SIDE_PREFLIGHT"] = p
    if workpacket is not None:
        p = os.path.join(sandbox, name + "_workpacket.md")
        with open(p, "w", encoding="utf-8") as f:
            f.write(workpacket)
        files["VETO2SIDE_WORKPACKET"] = p
    if audit is not None:
        p = os.path.join(sandbox, name + "_audit.md")
        with open(p, "w", encoding="utf-8") as f:
            f.write(audit)
        files["VETO2SIDE_AUDIT"] = p
    if coverage is not None:
        p = os.path.join(sandbox, name + "_coverage.py")
        with open(p, "w", encoding="utf-8") as f:
            f.write(coverage)
        files["VETO2SIDE_COVERAGE"] = p
    if gatecheck is not None:
        p = os.path.join(sandbox, name + "_gatecheck.py")
        with open(p, "w", encoding="utf-8") as f:
            f.write(gatecheck)
        files["VETO2SIDE_GATECHECK"] = p
    if pcb is not None:
        p = os.path.join(sandbox, name + "_pcb.kicad_pcb")
        with open(p, "w", encoding="utf-8") as f:
            f.write(pcb)
        files["VETO2SIDE_PCB"] = p
    if outbox is not None:
        p = os.path.join(sandbox, name + "_outbox")
        os.makedirs(p, exist_ok=True)
        for fn, content in outbox.items():
            with open(os.path.join(p, fn), "w", encoding="utf-8") as f:
                f.write(content)
        files["VETO2SIDE_OUTBOX"] = p
    env.update(files)
    return env


def _apply_env(env):
    for k, v in env.items():
        os.environ[k] = v


def _restore_env(saved):
    for k in saved:
        os.environ.pop(k, None)


def _base_preflight():
    """★一份【合成】预检页: 2 个否决项标题 + §7 JSON 块 (含 1 个已登记动作)★"""
    items = [{
        "id": "B01_TEST", "source_iss": "ISS-266", "title": "t",
        "current_state": "[实测] x", "action": "x", "criterion": "python3 HW/x.py",
        "step": "S1", "blocked_by": "-", "evidence": "[实测]",
    }, {
        "id": "B02_TEST", "source_iss": "ISS-266", "title": "t2",
        "current_state": "[实测] y", "action": "y", "criterion": "python3 HW/y.py",
        "step": "S6", "blocked_by": "-", "evidence": "[实测]",
    }]
    return ("## §7\n```json\n" + json.dumps({"schema": "x", "items": items}, ensure_ascii=False) +
            "\n```\n### ★V-1 · 一票否决项一\n### ★V-2 · 一票否决项二\n")


def _base_coverage():
    return ('MARKERS = ["AAA_REF", "BBB_REF"]\n'
            'SOURCES = {"ISS-266"}\n'
            'WP02_BINDING = {\n    "①": (["B01_TEST"], []),\n}\n')


def _base_workpacket():
    return "| ★**③** ★ | " + WP02_3_ANCHOR + " | x |\n"


FIXTURE_BOARD_BYTES = "board-bytes"
FIXTURE_OUTBOX = {"a.md": "a"}


def _fixture_baselines():
    """★夹具基线 (★【写死】于【未被破坏的】夹具内容 ⇒ 反向用例改了板/outbox 就能被抓出来★)"""
    board_md5 = hashlib.md5(FIXTURE_BOARD_BYTES.encode("utf-8")).hexdigest()
    board_size = len(FIXTURE_BOARD_BYTES.encode("utf-8"))
    lines = []
    for fn, content in FIXTURE_OUTBOX.items():
        lines.append("%s  %s" % (hashlib.md5(content.encode("utf-8")).hexdigest(), fn))
    lines.sort(key=lambda s: s.split("  ", 1)[1])
    blob = "\n".join(lines) + "\n"
    ob_digest = hashlib.md5(blob.encode("utf-8")).hexdigest()
    return {
        "board_md5": board_md5,
        "board_size": board_size,
        "board_mtime": None,
        "outbox_manifest": {"digest": ob_digest, "file_count": len(FIXTURE_OUTBOX)},
    }


def _base_audit(actions=None, veto_items=None, baselines=None):
    if actions is None:
        actions = [{
            "id": "A1", "veto_refs": ["V-1"], "gap_id": "GAP-T", "gap_class": "A_void",
            "boardside_action": "已登记的动作", "probe_tokens": ["AAA_REF"],
            "kind": "k", "refdes": ["AAA_REF"], "blind_class": ["same_marker_different_action"],
            "criterion_cmd": "python3 HW/check_step1_parts_spec.py",
            "criterion_scripts": ["HW/check_step1_parts_spec.py"],
            "step": "S6", "changes_board_md5": True, "covered_by_item": "B01_TEST",
        }]
    if veto_items is None:
        veto_items = [
            {"id": "V-1", "disposition": "boardside", "actions": ["A1"], "note": "n"},
            {"id": "V-2", "disposition": "non_board_side", "reason": "理由", "actions": []},
        ]
    if baselines is None:
        baselines = _fixture_baselines()
    reg = {
        "schema": "board-veto-to-boardside-gap/v1",
        "issue": "ISS-412",
        "veto_items": veto_items,
        "non_board_side": [],
        "actions": actions,
        "baselines": baselines,
    }
    return "## §5\n```json\n" + json.dumps(reg, ensure_ascii=False) + "\n```\n"


def run_selftest():
    sandbox = _sandbox()
    saved = {k: os.environ.get(k) for k in (
        "VETO2SIDE_PREFLIGHT", "VETO2SIDE_WORKPACKET", "VETO2SIDE_AUDIT",
        "VETO2SIDE_COVERAGE", "VETO2SIDE_PCB", "VETO2SIDE_GATECHECK", "VETO2SIDE_OUTBOX")}
    cases = []

    def base_env(name, **kw):
        env = _mk_fixture(
            sandbox, name,
            preflight=kw.get("preflight", _base_preflight()),
            workpacket=kw.get("workpacket", _base_workpacket()),
            audit=kw.get("audit", _base_audit()),
            coverage=kw.get("coverage", _base_coverage()),
            gatecheck=kw.get("gatecheck", "# no gate\n"),
            pcb=kw.get("pcb", FIXTURE_BOARD_BYTES),
            outbox=kw.get("outbox", dict(FIXTURE_OUTBOX)),
        )
        return env

    def run(env):
        """★在临时副本上跑【本闸的全部判据】⇒ (ok_all, per_case_ok) ★"""
        _apply_env(env)
        try:
            pf = read_text(os.environ["VETO2SIDE_PREFLIGHT"])
            wp = read_text(os.environ["VETO2SIDE_WORKPACKET"])
            au = read_text(os.environ["VETO2SIDE_AUDIT"])
            cv = read_text(os.environ["VETO2SIDE_COVERAGE"])
            gc = read_text(os.environ["VETO2SIDE_GATECHECK"])
            veto_ids = parse_veto_headings(pf)
            registry = parse_audit_registry(au)
            items = parse_preflight_items(pf)
            wp02_3 = parse_wp02_3(wp)
            cov = parse_coverage_constants(cv)
            if items is None or cov is None or registry is None:
                return False, [False, False, False, False, False]
            item_blobs = [{"id": str(it.get("id")), "text": json.dumps(it, ensure_ascii=False)}
                          for it in items]
            markers = [str(m) for m in cov.get("MARKERS", [])]
            t1 = check_T1(veto_ids, registry)[0]
            _, _, gaps = check_T2(registry, item_blobs, wp02_3, markers)
            t2 = check_T2(registry, item_blobs, wp02_3, markers)[0]
            t3 = check_T3(gaps, registry)[0]
            t4 = check_T4(gaps, markers)[0]
            fp = board_fingerprint(os.environ["VETO2SIDE_PCB"])
            od, oc = outbox_digest(os.environ["VETO2SIDE_OUTBOX"])
            # ★基线用【夹具基线】(★写死的干净值★) ⇒ 反向用例改了板 / 动了 outbox ⇒ 当场被抓★
            t5 = check_T5(registry, gc, fp, od, oc)[0]
            return t1 and t2 and t3 and t4 and t5, [t1, t2, t3, t4, t5]
        finally:
            _restore_env(saved)

    # ---------- 正向: 一个完全自洽的副本 ⇒ 全绿 ----------
    env = base_env("pos")
    ok, per = run(env)
    cases.append(("P1 全部自洽的副本 (否决项已登记 + 基线对齐) ⇒ 全绿", ok, per))

    # ---------- 反向 1: 预检页读不到否决项标题 ⇒ T1 红 ----------
    pf = _base_preflight().replace("### ★V-1 · 一票否决项一\n", "")
    env = base_env("r1", preflight=pf)
    ok, per = run(env)
    cases.append(("R1 预检页删掉否决项标题 ⇒ T1 判红 (fail-closed)", (not ok) and (not per[0]), per))

    # ---------- 反向 2: 注册表比预检页多一条否决项 ⇒ T1 红 ----------
    au = _base_audit(veto_items=[
        {"id": "V-1", "disposition": "boardside", "actions": ["A1"], "note": "n"},
        {"id": "V-2", "disposition": "non_board_side", "reason": "理由", "actions": []},
        {"id": "V-9", "disposition": "non_board_side", "reason": "理由", "actions": []},
    ])
    env = base_env("r2", audit=au)
    ok, per = run(env)
    cases.append(("R2 注册表多一条预检页没有的否决项 ⇒ T1 判红 (注册表过期/手抄)", (not ok) and (not per[0]), per))

    # ---------- 反向 3: 注册表少一条否决项 ⇒ T1 红 ----------
    au = _base_audit(veto_items=[
        {"id": "V-1", "disposition": "boardside", "actions": ["A1"], "note": "n"},
    ])
    env = base_env("r3", audit=au)
    ok, per = run(env)
    cases.append(("R3 注册表少一条否决项 ⇒ T1 判红 (漏登记)", (not ok) and (not per[0]), per))

    # ---------- 反向 4: 非板侧项没理由 ⇒ T1 红 ----------
    au = _base_audit(veto_items=[
        {"id": "V-1", "disposition": "boardside", "actions": ["A1"], "note": "n"},
        {"id": "V-2", "disposition": "non_board_side", "reason": "", "actions": []},
    ])
    env = base_env("r4", audit=au)
    ok, per = run(env)
    cases.append(("R4 非板侧项没有理由 ⇒ T1 判红", (not ok) and (not per[0]), per))

    # ---------- 反向 5: 差集项 (动作没进全集) ⇒ T2 红 ----------
    au = _base_audit(actions=[{
        "id": "A1", "veto_refs": ["V-1"], "gap_id": "GAP-T", "gap_class": "A_void",
        "boardside_action": "没被登记的动作", "probe_tokens": ["ZZZ_NOT_REGISTERED"],
        "kind": "k", "refdes": ["ZZZ_REF"], "blind_class": ["new_refdes_not_in_MARKERS"],
        "criterion_cmd": "python3 HW/check_step1_parts_spec.py",
        "criterion_scripts": ["HW/check_step1_parts_spec.py"],
        "step": "S6", "changes_board_md5": True, "covered_by_item": None,
    }])
    env = base_env("r5", audit=au)
    ok, per = run(env)
    cases.append(("R5 板侧动作没进「板侧项全集」⇒ T2 判红 (★命门★)", (not ok) and (not per[1]), per))

    # ---------- 反向 6: 差集项缺 4 字段之一 (step 非法) ⇒ T3 红 ----------
    au = _base_audit(actions=[{
        "id": "A1", "veto_refs": ["V-1"], "gap_id": "GAP-T", "gap_class": "A_void",
        "boardside_action": "没被登记的动作", "probe_tokens": ["ZZZ_NOT_REGISTERED"],
        "kind": "k", "refdes": ["ZZZ_REF"], "blind_class": ["new_refdes_not_in_MARKERS"],
        "criterion_cmd": "python3 HW/check_step1_parts_spec.py",
        "criterion_scripts": ["HW/check_step1_parts_spec.py"],
        "step": "S99", "changes_board_md5": True, "covered_by_item": None,
    }])
    env = base_env("r6", audit=au)
    ok, per = run(env)
    cases.append(("R6 差集项的 step 不在 S1~S13 ⇒ T3 判红", (not ok) and (not per[2]), per))

    # ---------- 反向 7: 差集项的判据脚本不存在 ⇒ T3 红 ----------
    au = _base_audit(actions=[{
        "id": "A1", "veto_refs": ["V-1"], "gap_id": "GAP-T", "gap_class": "A_void",
        "boardside_action": "没被登记的动作", "probe_tokens": ["ZZZ_NOT_REGISTERED"],
        "kind": "k", "refdes": ["ZZZ_REF"], "blind_class": ["new_refdes_not_in_MARKERS"],
        "criterion_cmd": "python3 HW/no_such_script_xyz.py",
        "criterion_scripts": ["HW/no_such_script_xyz.py"],
        "step": "S6", "changes_board_md5": True, "covered_by_item": None,
    }])
    env = base_env("r7", audit=au)
    ok, per = run(env)
    cases.append(("R7 差集项的判据脚本在盘上不存在 ⇒ T3 判红", (not ok) and (not per[2]), per))

    # ---------- 反向 8: 声明改板 md5 但 step 是台账步 ⇒ T3 红 ----------
    au = _base_audit(actions=[{
        "id": "A1", "veto_refs": ["V-1"], "gap_id": "GAP-T", "gap_class": "A_void",
        "boardside_action": "没被登记的动作", "probe_tokens": ["ZZZ_NOT_REGISTERED"],
        "kind": "k", "refdes": ["ZZZ_REF"], "blind_class": ["new_refdes_not_in_MARKERS"],
        "criterion_cmd": "python3 HW/check_step1_parts_spec.py",
        "criterion_scripts": ["HW/check_step1_parts_spec.py"],
        "step": "S13", "changes_board_md5": True, "covered_by_item": None,
    }])
    env = base_env("r8", audit=au)
    ok, per = run(env)
    cases.append(("R8 声明会改板 md5 却落在 S13 (台账步) ⇒ T3 判红 (自相矛盾)", (not ok) and (not per[2]), per))

    # ---------- 反向 9: 差集项不带位号 ⇒ T4 点名 (位号标记法盲区) ----------
    au = _base_audit(actions=[{
        "id": "A1", "veto_refs": ["V-1"], "gap_id": "GAP-SILK", "gap_class": "A_void",
        "boardside_action": "丝印标注类动作", "probe_tokens": ["ZZZ_NOT_REGISTERED"],
        "kind": "silkscreen_annotation", "refdes": [], "blind_class": ["no_refdes_marker_blind"],
        "criterion_cmd": "python3 HW/check_step1_parts_spec.py",
        "criterion_scripts": ["HW/check_step1_parts_spec.py"],
        "step": "S7", "changes_board_md5": True, "covered_by_item": None,
    }])
    env = base_env("r9", audit=au)
    ok, per = run(env)
    cases.append(("R9 差集项不带位号 (丝印类) ⇒ T4 点名『位号标记法盲区』", (not ok) and (not per[3]), per))

    # ---------- 反向 10: 差集项带新位号但不在 MARKERS 里 ⇒ T4 点名 ----------
    au = _base_audit(actions=[{
        "id": "A1", "veto_refs": ["V-1"], "gap_id": "GAP-NEWREF", "gap_class": "A_void",
        "boardside_action": "新位号 land 换封装", "probe_tokens": ["ZZZ_NOT_REGISTERED"],
        "kind": "footprint_swap", "refdes": ["NEW_REF_X"], "blind_class": ["new_refdes_not_in_MARKERS"],
        "criterion_cmd": "python3 HW/check_step1_parts_spec.py",
        "criterion_scripts": ["HW/check_step1_parts_spec.py"],
        "step": "S6", "changes_board_md5": True, "covered_by_item": None,
    }])
    env = base_env("r10", audit=au)
    ok, per = run(env)
    cases.append(("R10 差集项带新位号但不在 26 MARKERS 里 ⇒ T4 点名", (not ok) and (not per[3]), per))

    # ---------- 反向 11: 本闸名出现在 state/gate_check.py 里 ⇒ T5 红 ----------
    env = base_env("r11", gatecheck="# " + GATE_NAME + "\n")
    ok, per = run(env)
    cases.append(("R11 本闸名出现在 state/gate_check.py 里 ⇒ T5 判红 (挂链了)", (not ok) and (not per[4]), per))

    # ---------- 反向 12: 板指纹被改 ⇒ T5 红 ----------
    env = base_env("r12", pcb="board-bytes-CHANGED")
    ok, per = run(env)
    cases.append(("R12 板文件内容被改 ⇒ T5 判红 (板指纹变了)", (not ok) and (not per[4]), per))

    # ---------- 反向 13: outbox 被动 ⇒ T5 红 ----------
    env = base_env("r13")
    # 先跑一次拿基线, 再动 outbox
    _apply_env(env)
    od0, oc0 = outbox_digest(os.environ["VETO2SIDE_OUTBOX"])
    _restore_env(saved)
    with open(os.path.join(env["VETO2SIDE_OUTBOX"], "new.md"), "w", encoding="utf-8") as f:
        f.write("x")
    ok, per = run(env)
    cases.append(("R13 state/outbox/ 多了一个文件 ⇒ T5 判红 (outbox 被动过)", (not ok) and (not per[4]), per))

    # ---------- 反向 14: 真相页机器块读不出来 ⇒ T1 红 ----------
    env = base_env("r14", audit="## §5\n没有 json 块\n")
    ok, per = run(env)
    cases.append(("R14 真相页机器块读不出来 ⇒ T1 判红 (无注册表)", (not ok) and (not per[0]), per))

    # ---------- 反向 15: 覆盖度闸源码读不出 MARKERS ⇒ T2 红 ----------
    env = base_env("r15", coverage="SOURCES = {\"ISS-266\"}\n")
    ok, per = run(env)
    cases.append(("R15 覆盖度闸源码读不出 MARKERS ⇒ T2 判红 (判据来源缺失)", (not ok) and (not per[1]), per))

    # ---------- ★★ISS-437 · 反向 16/17: §2 逐条表登记通道的【真修复】证明 ★★
    #   ★病根 (★本单实跑定位★): `all(t in it for t in toks)` 里 `it` 是 dict ⇒ 判的是【键名】★
    #     ⇒ ★**清单页里落满 9 条, T2 照样红** (★闸坏了·不是现状红·L-40/L-47★) ★
    #   ★R16 正向: 5 条老账动作的探针 token 全部落在【清单页条目内容】里 ⇒ T2 转绿 ★
    #     (★作业包 §0.2③ 与 MARKERS 都不含那些 token ⇒ 只可能靠 §2 通道命中★) ★
    #   ★R17 反向: 删掉【任一】那 5 条中的一条 ⇒ T2 必须当场判红 (★证明这次改动自己抓得住漏项★) ★
    _iss437_probe_items = [
        ("B38_SOM_PIN1_SILK",
         "4 个 SoM 座 (J_SOM_P1..J_SOM_P4) 加 pin-1 丝印 (F.SilkS) 极性标注"),
        ("B39_LOADSW_UQFN4_LAND",
         "U_EN_SW / U_PWR_SW 的 land 换成 UQFN-4 (TI TPS22991RAA land = 4 脚单排 @0.4mm pitch)"),
        ("B40_FP_5REF_SWAP",
         "Q1/Q2 = CSD16406Q3 · U_BATPROT = BQ2970 · U_LDO_S28 = TPS7A2028DQNR · U_SUPV = TPS3808G01DBVR"),
        ("B41_FP_TPS7A20_FAMILY",
         "同族 6 只 TPS7A20 LDO 的 TPS7A20 封装几何一并改正 (U_LDO_IO18 / U_LDO_S18B ...)"),
        ("B42_Q1Q2_PADNET",
         "Q1/Q2 板面 pad->net 重排 (pad4=G/两源各挂各的) + 拆 BAT_GATE 共网 + 符号补 8 脚 (CSD16406Q3)"),
    ]

    def _iss437_preflight(drop=None):
        items = [{
            "id": iid, "source_iss": "ISS-354", "title": act,
            "current_state": "[实测] x", "action": act,
            "criterion": "python3 HW/check_step1_parts_spec.py",
            "step": "S6", "blocked_by": "-", "evidence": "[实测]",
        } for iid, act in _iss437_probe_items if iid != drop]
        items.append({
            "id": "B01_TEST", "source_iss": "ISS-266", "title": "t",
            "current_state": "[实测] x", "action": "x", "criterion": "python3 HW/x.py",
            "step": "S1", "blocked_by": "-", "evidence": "[实测]",
        })
        return ("## §7\n```json\n" + json.dumps({"schema": "x", "items": items}, ensure_ascii=False) +
                "\n```\n### ★V-1 · 一票否决项一\n### ★V-2 · 一票否决项二\n"
                "### ★V-3 · 一票否决项三\n### ★V-3b · 一票否决项三b\n"
                "### ★V-3c · 一票否决项三c\n")

    _iss437_actions = [{
        "id": "A-SILK-SOM-PIN1", "veto_refs": ["V-1"], "gap_id": "GAP-1", "gap_class": "A_void",
        "boardside_action": "4 个 SoM 座加 pin-1 极性丝印",
        "probe_tokens": ["F.SilkS", "极性", "pin-1 丝印", "J_SOM_P1"],
        "kind": "silkscreen_annotation", "refdes": [], "blind_class": ["no_refdes_marker_blind"],
        "criterion_cmd": "python3 HW/check_step1_parts_spec.py",
        "criterion_scripts": ["HW/check_step1_parts_spec.py"],
        "step": "S7", "changes_board_md5": True, "covered_by_item": None,
    }, {
        "id": "A-LAND-LOADSW", "veto_refs": ["V-3c"], "gap_id": "GAP-2", "gap_class": "A_void",
        "boardside_action": "U_EN_SW / U_PWR_SW 的 land 换成 UQFN-4",
        "probe_tokens": ["U_PWR_SW", "UQFN-4", "TPS22991RAA land"],
        "kind": "footprint_swap", "refdes": ["U_EN_SW", "U_PWR_SW"],
        "blind_class": ["new_refdes_not_in_MARKERS"],
        "criterion_cmd": "python3 HW/check_step1_parts_spec.py",
        "criterion_scripts": ["HW/check_step1_parts_spec.py"],
        "step": "S6", "changes_board_md5": True, "covered_by_item": None,
    }, {
        "id": "A-FP-5REF-SWAP", "veto_refs": ["V-3"], "gap_id": "GAP-3", "gap_class": "A_void",
        "boardside_action": "Q1/Q2 -> VSON-8 + U_BATPROT/U_LDO_S28/U_SUPV 换真封装",
        "probe_tokens": ["CSD16406Q3", "BQ2970", "TPS3808G01DBVR", "TPS7A2028DQNR"],
        "kind": "footprint_swap", "refdes": ["Q1", "Q2", "U_BATPROT", "U_LDO_S28", "U_SUPV"],
        "blind_class": ["new_refdes_not_in_MARKERS"],
        "criterion_cmd": "python3 HW/check_step1_parts_spec.py",
        "criterion_scripts": ["HW/check_step1_parts_spec.py"],
        "step": "S6", "changes_board_md5": True, "covered_by_item": None,
    }, {
        "id": "A-FP-6LDO-TPS7A20", "veto_refs": ["V-3"], "gap_id": "GAP-4", "gap_class": "A_void",
        "boardside_action": "同族 6 只 TPS7A20 LDO 封装几何改正",
        "probe_tokens": ["TPS7A20 封装几何", "U_LDO_IO18", "U_LDO_S18B"],
        "kind": "footprint_swap", "refdes": ["U_LDO_IO18", "U_LDO_L18", "U_LDO_S12",
                                             "U_LDO_IO33", "U_LDO_S18B", "U_LDO_L33"],
        "blind_class": ["new_refdes_not_in_MARKERS"],
        "criterion_cmd": "python3 HW/check_step1_parts_spec.py",
        "criterion_scripts": ["HW/check_step1_parts_spec.py"],
        "step": "S6", "changes_board_md5": True, "covered_by_item": None,
    }, {
        "id": "A-PADNET-Q1Q2", "veto_refs": ["V-3b"], "gap_id": "GAP-5", "gap_class": "A_void",
        "boardside_action": "Q1/Q2 板面 pad->net 重排 + 拆 BAT_GATE 共网",
        "probe_tokens": ["BAT_GATE 共网", "CSD16406Q3", "pad->net 重排"],
        "kind": "padnet_remap", "refdes": ["Q1", "Q2"],
        "blind_class": ["new_refdes_not_in_MARKERS"],
        "criterion_cmd": "python3 HW/check_step1_parts_spec.py",
        "criterion_scripts": ["HW/check_step1_parts_spec.py"],
        "step": "S6", "changes_board_md5": True, "covered_by_item": None,
    }]
    _iss437_audit = _base_audit(
        actions=_iss437_actions,
        veto_items=[
            {"id": "V-1", "disposition": "boardside",
             "actions": ["A-SILK-SOM-PIN1"], "note": "n"},
            {"id": "V-2", "disposition": "non_board_side", "reason": "理由", "actions": []},
            {"id": "V-3", "disposition": "boardside",
             "actions": ["A-FP-5REF-SWAP", "A-FP-6LDO-TPS7A20"], "note": "n"},
            {"id": "V-3b", "disposition": "boardside", "actions": ["A-PADNET-Q1Q2"], "note": "n"},
            {"id": "V-3c", "disposition": "boardside", "actions": ["A-LAND-LOADSW"], "note": "n"},
        ])

    # ★R16 正向: 5 条老账动作的 token 全在【清单页条目内容】里 ⇒ T2 转绿 (★证明修好了·不是恒红★) ★
    env = base_env("r16", preflight=_iss437_preflight(), audit=_iss437_audit)
    ok, per = run(env)
    cases.append(("R16 ★ISS-437★ 5 条老账动作的探针 token 落在【清单页条目内容】里 ⇒ T2 转绿 "
                  "(★证明『§2 逐条表』这条登记通道真能打中★)",
                  ok and per[1], per))

    # ★R17 反向: 删掉任一那 5 条中的一条 ⇒ T2 必须当场判红 (★证明这次改动自己抓得住漏项★) ★
    _r17_drop = "B42_Q1Q2_PADNET"
    env = base_env("r17", preflight=_iss437_preflight(drop=_r17_drop), audit=_iss437_audit)
    ok, per = run(env)
    cases.append(("R17 ★ISS-437★ 删掉清单页里的 %s ⇒ T2 当场判红 "
                  "(★证明这次改动不是把红灯调没★)" % _r17_drop,
                  (not ok) and (not per[1]), per))

    print("=" * 96)
    print("★ISS-412 新闸 --selftest (★临时副本全在 tmp/iss412/_selftest/ · 不写系统 /tmp★)")
    print("=" * 96)
    npass = nfail = 0
    for name, ok, per in cases:
        tag = "PASS" if ok else "FAIL"
        if ok:
            npass += 1
        else:
            nfail += 1
        print("[%s] %s" % (tag, name))
        print("        判据位 T1..T5 = %s" % per)
    print("-" * 96)
    print("用例: 共 %d 条 (正向 %d + 反向 %d) · 通过 %d · 失败 %d"
          % (len(cases), 1, len(cases) - 1, npass, nfail))
    shutil.rmtree(sandbox, ignore_errors=True)
    if npass == len(cases) and len(cases) >= 7:
        print("ALL TESTS PASS")
        return 0
    print("SOME TESTS FAILED")
    return 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return run_selftest()
    return run_main()


if __name__ == "__main__":
    sys.exit(main())
