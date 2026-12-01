#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cron 5bd48f25 · 10 分钟进展播报 · 2026-12-01 10:35 轮 · 只 append, 不覆盖"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # projects/smart_glasses
WS = os.path.abspath(os.path.join(ROOT, "..", ".."))                        # workspace
FACTS = os.path.join(ROOT, "state", ".verify", "_bcast_facts_20261201_1034.txt")
MEM = os.path.join(WS, "memory", "2026-11-05.md")

facts = open(FACTS, encoding="utf-8").read().rstrip("\n")

CARD = """进展 2026-12-01 10:35 | 走线 18092 段 | 过孔 433 | unconnected 45 | DRC 0 (板 md5 611b869e… / 4,940,213 B / mtime 11-06 07:07:17 逐字节未动 25 天 · facts 内「已放行」0 处 ⇒ G1 仍开, 不许投板)
当前在做: 主线 = 绘制 PCB 图(老板 11-17 00:43 指令) +「板只改一次」铁律; 板面 25 天零变化 ⇒ 本轮跳过重自验(留证仍 11-09 04:11); 本轮变化在【口径侧】: 11:1x 订正已落地(一页 追加-32 + 播报源改写 + 回函工具改版) ⇒ 板框第一问的建议值改为「甲」; 阶段门 G1 仍开, G1a-1/2/3/5/6/7/8 ✅ 绿 · G1a-4 ❌ 红(板面项) · 待拍板 34 条 · internal/approvals 恒 0。
待办:
- ① 板框第一问(甲/乙): 自己查的结果 = 相容性矩阵 ISS-341 机器判决: 甲 B160×100 = 相容 ⇒ 这一趟=改现役板一次 / 乙 F30A·P60×15 = 不相容 ⇒ 重画一块新板(186 封装 + 45 条未连接 + S1~S13 全作废); 「36 档只有乙全绿」那组数判的是【结构外形: 台架板装不装得进眼镜】⇒ 对「这一趟画哪块板」不适用(一页 §⑥ 逐字「装不进眼镜」≠「这一趟画不了」⇒ 10:00 那条卡此处说错方向, 已订正); 建议 = 甲(★建议·非已决定·一句话可驳回★); 证据等级 = 本机闸裸跑 rc=0 + 自测 11/11 + 板双证未动; 答甲 ⇒ U-1 落 B160×100/8 层/1.60 + 挂起的 OI-3(J_UART 落点)一句话落死 ⇒ 结构侧 8/8。
- ② B 组(不卡「板那一趟」但仍待拍): Q3 存储/音频(建议 ①只 ADB push 或 ②外挂 SPI-NOR ≥128 MiB · 音频先不做)· CAM 键做不做(建议 做)· 5 只按键 3N/1.5N(建议 脚数加具名脚 + 力度维持 3N)· C_VBUS_GND 留/下板(建议 下板)· DNP 验收口径 43 vs 40(建议 认 40)· reboard 四原子带不带 mtime/size(建议 带)·「板改第二次」当场停手权(建议 老板本人) ⇒ 可批量一句「按建议默认值全过」。
- ③ G1 仍开: 还差 1 项 unc 45→0(DRC 0 已达标) + G1a-4 仍红(R4/R9 = 板面项, 随「板那一趟」一起转) + 巡检两条老账(check_pcb_nets rc=1 = 板是旧网表的板 / chain_gate rc=1 = 投板用的是旧 Gerber) ⇒ 那两条不许单独擦, 就是「板那一趟」本体; 齐备率 18/18 · 问题单 439(逾期 21 / 违规 25)。
下一步: ① 老板回板框第一问(一句「甲」或「乙」; 答甲 ⇒ 我把 U-1 + OI-3 落死并按答案回写决策页(追加式·老字一字未删), 回函先跑 board_decision_reply_mapper.py 撞码即拒收) ② 起「板只改一次」那一趟: 第 1 步 = V-2 网表侧落表(ESD 改 3 脚双通道 + 型号 C1 TPD2EUSB30DRTR, 命令已备好; 尺子1 那条只是参数错) ⇒ 同批做完布线 45→0 + Gerber/投产包重出 ③ 本机本轮 update_progress_block + PROGRESS_SNAPSHOT.md 重出 ⇒ 只落本地快照, 零外发, 不推 GitHub(归 5 小时同步 job)。"""

NOTE = """
★**本轮判定 (★2026-12-01 10:35 轮 · cron 5bd48f25 播报 job★)**: facts 正文与基线 (★`state/.verify/_bcast_facts_20261201_0958.txt` · 09:58:11 那轮★) 逐行 diff ⇒ ★**板/布线/留证/在跑 四类全同 + [当前在做]/[待办] 两类各变一处** ⇒ ★**板面零变化 (走线 18092 段 / 过孔 433 / unc 45 / DRC 0 全部持平)** ⇒ ★**但 side 侧有真变化 ⇒ 本轮发卡片** ★
★**side 侧 (10:00~10:35) 实读 ⇒ 有真变化 (4 件)**: ★**① 【11:1x 订正已落地】** ★`state/_apply_20261201_1115_main_fix_frame_decision_framing.py` (10:20 落盘) 实读 ⇒ 一页 `DECISION_ONE_PAGER_2026-11-22.md` 追加-32 (★495,841 B @ 10:20★) + `state/CURRENT_TASK.md` 待办① 那一行改写 (★201,340 B @ 10:20★) + `state/board_decision_reply_mapper.py` 改版 (★28,226 B @ 10:20★ ⇒ 现在 ask = 甲/乙 · sugg = 甲 + 相容性矩阵口径 · 支持回函 `上位=甲`★) ⇒ ★**⇒ 本轮卡片按订正口径写 (建议 = 甲; 不许把「36 档只有乙全绿」当「这一趟该画乙」的依据; 不写「降级先按乙方向推」)★** ★**② 【天数订正】** ★板自 `2026-11-06 07:07:17` 起 = ★**25 天** ★ ⇒ 10:00 那条卡的「26 天」是笔误 ★**③ 【文档面自动刷新】** ★`docs/PROJECT_STATUS.md` (★266,071 B @ 10:27★) · `docs/OPEN_ISSUES.md` (★210,469 B @ 10:27★) · `docs/START_HERE.md` (★9,608 B @ 10:27★) · `STATUS_SUMMARY.md` (★5,019 B @ 10:28★) · `state/STATUS_DIGEST.md` (★792 B @ 10:28★ · 源 `state/daily_check.py`★) · `STATE.yaml` (★4,710,287 B @ 10:35★) · `state/gate_snapshots/2026-12-01_daily.json` (★27,613 B @ 10:28★) ⇒ ★**零手工改动, 全是自动生成面★** ★**④ 【GitHub】** ★`state/.last_github_push` = `2026-12-01T10:30:49+08:00` ⇒ ★**是 5 小时同步 job 推的, 本 job 不推★** ★
★**板面三证 (本机实读 · 逐字节未动 · 25 天)**: 板 `HW/PCB/demo_mainboard.kicad_pcb` md5 `611b869e13518c3c023fb178f91a0075` · 4,940,213 B · mtime `2026-11-06 07:07:17.362193413` ⇒ 18092 段 / 433 孔 / unc **45** / DRC **0** ⇒ ★facts 内 grep「已放行」= **0 处** ⇒ 放行章不存在 ⇒ **G1 仍开, 不许投板** ★
★**阶段门本轮实跑 (只读)**: `python3 state/check_stage_g1a.py` ⇒ ★**G1a-1/2/3/5/6/7/8 ✅ 绿 · G1a-4 ❌ 红** (★R4 未落表: D_ESD_USB_D 仍只有 2 个焊盘 (D+ + GND) ⇒ 仍非双通道 | R9 未落表: D_ESD_USB_D → J_USB_C 板面距离★) ⇒ 「G1a 还差 1 条」★ ⇒ `python3 state/stage_gate.py` ⇒ ★**当前 G1 原理图/PCB 定稿 · 还差 1 项 (unc 45→0) 才能进 G2** ★ ⇒ `python3 state/advance.py --json` ⇒ ★**decisions 34 · internal 0 · approvals 0 · waiting 0** ★ (★approvals 恒空 = 「不再发信」政策, 非残留★) ⇒ `state/STATUS_DIGEST.md` (10:28) ⇒ ★**齐备率 18/18 · 问题单 439 (逾期 21 | 违规 25) · PCB↔网表 ❌ (check_pcb_nets rc=1) · 生产链准入/准出 ❌ (chain_gate) · 漂移 无** ★
★**本轮落盘 3 件 (实测)**: facts 落项目盘 `state/.verify/_bcast_facts_20261201_1034.txt` (★11,220 B★) · `python3 state/update_progress_block.py --facts state/.verify/_bcast_facts_20261201_1034.txt` (★rc=0 · 脚本自校验标记之外零字节改动✔★) · `python3 state/gen_progress_snapshot.py` (★rc=0★) · 本轮本行 ⇒ ★**零外发 · 零写板 · 零派活 · 零落表 · 零推 GitHub (★归 5 小时同步 job★) · 零改项目硬件文件 · 未调 `message` 工具** ★
★**纪律自检**: 本轮只做 4 步 (取事实 → 判变化 → 落盘三处 → 发卡片) · 未跑板重自验 (板指纹未变 ⇒ 脚本自动跳过) · 未改任何项目真文件 (板 / 网表 / 脚表 / BOM / issue_log / fragments / 闸脚本 一个字节没动★ · ★**本轮 11:1x 的口径订正落表是 main webchat 会话干的, 本 job 只读★**) · 未派活 · 未推 GitHub · 未调 `message` 工具 · ★**未写任何「送达/未送达」结论** ★ · ★**卡片禁令自查 (2026-11-12 02:0x 铁律)**: 卡片内无「等你批 / 等原厂回信 / 需外发 / 待外部确认」字样 ⇒ 老板侧项一律写成【自己查的结果 + 证据等级 + 建议默认值】★
★**环境事实 (沿用)**: ★**`/tmp` 用户配额打满** ⇒ ★**任何把门禁输出重定向到 `/tmp` 的写法都出假读数 (rc=120 / 0 字节)** ⇒ ★**本轮 facts 与 update_progress_block 的输入一律走项目盘 `state/.verify/`** ★
★**基线纪律 (沿用 22:44 轮修法)**: facts 档 `state/.verify/_bcast_facts_20261201_1034.txt` ⇒ ★**下一轮继续跳过重自验** ★
★**下一轮基线 = 本条 (facts 档 `state/.verify/_bcast_facts_20261201_1034.txt`) ★**
"""

block = (
    "\n\n### ★**2026-12-01 10:35 · 10 分钟进展播报 (cron 5bd48f25) · 自研 demo 主板** ★\n\n```\n"
    + facts
    + "\n```\n\n"
    + CARD
    + "\n"
    + NOTE
    + "\n---\n"
)

with open(MEM, "a", encoding="utf-8") as f:
    f.write(block)

print("appended bytes:", len(block.encode("utf-8")))
print("memory file size:", os.path.getsize(MEM))
