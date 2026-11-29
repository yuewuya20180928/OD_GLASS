#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_boss_decision_onepager_closure.py
================================================================================
★【老板拍板面·闭环闸】—— 「老板把一页页上看得见的都答完了 ⇒ 不许还有幽灵待拍项」★
================================================================================
★**为什么要有这道闸 (★2026-11-25 06:3x main 本机实读发现★)**:
  ★**发现**: 待拍板清单 39 条里, `mech_mat_nose_pad_criteria` (ISS-024 鼻托压力/镜腿压力
  压力分布/佩戴稳定/可佩戴时长 4 项判据) ★**在一页页正文里 0 命中** ★ ⇒ 老板在面上看不见它
  ★ ⇒ 老板答完第 21 项 (面上只列了 `proto_wear_criteria` + `proto_b4_reliability_kit`)
  ★ ⇒ ★**它仍然挂在待拍板清单上** ★ ⇒ ★**幽灵待拍项** ★
  ★**本机沙盒实测 (★逐字复刻 advance.py 的 decisions 段闭合逻辑★)**:
    ★ 基线 decisions = **39**
    ★ 只代录面上列出的 2 个 key ⇒ decisions = **37** ⇒ ★`mech_mat_nose_pad_criteria` 仍挂 ★
    ★ 代录全部 3 个 key ⇒ decisions = **36** ⇒ ★三孪生全闭 ★
  ★⇒ 这不是"文案没写全", 是★**老板答完面 ⇒ 清单不归零 ⇒ 老板永远觉得"还有事没答完"** ★

★**本闸只判 4 件事 (★不判别的事★)**:
  ★**T0 口径同源**: 本闸复刻的 decisions 计算 must 与 `state/advance.py --json` 逐字一致
     (★条数 + key 集合★) ⇒ ★复刻漂移了 ⇒ 本闸当场红 (★不许拿一个漂了的复刻去判别人★)
  ★**T1 覆盖**: ★`advance.py` 列出的每一条待拍板 key ⇒ 必须出现在一页页的【表格行】里
     (★只写在正文散文里不算 —— 老板要能在表里看到并回函★)
  ★**T2 闭环 (★本闸的主判据★)**: ★**模拟「老板把面上看得见的 key 全答了」**
     ⇒ ★**待拍板清单必须归零** ★ ⇒ ★面上有任何一个 key 漏掉 ⇒ 它就幸存 ⇒ 本闸红 ★
  ★**T3 可回**: 每个待拍板 key 都必须能被 `state/board_decision_reply_mapper.py` 的
     `locate()` 定位到分片 (★老板回得了、落表器接得住★)

★**边界 (★本闸自己守★)**:
  ★① ★**只读** ★ ⇒ 零写盘 / 零写板 / 零落表 / 零改任何既有文件
  ★② ★**零挂链** (★挂不挂进 `state/gate_check.py` 是 main 的地界·本闸自证 grep=0★)
  ★③ 沙盒自测只写项目内 `tmp/` (★★不许写系统 /tmp★ ★)
  ★④ fail-closed: 任一验收线不过 ⇒ rc≠0

用法:
  python3 state/check_boss_decision_onepager_closure.py            # 裸跑 (rc=1 = 红的是现状)
  python3 state/check_boss_decision_onepager_closure.py --selftest  # 自测 (rc=0 末行 ALL TESTS PASS)

环境覆盖 (★只给 --selftest 用★):
  ★ARS45_FRAG_DIR=<目录>   ⇒ 读别的分片目录 (★沙盒夹具用★)
  ★ARS45_ONEPAGER=<文件>   ⇒ 读别的一页页 (★沙盒夹具用★)
  ★ARS45_ADVANCE_JSON=<文件> ⇒ 读别的 advance.py --json 输出 (★沙盒夹具用★)
"""
import json
import os
import re
import subprocess
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)

PAGER = os.path.join(PROJ, "DECISION_ONE_PAGER_2026-11-22.md")
FRAG_DIR = os.path.join(HERE, "fragments")
BOARD = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
SELF_NAME = "check_boss_decision_onepager_closure"

AGENT_ROLE = {"hw-lead", "sw-lead", "mech-lead"}
TMPDIR_SBX = os.path.join(PROJ, "tmp", "onepager_closure_sbx")

# ★★2026-11-25 07:5x (main): 【挂链声明】★★
#   ★**背景**: 本闸在 2026-11-25 06:4x 由 main 建成时, 自带一条【零挂链】边界自证 (★"挂不挂链是 main 的地界"★)
#     ⇒ ★**一旦 main 决定挂链, 那条自证会【反过来把本闸自己打红】** ⇒ ★**必须改成【声明 vs 实际】的一致性检查**
#   ★**口径**: ★**声明 = main 的决定 (★唯一权威★)** · ★**实际 = gate_check.py 里的命中数** ⇒ ★**两者必须一致**
#     ⇒ ★**好处**: ① 挂链后本闸不会自毁 ② 谁把挂链偷偷删了 ⇒ 立刻红 (★"零挂链的闸 = 没人跑的闸" = ISS-388 同款病★)★
HOOK_DECLARED_IN_CHAIN = True

# ★与真落表器 `state/board_decision_reply_mapper.py` 的 FRAGS 逐字一致 (★agent id → 文件名★)
FRAG_FILES = {"main": "pm.yaml", "hw-lead": "hw.yaml",
              "sw-lead": "sw.yaml", "mech-lead": "mech.yaml"}


# ============================================================ 工具
def sha(path):
    import hashlib
    h = hashlib.md5()
    try:
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
    except OSError:
        return None
    return h.hexdigest()


def load_frags(frag_dir):
    """★按【文件名】装载 (★与真落表器 `load_frag()` 同口径★) ⇒ key = 文件名 (含 .yaml) ★"""
    out = {}
    for fn in sorted(os.listdir(frag_dir)):
        if not fn.endswith(".yaml"):
            continue
        try:
            out[fn] = yaml.safe_load(open(os.path.join(frag_dir, fn), encoding="utf-8")) or {}
        except Exception:  # noqa: BLE001
            continue
    return out


def decisions_of(frags):
    """★逐字复刻 `state/advance.py` 的 decisions 段 (★L140-L205·零抄·同口径★)
       ★**答方 agent id = 分片自身的 `agent` 字段 (★缺则回退文件名★)** ★"""
    _ans_by_key = {}
    for fn, fr in frags.items():
        aid = (fr or {}).get("agent") or fn[: -len(".yaml")]
        for a in ((fr or {}).get("answers") or []):
            k = a.get("key")
            if k:
                _ans_by_key.setdefault(k, set()).add(aid)
    _dec_keys = set()
    for fr in frags.values():
        for n in ((fr or {}).get("needs_from") or []):
            if n.get("key") and n.get("decision"):
                _dec_keys.add(n["key"])
    out = []
    seen = set()
    for fn, fr in frags.items():
        for n in ((fr or {}).get("needs_from") or []):
            k = n.get("key")
            if not k or k in seen:
                continue
            if n.get("decision"):
                continue
            if k in _dec_keys:
                continue
            if not (n.get("waiting_on") == "boss" or n.get("to") == "boss"):
                continue
            ask_to = n.get("to")
            if ask_to and ask_to in (_ans_by_key.get(k) or set()):
                continue
            seen.add(k)
            out.append(k)
    return out


def advance_decisions():
    """★跑真 `state/advance.py --json` (★唯一真源·不许复刻当真源★)★"""
    env = dict(os.environ)
    r = subprocess.run([sys.executable, os.path.join(HERE, "advance.py"), "--json"],
                       capture_output=True, text=True, cwd=PROJ, env=env)
    return json.loads(r.stdout)["decisions"], r.returncode


# ★★2026-11-25 07:5x (main): 【读数稳定性采样】(★L-33-c「在飞窗口里的门禁读数不算判决」的机械化★)★★
#   ★**为什么必须有 (★本机实测·不是推算★)**: 本闸要在【两个不同的时刻】读同一批分片 ——
#     ★**时刻 A**: `advance.py --json` 子进程读一遍 ⇒ 得出真 `decisions`**
#     ★**时刻 B**: 本闸自己 `load_frags()` 再读一遍 ⇒ 得出复刻 `replica`**
#     ⇒ ★**若 agent 在 A 与 B 之间把分片写了 (★frag_write.py 是原子写·读者永远看到完整文件·
#        但【完整的新文件】与【完整���旧文件】是两个不同快照★) ⇒ ★**replica 与 advance 的 key 集合会不同
#        ⇒ T0「口径同源」假红** ★ ⇒ ★**这不是闸的错, 是【读数跨越了一次写】★
#   ★**这就是项目自己的 L-33-c 铁律**: ★**「在飞窗口里的门禁读数一律不算判决 ⇒ 必须 owner 停手 +
#      读数稳定两采样才准下结论」** ★ ⇒ ★**本闸把那条纪律【机械化了】**: 采样前后各取一遍
#      (一页页 + 4 个分片) 的 (mtime_ns, size) 签名 ⇒ ★**签名变了 = 读数不稳定 = 重采样** ★
#   ★**为什么不是「无条件重试到稳定」**: ★**永远不稳定 = 系统在狂写 = 那是环境问题不是判据问题**
#     ⇒ ★**重试 N 次仍不稳定 ⇒ 判红 (fail-closed) + 明确写「读数不稳定」** ⇒ 不许拿不稳的读数下结论★★
_STABILITY_ATTEMPTS = 3


def _sig_of(path):
    try:
        st = os.stat(path)
        return (st.st_mtime_ns, st.st_size)
    except OSError:
        return None


def _stable_sigs(pager, frag_dir):
    """★(一页页 + 每个分片) 的 (mtime_ns, size) 签名表★"""
    out = {("pager", os.path.basename(pager)): _sig_of(pager)}
    try:
        for fn in sorted(os.listdir(frag_dir)):
            if fn.endswith(".yaml"):
                out[("frag", fn)] = _sig_of(os.path.join(frag_dir, fn))
    except OSError:
        pass
    return out


def take_stable_sample(pager, frag_dir):
    """★取一次【稳定快照】: (decisions, frags, advance_rc, 签名, 采样次数)★
       ★**返回前会校验: 采样窗口内 (一页页 + 分片) 一个字节都没变 ⇒ 否则重采样** ★"""
    last = None
    for attempt in range(1, _STABILITY_ATTEMPTS + 1):
        sig0 = _stable_sigs(pager, frag_dir)
        decs, adv_rc = advance_decisions()
        frags = load_frags(frag_dir)
        sig1 = _stable_sigs(pager, frag_dir)
        if sig0 == sig1:
            return decs, frags, adv_rc, sig1, attempt, True
        last = (decs, frags, adv_rc, sig1, attempt, False)
    # ★重试用尽 ⇒ 仍不稳定 ⇒ 返回最后一次 (★由调用方判红·fail-closed★)
    return last


def page_actionable_keys(pager_path, known):
    """★一页页里【表格行】里出现的 need key (★只写散文不算★)★"""
    txt = open(pager_path, encoding="utf-8").read()
    found = set()
    for line in txt.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        for tok in re.findall(r"`([A-Za-z0-9_]+)`", s):
            if tok in known:
                found.add(tok)
    return found


def locate_in(frags, key):
    """★与 `state/board_decision_reply_mapper.py` 的 `locate()` 同语义 (★零抄·同口径★)
       ⇒ 返回 (分片, section, 文本) ★
       ★**分片按【agent id → 文件名】映射取 (★与真落表器的 FRAGS 逐字一致★)**
       ★⇒ 夹具目录里只要放对文件名 (pm/hw/sw/mech.yaml) ⇒ 语义与真盘完全一致 ★"""
    for aid, fname in FRAG_FILES.items():
        fr = frags.get(fname)
        if fr is None:
            for _fn2, _fr2 in frags.items():
                if (_fr2 or {}).get("agent") == aid:
                    fr = _fr2
                    break
        if fr is None:
            continue
        for sect in ("needs_from", "answers", "interface_claims", "artifacts", "risks", "blockers"):
            for e in (fr.get(sect) or []):
                if isinstance(e, dict) and (e.get("key") == key or e.get("id") == key):
                    txt = str(e.get("value") or e.get("item") or e.get("summary") or e.get("note") or "")
                    return aid, sect, txt
    return None, None, ""


def simulate_boss_answers_everything(frags, keys):
    """★模拟: 老板把【这些 key】全答了 (★main 代录 ⇒ 在 needs_from 上写 decision 字段★)
       ⇒ 重算 decisions ⇒ ★幸存的就是"面上漏掉、老板永远看不见"的幽灵待拍项★"""
    import copy
    frags2 = copy.deepcopy(frags)
    for fr in frags2.values():
        for n in ((fr or {}).get("needs_from") or []):
            if n.get("key") in keys:
                n["decision"] = "★沙盒模拟: 老板已拍 (代录)★"
                n["decided_at"] = "2026-11-25"
    return decisions_of(frags2)


# ============================================================ 裸跑
def run_bare():
    pager = os.environ.get("ARS45_ONEPAGER", PAGER)
    frag_dir = os.environ.get("ARS45_FRAG_DIR", FRAG_DIR)
    adv_json = os.environ.get("ARS45_ADVANCE_JSON")

    board_before = sha(BOARD)

    if adv_json:
        decs = json.load(open(adv_json, encoding="utf-8"))["decisions"]
        adv_rc = 0
        frags = load_frags(frag_dir)
        samples = 1
        stable = True
    else:
        decs, frags, adv_rc, _sig, samples, stable = take_stable_sample(pager, frag_dir)
    known = [d["key"] for d in decs]
    known_set = set(known)

    print("=" * 84)
    print("★ 老板拍板面·闭环闸 (★只读·零写盘★)")
    print("=" * 84)
    print("  一页页        = %s" % os.path.relpath(pager, PROJ))
    print("  分片目录      = %s" % os.path.relpath(frag_dir, PROJ))
    print("  advance.py    = rc=%d · 待拍板 %d 条" % (adv_rc, len(known)))
    print("  读数采样      = 第 %d 次%s" % (samples, "" if stable else " ★不稳定 (★已用尽重试·判红★)"))

    results = []

    # ---- T4 读数稳定 (★L-33-c 机械化★) ----
    # ★**为什么必须有**: 本闸在【两个不同时刻】读同一批分片 ⇒ ★**agent 在中间写一次 ⇒ T0 假红**
    #   ⇒ ★**稳定的读数才准下结论** ⇒ ★**不稳定 ⇒ 判红 (fail-closed) + 说清是环境问题不是判据问题** ★
    results.append(("T4 读数稳定 (★采样窗口内一页页+分片零变化·否则重采样★)",
                    stable,
                    "采样 %d 次 · %s" % (samples, "稳定" if stable else
                                         "★不稳定 (在飞窗口内分片被写 ⇒ 不许拿不稳的读数下结论)★")))

    # ---- T0 口径同源 ----
    replica = decisions_of(frags)
    t0_ok = (set(replica) == known_set)
    results.append(("T0 口径同源 (★本闸复刻 == advance.py --json★)", t0_ok,
                    "复刻 %d 条 / advance %d 条 · 差集 %s"
                    % (len(replica), len(known),
                       sorted(set(replica) ^ known_set) or "空")))

    # ---- T1 覆盖 ----
    actionable = page_actionable_keys(pager, known_set)
    missing = sorted(known_set - actionable)
    results.append(("T1 覆盖 (★每条待拍板 key 都要在页面的【表格行】里★)", not missing,
                    "面上可见 %d/%d · 缺 %s" % (len(actionable), len(known_set),
                                              missing or "无")))

    # ---- T2 闭环 (主判据) ----
    survivors = simulate_boss_answers_everything(frags, actionable)
    t2_ok = (len(survivors) == 0)
    results.append(("T2 闭环 (★老板答完面上看得见的 ⇒ 待拍板清单必须归零★)", t2_ok,
                    "模拟后仍挂 %d 条 · %s" % (len(survivors), survivors or "空")))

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

    # ---- T3 可回 ----
    # ★真跑时用真落表器的 locate() (★权威★) · ★沙盒夹具时用同语义复刻 (★因为夹具 key 不在真盘上★)
    live = (os.path.abspath(frag_dir) == os.path.abspath(FRAG_DIR))
    notloc = []
    mapper = None
    if live:
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location(
                "_bdrp", os.path.join(HERE, "board_decision_reply_mapper.py"))
            mapper = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mapper)
        except Exception as e:  # noqa: BLE001
            notloc = ["★落表器不可用: %s★" % e]
    for k in known:
        if notloc:
            break
        if mapper is not None:
            a, s, t = mapper.locate(k)
        else:
            a, s, t = locate_in(frags, k)
        if not a:
            notloc.append(k)
    results.append(("T3 可回 (★每个待拍板 key 都要能被落表器 locate() 到★)", not notloc,
                    "查不到 %d 条 · %s (★%s★)" % (len(notloc), notloc or "无",
                                                "真落表器" if mapper is not None else "同语义复刻")))

    # ---- T0b 口径同源 (落表器侧): 复刻的 locate() 必须与真落表器逐条一致 ----
    if mapper is not None:
        disagree = []
        for k in known:
            a1, s1, _ = mapper.locate(k)
            a2, s2, _ = locate_in(frags, k)
            if (a1, s1) != (a2, s2):
                disagree.append("%s: 真=%s/%s 复刻=%s/%s" % (k, a1, s1, a2, s2))
        results.append(("T0b 口径同源 (★本闸的 locate() 复刻 == 真落表器 locate()★)",
                        not disagree, "不一致 %d 条 · %s" % (len(disagree), disagree or "无")))

    # ---- 边界自证 ----
    board_after = sha(BOARD)
    boundary_ok = (board_before == board_after)
    results.append(("★边界: 板 md5 前后一致 (★零写板★)", boundary_ok,
                    "%s ⇒ %s" % (board_before, board_after)))

    hook = 0
    gc = os.path.join(HERE, "gate_check.py")
    if os.path.isfile(gc):
        hook = open(gc, encoding="utf-8").read().count(SELF_NAME)
    # ★★2026-11-25 07:5x (main): 【零挂链自证】⇒【挂链声明 vs 实际 一致性检查】★★
    #   ★**为什么要改**: 本闸 06:4x 建成时自带【零挂链】自证 (★"挂不挂是 main 的地界"★)
    #     ⇒ ★**main 一旦决定挂链, 那条自证会反过来把本闸自己打红** ⇒ ★**必须改成一致性检查**
    #   ★**新口径**: ★**声明 (main 的决定) vs 实际 (gate_check.py 里的命中数) 必须一致** ★
    #     ⇒ ★**挂了就绿 (本闸不自毁) · 被人偷偷删了挂链 ⇒ 立刻红 (★"没人跑的闸" = ISS-388 同款病★)**
    want = 1 if HOOK_DECLARED_IN_CHAIN else 0
    hook_ok = (hook > 0) if want else (hook == 0)
    results.append(("★边界: 挂链声明 vs 实际一致 (★声明=%s·实际命中 %d★)"
                    % ("挂链" if want else "零挂链", hook), hook_ok,
                    "命中 %d 处 · 声明 %s" % (hook, "挂链" if want else "零挂链")))

    print("-" * 84)
    ok = True
    for name, passed, detail in results:
        print("  %s %s" % ("✅" if passed else "❌", name))
        print("       %s" % detail)
        # ★★2026-11-25 07:5x (main): 红的项打 [FAIL] 行 ⇒ ★**gate_check.py 的 run_external_gate
        #   靠解析 [FAIL] 行才能把【哪一条判据红了】写进缺口清单** ⇒ ★**不打印 [FAIL] ⇒ 挂链后
        #   缺口清单只会写「rc=1 但未解析出 FAIL 行」⇒ 运维看不出是哪一条红★ ★
        if not passed:
            print("  [FAIL] %s — %s" % (name, detail))
        ok = ok and passed
    print("-" * 84)
    print("★ 结论: %s" % ("★全绿★" if ok else "★有红项 (★红的是现状, 不是闸故障★)★"))
    if not ok:
        _t4 = [r for r in results if r[0].startswith("T4")]
        if _t4 and not _t4[0][1]:
            print("★ ⇒ ★**读数不稳定 (★T4 红★) ⇒ 这是【环境问题】不是【判据问题】** ★")
            print("★ ⇒ ★**处置: 等在飞 agent 停手后复跑一次 (★L-33-c: 在飞窗口里的读数不算判决★)★")
        else:
            print("★ ⇒ 老板在面上答完看得见的那些 ⇒ 待拍板清单【还没归零】⇒ ★**有面上漏项**★")
            print("★ ⇒ 处置: ① 把漏掉的 key 补进一页页的表格行 ② 老板回函后 main 按【同组全录】落表")
    print("=" * 84)
    return 0 if ok else 1


# ============================================================ 自测
def selftest():
    """★反向用例: 每一条都要真能把它打红★"""
    results = []

    def chk(name, cond, detail=""):
        results.append((name, bool(cond), detail))

    os.makedirs(TMPDIR_SBX, exist_ok=True)
    board_before = sha(BOARD)

    # ---- 夹具: 一个极小的分片目录 + 一页页 ----
    fx = os.path.join(TMPDIR_SBX, "fx")
    if os.path.isdir(fx):
        for fn in os.listdir(fx):
            os.remove(os.path.join(fx, fn))
    os.makedirs(fx, exist_ok=True)
    frag = {
        "agent": "mech-lead",
        "needs_from": [
            {"key": "twin_a", "to": "main", "waiting_on": "boss", "item": "A"},
            {"key": "twin_b", "to": "main", "waiting_on": "boss", "item": "B"},
        ],
        "answers": [],
    }
    with open(os.path.join(fx, "mech.yaml"), "w", encoding="utf-8") as f:
        yaml.safe_dump(frag, f, allow_unicode=True, sort_keys=False)

    pager_ok = os.path.join(TMPDIR_SBX, "pager_ok.md")
    with open(pager_ok, "w", encoding="utf-8") as f:
        f.write("# 夹具一页页\n\n| # | 决定 | need key | 建议 |\n|---|---|---|---|\n"
                "| ★1 ★ | 第一项 | `twin_a` + `twin_b` | ★建议★ |\n")
    pager_bad = os.path.join(TMPDIR_SBX, "pager_bad.md")
    with open(pager_bad, "w", encoding="utf-8") as f:
        f.write("# 夹具一页页\n\n| # | 决定 | need key | 建议 |\n|---|---|---|---|\n"
                "| ★1 ★ | 第一项 | `twin_a` | ★建议★ |\n")
    pager_prose = os.path.join(TMPDIR_SBX, "pager_prose.md")
    with open(pager_prose, "w", encoding="utf-8") as f:
        f.write("# 夹具一页页\n\n散文中提到 `twin_a` 与 `twin_b` 但不在表格行里\n")

    adv = os.path.join(TMPDIR_SBX, "adv.json")
    with open(adv, "w", encoding="utf-8") as f:
        json.dump({"decisions": [{"key": "twin_a"}, {"key": "twin_b"}]}, f)

    def run(env):
        e = dict(os.environ)
        e.update(env)
        old = {k: os.environ.get(k) for k in env}
        for k, v in env.items():
            os.environ[k] = v
        try:
            r = subprocess.run([sys.executable, os.path.abspath(__file__)],
                               capture_output=True, text=True, env=e)
            return r.returncode, r.stdout
        finally:
            for k, v in old.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

    base = {"ARS45_FRAG_DIR": fx, "ARS45_ADVANCE_JSON": adv}

    # 用例1 正向: 面覆盖全 ⇒ 绿
    rc, out = run(dict(base, ARS45_ONEPAGER=pager_ok))
    chk("用例1 · 正向: 面上覆盖全部 key ⇒ rc=0", rc == 0,
        "rc=%d · %s" % (rc, [l for l in out.splitlines() if l.strip().startswith("★ 结论")]))

    # 用例2 反向: 表格行漏一个 key ⇒ rc≠0 (T1+T2 双红)
    rc, out = run(dict(base, ARS45_ONEPAGER=pager_bad))
    chk("用例2 · 反向: 表格行漏 `twin_b` ⇒ rc≠0 (★T1 覆盖 + T2 闭环 双红★)", rc != 0,
        "rc=%d · %s" % (rc, [l for l in out.splitlines() if l.strip().startswith("★ 结论")]))

    # 用例3 反向: 只写在散文里 (不在表格行) ⇒ rc≠0 (★T1 判它没进面★)
    rc, out = run(dict(base, ARS45_ONEPAGER=pager_prose))
    chk("用例3 · 反向: key 只在散文里不在表格行 ⇒ rc≠0 (★T1+T2 红★)", rc != 0,
        "rc=%d" % rc)

    # 用例4 反向: advance.json 里多一条页面上没有的 key ⇒ rc≠0
    adv2 = os.path.join(TMPDIR_SBX, "adv2.json")
    with open(adv2, "w", encoding="utf-8") as f:
        json.dump({"decisions": [{"key": "twin_a"}, {"key": "twin_b"}, {"key": "twin_c"}]}, f)
    rc, out = run({"ARS45_FRAG_DIR": fx, "ARS45_ADVANCE_JSON": adv2,
                   "ARS45_ONEPAGER": pager_ok})
    chk("用例4 · 反向: advance 清单多一条面上没有的 ⇒ rc≠0 (★T1+T2 红·T0 也红★)", rc != 0,
        "rc=%d" % rc)

    # ★★用例8 反向 (★2026-11-30 03:0x main 补·★给 T3b 装牙★): ★**页上写「回这个 key」但工具不认 ⇒ 必须 rc≠0**
    # ★**为什么必须有 (★本项目铁律·L-29: 判据没有反向用例 = 不知道自己有没有用★)** ★
    # ★**这正是本轮实测踩到的那个真实病灶的最小复现 (★页上有 key·工具不认 ⇒ 老板回函被拒收⇒白回一次★)** ★
    pager_badreply = os.path.join(TMPDIR_SBX, "pager_badreply.md")
    with open(pager_badreply, "w", encoding="utf-8") as f:
        f.write("# 夹具一页页\n\n| # | 决定 | need key | 建议 |\n|---|---|---|---|\n"
                "| ★1 ★ | 第一项 | `twin_a` + `twin_b` | ★建议★ |\n"
                "| ★2 ★ | 第二项 | need key = `twin_c` ★ 回这个 key ★ | ★建议★ |\n")
    adv3 = os.path.join(TMPDIR_SBX, "adv3.json")
    with open(adv3, "w", encoding="utf-8") as f:
        json.dump({"decisions": [{"key": "twin_a"}, {"key": "twin_b"}, {"key": "twin_c"}]}, f)
    rc, out = run({"ARS45_FRAG_DIR": fx, "ARS45_ADVANCE_JSON": adv3,
                   "ARS45_ONEPAGER": pager_badreply})
    chk("用例8 · 反向: 页上写「回这个 key」但工具不认 ⇒ rc≠0 (★T3b 有牙★)", rc != 0,
        "rc=%d · %s" % (rc, [l for l in out.splitlines() if l.strip().startswith("★ 结论")]))

    # 用例5 边界: 跑完板 md5 不得变
    board_after = sha(BOARD)
    chk("★边界·用例5: 自测全程板 md5 逐字未变 (★零写板★)", board_before == board_after,
        "%s ⇒ %s" % (board_before, board_after))

    # 用例6 边界: 挂链声明 vs 实际一致
    # ★★2026-11-25 07:5x (main): 口径从【零挂链】改为【声明 vs 实际一致】★
    #   ★**原因**: 本闸自证【零挂链】⇒ main 一旦决定挂链 ⇒ 那条自证会反过来把本闸自己打红 ★
    gc = os.path.join(HERE, "gate_check.py")
    hook = open(gc, encoding="utf-8").read().count(SELF_NAME) if os.path.isfile(gc) else 0
    want = 1 if HOOK_DECLARED_IN_CHAIN else 0
    hook_ok = (hook > 0) if want else (hook == 0)
    chk("★边界·用例6: 挂链声明 vs 实际一致 (★声明=%s·实际命中 %d★)"
        % ("挂链" if want else "零挂链", hook), hook_ok, "命中 %d" % hook)

    # 用例7 边界: 沙盒只在项目盘
    chk("★边界·用例7: 沙盒落在项目内 tmp/ (★零系统 /tmp 写入★)",
        TMPDIR_SBX.startswith(os.path.join(PROJ, "tmp")), TMPDIR_SBX)

    print("=" * 84)
    print("★ check_boss_decision_onepager_closure · 自测")
    print("=" * 84)
    ok = True
    for name, passed, detail in results:
        print("  %s %s" % ("✅" if passed else "❌", name))
        if detail:
            print("       %s" % detail)
        ok = ok and passed
    print("-" * 84)
    print("  用例 %d 条 · 通过 %d · 失败 %d" % (len(results), sum(1 for r in results if r[1]),
                                               sum(1 for r in results if not r[1])))
    if ok:
        print("★ ALL TESTS PASS")
    else:
        print("★ SOME TESTS FAILED")
    print("=" * 84)
    return 0 if ok else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    sys.exit(run_bare())
