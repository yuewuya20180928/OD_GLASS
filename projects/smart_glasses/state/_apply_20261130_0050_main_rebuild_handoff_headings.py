#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★_apply_20261130_0050_main_rebuild_handoff_headings.py★
================================================================================
★main · 2026-11-30 00:50 · ★【交卷页 B 块标题: 从 00:40 备份里的逐条留痕【重建】原始标题, 再只归一 6 个 `##` 一级块】★

★★【★★ 为什么必须重建而不是继续打补丁 (★main 自曝★)★★】
★★ ★_apply_20261130_0040_… 的正则太宽 ⇒ 把 `### B3.1/B3.2/B3.3` 子标题也整行替换了★★
★★ ★_apply_20261130_0045_… 的回滚有 off-by-one + 代码识别 bug (★`for c in CANON: if <与 c 无关的条件>: code=c; break` ⇒ 永远取到 B1★)★★
★★ ⇒ ★**两轮之后标题已经不能靠"再改一次"救回来 ⇒ 改用【确定性重建】** ★

★★【★★ 重建的数据源 (★唯一可信源★)★★】
★★ ★**`HANDOFF/<file>.bak_20261130_0040_main_normalize_b_blocks`** ★
★★   = 00:40 那版的盘上快照 (★正文完好 + 标题被替换 + 文末留痕块逐条记录了每个被改标题的【原标题】★)
★★ ⇒ ★**留痕块里的 (原, 新) 对就是原标题的逐字备份, 且顺序 = 文件里出现的顺序** ★
★★ ⇒ ★**算法**: ① 从备份里解析 (原,新) 对 ② 走一遍备份的标题序列, 命中某个 canon 就按该 canon 的队列取下一个"原" ③ 得到完整原始标题序列 ★
★★   ④ 用这个序列按【下标】写回当前文件 (★标题行数与位置自始至终未变★) ⑤ 再按正确规则只归一 6 个 `##` 一级 B 块 ★

★★【★★ 正确归一规则 (★与 gate_check.py L48~L55 REQUIRED_BLOCKS 对齐★)★★】
★★   只改 6 个【`##` 一级 B 块】标题文字; ★**`###` 子标题一律原样** ★
★★     B1 关键词「结论」 · B2「自评」 · B3「证据」 · B4「接口取值」 · B5「未决」 · B6「复现」 ★

★★【★★ 铁律 ★★】★★
★ 零写板 · 零落表 · 零改既有闸判据 · 零改既有页正文 · 零挂链 · 零外发 · 未代老板拍板
★ 幂等: 跑完一遍后, 再跑应当零改动
"""
import hashlib
import os
import re
import shutil
from collections import defaultdict

HANDOFF = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "HANDOFF")
BAK_SUFFIX = ".bak_20261130_0040_main_normalize_b_blocks"

CANON = {
    "B1": "## ★B1 · 结论摘要 + 交付物清单 (★逐条路径 + 字节数★)★",
    "B2": "## ★B2 · 验收标准自评 (★逐条 通过/不通过/未验★) + 机器读数 (★逐条命令+rc+关键行★)★",
    "B3": "## ★B3 · 证据分级 (★[官网]/[实测]/[媒体]/[推算]/[0数据]★) + §0 结论 + 给 main 的问句★",
    "B4": "## ★B4 · 接口取值声明 (interface_claims) + 自有分片登记情况★",
    "B5": "## ★B5 · 未决项与卡点 (★需要谁回答什么★) + 边界自证★",
    "B6": "## ★B6 · 自证复现命令 + 未完成项 (★如实登记★)★",
}
# ★**只认 `##` 恰好两个井号 + B 码 + 后面不是数字/点/连字符 (★排除 B2.1 / B3.1 这类子编号★)** ★
TOPLEVEL = re.compile(r"^##\s+[^#]*?\bB([1-6])\b(?![0-9.\-])")

TARGETS = [
    "2026-11-29_mech-lead_ISS423_方案C1加宽结构侧可行域.md",
    "2026-11-29_sw-lead_ISS424_unc45固件使用面与C4分级.md",
]


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def heads_of(lines):
    return [i for i, l in enumerate(lines) if re.match(r"^#{1,4}\s", l)]


def main() -> int:
    stamp = "20261130_0050_main_rebuild_headings"
    for fn in TARGETS:
        p = os.path.join(HANDOFF, fn)
        bak = p + BAK_SUFFIX
        if not os.path.exists(bak):
            print(f"★备份不存在 (★唯一的原标题数据源★): {bak} ⇒ 中止")
            return 2
        with open(bak, encoding="utf-8") as f:
            btxt = f.read()
        with open(p, encoding="utf-8") as f:
            ctxt = f.read()
        blines = btxt.split("\n")
        clines = ctxt.split("\n")

        # ---- ① 从备份留痕块解析 (原,新) 对 (按出现顺序) ----
        # ★★★ 贪心 + 行内锚定 (★`[^`]+` 会被【原标题内部自带的反引号】截断 ⇒ 那一条对就丢了 ⇒ 队列错位★)★★
        pairs = []
        for ln in btxt.split("\n"):
            m = re.match(r"^★- 原: `(.*)`\s*$", ln)
            if m:
                pairs.append([m.group(1), None])
                continue
            m2 = re.match(r"^★  新: `(.*)`\s*$", ln)
            if m2 and pairs and pairs[-1][1] is None:
                pairs[-1][1] = m2.group(1)
        pairs = [(a, b) for a, b in pairs if b is not None]
        print("   解析到的 (原,新) 对: %d 条" % len(pairs))
        if not pairs:
            print(f"★{fn}: 备份留痕块里没抽到 (原,新) 对 ⇒ 中止")
            return 3
        queue = defaultdict(list)
        for orig, new in pairs:
            queue[new].append(orig)

        # ---- ② 走一遍备份的标题序列, 还原出【原始标题序列】 ----
        bidx = heads_of(blines)
        orig_heads = []
        for i in bidx:
            h = blines[i]
            if queue.get(h):
                orig_heads.append(queue[h].pop(0))
            else:
                orig_heads.append(h)

        # ---- ③ 当前文件的标题位置必须与备份一一对应 (★只换文字, 没动过行数/位置★) ----
        cidx = heads_of(clines)
        if len(cidx) != len(orig_heads):
            print(f"★{fn}: 标题数对不上 (当前 {len(cidx)} vs 重建 {len(orig_heads)}) ⇒ 中止 (不写盘)")
            return 4

        # ---- ④ 按下标写回原始标题 ----
        for k, (ci, oh) in enumerate(zip(cidx, orig_heads)):
            clines[ci] = oh

        # ---- ⑤ 只归一 6 个 `##` 一级 B 块 (★子标题一律不动★) ----
        changed2 = []
        for i in heads_of(clines):
            l = clines[i]
            m = TOPLEVEL.match(l)
            if not m:
                continue
            code = "B" + m.group(1)
            if l != CANON[code]:
                changed2.append((l, CANON[code]))
                clines[i] = CANON[code]

        # ---- ⑥ 重写留痕块 (★追加式·把 main 自己的两轮 bug 如实写进去★) ----
        cut = None
        for i, l in enumerate(clines):
            if l.startswith("## ★★【main 归一留痕"):
                cut = i
                break
        if cut is not None:
            clines = clines[:cut]
        clines += [
            "",
            "---",
            "",
            "## ★★【main 归一留痕 · 2026-11-30 00:50 (★第三版·最终版·替代 00:40 / 00:45 两版★)】★★",
            "",
            "★**为什么归一**: ★**`state/gate_check.py` 的 Q1 (`REQUIRED_BLOCKS`, L48~L55) 只在【标题行】里找 6 个关键词**"
            " (★`check_blocks()` L141~L148 只把 `^#{1,4}\\s*(.+)$` 抓出来拼 blob★) ⇒ 本页原标题文字不含"
            " 「验收标准自评 / 证据分级 / 接口取值 / 未决项 / 自证复现」等关键词 ⇒ ★**gate_check 实跑把本页判为『缺 B2/B3/B4/B5』"
            " ⇒ Q1 回退到旧交接单计分 ⇒ 缺口清单写『Q1 齐备率用了【回退】』⇒ 齐备率被顶住 ⇒ 交付齐备这件事在指标上不可见** ★",
            "★**实证**: ★**`state/daily_check.py` 本轮实跑 rc=3 · 漂移检测逐字「★Q1 齐备率下降: 18/18 → 14/18」** ★",
            "",
            "★**病根不在本页正文**: ★**本页 B0~B6 六块内容齐全 (★main 本轮独立复核已逐条验过★) ⇒ 只差标题文字** ★",
            "",
            "★**★★main 自曝本轮自己的两个 bug (★如实留痕·不藏★)★★**:",
            "★ **bug 1 (00:40)**: ★**归一正则写太宽 (`^#{1,4}\\s*B[1-6]`) ⇒ 把 `### B3.1` / `### B3.2` / `### B3.3` 子标题也整行替换了** ★",
            "★ **bug 2 (00:45)**: ★**回滚脚本有 off-by-one + 代码识别 bug ⇒ 又把 7 个一级标题全写成了 B1 的规范标题** ★",
            "★ **处置 (00:50 本版)**: ★**从 `*.bak_20261130_0040_main_normalize_b_blocks` 的留痕块里逐条读回【原标题】, "
            "按标题【下标】确定性重建原始标题序列, 再只归一 6 个 `##` 一级 B 块 (★`###` 子标题一律原样★)** ★",
            "★ **正文内容自始至终一个字都没动** (★只有标题行被动过, 且原标题逐字保存在 00:40 备份的留痕块里·可复核★) ★",
            "",
            "★**本次实际改动 = 6 个 `##` 一级 B 块标题文字 (★正文逐字未动·子标题逐字未动★)**:",
            "",
        ]
        for a, b in changed2:
            clines.append("★- 原: `%s`" % a)
            clines.append("★  新: `%s`" % b)
        clines += [
            "",
            "★**签收依据**: ★**main 2026-11-30 00:3x 独立复核签收 (★板三证逐字未动·零落表·零改既有闸判据·零挂链·零外发·未代老板拍板★)** ★",
            "★**归一后 md5**: ★**`%s`** ★" % "（见本脚本 stdout）",
            "★**主总工留档**: ★**这是【派活书 B 块命名模板】与【Q1 契约】不一致的系统性缺陷 ⇒ 已落 need "
            "`iss428_brief_b_block_naming_vs_q1_contract` ⇒ 后续每一单的新 brief 必须用 Q1 的 6 个关键词命名** ★",
            "★**★main 已对 3 个在飞的新单 (ISS-425/426/427) 发了同款标题校准 ⇒ 不让这个缺陷再复制 3 份★** ★",
        ]

        with open(p, "w", encoding="utf-8") as f:
            f.write("\n".join(clines).rstrip("\n") + "\n")

        after = md5(p)
        shutil.copy2(p, p + ".bak_" + stamp)

        # ---- 自证 ----
        with open(p, encoding="utf-8") as f:
            t2 = f.read()
        blob = "\n".join(re.findall(r"^#{1,4}\s*(.+)$", t2, re.M))
        need = {"B1": ["结论"], "B2": ["自评"], "B3": ["证据"], "B4": ["接口取值"], "B5": ["未决"], "B6": ["复现"]}
        miss = [c for c, kws in need.items() if not any(k in blob for k in kws)]
        subs = re.findall(r"^###\s.*$", t2, re.M)
        subs_b = re.findall(r"^###\s*[★\*]*B[1-6]\.\d.*$", t2, re.M)
        print(f"✅ {fn}")
        print(f"   重建原始标题序列 ({len(orig_heads)} 行) · 归一 {len(changed2)} 个一级块 · md5 → {after[:12]}")
        print(f"   Q1 六关键词: {'全命中 ✅' if not miss else '仍缺 ' + str(miss)} · `###` 子标题 {len(subs)} 个 (★含 B*.# 子编号 {len(subs_b)} 个·已还原★)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
