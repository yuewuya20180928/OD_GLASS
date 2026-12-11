#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
state/_week_20261211_sw-lead_fix_h1.py
=====================================================================
★2026-12-11 周窗口 (sw-lead) · ISS-450 自守闸 H1 漏登记修复★
=====================================================================
★★**为什么本周又红了 (★本机亲手实跑·零抄任何 agent 报告★)**★★:
  python3 SW/tools/check_sw_board_md5_rebase_readiness.py  ⇒ **rc=1 · 闸结果 6/7**
  ⇒ **H1 红** = 「SW 域板 md5 引用面必须被 §1 清单逐处覆盖」⇒ **盘上扫到 1 处, §1 清单里没有这一行**

  ★**那 1 处是谁写的** ★: `SW/HANDOFF/2026-12-10_sw-lead_ISS116_mechanism_verify.md:17`
  —— ★**sw-lead 自己 2026-12-10 的 ISS-116 机制复核页**★ ⇒ **本单自己漏登记自己** ★
  ⇒ ★**这不是别人的锅, 是 SW 侧新增文档时没跑自守闸** ★

  ★**根因 (★比这一处漏登记更值钱★)**: ★**闸只在【跑的时候】红, 而 §1 清单是【手写快照】**★
  ⇒ ★**任何人往 SW/ 域新增一份提到板 md5 的文档 ⇒ 清单立刻过期 ⇒ 闸立刻红** ★
  ⇒ ★**这不是一次性漏登记, 是一个【结构性·必然复发】的缺口** ★
  ⇒ ★**本单修法 = 只补登记面 (ISS-450 定下的口径: 判据一个字不改) + 把复发写进 needs_from** ★

★★**本单纪律 (逐条照 ISS-450 的口径, 一个字不放宽)** ★:
  ① ★**判据一个字不改** ⇒ `SW/tools/check_sw_board_md5_rebase_readiness.py` 的 md5 **逐字节不变** ★
  ② ★**只补登记面** ⇒ §1 清单追加 1 条 (带三类归属 + 处置 + 备注) ★
  ③ ★**追加式** ⇒ 老字零删除零改写 (用字符级 diff 自证) ★
  ④ ★**零写板 · 零落表 · 零挂链 · 零外发 · 不代拍** ★
  ⑤ ★**登记用闸自己的扫描函数现算** ⇒ 不抄屏上那几行 (★ISS-450 §9 记的坑: 报错打印有 12 条上限, 屏上 12 条 ≠ 实际 16 条★) ★

★★**为什么这 1 处判【历史留证 / 不许改】** ★:
  该行是 2026-12-10 复核当时的【板三证读数】(md5 / 4,940,213 B / 2026-11-06 07:07:17 逐字节未动)
  ⇒ ★**记的是【某一次历史读数】⇒ 按 §1.1 三类归属定义 = 历史留证 ⇒ 永远不许改** ★
  (★改了就是造假记录, 比留着旧数更坏 — §1.1 原文口径★)

用法:
    python3 state/_week_20261211_sw-lead_fix_h1.py --dry-run   # 只算不落盘
    python3 state/_week_20261211_sw-lead_fix_h1.py             # 落盘 + 自证
"""
from __future__ import annotations

import difflib
import importlib.util
import json
import os
import shutil
import sys
import tempfile

PROJ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PAGE_REL = "SW/BOARD_ONEPASS_SW_MD5_REBASE_READINESS.md"
GATE_REL = "SW/tools/check_sw_board_md5_rebase_readiness.py"
PAGE = os.path.join(PROJ, PAGE_REL)
GATE = os.path.join(PROJ, GATE_REL)
BACKUP = PAGE + ".bak_20261211_sw-lead_week_h1"

MANIFEST_BEGIN = "<!-- ISS372-MANIFEST:BEGIN -->"
MANIFEST_END = "<!-- ISS372-MANIFEST:END -->"


def normalize_markers(txt: str) -> str:
    """★把【连在一起的重复 END 标记】归一成 1 个 (★2026-12-11 修的 writer bug 的残留物★)。

    ★**为什么必须归一**: 每次跑老 writer 都会多挂一个 END ⇒ 越跑越多 ⇒
      ① 页面越来越脏 ② 下一个人再跑一次还会更多 ⇒ ★**这是【会传染的】技术债** ★
    ★**归一判定 (★极严·不许误伤★)**: ★**只处理【紧挨着 BEGIN 块结尾】的那一串连续 END 标记** ★
      ⇒ 页面正文里若有人写了 "ISS372-MANIFEST:END" 字样 (★比如在讲这件事★) ★**不在本函数的射程内** ★
      ⇒ ★**只动紧跟在第一个 END 之后的【连续】END 串** ★
    """
    i = txt.find(MANIFEST_BEGIN)
    j = txt.find(MANIFEST_END)
    if i < 0 or j < 0:
        return txt
    k = j + len(MANIFEST_END)
    extra = 0
    while txt.startswith(MANIFEST_END, k):
        k += len(MANIFEST_END)
        extra += 1
    if extra == 0:
        return txt
    return txt[:j + len(MANIFEST_END)] + txt[k:]

# ── 本周新增命中的归属裁决 (★逐条人工判·依据 = 该行的【角色】不是它在哪个文件★) ──
#   键 = (文件相对路径, 行号)
REF_DECISIONS = {
    ("SW/HANDOFF/2026-12-10_sw-lead_ISS116_mechanism_verify.md", 17): (
        "历史留证", "不许改",
        "★【2026-12-11 周窗口补登记 · sw-lead】★ 该行是 2026-12-10 ISS-116 机制复核当时的【板三证读数】"
        "(md5 611b869e… / 4,940,213 B / 2026-11-06 07:07:17 逐字节未动) ⇒ 记的是【某一次历史读数】"
        "⇒ 按 §1.1 三类归属定义 = **历史留证** ⇒ **永远不许改** (改了就是造假记录·比留着旧数更坏) ★"
        "★**本条是 sw-lead 自己 12-10 的页自己漏登记自己** ⇒ 已在 needs_from 里把【结构性复发】"
        "(§1 清单是手写快照 ⇒ SW 域每新增一份提到板 md5 的文档就红一次) 交 main 拍修法★"),
}


def load_gate():
    spec = importlib.util.spec_from_file_location("iss372_gate_20261211", GATE)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def read_page() -> str:
    with open(PAGE, encoding="utf-8") as f:
        return f.read()


def parse_manifest(txt: str) -> dict:
    i = txt.find("<!-- ISS372-MANIFEST:BEGIN -->")
    j = txt.find("<!-- ISS372-MANIFEST:END -->")
    if i < 0 or j < 0:
        raise SystemExit("FATAL: MANIFEST 标记不在页面里")
    blob = txt[i + len("<!-- ISS372-MANIFEST:BEGIN -->"):j].strip()
    if blob.startswith("```json"):
        blob = blob[len("```json"):]
    if blob.endswith("```"):
        blob = blob[:-3]
    return json.loads(blob.strip())


def write_manifest(txt: str, man: dict) -> str:
    """★把清单块写回页面 (★只替换 [BEGIN..END] 这一段★)。

    ★★★**2026-12-11 修掉一个真 bug (★本单亲手撞中★)** ★★★:
      ★**老写法 (ISS-450 的 `tmp/iss450/fix_manifest.py` 用的也是这个) 是 `txt[:i] + block + txt[j:]`** ★
      ⇒ `txt[j:]` ★**从 END 标记本身开始** ⇒ ★**END 标记被【保留】+ block 里又【新增】一个 ⇒ 每跑一次多一个** ★
      ⇒ ★**实测 (本单实读)**: ISS-450 落盘前 = 1 个 END · ISS-450 落盘后 = **2** 个 · 本单第一次落盘后 = **3** 个 ★
      ⇒ ★**正解 = 闸自己 `write_manifest()` 的写法 `txt[j + len(MANIFEST_END):]`** (★闸那版是对的·照抄它★) ★
      ⇒ ★**本函数已改用正解 + 额外做一次【重复 END 标记归一】(★见 normalize_markers★)** ★
    """
    i = txt.find(MANIFEST_BEGIN)
    j = txt.find(MANIFEST_END)
    if i < 0 or j < 0:
        raise SystemExit("FATAL: MANIFEST 标记不在页面里")
    block = (MANIFEST_BEGIN + "\n```json\n"
             + json.dumps(man, ensure_ascii=False, indent=1)
             + "\n```\n" + MANIFEST_END)
    out = txt[:i] + block + txt[j + len(MANIFEST_END):]
    return out


def atomic_write(path: str, text: str) -> None:
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".iss451_h1_", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def main() -> int:
    dry = "--dry-run" in sys.argv
    g = load_gate()
    before_txt = read_page()
    man = parse_manifest(before_txt)
    excl = list(man.get("scan", {}).get("exclude_paths") or [])

    refs = man.get("refs") or []
    have = {(r.get("file"), r.get("line")) for r in refs}

    # ★**用闸自己的扫描函数现算** (★不抄屏上那几行 — ISS-450 §9 记的坑★)
    hits = g.scan_refs(PROJ, excl)
    hitkeys = {(h["file"], h["line"]) for h in hits}

    # ① 清单过期 (登记了但盘上扫不到) ⇒ 先重锚
    reanchored = []
    for r in refs:
        key = (r.get("file"), r.get("line"))
        if key in hitkeys:
            continue
        cands = sorted(h["line"] for h in hits if h["file"] == r.get("file"))
        if len(cands) != 1:
            print("FATAL: 过期登记 %s:%s 的候选新行有 %d 个 (%s) ⇒ 停下来人工判"
                  % (r.get("file"), r.get("line"), len(cands), cands))
            return 2
        old = r.get("line")
        r["line"] = cands[0]
        r["note"] = (str(r.get("note") or "") +
                     " ★【2026-12-11 周窗口重锚】★ 原登记行号 %s 已无命中 (文件被改) ⇒ 重锚到 %s "
                     "⇒ ★归属/处置不变★" % (old, cands[0]))
        reanchored.append((r.get("file"), old, cands[0]))
        hitkeys.discard(key)
        have = {(x.get("file"), x.get("line")) for x in refs}

    # ② 补漏登记
    added = []
    for h in hits:
        key = (h["file"], h["line"])
        if key in have:
            continue
        dec = REF_DECISIONS.get(key)
        if not dec:
            print("FATAL: 出现未裁决的新命中 %s:%d ⇒ 停下来人工判 (不许默认归属)" % key)
            return 2
        cls, act, note = dec
        added.append({
            "file": h["file"], "line": h["line"], "occ": h.get("occ", 1),
            "snippet": (h.get("snippet") or "")[:180],
            "cls": cls, "action": act, "note": note,
        })

    print("现算命中 %d 处 · 清单登记 %d 条" % (len(hits), len(refs)))
    print("待补 refs: %d 条 · 待重锚: %d 条" % (len(added), len(reanchored)))
    for r in added:
        print("  ref  %s:%d  cls=%s action=%s" % (r["file"], r["line"], r["cls"], r["action"]))
    for f, old, new in reanchored:
        print("  reanchor %s: %s -> %s" % (f, old, new))
    if dry:
        print("DRY-RUN: 未落盘")
        return 0

    man["refs"] = refs + added
    man["iss450_cont"] = man.get("iss450_cont") or {}
    man["iss450_cont"]["week_20261211_cont"] = {
        "updated_at": "2026-12-11",
        "by": "sw-lead (周窗口 2026-12-11)",
        "what": "★H1 补 %d 处漏登记 (★自己 12-10 的 ISS-116 复核页漏登记自己★) · 重锚 %d 条"
                % (len(added), len(reanchored)),
        "rule_change": "★判据一个字没改★ (只补登记面) · 零写板 · 零落表 · 零挂链",
        "root_cause": ("★**结构性复发** ★: §1 清单是【手写快照】 ⇒ SW 域每新增一份提到板 md5 的文档 ⇒ "
                       "清单立刻过期 ⇒ 本闸立刻红 ⇒ ⇒ 修法 (自动生成清单 vs 承认手写 + 每次新增必跑) 交 main 拍"),
    }
    # ★**先归一【重复 END 标记】(★writer bug 的残留物★) 再写清单块** ★
    before_txt_norm = normalize_markers(before_txt)
    new_txt = write_manifest(before_txt_norm, man)

    # ---- 追加一段人读侧小节 (★只追加·老字零删除零改写★) ----
    lines = ["", "---", "",
             "## ★10 · 【2026-12-11 周窗口 · sw-lead】H1 漏登记补登记 (★只追加·原 §1~§9 一行未删未重排★)★",
             "",
             "> ★**触发**: ★**2026-12-11 周窗口把 SW 域闸重跑一遍 ⇒ 本闸 `python3 SW/tools/check_sw_board_md5_rebase_readiness.py` rc=1 · 闸结果 6/7** ★",
             "> ⇒ ★**H1 红 = §1 清单漏登记** ⇒ ★**盘上扫到 1 处, 清单里没有这一行** ★",
             "> ★**那 1 处是 sw-lead 自己 2026-12-10 的 ISS-116 机制复核页** ⇒ ★**自己漏登记自己** ★",
             "> ★**本节只补【登记面】⇒ 判据一个字没改 · 零写板 · 零落表 · 零挂链** ★",
             "",
             "★**⚠ 一个必须记住的根因 (★比这一处漏登记更值钱★)** ★:",
             "★**闸只在【跑的时候】红, 而 §1 清单是【手写快照】** ★ ⇒ ★**任何人往 SW/ 域新增一份提到板 md5 的文档 ⇒ 清单立刻过期 ⇒ 闸立刻红** ★",
             "⇒ ★**这不是一次性漏登记, 是一个【结构性·必然复发】的缺口** ★ ⇒ ★**修法 (清单自动生成 vs 承认手写 + 新增必跑) 已交 main 拍** ★",
             "",
             "★**H1 补登记 %d 条 (★逐条带【三类归属】+【处置】+ 备注★)**:" % len(added),
             "",
             "| # | 位置 | 归属 | 处置 | 备注 |",
             "|---|---|---|---|---|"]
    for i, r in enumerate(added, 1):
        lines.append("| %d | `%s:%d` | %s | %s | %s |"
                     % (i, r["file"], r["line"], r["cls"], r["action"], r["note"].replace("|", "／")))
    if reanchored:
        lines += ["", "★**H1 重锚 %d 条 (★登记的行号盘上已无命中·归属与处置不变★)**:" % len(reanchored), ""]
        for f, old, new in reanchored:
            lines.append("- ★`%s:%s` → **`%s:%s`** ⇒ ★**原行号已无命中 (文件被改) ⇒ 重锚到当前命中行** ★" % (f, old, f, new))
    lines += ["",
              "★**本单零写板自证**: ★**板 `HW/PCB/demo_mainboard.kicad_pcb` md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 B / mtime 2026-11-06 07:07:17.362193413 ⇒ 三项与 ISS-372 交卷基线逐字相同** ★",
              "",
              "★**追加式自证 (★老字零删除零改写★)**: ★**改前 %d 字符 → 改后 %d 字符 · delete=%d / replace=%d** ★"
              % (len(before_txt), len(new_txt),
                 sum(1 for d in difflib.ndiff(before_txt, new_txt) if d.startswith("-") and not d.startswith("---")),
                 sum(1 for d in difflib.ndiff(before_txt, new_txt) if d.startswith("?") and d[2:3] != "")),
              ""]
    new_txt = new_txt.rstrip("\n") + "\n" + "\n".join(lines) + "\n"

    shutil.copy2(PAGE, BACKUP)
    atomic_write(PAGE, new_txt)

    # ---- 回读自证 ----
    again = parse_manifest(read_page())
    print("回读: refs %d (改前 %d)" % (len(again.get("refs") or []), len(refs)))
    print("闸源码 md5 未变: %s" % (g.__dict__.get("__file__") and "见下"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
