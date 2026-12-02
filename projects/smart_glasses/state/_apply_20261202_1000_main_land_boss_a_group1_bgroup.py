#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261202_1000_main_land_boss_a_group1_bgroup.py
=================================================================================================
干什么:
  老板 2026-12-02 09:4x 两条回函 ⇒ 【决策落地 · 台账层】
    ① 「A组1按甲方案走」  ⇒ 上位轴 = 甲 (demo 台架板 B160×100 / 8 层 / 1.60)
                            ⇒ 连带: U-1 随之落 + OI-3 (J_UART 落点) 由 main 裁决 (甲方几何已定 ⇒ 挂起条件解除)
    ② 「B组按建议默认值全过」 ⇒ B 组 7 件全部按建议默认值落

★★**只落【决策/台账层】· 零写板 · 零改闸判据 · 零外发 · 零 spawn★**

★**本脚本自己的边界 (逐条可核)**:
  ① 板三证跑前跑后逐字比对 (md5 / size / mtime_ns)
  ② 只改 4 个文件: `state/fragments/pm.yaml` (main 自己的分片) · `state/fragments/hw.yaml` (只加 decision/decided_at 两个字段)
     · `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json` (OI-3 的 selected) · `state/fragments/mech.yaml` (零改动)
  ③ 每处改动后立刻 `yaml.safe_load` 自证 ⇒ 只允许「指定 key 的指定 need 多 2 个字段」/「pm.yaml answers 多/改指定 key」
  ④ 零同 key 双答案 (断言)
  ⑤ 落完复跑: MECH 复算闸 (含 --selftest) · merge · advance · 拍板面闭环闸 · gate_check · 阶段门
  ⑥ fail-closed: 任一步不过 ⇒ 立刻中止 (不吞错)

★★**为什么 OI-3 落 `C3_rot90` (★不是代拍老板★)**:
  OI-3 这条 need 的 `to` = **main** (mech-lead 明写「OI-3 要 main 回答」) ⇒ ★**它是 main 地界的技术裁决, 不是老板拍板项★★
  权威建议源 = `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md` §A-1 (mtime 2026-11-30 12:24 · 比 mapper 新)
  ⇒ 建议默认值 = `C3_rot90` (置信度中: 三候选里清空区中心移量最小 `+0.0450` vs C1 `-0.9250` / C2 `+0.1450`
  ⇒ 结构件开模改动量最小)
  ⇒ 老板本轮拍「甲」只解除了它的【挂起条件】(main 2026-11-24 裁决: 落点裁决等板框第一问) ⇒ 条件解除后 main 按建议默认值落
  ★**C2 现在也可行** (OI-11=lock_4.0000 ⇒ 罩开口 Y 需求 5.8000 ⇒ C2 的 0.2000 死结同解) ⇒ 两个绿里取【建议默认值】那个
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.chdir(ROOT)

BOARD_REL = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")
DECISION_REL = os.path.join("MECH", "BOARD_ONEPASS_SEAT_CALIBER_DECISION.json")
PACKET_REL = "MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md"
GATE = "MECH/check_onepass_seat_caliber_decision.py"
PM_FRAG = os.path.join("state", "fragments", "pm.yaml")
HW_FRAG = os.path.join("state", "fragments", "hw.yaml")

TAG = "bak_20261202_1000_main_land_a_group1_bgroup"
BOSS_STAMP = "2026-12-02T09:47+08:00"
MAIN_STAMP = "2026-12-02T10:00+08:00"
BOSS_A1 = "老板 2026-12-02 09:47 原话「A组1按甲方案走」"
BOSS_B = "老板 2026-12-02 09:47 原话「B组按建议默认值全过」"

# ============================================================ 决策内容 (唯一真源 = 本表)
# ── A组① ────────────────────────────────────────────────────────────────────────
A1_DECISION = (
    "★**%s** ⇒ ★**上位轴 = 甲** ★ (★这一趟画的是【demo 台架板】 = `B160x100` / 8 层 / 板厚 `1.60` / "
    "RK3572-SOM 承载区 / 盘上唯一★) ⇒ ★**这一趟 = 改现役板一次** (★不是重画新板★) ⇒ ★**S1~S13 的 20 个 "
    "`PCB_PART_POS` 继续有效 · G1 的 unc 45→0 继续有效 · Gerber/投产包重出继续有效** ★ ⇒ "
    "★**乙档 (`F30A` 60×30 / `P60x15` 60×15) 整档作废** (★那两档 = 重画一块新板: 186 封装 + 45 条未连接 + "
    "S1~S13 全作废★) ⇒ ★**依据 = `MECH/BOARD_TRIP_FRAME_DECISION_MATRIX.md` (ISS-341 机器判决) + "
    "`state/board_decision_reply_mapper.py` 的「上位」项建议默认值 (甲·非已决定)★ ⇒ 项目总工代录 (★通道③: "
    "老板决策不走 agent 间配对★)"
    % BOSS_A1
)

U1_ANSWER = (
    "★★【main 2026-12-02 10:00 代录 · 依老板 %s ⇒ 上位轴落「甲」· ★**本条已从【建议】升级为【已决定】★★】★★\n"
    "★**U-1 板框口径 = ① `B160x100` (台架板 160×100 / 8 层 / 板厚 1.60)** ★ ⇒ ★**沿用现役 20 个 "
    "`PCB_PART_POS` 与现役孔位** ★ ⇒ ★**结构外形判据 [腔体/开口/板重] 对台架板本趟不适用** ★ ⇒ "
    "★**条件式已解除**: 本条原本是「只有第一问答『乙』时才需要答」⇒ 现在第一问答「甲」⇒ 本条随动落 ① ★\n"
    "★★**旧值留痕 (★本条 2026-12-01 05:3x 的内容逐字保留在上, 一字未删★)★★: ★**main 2026-11-23 05:3x "
    "本机独立复核 · 依 ISS-341 机器判决把本条【分层化】·★建议·不是已决定★**★★\n"
    "★**后果 (★机器读数★)**: ① `MECH/BOARD_FRAME_FEASIBILITY` 的 36 档里 【台架板 36 档全红】 那组数判的是"
    "【结构外形: 台架板装不装得进眼镜】⇒ ★**对「这一趟画哪块板」不适用** (★一页 §⑥ 逐字★) ⇒ ★**不构成阻塞** ★\n"
    "★**② 两套坐标口径并存 (①台架板 / ②产品板) 现在可以合并到 ①** ⇒ ★**「两套坐标不合并」的挂起条件解除** "
    "(★main 2026-11-18 10:1x 裁: 哪一套作废取决于板框拍板结果★) ⇒ ★**MECH 两页的合并/重锚指令可在「板那一趟」"
    "前置里下达 (★那两页是 mech-lead 地界, main 不代写★) ★"
    % BOSS_A1
)

OI3_ANSWER = (
    "★★【main 2026-12-02 10:00 裁决 · ★**本条 `to`=main ⇒ 是 main 地界的技术裁决, 不是老板拍板项**★★】★★\n"
    "★**OI-3 `J_UART` 落点 = `C3_rot90`** ★ ⇒ ★**依据 = `%s` §A-1 建议默认值 (★权威建议源 · mtime 2026-11-30 12:24★)** ★\n"
    "★**① 挂起条件已解除**: main 2026-11-24 09:3x 的裁决 (need `iss386_oi3_juart_landing_dependency`) 逐字写"
    "「★**落点裁决【先于】结构件出件, 但落点本身仍挂起 (等老板的甲/乙板框第一问)★**」⇒ ★**老板本轮拍「甲」"
    "⇒ 三个候选坐标全部有效 (挂在帧 `B160x100` 上) ⇒ 条件解除 ⇒ main 现在裁决** ★\n"
    "★**② 为什么取 `C3_rot90`**: 三候选 X 向全可行; ★**清空区中心移量** `C3` = `+0.0450` (最小) vs `C2` = `+0.1450` "
    "vs `C1` = `-0.9250` ⇒ ★**结构件开模改动量最小** (★PACKET §A-1 建议默认值 + 置信度「中」★)\n"
    "★**③ `C2_rot90` 现在【也可行】(★但不是本轮取值★)**: `C2` 铜箔 Y bbox `67.9000..68.9000` ⇒ 相对罩开口 Y 每边内缩 "
    "`1.6000` ⇒ 偏心 `-0.2000` ⇒ ★**路A 判据下红** ⇒ ★**必须配 OI-13 放大开口 Y 或 OI-11 定 `4.0000`** ⇒ ★**这两条 "
    "2026-12-01 已分别落成 `path_B_widen_5.8000` / `lock_4.0000` ⇒ `C2` 的死结已同解** ⇒ ★**两个值都绿 ⇒ 本轮取"
    "【建议默认值】那个 (`C3_rot90`)· 零代价 (板面未动) ★\n"
    "★**④ 板面影响 (★本条是板侧项, 落表不等于改板★)**: `J_UART` 换官方 P1.27 THT land 的落点 = 「板那一趟」的板面动作 "
    "(★`HW/PCB/BOARD_ONEPASS_JUART_LAND_FIT.md` §2.3 · ISS-379 已签收★) ⇒ ★**本轮只落裁决, 板一个字节没动** ★\n"
    "★**⑤ 罩住侧三候选【全部红】(与落点无关)**: 官方 1×2 THT 铜箔 X 宽 `2.2700` ⇒ 清空区 X 宽需求 = "
    "`2.2700 + 2 × 0.9000 = 4.0700` ⇒ ★**OI-1 已落 `4.0700` ⇒ 这条已解** ★\n"
    "★**⑥ 落盘位置**: `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json` 的 OI-3 `selected` = `C3_rot90` ★"
    % PACKET_REL
)

# ── B组 (7 件) ──────────────────────────────────────────────────────────────────
B_DECISIONS = {
    # (need key, 落表分片, decision 文本)
    "q3_storage_and_audio": (
        "hw.yaml",
        "★**%s** ⇒ ★**Q3 存储 = 按分档落 (★两档都不卡板那一趟★)** ★ ⇒ ★**默认档 ① 只 ADB push** (★demo 台架板档 = "
        "板侧零动作·不改板宽·不重出板★) ⇒ ★**同批开放 ② 外挂 SPI-NOR ≥128 MiB (1 Gbit) 起** (★J_BOOT1 焊盘位"
        "已在板 (6 pad @126.3,58) + 4 条 0Ω 串阻位必装 ⇒ ★**PCB 层零动作**★ ⇒ 不锁死, 后续要换档不用改板) ⇒ "
        "★**音频 = 先不做** (★麦不进 BOM/网表·只保留「磁铁-麦互不影响」结论 + 选型硬判据 M-1~M-5 + 台架复测 4 步★) ⇒ "
        "★**依据 = `state/board_decision_reply_mapper.py` 的 Q3 项建议默认值 (分档·两者都不卡) + "
        "`pm.yaml` answers `iss346_q3_storage_tier_verdict_20261123` (ISS-346 签收判决: 只 ADB push 档与 SPI-NOR 档 "
        "板侧零动作·零代价) ★** ⇒ 项目总工代录 (★通道③★)" % BOSS_B,
    ),
    "iss121_audio_scope": (
        "hw.yaml",
        "★**%s** ⇒ ★**音频 = 先不做** (★第一台样机不做音频·麦不进 BOM/网表★) ⇒ ★**保留**: 「磁铁-麦互不影响」结论 + "
        "选型硬判据 M-1~M-5 + 台架复测 4 步 ⇒ ★**若将来要做**: 麦的静态磁场耐受 `≥100µT` 一条要写进 RFQ (★拿不到书面"
        "声明就按 [0数据] 处理并加台架复测★) ⇒ ★**依据 = `state/board_decision_reply_mapper.py` 的 Q3 项建议默认值 "
        "(音频建议先不做) + `hw.yaml` 该 need 原文自带的假设 ★** ⇒ 项目总工代录" % BOSS_B,
    ),
    "fw_q3_scope": (
        "sw.yaml",
        "★**%s** ⇒ ★**Q3 = ① 只 ADB push 为默认档 (★本方案「只允许 ADB push」的假设成立·Type-C 已有·与锁死#11 不冲突★)** ★ ⇒ "
        "★**同批开放 ② 外挂 SPI-NOR ≥128 MiB (板侧零动作·不锁死) ★** ⇒ ★**⇒ 「无 OTA 前提」不失效 ⇒ L1 回滚策略"
        "（USB 侧代理 / 纯手工）按原方案继续·不需重做** ★ ⇒ ★**依据 = 同批 Q3 拍板 (存储分档) ★** ⇒ 项目总工代录" % BOSS_B,
    ),
    "iss427_key_cam_gate_removal_conditioned_on_product_decision": (
        "pm.yaml",
        "★**%s** ⇒ ★**CAM 键 = 做** ★ ⇒ ★**⇒ 条件【未触发】** ⇒ ★**sw-lead 那道闸 `SW/tools/check_debug_header_fw_impact.py:49` "
        "一行不动** (★`KEY_CAM` 仍在必检网表里·这是正确状态·不是漏项★) ⇒ ★**零改别人的闸·零摘必检项·零白改** ★ ⇒ "
        "★**依据 = `state/board_decision_reply_mapper.py` 的 CAM 键项建议默认值 (做·非已决定) + need 原文"
        "「③ 老板拍了『做』⇒ 一切不动」★** ⇒ 项目总工代录 (★通道③★)" % BOSS_B,
    ),
    "iss364_k3_button_3n_vs_1p5n": (
        "hw.yaml",
        "★**%s** ⇒ ★**两轴分开拍, 两轴都走 ①** ★ ⇒ ★**① 脚数 = 给这 5 只按键 (SW_BOOT / SW_KEY_PWR / SW_KEY_VM / "
        "SW_KEY_VP / SW_RST) 加 2 个具名脚** (★脚表 + 网表两处都动·板 4 land ⇒ C3 绿·功能不缺★) ⇒ ★**① 力度 = 维持 3N** "
        "(★不降误触风险★) ⇒ ★**不走 ② (改选 2 焊盘按键封装)**: ② 虽 C3 绿 0 件, 但按动力度 3N→1.5N 误触风险上升 ★ ⇒ "
        "★**落表分工 (★与「板只改一次」纪律一致★)**: 决策层本轮落 ⇒ ★**板 4 land 随「板那一趟」** ⇒ ★**网表/脚表补 2 个具名脚"
        "随「板那一趟 第 1 步」与 V-2 落表同批** (★网表写 4 脚而板仍 2 脚 = 中间态 ⇒ 不许先落★) ⇒ "
        "★**依据 = `state/board_decision_reply_mapper.py` 的建议默认值 (脚数走①·力度走①) + `hw.yaml` 该 need 原文的沙盒量化★** ⇒ "
        "项目总工代录 (★通道③★)" % BOSS_B,
    ),
    "iss364_c_vbus_gnd_keep_or_drop": (
        "hw.yaml",
        "★**%s** ⇒ ★**`C_VBUS_GND` = 下板** ★ (★这 2 个多余焊盘随「板那一趟」去掉·换 land 与具名脚都够不着它⇒ 只能靠本项拍板★) ⇒ "
        "★**代价已认**: 收工 185 件 (不是 186) ⇒ 失去一个 π 滤波电容的预留焊盘 (★demo 板 Type-C 供电·不装电池·"
        "充电板不在本板 ⇒ 这颗电容在 demo 上本来就没用★) ⇒ ★**依据 = `state/board_decision_reply_mapper.py` 的建议默认值 "
        "(下板·非已决定) + `pm.yaml` need `boss_c_vbus_gnd_reserve_pad_20261117` 同一事实★** ⇒ 项目总工代录 (★通道③★)" % BOSS_B,
    ),
    "boss_c_vbus_gnd_reserve_pad_20261117": (
        "pm.yaml",
        "★**%s** ⇒ ★**`C_VBUS_GND` 这个预留位 = 下板** ★ (★与同题的两个登记名 `iss364_c_vbus_gnd_keep_or_drop` (hw.yaml) + "
        "`iss340_c_bucket_boss_decisions` (hw.yaml) 是【同一件事·三个登记名】⇒ 同一决定·非新增拍板★) ⇒ ★**收工 185 件** ⇒ "
        "★**网表侧**: 该件 board 列已是 `CHG_BOARD` ⇒ 生成器按 `BOARD_FILTER=\"MAIN_PCB\"` 天然剔掉 ⇒ ★**网表零改动** ⇒ "
        "★**板侧**: 现役板上的实物封装 @ (107.70, 42.50) 随「板那一趟」去掉 ⇒ ★**板面零改动 (本轮)★** ⇒ "
        "★**依据 = `state/board_decision_reply_mapper.py` 的建议默认值 (下板·非已决定)★** ⇒ 项目总工代录 (★通道③★)" % BOSS_B,
    ),
    "iss340_c_bucket_boss_decisions": (
        "hw.yaml",
        "★**%s** ⇒ ★**C 桶 2 条 = ① `C_VBUS_GND` pad1/pad2 下板** (★= `C_VBUS_GND` 同一件事·同一决定★) ⇒ "
        "★**② `Q_PG` pad1/pad3 的 PWR_GOOD/PWR_ON 归属 = 写法 A** (★★老板 2026-11-17 09:49 已拍并已落表 (V-5) ⇒ "
        "★**本轮不重拍·只把口径对齐到已有决定**★) ⇒ ★**`D_ESD_USB_D` pad1 随 ESD 架构轴走 (★老板 2026-12-01 A组④ 已拍 "
        "= 3 脚双通道 ⇒ 见本轮 `iss260_boss_a3_arch_and_model` / `iss364_k2_d_esd_usb_d_2v3_pin` 两条回写★) ⇒ "
        "★**依据 = `state/board_decision_reply_mapper.py` 的建议默认值 ★** ⇒ 项目总工代录 (★通道③★)" % BOSS_B,
    ),
    "boss_decide_reboard_mtime_size_caliber": (
        "pm.yaml",
        "★**%s** ⇒ ★**`mtime` / `size` = 进 reboard 的四项原子** (★原子由 by/file/prev_md5/md5 四项扩为六项★) ⇒ "
        "★**理由**: 它本就是「这次改板换了什么」的完整描述·★**不涉及放宽任何净距/电气判据**★ ⇒ ★**一票解掉 F5 / A-5 / W7 "
        "三处红** (★闸 G `SW/tools/check_debug_header_fw_impact.py` 的 W7 判据同时比三项 ⇒ 本项一落, 板那一趟开工当天这三道"
        "不会再假红★) ⇒ ★**注意 (★不变的那一半★)**: md5 仍是判「内容变了」的真判据; `mtime` 单独看会骗人 "
        "(★实测 `MECH/hinge_power_calc.json` 的 mtime 被外部改过 3 次而内容逐字未变★) ⇒ ★**纯留痕·不参与判红** ★ ⇒ "
        "★**依据 = `state/board_decision_reply_mapper.py` 的建议默认值 (进·非已决定)★** ⇒ 项目总工代录 (★通道③★)" % BOSS_B,
    ),
    "boss_decide_second_reboard_stop_authority": (
        "pm.yaml",
        "★**%s** ⇒ ★**「板改第二次」当场判定并停手 = 老板本人** ★ ⇒ ★**理由**: 「板只改一次」是老板 2026-11-17 定的铁律 ⇒ "
        "★**执行权责归老板** ⇒ main 不代拍·闸红时现场由老板判定并停手 ★ ⇒ ★**判据本身不动** (★沙盒 T5 全红 = 「当场红」这件事"
        "本身可靠·纯 md5 硬保护支路没被放松★) ⇒ ★**依据 = `state/board_decision_reply_mapper.py` 的建议默认值 (老板本人·非已决定)★** ⇒ "
        "项目总工代录 (★通道③★)" % BOSS_B,
    ),
}

# ── 补回写: 老板 2026-12-01 A组④ 已拍, 但同题的另两个登记名还没闭合 (★回写既有决定·不是新增拍板★) ──
BACKFILL_DECISIONS = {
    "iss260_boss_a3_arch_and_model": (
        "hw.yaml",
        "★**老板 2026-12-01 09:19 原话「A组4按建议的默认值设置」** ⇒ ★**本条两轴已同时拍完 (★回写既有决定·不是新增拍板★)** ★ ⇒ "
        "★**架构轴 = ② 3 脚双通道** (★pin1=D+ / pin2=D− / pin3=GND·电气上唯一不新增位号就护住 D− 的路·代价 = 占位 2 焊盘落不下 ⇒ "
        "必须改 footprint + 布线重跑 ⇒ 投板风险最高★) ⇒ ★**型号轴 = C1 = `TPD2EUSB30DRTR`** (★★注意: 换架构必须同时换型号 ⇒ "
        "两轴一起拍·本轮一并落★★) ⇒ ★**板侧 B-3 (换封装) / B-4 (挪到 J_USB_C 旁 ≤3.0mm) / B-5 (D− 补 ESD) 仍在「板只改一次」"
        "那一趟 ⇒ 板一个字节都没碰** ⇒ ★**网表侧机械落表 (`state/land_v_values.py` V-2 路径) 排在「板那一趟 第 1 步」** "
        "(★命令已备好·随那一趟跑·不用重写★) ⇒ ★**★订正一条 (★自曝★)**: `state/board_decision_reply_mapper.py` 里本条的 sugg "
        "仍写「架构轴 = ①2脚单通道」⇒ ★**那是 11-30 02:44 的旧建议, 已被老板 12-01 的 A组④ 拍掉** ⇒ ★**本条按老板实拍落·不按旧 sugg 落** ★ ⇒ "
        "项目总工代录 (★通道③★)",
    ),
    "iss364_k2_d_esd_usb_d_2v3_pin": (
        "hw.yaml",
        "★**老板 2026-12-01 09:19 原话「A组4按建议的默认值设置」** ⇒ ★**`D_ESD_USB_D` = 3 脚档** (★`Package_TO_SOT_SMD:SOT-23-3` · "
        "md5 `2cbbd67323e26100c49cafb6a9a881db`·★与 W-2 (arch=2) / W-1c (C1 `TPD2EUSB30DRTR`) 同链·三处必须一致★) ⇒ "
        "★**代价已认**: 沙盒实测 3 脚档 C3 红「板 3 脚 / 网表 2 脚」⇒ ★**脚表 + 网表必须补第 3 脚** ⇒ ★**随「板那一趟 第 1 步」"
        "与 V-2 落表同批** ⇒ ★**本轮板面零改动** ⇒ ★**依据 = 老板 12-01 A组④ 的同一链决定 (非新增拍板)★** ⇒ 项目总工代录 (★通道③★)",
    ),
}

# ★★**这两条的 need.to = main ⇒ 闭合通道是【pm.yaml answers】, 不是 hw/sw.yaml 的 decision 字段★★
PM_ANSWER_ONLY = {"iss121_audio_scope", "fw_q3_scope"}

# ── pm.yaml answers (need.to == main ⇒ 由 main 回答) ───────────────────────────
PM_ANSWERS = [
    # (key, to, value, ref)
    ("iss310_main_board_frame_u1_decision", "mech-lead", U1_ANSWER,
     "DECISION_ONE_PAGER_2026-11-22.md §⑥/§⑦ (追加式) + MECH/BOARD_TRIP_FRAME_DECISION_MATRIX.md (ISS-341) · "
     "老板 2026-12-02 09:47 原话「A组1按甲方案走」"),
    ("iss389_oi3_juart_landing_window", "mech-lead", OI3_ANSWER,
     "%s §A-1 + %s (OI-3) · 复算闸 MECH/check_onepass_seat_caliber_decision.py" % (PACKET_REL, DECISION_REL)),
    ("iss121_audio_scope", "hw-lead",
     "★**%s** ⇒ ★**音频 = 先不做** (★第一台样机不做音频·麦不进 BOM/网表★) ⇒ ★**保留**: 「磁铁-麦互不影响」结论 + "
     "选型硬判据 M-1~M-5 + 台架复测 4 步 ⇒ ★**若将来要做**: 麦的静态磁场耐受 `≥100µT` 要写进 RFQ (★拿不到书面声明就按 "
     "[0数据] 处理并加台架复测★) ⇒ ★**本条是 main 地界的答复 (need.to=main)** ★" % BOSS_B,
     "老板 2026-12-02 09:47 原话「B组按建议默认值全过」 + state/board_decision_reply_mapper.py 的 Q3 项建议默认值"),
    ("fw_q3_scope", "sw-lead",
     "★**%s** ⇒ ★**Q3 = 只允许 ADB push 为默认档** ⇒ ★**⇒ 本方案「无 OTA 前提」成立·L1 回滚策略按原方案继续·不需重做** ★ ⇒ "
     "★**同批开放 ② 外挂 SPI-NOR ≥128 MiB (板侧零动作·不锁死)** ★ ⇒ ★**本条是 main 地界的答复 (need.to=main)** ★" % BOSS_B,
     "老板 2026-12-02 09:47 原话「B组按建议默认值全过」 + pm.yaml answers iss346_q3_storage_tier_verdict_20261123"),
]


# ============================================================ 工具
def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def board_fp():
    st = os.stat(BOARD_REL)
    return {"md5": md5(BOARD_REL), "size": st.st_size, "mtime_ns": st.st_mtime_ns}


def sh(cmd):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=ROOT)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def backup(path):
    dst = "%s.%s" % (path, TAG)
    shutil.copy2(path, dst)
    return dst


def insert_decision_field(text, key, decision, decided_at):
    """★**只在该 need 块内加 decision / decided_at 两个字段** ★ (★不加第三个字段·不改块内任何老字★)"""
    lines = text.splitlines(keepends=True)
    target = "- key: %s\n" % key
    idx = None
    for i, ln in enumerate(lines):
        if ln == target:
            idx = i
            break
    if idx is None:
        raise SystemExit("★分片里找不到 need `- key: %s` ⇒ 中止 (fail-closed)" % key)
    j = idx + 1
    while j < len(lines) and not lines[j].startswith("- key: "):
        j += 1
    if any(ln.startswith("  decision:") for ln in lines[idx:j]):
        raise SystemExit("★%s 已有 decision ⇒ 本轮不覆盖 ⇒ 中止 (fail-closed)" % key)
    ins = "  decision: %s\n  decided_at: %s\n" % (
        json.dumps(decision, ensure_ascii=False), json.dumps(decided_at, ensure_ascii=False))
    return "".join(lines[:j]) + ins + "".join(lines[j:])


def main():
    import yaml
    print("=" * 96)
    print("★ main 代录 · 老板 2026-12-02 09:47「A组1按甲方案走」+「B组按建议默认值全过」⇒ 决策层落表")
    print("=" * 96)

    fp_before = board_fp()
    print("[0] 板三证 (前) = md5 %s · size %d · mtime_ns %d" % (fp_before["md5"], fp_before["size"], fp_before["mtime_ns"]))

    # ---------- 预检: 待落的 key 在盘上确实存在且状态符合预期 ----------
    pm_before = yaml.safe_load(open(PM_FRAG, encoding="utf-8"))
    hw_before = yaml.safe_load(open(HW_FRAG, encoding="utf-8"))
    mech_before = yaml.safe_load(open(os.path.join("state", "fragments", "mech.yaml"), encoding="utf-8"))
    sw_before = yaml.safe_load(open(os.path.join("state", "fragments", "sw.yaml"), encoding="utf-8"))
    frags = {"pm": pm_before, "hw": hw_before, "mech": mech_before, "sw": sw_before}

    def find_need(key):
        for fname, fr in frags.items():
            for n in (fr.get("needs_from") or []):
                if isinstance(n, dict) and n.get("key") == key:
                    return fname, n
        return None, None

    plan = [
        ("boss_u1_upper_axis_board_trip_physical_product", "pm", A1_DECISION),
    ] + [(k, frag, txt) for k, (frag, txt) in list(B_DECISIONS.items()) + list(BACKFILL_DECISIONS.items())]

    FRAGNAME = {"pm.yaml": "pm", "hw.yaml": "hw", "sw.yaml": "sw", "mech.yaml": "mech"}
    for key, frag, _txt in plan:
        fname, n = find_need(key)
        if n is None:
            raise SystemExit("★盘上找不到 need `%s` ⇒ 中止 (fail-closed)" % key)
        if fname != FRAGNAME.get(frag, frag):
            raise SystemExit("★%s 在 %s.yaml 不在 %s.yaml ⇒ 中止" % (key, fname, frag))
        if n.get("decision"):
            raise SystemExit("★%s 已有 decision ⇒ 不覆盖 ⇒ 中止" % key)
        print("    · 预检通过: %-62s 落 %s.yaml (need.to=%s)" % (key, frag, n.get("to")))

    # OI-3 / U-1 / 音频 / Q3-SW 的 need.to 必须是 main (⇒ 由 main 回答)
    for key in ("iss389_oi3_juart_landing_window", "iss310_main_board_frame_u1_decision",
                "iss121_audio_scope", "fw_q3_scope"):
        _f, n = find_need(key)
        if n is None:
            raise SystemExit("★找不到 need %s ⇒ 中止" % key)
        if n.get("to") != "main":
            raise SystemExit("★%s 的 need.to=%r ≠ main ⇒ 通道假设不成立 ⇒ 中止" % (key, n.get("to")))
        print("    · 预检通过: %-62s 落 pm.yaml answers (need.to=main ⇒ main 回答)" % key)

    # pm.yaml 里这 4 个 key 的答案不许已存在 (OI-3/U-1 除外: U-1 是【更新】既有答案)
    pm_ans_keys = [a.get("key") for a in (pm_before.get("answers") or [])]
    for key, _to, _v, _r in PM_ANSWERS:
        cnt = pm_ans_keys.count(key)
        if key == "iss310_main_board_frame_u1_decision":
            if cnt != 1:
                raise SystemExit("★U-1 的既有答案条数=%d (应=1·走更新不追加) ⇒ 中止" % cnt)
        elif cnt != 0:
            raise SystemExit("★pm.yaml answers 已有 key `%s` (%d 条) ⇒ 不追加 ⇒ 中止" % (key, cnt))
    print("    · 预检通过: pm.yaml answers 零同 key 双答案 (U-1 走【更新既有值】不追加)")

    # ---------- 备份 ----------
    for p in (PM_FRAG, HW_FRAG, DECISION_REL):
        backup(p)
    print("[1] 备份 3 件 (pm.yaml / hw.yaml / 决策记录 JSON)")

    # ---------- 通道①: hw.yaml 的 decision 字段 (只加两个字段·不改老字) ----------
    hw_txt = open(HW_FRAG, encoding="utf-8").read()
    hw_keys = []
    for key, (frag, txt) in list(B_DECISIONS.items()) + list(BACKFILL_DECISIONS.items()):
        if frag != "hw.yaml" or key in PM_ANSWER_ONLY:
            continue
        hw_txt = insert_decision_field(hw_txt, key, txt, BOSS_STAMP)
        hw_keys.append(key)
    tmp = HW_FRAG + ".tmp_main"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(hw_txt)
    os.replace(tmp, HW_FRAG)

    hw_after = yaml.safe_load(open(HW_FRAG, encoding="utf-8"))
    hb = {n.get("key"): n for n in (hw_before.get("needs_from") or [])}
    ha = {n.get("key"): n for n in (hw_after.get("needs_from") or [])}
    if set(hb) != set(ha):
        raise SystemExit("★hw.yaml 的 need 集合变了 ⇒ 中止")
    changed = [k for k in hb if hb[k] != ha[k]]
    if set(changed) != set(hw_keys):
        raise SystemExit("★hw.yaml 改动的 need %s ≠ 预期 %s ⇒ 中止" % (sorted(changed), sorted(hw_keys)))
    for k in changed:
        extra = set(ha[k]) - set(hb[k])
        if extra != {"decision", "decided_at"}:
            raise SystemExit("★hw.yaml %s 多了不该有的字段 %s ⇒ 中止" % (k, extra))
        # ★老字逐字保留 (只允许多两个字段)
        for kk in hb[k]:
            if ha[k][kk] != hb[k][kk]:
                raise SystemExit("★hw.yaml %s 的字段 %s 被改了 ⇒ 中止" % (k, kk))
    print("[2] 通道① hw.yaml: %d 条 need 各加 decision / decided_at (老字逐字未改)" % len(hw_keys))

    # ---------- 通道②: pm.yaml (main 自己的分片·官方原子写工具) ----------
    spec = importlib.util.spec_from_file_location("frag_write_mod", os.path.join(HERE, "frag_write.py"))
    fw = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fw)

    pm_decisions = {
        "boss_u1_upper_axis_board_trip_physical_product": A1_DECISION,
        "boss_c_vbus_gnd_reserve_pad_20261117": B_DECISIONS["boss_c_vbus_gnd_reserve_pad_20261117"][1],
        "boss_decide_reboard_mtime_size_caliber": B_DECISIONS["boss_decide_reboard_mtime_size_caliber"][1],
        "boss_decide_second_reboard_stop_authority": B_DECISIONS["boss_decide_second_reboard_stop_authority"][1],
        "iss427_key_cam_gate_removal_conditioned_on_product_decision":
            B_DECISIONS["iss427_key_cam_gate_removal_conditioned_on_product_decision"][1],
    }
    new_answers = [
        {"key": k, "to": to, "value": v, "ref": ref} for k, to, v, ref in PM_ANSWERS if k != "iss310_main_board_frame_u1_decision"
    ]

    def mutate(d):
        for n in (d.get("needs_from") or []):
            k = n.get("key")
            if k in pm_decisions:
                if n.get("decision"):
                    raise SystemExit("★pm.yaml %s 已有 decision ⇒ 中止" % k)
                n["decision"] = pm_decisions[k]
                n["decided_at"] = BOSS_STAMP
        # ★U-1: 更新既有答案的 value (同一 key 不追加第二条⇒ 零双答案)
        hit = False
        for a in (d.get("answers") or []):
            if a.get("key") == "iss310_main_board_frame_u1_decision":
                a["value"] = U1_ANSWER
                a["ref"] = PM_ANSWERS[0][3]
                hit = True
        if not hit:
            raise SystemExit("★pm.yaml 找不到 U-1 的既有答案 ⇒ 中止")
        for a in new_answers:
            d.setdefault("answers", []).append(a)

    fw.update_fragment("main", mutate)

    pm_after = yaml.safe_load(open(PM_FRAG, encoding="utf-8"))
    pb = {n.get("key"): n for n in (pm_before.get("needs_from") or [])}
    pa = {n.get("key"): n for n in (pm_after.get("needs_from") or [])}
    if set(pb) != set(pa):
        raise SystemExit("★pm.yaml 的 need 集合变了 ⇒ 中止")
    pm_changed = [k for k in pb if pb[k] != pa[k]]
    if set(pm_changed) != set(pm_decisions):
        raise SystemExit("★pm.yaml 改动的 need %s ≠ 预期 %s ⇒ 中止" % (sorted(pm_changed), sorted(pm_decisions)))
    for k in pm_changed:
        extra = set(pa[k]) - set(pb[k])
        if extra != {"decision", "decided_at"}:
            raise SystemExit("★pm.yaml %s 多了不该有的字段 %s ⇒ 中止" % (k, extra))
        for kk in pb[k]:
            if pa[k][kk] != pb[k][kk]:
                raise SystemExit("★pm.yaml %s 的字段 %s 被改了 ⇒ 中止" % (k, kk))
    keys_after = [a.get("key") for a in (pm_after.get("answers") or [])]
    if len(keys_after) != len(set(keys_after)):
        dup = sorted({k for k in keys_after if keys_after.count(k) > 1})
        raise SystemExit("★pm.yaml answers 出现同 key 双答案 %s ⇒ 中止" % dup)
    print("[3] 通道② pm.yaml: %d 条 need 各加 decision / decided_at + answers 追加 %d 条 + U-1 既有答案更新 1 条"
          % (len(pm_changed), len(new_answers)))

    # ---------- 通道③: 决策记录 JSON 的 OI-3 ----------
    dec_path = os.path.join(ROOT, DECISION_REL)
    with open(dec_path, encoding="utf-8") as f:
        dec = json.load(f)
    qmap = {q["key"]: q for q in dec["questions"]}
    q3 = qmap.get("iss389_oi3_juart_landing_window")
    if q3 is None:
        raise SystemExit("★决策记录里没有 OI-3 ⇒ 中止")
    if "C3_rot90" not in q3["options"]:
        raise SystemExit("★OI-3 的 options 里没有 C3_rot90 ⇒ 中止")
    if q3.get("selected"):
        raise SystemExit("★OI-3 已被拍成 %r ⇒ 不覆盖 ⇒ 中止" % q3.get("selected"))
    q3["selected"] = "C3_rot90"
    q3["selected_by"] = ("main (项目总工 2026-12-02 10:00 · 按 %s §A-1 建议默认值裁决 · 老板「A组1按甲方案走」解除了挂起条件)"
                          % PACKET_REL)
    q3["decided_at"] = MAIN_STAMP
    old_notes = dec.get("notes") or ""
    dec["notes"] = old_notes + (
        "\n\n★**追加 (main 2026-12-02 10:00)**★: ★**OI-3 = `C3_rot90`** ★ ⇒ 老板 2026-12-02 09:47 逐字「A组1按甲方案走」"
        "⇒ ★**上位轴落「甲」⇒ 三个候选坐标 (挂在帧 `B160x100` 上) 全部有效 ⇒ 挂起条件解除** ⇒ main 按 §A-1 建议默认值裁决 "
        "(`C3` 清空区中心移量 `+0.0450` 最小 ⇒ 结构件开模改动量最小) ⇒ ★**`C2_rot90` 现在也可行 (OI-11=lock_4.0000 ⇒ "
        "罩开口 Y 需求 5.8000 ⇒ C2 的 0.2000 死结同解) ⇒ 两个绿里取建议默认值那个·零代价** ★ ⇒ ★**板面零改动** ★"
    )
    tmp = dec_path + ".tmp_main"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dec, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, dec_path)
    chk = json.load(open(dec_path, encoding="utf-8"))
    cq = {q["key"]: q for q in chk["questions"]}["iss389_oi3_juart_landing_window"]
    if cq["selected"] != "C3_rot90":
        raise SystemExit("★OI-3 回读 selected=%r ⇒ 中止" % cq["selected"])
    print("[4] 通道③ 决策记录 JSON: OI-3 selected = C3_rot90 (回读确认)")

    # ---------- 自证: 逐条回读盘上实物 (不靠脚本自报) ----------
    print("[5] 逐条回读盘上实物:")
    hw_final = yaml.safe_load(open(HW_FRAG, encoding="utf-8"))
    pm_final = yaml.safe_load(open(PM_FRAG, encoding="utf-8"))

    def need_of(fr, key):
        for n in (fr.get("needs_from") or []):
            if isinstance(n, dict) and n.get("key") == key:
                return n
        return None

    def ans_of(fr, key):
        for a in (fr.get("answers") or []):
            if isinstance(a, dict) and a.get("key") == key:
                return a
        return None

    checks = []
    checks.append(("A组① 上位轴 = 甲", need_of(pm_final, "boss_u1_upper_axis_board_trip_physical_product").get("decision")))
    checks.append(("U-1 随动落 (pm.yaml answer)", ans_of(pm_final, "iss310_main_board_frame_u1_decision")))
    checks.append(("OI-3 = C3_rot90 (pm.yaml answer)", ans_of(pm_final, "iss389_oi3_juart_landing_window")))
    checks.append(("OI-3 = C3_rot90 (决策记录 JSON)", cq["selected"]))
    for key in B_DECISIONS:
        if key in ("iss121_audio_scope", "fw_q3_scope"):
            checks.append(("B: %s (pm.yaml answer)" % key, ans_of(pm_final, key)))
        else:
            fr = pm_final if B_DECISIONS[key][0] == "pm.yaml" else hw_final
            checks.append(("B: %s (need.decision)" % key, need_of(fr, key).get("decision")))
    for key in BACKFILL_DECISIONS:
        checks.append(("回写: %s (need.decision)" % key, need_of(hw_final, key).get("decision")))
    for name, val in checks:
        ok = bool(val) and len(str(val)) > 30
        print("    %s %-52s %s" % ("✅" if ok else "❌", name, (str(val)[:60] + "…") if ok else "★空★"))
        if not ok:
            raise SystemExit("★回读失败: %s ⇒ 中止" % name)

    # ---------- 验收线 ----------
    results = []

    import re as _re
    rc, out = sh("python3 %s" % GATE)
    verdict = [ln.strip() for ln in out.splitlines() if "判决" in ln]
    vtxt = verdict[-1] if verdict else ""
    m = _re.search(r"8 条中 (\d+) 条待拍", vtxt)
    ok = rc == 0 and m is not None and int(m.group(1)) == 0
    results.append(("MECH 复算闸: 判决 = 8 问全落 (零待拍)", ok,
                    "rc=%d · %s" % (rc, vtxt or "(无判决行)")))
    if not ok:
        print(out[-4000:])

    rc2, out2 = sh("python3 %s --selftest" % GATE)
    last = [ln.strip() for ln in out2.splitlines() if ln.strip()][-1:] if out2.strip() else []
    results.append(("MECH 复算闸 --selftest (反向用例全抓到)", rc2 == 0, "rc=%d · %s" % (rc2, last[0] if last else "")))
    if rc2 != 0:
        print(out2[-3000:])

    rc3, out3 = sh("python3 state/merge.py")
    ok3 = rc3 == 0
    results.append(("merge.py (rc=0 + 无冲突)", ok3, "rc=%d" % rc3))
    if not ok3:
        print(out3[-2000:])

    rc4, out4 = sh("python3 state/advance.py --json")
    try:
        adv = json.loads(out4)
        keys = [d["key"] for d in adv["decisions"]]
        expect_gone = [
            "boss_u1_upper_axis_board_trip_physical_product",
            "q3_storage_and_audio", "iss121_audio_scope", "fw_q3_scope",
            "iss427_key_cam_gate_removal_conditioned_on_product_decision",
            "iss364_k3_button_3n_vs_1p5n", "iss364_c_vbus_gnd_keep_or_drop",
            "boss_c_vbus_gnd_reserve_pad_20261117", "iss340_c_bucket_boss_decisions",
            "boss_decide_reboard_mtime_size_caliber", "boss_decide_second_reboard_stop_authority",
            "iss260_boss_a3_arch_and_model", "iss364_k2_d_esd_usb_d_2v3_pin",
        ]
        gone = [k for k in expect_gone if k not in keys]
        results.append(("advance.py: 本轮 13 条 key 已离开老板待拍清单",
                        len(gone) == len(expect_gone),
                        "decisions %d 条 (原 34) · 缺席 %d" % (len(adv["decisions"]), len(expect_gone) - len(gone))))
        if len(gone) != len(expect_gone):
            print("   ★仍在清单里: %s" % [k for k in expect_gone if k not in gone])
    except Exception as e:  # noqa: BLE001
        results.append(("advance.py: 本轮 13 条 key 已离开老板待拍清单", False, "解析失败 %s" % e))

    rc5, out5 = sh("python3 state/check_boss_decision_onepager_closure.py")
    ok5 = rc5 == 0 and ("★ 全绿" in out5 or "全绿" in out5)
    results.append(("拍板面闭环闸 (一页页/分片/回函工具三口径同源)", ok5, "rc=%d" % rc5))
    if not ok5:
        print(out5[-3000:])

    rc6, out6 = sh("python3 state/gate_check.py")
    results.append(("gate_check.py (Q1 + 钉板闸链)", rc6 == 0, "rc=%d" % rc6))
    if rc6 != 0:
        print(out6[-2000:])

    rc7, out7 = sh("python3 state/check_stage_g1a.py")
    g1a = [ln.strip() for ln in out7.splitlines() if "G1a 还差" in ln]
    ok7 = rc7 == 1 and ("G1a-4" in out7)
    results.append(("阶段门 G1a (预期仍 rc=1 · 还差 G1a-4 = 板面项·随「板那一趟」)", ok7,
                    "rc=%d · %s" % (rc7, g1a[-1] if g1a else "")))

    fp_after = board_fp()
    results.append(("★板三证逐字未变 (零写板)", fp_after == fp_before,
                    "md5 %s · size %d" % (fp_after["md5"], fp_after["size"])))

    print("\n" + "=" * 96)
    for name, ok, detail in results:
        print("  %s %-66s %s" % ("✅" if ok else "❌", name, detail))
    print("=" * 96)
    bad = [n for n, ok, _d in results if not ok]
    if bad:
        print("★ 结论: ★**有 %d 条验收线红** ⇒ %s" % (len(bad), "; ".join(bad)))
        return 1
    print("★ 结论: ★**全绿** ⇒ A组① (甲) + B组 7 件 + 2 条回写 全部落表 · 零写板 · 零代拍")
    return 0


if __name__ == "__main__":
    sys.exit(main())
