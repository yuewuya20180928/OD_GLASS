# ★main 轮次日志 · 2026-12-04 00:0x · 老板 23:51「7 条按建议默认值走」代录落地★

> ★**一句话**: ★**老板的 7 条待拍板项全部按建议默认值落进产生点 (★6 answers + 3 claims + 5 issue + 2 页追加·★零写板·零落表·零外发·零采购单·未代拍任何桶值★) ⇒ ★**机器读数: 老板待拍板面 2 → 0** ★

## ★0 · 触发
- ★**老板原话 (★逐字★)**: 「7条待我拍板的按照建议的默认值走」 ★2026-12-03 23:51 · webchat ★
- ★**单子 = `state/DECISION_REQUEST_2026-12-03_2315.md` §1 的 7 条 (★每条带建议默认值 + 证据等级 + 不拍的后果·★本机 23:13 实算★)** ★

## ★1 · 落点对照 (★7 条 → 14 处·★全部落在产生点★)

| # | 老板裁定 | 落点 |
|---|---|---|
| ① | **B 组 2 条按草案 v1 落** (8 条判据原值 + 采集顺序 + 原始读数纪律 + ISO 12870:2016 A.6 引用订正 ISO 12845) | pm.yaml answers ×2 (`proto_wear_criteria` / `mech_mat_nose_pad_criteria`, to=mech-lead) · 草案页 `state/DRAFT_B_PROTO_WEAR_NOSE_PAD_CRITERIA_2026-12-03.md` §5 追加 · ISS-038 |
| ② | **波导走 B (瑞声×Dispelix·卡槽+可换压框占位) + FOV 目标 30° 档 + 眼盒 A_e ≤ 62 mm² 作选型硬前置** | pm.yaml answers ×2 (`iss134_…waveguide_vendor_and_fov` / `iss208_…eyebox_le_62mm2_gate`) + claim `iss134_waveguide_route_b_and_fov_30deg` · ISS-063 |
| ③ | **产品件三条几何走解 A** (隔热层局部化 + 电池段单件箱形 0.95/0.65mm; 镜腿仍 7.30mm; 打印包按 §6 修订清单重出: 电池槽 4.90→4.75 + 0.8 顶板 + 配作孔 ⌀2.0→2.4 + 走线槽移到电芯上方) | claim `iss060_sol_a_pack_revision_v1` · ISS-060 (★动作方 = mech-lead·本单只定口径不代做★) |
| ④ | **不加第 4 个总工** (首个样机 ID/CMF 用现成件 + 结构侧给佩戴尺寸约束) | ISS-038 closed (★佩戴判据由 ① 的 8 条一并定稿★) |
| ⑤ | **demo 板只买两样**: 数显卡尺+千分尺 / RK3572 板(FET3572-C 在售)+电源表·电流探头; M-DIZZY 走 0 成本; 热电偶/假皮肤不采购 | claim `iss041_demo_test_equipment_authorization` (★只登记授权·金额待老板给·零采购单·零外发★) · ISS-041 (★status 保持 open·due→2026-12-11·剩余阻塞 = 金额 + 执行★) |
| ⑥ | **先不发** (11-11 + 11-12「不再发信」⇒ 代理转达属外发) | ISS-106 closed (★要发需老板另给一句明确授权·代理信抬头「待批准」保留★) |
| ⑦ | **整机散热两问 → 整机阶段再说** (12-03「结构相关全部放开」; 主约束是 43°C 皮肤红线) | pm.yaml answers ×2 (`iss219_mech_c7_sink_area_confirm` / `iss222_mech_c7b_sink_is_metal_not_print`) |

★**另**: ★`DECISION_ONE_PAGER_2026-11-22.md` §㉝ 追加决策记录段 (★追加式·老字一字未删★) ★

## ★2 · 机器读数 (★本机实跑★)
- ★**`state/advance.py --json` 的 decisions 段: 2 → 0** (★落表前是 B 组 2 条 `proto_wear_criteria` / `mech_mat_nose_pad_criteria`★) ★
- ★**闭环闸 `state/check_boss_decision_onepager_closure.py` rc=0 全绿** (T1/T2/T3/T3b/T4 全过) ★
- ★**`state/merge.py` rc=0 · `state/gate_check.py` rc=0 (Q1 18/18)** ★
- ★**`state/issue_check.py` 违规 33 → 24** (★落表前 29 ⇒ **净减 5**·★我落的 5 条现在零违规★) ★
- ★**板三证逐字未变**: `611b869e13518c3c023fb178f91a0075` / 4,940,213 B / `2026-11-06 07:07:17.362193413` ⇒ **29 天未动** ⇒ **G1 仍开·不许投板** ★
- ★**pm.yaml: answers 225 条 (无同 key 双答案) · interface_claims 25 条** ★

## ★3 · ★★两处自曝 (★当场修·不藏★)★★
- ★**① 第一趟落表把 4 条 issue 直接置 `closed`, 漏了 `verify_by` / `verify_date` / `verify_result` ⇒ `issue_check.py` C3 (验证分离) 当场判违规 ⇒ 违规 29 → 33** ⇒ ★**修法 = 补三个字段 (verify_by=main·★owner=boss ⇒ 不能是 boss★·verify_date=2026-12-04·verify_result=pass) + note 追加核对记录 ⇒ 违规回到 24** ⇒ ★**脚本: `state/_apply_20261204_0010_main_fix_closed_verify_fields.py`** ★
- ★**② 6 条新 answer 的 `to` 字段被我写成了 `mech` (★`req_frag[:-5]` 截断 bug★) ⇒ 盘上既有 64 条都是 `mech-lead` ⇒ 改为 `mech-lead` (★现分布: mech-lead 70 / hw-lead 67 / sw-lead 54 / main 32 / boss 2★)** ★
- ★**③ 落表脚本第一版的自证有个真 bug (★自曝★)**: ★**拿【已改过】的 items 去比【重 dump 出来的】items ⇒ 恒等于 ⇒ 变了一个字都测不出来** ⇒ ★**修法 = 改动前先 `copy.deepcopy` 存快照, 再拿快照比** ⇒ ★**教训: 自证必须拿「改动前的快照」比, 不然自证是自欺** ★

## ★4 · 边界 (★随这一拍一起记下★)
- ★**零外发** (★代理信抬头「待批准」保留·真要发需老板另给一句明确授权★) ★
- ★**零采购单** (★ISS-041 只登记授权·金额待老板给·执行由老板本人或另行授权★) ★
- ★**零写板 / 零落表** (★板三证 + 三张真源表 md5 未变★) ★
- ★**未代老板拍任何桶值** (★C4 那 45 行桶值仍是老板 12-01 09:19 那一栏·本拍只摘这 7 条★) ★
- ★**没动既有闸判据 · 没动既有页正文 (只追加) · 没 spawn** ★
- ★**ISS-041 的 status 保持 open** (★东西没到手 ⇒ G3 那一关仍不可判通过·★真红不许被签核淹没★) ⇒ ★**它从「拍板面」摘掉了, 变成「执行面」(剩 2 步: 金额 + 执行)** ★

## ★5 · 备份
- `state/fragments/pm.yaml.bak_20261204_000040_88821_main_land_boss_7`
- `state/issue_log.yaml.bak_20261204_000040_88821_main_land_boss_7`
- `state/issue_log.yaml.bak_20261204_000504_90179_main_fix_closed_verify`
- `state/DRAFT_B_PROTO_WEAR_NOSE_PAD_CRITERIA_2026-12-03.md.bak_20261204_000040_88821_main_land_boss_7`
- `DECISION_ONE_PAGER_2026-11-22.md.bak_20261204_000040_88821_main_land_boss_7`
