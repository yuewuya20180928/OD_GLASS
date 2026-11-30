#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
    "★_apply_20261130_1615_main_sync_truthpage_anchors.py★
================================================================================
★main (ARS45 项目总工) · webchat 会话 · 2026-11-30 16:15
★【同步 `SW/BOARD_ONEPASS_SW_SILENT_SKIP_GUARD.md` 登记册的 v1 段 (★md5 + 五个行号★)★】

★★【为什么必须同步 (★main 本机实跑·零抄任何 agent 报告★)★★】★★
★★ ★**`SW/tools/check_sw_silent_skip_guard.py` 的 T1 判据逐字**: ★**「真相页登记的 v1 源码行锚 ≠
★★ ★**本闸冻结的那一份 ⇒ 判红 (★两边必须同时改★)」+「`check_sw_ref_reachability.py` 的真源 md5 = …
★★ ★**≠ 真相页登记册登记的 … ⇒ 登记册与真源对不上 ⇒ 判红」** ★ ★
★★ ★**⇒ 只改闸不改真相页 ⇒ T1 必红 ⇒ ★**这两处必须【同一批】改 (★闸的冻结表 + 真相页的登记册★)** ★ ★
★★ ★**★★本脚本只改真相页登记册的 `v1` 段 (★md5 + 五个行号★): ★**
★★ ★**   · `md5`: `1c4e74aafd772e84c7908f7e199d7208` → `8a49de6ad0ca81c6198b531705e73091` (★现读★)** ★
★★ ★**   · `anchors`: 259→398 / 436→575 / 440→579 / 463→602 / 516→655 (★行号全部由脚本现读源闸算出·
★★ ★**     不手抄★) · 131 不漂 ⇒ 不动** ★ ★
★★ ★**★★`sync` 段与 `v2` 段 main 实测【未漂】⇒ 一字不动 (★15:45 那版的错就是把 v1 的行号误套过去★)** ★ ★
★★ ★**★★零写板 / 零落表 / 零改判据方向 (★只同步登记册副本·闸与源闸一个字节不动★)** ★ ★
"""
import ast
import hashlib
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
PAGE = os.path.join(PROJ, "SW/BOARD_ONEPASS_SW_SILENT_SKIP_GUARD.md")
SRC_GATE = os.path.join(PROJ, "SW/tools/check_sw_ref_reachability.py")
OLD_MD5 = "1c4e74aafd772e84c7908f7e199d7208"


def md5_of(p):
    with open(p, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def main() -> int:
    new_md5 = md5_of(SRC_GATE)
    if new_md5 == OLD_MD5:
        print("★源闸 md5 仍是旧值 ⇒ 无需同步 (幂等)")
        return 0
    src_lines = open(SRC_GATE, encoding="utf-8").read().splitlines()

    def find(frag):
        hits = [i + 1 for i, l in enumerate(src_lines) if l.strip() == frag.strip()]
        return hits

    txt = open(PAGE, encoding="utf-8").read()
    i = txt.find('"v1": {')
    if i < 0:
        print("★真相页找不到 v1 段 ⇒ 中止", file=sys.stderr)
        return 2
    # v1 段的边界 = 到下一个顶层 "v2": { 为止
    j = txt.find('"v2": {', i)
    seg = txt[i:j]

    # 逐条解析 anchors (★用 ast·不用正则·★)
    anchors = None
    try:
        tree = ast.parse("__x = %s" % seg[seg.find('{'):])
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for tgt in node.targets:
                    if isinstance(tgt, ast.Name) and tgt.id == "__x":
                        _v = ast.literal_eval(node.value)
                        # ★**解出的是 (v1 段 dict,) ⇒ 取 tuple 的第一项** ★
                        if isinstance(_v, tuple) and len(_v) == 1 and isinstance(_v[0], dict):
                            anchors = _v[0].get("anchors")
                        elif isinstance(_v, dict):
                            anchors = _v.get("anchors")
    except Exception as exc:
        print("★解析 anchors 失败 ⇒ 中止: %s" % exc, file=sys.stderr)
        return 2
    if anchors is None:
        print("★解析 anchors 失败 ⇒ 中止", file=sys.stderr)
        return 2

    new_seg = seg
    changed = 0
    for ln, frag in anchors:
        hits = find(frag)
        if len(hits) != 1:
            print("★片段匹配 %d 次 ⇒ 中止: %r" % (len(hits), frag[:50]), file=sys.stderr)
            return 3
        real = hits[0]
        if real == ln:
            continue
        # 在 v1 段里替换 [旧行号, 片段] 这一对
        pat = r"\[\s*%d,\s*((?:\"(?:[^\"\\]|\\.)*\")|(?:'(?:[^'\\]|\\.)*'))\s*\]" % ln
        m = re.search(pat, new_seg) if False else None
        import re as _re
        m = _re.search(pat, new_seg)
        if not m:
            print("★v1 段里找不到 [%d, ...] ⇒ 中止" % ln, file=sys.stderr)
            return 4
        new_seg = new_seg[:m.start()] + "[%d, %s]" % (real, m.group(1)) + new_seg[m.end():]
        changed += 1
        print("   行锚 %d → %d  (片段 %s)" % (ln, real, frag[:56]))

    # md5
    if ('"md5": "%s"' % OLD_MD5) in new_seg:
        new_seg = new_seg.replace('"md5": "%s"' % OLD_MD5, '"md5": "%s"' % new_md5)
    else:
        print("★v1 段里找不到旧 md5 ⇒ 中止", file=sys.stderr)
        return 5

    if new_seg == seg:
        print("★v1 段无变化 ⇒ 跳过")
        return 0

    STAMP = time.strftime("%Y%m%d_%H%M")
    bak = PAGE + ".bak_%s_main_sync_anchors" % STAMP
    shutil.copy2(PAGE, bak)
    out = txt[:i] + new_seg + txt[j:]
    tmp = PAGE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(out)
    os.replace(tmp, PAGE)
    back = open(PAGE, encoding="utf-8").read()
    if not back.startswith(txt[:i]):
        shutil.copy2(bak, PAGE)
        print("★回读对拍失败 ⇒ 已回滚", file=sys.stderr)
        return 6
    if OLD_MD5 in back:
        shutil.copy2(bak, PAGE)
        print("★旧 md5 还在 ⇒ 已回滚", file=sys.stderr)
        return 7
    print("✅ 已同步真相页登记册 v1 段 (行锚 %d 条 + md5) · bak=%s" % (changed, os.path.basename(bak)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
