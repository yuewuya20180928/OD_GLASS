#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261203_0140_main_close_two_caliber_needs.py
=================================================================================================
干什么 (★2026-12-03 01:4x main webchat 会话★):
  把 2 条【不该占老板待办位】的 need 自己收口 (★都不是产品/钱的决策★):
    ① `test_equipment_budget` (pm.yaml) —— ★**内容已按老板 11-04 19:10 指示 + 19:18 订正定稿完毕**
       (★全部「买 RK3572 主板/开发板」字样已删 · 只剩老板自己点过名的「逻辑分析仪」一项★)
       ⇒ ★**本条已无待拍内容** ⇒ 代录老板原话并关闭 (★`decided_at` 11-04 已在盘·只缺 decision 字段★)
    ② `soc_cost_criterion` (pm.yaml) —— ★**口径纪律 / 方法论类**(rubric 加第 10 项 + 定案书写翻案条件)
       ⇒ ★**不涉及产品与钱 ⇒ main 地界自裁** ⇒ 采纳本条建议并关闭 (★空 decision/decided_at/decided_by 三个桩位一起填★)

★★**硬边界 (fail-closed)★**: 零写板 · 零改既有页正文 · 零改闸判据 · 零外发 · 只改 pm.yaml 这 2 条 need 的字段 ★★
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.chdir(ROOT)

PM_FRAG = os.path.join("state", "fragments", "pm.yaml")
BOARD_REL = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")
TAG = "bak_20261203_0140_main_close_two_caliber_needs"

DEC_BUDGET = (
    "★**按老板 2026-11-04 19:10 指示 + 19:18 订正定稿** ⇒ ★**本单已按老板指示重写完毕: 所有「买 RK3572 主板/开发板」字样已删除; "
    "当前只剩老板自己点过名的那一项 = 逻辑分析仪 (8ch / ≥24MHz / 带 PC 解码, 尽量便宜) ⇒ ★**除此之外不再提任何采购建议** "
    "(★电源表/量具等一律等需要时由老板自己决定, 我不主动提·★老板 11-04 指示在先★)★ ⇒ ★**本条已无待拍内容 ⇒ 关闭** "
    "⇒ 项目总工代录老板原话 (★`decided_at: 2026-11-04` 已在盘·本轮只补 `decision` 字段★)"
)

DEC_RUBRIC = (
    "★**main 口径裁 (★2026-12-03 01:4x · ★main 地界 · 判据/方法论类 · 不涉及产品与钱 ⇒ 老板不需再拍★)★**: ★**采纳本条建议** ⇒ "
    "★**① rubric 加第 10 项 = 『BOM 成本/单价』, 并写清权重与判据 (单价档位 + 供货年限 + 是否有现货模组)** ★ ⇒ "
    "★**② 选型定案书必须写『翻案条件 + 判定单号』** (★RK3572 这次只有一句拍板、无翻案条件 ⇒ 记为反面案例★) ★ ⇒ "
    "★**依据 = 老板 10-29 自己定的『总分 = 唯一排序依据』** ⇒ ★**本条是口径纪律项 ⇒ main 裁, 不占老板待拍位** ★ ⇒ 项目总工代录"
)

PLAN = {
    "test_equipment_budget": {
        "decision": DEC_BUDGET,
        "decided_at": "2026-11-04",
        "decided_by": "boss (老板 2026-11-04 19:10 指示 + 19:18 订正 · 项目总工 2026-12-03 代录补字段)",
        "need": ("decision", "decided_by"),          # decided_at 已在盘
    },
    "soc_cost_criterion": {
        "decision": DEC_RUBRIC,
        "decided_at": "2026-12-03T01:40+08:00",
        "decided_by": "main (项目总工 2026-12-03 01:4x · 口径纪律类自裁)",
        "need": ("decision", "decided_at", "decided_by"),
    },
}


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def block_of(lines, key):
    target = "- key: %s\n" % key
    idx = None
    for i, ln in enumerate(lines):
        if ln == target:
            idx = i
            break
    if idx is None:
        raise SystemExit("★pm.yaml 找不到 need `%s` ⇒ 中止" % key)
    j = idx + 1
    while j < len(lines) and not lines[j].startswith("- key: "):
        j += 1
    return idx, j


def main():
    import yaml
    print("=" * 96)
    print("★ main · 2026-12-03 01:4x · 自收 2 条口径类待拍项 (★不涉及产品与钱★)")
    print("=" * 96)
    fp_before = (md5(BOARD_REL), os.stat(BOARD_REL).st_size, os.stat(BOARD_REL).st_mtime_ns)
    shutil.copy2(PM_FRAG, "%s.%s" % (PM_FRAG, TAG))
    lines = open(PM_FRAG, encoding="utf-8").read().splitlines(keepends=True)

    for key, spec in PLAN.items():
        s, e = block_of(lines, key)
        blk = lines[s:e]
        for field, value in (("decision", spec["decision"]), ("decided_at", spec["decided_at"]),
                             ("decided_by", spec["decided_by"])):
            if field not in spec["need"]:
                continue
            hit = [i for i, ln in enumerate(blk) if ln.startswith("  %s:" % field)]
            if len(hit) > 1:
                raise SystemExit("★%s 的 %s 出现多次 ⇒ 中止" % (key, field))
            payload = "  %s: %s\n" % (field, json.dumps(value, ensure_ascii=False))
            if hit:
                if blk[hit[0]].strip() != "%s: ''" % field:
                    raise SystemExit("★%s 的 %s 已有非空值 ⇒ 不覆盖 ⇒ 中止" % (key, field))
                blk[hit[0]] = payload
            else:
                # 插到 decided_at / since / due 之前 ⇒ 保持字段顺序可读
                anchor = None
                for i, ln in enumerate(blk):
                    if ln.startswith("  decided_at:") or ln.startswith("  since:"):
                        anchor = i
                        break
                if anchor is None:
                    raise SystemExit("★%s 找不到插入锚点 ⇒ 中止" % key)
                blk.insert(anchor, payload)
        lines = lines[:s] + blk + lines[e:]
        print("★ 已写 %s (%s)" % (key, ", ".join(spec["need"])))

    tmp = PM_FRAG + ".tmp_main"
    with open(tmp, "w", encoding="utf-8") as f:
        f.writelines(lines)
    os.replace(tmp, PM_FRAG)

    after = yaml.safe_load(open(PM_FRAG, encoding="utf-8"))
    for key, spec in PLAN.items():
        n = [x for x in (after.get("needs_from") or []) if isinstance(x, dict) and x.get("key") == key]
        if len(n) != 1:
            raise SystemExit("★%s 写后自证失败 ⇒ 中止" % key)
        n = n[0]
        for field in spec["need"]:
            if not n.get(field):
                raise SystemExit("★%s 的 %s 写后为空 ⇒ 中止" % (key, field))
        print("★ 自证 %s: decision=%s… decided_at=%s decided_by=%s…" %
              (key, str(n.get("decision"))[:40], n.get("decided_at"), str(n.get("decided_by"))[:40]))

    fp_after = (md5(BOARD_REL), os.stat(BOARD_REL).st_size, os.stat(BOARD_REL).st_mtime_ns)
    if fp_after != fp_before:
        raise SystemExit("★板三证变了 ⇒ 中止")
    print("★ 板三证逐字未动 (md5 %s)" % fp_before[0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
