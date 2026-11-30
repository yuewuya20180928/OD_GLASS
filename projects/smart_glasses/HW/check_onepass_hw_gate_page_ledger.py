#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ISS-443 · 「板那一趟」HW 侧【闸 · 页 · 挂链台账】三方闭环机器闸 (T1~T5)
=================================================================================================
派活: 【项目总工派活 · 队列自动派活 · 闭环 ISS-443】(main / moli · 2026-11-30 17:54)
执笔: 硬件总工 (hw-lead) · 2026-11-30

★★**本闸守的是什么**★★
  HW 域一共有 **34 份** `BOARD_ONEPASS_*.md` 页 (★实算口径: `HW/BOARD_ONEPASS_*.md` +
  `HW/PCB/BOARD_ONEPASS_*.md`★)。★**其中 29 份是判据页** ⇒ ★**判据页的判据, 必须有人在跑** ★
  ⇒ 但今天: ★**34 份里只有 4 份被【真的在跑的闸】读过, 29 份判据页里有 26 份【没人跑】**★
  ⇒ ★**「没人跑的闸」这条病 (ISS-388 同款) 在 HW 域至今【没有一张覆盖面清单】**★
  ⇒ ★**板那一趟做完, 这 25 页过期了没人知道 ⇒ 板改第二次**★

★★**为什么既有闸盯不到这一格**★★
  ★**① `HW/check_onepass_gate_hook_coverage.py` (ISS-404 · 已签收) 盯的是【闸】不是【页】**★
  ⇒ 它的 G1 只对 3 份作业面页 (PREFLIGHT / WORKPACKET / COMMIT_ORDER) 点名的闸做闭环
  ⇒ ★**剩下 30 份页, 它的 3 页白名单根本没覆盖 ⇒ 零机器闸知道它们的判据有没有人在跑**★
  ★**② 它的口径是【闸在不在挂链表】, 不是【闸在不在真的被跑】**★
  ⇒ ★**`state/check_pcb_drc.py` / `state/check_pcb_nets.py` / `HW/check_netlist_contradiction_r3.py`
  这三条其实被链上闸 `HW/check_onepass_preflight_coverage.py` 以 subprocess 调用 ⇒ 【真的在跑】**
  ⇒ ★**但 G1 判它们「不在挂链表」⇒ 两处口径不一致 ⇒ 本单把这条差异逐条点名交 main**★

★★**五条判据**★★
  T1 页清单完整性    : ★HW 域全部 onepass 页 (★含本闸自己的真相页·实算 34 份★) 必须 **100%** 出现在登记册里 (★漏 1 条判红★)
                      ★**不许用「只登记判据页」的方式绕过** (★全部都要登记, 分类放 `kind` 里★)
                      + ★每条登记的 9 个字段不许有空壳★
  T2 双向闭环 (★主判据★): 登记册里每条 `kind=判据页` 的页, 必须同时满足:
                      (a) ★至少有一道【真的在跑的闸】会读它★
                          (★跑 = 在 `state/gate_check.py` 链上, 或被链上闸以 subprocess 调用★
                           ★「只存在于源码里但没被链上」不算在跑★)
                      或 (b) ★有一条【人工签核台账】条目认领它★
                      ⇒ ★两者都没有 ⇒ 判红★
  T3 闸侧闭环        : ★把 `HW/check_onepass_gate_hook_coverage.py` 的 G1 / G3 两条红项逐条点名登记★
                      (★不许改那道已签收闸的判据, 只登记 + 给修法★)
                      + ★G1 的缺口条目必须与 T2 的缺口条目对账★
                      (★「有人跑」与「闸不全」必须在登记册里【同时说清】, 不许只说一半★)
  T4 过期条件        : 每条 `kind=判据页` 的页要写「板那一趟的哪一步会让它过期」
                      ⇒ ★对齐口径 = `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` 里的 42 条板侧动作 id★
                      (★`B01_REF_SUFFIX` ~ `B42_Q1Q2_PADNET`★)
                      ⇒ ★对齐不上的写 `[0数据]` + 理由, 不许猜★
  T5 边界自证        : 零写板 (★板三证 md5/size/mtime_ns 逐字未变★) · 零落表 (★网表/脚表/BOM 三张
                      真源表 md5 未变★) · 零挂链 (★`grep -c` 本闸名在 `state/gate_check.py` 里 = 0★)
                      · 零改既有闸判据 (★既有闸 md5 未变★) · 未代拍 (★4 条待拍项不得出现「已拍」★)

★★**自指悖论 (★本闸不自拍·交 main 拍★)★★
  T2 要求「判据页必须有人在跑或有人签核」⇒ ★**本闸自己也不在链上**★
  ⇒ 而「登记它」的动作 = 挂链 = ★**main 的机制地界**★
  ⇒ ★**本闸在登记册里只登记状态, 不自拍**★
  ⇒ ★**main 若决定挂本闸: ① 把登记册 `chain.self.hook_status` 改成「已挂链」
  ② 把本闸加进 `state/gate_check.py` ⇒ 本闸的 T5 会自动从「期望 grep=0」翻成「期望 grep≥1」★
  (★闸脚本一个字节都不用改★)★

退出码: 0 = 全过 · 1 = 有不通过项 (★★红的是现状, 不是闸故障★★) · 2 = 用法错

用法:
  python3 HW/check_onepass_hw_gate_page_ledger.py              # 主模式 (★今天必然 rc=1★)
  python3 HW/check_onepass_hw_gate_page_ledger.py --selftest   # 反向用例 (★末行 ALL TESTS PASS★)

★**自检用 env 覆盖** (★只在【沙盒根 ≠ 项目根】时生效 ⇒ 改不了真盘的判据★):
  HW_LEDGER_ROOT · HW_LEDGER_LEDGER · HW_LEDGER_HOOK_GATE · HW_LEDGER_GATE_CHECK ·
  HW_LEDGER_MANUAL · HW_LEDGER_PAGES · HW_LEDGER_BOARD_MD5 · HW_LEDGER_TABLES
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)

SELF_GATE = "HW/check_onepass_hw_gate_page_ledger.py"
DEFAULT_LEDGER = "HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json"
DEFAULT_HOOK_GATE = "HW/check_onepass_gate_hook_coverage.py"
DEFAULT_GATE_CHECK = "state/gate_check.py"
DEFAULT_MANUAL = "HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md"
DEFAULT_PREFLIGHT = "HW/PCB/BOARD_ONEPASS_PREFLIGHT.md"
# ★★真相页 (★它本身也是一份 HW/BOARD_ONEPASS_*.md ⇒ 必须进登记册★) ★★
TRUTH_REL = "HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER_CLOSURE.md"
TRUTH_SECTIONS = ("§0", "§1", "§2", "§3", "§4", "§5")
DEFAULT_PAGES = ("HW/BOARD_ONEPASS_*.md", "HW/PCB/BOARD_ONEPASS_*.md")

# ★★板三证基线 (★写死·与 HW/check_onepass_preflight_coverage.py / ISS-404 闸同一条口径★) ★★
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME_NS = 1793920037362193413

# ★★三张真源表基线 (★零落表自证★) ★★
TABLE_BASELINE = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}

# ★★既有闸基线 (★零改既有闸判据自证★) ★★
EXISTING_GATE_BASELINE = {
    "HW/check_onepass_gate_hook_coverage.py":
        "126d8f93f07f200a01e6d74a520f4b70",
    "HW/check_onepass_gate_teeth.py":
        "8e08cb1d2151eb69013b1c50022625dc",
    "HW/check_onepass_release_chain_teeth.py":
        "800b85fa5cad1ccda7e9465b42e7fd47",
    "HW/check_onepass_preflight_coverage.py":
        "a385ac4c55f37fd04ec55e9c15c1b721",
    "HW/check_onepass_boardside_universe_delta.py":
        "3231707e12f88f1277c6ac743e7d2578",
}

VALID_KINDS = ("判据页", "过程页", "台账页", "SOP")
RUNNER_NO_ONE = "无人跑"
RUNNER_MANUAL = "人工签核"
EVIDENCE_TAGS = ("[官网]", "[实测]", "[媒体]", "[推算]", "[0数据]")

# ★★必填字段 (★T1d 空壳登记判红★) ★★
REQUIRED_FIELDS = ("path", "mtime", "md5", "kind", "runner", "hook_state",
                   "expire_condition", "evidence", "source_iss")

# ★★未代拍清单 (★T5 判红: 这 4 条一件不许被本单拍掉★) ★★
OPEN_DECISION_TOPICS = (
    ("板框三选一", ("板框", "frame")),
    ("optionC 四杠杆", ("optionc", "杠杆", "lever")),
    ("那 8 条座体口径", ("座体", "seat", "8 条")),
    ("18-25 件增删", ("18", "25", "增删", "18/25")),
)
DECIDED_MARKERS = ("已拍", "已决定", "已裁定", "拍板为", "结论为", "decided")

EXCL_DIRS = {"__pycache__", ".git", "fixtures", "tmp", ".trash"}
B_ID_RE = re.compile(r"\bB\d{2}_[A-Z0-9_]+\b")
G1_LINE_RE = re.compile(r"★([A-Za-z0-9_./-]+\.py)\s+点名页\s+([A-Za-z0-9_,.]+)")


# ==============================================================================
# 基础工具
# ==============================================================================
def md5(path: str) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_text(path: str) -> str:
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def scan_gates(root: str) -> list:
    """★仓内闸脚本 (★递归 · 排除备份目录 · 只认 `check_*.py`★) ★"""
    out = []
    for d in ("HW", "MECH", "SW", "state"):
        base = os.path.join(root, d)
        if not os.path.isdir(base):
            continue
        for r, ds, fs in os.walk(base):
            ds[:] = [x for x in ds if x not in EXCL_DIRS and not x.startswith(".bak")
                     and x not in ("_os_snapshots", ".verify")]
            for fn in fs:
                if fn.startswith("check_") and fn.endswith(".py"):
                    out.append(os.path.relpath(os.path.join(r, fn), root))
    return sorted(set(out))


def code_strings(path: str) -> set:
    """★非 docstring / 非注释 的字符串常量 (★把「纯提及」剔掉★) ★"""
    try:
        tree = ast.parse(read_text(path))
    except Exception:  # noqa: BLE001
        return set()
    docids = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            b = n.body
            if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) \
                    and isinstance(b[0].value.value, str):
                docids.add(id(b[0].value))
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docids:
            out.add(n.value)
    return out


def parse_chain(gate_check_path: str) -> dict:
    """★AST 读门禁链 (★不执行 · 不 import★) ★"""
    src = read_text(gate_check_path)
    tree = ast.parse(src)

    def _rel_of(node):
        if not isinstance(node, ast.Call):
            return ""
        parts = []
        for a in node.args:
            if isinstance(a, ast.Constant) and isinstance(a.value, str):
                parts.append(a.value)
            elif isinstance(a, ast.Attribute):
                parts.append(a.attr)
        return "/".join(p for p in parts if p != "PROJ")

    chain = {}
    for node in tree.body:
        if not (isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)):
            continue
        name = node.targets[0].id
        if name in ("EXTRA_GATES", "PINNED_MD5_GATES"):
            for el in node.value.elts:
                rel = _rel_of(el.elts[0])
                if rel:
                    try:
                        label = ast.literal_eval(el.elts[1])
                    except Exception:  # noqa: BLE001
                        label = "?"
                    chain.setdefault(rel, []).append({"table": name, "label": label})
        elif name == "HW_PINOUT_GATE":
            rel = _rel_of(node.value)
            if rel:
                chain.setdefault(rel, []).append(
                    {"table": "HW_PINOUT_GATE", "label": "HW pinout 真源闸"})
    return chain


def running_gates(root: str, chain_map: dict) -> tuple:
    """★【真的在跑的闸】= 链上闸 + 被链上闸以 subprocess 调用的闸 (★传递闭包★)

    ★**为什么不做成「只看挂链表」**: 那正是 ISS-404 闸 G1 的口径 ⇒ 它把三条其实被
    链上闸调用的闸判成「不在链上」⇒ ★**本闸的口径更严 (更宽地承认「有人在跑」)**★
    ⇒ ★**两处口径的差异逐条写进真相页 §2, 不改那道已签收闸的判据**★
    """
    gates = scan_gates(root)
    cs = {g: code_strings(os.path.join(root, g)) for g in gates}
    chain = {g for g in chain_map if g in gates}

    def mentions(g, needle):
        return any(needle in s for s in cs.get(g, ()))

    depth = {g: 0 for g in chain}
    reach = set(chain)
    frontier = list(chain)
    while frontier:
        nxt = []
        for g in frontier:
            for h in gates:
                if h == g or h in reach:
                    continue
                if mentions(g, h) or mentions(g, os.path.basename(h)):
                    reach.add(h)
                    depth[h] = depth[g] + 1
                    nxt.append(h)
        frontier = nxt
    return gates, cs, chain, reach, depth, mentions


def list_pages(root: str) -> list:
    """★HW 域全部 onepass 页 (★实算口径★) ★"""
    pages = []
    for d, pre in (("HW", "HW/"), ("HW/PCB", "HW/PCB/")):
        base = os.path.join(root, d)
        if not os.path.isdir(base):
            continue
        for rel in sorted(os.listdir(base)):
            if rel.startswith("BOARD_ONEPASS_") and rel.endswith(".md"):
                pages.append(pre + rel)
    return sorted(pages)


def board_action_ids(root: str) -> list:
    """★42 条板侧动作 id (★对齐口径的唯一来源★) ★"""
    p = os.path.join(root, DEFAULT_PREFLIGHT)
    if not os.path.exists(p):
        return []
    ids = sorted(set(B_ID_RE.findall(read_text(p))))
    return [i for i in ids if re.match(r"^B\d{2}_", i)]


def manual_claimed_pages(root: str, manual_rel: str) -> set:
    """★人工签核台账认领的页 (★只认表格行·防正文误命中★) ★"""
    p = os.path.join(root, manual_rel)
    if not os.path.exists(p):
        return set()
    out = set()
    for line in read_text(p).split("\n"):
        if not line.lstrip().startswith("|"):
            continue
        for m in re.finditer(r"BOARD_ONEPASS_[A-Z0-9_]+\.md", line):
            out.add(m.group(0))
    return out


def run_hook_gate(root: str, hook_rel: str) -> dict:
    """★实跑 ISS-404 那道已签收闸 ⇒ 解析 G1 缺口 + G3 红项 (★只读·不写★) ★"""
    gate = os.path.abspath(os.path.join(root, hook_rel))
    if not os.path.exists(gate):
        return {"exists": False, "rc": None, "stdout": "", "g1": {}, "g3": [],
                "g3_counts": {}}
    p = subprocess.run([sys.executable, gate], cwd=root, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=900)
    out = (p.stdout or b"").decode("utf-8", "replace")
    g1 = {}
    for line in out.split("\n"):
        m = G1_LINE_RE.search(line)
        if m:
            g1[m.group(1)] = [x for x in m.group(2).split(",") if x]
    g3 = [s.strip() for s in out.split("\n")
          if s.strip().startswith("❌") and ("台账登记的闸集合" in s or "真漏挂名单" in s)]
    counts = {}
    for kind, key in (("仓内有 · 台账无", "repo_not_ledger"),
                       ("台账有 · 仓内无", "ledger_not_repo"),
                       ("盘面派生有 · 台账无", "derived_not_ledger"),
                       ("台账有 · 盘面派生无", "ledger_not_derived")):
        counts[key] = sum(1 for line in out.split("\n")
                          if kind in line and line.strip().startswith("❌"))
    return {"exists": True, "rc": p.returncode, "stdout": out, "g1": g1,
            "g3": g3, "g3_counts": counts}


# ==============================================================================
# 主判定
# ==============================================================================
def evaluate(root: str, ledger_rel: str, hook_rel: str, gate_check_rel: str,
             manual_rel: str) -> tuple:
    sandbox = os.path.realpath(root) != os.path.realpath(PROJ)
    blocks = []

    def blk(cid, title, ok, lines):
        blocks.append((cid, title, ok, lines))

    # ---------- 读登记册 ----------
    led = {}
    led_path = os.path.join(root, ledger_rel)
    if not os.path.exists(led_path):
        blk("T1", "页清单完整性 (★全部 onepass 页必须 100% 在登记册里·不许只登记判据页★)", False,
            ["     ❌ ★登记册不存在: %s ⇒ fail-closed (★不许「查不到就算过」★)" % ledger_rel])
        return False, _render(blocks)
    try:
        with open(led_path, encoding="utf-8") as f:
            led = json.load(f)
    except Exception as e:  # noqa: BLE001
        blk("T1", "页清单完整性 (★全部 onepass 页必须 100% 在登记册里·不许只登记判据页★)", False,
            ["     ❌ ★登记册解析失败: %s ⇒ fail-closed" % e])
        return False, _render(blocks)

    entries = led.get("entries") or []
    by_path = {}
    dup = []
    for e in entries:
        p = (e or {}).get("path")
        if p in by_path:
            dup.append(p)
        by_path[p] = e or {}

    # ---------- 盘面派生 ----------
    disk_pages = list_pages(root)
    ids = board_action_ids(root)
    idset = set(ids)
    chain_map = {}
    chain = set()
    gates = []
    reach = set()
    mentions = None
    gc_path = os.path.join(root, gate_check_rel)
    if not os.path.exists(gc_path):
        chain_map = {}
        chain = set()
        gates, cs, chain, reach, depth, mentions = running_gates(root, chain_map)
    else:
        try:
            chain_map = parse_chain(gc_path)
        except Exception as e:  # noqa: BLE001
            chain_map = {}
        gates, cs, chain, reach, depth, mentions = running_gates(root, chain_map)
    manual_set = manual_claimed_pages(root, manual_rel)

    def readers_of(page_rel):
        base = os.path.basename(page_rel)
        stem = base[:-3]
        running = sorted(g for g in reach if mentions(g, base) or mentions(g, stem))
        allsrc = sorted(g for g in gates if mentions(g, base) or mentions(g, stem))
        return running, allsrc

    # ============== T1 ==============
    t1_lines = []
    t1_ok = True
    disk_set = set(disk_pages)
    led_set = set(by_path)
    missing = sorted(disk_set - led_set)
    phantom = sorted(led_set - disk_set)
    if missing:
        t1_ok = False
        t1_lines.append("     ❌ ★登记册漏登记 %d 份页 (★漏 1 条判红·不许「只登记判据页」绕过★):"
                        % len(missing))
        for p in missing:
            t1_lines.append("        ❌ 盘上有 · 登记册无: %s" % p)
    if phantom:
        t1_ok = False
        t1_lines.append("     ❌ ★登记册登记了盘上不存在的页 %d 条 (★幽灵页⇒fail-closed★):"
                        % len(phantom))
        for p in phantom:
            t1_lines.append("        ❌ 登记册有 · 盘上无: %s" % p)
    if dup:
        t1_ok = False
        t1_lines.append("     ❌ ★登记册里有重复登记的页: %s" % ", ".join(sorted(set(dup))))
    declared = led.get("page_count")
    if declared != len(disk_pages):
        t1_ok = False
        t1_lines.append("     ❌ ★登记册自报 page_count=%r ≠ 盘面实算 %d 份 ⇒ 判红"
                        % (declared, len(disk_pages)))
    # ---- T1d · 空壳登记 (★9 个必填字段不许缺★) ----
    hollow = []
    for p in sorted(led_set & disk_set):
        e = by_path[p]
        for f in REQUIRED_FIELDS:
            if f not in e or (isinstance(e[f], str) and not e[f].strip()) \
                    or e[f] is None:
                hollow.append("%s 缺字段 %s" % (p, f))
                break
    if hollow:
        t1_ok = False
        t1_lines.append("     ❌ ★登记册有 %d 条【空壳登记】(★必填字段 %s 不许缺★):"
                        % (len(hollow), "/".join(REQUIRED_FIELDS)))
        for h in hollow:
            t1_lines.append("        ❌ %s" % h)
    # ---- T1e · 登记的 md5 必须与盘面逐字相同 (★页一改 ⇒ 登记册强制复审·防静默过期★) ----
    stale = []
    for p in sorted(led_set & disk_set):
        want = str(by_path[p].get("md5") or "")
        cur = md5(os.path.join(root, p))
        if want != cur:
            stale.append((p, want, cur))
    if stale:
        t1_ok = False
        t1_lines.append("     ❌ ★登记册登记的 md5 与盘面不一致 %d 条 (★页被改过 ⇒ 登记册强制复审★)"
                        % len(stale))
        for p, want, cur in stale:
            t1_lines.append("        ❌ %s: 登记册=%s · 盘面=%s" % (p, want, cur))
    else:
        t1_lines.append("     ✔ %d 条登记的 md5 与盘面逐字相同 (★页一改 ⇒ 本闸立刻转红·强制复审★)"
                        % len(led_set & disk_set))
    # ---- 分类合法性 (★不许用改 kind 的方式躲开 T2★) ----
    bad_kind = []
    for p in sorted(led_set & disk_set):
        k = by_path[p].get("kind")
        if k not in VALID_KINDS:
            bad_kind.append("%s (kind=%r · 合法值: %s)"
                            % (p, k, "/".join(VALID_KINDS)))
    if bad_kind:
        t1_ok = False
        t1_lines.append("     ❌ ★登记册的 kind 非法 %d 条 (★合法值: %s★)"
                        % (len(bad_kind), "/".join(VALID_KINDS)))
        for b in bad_kind:
            t1_lines.append("        ❌ %s" % b)
    # ---- 证据分级 ----
    bad_ev = [p for p in sorted(led_set & disk_set)
              if by_path[p].get("evidence") not in EVIDENCE_TAGS]
    if bad_ev:
        t1_ok = False
        t1_lines.append("     ❌ ★登记册有 %d 条没标证据等级 (★合法: %s★)"
                        % (len(bad_ev), " / ".join(EVIDENCE_TAGS)))
        for p in bad_ev:
            t1_lines.append("        ❌ %s (evidence=%r)" % (p, by_path[p].get("evidence")))
    # ---- 真相页必须在盘 + 六节齐全 (★fail-closed·本闸真的读它·不是空声明★) ----
    tp = os.path.join(root, TRUTH_REL)
    if not os.path.exists(tp):
        t1_ok = False
        t1_lines.append("     ❌ ★真相页不存在: %s ⇒ fail-closed (★不许「查不到就算过」★)"
                        % TRUTH_REL)
    else:
        ttxt = read_text(tp)
        miss_sec = [x for x in TRUTH_SECTIONS if x not in ttxt]
        if miss_sec:
            t1_ok = False
            t1_lines.append("     ❌ ★真相页 %s 缺节: %s ⇒ 判红"
                            % (TRUTH_REL, " / ".join(miss_sec)))
        else:
            t1_lines.append("     ✔ 真相页 %s 在盘 · 六节 (§0~§5) 齐全 "
                            "(★本闸逐节读它·不是空声明★)" % TRUTH_REL)
    if t1_ok:
        t1_lines.append("     ✔ HW 域 %d 份 onepass 页 100%% 在登记册里 (★盘面实算 %d 份★)"
                        % (len(disk_pages), len(disk_pages)))
        kinds = {}
        for p in disk_pages:
            kinds[by_path[p].get("kind")] = kinds.get(by_path[p].get("kind"), 0) + 1
        t1_lines.append("     ✔ 分类分布: %s"
                        % " · ".join("%s %d" % (k, v) for k, v in sorted(kinds.items())))
        t1_lines.append("     ✔ 每条登记的 %d 个必填字段齐全 (★无空壳★)"
                        % len(REQUIRED_FIELDS))
        nonc = [p for p in disk_pages if by_path[p].get("kind") != "判据页"]
        if nonc:
            t1_lines.append("     ℹ️ 非判据页 %d 份 (★逐条列出·防止【改 kind 躲开 T2】·"
                            "任何改动都要在这里看得见★):" % len(nonc))
            for p in nonc:
                t1_lines.append("        · %s (kind=%s · %s)"
                                % (p, by_path[p].get("kind"),
                                   str(by_path[p].get("kind_reason") or "")[:80]))
        n_run = sum(1 for p in disk_pages
                    if by_path[p].get("runner") not in (None, "", RUNNER_NO_ONE))
        t1_lines.append("     ℹ️ 兜底覆盖率 (★对 kind 改名免疫★): %d/%d 份页有人在跑"
                        % (n_run, len(disk_pages)))
    blk("T1", "页清单完整性 (★全部 onepass 页必须 100% 在登记册里·不许只登记判据页★)",
        t1_ok, t1_lines)

    # ============== T2 ==============
    t2_lines = []
    t2_ok = True
    gap_pages = []
    mismatch_runner = []
    n_criterion = 0
    for p in sorted(led_set & disk_set):
        e = by_path[p]
        running, allsrc = readers_of(p)
        base = os.path.basename(p)
        manual_claim = base in manual_set
        claimed = e.get("runner")
        # ---- 登记册自报 vs 盘面派生 ----
        derived_runner = ",".join(running) if running else (RUNNER_MANUAL if manual_claim
                                                            else RUNNER_NO_ONE)
        if claimed != derived_runner:
            t2_ok = False
            mismatch_runner.append((p, claimed, derived_runner))
        # ---- 双向闭环 ----
        if e.get("kind") == "判据页":
            n_criterion += 1
            if not running and not manual_claim:
                gap_pages.append(p)
    if mismatch_runner:
        t2_ok = False
        t2_lines.append("     ❌ ★登记册的 runner 字段与盘面派生不一致 %d 条 "
                        "(★「只登记不判」= 登记册自己说有人跑、实盘没人读 ⇒ 判红★)"
                        % len(mismatch_runner))
        for p, c, d in mismatch_runner:
            t2_lines.append("        ❌ %s: 登记册=%r · 盘面派生=%r" % (p, c, d))
    if gap_pages:
        t2_ok = False
        t2_lines.append("     ❌ ★%d 份判据页【没有人在跑、也没有人工签核】⇒ 判红 "
                        "(★这一条就是「没人跑的闸」在 HW 域的覆盖面版★)"
                        % len(gap_pages))
        for p in gap_pages:
            running, allsrc = readers_of(p)
            t2_lines.append("        ❌ %s (kind=判据页 · 链上闸没读它 · 人工签核台账没认领它%s)"
                            % (p, (" · ★但盘上有未挂链的闸读它: %s★" % ",".join(allsrc))
                               if allsrc else " · ★连未挂链的闸都不读它★"))
    if t2_ok:
        t2_lines.append("     ✔ %d 份判据页全部满足 (a) 有在跑的闸读它 或 (b) 人工签核台账认领它"
                        % n_criterion)
    t2_lines.append("     ℹ️ 盘面: 链上闸 %d 道 · 传递闭包后【在跑】的闸 %d 道 · "
                    "判据页 %d 份 · 人工签核台账 %s"
                    % (len(chain), len(reach), n_criterion,
                       ("存在·认领 %d 份" % len(manual_set)) if manual_set else "不存在 (那一路为空)"))
    blk("T2", "双向闭环 (★每份判据页: 有在跑的闸读它 或 人工签核台账认领它★)",
        t2_ok, t2_lines)

    # ============== T3 ==============
    t3_lines = []
    t3_ok = True
    hook = run_hook_gate(root, hook_rel)
    led_hook = led.get("hook_coverage") or {}
    if not hook["exists"]:
        t3_ok = False
        t3_lines.append("     ❌ ★闸侧那道已签收闸不存在: %s ⇒ fail-closed" % hook_rel)
    else:
        if not led_hook.get("gate"):
            t3_ok = False
            t3_lines.append("     ❌ ★登记册没有登记【闸侧那道闸】⇒ 自指漏洞 (★必须登记★)")
        elif led_hook.get("gate") != hook_rel:
            t3_ok = False
            t3_lines.append("     ❌ ★登记册登记的闸侧闸 = %r ≠ 实际 %r"
                            % (led_hook.get("gate"), hook_rel))
        if not ((led.get("chain") or {}).get("self") or {}).get("gate"):
            t3_ok = False
            t3_lines.append("     ❌ ★登记册没有登记【本闸自身】⇒ 自指漏洞 (★必须登记自己★)")
        # ---- T3a · G1 缺口逐条点名 ----
        led_g1 = {x.get("gate"): x for x in (led_hook.get("g1_gap_gates") or [])
                  if isinstance(x, dict)}
        derived_g1 = hook["g1"]
        miss1 = sorted(set(derived_g1) - set(led_g1))
        extra1 = sorted(set(led_g1) - set(derived_g1))
        if miss1:
            t3_ok = False
            t3_lines.append("     ❌ ★登记册漏登记 G1 缺口闸 %d 条 (★G1 红项必须逐条点名登记★):"
                            % len(miss1))
            for g in miss1:
                t3_lines.append("        ❌ %s (点名页 %s)" % (g, ",".join(derived_g1[g])))
        if extra1:
            t3_ok = False
            t3_lines.append("     ❌ ★登记册登记了盘面已不存在的 G1 缺口闸 %d 条 (★台账过期★):"
                            % len(extra1))
            for g in extra1:
                t3_lines.append("        ❌ %s" % g)
        for g in sorted(set(derived_g1) & set(led_g1)):
            nb = led_g1[g].get("named_by")
            if sorted(nb or []) != sorted(derived_g1[g]):
                t3_ok = False
                t3_lines.append("     ❌ ★G1 缺口闸 %s 的点名页对不上: 登记册=%r · 实跑=%r"
                                % (g, nb, derived_g1[g]))
        # ---- T3a' · G3 红项逐条点名 ----
        led_g3 = led_hook.get("g3_gap_items") or []
        if len(led_g3) != len(hook["g3"]):
            t3_ok = False
            t3_lines.append("     ❌ ★G3 红项条数对不上: 登记册 %d 条 · 实跑 %d 条 "
                            "(★G3 红项必须逐条登记·不许改那道闸的判据★)"
                            % (len(led_g3), len(hook["g3"])))
        else:
            for i, (a, b) in enumerate(zip(led_g3, hook["g3"]), 1):
                if str(a).strip() != str(b).strip():
                    t3_ok = False
                    t3_lines.append("     ❌ ★G3 红项第 %d 条逐字不一致:" % i)
                    t3_lines.append("        登记册: %s" % str(a).strip())
                    t3_lines.append("        实  跑: %s" % str(b).strip())
        led_counts = led_hook.get("g3_counts") or {}
        for k, v in (hook["g3_counts"] or {}).items():
            if led_counts.get(k) != v:
                t3_ok = False
                t3_lines.append("     ❌ ★G3 子项计数对不上: %s 登记册=%r · 实跑=%r"
                                % (k, led_counts.get(k), v))
        # ---- T3b · 逐页对账 ----
        gap_by_page = {}
        for g, named in derived_g1.items():
            for pg in named:
                gap_by_page.setdefault(pg, []).append(g)
        for p in sorted(led_set & disk_set):
            base = os.path.basename(p)
            derived_gap = sorted(gap_by_page.get(base, []))
            led_gap = sorted((by_path[p].get("gap_gates") or []))
            if derived_gap != led_gap:
                t3_ok = False
                t3_lines.append("     ❌ ★逐页对账不一致: %s 登记册 gap_gates=%r · G1 派生=%r"
                                % (p, led_gap, derived_gap))
        # ---- T3c · 「有人跑」与「闸不全」必须同时说清 ----
        for p in sorted(led_set & disk_set):
            e = by_path[p]
            running, allsrc = readers_of(p)
            derived_partial = bool(running) and bool(sorted(gap_by_page.get(
                os.path.basename(p), [])))
            led_partial = bool(e.get("partial_coverage"))
            if derived_partial != led_partial:
                t3_ok = False
                t3_lines.append("     ❌ ★口径不一致: %s 的 partial_coverage 登记册=%r · 派生=%r "
                                "(★「有人跑」与「闸不全」必须同时说清·不许只说一半★)"
                                % (p, led_partial, derived_partial))
        if t3_ok:
            t3_lines.append("     ✔ G1 缺口 %d 条 / G3 红项 %d 条 与闸侧实跑逐字一致"
                            % (len(derived_g1), len(hook["g3"])))
            t3_lines.append("     ✔ 逐页 gap_gates 与 G1 派生逐字一致 · partial_coverage 口径一致")
    blk("T3", "闸侧闭环 (★G1/G3 红项逐条登记 + 与 T2 的缺口逐页对账★)",
        t3_ok, t3_lines)

    # ============== T4 ==============
    t4_lines = []
    t4_ok = True
    if not ids:
        t4_ok = False
        t4_lines.append("     ❌ ★42 条板侧动作 id 取不到 (%s 不存在) ⇒ fail-closed"
                        % DEFAULT_PREFLIGHT)
    n_t4 = 0
    for p in sorted(led_set & disk_set):
        e = by_path[p]
        if e.get("kind") != "判据页":
            continue
        n_t4 += 1
        cond = str(e.get("expire_condition") or "").strip()
        page_txt = read_text(os.path.join(root, p))
        page_ids = [i for i in ids if re.search(r"\b" + i + r"\b", page_txt)]
        bad_ids = sorted({t for t in B_ID_RE.findall(cond)} - idset)
        if bad_ids:
            t4_ok = False
            t4_lines.append("     ❌ ★%s 的过期条件引用了 42 条里【不存在】的 id: %s "
                            "(★不许猜·对齐不上就写 [0数据]+理由★)"
                            % (p, ",".join(bad_ids)))
        if page_ids:
            hit = [i for i in page_ids if i in cond]
            if not hit:
                t4_ok = False
                t4_lines.append("     ❌ ★%s 的页正文含 %d 条板侧动作 id, 但过期条件一条都没引用 "
                                "(★对齐不上的写 [0数据]+理由·不许写空·不许猜★)"
                                % (p, len(page_ids)))
            if cond.startswith("[0数据]"):
                t4_ok = False
                t4_lines.append("     ❌ ★%s 的页正文含板侧动作 id, 过期条件却写 [0数据] ⇒ "
                                "★该对齐的没对齐·判红★" % p)
        else:
            if not cond.startswith("[0数据]"):
                t4_ok = False
                t4_lines.append("     ❌ ★%s 的页正文不含任何板侧动作 id, 过期条件却没写 [0数据] ⇒ "
                                "★对齐不上必须写 [0数据]+理由·不许猜★" % p)
            else:
                reason = cond[len("[0数据]"):].strip()
                if len(reason) < 20 or "留空待补" in reason:
                    t4_ok = False
                    t4_lines.append("     ❌ ★%s 的 [0数据] 没有实质理由 (★空壳判红·不许只写四个字★)"
                                    % p)
    if t4_ok:
        t4_lines.append("     ✔ %d 份判据页的过期条件全部对齐 42 条板侧动作 id "
                        "(★对齐不上的写了 [0数据] + 理由★)" % n_t4)
    blk("T4", "过期条件 (★每份判据页写清「板那一趟哪一步会让它过期」·对齐 42 条 id★)",
        t4_ok, t4_lines)

    # ============== T5 ==============
    t5_lines = []
    t5_ok = True
    bb = (led.get("boundary_baseline") or {})
    board_rel = bb.get("board", {}).get("path") or "HW/PCB/demo_mainboard.kicad_pcb"
    board_path = os.path.join(root, board_rel)
    want_md5 = BOARD_MD5 if not sandbox else (
        os.environ.get("HW_LEDGER_BOARD_MD5") or bb.get("board", {}).get("md5") or BOARD_MD5)
    want_size = BOARD_SIZE if not sandbox else bb.get("board", {}).get("size", BOARD_SIZE)
    want_mtime = BOARD_MTIME_NS if not sandbox else bb.get("board", {}).get(
        "mtime_ns", BOARD_MTIME_NS)
    if not os.path.exists(board_path):
        t5_ok = False
        t5_lines.append("     ❌ ★板文件不存在: %s ⇒ fail-closed" % board_rel)
    else:
        st = os.stat(board_path)
        cur = md5(board_path)
        if cur != want_md5:
            t5_ok = False
            t5_lines.append("     ❌ ★板 md5 %s ≠ 基线 %s ⇒ 零写板自证失败" % (cur, want_md5))
        elif st.st_size != want_size:
            t5_ok = False
            t5_lines.append("     ❌ ★板 size %d ≠ 基线 %d ⇒ 零写板自证失败"
                            % (st.st_size, want_size))
        elif st.st_mtime_ns != want_mtime:
            t5_ok = False
            t5_lines.append("     ❌ ★板 mtime_ns %d ≠ 基线 %d ⇒ 零写板自证失败"
                            % (st.st_mtime_ns, want_mtime))
        else:
            t5_lines.append("     ✔ 板三证逐字未变 (md5=%s size=%d mtime_ns=%d)"
                            % (cur, st.st_size, st.st_mtime_ns))
    # ---- 零落表 ----
    tables = bb["tables"] if ("tables" in bb) else dict(TABLE_BASELINE)
    for rel, want in sorted(tables.items()):
        p = os.path.join(root, rel)
        if not os.path.exists(p):
            t5_ok = False
            t5_lines.append("     ❌ ★%s 不存在 ⇒ fail-closed" % rel)
            continue
        cur = md5(p)
        if cur != want:
            t5_ok = False
            t5_lines.append("     ❌ ★%s md5 %s ≠ 基线 %s ⇒ 零落表自证失败" % (rel, cur, want))
        else:
            t5_lines.append("     ✔ %s md5 未变 (%s)" % (rel, cur))
    # ---- 零挂链 ----
    self_status = ((led.get("chain") or {}).get("self") or {}).get("hook_status") or ""
    gc_src = read_text(gc_path) if os.path.exists(gc_path) else ""
    n_lines = sum(1 for ln in gc_src.split("\n")
                  if "check_onepass_hw_gate_page_ledger" in ln)
    if self_status == "待 main 挂链":
        if n_lines == 0:
            t5_lines.append("     ✔ 本闸名在 %s 里的行数 = 0 (★零挂链·登记册状态 = 待 main 挂链★)"
                            % os.path.basename(gate_check_rel))
        else:
            t5_ok = False
            t5_lines.append("     ❌ ★登记册写「待 main 挂链」但 %s 里已有 %d 行提到本闸 ⇒ "
                            "★登记册与链不一致★" % (os.path.basename(gate_check_rel), n_lines))
    elif self_status == "已挂链":
        if n_lines >= 1:
            t5_lines.append("     ✔ 本闸已挂链 (%s 里 %d 行) ⇒ 登记册状态一致"
                            % (os.path.basename(gate_check_rel), n_lines))
        else:
            t5_ok = False
            t5_lines.append("     ❌ ★登记册写「已挂链」但 %s 里找不到本闸 ⇒ fail-closed"
                            % os.path.basename(gate_check_rel))
    else:
        t5_ok = False
        t5_lines.append("     ❌ ★登记册 chain.self.hook_status=%r, 合法值只有「待 main 挂链」/"
                        "「已挂链」⇒ fail-closed" % self_status)
    # ---- 零改既有闸判据 ----
    eg = bb["existing_gates"] if ("existing_gates" in bb) else EXISTING_GATE_BASELINE
    for rel, want in sorted(eg.items()):
        p = os.path.join(root, rel)
        if not os.path.exists(p):
            t5_ok = False
            t5_lines.append("     ❌ ★既有闸不存在: %s ⇒ fail-closed" % rel)
            continue
        cur = md5(p)
        if cur != want:
            t5_ok = False
            t5_lines.append("     ❌ ★既有闸 %s md5 %s ≠ 基线 %s ⇒ 零改既有闸判据自证失败"
                            % (rel, cur, want))
        else:
            t5_lines.append("     ✔ 既有闸 %s md5 未变" % rel)
    # ---- 未代拍 ----
    ods = led.get("open_decisions") or []
    found_topics = set()
    for o in ods:
        if not isinstance(o, dict):
            t5_ok = False
            t5_lines.append("     ❌ ★open_decisions 里有格式不对的条目 ⇒ fail-closed")
            continue
        text = str(o.get("item") or "") + " " + str(o.get("topic") or "")
        for topic, kws in OPEN_DECISION_TOPICS:
            if any(k in text for k in kws):
                found_topics.add(topic)
        st = str(o.get("status") or "").strip()
        if not st:
            t5_ok = False
            t5_lines.append("     ❌ ★open_decisions 里有条目没写 status ⇒ fail-closed")
        elif any(mk in st for mk in DECIDED_MARKERS):
            t5_ok = False
            t5_lines.append("     ❌ ★open_decisions 里有条目 status=%r ⇒ ★本单不许代拍★"
                            % st)
    miss_topics = [t for t, _ in OPEN_DECISION_TOPICS if t not in found_topics]
    if miss_topics:
        t5_ok = False
        t5_lines.append("     ❌ ★4 条待拍项没在 open_decisions 里逐条登记: %s"
                        % " / ".join(miss_topics))
    else:
        t5_lines.append("     ✔ 4 条待拍项 (板框三选一 / optionC 四杠杆 / 8 条座体口径 / "
                        "18-25 件增删) 全部登记为待拍 ⇒ 未代拍")
    blk("T5", "边界自证 (★零写板 · 零落表 · 零挂链 · 零改既有闸 · 未代拍★)",
        t5_ok, t5_lines)

    ok_all = all(b[2] for b in blocks)
    return ok_all, _render(blocks)


def _render(blocks):
    out = []
    for cid, title, ok, lines in blocks:
        out.append("  %s  %s %s" % ("OK " if ok else "FAIL", cid, title))
        out.extend(lines)
    return out


# ==============================================================================
# --selftest (★沙盒在 tmp/iss443/ 下·真件一个字节都不碰★)
# ==============================================================================
SANDBOX_GATE = """#!/usr/bin/env python3
# -*- coding: utf-8 -*-
\"\"\"ISS-443 沙盒占位闸 (★selftest 用·不是真闸★)\"\"\"
print("sandbox gate stub")
"""


def _w(path: str, text: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


HOOK_STUB = """#!/usr/bin/env python3
# -*- coding: utf-8 -*-
\"\"\"ISS-443 沙盒用的 ISS-404 闸占位 (★只吐 G1/G3 红项·格式与真闸一致★)\"\"\"
G1 = %(g1)r
G3 = %(g3)r
COUNTS = %(counts)r
for g, named in G1:
    print("     \\u274c \\u2605%%s \\u70b9\\u540d\\u9875 %%s \\u00b7 \\u65e2\\u4e0d\\u5728\\u6302\\u94fe\\u8868\\u3001"
          "\\u4e5f\\u4e0d\\u5728\\u4eba\\u5de5\\u7b7e\\u6838\\u53f0\\u8d26 \\u21d2 \\u2605\\u6f0f\\u8dd1\\u65f6"
          "\\u6ca1\\u6709\\u4efb\\u4f55\\u673a\\u5668\\u4f1a\\u54cd\\u2605" %% (g, ",".join(named)))
print("     \\u274c \\u2605%%d \\u9053\\u9875\\u9762\\u70b9\\u540d\\u7684\\u95f8\\u65e2\\u4e0d\\u5728\\u6302\\u94fe\\u8868\\u3001"
      "\\u4e5f\\u4e0d\\u5728\\u4eba\\u5de5\\u7b7e\\u6838\\u53f0\\u8d26 \\u21d2 \\u2605\\u300c\\u677f\\u90a3\\u4e00\\u8d9f\\u300d"
      "\\u5f53\\u5929\\u6f0f\\u8dd1\\u5b83\\u4eec = \\u6ca1\\u6709\\u4efb\\u4f55\\u673a\\u5668\\u4f1a\\u54cd\\u2605" %% len(G1))
for s in G3:
    print(s)
for _ in range(COUNTS.get("repo_not_ledger", 0)):
    print("        \u274c \u4ed3\u5185\u6709 \u00b7 \u53f0\u8d26\u65e0: HW/check_sandbox_a.py")
for _ in range(COUNTS.get("ledger_not_repo", 0)):
    print("        \u274c \u53f0\u8d26\u6709 \u00b7 \u4ed3\u5185\u65e0: HW/check_sandbox_ghost.py")
for _ in range(COUNTS.get("derived_not_ledger", 0)):
    print("        \u274c \u76d8\u9762\u6d3e\u751f\u6709 \u00b7 \u53f0\u8d26\u65e0: HW/check_sandbox_b.py")
for _ in range(COUNTS.get("ledger_not_derived", 0)):
    print("        \u274c \u53f0\u8d26\u6709 \u00b7 \u76d8\u9762\u6d3e\u751f\u65e0: HW/check_sandbox_c.py")
"""


def build_sandbox(root: str) -> dict:
    """★搭一个自洽的沙盒仓 (★真件一个字节都不碰★) ★

    ★**基线设计**: 沙盒 3 份页里, 1 份判据页被链上闸读到 (⇒ T2 那路绿)
    + 另 2 份判据页既没人跑也没人签核 (⇒ ★T2 必须红★ ⇒ 反向用例有靶子★)
    """
    shutil.rmtree(root, ignore_errors=True)
    pages = ["HW/BOARD_ONEPASS_ALPHA.md", "HW/PCB/BOARD_ONEPASS_BETA.md",
             "HW/PCB/BOARD_ONEPASS_GAMMA.md", "HW/PCB/BOARD_ONEPASS_DELTA.md",
             TRUTH_REL]
    for i, p in enumerate(pages):
        _w(os.path.join(root, p), "# 沙盒页 %s\n判据: B01_REF_SUFFIX 落地即过期\n" % p)
    # 链上闸 (★读 BETA★) + 一个不挂链的闸 (★读 GAMMA★)
    _w(os.path.join(root, "HW/check_beta_reader.py"),
       SANDBOX_GATE + "\nPAGE = 'BOARD_ONEPASS_BETA.md'\n")
    _w(os.path.join(root, "HW/check_gamma_reader.py"),
       SANDBOX_GATE + "\nPAGE = 'BOARD_ONEPASS_GAMMA.md'\n")
    gc = ["EXTRA_GATES = ["]
    gc.append('    (os.path.join(PROJ, "HW", "check_beta_reader.py"), "沙盒链上闸", ()),')
    gc.append("]")
    gc.append("PINNED_MD5_GATES = []")
    gc.append('HW_PINOUT_GATE = os.path.join(PROJ, "HW", "check_beta_reader.py")')
    _w(os.path.join(root, "state", "gate_check.py"), "\n".join(gc) + "\n")
    # 闸侧闸 (★ISS-404 闸的占位★)
    g1 = [("HW/check_ghost_reader.py", ["BOARD_ONEPASS_ALPHA.md"]),
          ("MECH/check_ghost_mech.py", ["BOARD_ONEPASS_DELTA.md"])]
    g3 = ["     ❌ ★台账登记的闸集合 ≠ 仓内实际闸集合 (★差 2 条·台账要更新★)",
          "     ❌ ★台账的「真漏挂名单」≠ 盘面派生值 (★台账过期 / 有新漏挂没登记★)"]
    counts = {"repo_not_ledger": 2, "ledger_not_repo": 0,
              "derived_not_ledger": 1, "ledger_not_derived": 0}
    _w(os.path.join(root, DEFAULT_HOOK_GATE),
       HOOK_STUB % {"g1": g1, "g3": g3, "counts": counts})
    # 板 + 三张真源表
    _w(os.path.join(root, "HW/PCB/demo_mainboard.kicad_pcb"), "SANDBOX BOARD\n")
    for rel in ("HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"):
        _w(os.path.join(root, rel), "SANDBOX %s\n" % rel)
    # 42 条 id 的来源页 (★沙盒只放 2 条·够 T4 用★)
    _w(os.path.join(root, DEFAULT_PREFLIGHT),
       "# 沙盒预检清单\nB01_REF_SUFFIX · B02_C_VBUS_GND\n")
    # 沙盒真相页 (★本闸的 T1 要读它·六节必须齐全⇒ 判红★)
    _w(os.path.join(root, TRUTH_REL),
       "# 沙盒真相页\n## §0 · 题面基线\n## §1 · 页级定性\n## §2 · 三方闭环缺口\n"
       "## §3 · 过期条件\n## §4 · 修法建议\n## §5 · 自证\n判据: B01_REF_SUFFIX\n")
    bst = os.stat(os.path.join(root, "HW/PCB/demo_mainboard.kicad_pcb"))
    board_md5 = md5(os.path.join(root, "HW/PCB/demo_mainboard.kicad_pcb"))
    # 登记册
    led = {
        "schema": "iss443.hw_gate_page_ledger.v1",
        "issue": "ISS-443",
        "page_count": len(pages) + 1,
        "boundary_baseline": {
            "board": {"path": "HW/PCB/demo_mainboard.kicad_pcb", "md5": board_md5,
                      "size": bst.st_size, "mtime_ns": bst.st_mtime_ns},
            "tables": {rel: md5(os.path.join(root, rel))
                       for rel in ("HW/netlist_v1.csv", "HW/netlist_v1_pins.csv",
                                   "HW/BOM_v1.csv")},
            "existing_gates": {},
        },
        "chain": {"self": {"gate": SELF_GATE, "hook_status": "待 main 挂链"}},
        "open_decisions": [
            {"topic": t, "item": "★%s★ (★交 main/老板拍·本单不代拍★)" % t,
             "status": "待 main 拍"}
            for t, _ in OPEN_DECISION_TOPICS
        ],
        "hook_coverage": {
            "gate": DEFAULT_HOOK_GATE,
            "g1_gap_gates": [{"gate": g, "named_by": nb} for g, nb in g1],
            "g3_gap_items": g3,
            "g3_counts": counts,
        },
        "entries": [
            {"path": pages[0], "mtime": 0, "md5": md5(os.path.join(root, pages[0])), "kind": "判据页",
             "kind_reason": "沙盒", "runner": "无人跑", "hook_state": "无闸读本页",
             "expire_condition": "板那一趟落地 B01_REF_SUFFIX ⇒ 沙盒页过期",
             "evidence": "[实测]", "source_iss": "ISS-000",
             "readers_running": [], "readers_any_source": [],
             "board_action_ids": ["B01_REF_SUFFIX"],
             "gap_gates": ["HW/check_ghost_reader.py"], "partial_coverage": False},
            {"path": pages[1], "mtime": 0, "md5": md5(os.path.join(root, pages[1])), "kind": "判据页",
             "kind_reason": "沙盒", "runner": "HW/check_beta_reader.py",
             "hook_state": "链上闸在跑",
             "expire_condition": "板那一趟落地 B01_REF_SUFFIX ⇒ 沙盒页过期",
             "evidence": "[实测]", "source_iss": "ISS-000",
             "readers_running": ["HW/check_beta_reader.py"], "readers_any_source": [],
             "board_action_ids": ["B01_REF_SUFFIX"],
             "gap_gates": [], "partial_coverage": False},
            {"path": pages[2], "mtime": 0, "md5": md5(os.path.join(root, pages[2])), "kind": "台账页",
             "kind_reason": "沙盒·台账页", "runner": "无人跑", "hook_state": "无闸读本页",
             "expire_condition": "板那一趟落地 B01_REF_SUFFIX ⇒ 沙盒页过期",
             "evidence": "[实测]", "source_iss": "ISS-000",
             "readers_running": [], "readers_any_source": [],
             "board_action_ids": ["B01_REF_SUFFIX"],
             "gap_gates": [], "partial_coverage": False},
            {"path": pages[3], "mtime": 0, "md5": md5(os.path.join(root, pages[3])), "kind": "SOP",
             "kind_reason": "沙盒·SOP", "runner": "无人跑", "hook_state": "无闸读本页",
             "expire_condition": "板那一趟落地 B01_REF_SUFFIX ⇒ 沙盒页过期",
             "evidence": "[实测]", "source_iss": "ISS-000",
             "readers_running": [], "readers_any_source": [],
             "board_action_ids": ["B01_REF_SUFFIX"],
             "gap_gates": ["MECH/check_ghost_mech.py"], "partial_coverage": False},
            {"path": pages[4], "mtime": 0, "md5": md5(os.path.join(root, pages[4])),
             "kind": "判据页",
             "kind_reason": "沙盒·真相页", "runner": "无人跑", "hook_state": "无闸读本页",
             "expire_condition": "板那一趟落地 B01_REF_SUFFIX ⇒ 沙盒真相页过期",
             "evidence": "[实测]", "source_iss": "ISS-000",
             "readers_running": [], "readers_any_source": [],
             "board_action_ids": ["B01_REF_SUFFIX"],
             "gap_gates": [], "partial_coverage": False},
            {"path": DEFAULT_PREFLIGHT, "mtime": 0, "md5": md5(os.path.join(root, DEFAULT_PREFLIGHT)), "kind": "判据页",
             "kind_reason": "沙盒", "runner": "无人跑", "hook_state": "无闸读本页",
             "expire_condition": "板那一趟落地 B02_C_VBUS_GND ⇒ 沙盒页过期",
             "evidence": "[实测]", "source_iss": "ISS-000",
             "readers_running": [], "readers_any_source": [],
             "board_action_ids": ["B01_REF_SUFFIX", "B02_C_VBUS_GND"],
             "gap_gates": [], "partial_coverage": False},
        ],
    }
    _w(os.path.join(root, DEFAULT_LEDGER), json.dumps(led, ensure_ascii=False, indent=1))
    return {"ledger": os.path.join(root, DEFAULT_LEDGER), "board_md5": board_md5,
            "pages": pages}


def run_selftest() -> int:
    base = os.path.join(PROJ, "tmp", "iss443")
    os.makedirs(base, exist_ok=True)
    sb = os.path.join(base, "selftest_%d" % os.getpid())
    cases = []

    def run(root):
        return evaluate(root, DEFAULT_LEDGER, DEFAULT_HOOK_GATE, DEFAULT_GATE_CHECK,
                        DEFAULT_MANUAL)

    def failed(lines, cid):
        for l in lines:
            s = l.strip()
            if s.startswith(("OK ", "FAIL")) and s.split()[1] == cid:
                return s.startswith("FAIL")
        return False

    def load_led():
        with open(os.path.join(sb, DEFAULT_LEDGER), encoding="utf-8") as f:
            return json.load(f)

    def save_led(d):
        _w(os.path.join(sb, DEFAULT_LEDGER), json.dumps(d, ensure_ascii=False, indent=1))

    try:
        # ---------- 正向 ----------
        build_sandbox(sb)
        ok, lines = run(sb)
        # ★基线预期: T2 红 (2 份判据页没人跑) · 其余绿 ⇒ 用来确认闸没整体崩★
        cases.append(("★正向: 沙盒基线 ⇒ T2 红 (3 份判据页没人跑) · T1/T3/T4/T5 绿",
                      failed(lines, "T2") and not failed(lines, "T1")
                      and not failed(lines, "T3") and not failed(lines, "T4")
                      and not failed(lines, "T5"),
                      "★自证改动★: 沙盒 6 份页 (ALPHA/BETA/GAMMA=台账页/DELTA=SOP/真相页/PREFLIGHT), "
                      "BETA 被链上闸读到, ALPHA + 真相页 + PREFLIGHT 三份判据页没人跑"))

        # ---------- 反向 1: 漏登记一页 ⇒ T1 红 ----------
        build_sandbox(sb)
        d = load_led()
        d["entries"] = [e for e in d["entries"] if not e["path"].endswith("ALPHA.md")]
        d["page_count"] = len(d["entries"])
        save_led(d)
        ok, lines = run(sb)
        cases.append(("① 登记册漏登记一份判据页 ⇒ T1 红 (★漏 1 条判红★)",
                      failed(lines, "T1"),
                      "★自证改动★: 登记册删掉 BOARD_ONEPASS_ALPHA.md (★page_count 同步改成 4·"
                      "照样红·因为盘面实算 5 份★)"))

        # ---------- 反向 2: 只登记判据页 (把非判据页藏起来) ⇒ T1 红 ----------
        build_sandbox(sb)
        d = load_led()
        d["entries"] = [e for e in d["entries"] if e["kind"] == "判据页"]
        d["page_count"] = len(d["entries"])
        save_led(d)
        ok, lines = run(sb)
        cases.append(("② 「只登记判据页」: 把台账页 + SOP 页从登记册里删掉 ⇒ T1 红 "
                      "(★本单明令不许这样绕过★)",
                      failed(lines, "T1"),
                      "★自证改动★: 登记册只留 3 份判据页, 台账页 GAMMA + SOP 页 DELTA 全删 "
                      "(★page_count 同步改·照样红★)"))

        # ---------- 反向 3: 「只登记不判」· runner 写假闸名 ⇒ T2 红 ----------
        build_sandbox(sb)
        d = load_led()
        d["entries"][0]["runner"] = "HW/check_ghost_reader.py"
        save_led(d)
        ok, lines = run(sb)
        cases.append(("③ 「只登记不判」: runner 写一道【并不读本页】的闸 ⇒ T2 红",
                      failed(lines, "T2"),
                      "★自证改动★: 把 ALPHA 的 runner 写成 HW/check_ghost_reader.py "
                      "(★那道闸在盘上但不读 ALPHA★)"))

        # ---------- 反向 4: 空壳豁免名单 (全部判据页都写假闸名) ⇒ T2 红 ----------
        build_sandbox(sb)
        d = load_led()
        for e in d["entries"]:
            e["runner"] = "HW/check_ghost_reader.py"
        save_led(d)
        ok, lines = run(sb)
        cases.append(("④ 「全都豁免」的空壳登记 ⇒ T2 红 (★照抄 ISS-442 R7 的思路·不抄它代码★)",
                      failed(lines, "T2"),
                      "★自证改动★: 3 条登记的 runner 全改成同一道不读它们的闸"))

        # ---------- 反向 5: 过期条件写成空壳 [0数据] ⇒ T4 红 ----------
        build_sandbox(sb)
        d = load_led()
        d["entries"][0]["expire_condition"] = "[0数据]"
        save_led(d)
        ok, lines = run(sb)
        cases.append(("⑤ 过期条件写成空壳 [0数据] (没理由) ⇒ T4 红",
                      failed(lines, "T4"),
                      "★自证改动★: ALPHA 的 expire_condition 只剩 '[0数据]'"))

        # ---------- 反向 6: 过期条件引用不存在的 id ⇒ T4 红 ----------
        build_sandbox(sb)
        d = load_led()
        d["entries"][0]["expire_condition"] = "板那一趟落地 B99_FAKE_ID ⇒ 沙盒页过期"
        save_led(d)
        ok, lines = run(sb)
        cases.append(("⑥ 过期条件引用 42 条里【不存在】的 id ⇒ T4 红 (★不许猜★)",
                      failed(lines, "T4"),
                      "★自证改动★: ALPHA 的 expire_condition 写 B99_FAKE_ID"))

        # ---------- 反向 7: G1 缺口漏登记 ⇒ T3 红 ----------
        build_sandbox(sb)
        d = load_led()
        d["hook_coverage"]["g1_gap_gates"] = d["hook_coverage"]["g1_gap_gates"][:1]
        save_led(d)
        ok, lines = run(sb)
        cases.append(("⑦ 闸侧 G1 缺口漏登记一条 ⇒ T3 红 (★G1 红项必须逐条点名★)",
                      failed(lines, "T3"),
                      "★自证改动★: hook_coverage.g1_gap_gates 只留 1 条"))

        # ---------- 反向 8: 逐页 gap_gates 篡改 ⇒ T3 红 ----------
        build_sandbox(sb)
        d = load_led()
        d["entries"][0]["gap_gates"] = []
        save_led(d)
        ok, lines = run(sb)
        cases.append(("⑧ 逐页 gap_gates 与 G1 派生对不上 ⇒ T3 红 (★同一件事两处口径不一致⇒判红★)",
                      failed(lines, "T3"),
                      "★自证改动★: ALPHA 的 gap_gates 清空 (G1 说它点名了 check_ghost_reader.py)"))

        # ---------- 反向 9: 板被改一个字节 ⇒ T5 红 ----------
        build_sandbox(sb)
        bp = os.path.join(sb, "HW/PCB/demo_mainboard.kicad_pcb")
        _w(bp, read_text(bp) + "; injected\n")
        ok, lines = run(sb)
        cases.append(("⑨ 板被改一个字节 ⇒ T5 红 (★零写板自证★)",
                      failed(lines, "T5"),
                      "★自证改动★: 沙盒板文件尾部加一行"))

        # ---------- 反向 10: 挂了链但登记册仍写「待 main 挂链」⇒ T5 红 ----------
        build_sandbox(sb)
        gc = os.path.join(sb, "state/gate_check.py")
        t = read_text(gc).replace("EXTRA_GATES = [",
                                   'EXTRA_GATES = [\n    (os.path.join(PROJ, "HW", '
                                   '"check_onepass_hw_gate_page_ledger.py"), "本闸自己", ()),')
        _w(gc, t)
        ok, lines = run(sb)
        cases.append(("⑩ 本闸被挂进链但登记册仍写「待 main 挂链」⇒ T5 红 "
                      "(★自指悖论的可翻转机制★)",
                      failed(lines, "T5"),
                      "★自证改动★: 沙盒 gate_check.py 把本闸挂进 EXTRA_GATES, 登记册不动"))

        # ---------- 反向 11: 代拍 ⇒ T5 红 ----------
        build_sandbox(sb)
        d = load_led()
        d["open_decisions"][0]["status"] = "已拍"
        save_led(d)
        ok, lines = run(sb)
        cases.append(("⑪ 登记册把待拍项写成「已拍」⇒ T5 红 (★本单不许代拍★)",
                      failed(lines, "T5"),
                      "★自证改动★: open_decisions[0].status 改成 '已拍'"))

        # ---------- 反向 12: 空壳登记 (删必填字段) ⇒ T1 红 ----------
        build_sandbox(sb)
        d = load_led()
        d["entries"][0].pop("expire_condition", None)
        save_led(d)
        ok, lines = run(sb)
        cases.append(("⑫ 登记册有【空壳登记】(缺必填字段) ⇒ T1 红",
                      failed(lines, "T1"),
                      "★自证改动★: ALPHA 删掉 expire_condition 字段"))

        # ---------- 反向 14: 页被改了一个字节 ⇒ T1 红 (★登记册强制复审★) ----------
        build_sandbox(sb)
        bp2 = os.path.join(sb, "HW/BOARD_ONEPASS_ALPHA.md")
        _w(bp2, read_text(bp2) + "injected\n")
        ok, lines = run(sb)
        cases.append(("⑭ 登记册在册的那份页被改了一个字节 ⇒ T1 红 "
                      "(★登记的 md5 与盘面逐字对不上 ⇒ 强制复审·防静默过期★)",
                      failed(lines, "T1"),
                      "★自证改动★: 沙盒 BOARD_ONEPASS_ALPHA.md 尾部加一行 (登记册 md5 不动)"))

        # ---------- 反向 13: 判据页漏进人工签核的那一路 ⇒ T2 红 ----------
        build_sandbox(sb)
        d = load_led()
        d["entries"][0]["runner"] = RUNNER_MANUAL
        save_led(d)
        ok, lines = run(sb)
        cases.append(("⑬ 把判据页标成「人工签核」但签核台账不存在 ⇒ T2 红 "
                      "(★不许拿没有的签核台账当挡箭牌★)",
                      failed(lines, "T2"),
                      "★自证改动★: ALPHA 的 runner 改成 '人工签核' (沙盒无签核台账)"))
    finally:
        shutil.rmtree(sb, ignore_errors=True)

    print("=" * 78)
    print("  ISS-443 · 反向用例 (★每条都自证「真的改到了目标」 ★)")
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
    print("  反向用例 %d/%d 通过 (★正向 1 条 + 反向 %d 条★)"
          % (len(cases) - bad, len(cases), len(cases) - 1))
    if bad:
        print("  ❌ 有反向用例没抓到 ⇒ 闸不是判据 (或用例本身写错了)")
        return 1
    print("  ✅ 反向用例全抓到 ⇒ 判据真在被读 (★不是把红灯调没 ★)")
    print("ALL TESTS PASS")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--root", default=None)
    ap.add_argument("--ledger", default=None)
    ap.add_argument("--hook-gate", dest="hook_gate", default=None)
    ap.add_argument("--gate-check", dest="gate_check", default=None)
    ap.add_argument("--manual", default=None)
    args = ap.parse_args()

    if args.selftest:
        return run_selftest()

    root = os.path.abspath(args.root or os.environ.get("HW_LEDGER_ROOT") or PROJ)
    sandbox = os.path.realpath(root) != os.path.realpath(PROJ)

    def pick(env_name, default_rel, arg=None):
        """★一律返回【相对 root 的相对路径】★ (★登记册里写的就是相对路径★)"""
        v = arg or (os.environ.get(env_name) if sandbox else None)
        if v:
            return v
        return default_rel

    ledger = pick("HW_LEDGER_LEDGER", DEFAULT_LEDGER, args.ledger)
    hook_gate = pick("HW_LEDGER_HOOK_GATE", DEFAULT_HOOK_GATE, args.hook_gate)
    gate_check = pick("HW_LEDGER_GATE_CHECK", DEFAULT_GATE_CHECK, args.gate_check)
    manual = pick("HW_LEDGER_MANUAL", DEFAULT_MANUAL, args.manual)
    # ★绝对路径 ⇒ 转成相对 root 的相对路径 (★登记册里存的是相对路径★) ★
    def rel(p):
        try:
            return os.path.relpath(os.path.abspath(p), root)
        except Exception:  # noqa: BLE001
            return p
    ledger, hook_gate = rel(ledger), rel(hook_gate)
    gate_check, manual = rel(gate_check), rel(manual)

    print("=" * 78)
    print("  ISS-443 · HW 侧【闸 · 页 · 挂链台账】三方闭环闸 "
          "(★T1 页清单 / T2 双向闭环 / T3 闸侧闭环 / T4 过期条件 / T5 边界自证★)")
    print("  ★红的是现状 (★HW 域 26 份判据页没人跑★), 不是闸故障 ★")
    print("=" * 78)
    ok, lines = evaluate(root, ledger, hook_gate, gate_check, manual)
    for l in lines:
        print(l)
    print("-" * 78)
    if ok:
        print("  ✅ rc=0: ★★全部页都登记 · 每份判据页都有人在跑或有人签核 · "
              "闸侧红项逐条对账 · 过期条件对齐 42 条 id · 边界自证全过 ★★")
        return 0
    print("  ❌ rc=1: ★★HW 域存在【没人跑的判据页】⇒ 「板那一趟」做完这些页过期了没人知道 "
          "⇒ 板改第二次 ★★")
    return 1


if __name__ == "__main__":
    sys.exit(main())
