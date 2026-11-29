# 「板那一趟」S1 改名当天 · SW 侧【改名漂移检测面修复方案】真相页

> ★**单号**: ISS-422 · ★**owner**: sw-lead (软件总工) · ★**verify_by**: main
> ★**性质**: ★**内部活 · 纯查证 + 纯分析 + 新建真相页 + 新建机器闸** ★ ⇒ ★**零写板 · 零落表 · 零改既有闸判据 · 零重建冻结表 · 零改既有页正文 · 零改名 · 零挂链 · 零外发 · 不代拍 · 不自签** ★
> ★**本单回答的唯一问题**: ★**「S1 改名那天, SW 侧那道【改名漂移检测闸】怎么才能真的抓到全部 186 个改名? 它缺的那块检测面, 具体补什么?」** ★
> ★**生成**: 2026-11-29 (Asia/Shanghai) · ★**全部数字 = 本机实跑** ★**[实测]** ★
> ★**配套机器闸**: `SW/tools/check_sw_rename_detect_repair.py` (★零挂链·裸跑 rc=1 · `--selftest` rc=0·末行 `ALL TESTS PASS`·7/7★) ★

---

## §0 · 一句话结论

★**收窄 `NET_COLUMNS` 之后, 186 个改名能抓到几个 / 还差几个 / 差的那几个是什么形状** ★

> ★**一句话**: ★**把源闸的 `NET_COLUMNS` 从 `("net", "node1", "node2", "board")` 收窄到 `("net",)` 之后 —— 【P1 场景 (板改名 · 网表端点列未同步)】从「只抓到 58 条 / 静默放过 128 条」变成「抓到 181 条 / 只落空 5 条」(★新增抓到 123 条 · 丢失 0 条 · 误伤 0 条★); 【P2 场景 (板+网表都改名 = 真·S1 那天)】收窄前后都是「抓到 182 条 / 落空 4 条」(★收窄对 P2 完全无影响★); 而只要在【改名前】把冻结表重建一次 (重建表 206 条), 【两场景 × 两口径】的落空数【全部归零】⇒ 186/186 全抓到 ⇒ ★⇒ 那 4~5 条【不是「永久落空」】, 只是【在现状 74 条冻结表下】落空★; ★差的那几个长这样: 4 条被【排在 C2 之后的非 FAIL 分类规则】吞掉 (C11 信号命名空间 / C10 物理量命名空间 / C7 后缀含小写 / C13 `SW_` 前缀), 另 1 条 (`J_DEBUG`) 是【它的网名就叫 `J_DEBUG` ⇒ 位号与网名同名】⇒ 收窄抓不到它, 只有 C2 (冻结表) 能抓★** ★

| ★**项** ★ | ★**读数 (本机实跑)** ★ | ★**证据级** ★ |
|---|---|---|
| ★**源闸现状口径** ★ | ★`NET_COLUMNS = ['net', 'node1', 'node2', 'board']` · 网名索引 **654** 个 ★ | ★[实测]★ |
| ★**推荐收窄口径** ★ | ★`NET_COLUMNS = ['net']` · 网名索引 **164** 个 ★ | ★[实测]★ |
| ★**P1 落空 (现状口径)** ★ | ★**128** 条 / 186 ⇒ 抓到 58 条 ★ | ★[实测]★ |
| ★**P1 落空 (收窄后)** ★ | ★**5** 条 / 186 ⇒ 抓到 181 条 ★ | ★[实测]★ |
| ★**P2 落空 (现状口径)** ★ | ★**4** 条 / 186 ⇒ 抓到 182 条 ★ | ★[实测]★ |
| ★**P2 落空 (收窄后)** ★ | ★**4** 条 / 186 ⇒ 抓到 182 条 ★ | ★[实测]★ |
| ★**收窄新增抓到 (P1)** ★ | ★**123** 条 (★逐条清单见 §2★) ★ | ★[实测]★ |
| ★**收窄误伤** ★ | ★**0** 条 (★不在受控改名范围·却被收窄新抓到★) ★ | ★[实测]★ |
| ★**收窄丢失 (原本抓到·收窄后不抓)** ★ | ★**0** 条 ★ | ★[实测]★ |
| ★**改名前重建冻结表后的落空** ★ | ★P1 **0** 条 · P2 **0** 条 ⇒ **186/186 全抓到** ★ | ★[实测]★ |
| ★**源文件冻结表 vs 现跑重建** ★ | ★**74** 条 vs **206** 条 ⇒ 缺 **132** 条 · 陈旧 **0** 条 ★ | ★[实测]★ |
| ★**那 4~5 条落空的形状** ★ | ★`CHG_GND_STAR`(C11) · `J_DEBUG`(C3 位号与网名同名) · `L_CHG`(C10) · `R_SER_SPI_CSn`(C7) · `SW_KEY_CAM`(C13) ★ | ★[实测]★ |

## §1 · 病灶与口径 (★这一页所有数字的口径声明★)

### §1-1 · 病灶 = 一行代码 (★不是 132 条数据的堆砌★)

★**源闸** `SW/tools/check_sw_ref_reachability.py` L125: ★

```python
NET_COLUMNS = ("net", "node1", "node2", "board")
```

★**`read_net_names()` 把这四列的值全塞进【网名集合】** ⇒ 而 `node1` / `node2` 两列在网表里装的是【位号端点】不是网名 ★
⇒ ★**改名那天, 旧名残留在网表的 `node1`/`node2` 里 ⇒ 旧名进了网名集合 ⇒ C3 (网名) 排在 C2 (冻结表) 与 C14 (兜底) 前面 ⇒ 旧名被静默放过** ★
⇒ ★**这是「一行可判」的缺陷**: 收窄这一行 ⇒ P1 场景的静默放过从 **128** 条降到 **5** 条 ★

### §1-2 · 分类规则的优先级 (★为什么 C3 会盖住 C2/C14★)

★源闸 `classify()` 按顺序命中、第一条命中即停: ★

```
C1 live 解析 → C2 冻结注册表 → C3 网名 → C4 文档互引 → C5 文档锚点 → C6 环境变量键
→ C7 后缀含小写 → C8 前缀截断 → C9 模式字面量 → C10 物理量命名空间(L_) → C11 信号命名空间
→ C12 家族统称 → C13 软件侧命名空间(SW_) → C14 兜底(真隐患)
FAIL_CLASSES = ("DESIGNATOR_DRIFT", "DESIGNATOR_MISSING")   # ★现读·未改★
```

★**关键顺序**: ★**C2 在 C3 之前** ⇒ ⇒ ★**只要那个旧名在冻结表里, 它一定被 C2 抓到 (改名漂移)· 网名列根本轮不到它** ★
⇒ ★**反过来说**: 旧名一旦不在冻结表里 ⇒ C3 就成了它的避难所 ⇒ ★**「冻结表过期」与「网名口径过宽」是两道独立的门, 任何一道失守都会被另一道掩盖** ★

### §1-3 · 三档口径 + 两个场景 (★本单实测的全部配置★)

| ★**口径** ★ | ★**`NET_COLUMNS`** ★ | ★**网名索引条数** ★ | ★**说明** ★ |
|---|---|---|---|
| ★**收窄前 (今天源文件)** ★ | ★`"net", "node1", "node2", "board"` ★ | ★**654** ★ | ★`node1`/`node2` (位号端点列) + `board` (板名列) 都被当成网名列 ★ |
| ★**最小收窄 (只去掉两个位号端点列)** ★ | ★`"net", "board"` ★ | ★**170** ★ | ★实测读数与「更严格那一档」**逐条相同** ⇒ ★收窄到哪一档对结果没有影响★ |
| ★**推荐收窄 (只留真·网名列)** ★ | ★`"net"` ★ | ★**164** ★ | ★`net` 列才是网名列; ★`node1`/`node2` 是位号端点列; ★`board` 是板名列 ★ |

| ★**场景** ★ | ★**定义** ★ | ★**模拟的是什么** ★ |
|---|---|---|
| ★**P1** ★ | ★板改名 · 网表**端点列未同步** (旧名还留在 `node1`/`node2` 里) · 冻结表 = 现状 ★ | ★**改到一半的状态**: 板改了、网表的 `ref` 列改了, 但 `node1`/`node2` 没同步 ⇒ 旧名残留在网名集合里 ★ |
| ★**P2** ★ | ★板 + 网表都改名 (= ★真·S1 那天★) · 冻结表 = 现状 ★ | ★**网表全同步**: 端点列里已经没有旧名 ⇒ 网名集合干净 ⇒ ★**C3 在 P2 下根本不会吞旧名** ★ |

★**为什么 P2 才是真·S1 那天, 而 P1 是「改到一半」**: ISS-419 实测 P1/P2 两套 ⇒ ★**P2 才是 S1 完成后应有的状态**; ★**P1 是「网表端点列没跟着改」的现实中间态** ⇒ ★**P1 才是「改了名没人抓」最容易发生的那个现场** ★

### §1-4 · 今天盘面 (未改名) 的分类分布 (★收窄不改变今天·只改变改名后★)

| ★**口径** ★ | ★`DESIGNATOR_OK` ★ | ★`DESIGNATOR_MISSING` ★ | ★`NET_NAME` ★ | ★`DOC_INTERNAL` ★ |
|---|---|---|---|---|
| ★**wide** ★ | ★206 ★ | ★3 ★ | ★13 ★ | ★43 ★ |
| ★**narrow** ★ | ★206 ★ | ★3 ★ | ★13 ★ | ★43 ★ |
| ★**ultra** ★ | ★206 ★ | ★3 ★ | ★13 ★ | ★43 ★ |

★**三档逐条相同** ⇒ ★**收窄不会让今天的任何一条判定变样** ⇒ ★**它只在「改名之后」才开始起作用** ★
⇒ ★**这也说明: 收窄是【纯检测面加固】, 不是【判据收紧】** ⇒ ★**它不会把今天绿的文档变红** ★

## §2 · 「收窄前 vs 收窄后」逐条后果表 (★186 个待改名逐条★)

★**读法**: ★**同一套判据 (`classify()` / `FAIL_CLASSES` · 全用源闸自己的函数·一个字没改) 在两个口径下各跑一遍** ★
★**「收窄前」= 现状口径 `NET_COLUMNS="net", "node1", "node2", "board"`; ★**「收窄后」= 推荐口径 `NET_COLUMNS="net"` ★
★**★落桶里带 `(规则号)` 的, 就是那条 token 实际命中的分类规则★ ★

### §2-1 · 汇总 (★机器可判·数字全部来自 `logs/iss422/04_gate_json.json`★)

| ★**场景** ★ | ★**口径** ★ | ★**`DESIGNATOR_DRIFT`★ ★ | ★**`DESIGNATOR_MISSING`★ ★ | ★**`NET_NAME`★ ★ | ★**`DOC_INTERNAL`★ ★ | ★**落空 (不在 FAIL 桶)★ ★ |
|---|---|---|---|---|---|---|
| ★**P1** ★ | ★**收窄前** ★ | ★58 ★ | ★0 ★ | ★128 ★ | ★0 ★ | ★**128** ★ |
| ★**P1** ★ | ★**收窄后** ★ | ★58 ★ | ★123 ★ | ★2 ★ | ★3 ★ | ★**5** ★ |
| ★**P2** ★ | ★**收窄前** ★ | ★58 ★ | ★124 ★ | ★1 ★ | ★3 ★ | ★**4** ★ |
| ★**P2** ★ | ★**收窄后** ★ | ★58 ★ | ★124 ★ | ★1 ★ | ★3 ★ | ★**4** ★ |

★**收窄效果 (逐条对比)**: ★

| ★**场景** ★ | ★**新增抓到** ★ | ★**其中误伤 (不在受控改名范围)** ★ | ★**丢失 (原本抓到·收窄后不抓)** ★ | ★**真网名被当位号** ★ |
|---|---|---|---|---|
| ★**P1** ★ | ★**123** 条 ★ | ★**0** 条 ★ | ★**0** 条 ★ | ★**0** 条 ★ |
| ★**P2** ★ | ★**0** 条 ★ | ★**0** 条 ★ | ★**0** 条 ★ | ★**0** 条 ★ |

★**新增抓到的 123 条 (P1) 逐条** (★从「静默放过」变成「被 C14 兜底抓到」★): ★

```
C_AC_CSI_D0_CK_N, C_AC_CSI_D0_CK_P, C_AC_CSI_D0_D0_N, C_AC_CSI_D0_D0_P, C_AC_CSI_D0_D1_N, C_AC_CSI_D0_D1_P, C_AC_CSI_D0_D2_N, C_AC_CSI_D0_D2_P, C_AC_CSI_D0_D3_N, C_AC_CSI_D0_D3_P, C_BAT, C_BST, C_BULK_SENSOR_AVDD, C_BULK_SENSOR_CORE, C_BULK_SENSOR_VDD_IO, C_BULK_VDD_1V8_IO, C_BULK_VDD_3V3_IO, C_BULK_V_CORE, C_BULK_V_SOC_IO, C_HF_SENSOR_AVDD, C_HF_SENSOR_CORE, C_HF_SENSOR_VDD_IO, C_HF_VDD_1V8_IO, C_HF_VDD_3V3_IO, C_HF_V_CORE, C_HF_V_SOC_IO, C_KEY_CAM, C_KEY_PWR, C_KEY_VM, C_KEY_VP, C_PMID, C_SUPV, C_SYS, C_TEMP, C_VBUS_IC, C_VBUS_IN, C_XTAL_IN, C_XTAL_OUT, D_ESD_CAM, D_ESD_LIGHT, D_ESD_TC, D_TVS_VBUS, FB_VBUS, J_UART, R_CC1_D, R_CC2_D, R_CHG_LED, R_JTAG_TCK, R_JTAG_TDI, R_JTAG_TDO, R_JTAG_TMS, R_KEY_CAM, R_KEY_PWR, R_KEY_VM, R_KEY_VP, R_LED_B, R_LED_G, R_LED_R, R_NTC_BAT, R_OTG, R_PSEL, R_PU_I2CA_SDA, R_PU_I2CB_SDA, R_PU_INT, R_PU_SCL, R_PU_SDA, R_SEL_CK_N, R_SEL_CK_P, R_SEL_D0_N, R_SEL_D0_P, R_SEL_D1_N, R_SEL_D1_P, R_SEL_D2_N, R_SEL_D2_P, R_SEL_D3_N, R_SEL_D3_P, R_SER_CSI_MCLK, R_SER_FSIN, R_SER_SPI_MISO, R_SER_SPI_MOSI, R_SER_SPI_SCLK, R_SER_USB_D_N, R_STAR_PGND, R_TS_PULL, R_TS_TOP, TP_BAT, TP_BAT_CHG, TP_CHG_STAT, TP_CSI_CK_N, TP_CSI_CK_P, TP_CSI_D0_N, TP_CSI_D0_P, TP_DSI_CK_N, TP_DSI_CK_P, TP_DSI_D0_N, TP_DSI_D0_P, TP_DSI_D1_N, TP_DSI_D1_P, TP_DSI_D2_N, TP_DSI_D2_P, TP_DSI_D3_N, TP_DSI_D3_P, TP_FSIN, TP_I2CA_SCL, TP_I2CA_SDA, TP_I2CB_SCL, TP_I2CB_SDA, TP_ID, TP_JTAG, TP_KEY_VM, TP_KEY_VP, TP_LED_B, TP_LED_G, TP_LED_R, TP_MCLK, TP_PG, TP_SYS, TP_TS, TP_UART, TP_USB_D_P, TP_VBUS, TP_VCORE, TP_VIO
```

★**收窄后仍然落空的那 5 条 (P1)** (★逐条 + 归属规则★): ★

```
CHG_GND_STAR, J_DEBUG, L_CHG, R_SER_SPI_CSn, SW_KEY_CAM
```

★**收窄后仍然落空的那 4 条 (P2 = 真·S1 那天)**: ★

```
CHG_GND_STAR, L_CHG, R_SER_SPI_CSn, SW_KEY_CAM
```

### §2-2 · 逐条表 (★186 行·程序化生成·零手抄★)

| # | ★**改名旧名** ★ | ★**新名** ★ | ★**收窄前 P1** ★ | ★**收窄前 P2** ★ | ★**收窄后 P1** ★ | ★**收窄后 P2** ★ | ★**收窄有没有误伤** ★ |
|---|---|---|---|---|---|---|---|
| 1 | `CHG_GND_STAR` ★ | `CHG_GND_STAR` + `_1` | `NET_NAME` (C3) | `NET_NAME` (C11) | `NET_NAME` (C11) | `NET_NAME` (C11) | 无 |
| 2 | `CONN_CAM` | `CONN_CAM` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 3 | `CONN_LIGHT` | `CONN_LIGHT` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 4 | `C_AC_CSI_D0_CK_N` | `C_AC_CSI_D0_CK_N` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 5 | `C_AC_CSI_D0_CK_P` | `C_AC_CSI_D0_CK_P` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 6 | `C_AC_CSI_D0_D0_N` | `C_AC_CSI_D0_D0_N` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 7 | `C_AC_CSI_D0_D0_P` | `C_AC_CSI_D0_D0_P` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 8 | `C_AC_CSI_D0_D1_N` | `C_AC_CSI_D0_D1_N` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 9 | `C_AC_CSI_D0_D1_P` | `C_AC_CSI_D0_D1_P` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 10 | `C_AC_CSI_D0_D2_N` | `C_AC_CSI_D0_D2_N` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 11 | `C_AC_CSI_D0_D2_P` | `C_AC_CSI_D0_D2_P` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 12 | `C_AC_CSI_D0_D3_N` | `C_AC_CSI_D0_D3_N` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 13 | `C_AC_CSI_D0_D3_P` | `C_AC_CSI_D0_D3_P` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 14 | `C_BAT` | `C_BAT` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 15 | `C_BST` | `C_BST` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 16 | `C_BULK_SENSOR_AVDD` | `C_BULK_SENSOR_AVDD` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 17 | `C_BULK_SENSOR_CORE` | `C_BULK_SENSOR_CORE` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 18 | `C_BULK_SENSOR_VDD_IO` | `C_BULK_SENSOR_VDD_IO` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 19 | `C_BULK_VDD_1V8_IO` | `C_BULK_VDD_1V8_IO` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 20 | `C_BULK_VDD_3V3_IO` | `C_BULK_VDD_3V3_IO` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 21 | `C_BULK_V_CORE` | `C_BULK_V_CORE` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 22 | `C_BULK_V_SOC_IO` | `C_BULK_V_SOC_IO` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 23 | `C_DET_BAT` | `C_DET_BAT` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 24 | `C_DET_VBUS_D` | `C_DET_VBUS_D` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 25 | `C_HF_SENSOR_AVDD` | `C_HF_SENSOR_AVDD` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 26 | `C_HF_SENSOR_CORE` | `C_HF_SENSOR_CORE` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 27 | `C_HF_SENSOR_VDD_IO` | `C_HF_SENSOR_VDD_IO` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 28 | `C_HF_VDD_1V8_IO` | `C_HF_VDD_1V8_IO` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 29 | `C_HF_VDD_3V3_IO` | `C_HF_VDD_3V3_IO` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 30 | `C_HF_V_CORE` | `C_HF_V_CORE` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 31 | `C_HF_V_SOC_IO` | `C_HF_V_SOC_IO` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 32 | `C_KEY_CAM` | `C_KEY_CAM` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 33 | `C_KEY_PWR` | `C_KEY_PWR` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 34 | `C_KEY_VM` | `C_KEY_VM` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 35 | `C_KEY_VP` | `C_KEY_VP` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 36 | `C_PMID` | `C_PMID` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 37 | `C_REGN` | `C_REGN` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 38 | `C_RST` | `C_RST` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 39 | `C_SUPV` | `C_SUPV` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 40 | `C_SW_IN` | `C_SW_IN` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 41 | `C_SW_OUT` | `C_SW_OUT` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 42 | `C_SYS` | `C_SYS` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 43 | `C_TEMP` | `C_TEMP` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 44 | `C_VBUS_DEMO` | `C_VBUS_DEMO` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 45 | `C_VBUS_GND` | `C_VBUS_GND` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 46 | `C_VBUS_IC` | `C_VBUS_IC` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 47 | `C_VBUS_IN` | `C_VBUS_IN` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 48 | `C_VBUS_OUT` | `C_VBUS_OUT` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 49 | `C_XTAL_IN` | `C_XTAL_IN` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 50 | `C_XTAL_OUT` | `C_XTAL_OUT` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 51 | `D_CHG_LED` | `D_CHG_LED` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 52 | `D_ESD_CAM` | `D_ESD_CAM` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 53 | `D_ESD_DEMO` | `D_ESD_DEMO` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 54 | `D_ESD_LIGHT` | `D_ESD_LIGHT` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 55 | `D_ESD_TC` | `D_ESD_TC` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 56 | `D_ESD_USB_D` | `D_ESD_USB_D` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 57 | `D_LED_B` | `D_LED_B` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 58 | `D_LED_G` | `D_LED_G` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 59 | `D_LED_R` | `D_LED_R` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 60 | `D_TVS_VBUS` | `D_TVS_VBUS` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 61 | `FB_DEMO` | `FB_DEMO` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 62 | `FB_VBUS` | `FB_VBUS` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 63 | `J_CHG` | `J_CHG` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 64 | `J_DEBUG` ★ | `J_DEBUG` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | 无 |
| 65 | `J_TYPE_C` | `J_TYPE_C` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 66 | `J_UART` | `J_UART` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 67 | `J_USB_C` | `J_USB_C` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 68 | `L_CHG` ★ | `L_CHG` + `_1` | `NET_NAME` (C3) | `DOC_INTERNAL` (C10) | `DOC_INTERNAL` (C10) | `DOC_INTERNAL` (C10) | 无 |
| 69 | `Q_AND` | `Q_AND` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 70 | `Q_CHG_LED` | `Q_CHG_LED` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 71 | `Q_ENVC` | `Q_ENVC` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 72 | `Q_PG` | `Q_PG` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 73 | `R_CC1_D` | `R_CC1_D` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 74 | `R_CC2_D` | `R_CC2_D` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 75 | `R_CE` | `R_CE` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 76 | `R_CHG_LED` | `R_CHG_LED` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 77 | `R_EN_VCORE` | `R_EN_VCORE` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 78 | `R_ILIM` | `R_ILIM` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 79 | `R_JTAG_TCK` | `R_JTAG_TCK` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 80 | `R_JTAG_TDI` | `R_JTAG_TDI` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 81 | `R_JTAG_TDO` | `R_JTAG_TDO` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 82 | `R_JTAG_TMS` | `R_JTAG_TMS` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 83 | `R_KEY_CAM` | `R_KEY_CAM` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 84 | `R_KEY_PWR` | `R_KEY_PWR` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 85 | `R_KEY_VM` | `R_KEY_VM` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 86 | `R_KEY_VP` | `R_KEY_VP` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 87 | `R_LED_B` | `R_LED_B` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 88 | `R_LED_G` | `R_LED_G` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 89 | `R_LED_R` | `R_LED_R` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 90 | `R_NTC_BAT` | `R_NTC_BAT` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 91 | `R_OTG` | `R_OTG` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 92 | `R_PD_ON` | `R_PD_ON` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 93 | `R_PG_PULL` | `R_PG_PULL` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 94 | `R_PSEL` | `R_PSEL` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 95 | `R_PU_BOOT_N` | `R_PU_BOOT_N` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 96 | `R_PU_CHG_STAT` | `R_PU_CHG_STAT` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 97 | `R_PU_I2CA_SCL` | `R_PU_I2CA_SCL` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 98 | `R_PU_I2CA_SDA` | `R_PU_I2CA_SDA` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 99 | `R_PU_I2CB_SCL` | `R_PU_I2CB_SCL` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 100 | `R_PU_I2CB_SDA` | `R_PU_I2CB_SDA` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 101 | `R_PU_INT` | `R_PU_INT` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 102 | `R_PU_PG` | `R_PU_PG` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 103 | `R_PU_RESET_N` | `R_PU_RESET_N` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 104 | `R_PU_SCL` | `R_PU_SCL` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 105 | `R_PU_SDA` | `R_PU_SDA` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 106 | `R_SEL_CK_N` | `R_SEL_CK_N` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 107 | `R_SEL_CK_P` | `R_SEL_CK_P` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 108 | `R_SEL_D0_N` | `R_SEL_D0_N` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 109 | `R_SEL_D0_P` | `R_SEL_D0_P` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 110 | `R_SEL_D1_N` | `R_SEL_D1_N` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 111 | `R_SEL_D1_P` | `R_SEL_D1_P` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 112 | `R_SEL_D2_N` | `R_SEL_D2_N` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 113 | `R_SEL_D2_P` | `R_SEL_D2_P` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 114 | `R_SEL_D3_N` | `R_SEL_D3_N` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 115 | `R_SEL_D3_P` | `R_SEL_D3_P` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 116 | `R_SER_CSI_MCLK` | `R_SER_CSI_MCLK` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 117 | `R_SER_FSIN` | `R_SER_FSIN` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 118 | `R_SER_RESET_N` | `R_SER_RESET_N` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 119 | `R_SER_SPI_CSn` ★ | `R_SER_SPI_CSn` + `_1` | `NET_NAME` (C3) | `DOC_INTERNAL` (C7) | `DOC_INTERNAL` (C7) | `DOC_INTERNAL` (C7) | 无 |
| 120 | `R_SER_SPI_MISO` | `R_SER_SPI_MISO` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 121 | `R_SER_SPI_MOSI` | `R_SER_SPI_MOSI` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 122 | `R_SER_SPI_SCLK` | `R_SER_SPI_SCLK` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 123 | `R_SER_USB_D_N` | `R_SER_USB_D_N` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 124 | `R_SER_USB_D_P` | `R_SER_USB_D_P` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 125 | `R_STAR_PGND` | `R_STAR_PGND` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 126 | `R_TS_PULL` | `R_TS_PULL` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 127 | `R_TS_TOP` | `R_TS_TOP` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 128 | `SW_BOOT` | `SW_BOOT` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 129 | `SW_KEY_CAM` ★ | `SW_KEY_CAM` + `_1` | `NET_NAME` (C3) | `DOC_INTERNAL` (C13) | `DOC_INTERNAL` (C13) | `DOC_INTERNAL` (C13) | 无 |
| 130 | `SW_KEY_PWR` | `SW_KEY_PWR` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 131 | `SW_KEY_VM` | `SW_KEY_VM` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 132 | `SW_KEY_VP` | `SW_KEY_VP` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 133 | `SW_RST` | `SW_RST` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 134 | `TP_BAT` | `TP_BAT` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 135 | `TP_BAT_CHG` | `TP_BAT_CHG` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 136 | `TP_BOOT` | `TP_BOOT` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 137 | `TP_CHG_STAT` | `TP_CHG_STAT` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 138 | `TP_CSI_CK_N` | `TP_CSI_CK_N` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 139 | `TP_CSI_CK_P` | `TP_CSI_CK_P` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 140 | `TP_CSI_D0_N` | `TP_CSI_D0_N` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 141 | `TP_CSI_D0_P` | `TP_CSI_D0_P` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 142 | `TP_DSI_CK_N` | `TP_DSI_CK_N` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 143 | `TP_DSI_CK_P` | `TP_DSI_CK_P` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 144 | `TP_DSI_D0_N` | `TP_DSI_D0_N` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 145 | `TP_DSI_D0_P` | `TP_DSI_D0_P` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 146 | `TP_DSI_D1_N` | `TP_DSI_D1_N` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 147 | `TP_DSI_D1_P` | `TP_DSI_D1_P` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 148 | `TP_DSI_D2_N` | `TP_DSI_D2_N` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 149 | `TP_DSI_D2_P` | `TP_DSI_D2_P` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 150 | `TP_DSI_D3_N` | `TP_DSI_D3_N` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 151 | `TP_DSI_D3_P` | `TP_DSI_D3_P` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 152 | `TP_FSIN` | `TP_FSIN` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 153 | `TP_I2CA_SCL` | `TP_I2CA_SCL` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 154 | `TP_I2CA_SDA` | `TP_I2CA_SDA` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 155 | `TP_I2CB_SCL` | `TP_I2CB_SCL` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 156 | `TP_I2CB_SDA` | `TP_I2CB_SDA` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 157 | `TP_ID` | `TP_ID` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 158 | `TP_JTAG` | `TP_JTAG` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 159 | `TP_KEY_PWR` | `TP_KEY_PWR` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 160 | `TP_KEY_VM` | `TP_KEY_VM` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 161 | `TP_KEY_VP` | `TP_KEY_VP` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 162 | `TP_LED_B` | `TP_LED_B` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 163 | `TP_LED_G` | `TP_LED_G` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 164 | `TP_LED_R` | `TP_LED_R` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 165 | `TP_MCLK` | `TP_MCLK` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 166 | `TP_PG` | `TP_PG` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 167 | `TP_PG_VCORE` | `TP_PG_VCORE` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 168 | `TP_PG_VIO` | `TP_PG_VIO` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 169 | `TP_RESET` | `TP_RESET` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 170 | `TP_SYS` | `TP_SYS` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 171 | `TP_TS` | `TP_TS` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 172 | `TP_UART` | `TP_UART` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 173 | `TP_USB_D_N` | `TP_USB_D_N` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 174 | `TP_USB_D_P` | `TP_USB_D_P` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 175 | `TP_VBUS` | `TP_VBUS` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 176 | `TP_VCORE` | `TP_VCORE` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 177 | `TP_VIO` | `TP_VIO` + `_1` | `NET_NAME` (C3) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | `DESIGNATOR_MISSING` (C14) | 无 |
| 178 | `U_BATPROT` | `U_BATPROT` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 179 | `U_CHG` | `U_CHG` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 180 | `U_DCDC_VCORE` | `U_DCDC_VCORE` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 181 | `U_DCDC_VIO` | `U_DCDC_VIO` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 182 | `U_EN_SW` | `U_EN_SW` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 183 | `U_LDO_S18B` | `U_LDO_S18B` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 184 | `U_PWR_SW` | `U_PWR_SW` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 185 | `U_SUPV` | `U_SUPV` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |
| 186 | `U_TEMP` | `U_TEMP` + `_1` | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | `DESIGNATOR_DRIFT` (C2) | 无 |

★**★逐条表怎么读 (★三个要点★)**: ★

★**① 「收窄前 P1」全是 `NET_NAME` (C3) 的那些 ⇒ 就是被网名口径静默放过的 ⇒ 收窄后它们全变成 `DESIGNATOR_MISSING` (C14) ⇒ 被抓到** ★
★**② 「收窄前 P1」是 `DESIGNATOR_DRIFT` (C2) 的那些 ⇒ 本来就在冻结表里 ⇒ 收窄前后都是 C2 ⇒ 收窄对它们没有影响 (★这也是为什么「重建冻结表」和「收窄网名口径」是两道独立的门★) ★
★**③ 收窄后 P1/P2 仍然落空的那 5 条 ⇒ 它们被 C7/C10/C11/C13 这类【排在 C2 之后的非 FAIL 规则】吞掉 ⇒ 收窄救不了它们 ⇒ 只有 C2 (冻结表) 能救 ⇒ 详见 §3★ ★

## §3 · 那 4~5 条落空的逐条判据 + 建议豁免口径 (★只给建议·不许动台账★)

★**先纠一个口径**: ISS-419 交回的 Q4 把这 4 条写成「★连重建都救不回来★」; ★**本单实跑复现不了这句话** ★
⇒ ★**同一份 ISS-419 交卷页自己的 §B8③ 表里就写着「P2 + 重建后的表 ⇒ 全部 DRIFT · 落空 **0** 条」★**
⇒ ★**本单实跑复现**: 用【现状 74 条冻结表】⇒ P2 落空 **4** 条; 用【改名前重建的 206 条冻结表】⇒ P2 落空 **0** 条** ★
⇒ ★**⇒ 这几条不是「永久落空」, 是「在现状冻结表下落空」: 它们在改名【之前】是 live 位号 ⇒ `--freeze-registry` 会把它们收进重建表 ⇒ 改名后 C2 先命中 ⇒ 抓到** ★
⇒ ★**★所以本单的建议是: 【不进豁免台账】, 而是在【改名前】把冻结表重建一次 (★见 §4★)⇒ 这是建议, 拍不拍是 main 的地界★** ★

★**逐条判据 (★每条给出: 命中哪条规则 / 属于哪一类 / 为什么它落空 / 现状表 vs 重建表 / 建议豁免口径★)**: ★

| ★**旧名** ★ | ★**新名** ★ | ★**命中规则** ★ | ★**类别** ★ | ★**为什么它落空 (逐条理由)** ★ | ★**现状 74 条表** ★ | ★**重建 206 条表** ★ | ★**建议豁免口径 (★建议·未动台账★)** ★ |
|---|---|---|---|---|---|---|---|
| ★`CHG_GND_STAR`★ | ★`CHG_GND_STAR` + `_1`★ | ★**NET_NAME (C11)** ★ | ★**NET_NAME 位 (C11 信号命名空间)** ★ | `CHG_` 前缀 ∈ 源闸的 `SIGNAL_PREFIXES` ⇒ 无论它在不在网名集合里, C11 都会把它判成【电源轨名/逻辑信号名】⇒ 不是位号 | ★**落空** ★ | ★**抓到 (C2)** ★ | ★**不豁免** ⇒ 它在改名前是 live 位号 ⇒ 重建表会收它 ⇒ 改名后 C2 直接抓到 (★实测重建表下落空 0★) |
| ★`J_DEBUG`★ | ★`J_DEBUG` + `_1`★ | ★**NET_NAME (C3)** ★ | ★**C3 网名 (★位号与网名同名★)** ★ | ★**`HW/netlist_v1.csv` 里它那一行的 `net` 列就写着 `J_DEBUG`** (`node1`/`node2`/`ref` 也都是 `J_DEBUG`) ⇒ ★**它的网名和它的位号同名** ⇒ 只要 `net` 列还在网名集合里, C3 就先命中 ⇒ 收窄抓不到它 | ★**落空** ★ | ★**抓到 (C2)** ★ | ★**不豁免** ⇒ 同上: 改名前重建表 ⇒ C2 抓到 (★实测重建表下落空 0★) |
| ★`L_CHG`★ | ★`L_CHG` + `_1`★ | ★**DOC_INTERNAL (C10)** ★ | ★**DOC_INTERNAL 位 (C10 物理量命名空间)** ★ | ★**`L_` 前缀 ∈ 源闸的 `PHYSICS_PREFIXES`** ⇒ 源闸的前提假设是「本项目板上没有 `L_` 开头的位号 (铁氧体一律 `FB_`)」⇒ ★**而盘面已经推翻这个前提**: `L_CHG` 是【充电板】上的一个真位号 (`HW/netlist_v1.csv` 里 `ref=L_CHG`, 接 `PMID`/`SW` 两根网) ⇒ ★**C10 现在会误吞一个真位号** | ★**落空** ★ | ★**抓到 (C2)** ★ | ★**不豁免** ⇒ 改名前重建表 ⇒ C2 抓到 (★实测重建表下落空 0★) ⇒ ★**顺带: C10 的前提要不要改 (★「主 PCB 无 `L_` 位号」≠「全项目无 `L_` 位号」★) ⇒ 改它 = 改已签收闸判据 ⇒ main 地界★** |
| ★`R_SER_SPI_CSn`★ | ★`R_SER_SPI_CSn` + `_1`★ | ★**DOC_INTERNAL (C7)** ★ | ★**DOC_INTERNAL 位 (C7 后缀含小写)** ★ | ★**后缀段里含小写字母 (`CSn` 的 `n`)** ⇒ 源闸 C7 判它「物理量符号」⇒ 不是位号 ⇒ ★**芯片选择信号 active-low 的 `n` 是位号命名的一部分** | ★**落空** ★ | ★**抓到 (C2)** ★ | ★**不豁免** ⇒ 改名前重建表 ⇒ C2 抓到 (★实测重建表下落空 0★) ⇒ ★**真要豁免的话, 豁免口径应当是「C7 的小写判定要排除【位号里已知的 active-low 后缀 `n`】」⇒ 那是改已签收闸判据 ⇒ main 地界★** |
| ★`SW_KEY_CAM`★ | ★`SW_KEY_CAM` + `_1`★ | ★**DOC_INTERNAL (C13)** ★ | ★**DOC_INTERNAL 位 (C13 软件侧命名空间)** ★ | ★**`SW_` 前缀 ⇒ 源闸 C13 判它「文档/锚点/环境变量键/条目编号」** ⇒ ★**而盘面上 `SW_` 位号是真的存在** (源闸自己在注释里就写了 `SW_BOOT` / `SW_KEY_PWR` / `SW_KEY_VM` / `SW_KEY_VP` / `SW_RST` ⇒ ★**那 5 个靠 C1/C2 优先命中才没被误伤**★) | ★**落空** ★ | ★**抓到 (C2)** ★ | ★**不豁免** ⇒ 改名前重建表 ⇒ C2 抓到 (★实测重建表下落空 0★) |

★**★它们共同的形状 (★这一段是本单最要紧的发现之一★)**: ★

★**这 5 条全部是被【排在 C2 之后的非 FAIL 规则】吞掉的 ⇒ 不是「网名口径过宽」造成的 ⇒ 所以「收窄 `NET_COLUMNS`」解决不了它们** ★
⇒ ★**⇒ 「检测面」要补两块, 缺一不可**: ★
★**① 【第二道防线 · 网名口径收窄】** ⇒ ★解决「旧名残留在网表端点列 ⇒ C3 吞掉」这一类: ★现状口径 P1 静默放过 128 条, 其中 **123 条由收窄解决**, 剩 5 条收窄解决不了 (★见 §3★)★ ★
★**② 【第一道防线 · 冻结表在改名前重建】** ⇒ ★解决「旧名不在冻结表 ⇒ C2 不命中 ⇒ 只能指望 C4~C13/C14」这一类 (★现状表 4 条落空 ⇒ 重建表 0 条落空★) ★
⇒ ★**★两道防线都补上 ⇒ 186/186 全抓到 (★实测: P1/P2 落空全部 0 条★) ⇒ 这就是本单对「它缺的那块检测面」的回答★** ★

★**★建议豁免台账的处理 (★只给建议·不许动台账★)**: ★

★**建议: 【这 5 条一条都不进豁免台账】** ⇒ 理由: ★**实测证明它们在【改名前重建冻结表】之后全部被 C2 抓到 (落空 0 条) ⇒ 进台账等于把一个【可解】的问题变成【永久豁免】** ★
⇒ ★**若 main 决定仍要进台账, 建议的豁免口径 (★逐条·本单只出建议★)**: ★

| ★**旧名** ★ | ★**建议豁免口径 (★只写建议·未动台账★)** ★ |
|---|---|
| ★`CHG_GND_STAR` ★ | ★**不豁免**; 若一定要豁免, 口径应为「C11 的 `CHG_` 信号命名空间只对【不是位号】的 token 生效 ⇒ 需要 C2 优先命中」⇒ 改的是 C11 的**前提**, 不是豁免 ★ |
| ★`J_DEBUG` ★ | ★**不豁免**; 若一定要豁免, 口径应为「★网名与位号同名时, 位号优先⇒ 需要在 C3 之前加一条 C1.5『live 位号』判定 ★」⇒ 改的是**规则顺序**, 不是豁免 ★ |
| ★`L_CHG` ★ | ★**不豁免**; 若一定要豁免, 口径应为「C10 的 `L_` 物理量判定, 对【网表里存在同名字号】的 token 不生效 (★充电板件也算★)」⇒ 改的是**C10 的前提**, 不是豁免 ★ |
| ★`R_SER_SPI_CSn` ★ | ★**不豁免**; 若一定要豁免, 口径应为「C7 的小写判定排除【active-low 后缀 `n`】(★只排 `n`·不排其他小写★)」⇒ 改的是**C7 的白名单**, 不是豁免 ★ |
| ★`SW_KEY_CAM` ★ | ★**不豁免**; 若一定要豁免, 口径应为「C13 的 `SW_` 判定, 对【盘上真的存在的 `SW_` 位号】不生效 (★源码注释里已经列了 5 个★)」⇒ 改的是**C13 的前提**, 不是豁免 ★ |

## §4 · 冻结表重建的时点规格 (★改名前 + 一次建到位 + 「快照输入合格」的机器可判条件★)

★**main 已裁 (2026-11-29 21:3x)**: ★**重建时机 = 那一趟 S1 之前, 且【一次建到位】** ★
⇒ ★**本单不重建冻结表** (★那要改已签收件 `check_sw_ref_reachability.py` 的 `DESIGNATOR_REGISTRY`★)
⇒ ★**本单只出: 重建的时点规格 + 重建命令的机器可判校验口径** ★
⇒ ★**★硬边界: 不许跑 `--freeze-registry` 去【写回】源文件; 只许【现读】它的 stdout★** ★

### §4-1 · 时点 (★为什么是「改名前」★)

| ★**时点** ★ | ★**冻结表里有没有旧名** ★ | ★**对「抓改名漂移」有没有用** ★ | ★**依据** ★ |
|---|---|---|---|
| ★**改名前 (S1 之前)** ★ | ★**有** (旧名还在盘上 · 还是 live 位号) ★ | ★**有用** ⇒ 改名后 C2 能逐个命中 ★ | ★本单实测: 重建表 206 条 ⇒ P1/P2 落空 **0** 条 ⇒ 186/186 全抓到 ★ |
| ★**改名后 (S1 之后)** ★ | ★**没有** (旧名已不在文档里 · `--freeze-registry` 按构造收不到) ★ | ★**没用** ⇒ 对「抓改名漂移」帮不上忙 ★ | ★ISS-419 实跑 P1/P2 两场景已证明 (★改名后重建 ⇒ 旧名不在表里★) ★ |
| ★**现在 (今天)** ★ | ★有 ★ | ★**建完立刻又旧** ⇒ 离 S1 还有多轮文档变动 ★ | ★★实测: 源表 74 条 → 现跑 126 条 → 真相页落盘后 206 条 ⇒ ★**每长一份新页就再破一次**★ ★ |

★**★为什么必须「一次建到位」**: 冻结表 = 改名那一刻的【快照输入】★ ⇒ ★**拖到改名前一刻才建 = 跟 S1 同批跑, 没有留痕窗口** ★
⇒ ★**⇒ 建议的时点形态 (★建议·main 拍★)**: ★**S1 那一批开工之前, 【文档侧最后一次变动冻结之后】建一次, 建完立刻跑校验, 校验通过才允许 S1 开工** ★

### §4-2 · 「快照输入合格」的机器可判条件 (★五条·全部必须满足★)

| # | ★**条件** ★ | ★**机器怎么判** ★ | ★**命令 / 判据** ★ | ★**今天读数** ★ |
|---|---|---|---|---|
| ★**①** ★ | ★**源表 == 现跑重建表 (集合相等)** ★ | ★`DESIGNATOR_REGISTRY` 与 `--freeze-registry` 的输出**逐条比对** (★条数相等只是必要条件★) ★ | ★★本单新闸 `T3`★ | ★**74 vs 206 ⇒ 不合格** ★ |
| ★**②** ★ | ★**重建完成后盘面没有新页进来** ★ | ★**重建完立刻重跑一次 `--freeze-registry`, 条数必须与重建时逐条相同** ★ | ★`python3 SW/tools/check_sw_ref_reachability.py --freeze-registry` (★跑两次·条数必须一致★) ★ | ★**今天差 132 条 ⇒ 每长一页就再破一次** ★ |
| ★**③** ★ | ★**重建表 ⊇ 待改名清单里全部旧名** ★ | ★**逐条查**: 改名清单里每一条 `old_pins` 是否在重建表里 ★ | ★★本单新闸 `T1`/`T2` 的 `rebuilt` 那一套★ | ★**重建表 206 条 ⇒ 186 条全在 (★实测 P1/P2 落空 0 条★)** ★ |
| ★**④** ★ | ★**重建表里没有陈旧项** ★ | ★**逐条查**: 重建表里每一条现在是否还解析得到 (C1) ★ | ★★本单新闸 `T3` 的 `extra` 项★ | ★**陈旧 0 条 ⇒ 这一条今天合格** ★ |
| ★**⑤** ★ | ★**重建发生在【改名之前】** ★ | ★**逐条查**: 重建表里能不能查到待改名清单的全部旧名 (★改名后旧名已不在文档里 ⇒ `--freeze-registry` 按构造收不到⇒ 条件③自动失败★) ★ | ★★条件③即是这一条的可判形式★ | ★**今天不适用 (还没到 S1)** ★ |

### §4-3 · 重建 + 校验的命令 (★供 main 执行·本单【没有】执行★)

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses

# ★第 1 步 · 现跑重建 (★只打 stdout·绝不写回源文件★)
python3 SW/tools/check_sw_ref_reachability.py --freeze-registry > tmp/iss422/freeze_out.txt

# ★第 2 步 · 把 stdout 里的 DESIGNATOR_REGISTRY 块逐条对齐到源文件的同名块 (★人工过一遍·★别手抄★)
python3 - <<'EOF'
import re
txt = open('tmp/iss422/freeze_out.txt', encoding='utf-8').read()
m = re.search(r'DESIGNATOR_REGISTRY\s*=\s*\((.*?)\n\)', txt, re.S)
toks = re.findall(r'^\s+"([^"]+)",\s*$', m.group(1), re.M)
print('重建表条数 =', len(toks))
EOF

# ★第 3 步 · 改完源文件后立刻跑校验 (★必须 rc=0 ⇒ 条件①②③④ 全绿★)
python3 SW/tools/check_sw_rename_detect_repair.py     # T3 绿 ⇒ 源表 == 现跑重建表
```

★**★边界声明★**: ★**上面的命令本单【一条都没有执行】** ⇒ ★**`SW/tools/check_sw_ref_reachability.py` 的 md5 至今仍是 `1c4e74aafd772e84c7908f7e199d7208` (★与开工前逐字相同★)★** ★

## §5 · 「源表新鲜度」判据 + 【逐字该补的那一句】 (★供 main 追加式订正 SOP 时抄★)

### §5-1 · 机器可判判据 (★它必须能看见今天这个差★)

★**判据 (逐字)**: ★

> ★**「源文件里的 `DESIGNATOR_REGISTRY` 冻结表必须与现跑 `python3 SW/tools/check_sw_ref_reachability.py --freeze-registry` 的输出【集合相等】; 条数相等只是必要条件 —— 少一条真位号、 多一条陈旧项, 都要判红。」** ★

★**今天它看得见的差 (★本单实跑★)**: ★

| ★**项** ★ | ★**读数** ★ |
|---|---|
| ★**源文件冻结表条数** ★ | ★**74** ★ |
| ★**现跑重建表条数** ★ | ★**206** ★ |
| ★**缺 (盘面 live·表里没有)** ★ | ★**132** 条 ★ |
| ★**陈旧 (表里有·盘面已没有)** ★ | ★**0** 条 ★ |

★**★为什么这条判据必须补 (★ISS-419 的 Q5 那条恒等式的口径澄清★)**: ★
⇒ ★**SOP 现在那条恒等式管的是【重建输出】(「重建输出条数 == dump 的 OK 条数」) ⇒ 它今天仍然成立 (按构造必然成立)** ★
⇒ ★**坏掉的是另一件事: 【源文件里那张表从来没有被任何判据覆盖过】⇒ 今天它比盘面少 132 条 ⇒ ★⇒ 所以要补的是「源文件里那张表也必须新鲜」这一句** ★

### §5-2 · 【逐字该补的那一句】 (★供 main 追加式订正 `SW/ONETRIP_SW_POSTRENAME_GATE_SOP.md` 时抄★)

★**★本单不改 SOP 正文 (★改既有页 = 要重签 + 留痕 ⇒ main 的地界★) ⇒ 下面是【逐字建议稿】, main 拍板后由 main 自己追加★ ★

```text
★**追加式订正 · 在 SOP 的「冻结表重建 / 判据」小节末尾追加以下一条 (★建议稿·未落盘★)**: ★

§ 源表新鲜度 (★冻结表本体必须新鲜·不是只管重建输出★)
  判据: 源文件 `SW/tools/check_sw_ref_reachability.py` 里的 `DESIGNATOR_REGISTRY` 冻结表, 必须与
        【现跑 `python3 SW/tools/check_sw_ref_reachability.py --freeze-registry` 的输出】集合相等。
        ★条数相等只是必要条件: 少一条真位号要红, 多一条陈旧项也要红。★
  时点: 冻结表必须在【本趟 S1 改名之前】重建, 且【一次建到位】—— 重建完成之后到 S1 开工之间,
        不允许再有新的 `SW/*.md` 落盘; 若有, 必须重建并重跑本条判据。
  理由: 冻结表是【改名那一刻的快照输入】; 改名之后再重建, 旧名已不在文档里, `--freeze-registry`
        按构造收不到旧名, 重建出来的表对【抓改名漂移】帮不上忙。
  机器判据: `python3 SW/tools/check_sw_rename_detect_repair.py` 的 T3 (零挂链·只报读数)。
```

## §6 · 仓内受控真源的路径 / 格式 / 接口规格 (★本单只出规格·不建文件★)

★**main 已裁 (Q7)**: ★**仓内新建一份【受控真源】, 但本单只出规格, 不建文件** ★
⇒ ★**现状真源是 `logs/iss321/rename_sets.json` (★留证目录产物·边界明令不许拷进仓★) ⇒ 那个目录一被清, 新闸 T2/T5 就会 fail-closed 判红 ⇒ 输入问题不是判据问题** ★
⇒ ★**本单不建这个文件 ⇒ 本单的新闸 T4 今天必然判红 (★设计意图·§8 写明「它今天为什么红 / 什么时候能转绿」★)** ★

### §6-1 · 路径规格 (★建议·main 落★)

| ★**项** ★ | ★**值** ★ | ★**理由** ★ |
|---|---|---|
| ★**建议路径** ★ | ★`SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json` ★ | ★与既有的 `SW/ONETRIP_SW_SAMEBATCH_RENAME_LIST.md` 同名前缀族; ★`SW/` 下已有 `SW/ISP_CAPABILITY_RESEARCH.json` 这类 JSON 先例 ★ |
| ★**备选路径** ★ | ★`SW/artifacts/rename_truth_source.json` ★ | ★`SW/artifacts/` 已存在; ★若 main 想把「产物类」文件与「规格类」文件分开, 选这条 ★ |
| ★**本单是否创建** ★ | ★**否** (★Q7 裁决: 只出规格·不建文件★) ★ | ★**⇒ 本单新闸 T4 今天判红** ★ |
| ★**谁建** ★ | ★**main (★动仓内文件布局 = main 地界★)** ★ | ★本单不代拍 ★ |

### §6-2 · 格式规格 (★`sw-rename-truth-source/v1`★)

```json
{
  "spec": "sw-rename-truth-source/v1",
  "generated_at": "<YYYY-MM-DDThh:mm:ss+08:00>",
  "generated_by": "<落表人>",
  "scope": {"page": "S1", "batch": "板那一趟"},
  "source_of_truth": "logs/iss321/rename_sets.json",
  "source_md5": "<留证清单的 md5>",
  "rows": [
    {"old_pins": "CHG_GND_STAR", "new": "<旧名>_1", "board": "CHG_BOARD", "page": "P1", "note": "..."}
  ],
  "counts": {"rows_total": 218, "rows_renamed": 186}
}
```

★**字段口径 (★机器可判★)**: ★

| ★**字段** ★ | ★**必填** ★ | ★**判据** ★ |
|---|---|---|
| ★`spec` ★ | ★是 ★ | ★必须逐字等于 `sw-rename-truth-source/v1` ⇒ 不等 ⇒ 判红 (★格式变了·不许静默降级★) ★ |
| ★`rows` ★ | ★是 ★ | ★必须是非空列表; ★每行必须有非空 `old_pins` 与 `new` ⇒ 缺任一 ⇒ 判红 ★ |
| ★`old_pins` ★ | ★是 ★ | ★**旧名** (★被改掉的那个名字·★S1 之后盘上不再有它★) ★ |
| ★`new` ★ | ★是 ★ | ★**新名**; ★`new == old_pins` 的行算「不改名」★ ⇒ 判定集 = `new != old_pins` 的行 (★今天 = 186 条★) ★ |
| ★`counts` ★ | ★否 (★但建议填★) ★ | ★`rows_total` / `rows_renamed` ⇒ 与 `rows` 现算值对拍 ⇒ 不一致 ⇒ 判红 (★防手抄错★) ★ |
| ★`source_md5` ★ | ★否 (★但建议填★) ★ | ★留证清单的 md5 ⇒ 留证目录被换版时看得见 ★ |

### §6-3 · 接口规格 (★它怎么被本单的新闸读取★)

| ★**项** ★ | ★**规格** ★ |
|---|---|
| ★**读取参数** ★ | ★`python3 SW/tools/check_sw_rename_detect_repair.py --truth-source <路径>` (★默认 = §6-1 的建议路径★) ★ |
| ★**优先级** ★ | ★**仓内受控真源优先**; ★它不存在/格式不对 ⇒ ★**T4 判红 (fail-closed)★**, 且测量**降级**到 `logs/iss321/rename_sets.json` (★输出里会标「降级口径」★) ★ |
| ★**fail-closed 语义** ★ | ★**真源缺失 ⇒ 判红, 不许静默放过** ★ ⇒ ★**判红时必须写明「这是【输入问题】不是【判据问题】」★ ★ |
| ★**受控范围 (scope)** ★ | ★**「误伤」这一栏的判定基准** = 仓内真源里的 `old_pins` 全集; ★**不在受控范围里却被闸抓到** ⇒ 算【误伤】⇒ 判红 (★这正是「改了名没人批」⇒ 该进真源★) ★ |
| ★**零外发** ★ | ★真源是纯本地 JSON ⇒ 新闸**不许**联网去取 (★AST 自证: 禁 `smtplib`/`requests`/`urllib`/`http`/`socket`·全树 0 命中★) ★ |

### §6-4 · 「真源缺失 ⇒ 必须 fail-closed 判红」的反向用例 (★已在机器闸里落成★)

★**用例 RT-d** (★`SW/tools/check_sw_rename_detect_repair.py --selftest` 里★): ★
★**① 在沙盒里放一份【格式合法】的仓内真源 ⇒ T4 绿 ⇒ ② 把它改名 ⇒ T4 必红 (★存在=False·判红理由写明「输入问题不是判据问题」★) ⇒ ③ 断言 = 「绿 ⇒ 红」都真的发生** ★
⇒ ★**⇒ 证明 T4 的 fail-closed 不是注释里说的, 是真读文件真判红** ★

## §7 · 留给 main 的问句 (★一条都不代拍★)

| # | ★**问句** ★ | ★**本单只给事实 (★不代拍★)** ★ |
|---|---|---|
| ★**Q1** ★ | ★**C3 网名规则要不要收窄? 收到哪一档?** ★ | ★**要收窄** ⇒ 实测: P1 场景落空 128 ⇒ 5 (★新增抓到 123 · 丢失 0 · 误伤 0★); ★**收窄到 `("net",)` 与收窄到 `("net","board")` 的读数逐条相同** ⇒ 选哪一档对结果没有影响; ★**改它 = 改已签收闸的判据 ⇒ 要重签 + 留痕 ⇒ main 的地界** ★ |
| ★**Q2** ★ | ★**那 5 条落空的要不要进豁免台账?** ★ | ★**建议【一条都不进】** ⇒ 实测: 改名前重建冻结表 ⇒ 落空 **0** 条 ⇒ 它们不是「永久落空」; ★**真要进, 建议口径是改 C10/C13/C7/C11 的【前提】而不是加豁免 (★逐条见 §3★) ⇒ 改判据 ⇒ main 的地界** ★ |
| ★**Q3** ★ | ★**冻结表什么时候重建? 收窄与重建的先后?** ★ | ★**建议: 先收窄、再在【S1 之前】重建一次 (★一次建到位★)** ⇒ 实测: 两道防线都补上 ⇒ P1/P2 落空全部 **0** 条 ⇒ 186/186 全抓到; ★**重建 = 改已签收件 ⇒ 要重签 + 留痕 ⇒ main 的地界** ★ |
| ★**Q4** ★ | ★**SOP 那条判据要不要补「源文件里那张表也必须新鲜」?** ★ | ★**要补** ⇒ §5-2 已给出【逐字建议稿】; ★**本单一个字没动 SOP 正文** ⇒ 追加式订正由 main 做 ★ |
| ★**Q5** ★ | ★**仓内受控真源放哪? 什么时候建?** ★ | ★**建议路径 `SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json`** (§6-1) + ★**格式/接口规格 §6-2/§6-3**; ★**本单按 Q7 裁决没建这个文件** ⇒ 新闸 T4 今天判红 (★输入问题不是判据问题★) ⇒ **它转绿的条件 = 这个文件被建起来且格式合法** ★ |
| ★**Q6** ★ | ★**新闸要不要挂 `state/gate_check.py`?** ★ | ★**本单写死零挂链** (★`grep -c check_sw_rename_detect_repair state/gate_check.py` = 0★) ⇒ 挂进去今天就恒红 ⇒ 恒红的闸不传递信息 ⇒ 要不要挂 / 挂了怎么不恒红 ⇒ main 的地界 ★ |
| ★**Q7** ★ | ★**本单新闸在它自己那套判据全绿之后, 还要不要再加一条「S1 那天真跑一遍」的闸?** ★ | ★**本单只给了 P1/P2 两个【模拟场景】的实跑** ⇒ ★**真·S1 那天能不能一次抓住全部 186, 那天才知道 (★今天的答案是 [0数据]★)** ⇒ 是否加一道「S1 之后当场实跑」的闸 ⇒ main 的地界 ★ |

## §8 · 证据分级 + 复现命令

### §8-1 · 证据分级 (★五级★)

| ★**证据级** ★ | ★**本单条数** ★ | ★**逐条说明** ★ |
|---|---|---|
| ★**[官网]** ★ | ★**0 条** ★ | ★本单零联网查证 ⇒ 官网类证据为零 (★纪律: 若非零必须逐条说明 · 本单为零 · 不藏★) ★ |
| ★**[实测]** ★ | ★**本单全部读数** ★ | ★三档口径的网名条数 (654 / 170 / 164) · P1/P2 四套落空数 (128/4 · 5/4 · 0/0) · 收窄新增抓到 123 条 · 误伤 0 条 · 丢失 0 条 · 源表 74 vs 重建 206 (缺 132 · 陈旧 0) · 落空 5 条的规则归属 · 板三证 · 源闸 md5 · 新闸裸跑 rc=1 / `--selftest` rc=0 (7/7) · `grep -c` = 0 ⇒ ★**每一条都能用 §8-2 的命令复算出来** ★ |
| ★**[媒体]** ★ | ★**0 条** ★ | ★本单零联网查证 ⇒ 媒体/第三方报道类证据为零 ★ |
| ★**[推算]** ★ | ★**2 条 (★已标注★)** ★ | ★① 「冻结表每长一份新页就再破一次 ⇒ 差只会单向变大」这条**趋势推算** (★实测三点已拿到: 74→126→206★); ★② 「P1 是『改到一半』的现实中间态」这条**场景语义推算** (★两场景的模拟都已实跑, ★但「现实中一定会出现 P1」是推算★) ★ |
| ★**[0数据]** ★ | ★**2 处** ★ | ★① 「板那一趟」S1 改名的**实际执行结果** (★本单是事前查证 ⇒ 还没发生 ⇒ 该数据不存在 ⇒ 按 0数据记·不拿预测充实测★); ★② 「S1 那天真跑一遍能不能抓住全部 186」的**真实答案** (★同上·还没发生★) ★ |

### §8-2 · 复现命令 (★逐条可复制·rc 逐条对上★)

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
python3 SW/tools/check_sw_rename_detect_repair.py --selftest     # rc=0 · 末行 ALL TESTS PASS (7/7)
python3 SW/tools/check_sw_rename_detect_repair.py                  # rc=1 (★红的是现状·设计意图★)
python3 SW/tools/check_sw_rename_detect_repair.py --json > logs/iss422/04_gate_json.json   # rc=1 · 机读读数
python3 SW/tools/check_sw_rename_detect_coverage.py --selftest     # ★上一趟的闸·rc=0★
python3 state/merge.py                                             # rc=0
python3 state/gate_check.py                                        # rc=0
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
md5sum SW/tools/check_sw_ref_reachability.py                        # 必须仍是 1c4e74aafd772e84c7908f7e199d7208
grep -c check_sw_rename_detect_repair state/gate_check.py           # 必须 = 0 (★零挂链★)
```

★**★新闸今天为什么是红的 / 什么时候能转绿 (★Q6 的展开★)**: ★

| ★**判据** ★ | ★**今天为什么红** ★ | ★**什么时候能转绿** ★ |
|---|---|---|
| ★**T1** ★ | ★源闸 `NET_COLUMNS` 还是今天的口径 (★收窄未落地★) ⇒ 且按推荐口径 P1/P2 仍有 5/4 条落空 ★ | ★**收窄落地 + 冻结表重建** ⇒ 两项都满足时转绿 ★ |
| ★**T2** ★ | ★现状冻结表 (74 条) 下 P2 有 4 条落空 ★ | ★**冻结表在改名前重建** ⇒ 实测落空 0 条 ⇒ 转绿 ★ |
| ★**T3** ★ | ★源表 74 条 vs 现跑重建 206 条 ⇒ 缺 132 条 ★ | ★**在 S1 之前重建并让源表 == 现跑输出** ⇒ 转绿 ★ |
| ★**T4** ★ | ★仓内受控真源 `SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json` 还不存在 (★Q7 裁决: 本单只出规格·不建文件★) ★ | ★**main 把这个文件建起来且格式合法** ⇒ 转绿 ★ |
| ★**T5** ★ | ★源闸现状口径下 P1 落空 128 条 / P2 落空 4 条 ★ | ★**同 T1 + T2** (★收窄 + 重建) ⇒ 转绿 ★ |
| ★**T6** ★ | ★★今天就是绿的 (★板三证前后逐字相同 + 源闸 md5 未变 + 零挂链 + 零外发★) ★ | ★**一直绿** (★只要没人动板/网表/源闸★) ★ |

⇒ ★**⇒ 新闸挂进 `state/gate_check.py` 之前, 必须先把 T1/T2/T3/T4 四项变绿 ⇒ ★**零挂链是本单的硬边界, 本单写死零挂链** ★** ★

## §9 · 机器块 (★JSON 可解析★)

```json
{
 "issue": "ISS-422",
 "owner": "sw-lead",
 "verify_by": "main",
 "question": "★S1 改名那天, SW 侧那道【改名漂移检测闸】怎么才能真的抓到全部 186 个改名? 它缺的那块检测面, 具体补什么?★",
 "measurement_time": "2026-11-29 (Asia/Shanghai)",
 "calibers": {
  "wide_today": {
   "net_columns": [
    "net",
    "node1",
    "node2",
    "board"
   ],
   "net_names_n": 654
  },
  "minimal_narrow": {
   "net_columns": [
    "net",
    "board"
   ],
   "net_names_n": 170
  },
  "recommended_narrow": {
   "net_columns": [
    "net"
   ],
   "net_names_n": 164
  }
 },
 "scenarios": {
  "P1": "板改名·网表端点列未同步 (旧名残留在 node1/node2)·冻结表=现状 74 条",
  "P2": "板+网表都改名 (=真·S1 那天)·冻结表=现状 74 条",
  "P1_rebuilt": "冻结表=改名前重建的 206 条",
  "P2_rebuilt": "冻结表=改名前重建的 206 条"
 },
 "outside_fail": {
  "P1_wide": [
   "CHG_GND_STAR",
   "C_AC_CSI_D0_CK_N",
   "C_AC_CSI_D0_CK_P",
   "C_AC_CSI_D0_D0_N",
   "C_AC_CSI_D0_D0_P",
   "C_AC_CSI_D0_D1_N",
   "C_AC_CSI_D0_D1_P",
   "C_AC_CSI_D0_D2_N",
   "C_AC_CSI_D0_D2_P",
   "C_AC_CSI_D0_D3_N",
   "C_AC_CSI_D0_D3_P",
   "C_BAT",
   "C_BST",
   "C_BULK_SENSOR_AVDD",
   "C_BULK_SENSOR_CORE",
   "C_BULK_SENSOR_VDD_IO",
   "C_BULK_VDD_1V8_IO",
   "C_BULK_VDD_3V3_IO",
   "C_BULK_V_CORE",
   "C_BULK_V_SOC_IO",
   "C_HF_SENSOR_AVDD",
   "C_HF_SENSOR_CORE",
   "C_HF_SENSOR_VDD_IO",
   "C_HF_VDD_1V8_IO",
   "C_HF_VDD_3V3_IO",
   "C_HF_V_CORE",
   "C_HF_V_SOC_IO",
   "C_KEY_CAM",
   "C_KEY_PWR",
   "C_KEY_VM",
   "C_KEY_VP",
   "C_PMID",
   "C_SUPV",
   "C_SYS",
   "C_TEMP",
   "C_VBUS_IC",
   "C_VBUS_IN",
   "C_XTAL_IN",
   "C_XTAL_OUT",
   "D_ESD_CAM",
   "D_ESD_LIGHT",
   "D_ESD_TC",
   "D_TVS_VBUS",
   "FB_VBUS",
   "J_DEBUG",
   "J_UART",
   "L_CHG",
   "R_CC1_D",
   "R_CC2_D",
   "R_CHG_LED",
   "R_JTAG_TCK",
   "R_JTAG_TDI",
   "R_JTAG_TDO",
   "R_JTAG_TMS",
   "R_KEY_CAM",
   "R_KEY_PWR",
   "R_KEY_VM",
   "R_KEY_VP",
   "R_LED_B",
   "R_LED_G",
   "R_LED_R",
   "R_NTC_BAT",
   "R_OTG",
   "R_PSEL",
   "R_PU_I2CA_SDA",
   "R_PU_I2CB_SDA",
   "R_PU_INT",
   "R_PU_SCL",
   "R_PU_SDA",
   "R_SEL_CK_N",
   "R_SEL_CK_P",
   "R_SEL_D0_N",
   "R_SEL_D0_P",
   "R_SEL_D1_N",
   "R_SEL_D1_P",
   "R_SEL_D2_N",
   "R_SEL_D2_P",
   "R_SEL_D3_N",
   "R_SEL_D3_P",
   "R_SER_CSI_MCLK",
   "R_SER_FSIN",
   "R_SER_SPI_CSn",
   "R_SER_SPI_MISO",
   "R_SER_SPI_MOSI",
   "R_SER_SPI_SCLK",
   "R_SER_USB_D_N",
   "R_STAR_PGND",
   "R_TS_PULL",
   "R_TS_TOP",
   "SW_KEY_CAM",
   "TP_BAT",
   "TP_BAT_CHG",
   "TP_CHG_STAT",
   "TP_CSI_CK_N",
   "TP_CSI_CK_P",
   "TP_CSI_D0_N",
   "TP_CSI_D0_P",
   "TP_DSI_CK_N",
   "TP_DSI_CK_P",
   "TP_DSI_D0_N",
   "TP_DSI_D0_P",
   "TP_DSI_D1_N",
   "TP_DSI_D1_P",
   "TP_DSI_D2_N",
   "TP_DSI_D2_P",
   "TP_DSI_D3_N",
   "TP_DSI_D3_P",
   "TP_FSIN",
   "TP_I2CA_SCL",
   "TP_I2CA_SDA",
   "TP_I2CB_SCL",
   "TP_I2CB_SDA",
   "TP_ID",
   "TP_JTAG",
   "TP_KEY_VM",
   "TP_KEY_VP",
   "TP_LED_B",
   "TP_LED_G",
   "TP_LED_R",
   "TP_MCLK",
   "TP_PG",
   "TP_SYS",
   "TP_TS",
   "TP_UART",
   "TP_USB_D_P",
   "TP_VBUS",
   "TP_VCORE",
   "TP_VIO"
  ],
  "P1_narrow": [
   "CHG_GND_STAR",
   "J_DEBUG",
   "L_CHG",
   "R_SER_SPI_CSn",
   "SW_KEY_CAM"
  ],
  "P2_wide": [
   "CHG_GND_STAR",
   "L_CHG",
   "R_SER_SPI_CSn",
   "SW_KEY_CAM"
  ],
  "P2_narrow": [
   "CHG_GND_STAR",
   "L_CHG",
   "R_SER_SPI_CSn",
   "SW_KEY_CAM"
  ],
  "P2_rebuilt": []
 },
 "narrow_effect": {
  "P1": {
   "newly_caught_n": 123,
   "misfire_n": 0,
   "lost_n": 0,
   "newly_caught": [
    "C_AC_CSI_D0_CK_N",
    "C_AC_CSI_D0_CK_P",
    "C_AC_CSI_D0_D0_N",
    "C_AC_CSI_D0_D0_P",
    "C_AC_CSI_D0_D1_N",
    "C_AC_CSI_D0_D1_P",
    "C_AC_CSI_D0_D2_N",
    "C_AC_CSI_D0_D2_P",
    "C_AC_CSI_D0_D3_N",
    "C_AC_CSI_D0_D3_P",
    "C_BAT",
    "C_BST",
    "C_BULK_SENSOR_AVDD",
    "C_BULK_SENSOR_CORE",
    "C_BULK_SENSOR_VDD_IO",
    "C_BULK_VDD_1V8_IO",
    "C_BULK_VDD_3V3_IO",
    "C_BULK_V_CORE",
    "C_BULK_V_SOC_IO",
    "C_HF_SENSOR_AVDD",
    "C_HF_SENSOR_CORE",
    "C_HF_SENSOR_VDD_IO",
    "C_HF_VDD_1V8_IO",
    "C_HF_VDD_3V3_IO",
    "C_HF_V_CORE",
    "C_HF_V_SOC_IO",
    "C_KEY_CAM",
    "C_KEY_PWR",
    "C_KEY_VM",
    "C_KEY_VP",
    "C_PMID",
    "C_SUPV",
    "C_SYS",
    "C_TEMP",
    "C_VBUS_IC",
    "C_VBUS_IN",
    "C_XTAL_IN",
    "C_XTAL_OUT",
    "D_ESD_CAM",
    "D_ESD_LIGHT",
    "D_ESD_TC",
    "D_TVS_VBUS",
    "FB_VBUS",
    "J_UART",
    "R_CC1_D",
    "R_CC2_D",
    "R_CHG_LED",
    "R_JTAG_TCK",
    "R_JTAG_TDI",
    "R_JTAG_TDO",
    "R_JTAG_TMS",
    "R_KEY_CAM",
    "R_KEY_PWR",
    "R_KEY_VM",
    "R_KEY_VP",
    "R_LED_B",
    "R_LED_G",
    "R_LED_R",
    "R_NTC_BAT",
    "R_OTG",
    "R_PSEL",
    "R_PU_I2CA_SDA",
    "R_PU_I2CB_SDA",
    "R_PU_INT",
    "R_PU_SCL",
    "R_PU_SDA",
    "R_SEL_CK_N",
    "R_SEL_CK_P",
    "R_SEL_D0_N",
    "R_SEL_D0_P",
    "R_SEL_D1_N",
    "R_SEL_D1_P",
    "R_SEL_D2_N",
    "R_SEL_D2_P",
    "R_SEL_D3_N",
    "R_SEL_D3_P",
    "R_SER_CSI_MCLK",
    "R_SER_FSIN",
    "R_SER_SPI_MISO",
    "R_SER_SPI_MOSI",
    "R_SER_SPI_SCLK",
    "R_SER_USB_D_N",
    "R_STAR_PGND",
    "R_TS_PULL",
    "R_TS_TOP",
    "TP_BAT",
    "TP_BAT_CHG",
    "TP_CHG_STAT",
    "TP_CSI_CK_N",
    "TP_CSI_CK_P",
    "TP_CSI_D0_N",
    "TP_CSI_D0_P",
    "TP_DSI_CK_N",
    "TP_DSI_CK_P",
    "TP_DSI_D0_N",
    "TP_DSI_D0_P",
    "TP_DSI_D1_N",
    "TP_DSI_D1_P",
    "TP_DSI_D2_N",
    "TP_DSI_D2_P",
    "TP_DSI_D3_N",
    "TP_DSI_D3_P",
    "TP_FSIN",
    "TP_I2CA_SCL",
    "TP_I2CA_SDA",
    "TP_I2CB_SCL",
    "TP_I2CB_SDA",
    "TP_ID",
    "TP_JTAG",
    "TP_KEY_VM",
    "TP_KEY_VP",
    "TP_LED_B",
    "TP_LED_G",
    "TP_LED_R",
    "TP_MCLK",
    "TP_PG",
    "TP_SYS",
    "TP_TS",
    "TP_UART",
    "TP_USB_D_P",
    "TP_VBUS",
    "TP_VCORE",
    "TP_VIO"
   ]
  },
  "P2": {
   "newly_caught_n": 0,
   "misfire_n": 0,
   "lost_n": 0
  }
 },
 "registry": {
  "source_n": 74,
  "rebuilt_n": 206,
  "missing_n": 132,
  "extra_n": 0
 },
 "gate": {
  "bare_rc": 1,
  "selftest_rc": 0,
  "selftest_cases": "7/7",
  "zero_hooked": true,
  "decision_taken_here": "not_decided_here"
 },
 "decision_taken_here": "not_decided_here",
 "questions_to_main": [
  "Q1 C3 网名规则要不要收窄? 收到哪一档? (★实测 P1 落空 128 → 5, 新增抓到 123, 误伤 0★) ⇒ ★改它=改已签收闸判据⇒main 地界★",
  "Q2 那 5 条落空的要不要进豁免台账? (★实测: 改名前重建冻结表 ⇒ 落空 0 条 ⇒ 建议一条都不进★) ⇒ ★动台账=改判据⇒main 地界★",
  "Q3 冻结表什么时候重建? 收窄与重建的先后? (★建议 S1 之前一次建到位★) ⇒ ★重建=改已签收件⇒main 地界★",
  "Q4 SOP 那条判据要不要补「源文件里那张表也必须新鲜」? (★§5-2 已给逐字建议稿★) ⇒ ★改既有页⇒main 地界★",
  "Q5 仓内受控真源放哪? 什么时候建? (★建议 SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json★) ⇒ ★动仓内布局⇒main 地界★",
  "Q6 新闸要不要挂 state/gate_check.py? (★本单写死零挂链⇒grep=0★) ⇒ ★挂进去今天恒红⇒main 地界★",
  "Q7 要不要再加一道「S1 那天真跑一遍」的闸? (★今天的答案是 [0数据]·还没发生★) ⇒ main 地界★"
 ]
}
```

<!-- ISS422-RENAMEREPAIR:END -->
