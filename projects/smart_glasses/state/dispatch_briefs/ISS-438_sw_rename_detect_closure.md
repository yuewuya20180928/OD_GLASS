# ISS-438 · sw-lead · 「板那一趟」S1 改名当天 · SW 侧【改名漂移检测面】收口 (★执行 ISS-422 已签收的修复规格·零写板·零落表·不代拍★)

【项目总工派活 · 队列自动派活 · 闭环 ISS-438】你是 **固件总工 (sw-lead)**。

★★【★★★ 本单是什么 / 不是什么 ★★★】★★
★**本单 = 执行一份【已经签收的规格】+ 落地一个【已经存在但天天判红】的机器闸 + 新建真相页 + 交卷页 + 自有分片登记** ★
★**本单【不是】= 改 `HW/netlist_v1.csv` / 改 `HW/netlist_v1_pins.csv` / 改 `HW/BOM_v1.csv` / 动板 / 改 `state/gate_check.py` (★挂链是 main 地界★) / 改既有 SW 文档正文 / 代老板拍板 / 自签 `state/issue_log.yaml` / 改 `logs/iss321/rename_sets.json` (★留证目录·边界明令不许拷进仓★)** ★

★**本单要回答的唯一问题**: ★**「板那一趟」S1 = 位号改名 186 条 (★`logs/iss321/rename_sets.json` 实读★) ⇒ ★改完名之后, 有没有一道闸能保证【改了名没人抓】这件事不会发生? ★今天实测: 【改了名没人抓】的候选有 5 条, 且【改名漂移检测面本身已经失守 139 条】⇒ ★本单要把这条防线真正立起来 (不是加注释, 是让机器判红)** ★

---

## ★0 · 题面基线 (★全部本 job 本机实读 + 本机实跑, 零抄任何 agent 报告★)★

★**本 job (cron fb67af40) 于 2026-11-30 11:0x~11:3x 本机实跑, 逐条读数如下** ★

### ★0-1 · 规格已签收, 但【只出了规格, 一行都没执行】★

★**`SW/BOARD_ONEPASS_SW_RENAME_DETECT_REPAIR_SPEC.md`** (★ISS-422 的真相页·已签收★) 逐字写:
- ★§4 开头: ★**「main 已裁 (2026-11-29 21:3x): 重建时机 = 那一趟 S1 之前, 且【一次建到位】⇒ ★★本单不重建冻结表★★ (★那要改已签收件 `check_sw_ref_reachability.py` 的 `DESIGNATOR_REGISTRY`★) ⇒ ★★本单只出: 重建的时点规格 + 重建命令的机器可判校验口径★★」** ★
- ★§4 结尾: ★**「上面的命令本单【一条都没有执行】⇒ ★`SW/tools/check_sw_ref_reachability.py` 的 md5 至今仍是 `1c4e74aafd772e84c7908f7e199d7208` (★与开工前逐字相同★)」** ★
- ★§6 开头: ★**「main 已裁 (Q7): 仓内新建一份【受控真源】, 但本单只出规格, 不建文件 ⇒ ★★本单的新闸 T4 今天必然判红 (★设计意图·§8 写明「它今天为什么红 / 什么时候能转绿」★)」** ★

★**⇒ ⇒ 【规格已写好 · 落地一步没做】⇒ 这就是本单: 执行它, 并让那道闸真的转绿★** ★

### ★0-2 · 本 job 实跑那道闸 (`SW/tools/check_sw_rename_detect_repair.py`) ⇒ rc=1, 逐条读数 ★

```
T1 收窄后果计量 ⇒ ✘ 红
   源闸现状 NET_COLUMNS = ['net','node1','node2','board'] · 推荐收窄口径 = ['net']
   网名索引条数: 收窄前 654 · 推荐收窄 164
   场景 P1: 新增抓到 123 条 · 丢失 0 条 · 误伤 0 条 (★真网名被当位号 0 条★)
      收窄前落空 128 条 · 收窄后落空 5 条
   场景 P2: 新增抓到 0 条 · 丢失 0 条 · 误伤 0 条
      收窄前落空 4 条 · 收窄后落空 4 条
   ★场景 P1 落空清单: CHG_GND_STAR, J_DEBUG, L_CHG, R_SER_SPI_CSn, SW_KEY_CAM
   ★场景 P2 落空清单: CHG_GND_STAR, L_CHG, R_SER_SPI_CSn, SW_KEY_CAM

T2 永久落空判据 ⇒ ✘ 红
   冻结表=current: P2 落空 4 条 ['CHG_GND_STAR', 'L_CHG', 'R_SER_SPI_CSn', 'SW_KEY_CAM']
      ★CHG_GND_STAR ⇒ NET_NAME (C11)   ★L_CHG ⇒ DOC_INTERNAL (C10)
      ★R_SER_SPI_CSn ⇒ DOC_INTERNAL (C7)   ★SW_KEY_CAM ⇒ DOC_INTERNAL (C13)
   冻结表=rebuilt: P2 落空 0 条 []

T3 源表新鲜度 ⇒ ✘ 红
   源表 74 条 · 现跑重建 213 条 · 缺 139 条 · 陈旧 0 条

T4 仓内真源接口 ⇒ ✘ 红
   路径 SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json · 存在 False (★降级口径★)

T5 P1/P2 重算 ⇒ ✘ 红   T6 零写板自证 ⇒ ✔ 绿
```

★**⇒ 本 job 的三条硬结论 (★不是抄·是本机实跑出来的★)★ ★
★★**① 「改了名没人抓」的候选 = 5 条 (CHG_GND_STAR / J_DEBUG / L_CHG / R_SER_SPI_CSn / SW_KEY_CAM) —— 它们的改名后判定【落不进** `FAIL_CLASSES = ("DESIGNATOR_DRIFT", "DESIGNATOR_MISSING")` (★`SW/tools/check_sw_ref_reachability.py` L259★) ⇒ ⇒ 闸看不见它们 ⇒ ⇒ 这 5 条必须能落进 `FAIL_CLASSES` 才算防线成立★★ ★★
★★**② 改名漂移检测面【已失守 139 条】: 源文件里的冻结表只有 74 条, 而用该闸自己的 `--freeze-registry` 今天现跑重建出 213 条 ⇒ 差 139 条抓不到 (★`SW/ONETRIP_SW_SAMEBATCH_RENAME_LIST.md` §1-1-3 自己写着这条表是「C2 改名漂移」的唯一判据源★)★★ ★★
★★**③ 收窄 `NET_COLUMNS` 是【净收益】不是收紧损失: 新增抓到 123 条 · 丢失 0 条 · 误伤 0 条 (★真网名被当位号 0 条★) ⇒ 【网名索引 654 → 164】★★**

### ★0-3 · 本 job 实跑: 源闸今天是绿的 (★改它不许把它改红★)★

| 命令 | rc | 读数 |
|---|:--:|---|
| `python3 SW/tools/check_sw_ref_reachability.py --brief` | **0** | ★判决「✔ 绿 (rc=0): SW 侧引用的位号全部可达, 真隐患在基线内」★ |
| `python3 SW/tools/check_sw_ref_reachability.py --selftest` | **0** | ★**反向用例: 7/7 通过** · 末行「✅ 反向用例全抓到 ⇒ 判据真在被读」★ |
| `python3 SW/tools/check_sw_rename_detect_coverage.py` | ★**待你实跑** ★ | ★★它也 import 这个源闸 (★`check_sw_rename_detect_coverage.py` L143/L358/L359/L413/L507/L677/L707★) ⇒ ★它会跟着你改的东西一起动★ ★ |
| ★`SW/tools/check_sw_ref_reachability_v2.py` · `check_sw_ref_reachability_v2_selftest.py` · `check_sw_gate_chain_coverage.py` · `check_sw_gate_health.py` · `check_sw_silent_skip_guard.py` · `check_sw09_patch_dryrun.py` · `check_sw_mustchange_face_impact.py` ★ | ★**待你实跑** ★ | ★★**七个 import 同一个源闸的脚本** (★`grep -rln "check_sw_ref_reachability" --include=*.py SW/` 实读★) ⇒ ★★你改源闸 ⇒ 这七个全受影响 ⇒ ★★【每一个的前后 rc 都必须记进交卷页, 不许有一个默默变红】★★ ★ |

### ★0-4 · 板三证 (★本单零写板 ⇒ 这三个数前后必须逐字不变★)★

| 件 | md5 | size | mtime |
|---|---|---|---|
| ★`HW/PCB/demo_mainboard.kicad_pcb` ★ | `611b869e13518c3c023fb178f91a0075` | 4940213 | `2026-11-06 07:07:17` |
| ★`HW/netlist_v1.csv` ★ | `6aee500e60ba0732f83a9cf557ba90ab` ★落表台账登记值★ | — | — |
| ★`HW/netlist_v1_pins.csv` ★ | `9174309df1ec9411ac8e8d9e80ee386a` ★落表台账登记值★ | — | — |
| ★`HW/BOM_v1.csv` ★ | `5b9993992405904a60ac96a020b375d8` ★落表台账登记值★ | — | — |
| ★`SW/tools/check_sw_ref_reachability.py` (★★本单【授权改】的那一件★★) ★ | ★**旧值 `1c4e74aafd772e84c7908f7e199d7208`** ★ (★规格页 §4 逐字登记★) ★ | — | — |

---

## ★1 · 本单要交的东西 (★五件, 缺一件不算交卷★)★

### ★★① 真相页 (★新建·★不碰任何既有页正文★)★★ ★
★**★新建★ `SW/BOARD_ONEPASS_RENAME_DETECT_CLOSURE.md`** ★
- ★§0 · 题面基线 (把 §0-1~§0-3 的读数原样落进来 + 每条标明是哪台命令跑出来的) ★
- ★§1 · ★★5 条落空的逐条处置 (★每条: 旧名 / 改名后落进哪个分类 (C7/C10/C11/C13 …) / 为什么落不进 `FAIL_CLASSES` / 你让它落进 `FAIL_CLASSES` 的办法 / 反向用例★) ★
- ★§2 · ★★冻结表重建的完整留痕 (★§4-3 三步命令的实跑输出 + 前后条数 + 集合相等的校验结果 + 139 条差集的处置说明★) ★
- ★§3 · ★★受控真源 ★新建★ `SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json` 的落地说明 (★格式 `sw-rename-truth-source/v1`·§6-2 字段口径·§6-3 接口规格·fail-closed 语义★) ★
- ★§4 · ★★「源表新鲜度」判据的落地 (★§5-1★) + 「不许拿建闸日的数当期望值」的机制说明 ★
- ★§5 · 七个 import 源闸的脚本的前后 rc 对照表 ★
- ★§6 · 零写板 / 零落表 / 零挂链 自证 ★

### ★★② 收窄 `NET_COLUMNS` (★★main 授权·★只许改这一行★★)★★ ★
★**`SW/tools/check_sw_ref_reachability.py` L125**: ★`NET_COLUMNS = ("net", "node1", "node2", "board")` → ★`("net",)` ★
- ★**只许收窄, 不许加别的列** · ★不许改 `classify()` 的分类优先级 (§1-2 规格里逐字写着「C3 会盖住 C2/C14」⇒ 改优先级 = 改判据方向 = 不许) ★
- ★**改完源闸裸跑必须还是 rc=0** (★今天盘面 §1-4 逐字写着「收窄不改变今天·只改变改名后」★) ★

### ★★③ 5 条落空 ⇒ 让它们落进 `FAIL_CLASSES` (★★main 授权·★只许加严不许放宽★★)★★ ★
★**`SW/tools/check_sw_ref_reachability.py`**: ★让 `CHG_GND_STAR` / `J_DEBUG` / `L_CHG` / `R_SER_SPI_CSn` / `SW_KEY_CAM` 这 5 条在改名后能被 `FAIL_CLASSES` 抓到 ★
- ★★**两条路, 你选一条并写清理由**: ★**路 A** = 按 ISS-422 规格 §3 的「建议豁免口径」把它们登记进受控范围 (⇒ 闸知道它们存在, 且它们一旦漂移仍会被抓) ★ · ★**路 B** = 改分类逻辑让它们落进 `DESIGNATOR_DRIFT` / `DESIGNATOR_MISSING` (★★**选路 B 必须证明没有把别的类判据放宽, 并配反向用例★**★) ★
- ★★**不许**: ★把这些名字从改名清单里删掉 / 把它们登记成「豁免且不检查」 / 改 `FAIL_CLASSES` 的语义方向 ★

### ★★④ 冻结表重建 + 仓内受控真源 (★★main 授权·★照规格 §4-3 的三步走★★)★★ ★
- ★**第 1 步**: `python3 SW/tools/check_sw_ref_reachability.py --freeze-registry > tmp/iss438/freeze_out.txt` (★**只打 stdout·不许让脚本写回源文件**★) ★
- ★**第 2 步**: ★把 stdout 里的 `DESIGNATOR_REGISTRY` 块【逐条对齐】到源文件同名块 (★规格 §4-3 逐字: 「人工过一遍·别手抄」★) ⇒ ★今天重建出的是 **213 条** (★不是 74·也不是规格写的那天 206·★每长一份新页就变一次 ⇒ L-38★)★ ★
- ★**第 3 步**: ★改完源文件立刻跑 `python3 SW/tools/check_sw_rename_detect_repair.py` ⇒ ★**T3 必须绿 (源表 == 现跑重建表·集合相等)★** ★
- ★**新建 ★新建★ `SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json`** (★规格 §6-1 建议路径 + §6-2 格式 `sw-rename-truth-source/v1` + §6-3 接口规格★) ⇒ ★**T4 转绿** ★
  - ★**不许联网取** (★规格 §6-3: 纯本地 JSON + AST 自证禁 `smtplib`/`requests`/`urllib`/`http`/`socket`★) ★
  - ★**不许把 `logs/iss321/rename_sets.json` 拷进仓** (★规格 §6 逐字: 「留证目录产物·边界明令不许拷进仓」⇒ 只许在 JSON 里【引用】它的路径 + md5, 不许拷内容★) ★

### ★★⑤ 交卷页 + 自有分片 (★签收凭据★)★★ ★
- ★**★新建★ `HANDOFF/2026-11-30_sw-lead_ISS438_改名漂移检测面收口.md`** (★B0~B6 块齐全★) ★
- ★**`state/fragments/sw.yaml`**: ★**必须走 `python3 state/frag_write.py --agent sw-lead ...`** (★禁止 `open(p,"w")`★) ★

---

## ★2 · 验收判据 (★main 会逐条实跑, 你必须自己先跑一遍并把输出贴进交卷页★)★

| # | 命令 | ★必须的结果★ |
|---|---|---|
| 1 | `python3 SW/tools/check_sw_rename_detect_repair.py` | ★**rc=0** (★T1~T5 全绿; T6 本来就绿★) ★ |
| 2 | `python3 SW/tools/check_sw_rename_detect_repair.py --selftest` | ★**rc=0** ★ |
| 3 | `python3 SW/tools/check_sw_ref_reachability.py --brief` | ★**rc=0** (★不许把源闸改红★) ★ |
| 4 | `python3 SW/tools/check_sw_ref_reachability.py --selftest` | ★**rc=0** · 反向用例 7/7 ★ |
| 5 | ★`check_sw_rename_detect_coverage.py` · `check_sw_ref_reachability_v2.py` · `check_sw_ref_reachability_v2_selftest.py` · `check_sw_gate_chain_coverage.py` · `check_sw_gate_health.py` · `check_sw_silent_skip_guard.py` · `check_sw09_patch_dryrun.py` · `check_sw_mustchange_face_impact.py` ★ | ★**每个的前后 rc 都要记进交卷页 (★后两个很慢, 记得给足超时, 别拿超时当红★)** ★ |
| 6 | ★板三证 + 三张真源表 md5 ★ | ★**逐字等于 §0-4 的值** ★ |
| 7 | `python3 state/merge.py` | ★**rc=0** ★ |
| 8 | `python3 state/gate_check.py` | ★**rc=0** · ★**Q1 = 18/18** ★ · ★**Q7 = 10/10** (★源闸在链里 ⇒ 链不能红★) ★ |
| 9 | ★占位符扫描 (真相页 + 交卷页) ★ | ★**0** ★ |

★**★★你交卷页里【不许】出现这四种说法 (★main 签收时会逐条对拍★)★★ ★
★★① 「冻结表已重建」⇒ ★**必须贴集合相等的校验输出 (T3 绿) + 重建条数 + 前后 md5★** ★★② 「5 条已豁免」⇒ ★**豁免 ≠ 不检查; 必须证明它们改名后仍会被抓 (反向用例)★** ★★③ 「源表 213 条已写死」⇒ ★**期望值不许写死, 必须由现跑生成命令算出来再对拍 (L-38)★** ★★④ 「其它闸没跑」⇒ ★**七个 import 源闸的脚本, 每个的前后 rc 都要在交卷页里★** ★★

---

## ★3 · main 的逐条授权 (★本单【改既有文件】的清单, 超出清单的一律不许碰★)★

★**允许改 (且只能按这个范围改)**: ★
1. ★`SW/tools/check_sw_ref_reachability.py`: ★**只许动** ① `NET_COLUMNS` (L125·只许收窄到 `("net",)`) ② `DESIGNATOR_REGISTRY` 块 (★只许把 `--freeze-registry` 现跑 stdout 的块逐条对齐进去·不许手抄·不许加减条目★) ③ `FAIL_CLASSES` / 分类逻辑 (★**只许加严不许放宽**★) ④ `--selftest` (★只许加反向用例★) ★★**其余一字不许动 (★尤其 `BASELINE_TOKENS` / `BASELINE_COUNT` / 白名单逻辑★)★★ ★
2. ★**新建**: ★新建★ `SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json` · ★新建★ `SW/BOARD_ONEPASS_RENAME_DETECT_CLOSURE.md` · 交卷页 · `logs/iss438/` · `tmp/iss438/` (★沙盒只落项目盘·零系统 `/tmp` 写入★) ★

★**不许改 (★碰了就是越界★)**: ★`HW/PCB/demo_mainboard.kicad_pcb` · `HW/PCB/demo_mainboard.kicad_pro` · `HW/netlist_v1.csv` · `HW/netlist_v1_pins.csv` · `HW/BOM_v1.csv` · `state/gate_check.py` (★挂链是 main 地界★) · `state/issue_log.yaml` (★签收是 main 地界★) · `logs/iss321/rename_sets.json` (★留证目录★) · `SW/BOARD_ONEPASS_SW_RENAME_DETECT_REPAIR_SPEC.md` 正文 (★已签收件★) · `state/fragments/hw.yaml` / `mech.yaml` / `pm.yaml` ★

★**★一条历史裁定的调和 (★main 本轮明确授权, 你照这个做★)★**
★**2026-11-18 (ISS-327/332 上下文) 有一条 standing ruling: 「真件 `SW/tools/check_sw_ref_reachability.py` 一行都不许 agent 改」⇒ ★★本单是【该裁定的唯一例外】★★ ★
★★**★例外范围 = 上表第 1 条列的三处 + 只许加严不许放宽 ⇒ ★★超出这个范围, 11-18 的裁定继续有效★★ ★
★★**★为什么现在可以破例 (★main 本轮理由·你可以引用, 不用替我辩护★)★★ ★★① ISS-422 规格 §4 逐字写明「重建冻结表 = 改已签收件的 `DESIGNATOR_REGISTRY`」+ §4-3 把三步命令逐字写好了 ⇒ ★★不做这一步, 规格永远只是一份规格★★ ★★② 「改了名没人抓」的 5 条 + 检测面失守 139 条 = 板那一趟 S1 的真实风险 ⇒ ★★S1 一旦跑完才发现防线是空的, 板 md5 就得变第二次 (★铁律★)★★ ★★③ 本单对这次改动【留痕 + 配反向用例 + 前后 rc 全记】⇒ ★★不是悄悄改判据★★ ★★

---

## ★4 · 边界与纪律 (★逐条自证★)★

| # | 边界 | 自证方式 |
|---|---|---|
| 1 | ★**零写板** ★ | ★板 md5 / size / mtime 三证交卷前后逐字节相同 ⇒ §0-4 ★ |
| 2 | ★**零落表** ★ | ★网表 / 脚表 / BOM 三件 md5 交卷前后逐字节相同 (★走落表台账登记值对拍★) ★ |
| 3 | ★**零挂链** ★ | ★`grep -c` 新闸名 在 `state/gate_check.py` ⇒ **0** ★ |
| 4 | ★**只加严不放宽** ★ | ★§3 授权表逐条对拍 diff: 每个既有文件的 diff 只落在授权的那几行, 且方向只朝「抓得更准」 ★ |
| 5 | ★**期望值不许写死** ★ | ★冻结表条数必须由 `--freeze-registry` 现跑算出来再对拍 (★L-38★) ★ |
| 6 | ★**不代老板拍** ★ | ★改名范围 (186 条) / 改名批次 / 板框第一问 一件都不碰 ★ |
| 7 | ★**不自签台账** ★ | ★`state/issue_log.yaml` 一个字节不许碰 ★ |
| 8 | ★**只写本任务允许的文件** ★ | ★见 §3 授权表 ★ |
| 9 | ★**零外发** ★ | ★零邮件 / 零询价 / 零问询 / 零采购 (★老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料★) ⇒ ★缺口一律【自己网上查】+ 标证据等级 ([官网]/[实测]/[媒体]/[推算]/[0数据]) + 查不到就写降级方案 ★ |
| 10 | ★**先落盘, 后汇报** ★ | ★每做完一件交付物立刻落盘 (★子会话随时可能被 provider 共因掐死, 攒到最后 = 全丢★) ★ |

---

## ★5 · 特别提醒 (★本 job 实跑时看到的坑★)★

1. ★★**rc 必须用 `cmd > out 2>&1; echo $?` 捕获, 不许用 `cmd | tail -N` 后面那个 `$?` (★那是管道尾巴的 rc★)★★ ★
2. ★★**「重建表 213 条」是今天的数, 不是永久的数 (★L-38: 冻结表会随真件增长而相对过期·每长一份新页就再破一次★) ⇒ ★★你的交卷物必须让【集合相等】成为判据 (T3 已经在做这件事), 而不是把 213 写死成期望值★★ ★
3. ★★**「今天重建」≠「S1 前那一次最终重建」⇒ ★★T3 就是那个『该重建了』的报警器 ⇒ ★★你要交的是【机制可跑通 + 一次真重建 + T3 现在绿】, 不是【保证 S1 前不再红】(★那个时点规格 §4-1 已写明: 重建时机 = S1 之前 + 一次建到位, 由 main 在 S1 前再拍一次★)★★ ★
4. ★★**源闸在门禁链里 (`state/gate_check.py` L222) ⇒ ★★你改它 ⇒ 链的读数会变 ⇒ ★★必须交 `gate_check` rc=0 + Q1 18/18 + Q7 10/10, 不许只看源闸自己绿★★ ★
5. ★★**七个 import 源闸的脚本 ⇒ ★★每一个的前后 rc 都要进交卷页 ⇒ ★★特别是 `check_sw_gate_chain_coverage.py` / `check_sw_gate_health.py` 很慢, 记得给足超时 (★本 job 实跑时它们在 200s 超时下没跑完, rc=124 是超时不是红★)★★ ★
6. ★★**不许把 `logs/iss321/rename_sets.json` 拷进仓 (★规格 §6 逐字: 留证目录产物·边界明令不许拷进仓★) ⇒ ★真源 JSON 里只许【引用路径 + md5】★★ ★
7. ★★**写分片必须走 `state/frag_write.py --agent sw-lead` (★禁止 `open(p,"w")`★)★★ ★
8. ★★**交卷页 + 自有分片 优先 (★这两个才是 main 签收的凭据, 先写完★) ★** ⇒ ★时间紧就交「交卷页 + 分片 + 短报告」, 剩下的写进交卷页「未完成项」段, 不许交半份然后什么都不留★ ★
9. ★★**占位符扫描 = 0 (★真相页 + 交卷页都要扫★)★★ ★

---

## ★6 · 额外纪律 ★★

★**① 写分片必须用 `state/frag_write.py` (禁止 `open(p,"w")`) ② 只写本任务允许的文件 (§3 授权表), 不碰别人的 ③ 证据分级 [官网]/[实测]/[媒体]/[推算]/[0数据] 必须标 ④ ★不许外发任何邮件/询价/问询/采购 (老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料) ⇒ 缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案 ⇒ 没有"批一句可以发"这个选项 ⑤ 交卷前跑 `python3 state/merge.py` (rc 必须 0) && `python3 state/gate_check.py` (Q1 必须 18/18) 并把输出贴进回复★**
