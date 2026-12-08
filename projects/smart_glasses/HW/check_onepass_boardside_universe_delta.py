#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★ISS-431 · hw-lead · 「板那一趟」板侧项全集的【增量差集】闸 ★

★★**它判的是【增量】, 不是重复 ISS-412 的静态差集**★★
★**ISS-412 的闸 (`HW/check_onepass_veto_to_boardside_gap.py`) 判的是「否决项 → 板侧项全集」这一个方向 (静态差集) ★
★**本闸判的是「★新签收单带来的板侧动作 → 板侧项全集★」这一个方向 (增量差集) ★ ⇒ ★**并且把 ISS-412 那 5 条老差集一并纳入判据 (T3), 不许因为本单是新闸就放过老账**★★

★★**板侧项全集 = 三处承载 (★ISS-412 交卷页 §1.1 逐字口径★)**★★
★**① 清单页 `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` 的 items JSON (★33 条 `B01_*` ~ `B33_*`★) ★**
★**② 作业包 `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` §0.2 ③ 那一行的 7 个板侧改动子项 ★**
★**③ 覆盖度闸 `HW/check_onepass_preflight_coverage.py` 的 26 个 `MARKERS` + 11 个 `SOURCES` ★**

★★★**本闸的硬边界**★★★
★**只读 (★只 `open(..., "r")`★) · 沙盒只写项目盘 `tmp/iss431/` · 零写板 · 零落表 · 零改既有闸 · 零改既有页正文 · 零挂链** ★

★**用法**: ★`python3 HW/check_onepass_boardside_universe_delta.py --selftest` (★rc=0 · 末行 `ALL TESTS PASS`★) ★
★★`python3 HW/check_onepass_boardside_universe_delta.py` (★裸跑: ★**红 = 现状有漏项, rc=1**★)★★
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)

GATE_NAME = "check_onepass_boardside_universe_delta"

DELTA_PAGE = os.environ.get("BSUNIV_DELTA_PAGE") or os.path.join(
    PROJ, "HW", "PCB", "BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA.md")
LEGACY_AUDIT = os.environ.get("BSUNIV_LEGACY_AUDIT") or os.path.join(
    PROJ, "HW", "PCB", "BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md")
PREFLIGHT = os.environ.get("BSUNIV_PREFLIGHT") or os.path.join(
    PROJ, "HW", "PCB", "BOARD_ONEPASS_PREFLIGHT.md")
WORKPACKET = os.environ.get("BSUNIV_WORKPACKET") or os.path.join(
    PROJ, "HW", "PCB", "BOARD_ONEPASS_WORKPACKET.md")
COVERAGE = os.environ.get("BSUNIV_COVERAGE") or os.path.join(
    PROJ, "HW", "check_onepass_preflight_coverage.py")
ISSUE_LOG = os.environ.get("BSUNIV_ISSUE_LOG") or os.path.join(
    PROJ, "state", "issue_log.yaml")
PCB = os.environ.get("BSUNIV_PCB") or os.path.join(
    PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
GATECHECK = os.environ.get("BSUNIV_GATECHECK") or os.path.join(
    PROJ, "state", "gate_check.py")
# ★★2026-12-03 (ISS-446 · hw-lead) · 挂链状态由台账登记 ★★
#   ★**为什么改**: 本闸 T6 原写死「零挂链 (gate_check.py 里本闸名必须 0 次)」⇒
#   ★**main 一旦把它挂进链, 本闸自己的 T6 当场红 ⇒ 挂了闸 = 链上多一道红★**
#   ★**改法 (★照 HW/check_onepass_hw_gate_page_ledger.py 的 chain.self.hook_status 范式★)**:
#   ★**挂链状态由【挂链状态登记册】声明** ⇒ 登记「待 main 挂链」⇒ 期望命中 0 次;
#   ★**登记「已挂链」⇒ 期望命中 ≥1 次** ⇒ 挂了不红 · 被人偷删挂链 ⇒ 立刻红 ★★
HOOK_LEDGER = os.environ.get("BSUNIV_HOOK_LEDGER") or os.path.join(
    PROJ, "HW", "PCB", "BOARD_ONEPASS_GATE_HOOK_LEDGER.json")
GATE_REL = "HW/check_onepass_boardside_universe_delta.py"
HOOK_PENDING = "待 main 挂链"
HOOK_HOOKED = "已挂链"

STEPS = ["S%d" % i for i in range(1, 14)]
DELTA_SCHEMA = "board-boardside-universe-delta/v1"
LEGACY_SCHEMA = "board-veto-to-boardside-gap/v1"

# ★**§0.2 ③ 那一行在作业包里的定位 (★用固定锚点, 不靠行号·行号会漂★)** ★
WP02_3_ANCHOR = "板侧改动清单"

# ★**来源单集合的判定锚点 (★ISS-412 = 上一份「板侧项全集」审计单的签收时点★)** ★
# ★**增量窗口 = 台账里 status ∈ {verified, closed} 且 verify_date 严格晚于 ANCHOR_ISSUE 的 verify_date 的单** ★
ANCHOR_ISSUE = "ISS-412"

# ★**「带出板侧动作」的启发式标记 (★台账里没有这个字段 ⇒ §6 Q7 交 main★)** ★
# ★**判据: 签收单的【结构化字段】里出现【板侧动作载体】的名字 (网名 / 位号 / 板侧专有词)** ★
# ★**只扫结构化字段 (title / need_keys / fix_ref / source_blocker), 不扫散文 (desc / note / verify_result)** ★
# ★**理由: 散文里【提到】一个网名 ≠ 【带出】一条板侧动作 (★ISS-414 只是在复述 ISS-412 的补丁里提到 `U_PWR_SW`★)**
# ★**⇒ 结构化字段扫出来的集合 = 本闸的判红集合 ⇒ 与真相页 §2 主表逐条对得上 (★§1-3 T1 的硬要求★)** ★
BOARDSIDE_ACTION_TOKENS = [
    # ★**ISS-427 三条 (Δ1/Δ2/Δ3)** ★
    "ID_DETECT", "LIGHT_5V", "LED_G",
    # ★**ISS-430 一条 (Δ4)** ★
    "TP_CSI",
    # ★**ISS-412 五条老差集 (★T3 老账窗口用★)** ★
    "U_PWR_SW", "UQFN-4", "F.SilkS", "pin-1",
    # ★**其它可能带出板侧动作的常见载体 (★宁可多抓, 不可漏抓★)** ★
    "D_ESD_LIGHT", "R_PU_ID", "R_ID_JMP", "SARADC",
]
# ★**「这一条不构成板侧动作」的排除标记 (★同位号但讲别的事 / 纯软件 / 纯结构 / 纯预演★)** ★
NON_BOARDSIDE_EXCLUDE_TOKENS = [
    "静默跳过", "改名漂移", "判决链", "死因源去硬编码",
    # ★★2026-12-08 20:5x main 判 (★本闸 §6 Q7 明写「token 启发式 ⇒ 交 main」·★这是【假阳性】判读, 不是放宽命门★)★★
    #   ★**实测**: 台账窗口内签收单 ISS-441 (verify_date=2026-12-03) 的 title 里出现 `LED_G_D` / `SARADC_VIN5`
    #   ⇒ token 启发式判它「带出板侧动作」⇒ T1 判红「没被注册表登记」
    #   ★**但逐字读它的 title**: 那两个 token 是【被引证据行已经漂移的举例】
    #     (`FET3572C_PIN_TABLE.csv:39` 现在是 SARADC_VIN5 行; `check_sw_ref_reachability.py:178` 现在是 `"C_BULK_LIGHT_3V3",`)
    #     ⇒ ISS-441 是 **SW 侧证据行锚漂移单**, 【零板侧动作】(它自己 title 逐字写「零写板·零落表·零改既有闸判据」)
    #   ★**为什么不走"注册进 delta_actions"**: T2 要求每条注册动作必须被清单页 items / §0.2③ / MARKERS 覆盖
    #     ⇒ 给一条【本来就没有板侧动作】的单造一条 item = 伪造板侧项 ⇒ 宁可按本闸既有的排除机制判读
    #   ★**排除范围**: 只排除 struct blob 里含「证据行锚」这一精确短语的单 (★ISS-441 及其同族·不含泛词「漂移」★)
    "证据行锚",
]


def issue_struct_blob(iss):
    """★签收单的【结构化字段】合集 (★判红只用这个★)"""
    parts = [str(iss.get("title") or "")]
    nk = iss.get("need_keys") or []
    if isinstance(nk, (list, tuple)):
        parts += [str(x) for x in nk]
    for k in ("fix_ref", "source_blocker"):
        if iss.get(k):
            parts.append(str(iss.get(k)))
    return " ".join(parts)


def issue_prose_blob(iss):
    """★签收单的【散文字段】合集 (★只做 advisory 提示, 不参与判红★)"""
    parts = []
    for k in ("desc", "note", "note_addendum", "note_addendum_2", "verify_note", "verify_result"):
        v = iss.get(k)
        if v:
            parts.append(str(v))
    return " ".join(parts)


# ==============================================================================
# 基础读法
# ==============================================================================
def read_text(path):
    """★只读 (★绝不 open(path, "w")★)"""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return None


def iter_json_blocks(text):
    """★逐个 json 块解出来 (★本页有 2 个 json 块: §5-1 的 items 建议数组 + §8 的机器块★)"""
    out = []
    if not text:
        return out
    for m in re.finditer(r"```json\s*(.*?)\s*```", text, re.S):
        try:
            out.append(json.loads(m.group(1)))
        except Exception:
            out.append(None)
    return out


def parse_delta_registry(text):
    """★从真相页抽【增量注册表】(★按 schema 认, 不按位置认★)"""
    for d in iter_json_blocks(text):
        if isinstance(d, dict) and d.get("schema") == DELTA_SCHEMA:
            return d
    return None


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


def parse_wp02_3(text):
    """★实读作业包 §0.2 ③ 那一行 (★板侧改动清单·7 子项的来源★)"""
    if not text:
        return ""
    for line in text.split("\n"):
        if WP02_3_ANCHOR in line:
            return line
    return ""


def parse_coverage_constants(text):
    """★从既有覆盖度闸【源码】里取 MARKERS / SOURCES (★只读, 不 import★用 AST 取字面量★)"""
    if not text:
        return None, None
    try:
        import ast
        tree = ast.parse(text)
    except Exception:
        return None, None
    markers, sources = None, None
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        for tgt in node.targets:
            if not isinstance(tgt, ast.Name):
                continue
            if tgt.id == "MARKERS":
                try:
                    markers = ast.literal_eval(node.value)
                except Exception:
                    markers = None
            elif tgt.id == "SOURCES":
                try:
                    sources = ast.literal_eval(node.value)
                except Exception:
                    sources = None
    return markers, sources


def board_fingerprint(path):
    """★板指纹 (★md5 / size / mtime 逐字★)"""
    import hashlib
    try:
        st = os.stat(path)
    except Exception:
        return None
    h = hashlib.md5()
    try:
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
    except Exception:
        return None
    return {"md5": h.hexdigest(), "size": st.st_size, "mtime": st.st_mtime}


def load_issue_log(path):
    """★实读台账 (★不许手抄来源单清单★) ⇒ 返回 issues 列表或 None (★读不到 ⇒ fail-closed★)"""
    text = read_text(path)
    if not text:
        return None
    try:
        import yaml
        data = yaml.safe_load(text)
    except Exception:
        return None
    if not isinstance(data, dict):
        return None
    issues = data.get("issues")
    if not isinstance(issues, list):
        return None
    return issues


def issue_blob(iss):
    """★一个签收单的自由文本合集 (★供 token 判定用★)"""
    parts = []
    for k in ("title", "desc", "note", "note_addendum", "note_addendum_2",
              "fix_ref", "main_supplement", "verify_note", "verify_result"):
        v = iss.get(k)
        if v:
            parts.append(str(v))
    return " ".join(parts)


# ==============================================================================
# T1 · 来源面自洽 (★fail-closed: 读不到 ⇒ 判红★)
# ==============================================================================
def check_T1(registry, issues):
    """★从台账【实读】增量窗口内带出板侧动作的签收单 ⇒ 与注册表对拍

    ★**不许手抄来源清单**: 来源集合完全从 `state/issue_log.yaml` 现读 + token 启发式现算
    ★**fail-closed**: 台账读不到 / 解析不了 ⇒ 判红
    """
    ok, bad, good = True, [], []
    if issues is None:
        return False, ["     ❌ 台账读不到 / 解析不了 (★fail-closed: 读不到 ≠ 算过★)"], []

    by_id = {}
    for i in issues:
        iid = str(i.get("id") or "")
        if iid:
            by_id[iid] = i

    # ① 锚点单 (ISS-412) 必须存在且已签收
    anchor = by_id.get(ANCHOR_ISSUE)
    if anchor is None:
        return False, ["     ❌ 台账里没有锚点单 %s (★增量窗口算不出来 ⇒ fail-closed★)" % ANCHOR_ISSUE], []
    anchor_vd = str(anchor.get("verify_date") or "")
    if not anchor_vd:
        return False, ["     ❌ 锚点单 %s 没有 verify_date (★增量窗口算不出来 ⇒ fail-closed★)" % ANCHOR_ISSUE], []
    if str(anchor.get("status")) not in ("verified", "closed"):
        return False, ["     ❌ 锚点单 %s 的 status=%r 不是 verified/closed (★增量窗口算不出来 ⇒ fail-closed★)"
                       % (ANCHOR_ISSUE, anchor.get("status"))], []

    # ② 增量窗口 = 签收时间严格晚于锚点的单
    window = []
    for i in issues:
        if str(i.get("status")) not in ("verified", "closed"):
            continue
        vd = str(i.get("verify_date") or "")
        if vd and vd > anchor_vd:
            window.append(i)
    if not window:
        return False, ["     ❌ 增量窗口里一单都没有 (★锚点 %s 的 verify_date=%s 之后无签收·或台账被改坏★) ⇒ fail-closed"
                       % (ANCHOR_ISSUE, anchor_vd)], []

    # ③ 窗口内【带出板侧动作】的单 (★token 启发式·台账里没有这个字段⇒§6 Q7 交 main★)
    #    ★**只扫结构化字段** ⇒ 判红集合与真相页 §2 主表逐条对得上 ★
    derived = {}
    for i in window:
        blob = issue_struct_blob(i)
        if any(ex in blob for ex in NON_BOARDSIDE_EXCLUDE_TOKENS):
            continue
        hits = sorted({t for t in BOARDSIDE_ACTION_TOKENS if t in blob})
        if hits:
            derived[str(i.get("id"))] = hits

    # ③b 散文级【提及】(★advisory: 只提示, 不判红★) —— 散文里提到 ≠ 带出
    advisory = []
    for i in window:
        iid = str(i.get("id"))
        if iid in derived:
            continue
        prose = issue_prose_blob(i)
        hits = sorted({t for t in BOARDSIDE_ACTION_TOKENS if t in prose})
        if hits:
            advisory.append((iid, hits))

    # ④ 注册表声明的来源单
    reg_src = {}
    for a in registry.get("delta_actions", []):
        reg_src.setdefault(str(a.get("source_iss") or ""), []).append(str(a.get("id")))

    # ⑤ 注册表的每个来源单必须真实存在且已签收
    for sid in sorted(reg_src):
        if not sid:
            ok = False
            bad.append("注册表里有动作的 source_iss 是空的 ⇒ 判红")
            continue
        if sid not in by_id:
            ok = False
            bad.append("注册表声明的来源单 %s 【不在台账里】⇒ 手抄/过期 ⇒ 判红" % sid)
            continue
        st = str(by_id[sid].get("status"))
        if st not in ("verified", "closed"):
            ok = False
            bad.append("注册表声明的来源单 %s 的 status=%r 不是 verified/closed ⇒ 它还没签收 ⇒ 判红"
                       % (sid, st))
        else:
            good.append("     ✔ 来源单 %s 在台账里且已签收 (status=%s · verify_date=%s) ⇒ 带出 %s"
                        % (sid, st, by_id[sid].get("verify_date"), ",".join(reg_src[sid])))

    # ⑥ ★**反向**: 台账窗口里带出板侧动作的单, 必须【全部】在注册表里 ★
    for sid in sorted(derived):
        if sid not in reg_src:
            ok = False
            bad.append("★增量差集★ 台账窗口内签收单 %s 带出了板侧动作 (命中 %s) 但【没被注册表登记】⇒ 漏项 ⇒ 判红"
                       % (sid, ",".join(derived[sid])))
        else:
            good.append("     ✔ 台账窗口内 %s 带出的板侧动作已被登记 (命中 %s)" % (sid, ",".join(derived[sid])))

    lines = ["     增量窗口 (verify_date > %s 的签收单): %d 单 ⇒ 其中【结构化字段】带出板侧动作的: %d 单 ⇒ %s"
             % (anchor_vd, len(window), len(derived),
                ",".join(sorted(derived)) if derived else "无"),
             "     来源面自洽 (台账实读·不许手抄来源清单): %s" % ("✔" if ok else "❌")]
    lines += good
    if advisory:
        lines.append("     ⚠ advisory (★散文里【提及】但结构化字段未声明 ⇒ 不判红, 交 main 人工判读★): %s"
                     % "; ".join("%s=%s" % (a, ",".join(h)) for a, h in advisory))
    lines += ["     ❌ %s" % b for b in bad]
    return ok, lines


# ==============================================================================
# T2 · 增量差集判红 (★命门★)
# ==============================================================================
def _action_covered(action, items, wp02_3, markers):
    """★一个板侧动作有没有被登记进「板侧项全集」

    ★**登记通道 = ① 清单页 items (逐条 item 文本里出现全部探针 token) ② 作业包 §0.2 ③ ③ 26 个 MARKERS** ★
    ★**`covered_by_item` 非空 ⇒ 指定的清单 item 必须真的存在 (★不许登记一个不存在的 item★)** ★
    ★**`items` = 清单页 items 的【dict 列表】 (★不是 json 字符串★)** ★
    """
    toks = [str(t) for t in action.get("probe_tokens", []) if str(t).strip()]
    covered_by = str(action.get("covered_by_item") or "").strip()
    if covered_by:
        hit = [str(it.get("id")) for it in items if str(it.get("id")) == covered_by]
        if hit:
            return True, "§2 清单 item=%s" % covered_by
        return False, "登记指向的清单 item=%s 【不存在】" % covered_by
    if not toks:
        return False, "没有探针 token ⇒ 无法判定"
    for it in items:
        blob = json.dumps(it, ensure_ascii=False)
        if all(t in blob for t in toks):
            return True, "§2 清单 %s" % it.get("id")
    if all(t in wp02_3 for t in toks):
        return True, "作业包 §0.2③"
    if all(t in markers for t in toks):
        return True, "26 个 MARKERS"
    return False, "§2 清单 / §0.2③ / 26 MARKERS 三处都找不到"


def check_T2(registry, items, wp02_3, markers, sources):
    """★增量差集判红 (★本闸的命门★)★"""
    ok, bad = True, []
    gaps = []
    for action in registry.get("delta_actions", []):
        aid = str(action.get("id"))
        covered, where = _action_covered(action, items, wp02_3, markers)
        # ★**§5-1 的落法: 若该动作的 source_iss 已经在 SOURCES 里 且 清单页里有一条 item 的 source_iss 等于它 ⇒ 算已登记** ★
        if not covered:
            sid = str(action.get("source_iss") or "")
            if sid and sid in (sources or set()):
                for it in items:
                    if str(it.get("source_iss") or "") == sid:
                        covered, where = True, "§2 清单 %s (source_iss=%s ∈ SOURCES)" % (it["id"], sid)
                        break
        if not covered:
            ok = False
            gaps.append(action)
            bad.append("★增量差集★ 动作 %s (来源单 %s · 网名/位号 %s) 的板侧动作 [%s] 未进「板侧项全集」(%s) ⇒ 板那一趟会漏做"
                       % (aid, action.get("source_iss", "?"),
                          ",".join([str(x) for x in (action.get("nets") or [])][:3]) or "-",
                          action.get("boardside_action", "?")[:46], where))
    return ok, ["     增量差集: %d 条新板侧动作没进全集 (★红 = 现状有漏项★): %s"
                % (len(gaps), "✔" if not gaps else "❌")] + \
           ["     ❌ %s" % b for b in bad], gaps


# ==============================================================================
# T3 · 反向覆盖 (★防「我只查了新单, 老的漏项不管」★)
# ==============================================================================
def check_T3(legacy_actions, items, wp02_3, markers, sources):
    """★ISS-412 那 5 条老差集也必须仍然被抓到 (★不许因为本单是新闸就放过老账★)

    ★**老 5 条从 ISS-412 真相页的机器块【实读】, 不许手抄** ★
    """
    ok, bad = True, []
    gaps = []
    if not legacy_actions:
        return False, ["     ❌ ISS-412 真相页的老差集注册表读不出来 ⇒ 老账无从核对 ⇒ fail-closed 判红"], []
    for action in legacy_actions:
        aid = str(action.get("id"))
        covered, where = _action_covered(action, items, wp02_3, markers)
        if not covered:
            ok = False
            gaps.append(action)
            bad.append("★老账复核★ 动作 %s (ISS-412 差集 %s · 位号 %s) 的板侧动作 [%s] 至今未进全集 (%s) ⇒ 老账也没销"
                       % (aid, action.get("gap_id", "?"),
                          ",".join([str(x) for x in (action.get("refdes") or [])][:4]) or "-",
                          action.get("boardside_action", "?")[:40], where))
    return ok, ["     老账复核 (ISS-412 那 %d 条差集·实读自 ISS-412 真相页机器块): 仍未进全集 %d 条: %s"
                % (len(legacy_actions), len(gaps), "✔" if not gaps else "❌")] + \
           ["     ❌ %s" % b for b in bad], gaps


# ==============================================================================
# T4 · 来源单闭合 (★结构性阻塞★)
# ==============================================================================
def check_T4(items, sources):
    """★清单页每条 item 的 `source_iss` 必须落在 `SOURCES` 里 ⇒ 不在 ⇒ 判红并逐字点名

    ★**与覆盖度闸 P4 同口径, 但本闸自己判, 不依赖它** ★
    """
    ok, bad = True, []
    if sources is None:
        return False, ["     ❌ 覆盖度闸的 SOURCES 读不出来 (★fail-closed★)"]
    missing = []
    for it in items:
        s = str(it.get("source_iss") or "").strip()
        if not s:
            ok = False
            bad.append("清单 item id=%s 的 source_iss 是空的 ⇒ 判红" % it.get("id"))
            continue
        if s not in sources:
            ok = False
            missing.append((it.get("id"), s))
            bad.append("清单 item id=%s 的 source_iss=%r 不在 SOURCES 里 ⇒ 「来源不明」⇒ 判红"
                       % (it.get("id"), s))
    return ok, ["     来源单闭合 (每条 item 的 source_iss ∈ SOURCES): %s"
                % ("✔" if ok else "❌")] + \
           ["     ❌ %s" % b for b in bad]


def check_T4b_registry_sources(registry, sources):
    """★注册表声明的来源单必须已在 SOURCES 里 (★否则 §5-1 的补丁落不进清单页·§4 已实跑复现★)★"""
    ok, bad = True, []
    if sources is None:
        return False, ["     ❌ SOURCES 读不出来 ⇒ fail-closed"]
    need = sorted({str(a.get("source_iss") or "") for a in registry.get("delta_actions", [])} - {""})
    miss = [s for s in need if s not in sources]
    for s in miss:
        ok = False
        bad.append("★来源单闭合★ 新板侧动作的来源单 %s 【不在 SOURCES 里】⇒ 就算把 item 加进清单页, "
                   "覆盖度闸 P4 也会判「来源不明」⇒ 判红" % s)
    return ok, ["     注册表需要的来源单 %s 在 SOURCES 里: %s"
                % (",".join(need), "✔" if ok else "❌")] + \
           ["     ❌ %s" % b for b in bad]


# ==============================================================================
# T5 / T6 · 板指纹 + 零挂链
# ==============================================================================
def check_T5(registry, fp):
    """★板指纹自证: md5 / size / mtime 逐字不变 ★"""
    ok, bad = True, []
    base = (registry.get("baselines") or {}) if registry else {}
    if fp is None:
        return False, ["     ❌ 板文件读不到 (★fail-closed★)"]
    exp_md5 = str(base.get("board_md5") or "")
    exp_size = base.get("board_size")
    if exp_md5 and fp["md5"] != exp_md5:
        ok = False
        bad.append("板 md5 = %s, 基线 = %s ⇒ 板被写过了 ⇒ 判红" % (fp["md5"], exp_md5))
    if isinstance(exp_size, int) and fp["size"] != exp_size:
        ok = False
        bad.append("板 size = %s, 基线 = %s ⇒ 板被写过了 ⇒ 判红" % (fp["size"], exp_size))
    return ok, ["     板指纹: md5=%s size=%s (★与基线一致 = 本单零写板★): %s"
                % (fp["md5"], fp["size"], "✔" if ok else "❌")] + \
           ["     ❌ %s" % b for b in bad]


def read_hook_status(ledger_path, gate_rel):
    """★挂链状态由台账登记 ⇒ (status, note) ★★status=None ⇒ 未登记/读不到 ⇒ fail-closed★★"""
    txt = read_text(ledger_path)
    if txt is None:
        return None, ("★挂链状态登记册读不到: %s ⇒ fail-closed"
                      % os.path.basename(ledger_path))
    try:
        led = json.loads(txt)
    except Exception as e:  # noqa: BLE001
        return None, "★挂链状态登记册解析失败: %s ⇒ fail-closed" % e
    reg = led.get("hook_status_registry") or {}
    ent = reg.get(gate_rel)
    if not isinstance(ent, dict) or not str(ent.get("hook_status") or "").strip():
        return None, ("★本闸未在登记册 hook_status_registry 里登记 ⇒ 无法自证挂链状态 ⇒ fail-closed")
    return str(ent.get("hook_status")).strip(), "登记册 hook_status=%s" % ent.get("hook_status")


def check_T6():
    """★挂链状态一致性自证 (★照 chain.self.hook_status 范式·2026-12-03 ISS-446 改★)

    登记册写「待 main 挂链」⇒ `state/gate_check.py` 里本闸名必须出现 0 次
    登记册写「已挂链」  ⇒ `state/gate_check.py` 里本闸名必须出现 ≥1 次
    本闸没登记          ⇒ fail-closed 判红 (★不许「查不到就算没挂」★)
    """
    txt = read_text(GATECHECK)
    if txt is None:
        return False, ["     ❌ state/gate_check.py 读不到 ⇒ fail-closed"]
    n = txt.count(GATE_NAME)
    status, note = read_hook_status(HOOK_LEDGER, GATE_REL)
    if status is None:
        return False, ["     ❌ %s" % note]
    if status == HOOK_PENDING:
        ok = (n == 0)
        msg = ("零挂链: 登记册状态=「待 main 挂链」⇒ 期望 gate_check.py 命中 0 次 "
               "★实 %d 次★%s" % (n, " ✔" if ok else " ❌"))
    elif status == HOOK_HOOKED:
        ok = (n >= 1)
        msg = ("已挂链: 登记册状态=「已挂链」⇒ 期望 gate_check.py 命中 ≥1 次 "
               "★实 %d 次★%s" % (n, " ✔" if ok else " ❌"))
    else:
        return False, ["     ❌ 登记册 hook_status=%r 非法 (★合法值只有「待 main 挂链」/「已挂链」★)"
                        % status]
    return ok, ["     挂链状态自证: %s · %s" % (note, msg)]


# ==============================================================================
# 判据命令可跑性 (★注册表里的 criterion_cmd 引用的脚本必须真实存在★)
# ==============================================================================
def check_T7_scripts(registry, legacy_actions):
    ok, bad = True, []
    for action in list(registry.get("delta_actions", [])) + list(legacy_actions or []):
        aid = str(action.get("id"))
        scripts = [str(s) for s in action.get("criterion_scripts", []) if str(s).strip()]
        if not scripts:
            ok = False
            bad.append("动作 %s 的判据命令没有列出判据脚本" % aid)
        for s in scripts:
            p = s if os.path.isabs(s) else os.path.join(PROJ, s)
            if not os.path.exists(p):
                ok = False
                bad.append("动作 %s 的判据脚本在盘上不存在: %s" % (aid, s))
    return ok, ["     判据脚本在盘上存在: %s" % ("✔" if ok else "❌")] + \
           ["     ❌ %s" % b for b in bad]


# ==============================================================================
# 汇总
# ==============================================================================
def run_main():
    print("=" * 78)
    print("  ISS-431 · 板侧项全集【增量差集】闸 (★红 = 现状有漏项·不是闸坏了★)")
    print("=" * 78)

    delta_txt = read_text(DELTA_PAGE)
    registry = parse_delta_registry(delta_txt) if delta_txt else None
    legacy_txt = read_text(LEGACY_AUDIT)
    legacy_reg = None
    for d in iter_json_blocks(legacy_txt):
        if isinstance(d, dict) and d.get("schema") == LEGACY_SCHEMA:
            legacy_reg = d
    legacy_actions = (legacy_reg or {}).get("actions") or []

    pre_txt = read_text(PREFLIGHT)
    items = parse_preflight_items(pre_txt) or []

    wp_txt = read_text(WORKPACKET)
    wp02_3 = parse_wp02_3(wp_txt)

    cov_txt = read_text(COVERAGE)
    markers, sources = parse_coverage_constants(cov_txt)
    markers_blob = " ".join(markers) if markers else ""
    if markers is None:
        markers_blob = ""

    issues = load_issue_log(ISSUE_LOG)
    fp = board_fingerprint(PCB)

    if registry is None:
        print("\n【T0 真相页注册表】 ❌ 不通过")
        print("     ❌ 真相页 %s 读不出来, 或机器块 schema 不对 (%s) ⇒ fail-closed 判红"
              % (DELTA_PAGE, DELTA_SCHEMA))
        print("-" * 78)
        print("❌ 不通过 —— 判据源不可信 ⇒ 闸无信息")
        return 1

    results = []

    print("\n【T1 来源面自洽 (★台账实读·不许手抄来源清单·fail-closed★)】")
    ok1, lines1 = check_T1(registry, issues)
    for l in lines1:
        print(l)
    results.append(("T1", ok1))

    print("\n【T2 增量差集判红 (★命门★)】")
    ok2, lines2, gaps2 = check_T2(registry, items, wp02_3, markers_blob, sources or set())
    for l in lines2:
        print(l)
    results.append(("T2", ok2))

    print("\n【T3 反向覆盖 (★ISS-412 老 5 条一并纳入·不许放过老账★)】")
    ok3, lines3, gaps3 = check_T3(legacy_actions, items, wp02_3, markers_blob, sources or set())
    for l in lines3:
        print(l)
    results.append(("T3", ok3))

    print("\n【T4 来源单闭合 (★结构性阻塞·本闸自己判·不依赖覆盖度闸★)】")
    ok4, lines4 = check_T4(items, sources)
    for l in lines4:
        print(l)
    ok4b, lines4b = check_T4b_registry_sources(registry, sources)
    for l in lines4b:
        print(l)
    results.append(("T4", ok4 and ok4b))

    print("\n【T5 板指纹自证 (★零写板★)】")
    ok5, lines5 = check_T5(registry, fp)
    for l in lines5:
        print(l)
    results.append(("T5", ok5))

    print("\n【T6 挂链状态一致性自证 (★状态由台账登记·照 chain.self.hook_status 范式★)】")
    ok6, lines6 = check_T6()
    for l in lines6:
        print(l)
    results.append(("T6", ok6))

    print("\n【T7 判据脚本在盘上存在】")
    ok7, lines7 = check_T7_scripts(registry, legacy_actions)
    for l in lines7:
        print(l)
    results.append(("T7", ok7))

    all_ok = all(ok for _, ok in results)
    print("-" * 78)
    print("  判据汇总: %s" % " | ".join("%s=%s" % (cid, "✔" if ok else "❌") for cid, ok in results))
    if all_ok:
        print("✅ 通过 —— ★★板侧项全集已含全部新签收单带来的板侧动作 + ISS-412 老 5 条老账已销★★")
        return 0
    print("❌ 不通过 —— ★★「板侧项全集」漏了 %d 条新板侧动作 + %d 条老账 ⇒ "
          "板那一趟照 §2+§0.2③ 做会漏做 ⇒ 板 md5 变第二次★★"
          % (len(gaps2), len(gaps3)))
    print("   ⇒ 补丁建议见真相页 %s §5 (P1~P6) · ★由 main 拍, 本闸零挂链★"
          % os.path.basename(DELTA_PAGE))
    return 1


# ==============================================================================
# --selftest (★反向用例: 每条都必须真能把它打红/打绿★)
# ==============================================================================
def _mk_fixtures(tmpd):
    """★把本闸要读的东西铺进沙盒 (★真盘只读★)"""
    os.makedirs(tmpd, exist_ok=True)
    shutil.copy2(DELTA_PAGE, os.path.join(tmpd, "delta.md"))
    shutil.copy2(LEGACY_AUDIT, os.path.join(tmpd, "legacy.md"))
    shutil.copy2(PREFLIGHT, os.path.join(tmpd, "preflight.md"))
    shutil.copy2(WORKPACKET, os.path.join(tmpd, "workpacket.md"))
    shutil.copy2(COVERAGE, os.path.join(tmpd, "coverage.py"))
    shutil.copy2(ISSUE_LOG, os.path.join(tmpd, "issue_log.yaml"))
    shutil.copy2(PCB, os.path.join(tmpd, "board.kicad_pcb"))
    shutil.copy2(GATECHECK, os.path.join(tmpd, "gate_check.py"))
    shutil.copy2(HOOK_LEDGER, os.path.join(tmpd, "hook_ledger.json"))
    return tmpd


def _apply_env(paths):
    env = dict(os.environ)
    env["BSUNIV_DELTA_PAGE"] = paths["delta"]
    env["BSUNIV_LEGACY_AUDIT"] = paths["legacy"]
    env["BSUNIV_PREFLIGHT"] = paths["preflight"]
    env["BSUNIV_WORKPACKET"] = paths["workpacket"]
    env["BSUNIV_COVERAGE"] = paths["coverage"]
    env["BSUNIV_ISSUE_LOG"] = paths["issue_log"]
    env["BSUNIV_PCB"] = paths["pcb"]
    env["BSUNIV_GATECHECK"] = paths["gate_check"]
    env["BSUNIV_HOOK_LEDGER"] = paths["hook_ledger"]
    return env


def _write_variant_preflight(src, dst, mutate):
    """★把清单页的 JSON 块换掉, 写一份副本 (★用来做反向用例★)"""
    txt = read_text(src)
    m = re.search(r"```json\s*(\{.*?\})\s*```", txt, re.S)
    data = json.loads(m.group(1))
    mutate(data)
    new_block = "```json\n%s\n```" % json.dumps(data, ensure_ascii=False, indent=2)
    out = txt[:m.start()] + new_block + txt[m.end():]
    with open(dst, "w", encoding="utf-8") as f:
        f.write(out)
    return dst


def _write_variant_coverage(src, dst, mutate):
    txt = read_text(src)
    new = mutate(txt)
    with open(dst, "w", encoding="utf-8") as f:
        f.write(new)
    return dst


def _write_variant_text(src, dst, mutate):
    txt = read_text(src)
    new = mutate(txt)
    with open(dst, "w", encoding="utf-8") as f:
        f.write(new)
    return dst


def _probe(tmpd, over):
    """★在沙盒里跑一遍本闸, 返回 (rc, stdout) ★"""
    env = _apply_env(over)
    r = subprocess.run([sys.executable, os.path.abspath(__file__)],
                       cwd=PROJ, capture_output=True, text=True, env=env)
    return r.returncode, r.stdout + r.stderr


def run_selftest():
    tmpd = tempfile.mkdtemp(prefix="iss431_selftest_", dir=os.path.join(PROJ, "tmp"))
    cases = []
    try:
        base_paths = {
            "delta": os.path.join(tmpd, "delta.md"),
            "legacy": os.path.join(tmpd, "legacy.md"),
            "preflight": os.path.join(tmpd, "preflight.md"),
            "workpacket": os.path.join(tmpd, "workpacket.md"),
            "coverage": os.path.join(tmpd, "coverage.py"),
            "issue_log": os.path.join(tmpd, "issue_log.yaml"),
            "pcb": os.path.join(tmpd, "board.kicad_pcb"),
            "gate_check": os.path.join(tmpd, "gate_check.py"),
            "hook_ledger": os.path.join(tmpd, "hook_ledger.json"),
        }
        _mk_fixtures(tmpd)
        # ★真盘只读 ⇒ 副本先拷进沙盒, 再改名成 base_paths 的名字 ★
        for key, fn in (("delta", "delta.md"), ("legacy", "legacy.md"),
                        ("preflight", "preflight.md"), ("workpacket", "workpacket.md"),
                        ("coverage", "coverage.py"), ("issue_log", "issue_log.yaml"),
                        ("pcb", "board.kicad_pcb"), ("gate_check", "gate_check.py"),
                        ("hook_ledger", "hook_ledger.json")):
            os.replace(os.path.join(tmpd, fn), base_paths[key])

        # ────────────────────────────────────────────────────────────────────
        # 0 · 正向: ★★ISS-437 · 2026-11-30 (hw-lead)★ 现状已从【33 条 · 差集真存在】变成【42 条 · 差集已消】
        #   ⇒ ★老写法「正向0 = 裸跑现状 ⇒ rc=1」是【把【现状】写死进用例】⇒ 收口后必然过期★
        #   ⇒ ★改成【跟着真值走】+ ★另配【反向】用例 (★下面 ①b / ③b / ⑧b 三条就是反向★)★
        #   ⇒ ★**本闸的判据 T1~T7 一个字未改** ★
        rc0, out0 = _probe(tmpd, base_paths)
        t2_gap0 = [l for l in out0.split("\n") if "增量差集:" in l]
        cases.append(("★正向0· 裸跑现状 ⇒ rc=0 (★ISS-437 收口后: 清单页 33 -> 42 条 ⇒ 差集已消★)",
                      rc0 == 0 and any("0 条新板侧动作没进全集" in l for l in t2_gap0),
                      "rc=%d · %s" % (rc0, (t2_gap0[0].strip() if t2_gap0 else "★没抓到增量差集行★"))))
        t2_red = "增量差集" in out0 and "未进「板侧项全集」" in out0
        cases.append(("★正向0b· 现状的 T2 【不再】判红 (★差集 0 条 · 收口后的真值★)",
                      (not t2_red), ""))

        # ────────────────────────────────────────────────────────────────────
        # ① 反向用例: 故意把某条板侧动作从清单页 items 删掉 ⇒ T2 必须红
        #    (★做法: 往 items 里加一条【带着探针 token 的 item】, 让 T2 变绿 ⇒
        #     然后再把它删掉 ⇒ T2 必须重新变红 ⇒ 证明 T2 真在读 items★)
        def mut_add_item(data):
            data["items"].append({
                "id": "B34_ID_DETECT_ENC",
                "source_iss": "ISS-427",
                "title": "ID_DETECT_0 编码网络重做 R_PU_ID0",
                "current_state": "[实测] 沙盒",
                "action": "沙盒",
                "criterion": "python3 HW/check_step1_parts_spec.py",
                "step": "S6",
                "blocked_by": "-",
                "evidence": "[实测]",
            })
        p_add = _write_variant_preflight(base_paths["preflight"],
                                         os.path.join(tmpd, "pf_add.md"), mut_add_item)
        rc_add, out_add = _probe(tmpd, dict(base_paths, preflight=p_add))
        d1_line = [l for l in out_add.split("\n") if "D1_ID_DETECT_ENC" in l and "增量差集" in l]
        cases.append(("★反向①· 加一条含探针 token 的 item ⇒ T2 对 Δ1 转绿 (★证明 T2 真在读 items★)",
                      (not d1_line), (d1_line[0].strip() if d1_line else "Δ1 已转绿 (无判红行)")))

        # ①b · 再删掉它 ⇒ T2 必须重新红
        #   ★★ISS-437: 老写法只删【一条 id】⇒ 但本闸的 T2 有【三条登记通道】★
        #     ① items 的 token 通道 ② 作业包 §0.2③ 的 token 通道 ③ MARKERS 通道
        #     ④ 还有一条【来源单回退通道】(★`source_iss` ∈ SOURCES 且清单里有【任一】同 source_iss 的 item★)
        #     ⇒ ★收口后 9 条落盘 ⇒ 四条通道全通 ⇒ 只删一条抓不住 ⇒ 假失败★
        #     ⇒ ★改成【四条通道同时打断】: 删掉全部 source_iss=ISS-427 的条目 + 拆掉作业包 ⑧ 那一项
        #       + 拆掉 MARKERS 里的 ID_DETECT_0 / R_PU_ID0 ⇒ ⇒ T2 必须红 (★这才是「真在读」的证明★) ★
        def mut_del_item(data):
            data["items"] = [i for i in data["items"] if i.get("source_iss") != "ISS-427"]
        p_del = _write_variant_preflight(p_add, os.path.join(tmpd, "pf_del.md"), mut_del_item)

        def mut_wp_drop_8(text):
            out = []
            for l in text.split("\n"):
                if "板侧改动清单" in l and "①" in l:
                    i, j = l.find("★**⑧"), l.find("★**⑨")
                    if i >= 0 and j > i:
                        l = l[:i] + l[j:]
                out.append(l)
            return "\n".join(out)
        p_del_wp = _write_variant_text(base_paths["workpacket"],
                                       os.path.join(tmpd, "wp_del.md"), mut_wp_drop_8)

        def mut_cov_drop_markers(text):
            for mk in ("ID_DETECT_0", "R_PU_ID0"):
                text = text.replace('"%s", ' % mk, '', 1)
            return text
        p_del_cov = _write_variant_coverage(base_paths["coverage"],
                                             os.path.join(tmpd, "cov_del.py"), mut_cov_drop_markers)
        rc_del, out_del = _probe(tmpd, dict(base_paths, preflight=p_del,
                                            workpacket=p_del_wp, coverage=p_del_cov))
        d1_back = [l for l in out_del.split("\n") if "D1_ID_DETECT_ENC" in l and "增量差集" in l]
        cases.append(("★反向①b· ★ISS-437★ 把 D1 的【四条登记通道】同时打断 (删全部 ISS-427 条目 + 拆作业包 ⑧ "
                      "+ 拆 MARKERS 的 ID_DETECT_0/R_PU_ID0) ⇒ T2 必须重新判红 (★Δ1 漏项被抓到★)",
                      bool(d1_back), (d1_back[0].strip() if d1_back else "❌ 没抓到")))

        # ────────────────────────────────────────────────────────────────────
        # ② 反向用例: 故意加一条 source_iss 不在 SOURCES 的 item ⇒ T4 必须红
        def mut_bad_source(data):
            data["items"].append({
                "id": "B99_BAD_SOURCE",
                "source_iss": "ISS-999",
                "title": "沙盒: 来源不明的 item",
                "current_state": "[实测] 沙盒",
                "action": "沙盒",
                "criterion": "python3 HW/check_step1_parts_spec.py",
                "step": "S6",
                "blocked_by": "-",
                "evidence": "[实测]",
            })
        p_bad = _write_variant_preflight(base_paths["preflight"],
                                         os.path.join(tmpd, "pf_bad.md"), mut_bad_source)
        rc_bad, out_bad = _probe(tmpd, dict(base_paths, preflight=p_bad))
        bad_line = [l for l in out_bad.split("\n") if "ISS-999" in l]
        cases.append(("★反向②· 加一条 source_iss=ISS-999 (不在 SOURCES) 的 item ⇒ T4 必须红且逐字点名",
                      bool(bad_line), (bad_line[0].strip() if bad_line else "❌ 没抓到")))

        # ────────────────────────────────────────────────────────────────────
        # ③ 反向用例: 把 ISS-412 老 5 条里的某条【补进】全集 ⇒ T3 必须转绿
        #    (★做法: 给 GAP-1 那条 (探针 token = F.SilkS / 极性 / pin-1 丝印 / J_SOM_P1)
        #     加一条【带着全部 4 个 token】的 item ⇒ T3 对 A-SILK-SOM-PIN1 必须不再判红★)
        def mut_legacy_add(data):
            data["items"].append({
                "id": "B98_LEGACY_GAP1",
                "source_iss": "ISS-354",
                "title": "F.SilkS 极性 pin-1 丝印 J_SOM_P1 四座加丝印",
                "current_state": "[实测] 沙盒",
                "action": "沙盒",
                "criterion": "python3 HW/check_step1_parts_spec.py",
                "step": "S7",
                "blocked_by": "-",
                "evidence": "[实测]",
            })
        p_leg = _write_variant_preflight(base_paths["preflight"],
                                         os.path.join(tmpd, "pf_leg.md"), mut_legacy_add)
        rc_leg, out_leg = _probe(tmpd, dict(base_paths, preflight=p_leg))
        leg_before = [l for l in out_leg.split("\n") if "A-SILK-SOM-PIN1" in l and "老账复核" in l]
        cases.append(("★反向③· 把 ISS-412 老 5 条里的 GAP-1 补进全集 ⇒ T3 对它必须转绿 (★证明 T3 认得老账★)",
                      (not leg_before),
                      (leg_before[0].strip() if leg_before else "GAP-1 已转绿 (无判红行)")))

        # ③b · ★★ISS-437: 老写法断言「补进 1 条后其余老账仍红」⇒ 收口后老账 5 条已全销 ⇒ 必然过期★
        #   ⇒ ★改成【把老账 5 条的载体 (B38~B42) 从清单页删掉 ⇒ T3 必须重新变红】★
        #     (★这才是「不许放过老账」的正解: 【销了账就把载体删掉】⇒ 闸必须当场报回来★) ★
        def mut_legacy_drop(data):
            data["items"] = [i for i in data["items"] if str(i.get("id", "")) not in
                             ("B38_SOM_PIN1_SILK", "B39_LOADSW_UQFN4_LAND", "B40_FP_5REF_SWAP",
                              "B41_FP_TPS7A20_FAMILY", "B42_Q1Q2_PADNET")]
        p_leg_drop = _write_variant_preflight(p_leg, os.path.join(tmpd, "pf_leg_drop.md"),
                                              mut_legacy_drop)
        rc_leg_drop, out_leg_drop = _probe(tmpd, dict(base_paths, preflight=p_leg_drop))
        t3_still = [l for l in out_leg_drop.split("\n") if "老账复核" in l and "❌" in l]
        cases.append(("★反向③b· ★ISS-437★ 把老账 5 条 (B38~B42) 从清单页删掉 ⇒ T3 必须重新判红 "
                      "(★收口后老账已销·这条改成【反向】才抓得住「不许放过老账」★)",
                      bool(t3_still), (t3_still[0].strip() if t3_still else "❌ 没抓到")))

        # ────────────────────────────────────────────────────────────────────
        # ④ 反向用例: 故意改板 md5 ⇒ T5 必须红
        with open(base_paths["pcb"], "ab") as f:
            f.write(b"\n")
        rc_m5, out_m5 = _probe(tmpd, base_paths)
        m5_line = [l for l in out_m5.split("\n") if "板被写过了" in l]
        cases.append(("★反向④· 故意在板副本尾部追加 1 字节 ⇒ T5 必须红且逐字点名",
                      bool(m5_line), (m5_line[0].strip() if m5_line else "❌ 没抓到")))
        # 恢复
        shutil.copy2(PCB, base_paths["pcb"])

        # ────────────────────────────────────────────────────────────────────
        # ⑤ 反向用例: 故意把本闸名挂进 gate_check.py 副本 ⇒ 「零挂链」的前提被打破 ⇒ T6 必须红
        #   ★★2026-12-04 02:3x main 修【夹具】(★前提变了·★不是判据漏·★)★★
        #   ★原用例沿用真登记册跑 ⇒ ★真登记册已从「待 main 挂链」变成「已挂链」(2026-12-03 挂链范式 + main 真挂了★)
        #     ⇒ 「零挂链」那一行根本不会出现 (★T6 只在 status=待挂链 时才打那一行★) ⇒ 期望抓不到 ⇒ 用例静默失效
        #   ⇒ 现在: 登记册副本写「待 main 挂链」+ gate_check 副本里加上本闸名 ⇒ 「命中 0 次」的期望不成立 ⇒ 必须红
        def mut_hook(text):
            return text + "\n# %s\n" % GATE_NAME
        p_hook = _write_variant_text(base_paths["gate_check"],
                                     os.path.join(tmpd, "gc_hook.py"), mut_hook)
        def mut_status_pending(text):
            d = json.loads(text)
            d.setdefault("hook_status_registry", {})[GATE_REL] = {"hook_status": HOOK_PENDING}
            return json.dumps(d, ensure_ascii=False, indent=1)
        p_hl_pending = _write_variant_text(base_paths["hook_ledger"],
                                            os.path.join(tmpd, "hl_pending.json"),
                                            mut_status_pending)
        rc_h6, out_h6 = _probe(tmpd, dict(base_paths, gate_check=p_hook,
                                          hook_ledger=p_hl_pending))
        h6_line = [l for l in out_h6.split("\n") if "零挂链" in l and "❌" in l]
        cases.append(("★反向⑤· 把本闸名挂进 gate_check 副本 + 登记册写「待 main 挂链」⇒ 「零挂链」不成立 ⇒ T6 必须红",
                      bool(h6_line), (h6_line[0].strip() if h6_line else "❌ 没抓到")))

        # ────────────────────────────────────────────────────────────────────
        # ⑤b 反向用例: 登记册写「已挂链」但链上找不到本闸 ⇒ T6 必须红 (★挂了又被人偷删⇒当场红★)
        #   ★★2026-12-04 02:3x main 修【夹具】(★前提变了·★不是判据漏·★)★★
        #   ★原用例只改登记册不动链上副本 ⇒ ★而链上现在【真的有】本闸 (main 已挂·真 gate_check.py 命中 2 次★)
        #     ⇒ n ≥ 1 ⇒ 「已挂链 ⇒ 期望命中 ≥1 次」成立 ⇒ T6 绿 ⇒ 用例抓不到 ⇒ 静默失效
        #   ⇒ 现在: 登记册副本写「已挂链」+ gate_check 副本里把本闸名【删干净】⇒ n = 0 ⇒ 期望不成立 ⇒ 必须红
        def mut_unhook(text):
            return text.replace(GATE_REL, "HW/__removed_universe_delta__.py") \
                       .replace(GATE_NAME, "__removed_universe_delta__")
        p_unhook = _write_variant_text(base_paths["gate_check"],
                                       os.path.join(tmpd, "gc_unhook.py"), mut_unhook)
        def mut_status_hookled(text):
            d = json.loads(text)
            d.setdefault("hook_status_registry", {})[GATE_REL] = {"hook_status": HOOK_HOOKED}
            return json.dumps(d, ensure_ascii=False, indent=1)
        p_hl_hookled = _write_variant_text(base_paths["hook_ledger"],
                                           os.path.join(tmpd, "hl_hookled.json"),
                                           mut_status_hookled)
        rc_h6b, out_h6b = _probe(tmpd, dict(base_paths, gate_check=p_unhook,
                                            hook_ledger=p_hl_hookled))
        h6b_line = [l for l in out_h6b.split("\n") if "已挂链" in l and "❌" in l]
        cases.append(("★反向⑤b· 登记册写「已挂链」+ gate_check 副本里删掉本闸名 ⇒ 链上找不到 ⇒ T6 必须红",
                      bool(h6b_line), (h6b_line[0].strip() if h6b_line else "❌ 没抓到")))

        # ────────────────────────────────────────────────────────────────────
        # ⑤c 正向用例: 登记册写「已挂链」+ 链上确实有本闸 ⇒ T6 必须绿 (★挂了不红★)
        rc_h6c, out_h6c = _probe(tmpd, dict(base_paths, gate_check=p_hook,
                                            hook_ledger=p_hl_hookled))
        h6c_line = [l for l in out_h6c.split("\n") if "已挂链" in l and "❌" not in l]
        cases.append(("★正向⑤c· 登记册写「已挂链」+ 链上确实有本闸 ⇒ T6 必须绿 (★main 挂了就不红★)",
                      bool(h6c_line), (h6c_line[0].strip() if h6c_line else "❌ 没抓到")))

        # ────────────────────────────────────────────────────────────────────
        # ⑤d 反向用例: 本闸没在登记册登记 ⇒ T6 必须 fail-closed 判红
        def mut_status_gone(text):
            d = json.loads(text)
            d.setdefault("hook_status_registry", {}).pop(GATE_REL, None)
            return json.dumps(d, ensure_ascii=False, indent=1)
        p_hl_gone = _write_variant_text(base_paths["hook_ledger"],
                                        os.path.join(tmpd, "hl_gone.json"),
                                        mut_status_gone)
        rc_h6d, out_h6d = _probe(tmpd, dict(base_paths, hook_ledger=p_hl_gone))
        h6d_line = [l for l in out_h6d.split("\n") if "未在登记册" in l and "❌" in l]
        cases.append(("★反向⑤d· 本闸没在登记册登记 ⇒ T6 必须 fail-closed 判红",
                      bool(h6d_line), (h6d_line[0].strip() if h6d_line else "❌ 没抓到")))

        # ────────────────────────────────────────────────────────────────────
        # ⑥ 反向用例: 台账读不到 ⇒ T1 必须 fail-closed 判红
        p_badlog = os.path.join(tmpd, "issue_log_broken.yaml")
        with open(p_badlog, "w", encoding="utf-8") as f:
            f.write("issues: [ this is not: valid: yaml\n")
        rc_l1, out_l1 = _probe(tmpd, dict(base_paths, issue_log=p_badlog))
        l1_line = [l for l in out_l1.split("\n") if "fail-closed" in l and "台账" in l]
        cases.append(("★反向⑥· 台账副本写坏 ⇒ T1 必须 fail-closed 判红 (★读不到 ≠ 算过★)",
                      bool(l1_line), (l1_line[0].strip() if l1_line else "❌ 没抓到")))

        # ────────────────────────────────────────────────────────────────────
        # ⑦ 反向用例: 真相页机器块写坏 ⇒ T0 必须 fail-closed 判红
        p_baddelta = _write_variant_text(base_paths["delta"], os.path.join(tmpd, "delta_bad.md"),
                                         lambda t: t.replace('"schema": "board-boardside-universe-delta/v1"',
                                                             '"schema": "wrong/v1"'))
        rc_d0, out_d0 = _probe(tmpd, dict(base_paths, delta=p_baddelta))
        d0_line = [l for l in out_d0.split("\n") if "T0" in l or "schema 不对" in l]
        cases.append(("★反向⑦· 真相页机器块 schema 写坏 ⇒ T0 必须 fail-closed 判红",
                      any("fail-closed" in l for l in d0_line),
                      (d0_line[-1].strip() if d0_line else "❌ 没抓到")))

        # ────────────────────────────────────────────────────────────────────
        # ⑧ 正向: 全绿怎么做得到? ⇒ 把 Δ1~Δ4 全部补进 items + SOURCES ⇒ T2 绿
        def mut_all_delta(data):
            data["items"].append({
                "id": "B34_ID_DETECT_ENC",
                "source_iss": "ISS-427",
                "title": "ID_DETECT_0 编码网络重做 R_PU_ID0",
                "current_state": "[实测] 沙盒",
                "action": "沙盒",
                "criterion": "python3 HW/check_step1_parts_spec.py",
                "step": "S6", "blocked_by": "-", "evidence": "[实测]",
            })
            data["items"].append({
                "id": "B35_LIGHT_5V_SOURCE",
                "source_iss": "ISS-427",
                "title": "LIGHT_5V D_ESD_LIGHT 相机 VCC5V 板面补 5V 源",
                "current_state": "[实测] 沙盒",
                "action": "沙盒",
                "criterion": "python3 HW/check_step1_parts_spec.py",
                "step": "S6", "blocked_by": "-", "evidence": "[实测]",
            })
            data["items"].append({
                "id": "B36_LED_G_ESCAPE",
                "source_iss": "ISS-427",
                "title": "LED_G_D J_SOM_P4 0.40mm 针距逃逸策略",
                "current_state": "[实测] 沙盒",
                "action": "沙盒",
                "criterion": "python3 HW/check_step1_parts_spec.py",
                "step": "S6", "blocked_by": "-", "evidence": "[实测]",
            })
            data["items"].append({
                "id": "B37_TP_CSI_RELOC",
                "source_iss": "ISS-430",
                "title": "TP_CSI_D0_N SOM_AREA 承载区挪位",
                "current_state": "[实测] 沙盒",
                "action": "沙盒",
                "criterion": "python3 HW/check_step1_parts_spec.py",
                "step": "S6", "blocked_by": "-", "evidence": "[实测]",
            })
        p_all = _write_variant_preflight(base_paths["preflight"],
                                         os.path.join(tmpd, "pf_all.md"), mut_all_delta)
        # SOURCES 加 ISS-427 / ISS-430 (★沙盒副本★)
        def mut_sources(text):
            return text.replace('"ISS-290"}', '"ISS-290", "ISS-427", "ISS-430"}')
        p_all_cov = _write_variant_coverage(base_paths["coverage"],
                                            os.path.join(tmpd, "cov_all.py"), mut_sources)
        rc_all, out_all = _probe(tmpd, dict(base_paths, preflight=p_all, coverage=p_all_cov))
        all_red = [l for l in out_all.split("\n") if "增量差集" in l and "未进「板侧项全集」" in l]
        cases.append(("★正向⑧· 把 Δ1~Δ4 全部补进 items + SOURCES ⇒ T2 对 4 条新动作全部转绿 (★证明 T2 不是恒红★)",
                      (not all_red), (all_red[0].strip() if all_red else "4 条新动作已全部转绿 (无判红行)")))

        # ⑧b · ★★ISS-437: 同 ③b · 改成【删掉老账 5 条 ⇒ T3 必须重新变红】★★
        p_all_drop = _write_variant_preflight(p_all, os.path.join(tmpd, "pf_all_drop.md"),
                                              mut_legacy_drop)
        rc_all_drop, out_all_drop = _probe(tmpd, dict(base_paths, preflight=p_all_drop))
        t3_red_still = [l for l in out_all_drop.split("\n") if "老账复核" in l and "❌" in l]
        cases.append(("★正向⑧b· ★ISS-437★ 补完 Δ1~Δ4 后再删掉老账 5 条 ⇒ T3 对老账重新判红 "
                      "(★增量补齐 ≠ 老账自动销·删掉载体必须报回来★)",
                      bool(t3_red_still), (t3_red_still[0].strip() if t3_red_still else "❌ 没抓到")))

        # ────────────────────────────────────────────────────────────────────
        # ⑨ 反向: SOURCES 加成员后, 注册表需要的来源单必须转绿 (★T4b★)
        t4b_line = [l for l in out_all.split("\n") if "注册表需要的来源单" in l]
        cases.append(("★反向⑨· SOURCES 加了 ISS-427/ISS-430 后, T4b 必须转绿 (★证明 §4 的阻塞能被解开★)",
                      any("✔" in l for l in t4b_line), (t4b_line[0].strip() if t4b_line else "❌ 没抓到")))

        # ────────────────────────────────────────────────────────────────────
        # ⑩ 真盘不变式: 收工前真盘板 md5 必须仍是基线
        fp_now = board_fingerprint(PCB)
        reg = parse_delta_registry(read_text(DELTA_PAGE))
        base_md5 = str((reg.get("baselines") or {}).get("board_md5") or "")
        cases.append(("★不变式⑩· 真盘板 md5 仍 = %s (★本单零写板★)"
                      % (fp_now["md5"] if fp_now else "?"),
                      (fp_now is not None and fp_now["md5"] == base_md5), ""))

    finally:
        shutil.rmtree(tmpd, ignore_errors=True)

    print("=" * 78)
    print("  ISS-431 · 反向用例 (★每条都自证「真的改到了目标」 ★)")
    print("=" * 78)
    bad = 0
    for item in cases:
        name, caught = item[0], item[1]
        proof = item[2] if len(item) > 2 else None
        mark = "✔" if caught else "✘"
        if not caught:
            bad += 1
        print("  %s  %s" % (mark, name))
        if proof:
            print("       %s" % proof)
    print("-" * 78)
    print("  反向用例 %d/%d 通过" % (len(cases) - bad, len(cases)))
    if bad:
        print("  ❌ 有反向用例没抓到 ⇒ 闸不是判据 (或用例本身写错了)")
        return 1
    print("=" * 78)
    print("ALL TESTS PASS")
    return 0


def main() -> int:
    if "--selftest" in sys.argv:
        return run_selftest()
    return run_main()


if __name__ == "__main__":
    sys.exit(main())
