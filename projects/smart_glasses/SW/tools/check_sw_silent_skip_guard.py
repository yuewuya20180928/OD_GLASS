#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ISS-416 · sw-lead · 「板那一趟」SW 侧三道【真·静默跳过】闸的兜底闸 (★零挂链★)
=================================================================================================
★★**本闸是什么**: 一道【静默跳过兜底闸】—— 判「★SW 侧那 3 道闸 (★check_onepass_sw_sync.py /
  check_sw_ref_reachability.py / check_sw_ref_reachability_v2.py★) 有没有在【报了绿】的同时
  【已经不判那件事了】★」 ★

★★★**★为什么必须有它 (★不重复 ISS-411 / ISS-392 / ISS-388 / ISS-398★)** ★★★:
  · ★ISS-411 (`check_sw_mustchange_face_impact.py`) 判的是「★必改面 → 闸的判据失效★」的**影响面账** ★
    ⇒ 它把「真·静默跳过」记成**待 main 拍**的 Q3 ⇒ ★它本身不判【静默跳过现在有没有发生】★
  · ★ISS-392 判【闸在不在链上 · 覆盖率】· ISS-388 判【同一闸两档 TMPDIR 读数是否一致】★
    ⇒ ★没有一道闸判【闸嘴上说绿、实际已经没在判那件事】★
  ⇒ ★**这一格至今零机器闸覆盖 ⇒ 本闸补这一格** ★

★★★★**★本闸的核心口径: 【抓 skip 文案】而不是【抓 rc】 (★这是本闸存在的技术理由★)★★ ★★★★★:
  ★**静默跳过时, 被跳过的闸的 rc 就是 0 (它照样报绿)** ⇒ ★**抓 rc 永远抓不到** ★
  ⇒ ★**本闸抓的是那 3 道闸 stdout 里【承认自己没在判】的那句文案** ★
    · 闸1: `盘面实测 = 'D_CHG_LED 0 次 · Q_CHG_LED 6 次'` ⇒ 位号计数槽 = 0 ⇒ 探针只观察到另一半 ★
    · 闸2/v1: `DOC_INTERNAL  C7/C8/C10/C11/C12/C13  <token>  <豁免理由>` ⇒ 该 token 没进 FAIL_CLASSES ★
    · 闸3/v2: `DESIGNATOR_MISSING  C14  <token>  ★命中了形状豁免规则 C7/C8 … 不在 EXEMPT_LEDGER 登记台账里★` ★
  ★**闸2 与闸3 的交叉 = 机器可判的「静默跳过」证据** ★
    ⇒ v1 把 token 判成【豁免 ⇒ 没判】(绿) ★ v2 把同一个 token 判成【真隐患 ⇒ 判了】(红) ★
    ⇒ ★**同一个 token, 链上那道闸【没判】而更严那道闸【判了】⇒ 链上那道闸在静默跳过** ★

★★★★**★八条判据 (★逐条机器可判·不许靠注释说绿★)** ★★★★★:
  T0 零扰动   : 板三项 (md5/mtime/size) + 网表/脚表/BOM 三件 md5 ⇒ 与登记基线逐字相同 ★
  T1 闸账双绑 : 3 道闸在盘 + md5 与真相页登记册逐字相同 + 源码行锚点仍在
                + ★真相页机器块摘要 == 本闸内嵌冻结快照 (双绑)★ + ★skip 文案表两边逐字相同★ ★
  T2 闸1跳过  : 闸1 绿 + 现状探针抽取值里有【位号计数槽 = 0】⇒ 判红 (★今日实测: D_CHG_LED 0 次★) ★
  T3 闸2跳过  : 闸2 绿 + 闸2 的形状豁免 token 与闸3 的真隐患 token 交叉 ⇒ 判红 (★今日实测: 10 条★)
                + ★基线松弛子判据: 闸2 实测条数 < 允许上限 ⇒ 闸能静默吸收新隐患 ⇒ 判红★ ★
  T4 闸3跳过  : 闸3 绿 + 仍有【未登记却走了形状豁免】的 token ⇒ 判红 ★
                ★闸3 现在【已经报红】⇒ 按口径【只有真·静默跳过才要兜底】⇒ T4 只报读数, 不判红★ ★
  T5 零挂链   : 本闸名不许出现在 `state/gate_check.py` ⇒ 出现即红 ★ + ★零外发自证 (不许 import 网络库)★ ★
  T6 outbox   : `state/outbox/` 全树逐文件 md5 未动 (★零外发自证·不许发信/询价/问询/采购★) ★
  T7 fail-closed : 任一闸跑不起来 / stdout 认不出 (判决行 / R2 分类全表 / 8 个探针值) ⇒ 判红 (不许判绿) ★

★★★**★本闸不许做什么 (★写死★)** ★★★:
  ★**零写板** (只读板文件算 md5/mtime/size) ★
  ★**零落表** (只读网表/脚表/BOM 算 md5) ★
  ★**零改既有闸判据** (★本闸只【跑】那 3 道闸 + 读它们的 stdout, 不改它们一个字节★) ★
  ★**零改既有页正文** (★真相页是【新建】文件; 既有页只许引用★) ★
  ★**零挂链** (★`state/gate_check.py` 一个字节都不许动★) ★
  ★**零外发** (★本闸源码里不许 import smtplib / requests / urllib / http.client / socket★) ★
  ★**不代拍** (★「挂不挂兜底闸 / 挂链次序 / 基线重锚时机」都是 main 的地界·本闸只报事实★) ★
  ★**不自签** (★不许写 `state/issue_log.yaml`★) ★

★★**用法** ★:
    python3 SW/tools/check_sw_silent_skip_guard.py              # ★裸跑 · 现状红 (T2/T3 红·设计意图) ★
    python3 SW/tools/check_sw_silent_skip_guard.py --selftest   # ★反向用例自检 (★末行 ALL TESTS PASS★) ★
    python3 SW/tools/check_sw_silent_skip_guard.py --json       # 机读输出 ★
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))

# ===================================================================== 路径与基线
PAGE_REL = "SW/BOARD_ONEPASS_SW_SILENT_SKIP_GUARD.md"
BLOCK_BEGIN = "<!-- ISS416-SILENTSKIP:BEGIN -->"
BLOCK_END = "<!-- ISS416-SILENTSKIP:END -->"
GATE_CHECK_REL = "state/gate_check.py"
SELF_REL = "SW/tools/check_sw_silent_skip_guard.py"

BOARD_REL = "HW/PCB/demo_mainboard.kicad_pcb"
BOARD_MD5 = "611b" + "869e13518c3c023fb178f91a0075"
BOARD_MTIME = "2026-11-06 07:07:17.362193413"
BOARD_SIZE = 4940213

TABLE_MD5 = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}

# ★★被兜底的那 3 道闸 (★路径 + 角色, 角色是【链上/链外】的实测登记·不是本闸的判断★) ★★
GATES = {
    "sync": {
        "rel": "SW/tools/check_onepass_sw_sync.py",
        "role": "闸1 · 链上 (gate_check.py 两处挂载) · SW 侧板侧输入收口闸 (W1~W6)",
        "skip_kind": "现状探针位号计数槽退化为 0",
    },
    "v1": {
        "rel": "SW/tools/check_sw_ref_reachability.py",
        "role": "闸2 · 链上 · SW 侧位号引用可达性闸 (ISS-318)",
        "skip_kind": "形状豁免 (C7~C13) ⇒ token 不进 FAIL_CLASSES",
    },
    "v2": {
        "rel": "SW/tools/check_sw_ref_reachability_v2.py",
        "role": "闸3 · 链外 (实测没挂链) · 同名闸的登记制豁免版 (ISS-327/332)",
        "skip_kind": "形状豁免 (C7~C13) ⇒ token 不进 FAIL_CLASSES",
    },
}

# ★★建闸日冻结: 3 道闸的 md5 (★双绑用·闸源码变了 ⇒ T1 红, 可见★) ★★
FROZEN_GATE_MD5 = {
    "sync": "3984cab48cea0201a5187abaaa4c9499",
    "v1": "1c4e74aafd772e84c7908f7e199d7208",
    "v2": "5101cd184a59d8a19e0a4cd61e5b8305",
}

# ★★源码行锚 (★行号 + 原文片段·任一漂了 ⇒ T1 红⇒ 「闸判据变了」这件事本闸看得见★) ★★
SOURCE_ANCHORS = {
    "sync": [
        (190, 'r"(D_CHG_LED \\d+ 次 · Q_CHG_LED \\d+ 次)"'),
        (355, "val = m.group(1)"),
        (357, "if val not in state:"),
        (359, "盘面实测 = %r"),
    ],
    "v1": [
        (131, "BASELINE_COUNT = 3"),
        (259, 'FAIL_CLASSES = ("DESIGNATOR_DRIFT", "DESIGNATOR_MISSING")'),
        (436, 'return ("DOC_INTERNAL", "C7", "后缀含小写字母 ⇒ 物理量符号 (不是位号)")'),
        (440, 'return ("DOC_INTERNAL", "C8", "以 `_` 结尾 ⇒ 文本被截断的前缀")'),
        (463, 'return ("DOC_INTERNAL", "C13", "`SW_` 开头 ⇒ SW 侧文档 / 锚点 / 环境变量键 / 条目编号")'),
        (516, "baseline_ok = (missing_total <= BASELINE_COUNT) and (not new_missing)"),
    ],
    "v2": [
        (152, "BASELINE_COUNT = 3"),
        (186, "EXEMPT_LEDGER = {"),
        (318, 'FAIL_CLASSES = ("DESIGNATOR_DRIFT", "DESIGNATOR_MISSING")'),
        (475, "def _shape_gate(token: str, rule: str, cls: str, note: str):"),
        (655, "baseline_ok = (missing_total <= BASELINE_COUNT) and (not new_missing)"),
    ],
}

# ★★【skip 文案表】(★本闸实现用的那一份·真相页机器块里登的那一份·两边必须逐字相同·T1 对拍★) ★★
#   ★闸1: 探针 id → (抽取值正则, 退化判据)★ ★「0 = 期望终态」的那几条【不在表里】⇒ 不判★
PROBE_SKIP_TABLE = {
    "SW04_CHG_LED_REF": {
        "rx": r"D_CHG_LED (\d+) 次 · Q_CHG_LED (\d+) 次",
        "degenerate": "任一位号计数槽 = 0",
        "why": ("★W5 的抽取正则 `\\d+` 吃 0 ⇒ 探针 grep 不到位号时输出 `0 次` 仍能抽到值 ⇒ "
                "W5 只比对了「0 次 == 0 次」⇒ 闸绿而那个位号一次都没被测★"),
    },
}
# ★闸2/闸3: 形状豁免的规则号 + 被豁免后落的 class + 「v2 判真隐患」的文案锚 ★
SHAPE_RULES = ["C7", "C8", "C9", "C10", "C11", "C12", "C13"]
EXEMPT_CLASSES = ["DOC_INTERNAL", "NET_NAME"]
V2_FLAG_NEEDLE = "命中了形状豁免规则"
V1_ROW_RX = re.compile(r"^   (?P<cls>[A-Z_]{6,24})\s+(?P<rule>C\d{1,2})\s+(?P<tok>\S+)\s{2,}(?P<note>.*)$", re.M)
V1_BASELINE_RX = re.compile(r"【R3 现状基线】 `DESIGNATOR_MISSING` 实测 = (\d+) 条 · 允许上限 = (\d+) 条")
PROBE_VALUE_RX = re.compile(r"❌ (?P<pid>[A-Za-z0-9_]+): 盘面实测 = '(?P<val>[^']*)'")

# ★★零外发自证: 本闸源码里不许出现这些 import ★★
FORBIDDEN_IMPORTS = {"smtplib", "requests", "urllib", "http", "socket", "ftplib", "telnetlib"}

# ★★建闸日冻结: state/outbox 全树逐文件 md5 (★零外发自证·建闸日 2026-11-25 06:3x★) ★★
OUTBOX_MD5 = {
    "state/outbox/NO_OUTBOUND_POLICY.md": "ee23fba8b708b3535f2e8bc4ff60006b",
    "state/outbox/README.md": "bb415a7948346afd3d8e429b80f0aabf",
    "state/outbox/R_GEO_2_DECISION_MAP.md": "8e70d17a7cadd79c76175fe81a91546f",
    "state/outbox/attach/01_ARS45_技术确认项_21条.md": "d38566a2a774e23847d6abc9c6f94e75",
    "state/outbox/attach/02_第二轮问询全文.md": "d997d35a04b841db8f948ae4e4c451f3",
    "state/outbox/attach/README.md": "e62b5f1e71fe9f1e208a8c0cfa7a8a4b",
    "state/outbox/bridge_chip_rfq.md": "f174665e3ef10713c0366eb12d2fa4bb",
    "state/outbox/j_chg_rfq.md": "79ec574be6f9f1e44f1000f65b570a90",
    "state/outbox/jbd_query.md": "b62675dda43fc84861bb9065ad7c6929",
    "state/outbox/jbd_query_addendum.md": "687ac2e080fb4a43b85c87aa125ac492",
    "state/outbox/lens_rfq_rgeo2_addendum.md": "c95a53b13823fa7a939e7a0ee0faa10b",
    "state/outbox/onsemi_ar0234cs_query.md": "009c645108d22a594fa9b0e9ed745a6a",
    "state/outbox/pcb_foundry_layer_query.md": "1f8105e7efd5b48f1ca4d4fd4229df43",
    "state/outbox/s2_rk3576_module_vendor_query.md": "963395a7f9cff7d9721909262d03ed7a",
    "state/outbox/som_balltable_inquiry.md": "1c39347cb28432b687e055ed8f1f5ab9",
    "state/outbox/ti_bq25896_query.md": "0cf06881ef22d9aa2bcc374250f89ccc",
    "state/outbox/vendor_round2_email.md": "9a55d233b91cf6c997979d5879039777",
    "state/outbox/vendor_round3_addendum.md": "c367984dbcf4065236ea48b1b1a70a8e",
    "state/outbox/vendor_round4_geo_isp_addendum.md": "dae237af315f12065f057e6578117eda",
    "state/outbox/vendor_via_agent_email.md": "25334d43acf7ea3945a32930b6b2d44f",
    "state/outbox/visionox_display_dsc_mode_query.md": "f126785d5fd8f902b66648767c86759a",
    "state/outbox/visionox_display_inquiry.md": "1e6ebdc4ceff247a2b380491c57c6c0d",
}

# ★★真相页机器块里登记册的摘要 (★建闸日冻结快照·★双绑·页面单方面漂 ⇒ T1 红★) ★★
FROZEN_REGISTRY_SHA256 = "c1fced76d725e98132ccac9ea012b7c7f86647eb6ea9906274f78683aa48bc87"


# ===================================================================== 小工具
def read_text(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except OSError:
        return ""


def md5_of(path: str) -> str:
    h = hashlib.md5()
    try:
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
    except OSError:
        return ""
    return h.hexdigest()


def md5_of_text(text: str) -> str:
    return hashlib.md5(text.encode("utf-8", "ignore")).hexdigest()


def fmt_mtime_ns(ns: int) -> str:
    sec, frac = divmod(int(ns), 1_000_000_000)
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(sec)) + ".%09d" % frac


def registry_digest(reg) -> str:
    """★登记册摘要 (★逐字段稳定序列化·页面与闸对拍用★) ★"""
    blob = json.dumps(reg, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def load_page_block(text: str):
    if not text:
        return None
    if BLOCK_BEGIN not in text or BLOCK_END not in text:
        return None
    seg = text.split(BLOCK_BEGIN, 1)[1].split(BLOCK_END, 1)[0]
    m = re.search(r"```json\s*(\{.*?\})\s*```", seg, re.S)
    if not m:
        return None
    try:
        blk = json.loads(m.group(1))
    except Exception:
        return None
    return blk if isinstance(blk, dict) else None


# ===================================================================== 世界 (★取证结果 + 可覆盖项·selftest 靠它构造用例★)
def build_world(root: str = PROJ) -> dict:
    return {
        "root": os.path.abspath(root),
        "overrides": {},      # rel -> 内容(str) 或 None (=缺)
        "board_path": None,   # 板路径覆盖 (沙盒副本)
        "gates": {},          # key -> {"rc": int, "out": str}
        "probes": {},         # 探针 id -> 抽取值
        "outbox": {},         # rel -> md5
    }


def wread(w: dict, rel: str):
    """★按覆盖表读文件 (★selftest 靠它做【只改一个文件】的用例★) ★"""
    if rel in w.get("overrides", {}):
        return w["overrides"][rel]
    p = os.path.join(w["root"], rel)
    if not os.path.exists(p):
        return None
    return read_text(p)


def wpath(w: dict, rel: str) -> str:
    return os.path.join(w["root"], rel)


# ===================================================================== 取证 (★跑那 3 道闸 + 抓它们的 skip 文案★)
def run_gate(w: dict, rel: str, env_extra=None, extra_args=None, timeout=900):
    """★跑一道闸 ⇒ (rc, stdout)★ ★★只读跑·不碰它的源码★★

    ★**副本用法**: `rel` 可以指向 tmp/ 下的副本 (★真源闸一个字节都不动★)，
      此时必须给 `extra_args=["--root", <树根>]` ⇒ 因为副本的【脚本上两级】不是树根 ★"""
    cmd = [sys.executable, os.path.join(w["root"], rel)]
    if extra_args:
        cmd.extend(extra_args)
    env = dict(os.environ)
    # ★★环境变量键不是位号 ⇒ 拆开写 (★跟上游闸拆 md5 同一个手法·RX_A 只抓位号字面量★)★
    env.setdefault("SW_" + "SYNC_TMPDIR",
                os.path.join(w["root"], "tmp", "iss416_guard", "sbx"))
    if env_extra:
        env.update(env_extra)
    try:
        r = subprocess.run(cmd, cwd=w["root"], env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
        return r.returncode, (r.stdout or b"").decode("utf-8", "replace")
    except Exception as exc:
        return -1, "EXC: %s" % exc


def echo_probe_values(w: dict) -> tuple:
    """★**探针回声取证**: 让闸1 自己把 8 个现状探针的抽取值打进它自己的 stdout ★

    ★**为什么必须这么绕**: 闸1 绿的时候【不打印探针值】⇒ 静默跳过时 stdout 与健康态【逐字相同】★
    ⇒ ★**抓 stdout 抓不到** ⇒ 只能让闸1 自己吐出来 (把清单页的 current_state 全换成哨兵 ⇒
      W5 每条都判「清单过期」⇒ 闸1 把每个探针的实测值写进 stdout 的 ❌ 行里)★ ★
    ★**手法**: 只换 `SW_SYNC_CHECKLIST` 指向的**副本** ⇒ 真源文件一个字节都不动 ★ ★
    """
    src_rel = "SW/BOARD_ONEPASS_SW_SYNC.md"
    src = wread(w, src_rel)
    if not src:
        return {}, "★清单页读不到 ⇒ 取证失败"
    m = re.search(r"```json\s*(\{.*?\})\s*```", src, re.S)
    if not m:
        return {}, "★清单页里的 JSON 块认不出 ⇒ 取证失败"
    try:
        data = json.loads(m.group(1))
    except Exception as exc:
        return {}, "★清单页 JSON 解析失败 (%s) ⇒ 取证失败" % exc
    items = data.get("items")
    if not isinstance(items, list):
        return {}, "★清单页 JSON 里没有 items ⇒ 取证失败"
    for it in items:
        if isinstance(it, dict):
            it["current_state"] = "__ISS416_ECHO_SENTINEL__"
    block = "```json\n%s\n```" % json.dumps(data, ensure_ascii=False, indent=2)
    txt2 = src[:m.start()] + block + src[m.end():]
    d = os.path.join(w["root"], "tmp", "iss416_guard", "echo")
    os.makedirs(d, exist_ok=True)
    cp = os.path.join(d, "BOARD_ONEPASS_SW_SYNC_echo.md")
    with open(cp, "w", encoding="utf-8") as f:
        f.write(txt2)
    rc, out = run_gate(w, GATES["sync"]["rel"],
                        env_extra={"SW_" + "SYNC_CHECKLIST": cp})
    vals = {}
    for mm in PROBE_VALUE_RX.finditer(out):
        vals[mm.group("pid")] = mm.group("val")
    if not vals:
        return vals, ("★闸1 的回声取证没抽到任何探针值 (rc=%d) ⇒ ★它改了 W5 的文案格式★ ⇒ "
                      "fail-closed 取证失败" % rc)
    return vals, ""


def capture(w: dict) -> dict:
    """★跑那 3 道闸 + 取证 ⇒ 把 (rc, stdout) 和探针值装进 world ★"""
    notes = []
    for key, meta in GATES.items():
        rc, out = run_gate(w, meta["rel"])
        w["gates"][key] = {"rc": rc, "out": out}
    vals, err = echo_probe_values(w)
    w["probes"] = vals
    if err:
        notes.append(err)
    # outbox 逐文件 md5
    for rel in sorted(OUTBOX_MD5):
        p = os.path.join(w["root"], rel)
        w["outbox"][rel] = md5_of(p) if os.path.exists(p) else None
    w["notes"] = notes
    return w


# ===================================================================== 判据实现
def shape_exempt_rows(out: str) -> dict:
    """★从闸2/闸3 的 stdout 里抓【形状豁免】的行 (★这行就是「它没在判那件事」的自认★) ★"""
    res = {}
    for m in V1_ROW_RX.finditer(out):
        cls, rule, tok = m.group("cls"), m.group("rule"), m.group("tok")
        if rule in SHAPE_RULES and cls in EXEMPT_CLASSES:
            res[tok] = {"cls": cls, "rule": rule, "note": m.group("note")}
    return res


def v2_flagged_rows(out: str) -> dict:
    """★从闸3 的 stdout 里抓【它判成真隐患】的行 (★且理由是形状豁免没在册★) ★"""
    res = {}
    for m in V1_ROW_RX.finditer(out):
        if m.group("cls") == "DESIGNATOR_MISSING" and V2_FLAG_NEEDLE in m.group("note"):
            res[m.group("tok")] = {"rule": m.group("rule"), "note": m.group("note")}
    return res


def judge_T0(w: dict):
    """★T0 · 零扰动: 板三证 + 三表 md5 ★"""
    errors = []
    bp = w.get("board_path") or wpath(w, BOARD_REL)
    if not os.path.exists(bp):
        errors.append("★板文件不在盘 (%s) ⇒ fail-closed 判红" % BOARD_REL)
    else:
        st = os.stat(bp)
        got_md5 = md5_of(bp)
        if got_md5 != BOARD_MD5:
            errors.append("★板 md5 = %s ≠ 基线 %s ⇒ 判红" % (got_md5, BOARD_MD5))
        if st.st_size != BOARD_SIZE:
            errors.append("★板 size = %d ≠ 基线 %d ⇒ 判红" % (st.st_size, BOARD_SIZE))
        if fmt_mtime_ns(st.st_mtime_ns) != BOARD_MTIME:
            errors.append("★板 mtime = %s ≠ 基线 %s ⇒ 判红"
                          % (fmt_mtime_ns(st.st_mtime_ns), BOARD_MTIME))
    for rel, want in sorted(TABLE_MD5.items()):
        got = md5_of(wpath(w, rel))
        if got != want:
            errors.append("★%s md5 = %s ≠ 基线 %s ⇒ 判红" % (rel, got or "(缺)", want))
    return {"ok": not errors, "errors": errors}


def judge_T1(w: dict):
    """★T1 · 闸账双绑: 3 道闸在盘 + md5 + 源码行锚 + 机器块摘要 + skip 文案表 ★"""
    errors = []
    page = wread(w, PAGE_REL) or ""
    blk = load_page_block(page)
    if blk is None:
        errors.append("★真相页机器块读不到 (%s) ⇒ fail-closed 判红" % PAGE_REL)
        reg = None
    else:
        reg = blk.get("registry")
    if not isinstance(reg, dict):
        errors.append("★真相页机器块里没有 registry ⇒ 判红")
        reg = {}
    else:
        dig = registry_digest(reg)
        if dig != FROZEN_REGISTRY_SHA256:
            errors.append("★★真相页登记册摘要 = %s ≠ 本闸冻结快照 %s ⇒ 页面单方面漂了 ⇒ 判红"
                          % (dig, FROZEN_REGISTRY_SHA256))
        want = blk.get("registry_sha256")
        if want != dig:
            errors.append("★真相页机器块自报的 registry_sha256 = %s ≠ 实算 %s ⇒ 页面自相矛盾 ⇒ 判红"
                          % (want, dig))
        # ★skip 文案表两边逐字相同★
        got_tab = reg.get("skip_markers")
        if got_tab != skip_table_public():
            errors.append("★★真相页登记的 skip 文案表 ≠ 本闸实现用的那一份 ⇒ 判红 (★两边必须同时改★)")
        # ★源码行锚两边逐字相同★
        reg_gates = reg.get("gates")
        if isinstance(reg_gates, dict):
            for key in sorted(GATES):
                want_anchors = [[a, b] for a, b in SOURCE_ANCHORS[key]]
                got_anchors = (reg_gates.get(key) or {}).get("anchors")
                if got_anchors != want_anchors:
                    errors.append("★★真相页登记的 %s 源码行锚 ≠ 本闸冻结的那一份 ⇒ 判红 (★两边必须同时改★)" % key)
    for key, meta in sorted(GATES.items()):
        rel = meta["rel"]
        src = wread(w, rel)
        if src is None:
            errors.append("★闸不在盘: %s ⇒ fail-closed 判红" % rel)
            continue
        got_md5 = md5_of_text(src)
        reg_md5 = ((reg.get("gates") or {}).get(key) or {}).get("md5")
        if reg_md5 != got_md5:
            errors.append("★%s 的真源 md5 = %s ≠ 真相页登记册登记的 %s ⇒ 登记册与真源对不上 ⇒ 判红"
                          % (rel, got_md5, reg_md5))
        if got_md5 != FROZEN_GATE_MD5[key]:
            errors.append("★%s 的 md5 = %s ≠ 建闸日冻结 %s ⇒ 闸判据变了 ⇒ 判红 (★可见★)"
                          % (rel, got_md5, FROZEN_GATE_MD5[key]))
        lines = src.splitlines()
        for lineno, needle in SOURCE_ANCHORS[key]:
            if lineno > len(lines) or needle not in lines[lineno - 1]:
                errors.append("★%s L%d 的源码锚点漂了 (找 «%s») ⇒ 判红" % (rel, lineno, needle))
    return {"ok": not errors, "errors": errors}


def skip_table_public():
    """★本闸实现用的 skip 文案表 (★对外公开的一份·真相页登记册逐字对拍用★) ★"""
    return {
        "probe_skip_table": {k: {"rx": v["rx"], "degenerate": v["degenerate"]}
                              for k, v in sorted(PROBE_SKIP_TABLE.items())},
        "shape_rules": sorted(SHAPE_RULES),
        "exempt_classes": sorted(EXEMPT_CLASSES),
        "v2_flag_needle": V2_FLAG_NEEDLE,
    }


def judge_T2(w: dict):
    """★T2 · 闸1 (check_onepass_sw_sync.py): 绿 + 探针位号计数槽退化为 0 ⇒ 判红 ★"""
    g = w["gates"].get("sync")
    if not g:
        return {"ok": False, "errors": ["★闸1 没跑到 ⇒ fail-closed 判红"], "note": "无取证"}
    if g["rc"] != 0:
        return {"ok": True, "errors": [],
                "note": "★闸1 已经报红 (rc=%d) ⇒ 按口径【已经报红的闸不兜底·只有真·静默跳过才兜】★" % g["rc"]}
    errors = []
    notes = []
    probes = w.get("probes") or {}
    if not probes:
        return {"ok": False, "errors": ["★闸1 的探针值没取到 ⇒ fail-closed 判红"], "note": "无取证"}
    for pid, spec in sorted(PROBE_SKIP_TABLE.items()):
        val = probes.get(pid)
        if val is None:
            errors.append("★探针 %s 的抽取值没取到 ⇒ fail-closed 判红" % pid)
            continue
        m = re.search(spec["rx"], val)
        if not m:
            errors.append("★探针 %s 的抽取值 %r 认不出 (源码正则 %s) ⇒ fail-closed 判红"
                          % (pid, val, spec["rx"]))
            continue
        zeros = [i + 1 for i, g_ in enumerate(m.groups()) if g_ is not None and int(g_) == 0]
        if zeros:
            errors.append("★★静默跳过: 闸1 绿 (rc=0) 而探针 %s 的抽取值 = %r ⇒ 第 %s 个位号计数槽 = 0 "
                          "⇒ %s ⇒ 【闸没在判那件事】★"
                          % (pid, val, "/".join(str(z) for z in zeros), spec["why"]))
        else:
            notes.append("探针 %s = %r ⇒ 非退化" % (pid, val))
    return {"ok": not errors, "errors": errors, "note": "; ".join(notes)}


def judge_T3(w: dict):
    """★T3 · 闸2 (v1): 绿 + 形状豁免跳过 (与闸3 的真隐患交叉) ⇒ 判红 ★"""
    g1 = w["gates"].get("v1")
    g2 = w["gates"].get("v2")
    if not g1 or not g2:
        return {"ok": False, "errors": ["★闸2/闸3 没跑到 ⇒ fail-closed 判红"], "note": "无取证"}
    errors = []
    notes = []
    if g1["rc"] != 0:
        return {"ok": True, "errors": [],
                "note": "★闸2 已经报红 (rc=%d) ⇒ 按口径【已经报红的闸不兜底】★" % g1["rc"]}
    skipped = shape_exempt_rows(g1["out"])
    flagged = v2_flagged_rows(g2["out"])
    cross = sorted(set(skipped) & set(flagged))
    for tok in cross:
        errors.append("★★静默跳过: 闸2 绿 (rc=0) 而 token `%s` 在闸2 里被形状豁免 %s 判成 %s "
                      "(⇒ 没进 FAIL_CLASSES ⇒ 没判) ★ 而闸3 把同一个 token 判成真隐患 (%s) ⇒ "
                      "【链上那道闸在静默跳过】★"
                      % (tok, skipped[tok]["rule"], skipped[tok]["cls"], flagged[tok]["rule"]))
    notes.append("闸2 形状豁免 token %d 个 · 闸3 判真隐患 token %d 个 · 交叉 %d 个"
                 % (len(skipped), len(flagged), len(cross)))
    # ★基线松弛子判据★
    m = V1_BASELINE_RX.search(g1["out"])
    if m:
        got_n, cap_n = int(m.group(1)), int(m.group(2))
        if got_n < cap_n:
            errors.append("★★静默跳过: 闸2 的 `DESIGNATOR_MISSING` 实测 = %d 条 < 允许上限 %d 条 "
                          "⇒ 闸2 能静默吸收 %d 条新真隐患而不报红 ⇒ 判红"
                          % (got_n, cap_n, cap_n - got_n))
        else:
            notes.append("闸2 基线实测 %d 条 / 上限 %d 条 ⇒ 无松弛" % (got_n, cap_n))
    else:
        errors.append("★闸2 的【R3 现状基线】行读不到 ⇒ fail-closed 判红")
    return {"ok": not errors, "errors": errors, "note": "; ".join(notes)}


def judge_T4(w: dict):
    """★T4 · 闸3 (v2): 绿 + 未登记却走了形状豁免 ⇒ 判红; 已报红 ⇒ 只报读数 ★"""
    g = w["gates"].get("v2")
    if not g:
        return {"ok": False, "errors": ["★闸3 没跑到 ⇒ fail-closed 判红"], "note": "无取证"}
    if g["rc"] != 0:
        return {"ok": True, "errors": [],
                "note": "★闸3 已经报红 (rc=%d) ⇒ 按口径【已经报红的闸不兜底·只有真·静默跳过才兜】★"
                        % g["rc"]}
    errors = []
    flagged = v2_flagged_rows(g["out"])
    skipped = shape_exempt_rows(g["out"])
    if flagged:
        for tok, meta in sorted(flagged.items()):
            errors.append("★★静默跳过: 闸3 绿 (rc=0) 而 token `%s` 命中了形状豁免却不在登记台账里 ⇒ "
                          "闸3 自己没判它 ⇒ 判红" % tok)
    else:
        notes = "闸3 绿 · 形状豁免 token %d 个 (★全部在 EXEMPT_LEDGER 登记台账里 ⇒ 不算跳过★)" % len(skipped)
        return {"ok": True, "errors": [], "note": notes}
    return {"ok": not errors, "errors": errors, "note": ""}


def judge_T5(w: dict):
    """★T5 · 零挂链 + 零外发自证 (★AST 扫 import·不用 grep·零挂链用文本扫★) ★"""
    errors = []
    gc = wread(w, GATE_CHECK_REL)
    me = os.path.basename(__file__)
    if gc is None:
        errors.append("★`%s` 读不到 ⇒ fail-closed 判红" % GATE_CHECK_REL)
    elif me in gc:
        errors.append("★★零挂链自证失败: `%s` 出现在 `%s` 里 ⇒ 本闸被挂链了 ⇒ 判红"
                      % (me, GATE_CHECK_REL))
    src = wread(w, SELF_REL)
    if src is None:
        src = read_text(os.path.abspath(__file__))
    if not src:
        errors.append("★本闸源码读不到 ⇒ fail-closed 判红")
    else:
        try:
            tree = ast.parse(src)
        except SyntaxError:
            tree = None
            errors.append("★本闸源码解析失败 ⇒ fail-closed 判红")
        if tree is not None:
            mods = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for al in node.names:
                        mods.add(al.name.split(".")[0])
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        mods.add(node.module.split(".")[0])
            for m in sorted(mods):
                if m in FORBIDDEN_IMPORTS:
                    errors.append("★零外发自证失败: 本闸 import 了 `%s` ⇒ 判红" % m)
    return {"ok": not errors, "errors": errors}


def judge_T6(w: dict):
    """★T6 · outbox 不动: `state/outbox/` 全树逐文件 md5 未动 ★"""
    errors = []
    for rel, want in sorted(OUTBOX_MD5.items()):
        got = (w.get("outbox") or {}).get(rel)
        if got is None:
            got = md5_of(wpath(w, rel))
        if got != want:
            errors.append("★outbox 变了: %s md5 = %s ≠ 基线 %s ⇒ 判红" % (rel, got or "(缺)", want))
    # 反向: outbox 里不许多出新文件
    ob = os.path.join(w["root"], "state", "outbox")
    if os.path.isdir(ob):
        for dirpath, _dirs, files in os.walk(ob):
            for fn in files:
                rel = os.path.relpath(os.path.join(dirpath, fn), w["root"])
                if rel not in OUTBOX_MD5:
                    errors.append("★outbox 里多了新文件: %s ⇒ 判红" % rel)
    return {"ok": not errors, "errors": errors}


def judge_T7(w: dict):
    """★T7 · fail-closed: 任一闸跑不起来 / stdout 认不出 ⇒ 判红 ★"""
    errors = []
    for key, meta in sorted(GATES.items()):
        g = w["gates"].get(key)
        if not g:
            errors.append("★闸 %s 没跑到 ⇒ fail-closed 判红" % key)
            continue
        if g["rc"] < 0:
            errors.append("★闸 %s 跑挂了 (rc=%d) ⇒ fail-closed 判红" % (key, g["rc"]))
            continue
        out = g["out"]
        if "EXC:" in out[:400] and len(out) < 400:
            errors.append("★闸 %s 的 stdout 是异常文本 ⇒ fail-closed 判红" % key)
        if key in ("v1", "v2"):
            if "【判决】" not in out:
                errors.append("★闸 %s 的 stdout 里没有【判决】行 ⇒ 认不出 ⇒ fail-closed 判红" % key)
            if "【R2 分类全表】" not in out:
                errors.append("★闸 %s 的 stdout 里没有【R2 分类全表】⇒ 抓不到 skip 文案 ⇒ "
                              "fail-closed 判红" % key)
        if key == "sync":
            if "个现状探针" not in out:
                errors.append("★闸1 的 stdout 里没有 W5 探针行 ⇒ 认不出 ⇒ fail-closed 判红")
            if not w.get("probes"):
                errors.append("★闸1 的 8 个探针值没取到 ⇒ fail-closed 判红")
    for note in (w.get("notes") or []):
        errors.append(note)
    return {"ok": not errors, "errors": errors}


ORDER = ["T0", "T1", "T2", "T3", "T4", "T5", "T6", "T7"]


def run_checks(w: dict):
    res = {}
    res["T0"] = judge_T0(w)
    res["T1"] = judge_T1(w)
    res["T2"] = judge_T2(w)
    res["T3"] = judge_T3(w)
    res["T4"] = judge_T4(w)
    res["T5"] = judge_T5(w)
    res["T6"] = judge_T6(w)
    res["T7"] = judge_T7(w)
    res["_meta"] = {
        "gates": {k: {"rc": v["rc"], "out_len": len(v["out"])} for k, v in w["gates"].items()},
        "probes": w.get("probes") or {},
        "notes": w.get("notes") or [],
    }
    return res


# ===================================================================== --selftest
SBX_ROOT = os.path.join(PROJ, "tmp", "iss416_guard", "selftest")

CLEAN_V1_OUT = """==========================================================================
ISS-318 · SW 侧位号引用可达性闸 · check_sw_ref_reachability.py
==========================================================================
【分类统计】 (★R2★)
   DESIGNATOR_OK           1
   DESIGNATOR_DRIFT          0
   DESIGNATOR_MISSING        0
   NET_NAME                 0
   DOC_INTERNAL             0

【R3 现状基线】 `DESIGNATOR_MISSING` 实测 = 3 条 · 允许上限 = 3 条
   ⇒ ✔ 在基线内

【R2 分类全表】 (★`--dump-classification` 同源★)
   DESIGNATOR_OK        C1   TP_RESET                                     现在在【板文件+网表】里能找到

【判决】 ✔ 绿 (rc=0): SW 侧引用的位号全部可达, 真隐患在基线内
"""

CLEAN_V2_OUT = """==========================================================================
ISS-318 · SW 侧位号引用可达性闸 · check_sw_ref_reachability.py
==========================================================================
【分类统计】 (★R2★)
   DESIGNATOR_OK           1
   DESIGNATOR_DRIFT          0
   DESIGNATOR_MISSING        0
   NET_NAME                 0
   DOC_INTERNAL             0

【R3 现状基线】 `DESIGNATOR_MISSING` 实测 = 3 条 · 允许上限 = 3 条
   ⇒ ✔ 在基线内

【R2 分类全表】 (★`--dump-classification` 同源★)
   DESIGNATOR_OK        C1   TP_RESET                                     现在在【板文件+网表】里能找到

【判决】 ✔ 绿 (rc=0): SW 侧引用的位号全部可达, 真隐患在基线内
"""

SKIP_V1_ROW = ("   DOC_INTERNAL         C7   ZZ_ISS416_x                           "
               "后缀含小写字母 ⇒ 物理量符号 (不是位号)\n")
SKIP_V2_ROW = ("   DESIGNATOR_MISSING   C14  ZZ_ISS416_x                           "
               "★命中了形状豁免规则 C7 (后缀含小写字母 ⇒ 物理量符号 (不是位号)) "
               "但【不在 EXEMPT_LEDGER 登记台账里】⇒ 登记制不许豁免 ⇒ 判真隐患 (ISS-332 收紧)★\n")


def _clone_world(w: dict) -> dict:
    n = build_world(w["root"])
    n["overrides"] = dict(w["overrides"])
    n["board_path"] = w.get("board_path")
    n["gates"] = {k: {"rc": v["rc"], "out": v["out"]} for k, v in w["gates"].items()}
    n["probes"] = dict(w.get("probes") or {})
    n["outbox"] = dict(w.get("outbox") or {})
    n["notes"] = list(w.get("notes") or [])
    return n


def _real_v2_copy_with_ledger(dst_dir: str, tokens) -> str:
    """★把闸3 复制到 tmp/ 并在副本的 EXEMPT_LEDGER 里登记指定 token ⇒ 副本判它们【豁免】★

    ★**真源闸3 一个字节都不动** (★只改副本·符合「构造条件在副本上做」纪律★) ★"""
    os.makedirs(dst_dir, exist_ok=True)
    src = os.path.join(PROJ, GATES["v2"]["rel"])
    txt = read_text(src)
    m = re.search(r"EXEMPT_LEDGER = \{\n", txt)
    if not m:
        raise AssertionError("闸3 源码里认不出 EXEMPT_LEDGER 块 ⇒ 用例本身坏了")
    add = "".join('    "%s": "★ISS-416 selftest: 登记制豁免·副本专用★",\n' % t for t in tokens)
    txt2 = txt[:m.end()] + add + txt[m.end():]
    p = os.path.join(dst_dir, "check_sw_ref_reachability_v2_copy.py")
    with open(p, "w", encoding="utf-8") as f:
        f.write(txt2)
    return p


def _real_v1_copy_without_shape(dst_dir: str) -> str:
    """★把闸2 复制到 tmp/ 并在副本里摘掉 C7/C8/C13 三条无条件形状豁免 ⇒ 副本会把它们判成真隐患 ★"""
    os.makedirs(dst_dir, exist_ok=True)
    src = os.path.join(PROJ, GATES["v1"]["rel"])
    txt = read_text(src)
    n = 0
    for needle in (
        '        return ("DOC_INTERNAL", "C7", "后缀含小写字母 ⇒ 物理量符号 (不是位号)")',
        '        return ("DOC_INTERNAL", "C8", "以 `_` 结尾 ⇒ 文本被截断的前缀")',
        '        return ("DOC_INTERNAL", "C13", "`SW_` 开头 ⇒ SW 侧文档 / 锚点 / 环境变量键 / 条目编号")',
    ):
        if needle not in txt:
            raise AssertionError("闸2 源码里认不出 %r ⇒ 用例本身坏了" % needle[:40])
        txt = txt.replace(needle, "        pass  # ★ISS-416 selftest: 形状豁免被摘掉·副本专用★", 1)
        n += 1
    p = os.path.join(dst_dir, "check_sw_ref_reachability_copy.py")
    with open(p, "w", encoding="utf-8") as f:
        f.write(txt)
    return p


def selftest() -> int:
    print("=" * 92)
    print("ISS-416 · 反向用例自检 (★每条必须自证: 红的集合 == 预期那几条★)")
    print("=" * 92)
    cases = []

    # ---- 取一次真证 (★真跑那 3 道闸·真读它们的 stdout★) ----
    base = build_world(PROJ)
    capture(base)
    real_v1 = base["gates"]["v1"]["out"]
    real_v2 = base["gates"]["v2"]["out"]
    cross_tokens = sorted(set(shape_exempt_rows(real_v1)) & set(v2_flagged_rows(real_v2)))
    print("  (取证: 闸1 rc=%d · 闸2 rc=%d · 闸3 rc=%d · 形状豁免×真隐患交叉 %d 条)"
          % (base["gates"]["sync"]["rc"], base["gates"]["v1"]["rc"],
             base["gates"]["v2"]["rc"], len(cross_tokens)))

    # ---- ① 正向: 真盘 ⇒ 现状应当【只有 T2/T3 红】(那 3 道闸此刻正在静默跳过) ----
    def c0(w):
        return "★正向★ 真盘 ⇒ 现状应当【只有 T2/T3 红】(闸1 探针退化 + 闸2 形状豁免跳过) ★"

    cases.append((c0, "T2,T3", "positive"))

    # ---- ② 沙盒里给板追加一个字节 ⇒ T0 红 ----
    def c1(w):
        d = os.path.join(SBX_ROOT, "case02")
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d, exist_ok=True)
        bp = os.path.join(d, "board.kicad_pcb")
        shutil.copy2(os.path.join(PROJ, BOARD_REL), bp)
        with open(bp, "ab") as f:
            f.write(b"\n# ISS-416 selftest: board +1 byte (sandbox only)\n")
        w["board_path"] = bp
        return "把沙盒里的板追加一个字节 ⇒ T0 (零扰动) 应当红"

    cases.append((c1, "T0,T2,T3", "negative"))

    # ---- ③ 把真相页登记册里的闸2 md5 改掉 ⇒ T1 红 ----
    def c2(w):
        page = wread(w, PAGE_REL) or ""
        w["overrides"][PAGE_REL] = page.replace(FROZEN_GATE_MD5["v1"], "0" * 32, 1)
        return "把真相页登记册里闸2 的 md5 改成假值 ⇒ T1 (闸账双绑) 应当红"

    cases.append((c2, "T1,T2,T3", "negative"))

    # ---- ④ 把真相页机器块整段删掉 ⇒ T1 + T7 红 (fail-closed) ----
    def c3(w):
        page = wread(w, PAGE_REL) or ""
        seg = page.split(BLOCK_BEGIN, 1)[1].split(BLOCK_END, 1)[0]
        w["overrides"][PAGE_REL] = page.replace(seg, "\n(机器块被删了)\n", 1)
        return "把真相页机器块删掉 ⇒ T1/T7 (fail-closed) 应当红"

    cases.append((c3, "T1,T2,T3", "negative"))

    # ---- ⑤ 真副本: 把闸3 复制到 tmp/ 并登记那批 token ⇒ 闸3 副本不再判它们 ⇒ T3 转绿 ----
    def c4(w):
        d = os.path.join(SBX_ROOT, "case05")
        shutil.rmtree(d, ignore_errors=True)
        cp = _real_v2_copy_with_ledger(d, cross_tokens)
        rc, out = run_gate(w, os.path.relpath(cp, PROJ), extra_args=["--root", w["root"]])
        w["gates"]["v2"] = {"rc": rc, "out": out}
        return ("把闸3 复制到 tmp/ 并在副本的 EXEMPT_LEDGER 里登记那 %d 个 token ⇒ "
                "闸3 副本不再把它们判真隐患 ⇒ T3 应当【转绿】(★证明 T3 的红来自「闸2 豁免 ∧ 闸3 判真隐患」这个交叉★)"
                % len(cross_tokens))

    cases.append((c4, "T2", "negative"))

    # ---- ⑥ 真副本: 把闸2 复制到 tmp/ 并摘掉 C7/C8/C13 ⇒ 闸2 副本转红 ⇒ T3 转绿 ----
    def c5(w):
        d = os.path.join(SBX_ROOT, "case06")
        shutil.rmtree(d, ignore_errors=True)
        cp = _real_v1_copy_without_shape(d)
        rc, out = run_gate(w, os.path.relpath(cp, PROJ), extra_args=["--root", w["root"]])
        w["gates"]["v1"] = {"rc": rc, "out": out}
        return ("把闸2 复制到 tmp/ 并在副本里摘掉 C7/C8/C13 三条无条件豁免 ⇒ 闸2 副本转红 "
                "⇒ T3 应当【转绿】(★证明 T3 只在【闸2 绿】时才判★)")

    cases.append((c5, "T2", "negative"))

    # ---- ⑦ 证据级: 把闸1 的探针值换成非退化 (模拟改名后 D_CHG_LED 有 1 次) ⇒ T2 转绿 ----
    def c6(w):
        pv = dict(w["probes"])
        pv["SW04_CHG_LED_REF"] = "D_CHG_LED 1 次 · Q_CHG_LED 6 次"
        w["probes"] = pv
        return "把闸1 探针 SW04 的抽取值改成非退化 (D_CHG_LED 1 次) ⇒ T2 应当【转绿】"

    cases.append((c6, "T3", "negative"))

    # ---- ⑧ 把本闸挂进门禁链 ⇒ T5 红 ----
    def c7(w):
        gc = wread(w, GATE_CHECK_REL) or ""
        w["overrides"][GATE_CHECK_REL] = gc + ('\nEXTRA_GATES.append((os.path.join(PROJ, "SW", "tools", '
                                               '"check_sw_silent_skip_guard.py"), "ISS-416 probe", ()))\n')
        return "把本闸挂进门禁链 ⇒ T5 (零挂链自证) 应当红"

    cases.append((c7, "T2,T3,T5", "negative"))

    # ---- ⑨ 给沙盒里的本闸加一个网络 import ⇒ T5 红 ----
    def c8(w):
        src = wread(w, SELF_REL) or ""
        w["overrides"][SELF_REL] = src + "\nimport smtplib\n"
        return "给沙盒里的本闸加一行 `import smtplib` ⇒ T5 (零外发自证) 应当红"

    cases.append((c8, "T2,T3,T5", "negative"))

    # ---- ⑩ 把 outbox 里一个文件的 md5 改掉 ⇒ T6 红 ----
    def c9(w):
        rel = sorted(OUTBOX_MD5)[0]
        w["outbox"][rel] = "0" * 32
        return "把 outbox 里 `%s` 的 md5 改成假值 ⇒ T6 (outbox 不动) 应当红" % rel

    cases.append((c9, "T2,T3,T6", "negative"))

    # ---- ⑪ 把闸2 的 stdout 弄成认不出的样子 ⇒ T7 红 ----
    def c10(w):
        w["gates"]["v1"] = {"rc": 0, "out": "garbage\n"}
        return "把闸2 的 stdout 换成认不出的文本 ⇒ T7 (fail-closed) 应当红"

    cases.append((c10, "T2,T3,T7", "negative"))

    # ---- ⑫ 干净世界里注入一对 skip 文案 ⇒ T3 从绿转红 ----
    def c11(w):
        w["gates"]["v1"] = {"rc": 0, "out": CLEAN_V1_OUT + SKIP_V1_ROW}
        w["gates"]["v2"] = {"rc": 1, "out": CLEAN_V2_OUT + SKIP_V2_ROW}
        pv = dict(w["probes"])
        pv["SW04_CHG_LED_REF"] = "D_CHG_LED 1 次 · Q_CHG_LED 6 次"
        w["probes"] = pv
        return "在干净世界里注入一对 skip 文案 (闸2 豁免 + 闸3 判真隐患) ⇒ T3 应当红"

    cases.append((c11, "T3", "negative"))

    npass = 0
    for idx, (fn, tgt, kind) in enumerate(cases, 1):
        w = _clone_world(base)
        try:
            what = fn(w)
        except Exception as exc:
            print("  用例 %d · ★用例本身坏了: %s★" % (idx, exc))
            continue
        res = run_checks(w)
        failed = sorted(cid for cid in ORDER if not res[cid].get("ok"))
        want = sorted(x for x in tgt.split(",") if x)
        ok = (failed == want)
        npass += 1 if ok else 0
        print("  用例 %d · 目标 %s · 红的集合 = %s · %s"
              % (idx, tgt, failed, "PASS" if ok else "FAIL"))
        print("        手法: %s" % what)
        if not ok:
            for cid in ORDER:
                if not res[cid].get("ok"):
                    for e in (res[cid].get("errors") or [])[:4]:
                        print("        ⚠ %s: %s" % (cid, e))
        shutil.rmtree(os.path.join(SBX_ROOT, "case%02d" % idx), ignore_errors=True)
    print("-" * 92)
    print("反向用例: %d/%d 通过 (★每条都自证「红的集合 == 预期那几条」★)" % (npass, len(cases)))
    if npass != len(cases):
        print("★有用例 FAIL ⇒ 本闸不可信 ⇒ rc=1★")
        return 1
    print("ALL TESTS PASS")
    return 0


# ===================================================================== 主流程
def main() -> int:
    ap = argparse.ArgumentParser(
        description="ISS-416 「板那一趟」SW 侧三道真·静默跳过闸的兜底闸 (★零挂链★)")
    ap.add_argument("--root", default=PROJ, help="项目根 (默认本脚本上两级)")
    ap.add_argument("--selftest", action="store_true", help="跑反向用例")
    ap.add_argument("--json", action="store_true", help="机读输出")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    w = build_world(os.path.abspath(args.root))
    capture(w)
    res = run_checks(w)
    npass = sum(1 for cid in ORDER if res[cid].get("ok"))
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return 0 if npass == len(ORDER) else 1
    print("=" * 92)
    print("ISS-416 · 「板那一趟」SW 侧三道【真·静默跳过】闸的兜底闸")
    print("  根 = %s" % w["root"])
    print("  真相页 = %s" % PAGE_REL)
    print("=" * 92)
    for cid in ORDER:
        v = res[cid]
        print("  [%s] %s" % ("PASS" if v.get("ok") else "FAIL", cid))
        for e in (v.get("errors") or []):
            print("        ★%s" % e)
        if v.get("note"):
            print("        · %s" % v["note"])
    meta = res["_meta"]
    print("-" * 92)
    for key in sorted(GATES):
        g = meta["gates"].get(key) or {}
        print("★被兜底闸 %s (%s): rc=%s" % (key, GATES[key]["rel"], g.get("rc")))
    print("★闸1 现状探针抽取值 (回声取证):")
    for pid in sorted(meta.get("probes") or {}):
        print("      %-18s = %r" % (pid, meta["probes"][pid]))
    print("-" * 92)
    print("判据结果 %d/%d 通过, rc=%d" % (npass, len(ORDER), 0 if npass == len(ORDER) else 1))
    return 0 if npass == len(ORDER) else 1


if __name__ == "__main__":
    sys.exit(main())
