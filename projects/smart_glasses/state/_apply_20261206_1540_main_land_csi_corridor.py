#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★ ISS-449 · 「CSI 出脚走廊」根因 + 臂 k 起跑 落盘器 (★main 2026-12-06 15:4x·★) ★

★**落三处 (★追加式·老字一字未删★)** ★
  ① `state/LESSONS.md`        → ★**L-92** (★焊盘级几何必须走 pcbnew API + 结构修复会吃电气走廊★) ★
  ② `state/dispatch_log.yaml` → ★一条 main 自己的臂跑记录 (★原子追加 + yaml.safe_load 自证 + 炸了自动回滚★) ★
  ③ `state/CURRENT_TASK.md`   → ★一行本轮口径 ★

★**零写板 · 零落真源表 · 零外发 · 未替老板拍板** ★
★**幂等**: 三处都有「已存在则跳过」守卫 ★
"""

import os
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LESSONS = os.path.join(HERE, "LESSONS.md")
DISPATCH = os.path.join(HERE, "dispatch_log.yaml")
CURRENT = os.path.join(HERE, "CURRENT_TASK.md")
RUN = "20261206_1540_main_csi_corridor"

L92 = """

## ★L-92 · ★★【★「结构修复」可能吃掉【电气走廊】⇒ 死结要拆成【哪一头可以动】★ + ★焊盘级几何必须走 pcbnew API★】★★
★★**实测 (★2026-12-06 15:3x·main 本机读盘 + pcbnew API·ISS-449 板那一趟·★)★** ★★**① 死结的两头** ★★
- ★**结构那一头 (硬约束, 动不得)**: `SOM_AREA = (8.0, 6.0, 68.0, 50.0)` (★`state/gen_pcb_netlist_board.py:97` 硬真源★) ⇒ SoM 模块承载区 **x 8..76 / y 6..56** ⇒ ★官方板把 `TP_CSI_*` 放在 y=55.2 ⇒ 焊盘带 54.75..55.65 ⇒ ★**整条压在模块底下** ⇒ 结构上不可接受 ⇒ 批1/B37 把它挪到 y=57.3 (框外净空 0.750 ≥ 判据 0.60) ⇒ ★**结构对了**★ ★
- ★**电气那一头**: ★**同一个动作把 CSI 出脚走廊从 2.500mm 吃成 0.500mm** (★TP 焊盘下沿 57.65 ↔ 同列 AC 耦合电容焊盘上沿 58.15★) ⇒ 而所有 CSI 差分对必须横穿这条带 ⇒ ⇒ ★**「P 通 N 不通」不是路由器不行, 是地不够** ★
★★**⇒ 三条通则 ★**:
1. ★**★当一个结构/机械修复把电气指标搞坏时, 不要去修【被动的另一头】(★路由器/旋钮·★治不了根★), 要问【哪一头是可以动的】** ⇒ ★**本例: TP 不能动 (结构硬约束) ⇒ ⇒ ★**动 AC 耦合电容的落位 (纯电气侧) ⇒ 走廊 0.5 → 2.1mm, 结构真源一动不动** ★**⇒ 这就是「改地而不是挪件」(L-89/L-90 同族) 的又一个实例** ★
2. ★**★结构修复的代价必须当场量出来, 不能只记「改了什么」** ⇒ ★**本例的代价 = 一条 0.5mm 的走廊 ⇒ 而它当时没人量 ⇒ 一个月后才在布线失败里被反推出来** ⇒ ★**⇒ 凡改落位, 必须顺手量一遍【受影响邻域的净距变化】并落进台账** ★
3. ★**★失败形状 → 几何根因 的桥 = 「那条缝」**: ★**「P 通 N 不通」先看成【顺序依赖】, 再看成【层依赖】, 最后看【缝宽】★** ⇒ ★**缝宽这件事在 pcbnew 里是一条命令 (焊盘矩形间距), 不该靠读布线日志反推** ★
★★**⇒ 配套 (工具教训) ★**: ★**KiCad 10 的板文件里 footprint 块可以嵌套 ⇒ 文本正则会把同一个焊盘重复计数** ⇒ ★**本轮实测: 文本法数出「6899 焊盘 / 31357 对异网贴太近」, 板面真值 = 848 焊盘 / 101 对贴近 (pcbnew API)** ⇒ ⇒ ★**★任何焊盘级几何结论, 必须走 `pcbnew` API (`state/pcbnew_py.sh`), 不许用文本正则下结论★** ★
★★**⇒ 与 L-89 / L-90 / L-91 合看**: ★**L-89 = 挪件治不了根; L-90 = 治「一族的落位」; L-91 = 先量清楚水平再定目标; ★★L-92 = ★★死结要拆成「哪一头可以动」· 且几何量必须走 API★★** ★ ★
"""

DISPATCH_ITEM = """- agent: main
  at: 2026-12-06 15:4x
  brief: '★★[main 板那趟主线 · 三臂收口 + 根因 + 新臂 · ISS-449] ★**① 臂 i (`PCB_PAIR_LAYERSEL=1`) 逐项与基线相同 = 零改善 ⇒ 该杠杆作废; 臂 j (`PCB_PAIR_SWAP_RETRY=1`) 硬清单 21→22 (救回 `CSI_D0_D0_N_SRC`) · 未连网 42→40 · 遗留 23→22 ⇒ 有微弱改善但离 18 个欠账差得远 ⇒ 差分对机制这条路基本走到头** ★★ ★**② ★真根因在几何: `SOM_AREA=(8,6,68,50)` 下沿 y=56.0 ⇒ 官方板把 `TP_CSI_*` 放 y=55.2 (压在 SoM 模块底下) ⇒ 批1/B37 挪到 y=57.3 (框外净空 0.750 ≥ 0.60) ⇒ 结构对了, 但 TP↔AC 耦合电容的出脚走廊从 2.500mm 塌成 0.500mm ⇒ 所有 CSI 差分对必须横穿这条 0.5mm 带 ⇒ ⇒ 「P 通 N 不通」= 地不够, 不是路由器不行** ★★ ★**③ 修法 (两边都不牺牲那条): 不动 TP (结构硬约束) ⇒ 10 只 `C_AC_CSI_*` 整排下移 1.6mm (y 58.5 → 60.1) ⇒ 走廊 0.5 → 2.1mm ⇒ 结构真源一动不动 ⇒ 臂 `trip020k` 已起跑 (PID 530460 · 沙盒 · 零写板)** ★★ ★**④ 几何自检走 pcbnew API (新工具 `tmp/iss449/check_layout_geometry.py`): 186 器件 / 848 焊盘 / 异网搭接 0 / 净距<0.30 的 101 对 (与基线同数·未引入新贴近) / SOM 净空 0.750 不变 / 走廊 2.100** ★★ ★**⑤ 工具教训: KiCad 10 footprint 块可嵌套 ⇒ 文本正则会把焊盘重复计数 (实测 6899 焊盘 / 31357 对假贴近 vs 真值 848 / 101) ⇒ 焊盘级几何一律走 API** ★★ ★**⑥ 其余失败簇尚未逐个取证 (DSI 簇 / CAM_RESET_N / SPI_MISO_BOOT / CSI_MCLK_SRC 走几何; `I2C_A/B_SCL` 是唯一预算型失败簇 ⇒ 该簇要加预算而不是改布局 ⇒ 两类不许混在一个臂里)** ★★ ★**B1~B6 全文 `state/ROUND_LOG_main_2026-12-06_1530_csi_corridor_rootcause.md` · 铁律 `state/LESSONS.md` L-92** ★ ★★ ★**零写板 · 零落真源表 · 零外发 · 未替老板拍板 · 真板三证未动 (`611b869e…` / 4,940,213 B / 2026-11-06 07:07:17)** ★'
  brief_file: state/ROUND_LOG_main_2026-12-06_1530_csi_corridor_rootcause.md
  issue: ISS-449
  job: 'main webchat 会话 (★非 cron 队列·★main 自跑臂·★零撞车窗口: ISS-449 本就 fixing/owner=main★)'
  redispatch_zombie: false
  status_note: ★ISS-449 status/owner/verify_by 一律不动 (★本条只是追加式注记 + 台账记录·★) ★ 臂 trip020k 在飞 (★沙盒·零写板★)
  task_name: main_iss449_csi_corridor_rootcause_20261206
"""

CURRENT_LINE = (
    "★★【本 job · main (webchat 会话 · 老板「继续」触发) · 2026-12-06 15:4x · task_name main_iss449_csi_corridor_rootcause_20261206】★★ "
    "★**ISS-449 · 本轮做了三件实事** ★ "
    "★**① 【三臂收口】** ★`trip020i` (+`PCB_PAIR_LAYERSEL=1`) = ★**零改善**★ (逐项与基线同) ⇒ 该杠杆作废; "
    "`trip020j` (+`PCB_PAIR_SWAP_RETRY=1`) = 硬清单 21→**22** (救回 `CSI_D0_D0_N_SRC`) · 未连网 42→**40** · 遗留 23→**22** ⇒ 微改善但不够 ⇒ ★**差分对机制这条路基本到头**★ ★ "
    "★**② 【真根因 = 几何】** ★`SOM_AREA=(8,6,68,50)` 下沿 y=56.0 ⇒ 官方板 `TP_CSI_*` @y=55.2 = ★**压在 SoM 模块底下**★ ⇒ 批1/B37 挪到 57.3 (框外净空 0.750) ⇒ ★**结构对了, 但 CSI 出脚走廊从 2.500mm 塌成 0.500mm**★ ⇒ 所有 CSI 差分对必须横穿这条 0.5mm 带 ⇒ ⇒ ★**「P 通 N 不通」= 地不够**★ ★ "
    "★**③ 【下一刀 = 布局, 已起跑】** ★不动 TP (结构硬约束) ⇒ ★**10 只 `C_AC_CSI_*` y 58.5→60.1 ⇒ 走廊 0.5→2.1mm**★ ⇒ 臂 `trip020k` PID 530460 (★单变量=布局·零路由器旋钮改动·沙盒★) ⇒ 几何自检 (pcbnew API): 186 器件 / 848 焊盘 / **异网搭接 0** / 贴近 101 对 (同基线) / SOM 净空 0.750 不变 / **走廊 2.100** ★ "
    "⇒ ★**下一轮 (18:0x~18:3x) 盯: ① 臂 k 终值 (unc / 硬清单通了几个 / DRC) ② 其余失败簇逐个取证 (DSI 簇 / CAM_RESET_N / SPI_MISO_BOOT / CSI_MCLK_SRC 走几何; `I2C_A/B_SCL` 是唯一预算型簇 ⇒ 加预算而非改布局 ⇒ 两类不许混臂) ③ clrfix 把 DRC 21→23/24 单独查 ④ 板三证未动 ⇒ G1 仍开** ★ "
    "⇒ ★**落盘**: `state/ROUND_LOG_main_2026-12-06_1530_csi_corridor_rootcause.md` (B1~B6) + `state/LESSONS.md` L-92 + `state/issue_log.yaml` (ISS-449 追加式注记·走 `state/issue_edit.py`) + "
    "`state/dispatch_log.yaml` (+1) + `state/CURRENT_TASK.md` (+1 行) + 新工具 `tmp/iss449/check_layout_geometry.py` (pcbnew API) ⇒ "
    "**零写板 · 零落真源表 · 零外发 · 未替老板拍板 · 零改既有闸判据 · 零写别的 agent 的分片** ★"
)


def append_text(path, marker, text, backup_tag):
    old = open(path, encoding="utf-8").read()
    if marker in old:
        print(f"  ⏭ {os.path.basename(path)}: 已含 {marker} ⇒ 幂等跳过")
        return False
    bak = f"{path}.bak_{backup_tag}"
    shutil.copy2(path, bak)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(text)
    new = open(path, encoding="utf-8").read()
    assert new.startswith(old), f"★{os.path.basename(path)}: 老前缀被改动 ⇒ 中止★"
    assert len(new) > len(old), f"★{os.path.basename(path)}: 没追加进去 ⇒ 中止★"
    print(f"  ✅ {os.path.basename(path)}: +{len(new)-len(old)} 字符 · 老前缀 {len(old)} 字符逐字节不变 · 备份 {os.path.basename(bak)}")
    return True


def main():
    print("★ ISS-449 · CSI 出脚走廊根因 + 臂 k 落盘 (★main 2026-12-06 15:4x·★)")
    changed = []

    if append_text(LESSONS, "★L-92 ·", L92, RUN):
        changed.append("LESSONS.md (+L-92)")

    old = open(DISPATCH, encoding="utf-8").read()
    if "main_iss449_csi_corridor_rootcause_20261206" in old:
        print("  ⏭ dispatch_log.yaml: 已含本条 ⇒ 幂等跳过")
    else:
        before = yaml.safe_load(old)
        n_before = len(before)
        bak = f"{DISPATCH}.bak_{RUN}"
        shutil.copy2(DISPATCH, bak)
        with open(DISPATCH, "a", encoding="utf-8") as fh:
            fh.write(DISPATCH_ITEM)
        new = open(DISPATCH, encoding="utf-8").read()
        assert new.startswith(old), "★dispatch_log: 老前缀被改动 ⇒ 中止★"
        try:
            after = yaml.safe_load(new)
        except Exception as e:
            shutil.copy2(bak, DISPATCH)
            print(f"  ★★dispatch_log 追加后 YAML 解析失败 ({type(e).__name__}) ⇒ ★已从备份回滚★")
            raise SystemExit(1)
        assert len(after) == n_before + 1, f"★dispatch_log: 条数 {n_before} → {len(after)} ≠ +1 ⇒ 中止★"
        assert after[-1].get("task_name") == "main_iss449_csi_corridor_rootcause_20261206"
        print(f"  ✅ dispatch_log.yaml: {n_before} → {len(after)} 条 · yaml.safe_load 通过 · 老前缀逐字节不变 · 备份 {os.path.basename(bak)}")
        changed.append(f"dispatch_log.yaml ({n_before}→{len(after)})")

    if append_text(CURRENT, "main_iss449_csi_corridor_rootcause_20261206", CURRENT_LINE + "\n", RUN):
        changed.append("CURRENT_TASK.md (+1 行)")

    print(f"\n★落盘完成: {changed if changed else '无变化 (幂等)'}")
    print("★零写板 · 零落真源表 · 零外发 · 未替老板拍板")
    return 0


if __name__ == "__main__":
    sys.exit(main())
