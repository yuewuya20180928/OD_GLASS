# BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER · ★「没人跑的闸」的人工签核台账 (★按【页】签·★不按闸签★)

> ★**这页是什么**: ★**仓里没有闸在跑、但有人当天真跑过并认领的页 ⇒ 记在这里** ⇒ ★**机器判**: ★
> ★**页 md5 一变 ⇒ 签核自动失效** (★不用靠人记得★) · ★**闸名在盘上核不到 ⇒ 签核失效** ★
> ★**粒度 = 按【页】签 (★与 `HW/check_onepass_hw_gate_responsibility.py` 的 T2「每份判据页」口径一致★)**:
> ★**按闸签的代价 = 一道闸管多份页 ⇒ 页一改就不知道该重签哪一页** ⇒ 按页签 ⇒ 页 md5 一变就自动过期 ★
> ★**签字人分档**: ★机器跑的判据 = **main** (★它就是「那天有人跑过」的责任人★) · ★一次性的纯人工判断 (★例: 板框甲/乙★) = **老板** · 过程页/SOP 页 不需签 ★
> ★**规矩**: ★**只签当天实跑 rc=0 的** ⇒ ★**红的闸不许签** (★签了就把真红淹没★) ⇒ ★**红的缺口如实留着红** ★
> ★**本单 (★2026-12-03 21:4x main 建·★ISS-446 交办①★)**: ★**9 道闸 · 13 条签核** (★全部 rc=0 实跑过★) ·
> ★**故意没签的**: ★HW/check_som_area_overlap.py (★今天 rc=1 · ★它是 SOM_AREA 重叠那道闸 —— 正好是「板那一趟」布局问题的探针★) ★
> ★**表格写法**: ★**单元不许加反引号** (★闸的解析器直接拿单元当路径核★·★加了核不到 ⇒ T3 判红·★2026-12-03 21:5x 自曝并已修★) ★

| 页名 | 闸名 | 页 md5 | 判据读数 | 签字人 | 签字时间 | 备注 |
|---|---|---|---|---|---|---|
| HW/PCB/BOARD_ONEPASS_PREFLIGHT.md | HW/check_board_frame_caliber.py | ec8c847dbad33754a7b2006ff0d9bbd9 | rc=0 (★2026-12-03 实跑★) | main | 2026-12-03 | ★当天实跑过·★页 md5 一变即失效★ |
| HW/PCB/BOARD_ONEPASS_WORKPACKET.md | HW/check_board_frame_caliber.py | 607a88ae52ad60493a7292c66cec64db | rc=0 (★2026-12-03 实跑★) | main | 2026-12-03 | ★当天实跑过·★页 md5 一变即失效★ |
| HW/PCB/BOARD_ONEPASS_COMMIT_ORDER.md | HW/check_board_frame_caliber.py | 106ba9e041123e08bf22bac4a91dd356 | rc=0 (★2026-12-03 实跑★) | main | 2026-12-03 | ★当天实跑过·★页 md5 一变即失效★ |
| HW/PCB/BOARD_ONEPASS_WORKPACKET.md | HW/check_iss354_manufacturability.py | 607a88ae52ad60493a7292c66cec64db | rc=0 (★2026-12-03 实跑★) | main | 2026-12-03 | ★当天实跑过·★页 md5 一变即失效★ |
| HW/PCB/BOARD_ONEPASS_PREFLIGHT.md | HW/check_iss354_mfg_closure.py | ec8c847dbad33754a7b2006ff0d9bbd9 | rc=0 (★2026-12-03 实跑★) | main | 2026-12-03 | ★当天实跑过·★页 md5 一变即失效★ |
| HW/PCB/BOARD_ONEPASS_WORKPACKET.md | HW/check_iss354_mfg_closure.py | 607a88ae52ad60493a7292c66cec64db | rc=0 (★2026-12-03 实跑★) | main | 2026-12-03 | ★当天实跑过·★页 md5 一变即失效★ |
| HW/PCB/BOARD_ONEPASS_WORKPACKET.md | HW/check_onepass_s10_manifest.py | 607a88ae52ad60493a7292c66cec64db | rc=0 (★2026-12-03 实跑★) | main | 2026-12-03 | ★当天实跑过·★页 md5 一变即失效★ |
| HW/PCB/BOARD_ONEPASS_PREFLIGHT.md | HW/check_part_selection_matrix.py | ec8c847dbad33754a7b2006ff0d9bbd9 | rc=0 (★2026-12-03 实跑★) | main | 2026-12-03 | ★当天实跑过·★页 md5 一变即失效★ |
| HW/PCB/BOARD_ONEPASS_WORKPACKET.md | HW/check_part_selection_matrix.py | 607a88ae52ad60493a7292c66cec64db | rc=0 (★2026-12-03 实跑★) | main | 2026-12-03 | ★当天实跑过·★页 md5 一变即失效★ |
| HW/PCB/BOARD_ONEPASS_WORKPACKET.md | HW/check_pcb_generator_defaults.py | 607a88ae52ad60493a7292c66cec64db | rc=0 (★2026-12-03 实跑★) | main | 2026-12-03 | ★当天实跑过·★页 md5 一变即失效★ |
| HW/PCB/BOARD_ONEPASS_PREFLIGHT.md | HW/check_step1_parts_spec.py | ec8c847dbad33754a7b2006ff0d9bbd9 | rc=0 (★2026-12-03 实跑★) | main | 2026-12-03 | ★当天实跑过·★页 md5 一变即失效★ |
| HW/PCB/BOARD_ONEPASS_WORKPACKET.md | MECH/check_onepass_mech_sync.py | 607a88ae52ad60493a7292c66cec64db | rc=0 (★2026-12-03 实跑★) | main | 2026-12-03 | ★当天实跑过·★页 md5 一变即失效★ |
| HW/PCB/BOARD_ONEPASS_WORKPACKET.md | MECH/check_onepass_struct_crosscheck.py | 607a88ae52ad60493a7292c66cec64db | rc=0 (★2026-12-03 实跑★) | main | 2026-12-03 | ★当天实跑过·★页 md5 一变即失效★ |
