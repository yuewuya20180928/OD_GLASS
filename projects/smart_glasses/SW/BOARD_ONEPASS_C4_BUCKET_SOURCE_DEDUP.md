# ★★C4 45 行表的死因源去硬编码 + 45 行终稿 (ISS-428)★★

| 项 | 值 |
|---|---|
| 真相页 | `SW/BOARD_ONEPASS_C4_BUCKET_SOURCE_DEDUP.md` |
| 归属 | sw-lead (软件总工) |
| 签收关系 | ★**本单【不改】ISS-424 / ISS-427 两份已签收页的正文** ★ |
| 生成器 (可重跑) | `SW/tools/build_c4_bucket_table.py` (★`--selftest` 8 条反向用例 + 5 条基线用例★) |
| 被取代者 | `logs/iss322/scripts/build_table45.py` (★历史证据脚本 · ★**本单一字未改**★ · 只用 `ast` 只读取出它的 `PENDING` 键做基线读数★) |
| 硬边界 | ★**零写板 · 零落表 · 零改既有闸判据 · 零改已签收页正文 · 零挂链 · 零外发 · 不代拍** ★ |
| 机器可读块 | ★`iss428-c4-bucket-table` (★本页末尾 ★)★ |

> ★**本页只回答一个问题**: ★**「C4 那张 45 行表的【死因】能不能不再写死在源码里?」** ★
> ★**答**: ★**能 —— 死因来源从「一张硬编码字典」改成「查已落表状态」** ★

---

## §0 一句话结论

★**死因不再写死在源码里** ⇒ 本单把死因源从 `logs/iss322/scripts/build_table45.py` L83~L93 的 ★**硬编码 `PENDING` 字典 (5 条)**★ 换成 ★**查已落表状态**★ (已落表网表行 / 已落表 BOM 行 / 板面已锁坐标 / need 键答没答 / 已签收真相页) ⇒

| 死因类别 | 去硬编码前 (★ISS-322 口径★) | ★**去硬编码后 (★本单终稿★)**★ | 含义 |
|---|---:|---:|---|
| ★**A 真死因 (待外部拍板)** ★ | 5 | ★**4** ★ | `SPI_SCLK_BOOT` `SPI_MOSI_BOOT` `SPI_MISO_BOOT` (等老板拍 Q3) + `KEY_CAM` (等产品拍 CAM 键做不做) |
| B 几何/板面死因 (不可布) | 22 | ★**24** ★ | 21 条 DSI/CSI 高速腿 + `LED_G` + `LED_G_D` |
| ★**C 死因已收口 (SW 侧可收)** ★ | 0 | ★**4** ★ | `PWR_GOOD` `ID_DETECT_0` `ID_DETECT_1` `BAT_DET` |
| ★**D 板面缺源 (转 hw-lead 侧)** ★ | 0 | ★**1** ★ | `LIGHT_5V` (板面无 5V 源 ⇒ 相机 VCC5V 无源) |
| E 无死因 (算法可解) | 18 | ★**12** ★ | 端点可出 + 走廊中段被堵 ⇒ 布线器侧算法自解 |
| ★**桶分布** ★ | 可布 18 / 不可布 22 / 不可判 5 | ★**可布 17 / 不可布 24 / 不可判 4** ★ | ★**45 条去硬编码后【真死因】= 4 条 (不是 5 条)★** |

★**⇒ 老板要看的那个数 = 「还有几条真死因」= 4 条** (★全部是【等外部拍板】, 不是【查不到】★) ⇒ ★**这 4 条一条都不归 SW 侧, 一条都不归 MECH 侧** ★

★**⇒ 45 行终稿的 `c4_disposition` 全空 (45/45)** ⇒ ★**分级结果仍是老板的活, 本单一件不代拍** ★

---

## §1 死因源改造前后对比

### §1-1 病灶: ★**死因写死在源码里** ★

★**ISS-322 作业包的落桶脚本 `logs/iss322/scripts/build_table45.py` L83~L93 用了一张硬编码 `PENDING` 字典** ★ ⇒ 本单 ★**用 `ast` 只读解析**(★不 import · 不执行副作用 · 不改一个字★)取出的键 = ★**5 条**: `BAT_DET` `LED_G` `LED_G_D` `LIGHT_5V` `PWR_GOOD` ★

★**为什么这是病灶 (★ISS-427 §B5-11 实测 + 本单复核★)**: ★**死因一旦写死, 裁决一落地它不会跟着走** ★

| # | 网名 | ★**硬编码登记的死因** ★ | ★**今天盘上的实际状态** ★ | 过期? |
|---:|---|---|---|---|
| 1 | `BAT_DET` | A1 终点未定义 | ★**A1=V-3 已拍 E (100k+60k+100nF) 并已落表 (2026-11-17 09:49)** ★ | ★**是** ★ |
| 2 | `PWR_GOOD` | W-4 Q_PG.3 极性未定 | ★**W-4=G-1 已由老板 2026-11-17 09:49 拍「写法 A」并真落表** ★ | ★**是** ★ |
| 3 | `LED_G_D` | 落位未定 | ★**main 2026-11-25 裁「假设 B 位置不动」** ★ | ★**是** ★ |
| 4 | `LED_G` | 逃逸策略未定 | 逃逸策略仍未定 ⇒ ★**但归属已从「口径未定」落到「hw-lead 侧逃逸策略」** ★ | 口径变了 |
| 5 | `LIGHT_5V` | 口径未定 | ★**板面 LIGHT_5V 网只有 3 个焊盘且无 5V 源 ⇒ 相机 VCC5V 无源** ★ | 口径变了 |

★**⇒ ISS-322 那 5 条「不可判」里, ★**3 条是过期登记** ★ ⇒ ★**所以「不可判 = 5」这个数是【没跟上落表】的产物, 不是现状** ★ ⇒ ★**本单把死因源换成「查已落表状态」⇒ 这类过期会自己消失, 不用等人记得回来改源码** ★

### §1-2 改造后: 死因从哪来 (★4 个只读查询面★)

| 查询面 | 只读数据源 | 机器问的问题 | 本单实测覆盖 |
|---|---|---|---|
| ① 已落表网表行 | `HW/netlist_v1.csv` | 这条网的端点行在不在? 有没有裁决 note? | 45/45 行网表行全部命中 (`n_net_rows` ≥ 1) |
| ② 已落表 BOM 行 | `HW/BOM_v1.csv` | 位号是必装还是 DNP? 型号待定还是已定型? | DNP 位号集合 + 待定型位号集合逐行给出 |
| ③ 已锁坐标 | `HW/PCB/demo_mainboard.kicad_pcb` | 封装在板上的 (x, y) 锁没锁? 直线段多长? | 逐位号给 `locked` / `unlocked` 名单 |
| ④ 已拍裁决 / 待拍 | `state/fragments/*.yaml` + 已签收真相页 | need 键答没答? 已签收页给没给逐条裁决? | 5 个死因类别 A~E 全部由探针派生 |

★**死因类别判据 (★逐条可复算·零写死字典★)**: ★**A** = 桶=不可判 且 归属∈{老板待拍, 产品决策} 且 对应 need 键 ★**实测确实还没答** ★ · ★**B** = 桶=不可布 · ★**C** = 归属=SW 侧可收 · ★**D** = 桶=可布 但归属=hw-lead 侧 (端点已定 · 板面缺器件/缺源) · ★**E** = 桶=可布 且归属=布线器侧 ★

### §1-3 分布对比 (★老板要的那个数★)


| 口径 | 去硬编码前 (★ISS-322 硬编码 PENDING 口径★) | 去硬编码后 (★查已落表状态★) |
|---|---:|---:|
| 桶 `可布` | 18 | 17 |
| 桶 `不可布` | 22 | 24 |
| 桶 `不可判` | 5 | 4 |
| 死因类别 **A** | 5 | 4 |
| 死因类别 **B** | 22 | 24 |
| 死因类别 **C** | 0 | 4 |
| 死因类别 **D** | 0 | 1 |
| 死因类别 **E** | 18 | 12 |

★**逐条对比 (★45 行·全列★)**

| # | 网名 | 前桶 | 前 fw | 前死因类别 | 后桶 | 后 fw | 后死因类别 | 变了? |
|---:|---|---|---|---|---|---|---|---|
| 1 | `LIGHT_3V3` | 可布 | 用 | E | **可布** | 用 | **E** | 否 |
| 2 | `LIGHT_5V` | 不可判 | 用 | A | **可布** | 用 | **D** | ★是★ |
| 3 | `CSI_D0_D1_P` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 4 | `I2C_A_SDA` | 可布 | 用 | E | **可布** | 用 | **E** | 否 |
| 5 | `PWR_GOOD` | 不可判 | 用 | A | **可布** | 用 | **C** | ★是★ |
| 6 | `CSI_D0_D0_N` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 7 | `CSI_D0_D0_N` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 8 | `ID_DETECT_1` | 可布 | 不可判 | E | **可布** | 用 | **C** | ★是★ |
| 9 | `SPI_SCLK_BOOT` | 可布 | 不可判 | E | **不可判** | 不可判 | **A** | ★是★ |
| 10 | `SPI_MOSI_BOOT` | 可布 | 不可判 | E | **不可判** | 不可判 | **A** | ★是★ |
| 11 | `SPI_MISO_BOOT` | 可布 | 不可判 | E | **不可判** | 不可判 | **A** | ★是★ |
| 12 | `ID_DETECT_0` | 可布 | 不可判 | E | **可布** | 用 | **C** | ★是★ |
| 13 | `CSI_D0_D3_N` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 14 | `CSI_D0_D2_N` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 15 | `CSI_D0_D2_P` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 16 | `CSI_D0_D1_N` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 17 | `I2C_A_SCL` | 可布 | 用 | E | **可布** | 用 | **E** | 否 |
| 18 | `CAM_RESET_N` | 可布 | 用 | E | **可布** | 用 | **E** | 否 |
| 19 | `I2C_B_SCL` | 可布 | 用 | E | **可布** | 用 | **E** | 否 |
| 20 | `I2C_B_SCL` | 可布 | 用 | E | **可布** | 用 | **E** | 否 |
| 21 | `I2C_B_SDA` | 可布 | 用 | E | **可布** | 用 | **E** | 否 |
| 22 | `DSI_D0_D1_P_SRC` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 23 | `DSI_D0_D1_P` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 24 | `DSI_D0_D0_P_SRC` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 25 | `DSI_D0_D0_P` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 26 | `FSIN_OUT` | 可布 | 不用 | E | **可布** | 不用 | **E** | 否 |
| 27 | `BAT_DET` | 不可判 | 用 | A | **可布** | 用 | **C** | ★是★ |
| 28 | `LED_G` | 不可判 | 不可判 | A | **不可布** | 用 | **B** | ★是★ |
| 29 | `KEY_CAM` | 可布 | 不可判 | E | **不可判** | 不可判 | **A** | ★是★ |
| 30 | `CSI_D0_D3_N_SRC` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 31 | `DSI_D0_D1_N` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 32 | `DSI_D0_CK_N` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 33 | `DSI_D0_CK_P` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 34 | `DSI_D0_D0_N` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 35 | `DSI_D0_D2_N` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 36 | `JTAG_TDI` | 可布 | 用 | E | **可布** | 用 | **E** | 否 |
| 37 | `LED_G_D` | 不可判 | 用 | A | **不可布** | 用 | **B** | ★是★ |
| 38 | `DSI_D0_D2_N_SRC` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 39 | `DSI_D0_D1_N_SRC` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 40 | `DSI_D0_D0_N_SRC` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 41 | `USB_CC2` | 可布 | 用 | E | **可布** | 用 | **E** | 否 |
| 42 | `CSI_D0_D0_N_SRC` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 43 | `CSI_D0_D1_N_SRC` | 不可布 | 用 | B | **不可布** | 用 | **B** | 否 |
| 44 | `UART_RX` | 可布 | 用 | E | **可布** | 用 | **E** | 否 |
| 45 | `DSI_D0_D3_N_SRC` | 可布 | 用 | E | **可布** | 用 | **E** | 否 |

### §1-4 逐条对比 (★45 行·全列★)

| # | 网名 | 前桶 | 前死因 | 后桶 | 后死因类别 | 后死因 | 归属 |
|---:|---|---|---|---|---|---|---|
| 1 | `LIGHT_3V3` | 可布 | 算法可解 — 端点可出 + 走廊中段被堵 | **可布** | **E** | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) |
| 2 | `LIGHT_5V` | 不可判 | 口径未定 (ISS-322 作业包 §3-S8 已登记 5 条死因) | **可布** | **D** | 板面 LIGHT_5V 网只有 3 个焊盘且无 5V 源 ⇒ 相机 VCC5V 无源; D_ESD_LIGHT 是 2 脚对地 ESD 不是过路器件 | hw-lead 侧 |
| 3 | `CSI_D0_D1_P` | 不可布 | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 |
| 4 | `I2C_A_SDA` | 可布 | 算法可解 — 端点可出 + 走廊中段被堵 | **可布** | **E** | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) |
| 5 | `PWR_GOOD` | 不可判 | 口径未定 (ISS-322 作业包 §3-S8 已登记 5 条死因) | **可布** | **C** | W-4=G-1 已由老板 2026-11-17 09:49 拍「写法 A」并真落表 ⇒ ISS-322 的「W-4 Q_PG.3 极性未定」已过期 | SW 侧可收 |
| 6 | `CSI_D0_D0_N` | 不可布 | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 |
| 7 | `CSI_D0_D0_N` | 不可布 | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 |
| 8 | `ID_DETECT_1` | 可布 | 算法可解 — 端点可出 + 走廊中段被堵 | **可布** | **C** | 本单自研究已收; 剩余 = 编码网络要改成 0~1.8V 分压码 (hw-lead) | SW 侧可收 |
| 9 | `SPI_SCLK_BOOT` | 可布 | 算法可解 — 端点可出 + 走廊中段被堵 | **不可判** | **A** | q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期) | 老板待拍 |
| 10 | `SPI_MOSI_BOOT` | 可布 | 算法可解 — 端点可出 + 走廊中段被堵 | **不可判** | **A** | q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期) | 老板待拍 |
| 11 | `SPI_MISO_BOOT` | 可布 | 算法可解 — 端点可出 + 走廊中段被堵 | **不可判** | **A** | q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期) | 老板待拍 |
| 12 | `ID_DETECT_0` | 可布 | 算法可解 — 端点可出 + 走廊中段被堵 | **可布** | **C** | 本单自研究已收 (ISS-424 的「零数据 · 要不要问原厂」已不成立); 剩余 = 编码网络要改成 0~1.8V 分压码 (hw-lead) | SW 侧可收 |
| 13 | `CSI_D0_D3_N` | 不可布 | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 |
| 14 | `CSI_D0_D2_N` | 不可布 | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 |
| 15 | `CSI_D0_D2_P` | 不可布 | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 |
| 16 | `CSI_D0_D1_N` | 不可布 | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 |
| 17 | `I2C_A_SCL` | 可布 | 算法可解 — 端点可出 + 走廊中段被堵 | **可布** | **E** | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) |
| 18 | `CAM_RESET_N` | 可布 | 算法可解 — 端点可出 + 走廊中段被堵 | **可布** | **E** | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) |
| 19 | `I2C_B_SCL` | 可布 | 算法可解 — 端点可出 + 走廊中段被堵 | **可布** | **E** | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) |
| 20 | `I2C_B_SCL` | 可布 | 算法可解 — 端点可出 + 走廊中段被堵 | **可布** | **E** | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) |
| 21 | `I2C_B_SDA` | 可布 | 算法可解 — 端点可出 + 走廊中段被堵 | **可布** | **E** | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) |
| 22 | `DSI_D0_D1_P_SRC` | 不可布 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 |
| 23 | `DSI_D0_D1_P` | 不可布 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 |
| 24 | `DSI_D0_D0_P_SRC` | 不可布 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 |
| 25 | `DSI_D0_D0_P` | 不可布 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 |
| 26 | `FSIN_OUT` | 可布 | 算法可解 — 端点可出 + 走廊中段被堵 | **可布** | **E** | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) |
| 27 | `BAT_DET` | 不可判 | 口径未定 (ISS-322 作业包 §3-S8 已登记 5 条死因) | **可布** | **C** | A1=V-3 已拍 E (100k+60k+100nF) 并已落表 ⇒ ISS-322 的「A1 终点未定义」已过期 | SW 侧可收 |
| 28 | `LED_G` | 不可判 | 口径未定 (ISS-322 作业包 §3-S8 已登记 5 条死因) | **不可布** | **B** | J_SOM_P4 0.40mm 针距 ⇒ LED_G/LED_B 边缘净距 0.200mm ⇒ 挪 D_LED_G 解不了 ⇒ 归 hw-lead 逃逸策略 (不是 MECH) | hw-lead 侧 |
| 29 | `KEY_CAM` | 可布 | 算法可解 — 端点可出 + 走廊中段被堵 | **不可判** | **A** | ISS-424 §6 Q-F 已问过 (产品做不做 CAM 键) | 产品决策 |
| 30 | `CSI_D0_D3_N_SRC` | 不可布 | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 |
| 31 | `DSI_D0_D1_N` | 不可布 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 |
| 32 | `DSI_D0_CK_N` | 不可布 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 |
| 33 | `DSI_D0_CK_P` | 不可布 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 |
| 34 | `DSI_D0_D0_N` | 不可布 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 |
| 35 | `DSI_D0_D2_N` | 不可布 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 |
| 36 | `JTAG_TDI` | 可布 | 算法可解 — 端点可出 + 走廊中段被堵 | **可布** | **E** | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) |
| 37 | `LED_G_D` | 不可判 | 口径未定 (ISS-322 作业包 §3-S8 已登记 5 条死因) | **不可布** | **B** | 93.492727 mm 直线段几何钉死 (93.30 mm 全是 X 向 = 跨板宽) | hw / 布线器 侧 |
| 38 | `DSI_D0_D2_N_SRC` | 不可布 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 |
| 39 | `DSI_D0_D1_N_SRC` | 不可布 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 |
| 40 | `DSI_D0_D0_N_SRC` | 不可布 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 |
| 41 | `USB_CC2` | 可布 | 算法可解 — 端点可出 + 走廊中段被堵 | **可布** | **E** | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) |
| 42 | `CSI_D0_D0_N_SRC` | 不可布 | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 |
| 43 | `CSI_D0_D1_N_SRC` | 不可布 | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | **不可布** | **B** | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 |
| 44 | `UART_RX` | 可布 | 算法可解 — 端点可出 + 走廊中段被堵 | **可布** | **E** | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) |
| 45 | `DSI_D0_D3_N_SRC` | 可布 | 算法可解 — 端点可出 + 走廊中段被堵 | **可布** | **E** | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) |

---

## §2 45 行终稿表 (★机器生成 · 零代拍★)

| # | 网名 | bucket_c4 | fw_verdict | 死因类别 | 死因 | 归属 | 置信度 | 条件式 (若拍 X 则桶变 Y) | c4_disposition |
|---:|---|---|---|---|---|---|---|---|---|
| 1 | `LIGHT_3V3` | **可布** | 用 | E | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) | 高 | — |  |
| 2 | `LIGHT_5V` | **可布** | 用 | D | 板面 LIGHT_5V 网只有 3 个焊盘且无 5V 源 ⇒ 相机 VCC5V 无源; D_ESD_LIGHT 是 2 脚对地 ESD 不是过路器件 | hw-lead 侧 | 低 | 若 hw-lead 补 5V 源并改走线 ⇒ 桶 = 可布; 若改「相机由另一侧供电」⇒ 终点要重写 ⇒ 桶退回不可判 |  |
| 3 | `CSI_D0_D1_P` | **不可布** | 用 | B | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 4 | `I2C_A_SDA` | **可布** | 用 | E | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) | 高 | — |  |
| 5 | `PWR_GOOD` | **可布** | 用 | C | W-4=G-1 已由老板 2026-11-17 09:49 拍「写法 A」并真落表 ⇒ ISS-322 的「W-4 Q_PG.3 极性未定」已过期 | SW 侧可收 | 中 | 若板面不按写法 A 重画 (维持 pad3=PWR_GOOD) ⇒ G/D 对调 ⇒ PG 高低都关 ⇒ 桶 = 不可布 |  |
| 6 | `CSI_D0_D0_N` | **不可布** | 用 | B | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 7 | `CSI_D0_D0_N` | **不可布** | 用 | B | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 8 | `ID_DETECT_1` | **可布** | 用 | C | 本单自研究已收; 剩余 = 编码网络要改成 0~1.8V 分压码 (hw-lead) | SW 侧可收 | 中 | 同 ID_DETECT_0 |  |
| 9 | `SPI_SCLK_BOOT` | **不可判** | 不可判 | A | q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期) | 老板待拍 | 低 | 若 Q3 拍「只 ADB push」⇒ J_BOOT1 整件 DNP ⇒ 无功能后果 ⇒ 建议 fw_verdict=不用 + bucket_c4=可布; 若拍「外挂 SPI-NOR」⇒ bucket_c4=不可布 (必须布通, 断了=砖) |  |
| 10 | `SPI_MOSI_BOOT` | **不可判** | 不可判 | A | q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期) | 老板待拍 | 低 | 同 SPI_SCLK_BOOT |  |
| 11 | `SPI_MISO_BOOT` | **不可判** | 不可判 | A | q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期) | 老板待拍 | 低 | 同 SPI_SCLK_BOOT |  |
| 12 | `ID_DETECT_0` | **可布** | 用 | C | 本单自研究已收 (ISS-424 的「零数据 · 要不要问原厂」已不成立); 剩余 = 编码网络要改成 0~1.8V 分压码 (hw-lead) | SW 侧可收 | 中 | 若不改编码网络 ⇒ 读出来恒为满量程/过压 ⇒ 桶虽仍可布, 但功能后果要写「板型识别失效 + SoC 球位过压风险」 |  |
| 13 | `CSI_D0_D3_N` | **不可布** | 用 | B | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 14 | `CSI_D0_D2_N` | **不可布** | 用 | B | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 15 | `CSI_D0_D2_P` | **不可布** | 用 | B | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 16 | `CSI_D0_D1_N` | **不可布** | 用 | B | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 17 | `I2C_A_SCL` | **可布** | 用 | E | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) | 高 | — |  |
| 18 | `CAM_RESET_N` | **可布** | 用 | E | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) | 高 | — |  |
| 19 | `I2C_B_SCL` | **可布** | 用 | E | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) | 高 | — |  |
| 20 | `I2C_B_SCL` | **可布** | 用 | E | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) | 高 | — |  |
| 21 | `I2C_B_SDA` | **可布** | 用 | E | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) | 高 | — |  |
| 22 | `DSI_D0_D1_P_SRC` | **不可布** | 用 | B | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 23 | `DSI_D0_D1_P` | **不可布** | 用 | B | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 24 | `DSI_D0_D0_P_SRC` | **不可布** | 用 | B | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 25 | `DSI_D0_D0_P` | **不可布** | 用 | B | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 26 | `FSIN_OUT` | **可布** | 不用 | E | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) | 中 | — |  |
| 27 | `BAT_DET` | **可布** | 用 | C | A1=V-3 已拍 E (100k+60k+100nF) 并已落表 ⇒ ISS-322 的「A1 终点未定义」已过期 | SW 侧可收 | 中 | 若 A1/V-3 改回 1M+1M ⇒ 终点不变, 桶仍可布, 但功能后果改写为「电池电压测不到」 |  |
| 28 | `LED_G` | **不可布** | 用 | B | J_SOM_P4 0.40mm 针距 ⇒ LED_G/LED_B 边缘净距 0.200mm ⇒ 挪 D_LED_G 解不了 ⇒ 归 hw-lead 逃逸策略 (不是 MECH) | hw-lead 侧 | 中 | 同 C4-3 |  |
| 29 | `KEY_CAM` | **不可判** | 不可判 | A | ISS-424 §6 Q-F 已问过 (产品做不做 CAM 键) | 产品决策 | 低 | 若产品拍「不做」⇒ 建议 fw_verdict=不用 + bucket_c4=可布, 且 SW 侧须把 KEY_CAM 从 SW/tools/check_debug_header_fw_impact.py 的必检网表摘掉; 若拍「做」⇒ bucket_c4=可布 + FW 判据 = GPIO 边沿 + RC 消抖 + 长按 |  |
| 30 | `CSI_D0_D3_N_SRC` | **不可布** | 用 | B | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 31 | `DSI_D0_D1_N` | **不可布** | 用 | B | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 32 | `DSI_D0_CK_N` | **不可布** | 用 | B | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 33 | `DSI_D0_CK_P` | **不可布** | 用 | B | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 34 | `DSI_D0_D0_N` | **不可布** | 用 | B | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 35 | `DSI_D0_D2_N` | **不可布** | 用 | B | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 36 | `JTAG_TDI` | **可布** | 用 | E | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) | 高 | — |  |
| 37 | `LED_G_D` | **不可布** | 用 | B | 93.492727 mm 直线段几何钉死 (93.30 mm 全是 X 向 = 跨板宽) | hw / 布线器 侧 | 中 | 若 D_LED_G 挪位 (推翻 main 的假设 B) ⇒ 段长重算 ⇒ 桶重新判; 若位置不动 ⇒ 桶 = 不可布 |  |
| 38 | `DSI_D0_D2_N_SRC` | **不可布** | 用 | B | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 39 | `DSI_D0_D1_N_SRC` | **不可布** | 用 | B | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 40 | `DSI_D0_D0_N_SRC` | **不可布** | 用 | B | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 41 | `USB_CC2` | **可布** | 用 | E | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) | 高 | — |  |
| 42 | `CSI_D0_D0_N_SRC` | **不可布** | 用 | B | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 43 | `CSI_D0_D1_N_SRC` | **不可布** | 用 | B | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 | 中 | — |  |
| 44 | `UART_RX` | **可布** | 用 | E | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) | 高 | — |  |
| 45 | `DSI_D0_D3_N_SRC` | **可布** | 用 | E | 算法可解 — 端点可出 + 走廊中段被堵 | 布线器侧 (算法自解) | 中 | — |  |

### §2-1 列定义

| 列 | 口径 | 谁写 |
|---|---|---|
| `#` | ISS-424 45 行表的行号 (★45 条 unc item · 43 个网名 ⇒ 有 2 个网名各占 2 行★) | 已签收页 |
| `网名` | 板面网名 | 已签收页 |
| `bucket_c4` | ★**C4 三桶之一: 可布 / 不可布 / 不可判** ★ | 死因派生 (本单) 或 已签收页逐条裁决 |
| `fw_verdict` | ★**固件侧判定: 用 / 不用 / 不可判** ★ | 已签收页 |
| `死因类别` | A/B/C/D/E (★§1-2 判据★) | ★**本单机器派生** ★ |
| `死因` | 逐字死因描述 | 已签收页 (★ISS-427 逐条表 + ISS-424 追加块★) |
| `归属` | SW 侧可收 / hw-lead 侧 / hw·布线器侧 / 老板待拍 / 产品决策 | 已签收页 |
| `置信度` | 高 / 中 / 低 | 已签收页 |
| `条件式` | ★**「拍 X 则桶变 Y」★ · 只有 4 行不可判条带** ★ | 已签收页 |
| `c4_disposition` | ★**一律留空 = 老板未拍** ★ | ★**本单 45 行全空 (自检项)** ★ |

### §2-2 分布与自守

| 维度 | 分布 |
|---|---|
| 桶 | ★可布 17 / 不可布 24 / 不可判 4★ (三桶之外零个) |
| 固件判定 | 用 40 / 不用 1 (`FSIN_OUT`) / 不可判 4 |
| 死因类别 | A 4 / B 24 / C 4 / D 1 / E 12 |
| 归属 | 布线器侧 (算法自解) 12 / hw·布线器侧 23 / SW 侧可收 4 / hw-lead 侧 2 / 老板待拍 3 / 产品决策 1 |
| 置信度 | 高 10 / 中 30 / 低 5 (★低 5 条 = 4 条不可判 + `LIGHT_5V`★) |
| 证据等级 | [实测] 14 / [实测]+[推算] 26 / [实测]+[官网] 3 / [实测]+[官网]+[媒体] 2 (★零 [0数据]★) |
| `bucket_status` | ★**45 行全部 = 「建议」** ★ |
| `c4_disposition` | ★**45 行全部留空** ★ |
| 死因来源 | 已签收真相页 (ISS-427 逐条表 + ISS-424 追加块) 11 行 + 已签收真相页 (ISS-424 45 行表) 34 行 |

---

## §3 ★**4 行条件式**★ (★桶=不可判 · 必须写清「拍 X 则桶变 Y」· 一件不代拍★)

★**这 4 行是整张表里唯一【等外部拍板】的真死因 (死因类别 A)· 全部带条件式 · 全部 `c4_disposition` 留空** ★

| # | 网名 | 死因 | 归属 | need 键 | ★**条件式 (拍 X 则桶变 Y)** ★ | 证据等级 | 出处 |
|---:|---|---|---|---|---|---|---|
| 9 | `SPI_SCLK_BOOT` | q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期) | 老板待拍 | ★**`q3_storage_and_audio`** ★ | 若 Q3 拍「只 ADB push」⇒ J_BOOT1 整件 DNP ⇒ 无功能后果 ⇒ 建议 fw_verdict=不用 + bucket_c4=可布; 若拍「外挂 SPI-NOR」⇒ bucket_c4=不可布 (必须布通, 断了=砖) | [实测] | HW/netlist_v1.csv:202 · HW/netlist_v1_pins.csv:186 |
| 10 | `SPI_MOSI_BOOT` | q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期) | 老板待拍 | ★**`q3_storage_and_audio`** ★ | 同 SPI_SCLK_BOOT | [实测] | HW/netlist_v1.csv:206 · HW/netlist_v1_pins.csv:188 |
| 11 | `SPI_MISO_BOOT` | q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期) | 老板待拍 | ★**`q3_storage_and_audio`** ★ | 同 SPI_SCLK_BOOT | [实测] | HW/netlist_v1.csv:208 · HW/netlist_v1_pins.csv:189 |
| 29 | `KEY_CAM` | ISS-424 §6 Q-F 已问过 (产品做不做 CAM 键) | 产品决策 | ★**产品拍板 (`iss427_key_cam_gate_removal_conditioned_on_product_decision`)** ★ | 若产品拍「不做」⇒ 建议 fw_verdict=不用 + bucket_c4=可布, 且 SW 侧须把 KEY_CAM 从 SW/tools/check_debug_header_fw_impact.py 的必检网表摘掉; 若拍「做」⇒ bucket_c4=可布 + FW 判据 = GPIO 边沿 + RC 消抖 + 长按 | [实测] | HW/netlist_v1.csv:324 · HW/netlist_v1.csv:325 |

### §3-1 ★**这 4 条为什么是「等拍板」而不是「查不到」** ★

| 网名 | ★**机器读数: need 键答没答** ★ | 结论 |
|---|---|---|
| `SPI_SCLK_BOOT` / `SPI_MOSI_BOOT` / `SPI_MISO_BOOT` | ★**`q3_storage_and_audio` 在 `state/fragments/hw.yaml` 里 `to=boss` · `due 2026-10-27` · ★**至今零 answer** ★** ⇒ 实测 answered=0 | 老板待拍 (★**Q3 = 存储方案: 只 ADB push 还是外挂 SPI-NOR**★) |
| `KEY_CAM` | ★**ISS-424 §6 Q-F 已问过 (产品做不做 CAM 键)** ★ · ★**本单实测 `state/fragments/pm.yaml` 里 `iss427_key_cam_gate_removal_conditioned_on_product_decision` = `to=sw-lead` / `waiting_on=boss` · ★**明确写着「老板拍板之前 sw-lead 什么都不做」** ★ | 产品决策 (★**CAM 键做不做**★) |

### §3-2 ★**这 4 条的桶值方向已按 main 2026-11-30 02:2x 的点头订正** ★

★**main 已对 ISS-427 §B5-11 点头**: ★**ISS-424 §4-1 判据与 §4-2 现值不自洽 ⇒ 以 §4-1 为准 ⇒ 4 行 (`SPI_SCLK_BOOT` / `SPI_MOSI_BOOT` / `SPI_MISO_BOOT` / `KEY_CAM`) 的桶值方向「可布 → 不可判」予以采纳** ★ (★口径自洽修正 · 不是替老板拍板 · 4 行仍全带条件式★) ⇒ ★**本表 §2 的桶值与该裁决逐条一致 (本单自检项: 追加块桶值 vs ISS-427 逐条表桶值冲突 ⇒ 必须红)★ ★

---

## §4 ★**剩余真死因归属表**★ (★老板要的那个数 = 4 条·逐条点名归属★)

### §4-1 A 类 · 真死因 (★待外部拍板★) = ★**4 条** ★

| # | 网名 | 归属 | 死因 | need 键 | 老板不拍的后果 |
|---:|---|---|---|---|---|
| 9 | `SPI_SCLK_BOOT` | 老板待拍 | q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期) | ★**`q3_storage_and_audio`** ★ (★`hw.yaml` · `to=boss` · `due 2026-10-27` · 实测 answered=0★) | ★**C4 清单这一行填不出来 ⇒ 投板前必须有一拍** ★ |
| 10 | `SPI_MOSI_BOOT` | 老板待拍 | q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期) | ★**`q3_storage_and_audio`** ★ (★`hw.yaml` · `to=boss` · `due 2026-10-27` · 实测 answered=0★) | ★**C4 清单这一行填不出来 ⇒ 投板前必须有一拍** ★ |
| 11 | `SPI_MISO_BOOT` | 老板待拍 | q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期) | ★**`q3_storage_and_audio`** ★ (★`hw.yaml` · `to=boss` · `due 2026-10-27` · 实测 answered=0★) | ★**C4 清单这一行填不出来 ⇒ 投板前必须有一拍** ★ |
| 29 | `KEY_CAM` | 产品决策 | ISS-424 §6 Q-F 已问过 (产品做不做 CAM 键) | ★**产品拍板 (`iss427_key_cam_gate_removal_conditioned_on_product_decision`)** ★ | ★**C4 清单这一行填不出来 ⇒ 投板前必须有一拍** ★ |

### §4-2 C 类 · 死因已收口 (★SW 侧可收★) = ★**4 条** ★

| # | 网名 | 死因 | 收口凭据 | 剩余动作 | 归属 |
|---:|---|---|---|---|---|
| 5 | `PWR_GOOD` | W-4=G-1 已由老板 2026-11-17 09:49 拍「写法 A」并真落表 ⇒ ISS-322 的「W-4 Q_PG.3 极性未定」已过期 | ★**已落表 / 已签收** ★ | ★**若板面不按写法 A 重画 ⇒ G/D 对调 ⇒ PG 高低都关** ★ | SW 侧可收 |
| 8 | `ID_DETECT_1` | 本单自研究已收; 剩余 = 编码网络要改成 0~1.8V 分压码 (hw-lead) | ★**已落表 / 已签收** ★ | ★**编码网络要改成 0~1.8V 分压码 (hw-lead)** ★ | SW 侧可收 |
| 12 | `ID_DETECT_0` | 本单自研究已收 (ISS-424 的「零数据 · 要不要问原厂」已不成立); 剩余 = 编码网络要改成 0~1.8V 分压码 (hw-lead) | ★**已落表 / 已签收** ★ | ★**编码网络要改成 0~1.8V 分压码 (hw-lead)** ★ | SW 侧可收 |
| 27 | `BAT_DET` | A1=V-3 已拍 E (100k+60k+100nF) 并已落表 ⇒ ISS-322 的「A1 终点未定义」已过期 | ★**已落表 / 已签收** ★ | ★**无 (只条件式写明「若改回去则后果改写」)★ | SW 侧可收 |

### §4-3 D 类 · 板面缺源 (★转 hw-lead 侧★) = ★**1 条** ★

| # | 网名 | 死因 | 归属 | 条件式 |
|---:|---|---|---|---|
| 2 | `LIGHT_5V` | 板面 LIGHT_5V 网只有 3 个焊盘且无 5V 源 ⇒ 相机 VCC5V 无源; D_ESD_LIGHT 是 2 脚对地 ESD 不是过路器件 | hw-lead 侧 | 若 hw-lead 补 5V 源并改走线 ⇒ 桶 = 可布; 若改「相机由另一侧供电」⇒ 终点要重写 ⇒ 桶退回不可判 |

### §4-4 B 类 · 几何/板面死因 (★不可布★) = ★**24 条** ★

| 分组 | 条数 | 网名 | 归属 |
|---|---:|---|---|
| DSI 高速腿 (显示) | 12 | `DSI_D0_D1_P_SRC` `DSI_D0_D1_P` `DSI_D0_D0_P_SRC` `DSI_D0_D0_P` `DSI_D0_D1_N` `DSI_D0_CK_N` `DSI_D0_CK_P` `DSI_D0_D0_N` `DSI_D0_D2_N` `DSI_D0_D2_N_SRC` `DSI_D0_D1_N_SRC` `DSI_D0_D0_N_SRC` | hw / 布线器 侧 |
| CSI 高速腿 (相机) | 10 | `CSI_D0_D1_P` `CSI_D0_D0_N` `CSI_D0_D0_N` `CSI_D0_D3_N` `CSI_D0_D2_N` `CSI_D0_D2_P` `CSI_D0_D1_N` `CSI_D0_D3_N_SRC` `CSI_D0_D0_N_SRC` `CSI_D0_D1_N_SRC` | hw / 布线器 侧 |
| LED 腿 | 2 | `LED_G` `LED_G_D` | hw / 布线器 侧 / hw-lead 侧 |
| ★**合计** ★ | ★**24** ★ | — | — |

### §4-5 ★**归属分布 (45 行)** ★

| 归属 | 条数 | 桶 | 是不是 SW 侧的活 |
|---|---:|---|---|
| 布线器侧 (算法自解) | 12 | 可布 | ★**不是** (布线器侧算法自解) ★ |
| hw / 布线器 侧 | 23 | 不可布 | ★**不是** ★ |
| SW 侧可收 | 4 | 可布 | ★**是** ★ (★这 4 条死因已经不在了·SW 侧只需认领·不欠功能★) ★ |
| hw-lead 侧 | 2 | 可布 (1) / 不可布 (1) | ★**不是** ★ |
| 老板待拍 | 3 | 不可判 | ★**不是** ★ |
| 产品决策 | 1 | 不可判 | ★**不是** ★ |

★**⇒ SW 侧真正欠账 = 0 条功能** ★ ⇒ ★**45 条里没有一条是「SW 侧欠的功能」** ★ ⇒ ★**但有 4 条是「等外部拍板」** ★

---

## §5 ★**给 main 的问句**★ (★一件不代拍·逐条列★)

| # | 问句 | 本单的读数 |
|---:|---|---|
| ★**Q1** ★ | 45 行终稿里, 有没有哪一条的桶值你认为 ★**必须等老板拍**★ 而不是「可给建议值」? | ★**本单读数: 4 条 (A 类) ★** —— `SPI_SCLK_BOOT` `SPI_MOSI_BOOT` `SPI_MISO_BOOT` (等 Q3) + `KEY_CAM` (等 CAM 键拍板) ★**其余 41 条本单给了建议桶值 + 置信度**★ |
| ★**Q2** ★ | ★**去硬编码之后, 剩余【真死因】到底还剩几条 (逐条点名归属)?** ★ | ★**4 条** ★ —— 老板待拍 3 (`SPI_*_BOOT` ×3) + 产品决策 1 (`KEY_CAM`) ⇒ ★**SW 侧 0 条 · MECH 侧 0 条** ★ |
| ★**Q3** ★ | ISS-322 那个老脚本要不要在真相页里标注「已被新脚本取代 (不删, 留证)」? | ★**本单已在本页抬头 + §1-1 标注 (不删, 留证)★** ⇒ ★**若 main 要更正式 (例如在 `HW/PCB/LAYOUT_FIX_SPEC.md` 里也加一行) ⇒ 那是别人的页, 本单不写** ★ |
| ★**Q4** ★ | 新生成器要不要挂进 `state/gate_check.py`? | ★**本单零挂链 (★grep -c = 0★)★** ⇒ ★**理由同 ISS-419 / ISS-421 / ISS-424: 挂了今天就恒红 ⇒ 恒红的闸不传递信息 ⇒ 反而淹没真红** ★ ⇒ ★**建议: 不挂; 等 C4 拍完、45 行终稿定稿后再议** ★ |
| ★**Q5** ★ | 追加块那 12 行要不要再补一个「45 行终稿」的完整版落进 ISS-424 页 (★还是等老板拍完 C4 再落一次★)? | ★**本单读数: 追加块实际是 ★11 行★ (★不是 12 行★) ★** —— ISS-427 页自己的逐条表才是 12 行 (11 个唯一网名 · `LED_G` 两张表都出现) ⇒ ★**派活书里「追加块那 12 行」这句按盘上是 11 行, 本单按 11 行记** ★ ⇒ ★**本单不往 ISS-424 页落任何东西 (★它已签收·正文只读★); 45 行终稿在本页 + `logs/iss428/c4_bucket_table_45.json` + `SW/tools/build_c4_bucket_table.py` (可重跑) ⇒ ★**建议: 等老板拍完 C4 再一次性落进 ISS-424 页** ★ |

---

## §6 证据分级 + 复现命令 + 边界自证

### §6-1 证据分级

| 等级 | 本单口径 |
|---|---|
| ★[实测]★ | 本机现跑出来的读数 (fresh DRC / 网表行 / BOM 行 / 板面坐标 / need 键答复 / 闸 rc) |
| ★[推算]★ | 由实测读数按明确公式派生 (★例: 直线段长 = √(Δx²+Δy²)★) |
| ★[官网]★ | 器件厂商手册 |
| ★[媒体]★ | 公开报道 |
| ★[0数据]★ | ★**盘上与公开资料都查不到**★ ⇒ ★**本单终稿表里零条标 [0数据]** ★ (★ISS-427 那 3 条 [0数据] 已被本单/前单的自研究收掉·见 §4-2★) |

★**本单 45 行终稿的证据等级分布: [实测] 14 · [实测]+[推算] 26 · [实测]+[官网] 3 · [实测]+[官网]+[媒体] 2** ⇒ ★**零 [0数据]** ★

### §6-2 复现命令 (★逐条·本单实跑★)

```bash
# ① 生成器裸跑 (★死因源 = 已落表状态·零代拍★)
cd <项目根> && python3 SW/tools/build_c4_bucket_table.py
#    ⇒ 末行 `OK 45 行表生成完毕` · rc=0

# ② 生成器反向用例 (★8 条反向用例 + 5 条基线用例★)
python3 SW/tools/build_c4_bucket_table.py --selftest
#    ⇒ 末行 `ALL TESTS PASS` · rc=0

# ③ ISS-427 闸 (★常量已随 main 的合法追加块更新·判据逻辑未动★)
python3 SW/tools/check_sw_unc45_unjudgeable_closure.py
#    ⇒ T1..T6 全绿 · rc=0
python3 SW/tools/check_sw_unc45_unjudgeable_closure.py --selftest
#    ⇒ 末行 `ALL TESTS PASS` · rc=0

# ④ ISS-424 闸 (★已签收闸·本单一字未改·只读调用★)
python3 SW/tools/check_sw_unc45_fw_usage.py
#    ⇒ T1..T6 全绿 · rc=0

# ⑤ 零挂链自证 (★本单新闸与新生成器都不在门禁链里★)
grep -c build_c4_bucket_table state/gate_check.py      # ⇒ 0
grep -c check_sw_unc45_unjudgeable_closure state/gate_check.py  # ⇒ 0

# ⑥ 板三证 + 三张真源表 md5 (★收工前逐字复核★)
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
```

### §6-3 ★**边界自证**★

| 边界 | 自证 |
|---|---|
| ★**零写板** ★ | 板三证 `md5 611b869e13518c3c023fb178f91a0075` / `size 4940213` / `mtime 2026-11-06 07:07:17.362193413` 收工前逐字复核 ⇒ ★**逐字未变** ★ |
| ★**零落表** ★ | 网表 `6aee500e60ba0732f83a9cf557ba90ab` / 脚表 `9174309df1ec9411ac8e8d9e80ee386a` / BOM `5b9993992405904a60ac96a020b375d8` ⇒ ★**逐字未变** ★ |
| ★**零改既有闸判据** ★ | 本单对 `SW/tools/check_sw_unc45_unjudgeable_closure.py` 只改 ★**① `BASELINE_ISS424_MD5` 常量 (派活书指定) ② 扫描范围排除登记 (见 §6-4)** ★ ⇒ ★**T1~T6 的判法一个字未动** ★ |
| ★**零改已签收页正文** ★ | `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` md5 `8d40e575f3802e5016eada6aa78986ff` / `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` md5 `f4677395db930ca96c23e0fc8afda01f` ⇒ ★**逐字未变** ★ |
| ★**零挂链** ★ | `grep -c` = 0 (★本单新生成器 + 新闸都不进 `state/gate_check.py`★) |
| ★**零外发** ★ | 全程本机实读 + 公开资料; ★**没有写「等原厂回信」** ★ |
| ★**不代拍** ★ | `c4_disposition` 45/45 全空 · `bucket_status` 45/45 = 「建议」 · ★**4 行不可判条全部带条件式** ★ |
| ★**不自签** ★ | `state/issue_log.yaml` 本单一字未动 |
| ★**不写别人的分片** ★ | 只写 `state/fragments/sw.yaml` |
| ★**沙盒落项目盘** ★ | `tmp/iss428/` + `logs/iss428/` ⇒ ★**一个字节没落系统 `/tmp`** ★ |

### §6-4 ★**本单对 ISS-427 闸的两处改动 (★如实登记·一件不藏★)** ★

| # | 改动 | 性质 | 为什么必须改 |
|---:|---|---|---|
| 1 | `BASELINE_ISS424_MD5` 由 `36ac28907c8e729ce700f5819bebf8b2` 改成 `8d40e575f3802e5016eada6aa78986ff` | ★**常量更新** ★ (★派活书明确指定★) | ★**main 已把 ISS-427 §5 追加块合法落进 ISS-424 已签收页 (追加式·老字一字未删) ⇒ 已签收件合法变更 ⇒ 常量随之更新; 不改 ⇒ T6 恒红** ★ |
| 2 | 扫描范围排除登记: `SELF_PRODUCED` 增 2 件 (★ISS-428 真相页 + 本单生成器★) + 新增 `_excluded()` 把 ★**已排除页的 `.bak` 备份副本**★ 一并排除 | ★**范围登记 (不是判据变更)** ★ | ★**本单实测: main 落追加块时留下的 `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md.bak_20261130_0150_main_land_iss427_append` 里有 `LED_G`×11 / `ID_DETECT_0`×12 / `ID_DETECT_1`×7 行 ⇒ 那是一份【分析产物的备份】被当成了【固件引用】⇒ T5「声明零引用但实测命中」假红** ★ ⇒ ★**副本与原件同属一类 ⇒ 一并排除 (★T1~T6 的判法一个字未动★)** ★ |

★**为什么不选别的路**: ★**(a) 把 `.bak` 文件挪走 ⇒ 那是 main 的产物, 本单不碰别人的文件; 而且本单自产的生成器/真相页照样会让 T5 红 ⇒ 治标不治本** ★ · ★**(b) 把 ISS-427 的 T5 判据改松 ⇒ ★**那是「闸自己给自己放宽」, 派活书明令不许** ★ ⇒ ★**本单只登记【哪些文件不属于固件源码】, 判据一行未动** ★

---

## ★**机器可读表 (★新闸/脚本吃这一块★)** ★

```json iss428-c4-bucket-table
{
 "schema": "iss428-c4-bucket-table",
 "owner": "sw-lead",
 "issue": "ISS-428",
 "generated_at": "2026-11-30",
 "source_generator": "SW/tools/build_c4_bucket_table.py",
 "supersedes_hardcoded_source": "logs/iss322/scripts/build_table45.py (★只读引用·一字未改★)",
 "buckets_c4": [
  "可布",
  "不可布",
  "不可判"
 ],
 "fw_verdicts": [
  "用",
  "不用",
  "不可判"
 ],
 "cause_cats": {
  "A": "A · 真死因 (口径/裁决待定 ⇒ 必须外部拍板)",
  "B": "B · 几何/板面死因 (不可布)",
  "C": "C · 死因已收口 (SW 侧可收)",
  "D": "D · 板面缺源 (转 hw-lead 侧 · 桶可布)",
  "E": "E · 无死因 (算法可解)"
 },
 "board_baseline": {
  "md5": "611b869e13518c3c023fb178f91a0075",
  "size": 4940213,
  "mtime": "2026-11-06 07:07:17.362193413"
 },
 "summary": {
  "n_rows": 45,
  "buckets": {
   "可布": 17,
   "不可布": 24,
   "不可判": 4
  },
  "cause_cats": {
   "A": 4,
   "B": 24,
   "C": 4,
   "D": 1,
   "E": 12
  },
  "before_buckets": {
   "可布": 18,
   "不可判": 5,
   "不可布": 22
  },
  "before_cause_cats": {
   "A": 5,
   "B": 22,
   "C": 0,
   "D": 0,
   "E": 18
  },
  "legacy_pending_hardcoded": [
   "BAT_DET",
   "LED_G",
   "LED_G_D",
   "LIGHT_5V",
   "PWR_GOOD"
  ],
  "real_dead_cause": [
   "SPI_SCLK_BOOT",
   "SPI_MOSI_BOOT",
   "SPI_MISO_BOOT",
   "KEY_CAM"
  ],
  "geom_dead_cause": [
   "CSI_D0_D1_P",
   "CSI_D0_D0_N",
   "CSI_D0_D0_N",
   "CSI_D0_D3_N",
   "CSI_D0_D2_N",
   "CSI_D0_D2_P",
   "CSI_D0_D1_N",
   "DSI_D0_D1_P_SRC",
   "DSI_D0_D1_P",
   "DSI_D0_D0_P_SRC",
   "DSI_D0_D0_P",
   "LED_G",
   "CSI_D0_D3_N_SRC",
   "DSI_D0_D1_N",
   "DSI_D0_CK_N",
   "DSI_D0_CK_P",
   "DSI_D0_D0_N",
   "DSI_D0_D2_N",
   "LED_G_D",
   "DSI_D0_D2_N_SRC",
   "DSI_D0_D1_N_SRC",
   "DSI_D0_D0_N_SRC",
   "CSI_D0_D0_N_SRC",
   "CSI_D0_D1_N_SRC"
  ],
  "closed": [
   "PWR_GOOD",
   "ID_DETECT_1",
   "ID_DETECT_0",
   "BAT_DET"
  ],
  "board_gap": [
   "LIGHT_5V"
  ],
  "no_cause": [
   "LIGHT_3V3",
   "I2C_A_SDA",
   "I2C_A_SCL",
   "CAM_RESET_N",
   "I2C_B_SCL",
   "I2C_B_SCL",
   "I2C_B_SDA",
   "FSIN_OUT",
   "JTAG_TDI",
   "USB_CC2",
   "UART_RX",
   "DSI_D0_D3_N_SRC"
  ],
  "n_c4_disposition_empty": 45,
  "n_bucket_status_suggest": 45,
  "n_conditional_rows": 4
 },
 "rows": [
  {
   "idx": 1,
   "net": "LIGHT_3V3",
   "endpoints": "C_BULK_LIGHT_3V3.1 → CONN_LIGHT.14",
   "designators": [
    "CONN_CAM",
    "CONN_LIGHT",
    "C_BULK_LIGHT_3V3",
    "C_HF_LIGHT_3V3",
    "RAIL_LIGHT_3V3",
    "TP_LIGHT_3V3",
    "U_LDO_L33"
   ],
   "base_bucket_c4": "可布",
   "base_fw_verdict": "用",
   "base_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "was_legacy_pending": false,
   "bucket_c4": "可布",
   "fw_verdict": "用",
   "death_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "death_cause_owner": "布线器侧 (算法自解)",
   "confidence": "高",
   "conditional": "",
   "evidence_grade": "[实测]",
   "evidence_lines": [
    "SW/DEMO_PANEL_WAVESHARE_2P8_SPEC.md:286",
    "SW/DEMO_PANEL_SPEC_TRIAGE.md:161",
    "HW/netlist_v1.csv:126"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "E",
   "probe": {
    "landed": true,
    "n_net_rows": 9,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [
     "RAIL_LIGHT_3V3"
    ],
    "adjudicated": false,
    "n_locked": 6
   }
  },
  {
   "idx": 2,
   "net": "LIGHT_5V",
   "endpoints": "CONN_CAM.30 → D_ESD_LIGHT.1",
   "designators": [
    "CONN_CAM",
    "D_ESD_LIGHT",
    "RAIL_LIGHT_5V"
   ],
   "base_bucket_c4": "不可判",
   "base_fw_verdict": "用",
   "base_cause": "口径未定 (ISS-322 作业包 §3-S8 已登记 5 条死因)",
   "was_legacy_pending": true,
   "bucket_c4": "可布",
   "fw_verdict": "用",
   "death_cause": "板面 LIGHT_5V 网只有 3 个焊盘且无 5V 源 ⇒ 相机 VCC5V 无源; D_ESD_LIGHT 是 2 脚对地 ESD 不是过路器件",
   "death_cause_owner": "hw-lead 侧",
   "confidence": "低",
   "conditional": "若 hw-lead 补 5V 源并改走线 ⇒ 桶 = 可布; 若改「相机由另一侧供电」⇒ 终点要重写 ⇒ 桶退回不可判",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:160",
    "HW/BOM_v1.csv:60",
    "HW/netlist_v1_pins.csv:166"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-427 逐条表 + ISS-424 追加块)",
   "cause_cat": "D",
   "probe": {
    "landed": true,
    "n_net_rows": 3,
    "dnp_refs": [
     "D_ESD_LIGHT"
    ],
    "pending_type_refs": [
     "D_ESD_LIGHT"
    ],
    "unlocked": [
     "RAIL_LIGHT_5V"
    ],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 3,
   "net": "CSI_D0_D1_P",
   "endpoints": "C_AC_CSI_D0_D1_P.2 → CONN_CAM.12",
   "designators": [
    "CONN_CAM",
    "C_AC_CSI_D0_D1_P"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:259",
    "logs/iss322/12_hs_geometry_verdict.txt:30"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 1,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 4,
   "net": "I2C_A_SDA",
   "endpoints": "CONN_CAM.25 → J_SOM_P2.33",
   "designators": [
    "CONN_CAM",
    "J_SOM_P2",
    "NET_I2C_A_SDA",
    "R_PU_I2CA_SDA",
    "TP_I2CA_SDA"
   ],
   "base_bucket_c4": "可布",
   "base_fw_verdict": "用",
   "base_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "was_legacy_pending": false,
   "bucket_c4": "可布",
   "fw_verdict": "用",
   "death_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "death_cause_owner": "布线器侧 (算法自解)",
   "confidence": "高",
   "conditional": "",
   "evidence_grade": "[实测]",
   "evidence_lines": [
    "SW/RK3572_GPIO0_VCCIO_DOMAIN_FACTS.md:322",
    "HW/netlist_v1.csv:168"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "E",
   "probe": {
    "landed": true,
    "n_net_rows": 3,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [
     "NET_I2C_A_SDA"
    ],
    "adjudicated": false,
    "n_locked": 4
   }
  },
  {
   "idx": 5,
   "net": "PWR_GOOD",
   "endpoints": "R_PU_PG.2 → Q_PG.3",
   "designators": [
    "J_CHG",
    "NET_PWR_GOOD",
    "Q_PG",
    "R_PU_PG",
    "TP_PG",
    "U_CHG"
   ],
   "base_bucket_c4": "不可判",
   "base_fw_verdict": "用",
   "base_cause": "口径未定 (ISS-322 作业包 §3-S8 已登记 5 条死因)",
   "was_legacy_pending": true,
   "bucket_c4": "可布",
   "fw_verdict": "用",
   "death_cause": "W-4=G-1 已由老板 2026-11-17 09:49 拍「写法 A」并真落表 ⇒ ISS-322 的「W-4 Q_PG.3 极性未定」已过期",
   "death_cause_owner": "SW 侧可收",
   "confidence": "中",
   "conditional": "若板面不按写法 A 重画 (维持 pad3=PWR_GOOD) ⇒ G/D 对调 ⇒ PG 高低都关 ⇒ 桶 = 不可布",
   "evidence_grade": "[实测]+[官网]",
   "evidence_lines": [
    "HW/netlist_v1.csv:59",
    "state/fragments/hw.yaml:7860"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-427 逐条表 + ISS-424 追加块)",
   "cause_cat": "C",
   "probe": {
    "landed": true,
    "n_net_rows": 5,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [
     "NET_PWR_GOOD",
     "U_CHG"
    ],
    "adjudicated": true,
    "n_locked": 4
   }
  },
  {
   "idx": 6,
   "net": "CSI_D0_D0_N",
   "endpoints": "TP_CSI_D0_N.1 → C_AC_CSI_D0_D0_N.2",
   "designators": [
    "CONN_CAM",
    "C_AC_CSI_D0_D0_N",
    "TP_CSI_D0_N"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:257",
    "logs/iss322/12_hs_geometry_verdict.txt:32"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 2,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [],
    "adjudicated": false,
    "n_locked": 3
   }
  },
  {
   "idx": 7,
   "net": "CSI_D0_D0_N",
   "endpoints": "C_AC_CSI_D0_D0_N.2 → CONN_CAM.14",
   "designators": [
    "CONN_CAM",
    "C_AC_CSI_D0_D0_N",
    "TP_CSI_D0_N"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:257",
    "logs/iss322/12_hs_geometry_verdict.txt:32"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 2,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [],
    "adjudicated": false,
    "n_locked": 3
   }
  },
  {
   "idx": 8,
   "net": "ID_DETECT_1",
   "endpoints": "J_SOM_P1.36 → 走线/过孔端",
   "designators": [
    "J_SOM_P1",
    "NET_ID_DETECT_1",
    "R_ID_JMP1",
    "R_PU_ID1"
   ],
   "base_bucket_c4": "可布",
   "base_fw_verdict": "不可判",
   "base_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "was_legacy_pending": false,
   "bucket_c4": "可布",
   "fw_verdict": "用",
   "death_cause": "本单自研究已收; 剩余 = 编码网络要改成 0~1.8V 分压码 (hw-lead)",
   "death_cause_owner": "SW 侧可收",
   "confidence": "中",
   "conditional": "同 ID_DETECT_0",
   "evidence_grade": "[实测]+[官网]+[媒体]",
   "evidence_lines": [
    "HW/PCB/FET3572C_PIN_TABLE.csv:37",
    "HW/netlist_v1.csv:197"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-427 逐条表 + ISS-424 追加块)",
   "cause_cat": "C",
   "probe": {
    "landed": true,
    "n_net_rows": 2,
    "dnp_refs": [
     "R_ID_JMP1"
    ],
    "pending_type_refs": [],
    "unlocked": [
     "NET_ID_DETECT_1"
    ],
    "adjudicated": false,
    "n_locked": 3
   }
  },
  {
   "idx": 9,
   "net": "SPI_SCLK_BOOT",
   "endpoints": "R_SER_SPI_SCLK.2 → J_BOOT1.1",
   "designators": [
    "J_BOOT1",
    "R_SER_SPI_SCLK"
   ],
   "base_bucket_c4": "可布",
   "base_fw_verdict": "不可判",
   "base_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "was_legacy_pending": false,
   "bucket_c4": "不可判",
   "fw_verdict": "不可判",
   "death_cause": "q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期)",
   "death_cause_owner": "老板待拍",
   "confidence": "低",
   "conditional": "若 Q3 拍「只 ADB push」⇒ J_BOOT1 整件 DNP ⇒ 无功能后果 ⇒ 建议 fw_verdict=不用 + bucket_c4=可布; 若拍「外挂 SPI-NOR」⇒ bucket_c4=不可布 (必须布通, 断了=砖)",
   "evidence_grade": "[实测]",
   "evidence_lines": [
    "HW/netlist_v1.csv:202",
    "HW/netlist_v1_pins.csv:186"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-427 逐条表 + ISS-424 追加块)",
   "cause_cat": "A",
   "probe": {
    "landed": true,
    "n_net_rows": 1,
    "dnp_refs": [
     "J_BOOT1"
    ],
    "pending_type_refs": [],
    "unlocked": [],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 10,
   "net": "SPI_MOSI_BOOT",
   "endpoints": "R_SER_SPI_MOSI.2 → J_BOOT1.3",
   "designators": [
    "J_BOOT1",
    "R_SER_SPI_MOSI"
   ],
   "base_bucket_c4": "可布",
   "base_fw_verdict": "不可判",
   "base_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "was_legacy_pending": false,
   "bucket_c4": "不可判",
   "fw_verdict": "不可判",
   "death_cause": "q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期)",
   "death_cause_owner": "老板待拍",
   "confidence": "低",
   "conditional": "同 SPI_SCLK_BOOT",
   "evidence_grade": "[实测]",
   "evidence_lines": [
    "HW/netlist_v1.csv:206",
    "HW/netlist_v1_pins.csv:188"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-427 逐条表 + ISS-424 追加块)",
   "cause_cat": "A",
   "probe": {
    "landed": true,
    "n_net_rows": 1,
    "dnp_refs": [
     "J_BOOT1"
    ],
    "pending_type_refs": [],
    "unlocked": [],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 11,
   "net": "SPI_MISO_BOOT",
   "endpoints": "R_SER_SPI_MISO.2 → J_BOOT1.4",
   "designators": [
    "J_BOOT1",
    "R_SER_SPI_MISO"
   ],
   "base_bucket_c4": "可布",
   "base_fw_verdict": "不可判",
   "base_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "was_legacy_pending": false,
   "bucket_c4": "不可判",
   "fw_verdict": "不可判",
   "death_cause": "q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期)",
   "death_cause_owner": "老板待拍",
   "confidence": "低",
   "conditional": "同 SPI_SCLK_BOOT",
   "evidence_grade": "[实测]",
   "evidence_lines": [
    "HW/netlist_v1.csv:208",
    "HW/netlist_v1_pins.csv:189"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-427 逐条表 + ISS-424 追加块)",
   "cause_cat": "A",
   "probe": {
    "landed": true,
    "n_net_rows": 1,
    "dnp_refs": [
     "J_BOOT1"
    ],
    "pending_type_refs": [],
    "unlocked": [],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 12,
   "net": "ID_DETECT_0",
   "endpoints": "走线/过孔端 → J_SOM_P1.32",
   "designators": [
    "J_SOM_P1",
    "NET_ID_DETECT_0",
    "R_ID_JMP0",
    "R_PU_ID0",
    "TP_ID"
   ],
   "base_bucket_c4": "可布",
   "base_fw_verdict": "不可判",
   "base_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "was_legacy_pending": false,
   "bucket_c4": "可布",
   "fw_verdict": "用",
   "death_cause": "本单自研究已收 (ISS-424 的「零数据 · 要不要问原厂」已不成立); 剩余 = 编码网络要改成 0~1.8V 分压码 (hw-lead)",
   "death_cause_owner": "SW 侧可收",
   "confidence": "中",
   "conditional": "若不改编码网络 ⇒ 读出来恒为满量程/过压 ⇒ 桶虽仍可布, 但功能后果要写「板型识别失效 + SoC 球位过压风险」",
   "evidence_grade": "[实测]+[官网]+[媒体]",
   "evidence_lines": [
    "HW/PCB/FET3572C_PIN_TABLE.csv:33",
    "HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:2864"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-427 逐条表 + ISS-424 追加块)",
   "cause_cat": "C",
   "probe": {
    "landed": true,
    "n_net_rows": 3,
    "dnp_refs": [
     "R_ID_JMP0"
    ],
    "pending_type_refs": [],
    "unlocked": [
     "NET_ID_DETECT_0"
    ],
    "adjudicated": false,
    "n_locked": 4
   }
  },
  {
   "idx": 13,
   "net": "CSI_D0_D3_N",
   "endpoints": "C_AC_CSI_D0_D3_N.2 → CONN_CAM.2",
   "designators": [
    "CONN_CAM",
    "C_AC_CSI_D0_D3_N"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:269",
    "logs/iss322/12_hs_geometry_verdict.txt:38"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 1,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 14,
   "net": "CSI_D0_D2_N",
   "endpoints": "C_AC_CSI_D0_D2_N.2 → CONN_CAM.5",
   "designators": [
    "CONN_CAM",
    "C_AC_CSI_D0_D2_N"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:265",
    "logs/iss322/12_hs_geometry_verdict.txt:40"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 1,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 15,
   "net": "CSI_D0_D2_P",
   "endpoints": "C_AC_CSI_D0_D2_P.2 → CONN_CAM.6",
   "designators": [
    "CONN_CAM",
    "C_AC_CSI_D0_D2_P"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:263",
    "logs/iss322/12_hs_geometry_verdict.txt:42"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 1,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 16,
   "net": "CSI_D0_D1_N",
   "endpoints": "C_AC_CSI_D0_D1_N.2 → CONN_CAM.11",
   "designators": [
    "CONN_CAM",
    "C_AC_CSI_D0_D1_N"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:261",
    "logs/iss322/12_hs_geometry_verdict.txt:44"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 1,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 17,
   "net": "I2C_A_SCL",
   "endpoints": "J_SOM_P2.31 → CONN_CAM.24",
   "designators": [
    "CONN_CAM",
    "J_SOM_P2",
    "NET_I2C_A_SCL",
    "R_PU_I2CA_SCL",
    "TP_I2CA_SCL"
   ],
   "base_bucket_c4": "可布",
   "base_fw_verdict": "用",
   "base_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "was_legacy_pending": false,
   "bucket_c4": "可布",
   "fw_verdict": "用",
   "death_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "death_cause_owner": "布线器侧 (算法自解)",
   "confidence": "高",
   "conditional": "",
   "evidence_grade": "[实测]",
   "evidence_lines": [
    "SW/RK3572_GPIO0_VCCIO_DOMAIN_FACTS.md:321",
    "HW/netlist_v1.csv:167"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "E",
   "probe": {
    "landed": true,
    "n_net_rows": 3,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [
     "NET_I2C_A_SCL"
    ],
    "adjudicated": false,
    "n_locked": 4
   }
  },
  {
   "idx": 18,
   "net": "CAM_RESET_N",
   "endpoints": "J_SOM_P1.54 → CONN_CAM.27",
   "designators": [
    "CONN_CAM",
    "J_SOM_P1"
   ],
   "base_bucket_c4": "可布",
   "base_fw_verdict": "用",
   "base_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "was_legacy_pending": false,
   "bucket_c4": "可布",
   "fw_verdict": "用",
   "death_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "death_cause_owner": "布线器侧 (算法自解)",
   "confidence": "高",
   "conditional": "",
   "evidence_grade": "[实测]",
   "evidence_lines": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md:93",
    "HW/netlist_v1.csv:285"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "E",
   "probe": {
    "landed": true,
    "n_net_rows": 1,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 19,
   "net": "I2C_B_SCL",
   "endpoints": "CONN_LIGHT.11 → U_TEMP.1",
   "designators": [
    "CONN_LIGHT",
    "J_SOM_P2",
    "NET_I2C_B_SCL",
    "R_PU_I2CB_SCL",
    "TP_I2CB_SCL",
    "U_TEMP"
   ],
   "base_bucket_c4": "可布",
   "base_fw_verdict": "用",
   "base_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "was_legacy_pending": false,
   "bucket_c4": "可布",
   "fw_verdict": "用",
   "death_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "death_cause_owner": "布线器侧 (算法自解)",
   "confidence": "高",
   "conditional": "",
   "evidence_grade": "[实测]",
   "evidence_lines": [
    "SW/SW_TIMING_REVIEW.md:40",
    "SW/SW_TIMING_REVIEW.md:234",
    "HW/netlist_v1.csv:173"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "E",
   "probe": {
    "landed": true,
    "n_net_rows": 5,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [
     "NET_I2C_B_SCL"
    ],
    "adjudicated": false,
    "n_locked": 5
   }
  },
  {
   "idx": 20,
   "net": "I2C_B_SCL",
   "endpoints": "J_SOM_P2.11 → CONN_LIGHT.11",
   "designators": [
    "CONN_LIGHT",
    "J_SOM_P2",
    "NET_I2C_B_SCL",
    "R_PU_I2CB_SCL",
    "TP_I2CB_SCL",
    "U_TEMP"
   ],
   "base_bucket_c4": "可布",
   "base_fw_verdict": "用",
   "base_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "was_legacy_pending": false,
   "bucket_c4": "可布",
   "fw_verdict": "用",
   "death_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "death_cause_owner": "布线器侧 (算法自解)",
   "confidence": "高",
   "conditional": "",
   "evidence_grade": "[实测]",
   "evidence_lines": [
    "SW/SW_TIMING_REVIEW.md:40",
    "SW/SW_TIMING_REVIEW.md:234",
    "HW/netlist_v1.csv:231"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "E",
   "probe": {
    "landed": true,
    "n_net_rows": 5,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [
     "NET_I2C_B_SCL"
    ],
    "adjudicated": false,
    "n_locked": 5
   }
  },
  {
   "idx": 21,
   "net": "I2C_B_SDA",
   "endpoints": "CONN_LIGHT.12 → 走线/过孔端",
   "designators": [
    "CONN_LIGHT",
    "J_SOM_P2",
    "NET_I2C_B_SDA",
    "R_PU_I2CB_SDA",
    "TP_I2CB_SDA",
    "U_TEMP"
   ],
   "base_bucket_c4": "可布",
   "base_fw_verdict": "用",
   "base_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "was_legacy_pending": false,
   "bucket_c4": "可布",
   "fw_verdict": "用",
   "death_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "death_cause_owner": "布线器侧 (算法自解)",
   "confidence": "高",
   "conditional": "",
   "evidence_grade": "[实测]",
   "evidence_lines": [
    "SW/SW_TIMING_REVIEW.md:234",
    "HW/netlist_v1.csv:232"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "E",
   "probe": {
    "landed": true,
    "n_net_rows": 5,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [
     "NET_I2C_B_SDA"
    ],
    "adjudicated": false,
    "n_locked": 5
   }
  },
  {
   "idx": 22,
   "net": "DSI_D0_D1_P_SRC",
   "endpoints": "J_SOM_P3.65 → R_SEL_D1_P.1",
   "designators": [
    "J_SOM_P3",
    "NET_DSI_D0_D1_P_SRC",
    "R_SEL_D1_P"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:219",
    "logs/iss322/12_hs_geometry_verdict.txt:46"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 1,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [
     "NET_DSI_D0_D1_P_SRC"
    ],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 23,
   "net": "DSI_D0_D1_P",
   "endpoints": "走线/过孔端 → CONN_LIGHT.3",
   "designators": [
    "CONN_LIGHT",
    "R_SEL_D1_P",
    "TP_DSI_D1_P"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:220",
    "logs/iss322/12_hs_geometry_verdict.txt:48"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 2,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [],
    "adjudicated": false,
    "n_locked": 3
   }
  },
  {
   "idx": 24,
   "net": "DSI_D0_D0_P_SRC",
   "endpoints": "J_SOM_P3.59 → R_SEL_D0_P.1",
   "designators": [
    "J_SOM_P3",
    "NET_DSI_D0_D0_P_SRC",
    "R_SEL_D0_P"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:215",
    "logs/iss322/12_hs_geometry_verdict.txt:51"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 1,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [
     "NET_DSI_D0_D0_P_SRC"
    ],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 25,
   "net": "DSI_D0_D0_P",
   "endpoints": "CONN_LIGHT.9 → 走线/过孔端",
   "designators": [
    "CONN_LIGHT",
    "R_SEL_D0_P",
    "TP_DSI_D0_P"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:216",
    "logs/iss322/12_hs_geometry_verdict.txt:53"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 2,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [],
    "adjudicated": false,
    "n_locked": 3
   }
  },
  {
   "idx": 26,
   "net": "FSIN_OUT",
   "endpoints": "R_SER_FSIN.1 → TP_FSIN.1",
   "designators": [
    "R_SER_FSIN",
    "TP_FSIN"
   ],
   "base_bucket_c4": "可布",
   "base_fw_verdict": "不用",
   "base_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "was_legacy_pending": false,
   "bucket_c4": "可布",
   "fw_verdict": "不用",
   "death_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "death_cause_owner": "布线器侧 (算法自解)",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]",
   "evidence_lines": [
    "SW/tools/check_sw_zero_copper_grade_consistency.py:36",
    "HW/netlist_v1.csv:356"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "E",
   "probe": {
    "landed": true,
    "n_net_rows": 2,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 27,
   "net": "BAT_DET",
   "endpoints": "J_SOM_P1.38 → C_DET_BAT.1",
   "designators": [
    "C_DET_BAT",
    "GND",
    "J_SOM_P1",
    "NET_BAT_DET",
    "R_BAT_DET_1",
    "R_BAT_DET_2"
   ],
   "base_bucket_c4": "不可判",
   "base_fw_verdict": "用",
   "base_cause": "口径未定 (ISS-322 作业包 §3-S8 已登记 5 条死因)",
   "was_legacy_pending": true,
   "bucket_c4": "可布",
   "fw_verdict": "用",
   "death_cause": "A1=V-3 已拍 E (100k+60k+100nF) 并已落表 ⇒ ISS-322 的「A1 终点未定义」已过期",
   "death_cause_owner": "SW 侧可收",
   "confidence": "中",
   "conditional": "若 A1/V-3 改回 1M+1M ⇒ 终点不变, 桶仍可布, 但功能后果改写为「电池电压测不到」",
   "evidence_grade": "[实测]+[官网]",
   "evidence_lines": [
    "HW/netlist_v1.csv:186",
    "HW/BOM_v1.csv:86",
    "DECISION_PENDING_2026-11-16.md:16"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-427 逐条表 + ISS-424 追加块)",
   "cause_cat": "C",
   "probe": {
    "landed": true,
    "n_net_rows": 4,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [
     "GND",
     "NET_BAT_DET"
    ],
    "adjudicated": false,
    "n_locked": 4
   }
  },
  {
   "idx": 28,
   "net": "LED_G",
   "endpoints": "J_SOM_P4.19 → 走线/过孔端",
   "designators": [
    "J_SOM_P4",
    "NET_LED_G",
    "R_LED_G",
    "TP_LED_G"
   ],
   "base_bucket_c4": "不可判",
   "base_fw_verdict": "不可判",
   "base_cause": "口径未定 (ISS-322 作业包 §3-S8 已登记 5 条死因)",
   "was_legacy_pending": true,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "J_SOM_P4 0.40mm 针距 ⇒ LED_G/LED_B 边缘净距 0.200mm ⇒ 挪 D_LED_G 解不了 ⇒ 归 hw-lead 逃逸策略 (不是 MECH)",
   "death_cause_owner": "hw-lead 侧",
   "confidence": "中",
   "conditional": "同 C4-3",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:303",
    "MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:113"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-427 逐条表 + ISS-424 追加块)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 2,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [
     "NET_LED_G"
    ],
    "adjudicated": false,
    "n_locked": 3
   }
  },
  {
   "idx": 29,
   "net": "KEY_CAM",
   "endpoints": "SW_KEY_CAM.1 → J_SOM_P4.3",
   "designators": [
    "C_KEY_CAM",
    "GND",
    "J_SOM_P4",
    "NET_KEY_CAM",
    "R_KEY_CAM",
    "SW_KEY_CAM"
   ],
   "base_bucket_c4": "可布",
   "base_fw_verdict": "不可判",
   "base_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "was_legacy_pending": false,
   "bucket_c4": "不可判",
   "fw_verdict": "不可判",
   "death_cause": "ISS-424 §6 Q-F 已问过 (产品做不做 CAM 键)",
   "death_cause_owner": "产品决策",
   "confidence": "低",
   "conditional": "若产品拍「不做」⇒ 建议 fw_verdict=不用 + bucket_c4=可布, 且 SW 侧须把 KEY_CAM 从 SW/tools/check_debug_header_fw_impact.py 的必检网表摘掉; 若拍「做」⇒ bucket_c4=可布 + FW 判据 = GPIO 边沿 + RC 消抖 + 长按",
   "evidence_grade": "[实测]",
   "evidence_lines": [
    "HW/netlist_v1.csv:324",
    "HW/netlist_v1.csv:325"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-427 逐条表 + ISS-424 追加块)",
   "need_key_probe": {
    "key": null,
    "answered": null
   },
   "cause_cat": "A",
   "probe": {
    "landed": true,
    "n_net_rows": 3,
    "dnp_refs": [
     "C_KEY_CAM",
     "SW_KEY_CAM"
    ],
    "pending_type_refs": [
     "SW_KEY_CAM"
    ],
    "unlocked": [
     "GND",
     "NET_KEY_CAM"
    ],
    "adjudicated": false,
    "n_locked": 4
   }
  },
  {
   "idx": 30,
   "net": "CSI_D0_D3_N_SRC",
   "endpoints": "C_AC_CSI_D0_D3_N.1 → J_SOM_P4.89",
   "designators": [
    "C_AC_CSI_D0_D3_N",
    "J_SOM_P4",
    "NET_CSI_D0_D3_N_SRC"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:268",
    "logs/iss322/12_hs_geometry_verdict.txt:56"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 1,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [
     "NET_CSI_D0_D3_N_SRC"
    ],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 31,
   "net": "DSI_D0_D1_N",
   "endpoints": "走线/过孔端 → CONN_LIGHT.2",
   "designators": [
    "CONN_LIGHT",
    "R_SEL_D1_N",
    "TP_DSI_D1_N"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:222",
    "logs/iss322/12_hs_geometry_verdict.txt:59"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 2,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [],
    "adjudicated": false,
    "n_locked": 3
   }
  },
  {
   "idx": 32,
   "net": "DSI_D0_CK_N",
   "endpoints": "CONN_LIGHT.5 → 走线/过孔端",
   "designators": [
    "CONN_LIGHT",
    "R_SEL_CK_N",
    "TP_DSI_CK_N"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:214",
    "logs/iss322/12_hs_geometry_verdict.txt:62"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 2,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [],
    "adjudicated": false,
    "n_locked": 3
   }
  },
  {
   "idx": 33,
   "net": "DSI_D0_CK_P",
   "endpoints": "走线/过孔端 → CONN_LIGHT.6",
   "designators": [
    "CONN_LIGHT",
    "R_SEL_CK_P",
    "TP_DSI_CK_P"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:212",
    "logs/iss322/12_hs_geometry_verdict.txt:65"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 2,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [],
    "adjudicated": false,
    "n_locked": 3
   }
  },
  {
   "idx": 34,
   "net": "DSI_D0_D0_N",
   "endpoints": "TP_DSI_D0_N.1 → CONN_LIGHT.8",
   "designators": [
    "CONN_LIGHT",
    "R_SEL_D0_N",
    "TP_DSI_D0_N"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:218",
    "logs/iss322/12_hs_geometry_verdict.txt:69"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 2,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [],
    "adjudicated": false,
    "n_locked": 3
   }
  },
  {
   "idx": 35,
   "net": "DSI_D0_D2_N",
   "endpoints": "走线/过孔端 → CONN_LIGHT.16",
   "designators": [
    "CONN_LIGHT",
    "R_SEL_D2_N",
    "TP_DSI_D2_N"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:226",
    "logs/iss322/12_hs_geometry_verdict.txt:72"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 2,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [],
    "adjudicated": false,
    "n_locked": 3
   }
  },
  {
   "idx": 36,
   "net": "JTAG_TDI",
   "endpoints": "R_JTAG_TDI.2 → J_DEBUG.3",
   "designators": [
    "J_DEBUG",
    "R_JTAG_TDI"
   ],
   "base_bucket_c4": "可布",
   "base_fw_verdict": "用",
   "base_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "was_legacy_pending": false,
   "bucket_c4": "可布",
   "fw_verdict": "用",
   "death_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "death_cause_owner": "布线器侧 (算法自解)",
   "confidence": "高",
   "conditional": "",
   "evidence_grade": "[实测]",
   "evidence_lines": [
    "SW/tools/check_debug_header_fw_impact.py:46",
    "SW/tools/check_debug_pin_order_contract.py:552",
    "HW/netlist_v1.csv:393"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "E",
   "probe": {
    "landed": true,
    "n_net_rows": 1,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 37,
   "net": "LED_G_D",
   "endpoints": "R_LED_G.2 → D_LED_G.1",
   "designators": [
    "D_LED_G",
    "R_LED_G"
   ],
   "base_bucket_c4": "不可判",
   "base_fw_verdict": "用",
   "base_cause": "口径未定 (ISS-322 作业包 §3-S8 已登记 5 条死因)",
   "was_legacy_pending": true,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "93.492727 mm 直线段几何钉死 (93.30 mm 全是 X 向 = 跨板宽)",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "若 D_LED_G 挪位 (推翻 main 的假设 B) ⇒ 段长重算 ⇒ 桶重新判; 若位置不动 ⇒ 桶 = 不可布",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:304",
    "MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:72"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-427 逐条表 + ISS-424 追加块)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 1,
    "dnp_refs": [],
    "pending_type_refs": [
     "D_LED_G"
    ],
    "unlocked": [],
    "adjudicated": true,
    "n_locked": 2
   }
  },
  {
   "idx": 38,
   "net": "DSI_D0_D2_N_SRC",
   "endpoints": "J_SOM_P3.75 → R_SEL_D2_N.1",
   "designators": [
    "J_SOM_P3",
    "NET_DSI_D0_D2_N_SRC",
    "R_SEL_D2_N"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:225",
    "logs/iss322/12_hs_geometry_verdict.txt:75"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 1,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [
     "NET_DSI_D0_D2_N_SRC"
    ],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 39,
   "net": "DSI_D0_D1_N_SRC",
   "endpoints": "J_SOM_P3.63 → R_SEL_D1_N.1",
   "designators": [
    "J_SOM_P3",
    "NET_DSI_D0_D1_N_SRC",
    "R_SEL_D1_N"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:221",
    "logs/iss322/12_hs_geometry_verdict.txt:78"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 1,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [
     "NET_DSI_D0_D1_N_SRC"
    ],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 40,
   "net": "DSI_D0_D0_N_SRC",
   "endpoints": "J_SOM_P3.57 → R_SEL_D0_N.1",
   "designators": [
    "J_SOM_P3",
    "NET_DSI_D0_D0_N_SRC",
    "R_SEL_D0_N"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:217",
    "logs/iss322/12_hs_geometry_verdict.txt:80"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 1,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [
     "NET_DSI_D0_D0_N_SRC"
    ],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 41,
   "net": "USB_CC2",
   "endpoints": "R_CC2_D.1 → J_USB_C.B5",
   "designators": [
    "J_TYPE_C",
    "J_USB_C",
    "NET_USB_CC2",
    "R_CC2",
    "R_CC2_D",
    "USB_CC2"
   ],
   "base_bucket_c4": "可布",
   "base_fw_verdict": "用",
   "base_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "was_legacy_pending": false,
   "bucket_c4": "可布",
   "fw_verdict": "用",
   "death_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "death_cause_owner": "布线器侧 (算法自解)",
   "confidence": "高",
   "conditional": "",
   "evidence_grade": "[实测]+[官网]",
   "evidence_lines": [
    "SW/tools/check_debug_header_fw_impact.py:50",
    "HW/netlist_v1.csv:429"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "E",
   "probe": {
    "landed": true,
    "n_net_rows": 4,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [
     "J_TYPE_C",
     "NET_USB_CC2",
     "R_CC2",
     "USB_CC2"
    ],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 42,
   "net": "CSI_D0_D0_N_SRC",
   "endpoints": "J_SOM_P4.65 → C_AC_CSI_D0_D0_N.1",
   "designators": [
    "C_AC_CSI_D0_D0_N",
    "J_SOM_P4",
    "NET_CSI_D0_D0_N_SRC"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:256",
    "logs/iss322/12_hs_geometry_verdict.txt:82"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 1,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [
     "NET_CSI_D0_D0_N_SRC"
    ],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 43,
   "net": "CSI_D0_D1_N_SRC",
   "endpoints": "J_SOM_P4.71 → C_AC_CSI_D0_D1_N.1",
   "designators": [
    "C_AC_CSI_D0_D1_N",
    "J_SOM_P4",
    "NET_CSI_D0_D1_N_SRC"
   ],
   "base_bucket_c4": "不可布",
   "base_fw_verdict": "用",
   "base_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "was_legacy_pending": false,
   "bucket_c4": "不可布",
   "fw_verdict": "用",
   "death_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "death_cause_owner": "hw / 布线器 侧",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:260",
    "logs/iss322/12_hs_geometry_verdict.txt:84"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "B",
   "probe": {
    "landed": true,
    "n_net_rows": 1,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [
     "NET_CSI_D0_D1_N_SRC"
    ],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 44,
   "net": "UART_RX",
   "endpoints": "J_UART.2 → J_SOM_P2.9",
   "designators": [
    "J_SOM_P2",
    "J_UART",
    "NET_UART_RX"
   ],
   "base_bucket_c4": "可布",
   "base_fw_verdict": "用",
   "base_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "was_legacy_pending": false,
   "bucket_c4": "可布",
   "fw_verdict": "用",
   "death_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "death_cause_owner": "布线器侧 (算法自解)",
   "confidence": "高",
   "conditional": "",
   "evidence_grade": "[实测]",
   "evidence_lines": [
    "SW/tools/check_debug_header_fw_impact.py:48",
    "SW/tools/check_sw_false_connectivity_gate.py:46",
    "HW/netlist_v1.csv:398"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "E",
   "probe": {
    "landed": true,
    "n_net_rows": 2,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [
     "NET_UART_RX"
    ],
    "adjudicated": false,
    "n_locked": 2
   }
  },
  {
   "idx": 45,
   "net": "DSI_D0_D3_N_SRC",
   "endpoints": "J_SOM_P3.81 → R_SEL_D3_N.1",
   "designators": [
    "J_SOM_P3",
    "NET_DSI_D0_D3_N_SRC",
    "R_SEL_D3_N"
   ],
   "base_bucket_c4": "可布",
   "base_fw_verdict": "用",
   "base_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "was_legacy_pending": false,
   "bucket_c4": "可布",
   "fw_verdict": "用",
   "death_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "death_cause_owner": "布线器侧 (算法自解)",
   "confidence": "中",
   "conditional": "",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": [
    "HW/netlist_v1.csv:229",
    "logs/iss322/12_hs_geometry_verdict.txt:86"
   ],
   "bucket_status": "建议",
   "c4_disposition": "",
   "cause_source": "已签收真相页 (ISS-424 45 行表 · 本表非死因登记行)",
   "cause_cat": "E",
   "probe": {
    "landed": true,
    "n_net_rows": 1,
    "dnp_refs": [],
    "pending_type_refs": [],
    "unlocked": [
     "NET_DSI_D0_D3_N_SRC"
    ],
    "adjudicated": false,
    "n_locked": 2
   }
  }
 ]
}
```

