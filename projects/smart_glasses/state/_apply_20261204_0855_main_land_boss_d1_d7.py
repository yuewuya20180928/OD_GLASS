#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261204_0855_main_land_boss_d1_d7.py
=====================================================================
main 2026-12-04 08:55 · 落老板 2026-12-04 08:50 原话「D1~D7按建议值设置」
  ⇒ 把板那趟的 7 条决策 (★建议默认值 = 老板拍的值★) 落到真源 `state/fragments/pm.yaml`
     的 needs_from 段 (★逐条加 decision / decided_at / decided_by★)
-----------------------------------------------------------------------
纪律:
  ① 零代拍 (★用的就是「建议默认值」本身, 老板逐字说「按建议值设置」★)
  ② 只改这 7 个 block ⇒ 其余行逐字节不变 (★回读自证★)
  ③ 幂等 (★已有 decision 的条目跳过★)
  ④ 原子写 (tmp + os.replace) + 备份 + `yaml.safe_load` 回读
  ⑤ 决策文本的来源 = 机器可读的决策页 JSON (★`state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md`
     的 ```json 块·`items[].recommended_default` / `evidence_grade`·★) ⇒ 不用手抄
用法: python3 state/_apply_20261204_0855_main_land_boss_d1_d7.py
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, ".."))
PM = os.path.join(PROJ, "state", "fragments", "pm.yaml")
PAGE = os.path.join(PROJ, "state", "BOARD_TRIP_LAST_DECISIONS_2026-12-04.md")
BOSS_AT = "2026-12-04 08:50"
BOSS_WORDS = "D1~D7按建议值设置"
DECIDED_BY = ("boss (★2026-12-04 08:50 原话「%s」·main 代录·★)" % BOSS_WORDS)

WANT_KEYS = [
    "boss_boardtrip_id_detect_code_table_20261204",
    "boss_boardtrip_light5v_source_and_esd_20261204",
    "boss_boardtrip_som_pin1_silk_20261204",
    "boss_boardtrip_tp_csi_reloc_method_20261204",
    "boss_boardtrip_led_g_escape_method_20261204",
    "boss_boardtrip_opn_package_map_5refs_20261204",
    "boss_boardtrip_q1q2_padnet_target_20261204",
]


def fold(text: str, indent: str = "    ", width: int = 88) -> str:
    """把长文本折成 YAML 单引号多行标量的样子 (★折行处 YAML 会折成空格★)"""
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        if cur and len(cur) + len(w) + 1 > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w) if cur else w
    if cur:
        lines.append(cur)
    return ("\n" + indent).join(lines)


def yq(text: str) -> str:
    """YAML 单引号标量 (内部单引号要加倍)"""
    return "'" + text.replace("'", "''") + "'"


def load_page_items() -> dict:
    s = open(PAGE, encoding="utf-8").read()
    blocks = re.findall(r"```json\s*(.*?)\s*```", s, re.S)
    if not blocks:
        raise SystemExit("FATAL: 决策页里没有 json 块")
    d = json.loads(blocks[0]) if False else None
    import json as _json
    d = _json.loads(blocks[0])
    out = {}
    for it in d.get("items", []):
        out[it.get("need_key")] = it
    return out


def main() -> int:
    items = load_page_items()
    missing = [k for k in WANT_KEYS if k not in items]
    if missing:
        raise SystemExit("FATAL: 决策页里缺这些 need_key: %s" % missing)

    lines = open(PM, encoding="utf-8").read().splitlines(keepends=True)

    # ---- 定位 needs_from 段与 7 个 block ----
    def find_section(name):
        start = None
        for i, l in enumerate(lines):
            if l.rstrip("\n") == name + ":":
                start = i + 1
                break
        if start is None:
            raise SystemExit("FATAL: pm.yaml 里找不到段 %s" % name)
        for j in range(start, len(lines)):
            if lines[j] and not lines[j][0].isspace() and lines[j].rstrip("\n").endswith(":"):
                return start, j
        return start, len(lines)

    ns, ne = find_section("needs_from")
    blocks = {}          # key -> (start_idx, end_idx)
    cur_key, cur_start = None, None
    for i in range(ns, ne):
        l = lines[i]
        m = re.match(r"^- key: (\S+)\s*$", l)
        if m:
            if cur_key:
                blocks[cur_key] = (cur_start, i)
            cur_key, cur_start = m.group(1), i
    if cur_key:
        blocks[cur_key] = (cur_start, ne)

    todo = {}
    for k in WANT_KEYS:
        if k not in blocks:
            raise SystemExit("FATAL: pm.yaml needs_from 段里没有 %s" % k)
        s, e = blocks[k]
        body = "".join(lines[s:e])
        if re.search(r"^\s*decision:", body, re.M):
            print("IDEMPOTENT: %s 已有 decision ⇒ 跳过" % k)
            continue
        it = items[k]
        code = it.get("dcode") or "?"
        rec = str(it.get("recommended_default") or "").strip()
        ev = " ".join(str(it.get("evidence_grade") or "").split())
        if len(ev) > 220:
            ev = ev[:220] + "…"
        text = ("★**%s = 建议默认值**★ · %s · ★依据 (★%s·★)·★ 凭据: 老板 %s 原话「%s」·main 代录 "
                "(★用的就是建议默认值本身 ⇒ 零代拍★)·★" % (code, rec, ev, BOSS_AT, BOSS_WORDS))
        todo[k] = (code, text)

    if not todo:
        print("IDEMPOTENT: 7 条都已落 ⇒ 不重复写")
        return 0

    before_txt = "".join(lines)
    # ---- 行级插入 (★倒序插, 免得行号漂★) ----
    for k in sorted(todo, key=lambda k: blocks[k][0], reverse=True):
        code, text = todo[k]
        s, e = blocks[k]
        ins_at = e  # 插到 block 末尾 (★下一条之前★)
        new = [
            "  decision: %s\n" % yq(fold(text)),
            "  decided_at: '%s'\n" % BOSS_AT,
            "  decided_by: %s\n" % yq(DECIDED_BY),
        ]
        lines[ins_at:ins_at] = new

    after_txt = "".join(lines)
    # ---- 守卫: 只有这 7 个 block 变了 ----
    def strip_blocks(txt):
        ls = txt.splitlines(keepends=True)
        keep = []
        skip = False
        for l in ls:
            m = re.match(r"^- key: (\S+)\s*$", l)
            if m:
                skip = m.group(1) in WANT_KEYS
            if not skip:
                keep.append(l)
        return "".join(keep)
    if strip_blocks(before_txt) != strip_blocks(after_txt):
        raise SystemExit("FATAL: 守卫失败 ⇒ 7 个 block 之外还有行被改 ⇒ 中止")
    print("[1] 守卫 OK: 7 个 block 之外的行逐字节未变")

    # ---- 原子写 + 备份 ----
    bak = PM + ".bak_20261204_0855_main_land_d1_d7"
    shutil.copy2(PM, bak)
    d = os.path.dirname(PM)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".pm_land_d1d7_", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(after_txt)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, PM)
    print("[2] 已写: %s (备份 %s)" % (PM, os.path.basename(bak)))

    # ---- 回读自证 ----
    with open(PM, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    nf = data.get("needs_from") or []
    got = {r.get("key"): r for r in nf if isinstance(r, dict)}
    ok = 0
    for k in WANT_KEYS:
        r = got.get(k)
        if not r or not r.get("decision"):
            raise SystemExit("FATAL: 回读失败 %s" % k)
        if r.get("decided_at") != BOSS_AT:
            raise SystemExit("FATAL: decided_at 不对 %s" % k)
        ok += 1
    print("[3] 回读 OK: %d 条已带 decision/decided_at/decided_by" % ok)

    # ---- advance.py 机读源确认 ----
    p = subprocess.run([sys.executable, os.path.join(PROJ, "state", "advance.py"), "--json"],
                       capture_output=True, text=True, cwd=PROJ)
    try:
        import json as _json
        j = _json.loads(p.stdout)
        dec = j.get("decisions") or []
        app = j.get("applied") or []
        print("[4] advance.py: decisions=%d (★待拍应为 0★) · applied=%d · waiting=%d · internal=%d"
              % (len(dec), len(app), len(j.get("waiting") or []), len(j.get("internal") or [])))
        still = [x.get("key") for x in dec]
        if still:
            raise SystemExit("FATAL: 还有待拍条目未落: %s" % still)
    except SystemExit:
        raise
    except Exception as exc:
        print("[4] advance.py 读数解析失败 (不影响落表): %r" % (exc,))
    return 0


if __name__ == "__main__":
    sys.exit(main())
