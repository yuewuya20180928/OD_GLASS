#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_brief_commands.py —— ★★【派活前的"命令存在性"守卫】★★ (★2026-11-11 17:2x 新建★)

★★★**★为什么要有这道闸 (★今天我又犯了一次 MEMORY 里已记的铁律★)★★★:
  ★**MEMORY 里那条**: 「任务书里引用的【脚本路径/命令】必须在派活前实测存在 ⇒ 否则子 agent 会【先花一轮找文件】再干活, 预算白烧」
  ★**今天的实例 (★我又犯了★)**: ★**ISS-193 的 task_brief 里写了验收命令 `state/gen_pin_reality_gap.py` ⇒ ★**那个文件根本不存在** ★★
    ⇒ ★**真命令是 `python3 state/gen_kicad_sch.py --pin-gap` (★gap 生成器折在生成器里★)**
    ⇒ ★**⇒ 派出去之后 hw-lead 白花时间找文件 ⇒ ⇒ 所以光"人记住"不够 ⇒ 必须有机器闸** ★★★

★**判据**: ★**把 brief 文本里所有像"路径/命令"的片段抠出来 ⇒ 逐个实测存在 ⇒ 有一个不存在 ⇒ rc=1 并点名是哪个 ★**
  ★**不做的事**: ★**不判断命令【对不对】(★那要人验★) ⇒ 只判断【引用的文件在不在】(★客观可测★) ★**

用法:
  python3 state/check_brief_commands.py                     # 查 issue_log 里所有 open/fixing 单的 task_brief
  python3 state/check_brief_commands.py --brief-file <f>    # 查一个文本文件 (★派活前把 brief 存下来再查★)
  python3 state/check_brief_commands.py --text "..."         # 查一段文本
  python3 state/check_brief_commands.py --self-test         # 自测 (★含反向用例★)
"""
from __future__ import annotations

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, ".."))

# ★★**候选路径的识别口径** ★★
#   1) `state/xxx.py` / `HW/PCB/xxx.md` 这类【带目录的相对路径】⇒ 直接按 PROJ 拼
#   2) `xxx.py` / `xxx.sh` 这种【裸文件名】⇒ 在 state/ 与项目根各找一次
#   3) `HW/PCB/demo_mainboard.kicad_sch` 这种【真实存在的文件】⇒ 跳过 (它不是"待查的脚本")
_PATH_RE = re.compile(r"(?<![\w/.-])((?:state|HW|SW|MECH|REQ|HANDOFF|config|tools)/[\w./+-]+\.(?:py|sh|md|csv|json|yaml|txt|kicad_\w+|net|bom|xml))")
_BARE_RE = re.compile(r"(?<![\w/.-])([\w-]+\.(?:py|sh))(?=[\s`'\"),;:；。]|$)")
# ★★**命令行里常见、但不是文件的片段 (★免得误报★) ★★
_SKIP = {
    "state.py", "setup.py", "config.py", "main.py", "merge.py", "frag_write.py",
    "readme.py", "index.py",
}


_SKIP_DIRS = (".git", "__pycache__", "node_modules", "production", ".lastgood", ".venv", "venv")


def _exists(rel: str) -> bool:
    """★rel 存在吗 ⇒ ★【候选位置全试一遍】(★踩坑: 裸文件名散在 MECH/print/ 等子目录里★)"""
    p = os.path.join(PROJ, rel)
    if os.path.exists(p):
        return True
    base = os.path.basename(rel)
    # ★裸文件名 ⇒ 在项目内【递归找一遍】(★跳过重目录★) ⇒ 这才兜得住 MECH/print/xxx.py 这种★
    for root, dirs, files in os.walk(PROJ):
        dirs[:] = [d for d in dirs if d not in _SKIP_DIRS]
        if base in files:
            return True
        # ★别无限深走★
        if root.count(os.sep) - PROJ.count(os.sep) > 4:
            dirs[:] = []
    return False


# ★★**否定语境识别 (★2026-11-11 20:5x 实测第三例误报后加·★)**★
# ★**踩坑**: ★**brief 里写"真命令 = X, 不是不存在的 Y" ⇒ Y 被当成"要执行的命令"⇒ 误报** ★
#   ⇒ ★**实测实例 (ISS-193)**: brief 原文 = `python3 state/gen_kicad_sch.py --pin-gap   # ★真命令, 不是不存在的 state/gen_pin_reality_gap.py★`
#   ⇒ ★**真命令 X 是存在的 (闸本身没坏) ⇒ 误报的只是【被否定的那个 Y】** ★
# ★**⇒ 解法 = 判定【路径前面/后面紧邻的是不是否定词】 ⇒ 是 ⇒ 它是【"别用它"的说明】不是【要跑的命令】 ⇒ 跳过**
_NEG_BEFORE = re.compile(
    r"(不存在|不是不存在的|不是真的|没有这个|无此文件|别跑|不要跑|别用|不要用|不是这个|not\s+exist)"
    r"[\s`'\"),;:；。、]*$", re.I)
_NEG_AFTER = re.compile(
    r"^[\s`'\"),;:；。、]*"
    r"(是不存在的|不存在|没有|已删除|not\s+exist)", re.I)

# ★★**"本单新建"语境识别 (★2026-11-11 21:0x 加·★第二类误报★)** ★
# ★**踩坑**: ★**brief 合法地要求 agent 【新建一个脚本】⇒ 那个路径【本来就不存在】⇒ 闸把它当"坏命令"报出来** ★
#   ⇒ ★**实测实例**: ISS-192 的 brief 要求新建 `MECH/iss127_h_chain_check.py` (★交卷时它还不存在★)
#     ⇒ ★**闸扫到它 ⇒ 误报 ⇒ 下轮 cron 会以为这条 brief 有病 ⇒ 白花一轮改 brief** ★
# ★**⇒ 解法 = brief 里【显式声明】"这个路径是本单产出" ⇒ 闸就豁免它 (★且【只豁免被声明的那几个】, 不豁免别的★) ★
# ★**★为什么要"显式声明"而不是"猜语境"**: ★**猜 ⇒ 闸会被"只写: HW/xxx.md"这类写法误豁免真实缺失命令** ★
#   ⇒ ★**改成【brief 里写一句"★新建★ <路径>"】⇒ ★**由 brief 作者显式背书 ⇒ 闸只认这句 ⇒ 不误伤也不漏** ★
_CREATE_RE = re.compile(
    r"(新建|新增|新文件|新脚本|新闸|新闸门|新生成器|新真相页|产出|输出文件|输出路径|交付文件|交付物|交卷|交付清单|产出物)")

# ★★**列表项行 (★"交卷物 (N 件)" 标题下面的 1. 2. 3. …★)** ★
# ★★**★第五类误报修正 (★2026-11-30 02:1x fb67af40 实测·ISS-428/430★)**: ★**本项目现在的【房屋风格】用圈号列表项 (①②③④) 而不是 "1. 2. 3."** ★
#   ⇒ ★**旧正则只认 `\d+[.、)]` ⇒ 圈号行【不算列表项】⇒ 往上找标题那一步直接失效 ⇒ 交付物被误报成"引用了不存在的路径"★ ★
_LIST_ITEM_RE = re.compile(r"^\s*(?:★\*\*|★)?\s*(?:\d+[.、)]|[-*]|[①-⑳])\s")
# ★★**【交卷物/交付物】标题行 (★必须带"N 件"这种份量单位, 防止把普通段落标题误当标题★)** ★
# ★★**★第五类误报修正 (★2026-11-30 02:1x fb67af40 实测★)**: ★**① 份量用【中文数字】("交付四件") 而不是阿拉伯数字 ("交卷物 (4 件)")** ★
#   ★**② 关键词允许【"交卷/交付/产出"】裸词 (★房屋风格写的是 "★交付四件 ★", 不写 "交付物 (4 件)"★)** ★
#   ★**⇒ 两条一起改成: ★★`交卷物|交付物|产出物|交卷清单|交付清单|产出清单` (★长词优先★) + ★★`交卷|交付|产出` (★裸词★) + ★★份量 = 阿拉伯数字 或 一~十★ ★
#   ★★**③ 边界纪律不变: ★★仍然【必须带"N 件"这种份量单位】⇒ "验收标准 (…输出…)" 这种标题依旧不算 (★不许放宽成"整段豁免"★)★★ ★
_DELIV_HEAD_RE = re.compile(
    r"(交卷物|交付物|产出物|交卷清单|交付清单|产出清单|交卷|交付|产出)\s*[（(【]?\s*(?:\d+|[一二三四五六七八九十])\s*件"
    r"|本单要交[^\n]{0,8}(?:\d+|[一二三四五六七八九十])\s*件")


def _declared_by_prev_heading(text: str, line_start: int) -> bool:
    """★当前行是列表项, 且它所属的【小节标题】是"交卷物/交付物/产出物 (N 件)"这类
    ⇒ 这一行里的路径是【本单产出物】⇒ 闸豁免它 ★

    ★★**为什么加这条 (★2026-11-16 17:4x main 实测第四类误报★)** ★★
    ★**踩坑**: brief 的交卷物段长这样 ⇒ 标题与路径【分两行】⇒ 闸的"同一行声明"口径看不见 ⇒ 误报 ★
      ★**`★★**⑥ 交卷物 (4 件)** ★★`** ★
      ★**`2. ★**`HANDOFF/2026-11-16_sw-lead_ISS245_....md`** (★B1 ...★)`** ★
    ★⇒ ★**ISS-245 / ISS-246 / ISS-247 三条待办单全被点成"引用了不存在的路径"** ★
      ★⇒ ★**其实那三个都是【本单要新建的交卷单】⇒ 交卷时才有 ⇒ 交卷前必然不存在** ★
    ★**⇒ 解法 = 本行是列表项 + 往上连续的列表项属于【交卷物标题】小节 ⇒ 豁免** ★
    ★**★边界纪律 (★不许放宽成"整段豁免"★)**:
      ★**① 本行必须是列表项** (★"另跑 xxx.py" 这种非列表行 ⇒ 不豁免★) ★
      ★**② 往上只跨【连续的列表项】(★跨到非列表行就停★) ⇒ 只能豁免【交卷物小节内部】的路径 ★
      ★**③ 标题必须匹配【N 件】口径 ⇒ "验收标准 (…输出…)" 这种标题不算★ ★
    """
    if not _LIST_ITEM_RE.match(text[line_start:line_start + 60]):
        return False
    head = text[:line_start]
    lines = head.split("\n")
    for ln in reversed(lines):
        s = ln.strip()
        if not s:
            continue
        if _LIST_ITEM_RE.match(s):
            continue  # ★还在同一小节里 ⇒ 继续往上找标题★
        return bool(_DELIV_HEAD_RE.search(s))  # ★第一行非列表行 = 本小节的标题★
    return False


def _is_negated(text: str, start: int, end: int) -> bool:
    """★这个路径是不是【被否定掉的】(⇒ 只出现在"别用它"的说明里, 不是要执行的命令)★"""
    before = text[max(0, start - 48):start]
    if _NEG_BEFORE.search(before):
        return True
    after = text[end:end + 24]
    if _NEG_AFTER.match(after):
        return True
    return False


def _line_start(text: str, pos: int) -> int:
    nl = text.rfind("\n", 0, pos)
    return 0 if nl < 0 else nl + 1


def declared_outputs(text: str) -> set:
    """★brief 里【显式声明为"本单产出"】的路径集合 (★闸豁免它们★) ★
    ★**判据**: ★**同一行**里, 路径前面 30 字内出现【新建/新增/产出/输出文件/交付物…】⇒ 它是产出物, 不是要跑的命令** ★"""
    outs = set()
    for rx in (_PATH_RE, _BARE_RE):
        for m in rx.finditer(text):
            ls = _line_start(text, m.start(1))
            head = text[ls:m.start(1)]
            if len(head) > 30:
                head = head[-30:]
            if _CREATE_RE.search(head) or _declared_by_prev_heading(text, ls):
                outs.add(m.group(1))
    return outs


def find_refs(text: str) -> list[str]:
    created = declared_outputs(text)
    refs = set()
    for m in _PATH_RE.finditer(text):
        if m.group(1) in created:
            continue
        if _is_negated(text, m.start(1), m.end(1)):
            continue
        refs.add(m.group(1))
    for m in _BARE_RE.finditer(text):
        b = m.group(1)
        if b in _SKIP:
            continue
        if b in created:
            continue
        if _is_negated(text, m.start(1), m.end(1)):
            continue
        refs.add(b)
    return sorted(refs)


def check_text(text: str, label: str) -> tuple[int, list[str]]:
    missing = []
    for r in find_refs(text):
        if not _exists(r):
            missing.append(r)
    if missing:
        print("❌ %s: 引用了不存在的路径/命令 (%d 个)" % (label, len(missing)))
        for r in missing:
            print("   · %s" % r)
    return (1 if missing else 0), missing


def self_test() -> int:
    fails = []
    good = "跑 `python3 state/check_sch_erc.py` 与 `python3 state/merge.py`, 产物写 HW/PCB/REVIEW_CHECKLIST_P2.md"
    bad = "跑 `python3 state/gen_pin_reality_gap.py` 重跑, 再 `bash state/nonexistent_thing.sh`"
    rc1, m1 = check_text(good, "good")
    rc2, m2 = check_text(bad, "bad")
    if rc1 != 0:
        fails.append("① 正常 brief 被误判 (缺 %s)" % m1)
    if rc2 != 1 or "state/gen_pin_reality_gap.py" not in m2:
        fails.append("② 坏 brief 没被抓到 (rc=%s, missing=%s)" % (rc2, m2))
    # ★反向用例: 把"存在性检查"改弱成"永远通过" ⇒ 必须被反向用例抓到 ⇒
    #   模拟: 若 find_refs 恒返空 ⇒ good/bad 都 rc=0 ⇒ ② 必然红 ⇒ 断言点在 ②
    if find_refs(bad) == []:
        fails.append("③ 反向用例失效: 坏 brief 一个都没抠出来")
    # ★★**④ 否定语境用例 (★2026-11-11 20:5x 加·★ISS-193 实测第三例误报★)**:
    #   brief 里"真命令 = X, 不是不存在的 Y" ⇒ Y 不该被当成要执行的命令 ⇒ 不该报
    neg = ("`python3 state/gen_kicad_sch.py --pin-gap`  ★真命令, "
           "不是不存在的 state/gen_pin_reality_gap.py★")
    rc4, m4 = check_text(neg, "negated")
    if rc4 != 0:
        fails.append("④ 否定语境被误判成坏命令 (missing=%s)" % m4)
    # ★**⑤ 否定语境的反向用例**: ★**真命令本身不存在 ⇒ 必须照样报** (否则就是把闸拆了)
    neg_bad = ("`python3 state/gen_pin_reality_gap.py` ★真命令, "
               "不是不存在的 state/nonexistent_zzz.py★")
    rc5, m5 = check_text(neg_bad, "negated-bad")
    if rc5 != 1 or "state/gen_pin_reality_gap.py" not in m5:
        fails.append("⑤ 否定语境下的真命令没被抓到 (rc=%s, missing=%s)" % (rc5, m5))
    # ★★**⑥ "本单新建"语境用例 (★2026-11-11 21:0x 加·★第二类误报★)**:
    #   brief 合法要求 agent 新建一个脚本 ⇒ 那个路径本来就不存在 ⇒ 不该报
    create = ("★新建 `MECH/iss127_h_chain_check.py` (★交卷时它还不存在★)\n"
              "跑 `python3 state/merge.py`")
    rc6, m6 = check_text(create, "create")
    if rc6 != 0:
        fails.append("⑥ 本单新建的产物被误判成坏命令 (missing=%s)" % m6)
    # ★**⑦ "本单新建"的反向用例**: ★**真缺失命令必须照样报** (不许因为 brief 里出现过"新建"二字就整体豁免)
    create_bad = ("★新建 `MECH/new_check.py`\n"
                  "跑 `python3 state/does_not_exist_qq.py`")
    rc7, m7 = check_text(create_bad, "create-bad")
    if rc7 != 1 or "state/does_not_exist_qq.py" not in m7:
        fails.append("⑦ 新建语境下的真缺失命令没被抓到 (rc=%s, missing=%s)" % (rc7, m7))
    # ★★**⑧ "交卷物 (N 件)" 标题下的交付物豁免 (★2026-11-16 17:4x main 实测第四类误报★)**:
    #   brief 交卷物段: 标题一行 + 列表项一行 ⇒ 那个 HANDOFF/xxx.md 本单才建 ⇒ 不该报
    head_decl = ("★★**⑥ 交卷物 (4 件)** ★★\n"
                 "1. ★**`SW/SW_MD5_BASELINE_LEDGER.md`** (★§1 锚点 2 条★)\n"
                 "2. ★**`HANDOFF/2026-11-16_sw-lead_ISS245_xxx.md`** (★B1~B6★)\n"
                 "3. ★**`state/fragments/sw.yaml`** (★原子写★)\n")
    rc8, m8 = check_text(head_decl, "head-decl")
    if rc8 != 0:
        fails.append("⑧ 交卷物标题下的交付物被误判成坏命令 (missing=%s)" % m8)
    # ★★**⑨ ⑧ 的反向用例**: ★**标题豁免不许把【别处的真缺失命令】一起放过** ★
    head_bad = (head_decl + "另跑 `python3 state/does_not_exist_zz.py`\n")
    rc9, m9 = check_text(head_bad, "head-decl-bad")
    if rc9 != 1 or "state/does_not_exist_zz.py" not in m9:
        fails.append("⑨ 交卷物豁免把真缺失命令一起放过了 (rc=%s, missing=%s)" % (rc9, m9))
    # ★★**⑩ 反向用例**: ★**没有"交卷物/交付物"标题的普通列表项 ⇒ 缺失路径照样被抓** ★
    plain_list = ("本单要做两件事:\n"
                  "1. 改 `HW/definitely_missing_file.md` 里的内容\n")
    rc10, m10 = check_text(plain_list, "plain-list")
    if rc10 != 1 or "HW/definitely_missing_file.md" not in m10:
        fails.append("⑩ 普通列表项里的缺失路径没被抓到 (rc=%s, missing=%s)" % (rc10, m10))
    # ★★**⑪ 房屋风格用例 (★2026-11-30 02:1x fb67af40 实测第五类误报·ISS-428/430★)**:
    #   本项目现在的 brief 用【"★交付四件 ★"标题 + 圈号列表项 (①②③④)】⇒ 交付物路径本单才建 ⇒ 不该报
    house_style = ("★★【★交付四件 ★】★★\n"
                   "① ★**真相页 `SW/BOARD_ONEPASS_C4_BUCKET_SOURCE_DEDUP.md`** (★§0~§6★)\n"
                   "② ★**新生成器 `SW/tools/build_c4_bucket_table.py`** (★带 `--selftest`★)\n"
                   "③ ★**新闸 `HW/check_som_area_overlap.py`** (★机器可判★)\n")
    rc11, m11 = check_text(house_style, "house-style")
    if rc11 != 0:
        fails.append("⑪ 房屋风格(交付四件+圈号)的交付物被误判成坏命令 (missing=%s)" % m11)
    # ★★**⑫ ⑪ 的反向用例**: ★**圈号列表项【不在】交付标题下 ⇒ 缺失路径照样被抓** ★
    circled_no_head = ("本单要做两件事:\n"
                       "① 改 `HW/definitely_missing_circled.md` 里的内容\n")
    rc12, m12 = check_text(circled_no_head, "circled-no-head")
    if rc12 != 1 or "HW/definitely_missing_circled.md" not in m12:
        fails.append("⑫ 无交付标题的圈号列表项里的缺失路径没被抓到 (rc=%s, missing=%s)" % (rc12, m12))
    # ★★**⑬ ⑪ 的反向用例**: ★**交付标题下【非列表项】的一行 ⇒ 真缺失命令照样被抓** ★
    house_style_bad = (house_style +
                       "另跑 `python3 state/does_not_exist_house.py`\n")
    rc13, m13 = check_text(house_style_bad, "house-style-bad")
    if rc13 != 1 or "state/does_not_exist_house.py" not in m13:
        fails.append("⑬ 房屋风格豁免把真缺失命令一起放过了 (rc=%s, missing=%s)" % (rc13, m13))
    # ★★**⑭ ⑪ 的反向用例**: ★**"交付"裸词 + 中文数字份量 本身【不足以】当标题 ⇒ 必须【带"N 件"份量单位】** ★
    no_count_head = ("★本单交付以下内容★\n"
                     "① ★**真相页 `HW/definitely_missing_nocount.md`** (★§0★)\n")
    rc14, m14 = check_text(no_count_head, "no-count-head")
    if rc14 != 1 or "HW/definitely_missing_nocount.md" not in m14:
        fails.append("⑭ 无份量单位的标题被误当成交付标题 (rc=%s, missing=%s)" % (rc14, m14))
    if fails:
        for f in fails:
            print("❌", f)
        print("SELFTEST FAILED")
        return 1
    print("ALL TESTS PASS (14 条: 正常brief不误报 / 坏brief被抓 / 反向用例 / 否定语境不误报 / 否定语境下真命令仍被抓 / 本单新建不误报 / 新建语境下真缺失仍被抓 / 交卷物标题交付物不误报 / 交卷物豁免不放过错失命令 / 普通列表项缺失路径仍被抓 / 房屋风格交付四件+圈号不误报 / 无交付标题的圈号列表项仍被抓 / 房屋风格豁免不放过真缺失命令 / 无份量单位标题不算交付标题)")
    return 0


def main() -> int:
    args = sys.argv[1:]
    if "--self-test" in args:
        return self_test()
    if "--brief-file" in args:
        p = args[args.index("--brief-file") + 1]
        text = open(p, encoding="utf-8").read()
        rc, _ = check_text(text, p)
        return rc
    if "--text" in args:
        t = args[args.index("--text") + 1]
        rc, _ = check_text(t, "--text")
        return rc
    # 默认: 查 issue_log 里所有待办单的 task_brief
    import yaml
    log = os.path.join(HERE, "issue_log.yaml")
    doc = yaml.safe_load(open(log, encoding="utf-8").read())
    bad = 0
    checked = 0
    for i in (doc.get("issues") or []):
        if i.get("status") not in ("open", "fixing"):
            continue
        tb = i.get("task_brief") or ""
        if not tb:
            continue
        checked += 1
        rc, miss = check_text(tb, i.get("id"))
        if rc:
            bad += 1
    print("── 查了 %d 条待办单的 task_brief, 有问题的 %d 条" % (checked, bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
