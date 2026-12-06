#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★ ISS-449 · 「段数不是尺子」裁决落盘器 (★main 2026-12-06 10:3x·★) ★

★**落三处 (★追加式·老字一字未删★)** ★
  ① `state/LESSONS.md`      → ★**L-91** (★新铁律: 段数不是尺子 / 官方板自己 45 unc / 失败必须先分型★) ★
  ② `state/dispatch_log.yaml` → ★一条 main 自己的臂跑记录 (★原子追加 + yaml.safe_load 自证 + 备份★) ★
  ③ `state/CURRENT_TASK.md` → ★一行本轮口径 (★追加式★) ★

★**零写板 · 零落真源表 · 零外发 · 未替老板拍板** ★
★**幂等**: 三处都有「已存在则跳过」守卫 (★重跑不会重复追加★) ★
"""

import hashlib
import os
import shutil
import sys
import time

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
LESSONS = os.path.join(HERE, "LESSONS.md")
DISPATCH = os.path.join(HERE, "dispatch_log.yaml")
CURRENT = os.path.join(HERE, "CURRENT_TASK.md")
RUN = "20261206_1030_main_verdict_segcount"

# ─────────────────────────────────────────────────────────────── ① LESSONS L-91

L91 = """

## ★L-91 · ★★【★「段数不是尺子」: 判两臂是否同一工艺, 必须先找【能区分质量的那几把尺子】, 不是找一个【有差异的量】★】★★
★★**实测 (★2026-12-06 10:1x·main 本机读盘·ISS-449 板那一趟·★)★**: 臂 `trip020h` 的链日志自己写下了一句 ★**「官方链的 stage-1 产物是 17022 段, 当前路由器只出 3601 段 ⇒ ★**路由器代码已漂移** ⇒ 两臂不同工艺 ⇒ ★**链已跑完但产物不能与官方板直接比**」** ★ ⇒ ★**这句话的后半段(不许比)被整个战役当成了纪律用了一个多月·而它的前半段(漂移)本轮实测【不成立】★** ★
★★**三组读数 (★可复算·工具 `state/_apply_20261206_1000_main_segcount_not_a_ruler.py`★)★**:
- ★**官方板自己 = unc 45 / 无铜净 46 / DRC 0** (★`HW/PCB/demo_mainboard.kicad_pcb`·11-06 07:07:17★) ⇒ ★**臂 trip020h = unc 44 / 无铜净 42 / DRC 23** ⇒ ★**在【unc / 无铜净 / DRC / parity】四轴上, 两臂口径一致且臂不劣** ⇒ ★**「不许与官方板直接比」这条禁令自己的依据不成立** ★
- ★**段数差的真因 = 【段粒度/布线风格】**: 每有铜网平均段数 官方 **201.0** vs 臂 **38.7** (★5.2 倍★) · 单网 `CSI_D0_CK_P` 官方 **229 段** vs 臂 **28 段** ⇒ ★**官方板把同一条路在 0.125 栅格上拆得更碎 ⇒ 段数是【工艺指纹】, 不是【质量尺子】** ★
- ★**「路由器代码漂移」也不成立**: `state/gen_pcb_routing.py` = **317,215 B · mtime 11-11 04:33** · ★**全仓 100+ 份副本逐字节同** ⇒ ★**仓里只有一份路由器代码** ⇒ 真实情况 = ★**官方板是 11-06 用更早那版路由器出的, 现在这版 11-11 又改过 ⇒ 这叫【版本不同】, 与通/不通无关** ★
★★**⇒ 通则 ★**:
1. ★**判「A 与 B 是不是同一水平」, 先问【哪几个量能区分质量】(unc / 无铜净 / DRC / parity / 名单差集), 再去看这些量上的差** ⇒ ★**别拿一个【有差异但不区分质量】的量 (段数 / 体积 / 焊盘数 / 铜面积) 去判「不同工艺」** ★
2. ★**★被比较的对象必须是【真源】**: ★**G1 的「布线 45→0」这个 45, 就是官方板自己的 unc 45** ⇒ ★**⇒ 45→0 = 【超越官方板】, 不是「回到官方水平」** ⇒ ★**⇒ 老板拍甲 (硬清单不许降级) = 要求比官方板更好** ⇒ ★**⇒ 官方板有 46 个净没铜, 其中 9 个就在硬清单里 ⇒ 那 7 个「两板都没铜」的网才是真正的必攻项** ★
3. ★**★失败必须先分型再决定加不加旋钮**: ★**臂日志实测「布不动的脚 102 个 = A* 预算耗尽 39 + 真被堵死 63」, 而硬清单那 8 个网的「预算耗尽」计数全是 0 ⇒ 全是几何堵** ⇒ ★**⇒ 加预算 (`PCB_ABUDGET_MULT` 已经是 6) 对硬清单【无效】⇒ 下一刀必须动【机制/布局】** ★
4. ★**★差分对「P 通 N 不通」的几何根因 = 两腿挤在同一层**: ★**官方板 `CSI_D0_CK_P` = F.Cu 158/In2.Cu 71 (69/31) 而 `CSI_D0_CK_N` = In2.Cu 120 (61%)/F.Cu 78 (39%) ⇒ 两腿【层占比互补】; 臂 trip020h 两腿都挤 F.Cu (P 79% / N 100%)** ⇒ ★**⇒ 路由器没有【层选择】机制 ⇒ ⇒ 开关 `PCB_PAIR_LAYERSEL` (默认关 · 全项目从未用过) 就是复刻官方板解法的那把钥匙** ★
★★**⇒ 与 L-89 / L-90 合看**: ★**L-89 = 挪件治不了根; L-90 = 要治「一族的落位」; ★★L-91 = ★★先别在【不存在的问题】(路由器漂移) 上耗机时 —— 先量清楚【官方板自己是什么水平】, 再定目标★** ★ ★
"""

# ────────────────────────────────────────────────── ② dispatch_log 一条 main 记录

DISPATCH_ITEM = """- agent: main
  at: 2026-12-06 10:3x
  brief: '★★[main 板那趟主线 · 裁决 + 两臂起跑 · ISS-449] ★**「官方 stage-1 17022 段 vs 当前 3601 段 ⇒ 路由器漂移 ⇒ 两臂不同工艺 ⇒ 不许与官方板直接比」这条口径【作废】** ★★ (★本机实测: ★官方板自己 unc 45 / 无铜净 46 / DRC 0 ★· ★臂 trip020h unc 44 / 无铜净 42 / DRC 23 ★ ⇒ ★四轴上两臂口径一致且臂不劣 ⇒ ★禁令的依据不成立★; ★段数差是【段粒度】差 (每有铜网平均段数 201.0 vs 38.7 · 单网 229 vs 28) ⇒ ★段数是工艺指纹不是质量尺子★; ★仓里只有一份路由器代码 (317,215 B · 11-11 04:33 · 全仓副本逐字节同) ⇒ 「漂移」不成立★) ★★ ★**⇒ G1 的「布线 45→0」= 【超越官方板】(官方板自己 unc 就 45) ⇒ 老板拍板甲 = 要求比官方板更好 ⇒ 硬清单 29 网里【两板都没铜 7 个】= 真正的必攻项** ★★ ★**⇒ 瓶颈定性: 臂日志「布不动的脚 102 个 = 预算耗尽 39 + 真被堵死 63」, 硬清单那 8 个网【预算耗尽全为 0】⇒ 加预算无效 ⇒ 必须动机制/布局** ★★ ★**⇒ 两个单变量臂已起跑 (setsid 脱离进程组): trip020i = +`PCB_PAIR_LAYERSEL=1` (PID 501696 · 官方板实测两腿层占比互补 ⇒ 让 N 侧优先走 P 少用的层 · 该 env 默认关且全项目从未用过) · trip020j = +`PCB_PAIR_SWAP_RETRY=1` (PID 501956 · 末尾换边实测 0 赢 ⇒ 改在途换边 · 代码守卫让 `PAIR_SWAP_LAST` 自动退位) ⇒ 其余与 trip020h 逐位相同 ⇒ A/B 干净** ★★ ★**自证**: ★只读分析器 `state/_apply_20261206_1000_main_segcount_not_a_ruler.py` `--selftest` rc=0 末行 `★ALL TESTS PASS` (7 正向 + 3 反向) · B1~B6 全文 `state/ROUND_LOG_main_2026-12-06_1010_segcount_not_a_ruler.md` ★ ★★ ★**零写板 · 零落真源表 · 零外发 · 未替老板拍板 (甲口径是老板已拍) · 真板三证未动 (`611b869e…` / 4,940,213 B / 2026-11-06 07:07:17)** ★'
  brief_file: state/ROUND_LOG_main_2026-12-06_1010_segcount_not_a_ruler.md
  issue: ISS-449
  job: 'main webchat 会话 (★非 cron 队列·★main 自跑臂·★零撞车窗口: ISS-449 本就 fixing/owner=main★)'
  redispatch_zombie: false
  status_note: ★ISS-449 status/owner/verify_by 一律不动 (★本条只是追加式注记 + 台账记录·★) ★ 两个臂在飞 trip020i / trip020j (★沙盒·零写板★)
  task_name: main_iss449_verdict_segcount_not_a_ruler_20261206
"""

# ───────────────────────────────────────────────────────────── ③ CURRENT_TASK 一行

CURRENT_LINE = (
    "★★【本 job · main (webchat 会话 · 由 5bd48f25 播报触发) · 2026-12-06 10:3x · task_name main_iss449_verdict_segcount_not_a_ruler_20261206】★★ "
    "★**ISS-449 布线攻关 · 本轮做了三件实事** ★ "
    "★**① 【口径订正】** ★**「官方 stage-1 17022 段 vs 当前 3601 段 ⇒ 路由器漂移 ⇒ 两臂不同工艺 ⇒ 不许与官方板直接比」这条口径【作废】** ★ "
    "(★本机实测: ★官方板自己 unc **45** / 无铜净 **46** / DRC **0** · 臂 trip020h unc **44** / 无铜净 **42** / DRC **23** ⇒ ★四轴上两臂口径一致且臂不劣★ · "
    "★段数差 = 【段粒度】差 (每有铜网平均段数 201.0 vs 38.7) ⇒ 段数是工艺指纹不是质量尺子★ · "
    "★仓里只有一份路由器代码 (317,215 B · 11-11 04:33 · 全仓副本逐字节同) ⇒ 「漂移」不成立★) ★ "
    "★**② 【目标重新钉住】** ★**G1 的「布线 45→0」= 【超越官方板】** ★ (★官方板自己 unc 就 45★) ⇒ ★**硬清单 29 网里【两板都没铜 7 个】= 真正的必攻项** ★ "
    "(`CAM_RESET_N` `CSI_D0_D0_N_SRC` `CSI_D0_D1_N` `CSI_D0_D1_N_SRC` `CSI_D0_D1_P` `CSI_D0_D3_N` `SPI_MISO_BOOT`) ★ "
    "★**③ 【两个单变量臂已起跑】** ★ `trip020i` = +`PCB_PAIR_LAYERSEL=1` (★官方板实测两腿层占比互补 ⇒ 让 N 侧优先走 P 少用的层★ · PID 501696) · "
    "`trip020j` = +`PCB_PAIR_SWAP_RETRY=1` (★末尾换边实测 0 赢 ⇒ 改在途换边★ · PID 501956) ⇒ ★**其余与 trip020h 逐位相同 ⇒ A/B 干净** ★ "
    "⇒ ★**下一轮 (12-06 12:1x 那趟) 盯: ① 两个臂终值 (unc / 硬清单通了几个 / DRC) ② 若都无效 ⇒ 下一刀只能动【生成器落位表】 ③ clrfix 反而把 DRC 从 21 抬到 23 ⇒ 单独查 ④ 板三证未动 ⇒ G1 仍开** ★ "
    "⇒ ★**落盘**: `state/ROUND_LOG_main_2026-12-06_1010_segcount_not_a_ruler.md` (B1~B6) + `state/LESSONS.md` L-91 + `state/issue_log.yaml` (ISS-449 追加式注记 · 走 `state/issue_edit.py` · 其余 442 条逐字未变) + "
    "`state/dispatch_log.yaml` (+1) + `state/_apply_20261206_1000_main_segcount_not_a_ruler.py` (只读分析器 · `--selftest` rc=0 末行 ALL TESTS PASS) + 本行 ⇒ "
    "**零写板 · 零落真源表 · 零外发 · 未替老板拍板 · 零改既有闸判据 · 零写别的 agent 的分片** ★"
)


def md5(path):
    return hashlib.md5(open(path, "rb").read()).hexdigest()


def append_text(path, marker, text, backup_tag):
    """追加式: 幂等 (marker 已在 ⇒ 跳过) + 备份 + 自证 (老前缀逐字节不变)"""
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
    print(f"  ✅ {os.path.basename(path)}: +{len(new)-len(old)} B · 老前缀 {len(old)} B 逐字节不变 · 备份 {os.path.basename(bak)}")
    return True


def main():
    print("★ ISS-449 · 「段数不是尺子」裁决落盘 (★main 2026-12-06 10:3x·★)")
    changed = []

    # ① LESSONS L-91
    if append_text(LESSONS, "★L-91 ·", L91, RUN):
        changed.append("LESSONS.md (+L-91)")

    # ② dispatch_log (原子追加 + yaml 自证 + 条数核对 + 老内容逐字节不变)
    old = open(DISPATCH, encoding="utf-8").read()
    if "main_iss449_verdict_segcount_not_a_ruler_20261206" in old:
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
        # ★★L-41: 追加后必须立刻 yaml.safe_load 自证一次 ⇒ 炸了当场回滚 (★不许等下一个 job 去发现★)★★
        try:
            after = yaml.safe_load(new)
        except Exception as e:
            shutil.copy2(bak, DISPATCH)
            print(f"  ★★dispatch_log 追加后 YAML 解析失败 ({type(e).__name__}) ⇒ ★已从备份回滚★ ⇒ 不留坏文件")
            raise SystemExit(1)
        assert len(after) == n_before + 1, f"★dispatch_log: 条数 {n_before} → {len(after)} ≠ +1 ⇒ 中止★"
        assert after[-1].get("task_name") == "main_iss449_verdict_segcount_not_a_ruler_20261206", "★dispatch_log: 末条不是本条 ⇒ 中止★"
        print(f"  ✅ dispatch_log.yaml: {n_before} → {len(after)} 条 · yaml.safe_load 通过 · 老前缀逐字节不变 · 备份 {os.path.basename(bak)}")
        changed.append(f"dispatch_log.yaml ({n_before}→{len(after)})")

    # ③ CURRENT_TASK
    if append_text(CURRENT, "main_iss449_verdict_segcount_not_a_ruler_20261206", CURRENT_LINE + "\n", RUN):
        changed.append("CURRENT_TASK.md (+1 行)")

    print(f"\n★落盘完成: {changed if changed else '无变化 (幂等)'}")
    print("★零写板 · 零落真源表 · 零外发 · 未替老板拍板")
    return 0


if __name__ == "__main__":
    sys.exit(main())
