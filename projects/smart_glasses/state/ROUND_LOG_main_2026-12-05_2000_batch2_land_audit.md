# ROUND LOG · main · 2026-12-05 20:00 · 板面第 2 批 land · 库件审计 + DQN land [官网] 核对

## B1 结论摘要（带数字）

### 1 · 4 个候选库件几何审计 [实测·本机 KiCad 库实读]
| 库件 | 目标器件 | 实测最小净距 | 判定 |
|---|---|---|---|
| `Package_TO_SOT_SMD:SOT-23-6` | `U_SUPV` | pad1↔2 = **0.35mm** | ★**可用**★ |
| `Package_SON:Texas_X2SON-4_1x1mm_P0.65mm` | 7 只 LDO | pad↔EP = **0.066mm** | ✗ < 0.20 |
| `Package_SON:WSON-6_1.5x1.5mm_P0.5mm` | `U_BATPROT` | pad1↔2 = **0.0（重叠）** | ✗ |
| `Package_SON:VSON-8_3.3x3.3mm_P0.65mm_NexFET` | `Q1`/`Q2` | 仅 **5 个有号焊盘**+8 个空号 · pad1↔2 = 0.14 | ✗ |

⇒ ★**4 个库件只有 1 个能用** ⇒ `U_SUPV` 可直接套 `SOT-23-6`；其余 3 类必须自建 land + 逐颗实测

### 2 · [官网] 脚号确认（TI TPS7A20 数据手册 Pin Functions）
X2SON(DQN): **IN=4 · OUT=1 · EN=3 · GND=2 · Thermal Pad=5**（EN 内部 500kΩ 下拉 ⇒ 悬空=关断）
⇒ ★**我给 `U_LDO_S28` 补的 pin3(EN) + 保留的 pin1(OUT)/pin4(IN) 映射与 TI 手册逐字一致**★（我先前撤销「1/4 对调」是对的）

### 3 · ★★新发现: TI 官方 DQN land 与项目 0.20mm 判据可能真冲突★★
[官网] TPS7A20 手册 p.61 · 图 **4215302/E 12/2016** · LAND PATTERN EXAMPLE 逐字读数:
- 4 个外围焊盘 = **0.36 (水平长边) × 0.21 (垂直短边)** · 垂直 pitch **0.65** · 左右焊盘**中心线**间距 **0.86**
- 中央 5 号焊盘 = **45° 菱形 (正方形旋转) · 边长 0.48**
⇒ 按这些数自洽计算: 焊盘内角 (0.25, 0.22) → 菱形边 |x|+|y|=0.3395 ⇒ **净距 = (0.47−0.3395)/√2 = 0.092mm**
⇒ ★**但图上另标 "(0.22) TYP EXPOSED METAL CLEARANCE" 与我算的 0.092 对不上** ⇒ 说明我至少读错一个尺寸, 或该标注指的不是 pad 金属↔EP 金属
⇒ ★**因此: 不许凭这次读数手建 DQN land**★ ⇒ 需第二来源（TI EVM / JLCPCB 库 land / 更高精度重读）

⇒ 若读数最终确认 ⇒ **这是本项目第一次真正的「判据 vs 厂商 land」冲突**（RAA 那次是 land 建错, 不是判据问题）⇒ 需老板拍:
   A 判据对「同封装内 pad↔EP」按厂商 land 豁免（★需硬证据★）· B 缩小 EP 满足 0.20（牺牲散热/GND 回路）· C 换封装
   ⇒ ★**main 不会先改判据**（RAA 的教训: 先怀疑产物实现, 再怀疑判据）★

## B2 验收标准自评
| # | 验收线 | 判定 |
|---|---|---|
| 1 | 4 个库件几何审计 | 通过 [实测] |
| 2 | TPS7A20 脚号 [官网] 核对 | 通过 [官网] |
| 3 | DQN land 读数自洽 | **不通过**（0.092 vs 图上 0.22 对不上）⇒ 不手建 |
| 4 | 第二来源核实 | **未验** |
| 5 | 守卫（板/三表/生成器） | 通过 [实测] `611b869e…` / `6aee500e…`·`9174309d…`·`5b999399…` / `e6e7e0b3…` |

## B3 证据分级
[官网] TPS7A20 手册 Pin Functions + p.61 land 图 4215302/E · [实测] 库件几何 + 守卫 · [推算] pad↔EP 0.092mm 的自洽计算 · [0数据] 第二来源 · 臂终值

## B4 接口取值声明
`U_SUPV` land = `SOT-23-6`（可用）· `U_BATPROT`/`Q1`/`Q2`/7 只 LDO land = **待自建** · X2SON 脚号 = 1=OUT/2=GND/3=EN/4=IN/5=EP（[官网]）

## B5 未决项与卡点
1. ★DQN land 读数不自洽 ⇒ 需第二来源 ⇒ 才谈自建
2. ★若确认冲突 ⇒ 老板拍 A/B/C
3. 臂 trip020f 终值 + 电源轨顺序实验（臂自述「差分对先挑走廊 ⇒ 电源要让路」）
4. `Q1`/`Q2` VSON-8+EP 与 `U_BATPROT` WSON-6 的 [官网] land 待取（TI SLPS202B / BQ2970 手册）

## B6 自证复现命令
```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
bash state/pcbnew_py.sh /tmp/probe_fp.py            # 4 个库件几何 (本次脚本)
pdftotext -layout -f 61 -l 61 tmp/iss449/boardtrip/evidence/tps7a20_ds.pdf -   # DQN land 图文字
sed -n '158,190p' tmp/iss449/boardtrip/evidence/tps7a20_ds.txt                  # Pin Functions
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv state/gen_pcb_netlist_board.py
```
★零写官方板 · 零落真源表 · 零改闸判据 · 零改 C4 桶值 · 零外发 · 未替老板拍板★
