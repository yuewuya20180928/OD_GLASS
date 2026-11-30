#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
    "★_apply_20261130_1625_main_sync_registry_sha.py★
================================================================================
★main (ARS45 项目总工) · webchat 会话 · 2026-11-30 16:25
★【同步 silent_skip_guard 的【登记册摘要锚】三处 (★闸内嵌冻结快照 + 真相页自报 + 真相页实算★)★】

★★【为什么必须同步 (★main 本机实跑·零抄任何 agent 报告★)★★】★★
★★ ★**上一脚本 (16:15) 改了真相页登记册的 v1 段 (md5 + 五个行号) ⇒ 登记册 JSON 变了 ⇒**
★★ ★**⇒ 它的摘要 sha256 也变了 ⇒ ★**但三处锚都还指着改前的值 ⇒ ★**T1 判红** ★
★★ ★**   T1 逐字 (改后实跑)**: ★**「真相页登记册摘要 = 9f590e48… ≠ 本闸冻结快照 c1fced76… ⇒ 页面单方面漂了 ⇒ 判红」**
★★ ★**   +「真相页机器块自报的 registry_sha256 = c1fced76… ≠ 实算 9f590e48… ⇒ 页面自相矛盾 ⇒ 判红」** ★ ★
★★ ★**★★⇒ 三处必须同批改 (★链式锚·改一处就断一处★)★★**: ★
★★ ★**   ① `SW/tools/check_sw_silent_skip_guard.py` 的 `FROZEN_REGISTRY_SHA256` ⇒ 新摘要** ★
★★ ★**   ② 真相页机器块里的 `registry_sha256` 字段 ⇒ 新摘要** ★
★★ ★**   ③ 真相页机器块里的登记册本体 ⇒ 已是新值 (16:15 改过)** ★ ★
★★ ★**★★新摘要由脚本【现算】(★`registry_digest` = 登记册 JSON 的 sha256·逐字段稳定序列化★)⇒ 不手抄** ★ ★
★★ ★**★★零写板 / 零落表 / 零改判据方向 (★只同步摘要锚副本★)** ★ ★
"""
import ast
import hashlib
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
PAGE = os.path.join(PROJ, "SW/BOARD_ONEPASS_SW_SILENT_SKIP_GUARD.md")
GATE = os.path.join(PROJ, "SW/tools/check_sw_silent_skip_guard.py")
OLD_SHA = "c1fced76d725e98132ccac9ea012b7c7f86647eb6ea9906274f78683aa48bc87"


def registry_digest(reg):
    blob = json.dumps(reg, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def main() -> int:
    txt = open(PAGE, encoding="utf-8").read()
    import re
    # ★**真相页机器块在【闸的 HTML 标记】里 (★不是 ```json 代码块★) ⇒ 按标记取** ★
    blocks = []
    for m in re.finditer(r"```json\s*(.*?)\s*```", txt, re.S):
        body = m.group(1)
        if "registry_sha256" in body:
            blocks.append((m.start(), m.end(), body))
    if not blocks:
        # 回退: 取闸的 BEGIN/END 标记块内的 json
        bm = re.search(r"<!--\s*ISS416-SILENTSKIP:BEGIN\s*-->(.*?)<!--\s*ISS416-SILENTSKIP:END\s*-->",
                       txt, re.S)
        if bm:
            jm = re.search(r"```json\s*(.*?)\s*```", bm.group(1), re.S)
            if jm:
                blocks.append((bm.start(1) + jm.start(1), bm.start(1) + jm.end(1), jm.group(1)))
    if not blocks:
        print("★真相页找不到带 registry_sha256 的 json 块 ⇒ 中止", file=sys.stderr)
        return 2
    print("★真相页带 registry_sha256 的 json 块: %d 个" % len(blocks))

    # 取闸算的那个块 (★闸读的是【第一个】含 registry_sha256 的块? ★现读闸源码的取块逻辑★)
    src = open(GATE, encoding="utf-8").read()
    # 闸的 load_page_block: 找 BLOCK_BEGIN/BLOCK_END
    bb = re.search(r'BLOCK_BEGIN\s*=\s*(.+)', src)
    be = re.search(r'BLOCK_END\s*=\s*(.+)', src)
    print("   闸的块标记:", bb.group(1).strip() if bb else "?", "|", be.group(1).strip() if be else "?")

    # ★**真相页机器块是 json ⇒ 直接 json.loads (★不是 python 赋值语句·用 ast.walk 找不到★)** ★
    body = blocks[0][2]
    try:
        blk = json.loads(body)
    except Exception as exc:
        print("★真相页 json 块解析失败 ⇒ 中止: %s" % exc, file=sys.stderr)
        return 3
    if not (isinstance(blk, dict) and "registry_sha256" in blk):
        print("★真相页块里找不到 registry_sha256 ⇒ 中止", file=sys.stderr)
        return 4

    # ★**真相页机器块结构 = `{"registry": {"gates": {...}}, "registry_sha256": ...}` ⇒ 摘要算的是
    #   `registry` 那一层 (★闸的 `registry_digest(blk["registry"])`★) ⇒ 先看闸怎么传的** ★
    reg = blk.get("registry")
    if not isinstance(reg, dict) or "gates" not in reg:
        print("★真相页块里 registry/gates 结构不符 ⇒ 中止", file=sys.stderr)
        return 4
    new_sha = registry_digest(reg)
    old_self = blk.get("registry_sha256")
    print("   登记册实算摘要 = %s" % new_sha)
    print("   真相页自报摘要 = %s" % old_self)
    if old_self == new_sha:
        print("★真相页自报已是实算值 ⇒ 无需同步")
    else:
        # 改真相页机器块里的 registry_sha256
        s, e, b = blocks[0]
        newb = b.replace('"registry_sha256": "%s"' % old_self, '"registry_sha256": "%s"' % new_sha)
        if newb == b:
            print("★真相页里找不到 registry_sha256 字段 (格式不同) ⇒ 中止", file=sys.stderr)
            return 5
        newtxt = txt[:s] + newb + txt[e:]
        STAMP = time.strftime("%Y%m%d_%H%M")
        bak = PAGE + ".bak_%s_main_sync_sha" % STAMP
        shutil.copy2(PAGE, bak)
        tmp = PAGE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(newtxt)
        os.replace(tmp, PAGE)
        back = open(PAGE, encoding="utf-8").read()
        if not back.startswith(txt[:s]):
            shutil.copy2(bak, PAGE)
            print("★回读对拍失败 ⇒ 已回滚", file=sys.stderr)
            return 6
        print("✅ 真相页机器块 registry_sha256 已同步 ⇒ %s" % new_sha)

    # 闸内嵌冻结快照
    gt = open(GATE, encoding="utf-8").read()
    if 'FROZEN_REGISTRY_SHA256 = "%s"' % OLD_SHA in gt:
        gt2 = gt.replace('FROZEN_REGISTRY_SHA256 = "%s"' % OLD_SHA,
                         'FROZEN_REGISTRY_SHA256 = "%s"' % new_sha)
        STAMP = time.strftime("%Y%m%d_%H%M")
        bak = GATE + ".bak_%s_main_sync_sha" % STAMP
        shutil.copy2(GATE, bak)
        tmp = GATE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(gt2)
        os.replace(tmp, GATE)
        print("✅ 闸内嵌 FROZEN_REGISTRY_SHA256 已同步 ⇒ %s" % new_sha)
    elif 'FROZEN_REGISTRY_SHA256 = "%s"' % new_sha in gt:
        print("★闸内嵌已是新值 ⇒ 跳过")
    else:
        print("★闸内嵌找不到旧/新冻结快照 ⇒ 中止", file=sys.stderr)
        return 7
    return 0


if __name__ == "__main__":
    sys.exit(main())
