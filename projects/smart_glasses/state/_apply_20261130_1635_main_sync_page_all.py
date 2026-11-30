#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
    "★_apply_20261130_1635_main_sync_page_all.py★
================================================================================
★main (ARS45 项目总工) · webchat 会话 · 2026-11-30 16:35
★【一次性同步 silent_skip_guard 真相页的三处锚 (★v1 md5 + v1 五个行号 + registry_sha256★)★】

★★【★★ 为什么用【结构化改 JSON 后重写】而不是【正则替换文本】★★】★★
★★ ★**前两版脚本都用正则替换 ⇒ ★**第一次把「真相页机器块在 ```json 围栏里」这个结构弄坏了**
★★ ★**   (★围栏被吞 ⇒ 闸的 `load_page_block` 读不到 ⇒ T1 fail-closed 判红★) ⇒ ★**回滚两次才定位到** ★ ★
★★ ★**★★本版做法 (★结构化·不碰围栏★)★★**: ★
★★ ★**   ① 用 `re.search(r"```json\\s*(\\{.*?\\})\\s*```")` 精确取围栏内的 JSON (★不跨边界★) ★**
★★ ★**   ② `json.loads` ⇒ 改 `registry.gates.v1.md5` / `registry.gates.v1.anchors` 的行号 ★**
★★ ★**   ③ `json.dumps(indent=1, ensure_ascii=False)` 重写回【围栏内那一段】⇒ 围栏原样不动 ★**
★★ ★**   ④ 重算 `registry_sha256` = `sha256(json.dumps(registry, sort_keys=True, separators=(",",":")))` ★
★★ ★**   (★与闸的 `registry_digest` 同一口径·★逐字对拍★) ★**
★★ ★**   ⑤ 写回后立刻【回读自证】: 围栏还在 + JSON 可解析 + 闸能读出 block + 三处摘要一致** ★ ★

★★【★要改的三处 (★全部现算·不手抄★)★】★★
★★ ★**① `registry.gates.v1.md5`**: `1c4e74aafd772e84c7908f7e199d7208` → `8a49de6ad0ca81c6198b531705e73091` (★源闸现读★) ★
★★ ★**② `registry.gates.v1.anchors` 五个行号**: 259→398 / 436→575 / 440→579 / 463→602 / 516→655 (★按源闸现算★) · 131 不漂不动 ★
★★ ★**③ `registry_sha256`**: 随 ①② 的改动重算 ★ ★
★★ ★**★`sync` 段与 `v2` 段 main 实测【未漂】⇒ 一字不动 (★15:45 那版的错就是把 v1 的行号误套过去★)** ★ ★
"""
import hashlib
import json
import os
import re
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


def registry_digest(reg):
    blob = json.dumps(reg, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def main() -> int:
    txt = open(PAGE, encoding="utf-8").read()
    m = re.search(r"```json\s*(\{.*?\})\s*```", txt, re.S)
    if not m:
        print("★真相页机器块的 ```json 围栏找不到 ⇒ 中止", file=sys.stderr)
        return 2
    jstart, jend = m.start(1), m.end(1)
    try:
        blk = json.loads(m.group(1))
    except Exception as exc:
        print("★真相页机器块 JSON 解析失败 ⇒ 中止: %s" % exc, file=sys.stderr)
        return 3

    reg = blk.get("registry")
    if not isinstance(reg, dict) or "gates" not in reg:
        print("★真相页机器块里没有 registry.gates ⇒ 中止", file=sys.stderr)
        return 4
    v1 = reg["gates"].get("v1")
    if not isinstance(v1, dict):
        print("★registry.gates.v1 不在 ⇒ 中止", file=sys.stderr)
        return 5

    new_src_md5 = md5_of(SRC_GATE)
    src_lines = open(SRC_GATE, encoding="utf-8").read().splitlines()

    def find(frag):
        return [i + 1 for i, l in enumerate(src_lines) if l.strip() == frag.strip()]

    # ① md5
    if v1.get("md5") != new_src_md5:
        v1["md5"] = new_src_md5
        print("   v1.md5 ⇒ %s" % new_src_md5)
    # ② anchors 行号 (★只改 v1·★)
    for a in v1.get("anchors") or []:
        ln, frag = a[0], a[1]
        hits = find(frag)
        if len(hits) != 1:
            print("★v1 片段匹配 %d 次 ⇒ 中止: %r" % (len(hits), frag[:60]), file=sys.stderr)
            return 6
        real = hits[0]
        if real != ln:
            a[0] = real
            print("   v1 行锚 %d → %d  (片段 %s)" % (ln, real, frag[:50]))

    # ③ registry_sha256
    new_sha = registry_digest(reg)
    old_sha = blk.get("registry_sha256")
    if old_sha != new_sha:
        blk["registry_sha256"] = new_sha
        print("   registry_sha256 ⇒ %s" % new_sha)

    new_body = json.dumps(blk, ensure_ascii=False, indent=1)
    if new_body == m.group(1):
        print("★机器块无变化 ⇒ 跳过")
        return 0

    STAMP = time.strftime("%Y%m%d_%H%M")
    bak = PAGE + ".bak_%s_main_sync_page_all" % STAMP
    shutil.copy2(PAGE, bak)
    newtxt = txt[:jstart] + new_body + txt[jend:]
    tmp = PAGE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(newtxt)
    os.replace(tmp, PAGE)

    # ④ 回读自证
    back = open(PAGE, encoding="utf-8").read()
    if not back.startswith(txt[:jstart]):
        shutil.copy2(bak, PAGE)
        print("★回读对拍失败 ⇒ 已回滚", file=sys.stderr)
        return 7
    m2 = re.search(r"```json\s*(\{.*?\})\s*```", back, re.S)
    if not m2:
        shutil.copy2(bak, PAGE)
        print("★回读后围栏没了 ⇒ 已回滚", file=sys.stderr)
        return 8
    try:
        blk2 = json.loads(m2.group(1))
    except Exception as exc:
        shutil.copy2(bak, PAGE)
        print("★回读后 JSON 坏了 ⇒ 已回滚: %s" % exc, file=sys.stderr)
        return 9
    if blk2.get("registry_sha256") != registry_digest(blk2.get("registry") or {}):
        shutil.copy2(bak, PAGE)
        print("★回读后摘要不自洽 ⇒ 已回滚", file=sys.stderr)
        return 10
    if blk2["registry"]["gates"]["v1"]["md5"] != new_src_md5:
        shutil.copy2(bak, PAGE)
        print("★回读后 v1.md5 不对 ⇒ 已回滚", file=sys.stderr)
        return 11
    print("✅ 真相页机器块三处锚已同步 · 回读自证全过 · bak=%s" % os.path.basename(bak))
    return 0


if __name__ == "__main__":
    sys.exit(main())
