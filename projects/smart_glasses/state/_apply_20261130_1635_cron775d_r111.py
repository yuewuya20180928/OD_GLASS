#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cron 775d9893 · 2026-11-30 16:35 · r111
本轮落盘: 决策页追加块 + LESSONS L-54 + CURRENT_TASK 一行 + round log
纪律: 纯追加 (老字一字未删) · CAS 守卫 (前缀 md5 对拍) · 零写板 · 零落表 · 零改闸 · 零挂链 · 未代拍
"""
import hashlib, os, shutil, subprocess, sys, time

ROOT = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
ST = os.path.join(ROOT, "state")
STAMP = time.strftime("%Y%m%d_%H%M")
RUN = "cron775d_r111"

def sha(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def append_only(path, text, tag):
    """纯追加 + CAS: 写盘前记录前缀 md5, 写盘后校验前缀逐字节未变"""
    before_size = os.path.getsize(path)
    before_md5 = sha(path)
    bak = path + ".bak_%s_%s" % (STAMP, RUN)
    shutil.copy2(path, bak)
    with open(path, "r", encoding="utf-8") as f:
        old = f.read()
    new = old + text
    with open(path, "w", encoding="utf-8") as f:
        f.write(new)
    # CAS: 前 N 字节 (= 老文件全长) 必须逐字未变
    with open(path, "rb") as f:
        head = f.read(before_size)
    head_md5 = hashlib.md5(head).hexdigest()
    assert head_md5 == before_md5, "CAS FAIL %s: 前缀被改" % path
    print("  [CAS OK] %s  老 %d B → 新 %d B  前缀 md5 %s 逐字不变" %
          (os.path.basename(path), before_size, os.path.getsize(path), head_md5[:12]))
    print("           备份: %s" % os.path.basename(bak))
    return before_size, before_md5

# ------------------------------------------------------------------
# ① 决策页追加块 (追加-27)
# ------------------------------------------------------------------
PAGER = os.path.join(ROOT, "DECISION_ONE_PAGER_2026-11-22.md")

BLOCK = """

### ★追加-27 · ★★【★本轮 (cron 775d9893 · 2026-11-30 16:13~16:35) 唯一影响老板判断的一条事实: 【一道真红的闸, 它该由在飞的那一单闭, 不许 main 手工擦】★★】★★★

★**本块只写【本轮本机实跑出来的机器读数】· 一件没代拍 · 板面一律不动 (★台账 §T-2 口径★)★**
★**本块由 main (job 775d9893) 落的盘 ★**

| 项 | ★**机器读数 (★本轮本机实跑·零抄任何 agent 报告★)** ★ |
|---|---|
| ★**队列读数** ★ | ★**`state/advance.py --json` = internal **0** / approvals **0** / decisions **40** / waiting **0** (★rc=1 = 「无可派内部活」的正常信号★)** ★ ⇒ ★**internal=0 的真因 = 【三槽被占】不是【队列真空】**: 台账 `fixing` 全量 = ★**3 条 (ISS-440 hw-lead / ISS-441 sw-lead / ISS-442 mech-lead·★兄弟 job `fb67af40` 16:1x 派出★)** ⇒ ★**三份 transcript 在盘且仍在写 (517,321 B / 846,763 B / 837,577 B · 末行时间戳 16:22:42 / 16:22:42 / 16:23:05) ⇒ 产物也在动 (`tmp/iss441/` `tmp/iss442/` `SW/tools/scan_evidence_anchor_drift.py` `SW/tools/check_truth_page_anchor_drift.py` 近 5 分钟内被改) ⇒ ★**三条真在飞 ⇒ 本 job 零派 = 合纪律, 不是偷懒** ★ ★ |
| ★**★★【★本轮唯一的新事实★】★★** ★ | ★**`python3 SW/tools/check_sw_unc45_fw_usage.py` 现在 rc=1** (★本轮本机实跑·非转述★) ⇒ ★**红项逐字: 「❌ T2 逐条判定的自证 — 1 处依据不成立 (前 5 条: #37 LED_G_D: 证据行不含网名/位号 `SW/tools/check_sw_ref_reachability.py:178`)」· 其余 T1/T3/T4/T5/T6 全 ✅** ★ ★**★**⇒ ★★**它已经在【在飞的 ISS-441 的交卷书 §1 第 ⑥ 条】里被逐字列出来了 (★`state/dispatch_briefs/ISS-441_sw_evidence_anchor_drift.md` L54~L62 实读·★该单 16:1x 已派给 sw-lead·仍在飞★) ⇒ ⇒ ★★**main 【不许手工擦这一道闸】(★与在飞单撞车 = 同 agent 两条写会话 = R18★)⇒ ★★它必须由 ISS-441 的【机制修法 + 通用漂移闸】一并闭掉 (★根因是【真相页把会变的文件的行号当成了永久证据】·手改 39 条只是台账, 不是防复发★)** ★ ★ |
| ★**main 15:34~15:41 重锚三闸的独立复核读数 (★本轮本机实跑·不抄 main 的 round log★)** ★ | ★**`check_sw_rename_detect_repair.py`: 裸跑 rc=0 (绿) · `--selftest` rc=1 (★反向用例 **3/7** 通过·4 条失效★)** · ★**`check_sw_rename_detect_coverage.py`: 裸跑 rc=0 (绿) · `--selftest` rc=1 (★反向用例 **9/11** 通过·2 条失效★)** · ★**`check_sw_silent_skip_guard.py`: 裸跑 rc=1 (★剩 22 处真静默跳过·T2 1 条 + T3 20 条★) · `--selftest` rc=0 (末行逐字 `ALL TESTS PASS`·反向 12/12)** ★ ⇒ ★**★那 6 条失效反向用例 (`RT-a`/`RT-b`/`RT-e`/`RT-g` 等) 【已经登记】在 `state/fragments/sw.yaml` L7233 (★`to=main`·★sw-lead 已如实登记, 没代拍★) ⇒ ⇒ 不是没登记的缺口, 是 main 名下的待裁项** ★ ★ |
| ★**板面零变化 (三证)** ★ | ★**`HW/PCB/demo_mainboard.kicad_pcb` md5 `611b869e13518c3c023fb178f91a0075` / size 4,940,213 B / mtime `2026-11-06 07:07:17.362193413` ⇒ ★**24 天逐字节未动** ★ ⇒ ★**G1 仍开, 不许投板** ★ |
| ★**待拍板条数** ★ | ★**40 (★`advance.py --json` 本轮实读·与追加-15/18/19/21/25 记的一致·无漂移★) · 已逾期 **21** 条 · 剩 0 天 1 条 (`boss_optionC_board_shape_layer_decision_20261129`)** ★ |

★**★⇒ 对老板那 4 句的影响 (★事实·不是催·一件没代拍★)★**: ★**零 ⇒ 追加-26 的结论维持: ★★板框第一问 (甲/乙) 仍【不用急着回】, 等结构侧那 8 条座体口径问 (★其中 2 条在老板手上·要同窗口★) 落定后再一起拍★★** ★
★**★⇒ 对「剩 0 天」那一条 (`boss_optionC_board_shape_layer_decision_20261129` = C1 加宽 / C2 加内层 / C3 SoM 下移 / C4 分级放行) 的影响 (★事实★)★**: ★**C1 / C2 / C3 三条本轮无新变化 (★前轮已实测判死·复核成立★) ⇒ 只剩 C4** ★ · ★**C4 这边本轮无新变化: 板侧动作清单仍齐 (ISS-437) + 桶值表已落 (ISS-437) + 几何版本戳机制已签收 (ISS-434) ⇒ ★★C4 的【内容】齐了, 差的是【前置】= 结构侧 8 条座体口径问 + 板框第一问 (★同一窗口★) ⇒ ★★这两件都不在 main 手上 ⇒ 等老板回** ★ ★
★**★⇒ 本块不新增任何拍板项·不改任何建议默认值方向·不代拍** ★ ★
★**★附: 本块落的当刻闭环闸自证 (★`python3 state/check_boss_decision_onepager_closure.py` ⇒ rc=0 ★全绿★·本轮本机实跑★)★**:
★**T0 口径同源 (复刻 40 / advance 40) · T1 覆盖 (面上可见 40/40 · 缺无) · T2 闭环 (模拟后仍挂 0 条) · T3b 可回 (页上指示 1 条 · 可回 1 · 缺无) · T3 可回 (查不到 0 条) · T0b 一致 (不一致 0 条) · 板 md5 前后一致 (611b869e… ⇒ 611b869e…) · 挂链声明 vs 实际一致** ★
"""

print("① 决策页追加块")
append_only(PAGER, BLOCK, "pager")

# ------------------------------------------------------------------
# ② LESSONS.md · L-54
# ------------------------------------------------------------------
LESS = os.path.join(ST, "LESSONS.md")

L54 = """

## ★L-54 · ★★【★判「活人在不在飞」的 transcript 路径必须用【绝对路径】—— 用相对路径会把三个活人判成空壳★】★★
★★**实测 (★2026-11-30 16:2x, cron 775d9893 本机实跑·★自曝·★)★**: ★
★★ ★**本轮要判「兄弟 job 16:1x 派出的三条 (ISS-440/441/442) 是不是真在飞」⇒ 按 `state/ZOMBIE_FIXING_WATCHLIST.md` 的【三与判据】
★★ ★**第①条「transcript 文件在盘」, 我写的是**: `f="agents/main/sessions/$sid.jsonl"; [ -f "$f" ]` ⇒ ★★**工作目录是 `~/.openclaw/workspace` ⇒ 那个相对路径根本不存在 ⇒ 三条全部报「不在盘 ⇒ 空壳」** ★ ★
★★ ★**⇒ 差一步就要做出一个【危险结论】**: 「三条是空壳 ⇒ 可以重派」⇒ ★★**而重派 = 同 agent 两条写会话 = R18 (分片合并丢 12%~38%·实测过) + 覆盖同名交卷页 = 交卷内容丢一次** ★ ★
★★ ★**正确路径是绝对路径** `~/.openclaw/agents/<agent>/sessions/<sid>.jsonl` (★注意是 `~/.openclaw/agents/…`, 不是 `~/.openclaw/workspace/agents/…`★) ⇒ 用绝对路径实测三条**全在盘**: 517,321 B / 846,763 B / 837,577 B, 末行时间戳 16:22:42 / 16:22:42 / 16:23:05 ⇒ **三条真在飞** ⇒ 本 job 零派 ★ ★
★★ ★**★⇒ 纪律★**: ★
★★ ★**① 判「空壳」只允许用绝对路径** (★相对路径的「不存在」是【路径写错的产物】, 不是【文件不存在的证据】★) ⇒ ★**凡是要据此做出「可以重派」这种不可逆动作, 必须先绝对路径复核一遍** ★
★★ ★**② 「不在盘」这种否定读数, 必须有【第二个独立读数】交叉印证** (★本轮就是靠「产物在动」救回来的: `tmp/iss441/` `tmp/iss442/` `SW/tools/scan_evidence_anchor_drift.py` 近 5 分钟内被改 ⇒ 有人在干活★) ⇒ ★**这是「三与判据」的第三种用法: 否定读数 (不在盘/已死) 比肯定读数 (在盘/在写) 更危险, 因为它直接触发重派** ★
★★ ★**③ 与 L-19/L-44 合看**: ★**「已死 / 空壳 / 不在盘」三类结论 ⇒ 一律不许只凭单一读数下 ⇒ 每一条都必须是【盘上产物 + 会话末行时间戳】双证** ★ ★
"""

print("② LESSONS.md L-54")
append_only(LESS, L54, "lessons")

# ------------------------------------------------------------------
# ③ CURRENT_TASK.md 一行
# ------------------------------------------------------------------
CT = os.path.join(ST, "CURRENT_TASK.md")

CTLINE = """
★★【本 job · cron 775d9893 · 2026-11-30 16:13~16:35 r111 · 本轮口径 (★追加式·老字一字未删★)】★★ ★**`state/advance.py --json` = internal **0** / approvals **0** / decisions **40** / waiting **0** (★rc=1 = 「无可派内部活」的正常信号★) ⇒ 本轮 **派 0 条 · 签 0 条 · 一条新发现 + 一条新铁律** ★ ⇒ ★**① 【派 0 条 · 真因 = 三槽被占 (不是队列真空)】** ★**台账 `fixing` = **3 条** (ISS-440 hw-lead / ISS-441 sw-lead / ISS-442 mech-lead·★兄弟 job `fb67af40` 16:1x 派出★) ⇒ ★**三份 transcript 在盘且仍在写 (517,321 B / 846,763 B / 837,577 B · 末行 ts 16:22:42 / 16:22:42 / 16:23:05) + 产物在动 (`tmp/iss441/` `tmp/iss442/` `SW/tools/scan_evidence_anchor_drift.py` `SW/tools/check_truth_page_anchor_drift.py`) ⇒ 三条真在飞 ⇒ ★**一个 agent 同时只允许一个写会话 ⇒ 本 job 零派 = 合纪律** ★ ⇒ ★**且「开新单」是兄弟 job 的地界 (L-37/L-46) ⇒ 本 job 既不派也不开单** ★ ★★**② 【★本轮新发现 = 一道真红的闸, 该由在飞的那一单闭, 不许 main 手工擦★】** ★**`python3 SW/tools/check_sw_unc45_fw_usage.py` rc=1 (★本轮本机实跑★) ⇒ 红项逐字「❌ T2 — 1 处依据不成立 (#37 LED_G_D: 证据行不含网名/位号 `SW/tools/check_sw_ref_reachability.py:178`)」· T1/T3/T4/T5/T6 全 ✅ ⇒ ★**main 15:34~15:41 重锚的是三道【改名漂移】闸, 不含这一道 ⇒ 这条红是【新增】的** ★ ⇒ ★**★它已在【在飞的 ISS-441 交卷书 §1 第 ⑥ 条】里被逐字列出 (`state/dispatch_briefs/ISS-441_sw_evidence_anchor_drift.md` L54~L62 实读) ⇒ ⇒ ★★**main 不许手工擦 (与在飞单撞车 = R18) ⇒ 必须由 ISS-441 的【机制修法 + 通用漂移闸】一并闭掉 (根因 = 真相页把会变的文件的行号当成了永久证据·手改 39 条只是台账不是防复发)** ★ ★ ★★**③ 【main 重锚三闸的独立复核读数 (不抄 main 的 round log)】** ★**repair 裸跑 rc=0 / selftest rc=1 (反向 **3/7**) · coverage 裸跑 rc=0 / selftest rc=1 (反向 **9/11**) · silent_skip_guard 裸跑 rc=1 (剩 **22** 处真静默跳过) / selftest rc=0 (12/12 `ALL TESTS PASS`) ⇒ ★**那 6 条失效反向用例已登记在 `state/fragments/sw.yaml` L7233 (to=main·sw-lead 如实登记没代拍) ⇒ 不是没登记的缺口** ★ ★★**④ 【核验 5 连本轮实测 rc】** ★**merge **0** (产出 1028 · 阻塞 43 高危 33 · 未闭合需求 546 · 冲突 0) · gate_check **0** (★**Q1 18/18** · 缺口 3 条 = 三家「等另一个总工」·★**零新红**★) · issue_check **1** (★违规 **24** 条·★**全是既有逾期老账·本轮零新增**★) · stage_gate **1** (★当前 **G1** · 还差 **1** 项 = PCB 布线 unconnected 45→0 (DRC 0 已达标) · **G1a 还差 2 条** G1a-4 / G1a-8★) · daily_check **3** (★异常 3 条: 问题闭环门 24 / `check_pcb_nets` rc=1 / `chain_gate` rc=1 ⇒ ★**后两条就是板那一趟本体·不许单独擦**★) ⇒ ★**另: 闭环闸 `check_boss_decision_onepager_closure.py` rc=0 (T0~T3b 全绿)** ★ ⇒ ★**板面零变化 (三证)**: `611b869e13518c3c023fb178f91a0075` / 4,940,213 B / `2026-11-06 07:07:17.362193413` ⇒ ★**24 天逐字节未动 ⇒ G1 仍开, 不许投板** ★ ⇒ ★**巡检两红逐条实读**: `check_pcb_nets` (★须走 `state/pcbnew_py.sh`·直跑报 `ModuleNotFoundError: pcbnew`★) ⇒ 判决逐字「❌ 不通过 —— 板子与网表**不等价** ⇒ 板子不能下单」· `chain_gate` ⇒ 2 个环节没过 (⑤ 投产资料包: 投产包比原理图旧 ⇒ 投板用的是旧板的 Gerber + `doc/sch_src/` 与 `HW/PCB/` 不一一对应 11 个) ★ ★★**⑤ 【C 段 40 条 · 一页 40/40 全覆盖 (闭环闸 T1/T2 逐条验过) ⇒ 零新增拍板项 · 零改建议默认值方向 · 一件没代拍 ⇒ 老板这一轮不用做任何新决定】** ★★**⑥ 【落盘 6 件】**: 落盘脚本 (新) + `DECISION_ONE_PAGER_2026-11-22.md` (★追加-27·CAS 前缀 md5 逐字不变★) + `state/LESSONS.md` (★+L-54★) + `state/CURRENT_TASK.md` (★本行·CAS★) + 本 round log + `PROGRESS_SNAPSHOT.md` (★本地快照 rc=0 @16:23★) ⇒ ★**零外发 · 零写板 · 零落表 · 零改既有闸判据 · 零改既有页面正文 (只追加) · 零挂链 · 零写别的 agent 的分片 · 未代老板拍板 · 不改 PROJECT_TRACKER §0** ★ ⇒ ★**GitHub: 本 job 不推 (★由 5 小时同步 job 负责·上次推送 15:38★) ⇒ 只落本地快照** ★ ★ ⇒ ★★**【下一轮 (16:4x 那趟) 盯】** ★**① ISS-440/441/442 交卷 ⇒ main 独立复核签字 (★查杀点: 新闸 `--selftest` 末行 `ALL TESTS PASS` + 裸跑 rc 口径 (★这三条的裸跑【都该红】: 440 臂板 rc=1 / 441 现状 39 条漂 rc=1 / 442 现状差集 rc=1 ⇒ **红的是现状不是闸坏了**★) + 交卷页在盘 + 分片命中 ≥5 + 板三证未动 + merge rc=0 + gate_check rc=0·Q1 18/18★)** ★ **② ISS-441 重点核【有没有只交「39 条手改建议」而没交【机制修法 + 通用闸】】⇒ 根因是锚的机制错了, 手改只是台账, 通用闸才是防复发 ⇒ 这一格含糊 ⇒ 下一轮退回** ★ **③ ISS-442 重点核【跨域差集闸的【豁免名单】是不是空壳】⇒ 必须登记制 + 可审计, 不许「全都豁免」糊过去** ★ **④ ★★`check_sw_unc45_fw_usage.py` rc=1 这条真红 ⇒ 【不许 main 手工擦】(★与在飞的 ISS-441 撞★) ⇒ 要么并进 ISS-441 的交卷一并闭, 要么等它交卷后由 main 按其机制修法闭 ★** ★ **⑤ 巡检那 2 条红 = 板那一趟本体 · 不许单独擦** ★ **⑥ 板框第一问 (甲/乙) 仍未答 = 最要紧的一句 ⇒ 与结构侧那 8 条座体口径问同窗口拍 (★结构件开模下单后不可回头★)** ★ **⑦ 本 job 不发任何信** ★ **⑧ ★★新铁律 (L-54): 判「活人在不在飞」的 transcript 路径必须用【绝对路径】`~/.openclaw/agents/<agent>/sessions/<sid>.jsonl` ⇒ 本轮用相对路径把三个活人误判成「空壳」, 差一步就要重派 ⇒ 否定读数必须双证 (盘上产物 + 会话末行时间戳) ⇒ 不可逆动作 (重派) 前必须绝对路径复核** ★ ★
"""

print("③ CURRENT_TASK.md 一行")
append_only(CT, CTLINE, "ct")

print("DONE")
