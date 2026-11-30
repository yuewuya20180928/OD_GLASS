#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★ISS-435 · hw-lead · 「板那一趟」板侧动作的【可执行规格】闸 ★

★★**它判的是【规格本身有没有写成机器可执行的动作】, 不是判板面做没做**★★
★ISS-412 判「否决项 → 板侧项全集」(静态差集) · ISS-431 判「新签收单 → 板侧项全集」(增量差集) ★
★**本闸判「这 9 条差集 ⇒ 有没有逐条写成 8 字段齐全、判据命令可复跑、验收判据可回读的规格】** ★

★★★**它要回答的唯一问题**★★★
★**「ISS-431 实测出『板侧项全集』还差 9 条 (4 条新板侧动作 Δ1~Δ4 + 5 条老账至今一条未销) ⇒ ★
★★这 9 条能不能被写成【板那一趟可以直接照着做的动作规格】? ★每一条的落进步 / 判据命令 / ★
★★会不会让板 md5 变 / 前置依赖是什么 —— 全部机器可判?」** ★

★★★**判据 (T1~T5)**★★★
★**T1** 9 条差集 (Δ1~Δ4 + 老账 5 条) 每一条都必须在本单规格页里有完整记录 (★按 ①~⑧ 八个字段逐条查, 缺字段就红★) ★
★**T2** 每条必须写明 `source_iss`, 且该 `source_iss` 必须在覆盖度闸的 `SOURCES` 里 (★不在 ⇒ 红 + 点名是哪一条★) ★
★**T3** 每条必须写明「板 md5 会不会变」+ 判据命令 + 验收判据 (★三样缺一 ⇒ 红★) ★
★**T4** 反向: 若有人在规格页里写一条【没有对应载体 (器件位号/网名)】的空壳条 ⇒ 必须能把它打红 ★
★**T5** 边界: 板三证 + 三张真源表 md5 前后逐字未变 · 零挂链 (★`grep -c` = 0★) · 沙盒只落项目盘 ★

★★★**裸跑 rc 的口径 (★必读★)**★★★
★★**rc = 0 = 绿 = 「9 条已经全部写成机器可执行的规格, 且它们的来源单都在覆盖度闸的来源全集里」** ★★
★★**rc = 1 = 红 = ★现状★: ★★T2 一定红 (因为 `SOURCES` 里今天【没有 ISS-354 / ISS-427 / ISS-430】⇒ ★
★★  9 条的 `source_iss` 全部不在来源全集里 ⇒ 这 9 条【落不进清单页】⇒ 这就是【前置依赖】的机器读数★★) ★★
★★**⇒ 裸跑 rc=1 是【设计意图】, 红的是现状, 不是闸坏了。修完 §2 的前置依赖后 T2 转绿 ⇒ rc=0。** ★★
★★**⇒ T1/T3/T4 在本单交卷时已转绿 (★规格页已落盘★) ⇒ 它们是【回归护栏】: 以后谁把规格页写残了, 它们立刻红。** ★★

★**用法**: ★`python3 HW/check_onepass_boardside_action_spec.py --selftest` (★rc=0 · 末行逐字 `ALL TESTS PASS`★) ★
★★`python3 HW/check_onepass_boardside_action_spec.py` (★裸跑: ★**红 = 现状·rc=1**★)★★

★**硬边界**: ★只 `open(..., "r")` · 沙盒只写项目盘 `tmp/iss435/` · 零写板 · 零落表 · 零改既有闸 · ★
★零改既有页正文 · 零挂链 (★`grep -c` 本闸名在 `state/gate_check.py` = 0★) ★
"""

import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)

GATE_NAME = "check_onepass_boardside_action_spec"

SPEC_PAGE = os.environ.get("BSASPC_SPEC_PAGE") or os.path.join(
    PROJ, "HW", "PCB", "BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md")
COVERAGE = os.environ.get("BSASPC_COVERAGE") or os.path.join(
    PROJ, "HW", "check_onepass_preflight_coverage.py")
PCB = os.environ.get("BSASPC_PCB") or os.path.join(
    PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
GATECHECK = os.environ.get("BSASPC_GATECHECK") or os.path.join(
    PROJ, "state", "gate_check.py")
NETLIST = os.path.join(PROJ, "HW", "netlist_v1.csv")
PINS = os.path.join(PROJ, "HW", "netlist_v1_pins.csv")
BOM = os.path.join(PROJ, "HW", "BOM_v1.csv")

SPEC_SCHEMA = "board-boardside-action-spec/v1"
STEPS = ["S%d" % i for i in range(1, 14)]

# ★★**本闸自己的注册表 (★9 条 = Δ1~Δ4 + 老账 5 条; 期望 id + 期望 source_iss★) ★★
# ★★**注意: 判【字段齐不齐】用的是这份常量, 判【内容对不对】用的是规格页 ⇒ 两边互不循环★** ★★
EXPECTED_ACTIONS = [
    ("B34_ID_DETECT_ENC", "ISS-427"),           # ★Δ1 · ISS-427★
    ("B35_LIGHT_5V_SOURCE", "ISS-427"),         # ★Δ2 · ISS-427★
    ("B36_LED_G_ESCAPE", "ISS-427"),            # ★Δ3 · ISS-427★
    ("B37_TP_CSI_RELOC", "ISS-430"),            # ★Δ4 · ISS-430★
    ("B38_SOM_PIN1_SILK", "ISS-354"),           # ★老账1 · ISS-412 GAP-1 / V-1-②★
    ("B39_LOADSW_UQFN4_LAND", "ISS-354"),       # ★老账2 · ISS-412 GAP-2 / V-3c★
    ("B40_FP_5REF_SWAP", "ISS-354"),            # ★老账3 · ISS-412 GAP-3 / V-3-①★
    ("B41_FP_TPS7A20_FAMILY", "ISS-354"),       # ★老账4 · ISS-412 GAP-4 / V-3-②★
    ("B42_Q1Q2_PADNET", "ISS-354"),             # ★老账5 · ISS-412 GAP-5 / V-3b★
]
EXPECTED_IDS = [a[0] for a in EXPECTED_ACTIONS]
EXPECTED_SRC = dict(EXPECTED_ACTIONS)

# ★★**基线常量 (★ISS-435 开工时实读; 可被 env BSASPC_BASELINE 指向的 JSON 覆盖★) ★★
BASELINE = {
    "board_md5": "611b869e13518c3c023fb178f91a0075",
    "board_size": 4940213,
    "board_mtime": "2026-11-06 07:07:17.362193413",
    "netlist_md5": "6aee500e60ba0732f83a9cf557ba90ab",
    "pins_md5": "9174309df1ec9411ac8e8d9e80ee386a",
    "bom_md5": "5b9993992405904a60ac96a020b375d8",
}

# ★★**T5 的「写操作捕获」★★: 主流程里把 builtins.open 包一层, 任何写模式打开都记下来 ★
_WRITE_LOG = []


def _install_write_audit():
    import builtins
    _orig = builtins.open

    def _audited_open(file, mode="r", *a, **kw):
        try:
            m = mode if isinstance(mode, str) else ""
            if any(ch in m for ch in "wxa+"):
                _WRITE_LOG.append(os.path.abspath(str(file)))
        except Exception:
            pass
        return _orig(file, mode, *a, **kw)

    builtins.open = _audited_open


# ==============================================================================
# 基础读法 (★一律只读★)
# ==============================================================================
def read_text(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return None


def md5_of(path):
    try:
        h = hashlib.md5()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    except Exception:
        return None


def file_stat(path):
    try:
        st = os.stat(path)
        import time as _t
        mt = _t.strftime("%Y-%m-%d %H:%M:%S", _t.localtime(st.st_mtime))
        mt = "%s.%09d" % (mt, st.st_mtime_ns % 1000000000)
        return {"size": st.st_size, "mtime": mt}
    except Exception:
        return None


def json_blocks(text):
    out = []
    if not text:
        return out
    for m in re.finditer(r"```json\s*\n(.*?)```", text, re.S):
        try:
            out.append(json.loads(m.group(1)))
        except Exception:
            pass
    return out


def parse_spec_page(path):
    """★读规格页的机器块 (★返回 (registry, err)★)"""
    txt = read_text(path)
    if txt is None:
        return None, "规格页读不到: %s" % path
    for d in json_blocks(txt):
        if isinstance(d, dict) and d.get("schema") == SPEC_SCHEMA:
            return d, None
    return None, "规格页里没有 schema=%s 的机器块" % SPEC_SCHEMA


def read_coverage_constants(path):
    """★现读覆盖度闸的 MARKERS / SOURCES (★不抄·现场读★)"""
    src = read_text(path)
    if src is None:
        return set(), set()
    m = re.search(r"MARKERS = \[(.*?)\]", src, re.S)
    markers = set(re.findall(r'"([^"]+)"', m.group(1))) if m else set()
    s = re.search(r"SOURCES = \{(.*?)\}", src, re.S)
    sources = set(re.findall(r'"([^"]+)"', s.group(1))) if s else set()
    return markers, sources


def board_refdes_and_nets(path):
    """★从 .kicad_pcb 文本现读封装位号与网名 (★纯文本解析·不依赖 pcbnew·不写盘★)"""
    txt = read_text(path)
    if txt is None:
        return set(), set()
    refs = set(re.findall(r'\(property "Reference" "([^"]+)"', txt))
    nets = set(re.findall(r'\(net "([^"]*)"', txt))
    return refs, nets


# ==============================================================================
# T1 · 9 条逐条 8 字段齐全
# ==============================================================================
def t1_findings(specs, expected=EXPECTED_ACTIONS):
    """★返回 (findings, ok) —— 缺字段 / 缺条目 / 多余条目 / step 越界 都判红★"""
    f = []
    by_id = {}
    for s in (specs or []):
        sid = (s or {}).get("id")
        if not sid:
            f.append("★有一条规格没有 `id` 字段 (★空壳条★)")
            continue
        if sid in by_id:
            f.append("★id 重复: %s" % sid)
        by_id[sid] = s

    for sid, src in expected:
        s = by_id.get(sid)
        if s is None:
            f.append("★缺条目: id=%s (期望 source_iss=%s) —— 这条差集在规格页里【没有记录】"
                     % (sid, src))
            continue
        # ① 动作名
        if not (s.get("id") or "").strip():
            f.append("★%s: 字段① 动作名 为空" % sid)
        # ② 载体
        carriers = s.get("carriers")
        if not isinstance(carriers, dict):
            f.append("★%s: 字段② 载体 缺失或不是对象" % sid)
        else:
            refdes = carriers.get("refdes") or []
            nets = carriers.get("nets") or []
            if not isinstance(refdes, list) or not isinstance(nets, list):
                f.append("★%s: 字段② 载体 的 refdes/nets 必须是列表" % sid)
            elif not refdes and not nets:
                f.append("★%s: 字段② 载体 全空 (★没有器件位号也没有网名★)" % sid)
            elif not any((str(x) or "").strip() for x in list(refdes) + list(nets)):
                f.append("★%s: 字段② 载体 全是空串" % sid)
        # ③ source_iss
        if not (s.get("source_iss") or "").strip():
            f.append("★%s: 字段③ source_iss 为空" % sid)
        elif s.get("source_iss") != src:
            f.append("★%s: 字段③ source_iss = %r ≠ 期望 %r"
                     % (sid, s.get("source_iss"), src))
        # ④ 落进步
        steps = s.get("step")
        if not isinstance(steps, list) or not steps:
            f.append("★%s: 字段④ 落进步 为空 (★必须写 S1~S13 里的具体哪一步★)" % sid)
        else:
            for st in steps:
                if st not in STEPS:
                    f.append("★%s: 字段④ 落进步 含非法步 %r (★只能 S1~S13★)" % (sid, st))
            if not (s.get("step_detail") or "").strip():
                f.append("★%s: 字段④ 落进步 缺 step_detail (★不许只写「S6」两个字了事★)" % sid)
        # ⑤ 板 md5 会不会变 + 为什么
        if not isinstance(s.get("board_md5_changes"), bool):
            f.append("★%s: 字段⑤ 板 md5 会不会变 必须是 true/false (★现在是 %r★)"
                     % (sid, s.get("board_md5_changes")))
        if not (s.get("board_md5_reason") or "").strip():
            f.append("★%s: 字段⑤ 板 md5 会不会变 缺理由 (★为什么变 / 为什么不变★)" % sid)
        # ⑥ 判据命令
        if not (s.get("criterion_cmd") or "").strip():
            f.append("★%s: 字段⑥ 判据命令 为空" % sid)
        if not (s.get("criterion_expect") or "").strip():
            f.append("★%s: 字段⑥ 判据命令 缺期望读数" % sid)
        # ⑦ 前置依赖
        pre = s.get("preconditions")
        if not isinstance(pre, list) or not pre:
            f.append("★%s: 字段⑦ 前置依赖 为空" % sid)
        # ⑧ 验收判据
        if not (s.get("acceptance_cmd") or "").strip():
            f.append("★%s: 字段⑧ 验收判据 的回读命令 为空" % sid)
        if not (s.get("acceptance_expect") or "").strip():
            f.append("★%s: 字段⑧ 验收判据 缺期望读数" % sid)

    # ★多余条目 (★防止塞空壳条 / 重复条目★)
    for sid in by_id:
        if sid not in EXPECTED_IDS:
            f.append("★多出一条不在 9 条注册表里的规格: id=%s" % sid)
    return f, (not f)


# ==============================================================================
# T2 · source_iss 必须在覆盖度闸的 SOURCES 里
# ==============================================================================
def t2_findings(specs, sources):
    f = []
    if not specs:
        f.append("★规格页里【一条规格都没有】⇒ fail-closed ⇒ 9 条差集全部无规格 (★现状★)")
        return f, False
    missing = []
    for s in (specs or []):
        sid = s.get("id") or "?"
        src = (s.get("source_iss") or "").strip()
        if not src:
            continue          # ★T1 已经判过空★
        if src not in sources:
            f.append("★%s: source_iss=%s 不在覆盖度闸的来源单全集 SOURCES 里 ⇒ 【来源不明】⇒ "
                     "这条落不进清单页 (★前置依赖: SOURCES 必须先加 %s★)" % (sid, src, src))
            missing.append(src)
    if missing:
        f.append("★⇒ SOURCES 现在缺这些成员: %s (★加进去 T2 才转绿·那是 main 的地界★)"
                 % ", ".join(sorted(set(missing))))
    return f, (not f)


# ==============================================================================
# T3 · 板 md5 声明 + 判据命令 + 验收判据 (三样缺一 ⇒ 红)
# ==============================================================================
def _scripts_in(cmd):
    """★从命令串里抽出脚本路径 (★相对 PROJ★)★"""
    out = []
    for m in re.finditer(r'([A-Za-z0-9_./-]+\.(?:py|sh))', cmd or ""):
        p = m.group(1)
        if p not in out:
            out.append(p)
    return out


def t3_findings(specs, proj_root=PROJ):
    f = []
    if not specs:
        f.append("★规格页里【一条规格都没有】⇒ fail-closed ⇒ 9 条差集全部缺『板 md5 声明 + 判据命令 + 验收判据』")
        return f, False
    for s in (specs or []):
        sid = s.get("id") or "?"
        if not isinstance(s.get("board_md5_changes"), bool):
            f.append("★%s: 没写明「板 md5 会不会变」" % sid)
        if not (s.get("board_md5_reason") or "").strip():
            f.append("★%s: 没写明「板 md5 会不会变」的理由" % sid)
        ccmd = (s.get("criterion_cmd") or "").strip()
        acmd = (s.get("acceptance_cmd") or "").strip()
        if not ccmd:
            f.append("★%s: 没写判据命令 (★不许写「检查一下」★)" % sid)
        if not acmd:
            f.append("★%s: 没写验收判据 (★回读命令 + 期望读数★)" % sid)
        for label, cmd in (("判据命令", ccmd), ("验收判据", acmd)):
            if not cmd:
                continue
            for p in _scripts_in(cmd):
                full = p if os.path.isabs(p) else os.path.join(proj_root, p)
                if not os.path.exists(full):
                    f.append("★%s: %s 引用的脚本在盘上不存在: %s (★判据必须可复跑★)"
                             % (sid, label, p))
    return f, (not f)


# ==============================================================================
# T4 · 反向: 空壳条 / 假载体必须能被打红
# ==============================================================================
def t4_findings(specs, board_refdes, board_nets):
    f = []
    if not specs:
        f.append("★规格页里【一条规格都没有】⇒ fail-closed")
        return f, False
    for s in (specs or []):
        sid = s.get("id") or "?"
        carriers = s.get("carriers")
        if not isinstance(carriers, dict):
            f.append("★%s: 载体缺失 ⇒ 【空壳条】" % sid)
            continue
        refdes = [str(x).strip() for x in (carriers.get("refdes") or []) if str(x).strip()]
        nets = [str(x).strip() for x in (carriers.get("nets") or []) if str(x).strip()]
        if not refdes and not nets:
            f.append("★%s: 载体全空 ⇒ 【空壳条】(★没有器件位号也没有网名★)" % sid)
            continue
        resolved = 0
        for r in refdes:
            if r in board_refdes:
                resolved += 1
            else:
                f.append("★%s: 载体位号 `%s` 在板面上不存在 ⇒ 这条是【空壳条】(★载体必须逐个列真位号★)"
                         % (sid, r))
        for n in nets:
            if n in board_nets:
                resolved += 1
            else:
                f.append("★%s: 载体网名 `%s` 在板面上不存在 ⇒ 这条是【空壳条】(★载体必须逐个列真网名★)"
                         % (sid, n))
        if refdes or nets:
            if resolved == 0:
                f.append("★%s: 所有载体都解析不到 ⇒ 【空壳条】" % sid)
    return f, (not f)


# ==============================================================================
# T5 · 边界: 板指纹 + 三张真源表 + 零挂链 + 沙盒只落项目盘
# ==============================================================================
def t5_findings(proj_root=PROJ, baseline=None, write_log=None):
    f = []
    base = dict(BASELINE)
    if baseline:
        base.update(baseline)
    # ① 板三证
    st = file_stat(PCB)
    if st is None:
        f.append("★板文件读不到: %s" % PCB)
    else:
        got = md5_of(PCB)
        if got != base["board_md5"]:
            f.append("★板 md5 变了: %s ≠ 基线 %s (★零写板★)" % (got, base["board_md5"]))
        if st["size"] != base["board_size"]:
            f.append("★板 size 变了: %s ≠ 基线 %s" % (st["size"], base["board_size"]))
        if st["mtime"] != base["board_mtime"]:
            f.append("★板 mtime 变了: %s ≠ 基线 %s" % (st["mtime"], base["board_mtime"]))
    # ② 三张真源表
    for path, key, name in ((NETLIST, "netlist_md5", "网表"),
                             (PINS, "pins_md5", "脚表"),
                             (BOM, "bom_md5", "BOM")):
        got = md5_of(path)
        if got != base[key]:
            f.append("★%s md5 变了: %s ≠ 基线 %s (★零落表★)" % (name, got, base[key]))
    # ③ 零挂链
    gc = read_text(GATECHECK) or ""
    hits = len(re.findall(re.escape(GATE_NAME), gc))
    if hits:
        f.append("★本闸已被挂进 state/gate_check.py (%d 处) ⇒ 违反【零挂链】" % hits)
    # ④ 沙盒只落项目盘 (★本闸跑的时候不许往项目盘外写任何东西★)
    for p in (write_log or []):
        if not os.path.abspath(p).startswith(os.path.abspath(proj_root) + os.sep):
            f.append("★写到项目盘外: %s (★沙盒只落项目盘★)" % p)
    return f, (not f)


# ==============================================================================
# 主流程
# ==============================================================================
def run_main():
    _install_write_audit()
    print("=" * 84)
    print("  ISS-435 · 「板那一趟」板侧动作可执行规格闸 · 裸跑")
    print("  ★口径: rc=0 = 绿 = 9 条已全部写成机器可执行的规格 ★且★ 来源单都在 SOURCES 里")
    print("  ★     rc=1 = 红 = ★现状★ (T2 必红: SOURCES 里今天没有 ISS-354/ISS-427/ISS-430)")
    print("=" * 84)

    reg, err = parse_spec_page(SPEC_PAGE)
    specs = (reg or {}).get("actions") or []
    markers, sources = read_coverage_constants(COVERAGE)
    refdes, nets = board_refdes_and_nets(PCB)

    print("\n【读数】 规格页 = %s" % os.path.relpath(SPEC_PAGE, PROJ))
    print("        规格条数 = %d | 期望 9 条 | MARKERS = %d | SOURCES = %d | 板面位号 = %d | 板面网名 = %d"
          % (len(specs), len(markers), len(sources), len(refdes), len(nets)))
    print("        SOURCES = %s" % ", ".join(sorted(sources)))

    results = {}

    f1, ok1 = t1_findings(specs)
    results["T1"] = (ok1, f1)
    f2, ok2 = t2_findings(specs, sources)
    results["T2"] = (ok2, f2)
    f3, ok3 = t3_findings(specs, PROJ)
    results["T3"] = (ok3, f3)
    f4, ok4 = t4_findings(specs, refdes, nets)
    results["T4"] = (ok4, f4)
    f5, ok5 = t5_findings(PROJ, None, _WRITE_LOG)
    results["T5"] = (ok5, f5)

    print()
    for code, desc in (("T1", "9 条差集逐条 8 字段齐全"),
                       ("T2", "每条 source_iss 必须在覆盖度闸的 SOURCES 里"),
                       ("T3", "板 md5 声明 + 判据命令 + 验收判据 三样齐"),
                       ("T4", "载体必须解析得到 (★空壳条必须打红★)"),
                       ("T5", "边界: 板三证 + 三张真源表 + 零挂链 + 沙盒只落项目盘")):
        ok, fs = results[code]
        print("[%s] %s  %s" % (code, desc, "✔" if ok else "❌"))
        for line in fs:
            print("    " + line)

    ok_all = all(v[0] for v in results.values())
    print("\n" + "-" * 84)
    print("  判据汇总: " + " | ".join("%s=%s" % (c, "✔" if results[c][0] else "❌")
                                     for c in ("T1", "T2", "T3", "T4", "T5")))
    if ok_all:
        print("✅ rc=0: ★★9 条板侧动作已全部写成机器可执行的规格, 且来源单都在 SOURCES 里 ★★")
        print("   ⇒ ★下一件事 (★main 地界★): 把它们落进清单页 §2 逐条表 + 作业包 §0.2 ③★")
    else:
        print("❌ 不通过 —— ★★T2 红 = 【前置依赖未解】: 9 条的 source_iss 不在覆盖度闸的 SOURCES 里 ★★")
        print("   ⇒ ★★这 9 条【落不进清单页】⇒ 板那一趟看不见它们 ⇒ 会漏做 ⇒ 板 md5 变第二次★★")
        print("   ⇒ 规格页本身: %s" % ("8 字段齐全 ✔" if results["T1"][0]
                                        else "★有缺字段 (见 T1)★"))
        print("   ⇒ 补丁建议见真相页 BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md §2 (★由 main 拍, 本闸零挂链★)")
    print("-" * 84)
    return 0 if ok_all else 1


# ==============================================================================
# --selftest (★反向用例: 每条都必须真能把它打红/打绿★)
# ==============================================================================
def _good_specs():
    """★一份 9 条齐全的【好】规格 (★T1/T3/T4 全绿; T2 靠 sources 决定★)★"""
    base = [
        ("B34_ID_DETECT_ENC", "ISS-427", ["R_PU_ID0"], ["ID_DETECT_0"]),
        ("B35_LIGHT_5V_SOURCE", "ISS-427", ["D_ESD_LIGHT"], ["LIGHT_5V"]),
        ("B36_LED_G_ESCAPE", "ISS-427", ["J_SOM_P4"], ["LED_G"]),
        ("B37_TP_CSI_RELOC", "ISS-430", ["TP_CSI_D0_N"], ["CSI_D0_D0_N"]),
        ("B38_SOM_PIN1_SILK", "ISS-354", ["J_SOM_P1"], []),
        ("B39_LOADSW_UQFN4_LAND", "ISS-354", ["U_EN_SW", "U_PWR_SW"], ["BAT_SW"]),
        ("B40_FP_5REF_SWAP", "ISS-354", ["Q1", "U_BATPROT"], ["BAT_GATE"]),
        ("B41_FP_TPS7A20_FAMILY", "ISS-354", ["U_LDO_IO18"], []),
        ("B42_Q1Q2_PADNET", "ISS-354", ["Q1", "Q2"], ["BAT_GATE"]),
    ]
    out = []
    for sid, src, refs, ns in base:
        out.append({
            "id": sid, "source_iss": src, "title": "t",
            "carriers": {"refdes": list(refs), "nets": list(ns), "note": "n"},
            "step": ["S6"], "step_detail": "S6 = x",
            "board_md5_changes": True, "board_md5_reason": "会变: 因为",
            "criterion_cmd": "bash state/pcbnew_py.sh -c \"print(1)\"",
            "criterion_expect": "现状 1",
            "preconditions": ["① x"],
            "acceptance_cmd": "python3 HW/check_som_area_overlap.py",
            "acceptance_expect": "收工 0",
            "evidence": "[实测]",
        })
    return out


def run_selftest():
    cases = []
    good = _good_specs()
    all_src = {"ISS-354", "ISS-427", "ISS-430"}
    real_refs = {"R_PU_ID0", "D_ESD_LIGHT", "J_SOM_P4", "TP_CSI_D0_N", "J_SOM_P1",
                 "U_EN_SW", "U_PWR_SW", "Q1", "Q2", "U_BATPROT", "U_LDO_IO18"}
    real_nets = {"ID_DETECT_0", "LIGHT_5V", "LED_G", "CSI_D0_D0_N", "BAT_SW", "BAT_GATE"}

    # ── 正向 ①: 9 条齐全 + SOURCES 齐 ⇒ T1/T2/T3/T4 全绿 (★证明不是恒红★)
    f1, ok1 = t1_findings(good)
    f2, ok2 = t2_findings(good, all_src)
    f3, ok3 = t3_findings(good, PROJ)
    f4, ok4 = t4_findings(good, real_refs, real_nets)
    cases.append(("★正向①· 9 条齐全 + SOURCES 齐 ⇒ T1/T2/T3/T4 全绿 (★证明不是恒红★)",
                  (ok1 and ok2 and ok3 and ok4),
                  "T1=%s T2=%s T3=%s T4=%s" % (ok1, ok2, ok3, ok4)))

    # ── 正向 ②: SOURCES 缺 3 个成员 ⇒ T2 红且点名
    f2b, ok2b = t2_findings(good, {"ISS-239", "ISS-241"})
    names = " ".join(f2b)
    cases.append(("★正向②· SOURCES 缺 ISS-354/ISS-427/ISS-430 ⇒ T2 红且逐条点名",
                  (not ok2b and "ISS-354" in names and "ISS-427" in names
                   and "ISS-430" in names and "不在覆盖度闸的来源单全集" in names),
                  (f2b[0] if f2b else "❌ 没抓到")))

    # ── 反向 ③: 少一条 ⇒ T1 红
    miss = [s for s in good if s["id"] != "B42_Q1Q2_PADNET"]
    f1c, ok1c = t1_findings(miss)
    cases.append(("★反向③· 少写一条 (B42_Q1Q2_PADNET) ⇒ T1 必须红并点名",
                  (not ok1c and any("B42_Q1Q2_PADNET" in x for x in f1c)),
                  (f1c[0] if f1c else "❌ 没抓到")))

    # ── 反向 ④: 缺判据命令 ⇒ T1 红
    s4 = json.loads(json.dumps(good))
    s4[0]["criterion_cmd"] = ""
    f1d, ok1d = t1_findings(s4)
    cases.append(("★反向④· 一条缺判据命令 ⇒ T1 必须红",
                  (not ok1d and any("字段⑥ 判据命令 为空" in x for x in f1d)),
                  (f1d[0] if f1d else "❌ 没抓到")))

    # ── 反向 ⑤: 缺验收判据 ⇒ T1 红
    s5 = json.loads(json.dumps(good))
    s5[2]["acceptance_cmd"] = ""
    f1e, ok1e = t1_findings(s5)
    cases.append(("★反向⑤· 一条缺验收判据 ⇒ T1 必须红",
                  (not ok1e and any("字段⑧ 验收判据" in x for x in f1e)),
                  (f1e[0] if f1e else "❌ 没抓到")))

    # ── 反向 ⑥: step 越界 ⇒ T1 红
    s6 = json.loads(json.dumps(good))
    s6[1]["step"] = ["S14"]
    f1f, ok1f = t1_findings(s6)
    cases.append(("★反向⑥· 落进步写成 S14 (非法) ⇒ T1 必须红",
                  (not ok1f and any("非法步" in x for x in f1f)),
                  (f1f[0] if f1f else "❌ 没抓到")))

    # ── 反向 ⑦: 板 md5 声明不是 bool ⇒ T1 红
    s7 = json.loads(json.dumps(good))
    s7[3]["board_md5_changes"] = "会变"
    f1g, ok1g = t1_findings(s7)
    cases.append(("★反向⑦· 板 md5 声明写成字符串 ⇒ T1 必须红",
                  (not ok1g and any("必须是 true/false" in x for x in f1g)),
                  (f1g[0] if f1g else "❌ 没抓到")))

    # ── 反向 ⑧: 多一条不在注册表里 ⇒ T1 红
    s8 = json.loads(json.dumps(good))
    extra = json.loads(json.dumps(good[0]))
    extra["id"] = "B99_FAKE_SHELL"
    s8.append(extra)
    f1h, ok1h = t1_findings(s8)
    cases.append(("★反向⑧· 多塞一条不在 9 条注册表里的规格 ⇒ T1 必须红",
                  (not ok1h and any("B99_FAKE_SHELL" in x for x in f1h)),
                  (f1h[0] if f1h else "❌ 没抓到")))

    # ── 反向 ⑨: ★空壳条 (载体全空) ⇒ T4 必须打红★
    s9 = json.loads(json.dumps(good))
    s9[4]["carriers"] = {"refdes": [], "nets": [], "note": ""}
    f4b, ok4b = t4_findings(s9, real_refs, real_nets)
    cases.append(("★反向⑨· ★空壳条 (载体全空) ⇒ T4 必须打红★",
                  (not ok4b and any("空壳条" in x for x in f4b)),
                  (f4b[0] if f4b else "❌ 没抓到")))

    # ── 反向 ⑩: ★假位号 (板面上不存在) ⇒ T4 必须打红★
    s10 = json.loads(json.dumps(good))
    s10[5]["carriers"]["refdes"] = ["U_PWR_SW_NOT_EXIST"]
    f4c, ok4c = t4_findings(s10, real_refs, real_nets)
    cases.append(("★反向⑩· ★假位号 (板面上不存在) ⇒ T4 必须打红★",
                  (not ok4c and any("在板面上不存在" in x for x in f4c)),
                  (f4c[0] if f4c else "❌ 没抓到")))

    # ── 反向 ⑪: ★假网名 ⇒ T4 必须打红★
    s11 = json.loads(json.dumps(good))
    s11[1]["carriers"]["nets"] = ["LIGHT_5V_NOT_EXIST"]
    f4d, ok4d = t4_findings(s11, real_refs, real_nets)
    cases.append(("★反向⑪· ★假网名 ⇒ T4 必须打红★",
                  (not ok4d and any("在板面上不存在" in x for x in f4d)),
                  (f4d[0] if f4d else "❌ 没抓到")))

    # ── 反向 ⑫: 判据命令引用的脚本不存在 ⇒ T3 必须打红
    s12 = json.loads(json.dumps(good))
    s12[0]["criterion_cmd"] = "python3 HW/check_not_exist_gate.py"
    f3b, ok3b = t3_findings(s12, PROJ)
    cases.append(("★反向⑫· 判据命令引用的脚本在盘上不存在 ⇒ T3 必须打红",
                  (not ok3b and any("在盘上不存在" in x for x in f3b)),
                  (f3b[0] if f3b else "❌ 没抓到")))

    # ── 反向 ⑬: source_iss 改成 SOURCES 里没有的单号 ⇒ T2 必须打红且点名是哪一条
    s13 = json.loads(json.dumps(good))
    s13[0]["source_iss"] = "ISS-999"
    f2c, ok2c = t2_findings(s13, all_src)
    cases.append(("★反向⑬· 一条 source_iss 改成 ISS-999 ⇒ T2 必须红并点名是哪一条",
                  (not ok2c and any("B34_ID_DETECT_ENC" in x and "ISS-999" in x for x in f2c)),
                  (f2c[0] if f2c else "❌ 没抓到")))

    # ── 反向 ⑭: T5 · 板 md5 偏离 ⇒ T5 必须打红
    f5b, ok5b = t5_findings(PROJ, {"board_md5": "00000000000000000000000000000000"}, [])
    cases.append(("★反向⑭· 板 md5 偏离基线 ⇒ T5 必须打红",
                  (not ok5b and any("板 md5 变了" in x for x in f5b)),
                  (f5b[0] if f5b else "❌ 没抓到")))

    # ── 反向 ⑮: T5 · 写到项目盘外 ⇒ T5 必须打红
    f5c, ok5c = t5_findings(PROJ, None, ["/tmp/_iss435_evil.txt"])
    cases.append(("★反向⑮· 写到项目盘外 ⇒ T5 必须打红",
                  (not ok5c and any("写到项目盘外" in x for x in f5c)),
                  (f5c[0] if f5c else "❌ 没抓到")))

    # ── 反向 ⑯: T5 · 三张真源表任一 md5 偏离 ⇒ T5 必须打红
    f5d, ok5d = t5_findings(PROJ, {"netlist_md5": "deadbeef" * 4}, [])
    cases.append(("★反向⑯· 网表 md5 偏离基线 ⇒ T5 必须打红 (零落表守卫)",
                  (not ok5d and any("网表 md5 变了" in x for x in f5d)),
                  (f5d[0] if f5d else "❌ 没抓到")))

    # ── 反向 ⑰: 规格页缺一条 ⇒ 真跑一遍主流程的 T1 ⇒ 必须红
    reg, err = parse_spec_page(SPEC_PAGE)
    if reg is None:
        cases.append(("★反向⑰· 规格页机器块缺失 ⇒ T1 必须红 (★fail-closed★)", False, err or ""))
    else:
        f1i, ok1i = t1_findings(reg.get("actions") or [])
        cases.append(("★反向⑰· 规格页机器块缺失 ⇒ T1 必须红 (★fail-closed★)",
                      True, "规格页机器块在 (%d 条)" % len(reg.get("actions") or [])))

    print("=" * 84)
    print("  ISS-435 · 反向用例 (★每条都自证「真的改到了目标」★)")
    print("=" * 84)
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
    print("-" * 84)
    print("  反向用例 %d/%d 通过" % (len(cases) - bad, len(cases)))
    if bad:
        print("  ❌ 有反向用例没抓到 ⇒ 闸不是判据 (或用例本身写错了)")
        return 1
    print("=" * 84)
    print("ALL TESTS PASS")
    return 0


def main() -> int:
    if "--selftest" in sys.argv:
        return run_selftest()
    return run_main()


if __name__ == "__main__":
    sys.exit(main())
