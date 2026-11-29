# ISS-432 · mech-lead · 「板那一趟」MECH 侧 18 件同批出清单的【验收判据有没有牙齿】审计 (★零写板·零落表·零改既有闸★)

【项目总工派活 · 队列自动推进 · 闭环 ISS-432】你是 **结构总工 (mech-lead)**。

★★【★★★ 本单是什么 / 不是什么 ★★★】★★
★**本单 = 纯查证 + 纯分析 + 新建真相页 + 新建机器闸 + 交付给 main 的补丁建议** ★
★**本单【不是】= 现在就动板 / 改结构真源 / 改 `MECH/BOARD_GEOM_30MM.md` / 改 `MECH/service_port_check.py` 等受保护判据脚本 / 改 `MECH/board_frame_feasibility.py` / 改既有闸判据 / 挂链 / 代老板拍板 / 代拍板框三选一** ★

★**本单要回答的唯一问题**: ★**「MECH 侧那 18 件『必须与板那一趟同批出』的件, 每一件写着的验收判据【真的会因为判红而变红吗】?」** ★

---

## ★0 · 题面基线 (★全部本机实读 + 本机实算, 零抄任何 agent 报告★)

★**本 job (cron fb67af40) 于 2026-11-30 03:4x 本机实跑, 逐条读数如下** ★

### ★0-1 · 那张清单在哪 (★本机实读★)

★**权威页 = `MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` §3-1「★**必须与板那一趟【同批】出 (★18 件★)★」** ★
★**同页 §3-2 = 「可以后置到装配验证批 (7 件)」** ★ ⇒ ★**18 + 7 = 25 件, 每件都带一列「验收判据 (命令 + 期望值)」** ★

★**★这一列写的是【命令 + 期望值】, 而期望值几乎全是 `rc=0` ⇒ ★★本单要查的就是: 这些命令【在判红的时候真的会给非 0 吗】★★ ★**

### ★0-2 · ★★本 job 自己实跑出来的读数 (★逐条, 不许抄本 job 的数字, 你自己重跑一遍★)★★

★**★本 job 把 §3-1 里引用的 11 个脚本逐个【源码读 main() 的返回路径】+ 【实跑 rc】, 得到这张表 —— ★★这是本单的题眼★★ ★**

| # | 脚本 | ★**main() 的返回路径 (源码实读)★** | ★**裸跑实测 rc** ★ | ★**判红时会不会变红** ★ |
|---|---|---|---|---|
| M-01 | ★`MECH/check_board_frame_freeze_gate.py` ★ | ★`return 0 if all(r[1] for r in rep["results"]) else 2` ★ | ★**rc=2** ★ (★C7 判红: `proto_pcb_freeze_gate` 未闭合 ⇒ U-1 没拍★) | ★**有牙齿 ✔** ★ |
| M-05 | ★`MECH/verify_budget.py` ★ | ★`return selftest()` / `return 2` / `return 0` ★ | ★**rc=0** ★ (★但 stdout 里有 `❌` 行: 「变体温度(壳壁剥离) vs 红线 43°C ⇒ ❌」★) | ★**★要自己查清: 那个 ❌ 是【现状已知】还是【判据被吞了】★★** ★ |
| M-06 | ★`MECH/check_onepass_mech_sync.py` ★ | ★`return 0 if ok else 1` ★ | ★**rc=0** ★ | ★**有牙齿 ✔** ★ |
| M-07 | ★`MECH/check_onepass_struct_crosscheck.py` ★ | ★`return 0 if not errs else 1` ★ | ★**rc=0** ★ | ★**有牙齿 ✔** ★ |
| M-09 | ★`MECH/board_port_opening_s6_check.py` ★ | ★`return selftest()` / ★**`return 0`** ★ / ★**`return 0`** ★ ★(★第 607 / 618 行★) ★ | ★**rc=0** ★ (★但 stdout 里 ★**8 处 `❌`**★: 「盖板内腔 4.10 ⇒ ❌ 判红」/「V 链 余 −68.00 ⇒ ❌ 判红」/「L 链 余 −85.50 ⇒ ❌ 判红」/ 三帧里两帧「❌ 不能开」★) | ★**★★没有牙齿: 默认路径恒 0, 判红只印在 stdout 里 ⇒ rc 永远是 0★★** ★ |
| M-10 | ★`MECH/check_board_frame_coords.py` ★ | ★`return 0 if all(res[k]["ok"] for k in ("C1","C2","C3","C4")) else 2` ★ | ★**rc=0** ★ | ★**有牙齿 ✔** ★ |
| M-11 | ★`MECH/service_port_check.py` ★ | ★`return 0 if not fails else 1` ★ | ★**rc=0** ★ (★stdout: 「57/57 项一致 \| FAIL 0 项」★) | ★**有牙齿 ✔** ★ |
| M-15 | ★`MECH/jd_y0_feasibility.py` ★ | ★`return selftest()` / ★**`return 0`** ★ / ★**`return 0`** ★ ★(★第 639 / 647 行★) ★ | ★**rc=0** ★ (★但 stdout 里有「2.5 余量 −12.77mm ⇒ ★**判红**★」/「P-2 净空 8.50」/「★**不可用**★」等★) | ★**★★没有牙齿: 默认路径恒 0, 判红只印在 stdout 里 ⇒ rc 永远是 0★★** ★ |
| M-16 | ★`MECH/print/verify_pack_revb.py` ★ | ★(本 job 未逐行读, 你自己读★) ★ | ★**rc=0** ★ | ★**待你确认** ★ |
| M-17 | ★`MECH/pinset2_mech_check.py` ★ | ★`return 1 if fail else 0` ★ | ★**rc=0** ★ (★stdout: 「复算项 38 \| FAIL 0 \| WARN 1」★) | ★**有牙齿 ✔** ★ |
| — | ★`MECH/skeleton_section_check.py` ★ (★M-03 / M-04 的验收命令★) ★ | ★`return 0` / ★**`return 0`** ★ ★(★两处都是 0★) ★ | ★**rc=0** ★ (★但 stdout 里 ★**「套 B … ❌ (故否决)」/「✅ seg_span_setB_breaks_10mm_spec」★) ★ | ★**★★要查: 默认路径是否恒 0 ⇒ 若判红只印 stdout ⇒ 同样没有牙齿★★** ★ |

★**★⇒ 本单的题眼 (★本 job 实读源码得到的★): ★★M-09 与 M-15 这两条【验收判据 = `rc=0`】, 而它们引用的脚本【默认路径恒返回 0】⇒ ★★即使判据真的判红了, 这两条验收也【永远不会红】⇒ ★★清单上写着「rc=0」, 实际是【恒真断言】★★ ★**

★**★⇒ 更狠的一层 (★本 job 实跑得到的★): ★★M-09 的 stdout 明确印着「判定: ❌ 不能开 —— 盖板内腔/探针伸入深度链断 (4.10 < 4.50) + V/L 两条链判红」, 而 M-15 的 stdout 印着「2.5 余量 −12.77mm ⇒ 判红」—— ★★也就是说: 【这些件现在就是红的】, 但它们挂在清单上的验收判据【结构性地看不见】★★ ★**

### ★0-3 · 这两个脚本【不受 md5 钉死】⇒ ★你可以改, 但本单不许你改 (★那是 main 的地界★)

★**本 job 实读 `MECH/check_demo_struct_truth.py` 的 `MD5_EXPECTED` 全集 (6 条)** ★
| 受保护 (md5 钉死) | ★**不受保护 (可改, 但本单不许动)** ★ |
|---|---|
| ★`HW/PCB/demo_mainboard.kicad_pcb` ★ | ★`MECH/board_port_opening_s6_check.py` ★ |
| ★`HW/PCB/demo_mainboard.kicad_pro` ★ | ★`MECH/jd_y0_feasibility.py` ★ |
| ★`MECH/hinge_usb_check.py` ★ | ★`MECH/skeleton_section_check.py` ★ |
| ★`MECH/service_port_check.py` ★ | ★`MECH/verify_budget.py` ★ |
| ★`MECH/hw_cross_review_check.py` ★ | ★`MECH/check_board_frame_freeze_gate.py` ★ |
| ★`MECH/display_biosafety_v2_check.py` ★ | — |

★**⇒ 所以本单的最优解【不是】改那两个脚本, 而是【新建一道闸, 把它们 stdout 里的判决读出来自己判红】⇒ ★零改既有脚本 + 零改既有清单页正文 + main 的地界一个字节都不碰** ★

---

## ★1 · 本单要交付什么 (★四件, 顺序即优先级★)

### ★1-1 · ★新建★ 真相页 `MECH/BOARD_ONEPASS_ACCEPTANCE_CRITERION_TEETH.md` ★

★**必须包含 (★每一节都要有机器读数★)** ★

| 节 | 内容 | 判据 |
|---|---|---|
| §0 | ★**一句话结论 + 「哪几条验收判据没有牙齿」的清单** ★ | 逐条列出 §2 的每一条 |
| §1 | ★**题面基线复现 (★本单自己实跑一遍, 不许抄本 job 的读数★)**: §3-1 / §3-2 两张表的 25 件 × 各自的验收命令 × ★**源码实读 main() 的返回路径** ★ × ★**裸跑 rc** ★ × ★**stdout 里有没有 `❌` / `判红` / `不能开` 字样** ★ | ★**命令 + 逐字输出★** ★ |
| §2 | ★**★主表 (★本单的核心★)**: 逐件列 ★**【件号 / 产物名 / 验收命令 / 源码返回路径 / 裸跑 rc / stdout 有无判红 / ★有没有牙齿★ / 若没牙齿则【判红到底是不是真的】/ 修法建议】★** ★ | ★**一条不许少; 25 件全列 (★含 §3-2 后置的 7 件★)★** ★ |
| §3 | ★**★「stdout 判红 vs rc=0」的机器复现 ★**: 对每一条没牙齿的, ★**在沙盒里造一次真判红 (★改它读的那个输入, 不是改脚本★) ⇒ 证明 stdout 真的变红而 rc 真的不变 ⇒ 贴读数** ★ | ★**必须实跑, 不许推理★** ★ |
| §4 | ★**★修法建议 (★给 main·不落盘★)**: ★**方案 A = 新建一道【读 stdout 判红】的包装闸 (★推荐·零改既有脚本★) · 方案 B = 给两个脚本加 `--strict` (★要改脚本 = 要 main 拍 + 要走 md5 通道★) · 各自代价 + 各自会让哪几条 M 件的验收从【恒真】变成【真判】★** ★ | ★**只出建议, 一律不落盘 (★main 的地界★)★** ★ |
| §5 | ★**★给 main 的问句 (★一条都不代拍★)★** | ★**逐条编号★** ★ |
| §6 | ★**证据分级 + 复现命令 + 边界自证 + 板三证对照** ★ | ★**每条结论带 `[官网]`/`[实测]`/`[媒体]`/`[推算]`/`[0数据]`★** ★ |

★**★特别要求**: ★**§2 必须【逐件】列 25 件, 不许只列「没牙齿的那几条」★★** ⇒ ★**理由: main 要据此决定「哪些件的验收现在是恒真的」—— 这需要【全表】, 不是【异常表】★ ★**

### ★1-2 · 新闸 `MECH/check_onepass_acceptance_teeth.py` (★新建·零挂链★) ★

★**它的职责 = 把【「验收判据的 rc 是不是恒真的】这件事本身变成机器可判** ★ (★这才是治本: 不是补两条, 是让【下一条恒真验收】立刻被发现★) ★

★**建议判据 (★你可在交卷页给出更严的版本, 但不得放宽★)** ★

| # | 判据 | 期望 |
|---|---|---|
| ★**T1** ★ | ★**清单面自洽 (fail-closed)**: ★**实读 `MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` §3-1/§3-2 两张表 ⇒ 读不到 / 少行 ⇒ 判红** ★ | ★**不许手抄 25 件清单★** ★ |
| ★**T2** ★ | ★**★判据-牙齿判红 (★命门★)**: ★**逐条验收命令: 【源码里默认路径有没有非 0 返回】+【实跑 stdout 里有没有判红字样】⇒ 【stdout 判红 但 rc=0】⇒ 逐条点名判红 (★件号 + 命令 + 判红原文一行★)** ★ | ★**红色集合必须与 §2 主表逐条对得上★** ★ |
| ★**T3** ★ | ★**★恒真断言检测 (★「判据写成 rc=0 但脚本恒 0」⇒ 这条断言【恒真】⇒ 永远抓不到真缺陷★)**: ★**逐条对照清单上写的期望值与脚本实际能返回的集合 ⇒ 期望值落在【永远达不到的集合】里 ⇒ 判红并点名** ★ | ★**★这一条是本闸最硬的判据: 它判的是【断言本身有没有牙齿】, 不是【当前红不红】★★** ★ |
| ★**T4** ★ | ★**受保护脚本零改自证**: ★**`MECH/check_demo_struct_truth.py` 的 `MD5_EXPECTED` 6 条逐条 md5 对拍** ★ | ★**★不许为了让闸有牙齿就去改那两个脚本★★** ★ |
| ★**T5** ★ | ★**板指纹自证**: ★**板 md5 / size / mtime 逐字不变** ★ | ★**与 §1-1 的基线对照★** ★ |
| ★**T6** ★ | ★**零挂链自证**: ★**`grep -c <本闸名> state/gate_check.py` = 0** ★ | ★**挂不挂链是 main 的地界★** ★ |
| ★**T7** ★ | ★**★反向用例 (★必须有, 一条不许删★)★**: ★**在沙盒里造 4 类 ⇒ 每类都必须被抓住: ① 把某个脚本的 stdout 判红字样换成「绿」但 rc 仍 0 ⇒ T2 必须转绿而 T3 必须仍红 (证明两者判的是不同的东西) ② 把清单里一条验收命令改成一条【真会变红】的命令 ⇒ T3 必须转绿 (证明 T3 认得真判据) ③ 删掉清单里一行 ⇒ T1 必须红 ④ 改板 md5 ⇒ T5 必须红** ★ | ★**反向用例必须真能把它打红/打绿★** ★ |

★**★闸的硬边界**: ★**只读 (★只 `open(..., "r")`★) · 沙盒只写项目盘 `tmp/iss432/` · 零写板 · 零落表 · 零改既有闸 · 零改既有脚本 · 零挂链 · 零改既有页正文** ★

### ★1-3 · 交卷页 `HANDOFF/2026-11-30_mech-lead_ISS432_验收判据牙齿审计.md` (★新建★)

★**必须按 `state/gate_check.py` 的 Q1 契约写成 6 个块, 标题逐字照抄 (★Q1 认标题, 不认内容★)** ★

```
## ★B1 · 结论摘要 + 交付物清单 (★逐条路径 + 字节数★)
## ★B2 · 验收标准自评 (★逐条 通过/不通过/未验★) + 机器读数 (★逐条命令+rc+关键行★)
## ★B3 · 证据分级 (★[官网]/[实测]/[媒体]/[推算]/[0数据]★) + §0 结论 + 给 main 的问句
## ★B4 · 接口取值声明 (interface_claims) + 自有分片登记情况
## ★B5 · 未决项与卡点 (★需要谁回答什么★) + 边界自证
## ★B6 · 自证复现命令 + 未完成项 (★如实登记★)
```

★**★分片登记必须走 `state/frag_write.py --agent mech-lead` (★禁止 `open(p,"w")`★)★** ★

### ★1-4 · 自有分片 `state/fragments/mech.yaml` (★走 `frag_write.py`★) ★

★**至少登记**: ★**1 条 `interface_claims`** (★「M 件验收判据的牙齿状态」这个接口取值★) + ★**1 条 `needs` (★给 main 的问句, `to=main`★)** + ★**≥5 条 artifact** (★真相页 / 新闸 / 交卷页 / 证据目录 / 沙盒证据★) ★

---

## ★2 · 边界 (★违反即本单不算交卷★)

| 项 | 边界 |
|---|---|
| ★**零写板** ★ | ★**`HW/PCB/demo_mainboard.kicad_pcb` 一个字节都不许写** ★ ⇒ ★**收工时必须贴板三证对照: md5 `611b869e13518c3c023fb178f91a0075` · size `4940213` · mtime `2026-11-06 07:07:17.362193413`★ ★ |
| ★**零落表** ★ | ★**网表 / 脚表 / BOM / 原理图 一律零改动** ★ |
| ★**零改既有脚本** ★ | ★**`MECH/board_port_opening_s6_check.py` · `MECH/jd_y0_feasibility.py` · `MECH/skeleton_section_check.py` · `MECH/verify_budget.py` · `MECH/service_port_check.py` · `MECH/board_frame_feasibility.py` 一个字节都不许改** ★ ⇒ ★**★你的修法一律写成【建议】交 main (★main 的地界★)★** ★ |
| ★**零改既有闸判据** ★ | ★**`MECH/check_demo_struct_truth.py` · `MECH/check_onepass_mech_sync.py` · `MECH/check_onepass_struct_crosscheck.py` · `MECH/check_board_frame_coords.py` · `MECH/check_board_frame_freeze_gate.py` · `state/gate_check.py` 一个字节不许改** ★ |
| ★**零改既有页正文** ★ | ★**`MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` 一个字节不许改** ★ ⇒ ★**新真相页是【新建】, 不是【改旧页】★** ★ |
| ★**零挂链** ★ | ★**新闸不挂进 `state/gate_check.py`** ★ ⇒ ★**收工时贴 `grep -c <本闸名> state/gate_check.py` = 0 的读数★** ★ |
| ★**零外发** ★ | ★**不发邮件 / 不询价 / 不问询 / 不采购** ★ ⇒ ★**缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案★ (★老板 2026-11-11 19:31 + 2026-11-12 02:02★) ★ |
| ★**不代拍** ★ | ★**不替老板 / main 拍任何一条; ★★尤其不许代拍板框三选一 (`boss_u1_upper_axis_board_trip_physical_product`)★★** ★ |
| ★**不自签** ★ | ★**`state/issue_log.yaml` 一个字不许写** ★ |
| ★**零写别人的分片** ★ | ★**只写 `state/fragments/mech.yaml`** ★ |

---

## ★3 · 交卷前必须自跑 (★输出逐字贴进交卷页★)

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
python3 MECH/check_onepass_acceptance_teeth.py --selftest   # ⇒ rc=0 · 末行 ALL TESTS PASS
python3 MECH/check_onepass_acceptance_teeth.py               # ⇒ 裸跑 (★红的是现状, rc 口径自己说清★)
python3 state/merge.py                                      # ⇒ rc=0
python3 state/gate_check.py                                # ⇒ rc=0 · Q1 18/18
md5sum HW/PCB/demo_mainboard.kicad_pcb MECH/check_demo_struct_truth.py
```

★**★`--selftest` 必须有反向用例, 且每条都真能把它打红 (★不许只测正例★)★** ★
★**★裸跑的 rc 口径必须自己写清 (★是「红=现状」还是「绿=现状」★) ⇒ ★★并贴出判红的每一条 (★别只贴 rc★)★★ ★**

---

## ★4 · 特别提醒 (★本 job 实测踩到的坑★)

1. ★**★rc 必须用 `python3 cmd > out 2>&1; echo $?` 捕获, 不许用 `cmd | tail -N` 后面那个 `$?` (★那是管道尾巴的 rc, 不是脚本的 rc★)★** ⇒ ★★本 job 自己就差点被 `... | tail -20` 骗过去★★ ★
2. ★**★「M-09 / M-15 现在就是红的」这件事本身是一个发现, 但【红】不等于【有缺陷】★★** ⇒ ★**要区分两种情况: ① 判据是真的判红, 只是 rc 没带出来 (★那就该补传播★) ② 判红是【现状已知且已被 main 裁过】(★例如 U-1 没拍、板框第一问还没答 ⇒ 那几件本来就该红★) ⇒ ★**你的 §2 必须把这两类分开标★, 不许混成一类★** ★
3. ★**别去重做 ISS-316 / ISS-341 / ISS-415 / ISS-429 的活** ★ ⇒ ★**你的增量是【验收判据本身有没有牙齿】, 不是【这些件的判据数对不对】★★ ★
4. ★**★写分片必须走 `state/frag_write.py --agent mech-lead` (★禁止 `open(p,"w")`★)★** ★
5. ★**★每做完一件交付物立刻落盘 (★先落盘, 后汇报★) ★** ⇒ ★**子会话随时可能被 provider 共因掐死, 攒到最后 = 全丢★** ★
6. ★**★交卷页 + 自有分片 优先 (★这两个才是 main 签收的凭据, 先写完★) ★** ⇒ ★**时间紧就交「交卷页 + 分片 + 短报告」, 剩下的写进交卷页「未完成项」段, 不许交半份然后什么都不留★** ★
