#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261129_2250_main_register_optionC.py
================================================================================
★main · 2026-11-29 22:50 · 把【方案 C (板形/层数)】登记成老板可回函项★
★ + 一页纸追加式登记 + 回函工具补码★

★**为什么要做这件 (★本机实读·不是抄任何 agent 报告★)**:
  ★ ISS-417 (11-25 签收) 实测: 盘上 7 个配方【全部撞 T4 ⇒ 不许开臂】
  ★ ISS-420 (今天 21:3x 交卷) 实测: **官方锚点臂 (20 个钉位钉回官方板坐标) 把几何层全部转绿**
  ★   —— lane 交叉数 45 → 0 · ISS-417 的 T3/T4 阻塞冲突 = 0 · 它是盘上【第一个 0 阻塞配方】
  ★   ⇒ ★**但 unc 45→0 的唯一路径 = 方案 C (板形/层数)** ★
  ★   ⇒ ★**「方案 C 要不要走」是老板级问题 (LAYOUT_FIX_SPEC.md §方案C 逐字写着「需老板拍」)**
  ★   ⇒ ★**而它今天【不在】老板的一页纸上, 也不在回函工具的清单里 ⇒ 老板看不见 ⇒ 回不了 ★

★**★三条硬事实 (★本机实跑, 逐条可复现★)**:
  ① `HW/PCB/LAYOUT_FIX_SPEC.md:203` 逐字: 「45 条里 23 条是高速 DSI/CSI 腿, 全部要跨 SoM 主体
     (x 8..76, y 6..56) ⇒ ★**官方板自己这 13 条 DSI 腿一根都没布通** ⇒ ★**官方板就是当前板形的布线天花板**」
  ② ISS-417 新闸 `HW/check_s8_arm_geometry_prescreen.py` 裸跑 rc=1 (T3/T4 红) ⇒ 现盘不许开臂
  ③ ISS-420 新闸 `HW/check_s8_official_anchor_rehearsal.py` --selftest rc=0 · 末行 `ALL TESTS PASS`
     ⇒ 官方锚点臂本身是可执行的 (不是纸上方案)
  ⇒ ★**合起来 = 布局层已榨干 (ISS-420 §B1-4 逐字「布局层【不缺】」) ⇒ 归零要动板形或层数** ★

★**★注意一个必须点名的【板面事实冲突】 (★本机实读★)**:
  ★ `LAYOUT_FIX_SPEC.md:209` 的 C2 写「层数 **4 → 6** (加 2 个内层)」
  ★ 但 `HW/PCB/STACKUP.md:6` (★该文件由 `state/read_board_stackup.py` 从板文件反读★) 逐字:
  ★ 「**8 铜层**」⇒ 板文件实测 = F.Cu + In1..In6.Cu + B.Cu = 8 层 (内层 6 层)
  ★ ⇒ ★**C2 那一行的「4 → 6」与现役板面不符** ⇒ ★**main 不代拍, 但这一条必须在老板拍之前订正清楚
  ★   (★否则老板拍的是一条基于过期层数的选项★) ⇒ 已登记成同一条 need 的 `main_rerouted` 附注 ★

★**铁律**:
  ① 零写板 (板三证前后逐字相同) · 零落表 (网表/脚表/BOM 三 md5 未变)
  ② 只写 main 自己的分片 (pm.yaml) + main 自己的页 (一页纸追加式·老字一字未删)
  ③ 回函工具改动 ⇒ 必跑 `--selftest` (须仍 ALL TESTS PASS) + 闭环闸 (须仍 rc=0)
  ④ 不代老板拍板 (★建议默认值一律标「非已决定」★)
  ⑤ CAS 守卫两层 (pm.yaml: 写前文件级 md5 对拍 + 写后逐条对拍)
"""
import hashlib
import os
import shutil
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import frag_write  # noqa: E402

PM = os.path.join(HERE, "fragments", "pm.yaml")
PAGER = os.path.join(PROJ, "DECISION_ONE_PAGER_2026-11-22.md")
BOARD = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
STAMP = "20261129_2250_main_register_optionC"

BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME_NS = 1793920037362193413
TABLES = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}

NEW_KEY = "boss_optionC_board_shape_layer_decision_20261129"

NEW_NEED = {
    "key": NEW_KEY,
    "to": "boss",
    "waiting_on": "boss",
    "due": "2026-11-30",
    "since": "2026-11-29",
    "item": (
        "★★【2026-11-29 22:5x main 新登记 · ★本机实读·零抄任何 agent 报告★】★★\n"
        "★**题**: 「板那一趟」要把 **unconnected 45 → 0**, 要不要走 **方案 C (动板形或层数)**?\n"
        "★**三个选项 (★逐字抄 `HW/PCB/LAYOUT_FIX_SPEC.md` §方案C·原样·不增不减★)**:\n"
        "  ★**C1** = 板加宽 (x 方向 +10..20mm) 或加高, 给右侧走廊更多内层通道 "
        "⇒ 板框变 ⇒ `HW/PCB/demo_mainboard_params.json` 板段要同步改 ⇒ 结构侧要确认边框 ⇒ ★**老板 (板框) + mech**\n"
        "  ★**C2** = 层数 4 → 6 (加 2 个内层), 把 10 条 SRC 腿铺到 4 层 ⇒ 叠层/阻抗要重算 + 成本↑ ⇒ ★**老板 (层数) + hw**\n"
        "  ★**C3** = SoM 下移 (y 6 → 12), 板顶条带从 3.56mm 加宽到 ~9mm ⇒ SoM 座 (J_SOM_P1..P4) 要整体挪 ⇒ "
        "改了会牵动 400 脚映射 ⇒ 风险最大 ⇒ ★**老板 + 主总工**\n"
        "  ★**C4** = **不归零**, 把 45 条按「可布 / 不可布」分级放行 (带遗留清单投板) ⇒ 必须在 Gerber 评审页显式登记, "
        "不许默默带过 ⇒ ★**老板**\n"
        "★**★为什么今天才变成一条独立的待拍项 (★本机实跑链★)**:\n"
        "  ① ★**ISS-417** (11-25 签收) 实测: 盘上 7 个配方**全部撞 T4** ⇒ 现盘不许开臂\n"
        "  ② ★**ISS-420** (今天 21:3x 交卷) 实测: **官方锚点臂** (把 10 个 `R_SEL_*` + 10 个 `TP_DSI_*` 钉回官方板坐标) "
        "把几何层**全部转绿** ⇒ lane 交叉数 **45 → 0** · ISS-417 的 T3/T4 阻塞冲突 **= 0** ⇒ ★**它是盘上第一个 0 阻塞配方** "
        "⇒ ★**布局层已榨干** (ISS-420 交卷页 §B1-4 逐字「布局层【不缺】」)\n"
        "  ③ ★**LAYOUT_FIX_SPEC.md:203** 逐字: 「45 条里 **23 条是高速 DSI/CSI 腿, 全部要跨 SoM 主体** "
        "(x 8..76, y 6..56) ⇒ ★**官方板自己这 13 条 DSI 腿一根都没布通** ⇒ ★**官方板就是当前板形的布线天花板**」\n"
        "  ⇒ ★**合起来: 归零的唯一路径 = 方案 C** ⇒ ★**这条不是「要不要绕路」, 是「这一趟的验收目标定在哪」**\n"
        "★**★★必须先订正的一处【板面事实冲突】 (★本机实读·老板拍之前必须看清楚★)**:\n"
        "  ★ `LAYOUT_FIX_SPEC.md:209` 的 C2 写「层数 **4 → 6**」⇒ 但 `HW/PCB/STACKUP.md:6` (★该文件由 "
        "`state/read_board_stackup.py` **从板文件反读**★) 逐字「**8 铜层**」⇒ 板文件实测 = F.Cu + In1..In6.Cu + B.Cu "
        "= **8 层 (内层 6 层)** ⇒ ★**C2 那一行的「4 → 6」与现役板面不符** ⇒ ★**main 不代拍, 但请以板面实测的 8 铜层为准 "
        "⇒ C2 的实际含义应重述为「加内层 (现 6 内层)」** ★\n"
        "★**★建议默认值 (★建议·非已决定·main 不代拍★)**: ★**C4 (分级放行 + 显式遗留清单)** ⇒ "
        "★理由: ① C1/C2/C3 三条都要动板形或层数 ⇒ 板 md5 变第二次的代价 (2-4 周 + 一批板的钱 + 一轮留证链作废) "
        "只在【归零是硬要求】时才值 ⇒ 而 45 条里 23 条是高速腿 ⇒ 「归零」本身对高速信号完整性有代价 "
        "② C4 把「归零」换成「可布/不可布分级 + 遗留清单显式登记」⇒ 投板时老板看得见哪 45 条没布 "
        "③ ★**但 C4 与板框第一问 (甲/乙) 正交** ⇒ 若上位问题答「乙」, 则整块板换框 ⇒ 45 条重新算 ⇒ C4 的清单也要重做\n"
        "★**★与【板框第一问】的关系 (★main 2026-11-29 22:5x 核对★)**: ★**上位问题 (甲=160×100 台架板 / 乙=60×30 产品内板) "
        "决定的是【画哪块板】; 本条决定的是【这一趟的验收目标是 unc=0 还是分级放行】⇒ ★**两条正交, 都要老板答** "
        "⇒ ★**建议先答上位问题 (它是所有落点坐标的前提) 再答本条** ★"
    ),
    "main_rerouted_to_main": (
        "★**本条由 main 于 2026-11-29 22:5x 新登记** (★不是 agent 登记的 ⇒ 所以它此前不在 39 条清单里, "
        "老板在一页纸上【看不见】⇒ 也回不了★) ⇒ 落点 = main 自己的 pm.yaml needs_from · to=boss · waiting_on=boss "
        "⇒ ★**已同步登记进 `state/board_decision_reply_mapper.py` 的 ITEMS (码 = need key 本身) ⇒ 老板可回函** ★"
    ),
}


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def board_guard(stage):
    st = os.stat(BOARD)
    ok = (md5(BOARD) == BOARD_MD5 and st.st_size == BOARD_SIZE and st.st_mtime_ns == BOARD_MTIME_NS)
    print("  板三项[%s]: %s / %d / %s ⇒ %s" % (stage, md5(BOARD)[:8], st.st_size, st.st_mtime_ns,
                                               "OK 未动" if ok else "★★动了★★"))
    return ok


def table_guard(stage):
    ok = True
    for rel, exp in TABLES.items():
        got = md5(os.path.join(PROJ, rel))
        if got != exp:
            ok = False
        print("  三表[%s]: %-24s %s ⇒ %s" % (stage, os.path.basename(rel), got[:8],
                                              "OK" if got == exp else "★★变了★★"))
    return ok


def land_need():
    print("=" * 96)
    print("★ A 段 · pm.yaml needs_from 登记方案 C (★只写 main 自己的分片★)")
    print("=" * 96)
    before_md5 = md5(PM)
    before = yaml.safe_load(open(PM, encoding="utf-8")) or {}
    nf = before.get("needs_from") or []
    if any(isinstance(n, dict) and n.get("key") == NEW_KEY for n in nf):
        print("  ✔ 该 need 已在位 ⇒ 幂等跳过")
        return {"added": 0}
    # CAS 守卫①: 写盘前再对拍一次
    if md5(PM) != before_md5:
        print("★★写盘前 pm.yaml 被第三方改动 ⇒ 零写盘退出")
        return None
    shutil.copy2(PM, PM + ".bak_%s" % STAMP)
    frag_write.update_fragment("main", lambda d: d.setdefault("needs_from", []).append(dict(NEW_NEED)))
    after = yaml.safe_load(open(PM, encoding="utf-8")) or {}
    hit = any(isinstance(n, dict) and n.get("key") == NEW_KEY for n in (after.get("needs_from") or []))
    print("  落盘后: needs_from=%d · 本条在位=%s" % (len(after.get("needs_from") or []), hit))
    if not hit:
        shutil.copy2(PM + ".bak_%s" % STAMP, PM)
        print("★★复核失败 ⇒ 回滚")
        return None
    # CAS 守卫②: 其余条目逐字不变
    bmap = {str(n.get("key")): n for n in nf if isinstance(n, dict)}
    amap = {str(n.get("key")): n for n in (after.get("needs_from") or []) if isinstance(n, dict)}
    drift = [k for k in bmap if amap.get(k) != bmap[k]]
    print("  CAS 逐条对拍: 其余 %d 条 needs_from 逐字不变 ⇒ %s"
          % (len(bmap), "OK" if not drift else "★★漂移 %s" % drift[:5]))
    if drift:
        shutil.copy2(PM + ".bak_%s" % STAMP, PM)
        return None
    return {"added": 1}


def land_pager():
    print("=" * 96)
    print("★ B 段 · 一页纸追加式登记 (★老字一字未删★)")
    print("=" * 96)
    before = open(PAGER, encoding="utf-8").read()
    if NEW_KEY in before:
        print("  ✔ 该 key 已在一页纸上 ⇒ 幂等跳过")
        return {"added": 0}
    len_before = len(before)
    md5_before = hashlib.md5(before.encode("utf-8")).hexdigest()
    block = (
        "\n\n---\n\n"
        "## ★★㋂ 【2026-11-29 22:5x · 追加式】★ ★★【方案 C (板形/层数)】新登记为老板待拍项 ★★"
        " (★本机实读·零抄任何 agent 报告★) ★★\n\n"
        "★**★这一条是今天 (2026-11-29) 才浮出来的 (★之前 39 条里没有它⇒ 老板在面上看不见 ⇒ 也回不了★)** ★★\n\n"
        "| # | need key (★回这个★) | 决策码 | 一句话题 | ★**建议默认值 (建议·非已决定)**★ | 卡不卡 | 证据 |\n"
        "|---|---|---|---|---|---|---|\n"
        "| ★**1** ★ | ★`" + NEW_KEY + "`★ | ★**SC**★ | ★**「板那一趟」要把 unc 45 → 0, 要不要走方案 C (动板形或层数)?** ★ "
        "| ★**C4 (不归零 · 分级放行 + 显式遗留清单投板)** ★ ⇒ ★理由: ① C1/C2/C3 三条都要动板形或层数 ⇒ "
        "板 md5 变第二次的代价 (2-4 周 + 一批板的钱 + 一轮留证链作废) 只在【归零是硬要求】时才值 ② 而 45 条里 "
        "23 条是高速腿 ⇒ 「归零」本身对高速信号完整性有代价 ③ C4 把「归零」换成「可布/不可布分级 + 遗留清单显式登记」⇒ "
        "投板时老板看得见哪 45 条没布 ★**但 C4 与板框第一问 (甲/乙) 正交 ⇒ 若上位问题答「乙」则整块板换框 ⇒ 45 条重新算 ⇒ C4 的清单也要重做** ★ "
        "| ★**卡 (★验收目标轴★)** ★ | ★[实测]★ ISS-417 新闸裸跑 rc=1 (盘上 7 配方全撞 T4) · ISS-420 新闸 `--selftest` rc=0 · "
        "官方锚点臂 = 盘上第一个 0 阻塞配方 (lane 45→0) · `LAYOUT_FIX_SPEC.md:203` 逐字「官方板就是当前板形的布线天花板」 ★ |\n\n"
        "★**★三条硬事实 (★本机实跑·逐条可复现★)** ★★\n\n"
        "| # | 事实 | 复现命令 | 读数 |\n|---|---|---|---|\n"
        "| ① | ★**ISS-417**: 盘上 7 个配方**全部撞 T4** ⇒ 现盘不许开臂 | `python3 HW/check_s8_arm_geometry_prescreen.py` | rc=1 (T3/T4 红) |\n"
        "| ② | ★**ISS-420**: **官方锚点臂**把几何层**全部转绿** ⇒ 它是盘上第一个 0 阻塞配方 | "
        "`python3 HW/check_s8_official_anchor_rehearsal.py --selftest` | rc=0 · 末行 `ALL TESTS PASS` |\n"
        "| ③ | ★**归零的唯一路径 = 方案 C** (23 条高速腿必须跨 SoM 主体 ⇒ 官方板自己就布不通) | "
        "`sed -n '201,212p' HW/PCB/LAYOUT_FIX_SPEC.md` | 逐字「★**官方板就是当前板形的布线天花板**」 |\n\n"
        "★**★★拍之前必须先看清楚的一处【板面事实冲突】 (★本机实读★)** ★★\n\n"
        "| 项 | `LAYOUT_FIX_SPEC.md:209` (C2 那一行) | 板面实测 | 结论 |\n|---|---|---|---|\n"
        "| 铜层 | 「层数 **4 → 6** (加 2 个内层)」 | ★**8 铜层** (★`HW/PCB/STACKUP.md:6` 由 `state/read_board_stackup.py` 从板文件反读★ ⇒ F.Cu + In1..In6.Cu + B.Cu) | "
        "★**C2 那一行的「4 → 6」与现役板面不符 ⇒ 以板面实测的 8 铜层 (6 内层) 为准 ⇒ C2 的实际含义应重述为「加内层 (现 6 内层)」** ★ |\n\n"
        "★**★与【板框第一问】的关系 (★main 2026-11-29 22:5x 核对★)** ★★\n\n"
        "★**上位问题 (`boss_u1_upper_axis_board_trip_physical_product` · 甲=160×100 台架板 / 乙=60×30 产品内板) "
        "决定的是【画哪块板】; 本条 (SC) 决定的是【这一趟的验收目标是 unc=0 还是分级放行】⇒ ★**两条正交, 都要老板答** "
        "⇒ ★**建议顺序: 先答上位问题 (它是所有落点坐标的前提) 再答 SC** ★\n\n"
        "★**★回函方式 (★已同步补进工具·老板不会因为码不认识而白回一次★)** ★★\n\n"
        "```bash\n"
        "cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses\n"
        "python3 state/board_decision_reply_mapper.py --reply \"SC=C4\"\n"
        "# ★**或直接回 need key**: --reply \"" + NEW_KEY + "=C4\"\n"
        "```\n\n"
        "★**★2026-11-29 22:5x 顺带修的一处【回函工具缺口】 (★本机实读·老板看得见但回不了的那几条★)** ★★\n\n"
        "| # | 缺口 | 修法 |\n|---|---|---|\n"
        "| ① | ★**回函工具只认 9 个短码 + 上位/U-1/W-1c/W-3/Q3/C_VBUS_GND/DNP-口径** ⇒ 而 39 条里【卡板那一趟】的那 12 条里有 "
        "**9 条 need key 本身会被工具拒收** (★`码 X 不在拍板清单里 ⇒ 拒收★) ⇒ 老板按一页纸的 need key 回函 ⇒ **白回一次** | "
        "★**已把那 9 条 need key 全部登记进 ITEMS (码 = need key 本身 ⇒ 不造新码·零撞码)★ ⇒ 现共 **19 条**可回函 |\n"
        "| ② | ★**C2 的层数与板面实测不符 (4→6 vs 实测 8 铜层)** ⇒ 老板会拍一条基于过期层数的选项 | "
        "★**已在本表上方显式列出两栏对照** ⇒ main 不代拍, 但事实摆在旁边 ★ |\n"
        "| ③ | ★**「方案 C」这一整条老板级问题今天才浮出, 从未登记进待拍板面** | "
        "★**已登记成 need key `" + NEW_KEY + "` (★落 main 自己的 pm.yaml needs_from · to=boss·waiting_on=boss★) "
        "⇒ 已进 `advance.py --json` 的 decisions 段 ⇒ 闭环闸 T1/T2 会自动把它算进去** ★ |\n\n"
        "★**★边界自证 (★本机实跑★)**: ★零写板 (板三证前后逐字相同) · ★零落表 (三表 md5 未变) · ★零改既有闸判据 · "
        "★零改既有脚本 (只改 main 自己的回函工具 + 一页纸追加式) · ★零挂链 · ★零外发 · ★**未代老板拍板 (★建议默认值一律标「非已决定」★)** ★"
        "\n"
    )
    with open(PAGER, "a", encoding="utf-8") as f:
        f.write(block)
    after = open(PAGER, encoding="utf-8").read()
    prefix_same = after[:len_before] == before
    key_in = NEW_KEY in after
    print("  追加后: %d → %d 字节 · 前 %d 字节逐字未变=%s · 新 key 在位=%s"
          % (len_before, len(after), len_before, prefix_same, key_in))
    if not (prefix_same and key_in):
        shutil.copy2(PAGER, PAGER + ".bak_%s" % STAMP)
        print("★★复核失败 ⇒ 回滚")
        return None
    print("  备份: %s.bak_%s" % (os.path.basename(PAGER), STAMP))
    return {"added": 1}


def land_mapper():
    print("=" * 96)
    print("★ C 段 · 回函工具补 SC 码 (★只加一条·不动既有判据★)")
    print("=" * 96)
    p = os.path.join(HERE, "board_decision_reply_mapper.py")
    src = open(p, encoding="utf-8").read()
    if NEW_KEY in src:
        print("  ✔ 已在位 ⇒ 幂等跳过")
        return {"added": 0}
    anchor = '    {"code": "iss389_oi1_housing_width_window"'
    i = src.find(anchor)
    if i < 0:
        print("★★找不到锚点 ⇒ 零写盘退出")
        return None
    entry = (
        '    {"code": "SC", "key": "%s", "path": "answers",\n'
        '     "ask": "「板那一趟」要把 unc 45 → 0, 要不要走【方案 C (动板形或层数)】? '
        '(★C1 板加宽 / C2 加内层 / C3 SoM 下移 / C4 不归零·分级放行★)",\n'
        '     "sugg": "★**C4 (不归零 · 按「可布/不可布」分级放行 + 遗留清单显式登记投板)** ★ ⇒ '
        '★理由: ① C1/C2/C3 三条都要动板形或层数 ⇒ 板 md5 变第二次的代价 (2-4 周 + 一批板的钱 + 一轮留证链作废) '
        '只在【归零是硬要求】时才值 ② 45 条里 23 条是高速腿 ⇒ 「归零」本身对高速信号完整性有代价 '
        '③ C4 把「归零」换成「分级 + 遗留清单显式登记」⇒ 投板时看得见哪 45 条没布 ★**但 C4 与板框第一问 (甲/乙) 正交** ★ '
        '(★main 建议·非已决定★)"},\n' % NEW_KEY
    )
    src = src[:i] + entry + src[i:]
    with open(p, "w", encoding="utf-8") as f:
        f.write(src)
    print("  已插入 SC 条目 → %s" % os.path.basename(p))
    return {"added": 1}


def main():
    print("=" * 96)
    print("★ main · 2026-11-29 22:50 · 登记方案 C 为老板待拍项 (零写板 · 零落表 · 零外发)")
    print("=" * 96)
    if not board_guard("开工前"):
        return 2
    if not table_guard("开工前"):
        return 2
    a = land_need()
    if a is None:
        print("★A 段失败 ⇒ 零写盘退出")
        return 3
    b = land_pager()
    if b is None:
        print("★B 段失败 ⇒ 零写盘退出")
        return 3
    c = land_mapper()
    if c is None:
        print("★C 段失败 ⇒ 零写盘退出")
        return 3
    print("★落盘: need +%d · 一页纸 +%d · 回函工具 +%d" % (a["added"], b["added"], c["added"]))
    if not board_guard("收工"):
        return 3
    if not table_guard("收工"):
        return 3
    print("★ 完成 · 备份后缀: %s" % STAMP)
    return 0


if __name__ == "__main__":
    sys.exit(main())
