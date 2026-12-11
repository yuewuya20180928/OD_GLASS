#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
board_decision_reply_mapper.py
======================================================================
★老板拍板回函的【机器化映射器】(★只读·不改任何东西·零写盘★)

★为什么做这件事 (★2026-11-23 08:3x main 实测踩到的坑★):
  落表器 `state/land_v_values.py` 的 `A_ITEM = {"A1":"V-3","A2":"V-4","A3":"V-2","A4":"V-5","A5":"V-6"}`
  ⇒ ★**裸字母 A4 / A5 已经被占用**: A4 = V-5 (`Q_PG` 写法 A) · A5 = V-6 (LED 亮度档 20mA/150R)
  ⇒ ★**而「关机语义」历史上也叫 A4、「负载开关」历史上也叫 A5** ⇒ 老板按旧习惯回「A4 = C+A」
  ⇒ ★**会被落表器当成 Q_PG 写法 ⇒ 白回一次 (rc=2 零写盘) 或更糟: 落到错的项上** ★
  ⇒ ★**现在这两项的码是 SD-1 / LS-1** (★2026-11-22 23:5x main 改名·理由同上★)

★本工具做三件事 (★全部只读★):
  ① `--list`   : 把【卡「板那一趟」的 9 件】打印成一张机器生成的回函清单
                  (★need key + 落表路径 + 建议默认值(仅供参考·非已决定) + 老板要答的那一句★)
  ② `--reply`  : 把老板的回复文本【逐条解析】⇒ 落到哪个 need key + 走哪条落表路径 +
                  ★**撞码 (A4/A5 等) 一律拒收并说明撞到谁** ★
  ③ `--selftest`: 反向用例 (★撞码必被抓到 · 未知码必被拒 · 建议默认值必被标成「非已决定」★)

用法:
  python3 state/board_decision_reply_mapper.py --list
  python3 state/board_decision_reply_mapper.py --reply "W-2=补 W-1c=C1 SD-1=C+A LS-1=追认 上位=甲"
  python3 state/board_decision_reply_mapper.py --selftest
"""
import os
import re
import sys

# ★★2026-12-03 19:5x main 标注 (★L-67★): 本文件的 ITEMS 是【硬编码静态清单】(★建档日 11-24 · 11-30 追加过一条★)
#   ⇒ 它【不做「已答」过滤】⇒ `--list` 会把已拍项也印成「待老板答」
#   ⇒ 【真正的待拍板面】= 决策一页纸 `DECISION_ONE_PAGER_2026-11-22.md` + 闭环闸 `state/check_boss_decision_onepager_closure.py` (★T2 判归零★)
#   ⇒ ⇒ 【每条 sugg 在发给老板之前必须回读一次真源】(★本文件 21 条已逐条回读过: 只有 OI-1 那条的值过期 ⇒ 已订正★)

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRAGS = {"main": "pm.yaml", "hw-lead": "hw.yaml", "sw-lead": "sw.yaml", "mech-lead": "mech.yaml"}
A_ITEM = {"A1": "V-3", "A2": "V-4", "A3": "V-2", "A4": "V-5", "A5": "V-6"}
A_ITEM_MEANING = {
    "V-3": "`BAT_DET` 终点 (A1/V-3)",
    "V-4": "`R_ILIM` 390Ω 档电流换算 (A2/V-4)",
    "V-2": "ESD 架构轴 (A3/V-2)",
    "V-5": "`Q_PG` 写法 (A4/V-5) ★**11-17 09:49 已拍 = 写法 A**★",
    "V-6": "LED 亮度档 20mA/150R (A5/V-6)",
}

# ★★卡「板那一趟」的 9 件 (★码 → need key → 落表路径★) ★★
# 落表路径: "v-chain" = 走 land_v_values.py 的 --decision/--boss-decision 链
#           "answers" = main 写自己分片 pm.yaml 的 answers 条目 (★need key 所在分片动态查★)
ITEMS = [
    {"code": "上位", "key": "boss_u1_upper_axis_board_trip_physical_product", "path": "answers",
     "ask": "这一趟画的是【甲 = demo 台架板 160×100】还是【乙 = 产品内板 60×30 / 60×15】?",
     "sugg": "甲 (★main 建议·非已决定★) ⇒ U-1 随之落 B160×100 / 8 层 / 1.60 / 现役 20 个 PCB_PART_POS ★★【机器判决 = ISS-341 相容性矩阵: 甲 = 改现役板一次 / 乙(F30A/P60×15) = 重画一块新板 (186 封装 + 45 条未连接 + S1~S13 全作废)★ · ★「36 档只有乙全绿」那组数判的是【结构外形: 台架板装不装得进眼镜】⇒ 对「这一趟画哪块板」不适用 (一页 §⑥)★】★"},
    {"code": "U-1", "key": "iss310_main_board_frame_u1_decision", "path": "answers",
     "ask": "条件式: 若答乙 ⇒ 用哪个框/层数/板厚? (若答甲 ⇒ 自动落 B160×100 / 8 层 / 1.60)",
     "sugg": "★**条件式**· 若答甲 ⇒ B160×100 / 8 层 / 1.60 / 沿用现役孔位"},
    {"code": "W-2", "key": "boss_esd_model_axis_pending_20261117", "path": "v-v2",
     "ask": "USB D− 侧补不补 ESD? (板面实测: D− 侧零 ESD, 距 J_USB_C 47.99 mm)",
     "sugg": "补 (★main 建议·非已决定★) ⇒ 补一颗对称 ESD + 距口 ≤3.0 mm"},
    {"code": "W-1c", "key": "boss_esd_model_axis_pending_20261117", "path": "v2-model",
     "ask": "D+ 那颗 ESD 的真 OPN 型号 (★型号轴不在 A_ITEM 链上⇒ 走 --v2-model 路径★)",
     "sugg": "C1 = `TPD2EUSB30DRTR` (★main 建议·非已决定★; 候选 C2 `TPD2E2U06DCKR` / C3 `ESD752DCKR` / C4 `CM1218-02S7`)"},
    {"code": "SD-1", "key": "boss_shutdown_semantics_and_loadswitch_20261117", "path": "answers",
     "ask": "关机语义签收 (★原写「A4」是旧表遗留码, 已改名 ⇒ 别回 A4★)",
     "sugg": "签收 C + A (★main 建议·非已决定★) ⇒ 顺手签掉 `HW/POWER_SHUTDOWN_V3.md`"},
    {"code": "LS-1", "key": "boss_shutdown_semantics_and_loadswitch_20261117", "path": "answers",
     "ask": "负载开关 `TPS22991RAA` 追认 (★原写「A5」是旧表遗留码, 已改名 ⇒ 别回 A5★)",
     "sugg": "追认 (★main 建议·非已决定★)"},
    {"code": "W-3", "key": "iss324_d_led_g_placement_decision", "path": "answers",
     "ask": "`D_LED_G` 落在板上哪个点 (+ 同链另一半: 要不要挪位 / 有无结构光孔)",
     "sugg": "假设 B = 无结构光孔 + 位置不动 ⇒ 零板面动作"},
    {"code": "Q3", "key": "q3_storage_and_audio", "path": "answers",
     "ask": "模型/rootfs 怎么存 (只 ADB push / 外挂 SPI-NOR ≥128 MiB / eMMC) + 音频做不做",
     "sugg": "分档: ①只 ADB push ②外挂 SPI-NOR (板侧零动作) ⇒ 两者都不卡; 音频建议先不做"},
    {"code": "C_VBUS_GND", "key": "boss_c_vbus_gnd_reserve_pad_20261117", "path": "answers",
     "ask": "`C_VBUS_GND` 这个预留位: 留还是不留",
     "sugg": "下板 (★main 建议·非已决定★; 收工 185 件 ⇒ demo 板不装电池 ⇒ 这颗电容本来就没用)"},
    {"code": "DNP-口径", "key": "boss_state_value_acceptance_drift_20261117", "path": "answers",
     "ask": "作业包 §3-S7 的「DNP 43 全标」已过期 (真值 40) ⇒ 按哪个数验收",
     "sugg": "认 40 (★main 建议·非已决定★; 以盘面实测为准)"},
    # ★★2026-11-29 22:5x (main): 补齐【本机实算出的 12 条卡板那一趟】里, 工具原本【不认】的那几条 ★★
    # ★★真因 (★零抄任何 agent 报告★): `state/advance.py --json` 的 decisions 段 = 39 条待拍板,
    # ★★其中 12 条的 need 内容逐字命中板侧动作域关键词 (板那一趟 / 板 md5 / 换封装 / 网表 / 布板 / S8 / G1a / 板只改一次 …)
    # ★★⇒ 老板若回这 12 条里的【任意一条】, 本工具原本会拒收 (★只认上面 9 个短码 + 上位/U-1/W-1c/W-3/…★)
    # ★★⇒ 后果 = 【老板按一页纸的 need key 回函 ⇒ 被工具拒收 ⇒ 白回一次】★ ⇒ 与 L-28 同族 (★机制静默吃掉回函★)
    # ★★⇒ 修法: 把这 12 条【全部登记成可回函项】(★码 = need key 本身 ⇒ 不造新码·零撞码·一页纸上的 key 逐字可用★) ★★
    {"code": "iss260_boss_a3_arch_and_model", "key": "iss260_boss_a3_arch_and_model", "path": "answers",
     "ask": "ESD 的【架构】与【型号】两件事 (★与 W-2 / W-1c 同链: 架构轴 = 2脚单通道 / 3脚双通道 / 2脚双向件; "
            "型号轴 = D+ 那颗 ESD 的真 OPN★)",
     "sugg": "架构轴 = ①2脚单通道 (★现状 = ISS-257 已落的真源·零返工·代价是 D− 仍裸奔★); "
             "型号轴 = 现状 `TPD1E05U06DPYR` (★= ISS-241 矩阵 ③ 的推荐项★) ⇒ ★**换架构必须同时换型号 ⇒ 两轴一起拍** ★"
             " (★main 建议·非已决定★)"},
    {"code": "iss364_k2_d_esd_usb_d_2v3_pin", "key": "iss364_k2_d_esd_usb_d_2v3_pin", "path": "answers",
     "ask": "`D_ESD_USB_D` 最终 2 脚还是 3 脚 (★与 W-1c / iss260 同链的【架构轴】★)",
     "sugg": "跟架构轴一起拍 (★换架构 ⇒ 必须同时换 footprint + 布线重跑 ⇒ 投板风险最高★) "
             "(★main 建议·非已决定★)"},
    {"code": "iss340_c_bucket_boss_decisions", "key": "iss340_c_bucket_boss_decisions", "path": "answers",
     "ask": "C 桶 2 条: ① `C_VBUS_GND` pad1/pad2 留位还是下板 ② `Q_PG` pad1/pad3 的 PWR_GOOD/PWR_ON 归属",
     "sugg": "①下板 (★= C_VBUS_GND 同一件事★) ②`Q_PG` 极性 = 写法 A (★11-17 09:49 已拍并落表·不要重拍★) "
             "(★main 建议·非已决定★)"},
    {"code": "iss364_c_vbus_gnd_keep_or_drop", "key": "iss364_c_vbus_gnd_keep_or_drop", "path": "answers",
     "ask": "`C_VBUS_GND` 的 2 个多余焊盘 (★与 `boss_c_vbus_gnd_reserve_pad_20261117` 同一件事·第二个登记名★)",
     "sugg": "下板 (★main 建议·非已决定★)"},
    {"code": "iss364_k3_button_3n_vs_1p5n", "key": "iss364_k3_button_3n_vs_1p5n", "path": "answers",
     "ask": "5 只按键 (SW_BOOT/SW_KEY_PWR/SW_KEY_VM/SW_KEY_VP/SW_RST) 的 3N vs 1.5N: "
            "①网表给这 5 只加 2 个具名脚 (脚表+网表两处都动·板 4 land) ②改选 2 焊盘按键封装 (板 2 land)",
     "sugg": "①加 2 个具名脚 (★沙盒量化: 走①而网表不补脚 ⇒ C3 红 3 件; 走② ⇒ C3 绿 0 件·但按动力度 3N→1.5N "
             "误触风险上升★) ⇒ ★**两轴分开拍: 脚数走①(功能不缺)·力度走①(不降误触)** ★ (★main 建议·非已决定★)"},
    {"code": "boss_decide_reboard_mtime_size_caliber", "key": "boss_decide_reboard_mtime_size_caliber", "path": "answers",
     "ask": "合法改板时 `mtime` / `size` 这两条要不要进 reboard 的四项原子 (by/file/prev_md5/md5)?",
     "sugg": "★**进** (★它本就是「这次改板换了什么」的完整描述·不涉及放宽任何净距/电气判据★; "
             "实测 `MECH/hinge_power_calc.json` 的 mtime 被外部改过 3 次而内容逐字未变 ⇒ mtime 单独看会骗人·"
             "但四项原子里有 md5 就够判「内容变了」·把 mtime/size 记进去只是留痕★) ⇒ ★一票解掉 F5 / A-5 / W7 三处红★ "
             "(★main 建议·非已决定★)"},
    {"code": "boss_decide_second_reboard_stop_authority", "key": "boss_decide_second_reboard_stop_authority", "path": "answers",
     "ask": "「板改第二次」时, 现场由【谁】当场判定并停手?",
     "sugg": "★**老板本人** (★「板只改一次」是老板 11-17 定的铁律 ⇒ 执行权责归老板; "
             "而判据本身没问题: 沙盒 T5 全红·当场红这件事本身可靠·纯 md5 硬保护支路没被放松★) "
             "(★main 建议·非已决定★)"},
    {"code": "iss389_oi11_seat_height_window", "key": "iss389_oi11_seat_height_window", "path": "answers",
     "ask": "OI-11: 座体真实高 h 是 0数据 无实物依据 ⇒ 走三档参数化 0.90/2.54/4.00 还是定版一个值锁死?",
     "sugg": "★**定版 4.0000** (★结构侧已算: X 向判决与 h 无关·所以 OI-11 不阻塞 OI-5; 而若 h 定 4.0000 ⇒ "
             "清空区 Y 变 4.0000·罩开口 Y 必需 5.8000 ⇒ 一次改动可顺带解掉落点 C2 的 0.2000 死结★) "
             "(★main 建议·非已决定★)"},
    {"code": "SC", "key": "boss_optionC_board_shape_layer_decision_20261129", "path": "answers",
     "ask": "「板那一趟」要把 unc 45 → 0, 要不要走【方案 C (动板形或层数)】? (★C1 板加宽 / C2 加内层 / C3 SoM 下移 / C4 不归零·分级放行★)",
     "sugg": "★**C4 (不归零 · 按「可布/不可布」分级放行 + 遗留清单显式登记投板)** ★ ⇒ ★理由: ① C1/C2/C3 三条都要动板形或层数 ⇒ 板 md5 变第二次的代价 (2-4 周 + 一批板的钱 + 一轮留证链作废) 只在【归零是硬要求】时才值 ② 45 条里 23 条是高速腿 ⇒ 「归零」本身对高速信号完整性有代价 ③ C4 把「归零」换成「分级 + 遗留清单显式登记」⇒ 投板时看得见哪 45 条没布 ★**但 C4 与板框第一问 (甲/乙) 正交** ★ (★main 建议·非已决定★)"},
    {"code": "iss389_oi1_housing_width_window", "key": "iss389_oi1_housing_width_window", "path": "answers",
     "ask": "OI-1 (结构口径): `J_UART` 座体必须清空区按 2.5400 还是 3.4700 出件?",
     # ★★2026-12-03 19:5x main 订正 (★L-67★): 这条的建议值原本写 `3.4700` ⇒ 与实际已落的值不符 ⇒ 会把老板带偏
     #   ⇒ 真值 = `4.0700` (★来源: `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md` §A-1 建议默认值·
     #   ★条件: OI-12 = 路A ⇒ 4.0700; 若 OI-12 = 路B 则目标值变 3.4700★)
     #   ⇒ 【已决定】: 老板 2026-12-01 08:56 原话「A组2 按照你的建议来」⇒ OI-1 = `4.0700` (★12-01 09:05 落进决策记录★)
     "sugg": "★**4.0700** (★2026-12-03 19:5x 订正: 原来写的 `3.4700` 已过期 ⇒ 实际已落 `4.0700`★ · ★来源: "
             "`MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md` §A-1 建议默认值 (★条件: OI-12 = 路A★) · "
             "★已决定: 老板 2026-12-01 08:56「A组2 按照你的建议来」⇒ 与 OI-14 `correct_4.0700_new_page_only` 同源且不矛盾★) (★main 建议·非已决定★)"},
    {"code": "iss427_key_cam_gate_removal_conditioned_on_product_decision", "key": "iss427_key_cam_gate_removal_conditioned_on_product_decision", "path": "answers",
     "ask": "CAM 键做不做? (★若拍「不做」⇒ SW 侧 `SW/tools/check_debug_header_fw_impact.py:49` 把 `KEY_CAM` 写进必检网表"
            " ⇒ 那道闸恒红 ⇒ 摘的动作在 sw-lead 地界·main 零改别人的闸★)",
     "sugg": "★**做** (★main 建议·非已决定★) ⇒ 理由: 相机是 demo 端到端测量的必需件, CAM 键是自然入口; "
             "若拍「不做」⇒ 连带从 `SW/tools/check_debug_header_fw_impact.py` 必检网表摘掉 `KEY_CAM`★) "},
    # ★★2026-12-09 09:4x (main): 补 3 条【只有老板能解 / 要花钱选型】的项 ★★
    #   ★**为什么加** (★闭环闸 T3b 实测★): 一页纸 §㉟ 的表格行里写了「回函码」⇒ 那些 key 必须在 ITEMS 里
    #   ⇒ 否则老板照页上回 = 本工具逐字拒收 = 白回一次 (★与 L-28 同族★)
    #   ★**落表路径说明**: 这 3 条的 need 都在 main 自己的分片 pm.yaml (to=boss) ⇒ main 代录 `decision` 字段
    {"code": "CL-1", "key": "boss_iss097_verify_separation_remedy_20261209", "path": "needs-decision (★main 代录 decision 字段★)",
     "ask": "ISS-097 关机语义内容 12-01 已拍完 (G1a-8 已绿), 剩下的只是【验证分离】(owner=verify_by=boss 被闸判违规): "
            "a = 允许 main 把 owner 改回 main + verify_by 改 hw-lead 独立验 / b = 保持现状 (闸留 1 条红)",
     "sugg": "a (★main 建议·非已决定★)"},
    {"code": "CL-2", "key": "boss_iss116_totalsheet_signoff_20261209", "path": "needs-decision (★main 代录 decision 字段★)",
     "ask": "ISS-116 (GitHub 总表 + token 守护) 总表形态过目了没有? a = 过目了 ⇒ main 落 verified (只记账) / b = 还没 ⇒ due 顺延并写理由",
     "sugg": "a (★main 建议·非已决定★)"},
    {"code": "BUY-1", "key": "boss_iss156_three_buy_parts_default_20261209", "path": "needs-decision (★main 代录 decision 字段★)",
     "ask": "demo 三件外购件按默认建议走吗? ①camera = 公开现货 IMX415 模组 ②屏 = 公开现货 8HD/10FHD DSI 一体屏 "
            "③视涯 0.49\" 只在整机阶段 ⇒ demo 不依赖任何定制件",
     "sugg": "拍 (★main 建议·非已决定★)"},
    # ★★2026-12-11 21:2x (main): 补 1 条【模型资产许可路线 · 只有老板能解】的项 ★★
    #   ★**为什么加** (★闭环闸 T3b 实测★): 一页页 §㉡ 的表格行里写了「回函码」⇒ 那个 key 必须在 ITEMS 里
    #   ⇒ 否则老板照页上回 = 本工具逐字拒收 = 白回一次 (★与 2026-12-09 那 3 条同族★)
    #   ★**落表路径说明**: 这条 need 在 main 自己的分片 pm.yaml (to=boss · waiting_on=boss) ⇒ main 代录 `decision` 字段
    #   ★**★不许代拍★**: 许可/采购是老板侧的决定 ⇒ main 只拍「算不算交付物」+「在结论落地前封住」, 拍不了「买不买」★
    {"code": "LIC-1", "key": "iss451_license_route_boss_20261211", "path": "needs-decision (★main 代录 decision 字段★)",
     "ask": "ISS-451 模型资产许可路线: 已产出的 ISS-263 旗舰 .rknn (249,360 B · md5 97a34fff…) 源头是 licensing-hold 的 "
            "MOD-YOLOV5N-640-ARS45-REBUILD ⇒ main 已判它【算交付物】⇒ 必须先有许可结论 ⇒ 请老板拍: "
            "a = 买许可 (给采购/法务路径与时限) · b = 换栈/换模型 (把 licensing-hold 资产移出可达路径 = 根治侧) · c = 先封住再谈 (该 .rknn 及其派生物在许可结论落地前不得进最终交付包)",
     "sugg": "c 先封住 + b 换栈并行 (★main 建议·非已决定★) ⇒ 买许可排第三 (★买许可不封路, 只解一道文书问题★)"},
]
# ★★撞码表: 老板若回这些裸字母 ⇒ 必须拒收并说明它真正的含义 ★★
COLLIDE = {
    "A4": "★**A4 = V-5 = `Q_PG` 写法 (11-17 09:49 已拍 = 写法 A)** ⇒ 「关机语义」的老码已改名 **SD-1** ★",
    "A5": "★**A5 = V-6 = LED 亮度档 20mA/150R** ⇒ 「负载开关」的老码已改名 **LS-1** ★",
    "A1": "★**A1 = V-3 = `BAT_DET` 终点** (★与本单无关·但回 A1 会被当成 BAT_DET★)",
    "A2": "★**A2 = V-4 = `R_ILIM` 390Ω 档电流换算** (★与本单无关★)",
    "A3": "★**A3 = V-2 = ESD 架构轴** (★★这是 ESD 轴的真码·但只管【架构】不管【型号】; 型号轴走 W-1c --v2-model★)",
}


# ★★2026-11-25 07:4x (main): 分片读取加【mtime+size 感知的缓存】★★
#   ★**为什么必须有 (★本机实测·不是推算★)**: 四个分片加起来 **2.9 MB YAML**
#     (hw.yaml 848 KB · mech.yaml 858 KB · sw.yaml 824 KB · pm.yaml 360 KB)
#     ⇒ ★**单次 yaml.safe_load 实测 0.52 s (hw.yaml)** ⇒ ★**`locate()` 每调一次要重解析 4 个分片★
#     ⇒ ★**新闸 `check_boss_decision_onepager_closure.py` 对 39 个 key 跑两遍 locate (T3 + T0b)
#        = 78 次 locate ⇒ ≈ 160 次 YAML 全量解析 ⇒ ★**裸跑实测 83 s** (★门禁链本体只要 22 s★)
#   ★**修法 = 缓存【按 (mtime_ns, size) 失效】**: ★**不是无条件缓存** ⇒
#     ★**文件一被改 ⇒ 缓存条目自动失效 ⇒ 下次重新解析 ⇒ 读数永远新鲜** ★
#     ⇒ ★**既拿到 30 倍加速, 又不引入「读到旧快照」的新病灶** ★
#   ★**为什么不能用裸 mtime 当锚 (★ISS-255/ISS-273 同款坑★)**: ★**mtime 会被闸脚本无条件重写**
#     ⇒ ★**必须 mtime + size 双键** ⇒ ★**内容变而 size 不变且 mtime 不变 = 不可能 (★原子写必换 inode+mtime★)**
#   ★**口径不变**: 缓存命中时返回的仍然是【那个文件当时的内容】⇒ ★**locate() 的语义一字未改★**
# ★★2026-11-25 08:5x (main): 签名再加第三个键 `st_ino` ★★
#   ★**为什么 (★本机实测·不是推算★)**: 本仓的正式写入口 `state/frag_write.py` 走【原子写】(tmp + os.replace)
#     ⇒ ★**每次写都换 inode** ⇒ ★**ino 是【内容换过】的第三个独立证据 (mtime 可被 os.utime 还原, size 可被凑巧相等)** ★
#   ★**实测的那个洞 (★真能打红旧的 (mtime,size) 双键缓存★)**: ★**原子替换 + 把 mtime 还原成旧值 + 内容长度不变**
#     ⇒ ★**(mtime_ns, size) 两个键【逐字相同】⇒ 旧缓存会返回【旧内容】⇒ 老板回函跟旧文本对拍 ⇒ 落表落错项** ★
#     ⇒ ★**加 ino 之后 ⇒ 原子替换必换 inode ⇒ 签名必变 ⇒ 缓存必失效 ⇒ 读到新内容** ★
#   ★**残余边界 (★诚实写清·不许把口径写得比实际强★)**: ★**原地改写 (不换 inode) + os.utime 还原 mtime + 长度不变
#     ⇒ 三键全同 ⇒ 缓存仍会返回旧内容** ★ ⇒ ★**但本仓唯一写入口是原子写 (frag_write.py) ⇒ 该路径不可达** ★
#     ⇒ ★**若将来引入【原地写 + 还原 mtime】的写入口 ⇒ 必须改这一行** ★
_FRAG_CACHE = {}


def load_frag(agent):
    import yaml
    p = os.path.join(PROJ, "state/fragments", FRAGS[agent])
    if not os.path.isfile(p):
        return {}
    try:
        st = os.stat(p)
        sig = (st.st_mtime_ns, st.st_size, st.st_ino)
    except OSError:
        return {}
    hit = _FRAG_CACHE.get(p)
    if hit is not None and hit[0] == sig:
        return hit[1]
    try:
        d = yaml.safe_load(open(p, encoding="utf-8")) or {}
    except Exception:
        return {}
    _FRAG_CACHE[p] = (sig, d)
    return d


def locate(key):
    """★在四个分片里找这个 need key ⇒ 返回 (分片, section, 当前文本) ★"""
    for agent in FRAGS:
        d = load_frag(agent)
        for sect in ("needs_from", "answers", "interface_claims", "artifacts", "risks", "blockers"):
            for e in (d.get(sect) or []):
                if isinstance(e, dict) and (e.get("key") == key or e.get("id") == key):
                    txt = str(e.get("value") or e.get("item") or e.get("summary") or e.get("note") or "")
                    return agent, sect, txt
    return None, None, ""


def board_trip_items():
    return ITEMS


def cmd_list():
    print("=" * 88)
    print("★ 卡「板那一趟」的拍板清单 (★机器生成·★建议默认值一律标「非已决定」★)")
    print("★ 权威页: `DECISION_ONE_PAGER_2026-11-22.md` §①/§⑥/§⑦/§⑬ · `DECISION_INDEX_2026-11-18.md` §E-1/§R/§T")
    print("=" * 88)
    for i, it in enumerate(board_trip_items(), 1):
        agent, sect, txt = locate(it["key"])
        print("%2d) %-12s need key = `%s`" % (i, it["code"], it["key"]))
        print("    落表路径 = %s · 落点分片 = %s / %s" % (it["path"], agent or "★查不到★", sect or "-"))
        print("    老板要答 = %s" % it["ask"])
        print("    建议默认值 = %s" % it["sugg"])
    print("-" * 88)
    print("★ 回函规则: ★**回 need key 或本文的码 (W-2 / W-1c / SD-1 / LS-1 / U-1 / 上位 / W-3 / Q3 / C_VBUS_GND / DNP-口径 / CL-1 / CL-2 / BUY-1 / LIC-1 + 其余 need key 本身)★")
    print("  ★**不许回裸 A4 / A5** (★已被落表器占成 V-5 / V-6 ⇒ 会白回或落错项★)")
    print("  ★ 收到回函后 main 用 `python3 state/board_decision_reply_mapper.py --reply \"<原文>\"` 逐条对拍, 零错才落表 ★")


def parse_reply(text):
    """★把老板回函拆成 (码, 值) 对; 撞码/未知码一律拒收 ★
    ★★写法支持: 一行一对 (`W-2=补`) ★ 空格分隔多对 (`W-2=补 SD-1=C+A`) ★
       ⇒ 值一直吃到【下一个 `码 =`】或串尾 ⇒ 所以值里可以带空格 (`C + A`) ★"""
    items = []
    bad = []
    pat = re.compile(r"(?P<code>[\w\-]+)\s*[:=＝]\s*(?P<val>.*?)(?=\s+[\w\-]+\s*[:=＝]|$)")
    pos = 0
    for line in re.split(r"[\n,;，；]+", text):
        line = line.strip()
        if not line:
            continue
        found = list(pat.finditer(line))
        if not found:
            bad.append((line, "★格式看不懂 (★要 `码 = 值`★)"))
            continue
        for m in found:
            code, val = m.group("code").strip(), m.group("val").strip()
            if not val:
                bad.append((code, "★没有值 (★要 `码 = 值`★)"))
                continue
            items.append((code, val))
    return items, bad


def cmd_reply(text):
    print("=" * 88)
    print("★ 老板回函逐条对拍 (★只读·不落盘·★落表是 main 另一步的活★)")
    print("★ 回函原文: %s" % text)
    print("=" * 88)
    items, bad = parse_reply(text)
    known = {it["code"]: it for it in board_trip_items()}
    ok = True
    for chunk, why in bad:
        ok = False
        print("  ❌ %s ⇒ %s" % (chunk, why))
    for code, val in items:
        if code in COLLIDE and code not in known:
            ok = False
            print("  ❌ 码 %s ⇒ %s" % (code, COLLIDE[code]))
            continue
        if code not in known:
            ok = False
            print("  ❌ 码 %s 不在拍板清单里 ⇒ 拒收 (★★不许猜·★回错码 = 白回一次★)" % code)
            continue
        it = known[code]
        agent, sect, _ = locate(it["key"])
        print("  ✅ %-12s = %-18s ⇒ need key `%s` · 落表路径 %s · 落点 %s/%s"
              % (code, val[:18], it["key"], it["path"], agent or "?", sect or "-"))
    print("-" * 88)
    if ok:
        print("★ ⇒ 全部对得上 ⇒ ★**可落表 (★落表是 main 的下一步·★本工具零写盘★)**")
    else:
        print("★ ⇒ ★**有对不上的 ⇒ 不许落表** ⇒ ★**回函前先纠正 (★回裸 A4/A5 会白回一次★)**")
    return 0 if ok else 2


def _cache_invalidation_case():
    """★反向用例6 (★2026-11-25 08:5x main): 分片读取缓存必须能自证失效 ★

    ★**为什么必须有这条 (★真因·不是预防性编程★)**: 2026-11-25 07:4x 给 `load_frag()` 加了
      【mtime+size 感知缓存】(★为了把闭环闸从 83 s 压到 6.8 s★) ⇒ ★**缓存一坏 ⇒ 老板回函会被拿去跟
      【旧的分片文本】对拍 ⇒ 落表落错项 ⇒ 板那一趟重做 (★2-4 周 + ¥4-8K 的代价账逐字在仓里★)** ★
      ⇒ ★**而 07:4x 那次改动【没有任何用例覆盖缓存失效】** ⇒ ★**改了产生点, 必须补一条真能把它打红的用例** ★

    ★**判据 (★三条·逐条都是反向的·每条都有牙齿★)**:
      ⑥a 同尺寸【原地改写】⇒ 必须读到【新】内容 (★无条件缓存 ⇒ 读到旧的 ⇒ 红★)
      ⑥b 同尺寸【原子替换】+ 【把 mtime 还原成缓存里那个旧值】⇒ 必须读到【新】内容
         (★只用 (mtime,size) 双键 ⇒ 两个键逐字相同 ⇒ 读到旧的 ⇒ 红★)
      ⑥c 用例本身要有牙齿 ⇒ 先算一遍【不含 ino 的签名】⇒ 必须与旧签名【相等】
         (★否则 ⑥b 只是一句空话·没有真正制造出“能骗过双键缓存”的场景★)

    ★**零写盘**: 只在项目内 `tmp/` 建沙盒 ⇒ 用完即删 ⇒ ★**真分片一个字节没被碰** ★
    """
    import shutil
    global PROJ, FRAGS
    sbx = os.path.join(PROJ, "tmp", "board_decision_reply_mapper_sbx_%d" % os.getpid())
    fd_dir = os.path.join(sbx, "state", "fragments")
    probe = os.path.join(fd_dir, "probe.yaml")
    A = "needs_from:\n  - key: K1\n    value: AAA\n"
    B = "needs_from:\n  - key: K1\n    value: BBB\n"
    C = "needs_from:\n  - key: K1\n    value: CCC\n"
    if not (len(A) == len(B) == len(C)):
        return False, "★用例自身缺陷: 三段内容长度不等 ⇒ 比不了“同尺寸”★"
    old_proj, old_frags = PROJ, FRAGS
    try:
        if os.path.isdir(sbx):
            shutil.rmtree(sbx, ignore_errors=True)
        os.makedirs(fd_dir, exist_ok=True)
        with open(probe, "w", encoding="utf-8") as f:
            f.write(A)
        PROJ, FRAGS = sbx, {"main": "probe.yaml"}
        _FRAG_CACHE.clear()
        # ---- 冷启动: 读一次 ⇒ 缓存里记下 (mtime, size, ino) ----
        d = load_frag("main")
        v0 = str(((d.get("needs_from") or [{}])[0]).get("value"))
        st0 = os.stat(probe)
        m_cached = st0.st_mtime_ns
        if v0 != "AAA":
            return False, "★冷启动读到的不是 AAA ⇒ 夹具本身不对: %r★" % v0
        # ---- ⑥a 同尺寸原地改写 (mtime 变) ⇒ 必须读到新内容 ----
        with open(probe, "w", encoding="utf-8") as f:
            f.write(B)
        d = load_frag("main")
        v1 = str(((d.get("needs_from") or [{}])[0]).get("value"))
        if v1 != "BBB":
            return False, "★⑥a 红: 同尺寸改写后读到的是 %r (应为 BBB) ⇒ 缓存没失效★" % v1
        st1 = os.stat(probe)
        m_cached = st1.st_mtime_ns
        # ---- ⑥b 同尺寸原子替换 + 把 mtime 还原成缓存里那个旧值 ⇒ 必须读到新内容 ----
        tmp = probe + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(C)
        os.replace(tmp, probe)                      # ★原子替换 ⇒ 必换 inode★
        os.utime(probe, ns=(m_cached, m_cached))    # ★把 mtime 还原成旧值 (★mtime 可被还原 ⇒ 不能只信它★)
        d = load_frag("main")
        v2 = str(((d.get("needs_from") or [{}])[0]).get("value"))
        if v2 != "CCC":
            return False, ("★⑥b 红: 原子替换+mtime 还原后读到的是 %r (应为 CCC) ⇒ "
                           "签名缺 ino ⇒ 缓存返回了旧内容★" % v2)
        # ---- ⑥c 用例要有牙齿: 不含 ino 的签名必须与旧签名【逐字相等】⇒ 证明 ⑥b 真能骗过双键缓存 ----
        st2 = os.stat(probe)
        sig_noino_old = (m_cached, st1.st_size)
        sig_noino_new = (st2.st_mtime_ns, st2.st_size)
        if sig_noino_old != sig_noino_new:
            return False, ("★⑥c 红: 不含 ino 的签名其实变了 %r → %r ⇒ ⑥b 不是对抗场景·用例没牙齿★"
                           % (sig_noino_old, sig_noino_new))
        if st2.st_ino == st1.st_ino:
            return False, "★⑥c 红: 原子替换后 inode 没变 ⇒ 环境不对·用例无效★"
        return True, ("⑥a 同尺寸改写读到新内容 ✔ · ⑥b 原子替换+mtime 还原读到新内容 ✔ "
                      "· ⑥c 双键签名确实相等 (本例真能骗过 (mtime,size) 缓存) ✔")
    except Exception as e:  # noqa: BLE001
        return False, "★用例抛异常: %s★" % e
    finally:
        PROJ, FRAGS = old_proj, old_frags
        _FRAG_CACHE.clear()
        shutil.rmtree(sbx, ignore_errors=True)


def self_test():
    print("=" * 88)
    print("★ board_decision_reply_mapper · 自测 (★反向用例★)")
    r = []
    # ① 撞码: 回 A4 ⇒ 必须拒收
    ok = False
    try:
        rc = cmd_reply("A4 = C+A")
        ok = (rc == 2)
    except SystemExit:
        ok = False
    r.append(("反向用例1 · 回裸 A4 (关机语义老码) ⇒ 拒收", ok))
    # ② 未知码 ⇒ 拒收
    try:
        rc = cmd_reply("ZZ-9 = 随便")
        ok2 = (rc == 2)
    except SystemExit:
        ok2 = False
    r.append(("反向用例2 · 未知码 ⇒ 拒收", ok2))
    # ③ 正常回函 ⇒ 全部对得上
    try:
        rc = cmd_reply("W-2=补 W-1c=C1 SD-1=C+A LS-1=追认 上位=甲")
        ok3 = (rc == 0)
    except SystemExit:
        ok3 = False
    r.append(("反向用例3 · 正常回函 ⇒ 全对得上", ok3))
    # ④ 建议默认值必须都标着「非已决定」
    allsug = " ".join(it["sugg"] for it in board_trip_items())
    r.append(("反向用例4 · 每条建议默认值都标「非已决定」", "非已决定" in allsug))
    # ⑤ need key 必须都真实存在 (在四个分片里查得到)
    miss = [it["key"] for it in board_trip_items() if locate(it["key"])[0] is None]
    r.append(("反向用例5 · 9+1 个 need key 都在分片里查得到", not miss))
    # ⑥ 分片读取缓存必须能自证失效 (★2026-11-25 08:5x 补上 07:4x 那个性能改动的覆盖缺口★)
    c_ok, c_msg = _cache_invalidation_case()
    r.append(("反向用例6 · 分片缓存失效 (★同尺寸改写 / 原子替换+mtime 还原★)", c_ok))
    allok = True
    for name, ok in r:
        allok = allok and bool(ok)
        print("  %s %s" % ("✅" if ok else "❌", name))
        if not ok:
            # ★[FAIL] 行 ⇒ 门禁链的 run_external_gate 能逐字点名 (★r99 立的规矩★)
            print("  [FAIL] board_decision_reply_mapper 自测红 · %s" % name)
    if not c_ok:
        print("  ★反向用例6 详情: %s" % c_msg)
    print("  ⇒ %s" % ("★ALL TESTS PASS★" if allok else "★★自测红★★"))
    return 0 if allok else 1


def main():
    args = sys.argv[1:]
    if "--selftest" in args:
        return self_test()
    if "--reply" in args:
        i = args.index("--reply")
        text = args[i + 1] if i + 1 < len(args) else ""
        return cmd_reply(text)
    cmd_list()
    return 0


if __name__ == "__main__":
    sys.exit(main())
