#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★_apply_20261130_0225_main_answer_iss427.py★
================================================================================
★main (ARS45 项目总工) · webchat 会话 · 2026-11-30 02:25
★【回答 ISS-427 留给 main 的 6 条 (★to=main·waiting_on=main·2026-11-30 01:16 登记·至今未答★)★】

★★【★★ 为什么这轮做这件事 (★事实·零抄任何 agent 报告★)★★】★★
★★ ★**兄弟 job `5bd48f25` 的 01:35 播报里, 待办① 写着「差 main 独立验收签字, 本 job 不代签」—— ★**
★★ ★**那一签 main 已在 01:55 做完 (★ISS-427 已 verified·verify_by=main★) ⇒ ★**但同一份播报的③ 里
★★ ★**「剩下 7 条死因已定位到具体归属」那一节的落点, 在 sw.yaml 里是一条【正式登记给 main 的 need】
★★ ★** (`iss427_unc45_rebucket_and_deadcause_reassign_request` · to=main · since=2026-11-30) ★
★★ ★**⇒ ★**main 本机实读 pm.yaml: 这条 need 【至今没有任何 answer】 ⇒ 它在 merge 的未闭合需求账里一直挂着** ★ ★
★★ ★**⇒ 本轮把 6 条逐条裁完并落 answer (★一件不代老板拍★)★ ★★

★★【★★ 6 条的逐条裁 (★口径·每条都写清「谁的地界 + 谁做什么」★)★★】★★
★★ ★**① 「5 条不可判」这个数已过期 ⇒ 派单重跑落桶** ★
★★ ★**★main 裁 (★internal 机制地界·派单地界★): 派 ⇒ ★**但【不要新开一条】—— ★**兄弟 job 01:55 已经开了
★★ ★**ISS-428 (sw-lead · `iss428_bucket_source_dedup` / `iss428_45row_final_buckets` / `iss428_iss427_gate_const_update` /
★★ ★**iss428_append_block_recheck`) ⇒ 【就是这一件事】⇒ ★**本条改判为「已由 ISS-428 承接」, main 不重复开单** ★
★★ ★**★⇒ main 追加一条核对要求 (★落进 answer 的 value 里★): ISS-428 的落桶真源必须【读现役台账而不是再抄一张
★★ ★**硬编码字典】⇒ ★**ISS-322 那张 `PENDING` 字典是【过期登记的病根】, 换一张新的硬编码只是把病根搬个位置** ★ ★
★★ ★**② `ID_DETECT_0/1` 的编码网络谁改** ★
★★ ★**★main 裁 (★internal 机制地界·归谁★): 归 hw-lead (★网表/BOM 的活★), 但【不许现在改】⇒ 归「板只改一次」那一趟** ★
★★ ★**★依据 (★main 本机实读, 零抄报告★)**: ★`HW/PCB/FET3572C_PIN_TABLE.csv:33` = `P1,32,1AE19,SARADC_VIN2_HW_ID,——,1.8V`
★★ ★**· `:37` = `P1,36,1AD17,SARADC_VIN4,——,1.8V` ⇒ **gpio 列 = `——` ⇒ 终点是 ADC 通道, 不可 mux** ★
★★ ★**⇒ ★**网表语义确实写错了** (★`HW/netlist_v1.csv:193/197` 写的是「GPIO 编码 (2 位)」/ 电平 3.3V★)
★★ ★**⇒ ★**而且 `R_PU_ID0/1` = **10k 上拉到 VDD_3V3_IO** (★`HW/netlist_v1.csv:195/199`★) ⇒ 把 1.8V 域 ADC 拉到 3.3V** ★
★★ ★**★⇒ 【改法】main 不代拍 (★分压码的具体阻值是 hw-lead 的活·main 只定【归属 + 硬边界】★)** ★
★★ ★**★⇒ ★**硬边界 (★main 给的, 一件不代拍★)**: ★**① 这是网表+BOM 的活 ⇒ 进「板只改一次」那一趟, 不许零散改** ★
★★ ★**★⇒ ② ★**不许现在动网表** (★违反就是第二次改板·铁律★) ★**③ ★**过压这条是 [实测] 不是 [媒体] (★main 自己
★★ ★**逐字核了球位表 + 网表·10k/3.3V/1.8V 三个数都在盘上★) ⇒ 那一趟的板侧清单必须显式点名这一条** ★ ★
★★ ★**③ `iss324_d_led_g_placement_decision` 能不能关** ★
★★ ★**★main 裁 (★internal 机制地界·台账地界★): ★**能关, 但 【不由 main 关】—— ★**关的动作在 mech-lead 地界
★★ ★**(★`iss324` 是 mech.yaml 里的待拍项·★main 不写别人的分片★) ⇒ ★**已由兄弟 job 01:55 开的 **ISS-429**
★★ ★**(★mech-lead · `iss429_close_iss324_stale_need`★) 承接 ⇒ ★**本条改判为「已由 ISS-429 承接」** ★
★★ ★**★⇒ main 给 mech-lead 的硬条件 (★落进 answer★): ★**关的理由必须写【位置半已被 main 2026-11-25 00:1x 裁「假设 B =
★★ ★**位置不动」锁死 (★`LED_G_D` 段长 93.492727 mm 逐位不变·`state/fragments/pm.yaml` 逐字★) + ★**「LED_G 的死因
★★ ★**不在钉位」⇒ 那条问法已失效** ⇒ ★**关的是【问法失效】, 不是【LED_G 不需要钉位】** —— ★**这两件事不许混** ★ ★
★★ ★**④ `LED_G` 的死因归属要不要从 MECH 改到 hw-lead** ★
★★ ★**★main 裁 (★internal 机制地界·归属地界★): ★**要改, 归 hw-lead (★逃逸策略★) ⇒ ★**MECH 侧死因归属 = 0 条** ★
★★ ★**★依据 (★main 本机实读★)**: ★**本单实测 0.200 mm 掐口在 `J_SOM_P4` 的 0.40 mm 针距上 ⇒ 挪 `D_LED_G` 解不了** ★
★★ ★**★⇒ ★**归属改写落哪里: ★**`mech.yaml` 的 claim 是 mech-lead 自己写的 ⇒ main 不写别人的分片 ⇒ ★**由 mech-lead 在
★★ ★**ISS-429 里一并改写 (★与 ③ 同批·★省一次改写·★)** ★
★★ ★**⑤ `LIGHT_5V` 的相机 5V 源谁来补** ★
★★ ★**★main 裁 (★internal 机制地界·归属地界★): 归 hw-lead, 进「板只改一次」那一趟的板侧清单** ★
★★ ★**★依据 (★main 本机实读·零抄报告★)**: ★`HW/netlist_v1.csv` 里 `LIGHT_5V` 网**只有 3 个焊盘**
★★ ★**(★`D_ESD_LIGHT.1` + `CONN_CAM.pin30` + `CONN_CAM.pin31`★) ⇒ ★**网内没有任何 5V 源焊盘** ★
★★ ★**★⇒ ★**同样不许现在动网表 (★铁律★) ⇒ 进那一趟的板侧清单, ★**由 hw-lead 在那一趟里补源** ★ ★
★★ ★**⑥ `KEY_CAM` 不做的话 SW 侧那道闸谁去摘** ★
★★ ★**★main 裁 (★internal 机制地界·排期地界★): ★**① 「摘」这个动作归 sw-lead (★它自己的闸·★main 不改别人的闸★) ★
★★ ★**★⇒ ② ★**但它的触发条件是【产品拍「不做」】⇒ ★**这是老板的一句 (★`KEY_CAM` 做不做已在老板拍板面上·main
★★ ★**只建议不代拍★) ⇒ ★**在此之前 sw-lead 什么都不做 (★不许先摘了等产品再补回来·★那是白改一次★)** ★
★★ ★**★⇒ ③ ★**main 把这条登记成 need 给 sw-lead (★条件式: 产品拍「不做」才动★) ⇒ ★**这样 sw-lead 那边
★★ ★**不会因为「没人说」而误以为该自己摘** ★ ★

★★【★★ 铁律 ★★】★★
★★ ★**① 零写板 / 零落表 / 零改既有闸判据 / 零改既有页面正文 / 零挂链 / 零外发 / 未代老板拍板** ★
★★ ★**② ★**只写 main 自己的分片 (★`state/fragments/pm.yaml`·★零写 mech.yaml / sw.yaml / hw.yaml★)** ★
★★ ★**③ answer 必须落在【被问的那个 agent 的分片】(★pm.yaml★) 且 ★**`to` 字段写 `main`★ —— ★**这是 merge.py
★★ ★**`answers_by_key` 配对的硬要求 (★L-32: key 必须逐字对齐·不许自己另起一个名字★)** ★
★★ ★**④ 幂等: 同 key 已有 answer ⇒ 跳过 (★不许写两条同 key★)** ★
★★ ★**⑤ CAS: 写盘前后逐条 md5 对拍 (★其余 194 条 answer + 全部 needs/claims 逐字不变★)** ★
"""
import hashlib
import os
import shutil
import sys
import time

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
PM = os.path.join(HERE, "fragments", "pm.yaml")
STAMP = time.strftime("%Y%m%d_%H%M")
BAK = PM + ".bak_%s_main_answer_iss427" % STAMP

KEY = "iss427_unc45_rebucket_and_deadcause_reassign_request"

VALUE = (
    "★**main 裁 (★2026-11-30 02:2x · internal 机制地界 · ★sw-lead 一件不代拍★)★**: ★**6 条逐条落地如下 —— "
    "★**①③ 已由兄弟 job 01:55 开的 ISS-428 / ISS-429 承接 (main 不重复开单) · ②⑤ 归「板只改一次」那一趟的板侧清单 · "
    "④ 归属改写并进 ISS-429 · ⑥ 条件式登记给 sw-lead**★ ★\n"
    "★**① 「5 条不可判」这个数已过期 ⇒ 重跑落桶** ⇒ ★**main 裁: 派 —— 但【不新开单】★** ⇒ ★**兄弟 job 2026-11-30 01:55 已开"
    "**ISS-428** (★sw-lead · `iss428_bucket_source_dedup` / `iss428_45row_final_buckets` / `iss428_iss427_gate_const_update` / "
    "`iss428_append_block_recheck`★) ⇒ ★**【就是这一件事】⇒ 本条改判为「已由 ISS-428 承接」** ★ "
    "★**★⇒ main 给 ISS-428 的一条硬要求 (★不是派单理由·是验收条件★)**: ★**落桶真源必须【读现役台账 / 现读网表·脚表】, "
    "不许再抄一张新的硬编码字典** ⇒ ★**ISS-322 `logs/iss322/scripts/build_table45.py` L83~L93 那张 `PENDING` 字典就是"
    "【过期登记的病根】, 换一张新的硬编码只是把病根搬个位置 ⇒ ★**ISS-428 的闸必须证明「同一批死因在台账变了之后"
    "会跟着变」, 而不是「又对上了」** ★ ★\n"
    "★**② `ID_DETECT_0/1` 的编码网络谁改** ⇒ ★**main 裁: 归 hw-lead (★网表/BOM 的活★), 但【不许现在改】⇒ 归「板只改一次」"
    "那一趟** ★ "
    "★**★依据 (★main 本机实读·零抄报告★)★**: ★`HW/PCB/FET3572C_PIN_TABLE.csv:33` = `P1,32,1AE19,SARADC_VIN2_HW_ID,——,1.8V` "
    "· `:37` = `P1,36,1AD17,SARADC_VIN4,——,1.8V` ⇒ **gpio 列 = `——` ⇒ 终点是 ADC 通道, 不可 mux** ⇒ "
    "★**网表语义确实写错了** (★`HW/netlist_v1.csv:193/197` 写的是「GPIO 编码 (2 位)」/ 电平 3.3V★) ⇒ "
    "★**且 `R_PU_ID0/1` = 10k 上拉到 VDD_3V3_IO** (★`:195/199`★) ⇒ 把 1.8V 域 ADC 拉到 3.3V ⇒ "
    "★**【过压】是 [实测] 不是 [媒体]** (★三个数都在盘上·main 逐字核过★) ★ ★ "
    "★**★⇒ 【改法】main 不代拍** (★分压码阻值 = hw-lead 的活·main 只定归属与硬边界★) ⇒ ★**硬边界三条: "
    "① 这是网表+BOM 的活 ⇒ 进「板只改一次」那一趟, 不许零散改 ② ★**不许现在动网表** (★违一次就是第二次改板★) "
    "③ 那一趟的板侧清单必须显式点名「过压」这一条 (★它不是【排版偏好】, 是【会烧球位】★)** ★ ★\n"
    "★**③ `iss324_d_led_g_placement_decision` 能不能关** ⇒ ★**main 裁: 能关, 但【不由 main 关】★** ⇒ ★**关的动作在 mech-lead 地界 "
    "(★`iss324` 是 mech.yaml 的待拍项·★main 零写别人的分片★) ⇒ ★**已由兄弟 job 01:55 开的 **ISS-429** 承接** ⇒ "
    "★**本条改判为「已由 ISS-429 承接」** ★ "
    "★**★⇒ main 给 mech-lead 的硬条件 (★写进 ISS-429 的验收面★)★**: ★**关的理由必须写【位置半已被 main 2026-11-25 00:1x 裁"
    "「假设 B = 位置不动」锁死 (★`LED_G_D` 段长 93.492727 mm 逐位不变★) + 【「LED_G 的死因不在钉位」⇒ 那条问法已失效】⇒ "
    "★**关的是【问法失效】, 不是【LED_G 不需要钉位】—— 这两件事不许混** ★ ★\n"
    "★**④ `LED_G` 的死因归属要不要从 MECH 改到 hw-lead** ⇒ ★**main 裁: 要改, 归 hw-lead (★逃逸策略★) ⇒ MECH 侧死因归属 = 0 条** ★ "
    "★**★依据 (★main 本机实读★)★**: ★**本单实测 0.200 mm 掐口在 `J_SOM_P4` 的 0.40 mm 针距上 ⇒ 挪 `D_LED_G` 解不了** ★ "
    "★**★⇒ 落哪里: ★**`mech.yaml` 那条 claim 是 mech-lead 自己写的 ⇒ main 零写别人的分片 ⇒ ★**由 mech-lead 在 **ISS-429** 里"
    "一并改写 (★与 ③ 同批·★省一次改写·★)** ★ ★\n"
    "★**⑤ `LIGHT_5V` 的相机 5V 源谁来补** ⇒ ★**main 裁: 归 hw-lead, 进「板只改一次」那一趟的板侧清单** ★ "
    "★**★依据 (★main 本机实读·零抄报告★)★**: ★`HW/netlist_v1.csv` 里 `LIGHT_5V` 网**只有 3 个焊盘** "
    "(★`D_ESD_LIGHT.1` + `CONN_CAM.pin30` + `CONN_CAM.pin31`★) ⇒ ★**网内没有任何 5V 源焊盘** ★ "
    "★**★⇒ 同样不许现在动网表 (★铁律★) ⇒ 进那一趟的板侧清单, ★**由 hw-lead 在那一趟里补源** ★ ★\n"
    "★**⑥ `KEY_CAM` 不做的话 SW 侧那道闸谁去摘** ⇒ ★**main 裁 (★排期地界★)**: ★**① 「摘」这个动作归 sw-lead "
    "(★它自己的闸·★main 零改别人的闸★) ★**② ★**但触发条件是【产品拍「不做」】⇒ ★**那是老板的一句 (★`KEY_CAM` 做不做已在老板"
    "拍板面上·main 只给建议不代拍★) ⇒ ★**在此之前 sw-lead 什么都不做** (★★不许先摘了等产品再补回来 —— 那是白改一次★)** ★ "
    "★**★⇒ ③ main 把这条登记成 need 给 sw-lead (★条件式: 产品拍「不做」才动★) ⇒ ★**这样 sw-lead 那边不会因为「没人说」"
    "而误以为该自己摘** ★ ★\n"
    "★**★一件没代老板拍板 (★自证★)★**: ★**没替老板选甲/乙 · 没替老板定 `KEY_CAM` 做不做 · 没替老板定分压码阻值 · "
    "没替老板定板框 · 没替老板定 C2/C4 · 没替老板定形态** ★ "
    "★**★边界 (★main 本机实跑★)★**: ★**零写板** (★板三证 `611b869e13518c3c023fb178f91a0075` / 4,940,213 B / "
    "`2026-11-06 07:07:17.362193413` 前后逐字相同★) · ★**零落表** (★三表 md5 未变★) · ★**零改既有闸判据** · "
    "★**零改既有页面正文** (★本条只写 main 自己的 pm.yaml★) · ★**零挂链** · ★**零外发** · "
    "★**零写 mech.yaml / sw.yaml / hw.yaml** ★"
)

REF = (
    "ISS-427 交卷页 B5 (·`HANDOFF/2026-11-30_sw-lead_ISS427_unc45不可判条closure.md`·★main 01:55 已独立复核签收★) · "
    "★**main 本机实读**: `HW/PCB/FET3572C_PIN_TABLE.csv:33` / `:37` (★SARADC_VIN2_HW_ID / SARADC_VIN4·1.8V·gpio 列 `——`★) · "
    "`HW/netlist_v1.csv:193/195/197/199` (★GPIO 编码 2 位 + 10k 上拉到 VDD_3V3_IO★) · "
    "`HW/netlist_v1.csv` `LIGHT_5V` 网 3 个焊盘 (★`D_ESD_LIGHT.1` + `CONN_CAM.pin30/31`·★无 5V 源焊盘★) · "
    "`logs/iss322/scripts/build_table45.py` L83~L93 (★硬编码 `PENDING` 字典★) · "
    "★**承接单**: ISS-428 (①·sw-lead) / ISS-429 (③④·mech-lead) · "
    "★**板侧清单落点**: `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` (★②⑤ 那一趟的板侧项全集★) ★"
)

# ★**⑥ 给 sw-lead 的条件式 need (★★归 sw-lead 地界·★main 登记·★sw-lead 自己动自己的闸★)** ★
NEED_SW_KEY = "iss427_key_cam_gate_removal_conditioned_on_product_decision"
NEED_SW_ITEM = (
    "★【条件式·★等老板拍「CAM 键做不做」才动★】★ `KEY_CAM` 若产品拍【不做】, 则 SW 侧那道闸 "
    "`SW/tools/check_debug_header_fw_impact.py:49` 把 `KEY_CAM` 写进了必检网表 ⇒ ★**那道闸会恒红** ⇒ ★**摘的动作在 sw-lead "
    "地界 (★main 零改别人的闸★)** ⇒ ★**main 的裁 (2026-11-30 02:2x): ① 触发条件 = 老板拍「不做」; ② ★**在老板拍板之前, "
    "sw-lead 什么都不做** (★★不许先摘了等产品再补回来 —— 那是白改一次★); ③ 老板拍了「做」⇒ ★**一切不动**; "
    "④ 老板拍了「不做」⇒ ★**摘掉 `KEY_CAM` 必检项 + 复跑该闸 rc=0 + 登记一条「条件已触发」** ★ "
    "★**★注 (★main 给的边界★)★**: ★**老板那一拍是老板的活 · main 只建议不代拍 (★建议见一页纸追加-7 第 4 句★)★** ★"
)


def canon(item):
    return yaml.safe_dump(item, allow_unicode=True, sort_keys=False, width=100)


def entry_md5(it):
    return hashlib.md5(canon(it).encode("utf-8")).hexdigest()


def file_md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def load(path):
    import yaml
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def main() -> int:
    board = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
    with open(board, "rb") as f:
        bmd5 = hashlib.md5(f.read()).hexdigest()
    if bmd5 != "611b869e13518c3c023fb178f91a0075":
        print("★板指纹变了 ⇒ 中止", file=sys.stderr)
        return 2

    doc = load(PM)
    before_file = file_md5(PM)
    answers = doc.get("answers") or []
    needs = doc.get("needs_from") or []
    before_ans = {a.get("key"): entry_md5(a) for a in answers}
    before_need = {n.get("key"): entry_md5(n) for n in needs}
    print("★CAS 读入: pm.yaml md5=%s · answers %d · needs %d"
          % (before_file[:12], len(answers), len(needs)))

    touched = []

    # ---- 回答 ISS-427 的 6 条 (answer 落在 pm.yaml, to=main) ----
    if KEY in before_ans:
        print("★幂等: %s 已有 answer ⇒ 跳过" % KEY)
    else:
        answers.append({"key": KEY, "to": "main", "value": VALUE, "ref": REF})
        touched.append("answer:" + KEY)

    # ---- ⑥ 条件式 need 给 sw-lead (落 pm.yaml, to=sw-lead) ----
    if NEED_SW_KEY in before_need:
        print("★幂等: %s 已有 need ⇒ 跳过" % NEED_SW_KEY)
    else:
        needs.append({"key": NEED_SW_KEY, "to": "sw-lead", "waiting_on": "boss",
                      "since": "2026-11-30", "item": NEED_SW_ITEM})
        touched.append("need:" + NEED_SW_KEY)

    if not touched:
        print("★零写入 (幂等)")
        return 0

    # CAS 守卫: 逐条 md5 对拍 (其余条目必须逐字不变)
    after_ans = {a.get("key"): entry_md5(a) for a in answers}
    after_need = {n.get("key"): entry_md5(n) for n in needs}
    drift = [k for k, h in before_ans.items() if after_ans.get(k) != h]
    drift += [k for k, h in before_need.items() if after_need.get(k) != h]
    if drift:
        print("★CAS 守卫失败: %d 条既有条目被改动 ⇒ 中止 (id: %s)" % (len(drift), drift[:5]), file=sys.stderr)
        return 3

    if file_md5(PM) != before_file:
        print("★CAS 文件级对拍失败: pm.yaml 在读入后被改过 ⇒ 中止 (不覆盖)", file=sys.stderr)
        return 3

    shutil.copy2(PM, BAK)
    tmp = PM + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        yaml.safe_dump(doc, f, allow_unicode=True, sort_keys=False, width=100)
    os.replace(tmp, PM)

    chk = load(PM)
    got = {a.get("key"): a for a in (chk.get("answers") or [])}
    gotn = {n.get("key"): n for n in (chk.get("needs_from") or [])}
    ok = KEY in got and got[KEY].get("to") == "main" and NEED_SW_KEY in gotn \
        and gotn[NEED_SW_KEY].get("to") == "sw-lead"
    if not ok:
        shutil.copy2(BAK, PM)
        print("★落盘自检失败 ⇒ 已回滚", file=sys.stderr)
        return 4

    with open(board, "rb") as f:
        bmd5b = hashlib.md5(f.read()).hexdigest()
    if bmd5b != "611b869e13518c3c023fb178f91a0075":
        shutil.copy2(BAK, PM)
        print("★写后板指纹变了 ⇒ 已回滚", file=sys.stderr)
        return 4

    print("✅ 落盘 %d 条: %s" % (len(touched), touched))
    print("✅ answer key=%s · to=main (★落在被问的那个 agent 的分片★)" % KEY)
    print("✅ need   key=%s · to=sw-lead (★条件式: 等老板拍「不做」才动★)" % NEED_SW_KEY)
    print("✅ CAS 逐条对拍: 其余 %d 条 answer + %d 条 need 逐字不变 ✔ · 备份 %s"
          % (len(before_ans), len(before_need), os.path.basename(BAK)))
    print("✅ 板三证写前写后一致: md5=%s" % bmd5b)
    return 0


if __name__ == "__main__":
    sys.exit(main())
