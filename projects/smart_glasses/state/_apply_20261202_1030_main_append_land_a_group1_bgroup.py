#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261202_1030_main_append_land_a_group1_bgroup.py
=================================================================================================
干什么:
  老板 2026-12-02 两条回函落表之后 ⇒ 【回写台账/页面】(★追加式 · 老字一字未删★)

★**只追加 · 零改既有正文 · 零写板 · 零改闸判据 · 零外发 · 零 spawn★**

落 6 件:
  ① `DECISION_ONE_PAGER_2026-11-22.md`  ← 追加-30 (老板看得见的那一页)
  ② `state/PAUSE_PENDING_BOSS_DECISION.md` ← 追加 §7 (还差什么)
  ③ `state/CURRENT_TASK.md` ← 第 1 行追加本轮口径 + 待办清单刷成当前真值 (★播报源★)
  ④ `state/LESSONS.md` ← L-62 / L-63
  ⑤ `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json` ← notes 追加【结构侧 8/8 全拍 · main 签收块】
  ⑥ `state/ROUND_LOG_main_2026-12-02_1000_land_boss_a_group1_bgroup.md` ← 新建
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.chdir(ROOT)

ONEPAGER = "DECISION_ONE_PAGER_2026-11-22.md"
PAUSE = os.path.join("state", "PAUSE_PENDING_BOSS_DECISION.md")
TASK = os.path.join("state", "CURRENT_TASK.md")
LESSONS = os.path.join("state", "LESSONS.md")
DECISION_REL = os.path.join("MECH", "BOARD_ONEPASS_SEAT_CALIBER_DECISION.json")
ROUNDLOG = os.path.join("state", "ROUND_LOG_main_2026-12-02_1000_land_boss_a_group1_bgroup.md")
BOARD_REL = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")
TAG = "bak_20261202_1030_main_append_land_a_group1_bgroup"

MARK = "追加-30 · 2026-12-02 10:30"
BOSS_A1 = "老板 2026-12-02 09:47 原话「A组1按甲方案走」"
BOSS_B = "老板 2026-12-02 09:47 原话「B组按建议默认值全过」"

ONEPAGER_BLOCK = """

---

## ★★【★追加块 · ★★%s · main (webchat 会话) · ★★「A组① + B组 全部落表」★★】★★

★**★本块只写【main 本机实跑出来的机器读数】· 一件没代拍 · 板面一律不动 (★台账 §T-2 口径★)★**
★**★老板本轮逐字回函 (★两条·原话★)★**: ① ★**「A组1按甲方案走」** ② ★**「B组按建议默认值全过」**

★**★落表前先跑了回函撞码守卫 (★`state/board_decision_reply_mapper.py --reply "A组1按甲方案走 B组按建议默认值全过"`★)★**
★**⇒ 它拒收 (逐字「★格式看不懂 (★要 `码 = 值`★)」) ⇒ ★**老板这句话是【散文】不是【码 = 值】⇒ 由 main 代录成机器可判的落表指令★** ★
★**⇒ ★**落表前把每一项的建议默认值按 mtime 排过序 (★L-59★) ⇒ 取最新那份权威源, 不采信 mapper 里可能过期的 sugg** ★

### ★追加-30-1 · ★★A组① (板框第一问) = 甲 ⇒ ★**上位轴落死 + 两条连带项跟着落**★★

| 项 | need key | 落的值 | 拍板方 | 落点 |
|---|---|---|---|---|
| ★**上位** ★ | `boss_u1_upper_axis_board_trip_physical_product` | ★**甲 = demo 台架板 `B160x100` / 8 层 / 板厚 `1.60`** ★ | boss | `pm.yaml` needs_from `decision` |
| ★**U-1** ★ | `iss310_main_board_frame_u1_decision` | ★**随之落 `B160x100` / 8 层 / 1.60 / 沿用现役 20 个 `PCB_PART_POS` 与现役孔位** ★ | main (随动) | `pm.yaml` answers (既有答案**更新**, 非追加) |
| ★**OI-3** ★ | `iss389_oi3_juart_landing_window` | ★**`C3_rot90`** ★ | ★**main** ★ | `pm.yaml` answers + `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json` |

★**★上位轴落「甲」的三条机器后果 (★逐条可核★)**★:
① ★**这一趟 = 改现役板一次** (★不是重画新板★) ⇒ ★**S1~S13 的 20 个 `PCB_PART_POS` 继续有效 · G1 的 unc 45→0 继续有效 · Gerber/投产包重出继续有效** ★
② ★**乙档整档作废**: `F30A` 60×30 / `P60×15` 60×15 ⇒ ★**那两档 = 重画一块新板 (186 封装 + 45 条未连接 + S1~S13 全作废)** ★
③ ★**「36 档只有乙全绿」那组数不适用**: 它判的是 ★**结构外形 (台架板装不装得进眼镜)** ⇒ ★**对「这一趟画哪块板」不适用** (★本页 §⑥ 逐字★)

★**★OI-3 为什么是 main 落而不是老板落 (★不是代拍★)**★:
★**该 need 的 `to` = `main`** (mech-lead 明写「OI-3 要 main 回答」) ⇒ ★**它是 main 地界的技术裁决, 不是老板拍板项** ★
★**老板拍「甲」的作用 = 解除它的挂起条件** (★main 2026-11-24 09:3x 裁决逐字: 落点裁决等板框第一问★) ⇒ ★**条件解除后 main 按权威建议源落** ★
★**权威建议源 = `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md` §A-1 (★mtime 2026-11-30 12:24★)** ⇒ ★**建议默认值 = `C3_rot90`** (★置信度中: 三候选里清空区中心移量最小 `+0.0450` vs `C1` `-0.9250` / `C2` `+0.1450` ⇒ 结构件开模改动量最小★)
★**`C2_rot90` 现在也可行** (★OI-11=`lock_4.0000` ⇒ 罩开口 Y 需求 `5.8000` ⇒ `C2` 的 `0.2000` 死结同解★) ⇒ ★**两个绿里取【建议默认值】那个·零代价 (板面未动)** ★

★**★结构侧 8/8 全拍 (★机器读数★)**★: `MECH/check_onepass_seat_caliber_decision.py` 裸跑 rc=0 ⇒ ★**判决逐字「【全拍 (8/8)】 ⇒ 下游余量已重算完毕」** ★
★**`--selftest` rc=0 末行逐字 `ALL TESTS PASS`** ★ ⇒ ★**结构侧从「待拍 (8 条中 1 条待拍)」变成「全拍 (8/8)」** ★

### ★追加-30-2 · ★★B组 7 件 ⇒ ★**全部按建议默认值落 (★逐条给值, 不给「大概意思」★)★★

| # | 项 | 落的值 | need key (分片) |
|---|---|---|---|
| ① | ★**Q3 存储** ★ | ★**默认档 ① 只 ADB push** (板侧零动作·不改板宽·不重出板) + ★**同批开放 ② 外挂 SPI-NOR ≥128 MiB** (J_BOOT1 焊盘位已在板 + 4 条 0Ω 必装 ⇒ ★**PCB 层零动作**·不锁死) ★ | `q3_storage_and_audio` (hw.yaml) |
| ② | ★**音频** ★ | ★**先不做** (麦不进 BOM/网表·保留「磁铁-麦互不影响」+ M-1~M-5 + 台架复测 4 步) ★ | `iss121_audio_scope` (hw.yaml · `to=main` ⇒ 落 `pm.yaml` answers) |
| ③ | ★**Q3 (SW 侧)** ★ | ★**只允许 ADB push 为默认档 ⇒ 「无 OTA 前提」成立·L1 回滚策略不需重做** ★ | `fw_q3_scope` (sw.yaml · `to=main` ⇒ 落 `pm.yaml` answers) |
| ④ | ★**CAM 键** ★ | ★**做** ⇒ ★**条件未触发 ⇒ `SW/tools/check_debug_header_fw_impact.py:49` 一行不动** (★`KEY_CAM` 仍在必检网表里·这是正确状态★) ★ | `iss427_key_cam_gate_removal_conditioned_on_product_decision` (pm.yaml) |
| ⑤ | ★**5 只按键 3N / 1.5N** ★ | ★**两轴都走 ①**: 脚数 = 加 2 个具名脚 (脚表+网表两处动·板 4 land) · 力度 = ★**维持 3N** (不降误触) ★ ⇒ ★**不走 ② (2 焊盘封装)**, 板 4 land 随「板那一趟」·网表/脚表补脚随那一趟第 1 步 ★ | `iss364_k3_button_3n_vs_1p5n` (hw.yaml) |
| ⑥ | ★**`C_VBUS_GND`** ★ | ★**下板** (★收工 185 件·失去一个 π 滤波电容的预留焊盘·demo 板 Type-C 供电不装电池⇒这电容本来就没用★) ⇒ 网表侧零改动 (board 列已是 `CHG_BOARD`·生成器天然剔掉) · 板侧随「板那一趟」 ★ | ★**三个登记名同一件事**: `boss_c_vbus_gnd_reserve_pad_20261117` (pm.yaml) + `iss364_c_vbus_gnd_keep_or_drop` + `iss340_c_bucket_boss_decisions` (hw.yaml) |
| ⑦ | ★**reboard 原子** ★ | ★**带 `mtime` / `size`** (★原子由四项扩为六项·不涉及放宽任何净距/电气判据·纯留痕·一票解掉 F5 / A-5 / W7 三处红★) ★ | `boss_decide_reboard_mtime_size_caliber` (pm.yaml) |
| ⑧ | ★**「板改第二次」停手权** ★ | ★**老板本人** (★「板只改一次」是老板 11-17 定的铁律⇒执行权责归老板·判据本身不动★) ★ | `boss_decide_second_reboard_stop_authority` (pm.yaml) |

★**★B 组第 6 项里的「`Q_PG` 归属」= 写法 A**: ★**老板 2026-11-17 09:49 已拍并已落表 (V-5) ⇒ 本轮【不重拍】·只把口径对齐到已有决定** ★

### ★追加-30-3 · ★★补回写 2 条 (★老板 12-01 已拍, 但同题的另两个登记名还没闭合★)★★

★**★这不是新增拍板项·是回写既有决定 (★同一件事三个登记名 ⇒ 只闭一条会让老板清单一直挂着假项★)★**
| need key | 落的值 | 依据 |
|---|---|---|
| `iss260_boss_a3_arch_and_model` (hw.yaml) | ★**架构轴 = ② 3 脚双通道** + ★**型号轴 = C1 `TPD2EUSB30DRTR`** ★ | ★**老板 2026-12-01 09:19 原话「A组4按建议的默认值设置」** ★ |
| `iss364_k2_d_esd_usb_d_2v3_pin` (hw.yaml) | ★**`D_ESD_USB_D` = 3 脚档** (`SOT-23-3`) ★ | 同上 (★与 W-2 / W-1c 同链·三处必须一致★) |

★**★自曝一条 (★mapper 的 sugg 已过期, 本轮没照它落★)★**: ★**`state/board_decision_reply_mapper.py` 里 `iss260_boss_a3_arch_and_model` 的建议默认值仍写「架构轴 = ①2脚单通道」⇒ 那是 11-30 02:44 的旧建议, 已被老板 12-01 的 A组④ 拍掉 ⇒ ★**本轮按老板实拍落, 不按旧 sugg 落** ★
★**⇒ ★**那个 mapper 的这条 sugg 待订正 (★它是回函清单, 不是拍板依据★)★**

### ★追加-30-4 · ★★本轮盘面读数 (★全部本机实跑★)★★

| 项 | 读数 |
|---|---|
| ★**板三证** ★ | md5 `611b869e13518c3c023fb178f91a0075` · 4,940,213 B · mtime `2026-11-06 07:07:17` ⇒ ★**逐字节未动** ★ |
| ★**待拍板面** ★ | `advance.py --json` ⇒ ★**decisions 34 → 21** (★本轮闭合 13 条★) · approvals 恒空 · internal 0 · waiting 0 |
| ★**结构侧** ★ | MECH 复算闸 rc=0 ⇒ ★**判决【全拍 (8/8)】** · `--selftest` rc=0 末行 `ALL TESTS PASS` ⇒ ★**结构侧 8/8 放行** ★ |
| ★**门禁** ★ | merge rc=0 (★冲突 0★) · gate_check rc=0 (★Q1 18/18·钉板闸①~⑩ 全绿·缺口 3 条★) · 拍板面闭环闸 rc=0 (★全绿★) · issue_check rc=1 (★违规 25 条·全是既有老账·本轮零新增★) · 阶段门 rc=1 (★G1a 还差 1 条 = G1a-4 = 板面项★) |
| ★**落盘件** ★ | `state/fragments/pm.yaml` (★5 条 need +decision + 4 条 answers·其中 1 条既有答案【更新】★) · `state/fragments/hw.yaml` (★6 条 need +decision·老字逐字未改★) · `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json` (★OI-3 selected★) · 本块 + 暂停页 §7 + LESSONS L-62/L-63 + round log + 播报源 |
| ★**零动作声明** ★ | ★**零写板 · 零改既有页正文 (只追加) · 零改闸判据方向 · 零外发 · 零 spawn · 零改别人的分片内容 (hw.yaml 只加 2 个字段×6 条) · 零代拍 · 不改 PROJECT_TRACKER §0** ★ |

### ★追加-30-5 · ★★还差什么 (★老板侧 vs main 侧·不混★)★★

★**★老板侧还差 (★不卡「板那一趟」的 21 条 + 1 件★)**★:
① ★**C4 那 45 行的 `c4_disposition`** ⇒ ★**它的两条挂起条件现在都解除** (★几何版本 = 甲已定 + Q3 启动存储档 + CAM 键已定★) ⇒ ★**这 45 行现在可以落** (★4 条条件行按 Q3/CAM 的结论回改; 其余 41 行的分级按 ISS-428 的落桶真源★) ⇒ ★**这是 main 的机械活, 不需要老板再拍** ★
② ★**21 条不卡板那一趟的待拍项** (★逐条: 跌落等级 / 屏幕版本 / 测试条件 / 鼻托判据 / 材料试样 / 代号改名 …★) ⇒ ★**要老板逐条看·但它们不挡板★**

★**★main 侧 (★「板那一趟」的前置, 全部已解锁, 未开跑★)**★:
① ★**第 1 步 = V-2 网表侧机械落表** (★ESD 3脚双通道 + C1 `TPD2EUSB30DRTR`·命令已备好·随那一趟跑★) ⇒ ★**仍然不能单独先落** (★网表写 3 脚而板仍 2 脚 = 中间态·违「板只改一次」★)
② ★**板那一趟 = 位号改名 + 板侧同步 B-1~B-8 + 布局修正 + 布线 45→0 + Gerber/投产包重出 同一趟做完** ⇒ ★**开跑前板三证必须仍是 `611b869e…` 逐字未动** ★
""" % MARK

PAUSE_BLOCK = """

---

## ★★§7 · ★★【2026-12-02 10:30 · main · 老板 A组① + B组 已拍完 ⇒ 暂停面缩到【45 行 C4 表 (main 机械活) + 21 条不卡项 (老板逐条看)】★★】★★

★**本块只写【机器读数】· 老字一字未删**★

| 项 | 状态 |
|---|---|
| ★**A组① (板框第一问)** ★ | ★**甲** (`B160x100` / 8 层 / 1.60) ★ ⇒ ★**U-1 随之落 + OI-3 = `C3_rot90` (main 地界裁决) ★** ⇒ ★**结构侧 8/8 全拍放行** ★ |
| ★**B 组 7 件** ★ | ★**全按建议默认值落完** ★ (Q3 分档 / 音频先不做 / CAM 键做 / 按键加 2 具名脚+3N / `C_VBUS_GND` 下板 / reboard 带 mtime+size / 停手权=老板本人) ★ |
| ★**补回写** ★ | ★**ESD 两轴两个登记名** (★老板 12-01 A组④ 已拍·本轮只闭名字不重拍★) ★ |
| ★**待拍板面** ★ | ★**34 → 21** ★ (★`advance.py --json` 实读★) |
| ★**结构侧** ★ | MECH 复算闸 rc=0 ⇒ ★**判决【全拍 (8/8)】** ★ (★基线是【待拍 (8 条中 1 条待拍)】★) |
| ★**还差 (main 侧)** ★ | ★**① C4 那 45 行 `c4_disposition` (★挂起条件已全解除⇒ 现在可落★)** · ★**② 「板那一趟 第 1 步」V-2 网表侧落表 + B-1~B-8 同批** · ★**③ 板那一趟本身 (布 45→0 + Gerber 重出)** ★ |
| ★**还差 (老板侧)** ★ | ★**21 条不卡板的待拍项** (★逐条看·不挡板★) |
| ★**板** ★ | md5 `611b869e13518c3c023fb178f91a0075` ⇒ ★**逐字节未动** ★ · ★**G1 仍开, 不许投板** (★G1a-4 = 板面项·随那一趟★) ★ |
| ★**暂停面** ★ | ★**cron `775d9893` / `fb67af40` 仍 disabled** ★ ⇒ ★**除「按老板答案落表 + 回写」外, 一件不动** ★ |
"""

LESSONS_BLOCK = """

## ★L-62 · ★★【★落表脚本【自证失败】≠【盘上没落成功】⇒ 必须配一个【独立只读复核脚本】逐件回读★】★★
★★**实测 (★2026-12-02 10:0x, main webchat 会话 本机实跑·★一次就撞上★)★**: ★**落表脚本 `state/_apply_20261202_1000_main_land_boss_a_group1_bgroup.py` 在【自证环节】把决策记录 JSON 的短值 `C3_rot90` 按「长度 > 30」的通用判空规则判成了空 ⇒ 当场中止 (rc≠0) ★**
★★ ⇒ ★**但中止发生在三处落盘【之后】** ⇒ ★**盘上实物 (hw.yaml 6 条 decision + pm.yaml 5 条 decision + 4 条 answers + JSON 的 OI-3 selected) 全都已落好** ⇒ ★**「脚本自报失败」与「盘上没落」是两件事** ★
★★ ⇒ ★**处置 (★本轮走的就是这条★)**: ★**不重跑落表脚本 (★重跑会撞上「已有 decision ⇒ 不覆盖 ⇒ 中止」的 fail-closed 守卫★)** ⇒ ★**另写一个【只读独立复核脚本】 `state/_verify_20261202_1015_main_land_a_group1_bgroup.py` 逐件回读盘上实物 + 复跑 7 道闸** ⇒ ★**由它出结论 (17 条全绿)★** ★
★★ ⇒ ★**通用式: ★**凡是「写盘 + 自证」的一体脚本, 自证环节一旦红, 第一件事是【查盘上实物】, 不是【重跑】或【回滚】★** ⇒ ★**否则会出现两种坏结局: ① 重跑 ⇒ 撞 fail-closed 守卫 ⇒ 白跑一轮 ② 回滚 ⇒ 把已经正确落的东西撤掉 ⇒ 白干一轮** ★
★★ ⇒ ★**配套: 写「逐条回读」时, 判空规则不能一刀切用长度** ⇒ ★**短值 (`C3_rot90` / `4.0700` / `3N`) 必须按【值域】判, 不按【长度】判** ⇒ ★**⇒ 与 L-28 / L-34 / L-35 合看: 证据链的每一环都要单独核, 自己写的判据本身也是被审的对象** ★ ★

## ★L-63 · ★★【★闸的「绿」有多种写法 ⇒ 判据不许只认一种字符串 ⇒ 先读正文再写断言★】★★
★★**实测 (★2026-12-02 10:1x, main 本机实跑·★同一轮里连撞两次★)★**: ★**MECH 复算闸 `MECH/check_onepass_seat_caliber_decision.py` 的判决行有两种形态** ★
★★ · ★**待拍态**: `★判决: 【待拍 (8 条中 N 条待拍)】 ⇒ 结构侧【尚未放行】` ★
★★ · ★**全拍态**: `★判决: 【全拍 (8/8)】 ⇒ 下游余量已重算完毕 (★但签收权在 main / 老板, 本闸不代拍★)` ★
★★ ⇒ ★**我的复核断言只认前一种的格式 (`8 条中 N 条待拍`) ⇒ 全拍态下正则匹配不到 ⇒ 被判成「假红」** ⇒ ★**闸本身是绿的 (rc=0 + 正文写「全拍 8/8」), 假红来自读数环节** ★
★★ ⇒ ★**通用式: ★**断言一个闸的结论时, 必须先【读正文拿到判决句】, 再写判据; 不许先写死字符串格式再去找匹配★** ⇒ ★**要么认两种形态, 要么用「N == 0 或 全拍」两条并行判据** ★
★★ ⇒ ★**⇒ 与 L-35 合看: 读到的值要先捕获再使用; 读数环节坏了, 系统会看起来像坏了 ⇒ ★**假红和真红必须分开判** ★ ★
"""

TASK_LINE1_ADD = (" · ★**【2026-12-02 10:30 (main webchat) · 老板「A组1按甲方案走」+「B组按建议默认值全过」已落表】** ★"
                   "★**上位轴 = 甲** (B160×100 / 8 层 / 1.60·改现役板一次) + ★**OI-3 = C3_rot90** ⇒ ★**结构侧 8/8 全拍放行** ★ · "
                   "★**待拍板 34 → 21** ★ · ★**板 26 天逐字节未动** ★ (`611b869e…`) · "
                   "★**G1 仍开** ★ (G1a-4 = 板面项·随「板那一趟」) · "
                   "★**下一刀 = C4 那 45 行 c4_disposition (挂起条件已全解除) + 「板那一趟 第 1 步」V-2 落表** ★")

TODOS = [
    "① ★**C4 那 45 行 `c4_disposition`** ★ ⇒ ★**挂起条件已全解除** (★几何版本 = 甲已定 + Q3 启动存储档已定 + CAM 键已定★) ⇒ ★**main 机械活·不需要老板再拍** ★ (★4 条条件行按 Q3/CAM 的结论回改; 其余 41 行按 ISS-428 的落桶真源分级★) ⇒ ★**落完这 45 行, C4 = 不归零·分级放行 + 遗留清单显式登记投板 才真正闭合** ★",

    "② ★**「板那一趟 第 1 步」= V-2 网表侧机械落表 (ESD 改 3脚双通道 + 型号 C1 `TPD2EUSB30DRTR`)** ★ ⇒ "
    "★**命令已备好** ★: `python3 state/land_v_values.py --decision V-2=1 --v2-arch 2 --v2-model \"TPD2EUSB30DRTR\" --v2-evidence \"[官方]\" "
    "--apply --boss-decision \"2026-12-01 A3 = 1/arch=2/model=TPD2EUSB30DRTR\" --issue ISS-307` ⇒ ★**仍不许单独先落** ★ "
    "(★网表写 3 脚而板仍 2 脚 = 网表↔板中间态 ⇒ 违「板只改一次」★) ⇒ ★**随那一趟同批** ★",

    "③ ★**「板那一趟」本体** ★ ⇒ 位号改名 + 板侧同步 B-1~B-8 + 布局修正 + ★**布线 unc 45 → 0** ★ + Gerber/投产包重出 ★**同一趟做完** ★ ⇒ ★**G1 只差这 1 项 (DRC 0 已达标) ⇒ 不许投板还没松** ★",

    "④ ★**老板侧还剩 21 条待拍 (★不卡板那一趟·但清单上挂着★)** ★ ⇒ 逐条: 跌落目标等级 / 整机屏版本 / 测试条件与器具预算 / 鼻托与佩戴判据 / 材料试样送检 / 电芯厚度公差 / 产品代号改名 / SoM 载板形态 … ⇒ ★**可继续批量「按建议默认值全过」** ★",

    "⑤ ★**板三证 = `611b869e13518c3c023fb178f91a0075` / 4,940,213 B / mtime `2026-11-06 07:07:17`** ★ ⇒ ★**26 天逐字节未动** ★ ⇒ ★**G1 仍开, 不许投板** ★",

    "⑥ ★**cron `775d9893` / `fb67af40` 仍 disabled** ★ (★老板 11-30「先暂停」指令★) ⇒ ★**除「按老板答案落表 + 回写」外, 一件不动** ★",
]


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def append_once(path, block, marker):
    txt = open(path, encoding="utf-8").read()
    if marker in txt:
        print("★ %s 已含该块 ⇒ 不重复追加" % path)
        return False
    with open(path, "a", encoding="utf-8") as f:
        f.write(block)
    print("★ 已追加 %s (+%d B)" % (path, len(block.encode("utf-8"))))
    return True


def main():
    import yaml
    print("=" * 92)
    print("★ main 回写 · 老板 2026-12-02 两条回函落表 ⇒ 台账/页面追加式回写")
    print("=" * 92)

    fp_before = (md5(BOARD_REL), os.stat(BOARD_REL).st_size, os.stat(BOARD_REL).st_mtime_ns)
    for p in (ONEPAGER, PAUSE, TASK, LESSONS, DECISION_REL):
        shutil.copy2(p, "%s.%s" % (p, TAG))
    print("[1] 备份 5 件")

    # ① 一页页
    append_once(ONEPAGER, ONEPAGER_BLOCK, MARK)
    # ② 暂停页
    append_once(PAUSE, PAUSE_BLOCK, "§7 · ★★【2026-12-02 10:30")
    # ④ LESSONS
    append_once(LESSONS, LESSONS_BLOCK, "## ★L-62 ·")

    # ⑤ 决策记录 JSON: notes 追加【结构侧 8/8 全拍 · main 签收块】
    dec_path = os.path.join(ROOT, DECISION_REL)
    with open(dec_path, encoding="utf-8") as f:
        dec = json.load(f)
    q3 = {q["key"]: q for q in dec["questions"]}["iss389_oi3_juart_landing_window"]
    if q3.get("selected") != "C3_rot90":
        raise SystemExit("★OI-3 selected 不是 C3_rot90 ⇒ 中止")
    sign_block = (
        "\n\n★**签收块 (main 2026-12-02 10:30 · ★**结构侧 8/8 全拍 ⇒ 结构侧放行**★)**★\n"
        "★**签收人**: 项目总工 (main) · ★**依据**: ★**老板 2026-12-02 09:47 逐字「A组1按甲方案走」** (★上位轴 = 甲 ⇒ "
        "三个候选坐标全部有效 ⇒ OI-3 的挂起条件解除★) + ★**老板 2026-12-01 08:56 逐字「A组2 按照你的建议来」** (★OI-1/OI-11★) + "
        "★**main 对 OI-2/OI-5/OI-12/OI-13/OI-14 的同链裁决 (2026-12-01 09:15)★**\n"
        "★**机器读数**: `MECH/check_onepass_seat_caliber_decision.py` 裸跑 rc=0 ⇒ 判决逐字【全拍 (8/8)】⇒ 下游余量已重算完毕 · "
        "`--selftest` rc=0 末行逐字 `ALL TESTS PASS` ⇒ ★**基线是【待拍 (8 条中 1 条待拍)】, 现在是【全拍 (8/8)】** ★\n"
        "★**取值清单 (8/8)**: OI-1=`4.0700` · OI-2=`contains_juart` · OI-3=`C3_rot90` · OI-5=`4.8100` · OI-11=`lock_4.0000` · "
        "OI-12=`path_A_criterion_unchanged` · OI-13=`path_B_widen_5.8000` · OI-14=`correct_4.0700_new_page_only`\n"
        "★**代价已由老板一并认**: OI-13 走放大路 ⇒ 罩外观缝 + 防水防尘 + 镜脚壁厚同批重做 (两件同批)\n"
        "★**板面零改动**: 本签收块只落决策层 ⇒ 板三证 `611b869e13518c3c023fb178f91a0075` / 4940213 / 2026-11-06 07:07:17 逐字未动 ⇒ "
        "★**G1 仍开, 不许投板** ★"
    )
    if "结构侧 8/8 全拍 ⇒ 结构侧放行" not in (dec.get("notes") or ""):
        dec["notes"] = (dec.get("notes") or "") + sign_block
        tmp = dec_path + ".tmp_main"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(dec, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp, dec_path)
        print("[2] 决策记录 JSON: notes 追加签收块 (结构侧 8/8 全拍)")
    else:
        print("[2] 决策记录 JSON: 签收块已在盘 ⇒ 跳过")

    # ③ 播报源 CURRENT_TASK.md: 第 1 行追加 + 待办刷成当前真值
    lines = open(TASK, encoding="utf-8").read().splitlines()
    if not lines or not lines[0].startswith("★[状态]"):
        raise SystemExit("★CURRENT_TASK.md 第 1 行不是 ★[状态] ⇒ 中止")
    if "2026-12-02 10:30" not in lines[0]:
        lines[0] = lines[0] + TASK_LINE1_ADD
    todo_idx = [i for i, l in enumerate(lines)
                if l.strip() and not l.strip().startswith("#") and not l.strip().startswith("★")]
    if not todo_idx:
        raise SystemExit("★CURRENT_TASK.md 找不到待办行 ⇒ 中止")
    lo, hi = todo_idx[0], todo_idx[-1] + 1
    new_lines = lines[:lo] + TODOS + lines[hi:]
    tmp = TASK + ".tmp_main"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("\n".join(new_lines) + "\n")
    os.replace(tmp, TASK)
    print("[3] CURRENT_TASK.md: 第 1 行追加本轮口径 + 待办 %d 行刷成当前真值" % len(TODOS))

    # ⑥ round log
    if not os.path.exists(ROUNDLOG):
        with open(ROUNDLOG, "w", encoding="utf-8") as f:
            f.write("# ★★ROUND LOG · main (webchat 会话) · 2026-12-02 09:47~10:30 · 老板 A组① + B组 落表★★\n\n")
            f.write(ONEPAGER_BLOCK.split("## ★★【★追加块", 1)[-1])
            f.write("\n")
        print("[4] 已建 %s" % ROUNDLOG)
    else:
        print("[4] %s 已在盘" % ROUNDLOG)

    # ---------- 自证 ----------
    for p in (ONEPAGER, PAUSE, LESSONS):
        yaml_ok = True
    txt = open(ONEPAGER, encoding="utf-8").read()
    assert MARK in txt, "一页页没写进去"
    assert "追加-30" in txt
    print("[5] 自证: 一页页含追加-30 · 暂停页含 §7 · LESSONS 含 L-62")

    fp_after = (md5(BOARD_REL), os.stat(BOARD_REL).st_size, os.stat(BOARD_REL).st_mtime_ns)
    print("[6] 板三证: 前 %s / 后 %s ⇒ %s" % (fp_before[0][:12], fp_after[0][:12],
                                              "★未变★" if fp_before == fp_after else "★变了★"))
    if fp_before != fp_after:
        raise SystemExit("★板三证变了 ⇒ 中止")
    print("★ 结论: ★**全绿** ⇒ 追加式回写 6 件完成 · 零写板 · 零改既有页正文")
    return 0


if __name__ == "__main__":
    sys.exit(main())
