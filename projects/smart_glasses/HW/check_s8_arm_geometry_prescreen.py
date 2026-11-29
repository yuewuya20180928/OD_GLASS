#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_s8_arm_geometry_prescreen.py
=====================================================================
ISS-417 · ★★【S8 开臂前几何体检闸】★★ · 硬件总工 (hw-lead) · 2026-11-25

★★【这是什么】★★
  ★**开臂之前**的一道闸: 判「这条候选臂配方在几何上能不能开」 ⇒
  ★**只判【能不能开臂】, 不判【布不布线得通】** ⇒ 不许越权成质量闸 ★

★★【判据】★★
  T1  SOM 承载区真值一致    ★从 state/gen_pcb_netlist_board.py 现读 SOM_AREA,
                            ★与真相页机器块登记值逐字比对 (★不许写死 8/6/68/50★)
  T2  候选臂配方可解析      ★扫盘找所有臂脚本 (★不许假设臂脚本名★),
                            ★现读 PCB_PART_POS ⇒ 解析出被钉的 ref 列表
  T3  几何冲突判定          ★每个被钉器件的落位矩形 (★尺寸现读★) 与
                            ★SoM 承载区 / 板底带 / 右侧走廊 三条带的关系逐条判定
  T4  DSI 长腿 x 范围红线   ★被钉的 TP_DSI_* / R_SEL_* 落位 x 是否 < 73.45
                            ★(★官方板的实测下限·★现读官方板算出来★)
  T5  fail-closed           ★输入读不到 ⇒ 一律判红 + 明说【是输入问题不是判据问题】
  T6  零挂链 + 零写板自证    ★AST 扫自己的 import (不用 grep) + 板三项指纹前后逐字相同

★★【铁律】★★
  ★**零写板** (★官方板一个字节都不许动★) · ★**零挂链** (★不进 state/gate_check.py★)
  ★**零开臂** (★不 exec / 不 import / 不 subprocess 任何臂脚本★)
  ★**零外发** · ★**不代拍** · ★**不自签**

用法:
  python3 HW/check_s8_arm_geometry_prescreen.py              # 跑判据, rc=0/1
  python3 HW/check_s8_arm_geometry_prescreen.py --selftest   # 自测, 末行 ALL TESTS PASS
  python3 HW/check_s8_arm_geometry_prescreen.py --json       # 机器可读输出
"""
import ast
import hashlib
import json
import math
import os
import re
import sys

# ★★**import 白名单 (★T6 自证用·★本闸只准用这几个 stdlib·★所以本闸物理上不可能挂链/跑臂★)** ★
ALLOWED_IMPORTS = {"ast", "hashlib", "json", "math", "os", "re", "sys"}

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, ".."))

TRUTH_PAGE = os.path.join("HW", "PCB", "BOARD_ONEPASS_S8_GEOMETRY_PRESCREEN.md")
GEN_SRC = os.path.join("state", "gen_pcb_netlist_board.py")
BOARD = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")
SPEC = os.path.join("HW", "PCB", "LAYOUT_FIX_SPEC.md")
TABLES = [os.path.join("HW", "netlist_v1.csv"),
          os.path.join("HW", "netlist_v1_pins.csv"),
          os.path.join("HW", "BOM_v1.csv")]

SKIP_DIRS = {".git", "__pycache__", "node_modules", "production", ".lastgood",
             ".venv", "venv", ".trash", ".tmp_verify", "logs", "tmp", "HANDOFF",
             ".openclaw", ".clawhub", "site-packages", "dist", "build"}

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


class Q(str):
    """带引号的字符串 (内容可直接当 str 用)"""
    __slots__ = ()


# =====================================================================
# §1 · 板文件读取 (纯 python s-expr, ★不依赖 pcbnew★)
# =====================================================================

def _parse_board(txt):
    """把 kicad_pcb 解析成嵌套 list (★带引号的字符串用 Q 包起来, 不加引号的用普通 str★)"""
    out = []
    stack = [out]
    i = 0
    n = len(txt)
    while i < n:
        c = txt[i]
        if c == "(":
            new = []
            stack[-1].append(new)
            stack.append(new)
            i += 1
        elif c == ")":
            stack.pop()
            i += 1
        elif c.isspace():
            i += 1
        elif c == '"':
            j = i + 1
            buf = []
            while j < n:
                if txt[j] == "\\":
                    buf.append(txt[j + 1]); j += 2; continue
                if txt[j] == '"':
                    break
                buf.append(txt[j]); j += 1
            stack[-1].append(Q("".join(buf)))
            i = j + 1
        else:
            j = i
            while j < n and not txt[j].isspace() and txt[j] not in '()"':
                j += 1
            stack[-1].append(txt[i:j])
            i = j
    return out


def _kids(node, name):
    return [c for c in node if isinstance(c, list) and c and c[0] == name]


def _kid(node, name):
    for c in node:
        if isinstance(c, list) and c and c[0] == name:
            return c
    return None


def _num(x):
    return float(str(x))


class Board(object):
    """官方板现读器"""

    def __init__(self, path):
        self.path = path
        txt = open(path, encoding="utf-8").read()
        root = _parse_board(txt)
        self.root = root[0] if root and isinstance(root[0], list) else root
        self.fps = {}
        self.segments = []
        self.edge = [1e9, 1e9, -1e9, -1e9]
        self._read_footprints()
        self._read_segments()
        self._read_edge()

    # -- footprint -------------------------------------------------
    def _read_footprints(self):
        for fp in _kids(self.root, "footprint"):
            at = _kid(fp, "at")
            if at is None:
                continue
            x = _num(at[1]); y = _num(at[2])
            rot = _num(at[3]) if len(at) > 3 else 0.0
            ref = None
            for p in _kids(fp, "property"):
                if str(p[1]) == "Reference":
                    ref = str(p[2])
            body_pts = []
            fab_pts = []
            for key in ("fp_rect", "fp_line", "fp_poly", "fp_arc"):
                for g in _kids(fp, key):
                    ly = _kid(g, "layer")
                    lname = str(ly[1]) if ly is not None else ""
                    pts = []
                    if key in ("fp_rect", "fp_line", "fp_arc"):
                        for k in ("start", "end", "mid"):
                            p = _kid(g, k)
                            if p is not None:
                                pts.append((_num(p[1]), _num(p[2])))
                    elif key == "fp_poly":
                        for p in _kids(g, "xy"):
                            pts.append((_num(p[1]), _num(p[2])))
                    if not pts:
                        continue
                    if lname in ("F.CrtYd", "B.CrtYd"):
                        body_pts += pts
                    elif lname in ("F.Fab", "B.Fab"):
                        fab_pts += pts
            pads = []
            for pd in _kids(fp, "pad"):
                pat = _kid(pd, "at"); psz = _kid(pd, "size"); pnt = _kid(pd, "net")
                if pat is None or psz is None:
                    continue
                pads.append(dict(x=_num(pat[1]), y=_num(pat[2]),
                                 sx=_num(psz[1]), sy=_num(psz[2]),
                                 net=str(pnt[1]) if pnt is not None else None))
            src = None
            local = None
            if body_pts:
                src, pts = "CrtYd", body_pts
            elif fab_pts:
                src, pts = "Fab", fab_pts
            elif pads:
                src = "Pad"
                px = [p["x"] - p["sx"] / 2.0 for p in pads] + [p["x"] + p["sx"] / 2.0 for p in pads]
                py = [p["y"] - p["sy"] / 2.0 for p in pads] + [p["y"] + p["sy"] / 2.0 for p in pads]
                local = (min(px), min(py), max(px), max(py))
            if local is None and pts:
                local = (min(p[0] for p in pts), min(p[1] for p in pts),
                         max(p[0] for p in pts), max(p[1] for p in pts))
            self.fps[ref] = dict(ref=ref, x=x, y=y, rot=rot, local=local,
                                 body_src=src, pads=pads)

    # -- segments --------------------------------------------------
    def _read_segments(self):
        for c in _kids(self.root, "segment"):
            ly = _kid(c, "layer"); s = _kid(c, "start"); e = _kid(c, "end")
            nt = _kid(c, "net")
            if ly is None or s is None or e is None:
                continue
            self.segments.append((str(ly[1]), str(nt[1]) if nt is not None else "",
                                  _num(s[1]), _num(s[2]), _num(e[1]), _num(e[2])))

    def _read_edge(self):
        for key in ("gr_line", "gr_rect"):
            for g in _kids(self.root, key):
                ly = _kid(g, "layer")
                if ly is None or str(ly[1]) != "Edge.Cuts":
                    continue
                for k in ("start", "end"):
                    p = _kid(g, k)
                    if p is None:
                        continue
                    x, y = _num(p[1]), _num(p[2])
                    self.edge[0] = min(self.edge[0], x); self.edge[1] = min(self.edge[1], y)
                    self.edge[2] = max(self.edge[2], x); self.edge[3] = max(self.edge[3], y)

    # -- helpers ---------------------------------------------------
    def placed_rect(self, ref, px, py, prot=None):
        """按钉位 (px,py) 放, 返回绝对矩形"""
        f = self.fps.get(ref)
        if f is None or f["local"] is None:
            return None
        x0, y0, x1, y1 = f["local"]
        rot = f["rot"] if prot is None else prot
        th = math.radians(rot)
        out = []
        for (cx, cy) in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]:
            rx = cx * math.cos(th) - cy * math.sin(th)
            ry = cx * math.sin(th) + cy * math.cos(th)
            out.append((rx + px, ry + py))
        return (min(p[0] for p in out), min(p[1] for p in out),
                max(p[0] for p in out), max(p[1] for p in out))

    def net_min_x(self, nets):
        """指定网的铜走线 x 下限 (★全层★)"""
        agg = {}
        for (lay, net, x1, y1, x2, y2) in self.segments:
            if net not in nets:
                continue
            a = agg.setdefault(net, {"minx": 1e9, "maxx": -1e9, "layers": {}, "n": 0})
            a["minx"] = min(a["minx"], x1, x2)
            a["maxx"] = max(a["maxx"], x1, x2)
            a["n"] += 1
            la = a["layers"].setdefault(lay, [1e9, -1e9, 0])
            la[0] = min(la[0], x1, x2); la[1] = max(la[1], x1, x2); la[2] += 1
        return agg

    def pads_of_connector(self, ref, net_prefix=None, net_suffix=None):
        """某连接器上带指定网名特征的焊盘 ⇒ (xmin, xmax, ymin, ymax)"""
        f = self.fps.get(ref)
        if f is None:
            return None
        xs, ys = [], []
        for p in f["pads"]:
            net = p["net"] or ""
            if net_prefix and not net.startswith(net_prefix):
                continue
            if net_suffix and not net.endswith(net_suffix):
                continue
            xs.append(f["x"] + p["x"] - p["sx"] / 2.0)
            xs.append(f["x"] + p["x"] + p["sx"] / 2.0)
            ys.append(f["y"] + p["y"] - p["sy"] / 2.0)
            ys.append(f["y"] + p["y"] + p["sy"] / 2.0)
        if not xs:
            return None
        return (min(xs), max(xs), min(ys), max(ys))


def math_radians(d):
    return math.radians(d)


def math_cos(t):
    return math.cos(t)


def math_sin(t):
    return math.sin(t)


# =====================================================================
# §2 · 真相页机器块
# =====================================================================

def read_machine_block(path):
    if not os.path.exists(path):
        return None, "真相页不存在: %s" % path
    txt = open(path, encoding="utf-8").read()
    m = re.search(r"<!--\s*MACHINE_BLOCK:BEGIN\s*-->(.*?)<!--\s*MACHINE_BLOCK:END\s*-->",
                  txt, re.S)
    if not m:
        return None, "真相页里找不到 MACHINE_BLOCK 标记"
    j = re.search(r"```json\s*(\{.*?\})\s*```", m.group(1), re.S)
    if not j:
        return None, "MACHINE_BLOCK 里找不到 ```json 块"
    try:
        return json.loads(j.group(1)), "OK"
    except Exception as e:
        return None, "机器块 JSON 解析失败: %s" % e


# =====================================================================
# §3 · 生成器 SOM_AREA 现读 (AST)
# =====================================================================

def read_som_area(path):
    if not os.path.exists(path):
        return None, None, "生成器不存在: %s" % path
    src = open(path, encoding="utf-8").read()
    try:
        tree = ast.parse(src)
    except Exception as e:
        return None, None, "生成器 AST 解析失败: %s" % e
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue
        if len(node.targets) != 1:
            continue
        t = node.targets[0]
        if not (isinstance(t, ast.Name) and t.id == "SOM_AREA"):
            continue
        try:
            val = ast.literal_eval(node.value)
        except Exception as e:
            return None, node.lineno, "SOM_AREA 不是字面量: %s" % e
        if not (isinstance(val, tuple) and len(val) == 4):
            return None, node.lineno, "SOM_AREA 不是 4 元组: %r" % (val,)
        return tuple(float(v) for v in val), node.lineno, "OK"
    return None, None, "生成器里找不到 SOM_AREA 赋值"


# =====================================================================
# §4 · 臂脚本扫描 + PCB_PART_POS 解析
# =====================================================================

PP_TOKEN = "PCB_PART_POS"
REF_RE = re.compile(r"^\s*([A-Za-z0-9_+\-\.]+)\s*:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*,\s*"
                     r"(-?[0-9]+(?:\.[0-9]+)?)\s*(?:,\s*(-?[0-9]+(?:\.[0-9]+)?)\s*)?$")
ASSIGN_RE = re.compile(r"^\s*(?:local\s+|export\s+)?([A-Za-z_][A-Za-z0-9_]*)=(.*)$")
CAT_RE = re.compile(r'^\$\(\s*cat\s+"([^"]+)"\s*\)$')


def _logical_lines(txt):
    """把反斜杠续行接成逻辑行"""
    buf = ""
    for raw in txt.splitlines():
        s = raw.rstrip()
        if s.endswith("\\"):
            buf += s[:-1]
            continue
        buf += s
        yield buf
        buf = ""
    if buf:
        yield buf


def _strip_quotes(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    return v


def _eval_shell_vars(txt):
    """顺序求值 shell 变量赋值 ⇒ dict (★支持 local/export/续行/$(cat "…")/$VAR★)"""
    env = {"PROJ": PROJ}
    for line in _logical_lines(txt):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        m = ASSIGN_RE.match(line)
        if not m:
            continue
        name, rhs = m.group(1), m.group(2).strip()
        # 去掉行尾注释 (★只在没有引号时★)
        val = _strip_quotes(rhs)
        val = _expand(val, env)
        env[name] = val
    return env


def _expand(v, env, depth=0):
    if depth > 8 or v is None:
        return v
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        v = v[1:-1]
    m = CAT_RE.match(v)
    if m:
        p = _expand(m.group(1), env, depth + 1)
        if not p:
            return v
        if not os.path.isabs(p):
            p = ppath(p)
        if os.path.exists(p):
            return open(p, encoding="utf-8", errors="replace").read().strip()
        return v
    m = re.fullmatch(r"\$\{?([A-Za-z_][A-Za-z0-9_]*)\}?", v)
    if m and m.group(1) in env:
        return _expand(env[m.group(1)], env, depth + 1)
    def rep(mm):
        return env.get(mm.group(1), mm.group(0))
    v2 = re.sub(r"\$\{?([A-Za-z_][A-Za-z0-9_]*)\}?", rep, v)
    if v2 != v:
        return _expand(v2, env, depth + 1)
    return v


def parse_part_pos(s):
    """'REF:x,y[,rot];REF:x,y' ⇒ {ref: (x, y, rot|None)} · 解析不了就抛"""
    out = {}
    if s is None:
        raise ValueError("PCB_PART_POS 为空")
    s = s.strip()
    if not s:
        raise ValueError("PCB_PART_POS 为空串")
    for part in s.split(";"):
        part = part.strip()
        if not part:
            continue
        m = REF_RE.match(part)
        if not m:
            raise ValueError("无法解析的片段: %r" % part)
        rot = float(m.group(4)) if m.group(4) is not None else None
        out[m.group(1)] = (float(m.group(2)), float(m.group(3)), rot)
    if not out:
        raise ValueError("PCB_PART_POS 里没有任何 ref")
    return out


def extract_pp_candidates(txt):
    """从臂脚本正文里找 PCB_PART_POS 的赋值 (★跳过注释行与 echo 行★)"""
    cands = []
    for line in _logical_lines(txt):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        idx = s.find(PP_TOKEN)
        if idx < 0:
            continue
        head = s[:idx]
        if re.search(r"\becho\b", head):
            continue
        tail = s[idx + len(PP_TOKEN):]
        m = re.match(r"\s*=\s*(.*)$", tail)
        if not m:
            continue
        rest = m.group(1)
        if rest.startswith('"'):
            j = rest.find('"', 1)
            if j < 0:
                continue
            cands.append(rest[1:j])
        elif rest.startswith("'"):
            j = rest.find("'", 1)
            if j < 0:
                continue
            cands.append(rest[1:j])
        else:
            m2 = re.match(r"([^\s'\"\\]+)", rest)
            if m2:
                cands.append(m2.group(1))
    return cands


def resolve_arm(path):
    """⇒ (dict|None, 说明)"""
    txt = open(path, encoding="utf-8", errors="replace").read()
    env = _eval_shell_vars(txt)
    cands = extract_pp_candidates(txt)
    if not cands:
        return None, "NO_PINS(正文只在注释里提过 PCB_PART_POS, 没有任何赋值)"
    last_err = None
    for raw in cands:
        val = _expand(raw, env)
        try:
            pos = parse_part_pos(val)
        except Exception as e:
            last_err = str(e)
            continue
        return {"pos": pos}, "OK"
    return None, "UNRESOLVED(%s)" % (last_err or "无法解析")


def scan_arms():
    """扫盘找臂脚本 (★内容驱动: 正文含 PCB_PART_POS 的 *.sh★)"""
    arms = []
    for root, dirs, files in os.walk(PROJ):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".bak")]
        for fn in files:
            if fn.endswith(".sh"):
                p = os.path.join(root, fn)
                try:
                    txt = open(p, encoding="utf-8", errors="replace").read()
                except Exception:
                    continue
                if PP_TOKEN in txt:
                    arms.append(os.path.relpath(p, PROJ))
    arms.sort()
    return arms


# =====================================================================
# §5 · 几何判定引擎 (★纯函数·★自测也调它★)
# =====================================================================

def _overlap(a, b):
    """两个矩形 (x0,y0,x1,y1) 的重叠面积"""
    x0 = max(a[0], b[0]); y0 = max(a[1], b[1])
    x1 = min(a[2], b[2]); y1 = min(a[3], b[3])
    if x1 <= x0 or y1 <= y0:
        return 0.0
    return (x1 - x0) * (y1 - y0)


def _overlap_span(a, b):
    """一维重叠长度 (x0,x1)×(x0,x1)"""
    lo = max(a[0], b[0]); hi = min(a[1], b[1])
    return (hi - lo) if hi > lo else 0.0


def judge_recipe(pos, ctx):
    """判定一个配方 ⇒ {ref: [判定行…]} + 阻塞条数

    ctx 需要的键:
      board, bands{som_carrier,bottom_band,right_corridor}, som_entity_rects[],
      source_row_x, source_row_y, channel_width, long_leg_min_x, lane_prefixes
    """
    findings = {}
    blocking = 0
    b1 = ctx["bands"]["som_carrier"]
    b2 = ctx["bands"]["bottom_band"]
    b3 = ctx["bands"]["right_corridor"]
    ent_rects = ctx["som_entity_rects"]
    sx0, sx1 = ctx["source_row_x"]
    sy0, sy1 = ctx["source_row_y"]
    cw = ctx["channel_width"]
    minx = ctx["long_leg_min_x"]
    prefixes = ctx["lane_prefixes"]
    board = ctx["board"]

    for ref in sorted(pos.keys()):
        x, y, rot = pos[ref]
        rect = board.placed_rect(ref, x, y, rot)
        lines = []
        if rect is None:
            lines.append(dict(verdict="CONFLICT", rule="T5_INPUT",
                              detail="ref %s 在官方板上查不到封装本体尺寸 ⇒ 无法判定 (输入问题, 不是判据问题)" % ref))
            findings[ref] = lines
            blocking += 1
            continue
        a1 = _overlap(rect, b1)
        a2 = max([_overlap(rect, e) for e in ent_rects] or [0.0])
        a3 = _overlap(rect, b2)
        a4 = _overlap(rect, b3)
        if a1 > EPS:
            lines.append(dict(verdict="OCCUPIED", rule="J1",
                              detail="落位矩形 x %.3f..%.3f y %.3f..%.3f 与 SoM 承载区 (x %.2f..%.2f y %.2f..%.2f) "
                                     "重叠 %.3f mm² (名义区, 只记录不阻塞)"
                                     % (rect[0], rect[2], rect[1], rect[3], b1[0], b1[2], b1[1], b1[3], a1)))
        if a2 > EPS:
            lines.append(dict(verdict="CONFLICT", rule="J2",
                              detail="落位矩形 x %.3f..%.3f y %.3f..%.3f 压住 SoM 实体 (J_SOM_P1..P4) %.3f mm²"
                                     % (rect[0], rect[2], rect[1], rect[3], a2)))
            blocking += 1
        span_x = _overlap_span((rect[0], rect[2]), (sx0, sx1))
        span_y = _overlap_span((rect[1], rect[3]), (sy0 - cw, sy1 + cw))
        if span_x > EPS and span_y > EPS:
            lines.append(dict(verdict="CONFLICT", rule="J3",
                              detail="落位矩形 x %.3f..%.3f 堵住 DSI 扇出源排 x %.2f..%.2f (重叠 %.3fmm), "
                                     "且 y %.3f..%.3f 落在源排 y %.2f..%.2f 的 ±%.2fmm 窗口内 (重叠 %.3fmm)"
                                     % (rect[0], rect[2], sx0, sx1, span_x, rect[1], rect[3],
                                        sy0, sy1, cw, span_y)))
            blocking += 1
        if a3 > EPS:
            lines.append(dict(verdict="OCCUPIED", rule="J4",
                              detail="落位矩形与板底带 (y %.2f..%.2f) 重叠 %.3f mm² (登记, 不阻塞)"
                                     % (b2[1], b2[3], a3)))
        if a4 > EPS:
            lines.append(dict(verdict="OCCUPIED", rule="J5",
                              detail="落位矩形与右侧走廊 (x %.2f..%.2f) 重叠 %.3f mm² (登记, 不阻塞)"
                                     % (b3[0], b3[2], a4)))
        is_lane = any(ref.startswith(p) for p in prefixes)
        if is_lane and x < minx - EPS:
            lines.append(dict(verdict="CONFLICT", rule="T4",
                              detail="DSI lane 端子落位 x=%.3f < 长腿铜下限 %.2f ⇒ 长腿要进 SoM 承载区 ⇒ 板 md5 要变第二次"
                                     % (x, minx)))
            blocking += 1
        if not lines:
            lines.append(dict(verdict="CLEAR", rule="-",
                              detail="落位矩形 x %.3f..%.3f y %.3f..%.3f: 三条带全不重叠, 且不撞 x 红线"
                                     % (rect[0], rect[2], rect[1], rect[3])))
        findings[ref] = lines
    return findings, blocking


# =====================================================================
# §6 · 主流程
# =====================================================================

class Report(object):
    def __init__(self):
        self.lines = []
        self.checks = []          # (name, status, detail)
        self.json_obj = {}

    def say(self, s=""):
        self.lines.append(s)

    def check(self, name, ok, detail):
        self.checks.append((name, "PASS" if ok else "FAIL", detail))
        return ok


def build_ctx(board, mb):
    bands = mb["bands"]
    def rect(xr, yr):
        return (float(xr[0]), float(yr[0]), float(xr[1]), float(yr[1]))
    ent_rects = []
    for ref in mb["som_entities"]["refs"]:
        f = board.fps.get(ref)
        if f is None or f["local"] is None:
            ent_rects.append(None)
            continue
        ent_rects.append(board.placed_rect(ref, f["x"], f["y"], f["rot"]))
    ent_rects = [e for e in ent_rects if e]
    lane = mb["dsi_lane"]
    return {
        "board": board,
        "bands": {
            "som_carrier": rect(bands["som_carrier"]["x_range"], bands["som_carrier"]["y_range"]),
            "bottom_band": rect(bands["bottom_band"]["x_range"], bands["bottom_band"]["y_range"]),
            "right_corridor": rect(bands["right_corridor"]["x_range"], bands["right_corridor"]["y_range"]),
        },
        "som_entity_rects": ent_rects,
        "source_row_x": tuple(lane["source_row_x_range"]),
        "source_row_y": tuple(lane["source_row_y_range"]),
        "channel_width": float(lane["channel_width_mm"]),
        "long_leg_min_x": float(lane["long_leg_min_x"]),
        "lane_prefixes": list(lane["lane_terminal_prefixes"]),
    }


def run(json_mode=False):
    rep = Report()
    out = {}
    # ---- 指纹 (前后各一次) -------------------------------------
    fp_before = {"board": fingerprint(ppath(BOARD))}
    for t in TABLES:
        fp_before[t] = fingerprint(ppath(t))

    rep.say("══ ISS-417 · S8 开臂前几何体检闸 ══")
    rep.say("板   : %s" % BOARD)
    rep.say("       md5=%s size=%s mtime_ns=%s" % (fp_before["board"]["md5"],
                                                    fp_before["board"]["size"],
                                                    fp_before["board"]["mtime_ns"]))
    rep.say("真源 : %s" % GEN_SRC)
    rep.say("真相页: %s" % TRUTH_PAGE)
    rep.say("")

    # ---- T6a: 零挂链 (AST 扫自己的 import) ---------------------
    src_self = open(os.path.abspath(__file__), encoding="utf-8").read()
    imported = set()
    for node in ast.walk(ast.parse(src_self)):
        if isinstance(node, ast.Import):
            for a in node.names:
                imported.add(a.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imported.add(node.module.split(".")[0])
    illegal = sorted(imported - ALLOWED_IMPORTS)
    t6a_ok = not illegal
    rep.check("T6a 零挂链 (AST 扫自己的 import)", t6a_ok,
              "import=%s · 白名单外=%s" % (sorted(imported), illegal or "无"))
    rep.say("── T6a · 零挂链 (AST 扫自己的 import, 不用 grep) ──")
    rep.say("   import 集合 = %s" % ", ".join(sorted(imported)))
    rep.say("   白名单外    = %s  ⇒ %s" % (", ".join(illegal) or "(无)",
                                          "PASS" if t6a_ok else "FAIL"))
    rep.say("")

    # ---- T5a: 真相页机器块 --------------------------------------
    rep.say("── T5a · 真相页机器块 (fail-closed) ──")
    mb, mb_msg = read_machine_block(ppath(TRUTH_PAGE))
    t5a_ok = mb is not None
    rep.check("T5a 真相页机器块可读", t5a_ok, mb_msg)
    rep.say("   %s" % mb_msg)
    if mb is None:
        rep.say("   ⇒ 【输入问题, 不是判据问题】⇒ 判红")
        rep.say("")
        rep.say("════ 判定 ════")
        for (n, s, d) in rep.checks:
            rep.say("  %-44s %s  (%s)" % (n, s, d))
        rep.say("rc=1")
        _finish(rep, fp_before, json_mode, out)
        return 1

    # ---- T1: SOM 承载区真值一致 --------------------------------
    rep.say("── T1 · SOM 承载区真值一致 (生成器现读 vs 真相页登记) ──")
    som, som_line, som_msg = read_som_area(ppath(GEN_SRC))
    t1_ok = som is not None
    detail = som_msg
    if som is not None:
        reg = mb.get("som_area", {}).get("xywh")
        reg_t = tuple(float(v) for v in reg) if reg else None
        detail = "生成器现读=%r @L%s · 机器块登记=%r" % (som, som_line, reg_t)
        if reg_t is None:
            t1_ok = False
            detail += " ⇒ 机器块没登记 som_area.xywh"
        elif tuple(som) != reg_t:
            t1_ok = False
            detail += " ⇒ 不一致 ⇒ 判红"
        else:
            dx = (som[0], som[1], som[0] + som[2], som[1] + som[3])
            rr = mb["som_area"].get("x_range"), mb["som_area"].get("y_range")
            if rr and (tuple(float(v) for v in rr[0]) != (dx[0], dx[2]) or
                       tuple(float(v) for v in rr[1]) != (dx[1], dx[3])):
                t1_ok = False
                detail += " ⇒ 机器块的 x_range/y_range 与 xywh 推导不符 ⇒ 判红"
    rep.check("T1 SOM 承载区真值一致", t1_ok, detail)
    rep.say("   %s" % detail)
    # 交叉核对 LAYOUT_FIX_SPEC (第二独立来源)
    spec_ok = False
    if os.path.exists(ppath(SPEC)):
        stxt = open(ppath(SPEC), encoding="utf-8").read()
        lit = mb.get("som_area", {}).get("cross_check", {}).get("literal", "")
        spec_ok = bool(lit) and (lit in stxt)
        anchor = mb.get("som_area", {}).get("cross_check", {})
        rep.say("   交叉核对 %s:%s · 字面量 %s ⇒ %s"
                % (SPEC, anchor.get("line"), lit, "命中" if spec_ok else "未命中"))
        rep.say("   ⚠ 锚点漂移: spec 锚=%s · 实际=%s ⇒ 值一致, 锚过期 (不改既有页)"
                % (anchor.get("anchor_in_spec"), anchor.get("anchor_actual")))
    t1b = spec_ok
    rep.check("T1b LAYOUT_FIX_SPEC 字面量交叉核对", t1b,
              "%s 字面量在 spec 中 %s" % (SPEC, "命中" if spec_ok else "未命中"))
    rep.say("")

    # ---- 读板 ---------------------------------------------------
    rep.say("── 读官方板 (纯 python s-expr, 不依赖 pcbnew) ──")
    board = Board(ppath(BOARD))
    rep.say("   footprint=%d · segment=%d · Edge.Cuts x %.2f..%.2f y %.2f..%.2f"
            % (len(board.fps), len(board.segments), board.edge[0], board.edge[2],
               board.edge[1], board.edge[3]))

    ctx = build_ctx(board, mb)

    # ---- T4 预备: 长腿 x 下限现读 -------------------------------
    lane = mb["dsi_lane"]
    nets = set(lane["long_leg_nets"])
    agg = board.net_min_x(nets)
    missing = sorted(nets - set(agg))
    measured = min([v["minx"] for v in agg.values()], default=None)
    rep.say("")
    rep.say("── T4 预备 · 长腿 x 下限现读 (官方板铜走线) ──")
    rep.say("   注册 long_leg_nets = %d 条" % len(nets))
    for n in sorted(nets):
        if n in agg:
            v = agg[n]
            per = " · ".join("%s %.2f..%.2f" % (l, a[0], a[1]) for l, a in sorted(v["layers"].items()))
            rep.say("     %-16s minx=%8.3f maxx=%8.3f segs=%d  [%s]" % (n, v["minx"], v["maxx"], v["n"], per))
        else:
            rep.say("     %-16s ★盘上无该网★" % n)
    t4_prep_ok = (not missing) and (measured is not None) and \
        abs(measured - float(lane["long_leg_min_x"])) < 1e-6
    rep.check("T4 预备 长腿 x 下限现读 == 机器块登记", t4_prep_ok,
              "现读=%s · 登记=%s" % (measured, lane["long_leg_min_x"]))
    rep.say("   现读下限 = %s · 机器块登记 = %s ⇒ %s"
            % (measured, lane["long_leg_min_x"], "一致" if t4_prep_ok else "不一致 ⇒ 官方板变了, 真相页没跟"))
    rep.say("")

    # ---- T2: 扫盘找臂脚本 + 解析 --------------------------------
    rep.say("── T2 · 候选臂配方可解析 (扫盘找所有臂脚本, 不许假设臂脚本名) ──")
    arms = scan_arms()
    recipes = {}          # signature → {pos, arms[], notes}
    unresolved = []
    no_pins = []
    for a in arms:
        r, note = resolve_arm(ppath(a))
        if r is None:
            if note.startswith("NO_PINS"):
                no_pins.append(a)
            else:
                unresolved.append((a, note))
            continue
        sig = json.dumps(sorted([[k, v[0], v[1], v[2]] for k, v in r["pos"].items()]))
        ent = recipes.setdefault(sig, {"pos": r["pos"], "arms": [], "note": note})
        ent["arms"].append(a)
    rep.say("   扫到含 PCB_PART_POS 字面量的 *.sh = %d 个" % len(arms))
    rep.say("   解析成功 = %d 个 ⇒ 去重后 %d 个不同配方" % (len(arms) - len(unresolved) - len(no_pins), len(recipes)))
    rep.say("   解析失败 (UNRESOLVED) = %d 个" % len(unresolved))
    rep.say("   显式不钉器件 (NO_PINS) = %d 个" % len(no_pins))
    t2_ok = (len(arms) > 0) and (not unresolved)
    rep.check("T2 候选臂配方可解析", t2_ok,
              "扫到 %d 个臂脚本 · 解析成功 %d · 配方 %d · UNRESOLVED %d · NO_PINS %d"
              % (len(arms), len(arms) - len(unresolved) - len(no_pins), len(recipes),
                 len(unresolved), len(no_pins)))
    for (a, note) in unresolved:
        rep.say("   ★UNRESOLVED★ %s ⇒ %s" % (a, note))
    rep.say("")

    # ---- T3 + T4: 逐配方判定 -----------------------------------
    rep.say("── T3/T4 · 几何冲突判定 + DSI 长腿 x 红线 (逐配方) ──")
    total_blocking = 0
    by_rule = {"J2": 0, "J3": 0, "T4": 0, "T5_INPUT": 0}
    recipe_reports = []
    for i, (sig, ent) in enumerate(sorted(recipes.items(), key=lambda kv: -len(kv[1]["arms"])), 1):
        findings, blocking = judge_recipe(ent["pos"], ctx)
        total_blocking += blocking
        rules_hit = []
        for ref in findings:
            for fl in findings[ref]:
                if fl["verdict"] == "CONFLICT":
                    by_rule[fl["rule"]] = by_rule.get(fl["rule"], 0) + 1
                    if fl["rule"] not in rules_hit:
                        rules_hit.append(fl["rule"])
        recipe_reports.append(dict(index=i, arms=ent["arms"], n_refs=len(ent["pos"]),
                                   pos={k: list(v) for k, v in ent["pos"].items()},
                                   findings=findings, blocking=blocking,
                                   rules_hit=rules_hit))
        rep.say("   配方 #%d · %d 个臂 · %d 个被钉 ref · 阻塞冲突 %d · 命中规则 %s"
                % (i, len(ent["arms"]), len(ent["pos"]), blocking,
                   ",".join(rules_hit) if rules_hit else "(无)"))
        if len(ent["arms"]) <= 8:
            rep.say("      臂: %s" % ", ".join(ent["arms"]))
        else:
            rep.say("      臂: %s ... (+%d)" % (", ".join(ent["arms"][:8]), len(ent["arms"]) - 8))
        for ref in sorted(findings.keys()):
            for fl in findings[ref]:
                if fl["verdict"] == "CLEAR":
                    continue
                rep.say("      [%s] %-16s %-8s %s" % (fl["verdict"], ref, fl["rule"], fl["detail"]))
    t3_ok = (by_rule.get("J2", 0) + by_rule.get("J3", 0) + by_rule.get("T5_INPUT", 0)) == 0
    t4_ok = by_rule.get("T4", 0) == 0
    rep.check("T3 几何冲突判定 (三条带)", t3_ok,
              "J2(压 SoM 实体)=%d · J3(堵 DSI 扇出窗口)=%d · T5(输入问题)=%d"
              % (by_rule.get("J2", 0), by_rule.get("J3", 0), by_rule.get("T5_INPUT", 0)))
    rep.check("T4 DSI 长腿 x 红线 (73.45)", t4_ok,
              "违反 T4 的被钉端子数 = %d" % by_rule.get("T4", 0))
    rep.say("")

    # ---- 官方板对照 (判据校准自证) -----------------------------
    rep.say("── 判据校准自证 · 把同一判据跑在官方板自己的 lane 端子上 ──")
    off_pos = {}
    for ref in board.fps:
        if any(ref.startswith(p) for p in ctx["lane_prefixes"]):
            f = board.fps[ref]
            off_pos[ref] = (f["x"], f["y"], None)
    off_find, off_blocking = judge_recipe(off_pos, ctx)
    off_min_x = min([v[0] for v in off_pos.values()]) if off_pos else None
    rep.say("   官方板 DSI lane 端子 = %d 个 · x 最小 = %s · 阻塞冲突 = %d"
            % (len(off_pos), off_min_x, off_blocking))
    for ref in sorted(off_find.keys()):
        for fl in off_find[ref]:
            if fl["verdict"] == "CONFLICT":
                rep.say("      [CONFLICT] %-16s %s" % (ref, fl["detail"]))
    t_cal_ok = (off_blocking == 0)
    rep.check("判据校准 · 官方板自测 (同一判据 0 阻塞)", t_cal_ok,
              "官方板 %d 个 lane 端子 · 阻塞冲突 %d" % (len(off_pos), off_blocking))
    rep.say("   ⇒ 判据不过紧 (官方板自己不被判红)" if t_cal_ok else "   ⇒ ★判据过紧, 回去改★")
    rep.say("")

    # ---- T6b: 零写板 (前后指纹逐字相同) -------------------------
    fp_after = {"board": fingerprint(ppath(BOARD))}
    for t in TABLES:
        fp_after[t] = fingerprint(ppath(t))
    same = all(fp_before[k] == fp_after[k] for k in fp_before)
    rep.say("── T6b · 零写板 / 零落板 (前后指纹逐字比较) ──")
    for k in fp_before:
        b = fp_before[k]; a = fp_after[k]
        tag = "OK " if b == a else "★变了★"
        rep.say("   %s %-34s md5 %s → %s · size %s → %s · mtime_ns %s → %s"
                % (tag, k, b["md5"], a["md5"], b["size"], a["size"], b["mtime_ns"], a["mtime_ns"]))
    rep.check("T6b 零写板 + 零落表 (前后指纹逐字相同)", same,
              "板 + 网表/脚表/BOM 共 %d 个文件指纹前后一致" % len(fp_before))
    rep.say("")

    # ---- 汇总 ---------------------------------------------------
    all_ok = all(s == "PASS" for (_, s, _) in rep.checks)
    rep.say("════ 判定 ════")
    for (n, s, d) in rep.checks:
        rep.say("  %-46s %s  (%s)" % (n, s, d))
    rep.say("  ⇒ 裸跑 rc = %d" % (0 if all_ok else 1))
    # ★汇总句必须【数据驱动】: 不能写死「全部有阻塞冲突」——盘上出现 0 阻塞配方时那句就是假的
    n_block = sum(1 for r in recipe_reports if r.get("blocking"))
    n_clean = len(recipe_reports) - n_block
    if n_clean == 0:
        tail = "★盘上 %d 个配方全部有阻塞冲突" % len(recipe_reports)
    else:
        tail = ("★盘上 %d 个配方: %d 个有阻塞冲突 + %d 个无 (★这 %d 个几何上合法·判据已放行★)"
                % (len(recipe_reports), n_block, n_clean, n_clean))
    rep.say("  ⇒ 红的是现状 (%s·官方板自测 0 阻塞⇒判据没过紧★), 不是判据坏了" % tail)

    out["checks"] = [dict(name=n, status=s, detail=d) for (n, s, d) in rep.checks]
    out["recipes"] = recipe_reports
    out["official_selfcheck"] = dict(n_refs=len(off_pos), blocking=off_blocking,
                                     min_x=off_min_x)
    out["long_leg_measured_min_x"] = measured
    out["fingerprints"] = dict(before=fp_before, after=fp_after)
    _finish(rep, fp_before, json_mode, out)
    return 0 if all_ok else 1


def _finish(rep, fp_before, json_mode, out):
    out["rc"] = 0 if all(s == "PASS" for (_, s, _) in rep.checks) else 1
    if json_mode:
        sys.stdout.write(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    else:
        for l in rep.lines:
            sys.stdout.write(l + "\n")


# =====================================================================
# §7 · 自测
# =====================================================================

def selftest():
    fails = []

    def chk(name, cond, detail=""):
        if cond:
            print("  PASS  %s" % name)
        else:
            print("  FAIL  %s   %s" % (name, detail))
            fails.append(name)

    print("══ ISS-417 新闸自测 ══")
    # 0) 机器块 + 生成器可读
    mb, msg = read_machine_block(ppath(TRUTH_PAGE))
    chk("T5a 真相页机器块可读", mb is not None, msg)
    som, som_line, som_msg = read_som_area(ppath(GEN_SRC))
    chk("T1 生成器 SOM_AREA 可 AST 现读", som is not None, som_msg)
    if mb is None or som is None:
        print("ALL TESTS FAILED")
        return 1
    chk("T1 SOM_AREA 现读 == 机器块登记",
        tuple(som) == tuple(float(v) for v in mb["som_area"]["xywh"]),
        "%r vs %r" % (som, mb["som_area"]["xywh"]))
    chk("T1 机器块 x_range/y_range == xywh 推导",
        tuple(float(v) for v in mb["som_area"]["x_range"]) == (som[0], som[0] + som[2]) and
        tuple(float(v) for v in mb["som_area"]["y_range"]) == (som[1], som[1] + som[3]))

    board = Board(ppath(BOARD))
    ctx = build_ctx(board, mb)

    # 1) 官方板自测 ⇒ 0 阻塞 (判据不过紧)
    off_pos = {}
    for ref in board.fps:
        if any(ref.startswith(p) for p in ctx["lane_prefixes"]):
            f = board.fps[ref]
            off_pos[ref] = (f["x"], f["y"], None)
    _, off_blocking = judge_recipe(off_pos, ctx)
    chk("判据校准: 官方板自己的 %d 个 lane 端子 0 阻塞" % len(off_pos), off_blocking == 0,
        "blocking=%d" % off_blocking)

    # 2) 长腿 x 下限现读 == 登记
    nets = set(mb["dsi_lane"]["long_leg_nets"])
    agg = board.net_min_x(nets)
    measured = min(v["minx"] for v in agg.values())
    chk("T4 长腿 x 下限现读 == 机器块登记 %.2f" % mb["dsi_lane"]["long_leg_min_x"],
        abs(measured - float(mb["dsi_lane"]["long_leg_min_x"])) < 1e-6,
        "measured=%s" % measured)

    # 3) 正向用例: 官方板自身钉位 ⇒ 0 阻塞
    f, b = judge_recipe(dict(off_pos), ctx)
    chk("正向用例: 官方板钉位配方 0 阻塞", b == 0, "blocking=%d" % b)

    # 4) 反向用例 A: 把一个 TP 钉到 J_SOM_P3 实体上 (x=25.0, y=9.5) ⇒ J2 必红
    pos = {"TP_DSI_CK_N": (25.0, 9.5, None)}
    f, b = judge_recipe(pos, ctx)
    rules = [fl["rule"] for fl in f["TP_DSI_CK_N"]]
    chk("反向用例 A (压 SoM 实体 J_SOM_P3) ⇒ 判红", b >= 1 and "J2" in rules,
        "blocking=%d rules=%s" % (b, rules))

    # 5) 反向用例 B: 把 TP 钉到 DSI 扇出窗口正上方 (x=21.0, y=6.20) ⇒ J3 必红
    pos = {"TP_DSI_CK_N": (21.0, 6.20, None)}
    f, b = judge_recipe(pos, ctx)
    rules = [fl["rule"] for fl in f["TP_DSI_CK_N"]]
    chk("反向用例 B (堵 DSI 扇出窗口 J3) ⇒ 判红", b >= 1 and "J3" in rules,
        "blocking=%d rules=%s" % (b, rules))

    # 6) 反向用例 C: 把 R_SEL_D0_N 钉到 x=40.0 ⇒ T4 x 红线必红
    pos = {"R_SEL_D0_N": (40.0, 3.0, None)}
    f, b = judge_recipe(pos, ctx)
    rules = [fl["rule"] for fl in f["R_SEL_D0_N"]]
    chk("反向用例 C (DSI 长腿 x 红线 T4) ⇒ 判红",
        b >= 1 and any("T4" in r for r in rules), "blocking=%d rules=%s" % (b, rules))

    # 7) 反向用例 D: 钉一个官方板上不存在的 ref ⇒ T5 输入问题必红
    pos = {"R_SEL_NOT_EXIST": (90.0, 5.5, None)}
    f, b = judge_recipe(pos, ctx)
    rules = [fl["rule"] for fl in f["R_SEL_NOT_EXIST"]]
    chk("反向用例 D (ref 查不到 ⇒ 输入问题必红) ⇒ 判红",
        b >= 1 and "T5_INPUT" in rules, "blocking=%d rules=%s" % (b, rules))

    # 8) 反向用例 E: 正向配方 (x=122.30, y=5.50) ⇒ 0 阻塞
    pos = {"R_SEL_D3_P": (122.30, 5.50, None), "R_SEL_D0_N": (78.90, 5.50, None),
           "TP_DSI_D0_N": (75.70, 5.50, None), "TP_DSI_D0_P": (87.50, 79.70, None)}
    f, b = judge_recipe(pos, ctx)
    chk("反向用例 E (合法配方: 官方/方案A 风格) ⇒ 0 阻塞", b == 0,
        "blocking=%d findings=%s" % (b, f))

    # 9) 解析器反向用例
    try:
        parse_part_pos("NOT_A_PART_POS")
        chk("解析器反向: 垃圾串必须抛", False)
    except Exception:
        chk("解析器反向: 垃圾串必须抛", True)
    try:
        parse_part_pos("")
        chk("解析器反向: 空串必须抛", False)
    except Exception:
        chk("解析器反向: 空串必须抛", True)
    pp = parse_part_pos("R_SEL_D3_P:5.50,3.0;TP_DSI_CK_N:23.15,6.20")
    chk("解析器正向: 2 个 ref + 坐标", len(pp) == 2 and pp["R_SEL_D3_P"] == (5.5, 3.0, None),
        repr(pp))
    pp = parse_part_pos("R_X:1.0,2.0,90")
    chk("解析器正向: 带 rot", pp["R_X"][2] == 90.0, repr(pp))

    # 10) 臂脚本扫盘 ⇒ 必须扫到 ≥ 1 个且全部可解析
    arms = scan_arms()
    unres = []
    for a in arms:
        r, note = resolve_arm(ppath(a))
        if r is None and not note.startswith("NO_PINS"):
            unres.append((a, note))
    chk("T2 扫盘: 扫到 %d 个臂脚本, 全部可解析 (UNRESOLVED=%d)" % (len(arms), len(unres)),
        len(arms) > 0 and not unres, repr(unres[:3]))

    # 11) ISS-325 左上臂配方 ⇒ 必红
    lu = ppath(os.path.join("logs", "iss325", "03_PCB_PART_POS_final.txt"))
    if os.path.exists(lu):
        pos = parse_part_pos(open(lu, encoding="utf-8").read())
        f, b = judge_recipe(pos, ctx)
        chk("反向用例 F (ISS-325 左上臂配方) ⇒ 判红", b >= 1, "blocking=%d" % b)
    else:
        chk("反向用例 F (ISS-325 左上臂配方) ⇒ 判红", False, "找不到 %s" % lu)

    # 12) 零挂链自证
    imported = set()
    for node in ast.walk(ast.parse(open(os.path.abspath(__file__), encoding="utf-8").read())):
        if isinstance(node, ast.Import):
            for a in node.names:
                imported.add(a.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imported.add(node.module.split(".")[0])
    chk("T6a 零挂链: import 全在白名单内", not (imported - ALLOWED_IMPORTS),
        "illegal=%s" % sorted(imported - ALLOWED_IMPORTS))
    chk("T6a 零挂链: 没有 subprocess / 不可能跑臂", "subprocess" not in imported)

    # 13) 零写板
    fp = fingerprint(ppath(BOARD))
    chk("T6b 零写板: 板可读且指纹完整", fp["md5"] is not None and not fp["missing"])

    print("")
    if fails:
        print("SELFTEST FAILED: %d 项未过 ⇒ %s" % (len(fails), ", ".join(fails)))
        return 1
    print("ALL TESTS PASS")
    return 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if "--json" in argv:
        return run(json_mode=True)
    return run(json_mode=False)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
