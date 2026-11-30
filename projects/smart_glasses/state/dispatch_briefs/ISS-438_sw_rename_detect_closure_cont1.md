# ISS-438 · sw-lead · 「板那一趟」S1 改名当天 · SW 侧【改名漂移检测面】收口 —— ★cont1 断点续做★

【项目总工派活 · 队列自动派活 · 闭环 ISS-438 (cont1)】你是 **固件总工 (sw-lead)**。

★★【★★★ 本单是什么 ★★★】★★
★**本单 = 上一趟 (11:1x 派出) 的【断点续做】: 上一趟的技术改动【已经落盘且是绿的】, 缺的只有【3 件交卷凭据】★**
★**原派活书全文在盘: `state/dispatch_briefs/ISS-438_sw_rename_detect_closure.md` (19,971 B) ⇒ 你必须先读它, 本单只讲【上一趟死在哪 + 盘上已有什么 + 这一趟只补哪 3 件】★**
★★**边界一个字不许放宽: 零写板 · 零落表 · 零改授权表外的文件 · 零挂链 · 不代拍 · 零外发 ★★**

---

## ★0 · 上一趟的死因 (★本 job 本机实读, 零抄任何 agent 报告★)★

| 项 | 实读值 |
|---|---|
| 会话 | `f03fa998-b08a-4eea-b8e1-7576ef02b5a5` (childSessionKey `agent:sw-lead:subagent:90848a31-2387-4008-801f-f946b8de5c88` · runId `0fc33037-e2c0-4f8a-8688-7fc3250076d6` · taskName `queue_iss438`) |
| 死法 | ★**末行 `2026-11-30T05:36:58.397Z` (13:36:58 本机) 的 assistant 消息, `stopReason=stop`, 但它的内容是一段【以纯文本形式写出的 `<invoke>` 编辑块】(改 `tmp/iss438/gen_closure_page.py` 加 §4-3) ⇒ ★**那一次编辑【没有真正执行】, 也没有任何后续 ⇒ 旅程在那一行终止** ★ |
| 时长 | runtimeMs = 7,563,833 (2h06m) · status=`done` · abortedLastRun=false |
| ★**判据** ★ | ★**L-44: 判「有没有交卷」只看盘上产物, 不看会话 status** ★ ⇒ 上一趟【不是空壳】, 是【半交卷】★ |

★**⇒ 本趟不是重开, 是【断点续做】: 已落盘的一律复用, 一行不许重做, 一件不许推倒★**

---

## ★1 · 盘上已经有的 (★main 本机实跑/实读, 直接用, 不许重跑★)★

| # | 件 | 实读读数 | 状态 |
|---|---|---|---|
| 1 | ★`SW/tools/check_sw_ref_reachability.py` (★授权改动的真件★) | ★50,528 B · mtime **13:17** · md5 **`8a49de6ad0ca81c6198b531705e73091`** (★改前是 `1c4e74aa…`★) | ★**已改 + 现在是绿的** ★ |
| 2 | ★**源闸裸跑** ★ | ★**rc=0** ★ · 末行逐字「★判决: ✔ 绿 (rc=0): SW 侧引用的位号全部可达, 真隐患在基线内」 | ★绿★ |
| 3 | ★**源闸 `--selftest`** ★ | ★**rc=0** · 末行逐字「★反向用例: 12/12 通过 / ✅ 反向用例全抓到 ⇒ 判据真在被读」· 其中 RC-12 = 沙盒里把 `SW_KEY_CAM` 改名 ⇒ 判红并逐字点名「改名漂移:SW_KEY_CAM」 | ★绿★ |
| 4 | ★`SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json` (★授权新建的受控真源★) | ★14,199 B · mtime **12:30** | ★在盘★ |
| 5 | ★`tmp/iss438/gen_closure_page.py` (★真相页生成器·★已改到一半★) | ★34,650 B · mtime **13:36** · ★它的 `OUT` 指向 `SW/BOARD_ONEPASS_RENAME_DETECT_CLOSURE.md`★ | ★在盘, ★**生成器还差最后一刀**★ |
| 6 | 留证 | ★`logs/iss438/AVOID_live_not_in_occ.txt` (13:20) · `logs/iss438/freeze_diff_139.txt` (13:21) · `logs/iss438/proof_T1_5_vs_T3.txt` (13:36) · `tmp/iss438/` 另有 `rc_table.json` / `after/` / `depth_a/` / `depth_b/` / `st_a.txt` / `st_b.txt` / `after_sweep.log` | ★在盘★ |
| 7 | ★**只读一遍就够, 不许重跑那 7 个慢闸** ★ | ★`SW/tools/check_sw_gate_chain_coverage.py` / `check_sw_gate_health.py` 上一趟 200s 超时没跑完 (★rc=124 是超时不是红★) ⇒ ★**rc=124 就写「超时」, 不许写成「红」** ★ | ★—★ |

---

## ★2 · 这一趟【只补这 3 件】 (★其余一律不许重做★)★

### ★★① ★新建★ 真相页 `SW/BOARD_ONEPASS_RENAME_DETECT_CLOSURE.md` (★授权范围内★)★★
★**做法**: 直接把 `tmp/iss438/gen_closure_page.py` 那最后一刀补上 (★上一趟死前正在做的那件事: 加 §4-3 + 补几行闸读数表★), 然后跑它, 让它把真相页写到盘上。
★**真相页必须包含 (★逐条都要, 少一条 main 签不了★)**:
1. ★**§0 题面基线**: 引用原派活书 §0 的读数 + ★**本单 §1 的盘上读数 (rc=0 / selftest 12/12 / md5 `8a49de6a…`)★**
2. ★**§1 授权表 diff 自证**: `SW/tools/check_sw_ref_reachability.py` 逐处对拍 (★只许动的 4 处: `NET_COLUMNS` / `DESIGNATOR_REGISTRY` 块 / `FAIL_CLASSES`·分类逻辑 / `--selftest`·只许加反向用例★) ⇒ ★**方向只许朝「抓得更准」, 尤其 `BASELINE_TOKENS` / `BASELINE_COUNT` / 白名单逻辑一个字不许动** ★
3. ★**§2 冻结表重建**: 条数必须由 `--freeze-registry` ★**现跑** ★算出来再对拍 (★不许写死 213 / 74 / 126 这种数★ ⇒ L-38★), 前后 md5 都要贴
4. ★**§3 受控真源 JSON**: `SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json` 的字段含义 + ★**只许引用 `logs/iss321/rename_sets.json` 的路径 + md5, 不许把它的内容拷进仓** ★
5. ★**§4-3 (★上一趟死前正在写的那一节, 现在必须补完★)**: ★**新闸 `SW/tools/check_sw_rename_detect_repair.py` 的 rc 变化逐条归因** ★
6. ★**§5 七个 import 源闸的脚本的前/后 rc 对照表** ★ (★每个都要有; 超时的写「超时 rc=124」, 不许写「红」★)
7. ★**§6 未完成项 + 需要 main 裁的两条** (★见本单 §3★)

### ★★② 交卷页 `HANDOFF/2026-11-30_sw-lead_ISS438_改名漂移检测面收口.md` (★新建, 授权范围内★)★★
★**B0~B6 块齐全** ★ + ★**占位符扫描 = 0** ★ (`python3 state/check_report_placeholders.py` 对真相页 + 交卷页都要过)
★**B 段必须逐条贴你实跑的 rc 输出** ★ (★rc 必须用 `cmd > out 2>&1; echo $?` 捕获, 不许用 `cmd | tail -N` 后面那个 `$?`★ —— 那是管道尾巴的 rc★)
★★**交卷页里不许出现这四种说法 (main 签收时逐条对拍)★★**: ① 「冻结表已重建」而不贴集合相等校验输出 ② 「5 条已豁免」而不证「改名后仍会被抓」 ③ 「源表 N 条已写死」 ④ 「其它闸没跑」

### ★★③ 自有分片登记 (`state/fragments/sw.yaml`)★★
★**必须用 `python3 state/frag_write.py --agent sw-lead` 原子写 (★禁止 `open(p,"w")`★)** ★
★`artifacts` ≥1 · `interface_claims` ≥3 (key 用 `iss438_` 前缀 · **value 只写短规范值**, 说明进 `note`) · `needs_from` ≥2 · `open_questions` ≥1
★★**L-51 铁律 (main 自己写错过一次, 你别抄错)**: `needs_from` 落「等 main 裁」时 ⇒ ★**`to=main` + `waiting_on=agent`** ★ (★`waiting_on` 的取值域只有 `agent|boss|vendor|jbd`; 写 `main` 会被 `merge.py` 判成「等外部」⇒ 落进「等外部(老板/原厂/JBD)」桶 ⇒ 反过来让 main 看着像在等外部, 而等的人正是 main 自己★)

---

## ★3 · 需要 main 裁的两条 (★你只登记成 need, 一件不许代拍★)★

★★**新闸 `SW/tools/check_sw_rename_detect_repair.py` 现在是红的, 而且是【本单的授权改动】导致的 —— main 本机实跑读数如下★** ★

| 读数 | 值 (★main 14:0x 本机实跑·不是抄你★) ★ |
|---|---|
| ★裸跑 rc★ | ★**1** ★ (★红的是现状, 设计意图, 零挂链★) |
| ★`--selftest` rc★ | ★**1** · 末行逐字「★反向用例: 3/7 通过 / ❌ 有用例没抓到 ⇒ 判据可能没被真读」★ |
| ★T1 (红) ★ | ★**收窄效应量 = 0 (收窄前 vs 收窄后读数逐条相同) ⇒ 收窄没起作用 ⇒ 判红** ★ |
| ★T6 (红) ★ | ★**源闸 `SW/tools/check_sw_ref_reachability.py` 的 md5 `8a49de6a…` ≠ 基线 `1c4e74aa…` ⇒ 「本闸不许改它」⇒ 判红** ★ |

★**⇒ 这两条要 main 裁的点是**: ★**T6 那条基线 (源闸 md5) 与那 4 条失效的反向用例, 都写死在【新闸自己的常量/用例】里 ⇒ 新闸是 ISS-422 的已签收交付物, 不在本单的授权表内 ⇒ 你不许改它★** ★
★**⇒ 你的活 = 把这件事【如实登记】(★真相页 §6 + 交卷页 + 一条 `to=main`/`waiting_on=agent` 的 need★) + 在 §4-3 里把你上一趟写了一半的归因写完 (★那 4 条用例是不是「把修复前的现状形状写成了判据常量」★) + 给出你的建议改法 (★但不许自己动手改新闸★)★**
★★**不许的做法**: ★① 把新闸的红说成「闸坏了」 ★② 把它说成「已修好」 ★③ 偷偷改新闸的基线/用例 (★越界★) ★④ 在交卷页里写「冻结表已重建」而不贴集合相等的校验输出★

---

## ★4 · 边界与纪律 (★逐条自证·抄原派活书 §4 的十条, 这里只列最容易犯的★)★

| # | 边界 | 自证方式 |
|---|---|---|
| 1 | ★**零写板** ★ | ★板 md5 / size / mtime 三证交卷前后逐字节相同 (`611b869e13518c3c019db178f91a0075` 那一串, ★以本机 `md5sum` 现读为准, 不许抄我打错的字★) ★ |
| 2 | ★**零落表** ★ | ★`HW/netlist_v1.csv` / `HW/netlist_v1_pins.csv` / `HW/BOM_v1.csv` 三件 md5 前后逐字节相同 ★ |
| 3 | ★**零挂链** ★ | ★`grep -c` 新闸名 在 `state/gate_check.py` ⇒ **0** ★ |
| 4 | ★**只写授权表里的文件** ★ | ★§3 授权表 = `SW/tools/check_sw_ref_reachability.py` (4 处) + 新建 5 件 (真相页 / 真源 JSON / 交卷页 / `logs/iss438/` / `tmp/iss438/`) ★ |
| 5 | ★**零外发** ★ | ★零邮件 / 零询价 / 零问询 / 零采购 (★老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料★) ⇒ ★缺口一律【自己网上查】+ 标证据等级 (`[官网]`/`[实测]`/`[媒体]`/`[推算]`/`[0数据]`) + 查不到就写降级方案 ★ |
| 6 | ★**先落盘, 后汇报** ★ | ★**这一趟只有 3 件活 ⇒ 做完 ① 就写盘, 做完 ② 就写盘, 做完 ③ 就写盘** ★ (★子会话随时可能被 provider 共因掐死, 攒到最后 = 全丢★) ★ |
| 7 | ★**不许整文件读大文件** ★ | ★真相页/交卷页生成器已经写好了一半 ⇒ ★**接着改它**, 不要从头重写一份新的生成器 ★ |
| 8 | ★**如实登记** ★ | ★上一趟若碰过授权表外的文件 (★main 实读 13:00~14:00 只有 `SW/tools/check_sw_ref_reachability.py` + `SW/BOARD_ONEPASS_SW09_LANDING_PATCH.md` 两个 SW 文件 mtime 变了; 后者**不在**本单授权表里, 且它逐字是 ISS-368 的页⇒ 你上一趟若碰过它, **在交卷页里如实登记**, 不许瞒★) ★ |

---

## ★5 · 交卷前必须跑 (★自己先跑一遍, 把输出贴进交卷页★)★

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
python3 state/merge.py                 # rc 必须 0
python3 state/gate_check.py            # Q1 必须 18/18 (Q7 10/10)
python3 state/check_report_placeholders.py   # 真相页 + 交卷页 ⇒ 无占位符
python3 SW/tools/check_sw_ref_reachability.py --selftest   # rc=0, 末行 12/12
python3 SW/tools/check_sw_ref_reachability.py                # rc=0
```
★**慢闸 (★`check_sw_gate_chain_coverage.py` / `check_sw_gate_health.py`★)**: 上一趟 200s 超时 ⇒ ★**给 600s 以上**; 跑不完就写「超时 rc=124」, 不许写成「红」★

---

## ★6 · 额外纪律 ★★

★**① 写分片必须用 `state/frag_write.py` (禁止 `open(p,"w")`) ② 只写本任务允许的文件, 不碰别人的 ③ 证据分级 [官网]/[实测]/[媒体]/[推算]/[0数据] 必须标 ④ ★不许外发任何邮件/询价/问询/采购 (老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料) ⇒ 缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案 ⇒ 没有"批一句可以发"这个选项 ⑤ 交卷前跑 python3 state/merge.py (rc 必须 0) && python3 state/gate_check.py (Q1 必须 18/18) 并把输出贴进回复** ★
