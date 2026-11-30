#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""追加 · 2026-11-30 07:5x · main (job 775d9893) · ZOMBIE_FIXING_WATCHLIST.md 条目 5

★**为什么追加**: ★**2026-11-30 04:05:32 一次 gateway reload 批量掐死了会话池 ⇒ 产生了一种【以前没记录过的僵尸形状】★★
★**① 「会话死了」≠「这趟活白干了」** (★被打断的会话在重载后被恢复并继续跑 ⇒ 交付物迟到了 28 分钟才落盘★)
★**② 「childSessionKey 里的 id」≠「盘上 transcript 文件名」** ⇒ 查 transcript 必须按 agent 目录 + mtime 找
★**③ 「spawn 从未发生」与「spawn 了但被掐」要用 runs.json 分开判**
★**纪律**: 只追加 · 老字一字未删 · 幂等 (marker 已存在 ⇒ 退出)
"""
import os
import shutil
import sys

ROOT = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
WL = os.path.join(ROOT, "state", "ZOMBIE_FIXING_WATCHLIST.md")
MARKER = "条目 5 · ★★2026-11-30 04:05:32 一次 gateway reload"

BLOCK = r'''

---

## ★★条目 5 · ★★2026-11-30 04:05:32 一次 gateway reload ⇒ 一批会话批量死 + 一批交付物【迟到了 28 分钟】★★ (★cron 775d9893 实测·零抄任何 agent 报告★)

★★**★本条的核心发现 (★它比回收本身更重要★)★★**: ★**「会话死了」不等于「这趟活白干了」⇒ 被打断的会话在 gateway 重载后【被恢复并继续跑】⇒ 交付物在【重载之后 04:30~04:33】才陆续落盘 ⇒ ★★于是台账 `status` 停在 `fixing` 而产物其实【已经齐了】⇒ 若只按「会话死了就重派」⇒ 会重复派 + 覆盖同名交卷页 (★cont3 覆盖 cont2 的老坑会重演★)★★ ★

### ★★时间线 (★本 job 2026-11-30 07:4x~07:5x 本机实读·零抄任何 agent 报告★)★★

| 时刻 | 事件 | ★**本机证据 (★逐条可复跑★)** ★ |
|---|---|---|
| ★**02:38:12** ★ | sw-lead ISS-428 原跑死 (compaction 后静默) | ★`sessions_list` status=failed · transcript 末行 ts = `2026-11-29T18:38:12Z`★ |
| ★**02:4x** ★ | ★**本 job 派 ISS-428 cont1 (`e11fd6b3`) + ISS-429 cont1 (`37ca537e`) + 补签 ISS-429** ★ | ★`state/dispatch_log.yaml` 末两条 + `state/issue_log.yaml`★ |
| ★**03:15** ★ | main 签收 ISS-429 / ISS-430 | ★`state/issue_log.yaml` `verify_date=2026-11-30` + `fix_ref`★ |
| ★**03:02~03:19** ★ | ★**ISS-428 cont1 (`e11fd6b3`) 在飞 · transcript 末行 03:19:51 仍在写** ★ | ★transcript 在盘 1,193,277 B·末行 ts `2026-11-29T19:19:51Z`★ |
| ★**04:02:55** ★ | ★**`e11fd6b3` 的【最后一行】= 03:02~04:02 区间内的静默点** ★ | ★transcript 末行 ts = `2026-11-29T20:02:55Z` · 之后不再增长★ |
| ★**04:03** ★ | ★**兄弟 job fb67af40 落 ISS-431 / ISS-432 为 `fixing` (铁律⑩-i 先落 fixing 再 spawn) + 写两份 brief (04:02)** ★ | ★`state/_apply_20261130_0345_cronfb67af40_open431_432.py` + 两份 brief mtime 04:02★ |
| ★**04:04:15** ★ | ★**fb67af40 spawn ISS-431 (run `queue_iss431`) ⇒ ★**ISS-432 的 spawn 还没发生** ★ | ★`~/.openclaw/subagents/runs.json` id `0c89b781-…`·`startedAt`=04:04:15★ |
| ★**04:05:32** ★ | ★★★**gateway reload ⇒ 整批会话被打断**★★★ | ★★**mech-lead 会话 `e352ce29` 的首条 user 消息逐字: 「Your previous turn was interrupted by a gateway reload」★★★ ★ |
| ★**04:05:32** ★ | ★**`queue_iss431` 死 (ISS-431 一件交付物都没落)** ★ | ★runs.json `endedAt`=04:05:32 ★ |
| ★**04:30~04:33** ★ | ★★★**被打断的会话【被恢复并继续跑】⇒ 交付物陆续落盘**★★★ ★ | ★`HANDOFF/2026-11-30_sw-lead_ISS428_….md` mtime **04:33:18** · `2026-11-29_hw-lead_ISS420_….md` **04:32:46** · `2026-11-25_sw-lead_ISS411_….md` **04:31:24** · `2026-11-25_hw-lead_ISS417_….md` **04:31:11** ★ |
| ★**04:33~04:36** ★ | ★**又有一批会话被统一 reap (★20+ 条 · endedAt 全落在 15 秒窗口内★)** ★ | ★runs.json `endedAt` 集中于 04:33:48~04:36:00★ |
| ★**07:4x** ★ | ★**本 job 实测: 交付物齐了但台账 `status` 仍 = `fixing` ⇒ ⇒ 补签收** ★ | ★**ISS-428 六件关键件 md5 逐条对拍全中 · 双闸 rc=0 · 生成器 selftest `ALL TESTS PASS` · 板三证未变**★ |
| ★**07:4x** ★ | ★**本 job 派 ISS-431 cont1 + ISS-432 cont1 (两家的 agent 名下均无活写会话)** ★ | ★`state/dispatch_log.yaml` 末两条 `redispatch_zombie=true`★ |

### ★★★【★★本条给下来的三条硬纪律 (★都可复用★)★★】★★

★**① 「会话 `status=failed` / 被 reap」⇒ 【不能直接当「没交卷」】⇒ 必须【查盘上产物】★★**
★**★判据顺序: ① `HANDOFF/` 有没有本单交卷页 (看 mtime) ② 本单该落的闸/真相页文件在不在 (看 mtime) ③ 本单自有分片命中数 (0 = 没落) ⇒ ★三条都 0 才是「真没交卷」★**
★**★本轮的反例 (★就踩在眼前★)**: ★**ISS-428 的会话 04:02 就静默了、04:33:18 被 reap 前的最后时刻它把交卷页落了 ⇒ 若只看「会话死了」就重派 ⇒ ★★交卷页会被同名覆盖 (★cont3 覆盖 cont2 的老坑★)★** ★

★**② ★★「`sessions_spawn` 返回的 `childSessionKey` 里的 id」≠「盘上 transcript 的文件名」★★ ⇒ ★**查 transcript 必须按【agent 目录 + mtime】找, 不能按 childSessionKey 的 id 找★** ★
★**★本轮实测 (★两例都验过★)**: ★**childSessionKey = `agent:hw-lead:subagent:07e03c1c-daf9-46af-9b25-c7ee33212bcf` ⇒ 盘上 transcript = `hw-lead/sessions/92e7f942-62a1-4cac-9c3d-7f2562dd009e.jsonl`★** ★
★★**childSessionKey = `agent:mech-lead:subagent:d60af206-8ad0-4a12-81fb-62042ebbf8e4` ⇒ 盘上 transcript = `mech-lead/sessions/475395cf-77f6-44ad-a03e-d83e2fcd65de.jsonl`★★** ★
★**★⇒ 真 id 在 `~/.openclaw/agents/<agent>/sessions/sessions.json` 里 (`sessionId` 字段) ★ ⇒ ★**若照着 childSessionKey 找文件 ⇒ 永远判「transcript 不在盘」⇒ 会把【活着的】会话误判成空壳 ⇒ ★★这正是本名单顶部「判据①」原本会踩的坑, 现在被实测钉死了★★** ★

★**③ 「spawn 从未发生」与「spawn 发生了但被掐」必须分开判 ⇒ 第一判据 = `~/.openclaw/subagents/runs.json` 有没有对应 run 记录★**
★**★本轮两例**: ★**ISS-431 = 有 run 记录 (`queue_iss431` · 起 04:04:15 止 04:05:32) ⇒ 「spawn 了但被重载掐死」· ★ISS-432 = 【无任何 run 记录】⇒ 「spawn 根本没发生」⇒ 两种处置虽同为【续派 cont1·status 保持 fixing】, 但【preamble 里写的话不一样】(★一个是「上一趟死了」· 一个是「上一趟从未起来」★)★** ★

### ★★本轮的两条续派怎么派的 (★按本文件顶部「续派三前置」执行·逐条自证★)★★

| 前置条件 | ★**ISS-431 (hw-lead)** ★ | ★**ISS-432 (mech-lead)** ★ |
|---|---|---|
| ★**(a) 该 agent 名下无活的写会话** ★ | ✔ (★三与判据实测: 三家 agent 的 session 文件 30 分钟内零改动 · `subagents list` active=0 · `sessions_list` 无 running★) | ✔ (★同左★) |
| ★**(b) 复用同一份 brief + 开头补「上一趟怎么了」说明** ★ | ✔ (★`state/dispatch_briefs/ISS-431_hw_boardside_universe_delta.md` 逐字零改写 + 开头补「被 gateway reload 打断 · 零交付物 · 从零做 · 先落盘后汇报」★) | ✔ (★`ISS-432_mech_acceptance_criterion_teeth.md` 逐字零改写 + 开头补「上一趟从未起来 · 零交付物 · 从零做」★) |
| ★**(b′) 命令存在性守卫** ★ | ✔ `python3 state/check_brief_commands.py --brief-file …` rc=0 | ✔ 同左 rc=0 |
| ★**(c) status 保持 fixing (不落 open)** ★ | ✔ (★⇒ advance.py 的 in_flight 继续挡住任何 job 再派 ⇒ 零撞车窗口★) | ✔ 同左 |

★**★派活后的存活自证 (★本 job 07:57 实读★)★**: ★**ISS-431 = `hw-lead/sessions/92e7f942-….jsonl` 680,509 B · 末行 ts `2026-11-29T23:57:37Z` (·判据② 末行在动) · 判据③ 产物待观察★** ★
★★**ISS-432 = `mech-lead/sessions/475395cf-….jsonl` 714,714 B · 末行 ts `2026-11-29T23:57:29Z` · ★★判据③ 已见产物: `tmp/iss432/sb_m15/…` + `tmp/iss432/selftest_c3/…` 沙盒证据已落盘★★** ★
★**★⇒ 两条都在飞 (★判据②③ 双过★) ⇒ 本 job 本轮【不再派第二条给同一家 agent】★** ★

★**★★★更新记录 (★本条)★★★ ★**

| 时间 | 谁 | 动作 |
|---|---|---|
| ★**2026-11-30 07:5x** ★ | ★**cron 775d9893 (ARS45 继续执行后继计划)** ★ | ★**实测 04:05:32 gateway reload 批量掐死事件 ⇒ 签收 ISS-428 (交付物齐但台账停在 fixing) ⇒ 续派 ISS-431 + ISS-432 (僵尸回收·status 保持 fixing) ⇒ 新增纪律①③与 childSessionKey≠盘上文件名这条实测 (★判定「活没活」必须按 agent 目录 + mtime 找 transcript★)** ★ |
'''


def main() -> int:
    with open(WL, "r", encoding="utf-8") as f:
        txt = f.read()
    if MARKER in txt:
        print("SKIP: marker 已存在 (幂等)")
        return 0
    bak = WL + ".bak_20261130_0755_cron775d_gateway_reload"
    shutil.copy2(WL, bak)
    with open(WL, "a", encoding="utf-8") as f:
        f.write(BLOCK)
    with open(WL, "r", encoding="utf-8") as f:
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
