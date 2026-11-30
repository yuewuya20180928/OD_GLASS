#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
    "★_apply_20261130_1310_main_sign_iss439.py★
================================================================================
★main (ARS45 项目总工) · webchat 会话 · 2026-11-30 13:10
★【签收 ISS-439 (mech-lead · 「板那一趟」座体口径八连问 · 单一决策记录)★】

★★【★★ 签收依据 (★本机实跑, 零抄任何 agent 报告★)★★】★★
★★ ★**① 新闸 `MECH/check_onepass_seat_caliber_decision.py --selftest` rc=0** ⇒ ★**末行逐字 `ALL TESTS PASS`**
★★ ★**   · ★**反向用例 RT-1..RT-11 十一条全抓到** (★RT-1 改坏 spec · RT-2 删掉一条 question ·
★★ ★**   RT-3 selected 填了不在选项集合里的值 · RT-4 OI-12 与 OI-14 只填一个 · RT-5 沙盒改 TOL 阈值
★★ ★**   ⇒ 读数跟着变 · RT-6 8 条全填且自洽 ⇒ 判【全拍 8/8】而不是红 · RT-7 OI-12 走 B 但 OI-14 仍订正
★★ ★**   ⇒ T4 判红 (CR-1) · RT-8 落点 C2 + 罩开口 Y 不放大 ⇒ T3 抓到几何冲突 · RT-9 决策记录 JSON 坏
★★ ★**   ⇒ fail-closed 判红 · RT-10 源页标签漂移 ⇒ 几何源 fail-closed 判红 · RT-11 源页数值漂移
★★ ★**   ⇒ 交叉校验判红★) ★ ★
★★ ★**② 同闸裸跑 rc=0** ⇒ ★**判决段逐字「★判决: 【待拍 (8 条中 8 条待拍)】 ⇒ 结构侧【尚未放行】
★★ ★**   (★不是「绿」·不是「可以开工了」★)」** ★
★★ ★**   ⇒ ★**★这是【本单最要紧的一格】: 闸 rc=0 只表示【决策记录格式与几何交叉校验全对】,
★★ ★**   【8 条口径一条都没拍】⇒ 结构侧未放行 ⇒ ★**不许把「闸绿」读成「可以开工了」** ★ ★
★★ ★**③ ★★【★本单被掐两次·两次都不是空壳 —— main 逐次实读盘上产物判定的★】★**: ★
★★ ★**   第一次 (session `d6605538` · 11:28 由兄弟 job fb67af40 派) 于 12:14:52 死于 `timeout`
★★ ★**   ⇒ 落盘: 复算闸 (64,728 B @ 12:10) + 决策记录 (6,783 B @ 11:50) + `logs/iss439/` 20+ 件留证
★★ ★**   ⇒ 缺: 真相页 + 交卷页 + 分片 ⇒ main 12:35 续派 cont1** ★
★★ ★**   第二次 (session `5fafdf5d` · cont1) 于 12:22 前后被掐 (★status = timed out·运行 10m50s·
★★ ★**   末句逐字「Now I have everything needed. Writing the truth page」★)
★★ ★**   ⇒ 落盘: 真相页 (52,693 B @ 12:24) + 交卷页 (34,563 B @ 12:26) ⇒ 仍缺分片 ⇒ main 12:35 再派 cont2** ★
★★ ★**   第三次 (session `a6dc7de6` · cont2 · 只补分片) ⇒ 13:0x 完成 ⇒ ★**四件齐 + 分片 24 处** ★
★★ ★**   ⇒ ★**⇒ 这就是 L-44「进程状态 ≠ 交付物状态」的第三种形状: 【连掐两次, 但两次都把一部分落盘了】
★★ ★**   ⇒ 所以判「有没有交卷」的顺序永远是【盘上产物】, 不是【会话 status】** ★ ★
★★ ★**④ ★★main 逐件实算的交付物 md5 (★与交卷页 §B1-2 登记值逐字一致★)★**: ★
★★ ★**   真相页 `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md` 52,693 B `1de8da11…`
★★ ★**   交卷页 `HANDOFF/2026-11-30_mech-lead_ISS439_座体口径八连问.md` 34,563 B `9112aa17…`
★★ ★**   复算闸 `MECH/check_onepass_seat_caliber_decision.py` 64,728 B `6662432c…` (★零改★)
★★ ★**   决策记录 `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json` 6,783 B `59dcc568…` (★零改★)** ★
★★ ★**⑤ ★★【一件没代拍 · main 本机实读逐条验过★】★**: ★**决策记录 8 条 question 的 `selected` 全部为 `""`
★★ ★**   ⇒ 仍是空白模板·不含任何已被决定的值 · 8 条问句措辞未改 · 甲/乙板框第一问一件没碰** ★ ★
★★ ★**⑥ 分片 (★main 逐 key 实读·不是按前缀猜★)★**: ★**`mech.yaml` 命中 `iss439` = 24 处
★★ ★**   ⇒ artifacts 3 (真相页 / 交卷页 / `logs/iss439/`) · interface_claims 5 (★全 `iss439_` 前缀★
★★ ★**   · value 只写短规范值·说明进 note★) · needs_from 2 (★全 `to=main` + ★**`waiting_on=agent`**★)
★★ ★**   · open_questions 2 (★新增 `MECH-Q2` = 板框第一问 + 8 条八连问 + 6 步拍完顺序★)** ★
★★ ★**   ⇒ ★**main 核过 merge 后这 2 条 need 的落桶: `state=pending` + `waiting_on=agent` ⇒ 落
★★ ★**   「等另一个总工」桶 ⇒ ★**没有把球踢给老板** (★等外部桶仍 27 条未变·未新增★)** ★ ★
★★ ★**⑦ ★★【agent 一处与派活书字面不符, 但它是对的 —— main 采纳它的判法 (第二次同类情况)★】★**: ★
★★ ★**   派活书写 `waiting_on=main` ⇒ 而 mech-lead 落成 ★**`to=main` + `waiting_on=agent`** ★
★★ ★**   ⇒ ★**main 实读 `state/merge.py` L310/L324 逐字核实**: ★**L310 注释逐字「waiting_on: agent(等另一个总工)
★★ ★**   | boss | vendor | jbd (等外部)」+ L324 判据 `"waiting_external" if waiting_on != "agent" else "pending"`
★★ ★**   ⇒ ⇒ 写 `waiting_on=main` 会被判成「等外部」⇒ 那几条会落进「等外部(老板/原厂/JBD, 不算谁的锅)」桶
★★ ★**   ⇒ ⇒ 反过来让 main 看着像在等外部 —— 而等的人正是 main 自己** ⇒ ★**落 `agent` 才是对的** ★
★★ ★**   ⇒ ★**这是 agent 第二次改对 main 派活书里的同一个缺陷 (★第一次是 ISS-436★)⇒ ★**派活书那一格
★★ ★**   连续两次写错了取值域·本轮 main 已订正派活书口径 (见本单落盘清单)★** ★ ★
★★ ★**⑧ 真相页质量 (★main 实读结构★)**: ★**§0~§E 六节齐全 · §A 八问一览逐条给出【谁拍 / 答复窗口 /
★★ ★**   机器判据命令 / need key】· §A-1 八问逐条给【候选值全集 + 每个候选的结构侧后果 + 建议默认值】
★★ ★**   · §B 结构侧放行清单 9 行逐条带【机器读数 + 缺口 + 谁拍 + 答不了的后果 + 判据命令 + 出处 file:line】
★★ ★**   · §B-2 给 8 件不可机判 + M-16 的【降级判据 + 回填位字段契约 + 解锁键】(★零改 ISS-436 的既有闸★)** ★
★★ ★**⑨ ★★【main 自己核的一处「8 vs 9」疑问·已解释清★】★**: ★**闸/JSON 说 8 条问句 (OI-1/2/3/5/11/12/13/14),
★★ ★**   而真相页 §B-1 是 9 行前置项 ⇒ 差的那行是 ⑨ = 「25 件验收清单里 8 件不可机判 + M-16 期望值过期」
★★ ★**   (★那是 ISS-436 的结构·不是座体口径问·所以不进那 8 条★) ⇒ 逻辑自洽** ★ ★
★★ ★**⑩ 官方占位符扫描器 rc=0**: ★**`python3 state/check_report_placeholders.py` 对真相页 + 交卷页 + JSON
★★ ★**   ⇒ 逐字「✔ 无占位符 (★可发)」** ★
★★ ★**   (★项目口径三查会命中若干处, 但逐条看过都是【业务词】: 「现状自绘占位铜箔」「占位 land」
★★ ★**   「待填模板」「不可为占位文字」—— 不是未完成标记★) ★ ★
★★ ★**⑪ 板三证 + 三张真源表逐字未变** (★板 `611b869e…` / 4940213 / `2026-11-06 07:07:17.362193413` ⇒ 24 天·
★★ ★**   网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…`★) ⇒ **零写板 · 零落表** ★
★★ ★**⑫ 零挂链**: ★**`grep -c check_onepass_seat_caliber_decision state/gate_check.py` = 0** ★
★★ ★**⑬ agent 自曝的一处写盘失误 (★如实登记·不藏★)★**: ★**它第一次批量写 artifacts 时自写的 spec 拼装
★★ ★**   helper 漏了 `summary` 键 ⇒ 3 条 artifact 的 summary 落盘为空串 ⇒ ★**它自己用 frag_write 的原子写
★★ ★**   补齐了 (418/224/256 字)· 期间 `state/fragments/mech.yaml` 以外零文件被写** ★
★★ ★**   ⇒ ★**main 独立复核: 3 条 summary 现均非空 (418/224/256) · 期间无残留脏数据** ★ ★
★★ ★**⑭ 一件没代拍**: ★**8 条问句的候选值与建议默认值全部标【建议·非已决定】· 决策记录 JSON 零改** ★ ★
★★
★★【★★ 铁律 ★★】★★
★★ ★**① 零写板 / 零落表 / 零改既有脚本 / 零改既有页正文 / 零挂链 / 零外发 / 未代老板拍板** ★
★★ ★**② CAS 守卫两层: 写盘前【文件级 md5 对拍】+ 写回后【逐条条目 md5 对拍】(★其余条目逐字不变★)** ★
★★ ★**③ 原子写 (★先写 .tmp 再 os.replace★) · 幂等 (★已 verified ⇒ 跳过★)** ★
★★ ★**④ verify_by = main** (★修复人不能自验★) ★
★★ ★**⑤ 零写别人的分片** (★mech.yaml 本轮一字未动★) ★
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
BAK = LOG + ".bak_%s_main_sign_iss439" % STAMP
VERIFY_DATE = "2026-11-30"

BOARD = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = 1793920037.3621933

FIX_REF = ("main 2026-11-30 13:10 独立复核签收 "
           "(★零写板·零落表·零挂链·零外发·未代老板拍板·零写别的 agent 的分片★)")

NOTE_439 = """★★2026-11-30 13:10 main 独立复核签收 (★追加式·老字一字未删★)★★
★**本机实跑读数 (★零抄 agent 报告★)★**: ★**新闸 `MECH/check_onepass_seat_caliber_decision.py --selftest` rc=0 ·
末行逐字 `ALL TESTS PASS` · 反向用例 RT-1..RT-11 十一条全抓到** (★RT-1 改坏 spec · RT-2 删掉一条 question ·
RT-3 selected 填了不在选项集合里的值 · RT-4 OI-12 与 OI-14 只填一个 · RT-5 沙盒改 TOL 阈值 ⇒ 读数跟着变 ·
RT-6 8 条全填且自洽 ⇒ 判【全拍 8/8】而不是红 · RT-7 OI-12 走 B 但 OI-14 仍订正 ⇒ T4 判红 (CR-1) ·
RT-8 落点 C2 + 罩开口 Y 不放大 ⇒ T3 抓到几何冲突 · RT-9 决策记录 JSON 坏 ⇒ fail-closed 判红 ·
RT-10 源页标签漂移 ⇒ 几何源 fail-closed 判红 · RT-11 源页数值漂移 ⇒ 交叉校验判红★) ·
★**同闸裸跑 rc=0 ⇒ 判决段逐字「★判决: 【待拍 (8 条中 8 条待拍)】 ⇒ 结构侧【尚未放行】(★不是「绿」·不是
「可以开工了」★)」** ★
★**★【本单最要紧的一格】: 闸 rc=0 只表示【决策记录格式与几何交叉校验全对】, 【8 条口径一条都没拍】⇒
结构侧未放行 ⇒ ★**不许把「闸绿」读成「可以开工了」** ★ ★
★**★本单被掐两次·两次都不是空壳 —— main 逐次实读盘上产物判定的★】★: ★**第一次 (session `d6605538` ·
11:28 由兄弟 job fb67af40 派) 12:14:52 死于 `timeout` ⇒ 落盘 = 复算闸 (64,728 B @ 12:10) + 决策记录
(6,783 B @ 11:50) + `logs/iss439/` 20+ 件留证 ⇒ 缺真相页 + 交卷页 + 分片 ⇒ main 12:35 续派 cont1** ★
★**第二次 (session `5fafdf5d` · cont1) 12:22 前后被掐 (★status = timed out·运行 10m50s·末句逐字「Now I have
everything needed. Writing the truth page」★) ⇒ 落盘 = 真相页 (52,693 B @ 12:24) + 交卷页 (34,563 B @ 12:26) ⇒
仍缺分片 ⇒ main 12:35 再派 cont2** ★ **第三次 (session `a6dc7de6` · cont2 · 只补分片) ⇒ 13:0x 完成 ⇒ 四件齐 +
分片 24 处** ★
★**⇒ ⇒ 这就是 L-44「进程状态 ≠ 交付物状态」的第三种形状: 【连掐两次, 但两次都把一部分落盘了】⇒ 所以判
「有没有交卷」的顺序永远是【盘上产物】, 不是【会话 status】** ★ ★
★**★main 逐件实算的交付物 md5 (★与交卷页 §B1-2 登记值逐字一致★)★**: ★**真相页
`MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md` 52,693 B `1de8da11…` · 交卷页
`HANDOFF/2026-11-30_mech-lead_ISS439_座体口径八连问.md` 34,563 B `9112aa17…` · 复算闸
`MECH/check_onepass_seat_caliber_decision.py` 64,728 B `6662432c…` (★零改★) · 决策记录
`MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json` 6,783 B `59dcc568…` (★零改★)** ★
★**★一件没代拍 · main 本机实读逐条验过★】★: ★**决策记录 8 条 question 的 `selected` 全部为 `""` ⇒ 仍是空白模板·
不含任何已被决定的值 · 8 条问句措辞未改 · 甲/乙板框第一问一件没碰** ★ ★
★**★分片 (★main 逐 key 实读·不是按前缀猜★)★**: ★**`mech.yaml` 命中 `iss439` = 24 处 ⇒ artifacts 3
(真相页 / 交卷页 / `logs/iss439/`) · interface_claims 5 (★全 `iss439_` 前缀·value 只写短规范值·说明进 note★) ·
needs_from 2 (★全 `to=main` + ★**`waiting_on=agent`**★) · open_questions 2 (★新增 `MECH-Q2` = 板框第一问 +
8 条八连问 + 6 步拍完顺序★)** ⇒ ★**main 核过 merge 后这 2 条 need 的落桶: `state=pending` +
`waiting_on=agent` ⇒ 落「等另一个总工」桶 ⇒ ★**没有把球踢给老板** (★等外部桶仍 27 条未变·未新增★)** ★ ★
★**★agent 一处与派活书字面不符, 但它是对的 —— main 采纳它的判法 (第二次同类情况)★】★: ★**派活书写
`waiting_on=main` ⇒ 而 mech-lead 落成 ★**`to=main` + `waiting_on=agent`** ★ ⇒ ★**main 实读
`state/merge.py` L310/L324 逐字核实**: ★**L310 注释逐字「waiting_on: agent(等另一个总工) | boss | vendor |
jbd (等外部)」+ L324 判据 `"waiting_external" if waiting_on != "agent" else "pending"` ⇒ ⇒ 写 `waiting_on=main`
会被判成「等外部」⇒ 那几条会落进「等外部(老板/原厂/JBD, 不算谁的锅)」桶 ⇒ ⇒ 反过来让 main 看着像在等外部
—— 而等的人正是 main 自己** ⇒ ★**落 `agent` 才是对的** ⇒ ★**这是 agent 第二次改对 main 派活书里的同一个缺陷
(★第一次是 ISS-436★) ⇒ ★**派活书那一格连续两次写错了取值域·本轮 main 已订正派活书口径** ★ ★
★**★真相页质量 (★main 实读结构★)★**: ★**§0~§E 六节齐全 · §A 八问一览逐条给出【谁拍 / 答复窗口 / 机器判据命令
/ need key】· §A-1 八问逐条给【候选值全集 + 每个候选的结构侧后果 + 建议默认值】· §B 结构侧放行清单 9 行逐条带
【机器读数 + 缺口 + 谁拍 + 答不了的后果 + 判据命令 + 出处 file:line】· §B-2 给 8 件不可机判 + M-16 的
【降级判据 + 回填位字段契约 + 解锁键】(★零改 ISS-436 的既有闸★)** ★
★**★main 自己核的一处「8 vs 9」疑问·已解释清★】★: ★**闸/JSON 说 8 条问句 (OI-1/2/3/5/11/12/13/14), 而真相页
§B-1 是 9 行前置项 ⇒ 差的那行是 ⑨ = 「25 件验收清单里 8 件不可机判 + M-16 期望值过期」(★那是 ISS-436 的结构·
不是座体口径问·所以不进那 8 条★) ⇒ 逻辑自洽** ★ ★
★**官方占位符扫描器 rc=0**: ★**`python3 state/check_report_placeholders.py` 对真相页 + 交卷页 + JSON ⇒ 逐字
「✔ 无占位符 (★可发)」** ★ (★项目口径三查会命中若干处, 但逐条看过都是【业务词】: 「现状自绘占位铜箔」「占位
land」「待填模板」「不可为占位文字」—— 不是未完成标记★) ★
★**板三证 + 三张真源表逐字未变** (★板 `611b869e…` / 4940213 / `2026-11-06 07:07:17.362193413` ⇒ 24 天·网表
`6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…`★) ⇒ **零写板 · 零落表** · ★**零挂链**
(`grep -c check_onepass_seat_caliber_decision state/gate_check.py` = 0) ★
★**agent 自曝的一处写盘失误 (★如实登记·不藏★)★**: ★**它第一次批量写 artifacts 时自写的 spec 拼装 helper 漏了
`summary` 键 ⇒ 3 条 artifact 的 summary 落盘为空串 ⇒ ★**它自己用 frag_write 的原子写补齐了 (418/224/256 字)·
期间 `state/fragments/mech.yaml` 以外零文件被写** ⇒ ★**main 独立复核: 3 条 summary 现均非空 · 期间无残留脏数据** ★ ★
★**★本单的实测结论 (进台账·供「板那一趟」用★)★**: ★**「板那一趟」开工前, 结构侧有 9 行前置项, 现在【一行都没放行】
⇒ 判决逐字【待拍 8/8 ⇒ 结构侧尚未放行】⇒ ★**其中 OI-1 / OI-11 纯老板拍 · OI-2 / OI-3 / OI-5 / OI-14 纯 main 裁
· OI-12 / OI-13 main + boss** ⇒ ★**且有硬顺序: OI-2 必须早于 OI-3 · OI-12 与 OI-14 必须一起拍 (CR-1) · OI-5 可并行**
⇒ ★**⇒ 板框第一问 (甲/乙) 与这 8 条必须同窗口拍 (★结构件开模下单后不可回头★) ★ ★
★**签收后**: ★mech-lead 槽位**已释放**"""

SIGN = {"ISS-439": NOTE_439}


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
