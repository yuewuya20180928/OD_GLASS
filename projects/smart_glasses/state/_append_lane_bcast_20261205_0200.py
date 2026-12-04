#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""lane 5bd48f25 · 2026-12-05 02:06 轮 · 进展播报落盘 (append 式 · 不覆盖)"""
import os, shutil, time

WS = "/home/yuewuya/.openclaw/workspace"
STAMP = "20261205_0206"

CARD = """进展 12-05 02:06 | 走线 18092 段 | 过孔 433 | unconnected 45 | DRC 0
当前在做: 主线 = 绘制 PCB 图(老板 11-17 00:43 指令); 官方板三证 611b869e/4,940,213 B/11-06 07:07:17 逐字节未动(29 天) ⇒ G1 仍开不许投板; 三条最终臂仍在 99.8% CPU 算(F1b base/F1c esd/F1d usb): F1b PAIR 14→23 对(双通 8→12 · N未通 6→10 · 其中双边零铜 4 对), f1c/f1d 各 20 对(双通 9 · N未通 11 · 双边零铜各 4 对); 巡检 01:40 重刷 + fresh DRC 01:56 实读仍 unc 45 / violations 0
待办: ① C4 那 45 行 c4_disposition(挂起条件已全解除 · main 机械活)
待办: ② 「板那一趟 第 1 步」V-2 网表侧机械落表(ESD 改 3 脚双通道 + 型号 C1 TPD2EUSB30DRTR)·随那一趟同批
待办: ③ 「板那一趟」本体: 位号改名 + 板侧同步 B-1~B-8 + 布局修正 + 布线 unc 45→0 + Gerber/投产包重出, 同一趟做完
下一步: 三臂跑完出终板 ⇒ 按 PAIR 双通数 + 零铜对数选臂(F1b 当前领先) ⇒ 胜者才落真板(板只改一次); BATCH1_READY 仍未落地 ⇒ F2 臂未起"""

FACTS_TXT = open("/home/yuewuya/.openclaw/workspace/projects/smart_glasses/state/.verify/_bcast_facts_20261205_0203.txt",
                 encoding="utf-8", errors="replace").read()

BODY = f"""
## §· 2026-12-05 02:06:11 · lane 5bd48f25 进展播报轮 (板面仍零变化 + ★三条最终臂仍在 99.8% CPU 算(F1b base/F1c esd/F1d usb) + ★F1b PAIR 14→23 对(双通 8→12 · N未通 6→10 · 双边零铜 4 对) + ★f1c/f1d 各 20 对(双通 9 · N未通 11) + ★巡检 01:40 重刷 + fresh DRC 01:56 实读 unc 45/违规 0 + ★批生成器已 import boardtrip_geom(overlay 仍未接线)★)

★**本轮判变化 (★按步骤 2 口径★)**: [板] 行 + [布线] 行与上一条播报 (★01:18 轮 facts @01:16:52★) **逐字相同** (11-06 07:07:17 · 4.9MB · 18092 段走线 · 433 过孔 · unconnected=45 · DRC违规=0) ⇒ ★**板面仍零变化** ★ ⇒ ★**脚本自动跳过重自验 (板指纹未变 ⇒ 这一轮很快)** ★ ⇒ ★**但 01:18~02:06 项目侧有实质变化 (三条臂并行算 + F1b 读数推进 + 巡检 01:40 刷新 + fresh DRC 01:56 重读 + 接线现状变更) ⇒ 按本 lane 既有规矩 (R2/R5/R6/R7/R8/R9/R10) 本轮照常出卡片** ★

★**★基线说明 (★fact-check★)**: 01:18 轮在本文件里的条目 **止于 facts 段** (卡片正文 / 新事实段 / 落盘三处段均未落), 且 lane 文件 `memory/lane_broadcast_5bd48f25_2026-12-05.md` mtime 仍 **00:45** ⇒ ★**该轮收尾落盘未完成** ★ ⇒ ★**本轮基线 = 01:18 轮 facts 全文 + 本轮 (02:06) 本机只读实读**, 不沿用任何旧快照数字** ★

★**本轮 facts 脚本输出全文 (★`bash state/bcast_facts.sh` 实跑 rc=0 · 落 `/tmp/_bcast_facts.txt` 9,083 B + 项目盘 `state/.verify/_bcast_facts_20261205_0203.txt` 9,083 B · 本轮 /tmp 正常 (tmpfs 7.5G 总 · 307M 用 · 7.2G 可用) ⇒ 非假读数★)**

```
{FACTS_TXT}
```

★**本轮新事实 (★全部本机只读实跑实测 · 证据等级 [实测] · 未写任何项目真文件★)**:

- ★**① 板三证现算 md5 (★run 时点现算·非抄旧轮★)**: 板 `611b869e13518c3c023fb178f91a0075` / 4,940,213 B / mtime `2026-11-06 07:07:17.362193413` ⇒ ★**逐字节未动 (age 实算 29 天)** ★ ⇒ **G1 仍开, 不许投板** ★
- ★**② fresh DRC 本轮实读 (★自己读 json·不抄巡检★)**: `tmp/gate_tmp/_pcb_drc_latest_demo_mainboard.kicad_pcb.json` @**01:56:14** ⇒ `unconnected_items` = **45** · `violations` = **0** ⇒ ★**与 `[布线]` 行逐字一致 ⇒ 「unc 45 · DRC 0」有当轮机器读数背书** ★
- ★**③ 三条最终臂仍在算 (★`ps` 自己查·非抄报告★)**: PID **287652** `gen_pcb_netlist_board_f2run_f1.py` etime **2:03:15** **99.7% CPU** (F1b base) · PID **295055** 同脚本 etime **1:09:55** **99.8%** (F1c esd) · PID **295518** `..._f1d.py` etime **1:09:17** **99.8%** (F1d usb) · `bash tmp/iss449/watcher_final2.sh` PID **295600** etime 1:08:46 ⇒ ★**在跑进程 6 个 (与 facts [在跑] 行一致) ⇒ 三臂真在算不是挂死** ★
- ★**④ F1b 臂 PAIR 读数推进 (★自己数+自己读★)**: `logs/iss449/iss449f1b_final_base/01_arm_route.log` **6,646 B @02:01:40** ⇒ PAIR 行 **23** (00:33 时 14) · 双通 **8 → 12** · ★**N未通 6 → 10**★ (★其中 **双边零铜 4 对** + **单边 6 对**★) ⇒ ★**中途读数, 不是终值 ⇒ 单边零铜不等于变好** ★
- ★**⑤ f1c / f1d 臂读数 (★自己数★)**: `iss449f1c_final_esd/01_arm_route.log` **4,240 B @01:54:46** ⇒ PAIR 行 **20** · 双通 **9** · N未通 **11** (双边零 4 + 单边 7) · `iss449f1d_final_usb/01_arm_route.log` **4,274 B @01:41:23** ⇒ PAIR 行 **20** · 双通 **9** · N未通 **11** (双边零 4 + 单边 7) ⇒ ★**f1c/f1d 两臂都还没跑到终值 (双通 9 < f1b 12)** ★
- ★**⑥ 干跑判决本轮复核 (★与 01:18 轮逐字一致·非新变化·只作现状背书★)**: geo1 **31 对** / geo2 **25 对** / geo3 **26 对** / geo4 **18 对** 焊盘搭接 ⇒ ★**4 轮全判「不合格」** ★ · `f1d_dryrun.txt` @01:06 与 `main_base_dryrun.txt` @01:03 ⇒ 186 器件 / 837 焊盘 / 绑定 **485** / 缺失 **0** / 多余 **0** ⇒ ★**判定全过 (板↔网表 100% 一致)** ★
- ★**⑦ 接线现状复核 (★grep 批生成器本体★)**: `tmp/iss449/boardtrip/gen_pcb_netlist_board_batch.py` @01:14 **第 486 行 `import boardtrip_geom as _BTG`** ⇒ ★**boardtrip_geom.py (11,627 B @01:09) 已接进批生成器** ★ · ★**但 `boardtrip_overlay.py` (39,892 B @00:36) 在批生成器里 grep = 0 命中 ⇒ 30 条甲组 overlay 仍「已落盘未接线」** ★ ⇒ ★**接线缺口从「两个都没接」收窄到「只剩 overlay 没接」** ★
- ★**⑧ 甲组 30 条批清单在盘 (★只读 json★)**: `tmp/iss449/boardtrip/BATCH_ITEMS.json` **20,734 B @01:06** ⇒ **30 条 items** (★每条带 `done` / `blocked` / `evidence` / `board_md5_before|after`★) ⇒ ★**`done` 全 false + blocked 明写「同批落表未落 ⇒ 板侧半已落 ⇒ 零代拍」** ★ · 配套 `make_batch_items.py` @01:06 · `make_trip_truth.py` @00:57 · `truth_delta.md` @00:49 (★甲组 30 条同趟落表投影 · 沙盒副本 · 真源表零改动★)
- ★**⑨ F2 臂仍未起 (★实读★)**: `tmp/iss449/boardtrip/BATCH1_READY.md` **不存在** · `logs/iss449/watcher.log` @00:56 只记了 1 行「watcher v2 起 (盯: f1b/f1c/f1d)」★**尚未记「板面批 1 就绪 ⇒ 起 F2」** ★ ⇒ ★**F2 起跑条件未满足** ★
- ★**⑩ 巡检面 01:40:13 重刷 (★自己读 json★)**: `state/gate_snapshots/2026-12-05_daily.json` **28,572 B @01:40:13** · `state/STATUS_DIGEST.md` **971 B @01:40:13** · `STATE.yaml` @01:57:15 ⇒ 阶段门 **G1** (已过 G0) · 齐备率 **18/18** · ★**G1a-4 仍红 (R4 未落表: D_ESD_USB_D 仍 2 焊盘 / R9 未落表: ESD→J_USB_C 47.99mm > 3.0mm ⇒ 板面项)** ★ · 问题单 **443** (verified 309 / closed 101 / deferred 15 / open 12 / fixed 5 / **fixing 1** · 逾期 **16** · external 31)
- ★**⑪ 外部依赖与播报源本轮实查 (★防念过期依赖★)**: `state/issue_log.yaml` mtime 仍 **12-04 14:16:49** (本轮未动) ⇒ ★**本轮不念任何外部依赖项** ★ · `state/CURRENT_TASK.md` mtime 仍 **12-02 10:03:37** ⇒ 播报源第 1 条非注释行 = ★**主线 = 绘制 PCB 图 (老板 11-17 00:43 指令)** ★ ⇒ ★**不用 cron 头里 10-07 那条过期的「原理图 demo 主线」口径** ★

★**本轮卡片正文 (★逐字★ · 只落主会话 · 无外部投递★)**:
```
{CARD}
```

★**本轮落盘三处**: ① `memory/2026-11-05.md` (★append·本条★) + `memory/lane_broadcast_5bd48f25_2026-12-05.md` (★lane 专属·append★) ② `MEMORY.md` 实时块 (`update_progress_block.py --facts /tmp/_bcast_facts.txt` rc=0 · 旧块 5785 B → 新块 5785 B · ★标记外零改动自动校验✔★) ③ `PROGRESS_SNAPSHOT.md` (`gen_progress_snapshot.py` rc=0 · 2602 B @02:07★)

★**纪律自检**: 本轮只做 4 步 (取事实 → 判变化 → 落盘记录 → 发卡片) · ★**未跑重自验 (板指纹未变 ⇒ 脚本自动跳过)** ★ · 未改任何项目真文件 (板 / 网表 / 脚表 / BOM / `state/CURRENT_TASK.md` / `state/issue_log.yaml` / `state/dispatch_log.yaml` 一个字节没动 · 本 lane 只跑只读命令: ls/find/stat/md5sum/ps/grep/head/tail/cat + 只读 json/yaml 解析★) · 未派活 · 未推 GitHub (★归 5 小时同步 job★) · 未调 `message` 工具 · 零外部投递 · ★**卡片已落进主会话 (sessions_send → agent:main:main) · 本 job 不写任何送达/未送达结论 (★通道已删★)** ★ · ★**卡片禁令自查 (2026-11-12 02:0x 铁律)★**: 本轮卡片零「等你批 / 等原厂回信 / 需外发 / 待外部确认 / 送达」字样 ⇒ 待办全是**本机实算结果 + 本机在跑的过程 + 本机已落盘的结论** ⇒ 符合「自己查的结果 + 证据等级」口径 · ★**过期依赖不念** (issue_log mtime 12-04 14:16:49 未动 ⇒ 不念任何外部依赖) ★ · ★**「29 天」= 板 mtime 2026-11-06 → 本轮 2026-12-05 实算** ★
"""

targets = [
    (os.path.join(WS, "memory", "2026-11-05.md"),
     f"memory/2026-11-05.md.bak_{STAMP}"),
    (os.path.join(WS, "memory", "lane_broadcast_5bd48f25_2026-12-05.md"),
     f"memory/lane_broadcast_5bd48f25_2026-12-05.md.bak_{STAMP}"),
]
for path, bak in targets:
    if os.path.exists(path):
        shutil.copy2(path, os.path.join(WS, bak))
        before = os.path.getsize(path)
        with open(path, "a", encoding="utf-8") as f:
            f.write(BODY)
        after = os.path.getsize(path)
        print(f"OK append {path} {before} -> {after} (+{after - before})  bak={bak}")
    else:
        print(f"SKIP (missing) {path}")
print("done")
