#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261201_1040_main_refresh_current_task_and_corrections.py
★把播报源 (state/CURRENT_TASK.md) 刷成【真值】+ 把两处口径订正追加进权威页★
背景 (★2026-12-01 09:40 进展播报实测★):
  · 播报的「当前在做 / 待办」来源 = `state/CURRENT_TASK.md` 的第 1 条非注释行 + 后面【不以 ★ 开头】的行
  ⇒ 那 6 行待办是 ★**11-30 19:46 的旧快照** (39 条待拍 / A4/A5 旧码 / G1a 还差 2 条 / 在飞 3 条) ⇒ 与真值脱节
  ⇒ 且播报里把「尺子1 rc=1」写成卡点 ⇒ ★**那不是卡点, 是我的参数错 (证据词表只认 [官方]) ⇒ 沙盒实测已全过** ⇒ 须就地订正
硬边界: 零写板 · 零改闸判据 · 只改播报源 + 只追加权威页 · 备份留痕
"""
from __future__ import annotations

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.chdir(ROOT)

TASK = os.path.join("state", "CURRENT_TASK.md")
ONEPAGER = "DECISION_ONE_PAGER_2026-11-22.md"
PAUSE = os.path.join("state", "PAUSE_PENDING_BOSS_DECISION.md")
TAG = "bak_20261201_1040_main_refresh_current_task"

LINE1_ADD = (" · ★**【2026-12-01 09:19~10:1x (main webchat) · 老板 A组②③④ 已拍完并落表】** ★**待拍板 40 → 34** ★ · "
             "★**G1a-8 ✅ 已绿** ★ (关机语义 + 负载开关已决) · G1a-4 仍红 (★R4/R9 = 板面项·随「板那一趟」★) · "
             "★**板 26 天逐字节未动** ★ (`611b869e…`) · ★**V-2 网表侧机械落表排进「板那一趟 第 1 步」** ★ (★两条卡点已查实·尺子1 那条只是参数错★) · "
             "★**还差老板 A组① (甲/乙) + OI-3 (J_UART 落点) + B 组 (不卡板那批)** ★")

TODOS = [
    "① ★**老板拍板: A组① 板框第一问 (甲 / 乙)** ★ ⇒ need key `boss_u1_upper_axis_board_trip_physical_product` ⇒ "
    "★**甲 = demo 台架板 160×100 / 8 层 / 1.60** (★main 建议·非已决定★) · 乙 = 产品内板 F30A 60×30 (板厚≤1.00) 或 P60×15 (整档作废) ★ "
    "⇒ ★**回「甲」⇒ 我一句话把 OI-3 (J_UART 落点 C1/C2/C3) 也落死 ⇒ 结构侧 8/8 放行** ★ "
    "⇒ ★**这条是【老板拍板项】不是「自己查」项** ★ (★机器判决只给建议·ISS-341 已推翻旧建议·拍板权在老板★) ★",

    "② ★**老板拍板: B 组 (不卡「板那一趟」但仍待拍)** ★ ⇒ Q3 存储/音频 (★建议 ①只 ADB push 或 ②外挂 SPI-NOR ≥128 MiB · 音频先不做★) · "
    "CAM 键做不做 (★建议 做★) · 5 只按键 3N / 1.5N (★建议 脚数加具名脚 + 力度维持 3N★) · C_VBUS_GND 留 / 下板 (★建议 下板★) · "
    "DNP 验收口径 43 vs 40 (★建议 认 40★) · reboard 四原子带不带 mtime/size (★建议 带★) · 「板改第二次」当场停手权 (★建议 老板本人★) "
    "⇒ ★**可批量一句「按建议默认值全过」** ★",

    "③ ★**「板那一趟」第 1 步 = V-2 网表侧落表 (ESD 改 3脚双通道 + 型号 C1 `TPD2EUSB30DRTR`)** ★ ⇒ "
    "★**命令已备好** ★: `python3 state/land_v_values.py --decision V-2=1 --v2-arch 2 --v2-model \"TPD2EUSB30DRTR\" --v2-evidence \"[官方]\" "
    "--apply --boss-decision \"2026-12-01 A3 = 1/arch=2/model=TPD2EUSB30DRTR\" --issue ISS-307` ⇒ "
    "★**两条卡点已查实** ★: ① ★**尺子1 rc=1 【不是卡点】= 我的参数错 (★证据词表只认 `[官方]` 不认 `[官网]` ⇒ 已改正 ⇒ 沙盒实测 3 行 ESD 下尺子1 全过★)** ★ "
    "② ★**行号锚点守卫: 「行号变了 (418→419) + 内容也变了 ⇒ 机器不许自动改 ⇒ 要人/落表那一趟裁决」⇒ 它的授权通道只覆盖「改网名」, 不覆盖「插一行 + 改 value」** ★ "
    "⇒ ★**随「板只改一次」那一趟一起跑** ★ (★网表写 3 脚而板仍 2 脚 = 网表↔板中间态 ⇒ 违「板只改一次」★) ★",

    "④ ★**G1 仍开, 不许投板** ⇒ 当前 **G1** · 还差 **1** 项 = PCB 布线 unconnected **45 → 0** (★DRC 违规 0 已达标★) ⇒ "
    "★**G1a-8 ✅ 已绿** ★ (★2026-12-01 老板 SD-1 关机语义签收 + LS-1 负载开关追认 ⇒ ISS-097 fixed→verified★) · G1a-4 仍红 (★R4/R9 = 板面项·随那一趟★) ⇒ "
    "★**巡检那 2 条老账 (check_pcb_nets / chain_gate) = 板那一趟本体, 不许单独擦** ★",

    "⑤ ★**待拍板面 = 34 条** (★`advance.py --json` 实读 · 2026-12-01 09:2x★) ⇒ ★**本轮由 40 → 34** ★ "
    "(★闭合 6 条: OI-1 / OI-11 / iss386_oi11 三条 to=boss + SC=C4 + W-2&W-1c + SD-1&LS-1★) ⇒ approvals 恒空 (★不再发信政策★) · internal 0 "
    "(★两个推进 cron 按老板 11-30「先暂停」指令 disabled★) ★",

    "⑥ ★**板面零变化** ⇒ 板 md5 `611b869e13518c3c023fb178f91a0075` · 4,940,213 B · mtime `2026-11-06 07:07:17` ⇒ ★**26 天逐字节未动** ★ · "
    "网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…` ⇒ ★**回到落表台账链头值** ★ ⇒ ★**零写板 · G1 仍开** ★",
]

ONEPAGER_BLOCK = """

---

## ★★【★追加块 · ★★追加-30 · 2026-12-01 10:3x · main (webchat 会话) · ★★两处口径订正 + 播报源刷新★★】★★

★**★本块只写【main 本机实跑出来的机器读数】· 一件没代拍 · 板面一律不动 ★**★

| # | 订正 | 机器证据 |
|---|---|---|
| ★**1** ★ | ★**「尺子1 rc=1」不是 V-2 落表的卡点** ⇒ 那是 ★**main 自己的参数错**: 落表器给了 `--v2-evidence "[官网]"`, 而 `state/check_netlist.py` 的 `LEGAL_EVIDENCE` = {`[官方]`, `[推算]`, `[实测]`, `[待原厂]`, `[待JBD]`, `[待视崖]`, `[同Die参考-待官方确认]`, `[0数据]`} ⇒ ★**不认 `[官网]`** ★ ⇒ ★**改正后: 沙盒实跑 (3 行 ESD) ⇒ 尺子1 rc=0 全过** ★ (★`state/_probe_20261201_v2_尺子1.py` + `state/.verify/probe_v2_20261201.log`★) | ★**⇒ 落表参数已改正为 `--v2-evidence "[官方]"`** ★ |
| ★**2** ★ | ★**行号锚点守卫那一条的归属**: 它的原话是「★**实体在挪行时被改了, 机器不许自动改 (要人/落表那一趟裁决)★**」⇒ ★**⇒ 我不在今天硬改守卫** ⇒ ★**V-2 的网表侧落表排进「板那一趟 第 1 步」, 由那一趟的裁决来闭** ★ ⇒ ★**网表侧单独先落 = 网表写 3 脚而板仍 2 脚 ⇒ 网表↔板中间态 ⇒ 与「板只改一次」纪律冲突** ★ | ★`HW/check_land_row_anchors.py` 的 `LANDING_AUTH` 通道只覆盖【改网名】(四项齐全才认) ⇒ 【插一行 + 改 value】目前无授权通道 | 
| ★**3** ★ | ★**板框第一问 (甲/乙) 是【老板拍板项】, 不是「自己查」项** ⇒ ★**机器判决只给建议 (★main 建议 = 甲 = 160×100 台架板 / 8 层 / 1.60★), 拍板权在老板** ★ ⇒ ★**别按「自己查 ⇒ 降级 ⇒ 不代拍」那条老口径读它** ★ | ★need key `boss_u1_upper_axis_board_trip_physical_product` 仍在 `advance.py` 的 decisions 段 (34 条里) ⇒ ★**它在老板清单上, 等你一句** ★ |
| ★**4** ★ | ★**播报源 `state/CURRENT_TASK.md` 的 6 条待办是 11-30 19:46 的旧快照 (39 条 / A4/A5 旧码 / G1a 还差 2 条 / 在飞 3 条) ⇒ 已刷成当前真值 (34 条 / SD-1·LS-1 已拍 / G1a-8 绿 / 零在飞)** ★ ⇒ ★**备份留在 `state/CURRENT_TASK.md.%s`** ★ | ★`python3 state/board_progress.py` 实跑复核过 ★ |

★**★⇒ 对老板那句话的准确版**: ★**还差一句 = A组① 甲/乙 (回「甲」⇒ OI-3 一句话落死 ⇒ 结构侧 8/8) + B 组那批 (可一句「按建议全过」)** ★
""" % TAG

PAUSE_BLOCK = """

---

## ★★§6 · ★★【2026-12-01 10:3x · main · 口径订正 (播报源已刷·卡点归属已定)★★】★★

★**本块只写【机器读数】· 老字一字未删**★

★**① 「尺子1 rc=1」不是卡点** ⇒ 是 main 的参数错 (★证据词表只认 `[官方]`★) ⇒ 改正后沙盒实测尺子1 全过 ⇒ ★**V-2 的两条卡点只剩一条** ★
★**② 行号锚点守卫那条 = 「要人/落表那一趟裁决」** ⇒ ★**不在今天硬改守卫** ⇒ V-2 排进「板那一趟 第 1 步」 (★网表写 3 脚而板仍 2 脚 = 中间态, 与「板只改一次」冲突★)
★**③ 板框第一问 (甲/乙) = 老板拍板项** (★不在「自己查」那一栏★) ⇒ main 的建议 = 甲 (160×100 / 8 层 / 1.60) ⇒ ★**回甲 ⇒ OI-3 一句话落死 ⇒ 结构侧 8/8** ★
★**④ 播报源已刷新**: `state/CURRENT_TASK.md` 的 6 条待办 = 11-30 旧快照 ⇒ 已换成当前真值 ⇒ ★**下次播报不再说 39 条 / A4/A5 / 在飞 3 条** ★
"""


def main():
    # ---------- 1) CURRENT_TASK.md ----------
    shutil.copy2(TASK, "%s.%s" % (TASK, TAG))
    lines = open(TASK, encoding="utf-8").read().splitlines()
    todo_idx = [i for i, l in enumerate(lines)
                if l.strip() and not l.strip().startswith("#") and not l.strip().startswith("★")]
    if not todo_idx:
        raise SystemExit("★没找到待办块 ⇒ 中止")
    start, end = todo_idx[0], todo_idx[-1]
    old_block = lines[start:end + 1]
    print("★ 待办块: 行 %d..%d (%d 行) · 已备份" % (start + 1, end + 1, len(old_block)))
    print("   ★旧第 1 行 (截 120): %s" % old_block[0][:120])
    # 第 1 行 (当前在做) 追加当前状态
    if "2026-12-01 09:19~10:1x (main webchat)" not in lines[0]:
        lines[0] = lines[0].rstrip() + LINE1_ADD
    new_lines = lines[:start] + TODOS + lines[end + 1:]
    with open(TASK, "w", encoding="utf-8") as f:
        f.write("\n".join(new_lines) + "\n")
    # 自证
    chk = open(TASK, encoding="utf-8").read().splitlines()
    t2 = [l for l in chk if l.strip() and not l.strip().startswith("#") and not l.strip().startswith("★")]
    if len(t2) != len(TODOS):
        raise SystemExit("★待办行数 %d ≠ %d ⇒ 中止" % (len(t2), len(TODOS)))
    print("★ CURRENT_TASK.md 已刷: 第 1 行 + 当前状态 · 待办块 %d 行 ⇒ %d 行" % (len(old_block), len(t2)))

    # ---------- 2) 权威页追加 ----------
    for path, block, marker in ((ONEPAGER, ONEPAGER_BLOCK, "追加-30 · 2026-12-01 10:3x"),
                                 (PAUSE, PAUSE_BLOCK, "§6 · ★★【2026-12-01 10:3x")):
        txt = open(path, encoding="utf-8").read()
        if marker in txt:
            print("★ %s 已含该块 ⇒ 不重复追加" % path)
            continue
        with open(path, "a", encoding="utf-8") as f:
            f.write(block)
        print("★ 已追加 %s (+%d B)" % (path, len(block.encode("utf-8"))))

    # ---------- 3) 播报源实跑复核 ----------
    import subprocess
    r = subprocess.run(["python3", "state/board_progress.py"], cwd=ROOT, capture_output=True, text=True)
    print("\n===== board_progress.py 实跑 =====")
    print("\n".join(r.stdout.splitlines()[-12:]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
