#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_c4_geometry_version.py — ISS-434 · 「板那一趟」C4 45 行表的【几何版本戳】机器闸
                                                                        (★新闸·零挂链·不替老板拍板★)

═══════════════════════════════════════════════════════════════════════════════
★**本闸是谁**: SW 侧 · sw-lead · ISS-434 (2026-11-30)
★**本闸接谁**: ★**直接接 ISS-433 交回 main 的一句话动作** ★
  「C4 表每行加一列 `geometry_version`, 且生成器不许写死」
  (★见 SW/BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md §3-0 与 §4-4★)

★**本闸判什么 (★T1~T5, 每条都必须能被打红★)**:
  T1  C4 45 行表【每一行】都必须带 `geometry_version` 字段 (★缺 ⇒ 红, 点名缺哪几行★)
  T2  ★**取值必须是【现算出来的】几何指纹, 不是手写常量** ★
      T2a 每行取值 == 对【本表据以生成的那块板】**现算**的指纹 (★写死 ⇒ 板一变就对不上 ⇒ 红★)
      T2b ★**生成器源码里不许出现任何 64 位指纹字面量** (★「不许写死」当场可抓★)
  T3  ★**加版本戳【不许动桶值】** ★
      T3a 45 行 `bucket_c4` 分布必须逐字 = 可布 17 / 不可布 24 / 不可判 4
      ★**2026-12-03 起**: 老板 2026-12-01 09:19「A组3选择C4」⇒ ★**处置落地层 (`logs/iss428/c4_disposition_landing_45.json`) 在盘上** ★
      ⇒ ★**有落地层时: 分布必须逐字等于【落地层】的分布, 且落地层的【现算层】必须逐字等于签收基线** ★
      ⇒ ★**⇒ 桶值只可能被【已落表的老板裁决】动·别的路一条都不许** ★
      T3b ★**45 行【既有字段】必须与生成器现算结果逐字相同** (★除新增的 geometry_version 外★)
          ⇒ ★★这一条就是「桶值一个都没被偷偷改掉」的机器证据★★
  T4  ★**反向**: 有人把某个 `geometry_version` 改成【一个算不出来的串】 ⇒ 必须能把它打红
      (★不许只抓「缺字段」这一个方向★) ⇒ 本条在闸内【自己造一个假戳】并断言被抓★
  T5  边界: 板三证 + 三张真源表 md5 【跑前跑后逐字未变】 · 零挂链 (★grep -c = 0★)
      · 沙盒只落项目盘 (★一个字节不许落系统 /tmp★)

★**本闸不判什么**:
  · 不判桶值【对不对】 (★那是老板的 `c4_disposition`, 本闸一个字节都不碰★)
  · 不判【老板认哪一版几何】 (★板框甲/乙未拍 ⇒ 本闸不代拍★)
  · 不改 C4 表 · 不改既有闸判据 · 不写板 · 不落表 · 不改既有页正文

═══════════════════════════════════════════════════════════════════════════════
★★**★ 退出码口径 (★必须写清, 免得被误读★)★★ ★★
  0 = 全绿 (T1..T5 全 PASS)
  1 = 有不通过项 (★逐条打印★)
  2 = 用法错误 / 依赖缺失 / 关键读数算不出 (★fail-closed, 不许静默跳过★)
★★**★ 今天裸跑 rc = 0 (★盖戳之后·现状全绿★)★★ ★★
  ★**T1 现在绿**: C4 45 行表【已带 `geometry_version` 一列】(★2026-12-02 10:3x main 盖的戳★)
  ★**T2 现在绿**: 每行取值 == 现算指纹 (★45/45 命中★)
  ★**T3 现在绿**: 桶分布 == 落地层 (★21/24/0★) 且 落地层的现算层逐字 == 签收基线 (17/24/4)
      (★且 45 行既有字段与生成器现算结果逐字相同 ⇒ 本机实测 md5 两侧都是同一份★)
  ★**T4 今天必然绿**: 这是【闸的能力自检】⇒ 本条与表现状无关, 只与【闸能不能抓】有关
  ★**T5 今天必然绿**: 板三证与三张真源表跑前跑后逐字未变 + 零挂链 + 沙盒只落项目盘
  ★⇒ ★**红的是【现状】: C4 表还没加这一列 ⇒ 这是本单交给 main 的动作的证据, 不是闸的缺陷** ★

═══════════════════════════════════════════════════════════════════════════════
★★**★ 为什么 T2 能机器判住「不许写死」 (★本单的核心机制·不是口号★)★★ ★★
  ★**「不许写死」不等于「不许写字面量」** —— ★★它等于「不许把一个【会漂的值】写死成常量」★★
  ⇒ ★**那就必须有东西会漂**: 板的几何一改, 指纹就变 ⇒ ★写死的常量【自动对不上】 ⇒ 闸红 ★
  ⇒ ★**T2a** = 逐行拿表里的取值去跟【此刻现算的】指纹对拍 ⇒ 写死 ⇒ 板一动就红 ★
  ⇒ ★**T2b** = 静态扫生成器源码: ★不许出现任何 64 位指纹字面量★ ⇒ 写死当场可抓 (不必等板动) ★
  ★★两个方向合起来 ⇒ 「写死」【在写的那一刻起】就有一道网, 不靠人自觉 ★★

═══════════════════════════════════════════════════════════════════════════════
★★**★ 零挂链 (★硬边界★)★★ ★★
  ★本闸【不在】`state/gate_check.py` 的链里 ⇒ 挂进去今天就恒红 ⇒ 恒红的闸不传递信息
  ⇒ ★**建议: 暂不挂**; 等 C4 表落了这一列 + 本闸转绿后再挂 (★约 2 分钟: 跑一次生成器 + 一次本闸★)
  ⇒ ★**建议挂链的代价**: 本闸裸跑约 3~6 秒 (★内含一次生成器现算 + 一次全量对拍★)
  ⇒ ★自证: `grep -c check_c4_geometry_version state/gate_check.py` ⇒ **0**

★★**★ --selftest 必须有反向用例 (★每条真能把它打红★)★★ ★★
  ★末行逐字 `ALL TESTS PASS` ⇒ rc=0
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)          # ★让本闸能 import 同目录的生成器与表生成器★

# ── 路径 (★一律相对项目根; 不写死任何指纹常量★) ──────────────────────────────
C4_TABLE = "logs/iss428/c4_bucket_table_45.json"
# ★**2026-12-03: C4 处置【落地层】(★老板 2026-12-01 09:19「A组3选择C4」⇒ 4 条条件行的桶可被回改★)**
LANDING_REL = "logs/iss428/c4_disposition_landing_45.json"
TABLE_GENERATOR = "SW/tools/build_c4_bucket_table.py"
GEO_GENERATOR = "SW/tools/gen_geometry_version.py"
GATE_CHECK = "state/gate_check.py"
SOURCE_TABLES = [
    "HW/netlist_v1.csv",
    "HW/netlist_v1_pins.csv",
    "HW/BOM_v1.csv",
]
SANDBOX_REL = "tmp/iss434"       # ★沙盒只落项目盘 (★不许落系统 /tmp★)★

# ★**45 行桶分布的【现状基线】 (★逐字照抄本机实测: ISS-428 落表 + 2026-11-30 本机复算★)**
BUCKET_BASELINE = {"可布": 17, "不可布": 24, "不可判": 4}
# ★**死因类别分布的现状基线 (★同上·作为对照读数·不进判红★)**
CAUSE_CAT_BASELINE = {"A": 4, "B": 24, "C": 4, "D": 1, "E": 12}
EXPECT_ROWS = 45

# ★**64 位十六进制指纹字面量的形态 (★T2b 静态扫用★)**
SHA256_LITERAL_RE = re.compile(r"[\"'][0-9a-f]{64}[\"']")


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


def board_state(path):
    p = path if os.path.isabs(path) else os.path.join(PROJ, path)
    st = os.stat(p)
    return {"md5": md5_of(p), "size": st.st_size, "mtime_key": _mtime_key(p)}


def sources_state():
    out = {}
    for rel in SOURCE_TABLES:
        p = os.path.join(PROJ, rel)
        if os.path.exists(p):
            out[rel] = md5_of(p)
    return out


def gate_link_hits():
    """★零挂链自证: 本闸路径在 state/gate_check.py 里出现几次 (★必须 = 0★)"""
    p = os.path.join(PROJ, GATE_CHECK)
    if not os.path.exists(p):
        return 0
    with open(p, encoding="utf-8") as f:
        return f.read().count("check_c4_geometry_version")


def load_table(path):
    p = path if os.path.isabs(path) else os.path.join(PROJ, path)
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    return d.get("table") or []


def _clone_table(table):
    return json.loads(json.dumps(table))


def load_landing(path=None):
    """★**读 C4 处置落地层** (★不在盘上 ⇒ None ⇒ 桶值必须逐字等于签收基线★)"""
    rel = path or LANDING_REL
    fp = rel if os.path.isabs(rel) else os.path.join(PROJ, rel)
    if not os.path.exists(fp):
        return None
    with open(fp, encoding="utf-8") as f:
        return json.load(f)


# ── 生成器侧 (★单一真源: 口径与权威板都从生成器读, 不在本闸里复写★) ─────────
def generator_board():
    """★**权威板 = 表生成器实际读的那块板** (★机械事实, 不是老板的拍板★)

    ★**为什么这样取**: `build_c4_bucket_table.py` 的 `BOARD_PCB` 就是它算桶值时读坐标的板
    ⇒ ★**戳必须记的是【桶值算在哪块板上】** ⇒ 跟着生成器走, 两者不可能漂 ★
    ★⇒ ★**老板改板框 / 换板, 是改生成器指哪块板, 不是改闸里的常量** ★
    """
    import build_c4_bucket_table as bct
    return bct.BOARD_PCB


def compute_live_geometry_version(board_rel):
    """★**现算**: 对指定板算此刻的几何指纹 (★零硬编码·口径从生成器 import·不复制★)"""
    import gen_geometry_version as gv
    p = board_rel if os.path.isabs(board_rel) else os.path.join(PROJ, board_rel)
    rec = gv.geometry_version_of(p)
    return rec["geometry_version"], rec["counts"]


def regenerate_reference(out_dir_rel):
    """★**现算参考表**: 跑一次表生成器到沙盒 ⇒ 用来逐行对拍 (★零写既有表★)

    ★**为什么必须现算而不是存一份基线**: ★**存基线 = 又是【一个会漂的值】写死成常量** ★
    ⇒ ★**每次都现算 ⇒ 桶值被偷偷改掉当场就露** ★
    """
    out_abs = os.path.join(PROJ, out_dir_rel)
    os.makedirs(out_abs, exist_ok=True)
    cmd = [sys.executable, os.path.join(PROJ, TABLE_GENERATOR), "--out-dir", out_dir_rel]
    r = subprocess.run(cmd, cwd=PROJ, capture_output=True, text=True, timeout=900)
    js = os.path.join(out_abs, "c4_bucket_table_45.json")
    if r.returncode != 0 or not os.path.exists(js):
        return None, "★生成器 rc=%d ⇒ %s" % (r.returncode, (r.stdout or r.stderr or "")[-300:])
    with open(js, encoding="utf-8") as f:
        ref = json.load(f)
    return (ref.get("table") or []), ""


def generator_hash_literals():
    """★**T2b 静态扫**: 生成器源码里出现的 64 位指纹字面量 (★写死 = 红★)"""
    hits = []
    for rel in (TABLE_GENERATOR, GEO_GENERATOR):
        p = os.path.join(PROJ, rel)
        if not os.path.exists(p):
            continue
        with open(p, encoding="utf-8") as f:
            for i, line in enumerate(f, 1):
                for m in SHA256_LITERAL_RE.finditer(line):
                    hits.append((rel, i, m.group(0)))
    return hits


# ═══════════════════════════════════════════════════════════════════════════
# 判据 (★纯函数, 好测★)
# ═══════════════════════════════════════════════════════════════════════════
def run_checks(table, live_fp, ref_rows, lit_hits, board_before, board_after,
               src_before, src_after, gate_hits, sandbox_ok):
    """返回 [(tid, name, ok, msg)]"""
    res = []

    # ── T1: 每行都带 geometry_version ────────────────────────────────────────
    missing = [r.get("idx", "?") for r in table if not (r.get("geometry_version") or "").strip()]
    ok = bool(table) and not missing and len(table) == EXPECT_ROWS
    if not table:
        msg = "表读不到任何行 (★C4 表路径不对?★)"
    elif len(table) != EXPECT_ROWS:
        msg = "表 %d 行 ≠ %d 行 (★表被改过?★)" % (len(table), EXPECT_ROWS)
    elif missing:
        msg = ("%d/%d 行缺 `geometry_version` ⇒ 缺行 idx = %s"
               % (len(missing), len(table),
                  ", ".join(str(x) for x in missing[:60])
                  + (" …(共 %d)" % len(missing) if len(missing) > 60 else "")))
    else:
        msg = "%d/%d 行都带 `geometry_version`" % (len(table), len(table))
    res.append(("T1", "每行带 geometry_version", ok, msg))

    # ── T2: 取值必须是现算出来的 (T2a 对拍 + T2b 静态扫) ─────────────────────
    bad = []
    for r in table:
        gv = (r.get("geometry_version") or "").strip()
        if gv != live_fp:
            # ★**空值也算对不上** ★ (★没值 ⇒ 不等于现算指纹 ⇒ 同样是红★)
            bad.append("#%s %s=%s" % (r.get("idx", "?"), r.get("net", "?"),
                                      (gv[:16] if gv else "(空)")))
    lits = lit_hits
    ok2a = not bad
    ok2b = not lits
    parts = []
    parts.append("逐行 vs 现算指纹 %s: %s"
                 % (live_fp[:16],
                    "全部命中" if ok2a else "%d 行对不上 ⇒ %s" % (len(bad), "; ".join(bad[:6]))))
    parts.append("生成器源码 64 位指纹字面量: %d 处 %s"
                 % (len(lits), "⇒ 无写死" if ok2b else "⇒ %s" % lits[:4]))
    res.append(("T2", "取值是现算的 (非手写常量)", ok2a and ok2b, " | ".join(parts)))

    # ── T3: 加版本戳不许动桶值 (T3a 分布 + T3b 逐行对拍) ─────────────────────
    import collections
    dist = dict(collections.Counter(r.get("bucket_c4") for r in table))
    # ★**2026-12-03: 老板已拍 C4 ⇒ 处置落地层在盘上 ⇒ 桶值可以【被落地层】动·但只能被它动★**
    #   ★**纪律不变**: ★**没有落地层 ⇒ 分布必须逐字等于签收基线 (可布 17 / 不可布 24 / 不可判 4)** ★
    #   ★**有落地层 ⇒ 分布必须逐字等于【落地层】的分布, 且落地层的【现算层】必须逐字等于签收基线** ★
    #   ⇒ ★**⇒ 桶值只可能被【已落表的老板裁决】动·别的路一条都不许 (★悄悄改桶照样红★)** ★
    landing = load_landing()
    if landing is None:
        expect = BUCKET_BASELINE
        ok3a = dist == expect
        msg3a = ("桶分布 %s ⇒ %s" % (dist, "逐字等于基线" if ok3a else "≠ 基线 %s" % expect))
    else:
        ldist = dict(collections.Counter(r.get("bucket_c4") for r in landing.get("rows") or []))
        lbase = dict(collections.Counter(r.get("bucket_c4_computed") for r in landing.get("rows") or []))
        ok3a = (dist == ldist) and (lbase == BUCKET_BASELINE)
        msg3a = ("桶分布 %s ⇒ %s | 落地层现算层 %s ⇒ %s | 落地层桶分布 %s" % (
            dist, "逐字等于落地层" if dist == ldist else "≠ 落地层 %s" % ldist,
            lbase, "逐字等于签收基线" if lbase == BUCKET_BASELINE else "≠ 基线 %s" % BUCKET_BASELINE,
            ldist))

    # T3b: 与生成器现算结果逐行对拍 (★除新增的 geometry_version 外, 既有字段必须逐字相同★)
    if ref_rows is None:
        ok3b = False
        msg3b = "★生成器现算失败 ⇒ 本条判红 (fail-closed, 不许静默跳过)★"
    else:
        diffs = []
        n = min(len(table), len(ref_rows))
        for i in range(n):
            a = {k: v for k, v in table[i].items() if k != "geometry_version"}
            b = {k: v for k, v in ref_rows[i].items() if k != "geometry_version"}
            if a != b:
                keys = sorted(set(a) | set(b))
                for k in keys:
                    if a.get(k) != b.get(k):
                        diffs.append("#%s %s: 表=%r 现算=%r"
                                     % (table[i].get("idx", "?"), k, a.get(k), b.get(k)))
        ok3b = (not diffs) and len(table) == len(ref_rows)
        msg3b = ("45 行既有字段 vs 生成器现算: %s"
                 % ("逐字相同 (%d 行)" % len(table) if ok3b
                    else "%d 处不同 ⇒ %s" % (len(diffs), "; ".join(diffs[:6]))))
    res.append(("T3", "加戳不许动桶值", ok3a and ok3b, msg3a + " | " + msg3b))

    # ── T4: 反向 ⇒ 造一个【算不出来的串】必须被抓 ────────────────────────────
    fake = "0" * 63 + "Z"                      # ★故意不是任何 sha256 形态★
    probe = _clone_table(table)
    if probe:
        probe[0]["geometry_version"] = fake
    probe_bad = []
    for r in probe:
        gv = (r.get("geometry_version") or "").strip()
        if gv != live_fp:
            probe_bad.append(r.get("idx", "?"))
    caught = bool(probe_bad)          # ★假戳必须被判为「不等于现算指纹」★
    # ★**再补一个方向: 一个【形态合法但是别的板】的指纹也必须被抓** ★
    other = "b" * 64
    probe2 = _clone_table(table)
    if probe2:
        probe2[0]["geometry_version"] = other
    caught2 = any((r.get("geometry_version") or "").strip() != live_fp for r in probe2)
    ok4 = caught and caught2
    msg4 = ("反向自检: ①注入假戳 %s ⇒ %s ; ②注入异形 64 位 %s ⇒ %s"
            " (★证明本闸不只抓「缺字段」, 也抓「算不出来的串」★)"
            % (fake[:12],
               ("抓到行 idx=%s" % ",".join(str(x) for x in probe_bad[:5])) if caught else "★没抓到★",
               other[:12], "抓到了" if caught2 else "★没抓到★"))
    res.append(("T4", "反向: 假戳必须被打红", ok4, msg4))

    # ── T5: 边界 ─────────────────────────────────────────────────────────────
    probs = []
    if board_before["md5"] != board_after["md5"] \
            or board_before["size"] != board_after["size"] \
            or board_before["mtime_key"] != board_after["mtime_key"]:
        probs.append("板三证跑前跑后不一致")
    for rel in sorted(set(src_before) | set(src_after)):
        if src_before.get(rel) != src_after.get(rel):
            probs.append("%s md5 跑前跑后不一致" % rel)
    if gate_hits != 0:
        probs.append("本闸在 %s 里出现 %d 次 ⇒ 零挂链被破坏" % (GATE_CHECK, gate_hits))
    if not sandbox_ok:
        probs.append("沙盒落在项目盘之外 (★一个字节不许落系统 /tmp★)")
    ok5 = not probs
    msg5 = ("板三证跑前跑后逐字未变 (md5 %s / size %d / mtime %s) · 三张真源表 md5 跑前跑后逐字未变 "
            "· 零挂链 grep -c = %d · 沙盒只落 %s"
            % (board_after["md5"][:12], board_after["size"], board_after["mtime_key"],
               gate_hits, SANDBOX_REL))
    if probs:
        msg5 = " | ".join(probs)
    res.append(("T5", "边界自证", ok5, msg5))

    return res


# ═══════════════════════════════════════════════════════════════════════════
# --dump (★真相页机器块现跑复核用★)
# ═══════════════════════════════════════════════════════════════════════════
def dump(table, live_fp, counts, ref_rows, board, sources, hits):
    print("=== ISS-434 · C4 几何版本戳闸 · --dump (机器块) ===")
    print("C4 表        : %s (%d 行)" % (C4_TABLE, len(table)))
    print("权威板       : %s (★= 表生成器实际读的那块板·机械事实★)" % generator_board())
    print("现算几何戳   : %s" % live_fp)
    print("计数自证     : 封装 %d · 焊盘 %d · 网名 %d · 走线 %d · 板框图元 %d"
          % (counts["n_fp"], counts["n_pad"], counts["n_net"],
             counts["n_segment"], counts["n_frame_edge"]))
    print("板三证       : md5=%s · size=%d · mtime=%s" % (board["md5"], board["size"], board["mtime_key"]))
    for p, m in sorted(sources.items()):
        print("真源表       : %s md5=%s" % (p, m))
    print("零挂链       : grep -c check_c4_geometry_version %s = %d" % (GATE_CHECK, hits))
    lits = generator_hash_literals()
    print("写死扫描     : 生成器源码 64 位指纹字面量 %d 处 %s"
          % (len(lits), "⇒ 无写死" if not lits else lits[:4]))
    print()
    print("--- 逐行 (45 行) ---")
    print("%-4s %-20s %-10s %-18s %s" % ("idx", "net", "bucket", "geometry_version", "备注"))
    n_missing = 0
    for r in table:
        gv = (r.get("geometry_version") or "").strip()
        note = ""
        if not gv:
            n_missing += 1
            note = "★缺 geometry_version (T1 红·现状)"
        elif gv != live_fp:
            note = "★不等于现算指纹 (T2 红)"
        print("%-4s %-20s %-10s %-18s %s"
              % (r.get("idx", "?"), r.get("net", ""), r.get("bucket_c4", ""),
                 gv[:16] if gv else "(缺)", note))
    print()
    print("缺 geometry_version 行数 = %d / %d" % (n_missing, len(table)))
    print("现算指纹 = %s" % live_fp)
    print()
    print("decision_taken_here = not_decided_here")
    print("★ 老板认哪一版几何 = 老板的事 · 本闸一件不代拍")
    print("★ 本闸只记事实: 【桶值算在哪块板上】")


# ═══════════════════════════════════════════════════════════════════════════
# --selftest (★反向用例·每条必须真能把它打红★)
# ═══════════════════════════════════════════════════════════════════════════
def selftest(a):
    print("=" * 78)
    print("  ISS-434 闸 · --selftest (★反向用例 · 每条必须真能打红★)")
    print("=" * 78)
    fails = []

    def check(name, cond, detail):
        print("  %s %s — %s" % ("✅" if cond else "❌", name, detail))
        if not cond:
            fails.append(name)

    table = load_table(a.table)
    board_rel = generator_board()
    live_fp, counts = compute_live_geometry_version(board_rel)
    ref_rows, ref_err = regenerate_reference("tmp/iss434/selftest_ref")
    board_before = board_state(board_rel)
    src_before = sources_state()
    hits = gate_link_hits()

    _UNSET = object()          # ★区分「没传」与「显式传 None」(★显式 None = 现算失败★)★

    def run(tbl, live_=None, ref_=_UNSET, lits_=None, ghits_=None,
            bb=None, ba=None, sb=None, sa=None, sbx=True):
        return run_checks(
            tbl,
            live_ if live_ is not None else live_fp,
            ref_rows if ref_ is _UNSET else ref_,
            lits_ if lits_ is not None else [],
            bb if bb is not None else board_before,
            ba if ba is not None else board_before,
            sb if sb is not None else src_before,
            sa if sa is not None else src_before,
            ghits_ if ghits_ is not None else hits,
            sbx)

    # (a) 删掉两行的 geometry_version ⇒ T1 必须红
    ta = _clone_table(table)
    ta[0].pop("geometry_version", None)
    ta[3].pop("geometry_version", None)
    t1a = [x for x in run(ta) if x[0] == "T1"]
    check("(a) 删掉两行的 geometry_version ⇒ T1 必须红",
          bool(t1a) and not t1a[0][2],
          "T1 ok=%s msg=%s" % (t1a[0][2] if t1a else "无",
                                t1a[0][3][:100] if t1a else ""))

    # (b) 写一个编造的 geometry_version ⇒ T2 必须红
    tb = _clone_table(table)
    for r in tb:
        r["geometry_version"] = live_fp
    tb[2]["geometry_version"] = "deadbeef" * 8
    t2b = [x for x in run(tb) if x[0] == "T2"]
    check("(b) 写一个编造的 geometry_version ⇒ T2 必须红",
          bool(t2b) and not t2b[0][2],
          "T2 ok=%s msg=%s" % (t2b[0][2] if t2b else "无",
                                t2b[0][3][:120] if t2b else ""))

    # (c) 写死一个【已过期】的指纹 (★旧版几何的值) ⇒ T2 必须红
    tc = _clone_table(table)
    for r in tc:
        r["geometry_version"] = live_fp
    tc[5]["geometry_version"] = "1" * 64
    t2c = [x for x in run(tc) if x[0] == "T2"]
    check("(c) 写死一个 64 位常量 ⇒ T2 必须红 (★写死当场可抓, 不必等板动★)",
          bool(t2c) and not t2c[0][2],
          "T2 ok=%s msg=%s" % (t2c[0][2] if t2c else "无",
                                t2c[0][3][:120] if t2c else ""))

    # (d) 生成器源码里塞一个 64 位指纹字面量 ⇒ T2b 必须红 (★且 T2a 必须仍绿, 证明是这条判红★)
    lits_fake = [("SW/tools/build_c4_bucket_table.py", 999, '"' + "a" * 64 + '"')]
    td = _clone_table(table)
    for r in td:
        r["geometry_version"] = live_fp
    t2d = [x for x in run(td, lits_=lits_fake) if x[0] == "T2"]
    check("(d) 生成器源码里有 64 位指纹字面量 ⇒ T2 必须红 (★「不许写死」当场可抓★)",
          bool(t2d) and not t2d[0][2] and "0 处" not in t2d[0][3],
          "T2 ok=%s msg=%s" % (t2d[0][2] if t2d else "无",
                                t2d[0][3][:130] if t2d else ""))

    # (e) 偷偷改一个桶值 ⇒ T3 必须红 (★「桶值一个都没被偷偷改掉」的机器证据★)
    te = _clone_table(table)
    victim = next((r for r in te if r.get("bucket_c4") == "可布"), None)
    if victim is None:
        check("(e) 改一个桶值 ⇒ T3 必须红", False, "表里找不到可布的行")
    else:
        victim["bucket_c4"] = "不可布"
        t3e = [x for x in run(te) if x[0] == "T3"]
        check("(e) 偷偷改一个桶值 ⇒ T3 必须红 (★加戳不许动桶值★)",
              bool(t3e) and not t3e[0][2],
              "T3 ok=%s msg=%s" % (t3e[0][2] if t3e else "无",
                                    t3e[0][3][:130] if t3e else ""))

    # (e2) 偷改一个死因字段 (桶分布不变!) ⇒ T3b 仍必须红
    te2 = _clone_table(table)
    victim2 = next((r for r in te2 if r.get("death_cause")), None)
    if victim2 is None:
        check("(e2) 偷改一个死因字段 ⇒ T3 必须红", False, "表里没有 death_cause 字段")
    else:
        victim2["death_cause"] = "★selftest 偷偷改的★"
        t3e2 = [x for x in run(te2) if x[0] == "T3"]
        check("(e2) 偷改死因字段 (★桶分布不变★) ⇒ T3 必须红 (★分布查不出来, 逐行对拍抓得住★)",
              bool(t3e2) and not t3e2[0][2],
              "T3 ok=%s msg=%s" % (t3e2[0][2] if t3e2 else "无",
                                    t3e2[0][3][:130] if t3e2 else ""))

    # (f) 生成器现算失败 ⇒ T3 必须红 (fail-closed)
    t3f = [x for x in run(_clone_table(table), ref_=None) if x[0] == "T3"]
    check("(f) 生成器现算失败 ⇒ T3 必须红 (★fail-closed·不许静默跳过★)",
          bool(t3f) and not t3f[0][2],
          "T3 ok=%s msg=%s" % (t3f[0][2] if t3f else "无",
                                t3f[0][3][:120] if t3f else ""))

    # (g) 板三证跑前跑后不一致 ⇒ T5 必须红
    ba = dict(board_before)
    ba["md5"] = "0" * 32
    t5g = [x for x in run(_clone_table(table), ba=ba) if x[0] == "T5"]
    check("(g) 板三证跑前跑后不一致 ⇒ T5 必须红",
          bool(t5g) and not t5g[0][2],
          "T5 ok=%s msg=%s" % (t5g[0][2] if t5g else "无",
                                t5g[0][3][:120] if t5g else ""))

    # (h) 源表 md5 跑前跑后不一致 ⇒ T5 必须红
    sa = dict(src_before)
    if sa:
        sa[sorted(sa)[0]] = "0" * 32
    t5h = [x for x in run(_clone_table(table), sa=sa) if x[0] == "T5"]
    check("(h) 真源表 md5 跑前跑后不一致 ⇒ T5 必须红",
          bool(t5h) and not t5h[0][2],
          "T5 ok=%s msg=%s" % (t5h[0][2] if t5h else "无",
                                t5h[0][3][:120] if t5h else ""))

    # (i) 假装挂链 ⇒ T5 必须红
    t5i = [x for x in run(_clone_table(table), ghits_=1) if x[0] == "T5"]
    check("(i) 本闸被挂进 gate_check.py ⇒ T5 必须红 (★零挂链可被抓★)",
          bool(t5i) and not t5i[0][2],
          "T5 ok=%s msg=%s" % (t5i[0][2] if t5i else "无",
                                t5i[0][3][:120] if t5i else ""))

    # (j) 沙盒落在项目盘外 ⇒ T5 必须红
    t5j = [x for x in run(_clone_table(table), sbx=False) if x[0] == "T5"]
    check("(j) 沙盒落在项目盘外 ⇒ T5 必须红 (★不许落系统 /tmp★)",
          bool(t5j) and not t5j[0][2],
          "T5 ok=%s msg=%s" % (t5j[0][2] if t5j else "无",
                                t5j[0][3][:120] if t5j else ""))

    # (k) 端到端: 变异表落盘 ⇒ 闸 rc ≠ 0
    sandbox = os.path.join(PROJ, SANDBOX_REL, "selftest")
    os.makedirs(sandbox, exist_ok=True)
    e2e_table = os.path.join(sandbox, "mut_table.json")
    mt = _clone_table(table)
    for r in mt:
        r["geometry_version"] = live_fp
    mt[0]["geometry_version"] = "not-a-real-geometry"
    with open(e2e_table, "w", encoding="utf-8") as f:
        json.dump({"table": mt}, f, ensure_ascii=False)
    rc_e2e = subprocess.run(
        [sys.executable, os.path.abspath(__file__), "--table", e2e_table],
        capture_output=True, text=True, cwd=PROJ, timeout=900)
    check("(k) 端到端: 变异表落盘 ⇒ 闸 rc≠0", rc_e2e.returncode != 0,
          "rc=%d (期望非 0)" % rc_e2e.returncode)

    # (l) 端到端: 全表都填上真戳 ⇒ 闸 rc = 0 (★正向用例·证明闸不是恒红★)
    good_table = os.path.join(sandbox, "good_table.json")
    gt = _clone_table(table)
    for r in gt:
        r["geometry_version"] = live_fp
    with open(good_table, "w", encoding="utf-8") as f:
        json.dump({"table": gt}, f, ensure_ascii=False)
    rc_good = subprocess.run(
        [sys.executable, os.path.abspath(__file__), "--table", good_table],
        capture_output=True, text=True, cwd=PROJ, timeout=900)
    check("(l) 端到端: 全表填上现算戳 ⇒ 闸 rc=0 (★证明闸不是恒红★)",
          rc_good.returncode == 0,
          "rc=%d (期望 0) · %s" % (rc_good.returncode,
                                    (rc_good.stdout or "").strip().splitlines()[-1][:80]
                                    if rc_good.stdout else ""))

    # (m) 现状基线: ★**2026-12-02 10:3x main 把 geometry_version 盖上之后, 「表没有这一列」这个现状已经过去** ★
    #     ⇒ ★**本用例的预期随现实翻转: T1/T2 现在必须绿** ★ (★原来写的是「必然红」·那是盖戳之前的现状·★12-02 之后这条用例就一直红★) ★
    rj = run(_clone_table(table))
    t1j = [x for x in rj if x[0] == "T1"][0]
    t2j = [x for x in rj if x[0] == "T2"][0]
    t3j = [x for x in rj if x[0] == "T3"][0]
    t4j = [x for x in rj if x[0] == "T4"][0]
    t5j2 = [x for x in rj if x[0] == "T5"][0]
    check("(m) 现状基线: T1 绿 (45/45 带 geometry_version · ★12-02 10:3x 已盖戳★)", t1j[2], "T1 ok=%s" % t1j[2])
    check("(m) 现状基线: T2 绿 (每行取值 == 现算指纹)", t2j[2], "T2 ok=%s" % t2j[2])
    check("(m) 现状基线: T3 绿 (★桶分布 == 落地层 + 落地层现算层 == 签收基线★)", t3j[2], "T3 ok=%s" % t3j[2])
    check("(m) 现状基线: T4 绿 (闸能抓假戳)", t4j[2], "T4 ok=%s" % t4j[2])
    check("(m) 现状基线: T5 绿 (板三证/真源表/零挂链/沙盒)", t5j2[2], "T5 ok=%s" % t5j2[2])

    # (n) 真板三证在 selftest 后逐字未变 (★零写板★)
    after = board_state(board_rel)
    check("(n) 真板三证在 selftest 后逐字未变 (★零写板★)",
          after["md5"] == board_before["md5"] and after["size"] == board_before["size"]
          and after["mtime_key"] == board_before["mtime_key"],
          "md5=%s size=%d mtime=%s" % (after["md5"][:12], after["size"], after["mtime_key"]))

    # (o) 三张真源表在 selftest 后逐字未变 (★零落表★)
    src_after = sources_state()
    check("(o) 三张真源表在 selftest 后逐字未变 (★零落表★)",
          src_after == src_before,
          "逐条相同" if src_after == src_before else "变了")

    # ── 现状裸跑读数 (★给交卷页用★) ───────────────────────────────────────
    print("-" * 78)
    print("  现状裸跑读数 (★给交卷页用★):")
    for x in (t1j, t2j, t3j, t4j, t5j2):
        print("    %s %s — %s" % (x[0], x[1], x[3][:190]))
    print("-" * 78)
    if fails:
        print("❌ selftest 失败 %d 项: %s" % (len(fails), ", ".join(fails)))
        return 1
    print("ALL TESTS PASS")
    return 0


# ═══════════════════════════════════════════════════════════════════════════
def main(argv=None):
    ap = argparse.ArgumentParser(
        description="ISS-434 C4 45 行表【几何版本戳】机器闸 (★新闸·零挂链·不替老板拍板★)")
    ap.add_argument("--table", default=C4_TABLE, help="C4 45 行表 json 路径")
    ap.add_argument("--dump", action="store_true", help="★打印机器块 (真相页现跑复核用★)")
    ap.add_argument("--selftest", action="store_true", help="★反向用例自检★")
    a = ap.parse_args(argv)

    if a.selftest:
        return selftest(a)

    board_rel = generator_board()
    board_before = board_state(board_rel)
    src_before = sources_state()
    hits = gate_link_hits()

    try:
        table = load_table(a.table)
    except (OSError, ValueError) as e:
        print("★[fail-closed] C4 表读不出: %s" % e)
        return 2

    try:
        live_fp, counts = compute_live_geometry_version(board_rel)
    except Exception as e:                       # noqa: BLE001
        print("★[fail-closed] 现算几何指纹失败: %s" % e)
        return 2

    ref_rows, ref_err = regenerate_reference("tmp/iss434/gate_ref")

    board_after = board_state(board_rel)
    src_after = sources_state()
    gate_hits = hits
    sandbox_ok = True
    try:
        sb = tempfile.mkdtemp(prefix="_probe_", dir=os.path.join(PROJ, SANDBOX_REL))
        shutil.rmtree(sb, ignore_errors=True)
    except Exception:                            # noqa: BLE001
        sandbox_ok = False

    res = run_checks(table, live_fp, ref_rows, generator_hash_literals(),
                     board_before, board_after, src_before, src_after,
                     gate_hits, sandbox_ok)

    if a.dump:
        dump(table, live_fp, counts, ref_rows, board_after, src_after, hits)
        print()
        print("--- 判据 ---")
        for tid, name, ok, msg in res:
            print("%s %-3s %-28s %s" % ("✅" if ok else "❌", tid, name, msg))
        return 0 if all(x[2] for x in res) else 1

    print("=" * 78)
    print("  ISS-434 · C4 45 行表【几何版本戳】机器闸")
    print("=" * 78)
    print("C4 表        : %s (%d 行)" % (a.table, len(table)))
    print("权威板       : %s (★= 表生成器实际读的那块板·机械事实★)" % board_rel)
    print("现算几何戳   : %s" % live_fp)
    print("计数自证     : 封装 %d · 焊盘 %d · 网名 %d (★全 0 = 解析器坏了不是板坏了★)"
          % (counts["n_fp"], counts["n_pad"], counts["n_net"]))
    if ref_err:
        print("生成器现算   : ★失败 ⇒ %s" % ref_err)
    print("-" * 78)
    for tid, name, ok, msg in res:
        print("%s %-3s %-28s %s" % ("✅" if ok else "❌", tid, name, msg))
    print("-" * 78)
    n_bad = sum(1 for x in res if not x[2])
    print("判据结果     : %d/%d 通过" % (len(res) - n_bad, len(res)))
    if n_bad:
        print("★**红的是现状**: C4 表还没加 `geometry_version` 这一列 ⇒ 本闸如实报红")
        print("★ 动作: 跑一次生成器 (`python3 %s --out-dir logs/iss428`) ⇒ 本闸即转绿" % TABLE_GENERATOR)
    print("★**零挂链**: 本闸【不在】%s 的链里 (grep -c = %d)" % (GATE_CHECK, gate_hits))
    print("decision_taken_here = not_decided_here")
    print("★ 老板认哪一版几何 = 老板的事 · 本闸一件不代拍")
    return 0 if n_bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
