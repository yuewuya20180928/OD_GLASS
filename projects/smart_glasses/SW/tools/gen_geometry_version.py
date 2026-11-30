#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gen_geometry_version.py — ISS-434 · 「板那一趟」C4 45 行表的【几何版本戳】生成器
                                                                          (★零硬编码·只读板·零写板★)

═══════════════════════════════════════════════════════════════════════════════
★**本脚本是谁**: sw-lead · ISS-434 (2026-11-30) · 给一块 `.kicad_pcb` 算【几何版本戳】
★**本脚本解决什么**: ★**「C4 表每行加一列 `geometry_version`, 且生成器不许写死」★★
  ⇒ ISS-433 交回 main 的一句话动作 (★见 SW/BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md §3-0★)
  ⇒ ★**「不许写死」= 不许把一个【会漂的值】写死成常量 ⇒ 指纹必须每次现算** ★

═══════════════════════════════════════════════════════════════════════════════
★★**★ 为什么不能用板 md5 (★本单实测依据, 不是推测★)★★ ★★
  ★**同一版几何的三块臂板, 板 md5 三各不相同**:
    tmp/iss420/iss420_official_anchor_R.kicad_pcb  md5=ee1264457db6…  几何指纹 375ef8572a3697d… ┐
    tmp/iss420/chain/final_chain.kicad_pcb          md5=65adcc134d9d…  几何指纹 375ef8572a3697d… ├ 三者指纹【逐字相同】
    tmp/iss420/clrfix/clrfix_final.kicad_pcb        md5=03f4c002cea6…  几何指纹 375ef8572a3697d… ┘
  ⇒ ★**板 md5 会把同一版几何误判成三版** ⇒ 板 md5 【不能】当几何版本戳 ★
  ★**反向也不成立**: 官方板与臂的【几何指纹】不同 (5357485266f02bcd… vs 375ef8572a3697d…) ⇒
    ★**指纹确实能区分几何** ⇒ 两者【不是】同一件事, 不能互相替代 ★

═══════════════════════════════════════════════════════════════════════════════
★★**★ 本脚本的几何口径 (★逐项写清, 供 main 对拍★)★★ ★★
  ★**口径名**: `fp-pad-netlist` (★规范化【钉位清单】+ 焊盘净表归属 ★)
  ★**纳入的组成项 (三条, 缺一不可)**:
    ① ★**FP 行** = `FP\t<位号>\t<x>\t<y>\t<朝向°>` ★ (封装锚点绝对坐标 + 朝向, 归一到 (-180,180]) ★
    ② ★**PAD 行** = `PAD\t<位号>\t<焊盘号>\t<网名>\t<x>\t<y>` ★ (焊盘【绝对】坐标 + 焊盘所属网名 ★)
    ③ 全部行按字符串【排序】后再 sha256 (★⇒ 与文件里出现的先后顺序无关 ★)
  ★**刻意排除的组成项 (★为什么排除★)**:
    · ★**走线 / 铜箔 / 过孔 / 铺铜** ★ ⇒ ★**同一版几何在不同布线尝试下必须得到同一个戳** ★
      ★⇒ 三块臂板走线量差 3 千多段 (3798 / 4947 / 4947) 而指纹逐字相同, 正是这条排除项的直接证据 ★
    · ★**板框 (Edge.Cuts) 单独不作为组成项** ★ ⇒ ★**它是【板面真源】, 由【板框闸】单独管** ★
      ★⇒ 板框变了 = 换了另一块板 (板三证 md5 会变), 不是【同一块板的另一版几何】 ★
      ★★**注意**: ★**网名是【纳入】项, 板框是【排除】项** ★ ——
      ★★两者都是"会漂的值", 但【漂的语义不同】: 网名变 = 连通关系变了 (几何前提变了) ⇒ 必须改戳;
      ★★板框变 = 这块板被换掉了 ⇒ 归【板三证】管, 不进几何戳 ★★
    · ★**位号字符串 / uuid / 元件值 / 丝印文字 / 属性文本** ★ ⇒ 它们不是【几何】 ★
  ★**★ 网名为什么要纳入 (★这是本单的核心决策之一, 不是拍脑袋★)★★ ★★
    ★**实测 (官方板)**: 官方板 136 个网名 vs 臂 135 个 ⇒ 差集 = `VBUS_5V_CHG` (★臂里没有★)
    ★**实测 (官方板 vs 臂)**: 官方板 186 个封装 vs 臂 185 个 ⇒ 差集 = `C_VBUS_GND` (★臂里没有★)
    ★⇒ 官方板与臂【不只是布线不同, 连【网表归属】都不同】⇒ 若指纹不含网名,
      ★★两个【连通关系不同】的板会拿到同一个戳 ⇒ 戳就【区分不出】桶值的前提有没有变 ★★
    ★⇒ ★**本脚本采用: 几何 (FP+PAD 坐标) + 连通归属 (PAD 的网名) 一起进指纹** ★
      ★★= 【板级真源版本】语义 (★C3 候选的推荐形态★) ★★

═══════════════════════════════════════════════════════════════════════════════
★★**★ 本脚本与 pcbnew 的等价性 (★本机实测, 9 块板逐字一致★)★★ ★★
  ★**为什么不用 pcbnew 直接算**: pcbnew 只在 KiCad AppImage 的 python 里 (★`state/pcbnew_py.sh`★),
    ★**闸与生成器在普通 `python3` 下必须能跑** ⇒ 本脚本是【纯标准库】实现 ★
  ★**但口径必须与 pcbnew 【逐字一致】**, 否则同一块板两个工具算出两个戳 ⇒ 灾难 ★
  ★**本机实测 (★用 `state/pcbnew_py.sh` 跑 pcbnew 侧对照★)**:
    ① 真板 5 块: demo_mainboard / iss420_official_anchor_R / chain/final_chain / clrfix_final / best_unc23
       ⇒ 规范化清单 **diff = 0 行** (★逐字一致★) ★
    ② 旋转沙盒 4 块 (★只改一个封装的 at 朝向: 90 / 270 / -90 / 45★, 真板不动)
       ⇒ diff = 0 行 (★逐字一致★) ★
    ★⇒ ★**口径钉死的证据 = 9 块板 × 0 行 diff** ★
  ★**★ 三个必须复现的坑 (★本单踩过, 写在这里免得后人重踩★)★★ ★★
    ① ★**Y 轴方向**: KiCad 的 Y 向下 ⇒ 焊盘绝对坐标 = `fx + px·cos + py·sin`, `fy - px·sin + py·cos`
      ★★(★写成 Y 向上 ⇒ 4 行 diff, 实测过★)★★
    ② ★**朝向归一**: pcbnew `GetOrientationDegrees()` 归一到 (-180,180] ⇒ 270° 报成 -90°
      ★★(★不归一 ⇒ 沙盒 diff 2 行, 实测过★)★★
    ③ ★**朝向取【原值】算坐标, 报【归一值】**: ★**旋转矩阵用原始角算, FP 行打印归一角** ★★
      ★★(★270 与 -90 在 pcbnew 侧指纹相同 ⇒ 必须归一后才相等, 实测过★)★★

═══════════════════════════════════════════════════════════════════════════════
★★**★ 硬边界 (★一条不许破★)★★ ★★
  · ★**零写板** ★ (只 `open(..., 'rb')` 读; ★**全文不写回板文件; 不用 os.replace 动板**★)
  · ★**零落表** ★ (网表 / 脚表 / BOM 一个字节都不许动)
  · ★**零硬编码指纹常量** ★ (★本文件里【不许出现】任何 64 位 sha256 字面量 ⇒ 见 --selftest 的自检★)
  · ★**零挂链** ★ (不碰 `state/gate_check.py`)
  · ★**沙盒只落项目盘** ★ (★不许落系统 `/tmp`★)
  · ★**不代拍** ★ (本脚本只【算戳】, 不判【老板认哪一版几何】★)

═══════════════════════════════════════════════════════════════════════════════
用法:
    python3 SW/tools/gen_geometry_version.py <board.kicad_pcb> [<board2> …]
    python3 SW/tools/gen_geometry_version.py <board> --json      # ★机器读 (★给闸用★)
    python3 SW/tools/gen_geometry_version.py --selftest           # ★自检 (★反向用例★)
退出码:
    0 = 成功 (★末行 `GEOMETRY_VERSION OK`★)
    1 = 有自检/对拍项不通过 (★逐条打印★)
    2 = 用法错误 / 依赖缺失 / 板读不出
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", ".."))

# ★**沙盒一律落项目盘 (★不许落系统 /tmp★)**
SANDBOX = os.path.join(PROJ, "tmp", "iss434")

# ★★**口径标识 (★写进输出, 免得半年后没人知道这个戳是按什么算的★)**★★
CALIBER_NAME = "fp-pad-netlist"
CALIBER_DESC = (
    "规范化钉位清单 sha256 = sha256( sort( [FP行] + [PAD行] ) ) ; "
    "FP行 = 'FP\\t<位号>\\t<x>\\t<y>\\t<朝向°(归一到(-180,180])>' ; "
    "PAD行 = 'PAD\\t<位号>\\t<焊盘号>\\t<网名>\\t<x绝对>\\t<y绝对>' ; "
    "纳入 = 封装锚点/朝向 + 焊盘绝对坐标 + 焊盘所属网名 ; "
    "排除 = 走线/铜箔/过孔/铺铜 + 板框(Edge.Cuts) + uuid/位号以外文字/元件值"
)

# ★**反引号 + 制表符的规范化分隔符 (★与 pcbnew 侧逐字一致★)**
SEP = "\t"


# ═══════════════════════════════════════════════════════════════════════════
# 板文件解析 (★纯标准库; 不依赖 pcbnew / KiCad★)
# ═══════════════════════════════════════════════════════════════════════════
_FP_SPLIT = re.compile(r"\n\t\(footprint ")
_PAD_SPLIT = re.compile(r"\n\t\t\(pad ")
_REF_RE = re.compile(r'\(property "Reference" "([^"]+)"')
_AT_RE = re.compile(r"\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)")
_PADNUM_RE = re.compile(r'"([^"]*)"')
_PADAT_RE = re.compile(r"\(at ([-\d.]+) ([-\d.]+)")
_PADNET_RE = re.compile(r'\(net "([^"]*)"')
# ★**板框 (Edge.Cuts) 单独算, 只作【参考读数】, 不进几何戳 (★见口径说明★)**
_FRAME_RE = re.compile(
    r"\n\t\(gr_line\n\t\t\(start ([-\d.]+) ([-\d.]+)\)\n\t\t\(end ([-\d.]+) ([-\d.]+)\)"
    r"\n(?:.*?\n)*?\t\t\(layer \"Edge.Cuts\"\)")


def read_board_bytes(path):
    """只读板文件 (★零写板: 只开 'rb'★)"""
    with open(path, "rb") as f:
        return f.read()


def parse_board(text):
    """解析板文件 ⇒ (FP/PAD 规范化清单, 计数读数)

    ★**计数读数是【自证机制】**: ★**三个计数全 0 = 解析器坏了, 不是板子坏了** ★
    ⇒ 本函数一律把计数带出来, 让调用方能当场判真假 (★ISS-434 §4-2 坑★)
    """
    lines = []
    n_fp = 0
    n_pad = 0
    n_net = set()
    n_seg = 0
    n_frame = 0

    for chunk in _FP_SPLIT.split(text)[1:]:
        m = _REF_RE.search(chunk)
        if not m:
            continue
        ref = m.group(1)
        fa = _AT_RE.search(chunk)
        if not fa:
            continue
        fx = float(fa.group(1))
        fy = float(fa.group(2))
        fr_raw = float(fa.group(3)) if fa.group(3) else 0.0
        # ★**朝向: 矩阵用【原值】, 打印用【归一到 (-180,180] 的值】 (★与 pcbnew 同口径★)**
        fr_rep = ((fr_raw + 180.0) % 360.0) - 180.0
        lines.append("FP" + SEP + ref + SEP + ("%.4f" % fx) + SEP + ("%.4f" % fy)
                     + SEP + ("%.1f" % fr_rep))
        n_fp += 1
        c = math.cos(math.radians(fr_raw))
        s = math.sin(math.radians(fr_raw))
        for pc in _PAD_SPLIT.split(chunk)[1:]:
            pm = _PADNUM_RE.match(pc)
            pa = _PADAT_RE.search(pc)
            if not (pm and pa):
                continue
            pn = _PADNET_RE.search(pc)
            net = pn.group(1) if pn else ""
            px = float(pa.group(1))
            py = float(pa.group(2))
            # ★**KiCad Y 向下** ⇒ 绝对坐标 = fx + px·cos + py·sin ; fy - px·sin + py·cos ★
            ax = fx + px * c + py * s
            ay = fy - px * s + py * c
            lines.append("PAD" + SEP + ref + SEP + pm.group(1) + SEP + net
                         + SEP + ("%.4f" % ax) + SEP + ("%.4f" % ay))
            n_pad += 1
            if net:
                n_net.add(net)

    n_seg = len(re.findall(r"\n\t\(segment\b", text))
    n_frame = len(_FRAME_RE.findall(text))

    lines.sort()
    return lines, {
        "n_fp": n_fp,
        "n_pad": n_pad,
        "n_net": len(n_net),
        "n_segment": n_seg,
        "n_frame_edge": n_frame,
    }


def geometry_version_of(path):
    """★**主入口**: 给一块板 ⇒ 几何版本戳 + 口径自述 + 计数读数 ★

    ★**零硬编码**: 本函数里没有任何指纹常量 ⇒ 戳永远是【现算】的 ★
    """
    data = read_board_bytes(path)
    text = data.decode("utf-8", errors="ignore")
    lines, counts = parse_board(text)
    digest = hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()
    counts["board_md5"] = hashlib.md5(data).hexdigest()
    counts["board_size"] = len(data)
    counts["n_canon_lines"] = len(lines)
    return {
        "board": os.path.relpath(path, PROJ).replace(os.sep, "/")
        if path.startswith(PROJ) else path,
        "caliber": CALIBER_NAME,
        "geometry_version": digest,
        "counts": counts,
    }


def frame_digest_of(path):
    """★**板框指纹 (★参考读数, 不进几何戳★)**: sha256 over 排序后的 Edge.Cuts 线段 ★"""
    text = read_board_bytes(path).decode("utf-8", errors="ignore")
    e = set()
    for m in _FRAME_RE.finditer(text):
        e.add(("gr_line", m.group(1), m.group(2), m.group(3), m.group(4)))
    h = hashlib.sha256()
    for x in sorted(e):
        h.update(repr(x).encode())
    return h.hexdigest(), len(e)


# ═══════════════════════════════════════════════════════════════════════════
# 输出
# ═══════════════════════════════════════════════════════════════════════════
def print_human(rec):
    c = rec["counts"]
    print("板            : %s" % rec["board"])
    print("口径          : %s" % rec["caliber"])
    print("几何版本戳    : %s" % rec["geometry_version"])
    print("板 md5 (参考) : %s" % c["board_md5"])
    print("计数自证      : 封装 %d · 焊盘 %d · 网名 %d · 走线 %d · 板框图元 %d · 清单行 %d"
          % (c["n_fp"], c["n_pad"], c["n_net"], c["n_segment"],
             c["n_frame_edge"], c["n_canon_lines"]))
    print("复现命令      : python3 SW/tools/gen_geometry_version.py %s" % rec["board"])


def print_caliber():
    print("=" * 78)
    print("  几何版本戳口径自述 (★本单钉死的口径·main 可逐项对拍★)")
    print("=" * 78)
    print("口径名      : %s" % CALIBER_NAME)
    print("口径定义    : %s" % CALIBER_DESC)
    print("")
    print("纳入 (三条, 缺一不可):")
    print("  ① 封装锚点绝对坐标 + 朝向  ⇒ 挪一个器件 ⇒ 戳必变")
    print("  ② 焊盘绝对坐标              ⇒ 焊盘动 ⇒ 戳必变")
    print("  ③ 焊盘所属网名              ⇒ 改网名/改连通 ⇒ 戳必变 (★板级真源版本语义★)")
    print("")
    print("刻意排除 (★为什么排除★):")
    print("  · 走线/铜箔/过孔/铺铜        ⇒ 同一版几何在不同布线尝试下必须同戳")
    print("  · 板框 Edge.Cuts              ⇒ 属【板面真源】, 归【板三证/板框闸】管")
    print("  · uuid / 元件值 / 丝印文字    ⇒ 不是几何")
    print("")
    print("★**网名【纳入】而板框【排除】: 两者都漂, 但漂的语义不同** ★")
    print("  · 网名变 = 连通关系变了 (几何前提变了) ⇒ 必须改戳")
    print("  · 板框变 = 这块板被换掉了     ⇒ 板三证 md5 会变, 不进几何戳")


# ═══════════════════════════════════════════════════════════════════════════
# --selftest (★反向用例·每条必须真能把它打红★)
# ═══════════════════════════════════════════════════════════════════════════
def selftest():
    print("=" * 78)
    print("  ISS-434 gen_geometry_version.py · --selftest (★反向用例★)")
    print("=" * 78)
    fails = []

    def check(name, cond, detail=""):
        print("  %s %s — %s" % ("✅" if cond else "❌", name, detail))
        if not cond:
            fails.append(name)

    board = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
    if not os.path.exists(board):
        print("  ❌ 官方板不在盘 ⇒ selftest 无法跑")
        return 2

    # (0) 源码里不许出现 64 位 sha256 字面量 (★「不许写死」的自证★)
    src = open(os.path.abspath(__file__), encoding="utf-8").read()
    lits = re.findall(r"[\"'][0-9a-f]{64}[\"']", src)
    check("(0) 本脚本源码里 0 个 64 位 sha256 字面量 (★「不许写死」的自证★)",
          not lits, "命中 %d 个 %s" % (len(lits), lits[:2]))

    # (1) 戳是现算的: 同一块板算两次必须一致
    a = geometry_version_of(board)
    b = geometry_version_of(board)
    check("(1) 同一块板算两次 ⇒ 戳逐字相同 (★证明是现算不是常量★)",
          a["geometry_version"] == b["geometry_version"],
          a["geometry_version"][:16])

    # (2) 计数自证: 三个计数全 0 ⇒ 解析器坏了 (★ISS-434 §4-2 坑★)
    check("(2) 计数自证: 封装/焊盘/网名 三个计数【都】 > 0 (★全 0 = 解析器坏了★)",
          a["counts"]["n_fp"] > 0 and a["counts"]["n_pad"] > 0 and a["counts"]["n_net"] > 0,
          "fp=%d pad=%d net=%d" % (a["counts"]["n_fp"], a["counts"]["n_pad"], a["counts"]["n_net"]))

    # (3) 解析器坏了必须【当场暴露】: 空文本 ⇒ 计数全 0 ⇒ 戳必然与真板不同
    empty_lines, empty_counts = parse_board("")
    check("(3) 解析器对空文本必须给 0 计数 (★自证机制本身可测★)",
          empty_counts["n_fp"] == 0 and empty_counts["n_pad"] == 0
          and empty_counts["n_net"] == 0,
          "fp=%d pad=%d net=%d" % (empty_counts["n_fp"], empty_counts["n_pad"],
                                   empty_counts["n_net"]))
    empty_digest = hashlib.sha256("\n".join(empty_lines).encode("utf-8")).hexdigest()
    check("(3b) 空板算出的戳 ≠ 真板戳 (★坏解析器不可能蒙对★)",
          empty_digest != a["geometry_version"],
          "空=%s 真=%s" % (empty_digest[:12], a["geometry_version"][:12]))

    # (4) 反向: 挪一个器件 ⇒ 戳必须变
    os.makedirs(SANDBOX, exist_ok=True)
    sb = os.path.join(SANDBOX, "_selftest_move.kicad_pcb")
    text = read_board_bytes(board).decode("utf-8", errors="ignore")
    moved = text.replace("\n\t\t(at 93.3 38.5)", "\n\t\t(at 93.4 38.5)", 1)
    check("(4a) 沙盒副本确实改了坐标 (★否则后面的反向用例是假的★)",
          moved != text, "len %d -> %d" % (len(text), len(moved)))
    with open(sb, "w", encoding="utf-8") as f:
        f.write(moved)
    mv = geometry_version_of(sb)
    check("(4b) 挪一个封装 ⇒ 戳必须变 (★几何变了戳就得变★)",
          mv["geometry_version"] != a["geometry_version"],
          "%s -> %s" % (a["geometry_version"][:12], mv["geometry_version"][:12]))

    # (5) 反向: 加一条走线 ⇒ 戳【不许】变 (★同一版几何不同布线 = 同一戳★)
    sb2 = os.path.join(SANDBOX, "_selftest_route.kicad_pcb")
    # ★**加一条【完整】的 segment 块 (★只加行内容不加块 ⇒ 段数不变 ⇒ 反向用例是假的★)**
    new_seg = ("\n\t(segment\n\t\t(start 1 2)\n\t\t(end 3 4)\n\t\t(width 0.25)\n"
               "\t\t(layer \"F.Cu\")\n\t\t(net 0)\n\t)\n")
    routed = text.replace("\n\t(segment\n", new_seg + "\n\t(segment\n", 1)
    check("(5a) 沙盒副本确实加了一条走线 (★否则反向用例是假的★)",
          routed != text, "len %d -> %d" % (len(text), len(routed)))
    with open(sb2, "w", encoding="utf-8") as f:
        f.write(routed)
    rt = geometry_version_of(sb2)
    check("(5b) 加一条走线 ⇒ 戳【不许】变 (★走线被刻意排除★)",
          rt["geometry_version"] == a["geometry_version"],
          "%s -> %s" % (a["geometry_version"][:12], rt["geometry_version"][:12]))
    check("(5c) 但走线【计数】必须 +1 (★证明走线确实被读到了, 不是没读进去★)",
          rt["counts"]["n_segment"] == a["counts"]["n_segment"] + 1,
          "%d -> %d" % (a["counts"]["n_segment"], rt["counts"]["n_segment"]))

    # (6) 反向: 改一个网名 ⇒ 戳必须变 (★网名是纳入项★)
    sb3 = os.path.join(SANDBOX, "_selftest_rename.kicad_pcb")
    renamed = text.replace('"LIGHT_3V3"', '"LIGHT_3V3_ISS434"', 1)
    check("(6a) 沙盒副本确实改了一个网名 (★否则反向用例是假的★)",
          renamed != text, "len %d -> %d" % (len(text), len(renamed)))
    with open(sb3, "w", encoding="utf-8") as f:
        f.write(renamed)
    rn = geometry_version_of(sb3)
    check("(6b) 改一个网名 ⇒ 戳必须变 (★网名是【纳入】项·连通关系变了前提就变了★)",
          rn["geometry_version"] != a["geometry_version"],
          "%s -> %s" % (a["geometry_version"][:12], rn["geometry_version"][:12]))

    # (7) 反向: 改板框 ⇒ 戳【不许】变 (★板框被刻意排除·归板三证管★)
    sb4 = os.path.join(SANDBOX, "_selftest_frame.kicad_pcb")
    framed = text.replace("\n\t\t(end 160 0)", "\n\t\t(end 161 0)", 1)
    check("(7a) 沙盒副本确实改了板框 (★否则反向用例是假的★)",
          framed != text, "len %d -> %d" % (len(text), len(framed)))
    with open(sb4, "w", encoding="utf-8") as f:
        f.write(framed)
    fr = geometry_version_of(sb4)
    check("(7b) 改板框 ⇒ 戳【不许】变 (★板框不在本口径内·归【板三证】管★)",
          fr["geometry_version"] == a["geometry_version"],
          "%s -> %s" % (a["geometry_version"][:12], fr["geometry_version"][:12]))
    fd_a, ne_a = frame_digest_of(board)
    fd_b, ne_b = frame_digest_of(sb4)
    check("(7c) 但板框【指纹】必须变 (★证明板框确实被读到了, 且它【不在】几何戳里★)",
          fd_a != fd_b and ne_a == ne_b,
          "frame %s -> %s (图元数 %d -> %d)" % (fd_a[:12], fd_b[:12], ne_a, ne_b))

    # (8) 真板必须逐字未动 (★零写板自证★)
    after = read_board_bytes(board)
    check("(8) 真板在 selftest 前后逐字节未变 (★零写板★)",
          hashlib.md5(after).hexdigest() == a["counts"]["board_md5"],
          "md5=%s" % a["counts"]["board_md5"])

    # (9) 清理沙盒 (★沙盒只落项目盘★)
    for p in (sb, sb2, sb3, sb4):
        try:
            os.remove(p)
        except OSError:
            pass

    print("-" * 78)
    if fails:
        print("❌ selftest 失败 %d 项: %s" % (len(fails), ", ".join(fails)))
        return 1
    print("ALL TESTS PASS")
    return 0


# ═══════════════════════════════════════════════════════════════════════════
def main(argv=None):
    ap = argparse.ArgumentParser(
        description="ISS-434 C4 45 行表【几何版本戳】生成器 (★零硬编码·只读板·零写板★)")
    ap.add_argument("boards", nargs="*", help="一个或多个 .kicad_pcb 路径")
    ap.add_argument("--json", action="store_true", help="★机器读输出 (★给闸用★)")
    ap.add_argument("--caliber", action="store_true", help="★打印口径自述★")
    ap.add_argument("--frame", action="store_true", help="★附带打印板框指纹 (★参考读数·不进戳★)")
    ap.add_argument("--selftest", action="store_true", help="★自检 (★反向用例★)")
    a = ap.parse_args(argv)

    if a.selftest:
        return selftest()

    if a.caliber:
        print_caliber()
        return 0

    if not a.boards:
        ap.print_usage()
        print("★[拒绝] 至少给一个 .kicad_pcb 路径")
        return 2

    recs = []
    for b in a.boards:
        p = b if os.path.isabs(b) else os.path.join(PROJ, b)
        if not os.path.exists(p):
            print("★[拒绝] 板不在盘: %s" % b)
            return 2
        try:
            rec = geometry_version_of(p)
        except OSError as e:
            print("★[拒绝] 板读不出: %s (%s)" % (b, e))
            return 2
        if a.frame:
            fd, ne = frame_digest_of(p)
            rec["frame_digest"] = fd
            rec["counts"]["n_frame_edge"] = ne
        recs.append(rec)

    if a.json:
        print(json.dumps({"caliber": CALIBER_NAME, "results": recs},
                         ensure_ascii=False, indent=1))
    else:
        for i, rec in enumerate(recs):
            if i:
                print("-" * 78)
            print_human(rec)

    if not a.json:
        print("-" * 78)
        print("★**口径** = %s (★逐项自述见 --caliber★)" % CALIBER_NAME)
        print("★**零硬编码**: 戳 = 现算, 本脚本里没有任何 64 位指纹常量 ★")
        print("★**零写板**: 只读板, 不写回; 沙盒只落 %s ★" % SANDBOX)
        print("GEOMETRY_VERSION OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
