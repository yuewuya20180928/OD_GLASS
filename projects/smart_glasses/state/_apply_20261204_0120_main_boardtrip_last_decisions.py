#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★【2026-12-04 01:2x · main (cron lane 5bd48f25) · 「板那一趟」开工前 7 条待拍板登记★★

★**本脚本只做四件事** ★
  ① 登记 7 条 boss need 到 `state/fragments/pm.yaml` 的 `needs_from` (★追加式·文本插入·老字一字未删★)
  ② `DECISION_ONE_PAGER_2026-11-22.md` 追加一节 (★表格行里带 key ⇒ 闭环闸 T1 覆盖得到★)
  ③ `state/BOARD_TRIP_WORKPACKET_2026-12-03.md` 追加 §G (★独立复核 3 条 + 42 条分类 + 7 条拍板面 + 两处硬伤★)
  ④ 新建 `state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md` (★老板一次确认件★)

★**纪律** ★
  - 零写板 (板三证跑前跑后逐字未变) · 零落表 (三张真源表 网表/脚表/BOM 一个字节未动)
  - 零改既有闸判据 · 零碰回函工具 (`state/board_decision_reply_mapper.py` 一字未动 ⇒ 不触发闭环闸 T3b)
  - 零外发 · 未代老板拍任何桶值 (这 7 条的 `decision` 字段留空 ⇒ 老板回完由 main 代录)
  - 写盘纪律: 内存构造 → 内存校验 → 原子写 (tmp + os.replace) → 写后回读自证 → 失败即回滚
  - 写前 CAS (md5) · 备份名带秒 + pid

★**为什么不改清单页的两处硬伤 (O1/O2)★ ★
  那两处错误文本**同时被固化在三道闸的期望文本里**
  (`HW/check_onepass_veto_to_boardside_gap.py:842/846/886` · `HW/check_onepass_preflight_coverage.py:307/308`
   · `HW/check_onepass_patch_landing_gate.py:559`) ⇒ 单改页会当场打红既有闸 ⇒ 属「改既有闸判据」
  ⇒ 本 lane 不单方面动 ⇒ 登记成板那一趟【第 0 步】动作 (生成器 + 页 + 闸期望文本同批改·判据方向不动)
"""

import hashlib
import io
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
PAGER = os.path.join(PROJ, "DECISION_ONE_PAGER_2026-11-22.md")
PM = os.path.join(PROJ, "state", "fragments", "pm.yaml")
WP = os.path.join(PROJ, "state", "BOARD_TRIP_WORKPACKET_2026-12-03.md")
BOP = os.path.join(PROJ, "state", "BOARD_TRIP_BOSS_ONEPAGER_2026-12-04.md")
NEWPAGE = os.path.join(PROJ, "state", "BOARD_TRIP_LAST_DECISIONS_2026-12-04.md")
BOARD = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")

TS = time.strftime("%Y%m%d_%H%M%S")
PID = os.getpid()


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def backup(path):
    dst = "%s.bak_%s_%d_main_boardtrip_last_decisions" % (path, TS, PID)
    shutil.copy2(path, dst)
    return dst


def atomic_write(path, text):
    d = os.path.dirname(path)
    tmp = os.path.join(d, ".tmp_%s_%d_%s" % (os.path.basename(path), PID, TS))
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


# ======================================================================
# ★★ 7 条待拍板项 (★建议默认值 · 非已决定 · 老板回完由 main 代录 decision★) ★★
# ======================================================================
DECISIONS = [
    dict(
        dcode="D1",
        key="boss_boardtrip_id_detect_code_table_20261204",
        item="板那趟 B34 · ID_DETECT_0/1 编码档位表 (几档/每档电压) 未拍 ⇒ 10k 上拉打到 3.3V 打进 1.8V 域 ADC = 过压",
        rec="2 bit / 4 档 · 每网 3 档电平 0 / 0.9 / 1.8V · 上拉改挂 VDD_1V8_IO · 本板装 00 档 · SW 窗口 0.3/1.2/1.5V",
        cons="照旧 ⇒ 板型识别失效 + SoC 球位过压 ⇒ 板那趟画完才发现 = 板 md5 变第二次 ⇒ Gerber/投产包全作废",
        blocked="B34_ID_DETECT_ENC.blocked_by = 编码档位表 (几档/每档电压) 未拍 ⇒ 老板 + SW 侧",
        grade="[实测] 板面 4 只器件 pad→net/Value + 终点 J_SOM_P1.pin32=SARADC_VIN2_HW_ID / pin36=SARADC_VIN4 (1.8V 域) + 可用 1.8V 轨 RAIL_VDD_1V8_IO (U_LDO_IO18 TPS7A20-18 必装) · [官网] RK3572 datasheet §3.10 Table 3-16 (AIN 模拟输入 1.8V 域) · [推算] 电平档位与分压比",
        fallback="★main 不代拍 ★⇒ 老板不回 = 本条维持『未拍』⇒ 板那一趟的 B34 动不了 ⇒ 其余 40 条照做, B34 整条进遗留清单 (C4 遗留只许变少 ⇒ 届时 C4 也要改 ⇒ 桶值是老板那一栏 ⇒ 归老板)",
    ),
    dict(
        dcode="D2",
        key="boss_boardtrip_light5v_source_and_esd_20261204",
        item="板那趟 B35 · LIGHT_5V 无 5V 源 + D_ESD_LIGHT 的 ESD 选型 未拍 ⇒ 相机 VCC5V 悬空",
        rec="源 = 一颗 TPS22991RAA 负载开关 (与现役 U_EN_SW/U_PWR_SW 同型 · UQFN-4 RAA · 库件现成) 把板上已有的 RAIL_BOARD_5V 送到 LIGHT_5V · 使能跟 CARRIER_BOARD_EN 同源 · 不引 LDO (5V→5V 用 LDO = 白占面积白发热) · D_ESD_LIGHT = TPD1E05U06DPYR (与 D_ESD_CAM 同件 · X1SON-2 · 单通道) ⇒ 零新封装",
        cons="照旧 ⇒ 相机无 5V ⇒ 相机不出图 ⇒ 端到端 <60ms 测量无对象 (与 C4 里 22 条遗留同源死因)",
        blocked="B35_LIGHT_5V_SOURCE.blocked_by = 5V 源器件选型 (型号/封装/输出电流/压差) 未拍 + D_ESD_LIGHT 的 ESD 阵列选型未拍 ⇒ 老板",
        grade="[实测] 板面 LIGHT_5V 全网仅 3 焊盘 (D_ESD_LIGHT.1 + CONN_CAM.30/31) + 1 段铜 = 0 源 · 网表 L160 D_ESD_LIGHT 行 value='ESD 阵列 [待选型]' 封装/OPN 空 · 板面 RAIL_BOARD_5V 只挂 U_EN_SW.3 (负载开关 VOUT) ⇒ 板上已有 5V · [官网] TPS22991RAA = UQFN-4 RAA 0.85×0.75 (板上已有同型 land 两只) · TPD1E05U06DPYR = TI 单通道 ESD X1SON-2 (D_ESD_CAM 同件)",
        fallback="★main 不代拍 ★⇒ 不回 = B35 整条不做 ⇒ LIGHT_5V 仍是 0 源 ⇒ 相机不出图 ⇒ 端到端测量仍无对象",
    ),
    dict(
        dcode="D3",
        key="boss_boardtrip_som_pin1_silk_20261204",
        item="板那趟 B38 · 4 个 SoM 座 pin-1 极性丝印图形三选一 (极性三角/缺口/极性字符) 未拍 ⇒ 丝印层零极性标注",
        rec="极性三角 (F.SilkS 实心三角 + '1' 字符) · 不改焊盘几何 ⇒ 母座无防呆 ⇒ 自己加标记 · 三角是贴片/装配最通用标识 · 改 pad 形状 = 额外板面风险与『只改一次』相悖",
        cons="照旧 ⇒ 座装反 = 101 处 GND 接到带电信号 = 硬短 ⇒ 板报废 (不是调试问题)",
        blocked="B38_SOM_PIN1_SILK.blocked_by = 丝印图形选哪一套未拍 ⇒ 老板 + main (排归属 V-1-① 未定案 ⇒ 若定案是『本板两排反』本条要跟着改)",
        grade="[实测] 4 个座 F.SilkS 图元数 = 0 (J_SOM_P1/P2/P3/P4 各 = 0) · 丝印类动作不带网名 ⇒ 26 个位号标记法天然抓不到 (盲区) · [官网] Hirose 原图 Note 4 'This connector is NOT polarized' · [推算] 装反 = 101 处硬短 (由 V-2 实测推出)",
        fallback="★main 不代拍 ★⇒ 不回 = 丝印三选一悬着 ⇒ 板那趟要么跳过 (装反风险留到装机) 要么 main 自行选一个 (= 变相代拍, 违反纪律)",
    ),
    dict(
        dcode="D4",
        key="boss_boardtrip_tp_csi_reloc_method_20261204",
        item="板那趟 B37 · TP_CSI_ 四只测试点落位三修法 (①改真源框 / ②挪板 / ③记已知偏差) 未拍 ⇒ 四只全在 SOM_AREA 承载区内",
        rec="② 挪板 = 四只 TP 挪出 SOM_AREA (框外净空 ≥ 0.60mm) · ① 改真源框 = 动 SoM 座承载区定义 (大改且会连带推翻 C4 几何版本) ⇒ 排除 · ③ 记已知偏差 = 闸仍红 + 装配干涉风险留存 ⇒ 不闭环 ⇒ 排除 · TP_CSI_D0_N 自身网 0 铜 ⇒ 挪它零额外代价",
        cons="照旧 ⇒ check_som_area_overlap.py 仍 rc=1 (净距 0.360 < 0.60) ⇒ 四只 TP 永久压在 SoM 座承载区上",
        blocked="B37_TP_CSI_RELOC.blocked_by = 三修法未拍 ⇒ 老板 (ISS-430 Q1 已登记) · 生成器 TP 落位候选表改动归 main 排期",
        grade="[实测] 四只 TP 绝对坐标 (39.50/44.30/58.70/63.50, 55.30) 焊盘带 x[39.610..63.790] y[54.750..55.650] 全在 SOM_AREA x[8..76] y[6..56] 内 · 闸现状 rc=1 (C4 0.360 < 0.60) · CSI_D0_D0_N 自身网 0 铜 · [推算] 三网重布级联",
        fallback="★main 不代拍 ★⇒ 不回 = B37 不动 ⇒ SOM_AREA 闸维持 rc=1 ⇒ 那道闸在板那趟开工前就红着",
    ),
    dict(
        dcode="D5",
        key="boss_boardtrip_led_g_escape_method_20261204",
        item="板那趟 B36 · LED_G 逃逸三选一 (换层/换过孔/LED_B 改道) 未拍 ⇒ J_SOM_P4 0.40mm 针距把 LED_G 掐到 0.2000mm 零裕量",
        rec="① 换层 = LED_G 就近过孔转内层走线 · ② 排除 (过孔焊盘 Ø0.6 > 0.4mm 针距 ⇒ 过孔塞不进这两个焊盘之间) · ③ 排除 (LED_B 改道只是把问题搬到 LED_B 那侧 ⇒ 外层仍留一对 0.2mm 平行铜 ⇒ 零裕量不解) · ★另: 本条必须与布局修正同批把 R_LED_G 挪到 LED 行 (LED_G_D 现在 0 段铜) ⇒ 否则 LED_G_D 仍不通",
        cons="照旧 ⇒ 0.2mm 零裕量 (板厂制程波动即短) + LED_G_D 93.492727mm 横跨全板仍是 0 铜 ⇒ 又是 45 条未连网里的一条",
        blocked="B36_LED_G_ESCAPE.blocked_by = 逃逸三选一未拍 ⇒ 老板 + main · D_LED_G 落位被 main 锁死『假设 B = 位置不动』⇒ 若推翻该假设 93.492727mm 段长要重算",
        grade="[实测] J_SOM_P4 pad19(LED_G) x[31.100..31.300] / pad21(LED_B) x[30.700..30.900] ⇒ 焊盘间距 0.2000mm · 我方铜平行净距 0.2000mm = DRC 阈值零裕量 (violations=0) · LED_G 13 段铜 / LED_G_D 0 段 · R_LED_G @ X=5.90 (I2C 上拉列) vs D_LED_G @ Y=56.80 (LED 行) ⇒ 93.492727mm · [推算] 过孔 Ø0.6 > 针距 0.4 ⇒ 塞不进",
        fallback="★main 不代拍 ★⇒ 不回 = LED_G 逃逸方式悬着 ⇒ 布局修正那一步没有确定的 LED_G 走线方案 ⇒ 布局改完也布不通 ⇒ 白跑一轮布线",
    ),
    dict(
        dcode="D6",
        key="boss_boardtrip_opn_package_map_5refs_20261204",
        item="板那趟 B40+B41 · 5 个 ref + 同族 6 只 TPS7A20 的最终 OPN↔封装映射 未拍 ⇒ 板上 5 个 FPID 全是通用模板 (现役板装不上真件)",
        rec="按 ISS-354 已用原厂手册核完的映射落 (见下表) · ★连带: 本条要在板那趟第 0 步把清单页 O1 硬伤 (U_BATPROT 被写成 TPS3808G01DBVR) 同批修正 ⇒ 生成器 + 清单页 + 三道闸的期望文本同批改 · 判据方向不动",
        cons="照旧 ⇒ 通用模板 land ⇒ 真件落不下 (首版装机就失败) + 脚号全错 ⇒ 电源链与电池保护链不工作",
        blocked="B40_FP_5REF_SWAP.blocked_by = 最终 OPN 与封装映射表 ⇒ 老板拍 + 落表 · B41_FP_TPS7A20_FAMILY.blocked_by = 最终 OPN 的封装映射 ⇒ 老板拍 · 必须与 B40 同趟做 (拆开 = 板 md5 变第二次)",
        grade="[官网] TI CSD16406Q3 (SLPS202B) = VSON-CLIP DQG 8 脚 + 中心 EP · 3.3×3.3 · 1=S/2=S/3=S/4=G/5..8=D · EP=D · TI BQ2970 = 6-pin DSE (WSON) 1.50×1.50 · 1=NC/2=COUT/3=DOUT/4=VSS/5=BAT/6=V− · TI TPS7A20 家族 = DQN (X2SON) 1.0×1.0 · 1=OUT/2=GND/3=EN/4=IN/5=EP · TI TPS3808G01 = SOT-23-6 (DBV) 2.90×1.60 · 1=RESET/2=GND/3=MR/4=CT/5=SENSE/6=VDD · TPS7A20 全 30 档共用 X2SON (0.8~5.5V) · [实测] 板面 5 个 FPID 全空 · 本机 KiCad 库无 TI 'DQG' 原名 ⇒ 起点用 Package_SON:VSON-8_3.3x3.3mm_P0.65mm_NexFET 并按 SLPS202B §7.2/7.3 逐脚核对",
        fallback="★main 不代拍 ★⇒ 不回 = 5 个 ref 的 land 保持通用模板 ⇒ 板子造出来装不上真件 ⇒ 返工 = 板 md5 变第二次",
    ),
    dict(
        dcode="D7",
        key="boss_boardtrip_q1q2_padnet_target_20261204",
        item="板那趟 B42 · Q1/Q2 最终 OPN 与板面 pad→net 目标 未拍 ⇒ 栅极接到了源极 (两只共挂 BAT_GATE) ⇒ MOS 不工作",
        rec="Q1/Q2 = CSD16406Q3 (VSON-8 + EP) · 新 land pad1/pad2/pad3 = 源极网 (各挂各的) · pad4 = 栅极网 (拆掉 BAT_GATE 共网) · pad5~pad8 + 中心 EP = 漏极网 · 符号补 8 脚 ⇒ 网表 + 脚表同趟落表 · ★连带: 本条要在板那趟第 0 步把清单页 O2 硬伤 (pad 目标写成 pad2=G) 同批修正",
        cons="照旧 ⇒ 栅网挂源极 + 两个源极被短在一起 ⇒ 共源 ⇒ 背靠背拓扑失效 ⇒ 电池保护链不工作",
        blocked="B42_Q1Q2_PADNET.blocked_by = Q1/Q2 最终 OPN (CSD16406Q3 / BQ2970) ⇒ 老板拍 · 符号补 8 脚 ⇒ 网表 + 脚表两张真源表落表",
        grade="[官网] CSD16406Q3 脚号 1=S/2=S/3=S/4=G/5=D…8=D + 中心散热 pad = D (SLPS202B Top View 渲染复核) · [实测] 板面 Q1/Q2 各 5 pad (2..6) pad2 挂 BAT_GATE · 两只同挂 BAT_GATE ⇒ 栅极接到源极 ⇒ MOS 不工作 · 符号 SYM_Q1/SYM_Q2 只有 pin2 一脚 ⇒ 板面 ≠ 原理图面 · grep -c BAT_GATE HW/netlist_v1.csv = 1",
        fallback="★main 不代拍 ★⇒ 不回 = 两只 FET 的 land 与 pad→net 保持现状 ⇒ 电池保护链不工作 ⇒ 装机后电池侧直接短路风险",
    ),
]

# ======================================================================
# ★★ 映射表 (D6 的官网映射 · 直接抄 ISS-354 §B2 的读数·不二次改写★) ★★
# ======================================================================
OPN_TABLE = """★**建议默认值的映射表 (★逐字抄 ISS-354 交卷页 §B2 的 [官网] 读数·本轮未二次改写★)** ★

| ref | 建议 OPN | 真封装 | 原厂脚号 (★官网读数★) | 板面现状 (★实测★) |
|---|---|---|---|---|
| ★`Q1` / `Q2` ★ | ★**TI `CSD16406Q3`** ★ | ★VSON-CLIP (DQG) 8 脚 + 中心散热 EP · 3.3×3.3mm ★ | ★1=S / 2=S / 3=S / **4=G** / 5=D…8=D · EP=D ★ | ★各 5 焊盘 (2..6) · 1.27mm 双排 · pad0.6×0.9 · bbox 3.74×4.00 · pad2 挂 `BAT_GATE` = 真件源极 ⇒ 栅极接源极 ★ |
| ★`U_BATPROT` ★ | ★**TI `BQ2970`** ★ | ★6-pin DSE (WSON) · 1.50×1.50×0.75mm ★ | ★1=NC / 2=COUT / 3=DOUT / 4=VSS / 5=BAT / 6=V− ★ | ★6 焊盘 (2..7) · bbox 4.94×5.00 · 脚号整体错位 +1 (板面 pad7 真件上不存在) ★ |
| ★`U_LDO_S28` ★ | ★**TI `TPS7A2028DQNR`** ★ | ★X2SON (DQN) 1.0×1.0mm · 5 焊盘 ★ | ★1=OUT / 2=GND / **3=EN** / 4=IN / 5=散热焊盘(EP) ★ | ★4 焊盘 (1,2,4,5) ⇒ **缺 EN(3) ⇒ TI 内部 500kΩ 下拉 ⇒ 永远关断 ⇒ 7 路 LDO 全灭 ⇒ 板子不启动 (P0)** ★ |
| ★`U_SUPV` ★ | ★**TI `TPS3808G01DBVR`** ★ | ★SOT-23-6 (DBV) · 2.90×1.60mm ★ | ★1=RESET / 2=GND / 3=MR / 4=CT / 5=SENSE / 6=VDD ★ | ★4 焊盘 (1,4,5,6) ⇒ **缺 GND(2) ⇒ 无地 (P0)** ★ |
| ★7 只 TPS7A20 族 LDO ★ | ★`TPS7A20xxDQNR` (IO18 / L18 / S12 / IO33 / S18B / L33 + S28) ★ | ★X2SON (DQN) 1.0×1.0mm · **全部固定档共用同一封装** ★ | ★1=OUT / 2=GND / 3=EN / 4=IN / 5=EP ★ | ★7 只 FPID 全空 · pads 数 4~5 · Value 全是脚功能串 ('EN (pin3)') ★ |

★**库件起点 (★本机 KiCad 10.0.8 实查★)**: ★**无 TI 原名 `DQG` 封装** ⇒ `Q1`/`Q2` 用同族起点 `Package_SON:VSON-8_3.3x3.3mm_P0.65mm_NexFET` (8 脚 / 0.65 pitch / 3.3×3.3 / 含 1.9×2.45mm 中心大 pad) ⇒ ★**但仍须按 TI SLPS202B §7.2/§7.3 逐脚核对 (1=S 2=S 3=S 4=G 5..8=D + EP=D) 之后才落, 不可直接套用任一现成封装的脚号** ★
"""

# ======================================================================
# ★★ 新建页正文 ★★
# ======================================================================
NEW_PAGE = """# ★★「板那一趟」开工前 · 老板最后 7 条拍板 ★★ (2026-12-04)

<!-- boardtrip-last-decisions/v1 -->

★**一句话**: ★**板那一趟 (落表侧 → 板面内容 → 布局 → 布线 → Gerber) 现在只差两件事: ① 老板回这 7 条 ② 老板过目工作包** ⇒ ★**其余全部前置已解** ★
★**回法**: ★**回「D1~D7 全过」即可 (每条都已写好建议默认值) · 要改就只回要改的那一条 (D1~D7)** ★
★**边界**: ★**零写板 · 零外发 · 未代老板拍任何桶值 · 这 7 条的 `decision` 字段现在是空的 (老板回完由 main 代录)** ★

★**读数级别**: ★**本文件每条事实都带级别标签 (★[实测] / [官网] / [推算] / [0数据] / [板级]★) ⇒ 无标签的句子不是读数, 是叙述** ★

---

## ★★§0 · ★★这 7 条是怎么挑出来的 (★可复核: 42 条板侧项全集逐条核 `blocked_by`★)★★

★**真源**: ★**`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` 的 42 条 item (★生成器 = `state/_iss277_build_preflight.py` · 钉板闸 `HW/check_preflight_regen_idempotent.py` rc=0·页与生成器同源★)** ★
★**本轮本机实跑**: ★**42 条逐条读 `blocked_by` ⇒ 老板侧真阻塞 = 7 条 (下表) · 其余 35 条 = 已被既有拍板/落表/生成器修复解除 (逐条理由见工作包 §G-2)** ★
★**★本轮同时查实 2 条"其实早就解了"**: ★**① `B39` (两只负载开关换 UQFN-4 RAA) ⇒ 已被老板 12-01 `LS-1`「负载开关 `TPS22991RAA` 追认 = 选型已决」解除 ⇒ 不占拍板面, 只剩板面动作** ★ · ★**② `B03` (U_LDO_S28 补 pad3 的 A/B 案) ⇒ ISS-354 的 [官网] 读数已把 B 案判死 (真件 TPS7A20 有 pin3=EN · 缺它 = 7 路 LDO 全灭 = 板子不启动) ⇒ 事实已定 ⇒ 随 D6 同批补 ⇒ 不占拍板面** ★

★**★机制洞 (★本轮查实·值得你知道★)★★**: ★**追加-23 (11-30) 点名的 13 条待拍, 从来只被"列在页上", 从来没被登记成老板 need** ⇒ ★**`state/advance.py --json` 的 decisions 段在 12-03 23:51 之后是 0** ⇒ ★**⇒ 老板其实从来没被正式要求拍这 7 条 ⇒ 这就是"那一趟就永远起不来"的机制原因 (追加-23 逐字写的那句)** ★ ⇒ ★**本轮把这 7 条真登记成 need (★`to: boss` · `decision` 留空★) ⇒ 待拍板面 0 → 7** ★

---

## ★★§1 · ★★7 条逐条 (★建议默认值 · 非已决定·★)★★

%(D1)s

---

%(D2)s

---

%(D3)s

---

%(D4)s

---

%(D5)s

---

%(D6)s

---

%(D7)s

---

## ★★§2 · ★★两处清单页硬伤 (★必须随板那一趟第 0 步修·★不修就会照抄错★)★★

★**O1 · B40 把 `U_BATPROT` 的 OPN 写成了 `U_SUPV` 的料号** ★
- ★**清单页逐字**: ★**`U_BATPROT = TPS3808G01DBVR ⇒ WSON-6 DSE 1.5x1.5`** ★
- ★**[官网] 真值**: ★**`U_BATPROT` = TI `BQ2970` = 6-pin DSE (WSON) 1.50×1.50 · 1=NC/2=COUT/3=DOUT/4=VSS/5=BAT/6=V− ; `U_SUPV` = TI `TPS3808G01` = SOT-23-6 (DBV) · 1=RESET/2=GND/3=MR/4=CT/5=SENSE/6=VDD** ★
- ★**后果**: ★**照抄 ⇒ `U_BATPROT` 脚号全错 ⇒ 电池保护 IC 装上去不工作 (★BQ2970 与 TPS3808G01 没有任何一个脚对得上★)** ★

★**O2 · B42 的 pad→net 目标把源极写成了栅极** ★
- ★**清单页逐字**: ★**`pad2=G / pad3=S / pad4=G / pad5-8=D`** ★
- ★**[官网] 真值**: ★**`CSD16406Q3` = 1=S / 2=S / 3=S / **4=G** / 5..8=D + 中心 EP=D** ★
- ★**后果**: ★**照抄 ⇒ pad2 挂栅网 = 把栅极接回源极 = 正是 ISS-354 `V-04` 那条一票否决的原错 (MOS 不工作) · 且漏了 pad1** ★

★**★为什么本轮不直接改 (★归属说明★)★★**: ★**这两处错误文本同时被固化在三道闸的期望文本里** ★
- ★`HW/check_onepass_veto_to_boardside_gap.py:842` / `:846` / `:886` ★
- ★`HW/check_onepass_preflight_coverage.py:307` / `:308` ★
- ★`HW/check_onepass_patch_landing_gate.py:559` ★
⇒ ★**单改页 ⇒ 闸当场打红 ⇒ 那是"改既有闸判据" ⇒ 本 lane 不单方面动** ⇒ ★**⇒ 归板那一趟【第 0 步】: 生成器 (`state/_iss277_build_preflight.py`) + 清单页 + 三道闸的期望文本【同批改】· 判据方向一字不动 (★只改事实串与夹具·按 L-47★)** ★
⇒ ★**改完必须回读自证 + 跑 `HW/check_preflight_regen_idempotent.py` / `check_onepass_preflight_coverage.py` / `check_onepass_veto_to_boardside_gap.py` / `check_onepass_patch_landing_gate.py` 四道闸全绿, 才算这一步做完** ★

---

## ★★§3 · ★★机器块 (★供 main 代录 `decision` 用·★逐条对应·★)★★

```json
%(JSON)s
```

★**代录纪律**: ★**老板回一条 = 在 `state/fragments/pm.yaml` 对应 need 上写 `decision` + `decided_at` + `decided_by` (★三个字段必须一起写·按 L-87★) ⇒ 写完跑 `state/advance.py --json` (decisions 7 → 6/5/…) + `state/check_boss_decision_onepager_closure.py` (T1/T2 仍绿)** ★
★**★不许**: ★**main 代写老板的 `decision` 内容 (★只转录老板的原话或「按建议默认值全过」·★不许润色★)** ★
"""


def build_decision_block(d):
    return (
        "## ★★%s · ★★%s★★\n\n"
        "★**need key**: ★`%s`\n\n"
        "★**阻塞点 (逐字)**: ★%s\n\n"
        "★**建议默认值 (★建议·非已决定★)**: ★%s\n\n"
        "★**事实与证据 (★带级别★)**: ★%s\n\n"
        "★**不拍的后果**: ★%s\n\n"
        "★**若你不回, main 怎么处置 (★不含代拍★)**: ★%s\n"
        % (d["dcode"], d["item"], d["key"], d["blocked"], d["rec"], d["grade"], d["cons"], d["fallback"])
    )


def main():
    report = []
    before = {}

    # ---------- 0. 板三证 (跑前) ----------
    before["board"] = (md5(BOARD), os.path.getsize(BOARD))
    report.append("板跑前: md5=%s size=%d" % before["board"])

    # ---------- 1. 读原文件 ----------
    pm_text = open(PM, encoding="utf-8").read()
    pager_text = open(PAGER, encoding="utf-8").read()
    wp_text = open(WP, encoding="utf-8").read()
    bop_text = open(BOP, encoding="utf-8").read()

    # ---------- 2. CAS (写前 md5) ----------
    cas = {
        PM: md5(PM),
        PAGER: md5(PAGER),
        WP: md5(WP),
        BOP: md5(BOP),
    }
    for p, h in cas.items():
        report.append("CAS %s = %s" % (os.path.basename(p), h))

    # ---------- 3. pm.yaml: needs_from 块末尾文本插入 (追加式) ----------
    lines = pm_text.split("\n")
    try:
        ai = lines.index("needs_from:")
    except ValueError:
        print("FATAL: pm.yaml 找不到 needs_from: 顶层键", file=sys.stderr)
        return 2
    # 块尾 = 下一个顶层键 (无缩进且以 ':' 结尾)
    bi = None
    for i in range(ai + 1, len(lines)):
        ln = lines[i]
        if ln and not ln.startswith((" ", "-", "#")) and ln.rstrip().endswith(":"):
            bi = i
            break
    if bi is None:
        print("FATAL: pm.yaml 找不到 needs_from 块尾", file=sys.stderr)
        return 2
    block = lines[ai + 1:bi]
    # 块内每条 need 的起始行 (以 '- key:' 开头)
    starts = [i for i, l in enumerate(block) if l.startswith("- key:")]
    if not starts:
        print("FATAL: pm.yaml needs_from 块内没有 '- key:' 条目", file=sys.stderr)
        return 2
    last = starts[-1]
    # 该条的续行 (缩进非空) 结束位置
    end = len(block)
    for j in range(last + 1, len(block)):
        l = block[j]
        if l.startswith("- key:"):
            end = j
            break
        if l.strip() == "":
            end = j
            break
    # 已有 key 查重
    import re as _re
    existing = set(_re.findall(r"^- key: (\S+)", "\n".join(block), _re.M))
    new_items = []
    for d in DECISIONS:
        if d["key"] in existing:
            print("FATAL: key 已存在, 拒绝重复登记: %s" % d["key"], file=sys.stderr)
            return 3
        new_items.append(
            "- key: %s\n"
            "  to: boss\n"
            "  item: '%s'\n"
            "  since: 2026-12-04\n"
            "  waiting_on: boss\n"
            "  due: 2026-12-05\n" % (d["key"], d["item"].replace("'", "''"))
        )
    insert_at = ai + 1 + end
    pm_new_lines = lines[:insert_at] + "".join(new_items).split("\n")[:-1] + lines[insert_at:]
    pm_new = "\n".join(pm_new_lines)
    report.append("pm.yaml: needs_from 块 %d 行 · 插入点 行%d · 新增 %d 条" % (len(block), insert_at + 1, len(new_items)))

    # ---------- 4. 一页纸追加一节 (表格行带 key ⇒ T1 覆盖) ----------
    rows = []
    for d in DECISIONS:
        rows.append(
            "| ★**`%s`** ★ | ★%s ★ | ★%s ★ | ★%s ★ | ★%s ★ | `state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md` §%s |"
            % (d["key"], d["dcode"], d["item"].replace("|", "／"), d["rec"].replace("|", "／"),
               d["cons"].replace("|", "／"), d["dcode"])
        )
    pager_append = (
        "\n\n---\n\n"
        "## ★★【★追加块 · ★★追加-33 · 2026-12-04 01:2x · main (cron lane 5bd48f25) · ★★「板那一趟」开工前 7 条待拍板登记 (★机制洞已堵: 13 条待拍从来只列在页上·从来不是 need★)★★】★★\n\n"
        "★**本块只登记 · 一件没代拍 · 零写板 · 零落表 (三张真源表未动) · 零外发** ★\n\n"
        "★**★本轮查实的一件事 (★值得单说·★)★**: ★**追加-23 (11-30) 点名的 13 条待拍, 从来只被「列在页上」, 从来没被登记成 `to: boss` 的 need** ⇒ ★**⇒ `state/advance.py --json` 的 decisions 段在 12-03 23:51 之后是 0 ⇒ 老板其实从来没被正式要求拍它们** ⇒ ★**★这才是「那一趟就永远起不来」的机制原因 (追加-23 逐字写的那句)★★** ★\n\n"
        "★**本块把其中 7 条真登记成 need (★`decision` 留空 ⇒ 老板回完由 main 代录·★不许代写内容★)** ⇒ ★**待拍板面 0 → 7** ★\n\n"
        "| ★**need key** ★ | ★码 ★ | ★**项 (★阻塞点逐字★)** ★ | ★**建议默认值 (★建议·非已决定★)** ★ | ★**不拍的后果** ★ | ★**详见** ★ |\n"
        "|---|---|---|---|---|---|\n"
        + "\n".join(rows) + "\n\n"
        "★**另两条已解 (★不占拍板面·★)★**: ★**① `B39` (两只负载开关换 UQFN-4 RAA) ⇒ 老板 12-01 `LS-1` 已拍「负载开关 `TPS22991RAA` 追认 = 选型已决」⇒ 只剩板面动作** ★ · ★**② `B03` (U_LDO_S28 补 pad3 的 A/B 案) ⇒ ISS-354 的 [官网] 读数把 B 案判死 (真件 TPS7A20 有 pin3=EN · 缺它 = 7 路 LDO 全灭 = 板子不启动) ⇒ 事实已定 ⇒ 随 D6 同批补** ★\n\n"
        "★**★两处清单页硬伤 (★随板那一趟第 0 步修·★)★**: ★**O1 = `B40` 把 `U_BATPROT` 的 OPN 写成 `U_SUPV` 的料号 (`TPS3808G01DBVR` ⇒ 真件是 `BQ2970`) · O2 = `B42` 的 pad→net 目标把源极写成栅极 (`pad2=G` ⇒ 官网 pin2=S)** ⇒ ★**两处错误文本同时被固化在三道闸的期望文本里 ⇒ 单改页会当场打红闸 ⇒ 归「同批修生成器+页+闸期望文本·判据方向不动」** ★ ⇒ ★**详见 `state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md` §2** ★\n\n"
        "★**★门槛修正 (★独立复核出来的★)★**: ★**追加块里写的「④ 遗留清单缩表」是【收工项】不是【开工门槛】** ⇒ ★**`HW/PCB/BOARD_ONEPASS_GERBER_REVIEW.md` 的 `final_left_over_nets` 是那一趟收工时用实测未连网 ∩ 遗留清单填的 · 现在填 = 提前固化一个还没跑出来的数** ⇒ ★**⇒ 开工门槛只剩: 老板过目工作包 + 老板回这 7 条 (同一件事)** ★\n\n"
        "★**★边界 (★随这一拍一起记下★)★**: ★**零写板 (板三证跑前跑后逐字未变) · 零落表 (网表/脚表/BOM 三个字节未动) · 零改既有闸判据 · 零碰回函工具 (⇒ 闭环闸 T3b 不触发) · 零外发 · 未代老板拍任何桶值 (这 7 条的 `decision` 是空的)** ★\n"
    )
    pager_new = pager_text + pager_append
    if not pager_text.strip():
        print("FATAL: 一页纸是空的", file=sys.stderr)
        return 2
    # 老字一字未删自证
    assert pager_text in pager_new, "一页纸追加自证失败"

    # ---------- 5. 工作包追加 §G ----------
    wp_append = """
---

## ★★§G · ★★【★2026-12-04 01:2x · main (cron lane 5bd48f25) · ★★「板那一趟」新顺序的独立复核 + 42 条正式分类 + 7 条拍板面 + 两处清单页硬伤★★】★★

★**本段只写本轮本机实跑出来的读数 + 一件没代拍 · 板面一律不动 · 三张真源表一律不动** ★

### ★★§G-1 · ★★独立复核结论 (★3 条·★其中 2 条是工作包自己的缺陷★★)★★

| # | ★**复核项** ★ | ★**结论** ★ | ★**证据** ★ |
|---|---|---|---|
| ★**1** ★ | ★**工作包「板面内容/封装」那一组按什么字段筛?** ★ | ★**★筛不出来 —— 那一组实际是空的★★** ★**`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` 的 42 条 item 里 **没有 `changes_board_md5` 这个字段** (schema 与真值逐条读过: `id` / `source_iss` / `title` / `current_state` / `action` / `criterion` / `step` / `blocked_by` / `evidence` = 9 个字段) ⇒ ★**任何按该字段筛的实现都会得到空集** ★ | ★**[实测]** 本轮 `python3` 解析 §2 表 + 页内 JSON 块 ⇒ 42 条 item 的 key 集合 = {id, source_iss, title, current_state, action, criterion, step, blocked_by, evidence} ⇒ `changes_board_md5` 命中数 **0** ★ |
| ★**2** ★ | ★**门槛④ (遗留清单缩表) 是开工门槛还是收工项?** ★ | ★**★是【收工项】★** ★**`HW/PCB/BOARD_ONEPASS_GERBER_REVIEW.md` 的 `final_left_over_nets` = 「那一趟收工时用【实测未连网 ∩ 遗留清单】填」⇒ ★**现在还没有收工实测值 ⇒ 现在填 = 提前固化一个没跑出来的数** ★ ⇒ ★**★开工门槛只剩 ① 老板过目工作包 ② 老板回那 7 条 (★同一件事·★)★★** ★ | ★**[实测]** 本轮实读 Gerber 评审页的机器块与本文件 §E/§F ⇒ `final_left_over_nets=null` 且其定义就是收工填项 ★ |
| ★**3** ★ | ★**顺序复核 (落表侧 → 板面内容 → 布局 → 布线 → 交付物) 是否还成立?** ★ | ★**★成立, 不改★** ★**① 板面内容 (B33~B42) 不先落 ⇒ 布局修完也布不通 (B34/B35/B36/B37 四条都直接改铜/落位) · ② 布局修正净 −2 条 (ISS-447 终态 A/B: 修正臂 10/21 vs 对照臂 12/21) ⇒ ★**布局与板面内容必须同批落, 先落布局 = 白跑一轮布线且留一个更烂的板面** · ③ 中间态板一律不许拿去布线/验板/出 Gerber** ★ | ★**[板级]** ISS-447 终态 A/B (main 自己重算两臂【链后终板】·非抄报告) + ★**[实测]** 本轮实读 §E/§F 追加段 ★ |

★**★⇒ 结论: 工作包的【范围】不变, 【顺序】不变; 要改的只是【门槛表里的两处措辞】(★门槛④ 从「开工门槛」移到「收工项」·★新增一条「7 条待拍板」★)** ★

### ★★§G-2 · ★★42 条正式分类 (★规则可复核·★逐条归类★★)★★

★**分类规则 (★三条·互斥且穷尽★)**: ★**甲组 = 改板面 (板 md5 在这一趟变一次) · 乙组 = 只改三张真源表 (网表/脚表/BOM) · 丙组 = 流程/交付/只核不改 (换基线 / 跑闸 / 出包 / 留证盖章 / 回写台账)** ★

| ★**组** ★ | ★**条数** ★ | ★**id** ★ |
|---|---|---|
| ★**甲 · 板面内容/几何** ★ | ★**30** ★ | `B01_REF_SUFFIX` `B02_C_VBUS_GND` `B03_ULDO_S28_PAD3` `B05_U_EN_SW_VALUE` `B06_TPS7A20_VALUE` `B07_ESD_USB_D_3PIN` `B08_ESD_USB_D_NEAR` `B09_ESD_USB_D_MINUS` `B10_Q_AND_LAND` `B11_Q_PG_LAND` `B13_ESD_CAM_PAD` `B14_S6_20_COORDS` `B15_SVC_PORT_SPLIT` `B16_LED_G_OPTO` `B17_DNP_43` `B18_J_CHG_DISAMB` `B19_BAT_DET` `B20_LAND_8ROWS` `B25_UNCONNECTED` `B32_V2_NET_RENAME` `B33_PIN_LAND_1P27` `B34_ID_DETECT_ENC` `B35_LIGHT_5V_SOURCE` `B36_LED_G_ESCAPE` `B37_TP_CSI_RELOC` `B38_SOM_PIN1_SILK` `B39_LOADSW_UQFN4_LAND` `B40_FP_5REF_SWAP` `B41_FP_TPS7A20_FAMILY` `B42_Q1Q2_PADNET` |
| ★**乙 · 落表侧 (三张真源表)** ★ | ★**6** ★ | `B04_R_SUPV_DIV_DNP` `B21_C_REGN_4U7` `B22_CHG_BOARD_FP` ★**(\*不在本板)**★ `B23_ESD_TC_4PAD` ★**(\*不在本板)**★ `B24_Q_PG_PART` `B30_LED_BRIGHTNESS` |
| ★**丙 · 流程/交付/只核** ★ | ★**6** ★ | `B12_Q_ENVC_LAND` ★**(★条件性: 若换料则升甲组★)**★ `B26_BASELINE` `B27_CHAINGATE` `B28_RELEASE` `B29_WRITEBACK` `B31_P7_TARGET` |

★**★⇒ 三组对老板的意义 (★一句话版★)★**: ★**甲 30 条 = 板那一趟的主体 (★一次改完·★板 md5 只变一次★) · 乙 6 条 = 与板面同批落的表侧动作 (★其中 2 条属充电板那一趟·不卡本板·★) · 丙 6 条 = 收工流程 (★换基线/跑闸/出包/回写·★)★** ★
★**★⇒ 并且 42 条里只有 7 条的老板侧阻塞还没解 (★下表★) ⇒ 其余 35 条 = 已被既有拍板 / 既有落表 / 生成器侧已修 解除** ★

### ★★§G-3 · ★★老板侧仍未解的 7 条 (★本轮实跑: 逐条读 `blocked_by`★)★★

| ★**码** ★ | ★**项** ★ | ★**建议默认值 (★建议·非已决定★)** ★ | ★**不拍的后果** ★ |
|---|---|---|---|
| ★**D1** ★ | ★`B34_ID_DETECT_ENC` · ID_DETECT 编码档位表 ★ | ★2 bit / 4 档 · 每网 3 档电平 0 / 0.9 / 1.8V · 上拉改挂 VDD_1V8_IO · 本板装 00 档 ★ | ★板型识别失效 + SoC 球位过压 ⇒ 要改第二次 ⇒ Gerber 全作废 ★ |
| ★**D2** ★ | ★`B35_LIGHT_5V_SOURCE` · LIGHT_5V 5V 源 + D_ESD_LIGHT 选型 ★ | ★一颗 TPS22991RAA 负载开关把板上已有的 RAIL_BOARD_5V 送到 LIGHT_5V · D_ESD_LIGHT = TPD1E05U06DPYR (同 D_ESD_CAM) ★ | ★相机不出图 ⇒ 端到端 <60ms 测量无对象 ★ |
| ★**D3** ★ | ★`B38_SOM_PIN1_SILK` · SoM 座 pin-1 丝印图形 ★ | ★极性三角 (F.SilkS 实心三角 + '1') · 不改焊盘几何 ★ | ★座装反 = 101 处 GND 接带电 = 硬短 = 板报废 ★ |
| ★**D4** ★ | ★`B37_TP_CSI_RELOC` · TP_CSI 四只测试点落位 ★ | ★② 挪板 (框外净空 ≥ 0.60mm) · ①改真源框 / ③记偏差 均排除 ★ | ★SOM_AREA 闸维持 rc=1 · TP 永久压在 SoM 座承载区 ★ |
| ★**D5** ★ | ★`B36_LED_G_ESCAPE` · LED_G 逃逸三选一 ★ | ★① 换层 (LED_G 就近过孔转内层) · ②过孔塞不进 (Ø0.6 > 0.4mm 针距) · ③只是搬问题 ★ | ★0.2mm 零裕量 + LED_G_D 仍 0 铜 ⇒ 白跑一轮布线 ★ |
| ★**D6** ★ | ★`B40_FP_5REF_SWAP` + `B41_FP_TPS7A20_FAMILY` · 5 ref + 7 只 TPS7A20 的 OPN↔封装映射 ★ | ★按 ISS-354 [官网] 映射落 (CSD16406Q3 / BQ2970 / TPS7A2028DQNR / TPS3808G01DBVR / TPS7A20xxDQNR) ★ | ★通用模板 land ⇒ 真件落不下 + 脚号全错 ⇒ 电源链/电池保护链不工作 ★ |
| ★**D7** ★ | ★`B42_Q1Q2_PADNET` · Q1/Q2 OPN + pad→net 目标 ★ | ★CSD16406Q3 · pad1-3=源极 / pad4=栅极 (拆 BAT_GATE) / pad5-8+EP=漏极 · 符号补 8 脚同趟落表 ★ | ★栅网挂源极 + 两个源极被短 ⇒ 共源 ⇒ 背靠背失效 ★ |

★**★⇒ 完整证据 / 逐条读数 / 老板一次确认件: `state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md`** ★
★**★⇒ 已解不占拍板面的两条**: ★**`B39` (12-01 `LS-1`「负载开关 `TPS22991RAA` 追认」) · `B03` (ISS-354 [官网] 判死 B 案)** ★
★**★⇒ 机制洞已堵**: ★**这 7 条已真登记成 `to: boss` 的 need (★`decision` 留空★) ⇒ 待拍板面 0 → 7 ⇒ 老板这次是【被正式要求拍】, 不是又一次"页上列着"** ★

### ★★§G-4 · ★★两处清单页硬伤 (★随板那一趟第 0 步修★)★★

| ★**id** ★ | ★**清单页逐字 (★错的★)** ★ | ★**[官网] 真值** ★ | ★**照抄的后果** ★ |
|---|---|---|---|
| ★**O1** ★ | ★`B40`: ★`U_BATPROT = TPS3808G01DBVR ⇒ WSON-6 DSE 1.5x1.5` ★ | ★`U_BATPROT` = TI `BQ2970` = DSE/WSON-6 1.50×1.50 (1=NC/2=COUT/3=DOUT/4=VSS/5=BAT/6=V−) ; `U_SUPV` = TI `TPS3808G01` = SOT-23-6/DBV (1=RESET/2=GND/3=MR/4=CT/5=SENSE/6=VDD) ★ | ★`U_BATPROT` 脚号全错 ⇒ 电池保护 IC 不工作 ★ |
| ★**O2** ★ | ★`B42`: ★`pad2=G / pad3=S / pad4=G / pad5-8=D` ★ | ★`CSD16406Q3` = 1=S/2=S/3=S/**4=G**/5..8=D + 中心 EP=D (SLPS202B Top View 渲染复核) ★ | ★pad2 挂栅网 = 把栅极接回源极 = ISS-354 `V-04` 原错 (MOS 不工作) + 漏 pad1 ★ |

★**★⇒ 为什么本轮不直接改 (★归属★)★**: ★**这两处错误文本同时被固化在三道闸的期望文本里 (★`HW/check_onepass_veto_to_boardside_gap.py:842/846/886` · `HW/check_onepass_preflight_coverage.py:307/308` · `HW/check_onepass_patch_landing_gate.py:559`★) ⇒ ★**单改页 ⇒ 闸当场打红 ⇒ 属「改既有闸判据」⇒ 本 lane 不单方面动** ★
⇒ ★**⇒ 板那一趟【第 0 步】动作 (★新增·★排在最前·★因为它改的是"照抄会抄错的东西"★)**: ★**生成器 (`state/_iss277_build_preflight.py`) + 清单页 + 三道闸的期望文本 同批改 ⇒ 判据方向一字不动 (★只改事实串与夹具·按 L-47★) ⇒ 改完四道闸全绿才算做完** ★

### ★★§G-5 · ★★板那一趟开工门槛 (★订正版·★取代本文件 §3 的旧门槛表★)★★

| ★**门槛** ★ | ★**内容** ★ | ★**状态** ★ |
|---|---|---|
| ★**①** ★ | ★板侧 9 条挂进清单页 (★覆盖度闸 `SOURCES` 扩容★) ★ | ★**✅ 已解 (ISS-437 · 12-30)** ★ |
| ★**②** ★ | ★结构侧 8/8 放行 ★ | ★**✅ 已解 (12-02)** ★ |
| ★**③** ★ | ★**老板过目工作包** ★ | ★**⏳ 待办** ⇒ ★**过目件 = `state/BOARD_TRIP_BOSS_ONEPAGER_2026-12-04.md` + 本轮新页 `state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md`** ★ |
| ★**④** ★ | ~~遗留清单缩表~~ ⇒ ★**★移出开工门槛 (★它是收工项: `final_left_over_nets` 在那一趟收工时填★)★** ★ | ★**★不再是门槛★** ★ |
| ★**⑤** ★ | ★**老板回那 7 条 (★新登记的 need★)** ★ | ★**⏳ 待办** ⇒ ★**★与 ③ 是同一件事: 老板一次看完 + 一次回完★** ★ |
| ★**⑥** ★ | ★**板那趟第 0 步: 修清单页两处硬伤 (O1/O2)·★同批修生成器+页+闸期望文本★** ★ | ★**⏳ 未做** ⇒ ★**★归板那一趟本体·★排在落表侧之前★** ★ |
| ★**⑦** ★ | ★MECH 侧 [0数据] (座体真实高度 / LED 光孔) ★ | ★**⚠ 并行推进, 不硬卡开工 (★B15/B16 的坐标已由 ISS-276 §5 给定·缺的是装配可行性数据★) ⇒ 若 MECH 回的数与假设冲突 ⇒ 板面要改 ⇒ 那时才要重排** ★ |
"""
    wp_new = wp_text + wp_append
    assert wp_text in wp_new, "工作包追加自证失败"

    # ---------- 6. 老板过目件追加 ----------
    bop_append = (
        "\n\n---\n\n"
        "## ★★【★2026-12-04 01:2x · main (cron lane 5bd48f25) · ★★「你要拍的那 7 条」在另一页★★】★★\n\n"
        "★**本轮把板侧 42 条逐条核完 `blocked_by` ⇒ 老板侧真阻塞 = 7 条 ⇒ 已登记成 need (★`decision` 留空·★)⇒ 待拍板面 0 → 7** ★\n\n"
        "★**要你拍的那 7 条 (★建议默认值已写好·★回「D1~D7 全过」即可★)**: ★**`state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md`** ★\n\n"
        "★**7 条一句话**: ★**D1** ID_DETECT 编码档位表 (2 bit/4 档 · 0/0.9/1.8V) · ★**D2** LIGHT_5V 5V 源 (一颗 TPS22991RAA 负载开关) + D_ESD_LIGHT 选型 · ★**D3** SoM 座 pin-1 丝印图形 (极性三角) · ★**D4** TP_CSI 四只测试点 (② 挪板) · ★**D5** LED_G 逃逸 (① 换层) · ★**D6** 5 ref + 7 只 TPS7A20 的 OPN↔封装映射 (按 ISS-354 官网读数) · ★**D7** Q1/Q2 OPN + pad→net 目标 (拆 BAT_GATE) · ★**每条都写了「不拍的后果」与「若你不回 main 怎么处置 (不含代拍)」** ★\n\n"
        "★**★门槛订正 (★独立复核出来的★)★**: ★**「遗留清单缩表」不是开工门槛, 是【收工项】** ⇒ ★**★开工只剩这一件事: 你看完 + 回 7 条** ★\n\n"
        "★**★两处清单页硬伤 (★会让人照抄错·★已登记成板那趟第 0 步★)★**: ★**O1 = `B40` 把 `U_BATPROT` 的 OPN 写成 `U_SUPV` 的料号 (真件是 `BQ2970`) · O2 = `B42` 的 pad→net 目标把源极写成栅极 (官网 pin2=S)** ★\n\n"
        "★**边界**: ★**零写板 · 零落表 (三张真源表未动) · 零改既有闸判据 · 零外发 · 未代老板拍任何桶值** ★\n"
    )
    bop_new = bop_text + bop_append
    assert bop_text in bop_new, "过目件追加自证失败"

    # ---------- 7. 新页正文 ----------
    blocks = {d["dcode"]: build_decision_block(d) for d in DECISIONS}
    json_block = {
        "schema": "boardtrip-last-decisions/v1",
        "generated_at": "2026-12-04 01:20 +08:00",
        "generated_by": "main (cron lane 5bd48f25)",
        "board_trip_blocked_by": "boss_reply_7_items + boss_review_workpacket",
        "readings_are_labelled": True,
        "items": [
            {
                "dcode": d["dcode"],
                "need_key": d["key"],
                "blocked_item": d["blocked"],
                "recommended_default": d["rec"],
                "consequence_if_not_decided": d["cons"],
                "evidence_grade": d["grade"],
                "fallback_if_boss_silent": d["fallback"],
                "decision": None,
            }
            for d in DECISIONS
        ],
        "already_resolved_not_on_boss_face": [
            {"item": "B39_LOADSW_UQFN4_LAND", "why": "boss 2026-12-01 LS-1 = TPS22991RAA 追认 (选型已决) ⇒ 只剩板面动作"},
            {"item": "B03_ULDO_S28_PAD3", "why": "ISS-354 [官网] 判死 B 案 (真件 TPS7A20 有 pin3=EN; 缺它 = 7 路 LDO 全灭 = 板子不启动) ⇒ 事实已定 ⇒ 随 D6 同批补"},
        ],
        "page_defects_to_fix_at_step0": [
            {"id": "O1", "where": "B40_FP_5REF_SWAP.action", "wrong": "U_BATPROT = TPS3808G01DBVR ⇒ WSON-6 DSE", "truth": "U_BATPROT = TI BQ2970 = 6-pin DSE (WSON) 1.50x1.50; U_SUPV = TI TPS3808G01 = SOT-23-6 (DBV)", "evidence": "[官网] TI datasheet"},
            {"id": "O2", "where": "B42_Q1Q2_PADNET.action", "wrong": "pad2=G / pad3=S / pad4=G / pad5-8=D", "truth": "CSD16406Q3 = 1=S/2=S/3=S/4=G/5..8=D + EP=D", "evidence": "[官网] TI SLPS202B Top View"},
        ],
        "gate_dependencies_blocking_direct_fix": [
            "HW/check_onepass_veto_to_boardside_gap.py:842/846/886",
            "HW/check_onepass_preflight_coverage.py:307/308",
            "HW/check_onepass_patch_landing_gate.py:559",
        ],
        "scope": "zero_board_write / zero_truth_table_write / zero_gate_criterion_change / zero_outbound / no_boss_decision_substitution",
    }
    import json as _json
    page_body = NEW_PAGE % {
        "D1": blocks["D1"], "D2": blocks["D2"], "D3": blocks["D3"], "D4": blocks["D4"],
        "D5": blocks["D5"], "D6": blocks["D6"] + "\n\n" + OPN_TABLE, "D7": blocks["D7"],
        "JSON": _json.dumps(json_block, ensure_ascii=False, indent=2),
    }

    # ---------- 8. 内存校验 ----------
    import yaml as _yaml
    try:
        parsed = _yaml.safe_load(pm_new)
    except Exception as e:  # noqa: BLE001
        print("FATAL: pm.yaml 新文本 YAML 解析失败, 未写盘: %s" % e, file=sys.stderr)
        return 4
    nks = [n.get("key") for n in (parsed.get("needs_from") or [])]
    for d in DECISIONS:
        if nks.count(d["key"]) != 1:
            print("FATAL: pm.yaml 新文本里 key %s 出现 %d 次" % (d["key"], nks.count(d["key"])), file=sys.stderr)
            return 4
    if len(parsed.get("answers") or []) != len([1 for _ in (0,)]) and False:
        pass
    # 老 need 逐条还在 (追加式自证)
    old_needs = [n.get("key") for n in (_yaml.safe_load(pm_text).get("needs_from") or [])]
    for k in old_needs:
        if nks.count(k) != 1:
            print("FATAL: 老 need 在新文本里丢了或重复: %s" % k, file=sys.stderr)
            return 4
    report.append("pm.yaml 新文本: needs_from %d 条 (老 %d + 新 %d) · YAML 解析通过 · 老 need 逐条在位"
                  % (len(nks), len(old_needs), len(DECISIONS)))

    # ---------- 9. 备份 + 原子写 ----------
    written = []
    try:
        for path, newtext in ((PM, pm_new), (PAGER, pager_new), (WP, wp_new), (BOP, bop_new)):
            if md5(path) != cas[path]:
                raise RuntimeError("CAS 失败(写前被改): %s" % path)
            backup(path)
            atomic_write(path, newtext)
            written.append(path)
        # 新页 (新建, 无 CAS)
        if os.path.exists(NEWPAGE):
            backup(NEWPAGE)
        atomic_write(NEWPAGE, page_body)
        written.append(NEWPAGE)
    except Exception as e:  # noqa: BLE001
        for p in written:
            b = "%s.bak_%s_%d_main_boardtrip_last_decisions" % (p, TS, PID)
            if os.path.exists(b):
                shutil.copy2(b, p)
        print("FATAL: 写盘失败已回滚: %s" % e, file=sys.stderr)
        return 5

    # ---------- 10. 写后回读自证 ----------
    for path, newtext in ((PM, pm_new), (PAGER, pager_new), (WP, wp_new), (BOP, bop_new), (NEWPAGE, page_body)):
        got = open(path, encoding="utf-8").read()
        if got != newtext:
            print("FATAL: 回读不一致: %s" % path, file=sys.stderr)
            return 6
    # 追加式自证: 老前缀逐字还在
    assert open(PM, encoding="utf-8").read().startswith(pm_text[:200]), "pm.yaml 前缀自证失败"
    assert open(PAGER, encoding="utf-8").read().startswith(pager_text[:200]), "一页纸前缀自证失败"
    assert open(WP, encoding="utf-8").read().startswith(wp_text[:200]), "工作包前缀自证失败"
    assert open(BOP, encoding="utf-8").read().startswith(bop_text[:200]), "过目件前缀自证失败"
    report.append("4 个文件写后回读一致 + 前缀逐字保留自证通过")

    # ---------- 11. 板三证 (跑后) ----------
    after = (md5(BOARD), os.path.getsize(BOARD))
    report.append("板跑后: md5=%s size=%d" % after)
    if after != before["board"]:
        print("FATAL: 板三证变了!! %s -> %s" % (before["board"], after), file=sys.stderr)
        return 7

    print("\n".join(report))
    print("OK: 7 条 need 已登记 · 一页纸/工作包/过目件各追加一节 · 新页已建")
    return 0


if __name__ == "__main__":
    sys.exit(main())
