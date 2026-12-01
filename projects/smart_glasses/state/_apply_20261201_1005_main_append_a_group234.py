#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261201_1005_main_append_a_group234.py —— ★追加式回写 (★老字一字未删★)★
  ① DECISION_ONE_PAGER_2026-11-22.md  ← 追加-29 (A组②③④ 的落表记录 + 三处机制修复 + 两个卡点)
  ② state/PAUSE_PENDING_BOSS_DECISION.md ← 追加 §5 (还剩什么)
  ③ state/LESSONS.md ← L-59 / L-60 / L-61
  ④ state/ROUND_LOG_main_2026-12-01_*.md (新建)
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.chdir(ROOT)

ONEPAGER = "DECISION_ONE_PAGER_2026-11-22.md"
PAUSE = os.path.join("state", "PAUSE_PENDING_BOSS_DECISION.md")
LESSONS = os.path.join("state", "LESSONS.md")
ROUNDLOG = os.path.join("state", "ROUND_LOG_main_2026-12-01_1000_land_boss_a_group234.md")

MARK = "追加-29 · 2026-12-01 09:19~10:0x"

ONEPAGER_BLOCK = """

---

## ★★【★追加块 · ★★%s · main (webchat 会话) · ★★「A组②③④ 三件全部按老板回函落完」★★】★★

★**★本块只写【main 本机实跑出来的机器读数】· 一件没代拍 · 板面一律不动 (★台账 §T-2 口径★)★**
★**★本块由 main (webchat 会话) 落的盘 ★**

★**★老板本轮逐字回函 (★三条·原话★)★**: ① ★**「A组2 按照你的建议来」** (08:56) ② ★**「A组3选择C4」** (09:19) ③ ★**「A组4按建议的默认值设置」** (09:19)

### ★追加-29-1 · ★★A组② (结构侧座体口径八连问) ⇒ ★**8 问落 7 条, 第 8 条挂起**★★

| OI | need key | 落的值 | 拍板方 | 落表通道 |
|---|---|---|---|---|
| OI-1 | `iss389_oi1_housing_width_window` | **`4.0700`** | boss | 决策记录 JSON + mech.yaml `decision` |
| OI-2 | `iss389_oi2_b33_scope_window` | `contains_juart` | main | 决策记录 JSON + pm.yaml answers |
| OI-5 | `iss389_oi5_clearance_x_tier_window` | `4.8100` | main | 同上 |
| OI-11 | `iss389_oi11_seat_height_window` | `lock_4.0000` | boss | 决策记录 JSON + mech.yaml `decision` |
| OI-12 | `iss389_oi12_cover_criterion_window` | `path_A_criterion_unchanged` | boss+main | 决策记录 JSON + pm.yaml answers |
| OI-13 | `iss389_oi13_y_zero_margin_window` | `path_B_widen_5.8000` | boss+main | 同上 |
| OI-14 | `iss389_oi14_dp1_correction_window` | `correct_4.0700_new_page_only` | main | 同上 |
| ★**OI-3** ★ | `iss389_oi3_juart_landing_window` | ★**留空 = 挂起 (不是漏拍)** ★ | — | — |

★**★为什么 OI-3 挂起 (★机器证据·不是推算★)**★: ① ★**本机实读板框 = `Edge.Cuts` 0,0→160,0→160,100→0,100 ⇒ 当前板就是 160×100 = 甲 台架板档** ★ ⇒ 三个落点候选的坐标只在【甲】档成立 ⇒ 拍乙则整条重算; ② ★**main 2026-11-24 09:3x 的裁决 (need `iss386_oi3_juart_landing_dependency`) 逐字写「★**落点裁决【先于】结构件出件, 但落点本身仍挂起 (等老板的甲/乙板框第一问)★**」** ★ ⇒ ⇒ ★**老板回 A组① (甲/乙) 后, OI-3 一句话落死 (PACKET 建议 `C3_rot90`; 若甲 ⇒ ISS-379 倾向 `C2_rot90` 也可行 ⇒ 两值都绿·板面未动 ⇒ 现在翻零代价)★**
★**★一条订正 (★main 自曝·必须写★)★**: ★**main 2026-12-01 早先口头给老板的 OI-1 建议「3.4700」来自 `state/board_decision_reply_mapper.py` (★mtime 11-30 02:44★) ⇒ 已被 `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md` §A-1 (★mtime 11-30 12:24★) 改成 `4.0700` (★条件: OI-12 = 路A★) ⇒ 本次按 `4.0700` 落** ★ ⇒ ★**那个 mapper 的 OI-1 sugg 已过期, 待订正 (★它自己不是拍板依据, 只是回函清单★)★**
★**耦合核对 (机器闸 T4 逐条 ✓)**: OI-12 = 路A ⇒ OI-14 = `correct_4.0700_new_page_only` (★不是 `withdraw`★) + OI-1 = `4.0700`; OI-11 = `lock_4.0000` ⇒ 罩开口 Y 需求 `5.8000` ⇒ OI-13 = `path_B_widen_5.8000` (★两个死结同解★)
★**代价已由老板一并认**: OI-13 走放大路 ⇒ 罩外观缝 + 防水防尘 + 镜脚壁厚同批重做 (两件同批)
★**机器读数**: `MECH/check_onepass_seat_caliber_decision.py` 裸跑 rc=0 ⇒ ★**判决【待拍 (8 条中 1 条待拍)】⇒ 结构侧【尚未放行】** ★ · `--selftest` rc=0 末行 `ALL TESTS PASS` (★11/11★)

### ★追加-29-2 · ★★A组③ SC = C4 (方案 C 第四档) ★★

★**落**: need `boss_optionC_board_shape_layer_decision_20261129` ⇒ **C4 = 不归零 · 按「可布 / 不可布 / 不可判」分级放行 + 遗留清单显式登记投板** ★ (★代价已认: 带未布线投板 ⇒ 必须在 Gerber 评审页显式登记, 不许默默带过★)
★**★45 行 `c4_disposition` 仍 45/45 留空 (★不是漏填★)**: 几何版本 (甲/乙) 未定 ⇒ 现在填 = 整表作废 ⇒ 待 A组① 拍完 + 两条真死因 (Q3 启动存储档 / CAM 键) 落定再落

### ★追加-29-3 · ★★A组④ 四件 (W-2 / W-1c / SD-1 / LS-1) ⇒ 决策层全落 + 两件连带落进实物 ★★

| 码 | 值 | 连带落地 | 机器读数 |
|---|---|---|---|
| **W-2** | **补** (D− 侧补 ESD ⇒ 架构 arch=2 = 3脚双通道) | — | 决策层已落 (pm.yaml `decision`) |
| **W-1c** | **C1 = `TPD2EUSB30DRTR`** | — | 同上 |
| **SD-1** | 关机语义签收 **C + A** (demo=C 不装电池·深睡即终点 / 整机=A 真断电) | ★**`HW/POWER_SHUTDOWN_V3.md` 已追加签收块** ★ | 同上 |
| **LS-1** | 负载开关 `TPS22991RAA` 追认 (选型已决) | ★**`state/issue_log.yaml`: ISS-097 `fixed` → `verified`** (verify_by=boss · 2026-12-01) | ★**`state/check_stage_g1a.py` ⇒ G1a-8 ✅ 绿** ★ |

★**★G1a-8 转绿 (★本轮唯一的阶段门变化★)**: ★**G1a-4 仍红** (★R4/R9 是板面项 ⇒ 要随「板那一趟」一起转★) ★ ⇒ ★**G1a 还差 1 条 (G1a-4) ⇒ G1 仍开, 不许投板** ★

### ★追加-29-4 · ★★本轮的三处机制修复 + 两个查实的卡点 (★都是【自曝】, 逐条可复跑★)★★

★**① 落表器 V-2 凭据比较对象 = 【现状型号】⇒ 换型号这条路被堵死 (★真 bug·修在产生点★)**: `state/land_v_values.py` 里 `d.v2_model` 在 `model_req` 生效【之前】就被赋成【真源现状型号】⇒ 老板凭据里写的新型号跟它比必然不等 ⇒ ★**实测: `--v2-model TPD2EUSB30DRTR` + 凭据 `A3 = 1/arch=2/model=TPD2EUSB30DRTR` ⇒ rc=2「凭据里写的型号与本次落表实际用的对不上」** ★ ⇒ ★**而且它自己打印的「写法」提示印的是【现状型号】⇒ 照它提示写 = 写一份假凭据骗过闸** ★ ⇒ ★**修法: `d.v2_model` 改成【本次实际要用的型号】⇒ 判据方向一字未动 (仍是不等就红)· 落表器 `--selftest` 17/17 全过** ★
★**② MECH 复算闸 RT-4 反向用例【夹具状态依赖】(★只改夹具·判据一字未动★)**: 原写法只把 OI-12 填成路A ⇒ ★**隐含假设【真实记录里 OI-14 是空的】** ⇒ 老板拍板后 OI-14 也填了 ⇒ 这条用例变成【两个都填】⇒ T4 抓不到 ⇒ 用例自曝 rc=2 ⇒ ★**修法: 用例自己显式把 OI-14 清空 ⇒ 与真实状态解耦** ★ ⇒ `--selftest` 末行 `ALL TESTS PASS` (11/11)
★**③ 尺子1 的证据词表只认 `[官方]`, 不认 `[官网]`**: `state/check_netlist.py` 的 `LEGAL_EVIDENCE` = {`[官方]`, `[推算]`, `[实测]`, `[待原厂]`, `[待JBD]`, `[待视崖]`, `[同Die参考-待官方确认]`, `[0数据]`} ⇒ ★**落表器的 `--v2-evidence` 必须给 `[官方]`** ★
★**④ 卡点 A (查实)**: `HW/check_land_row_anchors.py` 判 ★**「行号变了 (418 → 419) + 内容也变了 ⇒ 红: 实体在挪行时被改了, 机器不许自动改 (要人/落表那一趟裁决)」** ★ ⇒ ★**它的授权通道目前只覆盖【改网名】(`LANDING_AUTH` 四项齐全才认), 不覆盖【插一行 + 改 value】⇒ ⇒ V-2 网表侧落表要等「落表那一趟」的裁决 (或扩授权通道)** ★
★**⑤ 卡点 B (查实)**: 上面第 ③ 条 (evidence 词表) ⇒ 参数错 ⇒ 改正即可

★**★因此 V-2 (ESD 两轴) 的【网表侧机械落表】今天不落 (★决策已落, 落表排进「板那一趟 第 1 步」★)**: ★**理由 (三条·机器证据)★**: ① 落 V-2 = 网表写 3 脚 + 板仍 2 脚 ⇒ ★**网表↔板 不一致的中间态** ⇒ 与「板只改一次」纪律冲突; ② 钉板闸⑧ 的 C21 (三方对账) 要 sw-lead / mech-lead 走 H-1 重锚 (★两个域侧地界·不是 main 一句话能闭的★); ③ 行号锚点守卫明说「要人/落表那一趟裁决」⇒ ⇒ ★**命令已备好 (★随那一趟第 1 步跑·不用重写★)**:
`python3 state/land_v_values.py --decision V-2=1 --v2-arch 2 --v2-model "TPD2EUSB30DRTR" --v2-evidence "[官方]" --apply --boss-decision "2026-12-01 A3 = 1/arch=2/model=TPD2EUSB30DRTR" --issue ISS-307`
★**⑥ LS-1 的 BOM 文案清理的处置 (★自曝: main 改过又回滚★)**: main 先把 `state/gen_netlist.py` 里 `U_PWR_SW` 的 value 串「⇒ 选型口径待 A5 追认」改成「⇒ 选型口径已追认 (2026-12-01 老板 LS-1: 负载开关选型已决)」⇒ 重生成 ⇒ ★**网表/脚表/BOM 三个 md5 立刻变 ⇒ 钉板闸⑦⑧⑨ 同时红 (落表台账链头 + 域侧锚点没跟上)** ★ ⇒ ⇒ ★**已回滚 (★盘上三 md5 回到链头值·全闸回绿★)· 改成随「板那一趟」的 V-2 落表同批清掉 (那一趟本来就要重出网表/脚表/BOM ⇒ 少一次 md5 抖动)★** ★ ⇒ ★**追认本身已落在签收块 + ISS-097 verified (★决策层闭合✔★), 只有那句文案等那一趟** ★

### ★追加-29-5 · ★★本轮盘面读数 (★全部本机实跑★)★★

| 项 | 读数 |
|---|---|
| ★**板三证** ★ | md5 `611b869e13518c3c023fb178f91a0075` · 4,940,213 B · mtime `2026-11-06 07:07:17` ⇒ ★**26 天逐字节未动** ★ |
| ★**三张真源表** ★ | 网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…` ⇒ ★**回到落表台账链头值 (★本轮试落 + 回滚后逐字一致★)** ★ |
| ★**待拍板面** ★ | `advance.py --json` ⇒ **decisions 40 → 34** (★本轮闭合 6 条: OI-1 / OI-11 / iss386_oi11 三条 to=boss + SC / W-2+W-1c / SD-1+LS-1★) |
| ★**门禁** ★ | merge rc=0 · gate_check rc=0 (★Q1 18/18 · 钉板闸①~⑩ 全绿★) · 现状守卫 rc=0 · 行号锚点守卫 rc=0 · 尺子1 rc=0 · 落表器 `--selftest` 17/17 · 拍板面闭环闸 rc=0 全绿 · MECH 复算闸 rc=0 (待拍 1/8) + selftest 11/11 |
| ★**阶段门** ★ | G1a-8 ✅ 绿 · G1a-4 ❌ 红 (★板面项·随「板那一趟」★) ⇒ ★**G1 仍开, 不许投板** ★ |
| ★**本轮落盘件** ★ | `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json` (7 条 selected) · `state/fragments/pm.yaml` (5 answers + 3 decision) · `state/fragments/mech.yaml` (3 decision) · `state/issue_log.yaml` (ISS-097 verified) · `HW/POWER_SHUTDOWN_V3.md` (签收块) · `MECH/check_onepass_seat_caliber_decision.py` (夹具修) · `state/land_v_values.py` (bug 修) · 本块 + 暂停文件 §5 + LESSONS L-59~L-61 + round log |
| ★**零动作声明** ★ | ★**零写板 · 零改既有页正文 (只追加) · 零改闸判据方向 (两处都是夹具/比较对象修) · 零外发 · 零 spawn · 零改别人的分片内容 (mech.yaml 只加 2 个字段×3 条) · 零改 PROJECT_TRACKER §0** ★ |
""" % MARK

PAUSE_BLOCK = """

---

## ★★§5 · ★★【2026-12-01 09:19~10:0x · main · 老板 A组②③④ 已拍完 ⇒ 暂停面缩到【1 件 + 1 个连带项】★★】★★

★**本块只写【机器读数】· 老字一字未删**★

| 项 | 状态 |
|---|---|
| ★**A组② (结构侧座体口径 8 问)** ★ | ★**8 问落 7 条** ★ (OI-1=4.0700 / OI-2=contains_juart / OI-5=4.8100 / OI-11=lock_4.0000 / OI-12=路A / OI-13=5.8000 / OI-14=correct_4.0700_new_page_only) ⇒ ★**OI-3 (J_UART 落点) 挂起** ★ (★等老板回 A组① 甲/乙 ⇒ 板框实读 = 当前板 160×100 = 甲档★) |
| ★**A组③ (方案 C)** ★ | ★**C4 = 不归零 · 分级放行 + 遗留清单显式登记投板** ★ (★45 行 `c4_disposition` 留待甲/乙★) |
| ★**A组④ (ESD 两轴 + 关机语义 + 负载开关)** ★ | ★**决策层全落** ★ ⇒ ★**G1a-8 ✅ 转绿** ★ (ISS-097 fixed → verified) ⇒ ★**G1a-4 仍红 (板面项)** ★ |
| ★**还差 (老板侧)** ★ | ★**① A组① 板框第一问 (甲 / 乙)** ★ ⇒ ★**回甲 ⇒ 我一句话把 OI-3 也落死 ⇒ 结构侧 8/8 放行** ★ |
| ★**还差 (main 侧·板那一趟第 1 步)** ★ | ★**V-2 网表侧机械落表 (ESD 3脚双通道 + C1)** ★ ⇒ 两条卡点已查实 (★证据词表 `[官方]`·行号锚点守卫要「落表那一趟裁决」★) ⇒ 命令已备好 ⇒ ★**随「板只改一次」那一趟一起跑** ★ |
| ★**暂停面** ★ | ★**cron `775d9893` / `fb67af40` 仍 disabled** ★ ⇒ ★**除「按老板答案落表 + 回写」外, 一件不动** ★ |
| ★**板** ★ | md5 `611b869e13518c3c023fb178f91a0075` ⇒ ★**26 天未动** ★ · ★**G1 仍开, 不许投板** ★ |
"""

LESSONS_BLOCK = """

## ★L-59 · ★★【★回函工具里的【建议默认值】可能比【决策包】旧 ⇒ 落表前必须以【决策包 / 复算闸】为准, 工具只是回函清单★】★★
★★**实测 (★2026-12-01 08:5x~09:1x, main webchat 会话 本机实跑★)★**: ★**老板回「A组2 按你的建议」后, main 落 OI-1 时, 11-29 02:44 的 `state/board_decision_reply_mapper.py` 说 OI-1 = `3.4700`, 而 11-30 12:24 的 `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md` §A-1 已改成 `4.0700`** ★
★★ ⇒ ★**两个文件都是「建议默认值」的载体, mtime 差 10 小时 ⇒ 建议本身会漂** ★ ⇒ ★**判据: 落表前把【建议默认值】的来源按 mtime 排序, 取最新那份; 且那份必须是【决策记录 JSON 的同源页】(★JSON 里的 options + PACKET 的建议表逐字对齐★)** ★
★★ ⇒ ★**回函工具 (mapper) 的定位是【把老板的一句话变成机器可判的落表指令】, 不是【建议的权威源】⇒ 它里面的 sugg 只能当【指针】** ★ ⇒ ★**⇒ L-59 与 L-34 / L-45 合看: 凡是「当依据用」的东西, 都要先问【它是不是最新那一份】** ★ ★

## ★L-60 · ★★【★反向用例的夹具不许依赖【真实状态】⇒ 夹具自己造出【要测的那个状态】★★】★★
★★**实测 (★2026-12-01 09:2x, main 本机实跑★)★**: `MECH/check_onepass_seat_caliber_decision.py` 的 RT-4 (★「OI-12 与 OI-14 只填一个 ⇒ T4 判红」★) 写的是「把 OI-12 填成路A」⇒ ★**隐含假设【真实决策记录里 OI-14 是空的】** ★ ⇒ 老板拍板后 OI-14 也填了 ⇒ 用例变成【两个都填】⇒ ★**T4 抓不到 ⇒ 用例自曝 rc=2 ⇒ ★★【真闸没事·夹具坏了】★★** ★
★★ ⇒ ★**修法 (★只改夹具·判据一字未动★)**: 用例自己显式把另一个字段清空 ⇒ ★**用例与真实状态解耦** ★ ⇒ ★**⇒ L-60 与 L-47 / L-49 合看: 假红不只来自【判据】, 也来自【夹具依赖了会变的现实】⇒ 修夹具不是放水, 是让用例测它该测的那条判据** ★ ★

## ★L-61 · ★★【★落表器把老板凭据跟【现状值】比 ⇒ 「换值」这条路被堵死 ⇒ 凭据必须比【本次实际要落的值】★★】★★
★★**实测 (★2026-12-01 09:4x, main 本机实跑★)★**: `state/land_v_values.py` 的 V-2 路径: `d.v2_model` 在 `model_req` 生效【之前】被赋成【真源现状型号】⇒ 老板凭据里的新型号跟它比必然不等 ⇒ ★**实测 `--v2-model TPD2EUSB30DRTR` + 凭据 `A3 = 1/arch=2/model=TPD2EUSB30DRTR` ⇒ rc=2「凭据里写的型号与本次落表实际用的对不上」** ★ ⇒ ★**更要命的是它自己打印的「写法」提示印的是【现状型号】⇒ 照提示写 = 写一份假凭据骗过闸** ★
★★ ⇒ ★**修法 (★修在产生点★)**: `d.v2_model` = 本次实际要用的型号 ⇒ ★**判据方向一字未动 (仍是不等就红)· 落表器 selftest 17/17 全过** ★
★★ ⇒ ★**⇒ 通用式: ★**凡是「凭据 / 授权」类判据, 比较对象必须是【这次动作实际要落的东西】, 不是【动作之前的状态】** ★ ⇒ ★★否则「合法落表」会被自己的护栏挡住, 而挡法还【教人写假凭据】★★ ★ ★
"""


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
    append_once(ONEPAGER, ONEPAGER_BLOCK, "追加-29 · 2026-12-01 09:19~10:0x")
    append_once(PAUSE, PAUSE_BLOCK, "§5 · ★★【2026-12-01 09:19~10:0x")
    append_once(LESSONS, LESSONS_BLOCK, "## ★L-59 ·")
    # round log
    if not os.path.exists(ROUNDLOG):
        with open(ROUNDLOG, "w", encoding="utf-8") as f:
            f.write("# ★★ROUND LOG · main (webchat 会话) · 2026-12-01 09:19~10:1x · 老板 A组②③④ 落表★★\n\n")
            f.write(ONEPAGER_BLOCK.split("## ★★【★追加块", 1)[-1])
            f.write("\n")
        print("★ 已建 %s" % ROUNDLOG)
    else:
        print("★ %s 已在盘" % ROUNDLOG)
    return 0


if __name__ == "__main__":
    sys.exit(main())
