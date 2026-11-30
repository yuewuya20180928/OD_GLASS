#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""★2026-11-30 19:35 main (webchat 会话): 落盘「老板拍板前暂停」的执行状态 + 待拍板清单

★★【★★ 老板 2026-11-30 19:29 逐字指令★】★★
★★ ★**「在当前待我拍板的问题解决之前, 先暂停其他任何任务」** ★
★★ ★**⇒ 本单把这个指令落成【可核的机器状态】, 而不是只在对话里应一声: ★**
★★ ★**   ① 两个会【继续推进/派活】的 cron job 已禁用 (★`fb67af40` 队列自动派活 + `775d9893` 继续执行后继计划★) ★**
★★ ★**   ② 三个总工名下无活会话 (★实测: 三个 agent 的最新会话 status 全 = done, 最后写 65~95 分钟前★) ★
★★ ★**   ③ 台账里 3 条 `fixing` (ISS-441/443/444) = 【已交卷待签收】, 不是在飞 ⇒ 不重复派、不当僵尸续跑 ★**
★★ ★**   ④ 板面零动作 (板三证逐字未动 24 天) ⇒ 「板只改一次」那一趟仍未起动 ★
★★ ★**   ⑤ 待拍板面实读 = 40 条 (★`advance.py --json` 本机实跑·decisions 40 · approvals 0 · internal 0 · waiting 0★) ★**
★★ ★**   ⑥ 本单【只落盘 + 只报事实】: 不开新单 · 不派活 · 不签收 · 不改闸 · 不改已签收页正文 · 不动板 · 不代拍** ★

★★【★为什么【签收 ISS-441/443/444】本轮也不做★】★★
★★ ★**它们确实已交卷 (★三件交卷页 + 分片 22/22/25 处 + 留证目录全在盘·mtime 已落稳 1 小时以上★),**
★★ ★**但老板说的是「先暂停其他任何任务」⇒ ★**签收 = 一次独立复核动作 (要跑闸、要判红绿、要写台账) ⇒ 它也是「其他任务」**
★★ ★**⇒ 本轮【只登记它们已交卷待签收】(★台账 status 保持 fixing 不动·不冒充已签·不误当僵尸★) ⇒ 等老板拍板后一并处理** ★ ★

★★【★本单写在哪·为什么不写进决策页★】★★
★★ ★**决策页 = 老板拍板看的面 ⇒ ★**不写「暂停」这种流程状态进去**(★那会污染老板读的那一页★) ★
★★ ★**⇒ 本单落 `state/PAUSE_PENDING_BOSS_DECISION.md` (★项目内·老板想看时能翻到★) + 本文件 + MEMORY 指针** ★
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
STATE = os.path.join(PROJ, "state")

DOC = os.path.join(STATE, "PAUSE_PENDING_BOSS_DECISION.md")
STAMP = time.strftime("%Y%m%d_%H%M")
BAK = DOC + ".bak_%s" % STAMP

BOARD = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = 1793920037.3621933


def md5_of(p):
    with open(p, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def run(cmd, timeout=600):
    p = subprocess.run(cmd, cwd=PROJ, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr


BODY = """# ★★【暂停 · 等老板拍板】★★

> ★**老板 2026-11-30 19:29 逐字指令**: ★**「在当前待我拍板的问题解决之前, 先暂停其他任何任务」** ★
> ★**落盘时刻**: %s (main, webchat 会话) · ★**本文件是【执行状态】, 不是决策面** ★

---

## 1 · 已暂停的 (★机器状态·可核★)

| 动作 | 对象 | 状态 |
|---|---|---|
| ★**禁用 cron** ★ | `fb67af40` **ARS45 队列自动派活** (★原 `7,37 * * * *`★) | ★**enabled = false** ★ |
| ★**禁用 cron** ★ | `775d9893` **ARS45 继续执行后继计划** (★原 `16,36 * * * *`★) | ★**enabled = false** ★ |
| ★**保留 (只读/自检/发布类)★ ★ | ★`5bd48f25` 10 分钟进展播报 · `ebbb9be3` 每日巡检 · `8669436c` 状态速报 · `13699a48` GitHub 同步 · `1a076d10` token 守护 · `ba77b4ca` 周交付窗口★ | ★**enabled = true** ★ |

★**为什么这两个必须停, 其他的可以留**: ★**只有这两个会【继续推进工程】—— 一个每 30 分钟开新单派活, 一个每 20 分钟
签收 + 续派僵尸 + 回写决策页** ★ ★**其余的只读盘面 / 只落本地快照 / 只发状态播报 ⇒ 它们不动工程, 停了反而老板看不到状态** ★

## 2 · 没有在飞的活 (★本机实读★)

| 项 | 读数 |
|---|---|
| ★**三个总工的写会话** ★ | hw-lead `6e12987d` status=**done** (★最后写 18:26:26★) · sw-lead `717d3e2a` status=**done** (★17:56:46★) · mech-lead `ac22c331` status=**done** (★18:16:19★) ⇒ ★**零活会话** ★ |
| ★**台账 `fixing`** ★ | ★**3 条**: ISS-441 (sw-lead) · ISS-443 (hw-lead) · ISS-444 (mech-lead) ⇒ ★**全部已交卷待签收, 不是在飞** ★ |
| ★**板面** ★ | md5 `%s` / %d B / mtime `2026-11-06 07:07:17.362193413` ⇒ ★**逐字节未动 24 天** ★ |
| ★**待拍板面** ★ | `advance.py --json` ⇒ **decisions 40 · approvals 0 · internal 0 · waiting 0** (★approvals 恒空 = 「不再发信」政策, 非残留★) |

★**★那 3 条 `fixing` 的交卷凭据 (★已核实·非僵尸★)★**: ★**三件交卷页 + 各自留证目录 + 分片登记
(★sw.yaml `iss441` 22 处 · hw.yaml `iss443` 22 处 · mech.yaml `iss444` 25 处★) 全在盘, mtime 已落稳 1 小时以上** ★
★**⇒ 本轮【只登记·不签收】(★签收 = 一次独立复核动作·也是「其他任务」★) ⇒ ★**等老板拍板后一并处理** ★ ★

## 3 · 待老板拍板的 (★从 40 条里挑出【真正卡住「板那一趟」】的那些★)

★**★本清单不是「全部 40 条」—— ★**那 40 条在 `DECISION_ONE_PAGER_2026-11-22.md` 与 `DECISION_INDEX_2026-11-18.md` 里逐条列着;
★**下面是【老板拍完才能起动「板只改一次」那一趟】的那几件, 按依赖顺序** ★ ★

| # | 待拍 | 卡的什么 | 现状 |
|---|---|---|---|
| ★**1** ★ | ★**板框第一问 (甲/乙)** ★ `boss_u1_upper_axis_board_trip_physical_product` | ★**「板那一趟」画的是哪块物理产品** ★ | ★**甲 = 台架板 B160×100 / 8 层 / 1.60 · 乙 = 产品内板 F30A 60×30 (板厚 ≤1.00 全绿) · P60×15 整档作废** ★ ★**★**它是所有其它件的根: 不定这版几何, 底下 43 条板侧动作 + 25 件验收判据 + C4 那 45 行表全都没有「按哪一版」可依** ★★ |
| ★**2** ★ | ★**C4 那 45 行的 `c4_disposition`** ★ (★老板 2 条 + main 2 条 + 共拍 2 条 + main 2 条★) | ★**C4 = 不归零 · 按可布/不可布/不可判分级放行 + 遗留清单显式登记投板** ★ | ★**真死因已从 5 条收到 4 条 (★SPI_*_BOOT ×3 等 Q3 + KEY_CAM 等 CAM 键·件不代拍★); 那 4 条 = 「Q3 启动存储档」3 条 + 「CAM 键做不做」1 条** ★ |
| ★**3** ★ | ★**结构侧座体口径 8 问** ★ (OI-1/OI-2/OI-3/OI-5/OI-11/OI-12/OI-13/OI-14) | ★**结构侧放行清单 9 行, 现在一行都没放行** ★ | ★**判决逐字「待拍 8/8 ⇒ 结构侧尚未放行」· 硬顺序: OI-2 早于 OI-3 · OI-12 与 OI-14 必须一起拍 · 答复窗口 = 「开模下单后不可回头」** ★ ★**★**这 8 条与第 1 条【必须同窗口拍】** ★★ |
| ★**4** ★ | ★**USB D− 侧补不补 ESD (W-2)** ★ + ★**D+ 那颗 ESD 的真 OPN (W-1c)** ★ | ★**USB ESD 的架构与型号两轴** ★ | ★**现状 D− 侧 ESD 位号数 = 0 ⇒ 裸奔** ★ ★**这 4 件 = 关机语义签收 (SD-1) + 负载开关 `TPS22991RAA` 追认 (LS-1) ⇒ ★**卡 G1a-4 / G1a-8 ⇒ 不拍 ⇒ G1a 永远红 ⇒ G1 关不开** ★★ |

★**★回函方式 (★防止撞码·★)★**: ★**先跑 `python3 state/board_decision_reply_mapper.py --reply "<原文>"` ⇒ 撞码当场拒收** ★
★**★注意 (★老坑·★)★**: ★**决策页旧表里的 `A4` / `A5` 两个码【已撞名】—— ★**回「A4」= `Q_PG` 写法 (V-5) · 回「A5」= LED 亮度档 (V-6)** ★
★**⇒ 关机语义签收 = `SD-1` · 负载开关追认 = `LS-1`** ★ ★

## 4 · 老板拍板后 main 会做什么 (★现在一件都不做★)

★**①** 签收 ISS-441 / ISS-443 / ISS-444 (★三条已交卷·本轮登记待签·★复核动作按各自的闸跑★) ★
★**②** 按老板的答案落表 (★`state/land_v_values.py` + `state/frag_write.py --agent main`·★只落 main 自己的分片★) ★
★**③** 把结论回写老板那一页 (★追加式·老字一字未删·落盘后复跑闭环闸★) ★
★**④** 板那一趟的前置齐了 ⇒ 才谈起动 (★位号改名 + 板侧同步 B-1~B-8 + 布局修正 + 布线 45→0 + Gerber/投产包重出 同一趟做完★) ★
★**★⑤ 「板只改一次」那一趟起动之前, 板三证必须仍是 `%s` 逐字未动 —— 一旦动过就回不去了** ★ ★

---

★**落盘**: ★`state/PAUSE_PENDING_BOSS_DECISION.md` (★本文件·新建★) · ★`state/ROUND_LOG_main_2026-11-30_1935_pause_pending_boss.md` (★新建★) ★
★**零写板 · 零落表 (★三表 md5 未动·本单只读不算★) · 零开新单 · 零派活 · 零签收 · 零改闸 · 零改已签收页正文 · 零外发 · 零代拍** ★
"""


def main() -> int:
    st = os.stat(BOARD)
    md5 = md5_of(BOARD)
    if md5 != BOARD_MD5 or st.st_size != BOARD_SIZE or abs(st.st_mtime - BOARD_MTIME) > 1e-6:
        print("★板指纹变了 ⇒ 中止落盘", file=sys.stderr)
        return 2
    body = BODY % (time.strftime("%Y-%m-%d %H:%M:%S"), md5, BOARD_SIZE, BOARD_MD5)
    if os.path.exists(DOC):
        shutil.copy2(DOC, BAK)
    tmp = DOC + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(body)
    os.replace(tmp, DOC)
    print("✅ 已落盘 %s (%d B)" % (os.path.relpath(DOC, PROJ), os.path.getsize(DOC)))

    # 回读自证: 板三证 + 三表 md5 未变
    md5b = md5_of(BOARD)
    print("✅ 板三证回读: md5=%s size=%d (一致=%s)"
          % (md5b, os.path.getsize(BOARD),
             (md5b == BOARD_MD5 and os.path.getsize(BOARD) == BOARD_SIZE)))
    for rel, want in (("HW/netlist_v1.csv", "6aee500e60ba0732f83a9cf557ba90ab"),
                      ("HW/netlist_v1_pins.csv", "9174309df1ec9411ac8e8d9e80ee386a"),
                      ("HW/BOM_v1.csv", "5b9993992405904a60ac96a020b375d8")):
        got = md5_of(os.path.join(PROJ, rel))
        print("   %-28s %s" % (rel, "未变 ✔" if got == want else "变了 ✘"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
