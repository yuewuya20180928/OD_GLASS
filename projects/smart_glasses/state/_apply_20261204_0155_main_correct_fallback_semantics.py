#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★【2026-12-04 01:5x · main (boss webchat lane) · 就地订正: 播报卡片里两处口径漂移★★

★**漂移① (数字)**: 播报卡写「其余 40 条照做」 ⇒ ★**实读 42 条 item ⇒ 8 条被 7 个决策卡住 + 2 条已解 + 32 条无阻塞** ★
★**漂移② (语义, 这条更要紧)**: 播报卡写「7 条硬伤若不定则整条不做并进遗留清单」 ⇒ ★**★「登记进遗留清单」不是合法出路★** ★
  - C4 口径: ★**遗留清单【只许变少】** (★桶值 = 老板那一栏 · ISS-433 §7·★main 不能代★) ★
  - ★**且 `ID_DETECT_0` / `ID_DETECT_1` / `LIGHT_5V` 三行现在就在 C4 的【必须布通】桶里** (★`logs/iss428/c4_disposition_landing_45.json` 实读★) ⇒ ★**把它们移进遗留 = 动老板的桶 + 让「必须布通」少一条 ⇒ 正好是老板自己的那一栏** ★
  - ⇒ ★**正确表述: 7 条不拍 ⇒ 那一趟【不该开工】(★每一项都要改板 ⇒ 晚拍 = 板 md5 变第二次 ⇒ 破「板只改一次」★) ⇒ 要放行只有两条路: ① 老板拍这 7 条 ② 老板改 C4 桶值 (★都是老板的动作·★)★** ★

★**本脚本落两处 (★追加式·★老字一字未删★)** ★
  ① `state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md` 追加 §2bis (★订正「若你不回」的逐条语义 + item↔决策映射 + 计数★)
  ② `state/BOARD_TRIP_WORKPACKET_2026-12-03.md` 追加 §G-6 (★同一订正的工程版 + 每条不拍的净效果★)
"""

import hashlib
import io
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
PAGE = os.path.join(PROJ, "state", "BOARD_TRIP_LAST_DECISIONS_2026-12-04.md")
WP = os.path.join(PROJ, "state", "BOARD_TRIP_WORKPACKET_2026-12-03.md")
C4 = os.path.join(PROJ, "logs", "iss428", "c4_disposition_landing_45.json")
BOARD = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
TS = time.strftime("%Y%m%d_%H%M%S")
PID = os.getpid()


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def atomic_write(path, text):
    d = os.path.dirname(path)
    tmp = os.path.join(d, ".tmp_%s_%d_%s" % (os.path.basename(path), PID, TS))
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


PAGE_ADD = """

---

## ★★§2bis · ★★【★2026-12-04 01:5x 就地订正 · ★★「若你不回」到底有几条出路 (★答案: 没有「登记遗留」这条★)★★】★★

★**★先纠两个数 (★播报口径漂移·★本页为准★)★★**: ★**① 42 条 item 的构成 = 8 条被 7 个决策卡住 + 2 条已解 + 32 条无阻塞 (★不是「其余 40 条照做」★)** ★ · ★**② 7 个决策 ↔ 8 条 item 的对应 (★一个决策可覆盖多条 item★)**: ★**D1→`B34` · D2→`B35` · D3→`B38` · D4→`B37` · D5→`B36` · D6→`B40`+`B41` · D7→`B42`** ★
★**甲组 (改板面 30 条) 的构成 = 8 条被卡 + 2 条已解 (`B03` ← ISS-354 [官网] 判死 B 案 · `B39` ← 12-01 `LS-1` 追认) + 20 条无阻塞** ★

★**★「若你不回」的合法出路只有两条 (★没有第三条★)★★**

| ★**路** ★ | ★**内容** ★ | ★**是不是 main 能自己走的** ★ |
|---|---|---|
| ★**①** ★ | ★**拍这 7 条** (★回「D1~D7 全过」或逐条改★) ⇒ 那 8 条 item 按建议默认值进板那一趟 ★ | ★**不代拍** ★ |
| ★**②** ★ | ★**改 C4 的桶值 / 改「必须布通」清单** ⇒ 让那 8 条不进这一趟 (★★「遗留清单只许变少」★ ⇒ 只能减, 不能加★) ★ | ★**不代拍** ★ (★桶值 = 老板那一栏 · ISS-433 §7★) ★ |
| ★**✗** ★ | ~~「整条不做并进遗留清单」~~ ★ | ★**★不成立 ★** ★ |

★**★为什么第三条不成立 (★两条硬依据·★都是本轮实读★)★★**:
1. ★**C4 口径: 遗留清单【只许变少】** (★桶值是老板那一栏 ★) ⇒ ★**把 item 登记进遗留 = 往老板的桶里【加东西】⇒ 恰好是 main 不许动的那一栏** ★
2. ★**★`ID_DETECT_0` / `ID_DETECT_1` / `LIGHT_5V` 三行现在就在 C4 的【必须布通】桶里** (★`logs/iss428/c4_disposition_landing_45.json` 实读: `bucket_c4=可布` + `c4_disposition=必须布通`★) ⇒ ★**把它们从「必须布通」挪走 = 动老板那一栏 + 让「必须布通」少一条 ⇒ 与「板面内容不先落 ⇒ 布局修完也布不通」直接冲突** ★
   - ★**`LIGHT_5V` 行 C4 的 conditional 逐字**: ★**「若 hw-lead 补 5V 源并改走线 ⇒ 桶 = 可布」⇒ 不补 = 条件不成立 ⇒ 这一行就落不到「必须布通」⇒ 只能回 D2 或动桶** ★
   - ★**`ID_DETECT_0` 行 C4 的 conditional 逐字**: ★**「若不改编码网络 ⇒ 读出来恒为满量程/过压 ⇒ 桶虽仍可布, 但功能后果要写『板型识别失效 + SoC 球位过压风险』」⇒ 不改 = 这条带着过压后果投板** ★

★**★⇒ 逐条的净效果 (★不回 = 那一趟【不该开工】, 不是「先做别的」★)★★**

| ★**码** ★ | ★**涉及的 item** ★ | ★**不回 = 那一趟会怎样** ★ |
|---|---|---|
| ★**D1** ★ | ★`B34` (1 条) ★ | ★**编码网络改不了 ⇒ `ID_DETECT_0/1` 带「过压」后果投板 ⇒ 且它们在「必须布通」桶里 ⇒ 这一趟收不了口** ★ |
| ★**D2** ★ | ★`B35` (1 条) ★ | ★**5V 源不补 ⇒ `LIGHT_5V` 的「必须布通」条件不成立 ⇒ 这一趟收不了口** ★ |
| ★**D3** ★ | ★`B38` (1 条) ★ | ★**丝印图形悬着 ⇒ 座装反 = 101 处硬短 ⇒ 板做出来不敢装 (★不改铜, 但这是「板能不能用」★)** ★ |
| ★**D4** ★ | ★`B37` (1 条) ★ | ★**四只 TP 不挪 ⇒ `HW/check_som_area_overlap.py` 开工前就 rc=1 · TP 压在 SoM 座承载区** ★ |
| ★**D5** ★ | ★`B36` (1 条) ★ | ★**LED_G 逃逸方式悬着 ⇒ 布局那一步没有确定的 LED_G 走线方案 ⇒ 布局改完可能还得改第二次 = 破「板只改一次」** ★ |
| ★**D6** ★ | ★`B40` + `B41` (2 条) ★ | ★**5 个 ref + 7 只 LDO 仍是通用模板 land ⇒ 板造出来装不上真件 ⇒ 这一趟白做** ★ |
| ★**D7** ★ | ★`B42` (1 条) ★ | ★**两只 FET 仍把栅极接在源极 + 共挂 `BAT_GATE` ⇒ 电池保护链不工作 ⇒ 这一趟白做** ★ |

★**★⇒ 一句话给老板 (★这是本页最要紧的一句★)★**: ★**这 7 条不是「可挑着做」, 是「这一趟的前置」—— 每一项都要改板, 晚拍 = 板 md5 变第二次 = 破「板只改一次」⇒ ⇒ 回一句「D1~D7 全过」, 那一趟今天就能起; 不回, 那一趟今天起不来 (★而且没有「先做 32 条别的」这条路, 因为那 8 条一动板, 整批就废了★)** ★
"""

WP_ADD = """

### ★★§G-6 · ★★【★2026-12-04 01:5x 就地订正 · ★★「7 条不拍 ⇒ 那条路都没得走」 (★别把 C4 的桶当逃生舱★)★★】★★

★**★本段订正的是【播报口径】的两处漂移 (★本页 + `state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md` §2bis 为准★)★★**

★**漂移① (数字)**: ★**42 条 item 的真实构成 = 8 条被 7 个决策卡住 + 2 条已解 + 32 条无阻塞** (★甲组 30 = 8 + 2 + 20★) ⇒ ★**映射: D1→`B34` · D2→`B35` · D3→`B38` · D4→`B37` · D5→`B36` · D6→`B40`+`B41` · D7→`B42`; 已解: `B03` ← ISS-354 [官网] 判死 B 案 · `B39` ← 12-01 `LS-1` 追认** ★

★**漂移② (语义·更要紧)**: ~~「7 条不拍 ⇒ 整条不做并进遗留清单」~~ ⇒ ★**★「登记进遗留清单」不是合法出路★** ★
- ★**依据1 [实测]**: ★**C4 口径 = 遗留清单【只许变少】(★桶值 = 老板那一栏 · ISS-433 §7★)** ★
- ★**依据2 [实测]**: ★**`logs/iss428/c4_disposition_landing_45.json` 里 `ID_DETECT_0` / `ID_DETECT_1` / `LIGHT_5V` 三行 = `bucket_c4=可布` + `c4_disposition=必须布通`** ⇒ ★**把它们挪进遗留 = 动老板的桶 + 让「必须布通」少一条** ★
- ★**依据3 [实测]**: ★**`LIGHT_5V` 行 C4 conditional 逐字 = 「若 hw-lead 补 5V 源并改走线 ⇒ 桶 = 可布」· `ID_DETECT_0` 行 conditional 逐字 = 「若不改编码网络 ⇒ 读出来恒为满量程/过压」** ⇒ ★**不拍 = 这两行的条件不成立 ⇒ 只能回决策 或 动桶** ★

★**★⇒ 正确的放行路径只有两条 (★都不是 main 能自己走的★)★★**: ★**① 老板拍这 7 条 · ② 老板改 C4 桶值 / 改「必须布通」清单 (★只能减不能加★)** ★
★**★⇒ 工程侧的真判据 (★这一条比什么都硬★)★**: ★**这 8 条 item 每一项都要改板 ⇒ 晚拍 = 板 md5 变第二次 ⇒ 破「板只改一次」⇒ ⇒ 「先做那 32 条无阻塞的、这 8 条以后再说」这条路【在工程上不成立】(★那 8 条一动板, 整批就废★) ⇒ ⇒ 7 条不拍 = 那一趟今天起不来** ★
★**逐条净效果**: ★**D1/D2 ⇒ 这一趟收不了口 (两行在「必须布通」桶里) · D3 ⇒ 板做出来不敢装 (装反 = 101 处硬短) · D4 ⇒ 开工前 `check_som_area_overlap.py` 就红 · D5 ⇒ 布局没确定的 LED_G 走线方案 ⇒ 可能要改第二次 · D6/D7 ⇒ 板装不上真件 / 电池保护链不工作 ⇒ 这一趟白做** ★
"""

PAGE_MAP = {
    "D1": ["B34"], "D2": ["B35"], "D3": ["B38"], "D4": ["B37"],
    "D5": ["B36"], "D6": ["B40", "B41"], "D7": ["B42"],
}


def main():
    before = (md5(BOARD), os.path.getsize(BOARD))

    # ---- 依据自证: C4 三行确实在「必须布通」桶里 ----
    import json
    c4 = json.load(open(C4, encoding="utf-8"))
    rows = c4.get("rows") or c4.get("items") or c4
    hit = {r.get("net"): (r.get("bucket_c4"), r.get("c4_disposition")) for r in rows
           if r.get("net") in ("ID_DETECT_0", "ID_DETECT_1", "LIGHT_5V")}
    need = {"ID_DETECT_0", "ID_DETECT_1", "LIGHT_5V"}
    if set(hit) != need or any(v[1] != "必须布通" for v in hit.values()):
        print("FATAL: C4 读数与订正段假设不符, 拒写: %s" % hit, file=sys.stderr)
        return 2
    print("C4 自证: %s ⇒ 三行全在「必须布通」桶里" % hit)

    # ---- ① 页追加 §2bis ----
    pt = open(PAGE, encoding="utf-8").read()
    if "## ★★§2bis ·" in pt:
        print("页 §2bis 已存在 ⇒ 跳过")
    else:
        shutil.copy2(PAGE, "%s.bak_%s_%d_main_add_page_2bis" % (PAGE, TS, PID))
        atomic_write(PAGE, pt + PAGE_ADD)
        assert open(PAGE, encoding="utf-8").read().startswith(pt[:200]), "页前缀自证失败"
        print("页: 追加 §2bis (%d -> %d B)" % (len(pt), os.path.getsize(PAGE)))

    # ---- ② 工作包追加 §G-6 ----
    wt = open(WP, encoding="utf-8").read()
    if "### ★★§G-6 ·" in wt:
        print("工作包 §G-6 已存在 ⇒ 跳过")
    else:
        shutil.copy2(WP, "%s.bak_%s_%d_main_add_wp_g6" % (WP, TS, PID))
        atomic_write(WP, wt + WP_ADD)
        assert open(WP, encoding="utf-8").read().startswith(wt[:200]), "工作包前缀自证失败"
        print("工作包: 追加 §G-6 (%d -> %d B)" % (len(wt), os.path.getsize(WP)))

    after = (md5(BOARD), os.path.getsize(BOARD))
    if after != before:
        print("FATAL: 板三证变了 %s -> %s" % (before, after), file=sys.stderr)
        return 3
    print("板三证跑前跑后逐字一致: md5=%s size=%d" % after)
    return 0


if __name__ == "__main__":
    sys.exit(main())
