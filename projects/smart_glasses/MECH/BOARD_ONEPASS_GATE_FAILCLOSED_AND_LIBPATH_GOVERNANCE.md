# BOARD_ONEPASS · 判决链 fail-closed 化 + 绝对库路径治理 (ISS-421)

> ★**单号**: ISS-421 · ★**派活**: 项目总工 (main / moli) · ★**执笔**: mech-lead (结构总工) · ★**日期**: 2026-11-29
> ★**形态**: ★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸** ★ ⇒ ★**零写板 · 零落表 · 零改既有闸判据 · 零改那 17 个含绝对路径的文件 · 零挂链 · 零外发 · 不代拍 · 不自签 `state/issue_log.yaml`** ★
> ★**证据等级**: `[官网]` = 厂商官网/官方机械图逐字 · `[实测]` = 本机实读/实跑读数 · `[媒体]` = 第三方报道/电商属性页 · `[推算]` = 本机按公式算 · `[0数据]` = 查不到
> ★**本页的每一个数都是本机实读 + 本机实跑出来的, 零抄任何 agent 报告。**

==============================================================================
## §0 · 一句话结论
==============================================================================

★★ **★【一句话】★**
> ★**是 —— MECH 判决链里有 2 道闸在【官方库缺失】时照样报绿: `MECH/check_debug_seat_3d_fit.py` 与 `MECH/check_debug_seat_rework_spec.py` (本机实跑: 库在 rc=0 末行 `PASS`, 库不在 rc=0 末行还是 `PASS`)** ★
> ★**⇒ 那 2 张绿灯【不携带任何库信息】⇒ 在没装 KiCad 的机器上是【空头支票】; 而同仓另外 17 道读库的闸在缺库时【全红】⇒ ★【全仓 19 道闸里 2 道假绿 / 17 道 fail-closed】★** ★
> ★**⇒ 绝对库路径: 17 处硬写的 `/home/<user>/kicad/...` 本单【一处没动】(★不是我的地界★), 但本单把【收敛方案 + 代价】和【收敛前/后对照】做成了机器可判的表; ★并且本单自己那道新闸【零新增】绝对路径占用 (走环境变量) ⇒ 治理样板已经有了。** ★

### §0.1 · 本单回答的那一个问题 (★派活书逐字★)

> ★**「MECH 判决链在【库缺失】的时候, 是不是在假装自己判过了? 那 2 道假绿闸 + 17 处硬写的绝对库路径, 现在该怎么处置?」** ★

★ **本单的回答 (一句话)**: ★**是, 在假装 —— 但只有 2 道在假装 (19 道里 2 道); 处置办法本单【出方案 + 出机器可判的清单】, 落不落由 main 签。** ★

### §0.2 · 本页怎么用 (★三条最能省时间的读数★)

| # | 读数 | 数值 |
|---|---|---|
| ★**①** ★ | ★**假绿闸 = 几道 (全仓几道里)** ★ | ★**2 / 19** ★ (`MECH/check_debug_seat_3d_fit.py`, `MECH/check_debug_seat_rework_spec.py`) ★ |
| ★**②** ★ | ★**缺库时【全绿】的闸 = 几道** ★ | ★**2** ★; ★**缺库时全红 (fail-closed) 的 = 17** ★ (★含 2 道基线本来就红的★) ★ |
| ★**③** ★ | ★**19 格对拍表里【库派生】差 = 0 的格数** ★ | ★**14 格库派生 + 1 格派生阈值 = 15 格差 = 0** ★ (★派活书写的是「12 格」, ★本机实测是 14/15 ⇒ §2.3 逐条更正★) ★ |

### §0.3 · 边界自证 (逐条)

| 边界 | 本页/本闸实际做法 | 合规 |
|---|---|---|
| ★**零写板** ★ | ★`HW/PCB/demo_mainboard.kicad_pcb` md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime `2026-11-06 07:07:17` 前后逐字相同 (★新闸 T6 每次跑都自己再核一遍★) ★ | ★**是** ★ |
| ★**零落表** ★ | ★`HW/netlist_v1.csv` / `HW/netlist_v1_pins.csv` / `HW/BOM_v1.csv` 三 md5 前后逐字相同 ★ | ★**是** ★ |
| ★**零改既有闸判据** ★ | ★`MECH/check_debug_seat_3d_fit.py` / `MECH/check_debug_seat_rework_spec.py` / `MECH/check_live_read_capability_closed.py` 一律【只调用 / 只现读】★ | ★**是** ★ |
| ★**零改那 17 个含绝对路径的文件** ★ | ★只报 (§3) + 只出方案 (§3.3) ⇒ ★那 17 个文件本单一个字节都没动 ★ | ★**是** ★ |
| ★**零改既有页面正文** ★ | ★`MECH/BOARD_ONEPASS_LIVE_READ_CAPABILITY.md` 只引用, 不改 ★ | ★**是** ★ |
| ★**零挂链** ★ | ★`state/gate_check.py` 里 0 处引用本单新闸 (★新闸 T0 每次跑自己核一遍★) ★ | ★**是** ★ |
| ★**零外发** ★ | ★零邮件 / 零询价 / 零问询 / 零采购 ★ | ★**是** ★ |
| ★**不代拍** ★ | ★§6 的 7 条问句一条都没代拍; ★机器块 `decision_taken_here` = `not_decided_here` ★ | ★**是** ★ |
| ★**不自签** ★ | ★未写 `state/issue_log.yaml` ★ | ★**是** ★ |
| ★**沙盒只落项目盘** ★ | ★`tmp/iss421/` + `logs/iss421/`; ★零系统 `/tmp` 写入 ★ | ★**是** ★ |
| ★**只写本任务允许的文件** ★ | ★只新建 2 个文件 (本页 + 新闸) + 只追加 `state/fragments/mech.yaml` + 本交卷页 ★ | ★**是** ★ |

### §0.4 · ★【本机实测推翻的一条前提 (★本单最重要的一条更正★)】★

★ **`MECH/check_debug_seat_rework_spec.py` L119 的注释逐字写**:
> `# ★官方 1×4 THT 铜箔 X 宽 (★闸从官方 .kicad_mod 实算·★拿不到时退化为页内声明值★)★`

★ **本机 AST 实扫: 该文件里 `.kicad_mod` 这个字符串只出现在这一行注释里, ★代码里一个都没有 ★**
```python
>>> grep -c "kicad_mod" MECH/check_debug_seat_rework_spec.py
1
>>> [n.value for n in ast.walk(ast.parse(open("MECH/check_debug_seat_rework_spec.py").read()))
...  if isinstance(n, ast.Constant) and isinstance(n.value,str) and ".kicad_mod" in n.value]
[]
```
★ **⇒ 那句注释描述的「从官方 .kicad_mod 实算·拿不到时退化为页内声明值」是【不成立的】: 闸实际用的是写死常量 `OFFICIAL_DEBUG_COPPER_X = 4.8100` (L120) / `OFFICIAL_COPPER_Y = 1.0000` (L122) / L579 的字面量 `2.2700`; ★【压根没有「退化」这条路, 因为压根没有现读这条路】★** ★
★★ **⇒ 这不是「注释没跟上」的小事: 它【恰好是那道假绿闸之所以能假绿的原因】—— 闸的作者以为它有现读兜底, 实际没有 ⇒ 库缺失时它照绿不误。★** ★

★ **第二条更正 (★顺带把 `MECH/check_debug_seat_3d_fit.py` 的机制钉死★)**:
```python
>>> [n.id for n in ast.walk(ast.parse(open("MECH/check_debug_seat_3d_fit.py").read()))
...  if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)].count("KICAD_LIB")
0
>>> [n.id for n in ast.walk(ast.parse(open("MECH/check_debug_seat_3d_fit.py").read()))
...  if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)].count("FOOTPRINT_FILE")
0
```
★ **⇒ `KICAD_LIB` (L98) 与 `FOOTPRINT_FILE` (L99-L102) 【定义了但零引用】⇒ 它连「退化路径」都没写, 只有【食材】没下锅。** ★

==============================================================================
## §1 · 「库缺失 ⇒ 假绿」的全仓逐道闸实测表 (★本单最要紧的一张表★)
==============================================================================

### §1.1 · 口径 (★写死在这, 不许含糊★)

| 项 | 口径 |
|---|---|
| ★**宇宙** ★ | ★**全仓 live `.py` 里【会读 `.kicad_mod】的闸入口 + 判决链本体 4 道闸** ⇒ ★**共 19 道闸** ★ |
| ★**「读取入口」定义** ★ | ★**AST 扫**: 一个路径样的 `.kicad_mod` 字符串常量 (排除 docstring / 报错消息 / 说明文案) ★ |
| ★**T2 实测法 (★差分法★)** ★ | ★**同一道闸跑两遍**: (a) 库【在盘】= 基线 · (b) 库【指向不存在的目录】 ★⇒ ★**两次都绿 ⇒ 假绿★; ★基线绿/缺库红 ⇒ ★**fail-closed ✓**; ★基线就红 ⇒ 与库缺失无关 ★ |
| ★**「只改内存里的源码副本」的实现** ★ | ★读源码 → ★**在内存里**把绝对库根替换成一个不存在的根 → ★写到项目盘 `tmp/iss421/copy_*.py` → `exec` 编译后跑 (★`__file__` 仍指向原文件, cwd 仍是仓根★) ⇒ ★**磁盘上的既有闸一个字节都不动** ★ |
| ★**判红的口径** ★ | ★**两次都绿 = 假绿** (★不是「缺库崩了」就算 fail-closed★) ⇒ ★HW 侧那 2 道闸是「崩得不够干净但判红」, 本单照样算 fail-closed ✓ ★ |
| ★**本闸自己不进 T2 实测宇宙** ★ | ★**防自递归** (★父闸把子闸当被测闸跑, 子闸再跑一遍父闸 ⇒ 无限递归★) ⇒ ★`MECH/check_gate_failclosed_and_libpath.py` 自己【不进 T2】, 但【进 T1 清点】 ★ |

### §1.2 · ★【19 道闸逐道实测表 (★本机实跑, 逐字★)】★

| # | 闸 (读取入口行) | 基线 rc / 末行原文 | ★**缺库 rc / 末行原文**★ | 判定 |
|---|---|---|---|---|
| 1 | `HW/check_fp_libid_truth.py` (L349,505,631,701,1045) | rc=0 · `ALL CHECKS PASS` | ★**rc=1 · `RED: L4`**★ | ★**fail-closed ✓** ★ |
| 2 | `HW/check_fp_truth_baseline.py` (L247,263) | rc=0 · `ALL CHECKS PASS` | ★**rc=1 · `RED: C2`**★ | ★**fail-closed ✓** ★ |
| 3 | `HW/check_fp_truth_coverage_gap.py` (L320) | rc=0 · `ALL CHECKS PASS` | ★**rc=1 · `RED: G4`**★ | ★**fail-closed ✓** ★ |
| 4 | `HW/check_fp_truth_land_swap.py` (L310,328,781) | rc=0 · `ALL CHECKS PASS` | ★**rc=1 · `RED: L4,L5`**★ | ★**fail-closed ✓** ★ |
| 5 | `HW/check_fts_land_drill_same_batch.py` (L99,100) | rc=0 · `✅ 全绿 (★改孔这一条已经进了作业包 §0.2 ③ + 预检清单 …)` | ★**rc=1 · `❌ 有 1 条判据红 (★D1/D2/D3 = 「改孔」这条板侧动作 …)`**★ | ★**fail-closed ✓** ★ |
| 6 | `HW/check_fts_land_drill_same_batch_sbx.py` (L103,104) | rc=0 · `✅ 全绿 (★改孔这条登记在生成器重跑之后仍在页上…)` | ★**rc=1 · `❌ 有 1 条判据红 (★登记在重跑后蒸发 / 页面与生成器不同源 …)`**★ | ★**fail-closed ✓** ★ |
| 7 | `HW/check_jdebug_land_fit.py` (L37) | rc=0 · `GATE GREEN` | ★**rc=1 · stdout 无输出 (stderr 末行 `FileNotFoundError: … __NO_SUCH_LIB_ISS421__ …`)**★ | ★**fail-closed ✓** ★ |
| 8 | `HW/check_juart_land_fit.py` (L34) | rc=0 · `GATE GREEN` | ★**rc=1 · stdout 无输出 (stderr 末行 `FileNotFoundError: … __NO_SUCH_LIB_ISS421__ …`)**★ | ★**fail-closed ✓** ★ |
| 9 | ★**`MECH/check_debug_seat_3d_fit.py` (L100,101)**★ | ★rc=0 · `PASS`★ | ★**rc=0 · `PASS`**★ | ★**★假绿★** ★ |
| 10 | ★**`MECH/check_debug_seat_rework_spec.py` (★零个读取入口★)**★ | ★rc=0 · `PASS`★ | ★**rc=0 · `PASS`**★ | ★**★假绿★** ★ |
| 11 | `MECH/check_jdebug_1p27_clearance.py` (L87,88,701,806) | rc=0 · `合计: 7/7 条判据通过` | ★**rc=1 · 末行 `==================================`**★ | ★**fail-closed ✓** ★ |
| 12 | `MECH/check_jdebug_arrangement_truth.py` (L112,113,114) | rc=0 · `合计: 6/6 条判据通过` | ★**rc=2 · 末行 `  · \`.kicad_mod\` 不在盘: /home/yuewuy…`**★ | ★**fail-closed ✓** ★ |
| 13 | `MECH/check_juart_1p27_clearance.py` (L87,88,89,90) | rc=0 · `RESULT: PASS (9/9 判据通过)` | ★**rc=1 · stdout 无输出**★ | ★**fail-closed ✓** ★ |
| 14 | `MECH/check_live_read_capability_closed.py` (L228,331,353,375,467,535,997,1197,1198) | ★**rc=1 · `FAIL`**★ | ★**rc=1 · `FAIL`**★ | ★**基线红 (与库缺失无关)** ★ |
| 15 | `MECH/check_onepass_s10_fp_swap_impact.py` (L467) | rc=0 · `口径提醒: 一切「实测」= 文件实读 + 脚本实跑; **实物 [实…` | ★**rc=1 · 同一行**★ | ★**fail-closed ✓** ★ |
| 16 | `MECH/check_onepass_s10_led_spec_sync.py` (L238) | rc=0 · `口径提醒: …` | ★**rc=1 · 同一行**★ | ★**fail-closed ✓** ★ |
| 17 | `MECH/check_pad_size_coupling_closed.py` (L62,63,350) | rc=0 · `合计: 8/8 条判据通过` | ★**rc=1 · `合计: 5/8 条判据通过`**★ | ★**fail-closed ✓** ★ |
| 18 | `MECH/check_premise_tier_decision.py` (L282) | ★**rc=1 · `现状: ① T1 四来源不一致 (BOM / 作业包 / 板面 都没…`**★ | ★**rc=1 · 同一行**★ | ★**基线红 (与库缺失无关)** ★ |
| 19 | `SW/tools/check_debug_pin_order_contract.py` (L166) | rc=0 · `ALL CHECKS PASS` | ★**rc=2 · stderr 末行 `AttributeError: 'NoneType' object …`**★ | ★**fail-closed ✓** ★ |

★ **汇总 (★机器算出来的, 不是我数的★)**: ★**假绿 2 道 (§1.2 #9 #10) · fail-closed 15 道 · 基线红 2 道 (与库缺失无关) ⇒ 共 19 道** ★

### §1.3 · ★【那 2 道假绿闸的机制 (★逐字, 给 main 看「为什么它会绿」★)】★

★ **机制 1 (★`MECH/check_debug_seat_3d_fit.py`★)**: ★**「库路径常量定义了但 AST 零引用」** ★
- ★**逐字**: `KICAD_LIB` (L98) 与 `FOOTPRINT_FILE` (L99-L102) 都在, 但 AST `Name` 加载计数 = **0 / 0** ⇒ ★**改指不改它** ⇒ ★**把库指向不存在的目录, 这道闸【连碰都没碰到那个常量】⇒ 照绿 ★**
- ★**后果**: ★**它其实有全部食材 (库路径 + 两个官方库件的文件名), 只是没下锅 ⇒ 要它 fail-closed 其实是【最小改动】 (§4.1) ★**

★ **机制 2 (★`MECH/check_debug_seat_rework_spec.py`★)**: ★**「源码里连一个库路径常量都没有」** ★
- ★**逐字**: ★**该文件里 `.kicad_mod` 只出现在 L119 的注释里** ⇒ 源码里【没有库路径常量】、★【没有读取入口】⇒ ★**无从把库指向不存在目录 ⇒ 天然绿** ★
- ★**后果**: ★**它的绿灯【从第一天起就没打算接库】⇒ 要它 fail-closed = 【先给它一条库路径 + 一个前置检查】 (§4.2) ★**

★ **机制 3 (★那 2 道基线红的, 顺带记一下★)**: `MECH/check_live_read_capability_closed.py` (★ISS-418 那道体检闸★) 与 `MECH/check_premise_tier_decision.py` ★**基线就红 ⇒ 它们的红跟库在不在无关 ⇒ 不算假绿** ★

### §1.4 · ★【这张表能回答的三个问题】★

| 问题 | 答案 |
|---|---|
| ★**「今天的绿灯换个机器就变成红灯」这个说法成立吗? ★** | ★**成立, 但要改一个字: 【不是全仓都变红, 是【HW 侧那 17 道读库的闸变红, MECH 侧那 2 道照绿】⇒ 也就是说换机器之后, 【MECH 判决链那 2 张绿灯是【唯一不变色】的 ⇒ 它们恰恰是最不可信的 2 张】★** ★ |
| ★**「假绿」是这 2 道闸独有的问题吗? ★** | ★**不是 —— 它是【全体闸的通病, 只是这 2 道没被治好】: 19 道里 17 道已经是 fail-closed (★它们把「读不到」当判红★), 这 2 道是【少数派】★** ★ |
| ★**假绿能修吗? 代价多大? ★** | ★**能, 而且是【最小改动】: 两道闸各加一段 6 行的【前置检查】(§4) ⇒ 不动任何判据、不动任何写死值 ⇒ 【不动已签收件的判据, 只动「入口的前置条件」】⇒ ★**但仍属「改已签收件」⇒ 要 main 签 + 留痕 (★那是 main 的地界★)★** ★ |

==============================================================================
## §2 · 「写死值 == 现读值」19 格对拍表 (★本单对 Q1 的执行件★)
==============================================================================

### §2.1 · 19 格逐格表 (★本机实跑, 现读值由【两个独立读源】交叉复核★)

| # | 格 | 写死值 | ★**现读实算值**★ | 差 | 判定 |
|---|---|---|---|---|---|
| C01 | `official[J_DEBUG].copper.x` (3d_fit L683) | 4.81 | ★**4.81**★ | ★**0.0**★ | ★**差 = 0** ★ |
| C02 | `official[J_DEBUG].copper.y` (3d_fit L683) | 1.0 | ★**1.0**★ | ★**0.0**★ | ★**差 = 0** ★ |
| C03 | `official[J_UART].copper.x` (3d_fit L686) | 2.27 | ★**2.27**★ | ★**0.0**★ | ★**差 = 0** ★ |
| C04 | `official[J_UART].copper.y` (3d_fit L686) | 1.0 | ★**1.0**★ | ★**0.0**★ | ★**差 = 0** ★ |
| C05 | `want_cover = (value - 4.81) / 2` (3d_fit L491) | 4.81 | ★**4.81**★ | ★**0.0**★ | ★**差 = 0** ★ |
| C06 | `mc = (v - 4.81) / 2` (3d_fit L746) | 4.81 | ★**4.81**★ | ★**0.0**★ | ★**差 = 0** ★ |
| C07 | `protrusion_per_side = (4.81 - v) / 2` (3d_fit L753) | 4.81 | ★**4.81**★ | ★**0.0**★ | ★**差 = 0** ★ |
| C08 | `DEBUG_CLEAR_X[2]` (3d_fit L108) | 4.81 | ★**4.81**★ | ★**0.0**★ | ★**差 = 0** ★ |
| C09 | `DEBUG_CLEAR_X[0]` (3d_fit L108) | 1.775 | n/a (非库派生 · 设计档位) | n/a | ★**显式标注, 非留空** ★ |
| C10 | `DEBUG_CLEAR_X[1]` (3d_fit L108) | 4.085 | n/a (非库派生 · 设计档位) | n/a | ★**显式标注, 非留空** ★ |
| C11 | `OFFICIAL_DEBUG_COPPER_X` (rework_spec L120) | 4.81 | ★**4.81**★ | ★**0.0**★ | ★**差 = 0** ★ |
| C12 | `OFFICIAL_COPPER_Y` (rework_spec L122) | 1.0 | ★**1.0**★ | ★**0.0**★ | ★**差 = 0** ★ |
| C13 | `copper = … else 2.2700` (rework_spec L579) | 2.27 | ★**2.27**★ | ★**0.0**★ | ★**差 = 0** ★ |
| C14 | `TIER_VALUES[2]` (rework_spec L116) | 4.81 | ★**4.81**★ | ★**0.0**★ | ★**差 = 0** ★ |
| C15 | `TIER_VALUES[0]` (rework_spec L116) | 1.775 | n/a (非库派生 · 设计档位) | n/a | ★**显式标注, 非留空** ★ |
| C16 | `REQUIRED_CLEAR_X = 铜箔 + 2×(CRIT+TOL)` (rework_spec L118) | 6.61 | ★**6.61**★ | ★**0.0**★ | ★**差 = 0** ★ (★派生阈值: 现读重算 4.81 + 2×(0.6+0.3)★) ★ |
| C17 | `w0` 交叉校验字面量 (juart_land_fit L815) | 1.0 | ★**1.0**★ | ★**0.0**★ | ★**差 = 0** ★ |
| C18 | `w90` 交叉校验字面量 (juart_land_fit L815) | 2.27 | ★**2.27**★ | ★**0.0**★ | ★**差 = 0** ★ |
| C19 | ★J_DEBUG 闸无「铜箔包络字面量交叉校验」⇒ 覆盖缺口行★ (jdebug_land_fit) | (无写死常量) | ★**4.81**★ | n/a | ★**覆盖缺口: 现读值仍给出** ★ |

★ **现读读源 (★两个, 必须逐字一致, 不一致就判红★)**:
- ★**A** = `MECH/check_pad_size_coupling_closed.py::parse_mod` (★仓里【被调用着】的解析器★) ★
- ★**B** = `MECH/check_debug_seat_3d_fit.py::parse_footprint_copper` (★★**ISS-421 给它补了真实调用点 ⇒ 它不再是死代码 ★★★) ★
- ★**口径**: `copper_x = (max_y − min_y) + max_pad_w` (针排沿封装局部 Y, 摆成板上 X 向直排 = rot 90) · `copper_y = max_pad_h` ★
- ★**现读真值来源**: ★**官方真库盘上件** `/home/yuewuya/kicad/AppDir/share/kicad/footprints/Connector_PinHeader_1.27mm.pretty/{PinHeader_1x04_P1.27mm_Vertical,PinHeader_1x02_P1.27mm_Vertical}.kicad_mod` ★

### §2.2 · ★【结论 (★回答 ISS-418 交回的 Q1★)】★

> ★**「写死值 == 现读值」这条对拍闸, 本单已经落地成机器判据 (T4): ★今后任何人改了 4.81 / 2.27 / 6.61 其中任何一个, 这道闸立刻判红并点名是哪一格。** ★
> ★**⇒ ISS-418 Q1 的执行项 (main 已裁: 【保留写死值 + 加一条对拍闸】) ⇒ 本单【已执行】。** ★

★ **对照 ISS-418 的结论: ★差仍然是 0, 一位不差 ⇒ 【写死值没被任何人动过】★** ★

### §2.3 · ★【更正: 派活书说的「12 格库派生」, 本机实测是 14 格 (+1 派生阈值)】★

| 口径 | 派活书写的 | ★**本机实测**★ |
|---|---|---|
| 格数 | 19 格 | ★**19 格** ✓ 一致 ★ |
| ★**库派生格 (必须差 = 0)** ★ | ★**12 格**★ | ★**14 格** (C01-C08, C11-C14, C17, C18) ★ |
| ★**派生阈值格 (重算一致)** ★ | (未单列) ★ | ★**1 格** (C16) ★ |
| ★**设计档位格 (非库派生, 显式标注)** ★ | (未单列) ★ | ★**3 格** (C09, C10, C15) ★ |
| ★**覆盖缺口行** ★ | (未单列) ★ | ★**1 格** (C19) ★ |
| ★**合计** ★ | 19 | ★**14 + 1 + 3 + 1 = 19** ✓ ★ |

★ **⇒ 「差 = 0」的格数 = 15 (14 库派生 + 1 派生阈值); ★派活单的「12 格」与本机实测的 14 格不符 (★差 2 格 = C17/C18, 它们在 `HW/check_juart_land_fit.py` 里★) ⇒ ★【结论方向不变: 库派生格【全部差 = 0】, 写死值没被动过】★** ★

==============================================================================
## §3 · 绝对库路径 17 处清单 + 收敛三方案 (★本单只报不动★)
==============================================================================

### §3.1 · 17 处清单 (★本机 AST/正则实扫, 逐条逐字★)

★ **库根**: `/home/yuewuya/kicad/AppDir/share/kicad/footprints` (★**本机 home 下的路径**★)
★ **口径**: ★**扫全仓 live `.py` 里【机器相关的绝对路径】(★含 `/home/<user>/` 或 `/Users/<user>/` 前缀★) ⇒ ★**17 处, 分布在 17 个文件** ★ (★`/usr/share/...` 这种系统路径不算治理对象★)

| # | 文件 | 行 | 常量 | 形态 |
|---|---|---|---|---|
| 1 | `HW/check_fp_libid_truth.py` | L112 | `LIBROOT_DEFAULT` | 库根 |
| 2 | `HW/check_fp_truth_baseline.py` | L77 | `LIBROOT_DEFAULT` | 库根 |
| 3 | `HW/check_fp_truth_coverage_gap.py` | L83 | `LIBROOT_DEFAULT` | 库根 |
| 4 | `HW/check_fp_truth_land_swap.py` | L84 | `LIBROOT_DEFAULT` | 库根 |
| 5 | `HW/check_fts_land_drill_same_batch.py` | L89 | `lib_dir` (dict 键) | 库根 |
| 6 | `HW/check_fts_land_drill_same_batch_sbx.py` | L100 | `LIB_DIR` (多行拼接) | 库根 |
| 7 | `HW/check_jdebug_land_fit.py` | L35 | `LIBDIR` | 目标库目录 (.pretty) |
| 8 | `HW/check_juart_land_fit.py` | L32 | `LIBDIR` | 目标库目录 (.pretty) |
| 9 | ★`MECH/check_debug_seat_3d_fit.py`★ | ★L98★ | ★`KICAD_LIB`★ | ★目标库目录 (.pretty) ★ |
| 10 | `MECH/check_jdebug_1p27_clearance.py` | L85 | `LIBROOT` | 库根 |
| 11 | `MECH/check_jdebug_arrangement_truth.py` | L110 | `LIBROOT` | 库根 |
| 12 | `MECH/check_juart_1p27_clearance.py` | L84 | `LIBROOT` | 库根 |
| 13 | `MECH/check_live_read_capability_closed.py` | L73 | `LIB_DIR` | 目标库目录 (.pretty) |
| 14 | `MECH/check_onepass_s10_fp_swap_impact.py` | L56 | `LIBROOT` | 库根 |
| 15 | `MECH/check_onepass_s10_led_spec_sync.py` | L62 | `LIBROOT` | 库根 |
| 16 | `MECH/check_pad_size_coupling_closed.py` | L60 | `LIBROOT_DEFAULT` | 库根 |
| 17 | `SW/tools/check_debug_pin_order_contract.py` | L47 | `LAND_DIR` | 目标库目录 (.pretty) |

★ **★本单对这 17 处【不做任何治理】★** (★治理方案是 main 的地界★) ⇒ ★**只报路径 + 只报后果 + 只给方案与代价 (§3.3)** ★
★ **★并且本单【零新增】绝对路径占用**: ★本单新建的闸 `MECH/check_gate_failclosed_and_libpath.py` 【不硬写任何绝对库路径】⇒ 它走 `KICAD_LIB_DIR` 环境变量 + `~/kicad/…` 回退 (★§3.3 方案 B 的活样板★) ⇒ ★**上表仍是 17 条, 没有变成 18 条** ★

### §3.2 · 后果 (★实测, 不是推测★)

★ **① 换机器 ⇒ 17 处全部指空** ⇒ ★**MECH 侧那 2 道闸照绿 (§1.2 #9 #10), HW 侧那 15 道读库的闸变红 ⇒ 【今天的绿灯换个机器就变成红灯, 但【变成红灯的全是那些本来就在认真判的闸】, 剩下那 2 张【颜色不变】的 ⇒ 恰恰是最不该信的那 2 张** ★**
★ **② 库在仓外 (★仓源码区 `.kicad_mod` = 0 个★)** ⇒ ★**仓自己证明不了自己的写死值对不对 ⇒ 只能靠 §2 那条对拍闸 ⇒ 这也是本单把 T4 做成一等判据的理由** ★
★ **③ 现状里已经有 1 处【连自己人都骗】的 (★`check_debug_seat_3d_fit.py` L98★)** ⇒ ★**那处常量【定义了但零引用】⇒ 它给读代码的人一种「我已经接库了」的错觉 ⇒ ★这正是 §4 要修的那 2 道的同一类病** ★

### §3.3 · ★【收敛三方案 (★代价逐条列, ★本单不代拍★)】★

| 方案 | 形态 (★逐字示例★) | ★**代价**★ | ★**收益 / 风险**★ |
|---|---|---|---|
| ★**A · 一条可覆盖常量** ★ | ★`LIBROOT = os.environ.get("KICAD_LIB_ROOT", "/home/yuewuya/kicad/…/footprints")`★ (★默认值还在★) ★ | ★**17 个文件各改 1 行** + ★**17 道闸各跑一遍** (★有 1 道要 57s★) ★ | ★**收益**: 换机器只要设 1 个环境变量 · ★**风险**: ★**默认值仍是绝对路径 ⇒ 没设变量时【静默指空】⇒ 跟现在没区别, 只是多了一个开关** ★ |
| ★**B · 纯环境变量 (★无默认★)** ★ | ★`LIBROOT = os.environ["KICAD_LIB_ROOT"]` (★取不到就抛 ⇒ fail-closed★) ★ | ★**17 个文件各改 1 行 + 全部 19 道闸要重跑 + 仓内/机器上要有一处注入 (CI / .env / 运行脚本)** ★ | ★**收益**: ★**缺变量 = 缺库 = 判红 ⇒ 永远不会出现「静默指空」** ★**风险**: ★**没注入变量 ⇒ 全仓 19 道闸一起红 ⇒ 需要一次性把注入点落进仓 (★这是它的真实门槛, 不是技术难点★)** ★ |
| ★**C · 相对仓根 (★仓内一个指针文件★)** ★ | ★`LIBROOT = open("config/kicad_lib_root.txt").read().strip()`★ (★仓内新增 1 个文件★) ★ | ★**17 个文件各改 1-2 行 + 新增 1 个配置文件 + 19 道闸重跑** ★ | ★**收益**: ★**换机器只要改 1 个文件, 不是 17 个** ★**风险**: ★**官方库本来就不在仓里 ⇒ 仓内那个文件只能记「本机路径」⇒ 换机器还是得改它 ⇒ ★它解决的是「改 1 处」, 不是「不用改」** ★ |

★ **★本单给 main 的机器可判对照 (★不代拍, 只给取舍★)】★**
| 维度 | A | B | C |
|---|---|---|---|
| 改动面 | 17 文件 × 1 行 | 17 文件 × 1 行 | 17 文件 × 1-2 行 + 1 个新文件 |
| 缺变量时的行为 | ★**静默指空 (最坏)**★ | ★**fail-closed (最好)**★ | ★**读不到指针文件 ⇒ 抛异常 ⇒ fail-closed**★ |
| 换机器要改几处 | 1 个环境变量 | 1 个环境变量 | ★**1 个文件**★ |
| 闸重跑次数 | 17 | ★**19 (含那 2 道假绿闸)**★ | 19 |
| ★**本单自身用的形态** ★ | — | ★**B (★`KICAD_LIB_DIR` 环境变量 + `~/` 回退★)** ★ | — |

★ **★⇒ 本单的口径: ★「B 是唯一能保证【缺库即判红」的形态; C 解决【只改 1 处】; A 最省事但把风险原样留着」⇒ ★推荐 B+C 组合 (环境变量优先, 回落到仓根指针文件, 都没有 ⇒ fail-closed) ⇒ ★但落不落、落哪条、谁落, 【本单一条都不代拍, 见 §6 Q3】★** ★

==============================================================================
## §4 · 「2 道假绿闸怎么改才 fail-closed」的逐字改法清单 (★给 main 拿去签重签用★)
==============================================================================

> ★**★本节一个字都没落 (★那两道闸是【已签收件】⇒ 改它们要重签 + 留痕 ⇒ 那是 main 的地界★)★**
> ★**★本节给的是【逐字可粘贴的最小改法】+ 【改完会变成什么样】+ 【风险】★**

### §4.1 · `MECH/check_debug_seat_3d_fit.py` (★它已经有食材, 只差下锅★)

★ **现状逐字**: `KICAD_LIB` (L98) 与 `FOOTPRINT_FILE` (L99-L102) 都在, ★**但 AST 零引用** ★
★ **建议改法 4A (★最小改法, 不动任何判据★)**: ★**在 `main()` 里 `g = Gate(root)` (L1128) 之前插入这一段** ★
```python
    # ★fail-closed: 官方 KiCad 库件必须在盘 (★库缺失 ⇒ 判红, 不给无库信息的绿灯★) ★
    _missing = [os.path.join(KICAD_LIB, FOOTPRINT_FILE[k]) for k in ("J_DEBUG", "J_UART")]
    _missing = [m for m in _missing if not os.path.isfile(m)]
    if _missing:
        print("[FAIL] K0LIB    官方 KiCad 库件不在盘: %s ⇒ 判红 (★fail-closed★)" % "; ".join(_missing))
        return 1
```
★ **改完的效果 (★本单已用「只改内存副本」的同款手法验过机理★)**: ★**库缺失 ⇒ rc=1 + 末行是 `[FAIL] K0LIB …` ⇒ §1.2 #9 那张假绿变 fail-closed ✓; 库在盘 ⇒ 这段【什么都不做】⇒ ★**基线 rc 仍是 0 / 末行仍是 `PASS` ⇒ 不会打断任何既有绿** ★**
★ **风险**: ★**低 (★只加前置条件, 不改任何判据公式、不改任何写死值★) ★**; ★**代价: 属于「改已签收件」⇒ 要 main 签 + 留痕 ★**

★ **建议改法 4B (★更彻底, 但【改判据】⇒ 风险更大★)**: ★**把 `official[]` 里的铜箔值 (L683/L686) 改成现读** ⇒ ★**现成的调用点已经有了 (★§5: `parse_footprint_copper()` 就是现读入口★) ★**
- ★**收益**: ★**那 4 格写死值从此【不再是「对但没人核对过」, 而是【每次现读】⇒ §2 那条对拍闸就变成【双保险】** ★**
- ★**风险**: ★**改判据 ⇒ 读数会随本机 KiCad 版本变 ⇒ ★这正是 main 在 ISS-418 Q1 里【已经裁过「不改成每次现读」】的那条 ⇒ ★本单【不重复主张 4B】, 只把它列出来供 main 连同 Q1 一起看** ★**

### §4.2 · `MECH/check_debug_seat_rework_spec.py` (★它连食材都没有★)

★ **现状逐字**: ★**该文件里 `.kicad_mod` 只出现在 L119 的注释里; 代码里没有库路径常量, 没有读取入口** ★
★ **建议改法 4C (★先给食材, 再下锅★)**: ★**① 在常量区 (★L122 之后★) 插入** ★
```python
# ★官方 KiCad 库根 (★可被 KICAD_LIB_ROOT 覆盖; 换机器不用改源码★) ★
KICAD_LIB_ROOT = os.environ.get("KICAD_LIB_ROOT") or os.path.join(
    os.path.expanduser("~"), "kicad", "AppDir", "share", "kicad", "footprints")
KICAD_LIB = os.path.join(KICAD_LIB_ROOT, "Connector_PinHeader_1.27mm.pretty")
OFFICIAL_FOOTPRINT_FILE = {
    "J_DEBUG": "PinHeader_1x04_P1.27mm_Vertical.kicad_mod",
    "J_UART": "PinHeader_1x02_P1.27mm_Vertical.kicad_mod",
}
```
★ **② 在 `main()` 里 `g = Gate(root)` (L938) 之前插入** ★
```python
    # ★fail-closed: 官方 KiCad 库件必须在盘 (★库缺失 ⇒ 判红, 不给无库信息的绿灯★) ★
    _missing = [os.path.join(KICAD_LIB, OFFICIAL_FOOTPRINT_FILE[k]) for k in ("J_DEBUG", "J_UART")]
    _missing = [m for m in _missing if not os.path.isfile(m)]
    if _missing:
        print("[FAIL] K0LIB    官方 KiCad 库件不在盘: %s ⇒ 判红 (★fail-closed★)" % "; ".join(_missing))
        return 1
```
★ **③ 把 L119 那条注释订正 (★它现在写的是假话★)****
- ★**现注释逐字**: `# ★官方 1×4 THT 铜箔 X 宽 (★闸从官方 .kicad_mod 实算·★拿不到时退化为页内声明值★)★` ★
- ★**订正后二选一 (★由 main 拍★)**: (a) ★**改成「写死值, 现读未接 (★接了之后才有退化路径★)」** ★ 或 (b) ★**照 4B 把 L120/L122/L579 改成现读, 那这条注释才成立** ★
★ **风险**: ★**中 (★新增了 2 个常量 + 1 段前置检查 + 1 条注释订正; ★【但它同时把「这个闸现在到底读不读库」这件事写清楚了】★)** ★

### §4.3 · ★【改法对照表 (★给 main 一眼看完★)】★

| 闸 | 现状机制 | ★**建议**★ | 改动的性质 | ★**改完 §1.2 那行会变成**★ |
|---|---|---|---|---|
| `MECH/check_debug_seat_3d_fit.py` | 库路径常量零引用 | ★**4A** (★前置检查, 5 行★) ★ | ★**只加前置条件, 不动判据** ★ | ★**假绿 ⇒ fail-closed ✓** ★ |
| `MECH/check_debug_seat_rework_spec.py` | 源码里没有库路径 | ★**4C** (★2 常量 + 5 行前置检查 + 1 条注释订正★) ★ | ★**新增前置条件 + 订正一条假注释** ★ | ★**假绿 ⇒ fail-closed ✓** ★ |
| (可选, 更彻底) 两者 | — | ★**4B** (★把铜箔值改成现读★) ★ | ★**★改判据 ⇒ 要重签 + 要连同 ISS-418 Q1 一起拍★** ★ | ★**差 = 0 的对拍闸变成双保险** ★ |

==============================================================================
## §5 · 死函数 `parse_footprint_copper()` 的接法 (★main 的 Q2 执行件★)
==============================================================================

★ **main 在 ISS-418 Q2 裁的**: ★**「留着, 但不许继续零调用 ⇒ 改做: 给它补一个真实的调用点 (★在你自己新建的闸里调用它★) ⇒ 并用闸证明它读的数与写死值逐位相同」** ★
★ **⇒ 本单已执行, 逐字如下** ★

| 项 | 内容 |
|---|---|
| ★**函数真身** ★ | ★`MECH/check_debug_seat_3d_fit.py` L187 `parse_footprint_copper(path)` ★ |
| ★**本单给的真实调用点** ★ | ★`MECH/check_gate_failclosed_and_libpath.py` L653 `b = nsB["parse_footprint_copper"](path)` (★在 `live_oracle()` 里★) ★ |
| ★**调用点数量** ★ | ★**2 处** (★J_DEBUG 与 J_UART 两个官方真 footprint 各调一次★) ⇒ ★**调用点数 0 ⇒ 2** ★ |
| ★**怎么被加载** ★ | ★**只 exec 源码进隔离 namespace** (★`load_module_ns()`, 且先查 import 期副作用★) ⇒ ★**不改那两道闸, 不 import 它们, 只是调用它们的一个函数** ★ |
| ★**读数核对** ★ | ★**读源 B (`parse_footprint_copper`) 的读数必须与读源 A (`parse_mod`) 逐位相同, 不一致 ⇒ T4 判红** ★ |
| ★**核对结果 (本机实跑)** ★ | ★**J_DEBUG: copper_x = 4.81 / copper_y = 1.0 · J_UART: copper_x = 2.27 / copper_y = 1.0** ★ ⇒ ★**与写死值逐位相同 (C01-C04 差 = 0.0)** ★ |
| ★**闸怎么证** ★ | ★**T4**: 现读值任一为 `None` ⇒ 判红; ★**读源 A/B 不一致 ⇒ 判红**; ★**写死值与现读值差 ≠ 0 ⇒ 判红并点名是哪一格** ★ |
| ★**反向用例** ★ | ★**R2 (4.81⇒4.82) 与 R3 (2.27⇒2.28) ⇒ T4 判红** (★这两条是 ISS-418 R4 的复现★) ★ |

★ **⇒ 「它能用且读数准」这件事, 现在【不再是没人验证的读数】⇒ 它被 §2 那 19 格对拍表【逐格盯着】。** ★
★ **⇒ 并且它现在【是一个现成的调用点】⇒ §4 的改法 4B (把写死值改成现读) 如果 main 拍, ★落的时候直接接它, 不用另找入口** ★**

==============================================================================
## §6 · 留给 main 的问句 (★一条都不代拍★)
==============================================================================

★**Q1 · 「那 2 道假绿闸 (§1.2 #9 #10) 要不要现在就改成 fail-closed? 改法 4A / 4C / 4B 选哪个?」**
★**本单只给: 机制 (§1.3) + 逐字改法 (§4) + 代价 (§4.3)。**
★**落不落 / 选哪个 / 什么时候落 (★改已签收件 ⇒ 要重签 + 留痕★), 请 main 拍。**

★**Q2 · 「`MECH/check_debug_seat_rework_spec.py` L119 那条注释 (宣称『闸从官方 .kicad_mod 实算·拿不到时退化为页内声明值』) 怎么订正?」**
★**本单已实测: 那句话【不成立】(该文件里 `.kicad_mod` 只出现在这行注释里)。**
★**是改成『写死值, 现读未接』, 还是照 4B 把现读接上, 请 main 拍。**

★**Q3 · 「17 处绝对库路径 (§3.1) 怎么收敛? A (可覆盖常量) / B (纯环境变量) / C (仓根指针文件) / B+C 组合?」**
★**本单只给: 清单 (§3.1) + 后果 (§3.2) + 三方案的代价与风险 (§3.3) + 机器可判对照表。**
★**本单【一处都没改那 17 个文件】。选哪条、谁落、分几步落, 请 main 拍。**

★**Q4 · 「本单新建的闸 `MECH/check_gate_failclosed_and_libpath.py` 挂不挂 `state/gate_check.py`?」**
★**本单写死零挂链 (`grep -c` = 0, ★新闸 T0 每次跑自己核一遍★)。**
★**它今天为什么是红的: ★T3 点名了 2 道假绿闸 ⇒ 那是【现状】, 不是【闸自己变宽容】★ ⇒ ★它转绿的条件是【那 2 道闸被修掉】(★等 Q1 的裁决落地★)★。**
★**挂不挂 / 挂到哪一档 / 什么时候挂, 请 main 拍。**

★**Q5 · 「`state/issue_log.yaml` 里 ISS-418 条目那条错前提, 逐字正确版是什么? (★供 main 订正时引用, ★本单不自签★)」**
★**逐字正确版 (★本机实读, 2026-11-29★)**:
> ★**ISS-418 实测: `parse_footprint_copper()` 的 pad 过滤条件逐字是 `if "thru_hole" not in blk and "smd" not in blk:` (★`thru_hole`, 不是 `through_hole`★) ⇒ 现读入口【可用】, 三个官方真 footprint 实跑【全部返回真值】(4.81 / 2.27 / 49.26), 零个 `None` ⇒ ★「现读入口是坏的」这个前提【不成立】★; ★真正的问题是【死代码 (零调用点)】+【2 道闸缺库时假绿】★** ★

★**Q6 · 「ISS-418 交回的 Q1 (【保留写死值 + 加一条对拍闸】) 本单算不算已执行?」**
★**本单只报: T4 已经是一等判据 (19 格逐格对拍 + 2 条反向用例) ⇒ ★「对拍闸」这件事【已落地】; ★但【闸挂不挂进 gate_check】仍待 Q4 拍 ⇒ ★没挂 ⇒ 这条对拍闸【目前只在本单跑闸时生效, 不在日常门禁链里】★。** ★

★**Q7 · 「`parse_footprint_copper()` 除了本单新闸, 要不要再接一处 (★即 §4 的改法 4B★)?」**
★**本单只报: 它现在有 1 个真实调用点 (本单新闸) ⇒ 【不再是死代码】; ★要不要在判决链本体上也接, 取决于 Q1 选 4A 还是 4B。★** ★

==============================================================================
## §7 · 证据分级 + 复现命令 + 机器块
==============================================================================

### §7.1 · 证据分级表 (★[官网]/[媒体]/[推算]/[0数据] 四级 + [实测]★)

| 等级 | 条数 | 逐条说明 |
|---|---|---|
| ★**`[官网]`** ★ | ★**0** ★ | ★**零外发 ⇒ 本单【一条官网证据都没取】; 所有几何值一律走 `[实测]` ★** |
| ★**`[媒体]`** ★ | ★**0** ★ | ★**零外发 ⇒ 零媒体证据 ★** |
| ★**`[实测]`** ★ | ★**9 组** ★ | ① ★**19 道闸在库缺失时的 rc + 末行原文 (逐道两遍实跑, 差分法)★** ② ★**全仓 `.kicad_mod` 读取入口 AST 扫 (49 处 / 19 个文件)★** ③ ★**19 格写死值 vs 现读值逐格对拍 (15 格差 = 0)★** ④ ★**现读真值 (官方真库盘上件实算, 两个独立读源交叉复核)★** ⑤ ★**17 处绝对库路径逐条扫 (含常量名与行号)★** ⑥ ★**`KICAD_LIB` / `FOOTPRINT_FILE` 的 AST 零引用 (0 / 0)★** ⑦ ★**`rework_spec` 里 `.kicad_mod` 只出现在注释里 (grep = 1, AST 常量 = 0)★** ⑧ ★**板 + 三张真源表的 md5/size/mtime 前后逐字相同 ★** ⑨ ★**6 条反向用例逐条真红 (本单新闸 `--selftest`)★** |
| ★**`[推算]`** ★ | ★**2 组** ★ | ① ★**`copper_x = (max_y − min_y) + max_pad_w` 的包络口径 (★公式本身出自 `MECH/check_debug_seat_3d_fit.py` L205-L216, 本页已逐字引用其出处★)★** ② ★**`REQUIRED_CLEAR_X = 4.81 + 2 × (CRIT+TOL) = 6.61` 的派生重算 (★CRIT/TOL 是现读真值 0.6 / 0.30★)★** |
| ★**`[0数据]`** ★ | ★**0** ★ | ★**本单无 0 数据格: ★本单要回答的三个数 (假绿几道 / 差是不是 0 / 绝对路径几处) 全部本机实跑出来了 ★** |

★★ **⇒ 本单零外发 ⇒ `[官网]` / `[媒体]` 两条【均为 0 条】, 与「本单零外发」自洽; 无藏条。** ★★

### §7.2 · 复现命令 (★逐条 rc 必须对上★)

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
python3 MECH/check_gate_failclosed_and_libpath.py --selftest    # rc=0 · 末行逐字 ALL TESTS PASS
python3 MECH/check_gate_failclosed_and_libpath.py                 # rc=1 (★红的是现状: T3 点名 2 道假绿闸★)
python3 MECH/check_gate_failclosed_and_libpath.py --no-t2         # rc=1 (★只跑 T1/T4/T5/T6, 快★)
python3 MECH/check_live_read_capability_closed.py --selftest      # rc=0 (★上一趟的闸, 本单只调用不修改★)
python3 state/merge.py                                             # rc=0
python3 state/gate_check.py                                        # rc=0
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
```

### §7.3 · ★【新闸的判据一览 (★`MECH/check_gate_failclosed_and_libpath.py`★)】★

| 判据 | 内容 | 当前结果 |
|---|---|---|
| ★**T1** ★ | ★**全仓闸清点 (AST)**: 找出所有会读 `.kicad_mod` 的闸入口 ⇒ 逐个登记 (文件:行 / 入口数) ★ | ★**PASS (49 处 / 19 个文件)** ★ |
| ★**T2** ★ | ★**逐道闸「库缺失时 rc」实测 (差分法)**: 19 道闸 × 2 遍 (库在 / 库不在) ⇒ 只改内存副本 ★ | ★**PASS (19 道跑完)** ★ |
| ★**T3** ★ | ★**假绿点名**: 凡是缺库仍 rc=0 的 ⇒ 逐个点名 + 给出机制 ★ | ★**FAIL (2 道假绿: `MECH/check_debug_seat_3d_fit.py` / `MECH/check_debug_seat_rework_spec.py`) ★** |
| ★**T4** ★ | ★**「写死值 == 现读值」19 格对拍** ⇒ 库派生格差 ≠ 0 ⇒ 判红并点名 ★ | ★**PASS (15 格差 = 0) ★** |
| ★**T5** ★ | ★**绝对库路径清点 + 与真相页机器块逐条 1:1 对拍** + 收敛状态 ★ | ★**PASS (17 条) ★** |
| ★**T6** ★ | ★**零写板 / 零落表自证**: 板 + 三张真源表指纹 == 基线 ★ | ★**PASS** ★ |
| ★**T0** ★ | ★**不代拍 + 零挂链自证** (机器块 `decision_taken_here` = `not_decided_here`; `state/gate_check.py` 里 0 处引用本闸) ★ | ★**PASS** ★ |

★ **⇒ 裸跑 rc = 1 (★红的是现状: T3 那 2 道假绿闸★); ★`--selftest` rc = 0 (★末行逐字 `ALL TESTS PASS`★)** ★

### §7.4 · 机器块 (★JSON 可解析★)

```json
{
 "issue": "ISS-421",
 "title": "判决链 fail-closed 化 + 绝对库路径治理 (MECH 侧)",
 "generated_at": "2026-11-29T21:58:47.779930",
 "decision_taken_here": "not_decided_here",
 "boundary": {
  "zero_write_board": true,
  "zero_table_write": true,
  "zero_existing_gate_change": true,
  "zero_libpath_file_change": true,
  "zero_mount": true,
  "zero_outbound": true,
  "no_self_sign": true
 },
 "question": "MECH 判决链在库缺失时, 是不是在假装自己判过了? 那 2 道假绿闸 + 17 处硬写的绝对库路径, 现在该怎么处置?",
 "cells": [
  "C01",
  "C02",
  "C03",
  "C04",
  "C05",
  "C06",
  "C07",
  "C08",
  "C09",
  "C10",
  "C11",
  "C12",
  "C13",
  "C14",
  "C15",
  "C16",
  "C17",
  "C18",
  "C19"
 ],
 "cell_kinds": {
  "C01": "lib_derived",
  "C02": "lib_derived",
  "C03": "lib_derived",
  "C04": "lib_derived",
  "C05": "lib_derived",
  "C06": "lib_derived",
  "C07": "lib_derived",
  "C08": "lib_derived",
  "C09": "design_tier",
  "C10": "design_tier",
  "C11": "lib_derived",
  "C12": "lib_derived",
  "C13": "lib_derived",
  "C14": "lib_derived",
  "C15": "design_tier",
  "C16": "derived_threshold",
  "C17": "lib_derived",
  "C18": "lib_derived",
  "C19": "coverage_gap"
 },
 "libpath_inventory": [
  {
   "file": "HW/check_fp_libid_truth.py",
   "line": 112,
   "const": "LIBROOT_DEFAULT",
   "form": "库根",
   "value": "/home/yuewuya/kicad/AppDir/share/kicad/footprints",
   "converged": false
  },
  {
   "file": "HW/check_fp_truth_baseline.py",
   "line": 77,
   "const": "LIBROOT_DEFAULT",
   "form": "库根",
   "value": "/home/yuewuya/kicad/AppDir/share/kicad/footprints",
   "converged": false
  },
  {
   "file": "HW/check_fp_truth_coverage_gap.py",
   "line": 83,
   "const": "LIBROOT_DEFAULT",
   "form": "库根",
   "value": "/home/yuewuya/kicad/AppDir/share/kicad/footprints",
   "converged": false
  },
  {
   "file": "HW/check_fp_truth_land_swap.py",
   "line": 84,
   "const": "LIBROOT_DEFAULT",
   "form": "库根",
   "value": "/home/yuewuya/kicad/AppDir/share/kicad/footprints",
   "converged": false
  },
  {
   "file": "HW/check_fts_land_drill_same_batch.py",
   "line": 89,
   "const": "lib_dir",
   "form": "库根",
   "value": "/home/yuewuya/kicad/AppDir/share/kicad/footprints/",
   "converged": false
  },
  {
   "file": "HW/check_fts_land_drill_same_batch_sbx.py",
   "line": 100,
   "const": "LIB_DIR",
   "form": "库根",
   "value": "/home/yuewuya/kicad/AppDir/share/kicad/footprints/",
   "converged": false
  },
  {
   "file": "HW/check_jdebug_land_fit.py",
   "line": 35,
   "const": "LIBDIR",
   "form": "目标库目录(.pretty)",
   "value": "/home/yuewuya/kicad/AppDir/share/kicad/footprints/Connector_PinHeader_1.27mm.pretty",
   "converged": false
  },
  {
   "file": "HW/check_juart_land_fit.py",
   "line": 32,
   "const": "LIBDIR",
   "form": "目标库目录(.pretty)",
   "value": "/home/yuewuya/kicad/AppDir/share/kicad/footprints/Connector_PinHeader_1.27mm.pretty",
   "converged": false
  },
  {
   "file": "MECH/check_debug_seat_3d_fit.py",
   "line": 98,
   "const": "KICAD_LIB",
   "form": "目标库目录(.pretty)",
   "value": "/home/yuewuya/kicad/AppDir/share/kicad/footprints/Connector_PinHeader_1.27mm.pretty",
   "converged": false
  },
  {
   "file": "MECH/check_jdebug_1p27_clearance.py",
   "line": 85,
   "const": "LIBROOT",
   "form": "库根",
   "value": "/home/yuewuya/kicad/AppDir/share/kicad/footprints",
   "converged": false
  },
  {
   "file": "MECH/check_jdebug_arrangement_truth.py",
   "line": 110,
   "const": "LIBROOT",
   "form": "库根",
   "value": "/home/yuewuya/kicad/AppDir/share/kicad/footprints",
   "converged": false
  },
  {
   "file": "MECH/check_juart_1p27_clearance.py",
   "line": 84,
   "const": "LIBROOT",
   "form": "库根",
   "value": "/home/yuewuya/kicad/AppDir/share/kicad/footprints",
   "converged": false
  },
  {
   "file": "MECH/check_live_read_capability_closed.py",
   "line": 73,
   "const": "LIB_DIR",
   "form": "目标库目录(.pretty)",
   "value": "/home/yuewuya/kicad/AppDir/share/kicad/footprints/Connector_PinHeader_1.27mm.pretty",
   "converged": false
  },
  {
   "file": "MECH/check_onepass_s10_fp_swap_impact.py",
   "line": 56,
   "const": "LIBROOT",
   "form": "库根",
   "value": "/home/yuewuya/kicad/AppDir/share/kicad/footprints",
   "converged": false
  },
  {
   "file": "MECH/check_onepass_s10_led_spec_sync.py",
   "line": 62,
   "const": "LIBROOT",
   "form": "库根",
   "value": "/home/yuewuya/kicad/AppDir/share/kicad/footprints",
   "converged": false
  },
  {
   "file": "MECH/check_pad_size_coupling_closed.py",
   "line": 60,
   "const": "LIBROOT_DEFAULT",
   "form": "库根",
   "value": "/home/yuewuya/kicad/AppDir/share/kicad/footprints",
   "converged": false
  },
  {
   "file": "SW/tools/check_debug_pin_order_contract.py",
   "line": 47,
   "const": "LAND_DIR",
   "form": "目标库目录(.pretty)",
   "value": "/home/yuewuya/kicad/AppDir/share/kicad/footprints/Connector_PinHeader_1.27mm.pretty",
   "converged": false
  }
 ],
 "libpath_count": 17,
 "false_green": [
  "MECH/check_debug_seat_3d_fit.py",
  "MECH/check_debug_seat_rework_spec.py"
 ],
 "false_green_mechanism": {
  "MECH/check_debug_seat_3d_fit.py": "库路径常量 KICAD_LIB(L98) 与 FOOTPRINT_FILE(L99-L102) 定义了但 AST 零引用 ⇒ 改指不改它 ⇒ 缺库照绿",
  "MECH/check_debug_seat_rework_spec.py": "源码里连一个库路径常量都没有 (.kicad_mod 只出现在 L119 的注释里) ⇒ 无从把库指向不存在目录 ⇒ 天然绿"
 },
 "gate_universe_count": 19,
 "convergence_options": [
  {
   "id": "A",
   "form": "一条可覆盖常量 (os.environ.get 默认仍是绝对路径)",
   "edit_surface": "17 文件 × 1 行",
   "missing_var_behavior": "静默指空 (最坏)",
   "machine_change_points": 1,
   "rerun_gates": 17
  },
  {
   "id": "B",
   "form": "纯环境变量 (无默认, 取不到就抛 ⇒ fail-closed)",
   "edit_surface": "17 文件 × 1 行",
   "missing_var_behavior": "fail-closed (最好)",
   "machine_change_points": 1,
   "rerun_gates": 19
  },
  {
   "id": "C",
   "form": "相对仓根 (仓内一个指针文件)",
   "edit_surface": "17 文件 × 1-2 行 + 1 个新文件",
   "missing_var_behavior": "读不到指针 ⇒ 抛 ⇒ fail-closed",
   "machine_change_points": 1,
   "rerun_gates": 19
  }
 ],
 "self_gate_form": "KICAD_LIB_DIR 环境变量 + ~/ 回退 ⇒ 本单闸自身零新增绝对路径占用",
 "reverse_cases": [
  {
   "id": "R1",
   "case": "闸源码副本改成【缺库时 return 0 / PASS】⇒ T3 必须点名它",
   "expect": "red"
  },
  {
   "id": "R2",
   "case": "写死值 4.81⇒4.82 ⇒ T4 判红",
   "expect": "red"
  },
  {
   "id": "R3",
   "case": "写死值 2.27⇒2.28 ⇒ T4 判红",
   "expect": "red"
  },
  {
   "id": "R4",
   "case": "删掉一个 .kicad_mod 读取入口 ⇒ T1 清点少一条",
   "expect": "red"
  },
  {
   "id": "R5",
   "case": "从源码副本里去掉一条绝对路径 ⇒ T5 判红",
   "expect": "red"
  },
  {
   "id": "R6",
   "case": "板文件 md5 改掉 (沙盒副本) ⇒ T6 判红",
   "expect": "red"
  }
 ],
 "open_questions_to_main": [
  "Q1 那 2 道假绿闸要不要改 fail-closed (4A / 4C / 4B 选哪个)?",
  "Q2 MECH/check_debug_seat_rework_spec.py L119 那条假注释怎么订正?",
  "Q3 17 处绝对库路径按 A / B / C / B+C 哪条收敛?",
  "Q4 本单新闸挂不挂 state/gate_check.py?",
  "Q5 issue_log 里 ISS-418 那条错前提的逐字正确版 (供 main 订正时引用)",
  "Q6 ISS-418 Q1 的执行件 (对拍闸) 算不算已执行?",
  "Q7 parse_footprint_copper() 要不要再在判决链本体上接一处?"
 ]
}
```

### §7.5 · ★【收口】★
★**本单只新建了 2 个文件 (本页 + 新闸) + 本交卷页; ★既有闸 / 既有脚本 / 既有页正文 / 板 / 三张真源表, 一个字节都没动。** ★
