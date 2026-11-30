#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
    "★_apply_20261130_1110_main_sign_iss434_436.py★
================================================================================
★main (ARS45 项目总工) · webchat 会话 · 2026-11-30 11:10
★【签收 ISS-434 (sw-lead · C4 表几何版本戳机制) + ISS-436 (mech-lead · MECH 25 件验收清单补牙齿)★】

★★【★★ ISS-434 签收依据 (★本机实跑, 零抄任何 agent 报告★)★★】★★
★★ ★**① 新闸 `SW/tools/check_c4_geometry_version.py --selftest` rc=0** ⇒ ★**末行逐字 `ALL TESTS PASS`** ★
★★ ★**   (★反向用例 a~j 十条: 含「注入假戳 000000000000 ⇒ 抓到 5 行」+「注入异形 64 位 bbbb… ⇒ 抓到」
★★ ★**   + 「板 md5 偏离基线 ⇒ T5 红」+ 「写到项目盘外 ⇒ T5 红」+ 「沙盒副本板 ⇒ T5 红」★
★★ ★**   + 「本闸被挂进 gate_check.py ⇒ T5 红」★)★** ★
★★ ★**② 同闸裸跑 rc=1** ⇒ ★**T3/T4/T5 ✅ / T1/T2 ❌** ★
★★ ★**   ⇒ T1 = 「45/45 行缺 `geometry_version`」· T2 = 「逐行 vs 现算指纹: 45 行对不上 (全空)」
★★ ★**   ⇒ ★**红的是现状 (权威表还没加戳), 不是闸坏了** ★
★★ ★**   (★闸自己的动作栏逐字: 「跑一次生成器 ⇒ 本闸即转绿」★)★** ★
★★ ★**③ ★★main 自己复算的数 (★不用交卷页的数★)★★**: ★**真相页机器块 `actions` 口径无关, 但
★★ ★**   main 自己 diff 了【改前基线 vs 改后现算】两份 JSON ⇒ 「45 行既有字段差异数 = 0 处」★
★★ ★**   ⇒ 新增字段仅 `geometry_version` 一个 · 桶分布 前后逐字 = 可布 17 / 不可布 24 / 不可判 4 ·
★★ ★**   `c4_disposition` 前后都 45/45 全空 ⇒ ★**加戳没动任何桶值、没代拍** ★** ★
★★ ★**④ ★★main 自己 diff 的生成器改动 (★用 ISS-428 签收时的基线副本 `f8452c87…` 逐行 diff★)★★** ★
★★ ★**   ⇒ 改动 = ★**12 行 (6 加 6 删)** ★ ⇒ 逐字只有 3 处: ①`import gen_geometry_version as _geo`
★★ ★**   ②`geo_version = _geo.geometry_version_of(p(BOARD_PCB))["geometry_version"]`
★★ ★**   ③`rec["geometry_version"] = geo_version` ⇒ ★**既有判据逻辑 0 处改动** ★** ★
★★ ★**⑤ ★★main 自己复算的「板 md5 不能当几何戳」那条机器证据★**: ★**ISS-434 的接口取值
★★ ★**   `c4_geometry_version_arm_boards` 逐字 = 「三块臂板同戳 `375ef857…` (三块 md5 各异)」
★★ ★**   ⇒ ★**同版几何的三块臂板 md5 三个各不相同而指纹逐字相同 ⇒ 板 md5 确实不能当版本戳** ★** ★
★★ ★**⑥ 交付物 md5 main 本机实算 (★与交卷页登记【md5】逐字一致★)**: ★**真相页 39,293 B
★★ ★**   `cb611899…` · 新生成器 `SW/tools/gen_geometry_version.py` · 新闸 35,572 B `1301ba73…` ·
★★ ★**   交卷页 40,195 B · 被改的表生成器 39,820 B `419d7db1…`** ★
★★ ★**   (★★两处【字节数登记不准】(★md5 全部对得上★): 真相页交卷页写 37,765 B (★实际 39,293 B·差 1,528 B
★★ ★**   = 交卷后追加的 §8 一页速查★) · 表生成器写 39,940 B (★实际 39,820 B·差 120 B★)
★★ ★**   ⇒ ★**登记瑕疵·不影响交付物实质·如实登记在此**★)★** ★
★★ ★**⑦ 交卷页 B1~B6 六块齐全** (★grep `^## ` ⇒ B1 结论摘要 / B2 验收标准自评 / B3 证据分级 /
★★ ★**   B4 接口取值声明 / B5 未决项与卡点 / B6 自证复现命令 —— 6 块全中★) ·
★★ ★**   占位符扫描命中 2 处 = 交卷页里那两条【扫描命令原文】本身 (★不是真占位符★)** ★
★★ ★**⑧ 分片 (★main 逐 key 实读, 不是按前缀猜★)★**: ★**`sw.yaml` 里交卷页 §B4-1 声明的 7 条
★★ ★**   interface_claims (★key = `c4_geometry_version_*` 5 条 + `c4_bucket_baseline_distribution`
★★ ★**   + `c4_geometry_version_net_name_policy` + `c4_geometry_version_gate_status`★)
★★ ★**   ⇒ ★**7/7 逐条实落在盘·value 与交卷页表逐字一致**★** (★★注: main 起初按 `iss434` 前缀搜
★★ ★**   ⇒ 误判「0 条」⇒ 改按 key 逐条实读才核出 7/7 ⇒ ★**这是 main 自己的一次误判·已自我订正**★)★** ★
★★ ★**   + artifacts 7 条 (含交卷页 + `logs/iss434/` 留证目录) · needs_from 3 条 (★全 `to=main`★) ·
★★ ★**   open_questions 2 条 (★全 `to=main`★) ⇒ ★**一件没代拍** ★
★★ ★**⑨ 零挂链**: ★**`grep -c check_c4_geometry_version state/gate_check.py` = 0** ★
★★ ★**⑩ 板三证签收前后一致**: ★**md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 /
★★ ★**   mtime `2026-11-06 07:07:17.362193413` (★24 天未动★) · 网表 `6aee500e…` · 脚表
★★ ★**   `9174309d…` · BOM `5b999399…` 三 md5 逐字未变 ⇒ 零落表 ⇒ 零写板** ★
★★ ★**⑪ ★★【main 本轮查出的一个真问题, 已当场修掉 (★自曝★)★★】★: ★**ISS-434 的新真相页
★★ ★**   `SW/BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md` (ISS-433 交的) 逐条讨论了 `LED_G` (7 处) /
★★ ★**   `ID_DETECT_0` (1 处) / `ID_DETECT_1` (2 处) ⇒ 它是【分析产物】不是【固件引用】⇒
★★ ★**   但它不在 ISS-427 闸的扫描排除集里 ⇒ ⇒ ★**把分析产物当成固件引用 ⇒ T5 假红** ⇒
★★ ★**   ⇒ `check_sw_unc45_unjudgeable_closure.py` 在 ISS-428 签收时 (07:5x) 是 rc=0 全绿,
★★ ★**   08:36 之后变成 rc=1 (T1~T4/T6 全绿·只有 T5 红) ⇒ ★**是一道【已签收的闸】被后来的
★★ ★**   分析产物打红** ⇒ ⇒ main 10:47 在【产生点】修: ★**只往 `SELF_PRODUCED` 加 4 件
★★ ★**   (ISS-433/434 的真相页 + 新闸) + 注释·判据逻辑 T1~T6 一字未动** ★
★★ ★**   ⇒ ★**修后裸跑 rc=0 + `--selftest` rc=0 末行 `ALL TESTS PASS` + 反向证据 (沙盒少登记
★★ ★**   1 件 ⇒ T5 必红) + 板三证/三表未变** ⇒ ★**假红已消除, 且已签收的闸恢复绿** ★** ★
★★ ★**⑫ ★★【main 自己的一次误操作, 已当场回滚 (★自曝★)★★】★: ★**main 10:42 为复核 ISS-434 裸跑了
★★ ★**   `python3 SW/tools/build_c4_bucket_table.py` (★无 `--out-dir`★) ⇒ ★**该生成器默认就落在
★★ ★**   `logs/iss428/` ⇒ ⇒ 它把 ISS-428 已签收的机器产物覆盖了** (★json 81,766 B `e44a1db4…`
★★ ★**   ⇒ 85,861 B `bd14bb16…`★) ⇒ ★**而 ISS-434 交卷页 §B2-4 逐字写的是「落表 = 跑一次
★★ ★**   `--out-dir logs/iss428` ⇒ ★**由 main 拍**」⇒ ⇒ main 那次【不是拍板, 是副作用】★** ★
★★ ★**   ⇒ ★**main 11:00 已回滚: 三个产物逐字回到 ISS-428 签收登记值 (回滚源 = ISS-434 自己留的
★★ ★**   `tmp/iss434/rerun_baseline/` ⇒ md5 实算 = `e44a1db4…` = 签收值★) + 两道旧闸仍绿 +
★★ ★**   板三证/三表未变 ⇒ ⇒ 【台账与盘上重新一致】** ★** ★
★★ ★**   (★★另附一条判断: 「给权威表加几何戳」这件事本身【该不该现在做】是 main 的地界 ⇒
★★ ★**   ISS-433 实测: 老板认哪一版几何 (甲/乙) 至今未拍 ⇒ 若拍乙 ⇒ 整块板换框 ⇒ 45 条全部作废
★★ ★**   ⇒ ⇒ 【在甲/乙未拍之前给权威表盖几何戳 = 提前把一个未定的选择固化进已签收件】
★★ ★**   ⇒ ⇒ main 本轮【不落表】· 保持 ISS-428 签收时的字面值 · 等那一问**★)★** ★
★★ ★**⑬ ★★【ISS-434 的落表动作本轮【没做】, 是 main 明确不做的决定, 不是漏做★】★: ★**闸的
★★ ★**   动作栏写「跑一次生成器 ⇒ 转绿」⇒ 但该动作 = 给已签收的权威表加一列 ⇒ ★**归 main 拍**★
★★ ★**   ⇒ main 11:00 决定【暂不落表】(★理由见 ⑫ 末段★) ⇒ ⇒ ★**新闸继续红在 T1/T2 = 现状红,
★★ ★**   这是【如实】的状态, 不是遗留缺陷** ★ ★
★★ ★**⑭ 一件没代拍**: ★**5 条问句全登记 needs_from(to=main) · 「C4 表的桶值按哪一版几何算」=
★★ ★**   老板的事 (甲/乙未拍 ⇒ 现在无解) · 新闸挂不挂 = main 地界 · ISS-372 §1 清单登记 = 待裁** ★
★★ ★**⑮ 交卷页自己报的第二个 open_question**: ★**真相页第 332 行有 1 处板 md5 字面量 ⇒
★★ ★**   `SW/tools/check_sw_board_md5_rebase_readiness.py` 的 H1 会【多红 1 条】⇒ ★**main 实跑
★★ ★**   该闸 rc=1 (★H1 + H4 各红★) ⇒ ★**但该闸【开工前就已经是红的】(★H1 7 条 + H4 1 条,
★★ ★**   全部来自 ISS-433 / ISS-427 的既有文件★) + ★**不在门禁链里** (`grep -c` = 0)⇒
★★ ★**   ⇒ 本单【没有把一道红闸变得更红】· agent 已主动把真相页里的板 md5 字面量从 4 处减到 1 处
★★ ★**   + 两个新建 .py 里零字面量 ⇒ 不给 H4「类A 检测」添新债** ★ ★
★★
★★【★★ ISS-436 签收依据 (★本机实跑, 零抄任何 agent 报告★)★★】★★
★★ ★**① 这是【半交卷僵尸】的补交**: ★**上一趟 (session `b517ac10` · mech-lead) 09:54:47 死于
★★ ★**   `timeout` ⇒ 真相页 + 新闸已在盘但交卷页缺 ⇒ main 10:35 续派 cont1 (★status 保持 fixing·
★★ ★**   runTimeoutSeconds=7200·零撞车窗口★) ⇒ ★**本趟只补交卷页 + 留证 + 分片, 真相页与新闸
★★ ★**   一字未重做 (★md5 与上一趟盘上的完全一致★)** ★** ★
★★ ★**② 新闸 `MECH/check_onepass_acceptance_teeth_fix.py --selftest` rc=0** ⇒ ★**末行逐字
★★ ★**   `ALL TESTS PASS` · 反向用例 8/8 通过** (★含 RT-4「包装闸分得清红/绿·读不到判决
★★ ★**   fail-closed 判红」+ RT-6「受保护脚本 md5 被改 ⇒ T5 判红」+ RT-7「跑前跑后 md5 不一致
★★ ★**   ⇒ T5 判红」★) · ★**裸跑 rc=1 ⇒ 末段逐字 `★判决: ★红★ ⇒ 现状有问题 ⇒ 红的项: T1, T2, T3`
★★ ★**   + 「★红的是【现状】, 不是闸坏了★」** ★
★★ ★**③ 交付物 md5 main 本机实算**: ★**交卷页 53,376 B `b6e5f0ba…` · 真相页 60,919 B
★★ ★**   `f6059121…` (★与上一趟盘上的逐字一致·证明没重做★) · 新闸 44,522 B `a8ef4d54…` (★同上★)★** ★
★★ ★**④ `logs/iss436/` 落 14 件留证** (★00_pre_run_baseline / 01_selftest(+rc) / 02_bare_run(+rc) /
★★ ★**   03_merge(+rc) / 04_gate_check(+rc) / 05_four_scripts_stdout / 06_post_run_baseline /
★★ ★**   07_coverage_25 / 08_mech_ref_reachability / 09_final_summary★) ⇒ ★**沙盒证据在
★★ ★**   `tmp/iss436/` 不算留证, 读数另存到 `logs/iss436/` 这一条已兑现** ★** ★
★★ ★**⑤ 板三证 + 三表 md5 跑前=跑后=跑完闸后逐字相同** (★板 `611b869e…` / 4940213 /
★★ ★**   `2026-11-06 07:07:17.362193413` · 三表 `6aee500e…`/`9174309d…`/`5b999399…`★) ·
★★ ★**   4 个受保护脚本 md5 亦逐字未变 · 零挂链 (`grep -c` = 0) · `state/issue_log.yaml` 一个字节没碰** ★
★★ ★**⑥ 分片 (★main 逐 key 实读★)**: ★**`mech.yaml` 命中 `iss436` ⇒ artifacts 4 条 + interface_claims
★★ ★**   5 条 + needs_from 8 条 (★`iss436_q1`~`iss436_q8`·全 `to=main`★) + open_questions 1 条** ★
★★ ★**⑦ ★★[agent 一处与派活书字面不符, 但它是对的 —— main 采纳它的判法★]★**: ★**派活书写
★★ ★**   「`waiting_on=main`」⇒ 而 mech-lead 落成 ★**`to=main` + `waiting_on=agent`** ★
★★ ★**   ⇒ ★**main 实读 `state/merge.py` L310/L324 逐字核实了它的理由**: ★**L310 注释逐字
★★ ★**   「waiting_on: agent(等另一个总工) | boss | vendor | jbd(等外部)」+ L324 判据
★★ ★**   `"waiting_external" if waiting_on != "agent" else "pending"` ⇒ ⇒ 写 `waiting_on=main`
★★ ★**   会被判成「等外部」⇒ 这 8 条会落进「等外部(老板/原厂/JBD, 不算谁的锅)」桶 ⇒
★★ ★**   反过来让 main 看着像在等外部 —— 而等的人正是 main 自己** ⇒ ★**落 `agent` 才是对的** ★
★★ ★**   ⇒ ★**这是 agent 改对了 main 派活书里的一个缺陷 (★派活书把 `waiting_on` 的取值域写错了★)**
★★ ★**   ⇒ main 采纳 agent 的判法, 并在此登记 (★派活书那一格是 main 写错的·不是 agent 跑偏★)** ★
★★ ★**⑧ 本单的实测结论 (进台账·供「板那一趟」用★)★**: ★**MECH 侧 25 件验收清单里真正
★★ ★**   「有牙齿」的只有 12 件 (★M-01 / M-05 / M-05b / M-06~M-14 / M-17★) ⇒ ★**4 件恒真断言
★★ ★**   (M-03 / M-04 / M-09 / M-15 ⇒ `main()` 默认路径判决可达 rc 集合 = `{0}` ⇒ 期望 `rc=0`
★★ ★**   永远绿) + 1 件断言缺失 (M-02) + 1 件期望值漂移 (M-16 ⇒ 清单写 41/41 · 实跑 52/52) +
★★ ★**   7 件无机器判据 (M-18~M-24 ⇒ §3-2 表头本就没有「验收判据」列) ⇒ ⇒ 「板那一趟」的
★★ ★**   验收清单目前【不能当关卡用】⇒ 要先补牙齿再开板** ★** ★
★★ ★**   (★其中 M-09 / M-15 【现在就是红的】—— `board_port_opening_s6_check.py` stdout 印
★★ ★**   「盖板内腔: 4.10 (需 ≥4.50) ⇒ ❌ 判红」+ `jd_y0_feasibility.py` 印「2.5 余量 −12.77mm」
★★ ★**   ⇒ 而 rc 恒 0 ⇒ 【红看不见】—— 这是【结构性的】, 不是今天才有的★) ★** ★
★★ ★**⑨ 一件没代拍**: ★**8 条问句全登记 needs_from(to=main) · 其中 6 件缺的是 main 的一个决策/一个槽
★★ ★**   (M-19/M-24 建槽约 5 分钟·M-20/M-22 的代理命令都已有牙齿只差清单指定) ⇒ ★**结构侧没有欠
★★ ★**   main 的活·只有等 main 裁** ★ ★
★★
★★【★★ 铁律 ★★】★★
★★ ★**① 零写板 / 零落表 / 零改既有闸判据 (★本轮唯一改的闸 = ISS-427 闸的【扫描排除集】, 判据逻辑一字未动★)/
★★ ★**   零改既有页面正文 / 零挂链 / 零外发 / 未代老板拍板** ★
★★ ★**② CAS 守卫两层: 写盘前【文件级 md5 对拍】+ 写回后【逐条条目 md5 对拍】(★其余条目逐字不变★)** ★
★★ ★**③ 原子写 (★先写 .tmp 再 os.replace★) · 幂等 (★已 verified ⇒ 跳过★)** ★
★★ ★**④ verify_by = main** (★修复人不能自验★) ★
★★ ★**⑤ 零写别人的分片** (★sw.yaml / mech.yaml 本轮一字未动★) ★
"""
import hashlib
import os
import shutil
import sys
import time

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
LOG = os.path.join(HERE, "issue_log.yaml")
STAMP = time.strftime("%Y%m%d_%H%M")
BAK = LOG + ".bak_%s_main_sign_iss434_436" % STAMP
VERIFY_DATE = "2026-11-30"

BOARD = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = 1793920037.3621933

FIX_REF = ("main 2026-11-30 11:10 独立复核签收 "
           "(★零写板·零落表·零改既有闸判据·零改既有页面正文·零挂链·零外发·未代老板拍板·零写别的 agent 的分片★)")

NOTE_434 = """★★2026-11-30 11:10 main 独立复核签收 (★追加式·老字一字未删★)★★
★**本机实跑读数 (★零抄 agent 报告★)★**: ★**新闸 `SW/tools/check_c4_geometry_version.py --selftest` rc=0 · 末行逐字
`ALL TESTS PASS` (★反向用例 a~j 十条·含「注入假戳 000000000000 ⇒ 抓到 5 行」+「注入异形 64 位 bbbb… ⇒ 抓到」
+「板 md5 偏离基线 ⇒ T5 红」+「写到项目盘外 ⇒ T5 红」+「沙盒副本板 ⇒ T5 红」+「本闸被挂进 gate_check.py ⇒ T5 红」★) ·
同闸裸跑 rc=1 ⇒ T3/T4/T5 ✅ / T1/T2 ❌ (★T1 = 45/45 行缺 `geometry_version`·T2 = 逐行 vs 现算指纹 45 行对不上★)
⇒ ★**红的是现状 (权威表还没加戳), 不是闸坏了** ★ (★闸动作栏逐字「跑一次生成器 ⇒ 本闸即转绿」★) ★
★**★main 自己 diff 出来的数 (★不用交卷页的数★)★**: ★**① 用 ISS-428 签收时的基线副本
(`f8452c87…`) 逐行 diff 现生成器 ⇒ 改动 = ★**12 行 (6 加 6 删)** ★ ⇒ 逐字只有 3 处:
①`import gen_geometry_version as _geo` ②`geo_version = _geo.geometry_version_of(p(BOARD_PCB))["geometry_version"]`
③`rec["geometry_version"] = geo_version` ⇒ ★**既有判据逻辑 0 处改动** ★
★**② main 自己 diff 【改前基线 JSON vs 改后现算 JSON】⇒ 「45 行既有字段差异数 = 0 处」⇒ 新增字段仅
`geometry_version` 一个 · 桶分布前后逐字 = 可布 17 / 不可布 24 / 不可判 4 · `c4_disposition` 前后都 45/45 全空
⇒ ★**加戳没动任何桶值、没代拍** ★
★**③ 「板 md5 不能当几何戳」的机器证据 = 接口取值 `c4_geometry_version_arm_boards` 逐字
「三块臂板同戳 `375ef857…` (三块 md5 各异)」⇒ 同版几何的三块臂板 md5 三个各不相同而指纹逐字相同 ★ ★
★**交付物 md5 main 本机实算 (★与交卷页登记【md5】逐字一致★)**: ★**真相页 39,293 B `cb611899…` ·
新生成器 `SW/tools/gen_geometry_version.py` · 新闸 35,572 B `1301ba73…` · 交卷页 40,195 B ·
被改的表生成器 39,820 B `419d7db1…`** ★
★**★两处【字节数登记不准】(★md5 全部对得上·如实登记·不影响交付物实质★)★**: ★**真相页交卷页写 37,765 B
(★实际 39,293 B·差 1,528 B = 交卷后追加的 §8 一页速查★) · 表生成器写 39,940 B (★实际 39,820 B·差 120 B★)** ★
★**交卷页 B1~B6 六块齐全** · 占位符扫描命中 2 处 = 交卷页里那两条【扫描命令原文】本身 (★不是真占位符★) ★
★**★分片 (★main 逐 key 实读, 不是按前缀猜★)★**: ★**交卷页 §B4-1 声明的 7 条 interface_claims
(key = `c4_geometry_version_*` 5 条 + `c4_bucket_baseline_distribution` + `c4_geometry_version_net_name_policy`
+ `c4_geometry_version_gate_status`) ⇒ ★**7/7 逐条实落在盘·value 与交卷页表逐字一致** ★
(★★main 起初按 `iss434` 前缀搜 ⇒ 误判「0 条」⇒ 改按 key 逐条实读才核出 7/7 ⇒ ★**这是 main 自己的一次
误判·已自我订正**★) + artifacts 7 条 (含交卷页 + `logs/iss434/` 留证目录) · needs_from 3 条 (全 to=main) ·
open_questions 2 条 (全 to=main) ⇒ ★**一件没代拍** ★ · ★**零挂链** (`grep -c` = 0) ★
★**★板三证签收前后一致** (md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime
`2026-11-06 07:07:17.362193413` ⇒ 24 天) · 网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…`
三 md5 逐字未变 ⇒ **零落表** ⇒ **零写板** ★
★**★★main 本轮查出的一个真问题, 已当场修掉 (★自曝★)★★**: ★**ISS-434 的新真相页
`SW/BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md` (ISS-433 交的) 逐条讨论了 `LED_G` (7 处) / `ID_DETECT_0` (1 处) /
`ID_DETECT_1` (2 处) ⇒ 它是【分析产物】不是【固件引用】⇒ 但它不在 ISS-427 闸的扫描排除集里 ⇒
⇒ ★**把分析产物当成固件引用 ⇒ T5 假红** ⇒ ⇒ `check_sw_unc45_unjudgeable_closure.py` 在 ISS-428 签收时
(07:5x) 是 rc=0 全绿, 08:36 之后变成 rc=1 (T1~T4/T6 全绿·只有 T5 红) ⇒ ★**是一道【已签收的闸】被
后来的分析产物打红** ⇒ ⇒ main 10:47 在【产生点】修: ★**只往 `SELF_PRODUCED` 加 4 件 (ISS-433/434 的
真相页 + 新闸) + 注释·判据逻辑 T1~T6 一字未动** ⇒ 修后裸跑 rc=0 + `--selftest` rc=0 末行
`ALL TESTS PASS` + ★**反向证据 (沙盒少登记 1 件 ⇒ T5 必红)** + 板三证/三表未变 ⇒ ★**假红已消除,
已签收的闸恢复绿** ★ ★
★**★★main 自己的一次误操作, 已当场回滚 (★自曝★)★★**: ★**main 10:42 为复核 ISS-434 裸跑了
`python3 SW/tools/build_c4_bucket_table.py` (★无 `--out-dir`★) ⇒ ★**该生成器默认就落在 `logs/iss428/`**
⇒ ⇒ ★**它把 ISS-428 已签收的机器产物覆盖了** (★json 81,766 B `e44a1db4…` ⇒ 85,861 B `bd14bb16…`★)
⇒ 而 ISS-434 交卷页 §B2-4 逐字写的是「落表 = 跑一次 `--out-dir logs/iss428` ⇒ ★**由 main 拍**」⇒
⇒ main 那次【不是拍板, 是副作用】⇒ ★**main 11:00 已回滚**: 三个产物逐字回到 ISS-428 签收登记值
(★回滚源 = ISS-434 自己留的 `tmp/iss434/rerun_baseline/` ⇒ md5 实算 = `e44a1db4…` = 签收值★) + 两道旧闸仍绿
+ 板三证/三表未变 ⇒ ⇒ 【台账与盘上重新一致】★ ★
★**★另附一条判断: 「给权威表加几何戳」这件事本身【该不该现在做】是 main 的地界 ⇒ ISS-433 实测:
老板认哪一版几何 (甲/乙) 至今未拍 ⇒ 若拍乙 ⇒ 整块板换框 ⇒ 45 条全部作废 ⇒ ⇒ 【在甲/乙未拍之前给
权威表盖几何戳 = 提前把一个未定的选择固化进已签收件】⇒ ⇒ ★**main 本轮【不落表】· 保持 ISS-428 签收时的
字面值 · 等那一问**★ ⇒ ⇒ ★**新闸继续红在 T1/T2 = 现状红, 这是【如实】的状态, 不是遗留缺陷** ★ ★
★**交卷页自报的第二个 open_question**: ★**真相页第 332 行有 1 处板 md5 字面量 ⇒
`SW/tools/check_sw_board_md5_rebase_readiness.py` 的 H1 会多红 1 条 ⇒ ★**main 实跑该闸 rc=1 (H1 + H4 各红)**
⇒ 但该闸【开工前就已经是红的】(★H1 7 条 + H4 1 条·全部来自 ISS-433 / ISS-427 的既有文件★) + ★**不在
门禁链里** (`grep -c` = 0) ⇒ ★**本单【没有把一道红闸变得更红】** · agent 已主动把真相页里的板 md5 字面量
从 4 处减到 1 处 + 两个新建 .py 里零字面量 ⇒ 不给 H4「类A 检测」添新债 ★ ★
★**一件没代拍**: ★**5 条问句全登记 needs_from(to=main) · 「C4 表的桶值按哪一版几何算」= 老板的事
(甲/乙未拍 ⇒ 现在无解) · 新闸挂不挂 = main 地界 · ISS-372 §1 清单登记 = 待裁** ★
★**签收后**: ★sw-lead 槽位**已释放**"""

NOTE_436 = """★★2026-11-30 11:10 main 独立复核签收 (★追加式·老字一字未删★)★★
★**这是【半交卷僵尸】的补交**: ★**上一趟 (session `b517ac10` · mech-lead) 于 2026-11-30 09:54:47 死于
`timeout` (★sessions status = timeout 终态·transcript 末行 = 2026-11-30T01:54:47Z·静默 40 分钟★)
⇒ 真相页 + 新闸已在盘但交卷页缺 ⇒ main 10:35 续派 cont1 (★status 保持 fixing·runTimeoutSeconds=7200·
零撞车窗口★) ⇒ ★**本趟只补交卷页 + 留证 + 分片, 真相页与新闸一字未重做** (★md5 与上一趟盘上的完全一致★)★ ★
★**本机实跑读数 (★零抄 agent 报告★)★**: ★**新闸 `MECH/check_onepass_acceptance_teeth_fix.py --selftest` rc=0 ·
末行逐字 `ALL TESTS PASS` · 反向用例 8/8 通过** (★含 RT-4「包装闸分得清红/绿·读不到判决 fail-closed 判红」
+ RT-6「受保护脚本 md5 被改 ⇒ T5 判红」+ RT-7「跑前跑后 md5 不一致 ⇒ T5 判红」★) · ★**裸跑 rc=1** ⇒
末段逐字 `★判决: ★红★ ⇒ 现状有问题 ⇒ 红的项: T1, T2, T3` + 「★红的是【现状】, 不是闸坏了★」★ ★
★**交付物 md5 main 本机实算**: ★**交卷页 53,376 B `b6e5f0ba…` · 真相页 60,919 B `f6059121…`
(★与上一趟盘上的逐字一致·证明没重做★) · 新闸 44,522 B `a8ef4d54…` (★同上★)** ★
★**`logs/iss436/` 落 14 件留证** (★00_pre_run_baseline / 01_selftest(+rc) / 02_bare_run(+rc) / 03_merge(+rc) /
04_gate_check(+rc) / 05_four_scripts_stdout / 06_post_run_baseline / 07_coverage_25 / 08_mech_ref_reachability /
09_final_summary★) ⇒ ★**沙盒证据在 `tmp/iss436/` 不算留证, 读数另存到 `logs/iss436/` 这一条已兑现** ★ ★
★**板三证 + 三表 md5 跑前=跑后=跑完闸后逐字相同** (★板 `611b869e…` / 4940213 /
`2026-11-06 07:07:17.362193413` · 三表 `6aee500e…`/`9174309d…`/`5b999399…`★) · 4 个受保护脚本 md5 亦逐字未变 ·
★**零挂链** (`grep -c` = 0) · ★**`state/issue_log.yaml` 一个字节没碰** ★ ★
★**★分片 (★main 逐 key 实读★)★**: ★**`mech.yaml` 命中 `iss436` ⇒ artifacts 4 条 + interface_claims 5 条 +
needs_from 8 条 (★`iss436_q1`~`iss436_q8`·全 `to=main`★) + open_questions 1 条** ★ ★
★**★★[agent 一处与派活书字面不符, 但它是对的 —— main 采纳它的判法★]★**: ★**派活书写「`waiting_on=main`」⇒
而 mech-lead 落成 ★**`to=main` + `waiting_on=agent`** ★ ⇒ ★**main 实读 `state/merge.py` L310/L324 逐字核实了
它的理由**: ★**L310 注释逐字「waiting_on: agent(等另一个总工) | boss | vendor | jbd(等外部)」+ L324 判据
`"waiting_external" if waiting_on != "agent" else "pending"` ⇒ ⇒ 写 `waiting_on=main` 会被判成「等外部」⇒
这 8 条会落进「等外部(老板/原厂/JBD, 不算谁的锅)」桶 ⇒ 反过来让 main 看着像在等外部 —— 而等的人正是
main 自己** ⇒ ★**落 `agent` 才是对的** ⇒ ★**这是 agent 改对了 main 派活书里的一个缺陷 (★派活书把
`waiting_on` 的取值域写错了★) ⇒ main 采纳 agent 的判法, 并在此登记 (★派活书那一格是 main 写错的·
不是 agent 跑偏★)** ★ ★
★**★本单的实测结论 (进台账·供「板那一趟」用★)★**: ★**MECH 侧 25 件验收清单里真正「有牙齿」的只有
12 件 (★M-01 / M-05 / M-05b / M-06~M-14 / M-17★) ⇒ ★**4 件恒真断言 (M-03 / M-04 / M-09 / M-15 ⇒
`main()` 默认路径判决可达 rc 集合 = `{0}` ⇒ 期望 `rc=0` 永远绿) + 1 件断言缺失 (M-02) + 1 件期望值漂移
(M-16 ⇒ 清单写 41/41 · 实跑 52/52) + 7 件无机器判据 (M-18~M-24 ⇒ §3-2 表头本就没有「验收判据」列) ⇒
⇒ 「板那一趟」的验收清单目前【不能当关卡用】⇒ 要先补牙齿再开板** ★ ★
★**★其中 M-09 / M-15 【现在就是红的】—— `board_port_opening_s6_check.py` stdout 印「盖板内腔: 4.10 (需 ≥4.50) ⇒
❌ 判红」+ `jd_y0_feasibility.py` 印「2.5 余量 −12.77mm」⇒ 而 rc 恒 0 ⇒ 【红看不见】—— 这是【结构性的】,
不是今天才有的★** ★ ★
★**一件没代拍**: ★**8 条问句全登记 needs_from(to=main) · 其中 6 件缺的是 main 的一个决策/一个槽
(M-19/M-24 建槽约 5 分钟·M-20/M-22 的代理命令都已有牙齿只差清单指定) ⇒ ★**结构侧没有欠 main 的活·
只有等 main 裁** ★ ★
★**签收后**: ★mech-lead 槽位**已释放**"""

SIGN = {"ISS-434": NOTE_434, "ISS-436": NOTE_436}


def canon(item):
    return yaml.safe_dump(item, allow_unicode=True, sort_keys=False, width=100)


def entry_md5(it):
    return hashlib.md5(canon(it).encode("utf-8")).hexdigest()


def file_md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def board_state():
    st = os.stat(BOARD)
    with open(BOARD, "rb") as f:
        h = hashlib.md5()
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest(), st.st_size, st.st_mtime


def main() -> int:
    md5, size, mtime = board_state()
    if md5 != BOARD_MD5 or size != BOARD_SIZE or abs(mtime - BOARD_MTIME) > 1e-6:
        print("★板指纹变了 ⇒ 中止签收 (md5=%s size=%s)" % (md5, size), file=sys.stderr)
        return 2

    with open(LOG, encoding="utf-8") as f:
        log = yaml.safe_load(f)
    issues = log.get("issues", log) if isinstance(log, dict) else log
    if isinstance(issues, dict):
        issues = list(issues.values())
    have = {it.get("id") for it in issues if isinstance(it, dict)}
    before = {it.get("id"): entry_md5(it) for it in issues if isinstance(it, dict)}
    before_file = file_md5(LOG)
    print("★CAS 读入: issue_log md5=%s · %d 条" % (before_file[:12], len(issues)))

    for iid in SIGN:
        if iid not in have:
            print("★签收目标不存在: %s ⇒ 中止" % iid, file=sys.stderr)
            return 2

    signed, skipped = [], []
    for iid, note in SIGN.items():
        for it in issues:
            if not isinstance(it, dict) or it.get("id") != iid:
                continue
            if it.get("status") == "verified" and it.get("verify_date"):
                skipped.append(iid)
                break
            it["status"] = "verified"
            it["verify_by"] = "main"
            it["verify_date"] = VERIFY_DATE
            it["fix_ref"] = FIX_REF
            it["note_addendum"] = note
            signed.append(iid)
            break

    if not signed:
        print("★零写入 (幂等): 已签 %s" % skipped)
        return 0

    after = {it.get("id"): entry_md5(it) for it in issues if isinstance(it, dict)}
    drift = [i for i, h in before.items() if i not in set(signed) and after.get(i) != h]
    if drift:
        print("★CAS 守卫失败: %d 条既有条目被改动 ⇒ 中止 (id: %s)" % (len(drift), drift[:5]), file=sys.stderr)
        return 3

    if file_md5(LOG) != before_file:
        print("★CAS 文件级对拍失败: 台账在读入后被改过 ⇒ 中止 (不覆盖)", file=sys.stderr)
        return 3

    shutil.copy2(LOG, BAK)
    tmp = LOG + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        yaml.safe_dump(log, f, allow_unicode=True, sort_keys=False, width=100)
    os.replace(tmp, LOG)

    with open(LOG, encoding="utf-8") as f:
        chk = yaml.safe_load(f)
    ci = chk.get("issues", chk) if isinstance(chk, dict) else chk
    if isinstance(ci, dict):
        ci = list(ci.values())
    st = {it.get("id"): it.get("status") for it in ci if isinstance(it, dict)}
    bad = [i for i in signed if st.get(i) != "verified"]
    if bad:
        shutil.copy2(BAK, LOG)
        print("★落盘自检失败 ⇒ 已回滚: %s" % bad, file=sys.stderr)
        return 4

    md5b, sizeb, mtb = board_state()
    if md5b != BOARD_MD5 or sizeb != BOARD_SIZE:
        shutil.copy2(BAK, LOG)
        print("★签收后板指纹变了 ⇒ 已回滚", file=sys.stderr)
        return 4

    print("✅ 签收 %d 条 (status=verified): %s (跳过已签: %s)" % (len(signed), signed, skipped))
    print("✅ CAS 逐条对拍: 其余 %d 条逐字不变 ✔ · 备份 %s" % (len(before) - len(signed), os.path.basename(BAK)))
    print("✅ 板三证签收前后一致: md5=%s size=%d mtime=%s" % (md5b, sizeb, mtb))
    return 0


if __name__ == "__main__":
    sys.exit(main())
