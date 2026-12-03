#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★【2026-12-04 03:4x · main (boss webchat lane) · 第 0.5 步任务书【开工前就绪核对】+ 两处补正★★

★**本轮核对出来的东西 (★全部本机实读★)** ★
  ① ★任务书引用的路径【逐条存在性核对 ⇒ 全在盘上】★ (★`state/arm_fresh_readings.sh` · `tmp/iss447/chain/final_chain.kicad_pcb`
     · `tmp/iss447/ctrl_chain/final_chain.kicad_pcb` · `logs/iss428/c4_disposition_landing_45.json`
     · `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` · `state/_iss277_build_preflight.py`★)
  ② ★★**补正 1 (★会让臂扑街的地方★)**: ★**`PCB_PART_POS` 不是生成器里的硬表, 是【环境变量】** ——
     `state/gen_pcb_netlist_board.py:160` 读 `os.environ.get("PCB_PART_POS")` ⇒ ★**20 个钉位的真源 = 各臂脚本里的那一串环境变量**
     (★实例: `state/v76s10_arms.sh` 里 `PCB_PART_POS="R_SEL_D3_P:5.50,3.0;…;R_SEL_D0_N:38.35,3.0"` + `PCB_PART_POS="$DSI;$CSI"★)
     ⇒ ★**⇒ 布局修正的落点 = 【臂脚本里改这个串】, 不是改生成器★** ⇒ ★**而当前这串正好就是那个「左上块」(★x 5.50..38.35 / y 3.0★) ⇒ ⇒ 根因就在这一串里★** ★
  ③ ★★**补正 2 (★会让臂违规或漏做的地方★)**: ★**`B42` 那一条要拆成两半** ——
     ★**板面那半** (★8 焊盘 land + pad→net 重排 + 拆 `BAT_GATE` 共网·★) ⇒ ★**臂里能做, 且【J1 的布线读数不受符号那半影响】** ★
     ★**符号那半** (★「符号补 8 脚 ⇒ 网表 + 脚表两张真源表落表」·★) ⇒ ★**臂里做不了 (T2 零落表) ⇒ 留在正式那一趟的落表侧** ★
     ⇒ ★**⇒ 臂: 只做板面那半, 【不许为了做符号去动那三张表】, 也不许因为做不了符号就漏做板面那半** ★
  ④ ★**乙组那 6 条 (落表侧) 不影响布线读数** ⇒ ★**臂不必等落表侧那一步, 可以在 7 条决策落地后独立跑** ★
  ⑤ ★**探针里的 `state/gen_pcb_parts_spec.py` 不存在** (★我的探针误列·★任务书没引用它·★) ⇒ ★**记一笔, 免得后来人照探针去跑** ★

★**落盘**: 任务书追加 §6 · round log 追加一段 · 记忆追加一段 · 全部追加式 · 零写板 · 零落表
"""

import hashlib
import io
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
WS = os.path.abspath(os.path.join(PROJ, "..", ".."))
BRIEF_PATH = os.path.join(PROJ, "state", "BOARD_TRIP_SANDBOX_ARM_BRIEF_2026-12-04.md")
RLOG_PATH = os.path.join(PROJ, "state", "ROUND_LOG_main_2026-12-04_0300_trip_21of21_risk.md")
MEM_PATH = os.path.join(WS, "memory", "2026-12-04.md")
BOARD = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
TS = time.strftime("%Y%m%d_%H%M%S")
PID = os.getpid()


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def atomic_write(path, text):
    assert len(path) < 200 and "\n" not in path, "★路径形状不对 (★疑似把内容当路径传★): %r" % path[:120]
    d = os.path.dirname(path)
    tmp = os.path.join(d, ".tmp_%s_%d_%s" % (os.path.basename(path), PID, TS))
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


BRIEF_SECTION = """
---

## ★★6 · ★★【★2026-12-04 03:4x · main 开工前就绪核对 (★本机实读·★)★★】★★

★**① 任务书引用的路径逐条核对 ⇒ 全在盘上** ★ (★`state/arm_fresh_readings.sh` · `tmp/iss447/chain/final_chain.kicad_pcb` · `tmp/iss447/ctrl_chain/final_chain.kicad_pcb` · `logs/iss428/c4_disposition_landing_45.json` · `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` · `state/_iss277_build_preflight.py` ★) ⇒ ★**开跑前不必再找路径** ★

★**★★② 补正 (★会让臂扑街的地方★): `PCB_PART_POS` 是【环境变量】, 不是生成器里的硬表 ★★** ★
- ★**实读**: ★**`state/gen_pcb_netlist_board.py:160` = `_pp = (os.environ.get("PCB_PART_POS", "") or "").strip()`** ★
- ★**⇒ 20 个钉位的真源 = 【各臂脚本里的那一串环境变量】**: ★**实例 `state/v76s10_arms.sh`: `PCB_PART_POS="R_SEL_D3_P:5.50,3.0;…;R_SEL_D0_N:38.35,3.0"` 与 `PCB_PART_POS="$DSI;$CSI"` (★10 个 R_SEL_* + TP_DSI_* 两个串★)** ★
- ★**★★⇒ 布局修正的落点 = 【臂脚本里改这个串】, 不是改生成器 ★★** ⇒ ★**⇒ 而当前这串正好就是那个「左上块」(★x 5.50..38.35 / y 3.0·正是压住 x21..35 那条纵向走廊的那一排★) ⇒ ⇒ ★**根因就在这一串里** ★
- ★**★用法**: ★**`PCB_PART_POS="REF:x,y[,rot]"` (★分号隔开·★rot 可选·★) ⇒ ★**臂脚本里设这个环境变量, 再跑生成器重出板副本** ★

★**★★③ 补正 (★会让臂违规或漏做的地方★): `B42` 那一条要拆成两半 ★★** ★
| ★**半** ★ | ★**内容** ★ | ★**臂里做不做** ★ |
|---|---|---|
| ★**板面那半** ★ | ★**8 焊盘 land + pad→net 重排 (★pad1-3=源极侧 / pad4=栅极侧 / pad5-8+中心EP=漏极侧·★) + 拆 `BAT_GATE` 共网 (★两只各挂各的栅网·★)** ★ | ★**做** ★ ★**J1 的布线读数只看板上的焊盘与网 ⇒ 不受符号那半影响** ★ |
| ★**符号那半** ★ | ★**「符号补 8 脚 ⇒ 网表 + 脚表两张真源表落表」** ★ | ★**不做** ★ (★T2 零落表·★) ⇒ ★**留在正式那一趟的落表侧** ★ |
⇒ ★**⇒ 臂: 只做板面那半 · 【不许为了做符号去动那三张表】· 也不许因为做不了符号就漏做板面那半** ★

★**★④ 乙组那 6 条 (落表侧) 不影响布线读数 ⇒ 臂不必等落表侧那一步 ★** ★ (★`B04` R_SUPV_DIV 置 DNP = 纯表侧 · `B21` C_REGN 值 = 充电板 · `B22`/`B23` = 充电板那一趟 · `B24` Q_PG 选型 = land 不变 · `B30` LED 亮度 = 只重出 BOM, footprint 不变★) ⇒ ★**⇒ 7 条决策落地后, 臂可以独立跑** ★

★**★⑤ 一笔备忘 (★别照我的探针去跑★)★**: ★**`state/gen_pcb_parts_spec.py` 【不存在】** (★它只是我探针列表里误列的一个·★任务书本身没引用它·★) ⇒ ★**真源是 `HW/check_step1_parts_spec.py` + `HW/SCHEMATIC_V1_SPEC.json`** ★
"""

RLOG_ADD = """
★**★补记 (★03:4x 开工前就绪核对·★)★**: ★**任务书引用的路径逐条核对 ⇒ 全在盘上**; ★**抓出两处会让臂扑街的地方并已补进任务书 §6★**: ★**① `PCB_PART_POS` 是【环境变量】(`state/gen_pcb_netlist_board.py:160` 读 `os.environ`) ⇒ 20 个钉位的真源 = 各臂脚本里那一串 ⇒ 布局修正的落点是【臂脚本】不是生成器 ⇒ 而当前那串 (★`state/v76s10_arms.sh`: `R_SEL_D3_P:5.50,3.0;…;R_SEL_D0_N:38.35,3.0`★) 正是压住 x21..35 纵向走廊的那个左上块 ⇒ 根因就在这一串里**; ★**② `B42` 要拆两半: 板面那半 (8 焊盘 land + pad→net + 拆 `BAT_GATE`) 臂里做且【J1 读数不受符号影响】, 符号那半 (网表+脚表落表) 臂里做不了 ⇒ 留正式那一趟的落表侧 ⇒ 不许为做符号去动那三张表, 也不许因做不了符号就漏做板面那半**; ★**③ 乙组 6 条 (落表侧) 不影响布线读数 ⇒ 臂不必等落表侧那一步**; ★**④ 备忘: `state/gen_pcb_parts_spec.py` 不存在 (探针误列·任务书没引用) ⇒ 真源是 `HW/check_step1_parts_spec.py` + `HW/SCHEMATIC_V1_SPEC.json`** ★
"""

MEM_ADD = """
- **第 0.5 步任务书开工前就绪核对 (03:4x)**: 引用路径全在盘上; 抓出两处会让臂扑街的地方并补进任务书 §6 —— ① **`PCB_PART_POS` 是环境变量** (`state/gen_pcb_netlist_board.py:160` 读 `os.environ`) ⇒ **20 个钉位的真源 = 各臂脚本里那一串** ⇒ **布局修正落点是臂脚本不是生成器** ⇒ 而当前那串 (`state/v76s10_arms.sh`: `R_SEL_D3_P:5.50,3.0;…;R_SEL_D0_N:38.35,3.0`) **正是压住 x21..35 纵向走廊的左上块 ⇒ 根因就在这一串里**; ② **`B42` 要拆两半**: 板面那半 (8 焊盘 land + pad→net + 拆 `BAT_GATE`) 臂里做、**J1 读数不受符号影响**; 符号那半 (网表+脚表落表) 臂里做不了 ⇒ 留正式那一趟落表侧 ⇒ **不许为做符号动那三张表, 也不许因做不了符号就漏做板面那半**; ③ 乙组 6 条不影响布线读数 ⇒ 臂不必等落表侧; ④ 备忘 `state/gen_pcb_parts_spec.py` 不存在 (探针误列) ⇒ 真源 `HW/check_step1_parts_spec.py` + `HW/SCHEMATIC_V1_SPEC.json`。
"""


def main():
    before = (md5(BOARD), os.path.getsize(BOARD))

    bt = open(BRIEF_PATH, encoding="utf-8").read()
    if "## ★★6 · ★★【★2026-12-04 03:4x" not in bt:
        shutil.copy2(BRIEF_PATH, "%s.bak_%s_%d_main_add_s6" % (BRIEF_PATH, TS, PID))
        atomic_write(BRIEF_PATH, bt + BRIEF_SECTION)
        assert open(BRIEF_PATH, encoding="utf-8").read().startswith(bt[:200]), "任务书前缀自证失败"
    print("任务书: %s · %d B" % ("§6 已追加" if "## ★★6 · ★★【★2026-12-04 03:4x" in open(BRIEF_PATH, encoding='utf-8').read() else "跳过", os.path.getsize(BRIEF_PATH)))

    rt = open(RLOG_PATH, encoding="utf-8").read()
    if "★补记 (★03:4x 开工前就绪核对" not in rt:
        shutil.copy2(RLOG_PATH, "%s.bak_%s_%d_main_add_readiness" % (RLOG_PATH, TS, PID))
        atomic_write(RLOG_PATH, rt + RLOG_ADD)
        assert open(RLOG_PATH, encoding="utf-8").read().startswith(rt[:200]), "round log 前缀自证失败"
    print("ROUND_LOG: %s · %d B" % ("补记已追加" if "★补记 (★03:4x 开工前就绪核对" in open(RLOG_PATH, encoding='utf-8').read() else "跳过", os.path.getsize(RLOG_PATH)))

    mt = open(MEM_PATH, encoding="utf-8").read() if os.path.exists(MEM_PATH) else ""
    if "第 0.5 步任务书开工前就绪核对 (03:4x)" not in mt:
        atomic_write(MEM_PATH, mt + MEM_ADD)
        assert open(MEM_PATH, encoding="utf-8").read().startswith(mt[:200]), "memory 前缀自证失败"
    print("memory: %s" % ("已追加" if "第 0.5 步任务书开工前就绪核对 (03:4x)" in open(MEM_PATH, encoding='utf-8').read() else "跳过"))

    after = (md5(BOARD), os.path.getsize(BOARD))
    if after != before:
        print("FATAL: 板三证变了 %s -> %s" % (before, after), file=sys.stderr)
        return 2
    print("板三证跑前跑后逐字一致: md5=%s size=%d" % after)
    return 0


if __name__ == "__main__":
    sys.exit(main())
