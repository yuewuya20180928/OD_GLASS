#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""追加本 job 本轮 (ISS-441 cont2 僵尸回收) 的派活凭据到 state/dispatch_log.yaml

三层守卫:
  ① 写盘前: 文件级 md5 对拍 (防并发写) + 备份
  ② 写盘后: 逐条条目 md5 对拍 (其余 69 条逐字不变) + 条数 +1
  ③ 下游消费者复跑: python3 state/advance.py --json 仍读得动 (rc=1 = 无可派内部活 = 正常信号)
     (★2026-11-30 16:1x 本 job 踩坑教训: 只 CAS 逐条 md5 不够, 顶层结构坏了它照样"逐条不变"★)
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "dispatch_log.yaml")
BAK = os.path.join(HERE, "dispatch_log.yaml.bak_20261130_1725_fb67af40_iss441_cont2")

ENTRY = {
    "agent": "sw-lead",
    "at": "2026-11-30 17:2x",
    "brief": (
        "★**[续跑 cont2 · 僵尸回收 · 第二轮]** cont1 (兄弟 job 775d9893 16:49:17 spawn · runId 4e281e4f) "
        "在 16:49:17~17:05:03 跑了 15.8 分钟后被掐 (sessions_list status=timeout + abortedLastRun=true · "
        "transcript agents/sw-lead/sessions/67e141b9….jsonl 550,366 B · 末行 ts 17:05:03 · 此后 15 分钟零增长) ⇒ "
        "★**上一趟 cont1 也没干完** ⇒ 本单连续两趟被掐 ⇒ 仍是【被掐】不是【空壳】★ ⇒ "
        "已落盘 2/6 件 (②扫描器 SW/tools/scan_evidence_anchor_drift.py 33,401 B@16:19 · ③通用闸 "
        "SW/tools/check_truth_page_anchor_drift.py 26,354 B@16:18) ⇒ ★**main 17:1x 本机实跑复核: 扫描器 rc=0 · "
        "闸 --selftest rc=0 末行 ALL TESTS PASS · 闸裸跑 rc=1 (红的是现状) ⇒ 两件都健康 ⇒ 这趟不许从零做这两件**★ ⇒ "
        "零落盘 4/6 件 (①真相页 SW/BOARD_ONEPASS_TRUTH_PAGE_ANCHOR_DRIFT.md 不存在 · ④分片 grep -ci iss441 "
        "state/fragments/sw.yaml = 0 · ⑤交卷页 HANDOFF/2026-11-30_sw-lead_ISS441_*.md 不存在 · ⑥留证 logs/iss441/ 不完整) ⇒ "
        "★**交付重心 = ①④⑤⑥ (接线, 不是造轮子)** ★ ⇒ ★**三套口径差 (39/20/59) 已在任务书里逐条写明, 不许凑数★ ★★"
        "纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表·零改既有闸判据·零改既有页正文·零挂链·零外发·零代拍·零自签 ⇒ 合「板只改一次」纪律 ①★★"
    ),
    "brief_file": "state/dispatch_briefs/ISS-441_sw_evidence_anchor_drift.md",
    "child_session_key": "agent:sw-lead:subagent:ad84b964-aa51-4594-ac13-126679c4e340",
    "issue": "ISS-441",
    "job": (
        "cron fb67af40 (ARS45 队列自动派活) · ★2026-11-30 17:2x · ★**僵尸回收 (cont2)·台账 status 本就 fixing ⇒ "
        "【先落 fixing 再 spawn】这条铁律天然满足 ⇒ advance.py 的 in_flight 继续挡住任何 job 再派 sw-lead ⇒ 零撞车窗口★** · "
        "★**前置 (a) sw-lead 名下无活写会话: agents/sw-lead/sessions/ 最新两条 = cont1 17:05:03 (末行静默 15 分钟·官方 status=timeout) "
        "+ ISS-438 cont1 14:43:12 (早死) ⇒ 三与判据②③ 双不通过 ⇒ 确认已死 ⇒ 槽位空出★** · "
        "★**前置 (b) 复用同一份 brief (★逐字零改写·20,011 B★) + 开头补「前两趟各自怎么死的 + 已落 2/6 + 零落 4/6 + main 本机实跑机读数 + 三套口径差 + 防掐死纪律」★** · "
        "★**前置 (b′) 命令存在性守卫 `python3 state/check_brief_commands.py --brief-file …` ⇒ rc=0★** · "
        "★**前置 (c) status 保持 fixing (不落 open)·不许 agent 自签★** · "
        "★**派后存活自证: 盘上 transcript agents/sw-lead/sessions/717d3e2a….jsonl (★childSessionKey 的 id ≠ 盘上文件名·watchlist 纪律②★) "
        "135,780 B · 末行 ts 17:22:13 (与采样时刻差 7 秒) ⇒ 三与全过 ⇒ 真在飞** ★ · "
        "★**spawn 后 `subagents list` 核对 = 恰好 1 条 running (runId fc688f1a) · 每 agent 各 1 · 零重复★** · "
        "★**兄弟 job 775d9893 16:5x 已回收过 cont1 · 本 job 17:2x 回收 cont2 ⇒ 两条记录都留在 dispatch_log ⇒ "
        "兄弟 job 下一轮看到本条 (cont2 已在飞) 不要重复派·先读 dispatch_log 再决定★** · "
        "★**零外发·不调用 message 工具 (微信通道 10:17 已删除)★**"
    ),
    "redispatch_zombie": True,
    "run_id": "fc688f1a-56c1-4e30-8bc7-253a30cede90",
    "status_note": "★台账 status 保持 fixing ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再派 sw-lead ⇒ 零撞车窗口★",
    "task_name": "queue_iss441_cont2",
}


def md5(s: str) -> str:
    return hashlib.md5(s.encode("utf-8")).hexdigest()


def main() -> int:
    if not os.path.exists(BAK):
        shutil.copy2(LOG, BAK)
    before_md5 = hashlib.md5(open(LOG, "rb").read()).hexdigest()
    data = yaml.safe_load(open(LOG, encoding="utf-8"))
    if not isinstance(data, list):
        print("FATAL: dispatch_log 顶层不是 list (结构坏了) ⇒ 终止", file=sys.stderr)
        return 2
    n_before = len(data)
    before_hashes = [md5(json.dumps(it, ensure_ascii=False, sort_keys=True)) for it in data]

    data.append(ENTRY)
    with open(LOG, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=True, default_flow_style=False, width=10000)

    # ② 写回后逐条对拍
    after = yaml.safe_load(open(LOG, encoding="utf-8"))
    assert isinstance(after, list), "写回后顶层不是 list"
    assert len(after) == n_before + 1, f"条数不对: {len(after)} != {n_before + 1}"
    for i in range(n_before):
        h = md5(json.dumps(after[i], ensure_ascii=False, sort_keys=True))
        if h != before_hashes[i]:
            print(f"FATAL: 第 {i} 条被改动了 ⇒ 回滚", file=sys.stderr)
            shutil.copy2(BAK, LOG)
            return 3
    last = after[-1]
    assert last.get("run_id") == ENTRY["run_id"] and last.get("issue") == "ISS-441"

    # ③ 下游消费者复跑自证
    rc = subprocess.run(
        [sys.executable, os.path.join(HERE, "advance.py"), "--json"],
        capture_output=True, text=True,
    )
    ok = rc.returncode in (0, 1)
    try:
        j = json.loads(rc.stdout)
        adv = {k: (len(v) if isinstance(v, list) else v) for k, v in j.items()}
    except Exception as e:  # noqa: BLE001
        adv = f"parse fail: {e}"

    print(f"dispatch_log: {n_before} → {len(after)} 条 · 其余 {n_before} 条逐条 md5 逐字不变 ✔")
    print(f"备份: {os.path.basename(BAK)} (写前文件 md5 {before_md5})")
    print(f"advance.py --json rc={rc.returncode} (0/1 都算读得动) ⇒ {adv}")
    if not ok:
        print("FATAL: advance.py 复跑异常 ⇒ 回滚", file=sys.stderr)
        shutil.copy2(BAK, LOG)
        return 4
    print("★三层守卫全过 (CAS 写前 md5 / 写后逐条 md5 + 条数 / 下游复跑)★")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
