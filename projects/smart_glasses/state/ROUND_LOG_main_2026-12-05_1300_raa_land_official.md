# ROUND LOG · main · 2026-12-05 13:00 · ISS-449 板面批 1 · RAA 真 land 按 TI 官方几何重建

> 交卷格式 B1~B6。★**本页是 main 自己动手做的那一件的留证** (hw-lead 两趟中途死, 机械活 main 接管)。
> ★**沙盒阶段零写官方板 / 零落真源表** ★

---

## B1 结论摘要 (带数字)

**RAA (TPS22991 UQFN-HR 0.85×0.75) 真 land 已按 TI 官方 LAND PATTERN EXAMPLE 重建并实测通过:**

| 指标 | 改前 | 改后 | 证据 |
|---|---|---|---|
| 焊盘几何 | 单排 4 脚 @0.4 pitch · pad 0.25×0.45 | **2×2 双排 · pad 0.475×0.2** | [官网] TI TPS22991 Rev. B, 4229385/D 06/2024 |
| 焊盘净距 (最小) | **0.15mm** ⇒ 6 条 clearance 红 | **0.20mm** (0.4−0.2 纵 / 0.675−0.475 横) | [实测] |
| 项目自检 `焊盘间距自检` | ❌ 6 对异网焊盘间距 < 0.20mm | ✅ **无异网焊盘搭接 (≥ 0.20mm)** | [实测] |
| 板↔网表 parity | 缺失 0 / 多余 0 | 缺失 0 / 多余 0 (186 器件 / 847 焊盘) | [实测] |
| kicad DRC (干跑板) | 38 条 | **33 条** (★clearance 6 → **0**★) | [实测] |
| 干跑判定 | 有不一致 ⇒ 不合格 | **全过 (板子与网表 100% 一致)** · rc=0 | [实测] |
| **闸判据** | — | ★**一个字未改** (`_check_pad_clearance` 仍 0.20mm) ★ | [实测] |

★**关键: 6 条 clearance 不是「判据太严」, 是自建 land 建错了形状 ⇒ 解法是改产物, 不是改判据** ★

---

## B2 验收标准自评 (逐条 通过|不通过|未验)

| # | 验收线 | 判定 | 证据 |
|---|---|---|---|
| 1 | 干跑 rc=0 (自检绿) | **通过** | [实测] `✅ 焊盘间距自检: 无异网焊盘搭接 (≥ 0.20mm)` · `判定: 全过` · rc=0 |
| 2 | parity 缺失 0 多余 0 | **通过** | [实测] `★缺失: 0 []` `★多余: 0 []` 186 器件/847 焊盘 |
| 3 | kicad DRC clearance = 0 | **通过** | [实测] 违规 38→33, clearance 6→0 |
| 4 | kicad DRC 剩余 = 0 | **不通过** | [实测] 余 silk_over_copper 22 · silk_overlap 8 · lib_footprint_issues 2 · courtyards_overlap 1 ⇒ ★**已派 hw-lead 第 3 趟清零**★ |
| 5 | 闸判据零改动 | **通过** | [实测] `state/gen_pcb_netlist_board.py` 未被本轮触碰; `_check_pad_clearance` 仍 `_CL = 0.20` |
| 6 | 官方板三证未变 | **通过** | [实测] `611b869e13518c3c023fb178f91a0075` / 4940213 B / 2026-11-06 07:07:17 |
| 7 | 真源三表未变 | **通过** | [实测] md5 netlist `6aee500e…` · pins `9174309d…` · BOM `5b999399…` |
| 8 | 板面批 1 交卷页 (8×8 字段) | **未验** | ★`BATCH1_READY.md` 仍不存在 ⇒ ★**hw-lead 第 3 趟在跑**★ |
| 9 | 新臂 (官方 land) 出板读数 | **未验** | ★臂 `iss449f1g_trip020c` 13:0x 起跑 (PID 378204) ⇒ 4~6h 机时★ |

---

## B3 证据分级

- **[官网]** TI TPS22991 数据手册 **Rev. B** (`https://www.ti.com/lit/gpn/TPS22991`, 文档号 **4229385/D 06/2024**) LAND PATTERN EXAMPLE 图原文数字:
  `4X (0.475)` 焊盘长 · `4X (0.2)` 焊盘宽 · `2X (0.4)` 排内中心距 · `(0.675)` 两列中心距 · `(R0.05) TYP` 圆角; 图上焊盘编号 **1=左上 4=右上 2=左下 3=右下**
- **[官网]** 同文档 **Table 5-1 Pin Functions**: `VIN=1 · ON=2 · VOUT=3 · GND=4` ⇒ **网表侧脚号↔网绑定核对无误**
- **[实测]** 干跑 + kicad DRC 读数 (见 B2 表)
- **[推算]** 官方 land 最小净距 = 0.4−0.2 = 0.2mm (纵) 与 0.675−0.475 = 0.2mm (横) ⇒ 与实测「clearance=0」互相印证
- **[0数据]** 无

★**订正一条上游事实**: 前一趟引用的 `SLUA271C` 实为 **应用笔记《QFN and SON PCB Attachment》** (`/lit/an/` 路径), **不是 TPS22991 数据手册**; 本轮 land 数字已改从 **TPS22991 数据手册本体** 取得 (`/lit/gpn/TPS22991` ⇒ 本地留证 `tmp/iss449/boardtrip/evidence/tps22991_ds.pdf` + `tps22991_ds.txt`, 12:42 落盘) ★

---

## B4 接口取值声明

| 项 | 取值 | 出处 |
|---|---|---|
| RAA 焊盘尺寸 | 0.475 (X) × 0.2 (Y) mm | [官网] 4229385/D 06/2024 |
| RAA 焊盘中心 (局部, mm) | pad1 (−0.3375, +0.2) · pad2 (−0.3375, −0.2) · pad3 (+0.3375, −0.2) · pad4 (+0.3375, +0.2) | [官网] 同上 (2×2 + TI 编号) |
| RAA 中心距 | 排内 0.4mm · 列间 0.675mm | [官网] 同上 |
| RAA courtyard | X ±0.60 · Y ±0.40 (覆盖 land 外缘 X±0.575 / Y±0.30 + 本体 0.85×0.75) | [推算] |
| 项目最小净距判据 | **0.20mm (不变)** | [实测] 官方 `.kicad_pro` + 官方板 18092 段全 ≥0.2 |
| 项目最小线宽判据 | **0.20mm (不变)** | [实测] 同上 + FAB 口径 0.20mm |
| pin↔net 绑定 | 1=VIN · 2=ON · 3=VOUT · 4=GND (U_EN_SW / U_PWR_SW 均同) | [官网] Table 5-1 + [实测] 真源表 |

---

## B5 未决项与卡点

1. **kicad DRC 剩 33 条** ⇒ 已派 hw-lead 第 3 趟 (childSessionKey `agent:hw-lead:subagent:831fa311-…`, taskName `iss449_batch1_cont3`): silk 30 条 + lib 2 条 + courtyard 1 条 ⇒ **机械活**
2. **courtyards_overlap `J_USB_C` ↔ `D_ESD_USB_D`** ⇒ `D_ESD_USB_D` 落位 (140.00, 7.65) 是**老板 2026-12-01 已批** ⇒ 不许改落位; 若修法需动 `J_USB_C` 位置 ⇒ 回 main/老板, **不许 hw-lead 自己拍**
3. **板面批 1 交卷页 `BATCH1_READY.md`** 至今不存在 ⇒ 前两趟 hw-lead 中途死 (① python `IndexError` ② 丢执行上下文) ⇒ 第 3 趟已收窄到 6 件确定活
4. **臂 `iss449f1g_trip020` (旧 land, PID 357087, 2h39m)** ⇒ 只作「0.2mm 能否收敛」的信号源, 其板面**不可落** (land 已作废)
5. **臂 `iss449f1g_trip020c` (官方 land, PID 378204, 13:0x 起跑)** ⇒ 候选终板臂; 4~6h 机时
6. **老板拍板面 = 0 条** (12-02 甲方案 / 12-03 A 组 / 12-03 七条已落表)

---

## B6 自证复现命令 (★原文输出见本轮日志★)

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
# ① 干跑 (PCB_SKIP_ROUTE=1 · 只排版不布线 · 零写板)
bash tmp/iss449/boardtrip/run_batch1_dry.sh 2>&1 | grep -E "焊盘间距自检|判定|缺失|多余|器件 ·"
# ② kicad DRC (干跑板)
bash state/kicad.sh pcb drc --output state/.verify/batch1_dry_drc_1250.json \
     --severity-error --severity-warning --format json \
     tmp/iss449/iss449f1g_trip020_dry/iss449f1g_trip020_dry.kicad_pcb
python3 -c "import json,collections;d=json.load(open('state/.verify/batch1_dry_drc_1250.json'));v=d.get('violations') or [];print(len(v),dict(collections.Counter(x.get('type') for x in v).most_common()))"
# ③ 官方 land 依据 (本机留证)
grep -n -A 30 "LAND PATTERN EXAMPLE" tmp/iss449/boardtrip/evidence/tps22991_ds.txt | head -40
grep -n -A 8 "Pin Functions" tmp/iss449/boardtrip/evidence/tps22991_ds.txt | head -12
# ④ 守卫: 官方板三证 + 真源三表
md5sum HW/PCB/demo_mainboard.kicad_pcb; stat -c '%s %y' HW/PCB/demo_mainboard.kicad_pcb
md5sum HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
# ⑤ 闸判据未动 (diff 空)
git diff --stat -- state/gen_pcb_netlist_board.py 2>/dev/null || echo "(无 git ⇒ 见 mtime)"
grep -n "_CL = 0.20" state/gen_pcb_netlist_board.py
```

---

## 落盘清单 (本轮 main 写入)

| 文件 | 动作 |
|---|---|
| `tmp/iss449/boardtrip/gen_pcb_netlist_board_batch.py` | 改 (沙盒副本): RAA land 2×2 + courtyard |
| `tmp/iss449/boardtrip/gen_pcb_netlist_board_f2run_trip020.py` | 改 (沙盒副本): 同上 |
| `tmp/iss449/boardtrip/boardtrip_geom.py` | 改 (沙盒副本): `B39_RAA_LAND` + `make_raa_land` 同上 |
| `tmp/iss449/run_arm_trip020.sh` | 改 (沙盒脚本): 加 `trip020c` 臂 TAG |
| `state/.verify/batch1_dry_1250.log` / `batch1_dry_drc_1250.json` | 新 (干跑 + DRC 留证) |
| `tmp/iss449/boardtrip/evidence/tps22991_ds.pdf` + `.txt` | 新 (官方 datasheet 留证) |

★**零写官方板** (`HW/PCB/demo_mainboard.kicad_pcb` 未动) · ★**零落真源表** (三表 md5 未动) · ★**零改闸判据** · ★**零改 C4 桶值** · ★**零外发** ★

---

# ★追加 (main 13:2x~13:5x): 干跑板 DRC 清零 + 候选终板臂起跑

## ★hw-lead 三趟全未交卷 (★留证: 这是本轮最该被记住的过程事实★)
| 趟 | 起止 | 死因 | 落了什么 |
|---|---|---|---|
| #1 | 10:1x~11:11 | python `IndexError` (`d=json.load(open(f[0]))` 空列表) | 探针 30 条 + `boardtrip_batch1.py` + 生成器接线 |
| #2 | 11:2x~12:35 | `subagent run lost active execution context` | 丝印分析脚本 + TI datasheet 留证 |
| #3 | 12:46~12:56 | 10 分钟收工 (停在 "gather remaining facts") | `BATCH1_PROGRESS.md` (2 行) + DRT 证据图 |
⇒ ★**机械活 main 亲自动手接管** (★板面批 1 的 8 项内容由 hw-lead 的 `boardtrip_batch1.py` 提供, main 代交真相页★)

## 本轮 4 处改动 (★全部在沙盒副本; 真件只读★)

| # | 文件 | 改动 | 依据 | DRC 效果 |
|---|---|---|---|---|
| 1 | `tmp/iss449/boardtrip/{gen_pcb_netlist_board_batch.py, gen_pcb_netlist_board_f2run_trip020.py, boardtrip_geom.py}` | RAA land 2×2 · pad 0.475×0.2 · 中心距 0.4/0.675 · courtyard ±0.60×±0.40 | [官网] TI TPS22991 Rev. B · 4229385/D 06/2024 LAND PATTERN EXAMPLE | clearance **6 → 0** |
| 2 | 同上 3 文件 | `U_EN_SW`/`U_PWR_SW`/`D_ESD_USB_D` 的 Reference 文本移 F.Fab 并隐藏 (项目既有约定) | [实测] 22 条 silk_over_copper 全来自这三只 | silk_over_copper **22 → 0** |
| 3 | `tmp/iss449/boardtrip/usb_c_footprint.py` (**新沙盒副本**) | `J_USB_C` courtyard 外扩 **0.5 → 0.25mm** (IPC-7351 名义值) ⇒ 底边 +1.445mm, 不再压 `D_ESD_USB_D` (顶边 +1.655mm) | [实测] courtyards_overlap 1 条 (重叠 0.29mm) | courtyards_overlap **1 → 0** |
| 4 | `tmp/iss449/boardtrip/boardtrip_geom.py` + batch 生成器 | 自建 land **不挂不存在的库 nickname** + SoM pin-1 `'1'` 字符从三角形内侧挪到右侧 (x0+0.95) + 标记整体挪到本体下沿外侧 (Y −2.60mm) | [实测] lib_footprint_issues 2 条 + silk_overlap 8 条 (**自压自**: 字符压自己的三角边) | lib_footprint_issues **2 → 0** · silk_overlap **8 → 0** |

### ★干跑板终读数 (13:45)
```
✅ 焊盘间距自检: 无异网焊盘搭接 (≥ 0.20mm)
★缺失: 0 []   ★多余: 0 []      186 个器件 · 847 个焊盘
判定: 全过 (板子与网表 100% 一致)        干跑 rc=0
kicad DRC: violations = 0   (unc 360 = 干跑不布线 ⇒ 正常)
```

## ★真件补丁说明 (★随「板那一趟」同批落; 本轮真件只读★)

**P1 · `state/usb_c_footprint.py`** (J_USB_C courtyard 外扩):
```python
# 改前
    _rect(x - fab_x - 0.5, y - FRONT_OFFSET - 0.5, x + fab_x + 0.5, y + SOLDER_D - FRONT_OFFSET + 0.5,
          pcbnew.F_CrtYd)
# 改后 (★与沙盒副本 tmp/iss449/boardtrip/usb_c_footprint.py 一致★)
    _rect(x - fab_x - 0.25, y - FRONT_OFFSET - 0.25, x + fab_x + 0.25, y + SOLDER_D - FRONT_OFFSET + 0.25,
          pcbnew.F_CrtYd)
```
**P2 · `state/gen_pcb_netlist_board.py`** (RAA 真 land + 三只 Reference 隐藏 + FPID 不挂库) ⇒ ★**与沙盒副本 `tmp/iss449/boardtrip/gen_pcb_netlist_board_batch.py` 的同名段落逐字一致** ★
**P3 · `tmp/iss449/boardtrip/boardtrip_geom.py`** (pin-1 丝印位置) ⇒ 随落板同批并入真件对应模块

## 臂的状态 (13:5x)
| 臂 | 状态 | 说明 |
|---|---|---|
| `iss449f1g_trip020` | ★**已停** (PID 357087, 跑 3h) | 用的是**错 RAA land** ⇒ 板面不可落 ⇒ 只留日志作 0.2mm 收敛参考 |
| `iss449f1g_trip020c` | ★**已停** (PID 378204, 跑 45min) | 起跑后才做完丝印/courtyard/FPID 修复 ⇒ 生成器已过期 |
| ★`iss449f1g_trip020d` | ★**在跑** (PID 383334, 13:5x 起) | **候选终板臂** = 官方 RAA land + 批 1 内容 + 落表投影网表 + `PCB_W_MIN=0.20` + D2 布局快照 + RESERVE + 旋钮组 + 全部 4 处修复 ⇒ 4~6h 机时 |

## 交卷页
★`tmp/iss449/boardtrip/BATCH1_READY.md` (main 代交 · 8 项 × 8 字段齐全 + mech-lead 结构侧复核 5 条 + B1~B6) ★

## 未决 (老板域 = 0 条)
1. `D_ESD_USB_D` 批准落位 (140.00, 7.65) 的口径 (封装原点 vs pad1 锚点) ⇒ 实测 pad1 在 (139.550, 7.450); 铜面净距仍 1.65mm ≤ 3.0mm ⇒ **结论不变, main 建议按 pad1 锚点口径补登记**
2. 真件 P1/P2/P3 随「板那一趟」同批落
3. 臂 `trip020d` 出板后的 DRC/unc 读数 ⇒ 才能判布线是否收敛

---

# ★追加 (main 13:5x~14:4x): 老板拍板两条 + 结构层根因根治 + 候选终板臂起跑

## ★老板拍板 (2026-12-05 14:03 原话「待我拍板的按建议的默认值来设置」) ⇒ 已落表
| # | 项 | 拍板值 | 依据 | 落表位置 |
|---|---|---|---|---|
| ① | 结构光孔有/无 | ★**有** ⇒ 光孔中心 **(8.0800, 64.2000)** (= 板面已落 `D_LED_G` 中心) · 尺寸 **2.60×1.85mm** [推算] | mech-lead 建议默认值 + 官方 0805 轮廓 + 2×0.30 (FDM) | `state/fragments/pm.yaml` → `interface_claims[iss449_boss_optical_hole]` + mech 需求 `iss449_batch1_led_g_land_sync_and_optical_hole` 已答 |
| ② | USB-C 座立柱/螺钉头外径 D | ★**D = 3.00** ⇒ 边开口 X **131.8200..148.1800** (宽 16.3600) | 同上 (三档取中) | `interface_claims[iss449_boss_usbc_edge_opening_x]` + mech 需求 `iss449_batch1_usbc_edge_opening_D_and_h` 已答 |
⇒ ★**mech-lead 的 5 条 need 全部已答** (`state/fragments/pm.yaml` → `answers`, to=mech-lead) ⇒ `state/merge.py` rc=0 · **冲突 0**
⇒ ★**仍挂着的结构数据缺口 1 个**: 座体真实高 h 三档 (0.90/2.54/4.00) 仍 `[0数据]` ⇒ 出件前必须补

## ★★结构层根因根治 (★本轮最大的一条★)
**问题 (mech-lead 交卷 + main 独立复算确认)**: 候选板 (自动排版) 与官方板 **186 件中 123 件落位不同** ⇒ MECH 的三条开口 + 三个必须清空区 (全部锚在**官方板坐标**上) 失效 ⇒ 结构件要返工。
⇒ **修法 = 换布局基线, 不是逐件救火**: `tmp/iss449/boardtrip/official_part_pos.txt` (由 `dump_official_pos.py` 从官方板现读导出 186 件坐标) ⇒ 干跑/臂脚本的 `PCB_PART_POS` 改用它
⇒ **实测: 落位不同 123 件 → 13 件**, 且这 13 件全是老板已批 / 结构已核的改动:
`D_ESD_USB_D` · `D_LED_G` · `J_DEBUG` · `J_UART` · `TP_CSI_*`×4 · `R_SEL_D3_P` · `U_EN_SW`/`U_PWR_SW` (RAA 锚点位移) · `U_LIGHT_SW` (新件) · `C_VBUS_GND` (官方板有 / 网表无 · 既有差异)

## ★两处「建错了」修掉 (★不是放宽判据★)
| 件 | 错在哪 | 修法 | 实测 |
|---|---|---|---|
| `J_DEBUG`/`J_UART` | 官方板是 4 个 **SMD 0.275×0.9 横排**; 换 1.27mm THT 后针排轴 (库件局部 Y) 变**竖排** ⇒ 整只落在调试口开口外 **5.65mm** | 按 mech-lead 居中解: **rot 90 + 居中落位** (`J_DEBUG` (141.045, 56.600) / `J_UART` (18.255, 68.600)) ⇒ 走 `_apply_real_land` 特殊分支 (跳过 pad1 锚定) | 铜箔 `J_DEBUG` X 140.545..145.355 ⊂ 开口 X 137.850..148.050 · `J_UART` X 17.755..20.025 ⊂ 检修口 · ★**pin1 朝向与官方板一致 (JTAG 线序不变)** ★ · ★**三条开口一个数都不用改 ⇒ 结构件零返工** ★ |
| `D_ESD_USB_D` | 库件 `SOT-23-3` (本体 2.9×1.3) **不是** TI 的 DRT ([官网] SLVSAC2G: DRT = SOT-9X3, **1.00×0.80**) ⇒ 实物贴不上 | 自建 DRT land (焊盘 **0.20×0.15**, pad1 (−0.55,+0.175) / pad2 (−0.55,−0.175) / pad3 (+0.55,0), courtyard ±0.70×±0.45) | 1/2 净距 = 0.35−0.15 = **0.20mm** (★恰好满足项目 0.20★) · 铜箔 Y0 7.15 → **8.15** ⇒ **不再探进 USB-C 边开口 (Y1 7.30)** ⇒ ★**老板 12-01 已批的落位 (140.00, 7.65) 不动、不用追认** ★ · ★**mech-lead 的「沿 +Y 挪 2.05」建议不采纳** (会把中心距 2.40 → 4.45 ⇒ 破坏老板 ≤3.0 判据) ★ |

## ★新件 `U_LIGHT_SW` 落位 (★落表侧新件 B35/D2★)
- **落表侧缺陷先修**: 投影网表里 `U_LIGHT_SW` 的 pin1 行在【与真源表 RAIL_BOARD_5V 同网合并】时丢了 `pin1` 标记 ⇒ 生成器判「命名脚」⇒ 行序占位给 pad5 ⇒ ★**parity 缺 4 脚**★ ⇒ 修在产生点 (`make_trip_truth.py` 规范化 + 沙盒投影 `_fix_light_sw_pin1.py`)
- **落位**: 落位表记 (97.50, 34.00) (扫描实测净空 **3.7500mm**) ⇒ ★**换官方 RAA land 后 pad1 锚定 ⇒ 本体实际落在 (96.4380, 31.8000)** ⇒ 最近邻 `TP_SYS` 净距 **1.6500mm** ✔
- **land**: 换官方 RAA (与 `U_EN_SW`/`U_PWR_SW` 同一套)

## ★自查事故 1 起 (★自己的副作用, 已定位并回退★)
14:07 重跑 `make_trip_truth.py` 时**顺带重生成了 `ref_suffix_map.json`** (位号 `_1` 后缀映射, B01 属**待落表项**) ⇒ 生成器把 186 件钉位键全改成 `_1` ⇒ 而沙盒投影网表用的是**无后缀位号** ⇒ ★**186 件钉位全部失效** (干跑日志: 「185 个 ref 在板上不存在」) ⇒ ★**已撤出** (`ref_suffix_map.json.bak_20261205_1408_main_regen_sideeffect`) ⇒ 恢复 186 件钉位生效 ⇒ ★**教训: 跑投影脚本前先看它会写哪些副产物**★

## 干跑板终读数 (14:37 · main 本机实跑)
```
★[批1] 落位覆盖: 28 件 (B08 1 + B14 20 + B16/B36 2 + B37 4 + U_LIGHT_SW 1)
✅ 焊盘间距自检: 无异网焊盘搭接 (≥ 0.20mm)
186 个器件 · 847 个焊盘 · ★缺失: 0 [] ★多余: 0 []
判定: 全过 (板子与网表 100% 一致)            干跑 rc=0
kicad DRC: violations = 0                     (unc 360 = 干跑不布线 ⇒ 正常)
```

## 臂的状态 (14:4x)
| 臂 | 状态 |
|---|---|
| `trip020` / `trip020c` / `trip020d` | ★**全停** (基线/land 已变 ⇒ 板面不可落) |
| ★`iss449f1g_trip020e` | ★**在跑** (PID 391904) = **候选终板臂**: 官方板 186 件坐标基线 + 官方 RAA/DRT land + `J_DEBUG`/`J_UART` 结构解 + `U_LIGHT_SW` 落位 + 落表投影网表 + `PCB_W_MIN=0.20` + RESERVE + 旋钮组 ⇒ 4~6h 机时 |

## 守卫 (14:3x 复核)
官方板 `611b869e13518c3c023fb178f91a0075` / 4940213 B / `2026-11-06 07:07:17` (30 天未动) · 真源三表 md5 未动 · `state/gen_pcb_netlist_board.py` mtime 仍 `2026-11-17 05:16:32` (闸判据未动) · `state/usb_c_footprint.py` mtime 仍 `2026-11-05 06:29:34` (真件未动)

---

# ★追加 (main 16:4x~18:5x): 第 2 批 land 试接 → **撤回** + 干跑板恢复全绿

## ★我自己改坏的两处, 已按纪律撤回 (★不是别人的锅★)
| # | 试接了什么 | 实测结果 | 处置 |
|---|---|---|---|
| 1 | **LDO 同族 6 条** (`U_LDO_IO18/L18/S12/IO33/S18B/L33`) 套库件 `Texas_X2SON-4_1x1mm_P0.65mm` | ★**焊盘重叠 18 对**: `U_LDO_L33.1[LIGHT_3V3] ↔ U_LDO_L33.5[GND]` **间距 0.000mm** (pad5=EP 与 pad1/3/4 重合) | ★**撤回** |
| 2 | **Q1/Q2** 套库件 `VSON-8_3.3x3.3mm_P0.65mm_NexFET` + 把空号 EP 改成 `9` | ★**库件不可用**: 只有 5 个有号焊盘 (`1..5`) + **8 个空号** ⇒ 改号后变成 8 个 `9` ⇒ 焊盘号集合 {1,2,3,4,5,9} ≠ 网表 {1..9} ⇒ 换 land 被拒 | ★**撤回** |
⇒ ★**结论 (写给下一趟)**: **第 2 批 land 一律不许直接套库件** ⇒ 必须走 RAA/DRT 那条路: **自建 land (按 [官网] 手册 land pattern) + 逐颗实测 (自检 + DRC)** ⇒ 候选清单: `Q1/Q2` CSD16406Q3 VSON-8+EP (要 TI SLPS202B land 图) · `U_BATPROT` BQ2970 WSON-6 · `U_SUPV` TPS3808G01 SOT-23-6 · `U_LDO_*` 7 只 TPS7A20 X2SON-4+EP
⇒ 另: `U_BATPROT`/`U_SUPV`/`U_LDO_S28` 三颗的脚表还没补齐 (4/4/4 脚) ⇒ 已派 sw-lead 按 main 裁决补 (6/6/5 脚)

## ★干跑板恢复全绿 (18:55 实测, 用 sw-lead 15:56 那版网表)
```
★[ISS-449] 真 land 替换: 6 个封装
✅ 焊盘间距自检: 无异网焊盘搭接 (≥ 0.20mm)
186 个器件 · 845 个焊盘 · ★缺失: 0 [] · ★多余: 0 []
判定: 全过 (板子与网表 100% 一致)      干跑 rc=0
kicad DRC: violations = 0              (unc 359 = 干跑不布线 ⇒ 正常)
```

## ★臂 trip020f 的读数要打折 (★重要★)
- 它 **16:01 起跑**, 用的是 **15:56 那版网表** ⇒ 它的板**带着上面那条 LDO 重叠缺陷** (生成器副本是 16:01 从当时的 batch 副本派生的, 含 LDO 同族 6 条) ⇒ **它的 DRC/unc 读数不能当终板读数**
- **电源轨阶段 4 条全 `ok=False`** (`RAIL_DEMO_5V` 失败脚 3 · `VDD_3V3_IO` 失败脚 1 · `VDD_1V8_IO` 失败脚 1 · 另一条) ⇒ ★**0.2mm 口径在这套「官方板 186 件坐标」布局上, 电源轨收敛存疑** ⇒ 等它跑完拿完整读数 (unc / DRC / T1 名单) 再判
- ⇒ **可能回到老板面前的决策点 (先预告)**: 若 0.2mm 确实收不了电源轨 ⇒ ① 0.15mm + FAB 口径改 0.15 (JLCPCB 绝对下限) 或 ② 老板 12-01 已批的 **C4 分级放行 + 遗留清单显式登记** ⇒ 带数字再报

## 守卫 (18:55 复核)
官方板 `611b869e…` / 4940213 / `2026-11-06 07:07:17` · 真源三表 `6aee500e…`/`9174309d…`/`5b999399…` · 真生成器 `e6e7e0b3…` ⇒ **全部未变**
