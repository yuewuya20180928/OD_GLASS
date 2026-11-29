#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""追加 L-43 (LESSONS.md) + ZOMBIE_FIXING_WATCHLIST 状态更新 · 2026-11-30 03:3x · cron 775d9893

纪律: 只追加 · 老字一字未删 · 幂等 (marker 已存在 ⇒ 退出)
"""
import os, shutil, sys

ROOT = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
LESSONS = os.path.join(ROOT, "state/LESSONS.md")
ZOMBIE = os.path.join(ROOT, "state/ZOMBIE_FIXING_WATCHLIST.md")

L43_MARK = "## ★L-43 · ★★"
Z43_MARK = "## ★★条目 4 · ★★2026-11-30 03:3x 一批 fixing 单的实时态"

L43 = r'''

## ★L-43 · ★★【拍板面有【覆盖闸】但【没有时效闸】⇒ 老板看到的那一页会【静默过期】⇒ 每次签收后必须追加一个【带时间的追加块】并写明【取代关系】】 ★★
★★**实测 (★2026-11-30 03:2x, cron 775d9893 本 job 现场·★不是抄任何 agent 报告★)★**: ★**本轮本机实跑 `state/check_boss_decision_onepager_closure.py` ⇒ rc=0 ★全绿★ (T0 同源 / T1 覆盖 40/40 / T2 闭环 / T3b 可回 1/1 / T3 可回 / T0b / 板 md5 一致 / 挂链一致) ——
★★ ★★但同一时刻, 老板要看的【optionC 选项状态表】在页面上写的是「C2 = 🔄 唯一还在算的板形杠杆」 (★追加-10 · 02:1x 写的★),
★★ 而 C2 的判决 (★ISS-429 · 结构侧零窗口★) 早在 ★**03:1x 就被 main 签收落地了** ⇒ ⇒ ★★**页面的【覆盖】是新的, 页面的【内容】已经过期了约 1 小时,
★★ ★★而这一小时内闭环闸一直全绿** ★ ★**
★★**★⇒ 根因: 闭环闸那几格验的全是【结构】, 不是【时效】★**: ★**T1 验「每条待拍板 key 都在页上的表格行里」(★覆盖★) · T2 验「老板答完面上看得见的就归零」(★闭环★) · T3b 验「页上指示回的那个 key 工具认得」(★可回★) ⇒ ★★**三格都不问「页上写的那个判决, 还是不是最新判决」** ★★ ⇒ ★★**⇒ 覆盖 ≠ 新鲜 ⇒ 全绿 ≠ 可拍** ★ ★
★★**★⇒ 纪律 (★本轮实跑有效★)★**: ★**① 老板看的面 = 一页纸 ⇒ 任何【选项/代价/状态】的收敛都必须【回写到那一页】, 不能只落在台账/分片/交卷页里** ★★ ——
★★ ★★(★本例: C2 死了这件事, 在 `issue_log.yaml` 与 `HANDOFF/` 里都是最新的, 只有老板那一页还是 02:1x 的旧状态★) ★★
★★ ★★② 回写方式是【追加块 + 时间戳 + 逐条出处】, 不是就地改老字 (★老字一字未删是铁律★) ⇒ ★★**老字会留着, 所以【取代关系必须写明】(★本轮写的是「追加-14 这一栏取代追加-7 第 2 句那一栏」★)** ★★
★★ ★★③ 追加完必须【立刻复跑闭环闸】⇒ 证明这次追加没把【覆盖/闭环/可回】三格搞坏 (★本轮复跑 rc=0 全绿★) ⇒ ★★**新增内容也必须过老闸** ★ ★
★★ ★★④ 「建议默认值」可以由 main 改 (★它是建议不是决定★), 但★**必须标明改的是哪一栏** ⇒ ★★否则老板手上两份默认值并存, 他不知道该回哪个** ★ ★
★★**★⇒ 与 L-38 / L-40 / L-42 合看 (★共性补一句★)★**: ★**L-38 = 被当作事实依据的东西必须现跑现算 · L-40 = 闸红先验真伪, 放宽必配反向用例 · L-42 = 有两处必须同步的东西必须有一条机器闸直接对拍 ⇒ ⇒ ★★【共性 = 【闸只验它被设计去验的那几格 ⇒ 它【看不见】的那几格就会静默坏掉 ⇒ ⇒ 【闸全绿】是【它管的那几格绿】, 不是【整个东西绿】 ⇒ ⇒ 【闸外的东西】必须由人/AI 定期现读现算, 并把结论【落回闸管的那个面】★★** ★ ★
★★**★⇒ 一句话通则 ★★**: ★**★「闸绿」只能证明【结构没坏】, 证明不了【内容没过期】⇒ 凡是【内容会随判决收敛而变】的面 (★选项集 / 代价表 / 清单★), 都必须配一条【时效纪律】: 每次收敛追加一个带时间戳的块 + 写明取代关系 + 追加后复跑老闸 ★★** ★ ★
'''

Z43 = r'''

---

## ★★条目 4 · ★★2026-11-30 03:3x 一批 fixing 单的实时态 (★cron 775d9893 实测·零抄任何 agent 报告★)★★

★**本条是【条目 3】的后续状态更新 (★不是新僵尸·★老条目一字未删★)★**

| ISS | agent | 本 job 上一趟派的会话 | 终态 / 末行 | 判据③ 产物 | ★**判决 (03:2x 实测)** ★ |
|---|---|---|---|---|---|
| **ISS-428** | sw-lead | ★`e11fd6b3-b29d-4872-8919-1a1a70024e14` (★cont1 · 03:02:47 起·★`runTimeoutSeconds=7200`★) ★ | ★**status = `running`** ★ · ★**transcript 末行 03:19:51 仍在写** ★ (★1,193,277 B·在盘★) | ★**在写 (真相页/闸/交卷三件在途)** ★ | ★**在飞 ⇒ 不碰** ★ ⇒ ★**本轮零派** ★ |
| **ISS-429** | mech-lead | ★`37ca537e-d5c7-48d8-ba97-2a86e7af0d9d` (★cont1·02:4x 派★) ★ | ★**status = `done`** ★ (★02:49:59 结束·runtime 497 s·★没再被掐★) | ★**交卷三件已落** ★ | ★**main 03:1x 已签收** ★ ⇒ ★**台账 fixing → verified** ★ ⇒ ★**本 job 无需回收** ★ |
| **ISS-430** | hw-lead | ★`2102e02a-1fb5-4663-b745-e62223784346` | ★**status = `done`** ★ | 交卷三件已落 | ★**main 03:1x 已签收** ★ ⇒ ★**台账 verified** ★ |

★**⇒ 03:2x 实测: 全项目 `status=fixing` 只剩 ISS-428 一条, 且它在飞 ⇒ ⇒ 本 job 本轮【零派】(不是漏派, 是正确处置)★**
★**⇒ 且 `advance.py --json` 的 `internal` 段 = 0 (★只列 status=open 且 owner ∈ {hw-lead, sw-lead, mech-lead}★) ⇒ ★**16 条 open 全部 owner=main/boss ⇒ 不在本 job 的派活口径内** ★**
★**⇒ 上面的 16 条 open 里有 10 条是 main 单 (★`task_brief` 为空的老账·不新开·不代拍·不代写★) ★**

★**★⇒ 记一条【本 job 的边界】★**: ★**零派 ≠ 什么都没做** ⇒ ★**本 job 在 `internal=0` 的轮次仍要落三样: ① 僵尸三与判据实测 (★证明不是漏派★) ② 拍板面的时效回写 (★见 L-43★) ③ 巡检 + 本地快照** ★ ★
'''

def append_once(path, marker, text, bak_suffix):
    with open(path, "r", encoding="utf-8") as f:
        old = f.read()
    if marker in old:
        print("SKIP (幂等): %s" % os.path.basename(path))
        return False
    shutil.copy2(path, path + bak_suffix)
    with open(path, "a", encoding="utf-8") as f:
        f.write(text)
    with open(path, "r", encoding="utf-8") as f:
        new = f.read()
    assert marker in new, "marker 未落盘"
    assert new.startswith(old[:old.rfind("\n")]) or old in new, "老字被破坏"
    print("OK: %s += %d 字节" % (os.path.basename(path), len(text.encode("utf-8"))))
    return True


def main():
    append_once(LESSONS, L43_MARK, L43, ".bak_20261130_0330_cron775d_l43")
    append_once(ZOMBIE, Z43_MARK, Z43, ".bak_20261130_0330_cron775d_z43")
    return 0


if __name__ == "__main__":
    sys.exit(main())
