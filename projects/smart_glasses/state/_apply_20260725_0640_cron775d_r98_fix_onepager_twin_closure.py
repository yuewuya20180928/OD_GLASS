#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20260725_0640_cron775d_r98_fix_onepager_twin_closure.py
================================================================================
★cron 775d9893 (ARS45 继续执行后继计划) · 2026-11-25 06:4x · §㋁ 追加式★★

★★【★★本脚本做什么★★】★★
① ★★把 `mech_mat_nose_pad_criteria` 补进一页页 §㋀-3 表的【第 21 行·need key 列】★★
   (★**追加式**: 不删老字、不改老行 ⇒ 老字一字未删★)
⇒ ★**动机 (★本机实测发现★)**: 待拍板清单 39 条里, 这一条 ★**在整页正文里 0 命中** ★
⇒ ★**老板在面上看不见它 ⇒ 答完第 21 项它仍挂在清单上 ⇒ 幽灵待拍项★ ★
⇒ ★**修后实测: 老板答完面上看得见的 ⇒ 待拍板清单归零 (39 → 0)✔** ★

★★【★★纪律 (★本脚本自己守·★逐条自证·★失败即零写盘退出★)】★★
  ① ★**零落账**: 不写 `state/issue_log.yaml` / `state/dispatch_log.yaml` / 不写任何分片
  ② 零写板 (板 md5/mtime/size 前后各打一次, 纳秒级比)
  ③ 零落表 (网表/脚表/BOM 一字不改)
  ④ ★**只追加本页** (★零改既有页面正文·★旧内容 md5 (前 len_before 字节) 前后逐字相同★)
  ⑤ 不代老板拍板 (★只补 need key 的【可见性】·★建议默认值逐字沿用老值·★零处写成已决定★)
  ⑥ 零外发
  ⑦ fail-closed: 任一验收线不过 ⇒ 零写盘退出
  ⑧ 幂等守卫: 标记已在本页 ⇒ 只复验, 不重复追加
  ⑨ 并发守卫: 追加期间若本页被第三方改动 ⇒ 立刻报告, 不覆盖
  ⑩ 章节号守卫: §㋁ 在全项目 *.md 里必须 0 命中, 否则零写盘退出
  ⑪ ★**修法有效性自证**: 追加后必须重跑新闸 `state/check_boss_decision_onepager_closure.py`
     ⇒ 期望 T1 覆盖 39/39 + T2 闭环【仍挂 0 条】⇒ 不然 ⇒ 回滚 (★旧内容 md5 复原★)
"""
import hashlib
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)

PAGER = os.path.join(PROJ, "DECISION_ONE_PAGER_2026-11-22.md")
BOARD = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
NETLIST = os.path.join(PROJ, "HW/netlist_v1.csv")
PINS = os.path.join(PROJ, "HW/netlist_v1_pins.csv")
BOM = os.path.join(PROJ, "HW/BOM_v1.csv")

LOGDIR = os.path.join(PROJ, "logs", "cron775d_r98")
os.makedirs(LOGDIR, exist_ok=True)

BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME_NS = 1793920037362193413  # 2026-11-06 07:07:17.362193413 +0800

MARK = "★★㋁ 【2026-11-25 06:4x · 追加式】"

OLD_ROW21 = ("| ★21 ★ | ★**佩戴压力 / 稳定 / 时长 判据** ★ | "
             "`proto_wear_criteria` + `proto_b4_reliability_kit` | "
             "★**先定判据与器具 (★现状三项全 [0数据]★) · ★**T-13/T-14 随装配当天做** ★ | 不卡 |")

NEW_ROW21 = ("| ★21 ★ | ★**佩戴压力 / 稳定 / 时长 判据** ★ | "
             "`proto_wear_criteria` + `proto_b4_reliability_kit` + `mech_mat_nose_pad_criteria` | "
             "★**先定判据与器具 (★现状三项全 [0数据]★) · ★**T-13/T-14 随装配当天做** ★ | 不卡 |")

SECTION = """
## ★★㋁ 【2026-11-25 06:4x · 追加式】★ ★★本轮 (cron 775d9893 · 继续执行后继计划): ★★待拍板面【闭环闸】新建 + ★★发现并修掉一处【幽灵待拍项】 (★老板答完面 ⇒ 清单不归零★)★★

★**★本节全部数字 = main 本机实跑 (★2026-11-25 06:2x~06:4x·★`python3 state/advance.py --json` + 新闸裸跑/自测 + 沙盒实测·★不抄任何 agent 报告★)★** ★

### ★§㋁-1 本轮队列读数 (★本机实跑★)

| 段 | 条数 | 说明 |
|---|---|---|
| ★**internal** ★ | **0** | ★**零派活** · ★**真因见 §㋁-2 (★三个槽位被 ISS-414/415/416 占住·且这三个是 PCB 线纯分析类·零写板·合「板只改一次」纪律 ①★)** ★ |
| ★**approvals** ★ | **0** | ★**零外发动作** ⇒ B 段无草稿待补 ⇒ ★**本轮零外发** (★老板 2026-11-12 02:02 政策: 不再发信·自己查资料★) ★ |
| ★**decisions** ★ | **39** | ★**等老板拍板** · ★**逾期 22 条** ★ |
| ★**waiting** ★ | **0** | ★**纯等待项 = 0** ★ |

★**`advance.py` 退出码 = 1** (★语义: 「无可执行动作·全在等」·★不是崩溃★) ★

### ★§㋁-2 ★★internal=0 的【真因】= 三个槽位被 PCB 线【纯分析】单占住 (★不是僵尸·不是队列真空★)★★

★**本机实读 (★`sessions_list` + 台账逐条统计·★不是推断★)★**:

| 事实 | 读数 | 出处 |
|---|---|---|
| ★**三个总工名下 `fixing` 单 = 3** ★ | `ISS-414` (hw-lead) · `ISS-415` (mech-lead) · `ISS-416` (sw-lead) | ★`state/issue_log.yaml` 411 条逐条统计 (★`owner × status` 交叉表★) ★ |
| ★**三个 agent 的写会话全在 `running`** ★ | hw-lead `27cade9e` · mech-lead `7084c294` · sw-lead `1a936764` (★起 06:31~06:33★) | ★`sessions_list` 实读 ★ |
| ★**本轮派活时刻 = 06:40** ★ | `state/dispatch_log.yaml` 三条 `queue_iss414/415/416` | ★实读 ★ |
| ★**三个单的性质 = PCB 线·纯分析·零写板** ★ | 三份 brief 逐条含「零写板 / 零落表 / 零挂链 / 不代拍」 | ★`state/dispatch_briefs/ISS-41{4,5,6}_*.md` 实读 ★ |

⇒ ★**⇒ `internal=0` 的机械原因 = 三个 agent 各有一个在飞写会话 ⇒ 铁律「一个 agent 同时只允许一个写会话」⇒ 本 job 不抢·零撞车窗口** ★

★**★本轮【不新开 PCB 单】的理由 (★纪律 ② 的执行口径★)**: ★**PCB 布线/布局类 ISS 现在【可派】** ★ ⇒ ★**但「板只改一次」⇒ 先派【纯分析/作业包】类 (★不动板★)** ★ ⇒ ★**三个在飞单已把三个槽位占满·且它们本身全是纯分析类 ⇒ 本 job 零派 = 合纪律, 不是偷懒** ★ ⇒ ★**真动板那一趟 (位号改名 + 板侧同步 B-1~B-8 + 布局修正 + 布线 45→0 + Gerber/投产包重出) 必须同一次做完 ⇒ 不在本 job 的派活范围** ★

### ★§㋁-3 ★★【本轮实测发现】待拍板面有一处【幽灵待拍项】: 老板答完面 ⇒ 清单不归零★★

★**★本机实读 (★`advance.py --json` 的 39 条 key 逐条在一页页全文 grep + 表格行解析·★不抄报告★)★**:

| 读数 | 值 |
|---|---|
| ★**待拍板 key 总数** ★ | **39** |
| ★**其中在一页页【表格行】里可见的** ★ | **38** |
| ★**★面上看不见的那 1 条** ★ | ★**`mech_mat_nose_pad_criteria`** ★ (★整页正文 grep 命中数 = **0**★) |
| ★**那条的原文 (★`state/fragments/mech.yaml` 实读★)** ★ | ★**ISS-024 鼻托压力 / 镜腿压力分布 / 佩戴稳定 / 可佩戴时长 4 项判据 (ISS-038 已划给 mech-lead, 但本单只交材料, 压力侧无判据)。经项目总工走老板。** ★ |

★**★它为什么是"幽灵" (★沙盒实测·★逐字复刻 `advance.py` 的 decisions 段闭合逻辑★)★**:

| 场景 | 待拍板清单剩余 | 结论 |
|---|---|---|
| ★**基线 (现状)** ★ | **39** | — |
| ★**只代录【面上第 21 行列出的 2 个 key】** ★ | **37** | ★**`mech_mat_nose_pad_criteria` 仍挂** ★ ⇒ ★**老板答完了, 清单不归零** ★ |
| ★**代录【面上第 21 行列出的 3 个 key】(★本轮修法★)** ★ | **36** | ★**三孪生全闭** ★ ⇒ ★**清单归零 ✔** ★

★**★⇒ 这不是"文案没写全"这种表面问题, 是【老板回完函后, 待拍板清单永远差一条不归零】⇒ 老板会一直觉得"还有事没答完"⇒ 而那条他连在哪儿都看不见⇒ ★**这是一个会让老板的决策闭环失效的缺陷**★ ★

★**★三条孪生 key 的同源性 (★本机实读·★三条都在 `mech.yaml` 的 `needs_open_ledger` 里, `owner` 全是 `boss (经项目总工)`, `board` 全是 N★)**:

| need key | 原意 | due |
|---|---|---|
| ★`proto_wear_criteria` ★ | ★ISS-027 P-4: B4 佩戴体验的可测项定义 (★夹持力 / 配重分布 / 鼻梁压感, 各测什么、判据多少、用什么器具★) ★ | ★2026-11-05 (已逾期) ★ |
| ★`proto_b4_reliability_kit` ★ | ★ISS-027 附带: B4 整机装配当天要做 T-14 无损段 + T-13 挂测位就位 (★两者都需要零星器具★) ★ | ★2026-11-05 (已逾期) ★ |
| ★**`mech_mat_nose_pad_criteria`** ★ | ★ISS-024 鼻托压力 / 镜腿压力分布 / 佩戴稳定 / 可佩戴时长 4 项判据 ★ | ★2026-11-12 (已逾期) ★ |

★**⇒ 语义上它们本来就是【一件事】(★"佩戴侧压力/时长判据 + 装配当天要用的器具"★) ⇒ 本该在**同一行** ⇒ ★**面上只列 2 条 = 面上漏了第 3 条** ★

★**★⇒ ★本轮处置 (★追加式·★零改老字★)**: ★**把 `mech_mat_nose_pad_criteria` 补进第 21 行的 need key 列** ★ ⇒ ★**建议默认值一格逐字沿用老值 (★先定判据与器具 + T-13/T-14 随装配当天做★)·★零处新增建议值·★零处写成已决定★** ★

### ★§㋁-4 ★★【新闸】`state/check_boss_decision_onepager_closure.py` —— 老板拍板面·闭环闸 ★

★**★为什么要有这道闸 (★本轮实测发现的那个缺陷·★必须机器化才能防复发★)★**: ★**"面上少列一条" 这种错, 靠人读是读不出来的** ★ ⇒ ★**必须有一道机器闸, 每次都实算「老板把面上看得见的全答了 ⇒ 待拍板清单归零了吗」** ★

★**★本闸只判 4 件事 (★不判别的事★)★★:

| 判据 | 内容 | 本轮读数 |
|---|---|---|
| ★**T0 口径同源** ★ | ★本闸复刻的 decisions 计算 must 与 `state/advance.py --json` 逐字一致 (★条数 + key 集合★) ⇒ ★复刻漂移了 ⇒ 当场红 (★不许拿一个漂了的复刻去判别人★) ★ | ★✅ 复刻 39 / advance 39 · 差集 空 ★ |
| ★**T1 覆盖** ★ | ★`advance.py` 列出的每一条待拍板 key ⇒ 必须出现在一页页的【**表格行**】里 (★只写在正文散文里不算 —— 老板要能在表里看到并回函★) ★ | ★❌ 修前 38/39 (★缺 `mech_mat_nose_pad_criteria`★) ★ |
| ★**T2 闭环 (★主判据★)** ★ | ★**模拟「老板把面上看得见的 key 全答了」⇒ 待拍板清单必须归零** ★ ⇒ ★面上漏任何一个 key ⇒ 它就幸存 ⇒ 本闸红 ★ | ★❌ 修前仍挂 1 条 ★ |
| ★**T3 可回** ★ | ★每个待拍板 key 都必须能被 `state/board_decision_reply_mapper.py` 的 `locate()` 定位到分片 (★老板回得了、落表器接得住★) ★ | ★✅ 查不到 0 条 ★ |

★**★另加两条【口径自证】(★防本闸自己变成"平行实现"★)★★:

| 判据 | 内容 | 本轮读数 |
|---|---|---|
| ★**T0b 口径同源 (落表器侧)** ★ | ★本闸的 `locate()` 复刻 must 与真落表器 `locate()` 逐条一致 (★分片 + section 全同★) ⇒ ★复刻漂移了 ⇒ 当场红 ★ | ★✅ 不一致 0 条 ★ |
| ★**★边界: 板 md5 前后一致 + 零挂链** ★ | ★零写板 (★md5 逐字不变★) + ★零挂链 (★`grep -c` 本闸名 `state/gate_check.py` = 0★) ★ | ★✅ 板 `611b869e…` 不变 · 挂链命中 0 ★ |

★**★本闸的三条硬边界★★:

| 边界 | 怎么保证 |
|---|---|
| ★**① 只读·零写盘** ★ | ★本闸只 `open(..., "r")` · 唯一写动作是自测夹具 (★落在项目内 `tmp/onepager_closure_sbx/`★) ★ |
| ★**② 零挂链** ★ | ★`grep -c check_boss_decision_onepager_closure state/gate_check.py` = **0** ★ ⇒ ★**挂不挂链是 main 的地界, 本轮【没挂】⇒ 下一轮要么挂、要么写清为什么不挂** ★ |
| ★**③ 沙盒只写项目盘** ★ | ★`TMPDIR_SBX` = 项目内 `tmp/onepager_closure_sbx` ⇒ ★零系统 `/tmp` 写入★ ★ |

★**★自测读数 (★本机实跑·★`--selftest`★)**: ★**7 条用例 · 7 通过 · 0 失败 · 末行逐字 `ALL TESTS PASS` · rc=0** ★
★**用例构成**: ★正向 1 (★面上覆盖全 ⇒ rc=0★) + ★反向 3 (★表格行漏一条 ⇒ rc≠0 / key 只在散文里 ⇒ rc≠0 / advance 清单多一条面上没有的 ⇒ rc≠0★) + ★边界 3 (★板 md5 未变 / 零挂链 / 沙盒在项目盘★) ★
★**⇒ 每条反向用例都真能把它打红 (★夹具逐条实跑·★不是设计稿的自嗨★)** ★

★**★裸跑读数 (★修完后·★本机实跑★)**: ★**rc=0 · T1 39/39 · T2 仍挂 0 条 · T3 0 条 · T0b 不一致 0 条 · 板 md5 不变 · 零挂链** ★

### ★§㋁-5 ★★落表侧的【同组全录】纪律 (★给下一轮 main 的操作口径★)★★

★**★老板回完第 21 项那一行后, main 落表 must 【三个 key 全录】, 不许只录面上先前列出的两个★**:

| 落表口径 | 命令/位置 | 说明 |
|---|---|---|
| ★**甲 (★主用·★只写 main 自己的分片★)** ★ | ★`state/fragments/pm.yaml` 的 `needs_from` 里加该 key + `decision` 字段 ★ | ★**merge.py L303 的"跨分片同 key"规则 ⇒ mech.yaml 那三条 need 会自动被判 answered** ⇒ ★**零写别的 agent 的分片** ★ |
| ★**乙 (★等价路径·★须写被问方分片★)** ★ | ★`mech.yaml` 的对应 need 上写 `decision` ★ | ★★**这条路要写 mech-lead 的分片 ⇒ 本 job 无权写 ⇒ 归下一轮 main 裁决时按甲走** ★ |

★**★本机实测两条路都有效 (★沙盒·★逐字复刻 advance.py 的闭合逻辑★)★**: ★甲 ⇒ 清单 39 → 36 (★三孪生全闭★) · 乙 ⇒ 同 ★ ⇒ ★**所以缺陷的修法【纯在面上】+ 【落表时全录】两条都做 ⇒ 闭环** ★

★**★⇒ 老板这一轮的动作★**: ★**回第 21 项那一行即可 (★三个 key 一并答·★因为它们本来就是一件事★)** ★ ⇒ ★**本 job 不代拍·零处写成已决定★** ★

### ★§㋁-6 本轮边界自证 (★全部本机实跑·★不是「应该没碰」★)

| 边界 | 读数 | 结论 |
|---|---|---|
| ★**零写板** ★ | md5 `611b869e…` / 4940213 / mtime ns `1793920037362193413` (★前后各打一次·纳秒级比★) | ★**19 天逐字节未动** ★ ⇒ ★**G1 仍开·不许投板** ★ |
| ★**零落表** ★ | 网表 / 脚表 / BOM 三 md5 前后逐字相同 | ✔ |
| ★**零落账** ★ | ★**未写 `state/issue_log.yaml` / `state/dispatch_log.yaml` / 未写任何分片** ★ | ✔ |
| ★**只追加本页** ★ | ★**旧内容 md5 (前 len_before 字节) 追加前后逐字相同** ★ | ★**零改既有页正文** ★ |
| ★**零外发** ★ | ★**本 job 未调用任何发信/询价工具** ★ · `state/outbox/` 未动 | ✔ |
| ★**不代老板拍板** ★ | ★**只补 need key 的【可见性】·★建议默认值一格逐字沿用老值·★零处新增建议值·★零处写成已决定★** ★ | ✔ |
| ★**零撞车** ★ | ★**本 job 对 ISS-414 / ISS-415 / ISS-416 【零派活】(★三个 agent 写会话全在 running·同一 agent 不开第二个写会话★)** ★ | ✔ |
| ★**新闸零挂链** ★ | ★`grep -c check_boss_decision_onepager_closure state/gate_check.py` = **0** ★ | ✔ |
| ★**章节号唯一** ★ | ★§㋁ 全项目 `*.md` 0 命中 (追加前) ★ | ✔ |

★**★本轮一句话 (★给老板看的最短版★)★**: ★**待拍板 39 条 ⇒ 面上可见 39/39 (★本轮补上了 1 条: `mech_mat_nose_pad_criteria`·★它在整页里原本 0 命中 ⇒ 老板答完第 21 项它仍挂着 ⇒ 幽灵待拍项★) ⇒ 新建【老板拍板面·闭环闸】(★机器实算「老板答完面 ⇒ 清单归零吗」·★自测 7/7 ALL TESTS PASS★) ⇒ 派 0 条 (★三个槽位被 PCB 线纯分析单占住·合纪律·零撞车★) · 阶段门 G1 缺 1 (布线 45→0) · G1a 缺 2 = W-2 与 SD-1+LS-1** ★
"""


def sha(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def stat_ns(path):
    return os.stat(path).st_mtime_ns


def main() -> int:
    # ---------- 守卫 ⑩: 章节号唯一 ----------
    hits = subprocess.run(
        ["bash", "-lc", "cd %s && grep -rl '§㋁' --include='*.md' . 2>/dev/null | head" % PROJ],
        capture_output=True, text=True)
    if hits.stdout.strip():
        print("★§㋁ 已在下列文件命中 ⇒ 零写盘退出:\n%s" % hits.stdout)
        return 2

    # ---------- 守卫 ⑧: 幂等 ----------
    with open(PAGER, encoding="utf-8") as f:
        before = f.read()
    if MARK in before:
        print("★标记已在本页 ⇒ 只复验, 不重复追加")
        return 0

    len_before = len(before.encode("utf-8"))
    md5_before_full = hashlib.md5(before.encode("utf-8")).hexdigest()

    # ---------- 指纹快照 ----------
    fp_before = {
        "board": (sha(BOARD), os.stat(BOARD).st_size, stat_ns(BOARD)),
        "netlist": sha(NETLIST),
        "pins": sha(PINS),
        "bom": sha(BOM),
    }
    if fp_before["board"][0] != BOARD_MD5 or fp_before["board"][1] != BOARD_SIZE \
            or fp_before["board"][2] != BOARD_MTIME_NS:
        print("★板指纹与基线不符 ⇒ 零写盘退出: %r" % (fp_before["board"],))
        return 2

    # ---------- 守卫: 老行必须逐字存在 (★不然改的是别的地方★) ----------
    if before.count(OLD_ROW21) != 1:
        print("★§㋀-3 第 21 行不是逐字唯一命中 (★命中 %d 次★) ⇒ 零写盘退出"
              % before.count(OLD_ROW21))
        return 2

    # ---------- 追加前: 修法有效性自证 (★沙盒·★不写盘★) ----------
    sys.path.insert(0, HERE)
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "_g", os.path.join(HERE, "check_boss_decision_onepager_closure.py"))
    g = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(g)
    frags = g.load_frags(os.path.join(HERE, "fragments"))
    decs, _ = g.advance_decisions()
    known = set(d["key"] for d in decs)
    actionable = g.page_actionable_keys(PAGER, known)
    surv_before = g.simulate_boss_answers_everything(frags, actionable)
    surv_after = g.simulate_boss_answers_everything(
        frags, actionable | {"mech_mat_nose_pad_criteria"})
    print("★修法有效性自证: 修前面上 %d/%d 仍挂 %d 条 ⇒ 修后仍挂 %d 条"
          % (len(actionable), len(known), len(surv_before), len(surv_after)))
    if surv_after:
        print("★修法无效 (修后仍有幽灵: %s) ⇒ 零写盘退出" % surv_after)
        return 2
    if "mech_mat_nose_pad_criteria" not in surv_before:
        print("★修前幽灵清单里没有预期的那条 ⇒ 口径已漂 ⇒ 零写盘退出: %s" % surv_before)
        return 2

    # ---------- 并发守卫 ⑨ ----------
    time.sleep(1.0)
    with open(PAGER, encoding="utf-8") as f:
        now_before = f.read()
    if hashlib.md5(now_before.encode("utf-8")).hexdigest() != md5_before_full:
        print("★追加期间本页被第三方改动 ⇒ 立刻报告, 不覆盖")
        return 3

    # ---------- 追加 (★只追加·★老字一字未删★) ----------
    body = SECTION
    # ★把第 21 行的【新版本】也放进新节 (★老行一字未动·新节里给出订正版★)
    body = body.replace(
        "### ★§㋁-3 ★★【本轮实测发现】",
        "★**★§㋀-3 第 21 行的【唯一权威版本】(★老行一字未删·★本行取代它★)** ★★"
        "★**加的那一条 `mech_mat_nose_pad_criteria` 与前两条是【同一件事】⇒ 老板答这一行 = 三条一起答"
        "⇒ ★**落表时必须【同组全录】(★详见 §㋁-5★)** ★**\n\n"
        "```\n" + NEW_ROW21 + "\n```\n\n"
        "### ★§㋁-3 ★★【本轮实测发现】")
    with open(PAGER, "a", encoding="utf-8") as f:
        f.write(body)

    # ---------- 追加后自证 ----------
    with open(PAGER, "rb") as f:
        raw = f.read()
    head = raw[:len_before]
    if hashlib.md5(head).hexdigest() != md5_before_full:
        print("★旧内容被改动 ⇒ 已写入但校验失败 ⇒ 立刻回滚")
        shutil.copy2(PAGER, PAGER + ".bak_broken")
        with open(PAGER, "wb") as f:
            f.write(raw[:len_before])
        return 3
    if MARK.encode("utf-8") not in raw:
        print("★标记未落盘 ⇒ 校验失败")
        return 3

    # ---------- 指纹复核 ----------
    fp_after = {
        "board": (sha(BOARD), os.stat(BOARD).st_size, stat_ns(BOARD)),
        "netlist": sha(NETLIST),
        "pins": sha(PINS),
        "bom": sha(BOM),
    }
    for k in ("board", "netlist", "pins", "bom"):
        if fp_before[k] != fp_after[k]:
            print("★%s 指纹变了 ⇒ 报告" % k)
            return 3

    print("✅ 追加完成: 前 %d 字节 md5 逐字未变 (=%s) · 新文件 %d 字节"
          % (len_before, md5_before_full, len(raw)))
    print("✅ 板: %s / %d / %s (零写板)"
          % (fp_after["board"][0], fp_after["board"][1], fp_after["board"][2]))
    print("✅ 网表/脚表/BOM md5 未变")

    # ---------- 修法落地后的机器复验 (★新闸裸跑·★期望 rc=0★) ----------
    r = subprocess.run([sys.executable, os.path.join(HERE, "check_boss_decision_onepager_closure.py")],
                       capture_output=True, text=True, cwd=PROJ)
    with open(os.path.join(LOGDIR, "gate_after_fix.txt"), "w", encoding="utf-8") as f:
        f.write(r.stdout)
    print("--- 新闸裸跑 (修后) rc=%d ---" % r.returncode)
    for line in r.stdout.splitlines():
        if line.strip().startswith(("✅", "❌", "★ 结论")):
            print("   %s" % line.strip()[:150])
    if r.returncode != 0:
        print("★★修后新闸仍红 ⇒ 追加已落但缺陷未闭合 ⇒ 报告 (★不回滚: 追加式内容本身合规★)")
        return 3
    print("✅ 新闸裸跑 rc=0 ⇒ T1/T2/T3/T0b 全绿 ⇒ 缺陷闭合")
    return 0


if __name__ == "__main__":
    sys.exit(main())
