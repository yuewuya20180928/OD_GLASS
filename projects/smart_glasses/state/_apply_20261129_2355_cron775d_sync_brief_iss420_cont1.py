#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★_apply_20261129_2355_cron775d_sync_brief_iss420_cont1.py★

★**job**: cron `775d9893` · 2026-11-29 23:5x
★**做什么**: 把 `state/dispatch_briefs/ISS-420_hw_s8_official_anchor_rehearsal_cont1.md` 的正文【同步回】ISS-420 的 task_brief 字段
            ★**为什么要**: `state/check_brief_commands.py` 的【命令存在性守卫】读的是 issue_log 里的 task_brief
            ★**⇒ brief 文件改了, task_brief 不同步 ⇒ 守卫判的还是旧文本** ⇒ ★**守卫把「本单要新建的交付物」当坏命令报了**
            ★⇒ ⇒ 同步后重跑, 守卫必须 rc=0 / 有问题的 0 条 ★

★**铁律**: CAS 守卫 (除本条外逐条 md5 不得变) · 原子写 · 幂等
"""
import hashlib
import os
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "issue_log.yaml")
BRIEFS = os.path.join(HERE, "dispatch_briefs")

MAP = {
    "ISS-420": "ISS-420_hw_s8_official_anchor_rehearsal_cont1.md",
}


def canon(item):
    return yaml.safe_dump(item, allow_unicode=True, sort_keys=False, width=100)


def main() -> int:
    with open(LOG, encoding="utf-8") as f:
        log = yaml.safe_load(f)
    issues = log.get("issues", log) if isinstance(log, dict) else log
    if isinstance(issues, dict):
        issues = list(issues.values())

    before = {it.get("id"): hashlib.md5(canon(it).encode("utf-8")).hexdigest()
              for it in issues if isinstance(it, dict)}

    changed = []
    for it in issues:
        if not isinstance(it, dict):
            continue
        iid = it.get("id")
        if iid not in MAP:
            continue
        bp = os.path.join(BRIEFS, MAP[iid])
        with open(bp, encoding="utf-8") as f:
            txt = f.read()
        if it.get("task_brief") != txt:
            it["task_brief"] = txt
            changed.append(iid)

    after = {it.get("id"): hashlib.md5(canon(it).encode("utf-8")).hexdigest()
             for it in issues if isinstance(it, dict)}
    drift = [i for i, h in before.items() if i not in MAP and after.get(i) != h]
    if drift:
        print(f"★CAS 守卫失败: {drift[:5]}", file=sys.stderr)
        return 3
    if not changed:
        print("本条 task_brief 已是最新 ⇒ 零写入 (幂等)")
        return 0

    bak = LOG + ".bak_20261129_2140_cron775d_sync_briefs"
    shutil.copy2(LOG, bak)
    tmp = LOG + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        yaml.safe_dump(log, f, allow_unicode=True, sort_keys=False, width=100)
    os.replace(tmp, LOG)
    print(f"✅ 同步 task_brief: {changed} · 备份 {os.path.basename(bak)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
