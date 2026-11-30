#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_s8_baseline_aware_gate.py —— ★★【S8 目标名单的【基线感知】闸】★★ (★ISS-440 · hw-lead · 2026-11-30★)

★★**本闸回答的唯一问题 (★题面原文★)** ★★
★**「S8 目标名单重读器在【板那一趟的真基线板】上, 现在会不会【自己判自己红】? 若会, 改法是什么?」** ★
★ ⇒ 现有 `HW/check_s8_target_list.py` 的分级自检常量 (`EXPECT_REQUIRED=23` / `EXPECT_FLOAT=1` / `EXPECT_TBD=0`)
★   **是【官方板那一次的读数】** ⇒ ★**换一块板跑, 必然对不上** ★
★ ⇒ 本闸给出的改法 = ★**把「绝对读数自检」换成「【相对参照板的逐网集合差】自检」** ★

★★★**为什么必须是【集合差】而不是【计数差】 (★MEMORY 铁律★)** ★★★
★**「unconnected 变少」≠「板子更好」** ⇒ 同理 ★**「零铜网变少」≠「板子更好」** ⇒
★**一律用【逐网集合差】, 不许拿计数差当改善** ★
★★**实测铁证 (★本闸自跑读数★)**: 官方板 unc 45 条 / 43 网名 ⇒ 臂板 unc 29 条 / 28 网名 (★计数【变少】了★)
★★   但逐网集合差 = ★**臂新坏 7 条** ★(`BAT` `CSI_D0_CK_N` `CSI_MCLK` `CSI_MCLK_SRC` `KEY_VOL_P` `LED_B` `VBUS_DET_D`)
★★   + ★**臂修好 22 条** ★ ⇒ ★**45 → 29 这个读数【本身】是对的, 但它掩盖了 7 条倒退** ★★

★★★**本闸的判据 (★五道·逐条机器可判★)** ★★★
★**T1** ★**逐网集合差判据** ★ ⇒ 跑两块板 (参照板 + 候选板), 逐条输出:
★   ① **退铜名单** = {参照板有铜 ⇒ 候选板零铜}
★   ② **新坏名单** = {参照板不 unc ⇒ 候选板 unc}
★   ⇒ ★**官方板自跑必须 = 空 (绿) · 臂板必须 = 7 条新坏 + 1 条退铜 (红)** ★
★   ⇒ 这道闸【能分出官方板与臂板】= ★**真有牙齿** ★
★★
★**T2** ★**不变量判据 (★Q1 的判决落地★)** ★ ⇒ 判「分级自检是否【相对参照板】」:
★   ★**候选板每一级 (必需/可悬空/待定) 的网名集合, 必须与参照板同级的网名集合逐条相等 (差集为空)** ★
★   ⇒ ★**官方板自跑: 三级差集全空 ⇒ 绿** ★
★   ⇒ ★**臂板: 待定级差集 = {`CSI_MCLK_SRC`} ⇒ 红** ★ (★这正是题面 §0③ 点名的那条网★)
★   ⇒ ★**反向用例**: 造一块【把官方板某条已布网改成零铜】的沙盒板 ⇒ 闸必须当场判红 ★
★★
★**T3** ★**fail-closed** ★ ⇒ 输入缺失 / 板读不出 / 参照板缺失 ⇒ ★**判红, 不许判绿** ★
★★
★**T4** ★**零写板自证** ★ ⇒ 板三证 (md5 / size / mtime ns) 前后逐字未变 + ★三张真源表 md5 未变** ★
★★
★**T5** ★**零挂链自证** ★ ⇒ `state/gate_check.py` 里 grep 本闸名 = 0 ★

★★★**铁律 (★本闸每次跑都打印★)** ★★★
★**判据顺序 = 先【可比性】(★`HW/check_board_comparable_gate.py` 是另一把尺子★) → 再【本闸的逐网集合差】→ 最后才看计数**
★**「靶更小」≠「板子更好」** (★45 → 29 掩盖了 7 条倒退★)
★**本闸只出尺子 + 判决, 不许改板 / 不许落表 / 不许改既有闸判据 / 不许代拍** ★

★★**用法** ★★
  python3 HW/check_s8_baseline_aware_gate.py <候选板> [--baseline <参照板>]
      ★参照板只读, 不许改★; 不给 --baseline ⇒ 不出参照列 (⇒ 只跑 T3/T4/T5, 判决仍 fail-closed)
  python3 HW/check_s8_baseline_aware_gate.py --selftest
      ★末行必须逐字 `ALL TESTS PASS`★

★**退出码**: 0 = 绿 · 1 = 红 (现状不合格 · 本单交 main 裁) · 2 = 参数错 / 自测失败
"""
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
KICAD_SH = os.path.join(PROJ, "state", "kicad.sh")
CACHE_DIR = os.path.join(PROJ, "tmp", "iss440", "cache")

# ★★**参照板缺省 = 官方板 (★本闸的「基线」默认锚★)** ★★
DEFAULT_BASELINE = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")

# ★★**三张真源表 (★T4 零落表自证用★)** ★★
SOURCE_TABLES = [
    os.path.join(PROJ, "HW", "netlist_v1.csv"),
    os.path.join(PROJ, "HW", "netlist_v1_pins.csv"),
    os.path.join(PROJ, "HW", "BOM_v1.csv"),
]

# ═══════════════════════════════════════════════════════════════════════
# ★**分级口径 (★逐字沿用 ISS-339 的已裁口径·★本闸不改·只重算「相对参照板」★★)** ★*
# ═══════════════════════════════════════════════════════════════════════
REQUIRED_SINGLE = [
    "CAM_RESET_N", "LED_G_D", "USB_CC2", "JTAG_TDI",
    "UART_RX", "SPI_SCLK_BOOT", "SPI_MOSI_BOOT", "SPI_MISO_BOOT",
]
FLOAT_OK = ["FSIN_OUT"]
DIFF_PREFIXES = ("CSI_D0_", "DSI_D0_")


def classify(net):
    """★返回 (分级串, 备注) —— ★逐字沿用 ISS-339 `check_s8_target_list.py` 的口径★"""
    if net in REQUIRED_SINGLE:
        return "[必需]", "单端脚"
    if net in FLOAT_OK:
        return "[可悬空]", "板侧标 NC"
    for p in DIFF_PREFIXES:
        if net.startswith(p):
            return "[必需]", "高速差分腿"
    return "[待定]", "未列入已裁口径"


# ═══════════════════════════════════════════════════════════════════════
# ★**板文件解析 (★只读·逐字沿用 ISS-339 的行级状态机★)** ★*
# ═══════════════════════════════════════════════════════════════════════
def parse_board(path):
    """★返回 dict: net_seg / net_cu / pad_cnt / dnp_pads / segs / vias
       ★解析思路 = ISS-339 `HW/check_s8_target_list.py` 的同款行级状态机★"""
    net_seg = {}
    net_cu = {}
    pad_cnt = {}
    dnp_pads = {}
    segs = 0
    vias = 0
    cur = None
    net = None
    x1 = y1 = x2 = y2 = None
    depth = 0
    fp_depth = None
    fp_dnp = False
    with open(path, encoding="utf-8", errors="ignore") as f:
        for ln in f:
            s = ln.strip()
            if fp_depth is not None and depth < fp_depth:
                fp_depth = None
                fp_dnp = False
            if fp_depth is None and s.startswith("(footprint "):
                fp_depth = depth + s.count("(")
                fp_dnp = False
            delta = s.count("(") - s.count(")")
            try:
                if s == "(segment":
                    cur = "seg"; net = None; x1 = y1 = x2 = y2 = None
                    continue
                if s == "(via":
                    cur = "via"; net = None
                    continue
                if s == "(pad" or s.startswith("(pad "):
                    cur = "pad"; net = None
                    continue
                if cur is None:
                    continue
                if s == ")":
                    if cur == "seg":
                        segs += 1
                        if net:
                            net_seg[net] = net_seg.get(net, 0) + 1
                            if None not in (x1, y1, x2, y2):
                                net_cu[net] = net_cu.get(net, 0.0) + \
                                    math_hypot(x2 - x1, y2 - y1)
                    elif cur == "via":
                        vias += 1
                    elif cur == "pad":
                        if net:
                            pad_cnt[net] = pad_cnt.get(net, 0) + 1
                            if fp_dnp:
                                dnp_pads[net] = dnp_pads.get(net, 0) + 1
                    cur = None
                    net = None
                    continue
                m = re.match(r'\(net\s+(?:"([^"]+)"|(\d+))\)', s)
                if m:
                    net = m.group(1) if m.group(1) else ("#%s" % m.group(2))
                    continue
                if cur == "seg":
                    m = re.match(r"\(start ([-\d.]+) ([-\d.]+)\)", s)
                    if m:
                        x1, y1 = float(m.group(1)), float(m.group(2))
                        continue
                    m = re.match(r"\(end ([-\d.]+) ([-\d.]+)\)", s)
                    if m:
                        x2, y2 = float(m.group(1)), float(m.group(2))
                        continue
            finally:
                depth += delta
    return {
        "path": path,
        "net_seg": net_seg,
        "net_cu": net_cu,
        "pad_cnt": pad_cnt,
        "dnp_pads": dnp_pads,
        "segs": segs,
        "vias": vias,
    }


def math_hypot(a, b):
    import math
    return math.hypot(a, b)


def zero_copper_pad2(b):
    """★口径② pad≥2 焊盘网口径: 板上零 segment 且焊盘数≥2 的网 (★升序★) ★"""
    return sorted(n for n, c in b["pad_cnt"].items()
                  if c >= 2 and b["net_seg"].get(n, 0) == 0)


def grade_sets(b):
    """★返回 {'[必需]': set, '[可悬空]': set, '[待定]': set} —— ★逐条表按 pad≥2 零铜口径★"""
    out = {"[必需]": set(), "[可悬空]": set(), "[待定]": set()}
    for n in zero_copper_pad2(b):
        out[classify(n)[0]].add(n)
    return out


# ═══════════════════════════════════════════════════════════════════════
# ★**unconnected 读数 (★照抄 ISS-339 的调法·只读·缓存落项目盘★)** ★*
# ═══════════════════════════════════════════════════════════════════════
def _tag(path):
    ab = os.path.abspath(path)
    h = hashlib.sha1(ab.encode("utf-8")).hexdigest()[:8]
    return "%s_%s" % (re.sub(r"[^A-Za-z0-9_.-]", "_", os.path.basename(ab)), h)


def drc_unconnected(board_path, timeout=900):
    """★返回 (unc_net_set, unc_item_count, note) ★
       ★读不到 ⇒ 返回 (None, -1, note) ⇒ ★**调用方必须 fail-closed 判红** ★"""
    os.makedirs(CACHE_DIR, exist_ok=True)
    out = os.path.join(CACHE_DIR, "drc_%s.json" % _tag(board_path))
    d = None
    reused = False
    if os.path.isfile(out):
        try:
            d = json.load(open(out, encoding="utf-8"))
        except Exception:
            d = None
    if d is None:
        cmd = ["bash", KICAD_SH, "pcb", "drc", "--output", out,
               "--severity-error", "--severity-warning", "--format", "json",
               board_path]
        try:
            subprocess.run(cmd, cwd=PROJ, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=timeout)
        except Exception as e:
            return None, -1, "DRC 跑失败: %s" % e
        try:
            d = json.load(open(out, encoding="utf-8"))
        except Exception:
            return None, -1, "DRC 跑完但 JSON 读不到"
    if not isinstance(d, dict) or "unconnected_items" not in d:
        return None, -1, "DRC JSON 结构不对"
    items = d.get("unconnected_items") or []
    names = set()
    for it in items:
        got = []
        for x in (it.get("items") or []):
            m = re.search(r"\[([^\]]+)\]", x.get("description") or "")
            if m:
                got.append(m.group(1))
        for g in got:
            names.add(g)
    viol = len(d.get("violations") or [])
    return names, len(items), "unc %d 项 / %d 网名 · DRC 违规 %d (json %s)" % (
        len(items), len(names), viol, os.path.basename(out))


# ═══════════════════════════════════════════════════════════════════════
# ★**文件三证 + md5 (★T4 零写板 / 零落表自证用★)** ★*
# ═══════════════════════════════════════════════════════════════════════
def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def triple(path):
    """★返回 (md5, size, mtime_ns) ★"""
    st = os.stat(path)
    return md5_of(path), st.st_size, st.st_mtime_ns


# ═══════════════════════════════════════════════════════════════════════
# ★**纯函数判据 (★好测·端到端另测·★MEMORY 铁律: 自测要端到端跑真板★)** ★*
# ═══════════════════════════════════════════════════════════════════════
def set_diff_lists(ref_b, cand_b, ref_unc, cand_unc):
    """★返回 dict:
         retreat : 参照板有铜 ⇒ 候选板零铜   (★退铜名单★)
         gained  : 候选板有铜 ⇒ 参照板零铜   (★救回名单★)
         newbad  : 参照板不 unc ⇒ 候选板 unc  (★新坏名单★)
         fixed   : 参照板 unc ⇒ 候选板不 unc  (★修好名单★)
       ★**一律集合差, 不许用计数差** ★"""
    ref_cu = set(n for n, c in ref_b["net_seg"].items() if c > 0)
    cand_cu = set(n for n, c in cand_b["net_seg"].items() if c > 0)
    retreat = sorted(ref_cu - cand_cu)
    gained = sorted(cand_cu - ref_cu)
    newbad = sorted((cand_unc or set()) - (ref_unc or set()))
    fixed = sorted((ref_unc or set()) - (cand_unc or set()))
    return {"retreat": retreat, "gained": gained,
            "newbad": newbad, "fixed": fixed}


def grade_diff(ref_g, cand_g):
    """★返回 {'[必需]': (参照独有, 候选独有), ...} —— ★逐级差集★"""
    out = {}
    for k in ("[必需]", "[可悬空]", "[待定]"):
        r = set(ref_g.get(k) or [])
        c = set(cand_g.get(k) or [])
        out[k] = (sorted(r - c), sorted(c - r))
    return out


def decide(dl, gd, extra_zero_copper=None):
    """★返回 (verdict, reasons) —— ★纯函数★

    ★★★**方向性铁律 (★本闸最重要的一条★)** ★★★
    ★**「参照独有」= 候选板把那条网布通了 ⇒ 那是【改善】⇒ 只报不算** ★
    ★**「候选独有」= 候选板多出一条参照板上没有的零铜网 ⇒ 那是【倒退】⇒ 一票否决** ★
    ★ ⇒ ★**所以: 判红只看【候选独有】侧, 不看【参照独有】侧** ★
    ★ ★**这正是「unconnected 变少 ≠ 板子更好」的那条铁律在【分级层】上的同构形态** ★
    """
    reasons = []
    if dl["retreat"]:
        reasons.append("★**退铜名单 %d 条 (参照板有铜⇒候选板零铜): %s**"
                       % (len(dl["retreat"]), ", ".join(dl["retreat"])))
    if dl["newbad"]:
        reasons.append("★**新坏名单 %d 条 (参照板不 unc⇒候选板 unc): %s**"
                       % (len(dl["newbad"]), ", ".join(dl["newbad"])))
    if extra_zero_copper:
        reasons.append("★**候选板多出参照板上没有的零铜网 %d 条: %s**"
                       % (len(extra_zero_copper), ", ".join(extra_zero_copper)))
    for k in ("[必需]", "[可悬空]", "[待定]"):
        only_ref, only_cand = gd.get(k, ([], []))
        if only_cand:
            reasons.append(
                "★**分级差集 [%s] 【候选独有】%d 条 (★倒退侧·一票否决★): %s**"
                % (k, len(only_cand), ", ".join(only_cand)))
        if only_ref:
            reasons.append(
                "★分级差集 [%s] 【参照独有】%d 条 (★候选板把它布通了 ⇒ 改善侧·只报不算★): %s"
                % (k, len(only_ref), ", ".join(only_ref)))
    if not reasons:
        return "GREEN", ["★逐网集合差全空 + 三级分级【候选独有】差集全空 ⇒ 绿"]
    # ★**只要有【倒退侧】理由 ⇒ 红; 【改善侧】理由不单独致红** ★
    hard = [r for r in reasons if r.startswith("★**")]
    if not hard:
        return "GREEN", reasons
    return "RED", reasons


# ═══════════════════════════════════════════════════════════════════════
# ★**沙盒板合成 (★T2 反向用例用·★只写项目盘 tmp/iss440/sandbox/★)** ★*
# ═══════════════════════════════════════════════════════════════════════
def _seg_blocks(text):
    """★把 kicad_pcb 文本切成 (kind, block_text) 列表, kind ∈ {'segment','via','other'} ★"""
    out = []
    i = 0
    n = len(text)
    while True:
        j = text.find("\n\t(segment", i)
        if j < 0:
            out.append(("other", text[i:]))
            break
        out.append(("other", text[i:j]))
        k = text.find("\n\t)", j)
        if k < 0:
            out.append(("other", text[j:]))
            break
        out.append(("segment", text[j:k + 3]))
        i = k + 3
    return out


def make_zero_copper_sandbox(src_board, net_name, dst_board):
    """★把 src_board 上 net_name 的【全部 segment】删掉 ⇒ 造出「零铜」沙盒板 ★
       ★只写项目盘 tmp/iss440/sandbox/ ⇒ 零系统 /tmp 写入★"""
    text = open(src_board, encoding="utf-8", errors="ignore").read()
    blocks = _seg_blocks(text)
    kept = []
    removed = 0
    for kind, blk in blocks:
        if kind == "segment" and ('(net "%s")' % net_name) in blk:
            removed += 1
            continue
        kept.append(blk)
    if removed == 0:
        raise RuntimeError("★沙盒合成失败: 官方板上找不到 net=%s 的 segment" % net_name)
    os.makedirs(os.path.dirname(dst_board), exist_ok=True)
    with open(dst_board, "w", encoding="utf-8") as f:
        f.write("".join(kept))
    return removed


# ═══════════════════════════════════════════════════════════════════════
# ★**裸跑 (★T1/T2/T3/T4/T5★)** ★*
# ═══════════════════════════════════════════════════════════════════════
def run_gate(cand, base=None, quiet=False):
    """★返回 rc; ★打印全部读数★"""
    def P(s=""):
        if not quiet:
            print(s)

    P("═══ S8 基线感知闸 (★ISS-440·hw-lead·零写板★) ═══")
    P("  候选板: %s" % cand)
    if base:
        P("  参照板: %s (★只读·不改★)" % base)
    else:
        P("  参照板: (未给 --baseline ⇒ ★不出 T1/T2 集合差⇒ fail-closed 判红★)")
    P("  ★分级口径: ★逐字沿用 ISS-339 的已裁口径 (23 必需 = 15 差分腿 + 8 单端脚 / 1 可悬空 FSIN_OUT / 0 待定)★")
    P("  ★**本闸不判「计数变好」, 只判【逐网集合差】+【分级相对参照板的差集】**★")

    # ── T3 fail-closed 前置: 候选板必须存在且读得出 ──
    if not os.path.isfile(cand):
        P("\n  ❌ T3 fail-closed: 候选板不存在: %s ⇒ 判红" % cand)
        return 1
    try:
        cand_b = parse_board(cand)
    except Exception as e:
        P("\n  ❌ T3 fail-closed: 候选板读不出 (%s) ⇒ 判红" % e)
        return 1
    if cand_b["segs"] == 0 and cand_b["vias"] == 0:
        P("\n  ❌ T3 fail-closed: 候选板读出来是空的 (0 段 / 0 孔) ⇒ 判红")
        return 1

    # ── T4 零写板 / 零落表: 前后三证 ──
    pre_cand = triple(cand)
    pre_base = triple(base) if base and os.path.isfile(base) else None
    pre_tables = {os.path.basename(t): (md5_of(t) if os.path.isfile(t) else None)
                  for t in SOURCE_TABLES}

    P("  候选板统计: 段数 %d · 过孔 %d · 焊盘网 %d · 有铜网 %d"
      % (cand_b["segs"], cand_b["vias"], len(cand_b["pad_cnt"]),
         len([n for n, c in cand_b["net_seg"].items() if c > 0])))
    cand_unc, cand_items, cand_note = drc_unconnected(cand)
    P("  候选板 DRC: %s" % cand_note)
    if cand_unc is None:
        P("\n  ❌ T3 fail-closed: 候选板 unc 读不到 ⇒ 判红")
        return 1

    verdict = "GREEN"
    reasons = []

    if not base:
        P("\n  ❌ T3 fail-closed: ★没有参照板 ⇒ 判不到「相对差集」⇒ 判红**")
        P("     ★(★提示: 本闸的判据是【相对参照板】的逐网集合差 ⇒ 不给 --baseline 就没法判★)")
        verdict = "RED"
        reasons = ["★**无参照板 ⇒ fail-closed 判红**"]
    else:
        if not os.path.isfile(base):
            P("\n  ❌ T3 fail-closed: 参照板不存在: %s ⇒ 判红" % base)
            return 1
        try:
            ref_b = parse_board(base)
        except Exception as e:
            P("\n  ❌ T3 fail-closed: 参照板读不出 (%s) ⇒ 判红" % e)
            return 1
        if ref_b["segs"] == 0 and ref_b["vias"] == 0:
            P("\n  ❌ T3 fail-closed: 参照板读出来是空的 ⇒ 判红")
            return 1
        ref_unc, ref_items, ref_note = drc_unconnected(base)
        P("  参照板统计: 段数 %d · 过孔 %d · 焊盘网 %d · 有铜网 %d"
          % (ref_b["segs"], ref_b["vias"], len(ref_b["pad_cnt"]),
             len([n for n, c in ref_b["net_seg"].items() if c > 0])))
        P("  参照板 DRC: %s" % ref_note)
        if ref_unc is None:
            P("\n  ❌ T3 fail-closed: 参照板 unc 读不到 ⇒ 判红")
            return 1

        # ── T1 逐网集合差 ──
        dl = set_diff_lists(ref_b, cand_b, ref_unc, cand_unc)
        P("\n── T1 · 逐网集合差 (★一律集合差·不许用计数差★) ──")
        P("  ★退铜名单 (参照有铜⇒候选零铜): %d 条 %s"
          % (len(dl["retreat"]), ("· " + ", ".join(dl["retreat"])) if dl["retreat"] else "(空)"))
        P("  ★新坏名单 (参照不 unc⇒候选 unc): %d 条 %s"
          % (len(dl["newbad"]), ("· " + ", ".join(dl["newbad"])) if dl["newbad"] else "(空)"))
        P("  ★救回名单 (参照零铜⇒候选有铜): %d 条 %s"
          % (len(dl["gained"]), ("· " + ", ".join(dl["gained"])) if dl["gained"] else "(空)"))
        P("  ★修好名单 (参照 unc⇒候选不 unc): %d 条 %s"
          % (len(dl["fixed"]), ("· " + ", ".join(dl["fixed"])) if dl["fixed"] else "(空)"))
        P("  ★**计数参考 (★只报不算·★「靶更小」≠「板子更好」★)**: "
          "参照 unc %d 项 / %d 网名 ⇒ 候选 unc %d 项 / %d 网名"
          % (ref_items, len(ref_unc), cand_items, len(cand_unc)))

        # ── T2 分级相对参照板的差集 ──
        ref_g = grade_sets(ref_b)
        cand_g = grade_sets(cand_b)
        gd = grade_diff(ref_g, cand_g)
        ref_zc = set(zero_copper_pad2(ref_b))
        cand_zc = set(zero_copper_pad2(cand_b))
        extra_zc = sorted(cand_zc - ref_zc)
        missing_zc = sorted(ref_zc - cand_zc)
        P("\n── T2 · 分级口径的【基线感知】自检 (★相对参照板·★替代绝对读数常量★) ──")
        P("  ★目标名单 (pad≥2 零铜口径): 参照 %d 条 / 候选 %d 条" % (len(ref_zc), len(cand_zc)))
        P("  ★★候选板【多出】参照板上没有的零铜网: %d 条 %s"
          % (len(extra_zc), ("· " + ", ".join(extra_zc)) if extra_zc else "(空)"))
        P("  ★候选板【少掉】参照板有的零铜网: %d 条 %s"
          % (len(missing_zc), ("· " + ", ".join(missing_zc)) if missing_zc else "(空)"))
        for k in ("[必需]", "[可悬空]", "[待定]"):
            only_ref, only_cand = gd[k]
            P("  %-10s 参照 %2d 条 / 候选 %2d 条 | 【候选独有·倒退侧】%d %s | 【参照独有·改善侧】%d %s"
              % (k, len(ref_g[k]), len(cand_g[k]),
                 len(only_cand), ("(" + ", ".join(only_cand) + ")") if only_cand else "(空)",
                 len(only_ref), ("(" + ", ".join(only_ref) + ")") if only_ref else "(空)"))
        P("  ★**判据: 【候选独有】侧必须全空 (倒退) ⇒ 「换板仍成立」的不变量 = 相对参照板逐条相等, 不是绝对读数**★")
        P("  ★★【参照独有】侧 = 候选板把那些网布通了 ⇒ 改善侧 ⇒ 只报不算 (★「靶更小」≠「板子更好」★)")
        v, rs = decide(dl, gd, extra_zc)
        verdict, reasons = v, rs

    # ── T4 零写板 / 零落表自证 ──
    P("\n── T4 · 零写板 / 零落表 自证 ──")
    post_cand = triple(cand)
    same_board = (pre_cand == post_cand)
    P("  ★候选板三证 前: md5 %s · size %d · mtime_ns %d" % pre_cand)
    P("  ★候选板三证 后: md5 %s · size %d · mtime_ns %d" % post_cand)
    P("  ⇒ 板三证逐字未变: %s" % ("✔ 是" if same_board else "★否 ⇒ 判红★"))
    if base and os.path.isfile(base):
        post_base = triple(base)
        P("  ★参照板三证 前: md5 %s · size %d · mtime_ns %d" % pre_base)
        P("  ★参照板三证 后: md5 %s · size %d · mtime_ns %d" % post_base)
        if pre_base != post_base:
            P("  ⇒ 参照板三证变了 ⇒ 判红")
            verdict = "RED"
            reasons.append("★**参照板三证变了 ⇒ 判红**")
    post_tables = {os.path.basename(t): (md5_of(t) if os.path.isfile(t) else None)
                   for t in SOURCE_TABLES}
    for k in sorted(pre_tables):
        P("  ★真源表 %-22s md5 %s ⇒ %s"
          % (k, pre_tables[k], "未变 ✔" if pre_tables[k] == post_tables[k] else "★变了 ⇒ 判红★"))
        if pre_tables[k] != post_tables[k]:
            verdict = "RED"
            reasons.append("★**真源表 %s 变了 ⇒ 判红**" % k)
    if not same_board:
        verdict = "RED"
        reasons.append("★**候选板三证变了 ⇒ 判红**")

    # ── T5 零挂链自证 ──
    P("\n── T5 · 零挂链 自证 ──")
    gc = os.path.join(PROJ, "state", "gate_check.py")
    if os.path.isfile(gc):
        hits = sum(1 for ln in open(gc, encoding="utf-8", errors="ignore")
                   if "check_s8_baseline_aware_gate" in ln)
        P("  ★`state/gate_check.py` 里 grep 本闸名 = %d ⇒ %s"
          % (hits, "✔ 零挂链 (★挂不挂归 main★)" if hits == 0 else "★已挂链★"))
    else:
        P("  ★`state/gate_check.py` 不存在 ⇒ 判红 (fail-closed)")
        verdict = "RED"
        reasons.append("★**gate_check.py 不存在 ⇒ fail-closed 判红**")

    P("\n── 判决 ──")
    P("  判定: %s" % verdict)
    for r in reasons:
        P("     · %s" % r)
    P("  ★**铁律**: 「靶更小」≠「板子更好」 (★unc 45→29 的净差里藏着 7 条倒退★)")
    P("  ★**判据顺序**: 先【可比性】(`HW/check_board_comparable_gate.py`) → 再【本闸逐网集合差】→ 最后才看计数")
    P("  ★本闸只出尺子 + 判决, 不许改板 / 不许落表 / 不许改既有闸判据 / 不许代拍")
    return 0 if verdict == "GREEN" else 1


# ═══════════════════════════════════════════════════════════════════════
# ★**自测 (★MEMORY 铁律: 自测用【实测的坏案例】当回归用例 + 端到端跑真板★)** ★*
# ═══════════════════════════════════════════════════════════════════════
def self_test():
    print("═══ check_s8_baseline_aware_gate.py --selftest ═══")
    assert os.path.isfile(DEFAULT_BASELINE), "★**官方板不在 ⇒ 闸失效**"
    off = DEFAULT_BASELINE
    arm = os.path.join(PROJ, "tmp", "iss420", "chain", "final_chain.kicad_pcb")

    # ── R1: 纯函数 · 逐网集合差抓得住「补好一条 + 拆碎一条」(★总数持平★) ──
    ref_b = {"net_seg": {"A": 5, "B": 5}}
    cand_b = {"net_seg": {"A": 5, "B": 0}}
    dl = set_diff_lists(ref_b, cand_b, {"A"}, {"A", "B"})
    assert "B" in dl["retreat"], "★退铜名单必须抓到 B"
    assert "B" in dl["newbad"], "★新坏名单必须抓到 B"
    print("✔ R1 纯函数: 逐网集合差抓得住「总数持平但名单变了」(★B 从有铜变零铜+unc★)")

    # ── R2: 纯函数 · 分级差集 (★Q1 的不变量★) ──
    g_ref = {"[必需]": {"X"}, "[可悬空]": {"Y"}, "[待定]": set()}
    g_cand = {"[必需]": {"X"}, "[可悬空]": set(), "[待定]": {"Y"}}
    gd = grade_diff(g_ref, g_cand)
    assert gd["[待定]"] == ([], ["Y"]), "★待定级差集必须抓到 Y"
    assert gd["[可悬空]"] == (["Y"], []), "★可悬空级差集必须抓到 Y"
    print("✔ R2 纯函数: 分级差集抓到「同一条网在两块板上分级不同」(%s)"
          % (gd["[待定]"],))

    # ── R3: 纯函数 · 判定函数 (★含方向性: 改善侧不致红 / 倒退侧致红★) ──
    v, _ = decide({"retreat": [], "gained": [], "newbad": [], "fixed": []},
                  {"[必需]": ([], []), "[可悬空]": ([], []), "[待定]": ([], [])})
    assert v == "GREEN", "★空差集必须绿"
    v, _ = decide({"retreat": ["Z"], "gained": [], "newbad": [], "fixed": []},
                  {"[必需]": ([], []), "[可悬空]": ([], []), "[待定]": ([], [])})
    assert v == "RED", "★退铜非空必须红"
    # ★**方向性反向用例: 候选板多布通了 12 条 ⇒ 参照独有 12 条 ⇒ 只报不算 ⇒ 不许红** ★
    v, rs = decide({"retreat": [], "gained": ["g1"], "newbad": [], "fixed": ["f1"]},
                   {"[必需]": (["X1", "X2"], []), "[可悬空]": ([], []), "[待定]": ([], [])})
    assert v == "GREEN", "★★**改善侧 (参照独有) 不许致红 (★方向性铁律★)**"
    assert any("改善侧" in r for r in rs), "★改善侧理由必须被打印出来 (只报不算·不许藏★)"
    print("✔ R3 纯函数: 判定函数 · 空差集绿 / 退铜非空红 / ★改善侧(参照独有)不致红★")

    # ── R4: 端到端 · 官方板自跑必须绿 (★差集全空★) ──
    rc = run_gate(off, off, quiet=True)
    assert rc == 0, "★★**官方板自跑必须绿 (★相对差集全空★)**"
    print("✔ R4 端到端: 官方板自跑 ⇒ 绿 (★逐网集合差全空 + 三级分级差集全空★)")

    # ── R5: 端到端 · 臂板必须红, 且必须点名 CSI_MCLK_SRC (★题面 §0③★) ──
    if os.path.isfile(arm):
        bo = parse_board(off)
        ba = parse_board(arm)
        uo, io, no = drc_unconnected(off)
        ua, ia, na = drc_unconnected(arm)
        dl = set_diff_lists(bo, ba, uo, ua)
        assert len(dl["newbad"]) == 7, \
            "★★**臂板新坏名单必须是 7 条 (★实测: %s★)**" % dl["newbad"]
        assert "CSI_MCLK_SRC" in dl["retreat"], \
            "★★**退铜名单必须含 CSI_MCLK_SRC (★它就是这条臂唯一退铜网★)**"
        gd = grade_diff(grade_sets(bo), grade_sets(ba))
        assert gd["[待定]"][1] == ["CSI_MCLK_SRC"], \
            "★★**待定级差集候选独有必须是 CSI_MCLK_SRC (★实测: %s★)**" % (gd["[待定]"],)
        rc = run_gate(arm, off, quiet=True)
        assert rc == 1, "★★**臂板必须红 (★红的是【现状】不是闸坏了★)**"
        print("✔ R5 端到端: 臂板 ⇒ 红 (★新坏 7 条 %s·退铜 1 条 %s·待定差集 %s★)"
              % (", ".join(dl["newbad"]), ", ".join(dl["retreat"]),
                 gd["[待定]"][1]))
    else:
        print("⚠️ R5 跳过: 臂板不在 (%s)" % arm)

    # ── R6: 端到端 · 反向用例 (★把官方板某条已布网改成零铜 ⇒ 必须当场判红★) ──
    sb_dir = os.path.join(PROJ, "tmp", "iss440", "sandbox")
    sb = os.path.join(sb_dir, "official_kill_LED_B.kicad_pcb")
    try:
        removed = make_zero_copper_sandbox(off, "LED_B", sb)
        assert removed > 0, "★沙盒合成必须真的删掉段"
        rc = run_gate(sb, off, quiet=True)
        assert rc == 1, "★★**反向用例: 官方板某条已布网改成零铜 ⇒ 闸必须当场判红**"
        # 该沙盒板本身也必须被认出是「退铜」
        bsb = parse_board(sb)
        bo = parse_board(off)
        uo, _, _ = drc_unconnected(off)
        ub, _, _ = drc_unconnected(sb)
        dl = set_diff_lists(bo, bsb, uo, ub)
        assert "LED_B" in dl["retreat"], \
            "★★**反向用例: 退铜名单必须含 LED_B (★实测: %s★)" % dl["retreat"]
        print("✔ R6 端到端反向用例: 官方板删掉 LED_B 的 %d 段铜 ⇒ 退铜名单含 LED_B ⇒ 判红"
              % removed)
    except Exception as e:
        raise AssertionError("★反向用例失败: %s" % e)

    # ── R7: 端到端 · fail-closed (★输入缺失 ⇒ 判红, 不许判绿★) ──
    rc = run_gate(os.path.join(PROJ, "HW", "PCB", "no_such_board_iss440.kicad_pcb"),
                  off, quiet=True)
    assert rc == 1, "★★**fail-closed: 候选板缺失必须判红**"
    rc = run_gate(off, os.path.join(PROJ, "HW", "PCB", "no_such_base_iss440.kicad_pcb"),
                  quiet=True)
    assert rc == 1, "★★**fail-closed: 参照板缺失必须判红**"
    rc = run_gate(off, None, quiet=True)
    assert rc == 1, "★★**fail-closed: 无参照板必须判红 (★本闸判据是相对量★)**"
    print("✔ R7 端到端: fail-closed 三条 (★候选板缺 / 参照板缺 / 无参照板★) ⇒ 全判红")

    print("ALL TESTS PASS")
    return 0


def main(argv):
    if "--selftest" in argv:
        try:
            return self_test()
        except AssertionError as e:
            print("★SELFTEST FAILED: %s" % e)
            return 2
    args = [a for a in argv if not a.startswith("--")]
    base = DEFAULT_BASELINE
    if "--baseline" in argv:
        i = argv.index("--baseline")
        base = argv[i + 1] if i + 1 < len(argv) else None
    if "--no-baseline" in argv:
        base = None
    if not args:
        print(__doc__)
        return 2
    return run_gate(args[0], base)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
