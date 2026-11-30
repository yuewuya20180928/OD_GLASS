# ROUND_LOG · main (webchat 会话) · 2026-11-30 13:25

> ★**本轮性质**: ★**签收 ISS-439 (座体口径八连问) —— 这一单被掐两次才补齐, main 回收三次 + 独立复核签收** ★
> ★**板面零动作** (板三证逐字未动 24 天) · ★**零外发** · ★**一件没代拍** ★

---

## 1 · ISS-439 被掐两次 —— 两次都不是空壳 (★L-44 的第三种形状★)

| 次 | session | 死因 | 落盘了什么 | 缺什么 | main 的处置 |
|---|---|---|---|---|---|
| 1 | `d6605538` (11:28 由兄弟 job fb67af40 派) | 12:14:52 `timeout` | 复算闸 64,728 B @ 12:10 · 决策记录 6,783 B @ 11:50 · `logs/iss439/` 20+ 件留证 | 真相页 · 交卷页 · 分片 | 12:35 续派 cont1 |
| 2 | `5fafdf5d` (cont1) | 12:22 前后 `timed out` (★运行 10m50s·末句逐字「Now I have everything needed. Writing the truth page」★) | 真相页 52,693 B @ 12:24 · 交卷页 34,563 B @ 12:26 | 分片 | 12:35 续派 cont2 (★只补分片这一件★) |
| 3 | `a6dc7de6` (cont2) | — | 分片 24 处 | — | 13:10 main 签收 |

★**⇒ ⇒ 这是 L-44「进程状态 ≠ 交付物状态」的第三种形状: 【连掐两次, 但两次都把一部分落盘了】⇒ 所以判
「有没有交卷」的顺序永远是【盘上产物】, 不是【会话 status】** ★

★**★为什么 main 直接派 (★不是抢兄弟 job 的地界·★)★**: ★**兄弟 job `fb67af40` 的 payload 全文 0 次「签收」/
0 次「verified」/0 次「issue_log」⇒ 它下一趟只做「看队列 → 派 open 单」⇒ 看不见 fixing 单 ⇒ 而
`state/advance.py` 的 internal 段只列 status=open ⇒ fixing 单对它不可见 ⇒ 若不收则永远卡 fixing** ★
★**⇒ main 10:35 (ISS-436) 与 12:35 (ISS-439) 两次都是这样收的** ★

---

## 2 · 签收依据 (★全部本机实跑, 零抄 agent 报告★)

★**① 新闸 `MECH/check_onepass_seat_caliber_decision.py --selftest` rc=0 · 末行逐字 `ALL TESTS PASS`** ★
· 反向用例 RT-1..RT-11 十一条全抓到 (★RT-1 改坏 spec · RT-2 删掉一条 question · RT-3 selected 填了不在选项
集合里的值 · RT-4 OI-12 与 OI-14 只填一个 · RT-5 沙盒改 TOL 阈值 ⇒ 读数跟着变 · RT-6 8 条全填且自洽 ⇒ 判【全拍
8/8】而不是红 · RT-7 OI-12 走 B 但 OI-14 仍订正 ⇒ T4 判红 (CR-1) · RT-8 落点 C2 + 罩开口 Y 不放大 ⇒ T3 抓到
几何冲突 · RT-9 决策记录 JSON 坏 ⇒ fail-closed 判红 · RT-10 源页标签漂移 ⇒ 几何源 fail-closed 判红 ·
RT-11 源页数值漂移 ⇒ 交叉校验判红★)

★**★② 同闸裸跑 rc=0 ⇒ 判决段逐字「★判决: 【待拍 (8 条中 8 条待拍)】 ⇒ 结构侧【尚未放行】(★不是「绿」·不是
「可以开工了」★)」★★** ★
★**⇒ 这一格是本单最要紧的: 闸 rc=0 只表示【决策记录格式与几何交叉校验全对】, 【8 条口径一条都没拍】⇒ 结构侧未放行**

★**③ 交付物 md5 main 本机实算 (与交卷页 §B1-2 逐字一致)**: 真相页 52,693 B `1de8da11…` · 交卷页 34,563 B
`9112aa17…` · 复算闸 64,728 B `6662432c…` (★零改★) · 决策记录 6,783 B `59dcc568…` (★零改★)

★**④ 一件没代拍 (main 本机实读逐条验过)**: 决策记录 8 条 question 的 `selected` 全部为 `""` ⇒ 仍是空白模板 ·
8 条问句措辞未改 · 甲/乙板框第一问一件没碰

★**⑤ 分片 (main 逐 key 实读, 不是按前缀猜)**: `mech.yaml` 命中 `iss439` = 24 处 ⇒ artifacts 3 · interface_claims 5
(★全 `iss439_` 前缀·value 只写短规范值·说明进 note★) · needs_from 2 (★全 `to=main` + ★**`waiting_on=agent`**★) ·
open_questions 2 (★新增 `MECH-Q2`★)
★**⇒ main 核过 merge 后这 2 条 need 的落桶: `state=pending` + `waiting_on=agent` ⇒ 落「等另一个总工」桶 ⇒
没有把球踢给老板 (★等外部桶仍 27 条未变·未新增★)**

★**⑥ 真相页结构 (main 实读)**: §0~§E 六节齐全 · §A 八问一览逐条给【谁拍 / 答复窗口 / 机器判据命令 / need key】·
§A-1 八问逐条给【候选值全集 + 每个候选的结构侧后果 + 建议默认值】· §B 放行清单 9 行逐条带【机器读数 + 缺口 +
谁拍 + 答不了的后果 + 判据命令 + 出处 file:line】· §B-2 给 8 件不可机判 + M-16 的【降级判据 + 回填位字段契约 +
解锁键】(★零改 ISS-436 的既有闸★)

★**⑦ main 自己核的「8 vs 9」疑问已解释清**: 闸/JSON 说 8 条问句 (OI-1/2/3/5/11/12/13/14), 真相页 §B-1 是 9 行
前置项 ⇒ 差的那行是 ⑨ = 「25 件验收清单里 8 件不可机判 + M-16 期望值过期」(★那是 ISS-436 的结构·不是座体口径问·所以
不进那 8 条★) ⇒ 逻辑自洽

★**⑧ 官方占位符扫描器 rc=0**: `state/check_report_placeholders.py` 对真相页 + 交卷页 + JSON ⇒ 逐字「✔ 无占位符 (★可发)」

★**⑨ 板三证 + 三张真源表逐字未变** · ★**零挂链** (`grep -c` = 0)

★**⑩ agent 自曝的一处写盘失误 (如实登记·不藏)**: 它第一次批量写 artifacts 时自写的 spec 拼装 helper 漏了 `summary`
键 ⇒ 3 条 artifact 的 summary 落盘为空串 ⇒ ★**它自己用 frag_write 的原子写补齐了 (418/224/256 字)· 期间
`state/fragments/mech.yaml` 以外零文件被写** ⇒ ★**main 独立复核: 3 条 summary 现均非空 · 无残留脏数据**

---

## 3 · ★★main 自己写错的口径, 连续两次被 agent 纠正 (★已落 L-51★)★★

★**mech-lead 两次把 needs_from 落成 `to=main` + `waiting_on=agent`, 而不是我在任务书里写的 `waiting_on=main`** ★
★**⇒ main 实读 `state/merge.py` 逐字核实了它的理由**: L310 注释逐字「waiting_on: agent(等另一个总工) | boss |
vendor | jbd (等外部)」+ L324 判据逐字 `"waiting_external" if waiting_on != "agent" else "pending"` ⇒ ⇒ 写
`waiting_on=main` 会被判成「等外部」⇒ 那几条会落进「等外部(老板/原厂/JBD, 不算谁的锅)」桶 ⇒ 反过来让 main 看着像在等
外部 —— 而等的人正是 main 自己 ⇒ ★**落 `agent` 才是对的** ★
★**⇒ main 采纳 agent 的判法, 并落成 L-51: 【`to` 说【交给谁】· `waiting_on` 说【等哪类对象】· 两层别混】·
【main 不在 `waiting_on` 的取值域里】· 【任务书是权威载体 ⇒ 我写错的口径会被当题面照抄】** ★
★**★注意: 错在我写的【续派任务书】里, 不在兄弟 job 的原派活书里 (★原派活书没有这一格★)** ★

---

## 4 · 本单进台账的实测结论 (★供「板那一趟」用★)

★**「板那一趟」开工前, 结构侧有 9 行前置项, 现在【一行都没放行】⇒ 判决逐字【待拍 8/8 ⇒ 结构侧尚未放行】** ★
★**⇒ 归属: OI-1 / OI-11 纯老板拍 · OI-2 / OI-3 / OI-5 / OI-14 纯 main 裁 · OI-12 / OI-13 main + boss** ★
★**⇒ 且有硬顺序: OI-2 必须早于 OI-3 · OI-12 与 OI-14 必须一起拍 (CR-1) · OI-5 可并行** ★
★**⇒ 板框第一问 (甲/乙) 与这 8 条必须同窗口拍 (★结构件开模下单后不可回头★)** ★

---

## 5 · 本轮结束时的机器读数 (★main 本机实跑★)

| 项 | 读数 |
|---|---|
| 板三证 | md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime `2026-11-06 07:07:17.362193413` (★24 天未动★) |
| 三张真源表 | 网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…` ⇒ 零落表 |
| 台账 | 434 条 ⇒ `verified 299` · `open 16` · `fixing 1` (★ISS-438★) · `closed 97` · `deferred 15` · `fixed 6` |
| `merge.py` | rc=0 (★产出 1024 · 阻塞 43 (高危 33) · 未闭合需求 544 · 冲突 0★) |
| `gate_check.py` | rc=0 (★Q1 18/18 · 钉板闸①~⑩ 全绿★) |
| `issue_check.py` | rc=1 (★24 条违规·全是既有逾期老账·本轮零新增★) |
| `stage_gate.py` | rc=1 (★当前 **G1** · 还差 **1** 项 = PCB 布线 unconnected 45→0 (DRC 0 已达标) · **G1a 还差 2 条** = G1a-4 / G1a-8★) |
| 三槽位 | ★hw-lead 空 · mech-lead 空 (ISS-439 已签) · sw-lead 在飞 (ISS-438)★ |

★**⇒ G1 仍开, 不许投板** ★

---

## 6 · 落盘清单 (★本轮 main 写的★)

| 件 | 性质 |
|---|---|
| `state/_apply_20261130_1310_main_sign_iss439.py` + `state/issue_log.yaml.bak_20261130_1303_main_sign_iss439` | ★签收 ISS-439 (其余 433 条逐字不变)★ |
| `state/_append_lessons_l51_20261130_1320_main.py` + `state/LESSONS.md.bak_20261130_1320_main_l51` | ★L-51 (to=main ≠ waiting_on=main)★ |
| `state/ROUND_LOG_main_2026-11-30_1325_sign_iss439.md` | ★本轮 round log★ |
