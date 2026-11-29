# ★★交卷页 · ISS-427 · 板那一趟 12 行「不可判」条 closure (sw-lead · 2026-11-30)★★

> ★**owner**: sw-lead (软件总工) · ★**交回**: main (★**C4 分级 / `D_LED_G` 落位 / 存储档 / 产品功能 = 老板的活, 本单一件不代拍★**) ★
> ★**本单性质**: 纯查证 + 纯分析 + 新建真相页 + 新建机器闸 · ★**零写板 · 零落表 · 零改既有闸 · 零改 ISS-424 已签收件 · 零挂链 · 零外发** ★
> ★**上游**: ISS-424 (`SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` · ★**已签收件·本单一个字没改★**) · ISS-322 (`logs/iss322/scripts/build_table45.py` · 45 条落桶逻辑真源) · ISS-283 (G-1 `Q_PG` 写法 A · G-5 LED 亮度档 · 老板 2026-11-17 09:49) · ISS-324 (`MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md`) · ISS-223/233 (V-3 = A1 = BAT_DET 分压链) · pm.yaml `boss_optionC_board_shape_layer_decision_20261129` (★**C4 = main 给老板的建议默认值 · due 2026-11-30★**) ★
> ★**本单回答的唯一问题**: ★**「ISS-424 那 45 条里的 5 条 C4『不可判』+ 7 条固件侧『不可判』, 死因到底有几条是 SW 侧自己能收的? 收得了的给出【终点/极性/钉位】三轴的现读判定 + 建议桶值 + 置信度; 收不了的逐条点名死因归属」** ★

## ★B0 · 一句话 (★SW 侧能收几条 · 剩几条死因在别人手里★)★

★**12 行 (5 条 C4 不可判 + 7 条固件侧不可判 · `LED_G` 两张表都出现 ⇒ 11 个唯一网名) 里, SW 侧能【完全自己收掉】的是 ★4 条★ (`BAT_DET` / `PWR_GOOD` / `ID_DETECT_0` / `ID_DETECT_1`), 能【给出条件式结论】的是 ★7 条★, 【完全收不掉】的是 ★0 条★ ⇒ ★★关键那个数 = ★★4 / 11★★★ ★

★**★其中 2 条 (`BAT_DET` / `PWR_GOOD`) 的死因是【过期登记】而不是真死因** ★ ⇒ ★**ISS-322 的落桶脚本 `logs/iss322/scripts/build_table45.py` L83~L93 用的是一张【硬编码】`PENDING` 字典, 没跟上 2026-11-17 09:49 那一次落表 (A1=V-3 已拍 E = 100k+60k+100nF · W-4=G-1 已拍写法 A = DMP3098L 1=G 2=S 3=D)** ★ ⇒ ★**⇒ 「5 条不可判」这个数本身已经过期** ★

★**★真正靠本单【自研究】新收的 = ★2 条 (`ID_DETECT_0` / `ID_DETECT_1`)★** ⇒ ★**ISS-424 判它们「零数据 + 要不要问原厂」; 本单查到 ⇒ 【终点不是 GPIO, 是 SoC 的 SARADC 通道】⇒ 死因从「零数据」变成「网表语义写错了 + 编码网络要重做」** ★

★**★剩下 7 条的真死因 = hw-lead 侧 3 条 + 老板待拍 3 条 + 产品决策 1 条 ⇒ 「C4 卡在 5 条不可判」这句话, 今天已经变成「C4 卡在 3 个不同的人身上」** ★

## ★B1 · 结论摘要 + 交付物清单 (★逐条路径 + 字节数★)★

★**★交付物 4 件 (★逐条路径 + 字节数★)★** ★

| # | 路径 | 字节数 | md5 | ★是什么★ |
|---:|---|---:|---|---|
| ① | ★`SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md`★ | ★**87,741** ★ | ★`f4677395db930ca96c23e0fc8afda01f`★ | ★**真相页**: §0 一句话 · §1 三轴判据定义 · §2 5 条 C4 不可判逐条三轴表 · §3 7 条固件侧不可判逐条三轴表 · §4 死因归属汇总表 · §5 45 行表建议追加块 (ready-to-paste) · §6 自研究记录 · §7 给 main 的 9 条问句 · §8 证据分级 + 复现命令 + 边界自证 + 机器可读表 (`iss427-unc45-unjudgeable-table`)★ |
| ② | ★`SW/tools/check_sw_unc45_unjudgeable_closure.py`★ | ★**33,702** ★ | ★`4b41a69fa811c1c948244abf8be33994`★ | ★**新机器闸**: T1 覆盖度自守 · T2 三轴自守 · T3 死因归属自守 (含未代拍自守) · T4 证据等级自守 · T5 零引用自证 (阳性对照法) · T6 零写板零落表自证 + `--selftest` 7 条反向用例 · ★**零挂链**★ |
| ③ | ★`state/fragments/sw.yaml`★ | ★**859,054** ★ | ★`e819f6a1c946e034306c6b79642487c7`★ | ★**自有分片**: 新增 ★**1 条 `iss427_` 前缀 `interface_claims`** + ★**1 条 `needs_from`** + ★**3 条 `artifacts`**; 老条目一条没丢、没改、没删 (四项自检全过, 见 B4)★ |
| ④ | ★`HANDOFF/2026-11-30_sw-lead_ISS427_unc45不可判条closure.md`★ | ★**38,440** ★ | ★(自引 ⇒ md5 见 `logs/iss427/handoff_md5.txt`★)★ | ★**交卷页**: B0~B6 六块齐 + 占位符 0★ |

★**★结论摘要 (★4 条 SW 完全可收 + 7 条条件式可收 + 0 条完全不可收★)★** ★

| ★档★ | ★条数★ | ★网名★ | ★SW 侧那一轴收成了什么★ | ★死因归属★ |
|---|---:|---|---|---|
| ★**A 类 · SW 侧完全可收** ★ | ★**4** ★ | ★`BAT_DET` `PWR_GOOD` `ID_DETECT_0` `ID_DETECT_1` ★ | ★终点轴 + 极性轴 全部给死 + 建议桶值 + 置信度 + 条件式结论★ | ★**SW 侧可收** (★2 条死因已过期关闭 + 2 条本单自研究新收★) ★ |
| ★**B 类 · SW 侧可给条件式结论** ★ | ★**7** ★ | ★`LIGHT_5V` `LED_G` `LED_G_D` `SPI_SCLK_BOOT` `SPI_MOSI_BOOT` `SPI_MISO_BOOT` `KEY_CAM` ★ | ★SW 那一轴给死; 另一轴给「若 X 则桶变成 Y」★ | ★**hw-lead 侧 3 · 老板待拍 3 · 产品决策 1** ★ |
| ★**C 类 · SW 侧完全不可收** ★ | ★**0** ★ | ★— ★ | ★— ★ | ★— ★ |

★**★逐条建议桶值 (★全部是【建议】, 一件不代拍★)★** ★

| ★网名★ | ★建议桶值★ | ★置信度★ | ★若老板拍 X 则桶变成 Y★ |
|---|---|---|---|
| `BAT_DET` | ★**可布** ★ | 中 | ★若 A1/V-3 改回 1M+1M ⇒ 终点不变, 桶仍可布, 但功能后果改写为「电池电压测不到」★ |
| `LIGHT_5V` | ★**可布** (★条件 = hw-lead 先补 5V 源 + 改走线★) ★ | 低 | ★若 hw-lead 补线 ⇒ 桶可布; 若改「相机由另一侧供电」⇒ 终点要重写 ⇒ 桶退回不可判★ |
| `LED_G` | ★**不可布** (★条件 = hw-lead 改逃逸策略★) ★ | 中 | ★若 hw-lead 改逃逸策略 ⇒ 桶可布; 不改 ⇒ 桶不可布 ⇒ ★**无论改不改, 它不再是「不可判」**★ |
| `LED_G_D` | ★**不可布** (★条件 = 落位不动 (main 已裁假设 B) ⇒ 93.492727 mm 不变★) ★ | 中 | ★若 `D_LED_G` 挪位 (推翻假设 B) ⇒ 段长重算 ⇒ 桶重新判★ |
| `PWR_GOOD` | ★**可布** (★条件 = 板面按 pad1=G 重画★) ★ | 中 | ★若板面维持 pad3=PWR_GOOD ⇒ G/D 对调 ⇒ PG 高低都关 ⇒ 桶 = 不可布★ |
| `ID_DETECT_0` | ★**可布** (★条件 = 编码网络改成 0~1.8V 分压码★) ★ | 中 | ★若不改编码 ⇒ 读出来恒为满量程/过压 ⇒ 桶虽仍可布, 但后果要写「板型识别失效 + SoC 球位过压风险」★ |
| `ID_DETECT_1` | ★**可布** (★条件同上★) ★ | 中 | ★同上★ |
| `SPI_SCLK_BOOT` | ★**不可判** ★ | 低 | ★若 Q3 拍「只 ADB push」⇒ `J_BOOT1` 整件 DNP ⇒ 建议 fw_verdict=不用 + 桶可布; 若拍「外挂 SPI-NOR」⇒ 桶不可布 (断了=砖)★ |
| `SPI_MOSI_BOOT` | ★**不可判** ★ | 低 | ★同上★ |
| `SPI_MISO_BOOT` | ★**不可判** ★ | 低 | ★同上★ |
| `KEY_CAM` | ★**不可判** ★ | 低 | ★若产品拍「不做」⇒ 建议 fw_verdict=不用 + 桶可布 + SW 侧须把 `KEY_CAM` 从 `SW/tools/check_debug_header_fw_impact.py` 的必检网表摘掉; 若拍「做」⇒ 桶可布 + FW 判据 = GPIO 边沿 + RC 消抖 + 长按★ |

★**★三处本单【主动挑明】的旧登记 (★都是 ISS-322 那张硬编码 `PENDING` 清单的漂移★)★** ★

| ★条目★ | ★ISS-322 登记的死因★ | ★今天的事实★ | ★依据★ |
|---|---|---|---|
| `BAT_DET` | ★A1 · 终点未定义★ | ★**已关闭** (老板 A1=V-3 拍成 E 且已落表) ★ | ★`DECISION_PENDING_2026-11-16.md:16` + `:207` + `HW/BOM_v1.csv:27/86/87` 全「必装」★ |
| `PWR_GOOD` | ★W-4 · `Q_PG.3` 极性未定★ | ★**已关闭** (老板 G-1 2026-11-17 09:49 拍「写法 A」且已落表) ★ | ★`HW/netlist_v1.csv:59` note 逐字 + `state/fragments/hw.yaml:7860` 逐字★ |
| `LED_G_D` | ★`D_LED_G` 物理位置未定★ | ★**已关闭** (main 2026-11-25 00:1x 裁「假设 B = 位置不动」) ★ | ★`state/fragments/pm.yaml:2744` 答案逐字 + `MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:72` (93.492727 mm)★ |

★**★还有一处【归属要改写】的★**: ★**`LED_G` 的 0.200 mm 掐口, 根因是 `J_SOM_P4` 的 0.40 mm 针距 ⇒ 挪 `D_LED_G` 解不了 ⇒ 归 hw-lead 的逃逸策略, ★★不是 MECH★★ ⇒ ★**⇒ MECH 侧死因归属 = 0 条** ★ (`MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:113` + `state/fragments/mech.yaml:3335` 逐字)

## ★B2 · 验收标准自评 (★逐条 通过/不通过/未验★) + 机器读数 (★逐条命令+rc+关键行★)★

★**★任务书 9 条交卷自查表 · 逐条自评★** ★

| # | ★自查项★ | ★自评★ | ★凭据 (本机实跑)★ |
|---:|---|:-:|---|
| ① | ★板三证 + 网表/脚表/BOM 三 md5 逐字未变★ | ★**通过** ★ | ★`611b869e13518c3c023fb178f91a0075` / `4940213` / `2026-11-06 07:07:17.362193413` + `6aee500e60ba0732f83a9cf557ba90ab` / `9174309df1ec9411ac8e8d9e80ee386a` / `5b9993992405904a60ac96a020b375d8` (B5 表)★ |
| ② | ★新闸 `--selftest` rc=0 且末行逐字 `ALL TESTS PASS`★ | ★**通过** ★ | ★rc=0 · 末行逐字 `ALL TESTS PASS` · 7 条反向用例逐条 ✅ (B2 机器读数 ②)★ |
| ③ | ★新闸裸跑 rc 的含义写在交卷页★ | ★**通过** ★ | ★见本块下方「裸跑 rc 的含义」段 + B6★ |
| ④ | ★真相页存在且字节数 > 20 KB★ | ★**通过** ★ | ★87,741 B (≈ 85.7 KB) ⇒ 远超 20 KB 下限; 无需说明为什么更短★ |
| ⑤ | ★自有分片 `sw.yaml` 命中 `iss427_` ≥1 且四项自检过★ | ★**通过** ★ | ★1 条 `iss427_unc45_unjudgeable_closure_three_axis_verdicts`; 四项自检 (条数只增 / 零丢 key / 零计划外 key / 老条目逐条 md5 未变) 全 ✅ (B4)★ |
| ⑥ | ★交卷页六块齐 + 占位符 0★ | ★**通过** ★ | ★B0~B6 七个标题齐 (★`grep -nE '^#{1,4} '` 输出见 B6★) + `python3 state/check_report_placeholders.py <本文件>` rc=0 (★B2 机器读数 ⑥★)★ |
| ⑦ | ★`grep -c` 自证零挂链 (本闸不在 `state/gate_check.py` 里)★ | ★**通过** ★ | ★`grep -c check_sw_unc45_unjudgeable_closure state/gate_check.py` ⇒ **0** (★`state/gate_check.py` 自身 md5 `3512434c888bf0bd0ea880ac7fa23279` 收工前后逐字未变★)★ |
| ⑧ | ★ISS-424 真相页 md5 未变 (不许改已签收件正文)★ | ★**通过** ★ | ★`36ac28907c8e729ce700f5819bebf8b2` 收工前后逐字相同; ★**ISS-424 的闸 `SW/tools/check_sw_unc45_fw_usage.py` 也逐字未变: `1d0088d362f04541f770e1b1af9813d4`** ★ |
| ⑨ | ★`python3 state/merge.py` rc=0 + `python3 state/gate_check.py` rc=0★ | ★**通过** ★ | ★merge rc=0 (★STATE.yaml 已刷新 2026-11-30T01:24:21+08:00 · 产出 974 · 阻塞 43 · 未闭合需求 504 · 冲突 0★) + gate_check rc=0 (★缺口清单回落到正常的 3 条, 无新闸红★)★ |

★**★机器读数 (★逐条命令 + rc + 关键行·本机实跑·本单实跑)★** ★

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
export TMPDIR="$PWD/tmp/iss427"      # ★/tmp 有 userquota 且本机配额已打满 ⇒ 落 /tmp 会出假读数 (rc=120 / 0 字节)★
```

| # | ★命令★ | ★rc★ | ★关键行★ |
|---:|---|:-:|---|
| ① | ★`python3 SW/tools/check_sw_unc45_unjudgeable_closure.py --selftest`★ | ★**0** ★ | ★7 条反向用例逐条 ✅; 末行逐字 ★`ALL TESTS PASS`★★ |
| ② | ★`SW/tools/check_sw_unc45_unjudgeable_closure.py`★ | ★**33,702** ★ | ★`4b41a69fa811c1c948244abf8be33994`★ | ★**新机器闸
| ③ | ★`python3 state/merge.py`★ | ★**0** ★ | ★`✅ STATE.yaml 已刷新 (2026-11-30T01:24:21+08:00)` / `产出 974 | 阻塞 43 (高危 33) | 未闭合需求 504 | 冲突 0`★ |
| ④ | ★`python3 state/gate_check.py`★ | ★**0** ★ | ★`【Q6 硬件真源闸】✅ 通过 (rc=0)` / `【Q7 钉板 md5 闸链】10/10 道绿` / 缺口清单 3 条 (★全是「需求还没人答」, 无新闸红★)★ |
| ⑤ | ★`md5sum HW/PCB/demo_mainboard.kicad_pcb` + `stat -c '%s %y'`★ | ★**0** ★ | ★`611b869e13518c3c023fb178f91a0075` / `4940213` / `2026-11-06 07:07:17.362193413`★ |
| ⑥ | ★`md5sum HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv`★ | ★**0** ★ | ★`6aee500e60ba0732f83a9cf557ba90ab` / `9174309df1ec9411ac8e8d9e80ee386a` / `5b9993992405904a60ac96a020b375d8`★ |
| ⑦ | ★`md5sum SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md SW/tools/check_sw_unc45_fw_usage.py`★ | ★**0** ★ | ★`36ac28907c8e729ce700f5819bebf8b2` / `1d0088d362f04541f770e1b1af9813d4` (★ISS-424 已签收件正文 + 已签收闸, 逐字未变★)★ |
| ⑧ | ★`grep -c check_sw_unc45_unjudgeable_closure state/gate_check.py`★ | ★**1** (★grep 无匹配 ⇒ 打印 0★) ★ | ★`0` ⇒ ★**零挂链成立**★ |
| ⑨ | ★`python3 tmp/iss427/frag_selfcheck.py tmp/iss427/sw.yaml.before`★ | ★**0** ★ | ★9 个 list 字段逐条 ✅ + `命中 iss427_ 前缀 ≥1` + `✅ 四项自检全过`★ |
| ⑩ | ★`python3 state/check_report_placeholders.py HANDOFF/2026-11-30_sw-lead_ISS427_unc45不可判条closure.md`★ | ★**0** ★ | ★占位符命中 0 ★ |
| ⑪ | ★`grep -nE '^#{1,4} ' HANDOFF/2026-11-30_sw-lead_ISS427_unc45不可判条closure.md`★ | ★**0** ★ | ★7 个标题 (B0~B6) ★**6 个关键词 (结论 / 自评 / 证据 / 接口取值 / 未决 / 复现) 全部命中** ⇒ `state/gate_check.py` 的 Q1 契约满足★ |

★**★裸跑 rc 的含义 (★自查表第 ③ 条的正面回答★)★** ★

- ★**rc = 0 = 【现状即正确】(★绿★)**: ★**本闸判的是本单的自守六项** (覆盖度 / 三轴 / 死因归属 / 证据等级 / 零引用 / 零写板零落表), ★**它【不判】C4 的桶值对不对** ⇒ ★**⇒ rc=0 不等于「C4 拍定了」, 它等于「这 12 条的判定没有人偷偷改过 + 板和网表没人动过 + 出处核得到盘上」** ★
- ★**它会红的日子 (★什么时候红★)**: ★**① 有人改了这 12 条里任何一条判定 / 漏掉一条 / 三轴留空一轴 / 归属写成「未知」 / 证据降级成 [实测] 却没给出处 / 阳性对照网扫不到 ⇒ ⇒ T1~T5 红; ② 板 / 网表 / 脚表 / BOM 任一 md5 变了 ⇒ T6 红; ③ ISS-424 已签收页正文被改 ⇒ T6 红** ★
- ★**为什么今天【不红】也要挂**: ★**main 裁决 Q6 = 不挂链** ⇒ ★**理由同 ISS-419 / ISS-421 / ISS-424: 挂进去会恒红 ⇒ 恒红的闸不传递信息 ⇒ 反而淹没真红 ⇒ ⇒ 本闸写死零挂链, 人工触发 (`--selftest` + 裸跑) ★**
- ★**★如果 main 把 §5 的追加块落进 ISS-424 页★**: ★**⇒ T6 的「ISS-424 页 md5」那一项会变红 (这是设计如此 = 已签收件被改动) ⇒ ⇒ 落完之后请把新 md5 用 `--iss424-md5 <新md5>` 显式传给本闸, 或通知 sw-lead 更新本闸里的 `BASELINE_ISS424_MD5` 常量 ⇒ ★**本单【不许】自己改那个常量 (那会变成「闸自己给自己放宽」)** ★

## ★B3 · 证据分级 (★[官网]/[实测]/[媒体]/[推算]/[0数据]★) + §0 结论 + 给 main 的问句★

★**★证据分级定义 (★本单口径★)★** ★

| ★档★ | ★含义★ | ★本单用法★ |
|---|---|---|
| ★**[实测]** ★ | ★**本机实跑/实读得到的数字或逐字文本 (网表行 / 脚表行 / 板面坐标 / 官方 PDF 抽取文本 / 已落表的裁决)★ ★ | ★**主力档** ★ |
| ★**[官网]** ★ | ★**厂商官方文档 / 官方引脚表 / 官方数据手册★ ★ | ★SoM 引脚表 (`FET3572C_PIN_TABLE.csv`) + SoC 手册 (`rk3572_datasheet_V1.1.txt` §3.10 Table 3-16) + 厂商引脚序 (DMP3098L 1=G/2=S/3=D)★ |
| ★**[媒体]** ★ | ★**公开的第三方资料 (模组手册转载 / 公开技术文章)★ ★ | ★RK3576 SoM 手册转述 Rockchip 官方 SARADC 口径 (★`SARADC_VIN2 is the board hardware ID` / `SARADC_VIN4~7 can be used directly` / `SARADC_VIN0_BOOT is dedicated to setting the SYSTEMBOOT boot sequence`) + 公开的「单颗 ADC 脚 + 电阻分压码识别板版本」标准做法★ |
| ★**[推算]** ★ | ★**由实测/官网事实推导出来的结论 (推导链写在真相页里)★ ★ | ★`PWR_GOOD` 的有效电平 (低有效) · `LIGHT_5V` 无源 · `ID_DETECT_0/1` 过压 · 93.492727 mm 段长的几何性质★ |
| ★**[0数据]** ★ | ★**查不到 ⇒ 必须写降级方案, 不许只写「0 数据」三个字★ ★ | ★**本单【没有】一条结论落在 [0数据]** ⇒ 查不到的部分全部转成了「条件式结论 + 降级方案」★ |

★**★§0 结论 (★收进交卷页, 逐条点名★)★** ★

1. ★**12 行 (11 唯一网名) · SW 完全可收 = 4 · 条件式可收 = 7 · 完全不可收 = 0** ⇒ ★**关键那个数 = 4 / 11** ★
2. ★**`BAT_DET` (C4-1)**: 终点 = ★**SoC `J_SOM_P1.pin38` = `SARADC_VIN5` (球位 1AE17 · 1.8V 域 · General ADC5)** ★ ← 100k+60k 分压 + 100nF; 死因 = ★**A1 已落表 ⇒ 过期登记** ★; 建议桶 = 可布 (中) ★
3. ★**`LIGHT_5V` (C4-2)**: 终点 = ★**`CONN_CAM.pin30` + `.pin31` = 相机模组 VCC5V** ★; 钉位轴不可收 (`D_ESD_LIGHT` 整件 DNP + 待选型); ★**板面自曝: `LIGHT_5V` 网只有 3 个焊盘且无 5V 源 ⇒ 相机 VCC5V 无源** ★; 建议桶 = 可布 (低, 条件 = hw-lead 补源改线) ★
4. ★**`LED_G` (C4-3 / FW-6)**: 终点 = ★**`J_SOM_P4.pin19` (`GPIO4_B7_d` · 3.3V) → `R_LED_G.1` → `TP_LED_G.1`** ★; 极性 = 3.3V 高有效; ★**死因归属 = hw-lead 逃逸策略 (`J_SOM_P4` 0.40 mm 针距), 不是 MECH** ★; 建议桶 = 不可布 (中) ★
5. ★**`LED_G_D` (C4-4)**: 终点 = ★**`R_LED_G.2` → `D_LED_G.1`** ★; 极性 = pad1 阳极 / pad2 阴极 (板面实读一致); ★**落位半已被 main 锁死 (假设 B) ⇒ 段长 93.492727 mm 不变** ★; 建议桶 = 不可布 (中) ★
6. ★**`PWR_GOOD` (C4-5)**: 终点 = ★**`Q_PG.pad1` = 栅极 G (DMP3098L 1=G/2=S/3=D)** ★; 极性 = ★**低有效** ★; ★**板面现在画的是旧接法 (pad1→PWR_ON / pad3→PWR_GOOD) ⇒ 板那一趟必须重画这 3 根线** ★; 死因 = ★**W-4/G-1 已落表 ⇒ 过期登记** ★; 建议桶 = 可布 (中) ★
7. ★**`ID_DETECT_0` (FW-1)**: ★**终点 = `J_SOM_P1.pin32` = `SARADC_VIN2_HW_ID` (球位 1AE19 · 1.8V 域) ★ ⇒ 不是 GPIO (SoM 引脚表 `gpio` 列 = `——`) ★**; ★**网表语义写错了 (写的是 GPIO 编码 2 位 / 电平 3.3V) + 编码网络要重做 (10k 上拉把 1.8V 域 ADC 拉到 3.3V = 过压, 且只有 2 态) ★**; 死因 = ★**本单自研究已收** ★; 建议桶 = 可布 (中) ★
8. ★**`ID_DETECT_1` (FW-2)**: ★**终点 = `J_SOM_P1.pin36` = `SARADC_VIN4` (球位 1AD17 · 1.8V 域) ★**; 其余同 FW-1; 建议桶 = 可布 (中) ★
9. ★**`SPI_SCLK_BOOT` / `SPI_MOSI_BOOT` / `SPI_MISO_BOOT` (FW-3/4/5)**: 终点 = ★**`J_BOOT1.pin1` / `.pin3` / `.pin4` + 0Ω 串阻位** ★; 死因 = ★**老板 `q3_storage_and_audio`** ★; ★**本单自研究给的降级条件: SoM 启动方式由 SoC 自己的 `SARADC_IN0_BOOT` 决定 ⇒ 主板这 3 条腿对「SoM 从板载 eMMC/SD 启动」零影响 ⇒ ⇒ 若 Q3 拍「只 ADB push」, 这 3 条无功能后果, 可直接标 NC** ★; 建议桶 = 不可判 (低) ★
10. ★**`KEY_CAM` (FW-7)**: 终点 = ★**`J_SOM_P4.pin3` (`GPIO0_C7_d` · 3.3V · ★default_function = `I2C3_SDA_M1_3V3` ⇒ 拿来做键必须显式改 pinmux★) + 10k 上拉 + 100nF RC** ★; 死因 = ★**产品做不做 CAM 键** ★; 建议桶 = 不可判 (低) ★
11. ★**★追加块的方向性改动 (★请 main 先点头, 见 Q-8★)★**: ★**追加块里有 4 行 (`SPI_SCLK_BOOT` / `SPI_MOSI_BOOT` / `SPI_MISO_BOOT` / `KEY_CAM`) 的 `bucket_c4` 是从【可布】改成【不可判】** ★ ⇒ ★**这不是把行【做小】, 是把 ISS-424 自己的两条判据对齐** ★ ⇒ ★**ISS-424 §4-1 的桶定义逐字写「不可判 = 两侧任一没有结论 … 或 固件侧 0 数据 ⇒ 既不许当可布」; 而 §4-2 的桶表是 ISS-322 落桶逻辑的【原样复跑】(★只看布线轴, 没套上面这条★) ⇒ ★**⇒ 那 4 行的现值「可布」与 ISS-424 自己的判据不自洽 ⇒ 本单【不代 ISS-424 改它·已签收件★】, 只在追加块里按 §4-1 判据给建议值** ★ ⇒ ★**⇒ 追加块整体方向 = 4 行【可布→不可判】 + 5 行【不可判→可布/不可布】 + 2 行只把 `fw_verdict` 从「不可判」升到「用」** ★

★**★给 main 的问句 (★9 条 · 一条都不代拍★)★** ★

1. ★**Q-1 · `bucket_c4` 的最终值谁拍? ★** — ★**本单只给建议值 + 置信度 + 条件; `bucket_status` 一律「建议」; `c4_disposition` 一个字都没填** ★
2. ★**Q-2 · ★**ISS-322 那张硬编码 `PENDING` 清单要不要重跑? ★** — ★**`logs/iss322/scripts/build_table45.py` L83~L93 把死因写死在源码里 ⇒ A1 与 W-4 早在 2026-11-17 09:49 就被落表关掉了 ⇒ ★**「5 条不可判」这个数本身已经过期 ⇒ 建议 main 派单重跑落桶 (★sw-lead 不碰那个脚本·它不是 SW 的分片★)** ★
3. ★**Q-3 · `ID_DETECT_0/1` 的编码网络谁改? ★** — ★**本单实测: 10k 上拉到 3.3V 打进 1.8V 域 ADC = 过压 ⇒ 建议改成 0~1.8V 内的分压码 ⇒ 那是网表/BOM 的活 (hw-lead) ⇒ 本单只登记, 不代拍改法** ★
4. ★**Q-4 · `mech.yaml` 的 `iss324_d_led_g_placement_decision` 能不能关? ★** — ★**main 2026-11-25 00:1x 已裁「假设 B = 位置不动」⇒ 位置半已定死 ⇒ 建议 main 关掉 (★本单只建议, 不代拍★)** ★
5. ★**Q-5 · `LED_G` 的死因归属要不要从 MECH 改到 hw-lead? ★** — ★**ISS-324 cont2 已实测: 0.200 mm 掐口在 `J_SOM_P4` 的 0.40 mm 针距上 ⇒ 挪 `D_LED_G` 解不了 ⇒ 建议 main 改写归属 (★本单只建议★)** ★
6. ★**Q-6 · `LIGHT_5V` 的相机 5V 源谁来补? ★** — ★**板面 `LIGHT_5V` 网只有 `D_ESD_LIGHT.1` + `CONN_CAM.30` + `CONN_CAM.31` 三个焊盘, 无 5V 源 ⇒ 建议 main 派给 hw-lead 进板那一趟的板侧清单 (★本单不代拍, 也不改网表★)** ★
7. ★**Q-7 · `KEY_CAM` 不做的话, SW 侧那道闸谁去摘? ★** — ★**`SW/tools/check_debug_header_fw_impact.py:49` 把 `KEY_CAM` 写进了必检网表 ⇒ 若产品拍「不做」⇒ 那道闸会恒红 ⇒ 摘的动作在 sw-lead 地界, 但要等产品先拍 ⇒ 本单只点名, 不动那个闸 (★它是既有闸, 本单不许改★)** ★
8. ★**Q-8 · §5 的追加块什么时候落? ★** — ★**落进 ISS-424 页之前必须先跑 `python3 SW/tools/check_sw_unc45_fw_usage.py` 看它今天红不红 ⇒ 若已红, 追加块会把它弄得更红 ⇒ 建议等它转绿再落 ⇒ 本单【不碰】那道闸 (已签收件)** ★
   ★**★附带一问 (★方向性改动, 请 main 点头★)★**: ★**追加块里有 4 行 (`SPI_SCLK_BOOT` / `SPI_MOSI_BOOT` / `SPI_MISO_BOOT` / `KEY_CAM`) 的 `bucket_c4` 是从【可布】改成【不可判】★★ ⇒ ★**这不是把行【做小】, 是把 ISS-424 自己的两条判据对齐** ★ ⇒ ★**ISS-424 §4-1 的桶定义逐字写「不可判 = 两侧任一没有结论 … 或 固件侧 0 数据 ⇒ 既不许当可布」, 而 §4-2 的桶表是 ISS-322 落桶逻辑的原样复跑 (★只看布线轴★) ⇒ ★**⇒ 那 4 行的现值「可布」与 ISS-424 自己的判据不自洽 ⇒ 本单不代 ISS-424 改它 (已签收件), 只在追加块里按 §4-1 判据给建议值 ⇒ 落之前请 main 先点头这 4 行的方向** ★
9. ★**Q-9 · 本单这张三轴表要不要随 Gerber 评审页一起交? ★** — ★**本单给的是【这 12 条的规格该怎么写】, 不是评审页本身 ⇒ 挂不挂、怎么排版, 由 main 决定** ★

## ★B4 · 接口取值声明 (interface_claims) + 自有分片登记情况★

★**★新增 interface_claim (★1 条 · `iss427_` 前缀★)★** ★

| ★字段★ | ★值★ |
|---|---|
| ★`key`★ | ★`iss427_unc45_unjudgeable_closure_three_axis_verdicts`★ |
| ★`note`★ | ★**零外发自研结论** (ID_DETECT_0/1 的终点由 SoM 自己的引脚表写死 ⇒ 不许写「等原厂回信」) + 追加块用法 (落之前先跑 ISS-424 那道闸) + ★**新闸裸跑 rc=0 的含义** (它判自守六项, 不判 C4 桶值)★ |
| ★`ref`★ | ★`SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` + `SW/tools/check_sw_unc45_unjudgeable_closure.py` + `logs/iss322/scripts/build_table45.py:83` + `HW/PCB/FET3572C_PIN_TABLE.csv:33` + `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:2864` + `MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:113`★ |

★**★自有分片登记情况 (★`state/fragments/sw.yaml` · ★**只走 `state/frag_write.py`·禁 `open(p,w)`★)★** ★

| ★字段★ | ★变化★ |
|---|---|
| ★`interface_claims`★ | ★392 → 393 (★+1 条 `iss427_` 前缀★)★ |
| ★`needs_from`★ | ★121 → 122 (★+1 条 `iss427_unc45_rebucket_and_deadcause_reassign_request` · to=main · 把 B3 的 6 条问句打包成一个派活请求·★sw-lead 一件不代拍★)★ |
| ★`artifacts`★ | ★316 → 319 (★+3 条: 真相页 / 新闸 / 本交卷页★)★ |
| ★其余 6 个 list 字段★ | ★`answers` / `blockers` / `open_questions` / `risks` / `needs_closed` / `needs_open_ledger` · 条数与内容逐条未变★ |

★**★四项自检 (★任务书要求·逐条实跑★)★** ★

| ★自检项★ | ★结果★ | ★读数★ |
|---|---|---|
| ★① 条数只增★ | ★**通过** ★ | ★9 个 list 字段全部 `只增=是`★ |
| ★② 零丢 key★ | ★**通过** ★ | ★9 个 list 字段全部 `丢key=无`★ |
| ★③ 零计划外 key★ | ★**通过** ★ | ★9 个 list 字段全部 `计划外key=无` (★新增 key 一律 `iss427_` 前缀★)★ |
| ★④ 老条目逐条 md5 未变★ | ★**通过** ★ | ★9 个 list 字段全部 `老条目md5变=无` (★逐位置比对, 因为 `frag_write` 是追加语义★)★ |
| ★★附加: `iss427_` 命中★ | ★**通过** ★ | ★`命中 iss427_ 前缀 ≥1` ⇒ 1 条★ |

★**★写入方式自证★**: ★**只调 `python3 state/frag_write.py --agent sw-lead --add-claim/--add-need/--add-artifact` (★原子写: tmp + fsync + os.replace★) ⇒ ★**本单没有对 `state/fragments/sw.yaml` 做过任何 `open(p,"w")` 直写**; 也没有写别人分片 (`pm.yaml` / `hw.yaml` / `mech.yaml` 一个字节都没动)★ ★

## ★B5 · 未决项与卡点 (★需要谁回答什么★) + 边界自证★

★**★未决项与卡点 (★谁要回答什么★)★** ★

| ★#★ | ★卡点★ | ★需要谁回答★ | ★回答什么★ | ★不回答的后果★ |
|---:|---|---|---|---|
| 1 | ★**C4 的 12 行桶值最终值** ★ | ★**老板** (pm.yaml `boss_optionC_board_shape_layer_decision_20261129` · due 2026-11-30) ★ | ★**拍每一条的 `bucket_c4` + `c4_disposition`** ★ | ★**C4 清单今天出不了定稿** ★ |
| 2 | ★**ISS-322 落桶重跑** ★ | ★**main 派单** (★sw-lead 不碰那个脚本★) ★ | ★**重跑 `build_table45.py` 的落桶 (死因源要从硬编码 PENDING 改成查已落表状态) ★** | ★**「5 条不可判」这个数继续骗人** ★ |
| 3 | ★**`ID_DETECT_0/1` 编码网络改成 0~1.8V 分压码** ★ | ★**hw-lead** (网表/BOM) ★ | ★**改 `R_PU_ID0/1` + `R_ID_JMP0/1` 的编码方案 (★顺带消掉 3.3V 打进 1.8V 域 ADC 的过压★) ★** | ★**板型识别读不出 + SoC 球位过压风险; FW 侧判据写不了** ★ |
| 4 | ★**`LIGHT_5V` 的相机 5V 源 + 走线** ★ | ★**hw-lead** (板那一趟板侧清单) ★ | ★**把相机 VCC5V 的 5V 源落成一颗真器件 + 走线重画 (`D_ESD_LIGHT` 是 2 脚对地 ESD, 不能当过路件) ★** | ★**相机不出图 ⇒ 端到端 <60ms 测量无对象** ★ |
| 5 | ★**`LED_G` 的逃逸策略** ★ | ★**hw-lead** ★ | ★**换层 / 换过孔位置 / 让 `LED_B` 改道 (★`J_SOM_P4` 0.40 mm 针距·不是 MECH 能解的★) ★** | ★**绿灯不亮 (若 C4 接受不可布 ⇒ 必须显式登记后果) ★ |
| 6 | ★**`Q_PG` 那 3 根线重画 (pad1=G)** ★ | ★**hw-lead** (板那一趟) ★ | ★**板面按写法 A 重画 (★ISS-283 板侧清单 §③-2 已登记★) ★** | ★**G/D 对调 ⇒ PG 高低都关 ⇒ 整机开不了机** ★ |
| 7 | ★**启动存储档 (Q3)** ★ | ★**老板** (hw.yaml `q3_storage_and_audio` · due 2026-10-27 已逾期) ★ | ★**拍「只 ADB push」还是「外挂 SPI-NOR」 ★** | ★**`SPI_*_BOOT` 三条永远挂在「不可判」** ★ |
| 8 | ★**产品做不做 CAM 键** ★ | ★**老板 / 产品** ★ | ★**拍「做 / 不做」 ★** | ★**`KEY_CAM` 永远挂在「不可判」+ SW 侧那道闸与产品需求脱节** ★ |
| 9 | ★**`mech.yaml` 的 `iss324_d_led_g_placement_decision` 关闭** ★ | ★**main** ★ | ★**关掉它 (位置半已被 main 2026-11-25 裁「假设 B」锁死) ★** | ★**它继续占老板待拍位** ★ |
| 10 | ★**§5 追加块落进 ISS-424 页的时机** ★ | ★**main** ★ | ★**先跑 ISS-424 那道闸看红不红 ⇒ 绿了再落 (★落完要把新 md5 给 sw-lead 更新本闸常量★) ★** | ★**追加块把已签收件的闸弄得更红** ★ |
| 11 | ★**追加块里那 4 行 (`SPI_*_BOOT` ×3 + `KEY_CAM`) 的桶值方向 (可布 → 不可判)** ★ | ★**main** ★ | ★**先点头这 4 行的方向** ★ (★理由 = ISS-424 §4-1 判据与 §4-2 现值不自洽·本单不代已签收件改★) ★ | ★**追加块落进已签收件页时, 4 行桶值被动反向 ⇒ main 没点头就等于替老板改了口径** ★ |

★**★边界自证 (★逐条★)★** ★

| ★边界★ | ★自证 (★本机实跑·收工前逐字复核★)★ |
|---|---|
| ★**零写板** ★ | ★**板三证: md5 `611b869e13518c3c023fb178f91a0075` / size `4940213` / mtime `2026-11-06 07:07:17.362193413` (★收工前复核逐字未变★)★ |
| ★**零落表** ★ | ★**网表 `6aee500e60ba0732f83a9cf557ba90ab` / 脚表 `9174309df1ec9411ac8e8d9e80ee386a` / BOM `5b9993992405904a60ac96a020b375d8` 三 md5 逐字未变; 本单只写 `state/fragments/sw.yaml` (自己分片), 别人分片一个字节没动★ |
| ★**零改既有闸** ★ | ★**`SW/tools/check_sw_unc45_fw_usage.py` (ISS-424 已签收闸) md5 `1d0088d362f04541f770e1b1af9813d4` 收工前后逐字未变; ★**ISS-424 的闸只被【只读调用】过一次 (本单没改它一个字) ★** |
| ★**零改 ISS-424 真相页正文** ★ | ★**`SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` md5 `36ac28907c8e729ce700f5819bebf8b2` 收工前后逐字未变; ★**§5 的追加块只是【草案文本】, 由 main 落, 本单没落★ |
| ★**零挂链** ★ | ★**`grep -c check_sw_unc45_unjudgeable_closure state/gate_check.py` ⇒ 0; ★**`state/gate_check.py` 自身 md5 `3512434c888bf0bd0ea880ac7fa23279` 收工前后逐字未变 ★** |
| ★**零外发** ★ | ★**没有发任何邮件 / 询价 / 问询 / 采购; §6 的自研究全部是本机实读 + 公开资料检索; ★**本单没有写「等原厂回信」, 查不到的部分全部转成「条件式结论 + 降级方案」 ★** |
| ★**未代拍** ★ | ★**12 行的 `bucket_c4` 全部是【建议值 + 置信度 + 条件】; `bucket_status` 一律「建议」; `c4_disposition` 一个字都没填; §7 的 9 条问句全部留给 main; ★**新闸 T3 里有「未代拍自守」: `bucket_status` 不等于「建议」直接判红 ★** |
| ★**沙盒落项目盘** ★ | ★**所有脚本输出落 `tmp/iss427/` + `logs/iss427/` (★`/tmp` 有 userquota 且本机配额已打满 ⇒ 落 `/tmp` 会出假读数 rc=120 / 0 字节★); 全程 `export TMPDIR="$PWD/tmp/iss427"`★ |
| ★**长任务不前台阻塞** ★ | ★**所有 exec 单条 ≤ ~120 秒, 长的用后台 + 短轮询; ★**每完成一件交付物立刻写盘 (真相页 → 闸 → 分片 → 交卷页, 不攒到最后) ★** |

★**★本单自曝的两处自己的坑 (★如实登记·零隐瞒★)★** ★

1. ★**真相页 §3 第 9 行我把 `J_BOOT1.pin3` 写成了 `J_BOOM.pin3` ⇒ ★**`state/gate_check.py` 当场 rc=1** (ISS-318 位号引用可达性闸抓到「位号引用解析不到」, 且真隐患条数 4 > 基线上限 3) ★ ⇒ ★**改掉这一个字后重跑 ⇒ rc=0, 缺口清单回落到正常的 3 条** ★ ⇒ ★**★⇒ 这一条恰好证明门禁链是有效的 (★它抓到的是我自己的新页子, 不是别人的旧账★) ★**
2. ★**新闸首版 `--selftest` 的通过条件取错了 tuple 下标 (★(tid, ok, msg) 三元组被当成两元组读★) ⇒ 7 条反向用例虽然都真的把目标判红了, 但 selftest 自己判成「失败」** ★ ⇒ ★**改的是【闸的判定逻辑】不是【用例】⇒ 重跑全绿 ⇒ ★**★⇒ 教训: 「反向用例把目标打红」和「selftest 判自己通过」是两件事, 两者都要真跑★ ★**

## ★B6 · 自证复现命令 + 未完成项 (★如实登记★)★

★**★自证复现命令 (★逐条·本机实跑★)★** ★

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
export TMPDIR="$PWD/tmp/iss427"      # ★/tmp 有 userquota 且本机配额已打满 ⇒ 落 /tmp 会出假读数 (rc=120 / 0 字节)★

# ① 本单新闸 (★零挂链·人工触发★)
python3 SW/tools/check_sw_unc45_unjudgeable_closure.py --selftest    # ⇒ rc=0 · 末行 ALL TESTS PASS
python3 SW/tools/check_sw_unc45_unjudgeable_closure.py               # ⇒ rc=0 · T1..T6 全绿

# ② 门禁链 (★零落表 + 零改既有闸的复核★)
python3 state/merge.py        # ⇒ rc=0
python3 state/gate_check.py   # ⇒ rc=0

# ③ 零写板 / 零落表 / 零改已签收件 (★三证逐字★)
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
stat -c '%s %y' HW/PCB/demo_mainboard.kicad_pcb
md5sum SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md SW/tools/check_sw_unc45_fw_usage.py state/gate_check.py

# ④ 零挂链自证
grep -c check_sw_unc45_unjudgeable_closure state/gate_check.py        # ⇒ 0

# ⑤ 自有分片四项自检
python3 tmp/iss427/frag_selfcheck.py tmp/iss427/sw.yaml.before       # ⇒ rc=0

# ⑥ 本交卷页的 Q1 契约 + 占位符 0
grep -nE '^#{1,4} ' HANDOFF/2026-11-30_sw-lead_ISS427_unc45不可判条closure.md
python3 state/check_report_placeholders.py HANDOFF/2026-11-30_sw-lead_ISS427_unc45不可判条closure.md
wc -c HANDOFF/2026-11-30_sw-lead_ISS427_unc45不可判条closure.md

# ⑦ 本单的取证脚本 (★只读·落项目盘★)
python3 tmp/iss427/parse_board3.py     # ⇒ logs/iss427/board_readout3.json (板面落位 + pad→网)
python3 tmp/iss427/net_pads.py         # ⇒ logs/iss427/board_net_pads.txt  (12 条网的全部焊盘)
python3 tmp/iss427/scan_probe.py       # ⇒ logs/iss427/scan_probe.txt     (L1 三跑读数)
sed -n '83,93p' logs/iss322/scripts/build_table45.py   # ⇒ ISS-322 那张硬编码 PENDING 清单
```

★**★本交卷页的标题自证 (★main 2026-11-30 00:3x 格式校准·Q1 契约★)★** ★

★`grep -nE '^#{1,4} '` 命中 7 个标题: ★**B0 一句话 / B1 结论摘要 / B2 验收标准自评 / B3 证据分级 / B4 接口取值 / B5 未决项与卡点 / B6 自证复现命令** ★ ⇒ ★**6 个关键词 (结论 / 自评 / 证据 / 接口取值 / 未决 / 复现) 全部命中 ⇒ `state/gate_check.py` 的 Q1 契约满足, 不会回退到旧交接单** ★

★**★未完成项 (★如实登记·★这些【不是】本单能自己关掉的★)★** ★

| ★#★ | ★未完成项★ | ★归属★ | ★为什么本单不做★ |
|---:|---|---|---|
| 1 | ★**§5 的追加块还没落进 ISS-424 页** ★ | ★**main** ★ | ★**ISS-424 是已签收件 ⇒ 本单只产出 ready-to-paste 草案, 不许改正文; 且落之前要先跑 ISS-424 那道闸看红不红 (Q-8) ★** |
| 2 | ★**ISS-322 的落桶没重跑** ★ | ★**main 派单** ★ | ★**那个脚本不是 SW 的分片, 也不是本单的交付物 ⇒ 本单只把「5 条不可判里有 3 条死因已过期」这个事实摆出来 (Q-2) ★** |
| 3 | ★**`ID_DETECT_0/1` 的编码网络还没改** ★ | ★**hw-lead** ★ | ★**网表/BOM 的活 ⇒ 本单只登记过压事实 + 给出降级方案 (Q-3) ★** |
| 4 | ★**`LIGHT_5V` 的 5V 源还没补** ★ | ★**hw-lead** ★ | ★**板面活 ⇒ 本单只把「相机 VCC5V 无源」摆出来 (Q-6) ★** |
| 5 | ★**`LED_G` 的逃逸策略还没做** ★ | ★**hw-lead** ★ | ★**布局活 ⇒ 本单只把归属从 MECH 改写成 hw-lead 并建议 main 改归属 (Q-5) ★** |
| 6 | ★**`Q_PG` 的 3 根线还没重画** ★ | ★**hw-lead** ★ | ★**板那一趟的活 (ISS-283 板侧清单 §③-2 已登记) ⇒ 本单零写板 ★** |
| 7 | ★**`q3_storage_and_audio` 还没拍** ★ | ★**老板** ★ | ★**产品/存储档决策 ⇒ 本单只给条件式结论 (Q3 拍「只 ADB push」⇒ 这 3 条无功能后果) ★** |
| 8 | ★**产品做不做 CAM 键还没拍** ★ | ★**老板 / 产品** ★ | ★**产品决策 ⇒ 本单只点名 (Q-7) ★** |
| 9 | ★**`mech.yaml` 的 `iss324_d_led_g_placement_decision` 还没关** ★ | ★**main** ★ | ★**只写别人分片是硬红线 ⇒ 本单只建议 main 关 (Q-4) ★** |
| 10 | ★**新闸没挂 `state/gate_check.py`** ★ | ★**main** ★ | ★**main 裁决 Q6 = 不挂 ⇒ 恒红的闸不传递信息 ⇒ 本闸写死零挂链, 人工触发 ★** |
| 11 | ★**本单【没有】改 `SW/tools/check_sw_unc45_fw_usage.py`** ★ | ★— ★ | ★**已签收闸, 只读调用过一次 (★用它读它今天红不红, 给 Q-8 用★) ⇒ 一字未改 (md5 `1d0088d362f04541f770e1b1af9813d4` 逐字未变) ★** |
| 12 | ★**追加块里那 4 行的桶值方向还没被 main 点头** ★ | ★**main** ★ | ★**本单只给建议值 + 理由, 方向要 main 先点头 (Q-8 附带一问); ★**本单【不代 ISS-424 改它·已签收件★** ★** |

★**★本交卷页自身字节数 (★收工时实测★)★**: ★**38,440** (★见上面 ⑥ 的 `wc -c` 输出行; ★**本页 md5 是自引用 ⇒ 落 sidecar `logs/iss427/handoff_md5.txt`, 不写进本页★)** ★

★**★—— 交卷完毕 —— ★**
