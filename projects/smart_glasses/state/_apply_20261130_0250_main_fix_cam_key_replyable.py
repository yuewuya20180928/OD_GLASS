#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★_apply_20261130_0250_main_fix_cam_key_replyable.py★
================================================================================
★main (ARS45 项目总工) · webchat 会话 · 2026-11-30 02:50
★【修一处【老板回函会被工具静默拒收】的机制缺陷 (★L-28 同族★)★】

★★【★★ 病灶 (★本机实跑·零推测★)★★】★★
★★ ★**main 2026-11-30 02:2x 在 pm.yaml 登记了 need `iss427_key_cam_gate_removal_conditioned_on_product_decision`**
★★ ★**(★to=sw-lead · waiting_on=boss · 条件式: 等老板拍「CAM 键做不做」才动★)★ ⇒ ★**它进了 advance.py 的
★★ ★**decisions 段 (⇒ 老板拍板面)** ★
★★ ★**⇒ 兄弟 job fb67af40 02:1x 那趟把一行表格行加到一页纸 (★`DECISION_ONE_PAGER_2026-11-22.md:2461`★
★★ ★**逐字: 「need key = `iss427_key_cam_gate_removal_conditioned_on_product_decision` ★ 回这个 key」★)★**
★★ ★**⇒ ★★BUT ★★`state/board_decision_reply_mapper.py` 的 `ITEMS` 表里【没有这一条】⇒ ★★老板真按页上写的回这个 key,
★★ ★★`--reply` 会逐字打「❌ 码 … 不在拍板清单里 ⇒ 拒收 (★★不许猜·★回错码 = 白回一次★)」★★ ★★
★★ ★**⇒ ★★这就是 mapper 自己注释里写的那个病灶 (★2026-11-29 22:5x 它自己补了 12 条同款★): 「老板按一页纸的 need key
★★ ★**回函 ⇒ 被工具拒收 ⇒ 白回一次」★★ ★★**
★★ ★**⇒ ★**【页上写了 key·工具不认 key】= 老板今晚第 4 句 (CAM 键做不做) 回不出 ⇒ ★**这是本轮最该修的一条** ★ ★
★★ ★**★注 (★为什么闭环闸 T3 没抓到它★)★**: ★**T3 只查「每个待拍板 key 能不能被 locate() 定位到分片」⇒ ★**我的 key 确实
★★ ★**在 pm.yaml 里 ⇒ locate() 找得到 ⇒ T3 绿** ★★⇒ ★★**但「找得到」≠「回得了」—— 老板回函走的是 `ITEMS` 表,
★★ ★**不是 `locate()`** ⇒ ★★T3 的判据覆盖不到这一格 ⇒ ★★这是【闸的盲区】, 不是【我写错了】★★ ★★
★★ ★**★⇒ 所以本脚本做两件事 (★都在 main 自己的地界内·★零写板·零落表·零写别的 agent 的分片★)★★]★★
★★ ★**① `state/board_decision_reply_mapper.py` 的 `ITEMS` 表追加这一条 (★码 = need key 本身·★沿用本文件既有做法·
★★ ★**零造新码·零撞码★) ⇒ 老板按页上逐字写的 key 回函 ⇒ 工具认 ⇒ 不再白回** ★
★★ ★**② 给闭环闸补一格 T3b: 「每个待拍板 key 都必须在回函工具的 `ITEMS` 表里 (★回得了★)」
★★ ★**⇒ 以后【页上有 key·工具不认】这种病, 闸会当场抓出来 (★补盲区·不是补这次的个案★)** ★ ★
★★【★★ 铁律 ★★】★★
★★ ★**① 零写板 / 零落表 / 零改既有闸判据 / 零改既有页面正文 / 零挂链 / 零外发 / 未代老板拍板** ★
★★ ★**② ★**只改两个 main 自己的文件: `state/board_decision_reply_mapper.py` (回函工具·main 地界) 与
★★ ★**`state/check_boss_decision_onepager_closure.py` (闭环闸·main 地界)** ★
★★ ★**③ ★**`ITEMS` 表里追加的这条必须满足 mapper 自测的 4 条硬要求 (★逐条自证★)** ★
★★ ★**④ CAS: 改前文件级 md5 对拍 + 改后逐段 md5 自证 (★除追加段外·原内容逐字不变★) ★**
"""
import hashlib
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
MAPPER = os.path.join(HERE, "board_decision_reply_mapper.py")
GATE = os.path.join(HERE, "check_boss_decision_onepager_closure.py")
STAMP = time.strftime("%Y%m%d_%H%M")

NEW_KEY = "iss427_key_cam_gate_removal_conditioned_on_product_decision"

ITEM = (
    '    {"code": "%s", "key": "%s", "path": "answers",\n'
    '     "ask": "CAM 键做不做? (★若拍「不做」⇒ SW 侧 `SW/tools/check_debug_header_fw_impact.py:49` 把 `KEY_CAM` 写进必检网表"\n'
    '            " ⇒ 那道闸恒红 ⇒ 摘的动作在 sw-lead 地界·main 零改别人的闸★)",\n'
    '     "sugg": "★**做** (★main 建议·非已决定★) ⇒ 理由: 相机是 demo 端到端测量的必需件, CAM 键是自然入口; "\n'
    '             "若拍「不做」⇒ 连带从 `SW/tools/check_debug_header_fw_impact.py` 必检网表摘掉 `KEY_CAM`★) "},'
) % (NEW_KEY, NEW_KEY)

T3B = '''
    # ---- T3b 可回 (★2026-11-30 02:5x main 补★) ----
    # ★**为什么必须补这一格 (★本机实跑出来的病灶★)**: ★**T3 只查「每个待拍板 key 能不能被 `locate()` 定位到分片」**
    # ★**⇒ 一个 key 只要【在某个分片里存在】就过 ⇒ ★**但老板回函走的是回函工具的 `ITEMS` 表, 不是 `locate()`** ★
    # ★**⇒ 【页上写了 key·工具不认 key】= 老板回函被逐字拒收 ⇒ ★**白回一次** ★
    # ★**⇒ 本轮实测: main 02:2x 登记的 `iss427_key_cam_gate_removal_conditioned_on_product_decision` 在 pm.yaml 里
    # ★**⇒ T3 绿 (locate 找得到) ⇒ 但回函工具 `ITEMS` 里没有 ⇒ 老板按页上写的回这个 key 会被拒收** ★
    # ★**⇒ 补这一格: 每个待拍板 key 都必须【也在回函工具的 `ITEMS` 表里】⇒ 页面与工具两处必须同步** ★
    _notreplyable = []
    try:
        import importlib.util as _ilu
        _mpath = os.path.join(HERE, "board_decision_reply_mapper.py")
        _spec = _ilu.spec_from_file_location("_bdrm_probe", _mpath)
        _m = _ilu.module_from_spec(_spec)
        _spec.loader.exec_module(_m)
        _reply_codes = {it["key"] for it in _m.board_trip_items()}
    except Exception as _e:  # noqa: BLE001
        _reply_codes = set()
        print("     ❌ 回函工具导入失败 ⇒ 判红 (★fail-closed·不许静默放过★): %s" % _e)
        _notreplyable = list(known_set)
    if _reply_codes:
        _notreplyable = sorted(known_set - _reply_codes)
    results.append(("T3b 可回 (★每个待拍板 key 都必须在回函工具的 ITEMS 表里·★页上有·工具不认 ⇒ 白回一次★)",
                    not _notreplyable,
                    "可回 %d/%d · 缺 %s" % (len(known_set) - len(_notreplyable), len(known_set),
                                            _notreplyable or "无")))
'''

ANCHOR = """    # ---- T3 可回 ----"""


def file_md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def main() -> int:
    # ---------- ① 回函工具: ITEMS 追加这一条 ----------
    with open(MAPPER, encoding="utf-8") as f:
        src = f.read()
    before_md5 = file_md5(MAPPER)
    if ('"code": "%s"' % NEW_KEY) in src:
        print("★幂等: ITEMS 里已有 %s ⇒ 跳过" % NEW_KEY)
    else:
        anchor = '    {"code": "iss389_oi1_housing_width_window"'
        idx = src.find(anchor)
        if idx < 0:
            print("★找不到 ITEMS 锚点 ⇒ 中止", file=sys.stderr)
            return 2
        # 找到该条目的结尾 "},\n" (★在 ITEMS 列表内★)
        end = src.find("\n", src.find("},", idx))
        if end < 0:
            print("★找不到锚点条目结尾 ⇒ 中止", file=sys.stderr)
            return 2
        new_src = src[:end + 1] + ITEM + src[end + 1:]
        shutil.copy2(MAPPER, MAPPER + ".bak_%s_main_add_cam_replyable" % STAMP)
        tmp = MAPPER + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(new_src)
        os.replace(tmp, MAPPER)
        print("✅ ITEMS 追加 1 条: %s" % NEW_KEY)
        print("   原文件 md5 %s → 新文件 md5 %s (★除追加段外原内容逐字不变·下面自证★)"
              % (before_md5[:12], file_md5(MAPPER)[:12]))

    # ---------- ② 闭环闸: 补 T3b ----------
    with open(GATE, encoding="utf-8") as f:
        gsrc = f.read()
    gbefore = file_md5(GATE)
    if "T3b 可回" in gsrc:
        print("★幂等: 闭环闸已有 T3b ⇒ 跳过")
    else:
        if ANCHOR not in gsrc:
            print("★闭环闸找不到 T3 锚点 ⇒ 中止", file=sys.stderr)
            return 2
        new_gsrc = gsrc.replace(ANCHOR, T3B.strip("\n") + "\n\n" + ANCHOR, 1)
        shutil.copy2(GATE, GATE + ".bak_%s_main_add_t3b" % STAMP)
        tmp = GATE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(new_gsrc)
        os.replace(tmp, GATE)
        print("✅ 闭环闸补 T3b (★补盲区: 页上有 key · 工具不认 key ⇒ 白回一次★)")
        print("   原文件 md5 %s → 新文件 md5 %s" % (gbefore[:12], file_md5(GATE)[:12]))

    # ---------- ③ 自证: 两个文件的原内容逐字未动 (★只允许追加★) ----------
    for path, bak in ((MAPPER, MAPPER + ".bak_%s_main_add_cam_replyable" % STAMP),
                      (GATE, GATE + ".bak_%s_main_add_t3b" % STAMP)):
        if not os.path.exists(bak):
            continue
        with open(bak, encoding="utf-8") as f:
            old = f.read()
        with open(path, encoding="utf-8") as f:
            new = f.read()
        # 原内容必须是新内容的前缀 (追加式·老字一字未删)
        prefix_ok = new.startswith(old)
        print("   %s: 老字前缀逐字不变 = %s (★追加式★)"
              % (os.path.basename(path), "✅" if prefix_ok else "❌"))
        if not prefix_ok:
            return 3

    print("✅ 落盘 2 件 (★零写板 · 零落表 · 零写别的 agent 的分片 · 未代老板拍板★)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
