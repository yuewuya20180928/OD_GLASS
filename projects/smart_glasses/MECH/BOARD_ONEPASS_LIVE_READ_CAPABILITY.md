# MECH · BOARD_ONEPASS_LIVE_READ_CAPABILITY

> ★**单号**: ISS-418 · ★**派活**: 项目总工 (main / moli) · ★**执笔**: mech-lead (结构总工) · ★**日期**: 2026-11-25
> ★**形态**: ★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸** ★ ⇒ ★**零写板 · 零落表 · 零改既有闸 · 零改既有脚本 · 零改既有页正文 · 零挂链 · 零外发 · 不代拍 · 不自签 `state/issue_log.yaml`** ★
> ★**本单要回答的唯一问题**: ★**「把 MECH 判决链上的写死常量改成现读」这条路, 现在【真的走得通吗】? 还是说现读的入口本身是坏的?** ★
> ★**答案 (一句话)**: ★**路走得通 —— 现读入口【不是】坏的, 反而【读得出来且读到的数跟写死值逐字相同 (差 = 0)】; 真正坏的是【那个能用的函数是死代码 (零调用点)】+【两道 MECH 闸在库缺失时判绿 (假绿)】** ★
> ★**配套机器闸**: `MECH/check_live_read_capability_closed.py` (★新建 · 裸跑 rc=1 · `--selftest` rc=0 末行逐字 `ALL TESTS PASS` · ★零挂链★)
> ★**证据等级**: `[官网]` = 厂商官网/官方机械图逐字 · `[实测]` = 本机实读/实跑读数 · `[媒体]` = 第三方报道 · `[推算]` = 本机按公式算 · `[0数据]` = 查不到

==============================================================================
## §0 · 口径与边界自证
==============================================================================

### §0.1 · 本页【测什么 / 不测什么】

| | 内容 |
|---|---|
| ★**测** ★ | ★**「从官方 KiCad 库 `.kicad_mod` 现读」这件事本身可不可信** ★ —— 入口全仓登记 · pad 类型 token 实跑 · 写死值 vs 现读值逐格对拍 · 库缺失时每道闸怎么判 · 输入读不到时 fail-closed |
| ★**不测** ★ | ★**座体尺寸合不合规 / 板能不能投板 / 写死值该不该改** ★ ⇒ ★**不许越权成质量闸** ★ |
| ★**结论的性质** ★ | ★**体检读数, 不是判决** ★ ⇒ ★**4.81 / 2.27 改不改、库路径怎么治理、死函数修不修, 全部交 main 拍, 本页一条都不代拍** ★ |

### §0.2 · 本页的每一个数都是【本机实读 / 本机实跑】来的

★**零抄任何 agent 报告** ★ ★**零抄任何既有真相页的结论** ★
- 官���库件几何: ★**本机现读 `/home/yuewuya/kicad/AppDir/share/kicad/footprints/Connector_PinHeader_1.27mm.pretty/`** ★
- 闸的行为: ★**本机实跑** (★库路径改指到不存在目录 ⇒ 逐道闸实跑 ⇒ 记录 rc 与末行原文★)
- 入口清单: ★**AST 全仓扫** (★不用 grep★)
- CRIT / TOL: ★**现读 `MECH/service_port_check.py` 源码** (★不 import★)

### §0.3 · 边界自证 (逐条)

| 边界 | 自证方式 | 结果 |
|---|---|---|
| ★**零写板** ★ | `HW/PCB/demo_mainboard.kicad_pcb` 的 md5 / size / mtime 前后逐字相同 | ★**md5 `611b869e13518c3c023fb178f91a0075` · size 4940213 · mtime 2026-11-06 07:07:17 未变** ★ |
| ★**零落表** ★ | 网表 / 脚表 / BOM 三 md5 前后逐字相同 | ★**`6aee500e60ba0732f83a9cf557ba90ab` / `9174309df1ec9411ac8e8d9e80ee386a` / `5b9993992405904a60ac96a020b375d8` 未变** ★ |
| ★**零改既有闸** ★ | 本单只**新建** `MECH/check_live_read_capability_closed.py`; ★**`MECH/check_debug_seat_3d_fit.py` L187/L195 的那个过滤条件一个字节都没动** ★ | ★**未改 (md5 `667e6006280cc8c0533d8ce8fa39f8be` 不变)** ★ |
| ★**零改既有脚本** ★ | `MECH/check_pad_size_coupling_closed.py` / `HW/check_juart_land_fit.py` / `HW/check_jdebug_land_fit.py` 一律只**现读** | ★**未改** ★ |
| ★**零改既有页正文** ★ | 只**新建**本页 + 新建交卷页 | ★**未改** ★ |
| ★**零挂链** ★ | ★**`grep -c check_live_read_capability_closed state/gate_check.py` = 0** ★ | ★**0** ★ |
| ★**零外发** ★ | 本单**零**邮件 / 零询价 / 零问询 / 零采购 | ★**零外发** ★ |
| ★**不代拍** ★ | §5 的问句一条都不代拍; ★**机器块 `decision_taken_here` = `not_decided_here`** ★ | ★**合规** ★ |
| ★**不自签** ★ | ★**未写 `state/issue_log.yaml`** ★ | ★**合规** ★ |
| ★**沙盒只落项目盘** ★ | ★**`tmp/iss418/` + `logs/iss418/`** ★ · 零系统 `/tmp` 写入 | ★**合规** ★ |
| ★**不拷官方库进仓** ★ | ★**零 `.kicad_mod` 被拷进仓** ★ ⇒ 只现读 + 只报路径 | ★**合规** ★ |

### §0.4 · ★【派活单里那条前提, 本机实测不成立】★ (★本单最重要的一条更正★)

★★ **派活单 (与 `state/issue_log.yaml` ISS-418 条目) 逐字写**:
> 「★`MECH/check_debug_seat_3d_fit.py` L187 `parse_footprint_copper()` 的 pad 过滤条件逐字是: ★**`if "through_hole" not in blk and "smd" not in blk: continue`** ★
> ★而 KiCad 真实 `.kicad_mod` 里的 pad 类型 token 是 ★**`thru_hole`** ★ (★**不是** `through_hole`★) ⇒ ★**过滤条件永不命中 ⇒ pads 恒为空 ⇒ 函数恒返回 `None`** ★
> ★本机实测 (★逐字复制该函数的判据·★对官方真库实跑★): ★**`PinHeader_1x04_P1.27mm_Vertical` / `PinHeader_1x02_P1.27mm_Vertical` / `PinHeader_1x39_P1.27mm_Vertical` 三个官方真 footprint ⇒ 全部返回 `None`** ★」

★★ **本机实读结论: 这段引文里的【过滤条件逐字】是错的** ★★
- ★**`MECH/check_debug_seat_3d_fit.py` L195 逐字是**: ★**`        if "thru_hole" not in blk and "smd" not in blk:`** ★
  ⇒ ★**写的是 `thru_hole` (★就是 KiCad 的真 token★), 不是 `through_hole`** ★
- ★**所以「过滤条件永不命中」不成立; 「三个 footprint 全部返回 None」也不成立** ★ (★§2 有本机实跑输出★)

★★ **BUT —— 派活单里另一条前提【成立】, 而且是本单真正要抓的那条** ★★
> 「★该文件里其实已经写好了「从 `.kicad_mod` 现读 pad 算铜箔包络」的 `parse_footprint_copper()` (L187) —— ★**但它一次都没被调用** ⇒ 【现读的能力有、但没接上】★」

★★ **这条本机实读【成立】: 全仓 AST 扫 ⇒ `parse_footprint_copper()` 调用点 = 0** ★
⇒ ★**⇒ 本单真正的结论不是「入口是坏的」, 而是「入口是【好的】, 但它是【死代码】; 而那两道本该现读的 MECH 闸【压根没接库】, 所以它们在库缺失时【照样判绿】」★** ★★

==============================================================================
## §1 · 「现读能力」现状表
==============================================================================

### §1.1 · 扫描口径 (★判据写死在这, 不许含糊★)

★**扫仓方法**: ★**AST 扫全仓 `.py` (不用 grep)** ★ · 跳过 `tmp/` `.trash/` `*.bak*` `state/_*` 一次性落地脚本
★**入口三分**:
- ★**`lib_reader`** = 自己 (或同文件它调用的函数) ★**会打开一个 `.kicad_mod` 文件** ★
- ★**`pad_parser`** = 只解析已读进来的 `.kicad_mod` 文本 (含 pad 几何正则 / pad 类型 token)
- ★**`mentioned`** = 只在字符串/常量里提到 `.kicad_mod`, 不参与读库 (★不列进下表★)

★**「是否被调用」判据**: ★**同文件直接调用 + 同文件 tuple/list/dict 派发 + 跨文件限定调用 `mod.func(`** ★ ⇒ ★**只看 `def` 行不算调用** ★

★**本机实跑结果**: ★**全仓 `.kicad_mod` 提及的函数共 70 处; 其中【真正读库 / 解析库件】的 = 27 处; 27 处里「只被定义、零调用点」的 = 1 处** ★

### §1.2 · ★【真库上实跑过的入口】★ (★每一行都是本机实跑读数★)

| # | 函数 | 文件:行 | 类别 | pad 类型 token | 是否被调用 | J_DEBUG 实跑返回 | J_UART 实跑返回 | 对官方真库是否工作 |
|---|---|---|---|---|---|---|---|---|
| E01 | ★`parse_footprint_copper()`★ | `MECH/check_debug_seat_3d_fit.py` **L187** (过滤条件 L195) | pad_parser | ★**`thru_hole` + `smd`**★ | ★**零调用点 (死代码)**★ | ★**`{"copper_x": 4.81, "copper_y": 1.0, "pads": 4, "span_local_y": 3.81}`**★ | ★**`{"copper_x": 2.27, "copper_y": 1.0, "pads": 2, "span_local_y": 1.27}`**★ | ★**工作 (★不是 None★)**★ |
| E02 | `parse_mod()` | `MECH/check_pad_size_coupling_closed.py` **L173** | pad_parser | 走正则捕获 `ptype` (不筛 token) | 被调用 (L187 ← `tht_geom` ← L678) | ★**4 pad · `type='thru_hole'` · `sx=1.0` · `drill=0.65`**★ | ★**2 pad · `type='thru_hole'` · `sx=1.0` · `drill=0.65`**★ | ★**工作**★ |
| E03 | `tht_geom()` | `MECH/check_pad_size_coupling_closed.py` **L185** | pad_parser | 同上 | 被调用 (L678) | `{"npads":4,"axis_local":"y","pitch":1.27,"span":3.81,"pad_along":1.0,"pad_across":1.0,"drill":0.65}` | `{"npads":2,...,"span":1.27,...}` | ★**工作**★ |
| E04 | `parse_mod()` | `MECH/check_jdebug_arrangement_truth.py` **L241** | pad_parser | 捕获 `ptype` | 被调用 (L291) | `{"pads":[{"type":"thru_hole","drill":0.65,...}],...}` | 同构 2 pad | ★**工作**★ |
| E05 | `parse_mod()` | `MECH/check_juart_1p27_clearance.py` **L185** | pad_parser | 捕获 `ptype` | 被调用 (L861) | `{"crtyd":[[-1.55,-1.14],[1.55,4.95]],"fab":[[-1.05,-0.635],[1.05,4.445]],"pads":[4]} ` | `{"crtyd":[[-1.55,-1.14],[1.55,2.41]],...,"pads":[2]}` | ★**工作**★ |
| E06 | `parse_mod()` | `HW/check_juart_land_fit.py` **L82** | pad_parser | 捕获 `ptype` | 被调用 (L953 / L1146) | `{"copper_x_span":1.0,"crtyd":{...},"fab":{...}}` | `{"copper_x_span":1.0,...}` | ★**工作**★ |
| E07 | `parse_mod()` | `HW/check_jdebug_land_fit.py` **L89** | pad_parser | 捕获 `ptype` | 被调用 (L809 / L933) | `{"copper_x_span":1.0,"crtyd":{...},"fab":{...}}` | 同 | ★**工作**★ |
| E08 | `parse_kicad_mod()` | `MECH/check_onepass_s10_fp_swap_impact.py` **L264** | pad_parser | 捕获 `ptype` | 被调用 (L470) | `{"npads":4,"center_distances":[1.27,2.54,3.81],"pad_sizes":[[1.0,1.0]],"crtyd":[-1.55,-1.14,1.55,4.95],"fab":[-1.05,-0.635,1.05,4.445]}` | `{"npads":2,"center_distances":[1.27],...}` | ★**工作**★ |
| E09 | `parse_land_mod()` | `SW/tools/check_debug_pin_order_contract.py` **L164** | pad_parser | 捕获 `ptype` | 被调用 (L195 / L196) | `{"1":{"type":"thru_hole","shape":"rect","size":[1.0,1.0],"drill":0.65},...}` | 同构 2 pad | ★**工作**★ |
| E10 | `read_mod_geom()` | `HW/check_fp_truth_land_swap.py` **L305** | lib_reader | — | 被调用 (L575 / L587) | ★**签名非单参路径 ⇒ 本单不实跑 (如实登记, 不假装跑过)**★ | 同 | ★**未实跑**★ |
| E11 | `mod_geom()` | `HW/check_fp_libid_truth.py` **L344** | lib_reader | — | 被调用 (L660 / L709 / L879) | ★**签名非单参路径 ⇒ 不实跑**★ | 同 | ★**未实跑**★ |
| E12 | `measure_lib_drill()` | `HW/check_fts_land_drill_same_batch.py` **L429** | lib_reader | — | 被调用 (L513) | ★**签名非单参路径 ⇒ 不实跑**★ | 同 | ★**未实跑**★ |

★★ **★【本单最要紧的读数】★** ★★
> ★**E01 是本单唯一一个「零调用点」的 `.kicad_mod` 入口, 而它【恰恰是能用的那个】★**
> ⇒ ★**现读能力【有】, 而且【准】; 坏的不是能力, 是【接线】** ★

### §1.3 · ★【官方真库 pad 行的逐字形态】★ (★锚定行号★)

★**文件**: `/home/yuewuya/kicad/AppDir/share/kicad/footprints/Connector_PinHeader_1.27mm.pretty/PinHeader_1x04_P1.27mm_Vertical.kicad_mod`

★**pad 类型 token (逐字, 带行号锚)**:
```
177:	(pad "1" thru_hole rect
184:	(pad "2" thru_hole circle
191:	(pad "3" thru_hole circle
198:	(pad "4" thru_hole circle
```
★**`thru_hole` 在该文件出现 4 次 (逐字计数) — 全部在 pad 行上** ★

★**`through_hole` 在该文件出现 1 次 — 在第 38 行, 是 footprint 属性, 不是 pad 类型** ★
```
38:	(attr through_hole)
```
⇒ ★**这条与派活单一致 (属实); 但它【推不出】「过滤条件永不命中」—— 因为过滤条件用的 token 不是它** ★

### §1.4 · 现读真值 (★本机现读官方库, 逐字★)

| 量 | `PinHeader_1x04_P1.27mm_Vertical` (J_DEBUG) | `PinHeader_1x02_P1.27mm_Vertical` (J_UART) |
|---|---|---|
| pad 数 | ★**4**★ | ★**2**★ |
| pad 类型 | ★**`thru_hole`**★ | ★**`thru_hole`**★ |
| pad 尺寸 (mm) | ★**1.0 × 1.0**★ | ★**1.0 × 1.0**★ |
| drill (mm) | ★**0.65**★ | ★**0.65**★ |
| pitch (mm) | ★**1.27**★ | ★**1.27**★ |
| pad 局部 y 坐标 | ★**0 / 1.27 / 2.54 / 3.81**★ | ★**0 / 1.27**★ |
| `span_local_y` | ★**3.81**★ | ★**1.27**★ |
| ★**铜箔包络 `copper_x` (rot90 后沿板 X)**★ | ★**4.81**★ | ★**2.27**★ |
| ★**铜箔包络 `copper_y` (沿板 Y)**★ | ★**1.0**★ | ★**1.0**★ |
| `F.CrtYd` | (-1.55, -1.14) → (1.55, 4.95) | (-1.55, -1.14) → (1.55, 2.41) |
| `F.Fab` | (-1.05, -0.635) → (1.05, 4.445) | (-1.05, -0.635) → (1.05, 1.905) |

★**CRIT / TOL (现读 `MECH/service_port_check.py` L126/L127)**: ★**`TOL["fdm_part"] = 0.30` · `CRIT = 2 × 0.30 = 0.60` · `CRIT + TOL = 0.90`** ★

==============================================================================
## §2 · 坏在哪一行
==============================================================================

### §2.1 · ★【派活单指认的那一行, 本机实读逐字】★

★**`MECH/check_debug_seat_3d_fit.py`** (★md5 `667e6006280cc8c0533d8ce8fa39f8be` · mtime 2026-11-24 08:37:22 · ★本单未改★):

```
187: def parse_footprint_copper(path: str):
188:     """★从官方 .kicad_mod 解析 pad → rot90 (沿板 X 排) 的铜箔包络 (X 宽, Y 宽)★"""
189:     if not os.path.isfile(path):
190:         return None
191:     src = read_text(path)
192:     pads = []
193:     for m in re.finditer(r"\(pad\s+\"([^\"]+)\"[^\n]*?\n", src):
194:         blk = src[m.start():m.start() + 400]
195:         if "thru_hole" not in blk and "smd" not in blk:
196:             continue
197:         at = re.search(r"\(at\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\)", blk)
198:         sz = re.search(r"\(size\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\)", blk)
199:         if not at or not sz:
200:             continue
201:         pads.append((float(at.group(1)), float(at.group(2)),
202:                      float(sz.group(1)), float(sz.group(2))))
203:     if not pads:
204:         return None
205:     ys = [q[1] for q in pads]
206:     xs = [q[0] for q in pads]
207:     max_w = max(q[2] for q in pads)
208:     max_h = max(q[3] for q in pads)
209:     # 针排沿封装局部 Y ⇒ 摆成板上 X 向直排 = rot 90
210:     span_local_y = max(ys) - min(ys)
211:     return {
212:         "pads": len(pads),
213:         "copper_x": r4(span_local_y + max_w),
214:         "copper_y": r4(max_h),
215:         "span_local_y": r4(span_local_y),
216:     }
```

★★ **★关键更正 (逐字)★** ★★
- ★**L195 逐字写的是 `"thru_hole"`, 不是 `"through_hole"`** ★ ⇒ ★**过滤条件命中** ★
- ★**L187 是函数定义行; 过滤条件在 L195** ★ (派活单把 L187 当成了过滤条件所在行)

### §2.2 · ★【本机实跑三行输出 (逐字, 对官方真库)】★

★**逐字复制该函数 (★不改一个字★) ⇒ 对官方真库实跑** ★
```
PinHeader_1x04_P1.27mm_Vertical            -> {"pads": 4, "copper_x": 4.81, "copper_y": 1.0, "span_local_y": 3.81}
PinHeader_1x02_P1.27mm_Vertical            -> {"pads": 2, "copper_x": 2.27, "copper_y": 1.0, "span_local_y": 1.27}
PinHeader_1x39_P1.27mm_Vertical            -> {"pads": 39, "copper_x": 49.26, "copper_y": 1.0, "span_local_y": 48.26}
```
★★ **⇒ 三个全部返回真值, 零个 `None`** ★★
★★ **⇒ 派活单那句「全部返回 `None`」在本机【不成立】** ★★

★**对照: 同一份库, 仓里另一份解析器 `parse_mod()` (E02) 的实跑读数** ★
```
PinHeader_1x04_P1.27mm_Vertical -> npads=4 type=thru_hole sx=1.0 drill=0.65
PinHeader_1x02_P1.27mm_Vertical -> npads=2 type=thru_hole sx=1.0 drill=0.65
PinHeader_1x39_P1.27mm_Vertical -> npads=39 type=thru_hole sx=1.0 drill=0.65
```
⇒ ★**两份解析器读同一份库, 读数一致 ⇒ 现读能力【不是】坏的, 【也不是】两份里有一份坏** ★

### §2.3 · ★【真正坏的四条 (本机实读, 逐条带证据)】★

| # | 缺陷 | 证据 (逐字 / 实跑) | 后果 |
|---|---|---|---|
| ★**B1** ★ | ★**`parse_footprint_copper()` 是死代码** ★ | ★**全仓 AST 扫: 调用点 = 0 (只有 L187 的 `def`)** ★ | ★**「接上现读」这条路【有现成的零件】, 但【从没装上去】★** |
| ★**B2** ★ | ★**`MECH/check_debug_seat_3d_fit.py` L98 `KICAD_LIB` 与 L99 `FOOTPRINT_FILE` 两个常量定义了但一次都没用** ★ | ★**全仓 grep: 只有定义那一行 (L98 / L99), 无任何引用** ★ | ★**这道闸【在结构上就不可能读库】⇒ 它判绿跟库在不在没关系** ★ |
| ★**B3** ★ | ★**`MECH/check_debug_seat_rework_spec.py` L119 注释承诺「闸从官方 `.kicad_mod` 实算·拿不到时退化为页内声明值」, 但该文件里 `.kicad_mod` 只在这一行【注释】里出现** ★ | ★**该文件逐字 grep `kicad_mod` 只命中 L119 (注释); L120/L122/L579 全是写死字面量** ★ | ★**注释与代码不符 ⇒ 读者会以为它现读** ★ |
| ★**B4** ★ | ★**这两道 MECH 闸在库缺失时仍判绿 (假绿)** ★ | ★**见 §4.2 实跑表** ★ | ★**在别的机器 / 别的沙盒上 (没装 KiCad), 这两道闸照样 PASS ⇒ 它们的 PASS 不携带任何库信息** ★ |
| ★**B5** ★ | ★**`MECH/check_debug_seat_rework_spec.py` 的源码里连一个库路径常量都没有 ⇒ 「把库指向不存在目录」这个实验【对它做不了】(不是实验失败, 是它【天然】与库无关)** ★ | ★**该文件逐字 grep 库路径 = 0 处** ★ | ★**⇒ 它的绿灯【结构上】就不可能携带库信息; 这是比 B4 更硬的一层** ★ |

### §2.4 · ★【逐字修法建议 (★只报, 不落; 落不落由 main 拍★)】★

★★ **★本单【不改】 `MECH/check_debug_seat_3d_fit.py` —— 它是已签收件, 改它要重签 + 留痕, 那是 main 的地界★** ★★

★**建议 A (最小改动, 只为「把现读接上去」)**: 在 `MECH/check_debug_seat_3d_fit.py` 里让 L683/L686 的 `"copper": {"x": 4.81, "y": 1.0}` 改成 ★**由 L187 `parse_footprint_copper()` 现读填** ★
★**建议 B (只补接线, 不动判据)**: 在该文件里加 ★**一行调用** ★ 把 `KICAD_LIB` + `FOOTPRINT_FILE` 用起来, ★**并把读不到的分支写成 fail-closed** ★
★**建议 C (对 `check_debug_seat_rework_spec.py`)**: 把 L119 那句注释 ★**改成事实描述** ★ (★或按建议 A 接上现读★)
★**建议 D (对库路径)**: 17 个 live `.py` 硬写了同一条绝对路径 (★§4.1 列全★) ⇒ ★**是否收敛成一条可覆盖的常量, 由 main 拍** ★

==============================================================================
## §3 · ★【写死值 vs 现读值 逐个对拍表】★ (★本单最要紧的一张表★)
==============================================================================

★**口径**: ★**「现读实算值」= 本机从官方真库 `.kicad_mod` 现读 + 按 `copper_x = span_local_y + max_pad_w` / `copper_y = max_pad_h` 实算** ★
★**现读口径的两个独立读源必须一致** (★`MECH/check_pad_size_coupling_closed.py::parse_mod` 与 `MECH/check_debug_seat_3d_fit.py::parse_footprint_copper`★) ⇒ ★**一致才继续往下对拍; 不一致 ⇒ 判红** ★
★**容差**: ★**`|差| ≤ 1e-9`** ★ (★逐格实测见机器闸 T3 输出★)

| # | 闸 | 文件:行 | 符号 | 性质 | ★**写死值**★ | ★**现读实算值**★ | ★**差**★ | ★**差 = 0?**★ | 证据等级 |
|---|---|---|---|---|---|---|---|---|---|
| **C01** | `check_debug_seat_3d_fit.py` | L683 | `official["J_DEBUG"]["copper"]["x"]` | 库派生 | ★**4.81**★ | ★**4.81**★ | ★**0.0**★ | ★**是 (差 = 0)**★ | `[实测]` |
| **C02** | `check_debug_seat_3d_fit.py` | L683 | `official["J_DEBUG"]["copper"]["y"]` | 库派生 | ★**1.0**★ | ★**1.0**★ | ★**0.0**★ | ★**是 (差 = 0)**★ | `[实测]` |
| **C03** | `check_debug_seat_3d_fit.py` | L686 | `official["J_UART"]["copper"]["x"]` | 库派生 | ★**2.27**★ | ★**2.27**★ | ★**0.0**★ | ★**是 (差 = 0)**★ | `[实测]` |
| **C04** | `check_debug_seat_3d_fit.py` | L686 | `official["J_UART"]["copper"]["y"]` | 库派生 | ★**1.0**★ | ★**1.0**★ | ★**0.0**★ | ★**是 (差 = 0)**★ | `[实测]` |
| **C05** | `check_debug_seat_3d_fit.py` | L491 | `want_cover = (value - 4.81) / 2` | 库派生 | ★**4.81**★ | ★**4.81**★ | ★**0.0**★ | ★**是 (差 = 0)**★ | `[实测]` |
| **C06** | `check_debug_seat_3d_fit.py` | L746 | `mc = (v - 4.81) / 2` | 库派生 | ★**4.81**★ | ★**4.81**★ | ★**0.0**★ | ★**是 (差 = 0)**★ | `[实测]` |
| **C07** | `check_debug_seat_3d_fit.py` | L753 | `protrusion_per_side = (4.81 - v) / 2` | 库派生 | ★**4.81**★ | ★**4.81**★ | ★**0.0**★ | ★**是 (差 = 0)**★ | `[实测]` |
| **C08** | `check_debug_seat_3d_fit.py` | L108 | `DEBUG_CLEAR_X[2]` (★设计档位 · 恰好与库值重合★) | 库派生 | ★**4.8100**★ | ★**4.81**★ | ★**0.0**★ | ★**是 (差 = 0)**★ | `[实测]` |
| **C09** | `check_debug_seat_3d_fit.py` | L108 | `DEBUG_CLEAR_X[0]` (★设计档位·非库派生★) | 设计档位 | ★**1.7750**★ | ★**`n/a_non_library_design_tier`**★ | ★**n/a**★ | ★**n/a (★已显式标注, 不是留空★)**★ | `[实测]` |
| **C10** | `check_debug_seat_3d_fit.py` | L108 | `DEBUG_CLEAR_X[1]` (★设计档位·非库派生★) | 设计档位 | ★**4.0850**★ | ★**`n/a_non_library_design_tier`**★ | ★**n/a**★ | ★**n/a (★已显式标注★)**★ | `[实测]` |
| **C11** | `check_debug_seat_rework_spec.py` | L120 | `OFFICIAL_DEBUG_COPPER_X` | 库派生 | ★**4.8100**★ | ★**4.81**★ | ★**0.0**★ | ★**是 (差 = 0)**★ | `[实测]` |
| **C12** | `check_debug_seat_rework_spec.py` | L122 | `OFFICIAL_COPPER_Y` | 库派生 | ★**1.0000**★ | ★**1.0**★ | ★**0.0**★ | ★**是 (差 = 0)**★ | `[实测]` |
| **C13** | `check_debug_seat_rework_spec.py` | L579 | `copper = ... else 2.2700` (J_UART) | 库派生 | ★**2.2700**★ | ★**2.27**★ | ★**0.0**★ | ★**是 (差 = 0)**★ | `[实测]` |
| **C14** | `check_debug_seat_rework_spec.py` | L116 | `TIER_VALUES[2]` (★设计档位 · 恰好与库值重合★) | 库派生 | ★**4.8100**★ | ★**4.81**★ | ★**0.0**★ | ★**是 (差 = 0)**★ | `[实测]` |
| **C15** | `check_debug_seat_rework_spec.py` | L116 | `TIER_VALUES[0]` (★设计档位·非库派生★) | 设计档位 | ★**1.7750**★ | ★**`n/a_non_library_design_tier`**★ | ★**n/a**★ | ★**n/a (★已显式标注★)**★ | `[实测]` |
| **C16** | `check_debug_seat_rework_spec.py` | L118 | `REQUIRED_CLEAR_X` (= 铜箔 + 2×(CRIT+TOL)) | 派生阈值 | ★**6.6100**★ | ★**4.81 + 2×0.9 = 6.61**★ | ★**0.0**★ | ★**是 (差 = 0)**★ | `[实测]` |
| **C17** | `check_juart_land_fit.py` | L815 | K4 交叉校验字面量 `w0` 期望 | 库派生 | ★**1.0**★ | ★**1.0**★ | ★**0.0**★ | ★**是 (差 = 0)**★ | `[实测]` |
| **C18** | `check_juart_land_fit.py` | L815 | K4 交叉校验字面量 `w90` 期望 | 库派生 | ★**2.27**★ | ★**2.27**★ | ★**0.0**★ | ★**是 (差 = 0)**★ | `[实测]` |
| **C19** | `check_jdebug_land_fit.py` | — | ★**J_DEBUG 闸【没有】「铜箔包络字面量交叉校验」⇒ 覆盖缺口行**★ | 覆盖缺口 | ★**(无写死常量)**★ | ★**4.81**★ | ★**n/a**★ | ★**n/a (★这一格仓里本来就没有写死常量★)**★ | `[实测]` |

### §3.1 · ★【§3 的三个要点 (逐字回答老板/拍板层最需要的那个数)】★

★★ **① `4.81` 与 `2.27` 的现读实算值到底是多少? 差 0 还是差 ≠ 0?** ★★
- ★**`4.81` ⇒ 现读实算 = `4.81`, 差 = `0.0` (差 = 0)** ★
- ★**`2.27` ⇒ 现读实算 = `2.27`, 差 = `0.0` (差 = 0)** ★
- ⇒ ★**★「那 4.81 / 2.27 到底是【官网/库真值】还是【某次手抄的错值】?」—— 答案: ★【它就是库真值】★, 本机现读逐字相同, 一位不差。★** ★
- ⇒ ★**★⇒ 「写死值是错的」这个担心, 本机实测【不成立】; 本单的结论是【它们【对】, 但【对不是因为它们被核对过, 而是因为它们从来没被核对过】—— 这两件事必须分开看】★** ★★

★★ **② 「现读算出来的铜箔包络, 用的是哪几行代码算的?」—— 逐字贴出来** ★★
```python
# MECH/check_debug_seat_3d_fit.py L205-L216  (parse_footprint_copper 的算包络那几行)
    ys = [q[1] for q in pads]
    xs = [q[0] for q in pads]
    max_w = max(q[2] for q in pads)
    max_h = max(q[3] for q in pads]
    # 针排沿封装局部 Y ⇒ 摆成板上 X 向直排 = rot 90
    span_local_y = max(ys) - min(ys)
    return {
        "pads": len(pads),
        "copper_x": r4(span_local_y + max_w),
        "copper_y": r4(max_h),
        "span_local_y": r4(span_local_y),
    }
```
★**⇒ 即: `copper_x = (max_y - min_y) + max_pad_width` ; `copper_y = max_pad_height`** ★
★**机器闸 `MECH/check_live_read_capability_closed.py` 里用的是同一口径, 但数据源换成 `MECH/check_pad_size_coupling_closed.py::parse_mod` (★那个【被调用着】的解析器★), 并用 `parse_footprint_copper` 交叉复核 —— 两个读源必须逐字一致, 不一致就判红** ★

★★ **③ 「那 4 道闸的写死值, 与现读值对不对得上, 至今没人对过」—— 本单对过了, 结果逐格见上表: 库派生 12 格全部差 = 0** ★★

### §3.2 · ★【这一表还暴露的第二件事: 「对」不等于「被核对过」】★

★**在本单之前, 仓里【没有任何一处】把 MECH 判决链上的 `4.81 / 2.27` 跟现读值对过** ★
- `HW/check_juart_land_fit.py` L815 有一处 `1.0 / 2.27` 的字面量交叉校验 ★—— **但那是在 HW 闸里, 校验的是它自己现算出来的 rot0/rot90 包络, 不是 MECH 闸的写死常量** ★
- `HW/check_jdebug_land_fit.py` ★**连这一处都没有** ★ (★C19 覆盖缺口行★)
⇒ ★**⇒ 「4.81 / 2.27 与库真值一致」这件事, 在本单之前【是运气, 不是保证】** ★

==============================================================================
## §4 · 「库件真源不在仓内」这一条的可复现性账
==============================================================================

### §4.1 · 绝对路径清单 (★17 个 live `.py` 硬写同一条绝对路径★)

★**库根**: ★`/home/yuewuya/kicad/AppDir/share/kicad/footprints` ★ (★★这是【本机 home 下的路径】★★)
★**目标库目录**: ★`/home/yuewuya/kicad/AppDir/share/kicad/footprints/Connector_PinHeader_1.27mm.pretty` ★
★**本机实测**: ★**该目录下 `.kicad_mod` = 278 个** ★

| # | 文件 | 行 | 常量 | 写的内容 |
|---|---|---|---|---|
| 1 | `MECH/check_pad_size_coupling_closed.py` | L60 | `LIBROOT_DEFAULT` | 库根 |
| 2 | `MECH/check_jdebug_arrangement_truth.py` | L110 | `LIBROOT` | 库根 |
| 3 | `MECH/check_jdebug_1p27_clearance.py` | L85 | `LIBROOT` | 库根 |
| 4 | `MECH/check_juart_1p27_clearance.py` | L84 | `LIBROOT` | 库根 |
| 5 | ★`MECH/check_debug_seat_3d_fit.py`★ | ★L98★ | ★`KICAD_LIB`★ | ★目标库目录 (★**定义了但从未被引用★**)★ |
| 6 | `MECH/check_onepass_s10_fp_swap_impact.py` | L56 | `LIBROOT` | 库根 |
| 7 | `MECH/check_onepass_s10_led_spec_sync.py` | L62 | `LIBROOT` | 库根 |
| 8 | `MECH/check_live_read_capability_closed.py` | L73 | `LIB_DIR` | 目标库目录 (★本单新建闸★) |
| 9 | `HW/check_juart_land_fit.py` | L32 | `LIBDIR` | 目标库目录 |
| 10 | `HW/check_fts_land_drill_same_batch_sbx.py` | L100 | `LIB_DIR` | 库根 (★多行拼接★) |
| 11 | `HW/check_fp_libid_truth.py` | L112 | `LIBROOT_DEFAULT` | 库根 |
| 12 | `HW/check_fts_land_drill_same_batch.py` | L89 | `LIB_FILES["lib_dir"]` | 库根 |
| 13 | `HW/check_jdebug_land_fit.py` | L35 | `LIBDIR` | 目标库目录 |
| 14 | `HW/check_fp_truth_baseline.py` | L77 | `LIBROOT_DEFAULT` | 库根 |
| 15 | `HW/check_fp_truth_land_swap.py` | L84 | `LIBROOT_DEFAULT` | 库根 |
| 16 | `HW/check_fp_truth_coverage_gap.py` | L83 | `LIBROOT_DEFAULT` | 库根 |
| 17 | `SW/tools/check_debug_pin_order_contract.py` | L47 | `LAND_DIR` | 目标库目录 |

★**本单对这条【不做治理】** (★治理方案是 main 的地界★) ⇒ ★**只报路径 + 只报「别的机器上这条会怎么判」** ★

### §4.2 · ★【库缺失时每道闸会怎么判 —— 逐道闸实跑, 逐字记 rc 与末行原文】★

★**手法**: ★**把库路径改指到 `/home/yuewuya/kicad/AppDir/share/kicad/footprints/__NO_SUCH_LIB_ISS418__.pretty` (一个不存在的目录), 逐道闸实跑** ★
★**★磁盘上的既有闸一个字节都没碰 (★只改内存里的源码副本★)★**

| 闸 | 基线 (库在) rc / 末行 | ★**缺库 rc / 末行原文**★ | 判定 |
|---|---|---|---|
| `MECH/check_debug_seat_3d_fit.py` | rc=0 · 末行 `PASS` | ★**rc=0 · 末行 `PASS`**★ | ★**★假绿★ (机制: 它压根不读库, 库在不在都一样绿)★★** |
| `MECH/check_debug_seat_rework_spec.py` | rc=0 · 末行 `PASS` | ★**rc=0 · 末行 `PASS`**★ | ★**★假绿★ (机制: ★**它源码里连一个库路径都没有★**, 无从把库指向不存在目录 ⇒ 天然绿)★★** |
| `HW/check_juart_land_fit.py` | rc=0 · 末行 `GATE GREEN` | rc=1 · stdout 无输出 · stderr 末行 `FileNotFoundError: [Errno 2] No such file or directory: '.../__NO_SUCH_LIB_ISS418__.pretty/PinHeader_1x02_P1.27mm_Vertical.kicad_mod'` | fail-closed ✓ (★崩得不够干净, 但判红★) |
| `HW/check_jdebug_land_fit.py` | rc=0 · 末行 `GATE GREEN` | rc=1 · stdout 无输出 · stderr 末行 `FileNotFoundError: [Errno 2] No such file or directory: '.../__NO_SUCH_LIB_ISS418__.pretty/PinHeader_1x04_P1.27mm_Vertical.kicad_mod'` | fail-closed ✓ (★同上★) |

★★ **⇒ ★【2 / 4 道闸在缺库时判绿】★★** ★★
★★ **⇒ 「把 MECH 判决链上的写死常量改成现读」这条路, 在【这两道闸】上【现在还走不通】—— 不是因为读不出, 而是因为【它们压根没去读】★★** ★★
★★ **⇒ 「现读入口本身是不是坏的」—— 【不是坏的】; 真正卡住的是【接线 + 缺库时的判据】★★** ★★

### §4.3 · ★【仓内 `.kicad_mod` 数量: 0 (源码区) —— 逐字】★

| 范围 | `.kicad_mod` 数量 | 说明 |
|---|---|---|
| ★**仓源码区 (`MECH/ HW/ SW/ state/ REF/ config/ docs/ …` 全仓, 排除 `tmp/` 与 `.trash/`)★ | ★**0**★ | ★**⇒ 官方库件【一件都不在仓里】★** ★ |
| `tmp/` 下 (★其它 issue 留下的沙盒副本★) | 616 | ★**全部是沙盒产物, 不是仓内容** ★ (★`tmp/iss403/libA|libB/Connector_PinHeader_1.27mm.pretty` 各 278 个, `tmp/iss374_sbx/selftest/T1..T12/_lib/` 各 4 个, `tmp/iss391_sbx/lib*` 等★) |
| 官方真库 (盘上, 仓外) | ★**278**★ | ★`/home/yuewuya/kicad/AppDir/share/kicad/footprints/Connector_PinHeader_1.27mm.pretty/` ★ |

★★ **⇒ 【不可复现性】的准确表述** ★★
> ★**① 源码区 0 个 `.kicad_mod` ⇒ 官方库件不在仓内, 仓【自证不了】自己的写死值对不对** ★
> ★**② 库在【本机 home 下】(`/home/yuewuya/...`) ⇒ 换一台机器 / 换沙盒 ⇒ 这 17 个文件里的绝对路径【全部指空】★**
> ★**③ 但【后果分两种】(★实测, 不是推测★):** ★
> ★　　★**HW 侧 2 道闸 (真读库的) ⇒ fail-closed, rc=1 (缺库就红) —— 安全** ★
> ★　　★**MECH 侧 2 道闸 (不读库的) ⇒ rc=0, 照样 PASS —— 【假绿】⇒ 它们在没装 KiCad 的机器上给的是【无库信息的绿灯】★** ★
> ★**④ ⇒ 「别的机器上这条会怎么判」的答案: 【MECH 侧那 2 道闸【照绿不误】, HW 侧那 2 道闸【会红】(红得对, 只是崩得不够干净)】★** ★

==============================================================================
## §5 · 机器块 + 交 main 的问句
==============================================================================

### §5.1 · 机器块 (★JSON 可解析★)

```json
{
  "issue": "ISS-418",
  "title": "「现读能力」可用性体检 · MECH 判决链写死常量 vs 官方库现读",
  "owner": "mech-lead",
  "generated_at": "2026-11-25",
  "decision_taken_here": "not_decided_here",
  "question": "把 MECH 判决链上的写死常量改成现读这条路, 现在真的走得通吗? 还是说现读的入口本身是坏的?",
  "answer_summary": "路走得通: 现读入口不是坏的, 实跑读得到且与写死值逐字相同 (4.81/2.27 差=0); 真正坏的是 (B1) 能用的 parse_footprint_copper() 是死代码零调用点, (B2) check_debug_seat_3d_fit.py 的 KICAD_LIB/FOOTPRINT_FILE 定义了从未被引用, (B3) check_debug_seat_rework_spec.py L119 注释承诺现读但代码零现读, (B4) 这两道 MECH 闸在库缺失时仍 rc=0 判绿 (假绿, 2/4)",
  "premise_correction": "派活单称 parse_footprint_copper() L187 的过滤条件逐字为 through_hole 且三个 footprint 返回 None —— 本机实读不成立: L195 逐字为 thru_hole, 实跑三个 footprint 全部返回真值 (copper_x 4.81 / 2.27 / 49.26)",
  "official_lib_dir": "/home/yuewuya/kicad/AppDir/share/kicad/footprints/Connector_PinHeader_1.27mm.pretty",
  "official_lib_mod_count": 278,
  "repo_kicad_mod_count_outside_tmp": 0,
  "repo_kicad_mod_count_in_tmp": 616,
  "abs_lib_path_files": 17,
  "entries_total": 27,
  "entries_mentioned_total": 70,
  "entries_dead": 1,
  "cells": ["C01", "C02", "C03", "C04", "C05", "C06", "C07", "C08", "C09", "C10", "C11", "C12", "C13", "C14", "C15", "C16", "C17", "C18", "C19"],
  "cells_lib_derived": 12,
  "cells_diff_zero": 12,
  "cells_diff_nonzero": 0,
  "cells_non_library_marked": 7,
  "live_values": {
    "J_DEBUG": {
      "footprint": "PinHeader_1x04_P1.27mm_Vertical",
      "npads": 4, "ptype": "thru_hole", "pad_mm": [1.0, 1.0], "drill_mm": 0.65, "pitch_mm": 1.27,
      "span_local_y_mm": 3.81, "copper_x_mm": 4.81, "copper_y_mm": 1.0,
      "crtyd": [-1.55, -1.14, 1.55, 4.95], "fab": [-1.05, -0.635, 1.05, 4.445]
    },
    "J_UART": {
      "footprint": "PinHeader_1x02_P1.27mm_Vertical",
      "npads": 2, "ptype": "thru_hole", "pad_mm": [1.0, 1.0], "drill_mm": 0.65, "pitch_mm": 1.27,
      "span_local_y_mm": 1.27, "copper_x_mm": 2.27, "copper_y_mm": 1.0,
      "crtyd": [-1.55, -1.14, 1.55, 2.41], "fab": [-1.05, -0.635, 1.05, 1.905]
    }
  },
  "crit": 0.6,
  "tol_fdm_part": 0.3,
  "crit_plus_tol": 0.9,
  "hardcoded_vs_live": {
    "4.81": {"hardcoded": 4.81, "live": 4.81, "diff": 0.0, "zero": true},
    "2.27": {"hardcoded": 2.27, "live": 2.27, "diff": 0.0, "zero": true}
  },
  "missing_lib_behaviour": {
    "MECH/check_debug_seat_3d_fit.py": {"rc": 0, "last_line": "PASS", "verdict": "FALSE_GREEN", "mechanism": "闸里有 KICAD_LIB 常量但从未被引用 ⇒ 改指不改它"},
    "MECH/check_debug_seat_rework_spec.py": {"rc": 0, "last_line": "PASS", "verdict": "FALSE_GREEN", "mechanism": "闸源码里连一个库路径都没有 ⇒ 无从把库指向不存在目录 ⇒ 天然绿"},
    "HW/check_juart_land_fit.py": {"rc": 1, "last_line": "(no stdout) FileNotFoundError", "verdict": "fail_closed"},
    "HW/check_jdebug_land_fit.py": {"rc": 1, "last_line": "(no stdout) FileNotFoundError", "verdict": "fail_closed"}
  },
  "defects_found": [
    {"id": "B1", "what": "parse_footprint_copper() 零调用点 (死代码·但它【能用】且读数准)", "where": "MECH/check_debug_seat_3d_fit.py L187"},
    {"id": "B2", "what": "KICAD_LIB / FOOTPRINT_FILE 定义了从未被引用", "where": "MECH/check_debug_seat_3d_fit.py L98 / L99"},
    {"id": "B3", "what": "注释承诺现读但代码零现读", "where": "MECH/check_debug_seat_rework_spec.py L119"},
    {"id": "B4", "what": "库缺失时仍 rc=0 判绿 (假绿 2/4)", "where": "MECH/check_debug_seat_3d_fit.py + MECH/check_debug_seat_rework_spec.py"},
    {"id": "B5", "what": "check_debug_seat_rework_spec.py 源码里连一个库路径常量都没有 ⇒ 它的绿灯【结构上】不可能携带库信息", "where": "MECH/check_debug_seat_rework_spec.py (全文件)"}
  ],
  "gate_selftest_cases": [
    {"id": "R1", "case": "pad token 写成 through_hole ⇒ T2 判红", "got_rc": 1},
    {"id": "R2", "case": "库目录不存在 ⇒ T5 fail-closed 判红", "got_rc": 1},
    {"id": "R3", "case": "真相页机器块解析失败 ⇒ T5 判红", "got_rc": 1},
    {"id": "R4", "case": "闸写死值 4.81⇒4.82 ⇒ T3 对拍判红", "got_rc": 1},
    {"id": "R5", "case": "真相页 §3 少登记一格 ⇒ T3 覆盖判红", "got_rc": 1},
    {"id": "R6", "case": "机器块 decision_taken_here≠not_decided_here ⇒ 判红", "got_rc": 1}
  ],
  "evidence_levels": {"官网": 0, "实测": 1, "媒体": 0, "推算": 0, "0数据": 0},
  "boundary": {
    "zero_write_board": true, "zero_write_tables": true, "zero_modify_existing_gates": true,
    "zero_modify_existing_scripts": true, "zero_modify_existing_pages": true,
    "zero_hooked_into_gate_check": true, "zero_outbound": true, "no_self_sign": true
  },
  "sandbox": ["tmp/iss418/", "logs/iss418/"]
}
```

### §5.2 · ★【留给 main 的问句 (★一条都不代拍★)】★

★**Q1** ★**「4.81 / 2.27 要不要改成现读?」**
★**本单只给读数: 现读值 = 4.81 / 2.27, 差 = 0 ⇒ 【写死值是对的】; 但【对的原因】是「没人核对过」而不是「核对过且一致」。**
★**改不改 / 什么时候改 / 改成什么形态 (每次现读 / 现读 + 落表 / 保留写死但加一条对拍闸), 请 main 拍。** ★

★**Q2** ★**「`parse_footprint_copper()` 这个死函数怎么办?」**
★**本单只报: 它【能用】且【读数准】, 但【零调用点】。**
★**接上去 / 删掉 / 留着当库件读入函数, 请 main 拍。** ★
★**★注意: ★它所在的 `MECH/check_debug_seat_3d_fit.py` 是【已签收件】⇒ 要动就得重签 + 留痕 ⇒ 那是 main 的地界, 本单【只报不落】★** ★

★**Q3** ★**「那 2 道假绿闸 (缺库仍 PASS) 要不要现在就改成 fail-closed?」**
★**本单只报: `MECH/check_debug_seat_3d_fit.py` 与 `MECH/check_debug_seat_rework_spec.py` 在库缺失时 rc=0 / 末行 `PASS` ⇒ 在没装 KiCad 的机器上, 它们的绿灯【不携带任何库信息】。**
★**改不改 / 怎么改 (显式 fail-closed / 接上现读后自然 fail-closed / 先登记成 known 限制), 请 main 拍。**

★**Q4** ★**「17 处硬写的绝对库路径要不要治理?」**
★**本单只报路径 (§4.1) + 只报后果 (§4.3), 不给方案。**
★**收成一条可覆盖常量 / 改成环境变量 / 改成相对仓根 / 就这样, 请 main 拍。**

★**Q5** ★**「本单新闸 `MECH/check_live_read_capability_closed.py` 挂不挂 `state/gate_check.py`?」**
★**本单写死零挂链 (★`grep -c check_live_read_capability_closed state/gate_check.py` = 0★)。**
★**挂不挂 / 挂到哪一档 / 什么时候挂, 请 main 拍。**

★**Q6** ★**「派活单里那条被引了三次的前提 (`through_hole` vs `thru_hole` ⇒ 三个 footprint 全 None) 怎么订正?」**
★**本单已在 §0.4 / §2.1 / §2.2 逐字订正。**
★**要不要同步订正 `state/issue_log.yaml` 的 ISS-418 条目 (★本单【不自签】, 没写★), 请 main 拍。**

==============================================================================
## §6 · 复现命令 (★逐条 rc 必须对上★)
==============================================================================

```
python3 state/check_brief_commands.py --brief-file state/dispatch_briefs/ISS-418_mech_live_read_capability.md   # rc=0
python3 MECH/check_live_read_capability_closed.py                             # rc=1 (★红的是现状★)
python3 MECH/check_live_read_capability_closed.py --selftest                  # rc=0 · 末行逐字 ALL TESTS PASS
python3 state/merge.py                                                        # rc=0
python3 state/gate_check.py                                                   # rc=0 · 【Q1】实测 16/18 (★缺的 2 条在 hw-lead 侧·★本单侧 6/6·★计分用的就是本单这份 ISS418★)
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
grep -c check_live_read_capability_closed state/gate_check.py                # 必须 = 0
```

★**机器闸的裸跑 rc 为什么必须是 1**: ★**红的是【现状】不是【设计意图】—— 现状有 2 条真缺陷 (T1 死入口 1 条 + T4 假绿 2 道闸), 在 main 拍板并落修之前, 这道闸就该一直红着。** ★
★**★【Q1】的实话**: ★**`state/gate_check.py` 的 rc = 0; ★【Q1】实测 16/18, 缺的 2 条全在 hw-lead 侧的交接单上 (★不是本单的文件·★边界内不碰·★不代拍★)★; ★本单自己那一份 `mech-lead 6/6 缺: 无`, 且不再回退到 ISS415★** ★

==============================================================================
## §7 · 边界自证 · 收口
==============================================================================

| 项 | 状态 |
|---|---|
| 真相页 | ★**新建** `MECH/BOARD_ONEPASS_LIVE_READ_CAPABILITY.md` (★本页★) ★ |
| 机器闸 | ★**新建** `MECH/check_live_read_capability_closed.py` · 裸跑 rc=1 · `--selftest` rc=0 末行 `ALL TESTS PASS` · ★**零挂链**★ ★ |
| 交卷页 | ★**新建** `HANDOFF/2026-11-25_mech-lead_ISS418_现读能力可用性体检闸.md` ★ |
| 自有分片 | ★**只走 `state/frag_write.py` 写 `state/fragments/mech.yaml`** (★禁止 `open(p,"w")`★) ★ |
| 零写板 | ★**板 md5/size/mtime 未变** ★ |
| 零落表 | ★**三张表 md5 未变** ★ |
| 零改既有闸 / 脚本 / 页正文 | ★**未改** ★ |
| 零挂链 | ★**`grep -c` = 0** ★ |
| 零外发 | ★**零外发** ★ |
| 不代拍 | ★**§5.2 六条问句全部留给 main** ★ |
| 不自签 | ★**未写 `state/issue_log.yaml`** ★ |
| 沙盒只落项目盘 | ★**`tmp/iss418/` + `logs/iss418/`** ★ |
| 不拷官方库进仓 | ★**零 `.kicad_mod` 进仓** ★ |
