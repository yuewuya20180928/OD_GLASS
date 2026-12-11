# ★ROUND_LOG · main · 2026-12-11 21:2x · sw-lead 周交卷复核 + 硬指标新闸挂链 + 4 条 need 闭合 + 许可路线转达老板

> ★**纪律**: ★**零写板** (板三证 `611b869e…` / 4,940,213 B / `2026-11-06 07:07:17` 跑前跑后未动) · ★**零落表** (零代拍) · ★**零改生成器** · ★**零改闸判据方向** (sw-lead 的两个闸一个字节没动) · ★**零外发** (许可路线经 main 转达老板·不经 sw-lead) ★
> ★**会话**: agent:main:main (回函步 · requester=agent:main:cron:5bd48f25) · ★**读数目录**: `state/.verify/20261211_0430_main/` ★

---

## ★B1 · 结论摘要 (带数字)

| 单 | 交付物 | main 实跑 (自跑·不抄报告) | 结论 |
|---|---|---|---|
| ISS-453 | 新闸 `SW/tools/check_model_asset_isolation_bypass.py` | **selftest 5/5 `ALL TESTS PASS` rc=0**; **主跑 rc=1 · 2/4 通过 · 红 = ['C2','C3']** 且逐条点名 (7 处含 `load_onnx`/`.build(`/`export_rknn`) | **可签** (闸非恒绿·判据来源自证 C4 PASS) |
| ISS-452 | 补登记 (§1 清单加 1 条) | 闸源码 **md5 `2099ca42a946f64b620e896ba8d2be0b`** 逐字未动 (与声明一致 ⇒ 判据未放宽); 闸实跑 **7/7 rc=0** | **本周这一处确已补齐** |
| 附带 | 硬指标新闸 `SW/tools/sw_hard_metrics_report.py` | **selftest 16/16 rc=0** (逐字复现已发布整机账 8/8 + demo 账 3/3); **主表 rc=0**; 全文无 `open(...,'w')` ⇒ 只读零副作用 | **可签 · 已挂链** |

★**main 本轮实际动手 (报告里"留给 main 拍"的那两条已执行)**:
1. ★**硬指标新闸挂进 `state/gate_check.py` = 挂** ⇒ 挂进 `EXTRA_GATES` (fail-closed 同款语义) ⇒ ★**挂链前后 (main_gate_before vs main_gate_after) 逐字 0 行差异** (★63 行 vs 63 行·diff 空★) ⇒ ★**挂链本身没动任何既有读数·不新增红** ⇒ ★**再叠上分片修正 (main_gate_after3) ⇒ 差异 24 行且【全部落在 Q4 需求闭环率】** (★被答 222→226 · 等外部 7→5 · 等总工 557→558 ★那正是 4 条 need 当场闭合的读数·不是新红★) ⇒ ★**rc 仍 0 · 缺口仍 3 条** ⇒ ★**Q5 一行没动** (判据来源仍是真源账 `HW/e2e_budget_rk3572.py` 8/8 + `SW/tools/demo_e2e_budget.py` 3/3 + MECH 热模型 + ISO 13732-1 43°C 红线) ★
2. ★**甲 = 清单自动生成** (不采乙) ⇒ 边界: 只覆盖【ref 集合】, 三类归属/处置/备注三列仍须人工裁决 + 落表前出字符级 diff 自证 + 清单页不许被任何 job 整块重写 ⇒ 5 条机械验收线 (第 ⑤ 条 = 新增一份提到板 md5 的 SW 文档后闸仍绿) ★

★**顺手抓出并修掉的 3 处真缺陷 (★都不是文字游戏·都是机读判据★)**:
- ★**缺陷① (need 落错段)**: `iss452_md5_manifest_autogen_tool` 被写进 pm.yaml 的野键 `needs:` (★非 schema 键★) ⇒ merge.py 的 `LIST_FIELDS` 只认 `needs_from` ⇒ ★**该 need 从未进 STATE.yaml ⇒ sw-lead 根本看不见 ⇒ 报告里"已开 need"当时是假的** ⇒ 已迁进 `needs_from` ⇒ 现在真的存在 (state=pending) ★
- ★**缺陷② (answers.key 对不上 needs_from ⇒ 需求静默不闭合)**: main 那 2 条 answer (周交卷复核 + 两条裁决) 的 key 没有任何 needs_from 引用 ⇒ merge 报 lint (★"多半是 key 写错了"★) ⇒ sw-lead 会一直重复催 ⇒ 已重挂到真实 key 上 ⇒ ★**4 条 need 当场从 pending 变 answered** (`iss451_license_isolation_cli_bypass` / `iss452_md5_manifest_recurrence` / `iss451_hard_metrics_gate_hookup` / `iss451_gate_hook_decision`) ★
- ★**缺陷③ (我自己的新 need 把链打红了 ⇒ 修在产生点)**: 新开的 boss-facing need `iss451_license_route_boss_20261211` ⇒ ★**闭环闸当场红** (T1 覆盖 0/1 · T2 模拟后仍挂 1 条) ⇒ ★**没有放宽闸, 也没有删 need** ⇒ ★**补齐三处**: 一页页 `DECISION_ONE_PAGER_2026-11-22.md` §㉡ 表格行 + 回函码 `LIC-1` + `state/board_decision_reply_mapper.py` ITEMS 表登记 ⇒ 闭环闸回全绿 (rc=0) ⇒ 门禁链回 rc=0 ★

## ★B2 · 验收标准自评 (逐条 通过|不通过|未验)

| 验收线 | 判据 | 自评 |
|---|---|---|
| ISS-453 新闸可签 | selftest 5/5 rc=0 + 主跑 rc=1 且红在 C2/C3 + 判据来源自证 | **通过** |
| ISS-452 补登记可签 | 闸源码 md5 逐字未动 + 闸实跑 7/7 rc=0 | **通过** |
| 硬指标新闸可签 | selftest 16/16 rc=0 + 逐字复现整机账 8/8 + demo 账 3/3 | **通过** |
| 挂链不新增红 | 挂链前后 rc 均 0 + **挂链前后逐字 0 行差异** (diff 空) ⇒ 挂链没动任何既有读数 | **通过** |
| Q5 不变成脚本自说自话 | Q5 仍由交接单正文 5 类数字正则判定 (`HARD_METRICS`) · 本次挂链未改 Q5 任何一行 | **通过** |
| need 真进 STATE.yaml | `iss452_md5_manifest_autogen_tool` 在 `needs_from` 且 state=pending | **通过** |
| 4 条 need 闭合 | STATE.yaml 里 4 条 `state=answered` + `answers=1` | **通过** |
| 老板面不漏项 | 闭环闸全绿 rc=0 (T1/T2/T3b 全过) | **通过** |
| 门禁链整体 | `state/gate_check.py` rc=0 · Q1 18/18 · Q2 3/3 · Q5 3/3 · Q6 rc=0 · Q7 10/10 · 缺口 3 条 | **通过** |
| ISS-453 新闸挂链 | ★**未验 (★有意不做★)** ⇒ 见 B5 卡点 | **未验 (有意)·按 L-29 不挂** |

## ★B3 · 证据分级

- **[实测]** 三条交付物的全部读数 (本机自跑, 逐字落 `state/.verify/20261211_0430_main/`) · 挂前/挂后门禁链 rc 与 Q 段 diff · 闸源码 md5 · 板三证跑前跑后未动 (闭环闸 T-边界自证 `611b869e…`)
- **[推算]** 4 条 need 的闭合判定 (依据 merge.py 的 key+ask_to 配对口径, 读数见 STATE.yaml)
- **[0数据]** 许可结论本身 (★老板侧·本机无数据★) · 旗舰 `.rknn` 的许可状态 (licensing-hold ⇒ 无许可文书)
- ★**不采**: sw-lead 报告里的任何"我已复核通过"字样 ⇒ 本轮全部自跑 ★

## ★B4 · 接口取值声明 (★本轮不变更任何锁死变量★)

- 本轮**零**接口取值变更 ⇒ `state/fragments/pm.yaml` 的 `interface_claims` 31 条一字未动 (★Q3 全员 1603 条读数不变★)
- 新增的两个 need 只带 `key/to/item/since/due/waiting_on/board` ⇒ **不产生接口值** ⇒ 零冲突 (merge 读数: 冲突 0)

## ★B5 · 未决项与卡点

1. ★**ISS-453 新闸暂不挂链** (★有判据★): 该闸 selftest 5/5 ⇒ 闸可信 ⇒ 它现在的红是**业务信号** ⇒ 按本项目自己的 **L-29 通则②** (★判红的闸, 在它要等的那件事落地前绝对不许挂链 ⇒ 挂进去 = 造出一道假红 ⇒ 现场会读成「板坏了」★) ⇒ ★**挂的时点判据 (机械可判)**: ① CLI/exec 层 4 处通道修完 (int8_chain.py:67 / rk3572_model_rebuild.sh:64 / rknn_bench.py:121,124 / iss263_extra_probe.py:8) ② `model_heads.onnx` (sha16=adac68f888bf61c2) 登记进台账 ③ 主跑 4/4 rc=0 ⇒ ★**那一天挂, 挂后 `gate_check.py` 必须 rc=0** ★
2. ★**机制侧派单已开**: need `iss451_cli_layer_manifest_check_gate_20261211` (to=sw-lead · due 2026-12-18) ⇒ ★**覆盖面 = 所有能变成产物的原语** (load_onnx / .build( / export_rknn / onnx.load …) ⇒ 不许只堵今天这 4 处 ⇒ 改既有脚本 = main 的派单地界 ⇒ 改造点先给 main 提方案 + 必须配反向用例 (不许把闸改软·L-40) ★
3. ★**许可路线 = 老板侧待答项**: need `iss451_license_route_boss_20261211` (to=boss · waiting_on=boss) + 一页页 §㉡ 表格行 + 回函码 `LIC-1` ⇒ ★**main 已拍**: 那个 `.rknn` **算交付物** ⇒ ★**在许可结论落地前, 它及其派生物不得进最终交付包** (已封) ⇒ ★**买不买许可 = 老板拍, main 不代拍** ⇒ 建议默认值 c+b (先封住 + 换栈并行) ★
4. ★**hw-lead 侧 4 条 iss451 need 仍未闭合** (`iss451_production_pack_exclude_dnp_flag` / `iss451_current_production_pack_void` / `iss451_dnp_isolation_semantics_fix_choice` / `iss451_dnp_isolation_fix_couples_iss190_0ohm_divider`) ⇒ ★**本轮只把"闸挂不挂"那条闭合了 (挂链决策已按 L-29 拍)** ⇒ ★**其余 3 条涉及投产包/生成器/语义差集 ⇒ 下一轮拍, 本轮不臆造** ★
5. ★**臂 ab 仍未到判词的时候** (★与上周报告同一状态★): 起跑 19:46:19 · PID 12150 · 1h07m+ 在跑 ⇒ ★**[RIPUP] 段计数 = 0 ⇒ 变量生效段未到** ⇒ ★**臂 ab 与臂 z 的 [PRIO] 段全量 diff = 0 行** ⇒ 变量只在 rip-up 段起作用 ⇒ ★**收工后实跑闸 + 逐网名净变化 vs 臂 z 才准下判词** ★

## ★B6 · 自证复现命令 (逐条可跑)

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
# ① 三条交付物 (自跑)
python3 SW/tools/check_model_asset_isolation_bypass.py --selftest   # 5/5 ALL TESTS PASS rc=0
python3 SW/tools/check_model_asset_isolation_bypass.py                # rc=1 · 2/4 · 红 = C2,C3
python3 SW/tools/check_sw_board_md5_rebase_readiness.py               # 7/7 rc=0
md5sum SW/tools/check_sw_board_md5_rebase_readiness.py               # 2099ca42a946f64b620e896ba8d2be0b
python3 SW/tools/sw_hard_metrics_report.py --selftest                # 16/16 rc=0
python3 SW/tools/sw_hard_metrics_report.py                           # rc=0 (主表)
# ② 挂链 (★挂前/挂后逐字对比★)
grep -c sw_hard_metrics_report state/gate_check.py                   # 2 (1 注释 + 1 路径)
diff state/.verify/20261211_0430_main/main_gate_before.txt \
     state/.verify/20261211_0430_main/main_gate_after.txt            # ★挂链前后·0 行差异 (空)★
diff state/.verify/20261211_0430_main/main_gate_before.txt \
     state/.verify/20261211_0430_main/main_gate_after3.txt | wc -l     # ★24 行·全部落在 Q4 (4 条 need 闭合的读数·不是新红)★
python3 state/gate_check.py                                          # rc=0 (缺口仍 3 条)
# ③ need 真进快照 + 4 条闭合
python3 state/merge.py                                                # 冲突 0
python3 state/check_boss_decision_onepager_closure.py                # 全绿 rc=0
python3 state/board_decision_reply_mapper.py --list | grep LIC-1     # 认得 ⇒ 老板不会白回一次
# ④ 板零写板自证
python3 state/check_boss_decision_onepager_closure.py | grep "板 md5" # 611b869e… ⇒ 611b869e…
```

★**备份**: `state/gate_check.py.bak_20261211_2100_main_hook_sw_hard_metrics` (md5 `9e1ee87d…` = 挂链前原文) · ★**本轮唯一改动 main 地界的文件**: `state/gate_check.py` (挂链) + `state/board_decision_reply_mapper.py` (回函码登记) + `DECISION_ONE_PAGER_2026-11-22.md` (追加 §㉡) + `state/fragments/pm.yaml` (原子写) ★
