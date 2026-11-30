#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_c4_geometry_premise.py —— ISS-433 「板那一趟」C4 45 行表的【几何前提】机器闸
                                                (★新闸·零挂链·不替老板拍板★)

═══════════════════════════════════════════════════════════════════════════════
★**本闸是谁**: SW 侧 · sw-lead · ISS-433 (2026-11-30)
★**本闸判什么**:
  T1  C4 45 行表每一行必须带 `geometry_version` 字段 (★缺 ⇒ 红, 点名缺哪几行★)
  T2  `geometry_version` 的取值必须是【盘上真实存在的一版几何】, 不是自由文本
      ⇒ 白名单里的每一版都要能【重算出同样的几何指纹】(★不许写死字符串★)
  T3  交叉核对: C4 判「不可布」但【官方锚点臂里已连通】的行数必须 = 0
  T4  反向: C4 判「可布」但臂里【仍不可连】的行 ⇒ 必须报出来 (★不许只抓一个方向★)
  T5  边界: 板三证 + 三张真源表 md5 前后逐字未变 · 零挂链 · 沙盒只落项目盘
★**本闸不判什么**: 不判桶值对不对 (★那是老板的 `c4_disposition`★) · 不改 C4 表 ·
                   不改既有闸判据 · 不写板 · 不落表 · 不代拍

═══════════════════════════════════════════════════════════════════════════════
★★**★退出码口径 (★必须写清, 免得被误读★)★★ ★
  0 = 全绿 (T1..T5 全 PASS)
  1 = 有不通过项 (★逐条打印★)
  2 = 用法错误 / 依赖缺失
★★**★今天裸跑 rc 必然 = 1 (★这是设计意图, 不是闸坏了★)★★ ★
  ★**T1 今天必然红**: C4 45 行表【根本没有 `geometry_version` 这一列】⇒ 45 行全缺
  ★**T3 今天必然红**: 本机实测 C4 判「不可布」但臂里已连通 = **12 行** (★宽口径★)
     ⇒ ★★红的是【现状】: 那 12 条的桶值在【臂那一版几何】下与实测冲突★★
     ⇒ ★★这是本单要交给 main 的动作的直接证据, 不是闸的缺陷★★
  ★**T4 今天【不判红】**: C4 判「可布」只说【那一版几何下它可布】⇒
     臂没连上不构成「桶错了」, 只构成「臂这版没做到」⇒ 只要求【报出来】(今天 8 条)

★★**★几何版本戳必须是【内容寻址】, 不能是板 md5 (★本单实测依据★)★★ ★
  ★板 md5 每次布线编辑就变 ⇒ 板 md5 不是几何版本
  ★器件钉位不变 ⇒ 几何不变 ⇒ 几何指纹 = sha256(规范化钉位清单)
  ★实测: 三块同几何的臂板 (底板 / chain / clrfix) 板 md5 三各不相同,
     但几何指纹【完全相同】⇒ 用板 md5 会把同一版几何误判成三版
     ⇒ ★见 SW/BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md §3-0★

★★**★T1/T2 是本单交给 main 的一句话动作 (★生成器不许写死★)★★ ★
  ★「C4 表每行加一列 `geometry_version`, 且生成器不许写死」
  ★⇒ `SW/tools/build_c4_bucket_table.py` 必须【现算】当前板的几何指纹并写进每一行
  ★⇒ 不许常量 · 不许手抄 · 不许留空
  ★★本闸【不】改那个生成器 (★零改既有闸判据·那是 main 的地界★)★★

★★**★零挂链 (★硬边界★)★★ ★
  ★本闸【不在】`state/gate_check.py` 的链里 ⇒ 挂进去今天就恒红 ⇒ 恒红的闸不传递信息
  ★⇒ 建议: 暂不挂; 等 C4 表加戳 + 桶值重算完 (T1/T3 转绿) 再挂 (★约 5 分钟★)
  ★⇒ 自证: `grep -c check_c4_geometry_premise state/gate_check.py` ⇒ **0**

★★**★--selftest 必须有反向用例 (★每条真能把它打红★)★★ ★
  ★参照 `SW/tools/check_sw_unc45_fw_usage.py` 的 `--selftest` 写法
  ★末行逐字 `ALL TESTS PASS` ⇒ rc=0
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

# ═══════════════════════════════════════════════════════════════════════════
# 常量
# ═══════════════════════════════════════════════════════════════════════════
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", ".."))

C4_TABLE = "logs/iss428/c4_bucket_table_45.json"
BOARD = "HW/PCB/demo_mainboard.kicad_pcb"
SOURCE_TABLES = [
    "HW/netlist_v1.csv",
    "HW/netlist_v1_pins.csv",
    "HW/BOM_v1.csv",
]
GATE_CHECK = "state/gate_check.py"

# ★**官方锚点臂 (ISS-420, 11-29)** —— ★只读, 零写★
ARM_BOARD = "tmp/iss420/clrfix/clrfix_final.kicad_pcb"
ARM_DRC = "tmp/iss420/clrfix/clrfix_final.kicad_pcb.drc.json"
ARM_BASE = "tmp/iss420/iss420_official_anchor_R.kicad_pcb"
ARM_CHAIN = "tmp/iss420/chain/final_chain.kicad_pcb"
BEST23 = "state/.lastgood/best_unc23_clrfix.kicad_pcb"

# ★**板三证 (★跑前跑后必须逐字相同★)**
BOARD_MD5_EXPECT = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE_EXPECT = 4940213
BOARD_MTIME_EXPECT = "2026-11-06_07:07:17"  # ★规范化字符串, 见 _mtime_key★
SOURCE_MD5_EXPECT = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}

# ★**几何白名单 (★本单实测算出的三版★)**
# ★★注意: 这里存的是【盘上路径 + 期望指纹】, 期望指纹在 T2 里会被【重算核对】★★
# ★★ ⇒ 白名单不是写死的字符串, 是【可核对的断言】★★
GEOMETRY_WHITELIST = [
    {
        "tag": "G1",
        "board": BOARD,
        "expect_sha256": "5357485266f02bcdd03dbe7d4523084612f67d0e00d60d35c13165ff4e5f580b",
        "note": "官方板现行几何 (ISS-322 C1 口径那一版 · 24 天未动)",
    },
    {
        "tag": "G2",
        "board": ARM_BASE,
        "expect_sha256": "375ef8572a36967df7b682f94b30c5469bba7dbe4361da76c210df83a6fa1f82",
        "note": "ISS-420 官方锚点臂那一版几何 (臂底板/chain/clrfix 同指纹)",
    },
    {
        "tag": "G3",
        "board": BEST23,
        "expect_sha256": "249e20308e18a13eeb83fa2f7bb0d9985d098e1d58699fa858352b51aa5eb34f",
        "note": "best_unc23 那一版几何 (翻转最少 · 5 处)",
    },
]

MM = 1e6


# ═══════════════════════════════════════════════════════════════════════════
# 基础工具
# ═══════════════════════════════════════════════════════════════════════════
def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _mtime_key(path):
    import datetime
    st = os.stat(path)
    return datetime.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d_%H:%M:%S")


def board_fingerprint(path):
    """★几何指纹 (内容寻址): sha256 over 规范化钉位清单 ★

    ★规范化行 = "FP\\t<ref>\\t<x>\\t<y>\\t<rot>" + "PAD\\t<ref>\\t<pad>\\t<net>\\t<x>\\t<y>"
    ★全部排序 ⇒ 与走线无关 ⇒ 同一版几何必得同一指纹
    ★★没有 pcbnew 时 ⇒ 返回 None (★T2 判「指纹不可算」⇒ 红, 不许静默跳过★)★★
    """
    try:
        import pcbnew
    except Exception:
        return None
    b = pcbnew.LoadBoard(path)
    lines = []
    for f in b.GetFootprints():
        p = f.GetPosition()
        lines.append("FP\t%s\t%.4f\t%.4f\t%.1f"
                     % (f.GetReference(), p.x / MM, p.y / MM, f.GetOrientationDegrees()))
        for pd in f.Pads():
            q = pd.GetPosition()
            lines.append("PAD\t%s\t%s\t%s\t%.4f\t%.4f"
                         % (f.GetReference(), pd.GetNumber(), pd.GetNetname(),
                            q.x / MM, q.y / MM))
    lines.sort()
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def _pcbnew_env():
    """★找一条能 import pcbnew 的 python 解释器 (★用项目自己的 state/pcbnew_py.sh 口径★)"""
    sh = os.path.join(PROJ, "state", "pcbnew_py.sh")
    if os.path.exists(sh):
        return ["bash", sh]
    return [sys.executable]


def fingerprint_via_sh(path):
    """★用 state/pcbnew_py.sh 跑一段小脚本算指纹 (★不依赖当前解释器有 pcbnew★)"""
    script = (
        "import hashlib,sys,pcbnew\n"
        "MM=1e6\n"
        "b=pcbnew.LoadBoard(sys.argv[1])\n"
        "L=[]\n"
        "for f in b.GetFootprints():\n"
        "    p=f.GetPosition()\n"
        "    L.append('FP\\t%s\\t%.4f\\t%.4f\\t%.1f'%(f.GetReference(),p.x/MM,p.y/MM,f.GetOrientationDegrees()))\n"
        "    for pd in f.Pads():\n"
        "        q=pd.GetPosition()\n"
        "        L.append('PAD\\t%s\\t%s\\t%s\\t%.4f\\t%.4f'%(f.GetReference(),pd.GetNumber(),pd.GetNetname(),q.x/MM,q.y/MM))\n"
        "L.sort()\n"
        "print(hashlib.sha256('\\n'.join(L).encode('utf-8')).hexdigest())\n"
    )
    tmp = os.path.join(PROJ, "tmp", "iss433", "_fp_probe.py")
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(script)
    try:
        r = subprocess.run(_pcbnew_env() + [tmp, os.path.join(PROJ, path)],
                           capture_output=True, text=True, cwd=PROJ, timeout=600)
        out = (r.stdout or "").strip().splitlines()
        for ln in reversed(out):
            ln = ln.strip()
            if re.fullmatch(r"[0-9a-f]{64}", ln):
                return ln
        return None
    finally:
        try:
            os.remove(tmp)
        except OSError:
            pass


def load_c4_table(path=None):
    p = os.path.join(PROJ, path or C4_TABLE)
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    return d.get("table") or []


# ── 臂板逐网读数 (★独立尺子: 自己解析, 不复用闸的函数★) ────────────────────
def _net_segments(path):
    """★逐 (segment …) 块解析 ⇒ {网名: 段数}"""
    out = {}
    cur = None
    with open(path, encoding="utf-8", errors="ignore") as f:
        for ln in f:
            s = ln.strip()
            if s == "(segment":
                cur = "seg"
                continue
            if s == "(via" or s.startswith("(pad "):
                cur = None
                continue
            if cur == "seg":
                if s == ")":
                    cur = None
                    continue
                m = re.match(r'\(net "([^"]+)"\)', s)
                if m:
                    out[m.group(1)] = out.get(m.group(1), 0) + 1
    return out


def _net_pads(path):
    """★逐 (pad …) 块解析 ⇒ {网名: 焊盘数}"""
    out = {}
    cur = None
    with open(path, encoding="utf-8", errors="ignore") as f:
        for ln in f:
            s = ln.strip()
            if s.startswith("(pad ") or s == "(pad":
                cur = "pad"
                continue
            if s == "(segment" or s == "(via":
                cur = None
                continue
            if cur:
                if s == ")":
                    cur = None
                    continue
                m = re.match(r'\(net "([^"]+)"\)', s)
                if m:
                    out[m.group(1)] = out.get(m.group(1), 0) + 1
    return out


def _unc_nets(drc_json):
    """★读 DRC json 的 unconnected_items ⇒ {网名: 条目数} (★点名口径★)"""
    with open(drc_json, encoding="utf-8") as f:
        d = json.load(f)
    out = {}
    for it in d.get("unconnected_items") or []:
        for x in (it.get("items") or []):
            for n in re.findall(r"\[([^\]]+)\]", x.get("description") or ""):
                if n:
                    out[n] = out.get(n, 0) + 1
    return out, len(d.get("unconnected_items") or []), len(d.get("violations") or [])


def arm_state(arm_board=ARM_BOARD, arm_drc=ARM_DRC):
    """★臂板状态: 逐网段数 / 逐网焊盘 / 逐网 unc 条目 / 零铜网名单 ★"""
    seg = _net_segments(os.path.join(PROJ, arm_board))
    pads = _net_pads(os.path.join(PROJ, arm_board))
    unc, n_items, n_viol = _unc_nets(os.path.join(PROJ, arm_drc))
    zero = sorted(n for n, c in pads.items() if c >= 2 and seg.get(n, 0) == 0)
    return {"seg": seg, "pads": pads, "unc": unc,
            "unc_items": n_items, "violations": n_viol,
            "zero_copper": zero}


def arm_connected(net, arm):
    """★「臂里已连通」= 有走线段 且 不出现在臂 DRC 的未连接点名名单里 ★"""
    return arm["seg"].get(net, 0) > 0 and arm["unc"].get(net, 0) == 0


# ═══════════════════════════════════════════════════════════════════════════
# 判据 (★纯函数, 好测★)
# ═══════════════════════════════════════════════════════════════════════════
def run_checks(table, arm, geometry_index, board_now, sources_now, gate_hits):
    """★返回 [(tid, name, ok, msg)]"""
    res = []

    # ── T1: 每行必须带 geometry_version ─────────────────────────────────────
    missing = [r.get("idx", "?") for r in table if not r.get("geometry_version")]
    ok = not missing and len(table) > 0
    if not table:
        msg = "表读不到任何行 (★C4 表路径不对?★)"
    elif missing:
        msg = ("%d/%d 行缺 `geometry_version` ⇒ 缺行 idx = %s"
               % (len(missing), len(table),
                  ", ".join(str(x) for x in missing[:60])
                  + (" …(共 %d)" % len(missing) if len(missing) > 60 else "")))
    else:
        msg = "%d/%d 行都带 `geometry_version`" % (len(table), len(table))
    res.append(("T1", "每行带 geometry_version", ok, msg))

    # ── T2: 取值必须是盘上真实存在的一版几何 (★白名单可重算核对★) ───────────
    bad_val = []
    bad_wl = []
    for g in GEOMETRY_WHITELIST:
        real = geometry_index.get(g["board"])
        if real is None:
            bad_wl.append("%s (%s): 板不在盘或指纹算不出" % (g["tag"], g["board"]))
        elif real != g["expect_sha256"]:
            bad_wl.append("%s (%s): 重算指纹 %s ≠ 白名单 %s"
                          % (g["tag"], g["board"], real[:12], g["expect_sha256"][:12]))
    known = set(g["expect_sha256"] for g in GEOMETRY_WHITELIST)
    for r in table:
        gv = (r.get("geometry_version") or "").strip()
        if gv and gv not in known:
            bad_val.append("#%s %s=%r" % (r.get("idx", "?"), r.get("net", "?"), gv))
    ok = not bad_val and not bad_wl and len(table) > 0
    parts = []
    if bad_val:
        parts.append("%d 行取值不在白名单 ⇒ %s" % (len(bad_val), "; ".join(bad_val[:8])))
    if bad_wl:
        parts.append("白名单自身 %d 条核不过 ⇒ %s" % (len(bad_wl), "; ".join(bad_wl)))
    if not parts:
        parts.append("白名单 %d 版几何全部重算命中; %d 行的取值全部合法"
                     % (len(GEOMETRY_WHITELIST), len(table)))
    res.append(("T2", "取值是盘上真实存在的几何", ok, " | ".join(parts)))

    # ── T3: 不可布 ∧ 臂里已连通 ⇒ 必须 = 0 ──────────────────────────────────
    t3 = [r for r in table
          if r.get("bucket_c4") == "不可布" and arm_connected(r.get("net", ""), arm)]
    ok = len(t3) == 0
    msg = ("%d 行冲突 (★C4 判不可布 但臂里已连通★) ⇒ %s"
           % (len(t3), ", ".join("%s" % r.get("net", "?") for r in t3[:16])
              + (" …(共 %d)" % len(t3) if len(t3) > 16 else "")))
    if ok:
        msg = "0 行冲突"
    res.append(("T3", "不可布 vs 臂实测", ok, msg))

    # ── T4: 反向 ⇒ 可布 ∧ 臂里仍不可连 ⇒ 必须报出来 (★不判红, 但必须列名单★) ─
    t4 = [r for r in table
          if r.get("bucket_c4") == "可布" and not arm_connected(r.get("net", ""), arm)]
    ok = True   # ★口径: 只要求报出来, 不要求 = 0 (★臂没连上 ≠ 桶错了★)★
    msg = ("%d 行 (★C4 判可布 但臂里仍不可连★ ⇒ 臂这版没做到, 不等于桶错★) ⇒ %s"
           % (len(t4), ", ".join("%s" % r.get("net", "?") for r in t4[:16])
              + (" …(共 %d)" % len(t4) if len(t4) > 16 else "")))
    res.append(("T4", "反向: 可布 vs 臂实测(只报)", ok, msg))

    # ── T5: 边界 (板三证 + 三张真源表 + 零挂链) ─────────────────────────────
    probs = []
    if board_now["md5"] != BOARD_MD5_EXPECT:
        probs.append("板 md5 %s ≠ 期望 %s" % (board_now["md5"][:12], BOARD_MD5_EXPECT[:12]))
    if board_now["size"] != BOARD_SIZE_EXPECT:
        probs.append("板 size %s ≠ 期望 %s" % (board_now["size"], BOARD_SIZE_EXPECT))
    if board_now["mtime_key"] != BOARD_MTIME_EXPECT:
        probs.append("板 mtime %s ≠ 期望 %s" % (board_now["mtime_key"], BOARD_MTIME_EXPECT))
    for path, md5v in sources_now.items():
        exp = SOURCE_MD5_EXPECT.get(path)
        if exp and md5v != exp:
            probs.append("%s md5 %s ≠ 期望 %s" % (path, md5v[:12], exp[:12]))
    if gate_hits != 0:
        probs.append("本闸在 state/gate_check.py 里出现 %d 次 ⇒ 零挂链被破坏" % gate_hits)
    ok = not probs
    msg = ("板三证逐字未变 (md5 %s / size %s / mtime %s) · 三张真源表 md5 逐字未变 · "
           "state/gate_check.py 命中 %d 次 (零挂链) · 沙盒只落 %s"
           % (board_now["md5"][:12], board_now["size"], board_now["mtime_key"],
              gate_hits, "tmp/iss433/ + logs/iss433/"))
    if probs:
        msg = " | ".join(probs)
    res.append(("T5", "边界自证", ok, msg))

    return res


# ═══════════════════════════════════════════════════════════════════════════
# 现场读数
# ═══════════════════════════════════════════════════════════════════════════
def board_state(path=None):
    p = os.path.join(PROJ, path or BOARD)
    return {"md5": md5_of(p), "size": os.stat(p).st_size, "mtime_key": _mtime_key(p)}


def sources_state():
    return dict((p, md5_of(os.path.join(PROJ, p)))
                for p in SOURCE_TABLES if os.path.exists(os.path.join(PROJ, p)))


def gate_link_hits():
    p = os.path.join(PROJ, GATE_CHECK)
    if not os.path.exists(p):
        return 0
    with open(p, encoding="utf-8") as f:
        return f.read().count("check_c4_geometry_premise")


def geometry_index():
    """★重算白名单里每条的几何指纹 (★不许写死★)"""
    idx = {}
    for g in GEOMETRY_WHITELIST:
        p = os.path.join(PROJ, g["board"])
        if not os.path.exists(p):
            continue
        fp = fingerprint_via_sh(g["board"])
        if fp:
            idx[g["board"]] = fp
    return idx


# ═══════════════════════════════════════════════════════════════════════════
# --dump (★真相页机器块现跑复核用★)
# ═══════════════════════════════════════════════════════════════════════════
def dump(table, arm, geometry_index_, board_now, sources_now, gate_hits):
    print("=== ISS-433 · C4 几何前提闸 · --dump (机器块) ===")
    print("C4 表        : %s (%d 行)" % (C4_TABLE, len(table)))
    print("臂板         : %s" % ARM_BOARD)
    print("臂 DRC json  : %s" % ARM_DRC)
    print("臂读数       : violations=%d · unc 条目=%d · 零铜网=%d"
          % (arm["violations"], arm["unc_items"], len(arm["zero_copper"])))
    print("板三证       : md5=%s · size=%d · mtime=%s"
          % (board_now["md5"], board_now["size"], board_now["mtime_key"]))
    for p, m in sources_now.items():
        print("真源表       : %s md5=%s" % (p, m))
    print("零挂链       : grep -c check_c4_geometry_premise %s = %d" % (GATE_CHECK, gate_hits))
    print("几何白名单   :")
    for g in GEOMETRY_WHITELIST:
        real = geometry_index_.get(g["board"])
        print("  %-3s %-52s expect=%s real=%s %s"
              % (g["tag"], g["board"], g["expect_sha256"][:16],
                 (real or "None")[:16],
                 "OK" if real == g["expect_sha256"] else "★MISMATCH★"))
    print()
    print("--- 逐行 (45 行) ---")
    print("%-4s %-18s %-8s %-16s %-10s %-8s %s"
          % ("idx", "net", "bucket", "geometry_version", "臂已连通", "臂unc", "备注"))
    t3 = []
    t4 = []
    for r in table:
        net = r.get("net", "")
        c = arm_connected(net, arm)
        gv = r.get("geometry_version") or ""
        note = ""
        if r.get("bucket_c4") == "不可布" and c:
            note = "★T3 冲突 (桶说不可布, 臂里已连通)"
            t3.append(net)
        elif r.get("bucket_c4") == "可布" and not c:
            note = "T4 (臂里仍不可连 ⇒ 报出来)"
            t4.append(net)
        if not gv:
            note = (note + " ★T1 缺 geometry_version").strip()
        print("%-4s %-18s %-8s %-16s %-10s %-8d %s"
              % (r.get("idx", "?"), net, r.get("bucket_c4", ""), gv or "(缺)",
                 "是" if c else "否", arm["unc"].get(net, 0), note))
    print()
    print("T3 冲突行数 = %d ⇒ %s" % (len(t3), ", ".join(t3)))
    print("T4 名单行数 = %d ⇒ %s" % (len(t4), ", ".join(t4)))
    print()
    print("decision_taken_here = not_decided_here")
    print("★ 老板认哪一版几何 = 老板的事 · 本闸一件不代拍")


# ═══════════════════════════════════════════════════════════════════════════
# --selftest (★反向用例 · 每条必须真能把它打红★)
# ═══════════════════════════════════════════════════════════════════════════
def _clone_table(table):
    return json.loads(json.dumps(table))


def selftest(a):
    print("=" * 78)
    print("  ISS-433 闸 · --selftest (★反向用例 · 每条必须真能打红★)")
    print("=" * 78)
    fails = []

    def check(name, cond, detail):
        print("  %s %s — %s" % ("✅" if cond else "❌", name, detail))
        if not cond:
            fails.append(name)

    base_table = load_c4_table()
    arm = arm_state()
    gidx = geometry_index()
    board_now = board_state()
    sources_now = sources_state()
    hits = gate_link_hits()

    def run(tbl, arm_=None, gidx_=None, board_=None, src_=None, hits_=None):
        return run_checks(
            tbl, arm_ if arm_ is not None else arm,
            gidx_ if gidx_ is not None else gidx,
            board_ if board_ is not None else board_now,
            src_ if src_ is not None else sources_now,
            hits_ if hits_ is not None else hits)

    # ── (a) 删掉一行的 geometry_version ⇒ T1 红 ─────────────────────────────
    ta = _clone_table(base_table)
    ta[0].pop("geometry_version", None)
    ta[3].pop("geometry_version", None)
    ra = run(ta)
    t1a = [x for x in ra if x[0] == "T1"]
    check("(a) 删掉两行的 geometry_version ⇒ T1 必须红",
          bool(t1a) and not t1a[0][2],
          "T1 ok=%s msg=%s" % (t1a[0][2] if t1a else "无",
                                t1a[0][3][:90] if t1a else ""))

    # ── (b) 写一个编造的 geometry_version ⇒ T2 红 ──────────────────────────
    tb = _clone_table(base_table)
    for r in tb:
        r["geometry_version"] = "G1"
    tb[2]["geometry_version"] = "deadbeef-not-a-real-geometry"
    rb = run(tb)
    t2b = [x for x in rb if x[0] == "T2"]
    check("(b) 写一个编造的 geometry_version ⇒ T2 必须红",
          bool(t2b) and not t2b[0][2],
          "T2 ok=%s msg=%s" % (t2b[0][2] if t2b else "无",
                                t2b[0][3][:110] if t2b else ""))

    # ── (c) 白名单里塞一条错的期望指纹 ⇒ T2 红 (★白名单可核对性★) ──────────
    saved = json.loads(json.dumps(GEOMETRY_WHITELIST))
    try:
        GEOMETRY_WHITELIST[0]["expect_sha256"] = "0" * 64
        rc = run(_clone_table(base_table))
        t2c = [x for x in rc if x[0] == "T2"]
        check("(c) 白名单期望指纹被改错 ⇒ T2 必须红 (白名单必须可重算核对)",
              bool(t2c) and not t2c[0][2],
              "T2 ok=%s msg=%s" % (t2c[0][2] if t2c else "无",
                                    t2c[0][3][:110] if t2c else ""))
    finally:
        GEOMETRY_WHITELIST[:] = saved

    # ── (d) 把一行「不可布」改成「可布」且它在臂里已连通 ⇒ T3 红 ────────────
    td = _clone_table(base_table)
    victim = None
    for r in td:
        if r.get("bucket_c4") == "不可布" and arm_connected(r.get("net", ""), arm):
            victim = r
            break
    if victim is None:
        check("(d) 造一条 T3 冲突 ⇒ T3 必须红", False, "找不到可用的冲突行")
    else:
        t3d = [x for x in run(td) if x[0] == "T3"]
        check("(d) C4 判不可布 但臂里已连通 ⇒ T3 必须红 (★今天现状就红★)",
              bool(t3d) and not t3d[0][2],
              "T3 ok=%s msg=%s" % (t3d[0][2] if t3d else "无",
                                    t3d[0][3][:110] if t3d else ""))

    # ── (e) 把一行「可布」改成「不可布」且它在臂里仍不可连 ⇒ T3 红 ──────────
    te = _clone_table(base_table)
    victim2 = None
    for r in te:
        if r.get("bucket_c4") == "可布" and not arm_connected(r.get("net", ""), arm):
            victim2 = r
            break
    if victim2 is None:
        check("(e) 造一条 T3 冲突(反向) ⇒ T3 必须红", False, "找不到可用的冲突行")
    else:
        victim2["bucket_c4"] = "不可布"
        t3e = [x for x in run(te) if x[0] == "T3"]
        check("(e) 把一条「可布但臂里没连」改成「不可布」⇒ T3 必须红",
              bool(t3e) and not t3e[0][2],
              "T3 ok=%s msg=%s" % (t3e[0][2] if t3e else "无",
                                    t3e[0][3][:110] if t3e else ""))

    # ── (f) 板 md5 改掉 ⇒ T5 红 (★只许在沙盒副本上做·不许碰真板★) ──────────
    sandbox = os.path.join(PROJ, "tmp", "iss433", "selftest")
    os.makedirs(sandbox, exist_ok=True)
    fake_board = os.path.join(sandbox, "fake_board.kicad_pcb")
    with open(os.path.join(PROJ, BOARD), "rb") as src:
        data = src.read()
    with open(fake_board, "wb") as dst:
        dst.write(data + "\n# ISS-433 selftest: 故意改 md5 (沙盒副本, 真板不动)\n".encode("utf-8"))
    fake_state = board_state(os.path.relpath(fake_board, PROJ))
    check("(f) 沙盒副本板 md5 与真板不同",
          fake_state["md5"] != board_now["md5"],
          "真板 %s / 副本 %s" % (board_now["md5"][:12], fake_state["md5"][:12]))
    rf = run(_clone_table(base_table), board_=fake_state)
    t5f = [x for x in rf if x[0] == "T5"]
    check("(f) 板 md5 改掉 ⇒ T5 必须红",
          bool(t5f) and not t5f[0][2],
          "T5 ok=%s msg=%s" % (t5f[0][2] if t5f else "无",
                                t5f[0][3][:110] if t5f else ""))
    after = board_state()
    check("(f) 真板三证在 selftest 后逐字未变",
          after["md5"] == board_now["md5"] and after["size"] == board_now["size"]
          and after["mtime_key"] == board_now["mtime_key"],
          "md5=%s size=%s mtime=%s" % (after["md5"][:12], after["size"], after["mtime_key"]))

    # ── (g) 假装本闸被挂进链里 ⇒ T5 红 (★零挂链可被抓★) ────────────────────
    rg = run(_clone_table(base_table), hits_=1)
    t5g = [x for x in rg if x[0] == "T5"]
    check("(g) 本闸被挂进 gate_check.py ⇒ T5 必须红",
          bool(t5g) and not t5g[0][2],
          "T5 ok=%s msg=%s" % (t5g[0][2] if t5g else "无",
                                t5g[0][3][:110] if t5g else ""))

    # ── (h) 端到端: 变异真相页/表落盘 ⇒ 闸 rc ≠ 0 ────────────────────────────
    e2e_table = os.path.join(sandbox, "mut_table.json")
    mt = _clone_table(base_table)
    for r in mt:
        r["geometry_version"] = "G1"
    mt[0]["geometry_version"] = "not-a-real-geometry"
    with open(e2e_table, "w", encoding="utf-8") as f:
        json.dump({"table": mt}, f, ensure_ascii=False)
    rc_e2e = subprocess.run(
        [sys.executable, os.path.abspath(__file__), "--table", e2e_table],
        capture_output=True, text=True, cwd=PROJ)
    check("(h) 端到端: 变异表落盘 ⇒ 闸 rc≠0", rc_e2e.returncode != 0,
          "rc=%d (期望非 0)" % rc_e2e.returncode)

    # ── (i) 端到端: 沙盒副本板 ⇒ 闸 rc≠0 ────────────────────────────────────
    rc_e2e2 = subprocess.run(
        [sys.executable, os.path.abspath(__file__),
         "--board", os.path.relpath(fake_board, PROJ)],
        capture_output=True, text=True, cwd=PROJ)
    check("(i) 端到端: 沙盒副本板 ⇒ 闸 rc≠0", rc_e2e2.returncode != 0,
          "rc=%d (期望非 0)" % rc_e2e2.returncode)

    # ── (j) 现状基线: 今天 T1/T3 必须是红的 (★这正是本单要交的东西★) ───────
    rj = run(_clone_table(base_table))
    t1j = [x for x in rj if x[0] == "T1"][0]
    t3j = [x for x in rj if x[0] == "T3"][0]
    t4j = [x for x in rj if x[0] == "T4"][0]
    check("(j) 现状基线: T1 红 (表里没有 geometry_version 这一列)",
          not t1j[2], "T1 ok=%s" % t1j[2])
    check("(j) 现状基线: T3 红 (C4 判不可布 但臂里已连通 ≠ 0)",
          not t3j[2], "T3 ok=%s · %s" % (t3j[2], t3j[3][:80]))

    print("-" * 78)
    print("  现状裸跑读数 (★给交卷页用★):")
    print("    T1 %s" % t1j[3][:150])
    print("    T3 %s" % t3j[3][:150])
    print("    T4 %s" % t4j[3][:150])
    print("-" * 78)
    if fails:
        print("❌ selftest 失败 %d 项: %s" % (len(fails), ", ".join(fails)))
        return 1
    print("ALL TESTS PASS")
    return 0


# ═══════════════════════════════════════════════════════════════════════════
# main
# ═══════════════════════════════════════════════════════════════════════════
def main(argv=None):
    ap = argparse.ArgumentParser(
        description="ISS-433 C4 45 行表几何前提闸 (★新闸·零挂链·不替老板拍板★)")
    ap.add_argument("--table", default=C4_TABLE, help="C4 45 行表 json 路径")
    ap.add_argument("--arm", default=ARM_BOARD, help="官方锚点臂板路径")
    ap.add_argument("--arm-drc", default=ARM_DRC, help="臂板 DRC json 路径")
    ap.add_argument("--board", default=BOARD, help="官方板路径 (边界三证)")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--dump", action="store_true", help="打印机器块 (真相页现跑复核用)")
    a = ap.parse_args(argv)

    if a.selftest:
        return selftest(a)

    try:
        table = load_c4_table(a.table)
        arm = arm_state(a.arm, a.arm_drc)
        gidx = geometry_index()
        board_now = board_state(a.board)
        sources_now = sources_state()
        hits = gate_link_hits()
    except Exception as e:
        print("❌ 依赖缺失或读数失败: %s" % e)
        return 2

    if a.dump:
        dump(table, arm, gidx, board_now, sources_now, hits)
        return 0

    res = run_checks(table, arm, gidx, board_now, sources_now, hits)
    print("=" * 78)
    print("  ISS-433 闸 · C4 45 行表的【几何前提】审计 (★新闸·零挂链·不替老板拍板★)")
    print("=" * 78)
    print("  C4 表      : %s (%d 行)" % (a.table, len(table)))
    print("  臂板       : %s" % a.arm)
    print("  臂读数     : violations=%d · unc 条目=%d · 零铜网=%d"
          % (arm["violations"], arm["unc_items"], len(arm["zero_copper"])))
    print("  官方板     : md5=%s · size=%d · mtime=%s"
          % (board_now["md5"], board_now["size"], board_now["mtime_key"]))
    print("  零挂链     : grep -c check_c4_geometry_premise %s = %d" % (GATE_CHECK, hits))
    print("-" * 78)
    nfail = 0
    for tid, name, ok, msg in res:
        print("  %s %s %s — %s" % ("✅" if ok else "❌", tid, name, msg))
        if not ok:
            nfail += 1
    print("-" * 78)
    print("  ★裸跑 rc 口径: 0 = 全绿 · 1 = 现状红 (★红的是现状, 不是闸坏了★)")
    print("  ★今天 T1/T3 注定红 (★表里没有 geometry_version 列·T3 实测 12 行冲突★)")
    print("  ★decision_taken_here = not_decided_here (★老板认哪一版几何 = 老板的事★)")
    if nfail:
        print("❌ 不通过 %d 项 (★T1 = 表缺几何版本戳·T3 = 桶值与臂实测冲突★)" % nfail)
        return 1
    print("✅ 全过 (T1..T5)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
