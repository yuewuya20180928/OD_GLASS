#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scan_evidence_anchor_drift.py —— ISS-441 真相页【证据行锚】漂移扫描器 (★新件·零挂链·只读★)

═══════════════════════════════════════════════════════════════════════════════
★**本件是谁**: SW 侧 · sw-lead · ISS-441 (2026-11-30)
★**本件判什么**: 全仓真相页机器块里【用行号钉证据】的锚, 现在有多少指错位置了
★**本件不判什么**: 不判板面铜 · 不判布通 · 不改任何既有真相页正文 · 不改任何既有闸
                 · 不挂 `state/gate_check.py` · 不外发
═══════════════════════════════════════════════════════════════════════════════

★**★核心问题 (ISS-441 派活书原话)★**:
  ★**「全仓真相页里那些【用行号钉证据】的地方, 现在有多少已经指错位置了? 这件事有没有机器能查?」**
  ⇒ 本件 = 那个【能查】的机器 · 通用闸 `check_truth_page_anchor_drift.py` = 那个【会红】的机器

★**★扫描面 (覆盖面口径)★**:
  ★**纳入**: `SW/` `HW/` `MECH/` 三个真相页目录下的 `*.md` 里
            全部 ```json <tag>``` 机器块 → 块内 `rows[]` → 行内【任何层级】的
            `evidence_lines[]` (★顶层 + 嵌套 `axis_endpoint/axis_polarity/axis_placement`
            里的子对象 `evidence_lines`★)
  ★**不纳入 (★理由写在真相页 §1-0·本单实测数据★)**:
    ★① 正文/表格里的散文锚 (★实测 756 条★) ⇒ 散文锚指向的是【章节/表格行/段落】,
       【没有】"该行必须含某串"的机器可判依据; 且路径写法不统一 (裸文件名 vs 带目录)
       ⇒ 直接套行号判据会产 53 条假红 ⇒ 属另一条闸的活
    ★② MECH 侧 `source_refs` 的 `L<num>` 锚语法 (★机器块内实测只有 6 条, 全部有效★)
       ⇒ 单独语法, 另行立项

★**★判据 (★与 `check_sw_unc45_fw_usage.py` T2 同款, 但覆盖面从【一张表】扩到【全仓】★)**:
  读该锚指向的那一行 ⇒ 该行必须含该行的【主身份串】(`net` 或 `designators[]` 之一)
  ⇒ 否则 = 【锚已漂】★

★**★分类口径 (★本单定·三轴, 全部机器可判★)**:
  ★**轴一 · 漂因类 (cause)**:
    ★**A 类 · 行号后移**: 被引文件在【真相页落笔之后】被合法改动过 (mtime > 真相页 mtime)
           ⇒ 行号整体后移 ⇒ 【该锚本该重指】⇒ 可给出现算候选行
    ★**B 类 · 指错行/判据不适用**: 被引文件在真相页落笔之后【没被改过】
           ⇒ 那行当时也不含主身份串 ⇒ 【写锚时就没指对】或【那行本来就不是"含网名"的行】
    ★**C 类 · 分片行号锚**: 被引文件是 `state/fragments/*.yaml`
           ⇒ `frag_write.py` 原子写 = 整份重排 ⇒ 【行号锚结构上就不可能稳】⇒ 必须改内容锚
  ★**轴二 · 修法 (fix)**:
    ★**R · 可重指**: 主身份串在该文件里【另有位置】⇒ 给候选行
    ★**N · 无候选**: 主身份串在该文件里 0 命中 ⇒ 必须换期望串 / 换文件 / 删
    ★**E · 判据不适用 (★关键!★)**: 锚行里含该行的【次级身份串】
           (★球位 / 位号 / 器件型号 / 端点名 / 实测数值 / 段落标题★)
           ⇒ 那一行【就是】该证据, 只是它标识对象用的不是"网名"
           ⇒ ⇒ ★**不是漂, 是【判据过窄】⇒ 修法 = 给锚补一个显式期望串, 不是改行号** ★
  ★**轴三 · 面 (tier)**:
    ★**top**: 只扫行级 `rows[].evidence_lines` (★派活书口径 = 292 条锚★)
    ★**all**: 行级 + 嵌套 (★本单实测 = 373 条锚★) ⇒ ★**派活书口径是下界, 不是全貌** ★

退出码:
  0 = 扫描完成 (★本件是扫描器不是闸 ⇒ 恒 0★)
  2 = 用法错误 / 依赖缺失
  ★**--json-out <path>** ⇒ 落 JSON (★供通用闸与真相页生成器复用★)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(os.path.dirname(HERE))          # ← SW/tools/ ⇒ 项目根

# ★**真相页目录 (★覆盖面口径·见文件头★)** ★
DEFAULT_ROOTS = ("SW", "HW", "MECH")

# ★**json 机器块: ```json <tag> ... ``` ★
JSON_BLOCK_RE = re.compile(r"```json([^\n]*)\n(.*?)```", re.S)

# ★**次级身份串抽取 (★用于判【判据不适用】★)★**
#   · UPPER_SNAKE 标识符 (SARADC_VIN5 / Q_PG / D_ESD_LIGHT / GPIO4_B7_d)
#   · 实测数值 (93.492727)
#   · 球位码 (1AE17 / 1AD17 / AN32)
SEC_TOKEN_RE = re.compile(
    r"\b([A-Z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)*|[0-9A-Z]{4,6}|\d+\.\d{3,})\b"
)
# ★**太泛的串不算身份 (★避免假阳★) ★
SEC_STOP = {
    "N/A", "USB", "SW", "HW", "N", "A", "PCB", "BOM", "MECH", "SSR", "DNP",
    "GPIO", "ADC", "PWR", "R", "C", "L", "D", "Q", "U", "J", "TP", "FB", "LED",
    "TYPE", "TYPE_C", "BOOT", "SOC", "SOM", "SOD", "SOT", "USB2", "USB3",
    "P1", "P2", "P3", "P4", "P5", "L1", "L2", "L3", "L4", "L5",
    "USB_TYPE", "TYPE_A", "TYPE_B", "RES", "VCC", "GND", "IO", "EN", "ON",
    "OFF", "HIGH", "LOW", "NONE", "YES", "NO", "OK", "N/A", "TBD",
}


def parse_args(argv=None):
    ap = argparse.ArgumentParser(
        description="ISS-441 真相页证据行锚漂移扫描器 (★只读·零挂链★)")
    ap.add_argument("--roots", default=",".join(DEFAULT_ROOTS),
                    help="★真相页目录 (逗号分隔·相对项目根)★")
    ap.add_argument("--tier", choices=("top", "all"), default="all",
                    help="★报告主口径: top=只行级 (派活书口径 292) · all=含嵌套 (373)★"
                         "★两个口径永远都算, 这个只决定哪一层算【主口径】★")
    ap.add_argument("--json-out", default="", help="★落 JSON★")
    ap.add_argument("--all-anchors", action="store_true",
                    help="★人读表里列全部锚 (不只列漂的)★")
    ap.add_argument("--line-mode", choices=("native", "splitlines"), default="native",
                    help="★行号语义: native=只认 \\n (与 wc -l/awk/sed/grep 一致·默认) · "
                         "splitlines=python 语义 (★会多切 form feed 行★·只作对照★)")
    a = ap.parse_args(argv)
    a.roots = [r.strip() for r in a.roots.split(",") if r.strip()]
    if not a.roots:
        raise SystemExit("[scan] --roots 不能为空")
    return a


def scan_both_tiers(roots, line_mode="native"):
    """★两个口径永远都算出来 (★派活书口径 vs 完整口径★)★"""
    recs, stats = scan(roots, "all", line_mode)
    top = [r for r in recs if r["tier"] == "top"]
    nest = [r for r in recs if r["tier"] == "nested"]
    return recs, stats, top, nest


# ═══════════════════════════════════════════════════════════════════════════
# 机器块解析
# ═══════════════════════════════════════════════════════════════════════════


def iter_truth_pages(roots):
    """产出 (page_abs_path, page_rel_path, mtime) —— 只收 *.md★"""
    out = []
    for r in roots:
        base = os.path.join(PROJ, r)
        if not os.path.isdir(base):
            continue
        for fn in sorted(os.listdir(base)):
            if not fn.endswith(".md"):
                continue
            p = os.path.join(base, fn)
            if not os.path.isfile(p):
                continue
            out.append((p, os.path.relpath(p, PROJ), os.path.getmtime(p)))
    return out


def iter_machine_blocks(page_abs):
    """产出 (tag, obj) —— 全部 ```json``` 块里能解析成 dict 的★"""
    try:
        txt = open(page_abs, encoding="utf-8", errors="replace").read()
    except OSError:
        return
    for m in JSON_BLOCK_RE.finditer(txt):
        tag = m.group(1).strip()
        body = m.group(2)
        try:
            obj = json.loads(body)
        except Exception:
            continue
        if isinstance(obj, dict):
            yield tag, obj


def walk_evidence_lines(obj, path, out):
    """递归找任意层级的 evidence_lines[] ⇒ out.append((字段路径, 锚串))★"""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "evidence_lines" and isinstance(v, list):
                for a in v:
                    if isinstance(a, str):
                        out.append((path + ".evidence_lines", a))
            else:
                walk_evidence_lines(v, path + "." + str(k), out)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            walk_evidence_lines(v, path + "[%d]" % i, out)


# ═══════════════════════════════════════════════════════════════════════════
# 身份串
# ═══════════════════════════════════════════════════════════════════════════


def primary_tokens(row):
    """该行的【主身份串】= net + designators[] (★与现有两道闸 T2 同口径★)"""
    toks = []
    if isinstance(row, dict):
        n = row.get("net")
        if isinstance(n, str) and n:
            toks.append(n)
        for d in (row.get("designators") or []):
            if isinstance(d, str) and d:
                toks.append(d)
    return toks


def _all_strings(obj, out):
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, dict):
        for v in obj.values():
            _all_strings(v, out)
    elif isinstance(obj, list):
        for v in obj:
            _all_strings(v, out)


def secondary_tokens(row):
    """该行的【次级身份串】= 行内【所有文本字段】里抽出的标识符 (★去掉主身份串本身★)

    ★**用途 (★ISS-441 的核心判据★)**:
      判断"锚行本身是不是该证据, 只是它【不用网名】标识对象"
      —— 例如 脚表行用【球位/信号名】标识 · BOM 行用【位号】标识 ·
         几何页用【实测数值】标识 ⇒ ⇒ 那一行【就是】该证据
      ⇒ ⇒ 这是【判据不适用】, 不是【漂】⇒ 修法 = 给锚补一个显式期望串, 不是改行号
    """
    texts = []
    _all_strings(row, texts)
    primary = set(primary_tokens(row))
    toks = set()
    for t in texts:
        for m in SEC_TOKEN_RE.finditer(t):
            s = m.group(1)
            if len(s) < 3 or s in SEC_STOP or s in primary:
                continue
            toks.add(s)
    return toks


# ═══════════════════════════════════════════════════════════════════════════
# 单条锚判定
# ═══════════════════════════════════════════════════════════════════════════


def read_lines(abs_path, line_mode="native"):
    """★读文件并按【指定行号语义】切行★

    ★★【行号语义陷阱 (★ISS-441 头号发现★)】★★:
      python 的 `str.splitlines()` 会在【\\x0b \\x0c \\x1c \\x85 \\u2028】等字符上【也切行】,
      而 `wc -l` / `awk` / `sed -n 'Np'` / `grep -n` / 人类数行 ⇒ 只认 `\\n`
      ⇒ ★**同一个"行号", 两种数法可以差几十行** ★
      ⇒ ★实测: `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt` (★PDF 抽取文本★)
        里有 **47 个 form feed (\\x0c)** ⇒ 真行数 2920, python splitlines() 切出 2967 ⇒ 差 47 行 ★
      ⇒ ⇒ 真相页作者 (用 sed/grep 数行) 与现有闸 (用 splitlines() 读行)
        对【同一个文件】的同一个行号, 读的【不是同一行】⇒ ⇒ **判成"漂", 但其实完全正确** ★
      ⇒ ⇒ ★**本扫描器默认用【真行号语义】(只认 \\n)★** ★
    """
    try:
        raw = open(abs_path, encoding="utf-8", errors="replace").read()
    except OSError:
        return None
    if line_mode == "splitlines":
        return raw.splitlines()
    # ★**native**: 只认 \n ⇒ 与 wc -l / awk / sed / grep 一致★
    lines = raw.split("\n")
    if lines and lines[-1] == "":
        lines.pop()                       # 末尾换行不算多一行 (与 wc -l 一致)
    return lines


def line_semantics_report(abs_path):
    """⇒ (真行数, python splitlines 行数, form feed 个数) —— 用于把【语义陷阱】显性化★"""
    try:
        b = open(abs_path, "rb").read()
    except OSError:
        return None
    s = b.decode("utf-8", errors="replace")
    native = len(s.split("\n")) - (1 if s.endswith("\n") else 0)
    return (native, len(s.splitlines()), b.count(b"\x0c"))


def judge_anchor(page_rel, page_mtime, tag, idx, fieldpath, anchor, row, line_mode="native"):
    """判定单条锚 ⇒ 返回一条记录 dict"""
    rec = {
        "page": page_rel, "tag": tag, "row_idx": idx, "field": fieldpath,
        "net": (row.get("net") if isinstance(row, dict) else None),
        "anchor": anchor, "verdict": "OK", "cause": None, "fix": None,
        "line_no": None, "line_text": None, "candidates": [],
        "sec_hit": None, "tokens": primary_tokens(row),
    }
    if not isinstance(anchor, str) or ":" not in anchor:
        rec["verdict"] = "BAD_FORMAT"
        rec["cause"] = "X"
        rec["fix"] = "锚格式非法 (缺 `文件:行号`)"
        return rec
    fpath, _, lno = anchor.rpartition(":")
    rec["path"] = fpath
    if not lno.isdigit():
        rec["verdict"] = "BAD_FORMAT"
        rec["cause"] = "X"
        rec["fix"] = "锚的行号段不是整数"
        return rec
    rec["line_no"] = int(lno)
    abs_p = os.path.join(PROJ, fpath)
    if not os.path.isfile(abs_p):
        rec["verdict"] = "MISSING_FILE"
        rec["cause"] = "X"
        rec["fix"] = "被引文件不存在 ⇒ 锚指向不存在的文件"
        return rec
    lines = read_lines(abs_p, line_mode)
    if lines is None:
        rec["verdict"] = "UNREADABLE"
        rec["cause"] = "X"
        rec["fix"] = "被引文件读不出"
        return rec
    n = rec["line_no"]
    if n < 1 or n > len(lines):
        rec["verdict"] = "OUT_OF_RANGE"
        rec["cause"] = "X"
        rec["fix"] = "行号越界 (文件 %d 行)" % len(lines)
        return rec
    content = lines[n - 1]
    rec["line_text"] = content.strip()

    toks = rec["tokens"]
    if toks and any(t and t in content for t in toks):
        rec["verdict"] = "OK"
        return rec

    # ── 漂了 ⇒ 分类 ──────────────────────────────────────────────────────
    rec["verdict"] = "DRIFT"

    # ★**轴一 · 漂因类** ★
    is_fragment = fpath.startswith("state/fragments/") and fpath.endswith(".yaml")
    try:
        src_mtime = os.path.getmtime(abs_p)
    except OSError:
        src_mtime = 0
    if is_fragment:
        rec["cause"] = "C"
    elif src_mtime > page_mtime:
        rec["cause"] = "A"
    else:
        rec["cause"] = "B"

    # ★**轴二 · 修法** ★
    hits = []
    for j, l in enumerate(lines, 1):
        if toks and any(t and t in l for t in toks):
            hits.append({"line": j, "text": l.strip()[:160]})
    rec["candidates"] = hits[:12]

    sec = secondary_tokens(row)
    sec_hit = None
    if sec:
        for s in sorted(sec, key=len, reverse=True):
            if len(s) >= 4 and s in content:
                sec_hit = s
                break
    rec["sec_hit"] = sec_hit

    if rec["cause"] == "C":
        rec["fix"] = ("改内容锚 (★`state/fragments/*.yaml` 由 frag_write.py 整份原子重排 ⇒ "
                      "行号结构上不可能稳★) ⇒ 改成 `key + 字段路径` 形式")
        rec["candidates"] = []
    elif sec_hit:
        rec["fix"] = ("★判据不适用★: 锚行含该行的次级身份串 `%s` ⇒ 那一行【就是】该证据, "
                      "只是它不用网名标识对象 ⇒ 修法 = 给锚补一个显式期望串, 不是改行号" % sec_hit)
    elif hits:
        rec["fix"] = ("可重指 (★该串在本文件里另有 %d 处★) ⇒ 建议改指到候选行"
                      % len(hits))
    else:
        rec["fix"] = ("无候选: 该串在本文件里 0 命中 ⇒ 只能换期望串 / 换文件 / 删锚 "
                      "(★语义变了还是指错文件, 要逐条人工判★)")
    return rec


# ═══════════════════════════════════════════════════════════════════════════
# 扫描主流程
# ═══════════════════════════════════════════════════════════════════════════


def scan(roots, tier, line_mode="native"):
    """⇒ 返回 (records, stats)"""
    records = []
    stats = {"pages": 0, "blocks": 0, "rows": 0, "anchors": 0, "drift": 0,
             "by_cause": {}, "by_verdict": {}, "by_page": {}, "by_tier": {},
             "semantics_trap": []}
    for p_abs, p_rel, p_mtime in iter_truth_pages(roots):
        stats["pages"] += 1
        for tag, obj in iter_machine_blocks(p_abs):
            rows = obj.get("rows")
            if not isinstance(rows, list):
                continue
            stats["blocks"] += 1
            stats["rows"] += len(rows)
            for i, row in enumerate(rows):
                if not isinstance(row, dict):
                    continue
                # ★**行级声明的锚条数 (`evidence_n`) 对不上 ⇒ 有人删了锚 ⇒ 【该删】类** ★
                en = row.get("evidence_n")
                if isinstance(en, int) and en >= 0:
                    actual = len(row.get("evidence_lines") or [])
                    if actual < en:
                        records.append({
                            "page": p_rel, "tag": tag, "row_idx": i,
                            "field": "row.evidence_n", "net": row.get("net"),
                            "anchor": "★声明 %d 条, 实到 %d 条★" % (en, actual),
                            "verdict": "DELETED_ANCHOR", "cause": "D",
                            "fix": ("★该删★: 该行声明了 evidence_n=%d, 但盘上只剩 %d 条 ⇒ "
                                    "有人删了锚 ⇒ 要么补回, 要么把声明改成 %d"
                                    % (en, actual, actual)),
                            "line_no": None, "line_text": None, "candidates": [],
                            "sec_hit": None, "tokens": [], "tier": "top",
                        })
                        stats["anchors"] += 1
                        stats["by_verdict"]["DELETED_ANCHOR"] = (
                            stats["by_verdict"].get("DELETED_ANCHOR", 0) + 1)
                        stats["by_cause"]["D"] = stats["by_cause"].get("D", 0) + 1
                found = []
                walk_evidence_lines(row, "row", found)
                for fieldpath, anchor in found:
                    is_top = (fieldpath == "row.evidence_lines")
                    if tier == "top" and not is_top:
                        continue
                    rec = judge_anchor(p_rel, p_mtime, tag, i, fieldpath, anchor, row,
                                       line_mode)
                    if rec.get("path"):
                        sem = line_semantics_report(os.path.join(PROJ, rec["path"]))
                        if sem and sem[0] != sem[1]:
                            trap = {"path": rec["path"], "native_lines": sem[0],
                                    "splitlines_lines": sem[1], "formfeeds": sem[2]}
                            if trap not in stats["semantics_trap"]:
                                stats["semantics_trap"].append(trap)
                            rec["semantics_trap"] = trap
                    rec["tier"] = "top" if is_top else "nested"
                    records.append(rec)
                    stats["anchors"] += 1
                    stats["by_tier"][rec["tier"]] = stats["by_tier"].get(rec["tier"], 0) + 1
                    v = rec["verdict"]
                    stats["by_verdict"][v] = stats["by_verdict"].get(v, 0) + 1
                    if v == "DRIFT":
                        stats["drift"] += 1
                        c = rec["cause"]
                        stats["by_cause"][c] = stats["by_cause"].get(c, 0) + 1
                        stats["by_page"][p_rel] = stats["by_page"].get(p_rel, 0) + 1
    return records, stats


def fmt_table(recs):
    lines = []
    hdr = ("#", "真相页", "块 tag", "行 idx", "字段路径", "网名", "锚",
           "现在那行实际是什么", "漂因", "修法建议")
    lines.append(" | ".join(hdr))
    lines.append("|" + "|".join(["---"] * len(hdr)) + "|")
    for i, r in enumerate(recs, 1):
        cells = [
            str(i), r["page"], r["tag"], str(r["row_idx"]), r["field"],
            str(r["net"]), r["anchor"],
            (r["line_text"] or "")[:70].replace("|", "\\|"),
            r["cause"] or "-", (r["fix"] or "")[:110].replace("|", "\\|"),
        ]
        lines.append(" | ".join(cells))
    return "\n".join(lines)


def main(argv=None):
    a = parse_args(argv)
    recs, stats, top_recs, nest_recs = scan_both_tiers(a.roots, a.line_mode)

    top_drift = [r for r in top_recs if r["verdict"] == "DRIFT"]
    nest_drift = [r for r in nest_recs if r["verdict"] == "DRIFT"]
    main_recs = top_recs if a.tier == "top" else recs
    main_drift = top_drift if a.tier == "top" else (top_drift + nest_drift)

    print("=" * 100)
    print("  ISS-441 扫描器 · 真相页【证据行锚】漂移面 (★只读·零挂链·不改任何既有件★)")
    print("=" * 100)
    print("  扫描根: %s" % ", ".join(a.roots))
    print("  真相页: %d 个 · 机器块(有 rows[]): %d 个 · 行: %d 行"
          % (stats["pages"], stats["blocks"], stats["rows"]))
    print("-" * 100)
    print("  ★**派活书口径 (行级 rows[].evidence_lines)**: 锚 %d 条 · 漂 %d 条"
          % (len(top_recs), len(top_drift)))
    print("  ★**完整口径 (含嵌套 axis_*.evidence_lines)**: 锚 %d 条 · 漂 %d 条"
          % (len(recs), len(top_drift) + len(nest_drift)))
    print("  ⇒ ★**差 %d 条锚 / %d 条漂 = 派活书口径是【下界】, 不是全貌** ★"
          % (len(nest_recs), len(nest_drift)))
    print("  ★**本次报告主口径**: %s"
          % ("top (派活书口径)" if a.tier == "top" else "all (完整口径)"))
    print("  ★**行号语义**: %s"
          % ("native (只认 \\n ⇒ 与 wc -l/awk/sed/grep 一致)"
             if a.line_mode == "native" else "splitlines (★python 语义·会多切 form feed 行★)"))
    if stats.get("semantics_trap"):
        print("  ★★★【行号语义陷阱】被引文件 %d 个 (★python splitlines() 与真行号对不上★):"
              % len(stats["semantics_trap"]))
        for t in stats["semantics_trap"]:
            print("        · %s ⇒ 真行数 %d / splitlines %d / form feed %d (★差 %d 行★)"
                  % (t["path"], t["native_lines"], t["splitlines_lines"],
                     t["formfeeds"], t["splitlines_lines"] - t["native_lines"]))
    print("-" * 100)
    print("  判定分布: %s" % json.dumps(stats["by_verdict"], ensure_ascii=False))
    if top_drift or nest_drift:
        print("  漂因分布 (行级): %s"
              % json.dumps({k: v for k, v in
                            sorted(((c, sum(1 for r in top_drift if r["cause"] == c))
                                    for c in ("A", "B", "C")), key=lambda x: x[0])},
                           ensure_ascii=False))
    print("=" * 100)

    shown = ([r for r in main_recs if r["verdict"] == "DRIFT"]
             if not a.all_anchors else main_recs)
    if shown:
        print("\n★**漂移清单 (逐条: 真相页 / 块 tag / 行 idx / 字段路径 / 网名 / 锚 / 现在那行 / 漂因 / 修法)** ★\n")
        print(fmt_table(shown))
    else:
        print("\n★**无漂移** ★")

    print("\n" + "=" * 100)
    print("  逐条点名 (机器可读摘要)")
    print("=" * 100)
    for r in shown:
        print("  · %s [%s] idx%d %s net=%s" % (r["page"], r["tag"], r["row_idx"],
                                                r["field"], r["net"]))
        print("      锚: %s   ★现在那行★: %s"
              % (r["anchor"], (r["line_text"] or "")[:90]))
        print("      漂因: %s   修法: %s" % (r["cause"], r["fix"]))
        if r["candidates"]:
            print("      候选行: %s"
                  % "; ".join("L%d %s" % (c["line"], c["text"][:70]) for c in r["candidates"][:4]))

    if a.json_out:
        out = {
            "scanned_at_utc": None,
            "roots": list(a.roots),
            "tier": a.tier,
            "stats": stats,
            "records": recs,
        }
        d = os.path.dirname(os.path.abspath(a.json_out))
        if d and not os.path.isdir(d):
            os.makedirs(d, exist_ok=True)
        with open(a.json_out, "w", encoding="utf-8") as fh:
            json.dump(out, fh, ensure_ascii=False, indent=1)
        print("\n  ★JSON 已落: %s" % a.json_out)

    return 0


if __name__ == "__main__":
    sys.exit(main())
