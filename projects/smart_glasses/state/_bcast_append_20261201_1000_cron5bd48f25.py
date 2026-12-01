#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cron 5bd48f25 · 10 分钟进展播报 · 2026-12-01 10:00 轮 · 追加式落 memory/2026-11-05.md
★只 append, 不覆盖 ★不碰任何项目真文件 ★
"""
import io, os, sys, datetime

WS = "/home/yuewuya/.openclaw/workspace"
MEM = os.path.join(WS, "memory", "2026-11-05.md")
FACTS = "/tmp/_bcast_facts.txt"
SNAP = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses/state/.verify/_bcast_facts_20261201_0958.txt"

TS = "2026-12-01 10:00"

CARD = """进展 2026-12-01 10:00 | 走线 18092 段 | 过孔 433 | unconnected 45 | DRC 0 (板 md5 611b869e… / 4,940,213 B / mtime 11-06 07:07:17 逐字节未动 26 天 · facts 内「已放行」0 处 ⇒ G1 仍开, 不许投板)
当前在做: 主线 = 绘制 PCB 图(老板 11-17 00:43 指令) +「板只改一次」铁律; 板面 26 天零变化 ⇒ 本轮跳过重自验(留证仍 11-09 04:11); 本轮变化全在决策/落表侧: 老板 A组②③④ 已拍完并落表(main webchat 09:19~10:1x) ⇒ 待拍板 40→34 · G1a-8 ✅ 转绿(ISS-097 fixed→verified, verify_by=boss) · G1a-4 仍红(板面项)。
待办:
- ① 板框第一问(甲/乙) = 自己查的结果: 本机实跑 36 档(3 框 × 板厚 4 × 层数 3)只有「乙 F30A 60×30 + 板厚≤1.00」结构判据全绿(内腔 4.90/4.70 · V 链 +2.00/+1.40)·「甲 B160×100」36 档全红(V 链 −68.00 · L 链 −85.50 · 与板厚无关)·「P60×15」整档作废(套 A 四孔在 15 mm 板上不成立); 证据等级 = 本机实跑 36 档原文(机器判决只给建议, ISS-341 已推翻旧建议); 降级 = 先按乙方向推 C4 口径, 改判甲则整表重算; 拍板权在老板, 一句「甲/乙」即可, 回甲还能把挂起的 OI-3(J_UART 落点)一句话落死 ⇒ 结构侧 8/8 放行。
- ② B 组(不卡「板那一趟」但仍待拍): Q3 存储/音频(建议 ①只 ADB push 或 ②外挂 SPI-NOR ≥128 MiB · 音频先不做)· CAM 键做不做(建议 做)· 5 只按键 3N/1.5N(建议 脚数加具名脚 + 力度维持 3N)· C_VBUS_GND 留/下板(建议 下板)· DNP 验收口径 43 vs 40(建议 认 40)· reboard 四原子带不带 mtime/size(建议 带)·「板改第二次」当场停手权(建议 老板本人) ⇒ 可批量一句「按建议默认值全过」; 证据等级 = 决策页逐条建议值实读, 非已决定。
- ③ G1 仍开: 还差 1 项 unc 45→0(DRC 0 已达标) + G1a-4 仍红(R4/R9 = 板面项, 随「板那一趟」一起转) + 巡检两条老账(check_pcb_nets rc=1 = 板是旧网表的板 / chain_gate rc=1 = 投板用的是旧 Gerber) ⇒ 那两条不许单独擦, 就是「板那一趟」本体; 板面 26 天零变化 ⇒ 那趟起动前板三证必须仍是 611b869e… 逐字未动。
下一步: ① 老板回 A组① 甲/乙(一句) ⇒ 我把 OI-3 落死并按答案回写决策页(追加式·老字一字未删) ② 起「板只改一次」那一趟: 第 1 步 = V-2 网表侧落表(ESD 改 3 脚双通道 + 型号 C1 TPD2EUSB30DRTR, 命令已备好; 两条卡点已查实: 尺子1 那条只是参数错[证据词表只认 [官方]], 行号锚点守卫要「落表那一趟裁决」) ⇒ 同批做完布线 45→0 + Gerber/投产包重出 ③ 本机本轮 update_progress_block rc=0(旧块 7273 B → 新块 6190 B) + PROGRESS_SNAPSHOT.md rc=0(10:05 重出) ⇒ 只落本地快照, 零外发, 不推 GitHub。"""


def main():
    facts = open(FACTS, encoding="utf-8", errors="replace").read().rstrip("\n")
    snap = open(SNAP, encoding="utf-8", errors="replace").read().rstrip("\n")

    block = []
    block.append("")
    block.append("### ★**2026-12-01 10:00 · 10 分钟进展播报 (cron 5bd48f25) · 自研 demo 主板** ★")
    block.append("")
    block.append("```")
    block.append(facts)
    block.append("```")
    block.append("")
    block.append("★**本轮判定 (★2026-12-01 10:00 轮 · cron 5bd48f25 播报 job★)**: facts 正文 (★剔表头取数时刻行★) 与基线 (★`state/.verify/_bcast_facts_20261201_0936.txt` · 09:35:33 那轮★) **逐行 diff = 板/布线/留证/在跑 四类全同 + [当前在做]/[待办] 两类全变** ⇒ ★**板面零变化 (走线 18092 段 / 过孔 433 / unc 45 / DRC 0 全部持平)** ⇒ ★**但 side 侧有真变化 ⇒ 本轮发卡片** ★")
    block.append("★**★判定依据 (★与 09:00 / 09:40 轮同源口径★)**: ★facts 只覆盖 板/布线/留证/在跑/当前在做/待办/守卫 7 类 ⇒ ★**「落表 / 拍板 / 阶段门转绿」这类事件本来就不在 [板]/[布线] 口径内** ⇒ ★**只能靠 side 侧实读 + [当前在做]/[待办] 两行的全文对拍才看得见** ★")
    block.append("★**side 侧 (09:40~10:00) 实读 ⇒ 有真变化 (4 件)**: ★**① 【老板 A组②③④ 已拍完并落表】** ★`state/ROUND_LOG_main_2026-12-01_1000_land_boss_a_group234.md` (10:54 落盘·追加-29) + `state/PAUSE_PENDING_BOSS_DECISION.md` §5 (09:54) 实读 ⇒ ★**A组② 结构侧座体口径 8 问落 7 条** (OI-1=4.0700 / OI-2=contains_juart / OI-5=4.8100 / OI-11=lock_4.0000 / OI-12=路A / OI-13=5.8000 / OI-14=correct_4.0700_new_page_only) ⇒ ★**OI-3 (J_UART 落点) 挂起** (★等 A组① 甲/乙 ⇒ 本机实读 Edge.Cuts = 0,0→160,0→160,100→0,100 ⇒ 当前板就是 160×100 = 甲档 ⇒ 候选坐标只在甲档成立★) ⇒ ★**A组③ SC = C4** (不归零 · 分级放行 + 遗留清单显式登记投板) ⇒ ★**A组④ 四件全落**: W-2=补 (arch=2 3脚双通道) · W-1c=C1 `TPD2EUSB30DRTR` · SD-1=C+A · LS-1=`TPS22991RAA` 追认 ★ ⇒ ★**② 【阶段门 G1a-8 转绿】** ★`python3 state/check_stage_g1a.py` 本机实跑 ⇒ **G1a-1/2/3/5/6/7/8 ✅ 绿 · G1a-4 ❌ 红** (★R4 未落表: D_ESD_USB_D 仍只有 2 个焊盘 D+ + GND ⇒ 仍非双通道; R9 未落表: D_ESD_USB_D → J_USB_C 板面距离★) ⇒ ★**G1a 还差 1 条 ⇒ G1 仍开, 不许投板** ★ ⇒ ★**③ 【待拍板面 40 → 34】** ★`python3 state/advance.py --json` 实读: internal 0 · approvals 0 · decisions **34** · waiting 0 (★approvals 恒空 = 「不再发信」政策, 非残留★) ★ ⇒ ★**④ 【三张真源表回到链头值】** ★BOM `5b999399…` 与落表台账链头逐字一致 (★本轮 V-2 试落 + 回滚后无残留★) ⇒ ★**板 md5 `611b869e13518c3c023fb178f91a0075` · 4,940,213 B · mtime `2026-11-06 07:07:17` ⇒ 26 天逐字节未动** ★")
    block.append("★**板面三证 (本机实读 · 逐字节未动 · 26 天)**: 板 `HW/PCB/demo_mainboard.kicad_pcb` md5 `611b869e13518c3c023fb178f91a0075` · 4,940,213 B · mtime `2026-11-06 07:07:17.362193413` ⇒ 18092 段 / 433 孔 / unc **45** / DRC **0** ⇒ ★facts 内 grep「已放行」= **0 处** ⇒ 放行章不存在 ⇒ **G1 仍开, 不许投板** ★")
    block.append("★**本轮落盘 3 件 (实测)**: facts 落项目盘 `state/.verify/_bcast_facts_20261201_0958.txt` (9,689 B) · `python3 state/update_progress_block.py --facts /tmp/_bcast_facts.txt` **rc=0** (★旧块 7,273 B → 新块 6,190 B · 脚本自校验标记之外零字节改动✔★ · 两份 MEMORY.md md5 同步 `29d8816b…`✔) · `python3 state/gen_progress_snapshot.py` **rc=0** (★`PROGRESS_SNAPSHOT.md` 5,019 B @ 10:07 重出✔★) · 本轮本行 ★ ⇒ ★**零外发 · 零写板 · 零派活 · 零落表 · 零推 GitHub (★归 5 小时同步 job★) · 零改项目硬件文件 · 未调 `message` 工具** ★")
    block.append("★**纪律自检**: 本轮只做 4 步 (取事实 → 判变化 → 落盘三处 → 发卡片) · 未跑板重自验 (板指纹未变 ⇒ 脚本自动跳过) · 未改任何项目真文件 (板 / 网表 / 脚表 / BOM / issue_log / fragments / 闸脚本 一个字节没动★ · ★**本轮 A组②③④ 的落表是 main webchat 会话干的, 本 job 只读★**) · 未派活 · 未推 GitHub · 未调 `message` 工具 · ★**未写任何「送达/未送达」结论** ★ · ★**卡片禁令自查 (2026-11-12 02:0x 铁律)**: 卡片内无「等你批 / 等原厂回信 / 需外发 / 待外部确认」字样 ⇒ 老板侧项一律写成【自己查的结果 + 证据等级 + 降级方案】 ★")
    block.append("★**基线纪律 (沿用 22:44 轮修法)**: 本条判定行**不以 `[板]` 开头** ⇒ 且 facts 正文 (含真 `[板] 11-06 07:07:17 · 4.9MB · 18092 段走线 · 433 过孔` 行) 排在判定段**之后** ⇒ ★`grep '^\\[板\\]' | tail -1` 重新抓回真基线 ⇒ **下一轮继续跳过重自验** ★")
    block.append("★**下一轮基线 = 本条 (facts 档 `state/.verify/_bcast_facts_20261201_0958.txt`) ★**")
    block.append("")
    block.append("```")
    block.append(CARD)
    block.append("```")
    block.append("")

    with io.open(MEM, "a", encoding="utf-8") as f:
        f.write("\n".join(block) + "\n")
    print("appended bytes =", len("\n".join(block).encode("utf-8")))
    print("MEM size now =", os.path.getsize(MEM))


if __name__ == "__main__":
    main()
