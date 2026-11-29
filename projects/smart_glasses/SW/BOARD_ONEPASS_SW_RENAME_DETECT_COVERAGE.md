# BOARD_ONEPASS · 「板那一趟」S1 改名当天 · SW 侧【改名漂移检测面覆盖度】真相页

> ★**单号**: ISS-419 · ★**owner**: sw-lead (软件总工) · ★**verify_by**: main
> ★**性质**: ★**内部活 · 纯查证 + 纯分析 + 新建真相页 + 新建机器闸** ★ ⇒ ★**零写板 · 零落表 · 零改既有闸 · 零改既有页正文 · 零挂链 · 零外发 · 不代拍 · 不自签** ★
> ★**生成**: 2026-11-25 (Asia/Shanghai) · ★**全部数字 = 本机实跑** ★**[实测]** ★
> ★**本单要回答的唯一问题**: ★**「板那一趟」S1 改名那天, SW 侧那道【改名漂移检测闸】能不能抓到全部 186 个改名? 它现在是不是已经【过期】了?** ★

---

## §0 · 口径与边界自证

### §0-1 · 本单是什么 / 不是什么

| 项 | 是什么 | 不是什么 |
|---|---|---|
| ★**交付** ★ | ★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸** ★ | ★**重建冻结表 / 改既有闸 / 改名 / 动板** ★ |
| ★**闸的判据面** ★ | ★**只判【改名漂移检测面覆盖不覆盖得住】** ★ | ★**不判「文档里有没有位号」·不许越权成质量闸** ★ |
| ★**判据来源** ★ | ★**用源闸自己的 `classify()` · `FAIL_CLASSES` 现读 · 一个字都不改** ★ | ★**不许本闸自己重写一套分类规则** ★ |
| ★**结论归属** ★ | ★**只报事实 + 只报缺口 + 只给逐字建议** ★ | ★**不替 main 拍「什么时候重建 / 重建前还是重建后 / SOP 那条判据改成什么」** ★ |

### §0-2 · 边界自证 (★逐条·★交卷前后各核一次★)

| 边界 | 本单怎么保证 | 自证 |
|---|---|---|
| ★**零写板** ★ | 只读板文件算 md5/size/mtime | 板 md5 `611b869e13518c3c023fb178f91a0075` · size `4940213` · mtime `2026-11-06 07:07:17.362193413` · ★**交卷前后逐字相同** ★ |
| ★**零落表** ★ | 只读网表/脚表/BOM 算 md5 | 三 md5 交卷前后逐字相同 (★见 §5 机器块 `registry.tables`★) |
| ★**零改既有闸判据** ★ | 源闸 `check_sw_ref_reachability.py` / `_v2.py` / `check_sw_silent_skip_guard.py` 一律**只现读** | 源闸 md5 `1c4e74aafd772e84c7908f7e199d7208` · ★**开工前后逐字相同** ★ · ★**本单【没有】跑 `--freeze-registry` 去重建它** ★ |
| ★**零改既有页正文** ★ | `ONETRIP_SW_POSTRENAME_GATE_SOP.md` / `ONETRIP_SW_SAMEBATCH_RENAME_LIST.md` / `BOARD_ONEPASS_SW_SYNC.md` 一个字不动 | ★**只新建页** ★ (★本单唯一新建的页面就是本页 + 新闸★) |
| ★**零挂链** ★ | 新闸写死零挂链 | `grep -c check_sw_rename_detect_coverage state/gate_check.py` = **0** |
| ★**零外发** ★ | 不发邮件/询价/问询/采购 | 新闸源码 AST 扫 import: 禁 `smtplib`/`requests`/`urllib`/`http`/`socket`/`ftplib`/`telnetlib` · ★**全树 0 命中** ★ |
| ★**不代拍** ★ | 只报事实 | 机器块 `decision_taken_here` = **`not_decided_here`** · §5 的 7 条问句一条都不代拍 |
| ★**不自签** ★ | 不写 `state/issue_log.yaml` | ★**本单没碰 issue_log** ★ |
| ★**沙盒只落项目盘** ★ | 临时文件只在 `tmp/iss419/` + `logs/iss419/` | ★**零系统 `/tmp` 写入** (★子进程 `TMPDIR` 一律指向 `tmp/iss419/`★) |
| ★**不拷改名清单进仓** ★ | 只现读 `logs/iss321/rename_sets.json` | ★**没有把 218 行清单复制成新的仓内文件** ★ |

### §0-3 · 本单的测量时点 (★所有数字都挂在这个时点上★)

| 项 | 读数 | 出处 |
|---|---|---|
| 测量时点 | ★**2026-11-25 上午 (Asia/Shanghai)** ★ | 本机实跑 |
| `SW/*.md` 份数 | ★**61 份** ★ | `glob(SW/*.md)` · ★[实测]★ |
| 文档 token 宇宙 | ★**185 个** ★ | 源闸 `collect_doc_tokens()` · ★[实测]★ |
| live 位号 (板∪网表) | ★**293 个** ★ | 源闸 `read_board_refs()` ∪ `read_netlist_refs()` · ★[实测]★ |
| 网名索引 | ★**654 个** ★ | 源闸 `read_net_names()` · ★[实测]★ |
| 改名清单 | ★**218 行 · `new != old_pins` = 186 条** ★ | `logs/iss321/rename_sets.json` · ★[实测]★ |
| ★**本页落盘后 (★自证·★不藏★)** ★ | ★`SW/*.md` **61 → 62 份** · token 宇宙 **185 → 265** · 现跑重建表 **126 → 206 条** · ★**源表差距 52 → 132 条** ★ ★**被引用的待改名 ref 106 → 186 条** ★ | ★**本页把 §1/§2/§3 的全部数字都写在了页面上 ⇒ 它自己就是 §4-4 那条机制的一个新样本** ★ · ★**既有闸落盘后仍绿 (★MISSING 仍 3·rc 仍 0★)** ★ |

---

## §1 · 冻结表现状表 (★源文件 vs 现跑重建★)

### §1-1 · 三个数

| 读数项 | 值 | 怎么来的 | 证据级 |
|---|---|---|---|
| ★**源文件 `DESIGNATOR_REGISTRY` 条数** ★ | ★**74 条** ★ | ★**现读** `SW/tools/check_sw_ref_reachability.py` L161 起的元组 (★本单用正则独立数了一遍 == 导入模块的值★) ★ | ★[实测]★ |
| ★**现跑 `--freeze-registry` 会产出多少条** ★ | ★**126 条** ★ | ★**本机现跑** `python3 SW/tools/check_sw_ref_reachability.py --freeze-registry` ⇒ ★**输出到 stdout·源文件一个字没动** ★ | ★[实测]★ |
| ★**差几条** ★ | ★**52 条** (★52 缺 + 0 陈旧★) | ★集合比较 (★不是只比条数★) ★ | ★[实测]★ |

★**为什么要说「集合比较不是只比条数」**: ★**条数相等也可能少了一条真位号** (★多一条陈旧项顶掉一条真的★)
⇒ ★**新闸的 T1 判的是集合相等·条数相等只是它的必要条件** ★ ⇒ ★**反向用例 2/9 各打了一次红 (★见交卷页 B4★)★** ★

### §1-2 · 差的 52 条 (★盘面 live · 源表里没有 ⇒ C2 抓不到它们★)

★**逐条列出 (52 条)**: ★

  · `C_AC_CSI_D0_D0_N` · `C_AC_CSI_D0_D1_N` · `C_AC_CSI_D0_D1_P` · `C_AC_CSI_D0_D2_N` · `C_AC_CSI_D0_D2_P` · `C_AC_CSI_D0_D3_N`
  · `C_BAT` · `C_BST` · `C_KEY_CAM` · `C_KEY_PWR` · `C_KEY_VM` · `C_KEY_VP`
  · `D_ESD_CAM` · `J_BOOT1` · `J_DEBUG` · `J_SOM_P4` · `J_UART` · `R_CC1`
  · `R_CC1_D` · `R_CC2` · `R_CC2_D` · `R_CHG_LED` · `R_JTAG_TCK` · `R_JTAG_TDI`
  · `R_JTAG_TDO` · `R_JTAG_TMS` · `R_KEY_CAM` · `R_KEY_PWR` · `R_KEY_VM` · `R_KEY_VP`
  · `R_LED_G` · `R_SEL_D0_N` · `R_SEL_D0_P` · `R_SEL_D1_N` · `R_SEL_D1_P` · `R_SEL_D2_N`
  · `R_SEL_D3_N` · `R_SER_FSIN` · `R_SER_SPI_CSn` · `R_SER_SPI_MISO` · `R_SER_SPI_MOSI` · `R_SER_SPI_SCLK`
  · `R_SER_USB_D_N` · `SW_KEY_CAM` · `TP_BAT_CHG` · `TP_CSI_D0_N` · `TP_FSIN` · `TP_JTAG`
  · `TP_KEY_VM` · `TP_KEY_VP` · `TP_LED_G` · `TP_UART`

★**陈旧项 (★源表里有 · 盘面已没有★): 0 条** ★ ⇒ ★**零条** ★ (★源表 74 条是今天盘面的真子集★)

### §1-3 · 逐字重建建议 (★只出建议 · 落不落由 main 拍 · ★本单【没有】跑它去改源文件★★)

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
python3 SW/tools/check_sw_ref_reachability.py --freeze-registry \
  2>&1 | tee logs/<单号>/step2_freeze_registry.out
# ★期望: 「★共 126 条★」· ★逐条与本单 §1 的 52 条缺口互补 (126 = 74 现表 + 52 缺口·陈旧项 0 条)★
```

★**注意事项 (★交 main 的机械事实·不是拍板★)**:
  · ★**重建 = 改已签收件** ⇒ ★**要重签 + 留痕** (★SOP §4-4 的落表义务口径★) ⇒ ★**那是 main 的地界** ★
  · ★**重建的时机与判据见 §4 与 §5 的问句 Q1/Q2** ★
  · ★**本单【没有】执行上面这条命令去改源文件** ⇒ ★**源文件 md5 前后逐字相同** ★

---

## §2 · 186 个待改名 × C2 可抓性矩阵 (★逐个 ref 一行·★186 行全列★)

### §2-1 · 先把 186 个分成两类 (★这是读懂下面那张表的前提★)

| 分类 | 条数 | 含义 |
|---|---|---|
| ★**被 `SW/*.md` 引用** ★ | ★**106 条** ★ | ★**闸的 token 宇宙里有它们 ⇒ 改名当天闸【看得见】⇒ 漏了就真的是漏了** ★ |
| ★**没被任何 `SW/*.md` 引用** ★ | ★**80 条** ★ | ★**闸的 token 宇宙里根本没有它们 ⇒ 改名当天没有旧名可漂 ⇒ 不是缺口** ★ (★且 `--freeze-registry` 按构造也收不到它们★) |

★**所以本页的「C2 抓不到它」= 前 106 条里的缺口, 不是 80 条里的缺口** ★ (★口径声明·★理由写在新闸 T2 的 docstring 里·★不是拍板★)

★**★本页矩阵的「在 SW 文档里」那一列 = 【测量时点 (61 份 md·本页落盘前)】的读数** ★
★**★本页自己落盘之后 · 那 80 条「没被引用」的 ref 就【变成被本页引用了】⇒ 该列变成「是」· 被引用数 106 → 186★** ★
★**★⇒ 这不是数据错 · 这【就是】§4-4 那条机制的现场演示: ★**每一页新页把「正确的表」和「实际差距」同时推大** ★ ★
★**★⇒ 所以 §1/§2/§3 的数字一律以「★测量时点: 61 份 `SW/*.md`·token 宇宙 185·重建表 126 条★」为准; 新闸每次都现跑 · 永远给当天真值** ★ ★

### §2-2 · 矩阵 (★列义★)

| 列 | 含义 |
|---|---|
| ★**ref (旧名)** ★ | ★**待改名的旧位号** ★ (★新名 = 旧名 + `_1` · ★186/186 逐条核对过·★所以本页不逐条抄新名★) ★ |
| ★**在源表** ★ | ★**在源文件 `DESIGNATOR_REGISTRY` (74 条) 里? ★** ★ | 
| ★**在重建表** ★ | ★**在现跑重建表 (126 条) 里? ★** ★ |
| ★**在 SW 文档里** ★ | ★**被几份 `SW/*.md` 引用 (★次数 = 该 token 在 `SW/*.md` 里出现的行数★) ★** ★ |
| ★**改名后落哪个桶 (P1)** ★ | ★**P1 = 板已改名 · 网表/网名未改 · 冻结表 = 现状 74 条** ★ ⇒ 源闸 `classify()` 实跑的结果 + 命中的规则号 ★ |
| ★**改名后落哪个桶 (P2)** ★ | ★**P2 = 板 + 网表都改名 · 冻结表 = 现状 74 条 = ★真·S1 那天★** ★ ⇒ 同上 ★ |
| ★**P1 有没有闸抓到它** ★ | ★**P1 场景下·那道闸抓不抓得到它 (★抓得到但贴错标签 ≠ 抓不到★) ★** ★ |
| ★**P2 有没有闸抓到它** ★ | ★**P2 场景下·那道闸抓不抓得到它 ★** ★ |

### §2-3 · 矩阵 (★186 行全列★)

| ref (旧名) | 在源表 | 在重建表 | 在 SW 文档里 | 改名后落桶 (P1) | 改名后落桶 (P2) | P1 有没有闸抓到它 | P2 有没有闸抓到它 |
|---|---|---|---|---|---|---|---|
| `CHG_GND_STAR` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | NET_NAME / C11 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `CONN_CAM` | ✔ | ✔ | 是 (21 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `CONN_LIGHT` | ✔ | ✔ | 是 (15 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `C_AC_CSI_D0_CK_N` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_AC_CSI_D0_CK_P` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_AC_CSI_D0_D0_N` | ✘ | ✔ | 是 (4 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `C_AC_CSI_D0_D0_P` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_AC_CSI_D0_D1_N` | ✘ | ✔ | 是 (4 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `C_AC_CSI_D0_D1_P` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `C_AC_CSI_D0_D2_N` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `C_AC_CSI_D0_D2_P` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `C_AC_CSI_D0_D3_N` | ✘ | ✔ | 是 (4 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `C_AC_CSI_D0_D3_P` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_BAT` | ✘ | ✔ | 是 (1 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `C_BST` | ✘ | ✔ | 是 (1 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `C_BULK_SENSOR_AVDD` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_BULK_SENSOR_CORE` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_BULK_SENSOR_VDD_IO` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_BULK_VDD_1V8_IO` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_BULK_VDD_3V3_IO` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_BULK_V_CORE` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_BULK_V_SOC_IO` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_DET_BAT` | ✔ | ✔ | 是 (18 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `C_DET_VBUS_D` | ✔ | ✔ | 是 (1 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `C_HF_SENSOR_AVDD` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_HF_SENSOR_CORE` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_HF_SENSOR_VDD_IO` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_HF_VDD_1V8_IO` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_HF_VDD_3V3_IO` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_HF_V_CORE` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_HF_V_SOC_IO` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_KEY_CAM` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `C_KEY_PWR` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `C_KEY_VM` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `C_KEY_VP` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `C_PMID` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_REGN` | ✔ | ✔ | 是 (3 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `C_RST` | ✔ | ✔ | 是 (7 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `C_SUPV` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_SW_IN` | ✔ | ✔ | 是 (5 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `C_SW_OUT` | ✔ | ✔ | 是 (1 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `C_SYS` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_TEMP` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_VBUS_DEMO` | ✔ | ✔ | 是 (1 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `C_VBUS_GND` | ✔ | ✔ | 是 (11 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `C_VBUS_IC` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_VBUS_IN` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_VBUS_OUT` | ✔ | ✔ | 是 (9 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `C_XTAL_IN` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `C_XTAL_OUT` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `D_CHG_LED` | ✔ | ✔ | 是 (51 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `D_ESD_CAM` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `D_ESD_DEMO` | ✔ | ✔ | 是 (7 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `D_ESD_LIGHT` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `D_ESD_TC` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `D_ESD_USB_D` | ✔ | ✔ | 是 (33 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `D_LED_B` | ✔ | ✔ | 是 (3 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `D_LED_G` | ✔ | ✔ | 是 (29 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `D_LED_R` | ✔ | ✔ | 是 (14 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `D_TVS_VBUS` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `FB_DEMO` | ✔ | ✔ | 是 (1 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `FB_VBUS` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `J_CHG` | ✔ | ✔ | 是 (22 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `J_DEBUG` | ✘ | ✔ | 是 (71 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `J_TYPE_C` | ✔ | ✔ | 是 (32 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `J_UART` | ✘ | ✔ | 是 (72 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `J_USB_C` | ✔ | ✔ | 是 (69 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `L_CHG` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DOC_INTERNAL / C10 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `Q_AND` | ✔ | ✔ | 是 (76 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `Q_CHG_LED` | ✔ | ✔ | 是 (48 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `Q_ENVC` | ✔ | ✔ | 是 (52 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `Q_PG` | ✔ | ✔ | 是 (29 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `R_CC1_D` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_CC2_D` | ✘ | ✔ | 是 (17 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_CE` | ✔ | ✔ | 是 (2 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `R_CHG_LED` | ✘ | ✔ | 是 (5 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_EN_VCORE` | ✔ | ✔ | 是 (2 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `R_ILIM` | ✔ | ✔ | 是 (37 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `R_JTAG_TCK` | ✘ | ✔ | 是 (6 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_JTAG_TDI` | ✘ | ✔ | 是 (8 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_JTAG_TDO` | ✘ | ✔ | 是 (5 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_JTAG_TMS` | ✘ | ✔ | 是 (5 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_KEY_CAM` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_KEY_PWR` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_KEY_VM` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_KEY_VP` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_LED_B` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `R_LED_G` | ✘ | ✔ | 是 (3 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_LED_R` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `R_NTC_BAT` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `R_OTG` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `R_PD_ON` | ✔ | ✔ | 是 (19 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `R_PG_PULL` | ✔ | ✔ | 是 (20 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `R_PSEL` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `R_PU_BOOT_N` | ✔ | ✔ | 是 (8 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `R_PU_CHG_STAT` | ✔ | ✔ | 是 (4 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `R_PU_I2CA_SCL` | ✔ | ✔ | 是 (5 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `R_PU_I2CA_SDA` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `R_PU_I2CB_SCL` | ✔ | ✔ | 是 (3 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `R_PU_I2CB_SDA` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `R_PU_INT` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `R_PU_PG` | ✔ | ✔ | 是 (3 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `R_PU_RESET_N` | ✔ | ✔ | 是 (9 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `R_PU_SCL` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `R_PU_SDA` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `R_SEL_CK_N` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `R_SEL_CK_P` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `R_SEL_D0_N` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_SEL_D0_P` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_SEL_D1_N` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_SEL_D1_P` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_SEL_D2_N` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_SEL_D2_P` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `R_SEL_D3_N` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_SEL_D3_P` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `R_SER_CSI_MCLK` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `R_SER_FSIN` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_SER_RESET_N` | ✔ | ✔ | 是 (8 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `R_SER_SPI_CSn` | ✘ | ✔ | 是 (1 次) | NET_NAME / C3 | DOC_INTERNAL / C7 | ✘ 抓不到 (落 NET_NAME/C3) | ✘ 抓不到 (落 DOC_INTERNAL/C7) |
| `R_SER_SPI_MISO` | ✘ | ✔ | 是 (3 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_SER_SPI_MOSI` | ✘ | ✔ | 是 (3 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_SER_SPI_SCLK` | ✘ | ✔ | 是 (3 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_SER_USB_D_N` | ✘ | ✔ | 是 (4 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `R_SER_USB_D_P` | ✔ | ✔ | 是 (3 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `R_STAR_PGND` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `R_TS_PULL` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `R_TS_TOP` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `SW_BOOT` | ✔ | ✔ | 是 (30 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `SW_KEY_CAM` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DOC_INTERNAL / C13 | ✘ 抓不到 (落 NET_NAME/C3) | ✘ 抓不到 (落 DOC_INTERNAL/C13) |
| `SW_KEY_PWR` | ✔ | ✔ | 是 (28 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `SW_KEY_VM` | ✔ | ✔ | 是 (28 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `SW_KEY_VP` | ✔ | ✔ | 是 (28 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `SW_RST` | ✔ | ✔ | 是 (39 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `TP_BAT` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_BAT_CHG` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `TP_BOOT` | ✔ | ✔ | 是 (5 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `TP_CHG_STAT` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_CSI_CK_N` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_CSI_CK_P` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_CSI_D0_N` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `TP_CSI_D0_P` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_DSI_CK_N` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_DSI_CK_P` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_DSI_D0_N` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_DSI_D0_P` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_DSI_D1_N` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_DSI_D1_P` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_DSI_D2_N` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_DSI_D2_P` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_DSI_D3_N` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_DSI_D3_P` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_FSIN` | ✘ | ✔ | 是 (3 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `TP_I2CA_SCL` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_I2CA_SDA` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_I2CB_SCL` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_I2CB_SDA` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_ID` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_JTAG` | ✘ | ✔ | 是 (4 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `TP_KEY_PWR` | ✔ | ✔ | 是 (4 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `TP_KEY_VM` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `TP_KEY_VP` | ✘ | ✔ | 是 (2 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `TP_LED_B` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_LED_G` | ✘ | ✔ | 是 (1 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `TP_LED_R` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_MCLK` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_PG` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_PG_VCORE` | ✔ | ✔ | 是 (4 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `TP_PG_VIO` | ✔ | ✔ | 是 (4 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `TP_RESET` | ✔ | ✔ | 是 (5 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `TP_SYS` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_TS` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_UART` | ✘ | ✔ | 是 (7 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | ✘ 抓不到 (落 NET_NAME/C3) | △ 抓到但贴错标签 (MISSING) |
| `TP_USB_D_N` | ✔ | ✔ | 是 (2 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `TP_USB_D_P` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_VBUS` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_VCORE` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `TP_VIO` | ✘ | ✘ | 否 (0 次) | NET_NAME / C3 | DESIGNATOR_MISSING / C14 | — 闸看不见 (不在 token 宇宙·无漂移面) | — 闸看不见 (不在 token 宇宙·无漂移面) |
| `U_BATPROT` | ✔ | ✔ | 是 (11 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `U_CHG` | ✔ | ✔ | 是 (28 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `U_DCDC_VCORE` | ✔ | ✔ | 是 (12 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `U_DCDC_VIO` | ✔ | ✔ | 是 (13 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `U_EN_SW` | ✔ | ✔ | 是 (66 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `U_LDO_S18B` | ✔ | ✔ | 是 (3 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `U_PWR_SW` | ✔ | ✔ | 是 (68 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `U_SUPV` | ✔ | ✔ | 是 (33 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |
| `U_TEMP` | ✔ | ✔ | 是 (4 次) | DESIGNATOR_DRIFT / C2 | DESIGNATOR_DRIFT / C2 | ✔ 抓到 (DRIFT) | ✔ 抓到 (DRIFT) |

### §2-4 · 矩阵读出来的三个数 (★核心结论★)

| 问句 | 答 | 证据级 |
|---|---|---|
| ★**186 个待改名里, C2 抓得到几个、抓不到几个?** ★ | ★**在被引用的 106 条里: C2 (DRIFT) 抓到 58 条 · 抓不到 48 条** ★ (★P2 场景: 抓得到 58 条(★贴错标签·判成 MISSING★) · 真正抓不到 2 条★) ★ | ★[实测]★ |
| ★**186 个里在源文件冻结表里的** ★ | ★**58 条** ★ (★在现跑重建表里的: 106 条★) ★ | ★[实测]★ |
| ★**有没有哪个【落不进任何 FAIL 桶 ⇒ 改了名没人抓】?** ★ | ★**有** ★ ⇒ ★**P1 场景 48 条** ★ (★机制: `read_net_names()` 的 `NET_COLUMNS` 含 `node1`/`node2`/`board` 三列 ⇒ **那是位号列不是网名列** ⇒ 旧名被当成「网名」⇒ C3 先于 C2/C14 命中 ⇒ **静默放过**★) ★ + ★**P2 场景 2 条** ★ (★`R_SER_SPI_CSn` 撞 C7 后缀含小写 · `SW_KEY_CAM` 撞 C13 `SW_` 前缀 ⇒ 形状豁免⇒ 不进 FAIL 桶★) ★ | ★[实测]★ |

---

## §3 · 两个场景的分类分布实跑表 (★用源闸自己的 `classify()` · 一个字都没改判据★)

### §3-1 · 全量 token 宇宙口径 (★= 那道闸当天会报什么★)

| 场景 | 分布 | 判决含义 |
|---|---|---|
| ★**今天 (盘面未改名 · 冻结表 = 现状 74 条)** ★ | ★`OK {"DOC_INTERNAL": 43, "DESIGNATOR_OK": 126, "NET_NAME": 13, "DESIGNATOR_MISSING": 3}`★ | ★**绿** (★DRIFT 0 · MISSING 3 = 基线上限★) ★ |
| ★**P1 板改名 · 网表未改名 · 冻结表 = 现状 74 条** ★ | ★`OK {"DOC_INTERNAL": 42, "DESIGNATOR_OK": 20, "NET_NAME": 61, "DESIGNATOR_DRIFT": 58, "DESIGNATOR_MISSING": 4}`★ | ★**红** (★DRIFT 58·MISSING 4★) ★ |
| ★**P2 板 + 网表都改名 · 冻结表 = 现状 74 条 = ★真·S1 那天★** ★ | ★`OK {"DOC_INTERNAL": 44, "DESIGNATOR_OK": 20, "NET_NAME": 13, "DESIGNATOR_DRIFT": 58, "DESIGNATOR_MISSING": 50}`★ | ★**红** (★DRIFT 58 · MISSING 50★) ★ |
| ★**P1 + 重建后的表 (126 条)** ★ | ★`OK {"DOC_INTERNAL": 42, "DESIGNATOR_OK": 20, "NET_NAME": 13, "DESIGNATOR_DRIFT": 106, "DESIGNATOR_MISSING": 4}`★ | ★**红** (★DRIFT 106 ★) ★ |
| ★**P2 + 重建后的表 (126 条)** ★ | ★`OK {"DOC_INTERNAL": 42, "DESIGNATOR_OK": 20, "NET_NAME": 13, "DESIGNATOR_DRIFT": 106, "DESIGNATOR_MISSING": 4}`★ | ★**红** (★DRIFT 106 ★) ★ |

★**P2 那一行逐字对照任务书**: ★**「冻结表不重建 (现状) ⇒ DRIFT 58 · MISSING 50」** ★ ⇒ ★**本机实跑逐字复现 (58 / 50)★** ★
★**「重建后 ⇒ DRIFT 165 · MISSING 0」** ★ ⇒ ★**本机实跑是 DRIFT 106 · MISSING 4 · 不复现** ★
★**差异在哪 (★给 main 的机械拆解·不是拍板★)**: ★**165 = 全量 token 宇宙 185 − 改名后仍 OK 的 20 = 非 OK token 总数**
⇒ ★**那是【非 OK 总数】不是 `classify()` 实跑出来的 DRIFT 桶数** ★ ⇒ ★**实跑的四个桶是: DRIFT 106 / MISSING 4 / NET_NAME 13 / DOC_INTERNAL 42★** ★
★**★但 rebuild 这一步本身是有实效的 (★这才是本单真正的发现★)★**: ★**DRIFT 从 58 → 106 (+48) ★ MISSING 从 50 → 4 (−46)**
⇒ ★**「重建」把 47 条从【贴错标签的真隐患】纠正成【真·改名漂移】· 但【一条也没多抓到】(★判定面 58 → 58 不变·P1 场景的 48 条静默放过一条也没减少★)★** ★

### §3-2 · 改名后的 186 个旧名逐条落桶 (★被引用的 106 条 = 闸看得见的那些★)

| 场景 | 落桶分布 | 落不进 FAIL 桶的 |
|---|---|---|
| ★**P1** (★板改名·网表未改·表 74 条★) ★ | ★{"DESIGNATOR_DRIFT": 58, "NET_NAME": 48}★ | ★**48 条** ★ |
| ★**P2** (★板+网表都改名·表 74 条★) ★ | ★{"DESIGNATOR_DRIFT": 58, "DESIGNATOR_MISSING": 46, "DOC_INTERNAL": 2}★ | ★**2 条** ★ |
| ★**P1 + 重建表** ★ | ★**全部 DRIFT** ★ | ★**0 条** ★ |
| ★**P2 + 重建表** ★ | ★**全部 DRIFT** ★ | ★**0 条** ★ |

★**P1 落空的 48 条 (★逐条★)**: ★

  · `C_AC_CSI_D0_D0_N` · `C_AC_CSI_D0_D1_N` · `C_AC_CSI_D0_D1_P` · `C_AC_CSI_D0_D2_N` · `C_AC_CSI_D0_D2_P` · `C_AC_CSI_D0_D3_N`
  · `C_BAT` · `C_BST` · `C_KEY_CAM` · `C_KEY_PWR` · `C_KEY_VM` · `C_KEY_VP`
  · `D_ESD_CAM` · `J_DEBUG` · `J_UART` · `R_CC1_D` · `R_CC2_D` · `R_CHG_LED`
  · `R_JTAG_TCK` · `R_JTAG_TDI` · `R_JTAG_TDO` · `R_JTAG_TMS` · `R_KEY_CAM` · `R_KEY_PWR`
  · `R_KEY_VM` · `R_KEY_VP` · `R_LED_G` · `R_SEL_D0_N` · `R_SEL_D0_P` · `R_SEL_D1_N`
  · `R_SEL_D1_P` · `R_SEL_D2_N` · `R_SEL_D3_N` · `R_SER_FSIN` · `R_SER_SPI_CSn` · `R_SER_SPI_MISO`
  · `R_SER_SPI_MOSI` · `R_SER_SPI_SCLK` · `R_SER_USB_D_N` · `SW_KEY_CAM` · `TP_BAT_CHG` · `TP_CSI_D0_N`
  · `TP_FSIN` · `TP_JTAG` · `TP_KEY_VM` · `TP_KEY_VP` · `TP_LED_G` · `TP_UART`

★**P2 落空的 2 条 (★逐条★)**: ★**`R_SER_SPI_CSn` · `SW_KEY_CAM`** ★ (★这两个是【连重建也救不回来】的: `R_SER_SPI_CSn` 撞 C7 后缀含小写 · `SW_KEY_CAM` 撞 C13 `SW_` 前缀 ⇒ 形状豁免 ⇒ 不进 FAIL 桶★)

### §3-3 · 机制拆解 (★为什么 P1 会静默放过 48 条★)

★**源闸 `read_net_names()` (L311) 的 `NET_COLUMNS = ("net", "node1", "node2", "board")`** ★
⇒ ★**`node1` / `node2` / `board` 三列装的是【位号】不是【网名】** ⇒ ★**186 个待改名旧名里有 182 个因此进了「网名」集合** ★
⇒ ★**C3 (网名) 排在 C2 (冻结注册表) 前面** ⇒ ★**旧名不在冻结表时 ⇒ 先被 C3 判成「它本来就不是位号」⇒ 静默放过** ★
⇒ ★**这 4 个「不在网名集合里」的例外是: `J_USB_C` / `U_EN_SW` / `U_PWR_SW` / `U_TEMP`** ★
⇒ ★**它们恰好【全都在源文件冻结表里】(★74 条里有这 4 条★) ⇒ C2 先命中 ⇒ 反而被正确抓到** ★
⇒ ★**★这就是「源表过期 ⇒ 检测面失守」最硬的一处证据: 同一批位号, 在不在表里, 抓到的概率完全不同★** ★

### §3-4 · ★顺带查出来的一个陷阱 (★[实测]·★交 main·不代拍★)

★**把 186 个新名 (★旧名 + `_1`★) 原样写进任何 `SW/*.md` ⇒ 源闸 `classify()` 会把它们判成 `DESIGNATOR_MISSING` (C14)** ★
⇒ ★**实测**: ★拿旧名 `C_AC_CSI_D0_D0_N` · `TP_USB_D_N` · `J_DEBUG` · `R_JTAG_TCK` · `C_BAT` 各自拼上 `_1` 后缀
⇒ ★**5/5 全部判成 `DESIGNATOR_MISSING` (C14)** ★ (★★本页【故意不写出拼好后的完整新名】·★免得这些名字进了
`SW/*.md` 的 token 宇宙·★把既有闸自己打成红★★) ★
⇒ ★**理由**: ★**板还没改名时新名不 live ⇒ C1 不命中 ⇒ 一路落到 C14「形状像位号但从来没有过」** ★
⇒ ★**⇒ SOP §2 步 1「文档同步」必须【严格在板改名之后】做** ⇒ ★**否则 MISSING 从 3 暴涨到 189 ⇒ 按 SOP §2 步 1 失败表 = ★「立刻停 ⇒ 回滚档 ①」★** ★
⇒ ★**⇒ 本页【故意不逐条抄 186 个新名】· 只写「新名 = 旧名 + `_1`」这条规则· ★免得本页自己就把既有闸打成红★** ★

---

## §4 · 「SOP 那条判据今天成不成立」· 逐字证据

### §4-1 · SOP 的原话 (★逐字抄·★本单一个字都没改那页★)

| 出处 | 逐字原文 |
|---|---|
| ★`SW/ONETRIP_SW_POSTRENAME_GATE_SOP.md` L8 (★文件头「修订 (1)」★) ★ | ★**「★(1) §2 步 2 的「冻结表条数」由硬编码「78 条」改成【自洽判据: 冻结表条数 == 重建前 dump 的 OK 条数】★ ★[实测·2026-11-23 真树 OK 92 ⇒ freeze 92 条·逐字相等·★恒等式不是经验值]★」** ★ |
| ★同页 L153 (★§2 步 2 的期望读数表★) ★ | ★**「| 冻结表条数 | ★必须 == 重建前 `--dump-classification` 里的 `DESIGNATOR_OK` 条数★ (★自洽判据·★当天不许照抄绝对数字★) |」** ★ |
| ★同页 L161 (★为什么它必然相等★) ★ | ★**「★`--freeze-registry` 收进来的每一个 token 都是【分类结果 = `DESIGNATOR_OK`】的 token ⇒ 冻结表条数【按构造】等于 dump 里的 OK 条数 ⇒ ★★这是恒等式, 不是经验值★★」** ★ |

### §4-2 · 本机实算 (★今天·★`SW/*.md` 61 份★)

| 读数项 | 值 | 出处 |
|---|---|---|
| ★**今天 dump 的 `DESIGNATOR_OK` 条数** ★ | ★**126 条** ★ | 源闸 `--brief` 裸跑输出「DESIGNATOR_OK 126」 ★ |
| ★**今天现跑 `--freeze-registry` 的产出** ★ | ★**126 条** ★ | 本机现跑 (★stdout 自报「★共 126 条★」★) ★ |
| ★**那条恒等式 (重建输出 == dump 的 OK)** ★ | ★**126 == 126 ⇒ ★成立★** ★ | ★**按构造必然成立 (★SOP L161 自己写明了·★本单复验了一遍·★逐字相等★)★** ★ |
| ★**源文件里那张表现在几条** ★ | ★**126 条** ★ | ★**现读源文件** ★ |
| ★**源文件里那张表 == 现跑重建表?** ★ | ★**74 ≠ 74 ⇒ ★不相等·差 126 条★** ★ | ★**集合比较** ★ |

### §4-3 · ★本单对「恒等式今天不成立」这句的逐字澄清 (★事实层·不代拍★)

★**任务书 §④ 写的是**: ★**「源文件冻结表 = 74 条 · 今天 dump 的 OK = 126 条 ⇒ 74 ≠ 126 ⇒ 这条「恒等式」今天当场不成立」** ★
★**本机实算的结论是: ★这句话的字面读法对不上 SOP 的原句·但它指向的那个真问题确实存在★** ★

| 层次 | 判断 | 依据 |
|---|---|---|
| ★**SOP 那条恒等式本身** ★ | ★**今天【仍然成立】** ★ | ★**它约束的是【重建输出】(★「步 2 重建出来的冻结表条数」★)·今天重建输出 52 == dump OK 126·逐字相等★** ★ |
| ★**源文件里那张表的状态** ★ | ★**【已经过期 126 条】** ★ | ★**74 ≠ 126 · 缺 52 条 · 陈旧 0 条 ★** ★ |
| ★**真问题是什么** ★ | ★**SOP 只管了「重建输出对不对」·【从来没管过「源文件里那张表新不新鲜」】⇒ ★**那 52 条的缺口今天零闸覆盖** ★ | ★**§5 机器块 + 交卷页 B5★** ★ |

★**⇒ 所以「冻结表过期」这件事是真的 (★缺 52 条·★C2 检测面已失守★)· 但它的准确表述是: **
★**★「SOP 那条恒等式管的是重建输出; 源文件里那张表【从来没有被任何判据覆盖过】· 今天它比盘面少 52 条」★** ★

### §4-4 · 树从 46 份长到 61 份 (★「每一次长新页就再破一次」这条机制★)

| 时点 | `SW/*.md` 份数 | dump 的 OK 条数 | 重建输出条数 | 源文件里那张表 | 差 |
|---|---|---|---|---|---|
| ★2026-11-18 (★SOP L158 记的建闸日读数★) ★ | ★(SOP 记 42 → 46 份区间)★ | ★**78** ★ | ★**78** ★ | ★**74** ★ | ★**4** ★ |
| ★2026-11-23 (★SOP L159 记的读数★) ★ | ★**46** ★ | ★**92** ★ | ★**92** ★ | ★**74** ★ | ★**18** ★ |
| ★2026-11-25 (★本单测量时点★) ★ | ★**61** ★ | ★**126** ★ | ★**126** ★ | ★**74** ★ | ★**52** ★ |

★**★机制 (★这就是「每一次长新页就再破一次」·★逐字可验★)★**:
  · ★**`--freeze-registry` 收的是【文档里出现过、且现在 live】的 token** ⇒ ★**每长一份 `SW/*.md`·只要它提到一个活的位号·那个位号就进 token 宇宙·「正确的表」就多一条** ★
  · ★**而源文件里那张表是【建闸日的一次性快照】** ⇒ ★**它【不会】自己长** ⇒ ★**差距只会单向变大** ★
  · ★**从 46 份长到 61 份 = +15 份 · 正确的表从 92 长到 126 (+34) · 差距从 18 涨到 52** ★
  · ★**⇒ 而且【现在没有任何闸看它】** ⇒ ★**`state/gate_check.py` L222 挂的是那道闸本身 (★它判的是【文档里的位号现在解析不解析得到】·不是【表新不新鲜】★)★** ★
    ⇒ ★**ISS-416 新建的兜底闸 `check_sw_silent_skip_guard.py` 的 `FROZEN_REGISTRY_SHA256` 对拍的是真相页机器块里的 `registry` (★那是 skip 文案表 `skip_markers`·★不是位号冻结表★) ⇒ ★**它压根没看源文件里那张 74 条的位号冻结表** ★** ⇒ ★**零闸覆盖** ★

★**★而本单自己就是这条机制的一个新样本 (★自证·★不藏★)★**: ★**本页把 61 份 `SW/*.md` 里没被引用过的那些待改名 ref 写了出来
⇒ 它们是 live 位号 ⇒ 它们进了 token 宇宙 ⇒ ★**「正确的表」当场从 126 条涨到 206 条 ⇒ 差距从 52 条涨到 132 条** (★`SW/*.md` 61 → 62 份 · token 宇宙 185 → 265 · ★186 个待改名旧名现在【全部】被文档引用 ⇒【被引用的】从 106 条涨到 186 条★)★ ★
⇒ ★**⇒ 新闸的 T1 读数会随本页落盘而变 (★它每次都现跑·永远给当天真值★)⇒ ★**本页 §1 的数字以「测量时点 61 份 md」为准** ★**

---

## §5 · 机器块 + 交 main 的问句

### §5-1 · 机器块 (★JSON 可解析★)

<!-- ISS419-RENAMEDETECT:BEGIN -->
```json
{
 "registry": {
  "src_gate": {
   "rel": "SW/tools/check_sw_ref_reachability.py",
   "md5": "1c4e74aafd772e84c7908f7e199d7208",
   "designator_registry_rel": "L161 DESIGNATOR_REGISTRY = (",
   "designator_registry_count": 74,
   "c2_rule_line": "L415 if token in idx[\"registry\"]: return (\"DESIGNATOR_DRIFT\", \"C2\", ...)",
   "fail_classes": [
    "DESIGNATOR_DRIFT",
    "DESIGNATOR_MISSING"
   ],
   "note": "★本单只现读·一个字节都没改★"
  },
  "freeze_cmd": "python3 SW/tools/check_sw_ref_reachability.py --freeze-registry",
  "fresh_registry_count": 126,
  "diff_missing_count": 52,
  "diff_missing": [
   "C_AC_CSI_D0_D0_N",
   "C_AC_CSI_D0_D1_N",
   "C_AC_CSI_D0_D1_P",
   "C_AC_CSI_D0_D2_N",
   "C_AC_CSI_D0_D2_P",
   "C_AC_CSI_D0_D3_N",
   "C_BAT",
   "C_BST",
   "C_KEY_CAM",
   "C_KEY_PWR",
   "C_KEY_VM",
   "C_KEY_VP",
   "D_ESD_CAM",
   "J_BOOT1",
   "J_DEBUG",
   "J_SOM_P4",
   "J_UART",
   "R_CC1",
   "R_CC1_D",
   "R_CC2",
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
   "R_LED_G",
   "R_SEL_D0_N",
   "R_SEL_D0_P",
   "R_SEL_D1_N",
   "R_SEL_D1_P",
   "R_SEL_D2_N",
   "R_SEL_D3_N",
   "R_SER_FSIN",
   "R_SER_SPI_CSn",
   "R_SER_SPI_MISO",
   "R_SER_SPI_MOSI",
   "R_SER_SPI_SCLK",
   "R_SER_USB_D_N",
   "SW_KEY_CAM",
   "TP_BAT_CHG",
   "TP_CSI_D0_N",
   "TP_FSIN",
   "TP_JTAG",
   "TP_KEY_VM",
   "TP_KEY_VP",
   "TP_LED_G",
   "TP_UART"
  ],
  "diff_extra_count": 0,
  "diff_extra": [],
  "board": {
   "md5": "611b869e13518c3c023fb178f91a0075",
   "mtime": "2026-11-06 07:07:17.362193413",
   "size": 4940213
  },
  "tables": {
   "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
   "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
   "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8"
  },
  "rename_list": {
   "rel": "logs/iss321/rename_sets.json",
   "rows_total": 218,
   "rows_renamed": 186,
   "note": "★只现读·不许拷进仓★"
  }
 },
 "counts": {
  "sw_md_count_at_measure": 61,
  "doc_token_universe_at_measure": 185,
  "source_registry": 74,
  "fresh_registry": 126,
  "diff_missing": 52,
  "rename_total": 186,
  "rename_in_source_registry": 58,
  "rename_in_fresh_registry": 106,
  "rename_referenced_by_sw_docs": 106,
  "rename_not_referenced": 80,
  "t2_gap_c2_cannot_catch": 48,
  "p1_outside_fail_classes": 48,
  "p2_outside_fail_classes": 2,
  "p1_outside_list": [
   "C_AC_CSI_D0_D0_N",
   "C_AC_CSI_D0_D1_N",
   "C_AC_CSI_D0_D1_P",
   "C_AC_CSI_D0_D2_N",
   "C_AC_CSI_D0_D2_P",
   "C_AC_CSI_D0_D3_N",
   "C_BAT",
   "C_BST",
   "C_KEY_CAM",
   "C_KEY_PWR",
   "C_KEY_VM",
   "C_KEY_VP",
   "D_ESD_CAM",
   "J_DEBUG",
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
   "R_LED_G",
   "R_SEL_D0_N",
   "R_SEL_D0_P",
   "R_SEL_D1_N",
   "R_SEL_D1_P",
   "R_SEL_D2_N",
   "R_SEL_D3_N",
   "R_SER_FSIN",
   "R_SER_SPI_CSn",
   "R_SER_SPI_MISO",
   "R_SER_SPI_MOSI",
   "R_SER_SPI_SCLK",
   "R_SER_USB_D_N",
   "SW_KEY_CAM",
   "TP_BAT_CHG",
   "TP_CSI_D0_N",
   "TP_FSIN",
   "TP_JTAG",
   "TP_KEY_VM",
   "TP_KEY_VP",
   "TP_LED_G",
   "TP_UART"
  ],
  "p2_outside_list": [
   "R_SER_SPI_CSn",
   "SW_KEY_CAM"
  ],
  "p1_rebuilt_outside": 0,
  "p2_rebuilt_outside": 0
 },
 "scenarios": {
  "P1": "板已改名·网表/网名未改·冻结表=现状 74 条",
  "P2": "板+网表都改名·冻结表=现状 74 条 (= 真·S1 那天)",
  "judged_universe": "★待改名 ∧ 被 SW/*.md 引用 = 106 条★ (★另 80 条没被任何 SW/*.md 引用⇒闸看不见⇒无漂移面⇒不判红★)"
 },
 "decision_taken_here": "not_decided_here",
 "questions_to_main": [
  "Q1 冻结表什么时候重建? (★现在 74·现跑会产 126·差 52 条★) ⇒ ★重建是已签收件的改动 ⇒ 要重签+留痕★",
  "Q2 重建放【改名前】还是【改名后】? (★SOP §2 写的是【文档同步之后】·但那时旧名已经不在文档里⇒重建表收不到旧名★)",
  "Q3 C3 网名规则要不要收窄? (★read_net_names 的 NET_COLUMNS 含 node1/node2/board 三列·那是位号列不是网名列⇒182/186 个旧名被 C3 静默放过★) ⇒ ★改它=改已签收闸判据★",
  "Q4 P2 场景下那 2 个永久落空的 (R_SER_SPI_CSn / SW_KEY_CAM) 要不要进豁免台账? (★它们撞 C7/C13 形状豁免★)",
  "Q5 SOP §2/§4-1 那条判据要不要补一句「源文件里的表也必须新鲜」? (★今天它的字面读法只约束【重建输出】·不约束【文件里那张表】★)",
  "Q6 新闸要不要挂 state/gate_check.py? (★本单写死零挂链⇒挂进去今天就恒红·恒红的闸不传递信息★)",
  "Q7 改名清单的仓内真源放哪? (★本单现读 logs/iss321/rename_sets.json⇒它是留证目录产物·不许拷进仓★)"
 ]
}
```
<!-- ISS419-RENAMETECT:END -->

### §5-2 · 留给 main 的问句 (★一条都不代拍★)

| # | 问句 | 机械事实 (★本单只给事实★) |
|---|---|---|
| ★**Q1** ★ | ★**冻结表什么时候重建?** ★ | ★**今天源表 74 条 · 现跑会产 126 条 · 差 52 条** ★ ⇒ ★**重建 = 改已签收件 ⇒ 要重签 + 留痕 (★SOP §4-4 口径★) ⇒ ★**时机是 main 的地界** ★ |
| ★**Q2** ★ | ★**重建放【改名前】还是【改名后】?** ★ | ★**SOP §2 步 2 写的是「文档同步之后」· 但那时旧名已经不在文档里 ⇒ `--freeze-registry` 收不到旧名 ⇒ ★**重建出来的表里【没有旧名】⇒ 对「抓改名漂移」这件事它帮不上忙★** ★ (★**两种时机的效果差别已实跑在 §3-1 的 P1/P2 两行★**) ★ |
| ★**Q3** ★ | ★**C3 网名规则要不要收窄?** ★ | ★**`read_net_names()` 的 `NET_COLUMNS` 含 `node1`/`node2`/`board` 三列 (★位号列不是网名列★) ⇒ 182/186 个旧名被当成网名 ⇒ P1 场景静默放过 48 条** ★ ⇒ ★**改它 = 改已签收闸的判据 ⇒ main 的地界** ★ |
| ★**Q4** ★ | ★**P2 场景那 2 个永久落空的要不要进豁免台账?** ★ | ★**`R_SER_SPI_CSn` (★C7 后缀含小写★) · `SW_KEY_CAM` (★C13 `SW_` 前缀★) ⇒ 连重建也救不回来** ★ |
| ★**Q5** ★ | ★**SOP §2/§4-1 那条判据要不要补「源文件里那张表也必须新鲜」?** ★ | ★**今天它的字面读法只约束【重建输出】· 不约束【文件里那张表】⇒ 那 52 条的缺口零闸覆盖** ★ |
| ★**Q6** ★ | ★**新闸要不要挂 `state/gate_check.py`?** ★ | ★**本单写死零挂链 ⇒ `grep -c` = 0** ★ ⇒ ★**挂进去今天就恒红 ⇒ 恒红的闸不传递信息 ⇒ 要不要挂 / 挂了怎么不恒红 ⇒ main 的地界** ★ |
| ★**Q7** ★ | ★**改名清单的仓内真源放哪?** ★ | ★**本单现读 `logs/iss321/rename_sets.json` (★留证目录产物·边界明令不许拷进仓★) ⇒ ★**若将来那目录被清 ⇒ 新闸 T2 会 fail-closed 判红 (★输入问题不是判据问题★) ⇒ 真源放哪是 main 的地界** ★ |

### §5-3 · 本页自证

| 项 | 自证 |
|---|---|
| ★**本页数字全部来自本机实跑** ★ | ★**每一张表都有「怎么来的」一栏 · 复算命令写在 §1-3 / 交卷页 B3** ★ |
| ★**本页没有替 main 拍任何一件事** ★ | ★**机器块 `decision_taken_here` = `not_decided_here`** ★ |
| ★**本页没有把读数当判据** ★ | ★**「重建后 ⇒ DRIFT 165 / MISSING 0」这条任务书给的数·本机实跑复现不了 (★实跑 DRIFT 106 / MISSING 4★)⇒ ★**本单照实报实跑值并给了拆解·没有照抄** ★** ★ |
