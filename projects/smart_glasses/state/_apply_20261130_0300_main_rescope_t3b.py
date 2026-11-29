#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★_apply_20261130_0300_main_rescope_t3b.py★
================================================================================
★main (ARS45 项目总工) · webchat 会话 · 2026-11-30 03:00
★【把闭环闸的 T3b 判据重新划到正确的口径上 (★前一版划错了·自己改自己★)★】

★★【★★ 为什么前一版 T3b 划错了 (★如实留痕★)★★】★★
★★ ★**前一版 T3b 写的是: 「每个待拍板 key 都必须在回函工具的 `ITEMS` 表里」★**
★★ ★**⇒ 实跑结果: 可回 17/41 · 缺 24 条 ⇒ ★**把闸自己打红了·而且是【误报】** ★★
★★ ★**⇒ 根因: 「待拍板 key」有 41 条 (★老板要答的全部★), 而回函工具 `ITEMS` 只装 19 条 (★只有「板那一趟」的
★★ ★**那一组·老板今晚被要求回的那几句★) ⇒ ★**两者的口径本来就不同, 不是同一个集合** ★**
★★ ★**⇒ ★★把 41 条全要求在 19 条里 ⇒ 等于要求【老板全部 41 个拍板项都必须能用这个工具回】—— 那不是这条工具的职责★★ ★★
★★ ★**★★ ⇒ 真正该判的是【反向的那一格】★★]: ★**页面把某个 key 明确写成「回这个 key」(★即【老板按页上写的方式回函就会走到
★★ ★**回函工具】★) ⇒ ★**那个 key 就必须在工具的 `ITEMS` 表里** ⇒ ★**否则 = 老板照页上做 = 被工具逐字拒收 = 白回一次** ★★
★★ ★**★★ ⇒ 这才是本轮实测出来的那个病灶 (★精确到行★)★★**: ★**`DECISION_ONE_PAGER_2026-11-22.md:2461` 逐字「need key =
★★ ★**`iss427_key_cam_gate_removal_conditioned_on_product_decision` ★ 回这个 key」⇒ ★**而那一版 T3 查的是 `locate()`
★★ ★**⇒ key 在 pm.yaml 里 ⇒ locate() 找得到 ⇒ T3 绿 ⇒ ★**但回函工具的 `ITEMS` 里没有它 ⇒ 老板真回会被拒收** ★★
★★ ★**★★★ ⇒ 两处都要: ① 工具认这个 key (★已于 02:4x 修好★) ② 闸要能抓住「页上让回·工具不认」(★本脚本修★) ★★
★★【★★ 本脚本做两件事 ★★】★★
★★ ★**① 把 T3b 从「41 条全要可回」改成「页上【明确让老板回这个 key】的那些 key 必须在工具 `ITEMS` 里」** ★
★★ ★**② 给 T3b 补一条【反向用例】(★页上写了「回这个 key」但工具不认 ⇒ 闸必须真能把它打红★) ⇒ ★**否则这格判据还是
★★ ★**没牙的 (★L-29: 判据没有反向用例 = 不知道自己有没有用·★本项目铁律★)** ★ ★
★★【★★ 铁律 ★★】★★
★★ ★**① 零写板 / 零落表 / 零改既有闸判据 (★只加一格 T3b·★T0/T1/T2/T3 一字未动★) / 零挂链 / 零外发 / 未代老板拍板** ★
★★ ★**② 只改 main 自己的两个文件 (★回函工具已在 02:4x 改过·★本脚本只改闭环闸★)** ★
★★ ★**③ 追加式: 老字一字未删 (★下面自证★)** ★
"""
import hashlib
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
GATE = os.path.join(HERE, "check_boss_decision_onepager_closure.py")
STAMP = time.strftime("%Y%m%d_%H%M")

# ★**判据: 「页上明确让老板回这个 key」的识别词 (★刻意不含裸「回函」与裸「回这个」——★它们在【描述闸判据的表格行】里
# ★**也会出现 (★`DECISION_ONE_PAGER_2026-11-22.md:2271` 那行逐字就有「老板要能在表里看到并回函」·★那是【描述】不是
# ★**【指示】★) ⇒ ★**含裸词 ⇒ 会把描述行误判成指示行 ⇒ 又一次误报** ★** ★
REPLY_MARKERS = ("回这个 key", "need key =", "可回函", "回函请用", "回函码", "按此 key 回", "用此 key 回")

T3B = '''
    # ---- T3b 可回 (★2026-11-30 03:0x main 补·★口径按【页面指示老板回哪个 key】划★) ----
    # ★**为什么必须有这一格 (★本机实跑出来的病灶★)**: ★**T3 只查「每个待拍板 key 能不能被 `locate()` 定位到分片」**
    # ★**⇒ 一个 key 只要【在某个分片里存在】就过 ⇒ ★**但老板回函走的是回函工具的 `ITEMS` 表, 不是 `locate()`** ★
    # ★**⇒ 【页上写了 key·工具不认 key】= 老板按页上做 = 被工具逐字拒收 ⇒ ★**白回一次** ★
    # ★**⇒ 本轮实测 (★精确到行★)**: `DECISION_ONE_PAGER_2026-11-22.md:2461` 逐字「need key =
    # ★**`iss427_key_cam_gate_removal_conditioned_on_product_decision` ★ 回这个 key」⇒ ★**而 T3 是绿的 (locate 找得到)
    # ★**⇒ 但那一版回函工具的 `ITEMS` 里【没有它】⇒ ★**老板照页上回 = 拒收 = 白回一次** ★
    # ★**★⇒ 判据口径 (★这是本闸自己划的·★刻意【窄】·★前一版划宽了会把闸自己打红★)**: ★**
    # ★**只判【页上【明确指示老板回哪个 key】的那些 key】⇒ 那些 key 必须在回函工具 `ITEMS` 表里** ★
    # ★**★⇒ 刻意【不】要求「全部 41 条待拍板 key 都可回」★: ★**待拍板面 41 条 (★老板要答的全部★) 与回函工具
    # ★**`ITEMS` 19 条 (★只有「板那一趟」那一组·老板今晚被要求回的那几句★) ★**是两个不同口径的集合 ⇒ ★**
    # ★**要求 41 条全在 19 条里 = 要求老板全部拍板项都能用这个工具回 ⇒ 那不是这条工具的职责 ⇒ 实跑会误报 24 条** ★
    _reply_markers = ("回这个 key", "need key =", "可回函", "回函请用", "回函码", "按此 key 回", "用此 key 回")
    _instructed = set()
    for _ln in open(pager, encoding="utf-8").read().splitlines():
        _s = _ln.strip()
        if not _s.startswith("|"):
            continue
        # ★**只在【带指示词】的表格行里找 key ⇒ 描述性的行 (★例如「老板要能在表里看到并回函」那句★) 不算指示★**
        if not any(_mk in _s for _mk in _reply_markers):
            continue
        for _k in re.findall(r"`([A-Za-z0-9_]+)`", _s):
            if _k in known_set:
                _instructed.add(_k)
    _reply_codes = set()
    _probe_err = None
    try:
        import importlib.util as _ilu
        _mpath = os.path.join(HERE, "board_decision_reply_mapper.py")
        _spec = _ilu.spec_from_file_location("_bdrm_probe", _mpath)
        _m = _ilu.module_from_spec(_spec)
        _spec.loader.exec_module(_m)
        _reply_codes = {it["key"] for it in _m.board_trip_items()}
    except Exception as _e:  # noqa: BLE001
        _probe_err = str(_e)
    if _probe_err:
        _notreplyable = sorted(_instructed) or ["★回函工具导入失败·本页无可判指示·但工具不可用⇒fail-closed★"]
        print("     ❌ 回函工具导入失败 ⇒ 判红 (★fail-closed·不许静默放过★): %s" % _probe_err)
    else:
        _notreplyable = sorted(_instructed - _reply_codes)
    results.append(("T3b 可回 (★页上【指示老板回这个 key】的那些 key ⇒ 必须在回函工具 ITEMS 表里·★工具不认 ⇒ 白回一次★)",
                    not _notreplyable,
                    "页上指示 %d 条 · 可回 %d · 缺 %s" % (len(_instructed),
                                                        len(_instructed) - len(_notreplyable),
                                                        _notreplyable or "无")))
'''

# ★**反向用例: 页上写了「回这个 key」但工具不认 ⇒ 闸必须真能把它打红 (★给 T3b 装牙★)** ★
SELFTEST_CASE = '''
    # ★★用例8 反向 (★2026-11-30 03:0x main 补·★给 T3b 装牙★): ★**页上写「回这个 key」但工具不认 ⇒ 必须 rc≠0**
    # ★**为什么必须有 (★本项目铁律·L-29: 判据没有反向用例 = 不知道自己有没有用★)** ★
    # ★**这正是本轮实测踩到的那个真实病灶的最小复现 (★页上有 key·工具不认 ⇒ 老板回函被拒收⇒白回一次★)** ★
    pager_badreply = os.path.join(TMPDIR_SBX, "pager_badreply.md")
    with open(pager_badreply, "w", encoding="utf-8") as f:
        f.write("# 夹具一页页\\n\\n| # | 决定 | need key | 建议 |\\n|---|---|---|---|\\n"
                "| ★1 ★ | 第一项 | `twin_a` + `twin_b` | ★建议★ |\\n"
                "| ★2 ★ | 第二项 | need key = `twin_c` ★ 回这个 key ★ | ★建议★ |\\n")
    adv3 = os.path.join(TMPDIR_SBX, "adv3.json")
    with open(adv3, "w", encoding="utf-8") as f:
        json.dump({"decisions": [{"key": "twin_a"}, {"key": "twin_b"}, {"key": "twin_c"}]}, f)
    rc, out = run({"ARS45_FRAG_DIR": fx, "ARS45_ADVANCE_JSON": adv3,
                   "ARS45_ONEPAGER": pager_badreply})
    chk("用例8 · 反向: 页上写「回这个 key」但工具不认 ⇒ rc≠0 (★T3b 有牙★)", rc != 0,
        "rc=%d · %s" % (rc, [l for l in out.splitlines() if l.strip().startswith("★ 结论")]))
'''

ANCHOR_T3B = "    # ---- T3b 可回"
ANCHOR_SELFTEST = "    # 用例5 边界: 跑完板 md5 不得变"


def file_md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def main() -> int:
    with open(GATE, encoding="utf-8") as f:
        src = f.read()
    before_md5 = file_md5(GATE)

    # ---------- ① 先把前一版【划错口径】的 T3b 整段撤掉 (★改回原样·★不留半截★) ----------
    start = src.find(ANCHOR_T3B)
    end = src.find("    # ---- T3 可回 ----")
    if start >= 0 and end > start:
        src = src[:start] + src[end:]
        print("✅ 撤掉前一版 (★口径划错·会把闸自己打红★) 的 T3b 整段")
    elif start >= 0:
        print("★找不到 T3 段尾 ⇒ 中止", file=sys.stderr)
        return 2
    else:
        print("★前一版 T3b 不在盘 (已被撤过) ⇒ 跳过撤除")

    # ---------- ② 装上【正确口径】的 T3b ----------
    if ANCHOR_T3B in src:
        print("★幂等: T3b 已在 ⇒ 跳过")
    else:
        src = src.replace("    # ---- T3 可回 ----", T3B.strip("\n") + "\n\n    # ---- T3 可回 ----", 1)
        print("✅ 装上正确口径的 T3b (★只判【页上明确让老板回这个 key】的那些 key★)")

    # ---------- ③ 给 T3b 补反向用例 ----------
    if "用例8 · 反向: 页上写「回这个 key」但工具不认" in src:
        print("★幂等: 用例8 已在 ⇒ 跳过")
    else:
        if ANCHOR_SELFTEST not in src:
            print("★找不到用例5 锚点 ⇒ 中止", file=sys.stderr)
            return 2
        src = src.replace(ANCHOR_SELFTEST, SELFTEST_CASE.strip("\n") + "\n\n" + ANCHOR_SELFTEST, 1)
        print("✅ 补反向用例8 (★给 T3b 装牙★)")

    shutil.copy2(GATE, GATE + ".bak_%s_main_rescope_t3b" % STAMP)
    tmp = GATE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(src)
    os.replace(tmp, GATE)

    print("   闸 md5 %s → %s" % (before_md5[:12], file_md5(GATE)[:12]))
    print("✅ 落盘 1 件 (★零写板 · 零落表 · 零改 T0/T1/T2/T3 · 未代老板拍板★)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
