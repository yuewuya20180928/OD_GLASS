# ISS-116 机制独立复核 (sw-lead · 2026-12-10)
结论: 机制【在跑 / 不在跑】
① token 守护: 0.0M (5h 窗口, 阈值 8.0M) | 按 agent: {} | 距上次 GitHub 推送 284.2 分钟 | 判定 **OK** (rc=0)
② 上次推送 + 快照: 上次推送 2026-12-10T05:27:01+08:00 (距今 284.2 分钟 ≈ 4h44m) | PROGRESS_SNAPSHOT.md mtime 2026-12-08 19:38:06 (★快照比推送旧 ~38 小时★)
③ cron: 两个 job 均 enabled=True, lastRunStatus=None (state 块为空 · 无 lastRun 状态落盘) — ['ARS45 GitHub 同步 (每 5 小时 · 有进', True, None), ('ARS45 token 守护 (每 15 分钟, 限额前', True, None)]
④ 总表标记抽查: docs/PROJECT_STATUS.md (263,649 B, mtime 2026-12-10 05:23) — 顶层 grep "已完成|执行中" 命中 0 条 (该表用 ✅/⏸️/⏳ 记号); 阶段门段实测标记 = G0 ✅通过缺0 / G1 ⏸️当前关缺1 / G2 ⏸️已延后缺3 / G3 ⏳未到缺4 / G4 ⏳未到缺29 ⇒ 3 条抽查见下
差异清单: 见下(追加段)

差异清单:
 ① PROGRESS_SNAPSHOT.md (本地快照, 项目根目录) mtime 2026-12-08 19:38:06 (4044 B) ⇒ 比上次 GitHub 推送 (12-10 05:27:01) 旧 33.8 小时 (对「现在」旧 38.7 小时) ⇒ ★本地快照这一环没跟上 (待 main 查是谁该刷新它)
 ② cron lastRunStatus 读到 None ⇒ 读法问题 (run 状态在 ~/.openclaw/cron/runs/*.jsonl, 不在 jobs.json) ⇒ 不是故障 · 实读: token 守护 job 1a076d10 最近一轮 10:03:50 status=ok「token 守护: OK (窗口 5h 余量 0.0M | 距上次推送 276.7 分钟)」⇒ cron 机制在跑
 ③ 总表用 ✅/⏸️/⏳ 记号 ⇒ 前面 grep「已完成/执行中」命中 0 条是【找词不对】, 不是表缺标记
3 条抽查:
 · L52 【Q6 硬件真源闸】HW pinout 真源闸: ✅ 通过 (rc=0) ⇒ 实跑 python3 HW/check_bq25896_pinout.py = rc=0 (pin1-24 全对得上) ⇒ 对得上
 · L987 【G1】原理图 / PCB 定稿 — ⏸️ 当前关 缺 1 项 ⇒ 实跑 python3 state/stage_gate.py = 「当前在 G1, 还差 1 项」(PCB 布线 unconnected=45) ⇒ 对得上
 · L1007 【G3】上电联调 + 硬指标实测 — ⏳ 未到 缺 4 项 ⇒ 实跑 state/stage_gate.py = 「G3 ⏳ 未到 缺 4 项」(M-NPU/M-E2E/M-POWER/M-DIZZY) ⇒ 对得上
 · 旁证 (非抽查条): 实跑 merge.py = 产出 1070 / 阻塞 43 (高危 32) / 未闭合需求 550 / 冲突 0 / 健康度 red ⇒ 与 L7 一屏总览逐字一致; 板三证 611b869e13518c3c023fb178f91a0075 / 4,940,213 B / 2026-11-06 07:07:17 逐字节未动
最终结论: 机制【在跑】+ 唯一真差异项 = ① (本地快照 PROGRESS_SNAPSHOT.md 落后推送 33.8 小时)
