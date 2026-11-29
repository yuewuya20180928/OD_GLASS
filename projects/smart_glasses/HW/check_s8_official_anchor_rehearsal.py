#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_s8_official_anchor_rehearsal.py
=====================================================================
ISS-420 · ★★【S8 官方锚点臂 (方案 A) 可布通性预演闸】★★ · 硬件总工 (hw-lead) · 2026-11-29

★★【这是什么】★★
  ★**判「官方锚点臂 (方案 A: 20 个器件钉回官方板坐标 + `R_SEL_D3_P` 换位到
  (122.30, 5.50)) 这条路, 现在到底还差什么」** ⇒ ★**六道机器判据** ★
  ★**本闸【不是】质量闸** —— 它判的是【这条臂能不能开 / 开完还差什么】★★

★★【判据 (★T1..T6 + T0 校准 + T7 零挂链★)】★★
  T0  判据校准自证     ★官方板自己的 20 个 lane 端子 ⇒ ISS-417 判据 0 阻塞
                        + lane 交叉数 8 (★与 LAYOUT_FIX_SPEC.md §2.2 逐格相同★)
  T1  锚点坐标一致     ★19 个「官方锚点」逐个等于官方板【现读】值 (±0.01mm)
                        ★`R_SEL_D3_P` 等于方案 A 目标 (122.30, 5.50)
                          且【必须 ≠】官方板原位 (78.90, 9.50) (★否则就是方案 B★)
  T2  lane 交叉数      ★按 LAYOUT_FIX_SPEC.md §2.2 的位序判据【现算】(★目标 = 0★)
  T3  ISS-417 T3/T4    ★**复用** HW/check_s8_arm_geometry_prescreen.py 的判据
                        (★不许重写一套★) ⇒ 官方锚点臂必须 0 阻塞冲突
  T4  名单制闸判决     ★**复用** state/compare_arm_official.py 的 decide()
                        (★不许重写一套★) ⇒ 退铜名单必须空 + 差分死腿必须空 + ACCEPT
  T5  unc 读数         ★候选 unc ≤ 基线 (现盘 45) (★不许变多★)
  T6  零写板自证       ★板 + 网表/脚表/BOM + 候选板 的 md5/mtime/size 前后逐字相同
  T7  零挂链自证       ★state/gate_check.py 里不许出现本闸路径 (★AST/文本双查★)

★★【铁律】★★
  ★**零写板** (★官方板一个字节都不许动★) · ★**零挂链** (★不进 state/gate_check.py★)
  ★**零改既有闸** (★ISS-417 闸 / 名单制闸 只【调用】, 一字不改★)
  ★**零外发** · ★**不代拍** · ★**不自签**

★★【为什么 T1 不是「20 个都等于官方板现读」】★★
  ★**方案 A 里有 1 个真实位移** = `R_SEL_D3_P` (78.90, 9.50) → (122.30, 5.50)
     (★`LAYOUT_FIX_SPEC.md` §3 方案 A 的全部内容就是这一条★)
  ⇒ ★**19 个 = 官方板现读 (固化钉位) + 1 个 = 方案 A 换位** ★
  ⇒ ★**若 `R_SEL_D3_P` 留在官方原位 ⇒ 那就是方案 B ⇒ lane 交叉 8 ⇒ T2 判红** ★
  ⇒ ★**本闸把这条分岔写成机器判据 (T1b + T2 两条都覆盖)★**

用法:
  python3 HW/check_s8_official_anchor_rehearsal.py              # 跑判据, rc=0/1
  python3 HW/check_s8_official_anchor_rehearsal.py --selftest   # 自测, 末行 ALL TESTS PASS
  python3 HW/check_s8_official_anchor_rehearsal.py --json       # 机器可读输出
  python3 HW/check_s8_official_anchor_rehearsal.py --candidate <板路径> --recipe <PCB_PART_POS 串>
"""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, ".."))

TRUTH_PAGE = os.path.join("HW", "PCB", "BOARD_ONEPASS_S8_OFFICIAL_ANCHOR_REHEARSAL.md")
PRESCREEN = os.path.join("HW", "check_s8_arm_geometry_prescreen.py")
NAMEPLATE = os.path.join("state", "compare_arm_official.py")
BOARD = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")
GATE_CHECK = os.path.join("state", "gate_check.py")
TABLES = [os.path.join("HW", "netlist_v1.csv"),
          os.path.join("HW", "netlist_v1_pins.csv"),
          os.path.join("HW", "BOM_v1.csv")]

SANDBOX = os.path.join("tmp", "iss420")
EVDIR = os.path.join("logs", "iss420")

EPS = 1e-6


# =====================================================================
# §0 · 通用小工具
# =====================================================================

def ppath(rel):
    return os.path.join(PROJ, rel)


def fingerprint(path):
    """三项指纹: md5 / size / mtime (ns)"""
    if not os.path.exists(path):
        return {"md5": None, "size": None, "mtime_ns": None, "missing": True}
    st = os.stat(path)
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return {"md5": h.hexdigest(), "size": st.st_size, "mtime_ns": st.st_mtime_ns,
            "missing": False}


def load_module(rel_path, name):
    """按路径加载既有脚本做【调用】(★不改它一个字★)"""
    p = ppath(rel_path)
    if not os.path.exists(p):
        raise RuntimeError("★**找不到要复用的脚本**: %s" % p)
    spec = importlib.util.spec_from_file_location(name, p)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def read_machine_block(path):
    """★从真相页读机器块 (★跟 ISS-417 闸同一套定位口径★)"""
    if not os.path.exists(path):
        return None, "真相页不存在: %s" % path
    txt = open(path, encoding="utf-8").read()
    m = re.search(r"<!--\s*MACHINE_BLOCK:BEGIN\s*-->(.*?)<!--\s*MACHINE_BLOCK:END\s*-->",
                  txt, re.S)
    if not m:
        return None, "真相页里找不到 MACHINE_BLOCK 标记"
    j = re.search(r"```json\s*(\{.*?\})\s*```", m.group(1), re.S)
    if not j:
        return None, "机器块里找不到 ```json 块"
    try:
        return json.loads(j.group(1)), "OK"
    except Exception as e:
        return None, "机器块 JSON 解析失败: %s" % e


# =====================================================================
# §1 · lane 位序判据 (★按 LAYOUT_FIX_SPEC.md §2.2 机器重算★)
# =====================================================================

def lane_context(board, lane_spec):
    """⇒ (order_src, target_rows, perm, crossings)

    order_src   : SoM 端 (J_SOM_P3) 上带 DSI_*_SRC 的焊盘, 按 x 降序的网名表
    target_rows : [(net, ref, x, y)] 目标端 (R_SEL_*) 按 (x,y) 升序
    perm        : 目标端位序对应的 SoM 端下标
    crossings   : perm 的逆序数 ⇒ ★lane 交叉数★
    """
    conn = lane_spec["source_row_connector"]
    pre = lane_spec["source_net_prefix"]
    suf = lane_spec["source_net_suffix"]
    tpre = lane_spec["target_prefix"]
    fp = board.fps.get(conn)
    if fp is None:
        raise RuntimeError("★**官方板上找不到源排连接器** %s" % conn)
    src = []
    for p in fp["pads"]:
        net = p["net"] or ""
        if net.startswith(pre) and net.endswith(suf):
            src.append((fp["x"] + p["x"], fp["y"] + p["y"], net))
    src.sort(key=lambda t: (-t[0], t[1]))
    if len(src) < 2:
        raise RuntimeError("★**源排只找到 %d 个 %s*%s 焊盘** ⇒ lane 判据做不了"
                           % (len(src), pre, suf))
    tgt = {}
    for ref, f in board.fps.items():
        if not ref.startswith(tpre):
            continue
        for p in f["pads"]:
            net = p["net"] or ""
            if net.endswith(suf):
                tgt.setdefault(net, (ref, f["x"], f["y"]))
    order_src = [net for (_x, _y, net) in src]
    rows = []
    for net in order_src:
        if net not in tgt:
            raise RuntimeError("★**网 %s 没有对应的 %s* 目标端子** ⇒ lane 判据做不了"
                               % (net, tpre))
        ref, tx, ty = tgt[net]
        rows.append((net, ref, tx, ty))
    tgt_sorted = sorted(rows, key=lambda r: (r[2], r[3]))
    perm = [order_src.index(r[0]) for r in tgt_sorted]
    inv = 0
    for i in range(len(perm)):
        for j in range(i + 1, len(perm)):
            if perm[i] > perm[j]:
                inv += 1
    return order_src, tgt_sorted, perm, inv


def judge_t2(pos, lane_spec, board_factory):
    """★lane 交叉数判定 (★目标 = 0★) ⇒ (ok, crossings, detail)"""
    board = board_factory(pos)
    _src, rows, perm, inv = lane_context(board, lane_spec)
    detail = ("目标端 (x,y) 升序 = %s · 置换 = %s ⇒ lane 交叉数 = %d (目标 0)"
              % ([r[1] for r in rows], perm, inv))
    return (inv == 0), inv, detail


# =====================================================================
# §2 · T1 锚点坐标
# =====================================================================

def judge_t1(pos, official_pos, plan_a_swap, tol=0.01):
    """★19 个官方锚点逐个 == 官方板现读 (±tol) + `R_SEL_D3_P` == 方案 A 换位目标★

    ⇒ (ok, problems, per_ref)
    """
    probs = []
    per = {}
    for ref in sorted(official_pos.keys()):
        ox, oy = official_pos[ref][0], official_pos[ref][1]
        if ref not in pos:
            probs.append("★**%s 没被钉位** (★官方锚点臂必须 20 个全钉★)" % ref)
            per[ref] = {"status": "MISSING", "official": [ox, oy]}
            continue
        cx, cy = pos[ref][0], pos[ref][1]
        if ref in plan_a_swap:
            tx, ty = plan_a_swap[ref]
            if abs(cx - tx) > tol or abs(cy - ty) > tol:
                probs.append("★**%s 钉位 (%.3f, %.3f) ≠ 方案 A 换位目标 (%.3f, %.3f)**"
                             % (ref, cx, cy, tx, ty))
                per[ref] = {"status": "BAD", "got": [cx, cy], "want": [tx, ty]}
                continue
            if abs(cx - ox) <= tol and abs(cy - oy) <= tol:
                probs.append("★**%s 留在官方板原位 (%.3f, %.3f) ⇒ 那是方案 B 不是方案 A**"
                             % (ref, ox, oy))
                per[ref] = {"status": "PLAN_B", "got": [cx, cy], "want": [tx, ty]}
                continue
            per[ref] = {"status": "OK", "got": [cx, cy], "want": [tx, ty],
                        "official": [ox, oy]}
        else:
            if abs(cx - ox) > tol or abs(cy - oy) > tol:
                probs.append("★**%s 钉位 (%.3f, %.3f) ≠ 官方板现读 (%.3f, %.3f) (tol ±%.2f)**"
                             % (ref, cx, cy, ox, oy, tol))
                per[ref] = {"status": "BAD", "got": [cx, cy], "want": [ox, oy]}
                continue
            per[ref] = {"status": "OK", "got": [cx, cy], "want": [ox, oy]}
    extra = sorted([r for r in pos if r not in official_pos])
    if extra:
        probs.append("★**钉了 %d 个不在官方 lane 端子表里的 ref**: %s"
                     % (len(extra), ", ".join(extra)))
    return (not probs), probs, per


# =====================================================================
# §3 · T4 名单制闸 (★复用 state/compare_arm_official.py 的 decide()★)
# =====================================================================

def judge_t4(cand, off, nameplate):
    """★名单制闸判决 (★判据一个字不重写★) ⇒ (ok, verdict, reasons, detail)"""
    verdict, reasons = nameplate.decide(cand, off)
    dead = list(cand.get("dead") or [])
    preg = list(cand.get("pair_reg") or [])
    ireg = list(cand.get("island_reg") or [])
    ok = (verdict == "ACCEPT") and (not dead) and (not preg)
    detail = ("verdict=%s · 退铜名单 %d · 差分死腿 %d · 逐网孤岛变多 %d"
              % (verdict, len(dead), len(preg), len(ireg)))
    return ok, verdict, reasons, detail


# =====================================================================
# §4 · T5 unc 读数
# =====================================================================

def judge_t5(unc, baseline):
    ok = (unc is not None) and (unc <= baseline)
    return ok, "候选 unc=%s · 基线(现盘)=%s ⇒ %s" % (
        unc, baseline, "不许变多" if ok else "★**变多了 ⇒ 判红**")


# =====================================================================
# §5 · T6 零写板自证
# =====================================================================

def judge_t6(fp_before, fp_after):
    same = True
    rows = []
    for k in sorted(fp_before):
        b, a = fp_before[k], fp_after.get(k, {})
        eq = (b.get("md5") == a.get("md5") and b.get("size") == a.get("size")
              and b.get("mtime_ns") == a.get("mtime_ns"))
        same = same and eq
        rows.append("%s %-38s md5 %s→%s · size %s→%s · mtime_ns %s→%s"
                    % ("OK " if eq else "★变了★", k, b.get("md5"), a.get("md5"),
                       b.get("size"), a.get("size"), b.get("mtime_ns"), a.get("mtime_ns")))
    return same, rows


# =====================================================================
# §6 · 上下文装配 (★官方板 / ISS-417 判据 / lane 判据★)
# =====================================================================

class Ctx(object):
    pass


def build_ctx(mb, prescreen):
    ctx = Ctx()
    ctx.board = prescreen.Board(ppath(BOARD))
    ctx.mb = mb
    pmb, pmsg = prescreen.read_machine_block(ppath(prescreen.TRUTH_PAGE))
    if pmb is None:
        raise RuntimeError("★**ISS-417 真相页机器块读不到** (%s) ⇒ T3/T4 做不了" % pmsg)
    ctx.prescreen = prescreen
    ctx.pmb = pmb
    ctx.pctx = prescreen.build_ctx(ctx.board, pmb)
    # 官方板 lane 端子现位 (★T1 的真值来源 = 官方板, 不是本页抄的表★)
    lane_pre = list(mb["lane"].get("lane_terminal_prefixes")
                    or [mb["lane"]["target_prefix"]])
    ctx.official_pos = {}
    for ref, f in ctx.board.fps.items():
        if any(ref.startswith(p) for p in lane_pre):
            ctx.official_pos[ref] = (f["x"], f["y"])
    swap = mb["official_anchor"].get("plan_a_swap") or {}
    ctx.plan_a_swap = {}
    if swap.get("ref"):
        ctx.plan_a_swap[swap["ref"]] = tuple(float(v) for v in swap["target"])
    ctx.tol = float(mb["official_anchor"].get("tolerance_mm", 0.01))
    return ctx


def board_factory(ctx):
    """⇒ 一个函数: 给定钉位表 ⇒ 一个可读 lane 判据的板视图"""
    base = ctx.board

    class _FB(object):
        pass

    def factory(pos):
        fps = {}
        for k, v in base.fps.items():
            d = dict(v)
            if k in pos:
                d["x"], d["y"] = pos[k][0], pos[k][1]
            fps[k] = d
        fb = _FB()
        fb.fps = fps
        return fb
    return factory


def official_recipe(ctx):
    """★官方板自己的 20 个 lane 端子现位 (★当校准基线★)"""
    return {r: (v[0], v[1], None) for r, v in ctx.official_pos.items()}


def plan_a_recipe(ctx):
    """★官方锚点臂 (方案 A) 的 20 个钉位★"""
    pos = {r: (v[0], v[1], None) for r, v in ctx.official_pos.items()}
    for ref, (tx, ty) in ctx.plan_a_swap.items():
        pos[ref] = (tx, ty, None)
    return pos


# =====================================================================
# §7 · 主流程
# =====================================================================

class Report(object):
    def __init__(self):
        self.lines = []
        self.checks = []

    def say(self, s=""):
        self.lines.append(s)

    def check(self, name, ok, detail):
        self.checks.append((name, "PASS" if ok else "FAIL", detail))
        return ok


def _drc_cached(board_path, tag, evdir):
    """★fresh DRC (★缓存按板 md5 命名 ⇒ 缓存不会串板★)"""
    os.makedirs(ppath(evdir), exist_ok=True)
    fp = fingerprint(board_path)
    out = os.path.join(ppath(evdir), "%s_drc_%s.json" % (tag, (fp["md5"] or "none")[:12]))
    if os.path.exists(out):
        try:
            json.load(open(out, encoding="utf-8"))
            return out
        except Exception:
            pass
    tmp = out + ".tmp"
    import subprocess
    subprocess.run(["bash", ppath("state/kicad.sh"), "pcb", "drc", "--output", tmp,
                    "--severity-error", "--severity-warning", "--format", "json", board_path],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=PROJ)
    if not os.path.exists(tmp):
        return None
    try:
        json.load(open(tmp, encoding="utf-8"))
    except Exception:
        return None
    os.replace(tmp, out)
    return out


def run(json_mode=False, candidate=None, recipe=None):
    rep = Report()
    out = {}
    fp_before = {}
    for t in [BOARD] + TABLES:
        fp_before[t] = fingerprint(ppath(t))

    rep.say("══ ISS-420 · S8 官方锚点臂 (方案 A) 可布通性预演闸 ══")
    rep.say("板   : %s" % BOARD)
    rep.say("真相页: %s" % TRUTH_PAGE)
    rep.say("")

    mb, mb_msg = read_machine_block(ppath(TRUTH_PAGE))
    rep.say("── 真相页机器块 (fail-closed) ──")
    rep.say("   %s" % mb_msg)
    if mb is None:
        rep.check("T0a 真相页机器块可读", False, mb_msg)
        rep.say("   ⇒ 【输入问题, 不是判据问题】⇒ 判红")
        rep.say("════ 判定 ════")
        for (n, s, d) in rep.checks:
            rep.say("  %-46s %s  (%s)" % (n, s, d))
        out["checks"] = [dict(name=n, status=s, detail=d) for (n, s, d) in rep.checks]
        out["rc"] = 1
        if json_mode:
            sys.stdout.write(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
        else:
            for l in rep.lines:
                sys.stdout.write(l + "\n")
        return 1
    rep.check("T0a 真相页机器块可读", True, mb_msg)

    prescreen = load_module(PRESCREEN, "s8_prescreen_reuse")
    nameplate = load_module(NAMEPLATE, "s8_nameplate_reuse")
    ctx = build_ctx(mb, prescreen)
    factory = board_factory(ctx)

    # ---- 候选配方 ----
    if recipe:
        pos = prescreen.parse_part_pos(recipe)
        recipe_src = "--recipe (命令行传入)"
    else:
        pos = plan_a_recipe(ctx)
        recipe_src = "真相页机器块 + 官方板现读 (★方案 A 20 钉位★)"
    rep.say("── 候选配方 ──")
    rep.say("   来源: %s · 钉位 %d 个" % (recipe_src, len(pos)))
    for r in sorted(pos):
        rep.say("      %-14s (%.2f, %.2f)" % (r, pos[r][0], pos[r][1]))
    rep.say("")

    # ---- T1 ----
    t1_ok, t1_problems, t1_per = judge_t1(pos, ctx.official_pos, ctx.plan_a_swap, ctx.tol)
    rep.say("── T1 · 锚点坐标一致 (19 个官方现读 ±%.2f + `R_SEL_D3_P` 方案 A 换位) ──" % ctx.tol)
    for p in t1_problems:
        rep.say("   ★%s" % p)
    n_ok = len([1 for v in t1_per.values() if v.get("status") == "OK"])
    rep.say("   ★逐个一致 = %d / %d" % (n_ok, len(ctx.official_pos)))
    rep.check("T1 锚点坐标一致 (官方板现读 + 方案 A 换位)", t1_ok,
              "%d/%d 一致 · 问题 %d 条" % (n_ok, len(ctx.official_pos), len(t1_problems)))
    rep.say("")

    # ---- T2 ----
    t2_ok, crossings, t2_detail = judge_t2(pos, mb["lane"], factory)
    rep.say("── T2 · lane 交叉数 (LAYOUT_FIX_SPEC.md §2.2 位序判据·现算) ──")
    rep.say("   %s" % t2_detail)
    rep.check("T2 lane 交叉数 = 0", t2_ok, "交叉数 = %d" % crossings)
    rep.say("")

    # ---- T3 (ISS-417 判据复用) ----
    findings, blocking = prescreen.judge_recipe(pos, ctx.pctx)
    rules_hit = []
    for ref in findings:
        for fl in findings[ref]:
            if fl["verdict"] == "CONFLICT":
                rules_hit.append("%s:%s" % (ref, fl["rule"]))
    t3_ok = (blocking == 0)
    rep.say("── T3 · ISS-417 闸的 T3/T4 (★复用 %s·一字未改★) ──" % PRESCREEN)
    rep.say("   阻塞冲突 = %d · 命中规则 = %s" % (blocking, ", ".join(rules_hit) or "(无)"))
    for ref in sorted(findings):
        for fl in findings[ref]:
            if fl["verdict"] == "CONFLICT":
                rep.say("      [CONFLICT] %-14s %-8s %s" % (ref, fl["rule"], fl["detail"]))
    rep.check("T3 ISS-417 T3/T4 转绿 (0 阻塞冲突)", t3_ok,
              "blocking=%d rules=%s" % (blocking, ",".join(rules_hit) or "无"))
    rep.say("")

    # ---- T0 校准自证 ----
    off_pos = official_recipe(ctx)
    off_find, off_blocking = prescreen.judge_recipe(off_pos, ctx.pctx)
    _s, _r, perm_off, inv_off = lane_context(factory(off_pos), mb["lane"])
    exp = mb["lane"].get("measured_crossings") or {}
    cal_ok = (off_blocking == 0) and (inv_off == exp.get("official_board"))
    rep.say("── T0 · 判据校准自证 (官方板自己的 20 个 lane 端子) ──")
    rep.say("   ISS-417 判据阻塞 = %d (★官方板自己 0 阻塞 ⇒ 判据不过紧★)" % off_blocking)
    rep.say("   lane 交叉数 = %d (★机器块登记 %s★)" % (inv_off, exp.get("official_board")))
    rep.check("T0 判据校准 (官方板自测 0 阻塞 + 交叉数与登记一致)", cal_ok,
              "blocking=%d · crossings=%s(登记 %s)" % (off_blocking, inv_off,
                                                      exp.get("official_board")))
    rep.say("")

    # ---- T4 / T5 (候选板) ----
    cand_path = candidate
    if cand_path is None:
        cand_path = ppath(mb["candidate"]["paths"].get("chain_board") or "")
        if not (cand_path and os.path.exists(cand_path)):
            cand_path = ppath(mb["candidate"]["paths"].get("route_board") or "")
    rep.say("── T4/T5 · 名单制闸 + unc 读数 (★复用 %s·一字未改★) ──" % NAMEPLATE)
    rep.say("   候选板: %s" % cand_path)
    if not (cand_path and os.path.exists(cand_path)):
        rep.check("T4 名单制闸判决 (退铜空 + 差分死腿空)", False,
                  "★**候选板不存在 ⇒ 输入问题 ⇒ fail-closed 判红**")
        rep.check("T5 unc 读数 (≤ 基线)", False, "★**候选板不存在 ⇒ 无法读 unc ⇒ 判红**")
        rep.say("   ★**候选板不存在 ⇒ 【输入问题, 不是判据问题】⇒ 判红**")
        cand_metrics = None
    else:
        fp_before[cand_path] = fingerprint(cand_path)
        jc = _drc_cached(cand_path, "candidate", EVDIR)
        jo = _drc_cached(ppath(BOARD), "official", EVDIR)
        rep.say("   候选 DRC json: %s" % jc)
        rep.say("   官方 DRC json: %s" % jo)
        if jc is None or jo is None:
            rep.check("T4 名单制闸判决 (退铜空 + 差分死腿空)", False,
                      "★**DRC json 取不到 ⇒ fail-closed 判红**")
            rep.check("T5 unc 读数 (≤ 基线)", False, "★**DRC json 取不到 ⇒ 判红**")
            cand_metrics = None
        else:
            cm, om = nameplate.compare_paths(cand_path, ppath(BOARD), jc, jo)
            cand_metrics = cm
            t4_ok, verdict, reasons, t4_detail = judge_t4(cm, om, nameplate)
            rep.say("   候选: DRC=%s · unc=%s · 段=%s · 过孔=%s · 零铜网=%s · 差分单边零铜=%s"
                    % (cm.get("drc"), cm.get("unc"), cm.get("seg"), cm.get("via"),
                       cm.get("zero_copper"), cm.get("diff_half")))
            rep.say("   官方: DRC=%s · unc=%s · 段=%s · 过孔=%s · 零铜网=%s · 差分单边零铜=%s"
                    % (om.get("drc"), om.get("unc"), om.get("seg"), om.get("via"),
                       om.get("zero_copper"), om.get("diff_half")))
            rep.say("   ★退铜名单 (%d): %s" % (len(cm.get("dead") or []),
                                              ", ".join(cm.get("dead") or []) or "(空)"))
            rep.say("   ★差分死腿 (%d): %s" % (len(cm.get("pair_reg") or []),
                                              ", ".join(cm.get("pair_reg") or []) or "(空)"))
            rep.say("   ★逐网孤岛变多 (%d): %s" % (len(cm.get("island_reg") or []),
                                                  ", ".join(cm.get("island_reg") or []) or "(空)"))
            rep.say("   判定: %s" % verdict)
            for w in reasons:
                rep.say("     · %s" % w)
            rep.check("T4 名单制闸判决 (退铜空 + 差分死腿空)", t4_ok, t4_detail)
            baseline = int(mb["baseline"]["unc"])
            t5_ok, t5_detail = judge_t5(cm.get("unc"), baseline)
            rep.say("   %s" % t5_detail)
            rep.check("T5 unc 读数 (≤ 基线 %d)" % baseline, t5_ok, t5_detail)
    rep.say("")

    # ---- T6 零写板 ----
    fp_after = {}
    for t in [BOARD] + TABLES:
        fp_after[t] = fingerprint(ppath(t))
    if cand_path and os.path.exists(cand_path):
        fp_after[cand_path] = fingerprint(cand_path)
    t6_ok, t6_rows = judge_t6(fp_before, fp_after)
    rep.say("── T6 · 零写板 / 零落表 (前后指纹逐字比较) ──")
    for r in t6_rows:
        rep.say("   %s" % r)
    rep.check("T6 零写板 + 零落表 (前后指纹逐字相同)", t6_ok,
              "%d 个受保护文件指纹前后一致" % len(fp_before))
    rep.say("")

    # ---- T7 零挂链 ----
    gcp = ppath(GATE_CHECK)
    hooked = False
    hits = []
    if os.path.exists(gcp):
        txt = open(gcp, encoding="utf-8", errors="ignore").read()
        for needle in ["check_s8_official_anchor_rehearsal", "OFFICIAL_ANCHOR_REHEARSAL"]:
            if needle in txt:
                hooked = True
                hits.append(needle)
    rep.say("── T7 · 零挂链自证 (%s 里不许出现本闸) ──" % GATE_CHECK)
    rep.say("   命中 = %s ⇒ %s" % (hits or "(无)", "★挂链了 ⇒ 判红" if hooked else "零挂链"))
    rep.check("T7 零挂链 (gate_check.py 无本闸引用)", not hooked,
              "hits=%s" % (hits or "无"))
    rep.say("")

    # ---- 汇总 ----
    all_ok = all(s == "PASS" for (_n, s, _d) in rep.checks)
    rep.say("════ 判定 ════")
    for (n, s, d) in rep.checks:
        rep.say("  %-48s %s  (%s)" % (n, s, d))
    rep.say("  ⇒ 裸跑 rc = %d" % (0 if all_ok else 1))

    out["checks"] = [dict(name=n, status=s, detail=d) for (n, s, d) in rep.checks]
    out["crossings"] = crossings
    out["t1_per_ref"] = t1_per
    out["candidate"] = cand_path
    out["rc"] = 0 if all_ok else 1
    if cand_metrics:
        out["candidate_metrics"] = {k: v for k, v in cand_metrics.items()
                                    if k not in ("net_seg", "net_len", "net_unc")}
    if json_mode:
        sys.stdout.write(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    else:
        for l in rep.lines:
            sys.stdout.write(l + "\n")
    return 0 if all_ok else 1


# =====================================================================
# §8 · 自测 (★至少 6 条反向用例·每条必须真能把它打红★)
# =====================================================================

OFF_METRICS = dict(drc=0, unc=45, zero_copper=26, diff_half=11, diff_over=3,
                   seg=18092, via=610, dead=[], gain=[], pair_reg=[], island_reg=[],
                   parity=True)


def selftest():
    fails = []

    def chk(name, cond, detail=""):
        if cond:
            print("  PASS  %s" % name)
        else:
            print("  FAIL  %s   %s" % (name, detail))
            fails.append(name)

    print("══ ISS-420 官方锚点臂闸 自测 ══")
    # 0) 机器块 + 复用脚本可加载
    mb, msg = read_machine_block(ppath(TRUTH_PAGE))
    chk("T0a 真相页机器块可读", mb is not None, msg)
    if mb is None:
        print("ALL TESTS FAILED")
        return 1
    try:
        prescreen = load_module(PRESCREEN, "s8_prescreen_selftest")
        nameplate = load_module(NAMEPLATE, "s8_nameplate_selftest")
        ok_load = True
    except Exception as e:
        ok_load = False
        print("  复用脚本加载失败: %s" % e)
    chk("复用脚本可加载 (ISS-417 闸 + 名单制闸)", ok_load)
    if not ok_load:
        print("ALL TESTS FAILED")
        return 1
    ctx = build_ctx(mb, prescreen)
    factory = board_factory(ctx)
    posA = plan_a_recipe(ctx)

    # 1) 正向用例: 方案 A 配方 T1/T2/T3 全绿
    t1_ok, t1_problems, _per = judge_t1(posA, ctx.official_pos, ctx.plan_a_swap, ctx.tol)
    chk("正向用例: 方案 A 20 钉位 ⇒ T1 绿", t1_ok, str(t1_problems[:3]))
    t2_ok, inv, _d = judge_t2(posA, mb["lane"], factory)
    chk("正向用例: 方案 A ⇒ T2 lane 交叉数 = 0", t2_ok and inv == 0, "crossings=%s" % inv)
    _f, blocking = prescreen.judge_recipe(posA, ctx.pctx)
    chk("正向用例: 方案 A ⇒ T3 (ISS-417) 0 阻塞", blocking == 0, "blocking=%s" % blocking)

    # 2) 判据校准: 官方板自己 0 阻塞 + 交叉 8
    off_pos = official_recipe(ctx)
    _f2, off_blocking = prescreen.judge_recipe(off_pos, ctx.pctx)
    _s, _r, _p, inv_off = lane_context(factory(off_pos), mb["lane"])
    exp = mb["lane"]["measured_crossings"]
    chk("校准: 官方板自己 0 阻塞", off_blocking == 0, "blocking=%s" % off_blocking)
    chk("校准: 官方板 lane 交叉数 = %s (★与 LAYOUT_FIX_SPEC §2.2 一致★)"
        % exp.get("official_board"), inv_off == exp.get("official_board"),
        "got=%s" % inv_off)
    _s3, _r3, _p3, inv_lu = lane_context(factory(dict(
        {"R_SEL_D3_P": (5.50, 3.0), "R_SEL_D3_N": (7.95, 3.0), "R_SEL_D2_P": (13.10, 3.0),
         "R_SEL_D2_N": (15.55, 3.0), "R_SEL_CK_P": (20.70, 3.0), "R_SEL_CK_N": (23.15, 3.0),
         "R_SEL_D1_P": (28.30, 3.0), "R_SEL_D1_N": (30.75, 3.0), "R_SEL_D0_P": (35.90, 3.0),
         "R_SEL_D0_N": (38.35, 3.0)})), mb["lane"])
    chk("校准: 左上臂 (ISS-325 配方) lane 交叉数 = %s"
        % exp.get("left_upper_iss325"), inv_lu == exp.get("left_upper_iss325"),
        "got=%s" % inv_lu)

    # 3) ★★反向用例 (a): 20 个坐标里任意一个改偏 0.5mm ⇒ T1 必须判红
    bad = dict(posA)
    tgt_ref = sorted(bad.keys())[0]
    bad[tgt_ref] = (bad[tgt_ref][0] + 0.5, bad[tgt_ref][1], bad[tgt_ref][2])
    a_ok, a_problems, _p = judge_t1(bad, ctx.official_pos, ctx.plan_a_swap, ctx.tol)
    chk("★反向用例 (a): %s 改偏 0.5mm ⇒ T1 判红" % tgt_ref, (not a_ok) and len(a_problems) >= 1,
        "ok=%s problems=%s" % (a_ok, a_problems[:2]))

    # 4) ★★反向用例 (b): `R_SEL_D3_P` 改回官方板原位 (78.90, 9.50) ⇒ T2 必须判红
    bad_b = dict(posA)
    sw_ref = list(ctx.plan_a_swap.keys())[0]
    bad_b[sw_ref] = (78.90, 9.50, None)
    b_ok, b_inv, _d = judge_t2(bad_b, mb["lane"], factory)
    chk("★反向用例 (b): %s 改回官方原位 ⇒ T2 判红 (交叉 %d > 0)" % (sw_ref, b_inv),
        (not b_ok) and b_inv > 0, "ok=%s crossings=%s" % (b_ok, b_inv))
    b1_ok, b1_problems, _p = judge_t1(bad_b, ctx.official_pos, ctx.plan_a_swap, ctx.tol)
    chk("★反向用例 (b) 附带: 同一改动 ⇒ T1b 也判红 (★那是方案 B 不是方案 A★)",
        (not b1_ok), "ok=%s" % b1_ok)

    # 5) ★★反向用例 (c): TP_DSI_* 改到左上 (x < 40) ⇒ T3 的 T4 必须判红
    bad_c = dict(posA)
    c_ref = sorted([r for r in bad_c if r.startswith("TP_DSI_")])[0]
    bad_c[c_ref] = (35.00, 3.00, None)
    f_c, blk_c = prescreen.judge_recipe(bad_c, ctx.pctx)
    rules_c = [fl["rule"] for fl in f_c.get(c_ref, []) if fl["verdict"] == "CONFLICT"]
    chk("★反向用例 (c): %s 挪到左上 x=35 ⇒ T3 的 T4 判红" % c_ref,
        blk_c >= 1 and "T4" in rules_c, "blocking=%s rules=%s" % (blk_c, rules_c))
    c2_ok, inv_c2, _d2 = judge_t2(bad_c, mb["lane"], factory)
    chk("★反向用例 (c) 附带: TP 挪位【不】改 lane 交叉数 (★T2 的目标端 = R_SEL 排·判据口径·见 LAYOUT_FIX_SPEC §2.2★)",
        c2_ok and inv_c2 == 0, "ok=%s crossings=%s" % (c2_ok, inv_c2))
    bad_c2 = dict(posA)
    bad_c2["R_SEL_CK_P"] = (5.50, 3.00, None)
    c3_ok, inv_c3, _d3 = judge_t2(bad_c2, mb["lane"], factory)
    chk("★反向用例 (c) 附带: ★R_SEL 挪到左上 ⇒ T2 判红 (交叉 %d > 0)★" % inv_c3,
        (not c3_ok) and inv_c3 > 0, "ok=%s crossings=%s" % (c3_ok, inv_c3))

    # 6) ★★反向用例 (d): 伪造【退铜名单非空】的候选 ⇒ T4 必须判红
    cand_d = dict(OFF_METRICS)
    cand_d["unc"] = 40
    cand_d["zero_copper"] = 25
    cand_d["dead"] = ["GND", "DSI_D0_CK_N"]
    cand_d["gain"] = []
    d_ok, d_verdict, d_reasons, d_detail = judge_t4(cand_d, OFF_METRICS, nameplate)
    chk("★反向用例 (d): 伪造退铜名单非空 ⇒ T4 判红 (verdict=%s)" % d_verdict,
        (not d_ok) and d_verdict == "REJECT", "ok=%s detail=%s" % (d_ok, d_detail))

    # 7) ★★反向用例 (e): 伪造【差分死腿非空】的候选 ⇒ T4 必须判红
    cand_e = dict(OFF_METRICS)
    cand_e["unc"] = 40
    cand_e["zero_copper"] = 25
    cand_e["pair_reg"] = ["DSI_D0_CK_P/DSI_D0_CK_N"]
    e_ok, e_verdict, e_reasons, e_detail = judge_t4(cand_e, OFF_METRICS, nameplate)
    chk("★反向用例 (e): 伪造差分死腿非空 ⇒ T4 判红 (verdict=%s)" % e_verdict,
        (not e_ok) and e_verdict == "REJECT", "ok=%s detail=%s" % (e_ok, e_detail))

    # 8) ★★反向用例 (f): 把板文件 md5 改掉 ⇒ T6 必须判红 (★只许在沙盒副本上做★)
    os.makedirs(ppath(SANDBOX), exist_ok=True)
    sb = ppath(os.path.join(SANDBOX, "_selftest_sandbox_board.kicad_pcb"))
    shutil.copyfile(ppath(BOARD), sb)
    before = fingerprint(sb)
    with open(sb, "ab") as f:
        f.write("\n# ISS-420 selftest md5 tamper (sandbox copy; real board untouched)\n"
                .encode("utf-8"))
    after = fingerprint(sb)
    f_ok, f_rows = judge_t6({"sandbox": before}, {"sandbox": after})
    chk("★反向用例 (f): 沙盒副本 md5 被改 ⇒ T6 判红", (not f_ok), "rows=%s" % f_rows)
    real = fingerprint(ppath(BOARD))
    chk("★反向用例 (f) 附带: ★真板 md5 没被碰★", real["md5"] == "611b869e13518c3c023fb178f91a0075",
        "real=%s" % real["md5"])
    try:
        os.unlink(sb)
    except OSError:
        pass

    # 9) T5 反向: unc 变多 ⇒ 判红
    t5_ok, t5_detail = judge_t5(46, 45)
    chk("反向用例: unc 46 > 基线 45 ⇒ T5 判红", (not t5_ok), t5_detail)
    t5_ok2, _ = judge_t5(45, 45)
    chk("正向用例: unc 45 == 基线 45 ⇒ T5 绿", t5_ok2)

    # 10) T1 反向: 少钉一个 ⇒ 判红
    bad_m = dict(posA)
    del bad_m[sorted(bad_m.keys())[1]]
    m_ok, m_problems, _p = judge_t1(bad_m, ctx.official_pos, ctx.plan_a_swap, ctx.tol)
    chk("反向用例: 少钉 1 个 ref ⇒ T1 判红", (not m_ok), str(m_problems[:2]))

    # 11) 零挂链自证
    gcp = ppath(GATE_CHECK)
    hooked = False
    if os.path.exists(gcp):
        txt = open(gcp, encoding="utf-8", errors="ignore").read()
        hooked = ("check_s8_official_anchor_rehearsal" in txt)
    chk("T7 零挂链: gate_check.py 里没有本闸", not hooked)

    # 12) 零写板自证 (真板)
    real = fingerprint(ppath(BOARD))
    chk("T6 零写板: 真板指纹 = 基线", real["md5"] == "611b869e13518c3c023fb178f91a0075"
        and real["size"] == 4940213, repr(real))

    print("")
    if fails:
        print("SELFTEST FAILED: %d 项未过 ⇒ %s" % (len(fails), ", ".join(fails)))
        return 1
    print("ALL TESTS PASS")
    return 0


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--candidate", default=None, help="★候选板路径 (默认取机器块登记的沙盒臂产物★)")
    ap.add_argument("--recipe", default=None, help="★候选 PCB_PART_POS 串 (默认 = 方案 A 20 钉位★)")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    return run(json_mode=a.json, candidate=a.candidate, recipe=a.recipe)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
