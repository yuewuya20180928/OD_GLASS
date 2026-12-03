#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★【2026-12-04 03:2x · 补跑: 任务书 + round log + 记忆 §8 + LESSONS L-79】★
★**第三次踩同一个坑** (★把「路径变量」和「内容变量」用同一个名字 ⇒ atomic_write(path, text) 把正文当路径传 ⇒ Errno 36★)
⇒ ★**本脚本加防呆断言**: ★写盘前 `assert len(path) < 200 and "\n" not in path` ⇒ 路径/内容串了当场报错, 而不是把整篇正文当文件名★
⇒ ★**且这次写进铁律 L-79** (★同一坑踩三次 ⇒ 不是粗心, 是【工具形状】的问题⇒ 必须改形状, 不能只改注意力★)★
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
LESSONS_PATH = os.path.join(PROJ, "state", "LESSONS.md")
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
    # ★★防呆: 路径与内容串了当场报错 (★第 3 次踩同一个坑之后加的·★)★★
    assert len(path) < 200 and "\n" not in path, "★路径形状不对 (★疑似把内容当路径传★): %r" % path[:120]
    d = os.path.dirname(path)
    tmp = os.path.join(d, ".tmp_%s_%d_%s" % (os.path.basename(path), PID, TS))
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


BRIEF_TEXT = """# ★★「板那一趟」第 0.5 步 · 零写板沙盒验证臂 · 任务书 (★备而不派·★等老板回 D1~D7★)★★

<!-- boardtrip-sandbox-arm-brief/v1 -->

★**一句话**: ★**在副本上把「板面内容 + 布局修正 + 老板拍定的 7 条」一起做掉并布线, 然后给出「必须布通 21 行」的可达判决 —— ★**目的是在动真板之前, 把那一趟唯一的验收数字验出来**★** ★

★**★为什么不许直接开板 (★本轮实跑查实·★见 `state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md` §2quater 与工作包 §G-8·★)★**:
- ★**官方板的 43 个未连网网名 == C4 全集 (必须布通 20 + 遗留 23) 逐字相等 ⇒ 那 20 个「必须布通」的网, 官方板上一个都没布通过** ★
- ★**仅有的两个沙盒数据点 (★ISS-447 终态·链后终板★): 修正臂 通 10/21 · 对照臂 通 12/21 ⇒ 离 21/21 差 9~11 条** ★
- ★**⇒ 「21/21」至今零证据; 而「板面内容 + 布局 + 布线同批」这个组合从来没人跑过 ⇒ 「不可达」也是零证据** ★
- ★**⇒ 投板后才发现不可达 ⇒ 只有两条烂尾路 (带遗留投 = 改老板的桶 / 重画 = 板 md5 变第二次) ⇒ ⇒ 先在副本上验 = 唯一不浪费那次允许板改的做法** ★

---

## ★★0 · ★★铁律 (★违反即废件★)★★

| ★**条** ★ | ★**内容** ★ |
|---|---|
| ★**T1** ★ | ★**零写板**: ★**全程在副本上做** (★沙盒臂板落在项目盘 `tmp/` 下, ★★不许覆盖/移动/改名 `HW/PCB/demo_mainboard.kicad_pcb`★★) ⇒ ★**跑前跑后必须给出真板三证 (md5 / size / mtime) 逐字节一致的回读** ★ |
| ★**T2** ★ | ★**零落表**: ★**`HW/netlist_v1.csv` / `HW/netlist_v1_pins.csv` / `HW/BOM_v1.csv` 一个字节都不许动** (★板面内容要改的是板, 不是那三张表★) ★ |
| ★**T3** ★ | ★**零改既有闸判据** (★只许新建本臂专用闸 + selftest·★) ★ |
| ★**T4** ★ | ★**零改 C4 桶值 / 零改「必须布通」清单 / 零往遗留清单里加东西** (★遗留只许变少★) ★ |
| ★**T5** ★ | ★**零外发 · 零采购 · 不代老板拍板** ★ |
| ★**T6** ★ | ★**不许自行降标准**: ★**不达标就逐条点名交回, 不许把「大概能通」写成「通」** ★ |
| ★**T7** ★ | ★**不许把中间态板当成结果**: ★**臂板只作读数用, 不许出 Gerber / 不许进投产包 / 不许进留证链** ★ |

---

## ★★1 · ★★输入 (★等老板回函后才有·★)★★

★**① 老板拍定的 D1~D7** (★need key 与建议默认值见 `state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md`·★**回函改了哪一条, 就用改后的值**★)
★**② 板面内容 (甲组 30 条)**: ★**逐条动作与判据 = 板侧项全集页 `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` (★42 条 item 的 9 个字段·★生成器 `state/_iss277_build_preflight.py`·★) ★**
★**③ 布局修正**: ★**根因 = `PCB_PART_POS` 把 `R_SEL_*` 挪到左上 (x 5.5..38.35 / y 3.0) ⇒ 纵向走廊 x21..35 / y6..60 穿 `SOM_AREA=(8,6,68,50)` ⇒ 几何上必布不通** ★
★**④ 基线臂**: ★**ISS-447 两臂 (`tmp/iss447/chain/final_chain.kicad_pcb` = 修正臂 · `tmp/iss447/ctrl_chain/final_chain.kicad_pcb` = 对照臂) ⇒ 用作「不退化」的对比基线** ★

---

## ★★2 · ★★步骤 (★顺序不可换★)★★

1. ★**在副本上落板面内容** (★生成器侧改 + 重出板副本·★不许手改板文件·★) ★
2. ★**在副本上落布局修正** (★改 `PCB_PART_POS` 钉位 + 相关落位·★) ★
3. ★**布线** (★用现役路由配方·★记录路由器版本 sha256·★) ★
4. ★**fresh DRC** (★一律走 `state/arm_fresh_readings.sh` 取 fresh·★★不许用上一步的输入 DRC 当结果★★) ★
5. ★**读数** (★板级读数: 直接从板文件 + fresh DRC 算·★★日志级「✔ 通」不算数★★) ★
6. ★**交卷**: ★**判决 + 逐条点名 + 四个硬判据的读数 + 自建闸的 rc/selftest + 真板三证回读** ★

---

## ★★3 · ★★判决口径 (★预先定死·★执行方不许挑★)★★

| ★**#** ★ | ★**判据** ★ | ★**读数来源** ★ |
|---|---|---|
| ★**J1** ★ | ★**「必须布通」21 行【一条都不许未连网】(★行级·★C4 真源 `logs/iss428/c4_disposition_landing_45.json`★) ★ | ★板文件 + fresh DRC 的 `unconnected_items` ★ |
| ★**J2** ★ | ★**fresh DRC violations = 0** ★ | ★fresh DRC json ★ |
| ★**J3** ★ | ★**清单外零铜不退化** (★对比基线臂: 零铜网数 / 差分单边零铜对数 / 退铜名单 / 差分死腿, 逐项不增·★「总数持平但拆碎别的」也算退化·★) ★ | ★板级读数 ★ |
| ★**J4** ★ | ★**真板三证跑前跑后逐字节不变** ★ | ★`md5sum` + `stat` ★ |

★**★达标 = J1~J4 全绿 ⇒ 「可以开板那一趟」; ★不达标 = 逐条点名「哪一条没通 + 为什么不通」交回 main ⇒ ★**不许自行降标准 / 不许改 C4 桶值 / 不许登记遗留**★ ⇒ ★**由 main 把「必须布通」清单那一栏的事带回给老板 (★那一栏本来就是老板的·ISS-433 §7·遗留只许变少·★)** ★

---

## ★★4 · ★★交卷清单 (★缺一件不算交卷★)★★

1. ★**判决行**: ★**达标 / 不达标 (★二者只能选一个·★不许写「基本达标」★) ★**
2. ★**J1 的逐条读数**: ★**21 行逐条「通/未通 + 段数 + 长度 + 焊盘数 + unc 计数」 (★照 ISS-447 交卷页 §B2-3 的表格口径·★) ★**
3. ★**未通项的归因**: ★**逐条写「根因在哪一层 (★板面内容 / 布局 / 路由器 / 物理不可达·★)」+ 证据 (★读数级 or [0数据]·★) ★**
4. ★**J2/J3/J4 的读数** + 与基线臂的逐项对比表 ★
5. ★**自建闸** (★本臂专用·★带 `--selftest` 且反向用例 ≥6 条·★) + 其 rc/selftest rc ★
6. ★**真板三证回读** (★md5 / size / mtime 跑前跑后逐字一致·★) ★
7. ★**零外发 / 零采购 / 未代拍 的自证** ★

---

## ★★5 · ★★已知坑 (★从 ISS-447 抄来的·★别再踩★)★★

- ★**链产物必须连它自己的 `.kicad_pro` 一起拷** ⇒ ★**否则 DRC 假红 199 条 `track_width` (★211→12·★)★** ★
- ★**留证一律走 fresh DRC** (★`state/arm_fresh_readings.sh`·★同名 `.drc.json` 是上一步的输入 DRC·★) ★
- ★**裸臂板 ≠ 链后终板** (★同一臂两种读数差很大: 未连网 41条/34网名 → 33条/28网名·零铜网 18→16·DRC 10→12·★) ⇒ ★**每个数必须标清取自哪一层** ★
- ★**路由器工艺漂移**: ★**官方 stage-1 = 17,022 段 / 官方终板 18,092 段 vs 臂板路由产物 ≈ 3,005 段 (★差 6.0 倍★) ⇒ ★**臂板与官方板不可直接比, A/B 只能两臂互比** ★
- ★**「unconnected 变少」不等于板子更好** ⇒ ★**必须同时看零铜网数 + 差分单边零铜对数** ★
- ★**读数必须带级别标签** (★板级/日志级/推算级·★) ⇒ ★**漏标的读数不可验收** ★
"""

RLOG_TEXT = """# ★★ROUND LOG · 2026-12-04 03:0x · main (boss webchat lane) · 第 8 件事: 「必须布通 21/21」零证据 ⇒ 备零写板验证臂 ★★

★**一句话**: ★**本轮查实: 官方板 43 个未连网网名 == C4 全集 (必须布通 20 + 遗留 23) 逐字相等 ⇒ 那 20 个「必须布通」的网在官方板上从未布通过; 而仅有的两个沙盒数据点 (10/21 · 12/21) 差 9~11 条 ⇒ 「21/21」至今零证据 ⇒ ⇒ 那一趟前面要加一个【零写板】的沙盒验证臂 (★任务书已备好·备而不派·★)** ★

★**边界**: ★**零写板 · 零落表 · 零改闸判据 · 零改 C4 桶值 · 零外发 · 未代拍任何桶值** ★

---

## ★★1 · ★★本轮实跑的读数 (★本机实读·零抄报告·★)★★

| ★**项** ★ | ★**读数** ★ | ★**级别** ★ |
|---|---|---|
| ★官方板未连网 ★ | ★**45 items / 43 网名** (★`state/official_18092_unc.drc.json`·violations n=0·18092 段留证★) ★ | ★板级留证 ★ |
| ★C4 真源 ★ | ★**必须布通 21 行 / 20 网名 + 其余 24 行 / 23 网名 = 43 网名** (★`logs/iss428/c4_disposition_landing_45.json`·本机实算★) ★ | ★真源 ★ |
| ★★对拍★★ ★ | ★**官方板 43 网名 == C4 全集: True** · 必须布通(20) 里官方板仍未连 = **20** · C4 有但官方板已连通 = **无** · 官方板有但 C4 没有 = **无** ⇒ ★**那 20 个网从未布通过** ★ | ★[实测] ★ |
| ★沙盒两臂 (终态·链后终板) ★ | ★修正臂 **通 10/21 (未通 11)** · 对照臂 **通 12/21 (未通 9)** (★`logs/iss447/27_board_ab_fix_vs_ctrl.txt`★) ★ | ★板级 ★ |
| ★板三证 (跑前 = 跑后) ★ | ★md5 `611b869e13518c3c023fb178f91a0075` · 4,940,213 B · mtime `2026-11-06 07:07:17.362193413` ★ | ★[实测] ★ |
| ★三张真源表 ★ | ★网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…` (★跑前跑后逐字节未动★) ★ | ★[实测] ★ |

---

## ★★2 · ★★结论与动作 ★★

★**⇒ 「必须布通 21/21」是 G1 的判据, 至今【零证据可达】; 而「不可达」也是零证据 (★那两臂没带板面内容与那 7 条·★) ⇒ ★**⇒ 唯一不浪费那次允许板改的做法 = 动板之前在副本上把这一数验出来** ★
★**⇒ 顺序多一步 (★范围不变★)**: ★**第 0 步 (已完成) → 第 0.5 步 (新增·零写板沙盒臂) → 落表侧 → 板面内容 → 布局 → 布线 → 交付物** ★
★**⇒ 落盘件**: ★**拍板页 §2quater (★给老板看: 第 8 件事 + 「回完 7 条 ≠ 能投板」·★) + 工作包 §G-8 (★工程版 + 判据口径·★) + 任务书 `state/BOARD_TRIP_SANDBOX_ARM_BRIEF_2026-12-04.md` (★备而不派·含 7 条铁律 / 步骤 / J1~J4 判决口径 / 交卷 7 件 / ISS-447 的 6 个已知坑·★)** ★
★**★自曝 (★今天第三次踩同一个坑·★已加防呆断言·★)★**: ★**我把「路径变量」和「内容变量」用同一个名字 ⇒ `atomic_write(path, text)` 把整篇正文当路径传 ⇒ `OSError: [Errno 36] File name too long` (★01:4x / 02:2x / 03:1x 各一次·★) ⇒ ★**同一个坑踩三次 = 不是粗心, 是【工具形状】的问题 ⇒ 已在 `atomic_write` 里加断言 (`len(path) < 200 且不含换行`) ⇒ 串了当场报错, 不再把整篇正文当文件名** ★ ★

---

## ★★3 · ★★下一刀 ★★

★**① 老板回 D1~D7** ⇒ ★**② 派第 0.5 步的沙盒臂 (★任务书已备好·★零写板·★)** ⇒ ★**③ 判 J1~J4**: ★**达标 ⇒ 开板那一趟 (★板 md5 只变一次★) · 不达标 ⇒ 把「哪几条通不了 + 为什么」带回老板的 C4 那一栏 (★遗留只许变少·★)** ★
★**④ 机制活 (不卡开工)**: ★**7 道绿闸加 hook_status 判据 · 20 份判据页缺口 · 37 道新闸未登记 · MECH [0数据] (座体高度/LED 光孔)** ★
"""

MEM_TEXT = """
## §8 · 2026-12-04 03:0x · 第 8 件事: 「必须布通 21/21」零证据 ⇒ 零写板验证臂 (备而不派)

- **硬事实 (本机实读对拍)**: 官方板 (18092 段留证) 未连网 = **45 items / 43 网名**; C4 真源 = 必须布通 **21 行/20 网名** + 其余 **24 行/23 网名** = 43 网名; **官方板 43 网名 == C4 全集 (逐字相等)** ⇒ **那 20 个「必须布通」的网在官方板上一个都没布通过**; 沙盒两臂 (ISS-447 终态·链后终板) = 修正臂 **通 10/21** · 对照臂 **通 12/21** ⇒ **离 21/21 差 9~11 条** ⇒ **「21/21」至今零证据**。
- **但也不能说「不可达」**: 那两臂只做了布局修正，**没带板面内容 (B33~B42)、没带老板那 7 条** ⇒ 「板面内容 + 布局 + 布线同批」这个组合从没跑过 ⇒ 「不可达」同样是零证据。
- **⇒ 对老板的含义**: **回完 D1~D7 ≠ 能投板** ⇒ 顺序多一步 (范围不变): **第 0 步 (已完成) → 第 0.5 步 (新增·零写板沙盒臂·在副本上做·真板三证逐字节不动) → 落表侧 → 板面内容 → 布局 → 布线 → 交付物**; 达标 (21/21 + DRC=0 + 清单外零铜不退化 + 真板三证不变) 才开板那一趟; 不达标则**一枚板都没动**, 把「哪几条通不了 + 为什么」带回**老板自己的 C4 那一栏** (「必须布通」清单/桶值, ISS-433 §7, 遗留只许变少)。
- **落盘**: 拍板页 §2quater + 工作包 §G-8 + 任务书 `state/BOARD_TRIP_SANDBOX_ARM_BRIEF_2026-12-04.md` (7 条铁律 / 步骤 / J1~J4 判决口径 / 交卷 7 件 / ISS-447 的 6 个已知坑) + round log `state/ROUND_LOG_main_2026-12-04_0300_trip_21of21_risk.md`。板 + 三张真源表跑前跑后逐字节未动 ⇒ G1 仍开。
- **自曝**: 今天第三次把「路径变量」与「内容变量」用同一个名字 ⇒ `atomic_write` 把正文当路径传 ⇒ `Errno 36` ⇒ 已在 `atomic_write` 里加防呆断言 (`len(path) < 200` 且不含换行) ⇒ 写成铁律 L-79。
"""

LESSONS_TEXT = """

## ★L-79 · ★★【★同一个坑踩三次 ⇒ ★★不是粗心, 是【工具形状】的问题 ⇒ 必须改形状, 不能只改注意力★★】★★
★★**实测 (★2026-12-04 01:4x / 02:2x / 03:1x 三次·★同一个坑·★)★**: ★**我三次把「文件路径变量」和「文件内容变量」用了同一个名字 (★`RLOG` / `BRIEF`·★) ⇒ `atomic_write(path, text)` 把整篇正文当路径传 ⇒ `OSError: [Errno 36] File name too long`** ★ ⇒ ★**每次都是【写盘前才发现】⇒ 前面的所有校验 (YAML 解析 / CAS / 备份 / 内存构造) 全都白做** ★ ★
★★**⇒ 通则 (★三条★★)★**:
1. ★**★写盘器的参数形状必须防呆: ★`assert len(path) < 200 and "\n" not in path` (★本轮已加进 `atomic_write`·★串了当场报错·不再把整篇正文当文件名★)** ⇒ ★**凡是把「路径」和「正文」传进同一个函数的接口, 都要有这一句** ★
2. ★**★变量名按【角色】起, 不按【被赋值的东西】起**: ★**路径一律 `*_PATH` / `*_FILE`, 正文一律 `*_TEXT` / `*_BODY` ⇒ 眼睛扫一眼就知道哪个是哪个** ★ ⇒ ★**★三个不同的坑 (YAML date / 变量撞名 / UnboundLocalError) 里, 有两个的根因都是【同一种坏形状: 靠注意力防错】⇒ ⇒ 形状要改, 注意力靠不住** ★
3. ★**★写盘器的失败要【早】且【可读】**: ★**本轮三次都是「写到一半才发现」⇒ 前面的校验全废 ⇒ ⇒ 凡是【路径 / 正文 / 模式】三选一的接口, 先用一个假路径 + 假正文自测一次 (★1 行·★)★** ★ ★
★★**⇒ 与 L-35 / L-69 / L-77 合看**: ★**L-35 = 读到的值要先捕获再使用; L-69 = 写盘器对并发写者的假设要实测; L-77 = 改被闸读的事实前先取基线; ★★L-79 = ★★写盘器的【参数形状】本身也要被审★★ ⇒ ★★四者同族: 【工具的假设/形状/顺序】都是被审对象, 不是理所当然★★ ★ ★
"""


def main():
    before = (md5(BOARD), os.path.getsize(BOARD))

    if os.path.exists(BRIEF_PATH):
        shutil.copy2(BRIEF_PATH, "%s.bak_%s_%d_main_brief" % (BRIEF_PATH, TS, PID))
    atomic_write(BRIEF_PATH, BRIEF_TEXT)
    assert open(BRIEF_PATH, encoding="utf-8").read() == BRIEF_TEXT, "任务书回读不一致"
    print("任务书: %d B (备而不派)" % os.path.getsize(BRIEF_PATH))

    if os.path.exists(RLOG_PATH):
        shutil.copy2(RLOG_PATH, "%s.bak_%s_%d_main_rlog" % (RLOG_PATH, TS, PID))
    atomic_write(RLOG_PATH, RLOG_TEXT)
    assert open(RLOG_PATH, encoding="utf-8").read() == RLOG_TEXT, "round log 回读不一致"
    print("ROUND_LOG: %d B" % os.path.getsize(RLOG_PATH))

    mt = open(MEM_PATH, encoding="utf-8").read() if os.path.exists(MEM_PATH) else ""
    if "## §8 · 2026-12-04 03:0x" not in mt:
        atomic_write(MEM_PATH, mt + MEM_TEXT)
        assert open(MEM_PATH, encoding="utf-8").read().startswith(mt[:200]), "memory 前缀自证失败"
    print("memory: %s (§8)" % ("已追加" if "## §8 · 2026-12-04 03:0x" in open(MEM_PATH, encoding='utf-8').read() else "跳过"))

    lt = open(LESSONS_PATH, encoding="utf-8").read()
    if "## ★L-79 ·" not in lt:
        shutil.copy2(LESSONS_PATH, "%s.bak_%s_%d_main_add_l79" % (LESSONS_PATH, TS, PID))
        atomic_write(LESSONS_PATH, lt + LESSONS_TEXT)
        assert open(LESSONS_PATH, encoding="utf-8").read().startswith(lt[:200]), "LESSONS 前缀自证失败"
    lt2 = open(LESSONS_PATH, encoding="utf-8").read()
    assert lt2.count("## ★L-79 ·") == 1, "L-79 计数不对"
    print("LESSONS: L-79 已追加 · %d B" % os.path.getsize(LESSONS_PATH))

    after = (md5(BOARD), os.path.getsize(BOARD))
    if after != before:
        print("FATAL: 板三证变了 %s -> %s" % (before, after), file=sys.stderr)
        return 2
    print("板三证跑前跑后逐字一致: md5=%s size=%d" % after)
    return 0


if __name__ == "__main__":
    sys.exit(main())
