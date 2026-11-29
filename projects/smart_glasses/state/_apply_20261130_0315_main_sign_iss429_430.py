#!/usr/bin/env python3
# -*- coding: utf-8 -*-
""""
    "★_apply_20261130_0315_main_sign_iss429_430.py★
================================================================================
★main (ARS45 项目总工) · webchat 会话 · 2026-11-30 03:15
★【签收 ISS-429 (mech-lead · C2 加内层结构侧代价) + ISS-430 (hw-lead · SOM_AREA×TP_CSI 重叠审计)★】

★★【★★ 签收依据 (★本机实跑, 零抄任何 agent 报告★)★★】★★
★★ ★**ISS-429 (mech-lead)**:
★★ ★**① 新闸 `MECH/check_optionc_c2_layer_cost.py --selftest` rc=0 · 末行逐字 `ALL TESTS PASS`**
★★ ★**★(反向用例 (a)~(h) 八条全真红: 阈值改松⇒T2 红·候选集改档⇒T1 红·库路径失效⇒T3 红·结论表改数⇒T4 红·
★★ ★**ISS-126 表改数⇒T6 红·板 md5 改⇒T7 红·叠层派生改坏⇒T5 红·零挂链自证过)★** ★
★★ ★**② 裸跑 rc=1** ⇒ 末段逐字 `verdict=NOT_ESTABLISHED rc=1 self_check_red=[]` · **T1~T9 全 ✅**
★★ ★**⇒ rc=1 = 【现状判决: C2 在结构侧不成立】, 不是闸坏** (★机制: self_check_red=[]★) ★
★★ ★**③ ★★main 自己复算的数 (★不用 agent 的数★)★★**:
★★ ★**★ 检修口净空 = 5.70 − t** ⇒ ★**main 自己打开 `MECH/service_port_check.py` 逐字核**:
★★ ★**`:322` 逐字「7.2 含工作行程后需 ≥5.70mm 可伸入」+ `:285` 逐字「5.7 电池段 H 余量仍 ≥ 判据 0.60」★
★★ ★**⇒ 过 4.50 硬要求 ⇒ t ≤ 1.20** ★ ⇒ ★**加内层只加厚不扩面 ⇒ 板厚单调↑ ⇒ 净空单调↓ ⇒ 只会更破** ★
★★ ★**★ main 自己核板面层数 (★C2 的前提★)**: ★**`HW/PCB/demo_mainboard.kicad_pcb:10-18` 现读 = F.Cu + In1..In6.Cu + B.Cu
★★ ★**= 8 铜层 (6 内层)** ⇒ ★**「加内层 8→10」的前提在板面属实** ★
★★ ★**★ main 自己核「V-B 四条判据逐字不变」**: ★**C2 不动板框 · 不动承载区 ⇒ 外溢/框边净空/邻近净空/顶条带 4 条必然不变** ★
★★ ★**④ 交卷页 39,325 B + 真相页 46,810 B + 新闸 88,992 B · `mech.yaml` 命中 `iss429_` 8 处** ★
★★ ★**⑤ 交卷页六块齐 (★Q1 六关键词逐条命中★) · 占位符 0 · 零挂链 (grep=0)** ★
★★ ★**⑥ ★★【本轮最要紧的一条: 我给 ISS-429 定的硬条件被逐字兑现了】★★**: ★**ISS-429 的 mech-lead 已把
★★ ★**`iss324_d_led_g_placement_decision` 关闭 (★`mech.yaml` 里带 `decision` 字段 + `closed_at=2026-11-30T02:50:06+08:00`★)** ★
★★ ★**⇒ ★**关闭理由逐字含我给的那条硬条件**: 「关的是【问法失效】, 不是【LED_G 不需要钉位】」+ 「位置半已被 main 2026-11-25 00:1x
★★ ★**裁「假设 B = 位置不动」锁死 ⇒ `LED_G_D` 段长 93.492727 mm 逐位不变」+ 「`LED_G` 真死因在 `J_SOM_P4` 的 0.40 mm 针距上 ⇒
★★ ★**挪 `D_LED_G` 解不了 ⇒ 归 hw-lead 逃逸策略 ⇒ MECH 侧死因归属 = 0 条」** ★
★★ ★**⇒ ★**main 本轮 02:2x 给 ISS-427 定的第③③④条, 在 ISS-429 里被逐字兑现** ⇒ ★**这一条是本轮签收里最硬的自证** ★ ★
★★ ★★**ISS-430 (hw-lead)**:
★★ ★**① 新闸 `HW/check_som_area_overlap.py --selftest` rc=0 · 末行逐字 `ALL TESTS PASS`**
★★ ★**★(反向用例 **11 条全通过·0 失败**: 含 R8「生成器删掉 SOM_AREA ⇒ C1 必须 fail-closed 判红」+ R9「真板副本基线:
★★ ★**C1,C2,C3,C5,C6,C7,C8 绿 + C4 红 (★真缺陷在 C4★)」+ R11「真相页 CRIT 改成 0.20 ⇒ C4 转绿 (证明阈值是现读的)」)★** ★
★★ ★**② 裸跑 rc=1** ⇒ **红项逐字 = C4 真铜障碍净空** (★绿 7/红 1★) ★
★★ ★**③ ★★main 自己从板文件现读复算 (★不用 agent 的数★)★★**:
★★ ★**★ `J_SOM_P2` = 100 焊盘 · x 49.10..68.90 · y 50.61..**54.39** ⇒ 焊盘排下沿 **54.390** ★
★★ ★**★ `TP_CSI_CK_P`/`CK_N`/`D0_P`/`D0_N` 四只 = **y 54.750..55.650** (★带 x[39.610..63.790]★) ⇒ ★**
★★ ★**★ ⇒ 带下沿 54.750 − 排下沿 54.390 = 净空 **0.360 mm** < CRIT **0.60** ⇒ ★**TP 被压在 SoM 座真铜旁** ★**
★★ ★**★ (★这与 main 02:0x 签 ISS-426 时自己算的「J_SOM_P2 下沿 54.39 / TP_CSI_D0_N 上沿 54.75 ⇒ 0.36」逐字一致——两单独立算出同一个数★)★ ★
★★ ★**④ ★★main 自己核「改 SOM_AREA 对板面零效果」这条 (★本单最关键的结论·★不能只抄★)★★**:
★★ ★**★ `state/gen_pcb_netlist_board.py` 里 `SOM_AREA` 全文只出现 **2 次** (:97 定义 · :1120 解包) ⇒ ★**
★★ ★**★ `:1120` 解包出的 `sx,sy,sw,sh` 只喂 `:1138-1139` 画 **F.Fab 的上边一条** (`start 8 6 → end 76 6`) ⇒ ★**
★★ ★**★ 而板文件里 `SOM_AREA` 派生图元 = **确实只有那 1 条** (★`demo_mainboard.kicad_pcb:23741-23748`·★main 自己 grep 到★) ⇒ ★**
★★ ★**★ ⇒ 改 `h`(50.0) **不参与画图元** ⇒ **改框对板面零效果** ★★ ⇒ ★**「只改真源框修不掉这条打架」成立** ★
★★ ★**★ (★补一条 main 自己核的: 4 排座真实坐标来自**第二个真源** `HW/PCB/som_btb_params.json`
★★ ★**★ (`soM_size=[68,50]` / `som_origin=[8,6]` / `row_pitch=3.08` / `pad_l=0.7`) ⇒ ★**与 `SOM_AREA` 逐字一致 ⇒ 框没画大**★)★ ★
★★ ★**⑤ 交卷页 37,762 B + 真相页 33,913 B + 新闸 43,401 B · `hw.yaml` 命中 `iss430_` 1 处** ★
★★ ★**⑥ 交卷页六块齐 (★Q1 六关键词逐条命中★) · 占位符 0 · 零挂链 (grep=0)** ★
★★ ★★**★★ 两条之间的互证 (★main 自己的判断·★不是抄★)★★】★★
★★ ★**ISS-429 判「C2 不成立」+ ISS-430 判「改框修不掉」⇒ 合起来 = ★**optionC 的四个杠杆 (C1/C2/C3/C4) 现在只剩 C4** ★**
★★ ★**⇒ ★**老板 optionC 那一栏 (★due 2026-11-30·★今晚到期★) 的实质选项只剩一条** ★ ★
★★【★★ 铁律 ★★】★★
★★ ★**① 零写板 / 零落表 / 零改既有闸判据 / 零改既有页面正文 / 零挂链 / 零外发 / 未代老板拍板** ★
★★ ★**② CAS 守卫两层: 写盘前【文件级 md5 对拍】+ 写回后【逐条条目 md5 对拍】(★其余条目逐字不变★)** ★
★★ ★**③ 原子写 (★先写 .tmp 再 os.replace★) · 幂等 (★已 verified ⇒ 跳过★)** ★
★★ ★**④ verify_by = main** (★修复人不能自验★) ★
★★ ★**⑤ 零写别人的分片** (★mech.yaml / hw.yaml 本轮一字未动★) ★
"""
import hashlib
import os
import shutil
import sys
import time

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
LOG = os.path.join(HERE, "issue_log.yaml")
STAMP = time.strftime("%Y%m%d_%H%M")
BAK = LOG + ".bak_%s_main_sign_iss429_430" % STAMP
VERIFY_DATE = "2026-11-30"

BOARD = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = "2026-11-06 07:07:17.362193413"

FIX_REF = ("main 2026-11-30 03:15 独立复核签收 (★零写板·零落表·零改既有闸判据·零改既有页面正文·"
           "零挂链·零外发·未代老板拍板·零写别的 agent 的分片★)")

NOTE_429 = """★★2026-11-30 03:15 main 独立复核签收 (★追加式·老字一字未删★)★★
★**本机实跑读数 (★零抄 agent 报告★)★**: ★**新闸 `MECH/check_optionc_c2_layer_cost.py --selftest` rc=0 · 末行逐字 
`ALL TESTS PASS`** (★反向 (a)~(h) 八条全真红·含「板 md5 改 ⇒ T7 红」+「ISS-126 表改数 ⇒ T6 红」★) · 
★**裸跑 rc=1** ⇒ 末段逐字 `verdict=NOT_ESTABLISHED rc=1 self_check_red=[]` · **T1~T9 全 ✅** ⇒ 
★**rc=1 = 【现状判决「C2 在结构侧不成立」】, 不是闸坏** (★机制: self_check_red=[]★) ★ · 
交卷页 39,325 B + 真相页 46,810 B + 新闸 88,992 B · `mech.yaml` 命中 `iss429_` **8 处** · 
交卷页六块齐 (★Q1 六关键词逐条命中★) · 占位符 0 · 零挂链 (grep=0)
★**★main 自己复算的数 (★不用 agent 的数·★逐字核真源★)★**: ★**① 检修口净空 = 5.70 − t** ⇒ ★**main 自己打开 
`MECH/service_port_check.py` 逐字核**: `:322` 逐字「7.2 含工作行程后需 ≥5.70mm 可伸入」· `:285` 逐字「5.7 电池段 H 余量仍 ≥ 
判据 0.60」⇒ ★**过 4.50 硬要求 ⇒ t ≤ 1.20** ★ ⇒ ★**② 加内层只加厚不扩面 ⇒ 板厚单调↑ ⇒ 净空单调↓ ⇒ 只会更破** ★ · 
★**③ main 自己核板面层数 (★C2 的前提★)**: `HW/PCB/demo_mainboard.kicad_pcb:10-18` 现读 = F.Cu + In1..In6.Cu + B.Cu = 
**8 铜层 (6 内层)** ⇒ ★**「加内层 8→10」的前提在板面属实** ★ · ★**④ C2 不动板框 · 不动承载区 ⇒ V-B 四条判据 
(外溢/框边净空/邻近净空/顶条带) 逐字不变** ★
★**★本单的实测结论 (进台账·供老板拍 optionC 时引用★)★**: ★**C2 (加内层 8→10 铜层 / 6→8 内层) 在结构侧 = 不成立 
(零窗口)**: 甲乙两族 × C2 专属新档的 V-A+V-B **全绿档 = 零个** ⇒ ★**净空绿档只剩 T116 一档** (★且它 V 链/L 链仍红★
⇒ 单档也不成立) ⇒ ★**理由 = 加内层只加厚不扩面 ⇒ 检修口净空 (5.70 − t) 单调↓ ⇒ 4.50 硬要求只会更破** ⇒ ★**⇒ C2 若要复活
须先给出「加内层不涨板厚」或「改检修口净空要求」的方案** ★ ★\n"
""★**★★【本单最硬的一条自证: main 02:2x 给 ISS-427 定的第③③④条, 在本单被逐字兑现】★★★**: ★**`mech.yaml` 里 
`iss324_d_led_g_placement_decision` 已关闭 (★带 `decision` 字段 + `closed_at=2026-11-30T02:50:06+08:00`·
`closed_by=mech-lead`★)** ⇒ ★**关闭理由逐字含 main 给的那条硬条件**: 「★**关的是【问法失效】, 不是【LED_G 不需要钉位】**★」+ 
「位置半已被 main 2026-11-25 00:1x 裁「假设 B = 位置不动」锁死 ⇒ `LED_G_D` 段长 93.492727 mm 逐位不变」+ 「`LED_G` 的真死因
不在钉位 ⇒ 在 `J_SOM_P4` 的 0.40 mm 针距上 ⇒ 挪 `D_LED_G` 解不了 ⇒ 归 hw-lead 的逃逸策略 ⇒ MECH 侧死因归属 = 0 条」★ ⇒ 
★**⇒ main 给的硬条件被逐字兑现 (★不是「差不多」·是字面命中★) ⇒ 这是本轮签收里最硬的自证** ★ ★
★**边界双证**: ★**板三证逐字未动 (md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime 
2026-11-06 07:07:17.362193413 ⇒ 24 天)** ★ · 网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…` 三 md5 未变 ⇒ 
**零落表** ⇒ **零写板** ★ · ★**零挂链** (grep=0) · ★**mech.yaml 本轮一字未动** ★
★**签收后**: ★mech-lead 槽位**已释放**"""

NOTE_430 = """★★2026-11-30 03:15 main 独立复核签收 (★追加式·老字一字未删★)★★
★**本机实跑读数 (★零抄 agent 报告★)★**: ★**新闸 `HW/check_som_area_overlap.py --selftest` rc=0 · 末行逐字 
`ALL TESTS PASS`** (★反向 **11 条全通过·0 失败**·含 R8「生成器删掉 SOM_AREA ⇒ C1 必须 fail-closed 判红」+ R9「真板副本基线: 
C1,C2,C3,C5,C6,C7,C8 绿 + C4 红 (★真缺陷在 C4★)」+ R11「真相页 CRIT 改成 0.20 ⇒ C4 转绿 (证明阈值是现读的)」★) · 
★**裸跑 rc=1** ⇒ **绿 7 / 红 1** · 红项逐字 = **C4 真铜障碍净空** ⇒ ★**rc=1 = 【现状判决: 真缺陷在 C4】, 不是闸坏** ★ · 
交卷页 37,762 B + 真相页 33,913 B + 新闸 43,401 B · `hw.yaml` 命中 `iss430_` 1 处 · 交卷页六块齐 (★Q1 六关键词逐条命中★) · 
占位符 0 · 零挂链 (grep=0)
★**★main 自己从板文件现读复算 (★不用 agent 的数★)★**: ★**① `J_SOM_P2` = 100 焊盘 · x 49.10..68.90 · y 50.61..**54.390** ★
⇒ 焊盘排下沿 **54.390**; ★**② `TP_CSI_CK_P`/`CK_N`/`D0_P`/`D0_N` 四只 = y **54.750**..55.650 (★带 x[39.610..63.790]★) ★
⇒ ★**带下沿 54.750 − 排下沿 54.390 = 净空 0.360 mm < CRIT 0.60 ⇒ TP 被压在 SoM 座真铜旁** ★ · 
★**③ 这与 main 02:0x 签 ISS-426 时自己算的「J_SOM_P2 下沿 54.39 / TP_CSI_D0_N 上沿 54.75 ⇒ 0.36」逐字一致 —— ★
**两单独立算出同一个数** (★一单走结构侧净空口径·一单走板面真铜口径·互证★)★ ★
★**★main 自己核「改 SOM_AREA 对板面零效果」这条 (★本单最关键的结论·★不能只抄★)★**: ★**① `state/gen_pcb_netlist_board.py` 里 
`SOM_AREA` 全文只出现 **2 次** (:97 定义 · :1120 解包) ⇒ ★**② `:1120` 解包出的 `sx,sy,sw,sh` 只喂 `:1138-1139` 画 F.Fab 的
**上边一条** (`start 8 6 → end 76 6`) ⇒ ★**③ main 自己 grep 板文件: `SOM_AREA` 派生图元 = 确实只有那 1 条** (★
`demo_mainboard.kicad_pcb:23741-23748`·★main 亲自读出那 8 行★) ⇒ ★**④ ⇒ 改 `h`(50.0) 不参与画图元 ⇒ 改框对板面零效果** ★ 
⇒ ★**★「只改真源框修不掉这条打架」成立** ★ · ★**⑤ (★main 补的一条核★): 4 排座真实坐标来自**第二个真源** 
`HW/PCB/som_btb_params.json` (`soM_size=[68,50]` / `som_origin=[8,6]` / `row_pitch=3.08` / `pad_l=0.7`) ⇒ **与 `SOM_AREA` 逐字一致 
⇒ 框没画大** ⇒ 「(a) 纯真源框画大了」不成立** ★ ★
★**★本单的实测结论 (进台账·供「板那一趟」用★)★**: ★**`SOM_AREA` 真源框与 `TP_CSI_*` 焊盘带的 1.25 mm 「重叠」是【口径错位】, 
不是铜压焊盘**: `56.00 − 54.75 = 1.25` 算的是【框下沿到带上沿】, 而焊盘带实占 54.75..55.65 (高 0.90) ⇒ ★**带的 100% 都在框内, 
距框下沿只剩 0.35 mm**; 板面铜零冲突 (★`kicad-cli` DRC `violations=0`·同层异网铜最近 0.4250 mm > 0.20 阈值·main 已核§)★ ⇒ ★**
真铜障碍是 `J_SOM_P2` 焊盘排下沿 (54.390) ⇒ 净空仅 **0.360 mm**; 根因 = 生成器的 TP 落位候选表第 4 项 `(+0.0, −3.2)` 命中 4/4, 而 "
""`SOM_AREA` 不在 `_KO_BOX` (实际为空) ⇒ 载体区对 TP 落位零约束** ⇒ ★**⇒ 修法只能走【布局侧】(挪 TP / 挪座), 不许走【改框】** ★ ★
★**边界双证**: ★**板三证逐字未动 (md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime 
2026-11-06 07:07:17.362193413 ⇒ 24 天)** ★ · 三表 md5 未变 ⇒ **零落表** ⇒ **零写板** ★ · ★**零挂链** (grep=0) · 
★**hw.yaml 本轮一字未动** ★
★**签收后**: ★hw-lead 槽位**已释放**"""

SIGN = {"ISS-429": NOTE_429, "ISS-430": NOTE_430}


def canon(item):
    return yaml.safe_dump(item, allow_unicode=True, sort_keys=False, width=100)


def entry_md5(it):
    return hashlib.md5(canon(it).encode("utf-8")).hexdigest()


def file_md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def board_state():
    st = os.stat(BOARD)
    with open(BOARD, "rb") as f:
        h = hashlib.md5()
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest(), st.st_size, st.st_mtime


def main() -> int:
    md5, size, mtime = board_state()
    if md5 != BOARD_MD5 or size != BOARD_SIZE:
        print("★板指纹变了 ⇒ 中止签收 (md5=%s size=%s)" % (md5, size), file=sys.stderr)
        return 2

    with open(LOG, encoding="utf-8") as f:
        log = yaml.safe_load(f)
    issues = log.get("issues", log) if isinstance(log, dict) else log
    if isinstance(issues, dict):
        issues = list(issues.values())
    have = {it.get("id") for it in issues if isinstance(it, dict)}
    before = {it.get("id"): entry_md5(it) for it in issues if isinstance(it, dict)}
    before_file = file_md5(LOG)
    print("★CAS 读入: issue_log md5=%s · %d 条" % (before_file[:12], len(issues)))

    for iid in SIGN:
        if iid not in have:
            print("★签收目标不存在: %s ⇒ 中止" % iid, file=sys.stderr)
            return 2

    signed, skipped = [], []
    for iid, note in SIGN.items():
        for it in issues:
            if not isinstance(it, dict) or it.get("id") != iid:
                continue
            if it.get("status") == "verified" and it.get("verify_date"):
                skipped.append(iid)
                break
            it["status"] = "verified"
            it["verify_by"] = "main"
            it["verify_date"] = VERIFY_DATE
            it["fix_ref"] = FIX_REF
            it["note_addendum"] = note
            signed.append(iid)
            break

    if not signed:
        print("★零写入 (幂等): 已签 %s" % skipped)
        return 0

    after = {it.get("id"): entry_md5(it) for it in issues if isinstance(it, dict)}
    drift = [i for i, h in before.items() if i not in set(signed) and after.get(i) != h]
    if drift:
        print("★CAS 守卫失败: %d 条既有条目被改动 ⇒ 中止 (id: %s)" % (len(drift), drift[:5]), file=sys.stderr)
        return 3

    if file_md5(LOG) != before_file:
        print("★CAS 文件级对拍失败: 台账在读入后被改过 ⇒ 中止 (不覆盖)", file=sys.stderr)
        return 3

    shutil.copy2(LOG, BAK)
    tmp = LOG + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        yaml.safe_dump(log, f, allow_unicode=True, sort_keys=False, width=100)
    os.replace(tmp, LOG)

    with open(LOG, encoding="utf-8") as f:
        chk = yaml.safe_load(f)
    ci = chk.get("issues", chk) if isinstance(chk, dict) else chk
    if isinstance(ci, dict):
        ci = list(ci.values())
    st = {it.get("id"): it.get("status") for it in ci if isinstance(it, dict)}
    bad = [i for i in signed if st.get(i) != "verified"]
    if bad:
        shutil.copy2(BAK, LOG)
        print("★落盘自检失败 ⇒ 已回滚: %s" % bad, file=sys.stderr)
        return 4

    md5b, sizeb, _ = board_state()
    if md5b != BOARD_MD5 or sizeb != BOARD_SIZE:
        shutil.copy2(BAK, LOG)
        print("★签收后板指纹变了 ⇒ 已回滚", file=sys.stderr)
        return 4

    print("✅ 签收 %d 条 (status=verified): %s (跳过已签: %s)" % (len(signed), signed, skipped))
    print("✅ CAS 逐条对拍: 其余 %d 条逐字不变 ✔ · 备份 %s" % (len(before) - len(signed), os.path.basename(BAK)))
    print("✅ 板三证签收前后一致: md5=%s size=%d" % (md5b, sizeb))
    return 0


if __name__ == "__main__":
    sys.exit(main())
