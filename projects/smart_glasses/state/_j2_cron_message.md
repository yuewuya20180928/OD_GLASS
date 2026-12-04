★ISS-448 · J-2 判决趟 (★main 2026-12-04 09:0x 改口径·★)★

★**★口径变更 (★重要·★)★**: ★**老板 2026-12-04 08:50 已拍「D1~D7 按建议值设置」⇒ 7 条已落表 (★`state/fragments/pm.yaml` needs_from 段 7 条已带 decision/decided_at/decided_by·★`advance.py --json` 实读 decisions=0·★) ⇒ ⇒ 本臂跑用的【暂定值】= 老板拍的值 ⇒ ⇒ 本臂读数【不再是条件性的】⇒ ★**交卷页里「条件性声明」这一句要改成: 「本臂用的 7 条值 = 老板 2026-12-04 08:50 拍的值」★** ⇒ ★**但判决的范围限制仍然成立 (★见第 4 条·★) ⇒ 不许写成「最终板预测值」★**

★**背景**: ★**ISS-448 沙盒臂的板副本已在后台布线** (★06:45 起·PID 见 tmp/iss448/route.pid·TAG=iss448_cond·布线日志 logs/iss448/01_arm_route.log·链产物 tmp/iss448/chain/final_chain.kicad_pcb·★) ⇒ ★**板那一趟的「必须布通 21 行」可不可达, 就等这一趟的判决**★

★**步骤**:
1. ★**先读任务书**: ★**`state/dispatch_briefs/BOARDTRIP_STEP05_CONDITIONAL_SANDBOX_ARM_J2_2026-12-04.md`** (★权威·判决口径 + 交卷 8 件 + 已知坑·★) ★+ ★**`state/dispatch_briefs/BOARDTRIP_STEP05_CONDITIONAL_SANDBOX_ARM_2_2026-12-04.md`** 的 §2/§6 (★已知坑与上一趟的结论·★)
2. ★**若产物还没齐 ⇒ 每 5 分钟查一次, 最多等 75 分钟 (★★别重跑布线!·★) ⇒ 齐了再判★** ⇒ ★**齐的判据 = `tmp/iss448/chain/final_chain.kicad_pcb` 在盘 + 板副本 `tmp/iss448/iss448_cond.kicad_pcb` 在盘 + `logs/iss448/01_arm_route.log` 末尾出现「全流程结束」★**
3. ★**fresh DRC 一律走 `state/arm_fresh_readings.sh` (★同名 .drc.json 是上一步的输入 DRC·不是结果★)★**
4. ★**用既有闸判 J1~J4**: ★**`python3 HW/check_sandbox_preflight_route_feasibility.py --selftest`** (★期望 rc=0 末行 ALL TESTS PASS★) ★+ ★**`python3 HW/check_sandbox_preflight_route_feasibility.py --board <终板> --drc <fresh drc> --route-log <日志> --compare-board tmp/iss447/chain/final_chain.kicad_pcb --compare-drc tmp/iss447/chain/final_chain.kicad_pcb.drc.json --json`** ⇒ ★**不许另立标准**★ ⇒ ★**判决只许「达标」/「不达标」两个字·不许写「基本达标」·★** ★「不达标」也是好交卷 (★尤其「物理不可达」那一档 ⇒ 它直接回答老板那一栏·★)
5. ★**交卷 8 件写 `tmp/iss448/ISS448_J2_HANDOFF.md`** (★判决行 + 21 行逐条 + 未通归因 + J2/J3/J4 + 与基线臂逐项对比 + 板面差异逐条核对 + 闸 rc/selftest rc + 真板三证回读 + ★敏感度表★) ⇒ ★**然后给 main 一份结论 (★一句话判决 + 关键读数 + 老板那边需要知道的那一栏·★)★**

★**铁律 (★违反即废件★)★**: ★**零写板 (★真板三证 md5/size/mtime 跑前跑后逐字一致·★) · 零落表 (★三张真源表 + pm.yaml decisions 段·★) · 零改既有闸判据 · 零改 C4 桶值 / 零改「必须布通」清单 / 零往遗留清单加东西 · 零外发 · 零采购 · 不自签 state/issue_log.yaml · 沙盒只落项目盘 tmp/ (★臂板只作读数用·不许出 Gerber·不许进投产包·★)★**

★**★四个坑 (★必读·★)★**:
★**① 「板与网表 100% 一致」是【重出板】的结果 ⇒ ★3 条板面差异 (B02 / B11 / B32) 由重出自动满足·不用再改·★** (★实测: 重出板 = 185 器件 / 832 焊盘 / 缺失 0 · 多余 0 · Q_PG pad1=PWR_GOOD/pad2=BAT_SW/pad3=PWR_ON · D_ESD_USB_D.pad1=NET_USB_D_P_TYPEC · C_VBUS_GND 不在板上 (★生成器按 board=MAIN_PCB 过滤·★)★)
★**② 本臂实际覆盖 = {D1 板面那半 (两只上拉改挂 VDD_1V8_IO), D5 板面那半 (R_LED_G → (102.15,60.30)), 布局修正 21 钉位} + 现有网表内容 (重出)★** ⇒ ★**B07/B08 (ESD 3脚+挪位) / D2 (LIGHT_5V 加开关) / D6 (12 只换封装) / D7 (Q1Q2 8脚) / D3 (丝印) / P2 其余 35 条 本臂【不做】⇒ ★交卷页必须逐条写明「没做 + 为什么 + 对 J1~J4 的影响面」★** ★(★理由: ★B07/B08 的三个网不在「必须布通 20 网名」里·D7 的 BAT_GATE 也不在·⇒ 对 J1 无直接影响; ★但 D2 的 LIGHT_5V 与 D6 的电源链器件【在】⇒ 老板那两条已拍 ⇒ ★**板那一趟会把它们做进去 ⇒ 本臂的判决不等于最终板 ⇒ 写进敏感度表·★**)★**
★**③ 臂板 vs 官方板不可直接比 (★官方终板 18092 段 vs 臂板 ≈3005 段·工艺漂移·★) ⇒ A/B 只能两臂互比 (★基线 = tmp/iss447/chain/final_chain.kicad_pcb·★)★ ⇒ 且「unconnected 变少」≠ 板子更好 (★必须同看零铜网数 + 差分单边零铜对数·★)**★
★**④ 读数必须带级别标签 (★板级 / 日志级 / 推算级·★) · rc 要先 `rc=$?` 存下来再打印 (★L-35·★) ⇒ 且 rc 与正文读数双向可核★**
