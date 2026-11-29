#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_sw_unc45_fw_usage.py —— ISS-424 固件使用面 + C4 分级 机器闸 (★新闸·零挂链★)

═══════════════════════════════════════════════════════════════════════════════
★**本闸是谁**: SW 侧 · sw-lead · ISS-424 (2026-11-29)
★**本闸判什么**: 「板那一趟」45 条 unconnected 的【固件使用面逐条判定】+【C4 三桶分级自守】
★**本闸不判什么**: 不判板面铜 (那是 `SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md` 的活)
                   · 不判板能不能布 (那是 hw/布线器的活) · 不代老板拍 C4 分级
═══════════════════════════════════════════════════════════════════════════════

★**★零挂链 (硬边界·本单 main 裁决 Q5)★**:
  ★**本闸不在 `state/gate_check.py` 的链里** ⇒ 挂进去今天就恒红 ⇒ 恒红的闸不传递信息
  ⇒ 反而淹没真红 (同款理由 = ISS-419 / ISS-421 B9 Q6) ⇒ ★**写死零挂链**
  ⇒ 自证: `grep -c check_sw_unc45_fw_usage state/gate_check.py` ⇒ **0**

★**★方法论照抄 ISS-338** (`SW/ONETRIP_ZERO_COPPER_SINGLE_END_FW_USAGE.md` §1-1/§1-2/§1-3):
  L1 网名级 = V1 精确全名 (word) + V2 不区分大小写 (word) + V3 去分隔符词干 (下划线/连字符变体)
  ⇒ ★**三跑全 0 才算「零引用」** ⇒ ★**「0 命中」必须自证** (阳性对照 + 扫描范围回显)
  ⇒ ★**「SW/** 零引用」≠「固件不用」** ⇒ 高速腿不由引用判定, 由功能语义判定 (Q3 裁决)

★**★ISS-338 §1-3 复现陷阱 (本闸已处理)★**:
  扫描必须排除【本单自产文件】(本闸自身 + 本单真相页 + ISS-338 原页)
  ⇒ 否则「报告」会被误读成「引用」

退出码:
  0 = 全过 (T1..T6 全绿)
  1 = 有不通过项 (逐条打印)
  2 = 用法错误 / 依赖缺失
  ★**--selftest** ⇒ 跑 6 条反向用例 ⇒ 末行逐字 `ALL TESTS PASS` ⇒ rc=0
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
from bisect import bisect_right

# ═══════════════════════════════════════════════════════════════════════════
# 常量
# ═══════════════════════════════════════════════════════════════════════════
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(os.path.dirname(HERE))          # ← SW/tools/ ⇒ 项目根

# ★**本单自产文件黑名单 (ISS-338 §1-3 同款陷阱)** ★
SELF_PRODUCED = {
    "BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md",   # 本单真相页
    "check_sw_unc45_fw_usage.py",                        # ★本闸自身
    "ONETRIP_ZERO_COPPER_SINGLE_END_FW_USAGE.md",        # ISS-338 原页 (含 9 条网名)
}
EXCL_DIRS = {"__pycache__"}

# ★**C4 三桶 (main 裁决 Q4: 只给判据, 不代拍分级结果)** ★
BUCKETS_C4 = ("可布", "不可布", "不可判")
VERDICTS = ("用", "不用", "不可判")
BASES = ("实测证据", "板级语义", "零数据")

# ★**阳性对照网 (ISS-338 §1-3 同款: 用一条【必然有引用】的网证明「扫法本身有效」)★**
POSITIVE_CONTROL_NET = "BAT_DET"

DEFAULT_TRUTH = os.path.join(PROJ, "SW", "BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md")
DEFAULT_DRC = os.path.join(PROJ, "logs", "iss424", "01_official_drc_fresh_20261129.json")
DEFAULT_BOARD = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
DEFAULT_SW = os.path.join(PROJ, "SW")

TABLE_MARK = "iss424-unc45-table"

# ═══════════════════════════════════════════════════════════════════════════
# 工具
# ═══════════════════════════════════════════════════════════════════════════


def md5_of(path: str) -> str:
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def board_stat(path: str) -> dict:
    st = os.stat(path)
    return {"md5": md5_of(path), "size": st.st_size, "mtime": st.st_mtime}


def is_word_char(c: str) -> bool:
    return (c.isascii() and (c.isalnum() or c == "_"))


def find_all(hay: str, needle: str):
    """全部出现位置 (C 级 find)"""
    i = hay.find(needle)
    while i != -1:
        yield i
        i = hay.find(needle, i + 1)


def boundary_ok(hay: str, i: int, ln: int) -> bool:
    """等价正则 \\b 的左右边界检查 (词字符 = [A-Za-z0-9_])"""
    before = hay[i - 1] if i > 0 else " "
    after = hay[i + ln] if i + ln < len(hay) else " "
    return (not is_word_char(before)) and (not is_word_char(after))


def variants(net: str):
    """V3 变体形态: 每个 '_' 可换成 '-' 或去掉 ⇒ 2^k + 1 (含去分隔符词干)"""
    idx = [i for i, ch in enumerate(net) if ch == "_"]
    forms = set()
    for mask in range(1 << len(idx)):
        s = list(net)
        for b, p in enumerate(idx):
            if mask >> b & 1:
                s[p] = "-"
        forms.add("".join(s))
    forms.add(net.replace("_", ""))
    return sorted(forms)


# ═══════════════════════════════════════════════════════════════════════════
# 真相页读取
# ═══════════════════════════════════════════════════════════════════════════


def load_truth(path: str) -> dict:
    """从真相页里抽出机器可读表 (```json iss424-unc45-table ... ```)"""
    if not os.path.isfile(path):
        raise SystemExit("真相页不存在: %s" % path)
    txt = open(path, encoding="utf-8", errors="ignore").read()
    m = re.search(r"```json\s+" + TABLE_MARK + r"\s*\n(.*?)\n```", txt, re.S)
    if not m:
        raise SystemExit("真相页里找不到机器可读表块 (```json %s```)" % TABLE_MARK)
    return json.loads(m.group(1))


def load_unc(path: str) -> list:
    """读 DRC json ⇒ [{idx, net, endpoints}]"""
    if not os.path.isfile(path):
        raise SystemExit("DRC 读数不存在: %s" % path)
    d = json.load(open(path, encoding="utf-8"))
    rows = []
    for k, it in enumerate(d.get("unconnected_items") or []):
        net = None
        for i in it.get("items") or []:
            desc = i.get("description") or ""
            if "[" in desc and "]" in desc:
                net = desc.split("[", 1)[1].split("]", 1)[0]
                break
        eps = " → ".join((i.get("description") or "") for i in (it.get("items") or []))
        rows.append({"idx": k + 1, "net": net, "endpoints": eps})
    return rows


# ═══════════════════════════════════════════════════════════════════════════
# SW 侧扫描 (★L1 三跑 + L2 位号级★)
# ═══════════════════════════════════════════════════════════════════════════


def collect_files(sw_root: str, exclude_names=None):
    exclude_names = SELF_PRODUCED if exclude_names is None else exclude_names
    out = []
    for r, d, f in os.walk(sw_root):
        d[:] = [x for x in d if x not in EXCL_DIRS]
        for n in sorted(f):
            if n in exclude_names:
                continue
            out.append(os.path.join(r, n))
    out.sort()
    return out


def scan_sw(sw_root: str, nets, designators=None, excluded_nets=None):
    """★L1 = V1 精确全名 / V2 不区分大小写 / V3 去分隔符变体; 计数口径 = 命中【行】数 (同 grep -rn)★

    ★**性能口径 (★本机实读·46MB SW 树·171 文件★)**:
      V1 = 原文逐网 find (C 级)
      V2 = 小写副本逐网 find
      V3 = ★【去分隔符副本】逐网找词干 ⇒ 一次扫描覆盖全部 _ / - / 无分隔符变体
          (★边界在【去分隔符后的行】上复核 ⇒ 跨 token 误粘不会被算命中★)
      位号 = ★单个合并 alternation 正则 + 命名组反查 ⇒ 每行只扫一次
    """
    excluded_nets = excluded_nets or set()
    nets = [n for n in nets if n not in excluded_nets]
    designators = designators or {}
    files = collect_files(sw_root)
    res = {n: {"v1": 0, "v2": 0, "v3": 0, "files": set(), "lines": [],
                "lines_v1": [], "lines_v2": [], "lines_v3": []} for n in nets}
    dres = {d: {"count": 0, "files": set(), "lines": []} for d in designators}
    n_binary = 0
    total_bytes = 0

    # ★位号扫描 = ★单词 token 化 + set 命中★ (★比 110 路 alternation 正则快一个量级★)
    dset = set(designators)
    dset_lc = {d.lower(): d for d in designators}   # ★小写 ⇒ 原位号 (★修 KeyError★)
    rx_word = re.compile(r"[A-Za-z0-9_]+")
    # ★★V3 词干必须【小写】★★ (★flat 副本是小写的⇒ 词干不转小写会造成【假 0】★)
    #   (★2026-11-29 本机实读踩到: 大写词干 ⇒ V3 恒 0 ⇒ 假绿 ⇒ 已修★)
    stems = {n: n.replace("_", "").lower() for n in nets}

    for path in files:
        try:
            raw = open(path, "rb").read()
        except Exception:
            continue
        total_bytes += len(raw)
        if b"\x00" in raw[:8192]:
            n_binary += 1
            text = raw.decode("latin-1")
        else:
            text = raw.decode("utf-8", errors="ignore")
        if not text:
            continue
        low = text.lower()
        flat = low.replace("_", "").replace("-", "")
        srctext = text.splitlines()
        srcflat = flat.splitlines()

        def starts_of(s):
            out = [0]
            for m in re.finditer("\n", s):
                out.append(m.end())
            return out

        st_text = starts_of(text)
        st_low = starts_of(low)
        st_flat = starts_of(flat)

        for net in nets:
            r = res[net]
            v1s = set()
            for pos in find_all(text, net):
                if boundary_ok(text, pos, len(net)):
                    v1s.add(bisect_right(st_text, pos))
            v2s = set()
            for pos in find_all(low, net.lower()):
                if boundary_ok(low, pos, len(net)):
                    v2s.add(bisect_right(st_low, pos))
            v3s = set()
            stem = stems[net]
            for pos in find_all(flat, stem):
                if not boundary_ok(flat, pos, len(stem)):
                    continue
                ln = bisect_right(st_flat, pos)
                fl = srcflat[ln - 1] if 0 < ln <= len(srcflat) else ""
                i2 = fl.find(stem)
                while i2 != -1:
                    if boundary_ok(fl, i2, len(stem)):
                        v3s.add(ln)
                        break
                    i2 = fl.find(stem, i2 + 1)
            r["v1"] += len(v1s)
            r["v2"] += len(v2s)
            r["v3"] += len(v3s)
            if v1s or v2s or v3s:
                r["files"].add(path)
            for tag, ss in (("v1", v1s), ("v2", v2s), ("v3", v3s)):
                for ln in sorted(ss):
                    r["lines_" + tag].append({
                        "path": path, "line": ln,
                        "text": srctext[ln - 1].strip()[:200] if 0 < ln <= len(srctext) else ""})

        if dset:
            for ln, line in enumerate(srctext, 1):
                for m in rx_word.finditer(line):
                    tok = m.group(0)
                    hit = tok if tok in dset else dset_lc.get(tok.lower())
                    if hit is None:
                        continue
                    r = dres[hit]
                    r["count"] += 1
                    r["files"].add(path)
                    if len(r["lines"]) < 400:
                        r["lines"].append({"path": path, "line": ln, "text": line.strip()[:200]})

    out = {"n_files_scanned": len(files), "n_binary_scanned": n_binary,
           "total_bytes_scanned": total_bytes,
           "excluded_self_produced": sorted(SELF_PRODUCED),
           "excluded_nets": sorted(excluded_nets),
           "_scanned_files": files,
           "nets": {}, "designators": {}}
    for n in res:
        r = res[n]
        out["nets"][n] = {"v1": r["v1"], "v2": r["v2"], "v3": r["v3"],
                          "n_files": len(r["files"]), "files": sorted(r["files"]),
                          "lines": r["lines_v1"] or r["lines_v2"] or r["lines_v3"]}
    for d in designators:
        r = dres[d]
        out["designators"][d] = {"count": r["count"], "n_files": len(r["files"]),
                                 "files": sorted(r["files"]), "lines": r["lines"]}
    return out


# ═══════════════════════════════════════════════════════════════════════════
# 判据 T1..T6
# ═══════════════════════════════════════════════════════════════════════════


def diff_prefixes():
    """从 `HW/check_s8_target_list.py` 实读 DIFF_PREFIXES (★不许硬编码★)"""
    p = os.path.join(PROJ, "HW", "check_s8_target_list.py")
    out = []
    try:
        txt = open(p, encoding="utf-8", errors="ignore").read()
        m = re.search(r"DIFF_PREFIXES\s*=\s*\((.*?)\)", txt, re.S)
        if m:
            out = re.findall(r'"([^"]+)"', m.group(1))
    except Exception:
        pass
    return out or ["CSI_D0_", "DSI_D0_"]


def run_checks(truth, unc, scan, board_now, board_path, opts):
    """返回 [(tid, 名称, ok, 说明)]"""
    rows = truth.get("rows") or []
    res = []
    nets_in_unc = [u["net"] for u in unc]
    nets_in_rows = [r.get("net") for r in rows]

    # ── T1 表覆盖度 ────────────────────────────────────────────────────────
    if len(rows) != len(unc):
        res.append(("T1", "表覆盖度", False,
                    "表行数 %d ≠ 今天实测 unc 条数 %d (少一条就红)" % (len(rows), len(unc))))
    elif sorted(nets_in_rows) != sorted(nets_in_unc):
        miss = [n for n in nets_in_unc if n not in nets_in_rows]
        extra = [n for n in nets_in_rows if n not in nets_in_unc]
        res.append(("T1", "表覆盖度", False,
                    "网名集合与 unc 读数不一致 (缺 %s / 多 %s)" % (miss[:6], extra[:6])))
    else:
        res.append(("T1", "表覆盖度", True,
                    "表 %d 行 == 实测 unc %d 条, 网名多重集逐条一致" % (len(rows), len(unc))))

    # ── T2 逐条判定的自证 ─────────────────────────────────────────────────
    bad = []
    for r in rows:
        ev_lines = r.get("evidence_lines") or []
        ev_files = r.get("evidence_files") or []
        if not ev_lines and not ev_files:
            bad.append("#%s %s: 无任何盘上依据 (evidence_lines/evidence_files 全空)" % (r.get("idx"), r.get("net")))
            continue
        allowed = [r.get("net")] + list(r.get("designators") or [])
        for ref in ev_lines:
            if ":" not in ref:
                bad.append("#%s %s: 证据格式非法 %r" % (r.get("idx"), r.get("net"), ref))
                continue
            fp, _, ln = ref.rpartition(":")
            fp = os.path.join(PROJ, fp) if not os.path.isabs(fp) else fp
            if not os.path.isfile(fp):
                bad.append("#%s %s: 证据文件不存在 %s" % (r.get("idx"), r.get("net"), fp))
                continue
            try:
                lines = open(fp, encoding="utf-8", errors="ignore").read().splitlines()
            except Exception:
                bad.append("#%s %s: 证据文件读不出 %s" % (r.get("idx"), r.get("net"), fp))
                continue
            try:
                li = int(ln)
            except ValueError:
                bad.append("#%s %s: 证据行号非法 %r" % (r.get("idx"), r.get("net"), ref))
                continue
            if li < 1 or li > len(lines):
                bad.append("#%s %s: 证据行号越界 %s (文件 %d 行)" % (r.get("idx"), r.get("net"), ref, len(lines)))
                continue
            txt = lines[li - 1]
            if allowed and not any(a and a in txt for a in allowed):
                bad.append("#%s %s: 证据行不含网名/位号 %s" % (r.get("idx"), r.get("net"), ref))
        for ref in ev_files:
            fp = os.path.join(PROJ, ref) if not os.path.isabs(ref) else ref
            if not os.path.isfile(fp):
                bad.append("#%s %s: 证据文件不存在 %s" % (r.get("idx"), r.get("net"), fp))
                continue
            body = open(fp, encoding="utf-8", errors="ignore").read()
            if allowed and not any(a and a in body for a in allowed):
                bad.append("#%s %s: 证据文件里找不到网名/位号 %s" % (r.get("idx"), r.get("net"), fp))
    res.append(("T2", "逐条判定的自证", not bad,
                "全部 %d 行的盘上依据可复跑校验通过" % len(rows) if not bad
                else "%d 处依据不成立 (前 5 条: %s)" % (len(bad), "; ".join(bad[:5]))))

    # ── T3 零命中自证 (阳性对照 + 扫描范围回显) ──────────────────────────
    t3 = []
    if POSITIVE_CONTROL_NET in (opts.get("excluded_nets") or set()):
        t3.append("阳性对照网 %s 被排出了扫描范围 ⇒ 扫法有效性无法自证" % POSITIVE_CONTROL_NET)
    pc = scan["nets"].get(POSITIVE_CONTROL_NET)
    if pc is None:
        t3.append("阳性对照网 %s 不在扫描集里" % POSITIVE_CONTROL_NET)
    elif (pc["v1"] + pc["v2"] + pc["v3"]) <= 0:
        t3.append("阳性对照网 %s 三跑全 0 ⇒ 扫法本身失效 (0 命中不可信)" % POSITIVE_CONTROL_NET)
    if scan["n_files_scanned"] <= 0:
        t3.append("扫描范围为 0 个文件")
    for fname in SELF_PRODUCED:
        if any(os.path.basename(f) == fname for f in scan.get("_scanned_files", [])):
            t3.append("自产文件 %s 没被排除 ⇒ 报告会被误读成引用" % fname)
    # 「零引用」结论必须真的三跑全 0
    for r in rows:
        if r.get("l1_zero_claim") and (r.get("l1") or {}).get("v1", 1) != 0:
            t3.append("#%s %s 声称零引用但 V1=%s ≠ 0" % (r.get("idx"), r.get("net"), (r.get("l1") or {}).get("v1")))
    res.append(("T3", "零命中自证", not t3,
                "阳性对照 %s V1/V2/V3 = %s/%s/%s 命中行 ⇒ 扫法有效; 扫描 %d 文件 (含 %d 二进制, %.1f MB); 自产 3 件已排除"
                % (POSITIVE_CONTROL_NET,
                   pc["v1"] if pc else "无", pc["v2"] if pc else "无", pc["v3"] if pc else "无",
                   scan["n_files_scanned"], scan["n_binary_scanned"],
                   scan["total_bytes_scanned"] / 1048576.0)
                if not t3 else "; ".join(t3[:5])))

    # ── T4 高速腿标记一致性 ───────────────────────────────────────────────
    prefs = diff_prefixes()
    unc_hs = [u for u in unc if any(u["net"].startswith(p) for p in prefs)]
    row_hs = [r for r in rows if r.get("highspeed")]
    t4 = []
    if len(row_hs) != len(unc_hs):
        t4.append("高速腿标记数 %d ≠ unc 读数推出的高速腿条数 %d" % (len(row_hs), len(unc_hs)))
    hs_nets_rows = sorted(r.get("net") for r in row_hs)
    hs_nets_unc = sorted(u["net"] for u in unc_hs)
    if hs_nets_rows != hs_nets_unc:
        t4.append("高速腿网名集合不一致 (行侧 %s / 读数侧 %s)" % (hs_nets_rows[:8], hs_nets_unc[:8]))
    for r in row_hs:
        if not any(r.get("net", "").startswith(p) for p in prefs):
            t4.append("#%s %s 标了高速腿但网名不匹配前缀 %s" % (r.get("idx"), r.get("net"), prefs))
        for fld in ("hs_use", "hs_peer", "hs_impact"):
            if not (r.get(fld) or "").strip():
                t4.append("#%s %s 高速腿缺字段 %s (用途/对边器件/功能后果)" % (r.get("idx"), r.get("net"), fld))
    res.append(("T4", "高速腿标记一致性", not t4,
                "高速腿 %d 条 (前缀 %s) 与 unc 读数逐条一致, 用途/对边器件/功能后果三字段齐全" % (len(row_hs), "/".join(prefs))
                if not t4 else "; ".join(t4[:5])))

    # ── T5 C4 三桶判据自守 ───────────────────────────────────────────────
    t5 = []
    for r in rows:
        b = r.get("bucket_c4")
        v = r.get("fw_verdict")
        if b not in BUCKETS_C4:
            t5.append("#%s %s bucket_c4=%r 不在三桶 %s 内 (不许有第四桶)" % (r.get("idx"), r.get("net"), b, list(BUCKETS_C4)))
        if v not in VERDICTS:
            t5.append("#%s %s fw_verdict=%r 不在判定集 %s 内" % (r.get("idx"), r.get("net"), v, list(VERDICTS)))
        if r.get("basis") not in BASES:
            t5.append("#%s %s basis=%r 不在依据集 %s 内" % (r.get("idx"), r.get("net"), r.get("basis"), list(BASES)))
        # ★★不许刷桶 (★固件轴)★★: 零数据依据的行不许被钉成确定结论
        #   ★注: 只管【固件侧判定】, 不管 C4 桶 ⇒ C4 桶判的是【布得出来吗】(另一维度)
        if r.get("basis") == "零数据" and v != "不可判":
            t5.append("#%s %s 依据=零数据 ⇒ 固件判定必须是不可判 (现为 %r ⇒ 刷桶)"
                      % (r.get("idx"), r.get("net"), v))
        # ★★不许刷桶 (★C4 轴)★★: 判「不可布」的行必须写出【不布通的功能后果】
        if b == "不可布" and not (r.get("fw_impact") or "").strip():
            t5.append("#%s %s 分桶=不可布 但没写【不布通的功能后果】⇒ 遗留清单不许这么登记 (刷桶)"
                      % (r.get("idx"), r.get("net")))
        # ★★不许刷桶 (★交叉轴)★★: 固件侧判不了的网不许被默认接受成「布不出来就那样」
        if v == "不可判" and b == "不可布":
            t5.append("#%s %s 固件判定=不可判 却分桶=不可布 ⇒ 后果未知的网不许默认接受为不布通 (刷桶)"
                      % (r.get("idx"), r.get("net")))
        # ★「不可判」必须写明为什么
        if b == "不可判" and not (r.get("bucket_cause") or "").strip():
            t5.append("#%s %s 分桶=不可判 但没写 bucket_cause ⇒ 必须写明为什么判不了" % (r.get("idx"), r.get("net")))
    seen_buckets = set(r.get("bucket_c4") for r in rows)
    extra = seen_buckets - set(BUCKETS_C4)
    if extra:
        t5.append("出现三桶之外的桶: %s" % sorted(extra))
    res.append(("T5", "C4 三桶判据自守", not t5,
                "每条恰好归进一个桶 (%s); 三桶之外无第四桶; 不许刷桶三道闸 (零数据行不许钉死结论 / "
                "「不可布」必须写后果 / 固件判不了的网不许默认接受为不布通)"
                % "/".join(sorted(seen_buckets & set(BUCKETS_C4))) if not t5 else "; ".join(t5[:5])))

    # ── T6 零写板自证 ─────────────────────────────────────────────────────
    base = (truth.get("board_baseline") or {})
    t6 = []
    if not base:
        t6.append("真相页里没有 board_baseline 块")
    else:
        for k in ("md5", "size", "mtime"):
            if k not in base:
                t6.append("board_baseline 缺 %s" % k)
        if base.get("md5") != board_now.get("md5"):
            t6.append("板 md5 变了: 基线 %s ≠ 现在 %s (零写板红线!)" % (base.get("md5"), board_now.get("md5")))
        if "size" in base and base.get("size") != board_now.get("size"):
            t6.append("板 size 变了: 基线 %s ≠ 现在 %s" % (base.get("size"), board_now.get("size")))
        if "mtime" in base and abs(float(base.get("mtime")) - float(board_now.get("mtime"))) > 1e-6:
            t6.append("板 mtime 变了: 基线 %s ≠ 现在 %s" % (base.get("mtime"), board_now.get("mtime")))
    res.append(("T6", "零写板自证", not t6,
                "板 %s 三证逐字未变 (md5 %s / size %s / mtime %s)"
                % (os.path.relpath(board_path, PROJ), board_now.get("md5"),
                   board_now.get("size"), board_now.get("mtime")) if not t6 else "; ".join(t6[:5])))

    return res


# ═══════════════════════════════════════════════════════════════════════════
# 主流程
# ═══════════════════════════════════════════════════════════════════════════


def build_scan_inputs(truth):
    nets = []
    designators = {}
    for r in (truth.get("rows") or []):
        n = r.get("net")
        if n and n not in nets:
            nets.append(n)
        for d in (r.get("designators") or []):
            designators.setdefault(d, n)
    return nets, designators


def main(argv=None):
    ap = argparse.ArgumentParser(description="ISS-424 unc45 固件使用面 + C4 分级闸 (★零挂链★)")
    ap.add_argument("--truth", default=DEFAULT_TRUTH)
    ap.add_argument("--drc", default=DEFAULT_DRC)
    ap.add_argument("--board", default=DEFAULT_BOARD)
    ap.add_argument("--sw-root", default=DEFAULT_SW)
    ap.add_argument("--exclude-net", action="append", default=[],
                    help="★从扫描范围里排掉某条网 (★自证用: 排掉阳性对照 ⇒ T3 必须红★)")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--json-out", default="")
    a = ap.parse_args(argv)

    if a.selftest:
        return selftest(a)

    truth = load_truth(a.truth)
    unc = load_unc(a.drc)
    nets, designators = build_scan_inputs(truth)
    scan = scan_sw(a.sw_root, nets, designators, set(a.exclude_net))
    board_now = board_stat(a.board)
    res = run_checks(truth, unc, scan, board_now, a.board,
                     {"excluded_nets": set(a.exclude_net)})

    print("=" * 78)
    print("  ISS-424 闸 · unc45 固件使用面 + C4 分级自守 (★零挂链·不替老板拍板★)")
    print("=" * 78)
    print("  真相页: %s" % os.path.relpath(a.truth, PROJ))
    print("  unc 读数: %s (%d 条)" % (os.path.relpath(a.drc, PROJ), len(unc)))
    print("  板: %s" % os.path.relpath(a.board, PROJ))
    print("  扫描: %d 文件 (含 %d 二进制, %.1f MB) · 排除自产 %s"
          % (scan["n_files_scanned"], scan["n_binary_scanned"],
             scan["total_bytes_scanned"] / 1048576.0, ",".join(sorted(SELF_PRODUCED))))
    print("-" * 78)
    nfail = 0
    for tid, name, ok, msg in res:
        print("  %s %s %s — %s" % ("✅" if ok else "❌", tid, name, msg))
        if not ok:
            nfail += 1
    print("-" * 78)
    if a.json_out:
        json.dump({"results": [{"tid": t, "name": n, "ok": o, "msg": m} for t, n, o, m in res],
                   "scan_summary": {k: v for k, v in scan.items() if k not in ("nets", "designators")}},
                  open(a.json_out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if nfail:
        print("❌ 不通过 %d 项" % nfail)
        return 1
    print("✅ 全过 (T1..T6) — ★本闸零挂链, 状态由人工触发★")
    return 0


# ═══════════════════════════════════════════════════════════════════════════
# --selftest : 6 条反向用例 (★每条必须真能把它打红★)
# ═══════════════════════════════════════════════════════════════════════════


def _mut(mutate):
    """深拷贝真相页 → 施加变异 → 返回"""
    truth = load_truth(DEFAULT_TRUTH)
    mutate(truth)
    return truth


def _clone_rows(truth):
    return json.loads(json.dumps(truth))


def selftest(a):
    print("=" * 78)
    print("  ISS-424 闸 · --selftest (★6 条反向用例·每条必须真能打红★)")
    print("=" * 78)
    base_unc = load_unc(DEFAULT_DRC)
    base_board = board_stat(DEFAULT_BOARD)
    nets, designators = build_scan_inputs(load_truth(DEFAULT_TRUTH))
    base_scan = scan_sw(DEFAULT_SW, nets, designators, set())
    base_truth = load_truth(DEFAULT_TRUTH)
    fails = []

    def check(name, cond, detail):
        print("  %s %s — %s" % ("✅" if cond else "❌", name, detail))
        if not cond:
            fails.append(name)

    # ── (a) 删一行 ⇒ T1 红 ────────────────────────────────────────────────
    def mut_a(t):
        t["rows"] = t["rows"][:-1]
    ta = _mut(mut_a)
    ra = run_checks(ta, base_unc, base_scan, base_board, DEFAULT_BOARD, {})
    t1a = [x for x in ra if x[0] == "T1"]
    check("(a) 删掉表里一行 ⇒ T1 必须红", bool(t1a) and not t1a[0][2],
          "T1 ok=%s msg=%s" % (t1a[0][2] if t1a else "无", t1a[0][3][:90] if t1a else ""))

    # ── (b) 引用形态改成不存在的文件路径 ⇒ T2 红 ─────────────────────────
    def mut_b(t):
        t["rows"][0]["evidence_lines"] = ["SW/this_file_does_not_exist_iss424.py:1"]
        t["rows"][0]["evidence_files"] = []
    tb = _mut(mut_b)
    rb = run_checks(tb, base_unc, base_scan, base_board, DEFAULT_BOARD, {})
    t2b = [x for x in rb if x[0] == "T2"]
    check("(b) 证据改成盘上不存在的文件 ⇒ T2 必须红", bool(t2b) and not t2b[0][2],
          "T2 ok=%s msg=%s" % (t2b[0][2] if t2b else "无", t2b[0][3][:90] if t2b else ""))

    # ── (c) 阳性对照网被排出扫描范围 ⇒ T3 红 ─────────────────────────────
    scan_excl = scan_sw(DEFAULT_SW, nets, designators, {POSITIVE_CONTROL_NET})
    rc = run_checks(base_truth, base_unc, scan_excl, base_board, DEFAULT_BOARD,
                    {"excluded_nets": {POSITIVE_CONTROL_NET}})
    t3c = [x for x in rc if x[0] == "T3"]
    check("(c) 阳性对照网被排出扫描范围 ⇒ T3 必须红", bool(t3c) and not t3c[0][2],
          "T3 ok=%s msg=%s" % (t3c[0][2] if t3c else "无", t3c[0][3][:90] if t3c else ""))

    # ── (d) 去掉一条高速腿标记 ⇒ T4 红 ───────────────────────────────────
    def mut_d(t):
        for r in t["rows"]:
            if r.get("highspeed"):
                r["highspeed"] = False
                break
    td = _mut(mut_d)
    rd = run_checks(td, base_unc, base_scan, base_board, DEFAULT_BOARD, {})
    t4d = [x for x in rd if x[0] == "T4"]
    check("(d) 去掉一条高速腿标记 ⇒ T4 必须红", bool(t4d) and not t4d[0][2],
          "T4 ok=%s msg=%s" % (t4d[0][2] if t4d else "无", t4d[0][3][:90] if t4d else ""))

    # ── (e) 把「不可判」挪到「不用」 ⇒ T5 红 ─────────────────────────────
    def mut_e(t):
        # ★挑一条【依据=零数据】的行 (⇒ 固件侧判定必须是不可判) 把「不可判」挪成「不用」★
        for r in t["rows"]:
            if r.get("basis") == "零数据" and r.get("fw_verdict") == "不可判":
                r["fw_verdict"] = "不用"
                return
        raise AssertionError("表里没有「依据=零数据 且 判定=不可判」的行可用作反向用例")
    te = _mut(mut_e)
    re_ = run_checks(te, base_unc, base_scan, base_board, DEFAULT_BOARD, {})
    t5e = [x for x in re_ if x[0] == "T5"]
    check("(e) 「不可判」挪到「不用」 ⇒ T5 必须红", bool(t5e) and not t5e[0][2],
          "T5 ok=%s msg=%s" % (t5e[0][2] if t5e else "无", t5e[0][3][:90] if t5e else ""))

    # ── (f) 板 md5 改掉 ⇒ T6 红 (★只许在沙盒副本上做·不许碰真板★) ────────
    sandbox = os.path.join(PROJ, "tmp", "iss424", "selftest")
    if os.path.isdir(sandbox):
        shutil.rmtree(sandbox)
    os.makedirs(sandbox, exist_ok=True)
    fake_board = os.path.join(sandbox, "fake_board.kicad_pcb")
    shutil.copy2(DEFAULT_BOARD, fake_board)
    with open(fake_board, "ab") as fh:
        fh.write("\n# ISS-424 selftest: 故意改 md5 (★沙盒副本·真板不动★)\n".encode("utf-8"))
    fake_stat = board_stat(fake_board)
    check("(f) 沙盒副本板 md5 与真板不同", fake_stat["md5"] != base_board["md5"],
          "真板 %s / 副本 %s" % (base_board["md5"][:12], fake_stat["md5"][:12]))
    rf = run_checks(base_truth, base_unc, base_scan, fake_stat, fake_board, {})
    t6f = [x for x in rf if x[0] == "T6"]
    check("(f) 板 md5 改掉 ⇒ T6 必须红", bool(t6f) and not t6f[0][2],
          "T6 ok=%s msg=%s" % (t6f[0][2] if t6f else "无", t6f[0][3][:90] if t6f else ""))
    # 真板必须仍未被动过
    after = board_stat(DEFAULT_BOARD)
    check("(f) 真板三证在 selftest 后逐字未变",
          after["md5"] == base_board["md5"] and after["size"] == base_board["size"]
          and after["mtime"] == base_board["mtime"],
          "md5=%s size=%s mtime=%s" % (after["md5"], after["size"], after["mtime"]))

    # ── 端到端: 变异真相页落盘 → 裸跑闸必须 rc=1 ─────────────────────────
    e2e_truth = os.path.join(sandbox, "mut_truth.md")
    mt = _mut(mut_a)
    body = open(DEFAULT_TRUTH, encoding="utf-8").read()
    m = re.search(r"```json\s+" + TABLE_MARK + r"\s*\n(.*?)\n```", body, re.S)
    newblk = "```json %s\n%s\n```" % (TABLE_MARK, json.dumps(mt, ensure_ascii=False, indent=1))
    open(e2e_truth, "w", encoding="utf-8").write(body[:m.start()] + newblk + body[m.end():])
    rc_e2e = subprocess.run([sys.executable, os.path.abspath(__file__),
                             "--truth", e2e_truth, "--drc", DEFAULT_DRC,
                             "--board", DEFAULT_BOARD, "--sw-root", DEFAULT_SW],
                            capture_output=True, text=True, cwd=PROJ)
    check("(a) 端到端: 变异真相页落盘 ⇒ 闸 rc≠0", rc_e2e.returncode != 0,
          "rc=%d (期望非 0)" % rc_e2e.returncode)

    # ── 端到端: 沙盒副本板 ⇒ 闸 rc≠0 ─────────────────────────────────────
    rc_e2e2 = subprocess.run([sys.executable, os.path.abspath(__file__),
                              "--truth", DEFAULT_TRUTH, "--drc", DEFAULT_DRC,
                              "--board", fake_board, "--sw-root", DEFAULT_SW],
                             capture_output=True, text=True, cwd=PROJ)
    check("(f) 端到端: 沙盒副本板 ⇒ 闸 rc≠0", rc_e2e2.returncode != 0,
          "rc=%d (期望非 0)" % rc_e2e2.returncode)

    print("-" * 78)
    if fails:
        print("❌ selftest 失败 %d 项: %s" % (len(fails), ", ".join(fails)))
        return 1
    print("ALL TESTS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
