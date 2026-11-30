#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""追加 · L-44 · 2026-11-30 07:5x · main (job 775d9893) · 「网关重载会恢复会话 ⇒ 会话死了≠没交卷」+「childSessionKey 的 id ≠ 盘上 transcript 文件名」

★**纪律**: 只追加 · 老字一字未删 · 幂等 (marker 已存在 ⇒ 退出)
"""
import os
import shutil
import sys

ROOT = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
LS = os.path.join(ROOT, "state", "LESSONS.md")
MARKER = "## ★L-44 ·"

BLOCK = r'''

## ★L-44 · ★★【会话「死了」不等于【这趟活白干了】⇒ 判「有没有交卷」必须查【盘上产物】; 且 【childSessionKey 里的 id】≠【盘上 transcript 文件名】⇒ 照着它找文件永远判「空壳」】 ★★
★★**实测 (★2026-11-30 07:4x~07:5x, cron 775d9893 本 job 现场·零抄任何 agent 报告★)★**: ★**今天 04:05:32 有一次 gateway reload 整批掐死了会话池 ⇒ 产生了一种【以前没记录过的僵尸形状】★**
★★ ★★① **会话 status=failed / 被 reap ⇒ 不能直接当「没交卷」** ★: ★**ISS-428 的 cont1 会话 `e11fd6b3` 的末行时间停在 04:02:55 · `sessions_list` 报 `failed` · 看起来「死了」★**
★★ ★★  ★★但【被打断的会话在 gateway 重载后【被恢复并继续跑】】⇒ 它的交付物在【04:30~04:33】才陆续落盘 (★`HANDOFF/2026-11-30_sw-lead_ISS428_….md` mtime = **04:33:18**★) ⇒ ★★于是台账 `status` 停在 `fixing` 而产物其实【已经齐了】★★ ★
★★ ★★  ★★⇒ **若只按「会话死了就重派」⇒ 会重复派 + 覆盖同名交卷页** (★本仓 cont3 覆盖 cont2 的老坑会重演★) ⇒ ★★**判「有没有交卷」的唯一顺序是: ① `HANDOFF/` 有无本单交卷页 (看 mtime) ② 本单该落的闸/真相页文件在不在 (看 mtime) ③ 本单自有分片命中数 (0 = 没落) ⇒ 三条都 0 才是「真没交卷」★★** ★
★★ ★★② **★`sessions_spawn` 返回的 `childSessionKey` 里的 id ≠ 盘上 transcript 的文件名★★** ★: ★**本轮两例都验过: childSessionKey = `agent:hw-lead:subagent:07e03c1c-daf9-46af-9b25-c7ee33212bcf` ⇒ 盘上是 `hw-lead/sessions/92e7f942-62a1-4cac-9c3d-7f2562dd009e.jsonl`; childSessionKey = `agent:mech-lead:subagent:d60af206-8ad0-4a12-81fb-62042ebbf8e4` ⇒ 盘上是 `mech-lead/sessions/475395cf-77f6-44ad-a03e-d83e2fcd65de.jsonl`★★** ★
★★ ★★  ★★⇒ **真 id 在 `~/.openclaw/agents/<agent>/sessions/sessions.json` 的 `sessionId` 字段** ⇒ ★★**若照着 childSessionKey 找文件 ⇒ 永远得到「transcript 不在盘」⇒ 会把【正在飞的】会话误判成空壳 ⇒ 这正是「僵尸三与判据」判据①原本会踩的坑, 现在被实测钉死了★★** ★
★★ ★★③ **「spawn 从未发生」与「spawn 发生了但被掐」要分开判** ★: ★**第一判据 = `~/.openclaw/subagents/runs.json` 有没有对应 run 记录** ⇒ ★**本轮: ISS-431 = 有 run 记录 (`queue_iss431` · 起 04:04:15 止 04:05:32) ⇒ 「spawn 了但被重载掐死」; ISS-432 = 【无任何 run 记录】⇒ 「spawn 根本没发生」** ★
★★ ★★  ★★⇒ 两者处置同为【续派 cont1 · status 保持 fixing】, 但【preamble 里写的话必须不一样】(★「上一趟死了」vs「上一趟从未起来」· 写错就等于对 agent 讲假话★)★ ★
★★ ★★⇒ 与 L-33 / L-36 / L-37 / L-40 / L-41 / L-43 合看 (★共性补一句★)★**: ★**L-33 会话 ended ≠ 活没干 · L-36 internal=0 分三档 · L-37 队列地界写进文件 · L-40 闸红先验真伪 · L-41 自动机制要现读它的真实取数逻辑 · L-43 覆盖 ≠ 新鲜 ⇒ ⇒ ★★【共性 = 【凡是【自动机制】(会话状态 / 队列 / 闸 / 台账), 都必须【现读它的真实取数逻辑 + 机器解析一遍】才配当成【它在替我兜底】的证据 —— ★★自动机制不会替你看牙, 而且它报的「状态」与它落的「产物」之间【本来就可能有 30 分钟的时差】★★** ★ ★
★★**★⇒ 一句话通则 ★★**: ★**★「进程状态」不是「交付物状态」⇒ 任何「这单到底干完没有」的判断, 都必须落在【盘上的文件】上, 而不是落在【会话/registry 的 status】上 ★★** ★ ★
'''


def main() -> int:
    with open(LS, "r", encoding="utf-8") as f:
        txt = f.read()
    if MARKER in txt:
        print("SKIP: marker 已存在 (幂等)")
        return 0
    bak = LS + ".bak_20261130_0755_cron775d_l44"
    shutil.copy2(LS, bak)
    with open(LS, "a", encoding="utf-8") as f:
        f.write(BLOCK)
    with open(LS, "r", encoding="utf-8") as f:
        txt2 = f.read()
    if MARKER not in txt2:
        print("FAIL: marker 未落盘", file=sys.stderr)
        return 2
    if not txt2.startswith(txt):
        print("FAIL: 老字被改动", file=sys.stderr)
        return 3
    print("OK: 已追加 %d 字节 (bak=%s)" % (len(BLOCK.encode("utf-8")), os.path.basename(bak)))
    print("总字节: %d → %d" % (len(txt.encode("utf-8")), len(txt2.encode("utf-8"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
