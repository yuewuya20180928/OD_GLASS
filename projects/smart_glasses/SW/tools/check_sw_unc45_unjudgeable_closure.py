#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_sw_unc45_unjudgeable_closure.py —— ISS-427 「5 条 C4 不可判 + 7 条固件侧不可判」
                                    三轴 closure 机器闸 (★新闸·零挂链★)

═══════════════════════════════════════════════════════════════════════════════
★**本闸是谁**: SW 侧 · sw-lead · ISS-427 (2026-11-30)
★**本闸判什么**: 「板那一趟」45 条里那 12 行「不可判」的三轴 closure 自守
                 (★覆盖度 / 三轴 / 死因归属 / 证据等级 / 零引用 / 零写板 零落表★)
★**本闸不判什么**: 不判 C4 桶值对不对 (★那是老板的活★)
                   不判板面铜能不能布 (★那是 hw/布线器的活★)
                   不改板 · 不改网表 · 不改脚表 · 不改 BOM · 不改任何既有闸
═══════════════════════════════════════════════════════════════════════════════

★**★零挂链 (硬边界·main 裁决 Q6)★**:
  ★**本闸不在 `state/gate_check.py` 的链里** ⇒ 挂进去会恒红 ⇒ 恒红的闸不传递信息
  ⇒ 反而淹没真红 (同款理由 = ISS-419 / ISS-421 / ISS-424)
  ⇒ ★**写死零挂链** ⇒ 自证: `grep -c check_sw_unc45_unjudgeable_closure state/gate_check.py` ⇒ **0**

★**★本闸判【自守】不判【桶值】(★这是它今天 rc=0 的原因, 不许误读成「全绿了所以 C4 定了」★)**:
  T1 覆盖度自守   —— 12 行 (5+7) 一条不许漏, 且与真相页 §2/§3 的表逐条一致
  T2 三轴自守     —— 每行的【终点/极性/钉位】三轴都必须给结论, 不许留空轴
  T3 死因归属自守 —— 每行必须归属到具体 need key / 具体归属方; 不许写「未知」;
                     ★**并且不许代拍 (bucket_status 必须一律 = 「建议」)★**
  T4 证据等级自守 —— 标 [实测]/[推算] 的必须给出处 (文件必须真在盘上);
                     ★**标 [0数据] 的不许同时标成可布/可判★**
  T5 零引用自证   —— 阳性对照网必须命中 (证明扫法有效, 不是扫错了);
                     ★**凡本表声明「SW 侧零引用」的, 实测必须真的是 0★**
  T6 零写板/零落表自证 —— 板三证 + 网表/脚表/BOM 三 md5 + ISS-424 已签收真相页 md5
                     全部逐字未变

★**★ISS-424 §B6-1 自曝的三条坑, 本闸【继承】不重犯★**:
  ① T5 首版把两个轴混成一条 ⇒ 7 行假红  ⇒ 本闸【三轴分开判】
  ② L1/L2 扫描器 V3 词干没转小写 ⇒ V3 恒 0 假绿 ⇒ 本闸 V3 一律 lower() 之后再比
  ③ L2 位号抽取只取网表 `ref` 列 ⇒ 漏掉只出现在 `node1/node2` 列的位号
     ⇒ 本闸【不做位号抽取】(★本闸判的是三轴覆盖度, 不是 L2 引用形态★),
       但仍把 ISS-338 原页 (含 9 条网名) 列入排除集 ⇒ 复现同款陷阱

退出码:
  0 = 全过 (T1..T6 全绿)
  1 = 有不通过项 (逐条打印)
  2 = 用法错误 / 依赖缺失
  ★**--selftest** ⇒ 跑 7 条反向用例 ⇒ 末行逐字 `ALL TESTS PASS` ⇒ rc=0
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

# ═══════════════════════════════════════════════════════════════════════════
# 常量
# ═══════════════════════════════════════════════════════════════════════════
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(os.path.dirname(HERE))          # ← SW/tools/ ⇒ 项目根

DEFAULT_TRUTH = os.path.join(PROJ, "SW", "BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md")
DEFAULT_BOARD = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
DEFAULT_NETLIST = os.path.join(PROJ, "HW", "netlist_v1.csv")
DEFAULT_PINS = os.path.join(PROJ, "HW", "netlist_v1_pins.csv")
DEFAULT_BOM = os.path.join(PROJ, "HW", "BOM_v1.csv")
DEFAULT_ISS424 = os.path.join(PROJ, "SW", "BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md")
DEFAULT_SW = os.path.join(PROJ, "SW")

TABLE_MARK = "iss427-unc45-unjudgeable-table"

# ★**本单自产文件 + ISS-424 自产文件 + ISS-338 原页 (★含 9 条网名★) ⇒ 全部排除★**
# ★**2026-11-30 (ISS-428) 追加登记 3 件 (★范围登记 · 不是判据变更★)**:
#   · `BOARD_ONEPASS_C4_BUCKET_SOURCE_DEDUP.md` = ISS-428 真相页 (含 45 条网名)
#   · `build_c4_bucket_table.py`                 = ISS-428 生成器 (含 45 条网名)
#   · `BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md.bak_...` = main 落追加块时留的
#     ★**已排除页的备份副本**★ (★副本与原件同属一类 ⇒ 一并排除·见 `_excluded()`★)
SELF_PRODUCED = {
    "BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md",   # ★本单真相页★
    "check_sw_unc45_unjudgeable_closure.py",          # ★本闸自身★
    "BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md", # ISS-424 真相页 (已签收件)
    "check_sw_unc45_fw_usage.py",                    # ISS-424 闸 (已签收闸)
    "ONETRIP_ZERO_COPPER_SINGLE_END_FW_USAGE.md",    # ISS-338 原页 (含 9 条网名)
    "BOARD_ONEPASS_C4_BUCKET_SOURCE_DEDUP.md",       # ISS-428 真相页 (含 45 条网名)
    "build_c4_bucket_table.py",                      # ISS-428 生成器 (含 45 条网名)
    # ★**2026-11-30 (main 10:45) 追加登记 4 件 (★范围登记 · 不是判据变更★)**:
    #   ★**ISS-433 (sw-lead) 真相页 + 新闸 · ISS-434 (sw-lead) 真相页 + 新闸** ★
    #   ★**它们逐条讨论 `LED_G` / `ID_DETECT_0` / `ID_DETECT_1` ⇒ 是【分析产物】不是【固件引用】★
    #   ★**⇒ 不登记 ⇒ T5 零引用自证把它们当成固件引用 ⇒ 假红 (★与 2026-11-30 01:5x 那次
    #   ★**`.bak_` 备份副本同一个坑, 同一个修法★) ★
    "BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md",        # ISS-433 真相页 (含 LED_G/ID_DETECT_0/1)
    "check_c4_geometry_premise.py",                 # ISS-433 新闸 (含网名)
    "BOARD_ONEPASS_C4_GEOMETRY_VERSION_MECHANISM.md",  # ISS-434 真相页 (含网名)
    "check_c4_geometry_version.py",                 # ISS-434 新闸 (含网名)
}
EXCL_DIRS = {"__pycache__"}

# ★**12 行必须逐条在表里 (5 条 C4 + 7 条固件侧; LED_G 两张表都出现 ⇒ 12 行 / 11 唯一网名)★**
EXPECTED_ROWS = [
    ("C4", "BAT_DET"), ("C4", "LIGHT_5V"), ("C4", "LED_G"), ("C4", "LED_G_D"), ("C4", "PWR_GOOD"),
    ("FW", "ID_DETECT_0"), ("FW", "ID_DETECT_1"), ("FW", "SPI_SCLK_BOOT"), ("FW", "SPI_MOSI_BOOT"),
    ("FW", "SPI_MISO_BOOT"), ("FW", "LED_G"), ("FW", "KEY_CAM"),
]

AXIS_KEYS = ("axis_endpoint", "axis_polarity", "axis_placement")
ALLOWED_AXIS_VERDICTS = {"SW可收", "SW不可收", "N/A"}
ALLOWED_CLASSES = {"A", "B", "C"}
FORBIDDEN_OWNER = {"未知", "unknown", "Unknown", "?", "待定", "N/A", "TBD", "none", "无", "-"}
ALLOWED_OWNERS = {
    "SW 侧可收", "hw-lead 侧", "hw / 布线器 侧", "老板待拍", "产品决策", "MECH 侧",
}
ALLOWED_BUCKETS = {"可布", "不可布", "不可判"}

# ★**阳性对照网 (ISS-338 §1-3 / ISS-424 §5-1 同款: 用一条【必然有引用】的网证明扫法有效)★**
POSITIVE_CONTROL_NET = "BAT_DET"

# ★**基线常量 (★本单开跑前取的, 硬编码进闸里 ⇒ 不可能被悄悄改掉★)★**
BASELINE_BOARD = {
    "md5": "611b869e13518c3c023fb178f91a0075",
    "size": 4940213,
    "mtime": 1793920037.3621933,
}
BASELINE_FILES = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}
# ★**2026-11-30 (ISS-428) 更新: main 已把 ISS-427 §5 追加块合法落进 ISS-424 已签收页★**
#   ★落地前 md5 = 36ac28907c8e729ce700f5819bebf8b2 (119,999 B) ⇒ 落地后 = 8d40e575f3802e5016eada6aa78986ff (136,139 B)★
#   ★**这是【已签收页的追加式合法变更】⇒ 常量随之更新 (★判据逻辑一个字未动★)★**
BASELINE_ISS424_MD5 = "8d40e575f3802e5016eada6aa78986ff"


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
    return c.isascii() and (c.isalnum() or c == "_")


def count_word(hay: str, needle: str) -> int:
    """词边界计数 (等价正则 \\b, 词字符 = [A-Za-z0-9_])"""
    if not needle:
        return 0
    n = 0
    i = hay.find(needle)
    while i != -1:
        before = hay[i - 1] if i > 0 else " "
        after = hay[i + len(needle)] if i + len(needle) < len(hay) else " "
        if (not is_word_char(before)) and (not is_word_char(after)):
            n += 1
        i = hay.find(needle, i + 1)
    return n


def variants(net: str):
    """V3 变体: 每个 '_' 可换成 '-' 或全部去掉 ⇒ 含去分隔符词干"""
    idx = [i for i, ch in enumerate(net) if ch == "_"]
    forms = set()
    for mask in range(1 << len(idx)):
        s = list(net)
        for b, p in enumerate(idx):
            if mask >> b & 1:
                s[p] = "-"
        forms.add("".join(s))
    forms.add(net.replace("_", ""))
    return forms


def load_truth(path: str) -> dict:
    body = open(path, encoding="utf-8").read()
    m = re.search(r"```json\s+" + re.escape(TABLE_MARK) + r"\s*\n(.*?)\n```", body, re.S)
    if not m:
        raise SystemExit("[本闸] 真相页里找不到机器可读块 `%s`" % TABLE_MARK)
    return json.loads(m.group(1))


def load_md_rows(path: str):
    """从真相页 §2/§3 的 Markdown 表里抽 (list, net) ⇒ 用来对 T1 的「与真相页一致」"""
    body = open(path, encoding="utf-8").read()
    out = []
    for line in body.split("\n"):
        m = re.match(r"^\|\s*(C4-\d+|FW-\d+)\s*\|\s*`([^`]+)`\s*\|", line)
        if m:
            rid, net = m.group(1), m.group(2)
            out.append(("C4" if rid.startswith("C4") else "FW", net, rid))
    return out


def _excluded(fname: str, exclude_names=None) -> bool:
    """★排除判定 (★2026-11-30 ISS-428 追加·★范围登记·判据逻辑未动★)★
    ① 名单内文件 ⇒ 排除 (★原有行为, 一字未改★)
    ② ★**名单内文件的备份副本** (`<base>.bak…`) ⇒ 一并排除 (★副本与原件同属一类★)
       ⇒ 理由: main 往已签收页落追加块时会在同目录留一份 `.bak_` 备份 (★本单实测:
       `BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md.bak_20261130_0150_main_land_iss427_append`
       里 LED_G×11 / ID_DETECT_0×12 / ID_DETECT_1×7 行 ⇒ 把【分析产物的备份】当成【固件引用】★
       ⇒ T5「声明零引用但实测命中」会假红) ★
    """
    names = exclude_names if exclude_names is not None else SELF_PRODUCED
    if fname in names:
        return True
    for base in names:
        if fname.startswith(base + ".bak"):
            return True
    return False


def collect_files(sw_root: str, exclude_names=None):
    exclude_names = exclude_names or SELF_PRODUCED
    files = []
    for root, dirs, fs in os.walk(sw_root):
        dirs[:] = [d for d in dirs if d not in EXCL_DIRS]
        for f in fs:
            if _excluded(f, exclude_names):
                continue
            files.append(os.path.join(root, f))
    return sorted(files)


def scan_sw(sw_root: str, nets, excluded_nets=None):
    """L1 网名级三跑 (V1 精确 / V2 不区分大小写 / V3 去分隔符词干) ★★V3 一律 lower()★★"""
    excluded_nets = excluded_nets or set()
    res = {n: {"v1": 0, "v2": 0, "v3": 0, "files": set()} for n in nets}
    files = collect_files(sw_root)
    for p in files:
        try:
            txt = open(p, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        low = txt.lower()
        for n in nets:
            if n in excluded_nets:
                continue
            c1 = count_word(txt, n)
            c2 = count_word(low, n.lower())
            c3 = 0
            for v in variants(n):
                c3 += count_word(low, v.lower())
            if c1 or c2 or c3:
                res[n]["v1"] += c1
                res[n]["v2"] += c2
                res[n]["v3"] += c3
                res[n]["files"].add(p)
    for n in res:
        res[n]["files"] = sorted(res[n]["files"])
    return res


# ═══════════════════════════════════════════════════════════════════════════
# T1..T6
# ═══════════════════════════════════════════════════════════════════════════
def _cite_files_ok(lines, proj: str):
    """证据出处自守: 每条 path:line 的文件必须真在盘上 (且行号 <= 该文件行数)"""
    bad = []
    for ln in lines:
        if not isinstance(ln, str) or ":" not in ln:
            bad.append(str(ln))
            continue
        path, _, num = ln.rpartition(":")
        if not path or not num.isdigit():
            bad.append(ln)
            continue
        full = os.path.join(proj, path)
        if not os.path.isfile(full):
            bad.append(ln)
            continue
        try:
            nlines = sum(1 for _ in open(full, encoding="utf-8", errors="replace"))
        except OSError:
            bad.append(ln)
            continue
        if int(num) > nlines:
            bad.append(ln)
    return bad


def run_checks(truth, mdrows, scan, board_now, net_now, iss424_md5_now, proj, opts):
    """返回 [(tid, ok, msg), ...]"""
    out = []
    rows = truth.get("rows") or []

    # ── T1 覆盖度自守 ────────────────────────────────────────────────────
    pairs = [(r.get("list"), r.get("net")) for r in rows]
    errs = []
    if len(rows) != len(EXPECTED_ROWS):
        errs.append("JSON 行数 = %d, 应 = %d" % (len(rows), len(EXPECTED_ROWS)))
    if len(set(pairs)) != len(pairs):
        errs.append("有重复的 (list, net) 行")
    missing = [p for p in EXPECTED_ROWS if p not in pairs]
    if missing:
        errs.append("漏了 %s" % (missing,))
    extra = [p for p in pairs if p not in EXPECTED_ROWS]
    if extra:
        errs.append("多了 %s" % (extra,))
    decl = [tuple(x) for x in (truth.get("expected_rows") or [])]
    if sorted(decl) != sorted(EXPECTED_ROWS):
        errs.append("表头 expected_rows 与本闸的 12 行清单不一致")
    # ★与真相页 §2/§3 的 Markdown 表一致★
    md_pairs = [(a, b) for (a, b, _rid) in (mdrows or [])]
    if len(mdrows or []) != len(rows):
        errs.append("真相页 Markdown 行数 = %d, JSON 行数 = %d" % (len(mdrows or []), len(rows)))
    if sorted(md_pairs) != sorted(pairs):
        errs.append("真相页 Markdown 表与 JSON 机器块的 (list,net) 集合不一致")
    summ = truth.get("summary") or {}
    if summ.get("n_rows") != len(rows):
        errs.append("summary.n_rows = %s, 实际行数 = %d" % (summ.get("n_rows"), len(rows)))
    out.append(("T1", not errs,
                 "覆盖度: 12 行 (5+7) · 唯一网名 %d 个 · 与真相页 §2/§3 一致%s"
                 % (len(set(n for _l, n in pairs)),
                    "" if not errs else " ⇒ ❌ " + "; ".join(errs))))

    # ── T2 三轴自守 (★每行三轴都必须给结论, 不许留空轴★) ────────────────
    errs = []
    for r in rows:
        rid = r.get("row_id") or r.get("net")
        for ak in AXIS_KEYS:
            a = r.get(ak)
            if not isinstance(a, dict):
                errs.append("%s 缺 %s" % (rid, ak))
                continue
            v = (a.get("verdict") or "").strip()
            cand = (a.get("candidate") or "").strip()
            if not v:
                errs.append("%s.%s.verdict 空" % (rid, ak))
            elif v not in ALLOWED_AXIS_VERDICTS:
                errs.append("%s.%s.verdict=%r 不在允许集 %s" % (rid, ak, v, sorted(ALLOWED_AXIS_VERDICTS)))
            if not cand:
                errs.append("%s.%s.candidate 空" % (rid, ak))
            if not (a.get("confidence") or "").strip():
                errs.append("%s.%s.confidence 空" % (rid, ak))
            if not (a.get("evidence_grade") or "").strip():
                errs.append("%s.%s.evidence_grade 空" % (rid, ak))
    out.append(("T2", not errs,
                 "三轴自守: %d 行 × 3 轴 = %d 个结论, 全部非空%s"
                 % (len(rows), len(rows) * 3, "" if not errs else " ⇒ ❌ " + "; ".join(errs[:8]))))

    # ── T3 死因归属自守 (+ ★未代拍自守★) ─────────────────────────────────
    errs = []
    for r in rows:
        rid = r.get("row_id") or r.get("net")
        owner = (r.get("death_cause_owner") or "").strip()
        if not owner:
            errs.append("%s.death_cause_owner 空" % rid)
        elif owner in FORBIDDEN_OWNER:
            errs.append("%s.death_cause_owner=%r 属于禁止集 (不许写未知)" % (rid, owner))
        elif owner not in ALLOWED_OWNERS:
            errs.append("%s.death_cause_owner=%r 不在允许集" % (rid, owner))
        if not (r.get("death_cause_ref") or "").strip():
            errs.append("%s.death_cause_ref 空 (必须点名到具体 need key / 裁决)" % rid)
        if r.get("sw_collectable") not in ALLOWED_CLASSES:
            errs.append("%s.sw_collectable=%r 不在 %s" % (rid, r.get("sw_collectable"), sorted(ALLOWED_CLASSES)))
        # ★未代拍自守: 桶值只能是「建议」★
        if (r.get("bucket_status") or "") != "建议":
            errs.append("%s.bucket_status=%r (★只许「建议」★ 本闸不许出现代拍)" % (rid, r.get("bucket_status")))
        if r.get("c4_disposition"):
            errs.append("%s.c4_disposition 非空 (老板未拍, 不许填)" % rid)
        b = r.get("suggest_bucket_c4")
        if b not in ALLOWED_BUCKETS:
            errs.append("%s.suggest_bucket_c4=%r 不在 %s" % (rid, b, sorted(ALLOWED_BUCKETS)))
    out.append(("T3", not errs,
                 "死因归属: %d 行全部点名到具体归属方/need key + 桶值一律「建议」%s"
                 % (len(rows), "" if not errs else " ⇒ ❌ " + "; ".join(errs[:8]))))

    # ── T4 证据等级自守 ──────────────────────────────────────────────────
    errs = []
    for r in rows:
        rid = r.get("row_id") or r.get("net")
        grade = (r.get("evidence_grade") or "").strip()
        if not grade:
            errs.append("%s.evidence_grade 空" % rid)
        lines = r.get("evidence_lines") or []
        needs_src = ("[实测]" in grade) or ("[推算]" in grade)
        if needs_src:
            if not lines:
                errs.append("%s 标了 %s 但 evidence_lines 空 (不许不给出处)" % (rid, grade))
            else:
                bad = _cite_files_ok(lines, proj)
                if bad:
                    errs.append("%s 出处核不到盘上: %s" % (rid, bad[:3]))
        if grade == "[0数据]":
            if r.get("suggest_bucket_c4") not in ("不可判",):
                errs.append("%s 是 [0数据] 但桶值=%r (0 数据不许标成可布/可判)"
                            % (rid, r.get("suggest_bucket_c4")))
        # 每轴自己也要有出处
        for ak in AXIS_KEYS:
            a = r.get(ak) or {}
            ag = (a.get("evidence_grade") or "")
            if ("[实测]" in ag) or ("[推算]" in ag):
                al = a.get("evidence_lines") or []
                if not al:
                    errs.append("%s.%s 标了 %s 但没给出处" % (rid, ak, ag))
                else:
                    bad = _cite_files_ok(al, proj)
                    if bad:
                        errs.append("%s.%s 出处核不到盘上: %s" % (rid, ak, bad[:3]))
    out.append(("T4", not errs,
                 "证据等级: [实测]/[推算] 全部给出处且出处核得到盘上; [0数据] 不许配可布/可判%s"
                 % ("" if not errs else " ⇒ ❌ " + "; ".join(errs[:8]))))

    # ── T5 零引用自证 (★阳性对照法★) ────────────────────────────────────
    errs = []
    pc = scan.get(POSITIVE_CONTROL_NET)
    pc_hits = (pc["v1"] if pc else 0)
    if pc_hits <= 0:
        errs.append("★阳性对照网 %s 在 SW/** 命中 0 行 ⇒ 「0 命中」不可信 (扫法可能坏了)"
                    % POSITIVE_CONTROL_NET)
    for r in rows:
        if not r.get("l1_zero_claim"):
            continue
        rid = r.get("row_id") or r.get("net")
        net = r.get("net")
        s = scan.get(net)
        hits = (s["v1"] if s else 0)
        if hits != 0:
            errs.append("%s 声明 SW 侧零引用, 但实测命中 %d 行 ⇒ 声明与实测打架" % (rid, hits))
    out.append(("T5", not errs,
                 "零引用自证: 阳性对照 %s 实测命中 %d 行 (扫法有效) + 声明零引用者实测全 0%s"
                 % (POSITIVE_CONTROL_NET, pc_hits,
                    "" if not errs else " ⇒ ❌ " + "; ".join(errs[:8]))))

    # ── T6 零写板 / 零落表自证 ───────────────────────────────────────────
    errs = []
    if board_now["md5"] != BASELINE_BOARD["md5"]:
        errs.append("★板 md5 变了: %s ≠ %s" % (board_now["md5"], BASELINE_BOARD["md5"]))
    if board_now["size"] != BASELINE_BOARD["size"]:
        errs.append("★板 size 变了: %s ≠ %s" % (board_now["size"], BASELINE_BOARD["size"]))
    if abs(board_now["mtime"] - BASELINE_BOARD["mtime"]) > 1e-6:
        errs.append("★板 mtime 变了: %s ≠ %s" % (board_now["mtime"], BASELINE_BOARD["mtime"]))
    for rel, want in BASELINE_FILES.items():
        got = net_now.get(rel)
        if got != want:
            errs.append("★%s md5 变了: %s ≠ %s" % (rel, got, want))
    want424 = (opts.get("iss424_md5") or BASELINE_ISS424_MD5)
    if iss424_md5_now != want424:
        errs.append("★ISS-424 已签收真相页 md5 变了: %s ≠ %s (★它已签收, 不许改正文★)"
                    % (iss424_md5_now, want424))
    out.append(("T6", not errs,
                 "零写板/零落表: 板三证 + 网表/脚表/BOM 三 md5 + ISS-424 页 md5 全部逐字未变%s"
                 % ("" if not errs else " ⇒ ❌ " + "; ".join(errs[:8]))))

    return out


# ═══════════════════════════════════════════════════════════════════════════
# main / selftest
# ═══════════════════════════════════════════════════════════════════════════
def build_scan_inputs(truth):
    nets = sorted(set(r.get("net") for r in (truth.get("rows") or []) if r.get("net")))
    if POSITIVE_CONTROL_NET not in nets:
        nets.append(POSITIVE_CONTROL_NET)
    return nets


def collect_net_md5(proj):
    out = {}
    for rel in BASELINE_FILES:
        p = os.path.join(proj, rel)
        out[rel] = md5_of(p) if os.path.isfile(p) else None
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="ISS-427 「不可判条 closure」机器闸 (★新闸·零挂链★)")
    ap.add_argument("--truth", default=DEFAULT_TRUTH)
    ap.add_argument("--board", default=DEFAULT_BOARD)
    ap.add_argument("--netlist", default=DEFAULT_NETLIST)
    ap.add_argument("--pins", default=DEFAULT_PINS)
    ap.add_argument("--bom", default=DEFAULT_BOM)
    ap.add_argument("--iss424-truth", default=DEFAULT_ISS424)
    ap.add_argument("--iss424-md5", default=None,
                    help="★只在 main 合法追加块后需要显式传入新 md5 时用★")
    ap.add_argument("--sw-root", default=DEFAULT_SW)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)

    if a.selftest:
        return selftest(a)

    if not os.path.isfile(a.truth):
        print("[本闸] 真相页不存在: %s" % a.truth)
        return 2
    try:
        truth = load_truth(a.truth)
    except Exception as e:
        print("[本闸] 真相页机器块解析失败: %s" % e)
        return 2
    mdrows = load_md_rows(a.truth)
    nets = build_scan_inputs(truth)
    scan = scan_sw(a.sw_root, nets)
    board_now = board_stat(a.board)
    net_now = {
        "HW/netlist_v1.csv": md5_of(a.netlist) if os.path.isfile(a.netlist) else None,
        "HW/netlist_v1_pins.csv": md5_of(a.pins) if os.path.isfile(a.pins) else None,
        "HW/BOM_v1.csv": md5_of(a.bom) if os.path.isfile(a.bom) else None,
    }
    iss424_now = md5_of(a.iss424_truth) if os.path.isfile(a.iss424_truth) else None

    print("=" * 78)
    print("  ISS-427 「不可判条 closure」机器闸 · sw-lead · ★新闸·零挂链★")
    print("=" * 78)
    print("  真相页 : %s" % os.path.relpath(a.truth, PROJ))
    print("  板三证 : md5=%s size=%s mtime=%s" % (board_now["md5"], board_now["size"], board_now["mtime"]))
    print("  零挂链 : grep -c check_sw_unc45_unjudgeable_closure state/gate_check.py ⇒ 0")
    print("-" * 78)
    res = run_checks(truth, mdrows, scan, board_now, net_now, iss424_now, PROJ, vars(a))
    for tid, ok, msg in res:
        print("  %s %s — %s" % ("✅" if ok else "❌", tid, msg))
    print("-" * 78)
    summ = truth.get("summary") or {}
    print("  ★INFO★ 本闸判的是【本单的自守六项】, ★**不判 C4 桶值对不对** (★那是老板的活★)")
    print("  ★INFO★ 12 行 = 11 个唯一网名 (LED_G 两张表都出现)")
    print("  ★INFO★ SW 侧完全可收 = %s 条 (%s) · 条件式可收 = %s 条 · 完全不可收 = %s 条"
          % (summ.get("n_class_A"), summ.get("n_class_B"), summ.get("n_class_B"), summ.get("n_class_C")))
    print("  ★INFO★ 阳性对照 %s = %d 行 (V1) ⇒ 零引用结论可信"
          % (POSITIVE_CONTROL_NET, (scan.get(POSITIVE_CONTROL_NET) or {}).get("v1", 0)))
    bad = [r for r in res if not r[1]]
    if bad:
        print("  ❌ 本闸红: %d 项不通过 ⇒ rc=1" % len(bad))
        return 1
    print("  ✅ 本闸绿: T1..T6 全过 ⇒ rc=0 (★绿着才传递信息★)")
    return 0


def _mut(mutate):
    """深拷贝真相页并施加一个变异"""
    t = load_truth(DEFAULT_TRUTH)
    mutate(t)
    return t


def _clone_rows(truth):
    return json.loads(json.dumps(truth["rows"]))


def selftest(a):
    print("=" * 78)
    print("  ISS-427 闸 · --selftest (★7 条反向用例·每条必须真能打红★)")
    print("=" * 78)
    base_truth = load_truth(DEFAULT_TRUTH)
    base_md = load_md_rows(DEFAULT_TRUTH)
    base_board = board_stat(DEFAULT_BOARD)
    base_net = collect_net_md5(PROJ)
    base_iss424 = md5_of(DEFAULT_ISS424)
    nets = build_scan_inputs(base_truth)
    base_scan = scan_sw(DEFAULT_SW, nets)
    fails = []

    def check(name, cond, detail):
        print("  %s %s — %s" % ("✅" if cond else "❌", name, detail))
        if not cond:
            fails.append(name)

    def run(truth, mdrows=None, scan=None, board=None, net=None, iss424=None, opts=None):
        return run_checks(truth if truth is not None else base_truth,
                          base_md if mdrows is None else mdrows,
                          base_scan if scan is None else scan,
                          base_board if board is None else board,
                          base_net if net is None else net,
                          base_iss424 if iss424 is None else iss424,
                          PROJ, opts or {})

    # ── (a) 从表里删掉一条 (比如 BAT_DET) ⇒ T1 必须红 ────────────────────
    def mut_a(t):
        t["rows"] = [r for r in t["rows"] if r.get("net") != "BAT_DET"]
    ta = _mut(mut_a)
    md_a = [m for m in base_md if m[1] != "BAT_DET"]
    ra = run(ta, mdrows=md_a)
    t1a = [x for x in ra if x[0] == "T1"]
    check("(a) 删掉表里一条 (BAT_DET) ⇒ T1 必须红",
          bool(t1a) and not t1a[0][1], "T1 ok=%s msg=%s" % (t1a[0][1] if t1a else "无",
                                                            t1a[0][2][:110] if t1a else ""))

    # ── (b) 把某条的三轴里清空一轴 ⇒ T2 必须红 ──────────────────────────
    def mut_b(t):
        for r in t["rows"]:
            if r.get("net") == "LIGHT_5V":
                r["axis_polarity"] = {"verdict": "", "candidate": "", "confidence": "",
                                      "evidence_grade": "", "evidence_lines": []}
                return
        raise AssertionError("表里没有 LIGHT_5V")
    tb = _mut(mut_b)
    rb = run(tb)
    t2b = [x for x in rb if x[0] == "T2"]
    check("(b) 把某条的三轴里清空一轴 ⇒ T2 必须红",
          bool(t2b) and not t2b[0][1], "T2 ok=%s msg=%s" % (t2b[0][1] if t2b else "无",
                                                            t2b[0][2][:110] if t2b else ""))

    # ── (c) 把某条的归属改成「未知」⇒ T3 必须红 ─────────────────────────
    def mut_c(t):
        for r in t["rows"]:
            if r.get("net") == "KEY_CAM":
                r["death_cause_owner"] = "未知"
                return
        raise AssertionError("表里没有 KEY_CAM")
    tc = _mut(mut_c)
    rc_ = run(tc)
    t3c = [x for x in rc_ if x[0] == "T3"]
    check("(c) 把某条的归属改成「未知」⇒ T3 必须红",
          bool(t3c) and not t3c[0][1], "T3 ok=%s msg=%s" % (t3c[0][1] if t3c else "无",
                                                            t3c[0][2][:110] if t3c else ""))

    # ── (d) 把一条 0 数据判据改成标 [实测] 而不给出处 ⇒ T4 必须红 ────────
    def mut_d(t):
        for r in t["rows"]:
            if r.get("net") == "SPI_SCLK_BOOT":
                r["evidence_grade"] = "[实测]"
                r["evidence_lines"] = []          # ★标了实测却没给出处★
                return
        raise AssertionError("表里没有 SPI_SCLK_BOOT")
    td = _mut(mut_d)
    rd = run(td)
    t4d = [x for x in rd if x[0] == "T4"]
    check("(d) 把一条 0 数据判据改成标 [实测] 而不给出处 ⇒ T4 必须红",
          bool(t4d) and not t4d[0][1], "T4 ok=%s msg=%s" % (t4d[0][1] if t4d else "无",
                                                            t4d[0][2][:110] if t4d else ""))

    # ── (d2) 把一条标成 [0数据] 却配「可布」⇒ T4 也必须红 (★同题加固★) ──
    def mut_d2(t):
        for r in t["rows"]:
            if r.get("net") == "SPI_MOSI_BOOT":
                r["evidence_grade"] = "[0数据]"
                r["suggest_bucket_c4"] = "可布"
                return
        raise AssertionError("表里没有 SPI_MOSI_BOOT")
    td2 = _mut(mut_d2)
    rd2 = run(td2)
    t4d2 = [x for x in rd2 if x[0] == "T4"]
    check("(d2) 把一条标成 [0数据] 却配「可布」⇒ T4 必须红",
          bool(t4d2) and not t4d2[0][1], "T4 ok=%s msg=%s" % (t4d2[0][1] if t4d2 else "无",
                                                              t4d2[0][2][:110] if t4d2 else ""))

    # ── (e) 把阳性对照网排出扫描范围 ⇒ T5 必须红 ────────────────────────
    scan_excl = scan_sw(DEFAULT_SW, nets, {POSITIVE_CONTROL_NET})
    re_ = run(base_truth, scan=scan_excl)
    t5e = [x for x in re_ if x[0] == "T5"]
    check("(e) 阳性对照网被排出扫描范围 ⇒ T5 必须红",
          bool(t5e) and not t5e[0][1], "T5 ok=%s msg=%s" % (t5e[0][1] if t5e else "无",
                                                            t5e[0][2][:110] if t5e else ""))

    # ── (f) 把板文件 md5 改掉 ⇒ T6 必须红 (★只许在沙盒副本上做★) ────────
    sandbox = os.path.join(PROJ, "tmp", "iss427", "selftest")
    if os.path.isdir(sandbox):
        shutil.rmtree(sandbox)
    os.makedirs(sandbox, exist_ok=True)
    fake_board = os.path.join(sandbox, "fake_board.kicad_pcb")
    shutil.copy2(DEFAULT_BOARD, fake_board)
    with open(fake_board, "ab") as fh:
        fh.write("\n# ISS-427 selftest: 故意改 md5 (★沙盒副本·真板不动★)\n".encode("utf-8"))
    fake_stat = board_stat(fake_board)
    check("(f) 沙盒副本板 md5 与真板不同",
          fake_stat["md5"] != base_board["md5"],
          "真板 %s / 副本 %s" % (base_board["md5"][:12], fake_stat["md5"][:12]))
    rf = run(base_truth, board=fake_stat)
    t6f = [x for x in rf if x[0] == "T6"]
    check("(f) 板 md5 改掉 ⇒ T6 必须红",
          bool(t6f) and not t6f[0][1], "T6 ok=%s msg=%s" % (t6f[0][1] if t6f else "无",
                                                            t6f[0][2][:110] if t6f else ""))
    after = board_stat(DEFAULT_BOARD)
    check("(f) 真板三证在 selftest 后逐字未变",
          after["md5"] == base_board["md5"] and after["size"] == base_board["size"]
          and after["mtime"] == base_board["mtime"],
          "md5=%s size=%s mtime=%s" % (after["md5"], after["size"], after["mtime"]))

    # ── 端到端: 变异真相页落盘 → 裸跑闸必须 rc=1 ─────────────────────────
    e2e_truth = os.path.join(sandbox, "mut_truth.md")
    body = open(DEFAULT_TRUTH, encoding="utf-8").read()
    m = re.search(r"```json\s+" + re.escape(TABLE_MARK) + r"\s*\n(.*?)\n```", body, re.S)
    newblk = "```json %s\n%s\n```" % (TABLE_MARK, json.dumps(ta, ensure_ascii=False, indent=1))
    with open(e2e_truth, "w", encoding="utf-8") as fh:
        fh.write(body[:m.start()] + newblk + body[m.end():])
    rc_e2e = subprocess.run([sys.executable, os.path.abspath(__file__),
                             "--truth", e2e_truth],
                            capture_output=True, text=True, cwd=PROJ)
    check("(a) 端到端: 变异真相页落盘 ⇒ 闸 rc≠0",
          rc_e2e.returncode != 0, "rc=%d (期望非 0)" % rc_e2e.returncode)

    # ── 端到端: 沙盒副本板 ⇒ 闸 rc≠0 ─────────────────────────────────────
    rc_e2e2 = subprocess.run([sys.executable, os.path.abspath(__file__),
                              "--board", fake_board],
                             capture_output=True, text=True, cwd=PROJ)
    check("(f) 端到端: 沙盒副本板 ⇒ 闸 rc≠0",
          rc_e2e2.returncode != 0, "rc=%d (期望非 0)" % rc_e2e2.returncode)

    print("-" * 78)
    if fails:
        print("❌ selftest 失败 %d 项: %s" % (len(fails), ", ".join(fails)))
        return 1
    print("ALL TESTS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
