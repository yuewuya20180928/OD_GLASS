# SW · BOARD_ONEPASS_TRUTH_PAGE_ANCHOR_DRIFT.md

# 真相页 · 全仓真相页【证据行锚】漂移面清账 + 一道通用漂移闸

> ★**本单 (ISS-441) 的唯一问题**: ★**「全仓真相页里那些【用行号钉证据】的地方, 现在有多少已经指错位置了? 这件事有没有机器能查?」** ★
> ★**一句话结论 (给 main)**: ★**有机器能查 (闸已落盘) · 扫描器复现题面数字逐字一致 (行级 292 锚 / 39 漂 · 全量 373 锚 / 59 漂) · 但逐条读完之后, 39 条里【真正「行号指错且可重指」的只有 1 条】, 其余 35 条是【判据不适用】(锚行确实就是该证据, 只是脚表/BOM 用球位或信号名标识对象), 3 条是【分片行号锚】(结构上不可能稳)** ★
> ★**⇒ ⇒ ⇒ 根因只有一句**: ★**真相页把【会变的文件】的【行号】当成了【永久证据】** ★ ⇒ ★**这不是「修 39 条就完」的事, 是【锚的机制本身错了】** ★
> ★**本单边界**: ★**零写板 · 零落表 · 零改既有真相页正文 · 零改既有闸判据 · 零挂链 · 零代拍 · 零自签 · 零外发** ★

---

## §0 · 题面基线 + 本单本机复现读数 (★零抄任何 agent 报告★)

### §0-1 · 本单自跑的三条命令 + 逐字读数

```
$ python3 SW/tools/scan_evidence_anchor_drift.py          # rc=0
  扫描根: SW, HW, MECH
  真相页: 226 个 · 机器块(有 rows[]): 14 个 · 行: 533 行
  ★**派活书口径 (行级 rows[].evidence_lines)**: 锚 292 条 · 漂 39 条
  ★**完整口径 (含嵌套 axis_*.evidence_lines)**: 锚 373 条 · 漂 59 条
  判定分布: {"OK": 314, "DRIFT": 59}
  漂因分布 (行级): {"A": 1, "B": 35, "C": 3}

$ python3 SW/tools/check_truth_page_anchor_drift.py --selftest   # rc=0
  ✅ (a) 沙盒真相页里把某条锚的行号改错 ⇒ 闸必须 rc≠0 — rc=1 (期望非 0)
  ✅ (a) 且必须【逐条点名】那条锚 — 点名段出现 SANDBOX_TRUTH_PAGE.md = True
  ✅ (b) 沙盒真相页里删掉一条锚 ⇒ 闸必须 rc≠0 — rc=1 (期望非 0)
  ✅ (b) 且必须被归到【该删】类 — 输出含『该删』= True
  ✅ (c) 沙盒真相页里删掉整个机器块 ⇒ 闸必须 rc≠0 — rc=1 (期望非 0)
  ✅ (c) 且必须点名『机器块缺失』 — 输出含『机器块缺失』= True
  ✅ (d) 显式期望串 (evidence_specs) 写错 ⇒ 闸必须 rc≠0 — rc=1 (期望非 0)
  ✅ (d) 且必须点名『显式期望串不满足』 — 输出含『显式期望串不满足』 = True
  ✅ (e) 扫描面为空 (★扫不到任何真相页★) ⇒ 必须 fail-closed 判红 — rc=1 (期望非 0)
  ✅ (f) 真板三证在 selftest 后逐字未变 — md5=611b869e13518c3c023fb178f91a0075 size=4940213 mtime_ns=1793920037362193413
  ALL TESTS PASS

$ python3 SW/tools/check_truth_page_anchor_drift.py          # rc=1 (★红的是现状, 不是闸坏了★)
  真相页 226 个 · 机器块 14 个 · 行 533 行 · 锚 373 条
  ★**派活书口径 (行级)**: 锚 292 · 漂 39   |   ★**完整口径 (含嵌套)**: 漂 20
  ❌ T1 全仓扫描 + 逐条点名 (★有漂移即红★) — 锚 373 条 · 漂 59 条 ⇒ 逐条点名见下方
  ✅ T2 漂移分级 (A/B/C) + 真漂识别 — 漂 59 条 ⇒ A=1/B=55/C=3 · ★**真·指错位置(可重指)= 1 条**
  ✅ T2b 行号语义自检 — HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt (真行数 2921 vs python splitlines 2967 · form feed 47)
  ✅ T3 fail-closed — 真相页 226 · 机器块 14 · 锚 373 · 清单 5 块全在
  ✅ T5 零写板零落表自证 — 板 611b869e13518c3c023fb178f91a0075 / 4940213 B / mtime_ns 1793920037362193413
  ✅ T6 零挂链自证 — grep check_truth_page_anchor_drift state/gate_check.py ⇒ 0
  ✅ T4 反向用例自证 (★--selftest 6 条★) — 子进程 rc=0 · 末行 ALL TESTS PASS
  ❌ 不通过 1 项
```

★**⇒ 逐字读数三处**: ★**扫描器 rc=0 · selftest rc=0 (末行逐字 `ALL TESTS PASS`) · 裸跑 rc=1** ★ ⇒ ★**红的是现状 (39/59 条漂着), 不是闸坏了** ★

### §0-2 · ★★口径差逐条说明 (★三个数字 39 / 20 / 59 到底差在哪★)★★

★**先说结论: 这三个数字【不矛盾】, 是同一批漂移按【锚所在层级】切开的三段, 且满足恒等式 `39 + 20 = 59`** ★

| 口径 | 扫什么 | 锚数 | 漂数 | 漂率 | 机器出处 (本单实跑) |
|---|---|---:|---:|---:|---|
| ★**行级 (派活书口径)** ★ | `rows[].evidence_lines` (行顶层) | ★**292** ★ | ★**39** ★ | ★**13.4%** ★ | 扫描器 `派活书口径` 行 + `tier=top` 分组 |
| ★**嵌套层** ★ | `rows[].axis_endpoint/axis_polarity/axis_placement.evidence_lines` | ★**81** ★ | ★**20** ★ | ★**24.7%** ★ | 扫描器 `tier=nested` 分组 |
| ★**全量 (完整口径)** ★ | 上面两段合起来 | ★**373** ★ | ★**59** ★ | ★**15.8%** ★ | 扫描器 `完整口径` 行 + 闸 `T1` |

★**⇒ 三个数字的精确关系**: ★**行级 39 + 嵌套 20 = 全量 59** ★ ⇒ ★**不是三套互相打架的数, 是同一张表的三层切片** ★ ⇒ ★**题面 §0③ 的「39 条」是【行级下界】, 少算了嵌套层那 20 条** ★

★**★题面 §0④ 的 A=15 / B=21 / C=3 与闸 T2 的 A=1 / B=55 / C=3 差在哪 (★逐条说明, 不许含糊★)★★**

★**先说总账**: ★**两边都是 39 条 (行级口径) · 同一集合 · C 类 3 条逐字相同 · 差 14 条 (题面 A→我的 B)** ★

| 对齐项 | 题面 §0④ | 本单实测 | 差 |
|---|---:|---:|---|
| 条数 (行级) | 39 | ★**39** ★ | ★**0** ★ |
| A 类 | 15 | ★**1** ★ | ★**-14** ★ |
| B 类 | 21 | ★**35** ★ | ★**+14** ★ |
| C 类 | 3 | ★**3** ★ | ★**0** ★ |

★**根因 = 归因判据不同, 不是漏条 (★逐条给依据★)**: ★
★**① 题面的 A 定义是【语义归因】**: ★**「源文件被合法改动 ⇒ 行号整体后移」** ⇒ ★**它判的是【这个源文件历史上被合法改过没有】** ★
★**② 闸/扫描器的 A 定义是【机器可判】**: ★**「被引文件 mtime > 真相页 mtime」** ⇒ ★**它判的是【这个源文件是不是在真相页落笔【之后】被改过】** ★
★**③ 逐条对拍 (★39 条逐条的 mtime 都在下表里★)**: ★**只有 `SW/tools/check_sw_ref_reachability.py` (mtime 11-30 13:17, ISS-438 那一刀) 晚于真相页 mtime ⇒ 机器判据下它是唯一的 A** ★ ⇒ ★**其余被引文件 (FET3572C_PIN_TABLE.csv 11-03 / rk3572_datasheet 11-02 / BOM_v1.csv 11-18 / MECH 校准页 11-18 / STORAGE_CAPACITY_MATRIX.md 11-23) 全部【早于】真相页 mtime (11-30 01:22~01:53) ⇒ 机器判据下它们全落 B** ★
★**④ ⇒ 结论**: ★**题面的 A=15 是【题面作者人工逐条读出来的语义归因】(★题面自己写的是「本 job 实读逐条归的」★), 闸的 A=1 是【mtime 机器判据】⇒ ★**两套都不是错的, 是两个判据; 本单不替题面改判据, 也不许题面反过来改闸的判据 (★零改既有闸判据★)** ★
★**⑤ 本单新增的第三轴 (★真正能指导动作的那一轴★)**: ★**§1 台账的「修法轴」 R / N / E** ⇒ ★**它把「漂了」拆成【该重指】/【该删或换期望串】/【判据不适用】三堆 ⇒ ★**这才是 main 能直接用的分类** ★

★**★另一个更硬的差: 题面 §0③ 说「39 条已经指错位置」, 本单逐条读完之后给的读数是【39 条里只有 1 条真·指错位置】★** ★
★**依据 (★机器判据 + 逐条人工判, 见 §1 表的「修法轴」列★)**: ★**① R·真指错(可重指) = 1 条** (★`check_sw_ref_reachability.py:178`★) · ★**② N·无候选 = 3 条** (★串 0 命中且锚行连次级身份串都没有 ⇒ 要么锚写错、要么目标串改名、要么指错文件 ⇒ ★**这 3 条才是真正需要 main 逐条拍板的**★) · ★**③ E·判据不适用 = 32 条** (★锚行含该行的次级身份串 ⇒ ★**那一行【就是】该证据, 只是它用球位/信号名/位号标识对象, 不用网名**★) · ★**④ C·分片锚 = 3 条** (★结构上不可能稳★) ★
★**⇒ ⇒ ⇒ 【不许拿【漂】当【行号错】去改锚】(★与题面 §5⑨ 同向★): ★**39 条里要改行号的只有 1 条, 要改【期望串/描述】的 32 条, 要改【机制】的 3 条** ★

### §0-3 · 现状: 已有的两道闸【只查自己那一张表】⇒ 其余真相页零机器覆盖

| 闸 | 覆盖面 | 判据 | 今天读数 |
|---|---|---|---|
| `SW/tools/check_sw_unc45_fw_usage.py` | ★**只查它自己那张表** (`SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md`) ★ | T2 逐行读被引行, 看有没有含该行 `net` 或 `designators` 之一 | ★**rc=1** (★T2 红 1 处: #37 LED_G_D → `SW/tools/check_sw_ref_reachability.py:178`★) · T1/T3/T4/T5/T6 全 ✅ |
| `SW/tools/check_sw_unc45_unjudgeable_closure.py` | ★**只查它自己那张表** (`SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md`) ★ | 同款 T2 | ★**rc=0** (★T1~T6 全 ✅·★它查的那张表里的漂锚没被它判红·★因为它的 T4 判的是【证据等级标注】, 不判【锚指没指对】★) |

★**⇒ 同一份数据, 两道闸看到的是两个不同的面** ★ ⇒ ★**其余真相页的证据行 【零机器覆盖】** ★ ⇒ ★**本单的新闸是【全仓面】的, 这是它与现有两道闸的本质区别** ★

### §0-4 · 根因 (★一句话★)

★**真相页把【会变的文件】的【行号】当成了【永久证据】** ★ ⇒ ★**三个漂因每一个都在下一轮继续漂 ⇒ 这不是修 39 条就完的事, 是【锚的机制本身错了】** ★

| # | 漂因 | 本单实测条数 (行级) | 为什么会漂 |
|---|---|---:|---|
| ★**A** ★ | 源文件在真相页落笔之后被合法改动 ⇒ 行号整体后移 | ★**1** ★ | `check_sw_ref_reachability.py` 11-30 13:17 被 ISS-438 授权改动 (+139 行) ⇒ 该文件上的行号锚全漂 |
| ★**B** ★ | 被引文件在真相页落笔之后没被改过 ⇒ 那行当时也不含该行身份串 | ★**35** ★ | 脚表/BOM 用【球位/信号名/位号】标识对象, 真相页用【网名】找 ⇒ ★**判据不适用 ≠ 指错位置** ★ |
| ★**C** ★ | 引的是 `state/fragments/*.yaml` (会整份重写) | ★**3** ★ | `frag_write.py` 原子写 = 整份重排 ⇒ ★**行号锚结构上就不可能稳** ★ |

### §0-5 · ★★头号机制发现: 行号语义陷阱 (★机器可判·★不修会天天假红★★)★★

★**`HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt` (★PDF 抽取文本★) 里有 ★**47 个 form feed (\x0c)**★ ⇒ ★**真行数 2920/2921 vs python `splitlines()` 切出 2967 ⇒ 差 46~47 行** ★

★**⇒ 真相页作者 (用 `sed -n 'Np'` / `grep -n` / `wc -l` 数行) 与任何用 python `splitlines()` 读行的闸, 对【同一个文件】的同一个行号, 读的【不是同一行】⇒ ⇒ 判成「漂」, 但其实完全正确** ★

★**⇒ 本单的新闸与扫描器【一律用真行号语义 (只认 `\n`)】⇒ 与人肉数行一致** ★ ⇒ ★**闸的 T2b 专门把这件事做成自检项 (扫到 1 个陷阱文件就点名)** ★

---

## §1 · 表一 · 39 条漂锚逐条台账 (★行级口径 = 派活书口径★)

★**读法**: ★**① 「漂因」列 = 机器判据 (mtime + 分片路径) · ② 「修法轴」列 = 本单新增的分类 (★能指导动作的那一轴★) · ③ 「该串在文件里另有位置?」= 机器现算的候选行数 (可重指) · ④ 「锚行含次级身份串?」= 机器现算 (判据不适用的证据)** ★

★**修法轴定义**: ★**R·真指错(可重指) = 该串在文件里另有位置 ⇒ 改指过去** ★ | ★**N·无候选 = 串 0 命中且锚行无次级身份串 ⇒ ★**锚写错 / 目标串改名 / 指错文件 ⇒ 需 main 逐条拍** ★ | ★**E·判据不适用 = 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是不用网名标识 ⇒ 补显式期望串, 不改行号** ★ | ★**C·分片锚 = 引分片 yaml ⇒ 改内容锚** ★

| # | 真相页 | 块 tag | idx | 字段路径 | 网名 | 锚 | ★现在那行实际是什么★ | 漂因 | 修法轴 | 该串在文件里另有位置? | 锚行含次级身份串? | 被引文件 mtime | 真相页 mtime | 建议改法 (★只给建议, 不动手★) | 改完怎么验 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `SW/BOARD_ONEPASS_C4_BUCKET_SOURCE_DEDUP.md` | `iss428-c4-bucket-table` | 4 | `row.evidence_lines` | `PWR_GOOD` | `state/fragments/hw.yaml:7860` | - key: iss260_selftest_11_cases | C | ★**C·分片锚** ★ | 否 (0 命中) | 否 | 11-30 17:00 | 11-30 04:29 | ★**改内容锚**★: `state/fragments/hw.yaml#key=<key>+字段路径` 形式 ⇒ 不用行号 | 闸重跑 ⇒ 该条不再是 C 类; 且 `frag_write.py` 重写整份后行号变了也仍绿 |
| 2 | `SW/BOARD_ONEPASS_C4_BUCKET_SOURCE_DEDUP.md` | `iss428-c4-bucket-table` | 7 | `row.evidence_lines` | `ID_DETECT_1` | `HW/PCB/FET3572C_PIN_TABLE.csv:37` | P1,36,1AD17,SARADC_VIN4,——,1.8V,General ADC4,SARADC_VIN4 | B | ★**N·无候选(串0命中且锚行无次级串)** ★ | 否 (0 命中) | 否 | 11-03 09:09 | 11-30 04:29 | ★**无候选**★: 串 0 命中且锚行无次级身份串 ⇒ ★**锚写错 / 目标串改名 / 指错文件 ⇒ 逐条人工判, main 拍板**★ | 闸重跑 ⇒ 该条 OK; ★**且** 需人工确认这一行确实是该网名的证据 |
| 3 | `SW/BOARD_ONEPASS_C4_BUCKET_SOURCE_DEDUP.md` | `iss428-c4-bucket-table` | 11 | `row.evidence_lines` | `ID_DETECT_0` | `HW/PCB/FET3572C_PIN_TABLE.csv:33` | P1,32,1AE19,SARADC_VIN2_HW_ID,——,1.8V,General ADC2,SARADC_VIN2_HW_ID | B | ★**N·无候选(串0命中且锚行无次级串)** ★ | 否 (0 命中) | 否 | 11-03 09:09 | 11-30 04:29 | ★**无候选**★: 串 0 命中且锚行无次级身份串 ⇒ ★**锚写错 / 目标串改名 / 指错文件 ⇒ 逐条人工判, main 拍板**★ | 闸重跑 ⇒ 该条 OK; ★**且** 需人工确认这一行确实是该网名的证据 |
| 4 | `SW/BOARD_ONEPASS_C4_BUCKET_SOURCE_DEDUP.md` | `iss428-c4-bucket-table` | 11 | `row.evidence_lines` | `ID_DETECT_0` | `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:2864` | Anglog Input Range             AIN                                        AVSS18       NA  | B | ★**N·无候选(串0命中且锚行无次级串)** ★ | 否 (0 命中) | 否 | 11-02 19:06 | 11-30 04:29 | ★**无候选**★: 串 0 命中且锚行无次级身份串 ⇒ ★**锚写错 / 目标串改名 / 指错文件 ⇒ 逐条人工判, main 拍板**★ | 闸重跑 ⇒ 该条 OK; ★**且** 需人工确认这一行确实是该网名的证据 |
| 5 | `SW/BOARD_ONEPASS_C4_BUCKET_SOURCE_DEDUP.md` | `iss428-c4-bucket-table` | 36 | `row.evidence_lines` | `LED_G_D` | `MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:72` | hypot(dx,dy) = 93.492727 mm | B | ★**E2·判据不适用+串在别处** ★ | 是 (12 处: L1, L16, L19) | 是 (`93.492727`) | 11-18 16:41 | 11-30 04:29 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 6 | `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` | `iss424-unc45-table` | 36 | `row.evidence_lines` | `LED_G_D` | `SW/tools/check_sw_ref_reachability.py:178` | "C_BULK_LIGHT_3V3", | A | ★**R·真指错(可重指)** ★ | 是 (2 处: L222, L263) | 否 | 11-30 13:17 | 11-30 01:53 | ★**可重指**★: 改指到候选行 (L222, L263) ⇒ ★**但 ★★`LED_G_D` 这个串在 `check_sw_ref_reachability.py` 里 0 命中 (只剩 `D_LED_G` / `R_LED_G`) ⇒ 语义已变 ⇒ 【改锚 or 改描述】要 main 拍**★ | 闸重跑 ⇒ 该条 OK; ★**且** `check_sw_unc45_fw_usage.py` 的 T2 跟着转绿 (它查的就是这条) |
| 7 | `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` | `iss427-unc45-unjudgeable-append` | 0 | `row.evidence_lines` | `BAT_DET` | `HW/PCB/FET3572C_PIN_TABLE.csv:39` | P1,38,1AE17,SARADC_VIN5,——,1.8V,General ADC5,SARADC_VIN5 | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`SARADC_VIN5`) | 11-03 09:09 | 11-30 01:53 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 8 | `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` | `iss427-unc45-unjudgeable-append` | 0 | `row.evidence_lines` | `BAT_DET` | `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:1851` | SARADC_IN5                                        1AE17       - | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`1AE17`) | 11-02 19:06 | 11-30 01:53 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 9 | `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` | `iss427-unc45-unjudgeable-append` | 1 | `row.evidence_lines` | `LIGHT_5V` | `HW/BOM_v1.csv:60` | D_ESD_LIGHT,1,ESD 阵列 [待选型],D,DNP,镜脚主 PCB,P1,[推算],,★板文件封装: 2 焊盘 (ESD 阵列 [待选型]),[0数据],待定,待定, | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`D_ESD_LIGHT`) | 11-18 00:21 | 11-30 01:53 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 10 | `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` | `iss427-unc45-unjudgeable-append` | 2 | `row.evidence_lines` | `LED_G` | `HW/PCB/FET3572C_PIN_TABLE.csv:319` | P4,19,AN32,GPIO4_B7_d,GPIO4_B7_d,3.3V,GPIO4_B7_d,4G/5G_PWREN_3V3 | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`GPIO4_B7_d`) | 11-03 09:09 | 11-30 01:53 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 11 | `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` | `iss427-unc45-unjudgeable-append` | 3 | `row.evidence_lines` | `LED_G_D` | `MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:72` | hypot(dx,dy) = 93.492727 mm | B | ★**E2·判据不适用+串在别处** ★ | 是 (12 处: L69, L80, L103) | 是 (`93.492727`) | 11-18 16:41 | 11-30 01:53 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 12 | `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` | `iss427-unc45-unjudgeable-append` | 4 | `row.evidence_lines` | `PWR_GOOD` | `HW/BOM_v1.csv:85` | Q_PG,1,DMP3098L (Diodes Inc P-MOS SOT-23 · −30V · VGS(th) typ −1.8V · IDSS ≤800nA),SW,必装,镜 | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`DMP3098L`) | 11-18 00:21 | 11-30 01:53 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 13 | `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` | `iss427-unc45-unjudgeable-append` | 5 | `row.evidence_lines` | `ID_DETECT_0` | `HW/PCB/FET3572C_PIN_TABLE.csv:33` | P1,32,1AE19,SARADC_VIN2_HW_ID,——,1.8V,General ADC2,SARADC_VIN2_HW_ID | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`SARADC_VIN2_HW_ID`) | 11-03 09:09 | 11-30 01:53 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 14 | `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` | `iss427-unc45-unjudgeable-append` | 5 | `row.evidence_lines` | `ID_DETECT_0` | `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:1845` | SARADC_IN2                                        1AE19       - | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`1AE19`) | 11-02 19:06 | 11-30 01:53 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 15 | `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` | `iss427-unc45-unjudgeable-append` | 5 | `row.evidence_lines` | `ID_DETECT_0` | `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:2864` | Anglog Input Range             AIN                                        AVSS18       NA  | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`AVDD18`) | 11-02 19:06 | 11-30 01:53 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 16 | `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` | `iss427-unc45-unjudgeable-append` | 6 | `row.evidence_lines` | `ID_DETECT_1` | `HW/PCB/FET3572C_PIN_TABLE.csv:37` | P1,36,1AD17,SARADC_VIN4,——,1.8V,General ADC4,SARADC_VIN4 | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`SARADC_VIN4`) | 11-03 09:09 | 11-30 01:53 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 17 | `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` | `iss427-unc45-unjudgeable-append` | 6 | `row.evidence_lines` | `ID_DETECT_1` | `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:1849` | SARADC_IN4                                        1AD17       - | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`1AD17`) | 11-02 19:06 | 11-30 01:53 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 18 | `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` | `iss427-unc45-unjudgeable-append` | 7 | `row.evidence_lines` | `SPI_SCLK_BOOT` | `SW/STORAGE_CAPACITY_MATRIX.md:83` | \| **外挂 SPI-NOR (16/32 MB 级模块)** \| **零动作** —— `J_BOOT1` 焊盘位已在板 + 4×0Ω 串阻位已必装 + SPI 走线已布到  | B | ★**E2·判据不适用+串在别处** ★ | 是 (1 处: L91) | 是 (`J_BOOT1`) | 11-23 01:40 | 11-30 01:53 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 19 | `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` | `iss427-unc45-unjudgeable-append` | 10 | `row.evidence_lines` | `KEY_CAM` | `HW/PCB/FET3572C_PIN_TABLE.csv:303` | P4,3,1T23,GPIO0_C7_d,GPIO0_C7_d,3.3V,GPIO0_C7_d,I2C3_SDA_M1_3V3 | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`I2C3_SDA_M1_3V3`) | 11-03 09:09 | 11-30 01:53 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 20 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-append` | 0 | `row.evidence_lines` | `BAT_DET` | `HW/PCB/FET3572C_PIN_TABLE.csv:39` | P1,38,1AE17,SARADC_VIN5,——,1.8V,General ADC5,SARADC_VIN5 | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`SARADC_VIN5`) | 11-03 09:09 | 11-30 01:22 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 21 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-append` | 0 | `row.evidence_lines` | `BAT_DET` | `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:1851` | SARADC_IN5                                        1AE17       - | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`1AE17`) | 11-02 19:06 | 11-30 01:22 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 22 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-append` | 1 | `row.evidence_lines` | `LIGHT_5V` | `HW/BOM_v1.csv:60` | D_ESD_LIGHT,1,ESD 阵列 [待选型],D,DNP,镜脚主 PCB,P1,[推算],,★板文件封装: 2 焊盘 (ESD 阵列 [待选型]),[0数据],待定,待定, | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`D_ESD_LIGHT`) | 11-18 00:21 | 11-30 01:22 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 23 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-append` | 2 | `row.evidence_lines` | `LED_G` | `HW/PCB/FET3572C_PIN_TABLE.csv:319` | P4,19,AN32,GPIO4_B7_d,GPIO4_B7_d,3.3V,GPIO4_B7_d,4G/5G_PWREN_3V3 | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`GPIO4_B7_d`) | 11-03 09:09 | 11-30 01:22 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 24 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-append` | 3 | `row.evidence_lines` | `LED_G_D` | `MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:72` | hypot(dx,dy) = 93.492727 mm | B | ★**E2·判据不适用+串在别处** ★ | 是 (12 处: L69, L80, L103) | 是 (`93.492727`) | 11-18 16:41 | 11-30 01:22 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 25 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-append` | 4 | `row.evidence_lines` | `PWR_GOOD` | `HW/BOM_v1.csv:85` | Q_PG,1,DMP3098L (Diodes Inc P-MOS SOT-23 · −30V · VGS(th) typ −1.8V · IDSS ≤800nA),SW,必装,镜 | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`DMP3098L`) | 11-18 00:21 | 11-30 01:22 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 26 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-append` | 5 | `row.evidence_lines` | `ID_DETECT_0` | `HW/PCB/FET3572C_PIN_TABLE.csv:33` | P1,32,1AE19,SARADC_VIN2_HW_ID,——,1.8V,General ADC2,SARADC_VIN2_HW_ID | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`SARADC_VIN2_HW_ID`) | 11-03 09:09 | 11-30 01:22 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 27 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-append` | 5 | `row.evidence_lines` | `ID_DETECT_0` | `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:1845` | SARADC_IN2                                        1AE19       - | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`1AE19`) | 11-02 19:06 | 11-30 01:22 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 28 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-append` | 5 | `row.evidence_lines` | `ID_DETECT_0` | `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:2864` | Anglog Input Range             AIN                                        AVSS18       NA  | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`AVDD18`) | 11-02 19:06 | 11-30 01:22 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 29 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-append` | 6 | `row.evidence_lines` | `ID_DETECT_1` | `HW/PCB/FET3572C_PIN_TABLE.csv:37` | P1,36,1AD17,SARADC_VIN4,——,1.8V,General ADC4,SARADC_VIN4 | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`SARADC_VIN4`) | 11-03 09:09 | 11-30 01:22 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 30 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-append` | 6 | `row.evidence_lines` | `ID_DETECT_1` | `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:1849` | SARADC_IN4                                        1AD17       - | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`1AD17`) | 11-02 19:06 | 11-30 01:22 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 31 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-append` | 7 | `row.evidence_lines` | `SPI_SCLK_BOOT` | `SW/STORAGE_CAPACITY_MATRIX.md:83` | \| **外挂 SPI-NOR (16/32 MB 级模块)** \| **零动作** —— `J_BOOT1` 焊盘位已在板 + 4×0Ω 串阻位已必装 + SPI 走线已布到  | B | ★**E2·判据不适用+串在别处** ★ | 是 (1 处: L91) | 是 (`J_BOOT1`) | 11-23 01:40 | 11-30 01:22 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 32 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-append` | 10 | `row.evidence_lines` | `KEY_CAM` | `HW/PCB/FET3572C_PIN_TABLE.csv:303` | P4,3,1T23,GPIO0_C7_d,GPIO0_C7_d,3.3V,GPIO0_C7_d,I2C3_SDA_M1_3V3 | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`I2C3_SDA_M1_3V3`) | 11-03 09:09 | 11-30 01:22 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 33 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 1 | `row.evidence_lines` | `LIGHT_5V` | `HW/BOM_v1.csv:60` | D_ESD_LIGHT,1,ESD 阵列 [待选型],D,DNP,镜脚主 PCB,P1,[推算],,★板文件封装: 2 焊盘 (ESD 阵列 [待选型]),[0数据],待定,待定, | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`D_ESD_LIGHT`) | 11-18 00:21 | 11-30 01:22 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 34 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 2 | `row.evidence_lines` | `LED_G` | `state/fragments/mech.yaml:3335` | ⇒ 必须跟结构件外形一起定**★ ④ 要不要让 hw-lead 把第三条开口 (X 132.995..147.005 @ 板边 Y=0) 抄进作业包 §3-S6 (零改板 ⇒ 可以 | C | ★**C·分片锚** ★ | 否 (0 命中) | 否 | 11-30 16:32 | 11-30 01:22 | ★**改内容锚**★: `state/fragments/hw.yaml#key=<key>+字段路径` 形式 ⇒ 不用行号 | 闸重跑 ⇒ 该条不再是 C 类; 且 `frag_write.py` 重写整份后行号变了也仍绿 |
| 35 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 3 | `row.evidence_lines` | `LED_G_D` | `MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:72` | hypot(dx,dy) = 93.492727 mm | B | ★**E2·判据不适用+串在别处** ★ | 是 (12 处: L69, L80, L103) | 是 (`93.492727`) | 11-18 16:41 | 11-30 01:22 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 36 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 4 | `row.evidence_lines` | `PWR_GOOD` | `state/fragments/hw.yaml:7860` | - key: iss260_selftest_11_cases | C | ★**C·分片锚** ★ | 否 (0 命中) | 否 | 11-30 17:00 | 11-30 01:22 | ★**改内容锚**★: `state/fragments/hw.yaml#key=<key>+字段路径` 形式 ⇒ 不用行号 | 闸重跑 ⇒ 该条不再是 C 类; 且 `frag_write.py` 重写整份后行号变了也仍绿 |
| 37 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 5 | `row.evidence_lines` | `ID_DETECT_0` | `HW/PCB/FET3572C_PIN_TABLE.csv:33` | P1,32,1AE19,SARADC_VIN2_HW_ID,——,1.8V,General ADC2,SARADC_VIN2_HW_ID | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`SARADC_VIN2_HW_ID`) | 11-03 09:09 | 11-30 01:22 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 38 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 5 | `row.evidence_lines` | `ID_DETECT_0` | `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:2864` | Anglog Input Range             AIN                                        AVSS18       NA  | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`AVDD18`) | 11-02 19:06 | 11-30 01:22 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |
| 39 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 6 | `row.evidence_lines` | `ID_DETECT_1` | `HW/PCB/FET3572C_PIN_TABLE.csv:37` | P1,36,1AD17,SARADC_VIN4,——,1.8V,General ADC4,SARADC_VIN4 | B | ★**E1·判据不适用(串0命中)** ★ | 否 (0 命中) | 是 (`SARADC_VIN4`) | 11-03 09:09 | 11-30 01:22 | ★**判据不适用**★: 锚行含该行的次级身份串 ⇒ ★**那一行就是该证据, 只是它用球位/信号名标识对象 ⇒ 修法 = 给该锚补一个显式期望串 (`evidence_specs`), 不是改行号**★ | 闸重跑 ⇒ 该条 OK (走 `evidence_specs` 显式期望串分支); ★**行号一个字节不动**★ |

★**★台账逐条读数汇总 (★机器现算★)★**

| 修法轴 | 条数 | 含义 | main 该做什么 |
|---|---:|---|---|
| ★**R·真指错(可重指)** ★ | ★**1** ★ | 串在文件里另有位置, 锚行不含任何身份串 | ★**改指到候选行 (但语义已变 ⇒ 改锚 or 改描述要拍)** ★ |
| ★**N·无候选** ★ | ★**3** ★ | 串 0 命中 + 锚行无次级身份串 ⇒ ★**真·需要人工逐条判** ★ | ★**逐条拍: 锚写错 / 串改名 / 指错文件** ★ |
| ★**E1·判据不适用(串 0 命中)** ★ | ★**26** ★ | 锚行含次级身份串 ⇒ 那行就是该证据 | ★**补显式期望串 (`evidence_specs`) ⇒ 不改行号** ★ |
| ★**E2·判据不适用 + 串在别处** ★ | ★**6** ★ | 同上, 且该串在文件里另有位置 | ★**补显式期望串; 若要改指, 需先确认哪一行才是要的证据** ★ |
| ★**C·分片锚** ★ | ★**3** ★ | 引 `state/fragments/*.yaml` | ★**改内容锚 (key + 字段路径)** ★ |
| ★**合计** ★ | ★**39** ★ | | |

★**★按真相页分组 (★machine 读数★)★**

| 真相页 | 漂锚条数 | 块 tag |
|---|---:|---|
| `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | 20 | `iss427-unc45-unjudgeable-append`, `iss427-unc45-unjudgeable-table` |
| `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` | 14 | `iss424-unc45-table`, `iss427-unc45-unjudgeable-append` |
| `SW/BOARD_ONEPASS_C4_BUCKET_SOURCE_DEDUP.md` | 5 | `iss428-c4-bucket-table` |

### §1-1 · 附 · 嵌套层那 20 条 (★行级口径看不到的★)

| # | 真相页 | 块 tag | idx | 字段路径 | 网名 | 锚 | ★现在那行实际是什么★ | 漂因 | 修法轴 | 建议改法 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 0 | `row.axis_endpoint.evidence_lines` | `BAT_DET` | `HW/PCB/FET3572C_PIN_TABLE.csv:39` | P1,38,1AE17,SARADC_VIN5,——,1.8V,General ADC5,SARADC_VIN5 | B | ★**E1·判据不适用(串0命中)** ★ | ★判据不适用★ ⇒ 补显式期望串, **不改行号** |
| 2 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 0 | `row.axis_endpoint.evidence_lines` | `BAT_DET` | `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:1851` | SARADC_IN5                                        1AE17       - | B | ★**E1·判据不适用(串0命中)** ★ | ★判据不适用★ ⇒ 补显式期望串, **不改行号** |
| 3 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 0 | `row.axis_placement.evidence_lines` | `BAT_DET` | `HW/BOM_v1.csv:27` | C_DET_BAT,1,100nF ±10%,C,必装,镜脚主 PCB,P2,[推算],,待定,,待定,待定,已定型-无源件,"阻容感: 值/容差可定, **封装待板宽/ | B | ★**E2·判据不适用+串在别处** ★ | ★判据不适用★ ⇒ 补显式期望串, **不改行号** |
| 4 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 1 | `row.axis_placement.evidence_lines` | `LIGHT_5V` | `HW/BOM_v1.csv:60` | D_ESD_LIGHT,1,ESD 阵列 [待选型],D,DNP,镜脚主 PCB,P1,[推算],,★板文件封装: 2 焊盘 (ESD 阵列 [待选型]),[0数据],待 | B | ★**E1·判据不适用(串0命中)** ★ | ★判据不适用★ ⇒ 补显式期望串, **不改行号** |
| 5 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 2 | `row.axis_endpoint.evidence_lines` | `LED_G` | `HW/PCB/FET3572C_PIN_TABLE.csv:319` | P4,19,AN32,GPIO4_B7_d,GPIO4_B7_d,3.3V,GPIO4_B7_d,4G/5G_PWREN_3V3 | B | ★**E1·判据不适用(串0命中)** ★ | ★判据不适用★ ⇒ 补显式期望串, **不改行号** |
| 6 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 3 | `row.axis_polarity.evidence_lines` | `LED_G_D` | `HW/netlist_v1_pins.csv:177` | D_LED_G.2,GND,D_LED_G,2,P7,LED (待选型),LED,必装,MAIN_PCB,,,,[推算],,LED_G 阴极 -> GND | B | ★**E2·判据不适用+串在别处** ★ | ★判据不适用★ ⇒ 补显式期望串, **不改行号** |
| 7 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 3 | `row.axis_placement.evidence_lines` | `LED_G_D` | `MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:72` | hypot(dx,dy) = 93.492727 mm | B | ★**E2·判据不适用+串在别处** ★ | ★判据不适用★ ⇒ 补显式期望串, **不改行号** |
| 8 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 4 | `row.axis_endpoint.evidence_lines` | `PWR_GOOD` | `HW/BOM_v1.csv:85` | Q_PG,1,DMP3098L (Diodes Inc P-MOS SOT-23 · −30V · VGS(th) typ −1.8V · IDSS ≤800nA),SW | B | ★**E1·判据不适用(串0命中)** ★ | ★判据不适用★ ⇒ 补显式期望串, **不改行号** |
| 9 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 4 | `row.axis_polarity.evidence_lines` | `PWR_GOOD` | `HW/netlist_v1_pins.csv:305` | Q_PG.2,BAT_SW,Q_PG,2,P1,DMP3098L (Diodes Inc P-MOS SOT-23 · −30V · VGS(th) typ −1.8V  | B | ★**E2·判据不适用+串在别处** ★ | ★判据不适用★ ⇒ 补显式期望串, **不改行号** |
| 10 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 4 | `row.axis_polarity.evidence_lines` | `PWR_GOOD` | `HW/netlist_v1_pins.csv:306` | Q_PG.3,PWR_ON,Q_PG,3,P1,DMP3098L (Diodes Inc P-MOS SOT-23 · −30V · VGS(th) typ −1.8V  | B | ★**E2·判据不适用+串在别处** ★ | ★判据不适用★ ⇒ 补显式期望串, **不改行号** |
| 11 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 5 | `row.axis_endpoint.evidence_lines` | `ID_DETECT_0` | `HW/PCB/FET3572C_PIN_TABLE.csv:33` | P1,32,1AE19,SARADC_VIN2_HW_ID,——,1.8V,General ADC2,SARADC_VIN2_HW_ID | B | ★**E1·判据不适用(串0命中)** ★ | ★判据不适用★ ⇒ 补显式期望串, **不改行号** |
| 12 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 5 | `row.axis_endpoint.evidence_lines` | `ID_DETECT_0` | `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:1845` | SARADC_IN2                                        1AE19       - | B | ★**E1·判据不适用(串0命中)** ★ | ★判据不适用★ ⇒ 补显式期望串, **不改行号** |
| 13 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 5 | `row.axis_polarity.evidence_lines` | `ID_DETECT_0` | `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:2864` | Anglog Input Range             AIN                                        AVSS18      | B | ★**E1·判据不适用(串0命中)** ★ | ★判据不适用★ ⇒ 补显式期望串, **不改行号** |
| 14 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 5 | `row.axis_polarity.evidence_lines` | `ID_DETECT_0` | `HW/netlist_v1.csv:195` | P7,VDD_3V3_IO,R_PU_ID0,RAIL_VDD_3V3_IO,R_PU_ID0,10k ±1%,R,必装,[推算],,[VDD_3V3_IO] 板级 ID | B | ★**E2·判据不适用+串在别处** ★ | ★判据不适用★ ⇒ 补显式期望串, **不改行号** |
| 15 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 6 | `row.axis_endpoint.evidence_lines` | `ID_DETECT_1` | `HW/PCB/FET3572C_PIN_TABLE.csv:37` | P1,36,1AD17,SARADC_VIN4,——,1.8V,General ADC4,SARADC_VIN4 | B | ★**E1·判据不适用(串0命中)** ★ | ★判据不适用★ ⇒ 补显式期望串, **不改行号** |
| 16 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 6 | `row.axis_endpoint.evidence_lines` | `ID_DETECT_1` | `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:1849` | SARADC_IN4                                        1AD17       - | B | ★**E1·判据不适用(串0命中)** ★ | ★判据不适用★ ⇒ 补显式期望串, **不改行号** |
| 17 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 6 | `row.axis_polarity.evidence_lines` | `ID_DETECT_1` | `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:2864` | Anglog Input Range             AIN                                        AVSS18      | B | ★**N·无候选(串0命中且锚行无次级串)** ★ | ★无候选★ ⇒ 人工逐条判 (main 拍) |
| 18 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 7 | `row.axis_placement.evidence_lines` | `SPI_SCLK_BOOT` | `SW/STORAGE_CAPACITY_MATRIX.md:83` | \| **外挂 SPI-NOR (16/32 MB 级模块)** \| **零动作** —— `J_BOOT1` 焊盘位已在板 + 4×0Ω 串阻位已必装 + SPI 走 | B | ★**E2·判据不适用+串在别处** ★ | ★判据不适用★ ⇒ 补显式期望串, **不改行号** |
| 19 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 10 | `row.axis_endpoint.evidence_lines` | `LED_G` | `HW/PCB/FET3572C_PIN_TABLE.csv:319` | P4,19,AN32,GPIO4_B7_d,GPIO4_B7_d,3.3V,GPIO4_B7_d,4G/5G_PWREN_3V3 | B | ★**E1·判据不适用(串0命中)** ★ | ★判据不适用★ ⇒ 补显式期望串, **不改行号** |
| 20 | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` | `iss427-unc45-unjudgeable-table` | 11 | `row.axis_endpoint.evidence_lines` | `KEY_CAM` | `HW/PCB/FET3572C_PIN_TABLE.csv:303` | P4,3,1T23,GPIO0_C7_d,GPIO0_C7_d,3.3V,GPIO0_C7_d,I2C3_SDA_M1_3V3 | B | ★**E1·判据不适用(串0命中)** ★ | ★判据不适用★ ⇒ 补显式期望串, **不改行号** |

---

## §2 · 表二 · A/B/C 三类各自的【机制修法】建议 (★含【分片行号锚要不要改成内容锚】这一格★)

### §2-1 · A 类 (源文件被合法改动 ⇒ 行号后移) — 1 条

| 项 | 内容 |
|---|---|
| 代表 | ★**`SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` [iss424-unc45-table] idx36 · net=`LED_G_D` · 锚 `SW/tools/check_sw_ref_reachability.py:178`** ★ |
| ★现在那行★ | `"C_BULK_LIGHT_3V3",` |
| ★机器现算的候选行★ | ★**L222 = `"D_LED_G",` · L263 = `"R_LED_G",`** ★ |
| ★★关键事实★★ | ★**`LED_G_D` 这个串在 `check_sw_ref_reachability.py` 全文 0 命中 (★`grep -c` 实测★)** ⇒ ★**ISS-438 那一刀把 `NET_COLUMNS` 收窄 + 冻结表重建 (74→213 条) 之后, 这个网名在这个文件里【已经不存在了】** ★ |
| ★★判 (★本单只给建议, 不动手★)★★ | ★**这条锚的【语义】变了, 不只是【行号】变了 ⇒ 【改锚】和【改描述】是两件事 ⇒ 要 main 拍** ★: ★**(a) 改锚到 L222 (`D_LED_G`) + 改这一行的描述 ⇒ 【锚与描述同时改】; ★**(b) 保留 `LED_G_D` 作历史网名 + 给该锚补显式期望串 (`evidence_specs: ["D_LED_G"]`) ⇒ 【锚与描述都不动】** ★ |
| ★改完怎么验★ | ★**① 新闸裸跑 ⇒ 该条不再 DRIFT; ② `check_sw_unc45_fw_usage.py` 的 T2 跟着转绿 (它查的就是这条) ⇒ ★**这正是本单【把那条红也覆盖到】的读数** ★ |

### §2-2 · B 类 (被引行不含该行身份串) — 35 条 ⇒ ★★这一格是本单最大的发现★★

★**B 类【不是】一个均质的桶 ⇒ 本单把它再拆成两堆 (★机器可判★)**: ★

| 子类 | 条数 | 机器判据 | 真实含义 | 修法 |
|---|---:|---|---|---|
| ★**E·判据不适用** ★ | ★**32** ★ | ★**锚行含该行的次级身份串** (★球位码 `1AD17` / 信号名 `SARADC_VIN4` / 位号 `J_BOOT1` / 实测数值 `93.492727` / `VDD_3V3_IO` 等★) | ★**那一行【就是】该证据** —— ★**它只是不用网名标识对象** (★脚表用球位+信号名 · BOM 用位号 · 几何页用实测数值★) | ★**不改行号** ⇒ ★**给该锚补一个显式期望串 (`evidence_specs`) ⇒ 让闸按「这一行该含什么」判, 而不是按「有没有网名」判** ★ |
| ★**N·无候选** ★ | ★**3** ★ | ★**串 0 命中 + 锚行连次级身份串都没有** ★ | ★**真·无解** ⇒ ★**要么锚写错了行, 要么目标串改名了, 要么指错了文件** ★ | ★**逐条人工判 ⇒ main 拍板** ★ |

★**★为什么这一格最重要: ★**「网名判据」本身是【为网表设计的】(★`HW/netlist_v1.csv` 155 条锚 · 漂 1 条 ⇒ 判据在那里 98% 合适★), 但真相页的锚【有一半以上指向脚表/BOM/数据手册/几何页】(★`FET3572C_PIN_TABLE.csv` 20 锚 · `rk3572_datasheet` 15 锚 · `BOM_v1.csv` 12 锚 ★) ⇒ ★**那些文件的行【天然不含网名】⇒ 用网名判它们 ⇒ 天生假红** ★ ★

★**⇒ 机制修法 (★建议, 不代拍★)**: ★**① 判据从【有无网名】改成【有无本行显式声明的期望串】** (★新闸已实现 `evidence_specs` 分支★) ⇒ ★**② 真相页侧给那 32 条补期望串** (★例: `HW/PCB/FET3572C_PIN_TABLE.csv:37` 的期望串 = `SARADC_VIN4` 或 `1AD17`★) ⇒ ★**③ 这条路的收益 = 【行号以后再漂, 只要那行还含期望串就仍绿】⇒ 【漂移面从 59 降到 1】** ★

### §2-3 · C 类 (引分片 yaml) — 3 条 ⇒ ★★这一格: 【行号锚结构上就不可能稳, 该不该改成内容锚】★★

★**回答: 【该改】⇒ 而且这不是「建议」, 是【结构事实】** ★

| 项 | 内容 |
|---|---|
| 涉及锚 | ★**`SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` [iss427-unc45-unjudgeable-table] idx4 · `PWR_GOOD` · `state/fragments/hw.yaml:7860`** ★ · ★**同上页 idx4 · 同锚** ★ · ★**`SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` [iss427-unc45-unjudgeable-append] · `LED_G` · `state/fragments/mech.yaml:3335`** ★ |
| ★现状★ | ★**`state/fragments/hw.yaml` mtime 11-30 17:00 (本单跑的时候还在被写) · `state/fragments/mech.yaml` mtime 11-30 16:32** ★ ⇒ ★**这两份分片今天至少被整份重排过一次** ★ |
| ★★反证 (★本单亲手抓到·★铁证★★)★ | ★**题面 §0③ 亲手抽验时, `state/fragments/hw.yaml:7860` 那行是 `  ref: ''`; 本单 17:2x 再读同一行, 那行已经变成 `- key: iss260_selftest_11_cases` ⇒ ★**同一个行号, 20 分钟内指向了完全不同的内容 ⇒ 行号锚在分片上【连内容都不稳定】** ★ |
| ★机制事实★ | ★**`state/frag_write.py` = 原子写 (tmp + `os.replace`) ⇒ ★**每次写都是【整份 YAML 重新 dump】⇒ 键序/缩进/字段序都会变 ⇒ ★**行号必然重排 ⇒ 【行号锚】在分片上【结构上不可能稳】** ★ |
| ★★建议改法 (★本单只给建议, 不动手★)★★ | ★**把 `文件:行号` 换成 `文件#key=<键>+字段路径` (★内容锚★)**: ★**例: `state/fragments/hw.yaml#key=iss427_unc45_pwr_good+字段路径`** ⇒ ★**闸按【key + 字段路径】现算定位 ⇒ 分片重写不影响它** ★ |
| ★改完怎么验★ | ★**① 闸重跑 ⇒ 这 3 条不再 C 类; ② ★**真的跑一次 `frag_write.py --agent hw-lead` 把分片重写一遍, 再跑闸 ⇒ 仍绿 = 内容锚成立 (★这是本单【能自证机制成立】的唯一办法·★已列入 §6 未决项·因本单无权写别人分片★)** ★ |

### §2-4 · 三类机制修法总表 (★表二·★给 main 的一页纸★)

| 类 | 条数 (行级) | ★机制层面的修法 (★不是逐条手改★)★ | 谁能做 |
|---|---:|---|---|
| ★**A** ★ | 1 | ★**判据允许「显式期望串 + 候选行」**: 真相页给这一行写清「我要找的是 `D_LED_G`」⇒ ★**闸在 `LED_G_D` 0 命中的情况下仍能正确判红/判绿** ★ | ★**main (改真相页正文)** ★ |
| ★**B** ★ | 35 | ★**判据从【有无网名】升级为【有无显式期望串】**: 32 条补 `evidence_specs` (★不改行号★) · 3 条无候选的逐条人工判 | ★**main (改真相页正文)** ★ |
| ★**C** ★ | 3 | ★**锚机制换掉**: `文件:行号` ⇒ `文件#key+字段路径` (★内容锚★) ⇒ ★**分片重写不再影响证据** ★ | ★**main (改真相页正文) + sw-lead (闸已支持)** ★ |
| ★**★共同点★★** ★ | ★**39** ★ | ★**★三条的修法【都是改真相页正文】, 都不是改闸判据 ⇒ ★**闸的判据【已经是对的】(★它区分了 R/N/E/C·★T2 直接把「真·指错位置」数出来=1★) ⇒ ★**真正缺的是【真相页侧把「这一行该含什么」写出来】** ★** | ★**main** ★ |

---

## §3 · 通用漂移闸 `SW/tools/check_truth_page_anchor_drift.py` · 用法与判据

### §3-1 · 它与现有两道闸的本质区别

| | `check_sw_unc45_fw_usage.py` | `check_sw_unc45_unjudgeable_closure.py` | ★**`check_truth_page_anchor_drift.py` (新)** ★ |
|---|---|---|---|
| 覆盖面 | ★**只 1 张表** ★ | ★**只 1 张表** ★ | ★**全仓 `SW/` + `HW/` + `MECH/` 三个真相页目录 (226 页 · 14 个机器块 · 533 行 · 373 锚)** ★ |
| 锚层级 | 行级 | 行级 | ★**行级 + 嵌套 (`axis_*`) 两层** ★ |
| 行号语义 | 未见显式处理 | 未见显式处理 | ★**真行号语义 (只认 `\n`) + T2b 语义陷阱自检** ★ |
| 漂移分类 | 只判红 | 不判锚 | ★**A/B/C 漂因 + R/N/E/C 修法轴 + T2 单独数「真·指错位置」** ★ |
| 反向用例 | 无 | 无 | ★**6 条 (`--selftest` 末行逐字 `ALL TESTS PASS`) ★** |
| 挂链 | 零挂链 | 零挂链 | ★**零挂链 (T6 自证 grep = 0)** ★ |

### §3-2 · 判据 (★逐条★)

| 判据 | 内容 |
|---|---|
| ★**T1** ★ | 全仓扫描: 遍历 `SW/` `HW/` `MECH/` 下 `*.md` 的所有 ```json <tag>``` 机器块 ⇒ `rows[]` ⇒ 任意层级 `evidence_lines[]` ⇒ 按 `文件:行号` 拆 ⇒ ★**打开该文件读第 N 行 (真行号语义) ⇒ 该行必须含该行的主身份串 (`net` 或 `designators[]` 之一)** ⇒ 否则 = 漂 ⇒ ★**有漂移即红, 且必须逐条点名** ★ |
| ★**T2** ★ | 分级: 漂因 A (源文件 mtime > 真相页 mtime ⇒ 行号后移) / B (不是分片且没被改过 ⇒ 判据不适用或指错) / C (引分片 ⇒ 结构上不可能稳) ⇒ ★**并单独数「真·指错位置(可重指)」** ⇒ ★**当前读数 = 1 条** ★ |
| ★**T2b** ★ | 行号语义自检: 对每个被引文件比 `真行数` vs `python splitlines() 行数` ⇒ 不一致就点名 (★当前命中 1 个: `rk3572_datasheet_V1.1.txt`★) |
| ★**T3** ★ | fail-closed: ★**扫不到任何真相页 / 机器块被删 / 锚被删 ⇒ 一律红** ★ (★不许因为「没扫到东西」就判绿★) |
| ★**T4** ★ | 反向用例 6 条 (`--selftest`): (a) 改错行号 ⇒ 必须红且逐条点名 (b) 删一条锚 ⇒ 必须红且归【该删】 (c) 删整个机器块 ⇒ 必须红且点名【机器块缺失】 (d) `evidence_specs` 写错 ⇒ 必须红且点名【显式期望串不满足】 (e) 扫描面为空 ⇒ 必须 fail-closed 红 (f) 板三证 selftest 后逐字未变 ⇒ ★**末行逐字 `ALL TESTS PASS`** ★ |
| ★**T5** ★ | 零写板零落表自证: 板三证 (md5/size/mtime_ns) + 三张真源表 md5 前后逐字未变 |
| ★**T6** ★ | 零挂链自证: `grep` 本闸名于 `state/gate_check.py` ⇒ 必须 = 0 |

### §3-3 · 怎么跑 (★零挂链·★人工触发★)

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
python3 SW/tools/scan_evidence_anchor_drift.py          # rc=0 · 只读扫描器 · 输出漂移清单
python3 SW/tools/check_truth_page_anchor_drift.py --selftest   # rc=0 · 末行 ALL TESTS PASS
python3 SW/tools/check_truth_page_anchor_drift.py         # rc=1 (★现状有漂 ⇒ 红的是现状★) · 逐条点名
```

★**★现状 rc=1 是【正确行为】**: ★**39/59 条漂着 ⇒ 闸就该红 ⇒ ★**红的是现状, 不是闸坏了** ★ ⇒ ★**闸转绿的那一天 = 真相页侧把那 32 条补上期望串 + 3 条改内容锚 + 1 条改锚之后** ★

### §3-4 · 扫描面口径 (★本单自己定的·★含理由★)

| 面 | 纳入? | 理由 |
|---|---|---|
| `SW/` `HW/` `MECH/` 下 `*.md` 的 ```json``` 机器块 | ★**纳入** ★ | ★**机器块里的 `evidence_lines[]` 有【行号 + 期望串】的结构 ⇒ 机器可判** ★ |
| ★**散文/表格里的锚** (★实测 756 条★) ★ | ★**不纳入** ★ | ★**散文锚指向的是【章节/表格行/段落】, 没有「该行必须含某串」的机器可判依据; 且路径写法不统一 (裸文件名 vs 带目录) ⇒ 直接套行号判据会产 53 条假红 ⇒ 属另一条闸的活** ★ |
| ★**MECH 侧 `source_refs` 的 `L<num>` 锚语法** (★机器块内实测只有 6 条, 全部有效★) ★ | ★**不纳入** ★ | ★**单独语法 (无 `文件:` 前缀) ⇒ 另行立项** ★ |

---

## §4 · 表三 · 「board trip 当天」这套锚会不会再漂一遍?

★**当天板那一趟 (★位号改名 + 板侧同步 B-1~B8 + 布局修正 + 布线 45→0 + Gerber/投产包重出·同一趟做完★) 会动哪些被引文件? ⇒ 那批锚当天会不会当场再漂?** ★

### §4-1 · 当天会被改的被引文件 × 上面挂着多少锚 (★机器现算★)

| 被引文件 | 当天为什么会被改 | 挂着多少锚 | 现在已漂 | 漂率 |
|---|---|---:|---:|---:|
| `HW/netlist_v1.csv` | ★位号改名 + 板侧同步 B-1~B8 ⇒ 网表重出★ | 155 | 1 | 1% |
| `HW/netlist_v1_pins.csv` | ★位号改名 ⇒ 脚表重出★ | 62 | 3 | 5% |
| `HW/PCB/FET3572C_PIN_TABLE.csv` | ★位号/脚位改名 ⇒ 脚表重出★ | 20 | 20 | 100% |
| `HW/BOM_v1.csv` | ★位号改名 ⇒ BOM 重出★ | 12 | 8 | 67% |
| `MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md` | ★D_LED_G 落位 ⇒ 结构/校准页改★ | 13 | 5 | 38% |
| `SW/STORAGE_CAPACITY_MATRIX.md` | ★板侧同步 ⇒ 存储矩阵页改★ | 6 | 3 | 50% |
| ★**小计** ★ | | ★**268** ★ | ★**40** ★ | ★**15%** ★ |
| ★**另: `state/fragments/hw.yaml` / `mech.yaml`** ★ | ★**任何 agent 的一次 `frag_write.py` 都整份重排** ★ | ★**3** ★ | ★**3** ★ | ★**100%** ★ |
| ★**全部 373 锚** ★ | | ★**373** ★ | ★**59** ★ | ★**15.8%** ★ |

★**★★当天会不会当场再漂? ⇒ 【会, 而且是必然】★★**

★**① 268 条锚 (★占全部 373 锚的 71.8%★) 挂在当天会被整份重出的文件上** ⇒ ★**行号必然重排** ★
★**② 改名那一刀会改的【名字】正是锚的【期望串】**: ★**`LED_G_D` → `D_LED_G` 的教训已经在盘上 ⇒ ★**当天要改的位号/网名, 正是真相页锚里写的那个串** ⇒ ★**改完当天, 【锚的期望串】与【盘上的名字】会同时错位** ★
★**③ 脚表 `FET3572C_PIN_TABLE.csv` 现在就已经 20/20 全漂 (100%)** ⇒ ★**说明它【每天都在重排】⇒ 当天它必然再排一次** ★
★**④ `state/fragments/*.yaml` 是【最高频变动源】**: ★**本单跑的这 20 分钟里, `hw.yaml` mtime 就是 11-30 17:00 (还在被人写) ⇒ ★**C 类锚当天必再漂** ★

### §4-2 · ★当天该怎么防 (★建议, 不代拍★)

| # | 建议 | 为什么 | 成本 |
|---|---|---|
| ★**①** ★ | ★**【内容锚 + 期望串】取代【行号 + 网名】** ⇒ ★**锚写成 `文件#定位串=期望串` (★例: `HW/PCB/FET3572C_PIN_TABLE.csv#ball=1AD17` / `HW/netlist_v1.csv#net=ID_DETECT_1`★)** ⇒ ★**行号重排不致命, 期望串才致命** ★ | ★**这正是 §2-2 的 32 条判据不适用那批的修法 ⇒ 【一次改完, 以后不漂】** ★ | ★**32 条真相页正文行 (★main 的地界★) + 闸侧已支持 `evidence_specs`** ★ |
| ★**②** ★ | ★**闸在那一趟跑完【之后】现算并逐条点名** ⇒ ★**把 `check_truth_page_anchor_drift.py` 挂进【板那一趟的收尾清单】, 不是门禁链 (★零挂链纪律★), 而是【那一趟的验收步骤】** ★ | ★**闸已能逐条点名 + 分类 ⇒ 【谁的名字改了, 哪个锚该跟着改】当场就能点出来** ★ | ★**只加一行验收步骤** ★ |
| ★**③** ★ | ★**分片锚一律换内容锚 (★`文件#key=…+字段路径`★)** ⇒ ★**这是唯一一类【结构上不可能稳】的锚** ★ | ★**§2-3 的铁证: 同一个行号 20 分钟内指向了完全不同的内容** ★ | ★**3 条 + 闸侧支持** ★ |
| ★**④** ★ | ★**改名那一刀, 让真相页的【期望串】跟着【改名表】走** ⇒ ★**闸读同一份受控真源 (★`logs/iss321/rename_sets.json` 那类★) ⇒ 【旧名 ⇒ 新名】自动对齐** ★ | ★**否则改完当天, 32 条判据不适用的锚会【集体假红】** ★ | ★**闸侧加一张改名表 (★建议, 未实现★)** ★ |
| ★**⑤** ★ | ★**当天【不要】先改名再补锚** ⇒ ★**顺序应当是: 先把锚改成内容锚 (①②③) ⇒ 再动板那一刀** ⇒ ★**否则当天要同时改 268 个行号锚, 而它们【当天写完立刻又会被别的改动推走】** ★ | ★**★这正是 ISS-438 的教训复刻: main 亲手修了自己眼前那 3 道闸, 其余 39 条没人管 ⇒ 【同一个病只治了三处】★** ★ | ★**顺序 = 一次改对, 不是当天补作业** ★ |

---

## §5 · 证据分级

| 断言 | 等级 | 依据 |
|---|---|---|
| 扫描器 rc=0 · 输出 226 页 / 14 块 / 533 行 / 292 锚 / 39 漂 (行级) · 373 锚 / 59 漂 (全量) | ★**[实测]** ★ | ★**本 job 本机实跑 (17:2x) · 留证 `logs/iss441/scan_evidence_anchor_drift_cont2.out` + `scan_records_cont2.json`** ★ |
| 新闸 `--selftest` rc=0 末行逐字 `ALL TESTS PASS` (6 条反向用例全过) | ★**[实测]** ★ | ★**本 job 本机实跑 · 留证 `logs/iss441/gate_selftest_cont2.out`** ★ |
| 新闸裸跑 rc=1 · T1 红 · T2/T2b/T3/T5/T6 全绿 · 逐条点名 59 条 | ★**[实测]** ★ | ★**本 job 本机实跑 · 留证 `logs/iss441/gate_bare_cont2.out`** ★ |
| `check_sw_unc45_fw_usage.py` 现在 rc=1 (T2 红 1 处: #37 LED_G_D → `check_sw_ref_reachability.py:178`) | ★**[实测]** ★ | ★**本 job 本机实跑 · 留证 `logs/iss441/existing_gate_unc45_fw_usage_cont2.out`** ★ |
| 该红是【今天才有的】, 不是老账 (★今天 07:44 那道闸还是全绿★) | ★**[实测]** ★ | ★**题面 §0⑦ 引 `state/ROUND_LOG_cron775d_2026-11-30_0744.md` L73「T1~T6 全 ✅」+ 本 job 实跑 `check_sw_ref_reachability.py` mtime 11-30 13:17** ★ |
| `LED_G_D` 在 `check_sw_ref_reachability.py` 里 0 命中 (只剩 `D_LED_G` L222 / `R_LED_G` L263) | ★**[实测]** ★ | ★**扫描器候选行现算 + `grep -c` 复核** ★ |
| `state/fragments/hw.yaml:7860` 在题面抽验时是 `  ref: ''`, 本单再读已变成 `- key: iss260_selftest_11_cases` | ★**[实测]** ★ | ★**题面 §0③ 逐字 + 本 job 现读同一行** ★ |
| `rk3572_datasheet_V1.1.txt` 真行数 2921 vs `splitlines()` 2967 (form feed 47) | ★**[实测]** ★ | ★**闸 T2b 逐字 + 扫描器 `semantics_trap`** ★ |
| 板三证 md5 `611b869e13518c3c023fb178f91a0075` / 4940213 B / mtime_ns `1793920037362193413` 前后逐字未变 | ★**[实测]** ★ | ★**闸 T5 + `md5sum` / `stat` 实跑** ★ |
| 三张真源表 md5 未变 (netlist `6aee500e…` / netlist_v1_pins `9174309d…` / BOM `5b999399…`) | ★**[实测]** ★ | ★**闸 T5 + `md5sum` 实跑** ★ |
| 零挂链 (grep `check_truth_page_anchor_drift` 于 `state/gate_check.py` = 0) | ★**[实测]** ★ | ★**闸 T6 + 独立 grep** ★ |
| 「32 条是判据不适用」这一判读 | ★**[推算]** ★ (★机器判据 = 次级身份串命中·★但「那一行确实是该证据」是本单的人工判读·★最终由 main 认★) | ★**§1 表逐条给了机器依据 (命中了哪个次级串)** ★ |
| 「板那一趟当天 268 条锚会再漂」 | ★**[推算]** ★ (★依据 = 当天要重出的文件清单 (题面 §5⑤) × 机器现算的锚挂载数★) | ★**§4-1 表** ★ |
| 板那一趟「当天会不会当场再漂」的最终答案 | ★**[推算]** ★ (★本单【零写板】⇒ 没法真跑一遍板那一趟来验★) | ★**§4-2 的建议就是为【防这件事】设计的** ★ |

---

## §6 · 未决项 (★要 main 拍的, 本单一件不代拍★)

| # | 未决项 | 为什么必须 main 拍 | 本单交到哪一步 |
|---|---|---|
| ★**1** ★ | ★**那 3 条 N 类 (无候选) 怎么修** ★ | ★**串 0 命中 + 锚行无次级身份串 ⇒ ★**「锚写错 / 目标串改名 / 指错文件」三种可能本单无法机器区分** ⇒ ★**改哪条都是改已签收真相页的正文** ★ | ★**本单交: 逐条的【现在那行实际内容】+【该行的全部身份串】+【该文件里含该串的所有行】+ 三个候选判法 (★见 §1 表 #2/#3/#4 与嵌套表对应行★)·★**一个字节都没改**★ |
| ★**2** ★ | ★**那 1 条 A 类 (`check_sw_ref_reachability.py:178`) 是【改锚】还是【改描述】** ★ | ★**`LED_G_D` 在该文件已 0 命中 ⇒ 【锚的语义】变了 ⇒ 【改锚到 L222】与【保留历史网名 + 补期望串】是两条不同的路, 后果不同** ★ | ★**本单交: 候选行 L222/L263 + 两个改法 + 各自已有的验证方式 (§2-1)** ★ |
| ★**3** ★ | ★**那 32 条判据不适用 ⇒ 给不给它们补 `evidence_specs`** ★ | ★**这是【改 32 处真相页正文】的批量动作 ⇒ 归 main 拍 (★真相页是已签收件★) ★ | ★**本单交: 闸侧 `evidence_specs` 分支已实现 + 逐条给了「该含哪个串」(机器现算) ⇒ ★**main 一旦拍, 改法是机械的** ★ |
| ★**4** ★ | ★**那 3 条 C 类要不要改成内容锚 (`文件#key+字段路径`)** ★ | ★**§2-3 已给出结构事实 (行号在分片上结构上不可能稳) ⇒ ★**但【改成什么形态】是真相页正文的设计决定** ★ | ★**本单交: 铁证 (同一行号 20 分钟内指向不同内容) + 建议形态 + 闸侧支持** ★ |
| ★**5** ★ | ★**新闸要不要挂 `state/gate_check.py`** ★ | ★**★本单【零挂链】(★硬边界⑤★) ⇒ 挂不挂 = main 的地界** ★ · ★**且现状挂上去会【立刻变恒红】(★59 条漂着★) ⇒ ★**必须先拍 §6-3/4 再谈挂链** ★ | ★**本单交: 零挂链自证 (grep = 0) + 挂链后果的读数 (裸跑 rc=1)** ★ |
| ★**6** ★ | ★**板那一趟当天: 先改锚还是先改名** ★ | ★**§4-2 ⑤ 给了建议 (先改锚再动板) ⇒ ★**但【顺序】= 那天的一次性动作编排 = main 的地界** ★ | ★**本单交: 顺序建议 + 理由 (当天写完立刻会被别的改动推走)** ★ |
| ★**7** ★ | ★**「真相页散文锚」(实测 756 条) 要不要单开一条闸** ★ | ★**★它们【没有机器可判依据】(★路径写法不统一·★直接套行号判据会产 53 条假红★) ⇒ ★**属另一条闸的活 ⇒ 本单只交边界, 不立项** ★ | ★**本单交: 边界说明 + 假红条数 (53) 的机器读数** ★ |

### §6-1-b · ★★本单【引入】的一个红 (★owner 是本单·★如实登记★)★★

★★**兄弟闸 `SW/tools/check_sw_unc45_unjudgeable_closure.py` 的 T5「零引用自证」, 在本单真相页落盘后从 ✅ 变 ❌** ★★

| 对照实验 (★本单亲手做·★可复现★) | 读数 |
|---|---|
| ★**移走本单真相页 ⇒ 兄弟闸** ★ | ★**rc=0 · T5 ✅ (阳性对照 BAT_DET 163 行 · 声明零引用者实测全 0)** ★ |
| ★**放回本单真相页 ⇒ 兄弟闸** ★ | ★**rc=1 · T5 ❌ (阳性对照 171 行 · C4-3 命中 10 / FW-1 命中 17 / FW-2 命中 12 / FW-6 命中 10)** ★ |

★**归因 (源码实读)**: ★**兄弟闸的 T5 扫 `SW/**` 全树找网名 (`collect_files()` → `scan_sw()`), 把【分析产物页】当成【固件引用】⇒ 假红** ★
★**本单真相页里的命中数 (`LED_G`×10 · `ID_DETECT_0`×17 · `ID_DETECT_1`×12) 与那四个红格的命中数逐个吻合** ★

★**★★这是【同一个坑第三次复发】★★★**: ★**兄弟闸源码 L88-L93 逐字记着 main 2026-11-30 10:45 为 ISS-433/434 登记过一次 (★「它们逐条讨论 LED_G / ID_DETECT_0 / ID_DETECT_1 ⇒ 是【分析产物】不是【固件引用】」★) ⇒ ★**手工维护的排除名单 ⇒ 每出一张新真相页就要手工加一次 ⇒ 治标不治本** ★**

★**★本单为什么不自己修 (★硬边界④·★零改既有闸判据★)★**: ★**兄弟闸是已签收闸, 题面明令一个字节不许改; 且这次的修法实际是【改判据边界】⇒ 归 main 拍** ★

★**★给 main 的精确修法 (一条)★**:
```python
# ★SW/tools/check_sw_unc45_unjudgeable_closure.py★ 的 SELF_PRODUCED 里加:
"BOARD_ONEPASS_TRUTH_PAGE_ANCHOR_DRIFT.md",   # ISS-441 真相页 (含 LED_G/ID_DETECT_0/1)
```
★**★为什么只加这一件 (本单实测)★**: ★**本单两件工具脚本源码里那 10 个网名【全部 0 命中】⇒ 只有真相页需要登记** ★

★**★机制级建议 (★别再手工加名单★)★**: ★**① 从 `state/fragments/*.yaml` 的 `artifacts` 现读【分析产物】自动排除 · ② 真相页内带机器可读的 `artifact_class: analysis` 标记自动排除 · ③ 兜底: T5 阳性对照从【命中 > 0】改成【命中数落在【上次值 ± 已知增量】】⇒ 漏登记也只是计数漂移不再红** ★

★**★影响面 (本单逐个核过)★**: ★**兄弟闸 T5 = 本单引入的红 (rc=1, ★但它零挂链 ⇒ 不影响门禁链 gate_check rc=0/Q1 18/18★) · `check_sw_unc45_fw_usage.py` 的判绿结论没变 (★它 T2 那条红是既有的·与本单无关★) · `check_sw_ref_reachability.py` rc=0 没影响 · 本单新闸也没影响 (★我的真相页没有 json 机器块 ⇒ 锚数仍 373 · 漂仍 59★)** ★

### §6-1 · ★本单【没做】的事 (★如实登记·★不瞒★)★

| 项 | 状态 |
|---|---|
| ★**逐条手改 39 条真相页正文** ★ | ★**没做 (★硬边界③: 那是 main 的地界★) ⇒ 本单只给逐条建议 + 判据依据** ★ |
| ★**修 `check_sw_unc45_fw_usage.py` 的那条红** ★ | ★**没做 (★硬边界④: 那是已签收闸★) ⇒ 本单只逐条点名它红在哪一格 + 给 main 怎么修的建议 (★§2-1★)** ★ |
| ★**挂 `state/gate_check.py`** ★ | ★**没做 (★硬边界⑤★) ⇒ T6 自证 grep = 0** ★ |
| ★**改任何既有真相页正文一个字节** ★ | ★**没做 (★硬边界③★) ⇒ 4 个已签收页 (UNC45_FW_USAGE / UNC45_UNJUDGEABLE / C4_BUCKET_SOURCE_DEDUP / ONETRIP_ZERO_COPPER_SINGLE_END_FW_USAGE) 一个字节没动** ★ |
| ★**动板 / 落表 / 外发 / 自签台账** ★ | ★**没做 (★硬边界①②⑦⑧★)** ★ |
| ★**那 3 条 C 类改成内容锚后的自证 (★真跑一次 `frag_write.py` 再验★)** ★ | ★**没做 (★本单无权写别人分片·★且 C 类改法本身要 main 先拍★) ⇒ 已列入 §6-4** ★ |

---

## §7 · 交付物索引

| # | 路径 | 性质 |
|---|---|---|
| ① | `SW/BOARD_ONEPASS_TRUTH_PAGE_ANCHOR_DRIFT.md` | ★**本真相页 (新建)** ★ |
| ② | `SW/tools/scan_evidence_anchor_drift.py` | ★**扫描器 (新建·只读·可复现)** ★ |
| ③ | `SW/tools/check_truth_page_anchor_drift.py` | ★**通用漂移闸 (新建·零挂链)** ★ |
| ④ | `state/fragments/sw.yaml` | ★**自有分片 (走 `state/frag_write.py` 原子写)** ★ |
| ⑤ | `HANDOFF/2026-11-30_sw-lead_ISS441_真相页证据锚漂移.md` | ★**交卷页 (新建)** ★ |
| ⑥ | `logs/iss441/` | ★**留证目录** ★ |

★**★一句话收口**: ★**「有多少条漂了」= 39 (行级) / 59 (全量) · 这件事【有机器能查】= 是 (闸已落盘, rc=1 是现状) · 但【有多少条真指错了】= 1 条 ⇒ ⇒ ⇒ 交付重心不是「清 39 条账」, 是【把锚的机制从【行号】换成【内容】+【闸在板那一趟当天现算点名】** ★
