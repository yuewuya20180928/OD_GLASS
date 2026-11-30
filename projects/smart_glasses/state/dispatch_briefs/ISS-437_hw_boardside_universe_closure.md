# ISS-437 · hw-lead · 「板那一趟」【板侧项全集】收口 (S0) · ★落 9 条 + 同步 4 闸口径 + 修 1 处闸 bug·零写板·零落表·不代拍★

【项目总工派活 · 队列自动派活 · 闭环 ISS-437】你是 **硬件总工 (hw-lead)**。

★★【★★★ 本单是什么 / 不是什么 ★★★】★★
★**本单 = 纯查证 + 纯分析 + 【落盘收口】(★改 5 个既有文件的指定位置·main 逐条授权·见 §3★) + 新建真相页 + 交卷页 + 自有分片登记** ★
★**本单【不是】= 动板 / 改 `HW/netlist_v1.csv` / 改 `HW/netlist_v1_pins.csv` / 改 `HW/BOM_v1.csv` / 改清单页里【既有 33 条】的正文 / 删减任何闸的判据方向 / 挂链 / 代老板拍板 / 自签 `state/issue_log.yaml`** ★

★**本单要回答的唯一问题**: ★**「板那一趟」开工前, 【板侧项全集】到底齐没齐? ★四个独立机器闸现在同时判红, 而它们数的漏项【其实是同一批 9 条】⇒ ★落一次能不能让 4 个闸一起转绿? ★还是它们的口径本来就互相矛盾 (目标计数 38 vs 实际 42 · SOURCES 12 vs 实际 14)?** ★

---

## ★0 · 题面基线 (★全部本 job 本机实读 + 本机实跑, 零抄任何 agent 报告★)★

★**本 job (cron fb67af40) 于 2026-11-30 11:0x~11:2x 本机实跑四个闸, 逐条读数如下** ★

### ★0-1 · 覆盖度闸 (★基线是绿的·本单要保持它绿★)★

```
python3 HW/check_onepass_preflight_coverage.py        ⇒ rc=0
P1 清单可解析: 条目 33 条 · 9 字段齐全且非空 ✔
P2 归属步: S1=1 S2=3 S3=2 S4=4 S5=1 S6=10 S7=2 S8=1 S9=1 S10=5 S11=1 S12=1 S13=1 ✔ (S1~S13 每步都被覆盖)
P3 判据命令真存在 ✔   P4 覆盖度: 26 个标记全在 ✔ + 作业包 §0.2③ ①~⑦ 七个子项全绑上 ✔
P5 5 个现状探针 = 盘面实测 ✔   P6 受保护 5 件 md5 逐字节不变 ✔
```

★**⇒ 盘面事实 (本 job 实读代码, 不是抄)★** ★
- ★**清单页 = `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` §2 = 33 条 (B01~B33)★**
- ★**覆盖度闸 = `HW/check_onepass_preflight_coverage.py`★**
  - ★`SOURCES` (L98-100) = 11 个: ISS-239 / ISS-241 / ISS-244 / ISS-247 / ISS-266 / ISS-269 / ISS-271 / ISS-274 / ISS-276 / ISS-283 / ISS-290 ★**
  - ★`MARKERS` (L87-89) = 26 个 ★**
  - ★`WP02_BINDING` (L251-258) = 只认 ①~⑥ · `WP02_ORDINALS` (L265) = `①②③④⑤⑥⑦⑧⑨⑩` ★**
- ★**P4 的「来源不明」判据 (L376-378)**: ★`source_iss` 不在 `SOURCES` 里 ⇒ 判红 ⇒ ★**所以 `SOURCES` 不扩容 ⇒ 新条目加进去也是红的★** ★

### ★0-2 · 四个闸同时红的【逐条读数】(★本 job 本机实跑·逐字摘★)★

| 闸 | rc | 红在哪 | 红的到底是什么意思 |
|---|:--:|---|---|
| ★`HW/check_onepass_preflight_coverage.py` ★ | **0** | — | ★**绿** (33 条的现状是齐的) ★ |
| ★`HW/check_onepass_boardside_action_spec.py` ★ (★ISS-435 的闸·11:1x 已签收★) | **1** | ★**T2** ★ | ★**T1/T3/T4/T5 全绿**; ★T2 红 = 规格页 9 条 (B34~B42) 的 `source_iss` (ISS-427 ×3 / ISS-430 ×1 / ISS-354 ×5) **不在 `SOURCES` 里** ⇒ 「来源不明」⇒ 这 9 条落不进清单页 ★ |
| ★`HW/check_onepass_boardside_universe_delta.py` ★ (★ISS-431 的闸·11:0x 已签收★) | **1** | ★**T1 / T2 / T3 / T4** ★ | ★**T2 增量差集红 = 4 条新板侧动作没进全集**: D1_ID_DETECT_ENC (ISS-427) / D2_LIGHT_5V_SOURCE (ISS-427) / D3_LED_G_ESCAPE (ISS-427) / D4_TP_CSI_RELOC (ISS-430) ★ · ★**T3 老账复核红 = ISS-412 那 5 条至今一条未销**: A-SILK-SOM-PIN1 / A-LAND-LOADSW / A-FP-5REF-SWAP / A-FP-6LDO-TPS7A20 / A-PADNET-Q1Q2 ★ · ★**T4 来源单闭合红 = ISS-427 / ISS-430 不在 `SOURCES` 里** ⇒ 「就算把 item 加进清单页, 覆盖度闸 P4 也会判来源不明」 ★ · T1 红 = 台账窗口内签收单 ISS-431 / ISS-435 带出的板侧动作【没被注册表登记】 ★ · T5/T6/T7 绿 ★ |
| ★`HW/check_onepass_veto_to_boardside_gap.py` ★ (★ISS-412 的闸★) | **1** | ★**T2** ★ | ★**差集红 = 5 条板侧动作没进全集**: V-1 的 4 个 SoM 座 pin-1 极性丝印/缺口 · V-3c 的 U_EN_SW/U_PWR_SW land 换 UQFN-4 · V-3 的 Q1/Q2→VSON-8 + 同族 6 只 TPS7A20 LDO · V-3b 的 Q1/Q2 pad→net 按真实脚号重排 ★ |
| ★`HW/check_onepass_patch_landing_gate.py` ★ (★ISS-414 的闸·§7.1 落地闸★) | **1** | ★**T1 / T2 / T3 / T4** ★ | ★**T1** = `SOURCES` 缺 `ISS-354` · 成员数 11 ≠ 目标 12 ★ · ★**T2** = `MARKERS` 缺 `U_PWR_SW` · 26 ≠ 目标 27 ★ · ★**T3** = 清单页 §2 没有 id 以 `B34_`~`B38_` 开头的条目 · 条目总数 33 ≠ 目标 38 ★ · ★**T4** = 作业包 §0.2③ 解析出的子项数 7 ≠ 目标 12 (缺 ⑧~⑫) · `WP02_BINDING` 不认 ⑧~⑫ · `WP02_ORDINALS` 不含 ⑪⑫ ★ · T5 绿 (零挂链 + 板三证 + outbox 不动) ★ |

### ★0-3 · ★★★【本单最重要的一条合成 (★本 job 本机做的交叉, 没人做过★)】★★★ ★

★**把上面 4 个闸数的漏项【逐条并排】, 结论是: ★★它们数的【就是同一批 9 条】★★ ★

| # | ISS-435 规格页 id | ★universe_delta 的名字★ | ★veto_to_gap 的来源★ | 来源单 |
|---|---|---|---|---|
| 1 | ★`B34_ID_DETECT_ENC` ★ | D1_ID_DETECT_ENC (ID_DETECT_0/1 编码网络重做) | — | ISS-427 |
| 2 | ★`B35_LIGHT_5V_SOURCE` ★ | D2_LIGHT_5V_SOURCE (LIGHT_5V 相机 VCC5V 板面无源 ⇒ 补一颗真) | — | ISS-427 |
| 3 | ★`B36_LED_G_ESCAPE` ★ | D3_LED_G_ESCAPE (LED_G 逃逸策略, J_SOM_P4 0.40mm 针距 ⇒ 0.200mm 边缘净距) | — | ISS-427 |
| 4 | ★`B37_TP_CSI_RELOC` ★ | D4_TP_CSI_RELOC (TP_CSI_* 四只 TP 落位挪出 SOM_AREA 承载区) | — | ISS-430 |
| 5 | ★`B38_SOM_PIN1_SILK` ★ | A-SILK-SOM-PIN1 (老账) | ★V-1★ | ISS-412 老账 |
| 6 | ★`B39_LOADSW_UQFN4_LAND` ★ | A-LAND-LOADSW (老账) | ★V-3c★ | ISS-412 老账 |
| 7 | ★`B40_FP_5REF_SWAP` ★ | A-FP-5REF-SWAP (老账) | ★V-3★ | ISS-412 老账 |
| 8 | ★`B41_FP_TPS7A20_FAMILY` ★ | A-FP-6LDO-TPS7A20 (老账) | ★V-3★ | ISS-412 老账 |
| 9 | ★`B42_Q1Q2_PADNET` ★ | A-PADNET-Q1Q2 (老账) | ★V-3b★ | ISS-412 老账 |

★**⇒ ⇒ 落一次 (9 条进清单页 §2) + 一次扩容 (`SOURCES` +3) ⇒ 4 个闸的【红项来源】同时消失 ⇒ 这不是四个活, 是一个活★** ★

★**⇒ ★★但 4 个闸的【目标计数】互相不一致, 这是本单的第二半 (★不许糊过去★)★★ ★
- ★**`SOURCES`**: patch_landing_gate 要 **12** (只加 ISS-354), 而 boardside_action_spec 要 **ISS-354 + ISS-427 + ISS-430** ⇒ ★**实际必须是 14** ★
- ★**清单页条目数**: patch_landing_gate 要 **38** (33 + 5), 而实际要落 **9** 条 ⇒ ★**实际必须是 42** ★
- ★**`MARKERS`**: patch_landing_gate 要 **27** (只加 `U_PWR_SW`), 而 9 条动作的载体含 `LIGHT_5V` / `R_PU_ID0` / `U_PWR_SW` / `ID_DETECT_0` / `ID_DETECT_1` / `TP_CSI_*` / `Q_PG` / `J_SOM_P1`~`P4` / `U_EN_SW` / `U_BATPROT` / `U_LDO_S28` / `U_LDO_IO18` / `U_LDO_L18` / `U_LDO_IO33` … ⇒ ★**实际要按 9 条的载体逐条配, 不能只加一个** ★
- ★**作业包 §0.2③**: 现在 7 个子项 (①~⑦, ⑦ 是零板改项) ⇒ 目标 **12** (加 ⑧~⑫) ⇒ 覆盖度闸的 `WP02_BINDING` 必须认识 ⑧~⑫, `WP02_ORDINALS` 必须含 ⑪⑫ ⇒ ★**否则加了子项也数不出来 (★patch_landing_gate T4 已经点名这句★)★** ★

### ★0-4 · ★★★【还有一处【真 bug】: 落完 9 条, `veto_to_boardside_gap` 还是红】★★★ ★

★**`HW/check_onepass_patch_landing_gate.py` 自己的输出末尾逐字写着 (★本 job 实跑原文★)** ★
> ★【提示·不参与 rc】: T1~T5 全绿 只等于【P1~P5 落了】, 不等于 ISS-412 闸会转绿 —— ISS-412 闸的 T2「§2 逐条表」登记通道在现码下打不中 (★`t in it` 里 it 是 dict ⇒ 判的是键名★)★

★**⇒ ⇒ `HW/check_onepass_veto_to_boardside_gap.py` 的 T2 差集匹配逻辑是坏的 (拿 token 去 `in` 一个 dict ⇒ 只命中键名) ⇒ ★★你把 9 条落进清单页之后, 它照样红 ⇒ ⇒ 这不是「现状红」, 是【闸坏了】⇒ ★★按 L-40 (误报要修闸不修产物 + 每次放宽必须配反向用例) + L-47 (假红修在产生点), 这一处必须在本单里修掉: 修那处匹配逻辑 (让它按【条目内容】而不是【dict 键名】判命中), 并配一条反向用例证明【删掉任一新条目 ⇒ 它当场判红】★** ★

### ★0-5 · 板三证 (★本单零写板 ⇒ 这三个数前后必须逐字不变★)★

| 件 | md5 | size | mtime |
|---|---|---|---|
| ★`HW/PCB/demo_mainboard.kicad_pcb` ★ | `611b869e13518c3c023fb178f91a0075` | 4940213 | `2026-11-06 07:07:17` |
| ★`HW/PCB/demo_mainboard.kicad_pro` ★ | `3e504d2be83152e337949723e909be1b` | — | — |
| ★`HW/netlist_v1.csv` ★ | `6aee500e60ba0732f83a9cf557ba90ab` ★落表台账登记值★ | — | — |
| ★`HW/netlist_v1_pins.csv` ★ | `9174309df1ec9411ac8e8d9e80ee386a` ★落表台账登记值★ | — | — |
| ★`HW/BOM_v1.csv` ★ | `5b9993992405904a60ac96a020b375d8` ★落表台账登记值★ | — | — |

---

## ★1 · 本单要交的东西 (★五件, 缺一件不算交卷★)★

### ★★① 真相页 (★新建) ★★
★**★新建★ `HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_CLOSURE.md`** ★
- ★§0 · 题面基线 (把 §0-1~§0-4 的四个闸读数原样落进去 + 每个读数标明是哪台命令跑出来的) ★
- ★§1 · ★★9 条逐条落表表★★ (★列: id / 动作名 / 载体(位号+网名) / source_iss / 落进步 / 板 md5 会不会变 / 判据命令 / 前置依赖 / 验收判据 ★九字段·从 `HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md` 逐字搬, 不许改写语义★) ★
- ★§2 · ★★4 闸口径对照表 + 目标计数同步表★★ (★现值 / 4 个闸各自要求 / 真值 / 依据★) ★
- ★§3 · ★★`veto_to_boardside_gap` T2 匹配 bug 的定位 + 修法 (★逐字给出 file:line★) ★
- ★§4 · 反向用例清单 (★每个改动配一条「改坏了就判红」的用例★) ★
- ★§5 · 零写板 / 零落表 / 零挂链 自证 ★

### ★★② 清单页落 9 条 (★★main 授权: 允许改这个既有文件的【追加区】, 不许动既有 33 条一个字节★)★★ ★
★**`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` §2**: ★追加 `B34_*` ~ `B42_*` 共 9 条 ★
- ★每条 9 个字段 (`id`/`source_iss`/`title`/`current_state`/`action`/`criterion`/`step`/`blocked_by`/`evidence`) ★**全部非空** (★P1 会判红★) ★
- ★`step` ∈ S1~S13 (★P2 会判红★) · ★`criterion` 里引用的脚本文件【必须真实存在】 (★P3 会判红★) ★
- ★`current_state` 里标 [实测] 的值必须与盘面一致 (★P5 会拿探针实测对拍★) ⇒ ★**你必须自己跑一遍那 5 个探针命令, 不许抄我上面的转述★** ★
- ★**既有 33 条 (B01~B33) 的正文一个字不许改** ★ (★追加式·只许往后加★) ★

### ★★③ 覆盖度闸扩容 (★★main 授权: 允许改这几处, 不许放宽任何判据方向★)★★ ★
★**`HW/check_onepass_preflight_coverage.py`**: ★
- ★`SOURCES`: ★**只加不减** ★ 加 `ISS-354` / `ISS-427` / `ISS-430` ⇒ ★**11 → 14** ★ (★先例: ISS-283 加 ISS-283 · ISS-343 加 ISS-290, 两处都写明「只加成员·一个都不减·不放宽任何判据」★) ★
- ★`MARKERS`: 按 9 条动作的载体逐条配 (★至少含 patch_landing_gate 点名的 `U_PWR_SW`★) ⇒ ★**26 → N** ★ (★N 由你按载体实算, 不许拍脑袋★) ★
- ★`WP02_BINDING`: 认识 ⑧~⑫ (★每条绑定到它该覆盖的清单 item + 覆盖令牌★) ★
- ★`WP02_ORDINALS`: `①②③④⑤⑥⑦⑧⑨⑩` → ★**含 ⑪⑫** ★
- ★★`--selftest` 必须补反向用例: ★① 从 `SOURCES` 删任一新来源单 ⇒ 判红 ② 从 `MARKERS` 删任一专属 marker ⇒ 判红 ③ 从清单页删任一新条目 ⇒ 判红 ★★

### ★★④ 作业包 §0.2③ 扩到 12 个子项 (★main 授权★)★★ ★
★**`HW/PCB/BOARD_ONEPASS_WORKPACKET.md` §0.2 ③ 那一行的「板侧改动清单」**: ★7 → 12 子项 (★加 ⑧~⑫·对应 §1 表里 9 条里的 5 条板改项 + 其余项★) ★
★**注意**: ★`parse_wp02_board_changes()` (★覆盖度闸 L271 附近★) 是【现场解析】那一行的 ⇒ ★**你改这一行 ⇒ 解析结果就变 ⇒ 闸会跟着变 ⇒ 这是设计意图, 不是漏洞★** ★

### ★★⑤ 落地闸的目标计数同步 + veto 闸的 bug 修 (★main 授权·★必须配反向用例★)★★ ★
- ★**`HW/check_onepass_patch_landing_gate.py`**: ★把 T1/T2/T3/T4 的【目标计数】同步到 §2 的真值 (★`SOURCES` 12→14 · `MARKERS` 27→N · 清单条目 38→42 · §0.2③ 子项数保持 12★) ★★**只许同步「目标计数」, 不许动任何一条判据的方向 (★不许把「没有 ⇒ 红」改成「没有 ⇒ 警告」★) ★**
- ★**`HW/check_onepass_veto_to_boardside_gap.py`**: ★修 T2 的匹配逻辑 (★按条目内容判命中, 不许拿 token 去 `in` dict 键名★) ★ + ★配反向用例: 删掉任一 9 条中的任一条 ⇒ 该闸当场判红★ ★
- ★**这两个闸的 `--selftest` 必须 rc=0** ★

### ★★⑥ 交卷页 + 自有分片 (★签收凭据★)★★ ★
- ★**★新建★ `HANDOFF/2026-11-30_hw-lead_ISS437_板侧项全集收口.md`** (★B0~B6 块齐全★) ★
- ★**`state/fragments/hw.yaml`**: ★**必须走 `python3 state/frag_write.py --agent hw-lead ...`** (★禁止 `open(p,"w")`★) ★

---

## ★2 · 验收判据 (★main 会逐条实跑, 你必须自己先跑一遍并把输出贴进交卷页★)★

| # | 命令 | ★必须的结果★ |
|---|---|---|
| 1 | `python3 HW/check_onepass_preflight_coverage.py` | ★**rc=0** · P1~P6 全绿 · 条目数 = 42 (★你落 9 条后的数★) ★ |
| 2 | `python3 HW/check_onepass_preflight_coverage.py --selftest` | ★**rc=0** · 末行 `ALL TESTS PASS` ★ |
| 3 | `python3 HW/check_onepass_boardside_action_spec.py` | ★**rc=0** (★T2 必须转绿★) ★ |
| 4 | `python3 HW/check_onepass_boardside_universe_delta.py` | ★**rc=0** (★T1/T2/T3/T4 全转绿★) ★ |
| 5 | `python3 HW/check_onepass_veto_to_boardside_gap.py` | ★**rc=0** (★★修完 bug 后才可能绿★) ★ |
| 6 | `python3 HW/check_onepass_patch_landing_gate.py` | ★**rc=0** ★ |
| 7 | `python3 HW/check_onepass_commit_order.py` | ★**rc=0** (★不许破「板只改一次」的时序不变量★) ★ |
| 8 | ★板三证 + 三张真源表 md5 ★ | ★**逐字等于 §0-5 的值** ★ |
| 9 | `python3 state/merge.py` | ★**rc=0** ★ |
| 10 | `python3 state/gate_check.py` | ★**Q1 = 18/18** ★ |
| 11 | ★占位符扫描 (真相页 + 交卷页) ★ | ★**0** ★ |

★**★★你交卷页里【不许】出现这四种说法 (★main 签收时会逐条对拍★)★★ ★
★★① 「已落, 应该绿了」⇒ ★**必须贴实跑输出 + rc★** ★★② 「闸坏了, 我先不修」⇒ ★**§0-4 那处 bug 就在本单范围里★** ★★③ 「目标计数等 main 拍」⇒ ★**§0-3 已给出真值 (42 / 14 / N), 本单定的是「同步到真值」不是「拍一个新数」★** ★★④ 「其它闸我看过是红的, 与我无关」⇒ ★**四个闸的红项来源是同一批 9 条, 你落完还红就是你的活没干完★** ★★

---

## ★3 · main 的逐条授权 (★本单【改既有文件】的清单, 超出清单的一律不许碰★)★

★**允许改 (且只能按这个范围改)**: ★
1. ★`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` §2: ★**只许追加** `B34_*`~`B42_*` 9 条, 既有 33 条一字不许动 ★
2. ★`HW/PCB/BOARD_ONEPASS_WORKPACKET.md` §0.2 ③: ★**只许加** ⑧~⑫ 五个子项, 既有 ①~⑦ 一字不许动 ★
3. ★`HW/check_onepass_preflight_coverage.py`: ★**只许动** `SOURCES` (只加 3 个) / `MARKERS` (只加) / `WP02_BINDING` (只加 5 个 ordinal) / `WP02_ORDINALS` (只加 ⑪⑫) / `--selftest` (只许加反向用例) ★★**其余一字不许动 (★尤其 P1/P2/P3/P5/P6 的判据方向★)★★ ★
4. ★`HW/check_onepass_patch_landing_gate.py`: ★**只许动** T1/T2/T3/T4 的【目标计数】+ `--selftest` 加反向用例 ★★**判据方向一字不许动★** ★
5. ★`HW/check_onepass_veto_to_boardside_gap.py`: ★**只许动** T2 的匹配逻辑 (★修 bug★) + `--selftest` 加反向用例 ★★**其余判据一字不许动★** ★
6. ★**新建**: 真相页 / 交卷页 / `logs/iss437/` / `tmp/iss437/` (★沙盒只落项目盘★) ★

★**不许改 (★碰了就是越界★)**: ★`HW/PCB/demo_mainboard.kicad_pcb` · `HW/PCB/demo_mainboard.kicad_pro` · `HW/netlist_v1.csv` · `HW/netlist_v1_pins.csv` · `HW/BOM_v1.csv` · `state/gen_pcb_netlist_board.py` · `state/gate_check.py` (★挂链是 main 的地界★) · `state/issue_log.yaml` (★签收是 main 的地界★) · `state/fragments/sw.yaml` / `mech.yaml` / `pm.yaml` ★

---

## ★4 · 边界与纪律 (★逐条自证★)★

| # | 边界 | 自证方式 |
|---|---|---|
| 1 | ★**零写板** ★ | ★板 md5 / size / mtime 三证交卷前后逐字节相同 ⇒ §0-5 ★ |
| 2 | ★**零落表** ★ | ★网表 / 脚表 / BOM 三件 md5 交卷前后逐字节相同 (★走落表台账登记值对拍, 别拿旧基线★) ★ |
| 3 | ★**零挂链** ★ | ★`grep -c` 新闸名 在 `state/gate_check.py` ⇒ **0** ★ |
| 4 | ★**零改既有判据方向** ★ | ★§3 授权表逐条对拍: 每个既有文件的 diff 只落在授权的那几行 ★ |
| 5 | ★**不放宽闸** ★ | ★凡改判据的地方都配了反向用例 (★删条目/删 marker/删来源单 ⇒ 必红★) ★ |
| 6 | ★**不代老板拍** ★ | ★板框第一问 (甲/乙) / P7 / C4 一件都不碰; 你只交「板侧项全集齐没齐」的机器读数 ★ |
| 7 | ★**不自签台账** ★ | ★`state/issue_log.yaml` 一个字节不许碰 ★ |
| 8 | ★**只写本任务允许的文件** ★ | ★见 §3 授权表 ★ |
| 9 | ★**零外发** ★ | ★零邮件 / 零询价 / 零问询 / 零采购 (★老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料★) ⇒ ★缺口一律【自己网上查】+ 标证据等级 ([官网]/[实测]/[媒体]/[推算]/[0数据]) + 查不到就写降级方案 ★ |
| 10 | ★**先落盘, 后汇报** ★ | ★每做完一件交付物立刻落盘 (★子会话随时可能被 provider 共因掐死, 攒到最后 = 全丢★) ★ |

---

## ★5 · 特别提醒 (★本 job 实跑时踩到 / 看到的坑★)★

1. ★★**rc 必须用 `cmd > out 2>&1; echo $?` 捕获, 不许用 `cmd | tail -N` 后面那个 `$?` (★那是管道尾巴的 rc★)★★ ★
2. ★★**四个闸的目标计数不一致 (38 vs 42 / 12 vs 14 / 27 vs N) —— 这不是「闸坏」, 是【§7.1 的目标值写于只有 5 条差集的时候】⇒ 你的活就是把目标同步到真值 + 配反向用例, 不是去改判据方向★★ ★
3. ★★**`veto_to_boardside_gap` 的 T2 匹配 bug 是【真 bug】不是「现状红」⇒ 修在产生点 (改那处匹配), 不许用「再加一条清单条目」去糊★★ ★
4. ★★**P5 会拿 5 个探针命令实跑对拍 `current_state` ⇒ 你写的现状值必须是你自己跑出来的, 不许抄交卷页/我题面里的转述★★ ★
5. ★★**`WP02_ORDINALS` 不含 ⑪⑫ ⇒ 作业包就算写了 12 项, 加严块也只会数出 10 项 ⇒ 这是 patch_landing_gate T4 逐字点名的那一行, 别漏★★ ★
6. ★★**`SOURCES` 只加不减 (★先例: ISS-283 / ISS-343 两处注释都写着「只加成员·一个都不减·不放宽任何判据」★)⇒ 不许为了「让闸绿」把某条判据改成白名单★★ ★
7. ★★**写分片必须走 `state/frag_write.py --agent hw-lead` (★禁止 `open(p,"w")`★)★★ ★
8. ★★**交卷页 + 自有分片 优先 (★这两个才是 main 签收的凭据, 先写完★) ★** ⇒ ★时间紧就交「交卷页 + 分片 + 短报告」, 剩下的写进交卷页「未完成项」段, 不许交半份然后什么都不留★ ★
9. ★★**占位符扫描 = 0 (★真相页 + 交卷页都要扫★)★★ ★

---

## ★6 · 额外纪律 ★★

★**① 写分片必须用 `state/frag_write.py` (禁止 `open(p,"w")`) ② 只写本任务允许的文件 (§3 授权表), 不碰别人的 ③ 证据分级 [官网]/[实测]/[媒体]/[推算]/[0数据] 必须标 ④ ★不许外发任何邮件/询价/问询/采购 (老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料) ⇒ 缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案 ⇒ 没有"批一句可以发"这个选项 ⑤ 交卷前跑 `python3 state/merge.py` (rc 必须 0) && `python3 state/gate_check.py` (Q1 必须 18/18) 并把输出贴进回复★**
