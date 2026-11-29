# ★ISS-414 · 「板那一趟」补丁的【沙盒预演 + 落地闸】 —— §7.1 的 P1~P5 逐块试过 · 补丁顺序能不能调 ★

★**owner**: hw-lead (硬件总工) · ★**日期**: 2026-11-25 · ★**派活**: `state/dispatch_briefs/ISS-414_hw_patch_sandbox_preflight.md` (项目总工 06:3x) ★
★**上游**: ISS-412 (hw-lead, 已签收) ⇒ `HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md` §7.1 = 6 处精确到行的补丁 P1~P6 + `HW/check_onepass_veto_to_boardside_gap.py` ★
★**本单只回答一个问题**: ★**「如果 main 照 §7.1 把 P1~P5 落了, 到底会发生什么? 会不会踩到既有闸的假红? 补丁顺序能不能调?」** ★
★**本单零写板 · 零落表 · 零改既有闸判据 · 零改既有页正文 · 零挂链 · 零外发 · 不代拍** ★

---

## §0 · 口径 (★先说清楚本页每个数字是怎么来的★)

| 项 | 口径 |
|---|---|
| ★**读数来源** ★ | ★**本机实跑** (★沙盒 `tmp/iss414/`★) · ★**不抄任何 agent 报告★** · ★**不重跑 4.9 MB 板文件扫描★** (板三证走 md5/size/mtime, 不用 pcbnew) ★ |
| ★**「真盘零写入」怎么保证** ★ | ★**P1/P2/P3 只打在【覆盖度闸的沙盒副本】上** (`tmp/iss414/coverage_*.py`) ⇒ 真件 `HW/check_onepass_preflight_coverage.py` md5 `fc37ea0eee9cea6a1f2b91e3d2f581dc` 开工前后逐字相同 ★ |
| ★**P4/P5 怎么办** ★ | ★**本单【不在沙盒里改 markdown】** ⇒ §3 只出【精确到行的 diff 建议】交 main ★ ⇒ ★**但影响面用【内存态求值】量了** (★把拟新增的条目 / 子项在【内存里】喂给既有闸的判据函数, 一个 markdown 字节都没写★) ★ |
| ★**rc 的含义** ★ | `0` = 全绿 · `1` = 有不通过项 · `2` = 用法错 · ★**红的是【现状】或【假红】, 不是闸故障★** ★ |
| ★**证据分级** ★ | `[实测]` = 本机实跑出来的读数 · `[推算]` = 由实测读数推导 (★本单所有结论都能追到某条 `[实测]`★) · ★**本页没有任何 `[0数据]` 的结论★** ★ |
| ★**本单【不】回答什么** ★ | ★**补丁落不落 / 挂不挂链 / 顺序怎么定 = main 的地界** ⇒ §7 的问句一条都不代拍 · 机器块 `decision_taken_here = "not_decided_here"` ★ |

---

## §1 · 沙盒做法 + env 入口清单 (★这条通路本机实测可用★)

### §1.1 · 做法

★**沙盒位置 = `tmp/iss414/` (★项目内, 不写系统 /tmp★)** ★

```bash
# ① 复制覆盖度闸 (只改副本, 真件零动)
cp HW/check_onepass_preflight_coverage.py tmp/iss414/coverage_base.py
# ★副本里把 HERE/PROJ 指向【真项目】(否则 import landing_md5 / board_reboard 会 ModuleNotFoundError)★
# ② 逐个变体: P1 加 SOURCES / P2 加 MARKERS / P3 加 WP02_BINDING
# ③ 每步复跑四条命令, 记 rc + 关键红项原文
python3 tmp/iss414/coverage_<变体>.py                    # 覆盖度闸裸跑
python3 tmp/iss414/coverage_<变体>.py --selftest          # 覆盖度闸自测
VETO2SIDE_COVERAGE=tmp/iss414/coverage_<变体>.py \
  python3 HW/check_onepass_veto_to_boardside_gap.py        # ISS-412 闸裸跑
VETO2SIDE_COVERAGE=tmp/iss414/coverage_<变体>.py \
  python3 HW/check_onepass_veto_to_boardside_gap.py --selftest
```

★**沙盒产物**: `tmp/iss414/coverage_{base,p1,p2,p3,p1p2,p1p3,p2p3,p1p2p3,p3full}.py` (9 份) + `tmp/iss414/mk_variants.py` + `tmp/iss414/run_matrix.sh` + `tmp/iss414/inmem_eval{,2,3}.py` + `tmp/iss414/logs/` (每格 rc 的原始输出) ★

### §1.2 · env 入口清单 (★全部本机 grep 出来, 逐条列★
★**注意**: `PREFLIGHT_PRO` 也存在 (覆盖度闸读 `.kicad_pro` 的路径), brief 里没列, 本单顺手补上 ★)

| 闸 | 环境变量 | 读的是 | 本单用在哪 |
|---|---|---|---|
| ★覆盖度闸 ★ | `PREFLIGHT_CHECKLIST` | 清单页 `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` | 沙盒 §2 变体 (★本单用不到, 因为 P4 不落 markdown★) |
| ★覆盖度闸 ★ | `PREFLIGHT_WORKPACKET` | 作业包 `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` | ★覆盖度闸 `--selftest` 自带的反例会换它★ |
| ★覆盖度闸 ★ | `PREFLIGHT_PCB` / `PREFLIGHT_PRO` / `PREFLIGHT_NETLIST` / `PREFLIGHT_PINS` / `PREFLIGHT_BOM` | 板 / `.kicad_pro` / 网表 / 脚表 / BOM | ★P6 受保护 5 件★ |
| ★覆盖度闸 ★ | `LANDING_LEDGER` | 落表台账 `HW/SCHEMATIC_LANDING_V1_LANDED.md` | ★P6 网表/脚表/BOM 的基线来源★ |
| ★ISS-412 闸 ★ | `VETO2SIDE_COVERAGE` | ★覆盖度闸【源码】 (★只 AST 取 MARKERS/SOURCES/WP02_BINDING 三个常量★) ★ | ★**★P1/P2/P3 的效果就是通过它注进去的★** ★ |
| ★ISS-412 闸 ★ | `VETO2SIDE_PREFLIGHT` / `VETO2SIDE_WORKPACKET` | 清单页 / 作业包页 | ★T2 的登记通道之一 (★作业包 §0.2③ 那一行★) ★ |
| ★ISS-412 闸 ★ | `VETO2SIDE_AUDIT` | 真相页 `..._VETO_TO_BOARDSIDE_GAP_AUDIT.md` | ★T1/T3 的注册表 + T5 的基线★ |
| ★ISS-412 闸 ★ | `VETO2SIDE_PCB` / `VETO2SIDE_GATECHECK` / `VETO2SIDE_OUTBOX` | 板 / 门禁链 / outbox | ★T5★ |
| ★**本单新闸** ★ | `PATCHGATE_COVERAGE` / `PATCHGATE_PREFLIGHT` / `PATCHGATE_WORKPACKET` / `PATCHGATE_REGISTRY` / `PATCHGATE_GATECHECK` / `PATCHGATE_PCB` / `PATCHGATE_OUTBOX` | 对应 7 件 | ★落地闸自测换副本用★ |

---

## §2 · P1 / P2 / P3 逐步 rc 矩阵 (★每格都是本机实测 rc, 红项原文照抄★)

★**表 2.1 · 核心矩阵 (★按 §7.1 的依赖顺序: 基线 → P1 → P2 → P3★)** ★

| 步 | 覆盖度闸裸跑 rc | 覆盖度闸 `--selftest` rc | ISS-412 闸裸跑 rc | ISS-412 闸 `--selftest` rc | ★关键红项原文摘录★ |
|---|---|---|---|---|---|
| ★**步 0 · 基线** (★沙盒里什么都不改★) | ★**0** ★ | ★**0** ★ | ★**1** ★ | ★**0** ★ | 覆盖度闸 P1~P6 全绿 (`覆盖度: 26 个标记全部在清单里: ✔`) · ISS-412 闸: `❌ ★差集★ 否决项 V-1 的板侧动作 [4 个 SoM 座 (J_SOM_P1..P4) 加 pin-1 极性丝印/缺口] 未进「板侧项全集」(§2 清单 / §0.2③ / 26 MARKERS 三处都找不到) ⇒ 板那一趟会漏做` (★T2 红 5 条 + T4 红 5 条盲区★) |
| ★**步 1 · P1** (`SOURCES` 加 `"ISS-354"`) | ★**0** ★ | ★**0** ★ | ★**1** ★ | ★**0** ★ | ★**与基线逐行相同 (零红项变化)★** ⇒ ★**P1 单独落: 零假红★** |
| ★**步 2 · P2** (`MARKERS` 加 `"U_PWR_SW"`) | ★**1** ★ | ★**1** ★ | ★**1** ★ | ★**0** ★ | ★覆盖度闸 P4 红★: `❌ ★板侧标记 U_PWR_SW 在清单里找不到 ⇒ 漏项 (★它只存在于来源交卷单里 ★)` · ★ISS-412 闸 T4 多一条★: `❌ 盲区 [GAP-2] 的注册表声明 blind_class=['new_refdes_not_in_MARKERS', 'same_marker_different_action'] 与本闸实算 ['same_marker_different_action'] 不一致 ⇒ 判红` |
| ★**步 3 · P3** (`WP02_BINDING` 加 ⑧ 键) | ★**1** ★ | ★**1** ★ | ★**1** ★ | ★**0** ★ | ★覆盖度闸 P4 红★: `❌ 作业包 §0.2 ③ 解析出的子项集合 = ['①', '②', '③', '④', '⑤', '⑥', '⑦'], 而判据绑定表认识的是 ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧'] ⇒ ★作业包改了 / 绑定表过期 (fail-closed)★` |

★**表 2.2 · 顺序探测矩阵 (★回答「顺序能不能调」用★)** ★

| 变体 | 覆盖度闸裸跑 | 覆盖度闸 `--selftest` | ISS-412 闸裸跑 | ISS-412 闸 `--selftest` | ★读数含义★ |
|---|---|---|---|---|---|
| ★`base` (无补丁) ★ | 0 | 0 | 1 | 0 | 基线 |
| ★`p1` (只 P1) ★ | 0 | 0 | 1 | 0 | ★**P1 单独落 = 零影响**★ |
| ★`p2` (只 P2) ★ | ★**1** ★ | ★**1** ★ | 1 | 0 | ★**P2 单独落 = 把覆盖度闸打红 (假红)★** |
| ★`p3` (只 P3) ★ | ★**1** ★ | ★**1** ★ | 1 | 0 | ★**P3 单独落 = 把覆盖度闸打红 (假红)★** |
| ★`p1p2` ★ | ★**1** ★ | ★**1** ★ | 1 | 0 | ★P1 救不了 P2 的红 (两者是【独立判据】)★ |
| ★`p1p3` ★ | ★**1** ★ | ★**1** ★ | 1 | 0 | ★P1 救不了 P3 的红★ |
| ★`p2p3` ★ | ★**1** ★ | ★**1** ★ | 1 | 0 | 同上 |
| ★`p1p2p3` (★§7.1 的顺序全落★) ★ | ★**1** ★ | ★**1** ★ | 1 | 0 | ★**照 §7.1 的顺序全落 ⇒ 覆盖度闸是红的★** |
| ★`p3full` (★P3 加 ⑧⑨⑩⑪⑫ 五键 + `WP02_ORDINALS` 扩到 ⑫★) ★ | ★**1** ★ | ★**1** ★ | 1 | 0 | 两条红: `板侧标记 U_PWR_SW 在清单里找不到` + `作业包 §0.2 ③ 解析出的子项集合 = ['①'..'⑦'], 而判据绑定表认识的是 ['①'..'⑫']` |

★**表 2.3 · 内存态求值 (★P4/P5 的影响面 · ★一个 markdown 字节都没写★)** ★

★**做法**: 把「拟新增的 5 条 §2 条目」和「拟新增的 5 个 §0.2③ 子项」在【内存里】喂给既有闸的判据函数 (`check_P4` / `check_T2` / `check_T4` / `check_P4_workpack_coverage`), ★**只 monkeypatch 函数的入参, 不写任何文件★** ★

| 场景 | 覆盖度闸 P1~P6 | ISS-412 闸 T2 (差集) | ISS-412 闸 T4 (盲区) | ★读数★ |
|---|---|---|---|---|
| ★现状常量 × 现状 33 条 ★ | P4 ❌ (5 条 `source_iss=ISS-354` 来源不明) | ❌ 红 5 条 | ❌ 红 5 条 | 基线 |
| ★现状常量 × 33+5 条 (P4 落) ★ | P4 ❌ (5 条来源不明) | ❌ 红 5 条 | ❌ 红 5 条 | ★**P4 单独落 = 覆盖度闸红 (来源不明) ⇒ P1 必须先于 P4**★ |
| ★**P1 落** × 现状 33 条 ★ | ★**全绿** ★ | ❌ 红 5 条 | ❌ 红 5 条 | ★**P1 落 ⇒ 覆盖度闸不受影响**★ |
| ★**P1 落** × 33+5 条 (P4 落) ★ | ★**全绿** ★ | ❌ 红 5 条 | ❌ 红 5 条 | ★**P1+P4 ⇒ 覆盖度闸绿; 但 ISS-412 闸还红 (见 §4.2)★** |
| ★P1+P2 落 × 现状 33 条 ★ | P4 ❌ (`板侧标记 U_PWR_SW 在清单里找不到`) | ❌ 红 5 条 | ❌ 红 + 多一条 `blind_class 不一致` | ★**P2 单独落 = 覆盖度闸红**★ |
| ★**P1+P2 落** × 33+5 条 ★ | ★**全绿** ★ | ❌ 红 5 条 | ❌ 红 + `blind_class 不一致` | ★**P1+P2+P4 ⇒ 覆盖度闸绿**★ |
| ★ISS-412 闸 · **通道①** (`covered_by_item` 指向 5 条新条目) ★ | — | ★**✔ 绿 (差集 0 条)** ★ | ★**✔ 绿** ★ | ★**要改真相页 §5 机器块★** |
| ★ISS-412 闸 · **通道②** (§0.2③ 那一行含 5 组 probe token 全文) ★ | — | ★**✔ 绿 (差集 0 条)** ★ | ★**✔ 绿** ★ | ★**不用改真相页 · 代价是 §0.2③ 那一行要塞 16 个串★** |

★**表 2.4 · 覆盖度闸 P4 加严块 · P3 × P5 × P4 三维矩阵 (★ISS-343 加严块★)** ★

| `WP02_BINDING` (P3) | 作业包 §0.2③ (P5) | §2 条目 (P4) | 加严块 rc | ★红项原文★ |
|---|---|---|---|---|
| 未落 (现状) | 未落 | 未落 | ✔ 绿 | — |
| 未落 | 未落 | 落 | ✔ 绿 | ★**§2 加条目不影响加严块**★ |
| 未落 | ★落★ | 未落 | ★❌ 红★ | `❌ 作业包 §0.2 ③ 解析出的子项集合 = ['①'..'⑩'], 而判据绑定表认识的是 ['①'..'⑦'] ⇒ ★作业包改了 / 绑定表过期 (fail-closed)★` |
| 未落 | 落 | 落 | ❌ 红 | 同上 + 3 条 `是板改项但判据绑定表里没有它 ⇒ 漏判 (fail-closed)` |
| ★P3full 落★ | 未落 | 未落 | ★❌ 红★ | `❌ 作业包 §0.2 ③ 解析出的子项集合 = ['①'..'⑦'], 而判据绑定表认识的是 ['①'..'⑫']` |
| P3full 落 | 未落 | 落 | ❌ 红 | 同上 |
| P3full 落 | 落 | 未落 | ❌ 红 | 5 条 `缺对应 item: ['B34_…'] ⇒ ★那一趟会漏做这一项★` |
| ★**P3full 落** ★ | ★**落** ★ | ★**落** ★ | ★**✔ 绿** ★ | ★**P3+P5+P4 三者齐 ⇒ 绿★** |

★**表 2.5 · 作业包 §0.2③ 的解析口径实测 (★为什么 P3 不止「加 ⑧ 键」★)** ★

| 作业包 §0.2③ 的内容 | 覆盖度闸 `WP02_ORDINALS` | 解析出的子项数 | ★读数★ |
|---|---|---|---|
| 现状 (①~⑦) | `①②③④⑤⑥⑦⑧⑨⑩` (★现状★) | **7** | ★与绑定表 7 项一致 ⇒ 现状绿★ |
| 加 ⑧⑨⑩⑪⑫ 5 项 | `①②③④⑤⑥⑦⑧⑨⑩` (★§7.1 原样★) | **10** | ★**⑪⑫ 被吞进 ⑩ 的正文里 ⇒ 解析不出来**★ |
| 加 ⑧⑨⑩⑪⑫ 5 项 | `①②③④⑤⑥⑦⑧⑨⑩⑪⑫` (★**必须一并扩**★) | **12** | ★解析出 12 项 ⇒ 与「加 5 键」的绑定表对得上★ |

---

## §3 · P4 / P5 的【精确到行 diff 建议】 (★本单不落 · 一行都没进既有文件 · 留给 main★)

★**表 3.0 · §7.1 原文照抄 (★上游 §5 机器块 `patch_proposals_for_main` 逐字★)** ★

| # | 目标文件 | 行锚 | 改什么 | 为什么必须 |
|---|---|---|---|---|
| ★**P1** ★ | `HW/check_onepass_preflight_coverage.py` | ★**L98-L100 (`SOURCES`)** ★ | ★**`SOURCES` 加 `"ISS-354"` (11 -> 12)** ★ | 不加 ⇒ 任何 `source_iss=ISS-354` 的条目被判「来源不明」直接红 |
| ★**P2** ★ | `HW/check_onepass_preflight_coverage.py` | ★**L87-L91 (`MARKERS`)** ★ | ★**`MARKERS` 加 `"U_PWR_SW"` (26 -> 27)** ★ | 标记集漏它 ⇒ 覆盖度闸块① 对这只件零敏感 |
| ★**P3** ★ | `HW/check_onepass_preflight_coverage.py` | ★**L251-L259 (`WP02_BINDING`)** + ★**L265 (`WP02_ORDINALS`)** ★ | ★**`WP02_BINDING` 加 ⑧⑨⑩⑪⑫ 五键 + `WP02_ORDINALS` 扩到 ⑫** ★ | ★**§7.1 只写「加 ⑧ 键」是不够的 —— 表 2.5 实测: ⑪⑫ 会被吞进 ⑩★** ★ |
| ★**P4** ★ | `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` | ★**§2 逐条表 + §7 JSON 块 (两处必须同步!)** ★ | ★**新增 5 条 (§3.2 逐字段给全)** ★ | §2 = 板侧项全集的真源 |
| ★**P5** ★ | `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` | ★**§0.2 ③ 那一行 (L47)** ★ | ★**板侧改动清单 7 项 -> 12 项 (★§3.3 给全文★)** ★ | §0.2③ = 「板只改一次」那一趟的开工前置清单 |
| ★**P6** ★ | `state/gate_check.py` | ★**钉板闸链 (L263-L274 那一段)** ★ | ★**是否把闸挂进去 ⇒ main 拍, 本单零挂链** ★ | 挂链后它会成为那一趟的开工前置闸 |

### §3.1 · P1 / P2 / P3 的 diff (★`HW/check_onepass_preflight_coverage.py` · ★一行都不许改判据方向, 只许加成员★)

```diff
--- a/HW/check_onepass_preflight_coverage.py
+++ b/HW/check_onepass_preflight_coverage.py
@@ L87-L91 @@ MARKERS
 MARKERS = ["D_ESD_CAM", "Q_AND", "Q_PG", "D_ESD_TC", "U_LDO_S28", "J_CHG",
            "D_CHG_LED", "D_LED_G", "D_LED_R", "SW_BOOT", "SW_KEY_PWR",
            "SW_KEY_VM", "SW_KEY_VP", "SW_RST", "R_SEL_D3_P", "J_DEBUG",
            "J_UART", "R_SUPV_DIV", "U_SUPV", "TPS7A20", "Q_ENVC",
-           "D_ESD_USB_D", "C_REGN", "C_VBUS_GND", "U_EN_SW", "R_BAT_DET_1"]
+           "D_ESD_USB_D", "C_REGN", "C_VBUS_GND", "U_EN_SW", "R_BAT_DET_1",
+           "U_PWR_SW"]

@@ L98-L100 @@ SOURCES
 SOURCES = {"ISS-239", "ISS-241", "ISS-244", "ISS-247", "ISS-266",
            "ISS-269", "ISS-271", "ISS-274", "ISS-276", "ISS-283",
-           "ISS-290"}
+           "ISS-290", "ISS-354"}

@@ L251-L259 @@ WP02_BINDING
     "⑥": (["B07_ESD_USB_D_3PIN", "B08_ESD_USB_D_NEAR", "B09_ESD_USB_D_MINUS"], []),
+    "⑧": (["B34_SOM_PIN1_SILK"], []),
+    "⑨": (["B35_LOADSW_UQFN4_LAND"], []),
+    "⑩": (["B36_FP_5REF_SWAP"], []),
+    "⑪": (["B37_FP_TPS7A20_FAMILY"], []),
+    "⑫": (["B38_Q1Q2_PADNET"], []),
 }

@@ L265 @@ WP02_ORDINALS
-WP02_ORDINALS = "①②③④⑤⑥⑦⑧⑨⑩"
+WP02_ORDINALS = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫"
```

★**⚠ P3 的 ⑧⑨⑩⑪⑫ 绑定表各绑一条 item (★一一对应, 不许一绑多/一多绑★)★** ★
★**⚠ `WP02_BINDING` 的键必须是【作业包 §0.2③ 里真出现的 ordinal】** ⇒ ★**P3 与 P5 必须同落, 且 P5 要写出 ⑧⑨⑩⑪⑫ 五个子项, 否则加严块 fail-closed 判红 (★表 2.4 实测★)★** ★
★**⚠ `WP02_ORDINALS` 漏扩 ⇒ 覆盖度闸自己只解析出 10 项 (★表 2.5 实测★)⇒ 仍判红** ★

### §3.2 · P4 的 5 条新条目 (★`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` §7 JSON 块 · ★9 个固定字段一个不许少★)

★**id 建议名**: `B34_SOM_PIN1_SILK` / `B35_LOADSW_UQFN4_LAND` / `B36_FP_5REF_SWAP` / `B37_FP_TPS7A20_FAMILY` / `B38_Q1Q2_PADNET` (★**与 §7.1 一字不差★**) ★

| 字段 | B34_SOM_PIN1_SILK | B35_LOADSW_UQFN4_LAND | B36_FP_5REF_SWAP | B37_FP_TPS7A20_FAMILY | B38_Q1Q2_PADNET |
|---|---|---|---|---|---|
| ★`id` ★ | `B34_SOM_PIN1_SILK` | `B35_LOADSW_UQFN4_LAND` | `B36_FP_5REF_SWAP` | `B37_FP_TPS7A20_FAMILY` | `B38_Q1Q2_PADNET` |
| ★`source_iss` ★ | ★`ISS-354`★ | ★`ISS-354`★ | ★`ISS-354`★ | ★`ISS-354`★ | ★`ISS-354`★ |
| ★`title` ★ | 4 个 SoM 座 (J_SOM_P1..P4) 加 pin-1 极性丝印/缺口标注 (F.SilkS) | U_EN_SW / U_PWR_SW 的 land 换成 UQFN-4 (RAA) 真 land | Q1/Q2 -> VSON-8 3.3x3.3 (8 脚 + 中心 EP); U_BATPROT -> WSON-6 1.5x1.5 (DSE); U_LDO_S28 -> X2SON/DQN 1.0x1.0; U_SUPV -> SOT-23-6 (DBV) | 同族 6 只 TPS7A20 LDO 的封装几何一并改正 | Q1/Q2 板面 pad->net 按真实脚号重排 (pad2=G/pad3=S/pad4=G/pad5-8=D) + 拆 BAT_GATE 共网 + 符号补 8 脚 |
| ★`current_state` ★ | ★**[实测]**★ J_SOM_P1..P4 四个座 F.SilkS 上零极性丝印/缺口标注 ⇒ pin-1 方向靠人工目检 | ★**[实测]**★ U_PWR_SW / U_EN_SW 现为通用库 land, 非 TPS22991RAA land (UQFN-4 · 4 脚单排 @0.4 mm pitch · 0.85x0.75 mm) | ★**[实测]**★ Q1/Q2 现为 CSD16406Q3 通用库封装; U_BATPROT 现为 BQ2970 通用库封装; U_LDO_S28 现为 TPS3808G01DBVR 通用库封装; U_SUPV 现为 TPS7A2028DQNR 通用库封装 | ★**[实测]**★ U_LDO_IO18 / U_LDO_L18 / U_LDO_S12 / U_LDO_IO33 / U_LDO_S18B / U_LDO_L33 六只 TPS7A20 的封装几何与 TPS7A20 官方几何不一致 | ★**[实测]**★ Q1/Q2 的 pad->net 与真实脚号不符 (pad2=G/pad3=S/pad4=G/pad5-8=D), 且 BAT_GATE 共网未拆; 符号只 6 脚 |
| ★`action` ★ | 在 4 个 SoM 座 (J_SOM_P1..P4) 的 F.SilkS 层加 pin-1 极性丝印/缺口标注 | 把 U_EN_SW / U_PWR_SW 的 land 换成 UQFN-4 (RAA) 真 land (4 脚单排 @0.4 mm pitch, 0.85x0.75 mm); 两只都是必装 | Q1/Q2 -> VSON-8 3.3x3.3 (8 脚 + 中心 EP); U_BATPROT -> WSON-6 1.5x1.5 (DSE); U_LDO_S28 -> X2SON/DQN 1.0x1.0; U_SUPV -> SOT-23-6 (DBV) | 同族 6 只 TPS7A20 LDO (U_LDO_IO18/U_LDO_L18/U_LDO_S12/U_LDO_IO33/U_LDO_S18B/U_LDO_L33) 的封装几何一并改正 (TPS7A20 封装几何) | Q1/Q2 板面 pad->net 按真实脚号重排 (pad2=G/pad3=S/pad4=G/pad5-8=D) + 拆 BAT_GATE 共网 + 符号补 8 脚 (CSD16406Q3) |
| ★`criterion` ★ | `bash state/pcbnew_py.sh -c "import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), len([g for g in f.GraphicalItems() if g.GetLayer()==pcbnew.F_SilkS])) for f in b.GetFootprints() if f.GetReference().startswith('J_SOM_')])" ⇒ rc=0` | `bash state/pcbnew_py.sh -c "import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), len(list(f.Pads()))) for f in b.GetFootprints() if f.GetReference() in ('U_EN_SW','U_PWR_SW')])" ⇒ rc=0` | `python3 HW/check_iss354_mfg_closure.py ⇒ rc=0` | `python3 HW/check_iss354_mfg_closure.py ⇒ rc=0` | `bash state/pcbnew_py.sh -c "import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), [(p.GetNumber(), p.GetNetname()) for p in f.Pads()]) for f in b.GetFootprints() if f.GetReference() in ('Q1','Q2')])" ⇒ rc=0` |
| ★`step` ★ | ★`S7`★ | ★`S6`★ | ★`S6`★ | ★`S6`★ | ★`S6`★ |
| ★`blocked_by` ★ | ★`-`★ | ★`-`★ | ★`-`★ | ★`-`★ | ★`-`★ |
| ★`evidence` ★ | ★`[实测]`★ | ★`[实测]`★ | ★`[实测]`★ | ★`[实测]`★ | ★`[实测]`★ |

★**⚠ 三处硬约束 (★本机实测过★)★** ★
★① **`criterion` 里引用的脚本必须在盘上真实存在** (★覆盖度闸 P3 判据: `re.findall(r"[\w./\-]+\.(?:py|sh)", crit)` 逐个 os.path.exists★) ⇒ ★**`state/pcbnew_py.sh` / `HW/check_iss354_mfg_closure.py` 两个都在盘上 (实测 ✔)★** ★
★② **§2 逐条表 与 §7 JSON 块 两处必须同步** (★§7.1 原话★) ★
★③ **`source_iss` 必须是 `ISS-354`** (★否则覆盖度闸判「来源不明」★) ★

★**⚠ 4 · ISS-412 闸的「登记 token」必须落在新条目的【某一条】里 (★表 2.3 实测★)** ★
★**ISS-412 闸 T2 的登记是【逐条】判的 (★一组 probe token 要么全在某一条 item 的文本里, 要么全在作业包 §0.2③ 那一行里★)** ★
★**所以上面 5 条的 `title`/`action`/`current_state` 里必须【逐字】含下面这 5 组 token (★不多不少, 少一个就红★)★** ★

| 差集 | 必含 token (★全部要出现在【同一条】item 的 JSON 文本里★) | 本单拟稿落在哪条 |
|---|---|---|
| GAP-1 (V-1) | `F.SilkS` · `极性` · `pin-1 丝印` · `J_SOM_P1` | B34 |
| GAP-2 (V-3c) | `U_PWR_SW` · `UQFN-4` · `TPS22991RAA land` | B35 |
| GAP-3 (V-3) | `CSD16406Q3` · `BQ2970` · `TPS3808G01DBVR` · `TPS7A2028DQNR` | B36 |
| GAP-4 (V-3) | `TPS7A20 封装几何` · `U_LDO_IO18` · `U_LDO_S18B` | B37 |
| GAP-5 (V-3b) | `BAT_GATE 共网` · `CSD16406Q3` · `pad->net 重排` | B38 |

★**⚠ 注意 `pin-1 丝印` 和 `pin-1 极性丝印` 不是同一个串** ⇒ ★**B34 的文本里必须同时出现「极性」和「pin-1 丝印」两个串** (★拟稿写的是「pin-1 极性丝印」⇒ **不含** `pin-1 丝印` ⇒ ★**这条要 main 落的时候改成「pin-1 丝印 (极性标注)」之类★** ⇒ 见 §4.3) ★

### §3.3 · P5 的 §0.2 ③ 那一行 (★`HW/PCB/BOARD_ONEPASS_WORKPACKET.md` L47 · ★7 项 -> 12 项★)

★**现状 (L47 逐字摘录, 只留 ③ 那一格)** ★

```
★**① `Q_PG` 三根线重画 (★pad1↔pad3 互换: pad1=PWR_GOOD / pad2=BAT_SW / pad3=PWR_ON★) ★**② `D_ESD_USB_D` 2→3 脚 + 并到 `J_USB_C` ≤3.0mm (★现状 47.99mm★) ★**③ `J_DEBUG`/`J_UART` 排针 land 0.50→1.27mm + 钻孔 0.65→0.71mm (…) ★**④ 位号 `_1` 后缀 (156→157) ★**⑤ `C_VBUS_GND` 下板 (186→185) ★**⑥ R4/R9 落表 ★**⑦ `corner_radius` 死参数清掉 (★E-2·零板改★)**
```

★**建议改成 (★新增 ⑧⑨⑩⑪⑫ · ★原文一字不动, 只在 ⑦ 后面接 5 个子项★)** ★

```
…★**⑦ `corner_radius` 死参数清掉 (★E-2·零板改★)****
**⑧ 4 座 `J_SOM_P1` 加 pin-1 丝印 (F.SilkS, 极性标注) (★ISS-354·V-1★)****
**⑨ `U_PWR_SW`/`U_EN_SW` land 换 `TPS22991RAA land` (UQFN-4) (★ISS-354·V-3c★)****
**⑩ `Q1`/`Q2`/`U_BATPROT`/`U_LDO_S28`/`U_SUPV` 5-ref 换封装 (`CSD16406Q3`/`BQ2970`/`TPS3808G01DBVR`/`TPS7A2028DQNR`) (★ISS-354·V-3★)****
**⑪ 6 同族 `U_LDO_IO18`/`U_LDO_S18B` 的 `TPS7A20 封装几何` 一并改正 (★ISS-354·V-3★)****
**⑫ `Q1`/`Q2` pad->net 重排 (pad2=G/pad3=S/pad4=G/pad5-8=D) + 拆 `BAT_GATE 共网` + 符号补 8 脚 (★ISS-354·V-3b★)****
```

★**⚠ 拟稿里 ⑪⑫ 的 token 必须【逐字】是 `TPS7A20 封装几何` (★中间有一个空格★) 和 `BAT_GATE 共网` / `pad->net 重排` (★大小写和符号一字不改★)** ★
★**⚠ `WP02_ORDINALS` 不扩到 ⑫ ⇒ ⑪⑫ 会被吞进 ⑩ (★表 2.5 实测★)⇒ §3.1 的两处必须一起落** ★

---

## §4 · 「补丁顺序能不能调」的结论 (★全部用 §2 的读数回答, 不许猜★)

### §4.1 · 能调 / 不能调 (★一句话一张表★)

| 问题 | 结论 | ★读数依据 (★全在 §2★)★ |
|---|---|---|
| ★**P1 能单独落吗?** ★ | ★**能, 且零影响**★ | 表 2.1 步 1: 覆盖度闸 0/0 · ISS-412 闸 1/0, ★**与基线逐行相同**★ |
| ★**P1 能不能先于 P4?** ★ | ★**必须先于, 且是【硬依赖】★** | 表 2.3: 现状常量 + 33+5 条 ⇒ `P4 ❌ (5 条 source_iss=ISS-354 来源不明)`; ★**P1 落 + 33+5 条 ⇒ 全绿**★ |
| ★**P2 能单独落吗?** ★ | ★**不能 ⇒ 单独落 = 覆盖度闸假红**★ | 表 2.1 步 2: 覆盖度闸 `1`/`1`, 红项 `❌ ★板侧标记 U_PWR_SW 在清单里找不到 ⇒ 漏项` |
| ★**P2 能不能先于 P1?** ★ | ★**能, 但【毫无用处】★ —— P1/P2 是【互不相干】的两条判据, 谁也救不了谁**★ | 表 2.2: `p1p2` 与 `p2` 的 rc 完全一样 (都是 1/1) ★ |
| ★**P2 必须跟谁一起落?** ★ | ★**必须跟 P4 一起落** ★ | 表 2.3: P1+P2 + 33 条 ⇒ 覆盖度闸 P4 ❌; ★**P1+P2 + 33+5 条 ⇒ 全绿**★ |
| ★**P2 单独落还会踩第二颗雷吗?** ★ | ★**会 ⇒ ISS-412 闸的 T4 多一条【新红项】**★ | 表 2.1 步 2: `❌ 盲区 [GAP-2] 的注册表声明 blind_class=['new_refdes_not_in_MARKERS', 'same_marker_different_action'] 与本闸实算 ['same_marker_different_action'] 不一致 ⇒ 判红` (★P2 让 U_PWR_SW 进标记集 ⇒ GAP-2 的盲区类别从 2 类变 1 类 ⇒ 真相页 §5 的声明与实算对不上★) ★ |
| ★**P3 能单独落吗?** ★ | ★**不能 ⇒ 单独落 = 覆盖度闸假红 (fail-closed)**★ | 表 2.1 步 3: 覆盖度闸 `1`/`1`, 红项 `❌ 作业包 §0.2 ③ 解析出的子项集合 = ['①'..'⑦'], 而判据绑定表认识的是 ['①'..'⑧'] ⇒ ★作业包改了 / 绑定表过期 (fail-closed)★` |
| ★**P3 必须跟谁一起落?** ★ | ★**必须跟 P5 (作业包) 一起落, 且 P5 里要真写出 ⑧⑨⑩⑪⑫** ★ | 表 2.4: `未落 × 落 × *` 与 `P3full 落 × 未落 × *` 全红; ★**只有 `P3full × 落 × 落` 才绿**★ |
| ★**§7.1 的顺序 (P1→P4→P2→P3→P5) 能照抄吗?** ★ | ★**不能照抄** ★ | 表 2.2 `p1p2p3` = `1`/`1` (覆盖度闸红) ⇒ ★**这个顺序在 P3 与 P5 之间必然留一段【红的中间态】★** · ★**而且 §7.1 的 P3 只写「加 ⑧ 键」, 实测需要「加 5 键 + 扩 `WP02_ORDINALS`」(表 2.5)★** ★ |
| ★**顺序能调成什么样?** ★ | ★**能调 · 但必须【成组】落, 不许单点落**★ (★推荐分组见 §4.4★) | ★**P1 单点安全; P2 / P3 单点必假红; P4 / P5 单独落也必假红 (表 2.3 + 表 2.4)★** ★ |

### §4.2 · ★★【本单最硬的一条】★★ P1~P5 全落 ⇒ ★**ISS-412 闸也不会转绿**★

★**读数 (★表 2.3 实测★)** ★

| 组合 | ISS-412 闸 T2 | ISS-412 闸 T4 |
|---|---|---|
| 现状 33 条 + MARKERS 27 | ❌ 红 5 条 | ❌ 红 (含 `blind_class 不一致`) |
| ★**33+5 条 + MARKERS 27 (★= P1+P2+P4 全落★)**★ | ★**❌ 仍红 5 条**★ | ★**❌ 仍红**★ |

★**根因 (★本机定位到源码行★)**: ★**`HW/check_onepass_veto_to_boardside_gap.py` 的 `_action_covered()` 里, 「§2 逐条表」这一条通道写成了 `if all(t in it for t in toks)` —— 而 `it` 是【dict】(`{"id":…, "text":…}`) ⇒ `t in it` 判的是【键名】不是【文本】⇒ 这一条通道在现码下【永远打不中】★** ★
★**实测反证**: `传入 item_blob[0] 的类型 = dict ; keys = ['id', 'text']` → `all(t in it for t in toks)` 的实算 = **`False`** (★哪怕 item 的文本里 4 个 token 一个不缺★) ★

★**⇒ T2 现在只剩两条真通道 (★表 2.3 实测两条都绿★)★** ★

| 通道 | 要改哪 | 怎么改 | 代价 |
|---|---|---|---|
| ★**通道①** ★ | ★真相页 `HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md` §5 机器块 ★ | ★5 条 action 的 `covered_by_item` 从 `null` 改成对应新 item id (★`A-SILK-SOM-PIN1`→`B34_SOM_PIN1_SILK` · `A-LAND-LOADSW`→`B35_LOADSW_UQFN4_LAND` · `A-FP-5REF-SWAP`→`B36_FP_5REF_SWAP` · `A-FP-6LDO-TPS7A20`→`B37_FP_TPS7A20_FAMILY` · `A-PADNET-Q1Q2`→`B38_Q1Q2_PADNET`★) ★ | ★**改的是 ISS-412 已签收的真相页机器块 ⇒ 要 main 拍★** · ★**但它是【最省事】的: 不必往作业包里塞 16 个 token 串★** ★ |
| ★**通道②** ★ | ★作业包 `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` §0.2 ③ 那一行 ★ | ★那一行必须含全部 16 个 token 串: `BAT_GATE 共网` · `BQ2970` · `CSD16406Q3` · `F.SilkS` · `J_SOM_P1` · `TPS22991RAA land` · `TPS3808G01DBVR` · `TPS7A20 封装几何` · `TPS7A2028DQNR` · `UQFN-4` · `U_LDO_IO18` · `U_LDO_S18B` · `U_PWR_SW` · `pad->net 重排` · `pin-1 丝印` · `极性` ★ | ★**不用改真相页** · ★**但 §0.2③ 那一行会变成一串 token 清单, 人读起来会很别扭 (★且它同时还要喂覆盖度闸的加严块, 加严块要求【每个子项】的 token 落在【它自己那条】item 里★)★** ★ |

★**⇒ §7.1 的「修完 P1~P5 后复跑本闸 ⇒ 应从 rc=1 转 rc=0」这句, 按现码【不成立】★** ★
★**⇒ 落补丁时必须【同时】决定走通道①还是通道②, 否则 §7.1 落完了 ISS-412 闸还是红的, main 会以为补丁没落全而反复折腾** ★

### §4.3 · B34 的 token 缺口 (★表 2.3 那条 `pin-1 丝印` ★)

★**ISS-412 闸 GAP-1 的 probe token 是 `["F.SilkS", "极性", "pin-1 丝印", "J_SOM_P1"]`** ★
★**§3.2 的 B34 拟稿里写的是「pin-1 极性丝印」⇒ 它【包含】`极性` 和 `F.SilkS` 和 `J_SOM_P1`, 但【不包含】`pin-1 丝印` 这 4 个字符的连续串** ★
★**⇒ 落的时候 B34 的文本里必须【同时】出现「极性」和「pin-1 丝印」两个串** (★例如写成「pin-1 丝印 (极性标注)」★) ★
★**⇒ 同样地, 通道② 那 16 个串里也必须含 `pin-1 丝印` (★不是 `pin-1 极性丝印`★)** ★

### §4.4 · ★【按读数排出来的落法分组】—— ★不是代拍, 是【哪些能一起落】的机器读数★

| 组 | 内容 | 覆盖度闸 | ISS-412 闸 | ★本单的读数依据★ |
|---|---|---|---|---|
| ★**组 A (可单点)** ★ | ★P1 (SOURCES + ISS-354)★ | ★**绿 (0/0)**★ | 红 (1/0) | 表 2.1 步 1 · 表 2.2 `p1` |
| ★**组 B (★必须成组★)** ★ | ★P2 + P4 (★MARKERS + §2 五条★)★ | ★**绿 (0/0)**★ | ★**红 (差集 0 ⇒ 但要配通道①/② 才真绿)★** | 表 2.3 末两行 · 表 2.3 通道①/② |
| ★**组 C (★必须成组, 且三件齐★)** ★ | ★P3 (五键 + `WP02_ORDINALS` 扩 ⑫) + P5 (作业包 ⑦ 后接 5 子项) + P4 (组 B 里的那 5 条)★ | ★**绿 (0/0)**★ | 同上 | 表 2.4 最后一格 `P3full 落 × 落 × 落 ⇒ ✔ 绿` |
| ★**组 D (另加一处, §7.1 没列)** ★ | ★通道① 或 通道②★ | 不受影响 | ★**绿 (0/0)**★ | 表 2.3 通道①/② 两行 |
| ★**组 E (main 拍)** ★ | ★P6 挂链 (ISS-412 闸 / 本单落地闸 挂不挂进 `state/gate_check.py`)★ | 不受影响 | 不受影响 | ★**本单零挂链 ⇒ 不代拍**★ |

★**⇒ 落到「两道闸都绿」的最小闭包 = 组 A + 组 B + 组 C + 组 D** ★
★**⇒ 但「分几步落、每步之间要不要保持闸绿」是 main 的地界 ⇒ §7 问句③ 一条都不代拍** ★

---

## §5 · 落地闸的判据表 (★`HW/check_onepass_patch_landing_gate.py` · T1~T5★)

| 判据 | 判什么 | ★现状读数 (★裸跑 rc=1·红的是现状★)★ | ★它能抓住什么★ |
|---|---|---|---|
| ★**T1** ★ | 覆盖度闸 `SOURCES` 含 `"ISS-354"` 且成员数 = 12 | ❌ `SOURCES` 里没有 'ISS-354' · 成员数 = 11, 目标 = 12 | ★**P1 没落 / 落歪了 (来源加错单号)**★ |
| ★**T2** ★ | 覆盖度闸 `MARKERS` 含 `"U_PWR_SW"` 且成员数 = 27 | ❌ `MARKERS` 里没有 'U_PWR_SW' · 成员数 = 26, 目标 = 27 | ★**P2 没落 / 落歪了**★ |
| ★**T3** ★ | 清单页 §2 逐条表里 5 条新条目在册 (id 前缀 `B34_`/`B35_`/`B36_`/`B37_`/`B38_`, ★**各恰好 1 条**★) + `source_iss = ISS-354` + §2 总数 = 38 | ❌ 5 条全缺 · 总数 = 33, 目标 = 38 | ★**P4 没落 / 少落一条 / id 前缀写歪 / source_iss 写错 / 落重了**★ |
| ★**T4** ★ | 作业包 §0.2③ 解析出 12 个子项且含 ⑧⑨⑩⑪⑫ + 覆盖度闸 `WP02_BINDING` 认识这 5 个 ordinal + 覆盖度闸 `WP02_ORDINALS` 已扩到 ⑫ | ❌ 子项数 = 7 · 缺 ⑧⑨⑩⑪⑫ · `WP02_BINDING` 不认这 5 个 · `WP02_ORDINALS` 只到 ⑩ | ★**P3 / P5 任一没落 / 落歪了 (★P3 只加 ⑧ 键 → 抓得到★)★** |
| ★**T5** ★ | 零挂链 (本闸名在 `state/gate_check.py` 出现 0 次) + 板三证 (md5/size/mtime) + `state/outbox/` digest 与文件数 | ✔ 全过 (`板 md5 611b869e1351…` / `size 4940213` / `mtime 2026-11-06 07:07:17.362193413` / `outbox digest 098539a001f6…` · 22 件) | ★**本闸自己不许挂链 / 板不许动 / outbox 不许动**★ |

★**T5 的基线来源**: ★**照抄 ISS-412 新闸的做法** —— 板三证 + outbox 基线从 ★真相页 `..._VETO_TO_BOARDSIDE_GAP_AUDIT.md` §5 机器块的 `baselines` 读★ (★读不到 ⇒ fail-closed 判红★) ★
★**T1~T4 的目标值 (12 / 27 / 38 / 12 项) 是本闸自己的常量** (★写在文件头, 改常量 = 改本文件, 由 main 拍★) ★

★**★落地闸【不判】什么 (★照 brief: 只判 P1~P5, 不判别的事★)★** ★
★**① 不判 ISS-412 闸会不会转绿** (★那是通道①/通道② 的事, 见 §4.2★) ⇒ ★**本闸裸跑输出末尾有一条【提示·不参与 rc】把这事说清楚** ★
★**② 不判板内容对不对** (★板归「板那一趟」★) ★
★**③ 不判别的闸挂不挂链** (★P6 是 main 的地界★) ★

---

## §6 · 边界自证 (★全部本机实跑★)

| 项 | 自证口径 | ★读数★ |
|---|---|---|
| ★**零写板** ★ | `md5sum` + `stat` 三项与开工前逐字相同 | ★`611b869e13518c3c023fb178f91a0075` · size `4940213` · mtime `2026-11-06 07:07:17.362193413`★ |
| ★**零落表** ★ | 网表 / 脚表 / BOM 三件 md5 与开工前逐字相同 | ★`6aee500e60ba0732f83a9cf557ba90ab` · `9174309df1ec9411ac8e8d9e80ee386a` · `5b9993992405904a60ac96a020b375d8`★ |
| ★**零改既有闸判据** ★ | ★**点名 4 个既有文件的 md5 与开工前逐字相同** ★ | ★覆盖度闸 `fc37ea0eee9cea6a1f2b91e3d2f581dc` · ISS-412 闸 `2880034ec7d14dab2085509befaa9bca` · `state/gate_check.py` `5f370bb8cf828473e70ccc5d6412da98` · `state/merge.py` `c9191025020fefd9b475e2573a335815`★ |
| ★**零改既有页正文** ★ | ★**点名 3 个既有页的 md5 与开工前逐字相同** ★ | ★清单页 `192873f6c977b376c28785824a82f9f1` · 作业包 `00b0ea5bae70b7f663b55b9b80014d03` · ISS-412 真相页 `f34d8f26415a10253e9f1a27ea2f5579`★ |
| ★**零挂链** ★ | `grep -c check_onepass_patch_landing_gate state/gate_check.py` | ★**0**★ |
| ★**零外发** ★ | `state/outbox/` 全树 digest 与文件数 | ★digest `098539a001f662415997f869d6725655` · 22 件 (★与 ISS-412 登记基线逐字相同★)★ |
| ★**不代拍** ★ | 机器块 `decision_taken_here` | ★`"not_decided_here"`★ |
| ★**不自签** ★ | ★**没写 `state/issue_log.yaml`** ★ | ✔ |
| ★**只写本单允许的文件** ★ | ★**新建 3 个** (本页 / 新闸 / 交卷页) · ★**改 1 个** (`state/fragments/hw.yaml`·走 `state/frag_write.py`) · ★**留证** (`logs/iss414/` + `tmp/iss414/`) ★ | ✔ |
| ★**沙盒纪律** ★ | ★**沙盒全在 `tmp/iss414/` (项目内) · 不写系统 /tmp** ★ | ★`tmp/iss414/` 下 9 份覆盖度闸副本 + 3 个求值脚本 + 39 份原始输出★ |

★**★本单【没有】做的事 (★留痕·防误会★)★★** ★
★**① 没改 `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` / `BOARD_ONEPASS_WORKPACKET.md` / `HW/check_onepass_preflight_coverage.py` 一个字节 (★那三份是 main 的地界★) ⇒ §3 只出 diff 建议** ★
★**② 没在沙盒里改任何 markdown** (★P4/P5 的影响面用【内存态求值】量, 一个 markdown 字节都没写★) —— ★**唯一的例外**: 新闸 `--selftest` 要有夹具, 它的夹具副本写在 `tmp/iss414/_selftest/` 下 (★自测完即删★), 真件零动 ★
★**③ 没重跑 4.9 MB 板文件扫描** (★板三证走 md5/size/mtime★) ★
★**④ 没外发任何邮件 / 询价 / 问询 / 采购** ⇒ ★**本单不需要任何外部信息** (★全部读数都在仓内★) ⇒ **零外发** ★
★**⑤ 没跑 `state/issue_log.yaml` 自签** ★

---

## §7 · 留给 main 的问句 (★一条都不代拍★)

| # | 问句 | 本单的倾向 (★只登记倾向, 不代拍★) | 影响 |
|---|---|---|---|
| ① | ★**§7.1 P1 (给 `SOURCES` 加 ISS-354) 你批不批?** ★ | ★**批** (★实测: P1 单独落零影响, 覆盖度闸 rc=0/0★) ★ | ★**它是 P4 的硬前置** ★ |
| ② | ★**§7.1 P2 (给 `MARKERS` 加 `U_PWR_SW`, 26 -> 27) 你批不批?** ★ | ★**批, 但必须跟 P4 一起落** (★实测: P2 单独落 ⇒ 覆盖度闸 rc=1/1 假红★) ★ | GAP-2 的标记保护 |
| ③ | ★**§7.1 P3 (给 `WP02_BINDING` 加键) 你批不批?** ★ | ★**批, 但 §7.1 的写法要改成「加 ⑧⑨⑩⑪⑫ 五键 + `WP02_ORDINALS` 扩到 ⑫」** (★实测: 只加 ⑧ 键 ⇒ 覆盖度闸 rc=1/1; 不扩序数 ⇒ ⑪⑫ 被吞进 ⑩★) ★ | 5 条差集进了 §2 之后有没有绑定约束 |
| ④ | ★**§7.1 P4/P5 (§2 加 5 条 + §0.2③ 7 -> 12 项) 你批不批?** ★ | ★**批** (★这是「板只改一次」纪律的核心: 全集必须真全★) ★ | ★**★不批 = 板 md5 变第二次★** ★ |
| ⑤ | ★**★★ 顺序怎么定? ★★★** ★ | ★**★本单【只给读数, 不给顺序】**: P1 可单点; P2/P3/P4/P5 都必须成组落 (★表 2.1~2.4 的 rc 就是依据★); ★**落成【组 A → 组 B → 组 C】还是【一次全落】, 中间态要不要保持闸绿 = 你的地界** ★ ★ | ★**★照 §7.1 原顺序 (P1→P4→P2→P3→P5) 落, 中间态覆盖度闸是红的 (实测 `p1p2p3` = 1/1)★** ★ |
| ⑥ | ★**★ ISS-412 闸的登记走【通道①】还是【通道②】? ★★** ★ | ★**★本单【只给两条通道的实测代价, 不代拍】**: 通道① = 改真相页 §5 的 `covered_by_item` (5 处) ; 通道② = 作业包 §0.2③ 那一行塞 16 个 token 串 (★不改真相页★) ★ ★ | ★**★★ 不选一条 ⇒ §7.1 全落完了 ISS-412 闸还是 rc=1 (★实测★)⇒ main 会误判「补丁没落全」★** ★ |
| ⑦ | ★**ISS-412 闸 / 本单落地闸 要不要挂进 `state/gate_check.py` (§7.1 P6)?** ★ | ★**本单零挂链 ⇒ 由你拍** ★ | 差集以后有没有人盯 |

---

## §8 · 机器块 (★JSON · 本单的自述, 供后续闸/agent 实读★)

```json
{
  "schema": "board-onepass-patch-sandbox-preflight/v1",
  "issue": "ISS-414",
  "generated_by": "hw-lead",
  "generated_at": "2026-11-25",
  "question": "如果 main 照 ISS-412 §7.1 把 P1~P5 落了, 到底会发生什么? 会不会踩到既有闸的假红? 补丁顺序能不能调?",
  "answer_summary": {
    "p1_alone": "safe (coverage gate rc=0/0, veto gate rc=1/0, 与基线逐行相同)",
    "p2_alone": "NOT safe (coverage gate rc=1/1, 假红: 板侧标记 U_PWR_SW 在清单里找不到)",
    "p3_alone": "NOT safe (coverage gate rc=1/1, 假红: 作业包子项集合 7 vs 绑定表 8, fail-closed)",
    "p4_alone": "NOT safe (coverage gate P4 红: 5 条 source_iss=ISS-354 来源不明)",
    "p5_alone": "NOT safe (coverage gate P4 加严块 红: 作业包改了 / 绑定表过期)",
    "order_adjustable": "yes, but only as groups; P1 may land alone, P2/P3/P4/P5 must land in groups",
    "all_p1_p5_landed_is_enough": false,
    "why_not_enough": "ISS-412 闸 T2 的「§2 逐条表」登记通道在现码下打不中 (`t in it` 里 it 是 dict ⇒ 判的是键名) ⇒ 必须另选通道① 或 通道②"
  },
  "measured_matrix": [
    {"step": "base", "coverage_rc": 0, "coverage_selftest_rc": 0, "veto_rc": 1, "veto_selftest_rc": 0},
    {"step": "p1", "coverage_rc": 0, "coverage_selftest_rc": 0, "veto_rc": 1, "veto_selftest_rc": 0},
    {"step": "p2", "coverage_rc": 1, "coverage_selftest_rc": 1, "veto_rc": 1, "veto_selftest_rc": 0},
    {"step": "p3", "coverage_rc": 1, "coverage_selftest_rc": 1, "veto_rc": 1, "veto_selftest_rc": 0},
    {"step": "p1p2", "coverage_rc": 1, "coverage_selftest_rc": 1, "veto_rc": 1, "veto_selftest_rc": 0},
    {"step": "p1p3", "coverage_rc": 1, "coverage_selftest_rc": 1, "veto_rc": 1, "veto_selftest_rc": 0},
    {"step": "p2p3", "coverage_rc": 1, "coverage_selftest_rc": 1, "veto_rc": 1, "veto_selftest_rc": 0},
    {"step": "p1p2p3", "coverage_rc": 1, "coverage_selftest_rc": 1, "veto_rc": 1, "veto_selftest_rc": 0},
    {"step": "p3full", "coverage_rc": 1, "coverage_selftest_rc": 1, "veto_rc": 1, "veto_selftest_rc": 0}
  ],
  "landing_groups": [
    {"group": "A", "items": ["P1"], "safe_alone": true, "coverage": "green", "veto": "red (as baseline)"},
    {"group": "B", "items": ["P2", "P4"], "safe_alone": false, "coverage": "green", "veto": "red until 通道①/②"},
    {"group": "C", "items": ["P3", "P5", "P4"], "safe_alone": false, "coverage": "green", "veto": "red until 通道①/②"},
    {"group": "D", "items": ["通道① 或 通道②"], "safe_alone": false, "coverage": "unaffected", "veto": "green"}
  ],
  "veto_green_channels": {
    "channel_1": {"target": "HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md §5 机器块", "change": "5 条 action 的 covered_by_item 从 null 改成对应新 item id", "measured": "T2 绿 (差集 0) + T4 绿"},
    "channel_2": {"target": "HW/PCB/BOARD_ONEPASS_WORKPACKET.md §0.2③ 那一行", "change": "那一行含 16 个 probe token 串", "tokens": ["BAT_GATE 共网", "BQ2970", "CSD16406Q3", "F.SilkS", "J_SOM_P1", "TPS22991RAA land", "TPS3808G01DBVR", "TPS7A20 封装几何", "TPS7A2028DQNR", "UQFN-4", "U_LDO_IO18", "U_LDO_S18B", "U_PWR_SW", "pad->net 重排", "pin-1 丝印", "极性"], "measured": "T2 绿 (差集 0) + T4 绿"}
  },
  "new_gate": {
    "path": "HW/check_onepass_patch_landing_gate.py",
    "bare_rc_now": 1,
    "selftest_rc": 0,
    "selftest_cases": {"positive": 1, "negative": 12, "total": 13},
    "criteria": ["T1 SOURCES+ISS-354 11->12", "T2 MARKERS+U_PWR_SW 26->27", "T3 §2 5 条新条目 + 总数 38", "T4 §0.2③ 12 项 + WP02_BINDING + WP02_ORDINALS", "T5 零挂链 + 板三证 + outbox"],
    "hooked_into_gate_check": false
  },
  "baselines": {
    "board_md5": "611b869e13518c3c023fb178f91a0075",
    "board_size": 4940213,
    "board_mtime": "2026-11-06 07:07:17.362193413",
    "coverage_gate_md5": "fc37ea0eee9cea6a1f2b91e3d2f581dc",
    "veto_gate_md5": "2880034ec7d14dab2085509befaa9bca",
    "preflight_md5": "192873f6c977b376c28785824a82f9f1",
    "workpacket_md5": "00b0ea5bae70b7f663b55b9b80014d03",
    "outbox_digest": "098539a001f662415997f869d6725655",
    "outbox_file_count": 22
  },
  "decision_taken_here": "not_decided_here",
  "external_contact_made": false,
  "board_written": false,
  "tables_written": false,
  "existing_gates_modified": false,
  "existing_pages_modified": false,
  "hooked_into_gate_check": false,
  "files_created": [
    "HW/PCB/BOARD_ONEPASS_PATCH_SANDBOX_PREFLIGHT.md",
    "HW/check_onepass_patch_landing_gate.py",
    "HANDOFF/2026-11-25_hw-lead_ISS414_补丁沙盒预演与落地闸.md"
  ],
  "files_modified": ["state/fragments/hw.yaml"]
}
```

---

★**★本页的诚实边界 (★最后再说一遍★)★**
★**① 本页所有 rc 都是本机实跑出来的 (沙盒 `tmp/iss414/`) · ② P4/P5 的影响面是【内存态求值】(★一个 markdown 字节都没写★) · ③ 本单零写板 · 零落表 · 零改既有闸判据 · 零改既有页正文 · 零挂链 · 零外发 · 不代拍 · 不自签 issue_log · ④ §3 的 diff 一行都没落进既有文件 · ⑤ 补丁落不落 / 挂不挂链 / 顺序怎么定 / 走通道①还是通道② = main 的地界 (★§7 七条问句一条都不代拍★)** ★
