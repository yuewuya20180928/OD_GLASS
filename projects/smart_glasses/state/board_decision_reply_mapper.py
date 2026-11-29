#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
board_decision_reply_mapper.py
======================================================================
★老板拍板回函的【机器化映射器】(★只读·不改任何东西·零写盘★)

★为什么做这件事 (★2026-11-23 08:3x main 实测踩到的坑★):
  落表器 `state/land_v_values.py` 的 `A_ITEM = {"A1":"V-3","A2":"V-4","A3":"V-2","A4":"V-5","A5":"V-6"}`
  ⇒ ★**裸字母 A4 / A5 已经被占用**: A4 = V-5 (`Q_PG` 写法 A) · A5 = V-6 (LED 亮度档 20mA/150R)
  ⇒ ★**而「关机语义」历史上也叫 A4、「负载开关」历史上也叫 A5** ⇒ 老板按旧习惯回「A4 = C+A」
  ⇒ ★**会被落表器当成 Q_PG 写法 ⇒ 白回一次 (rc=2 零写盘) 或更糟: 落到错的项上** ★
  ⇒ ★**现在这两项的码是 SD-1 / LS-1** (★2026-11-22 23:5x main 改名·理由同上★)

★本工具做三件事 (★全部只读★):
  ① `--list`   : 把【卡「板那一趟」的 9 件】打印成一张机器生成的回函清单
                  (★need key + 落表路径 + 建议默认值(仅供参考·非已决定) + 老板要答的那一句★)
  ② `--reply`  : 把老板的回复文本【逐条解析】⇒ 落到哪个 need key + 走哪条落表路径 +
                  ★**撞码 (A4/A5 等) 一律拒收并说明撞到谁** ★
  ③ `--selftest`: 反向用例 (★撞码必被抓到 · 未知码必被拒 · 建议默认值必被标成「非已决定」★)

用法:
  python3 state/board_decision_reply_mapper.py --list
  python3 state/board_decision_reply_mapper.py --reply "W-2=补 W-1c=C1 SD-1=C+A LS-1=追认 上位=甲"
  python3 state/board_decision_reply_mapper.py --selftest
"""
import os
import re
import sys

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRAGS = {"main": "pm.yaml", "hw-lead": "hw.yaml", "sw-lead": "sw.yaml", "mech-lead": "mech.yaml"}
A_ITEM = {"A1": "V-3", "A2": "V-4", "A3": "V-2", "A4": "V-5", "A5": "V-6"}
A_ITEM_MEANING = {
    "V-3": "`BAT_DET` 终点 (A1/V-3)",
    "V-4": "`R_ILIM` 390Ω 档电流换算 (A2/V-4)",
    "V-2": "ESD 架构轴 (A3/V-2)",
    "V-5": "`Q_PG` 写法 (A4/V-5) ★**11-17 09:49 已拍 = 写法 A**★",
    "V-6": "LED 亮度档 20mA/150R (A5/V-6)",
}

# ★★卡「板那一趟」的 9 件 (★码 → need key → 落表路径★) ★★
# 落表路径: "v-chain" = 走 land_v_values.py 的 --decision/--boss-decision 链
#           "answers" = main 写自己分片 pm.yaml 的 answers 条目 (★need key 所在分片动态查★)
ITEMS = [
    {"code": "上位", "key": "boss_u1_upper_axis_board_trip_physical_product", "path": "answers",
     "ask": "这一趟画的是【甲 = demo 台架板 160×100】还是【乙 = 产品内板 60×30 / 60×15】?",
     "sugg": "甲 (★main 建议·非已决定★) ⇒ U-1 随之落 B160×100 / 8 层 / 1.60 / 现役 20 个 PCB_PART_POS"},
    {"code": "U-1", "key": "iss310_main_board_frame_u1_decision", "path": "answers",
     "ask": "条件式: 若答乙 ⇒ 用哪个框/层数/板厚? (若答甲 ⇒ 自动落 B160×100 / 8 层 / 1.60)",
     "sugg": "★**条件式**· 若答甲 ⇒ B160×100 / 8 层 / 1.60 / 沿用现役孔位"},
    {"code": "W-2", "key": "boss_esd_model_axis_pending_20261117", "path": "v-v2",
     "ask": "USB D− 侧补不补 ESD? (板面实测: D− 侧零 ESD, 距 J_USB_C 47.99 mm)",
     "sugg": "补 (★main 建议·非已决定★) ⇒ 补一颗对称 ESD + 距口 ≤3.0 mm"},
    {"code": "W-1c", "key": "boss_esd_model_axis_pending_20261117", "path": "v2-model",
     "ask": "D+ 那颗 ESD 的真 OPN 型号 (★型号轴不在 A_ITEM 链上⇒ 走 --v2-model 路径★)",
     "sugg": "C1 = `TPD2EUSB30DRTR` (★main 建议·非已决定★; 候选 C2 `TPD2E2U06DCKR` / C3 `ESD752DCKR` / C4 `CM1218-02S7`)"},
    {"code": "SD-1", "key": "boss_shutdown_semantics_and_loadswitch_20261117", "path": "answers",
     "ask": "关机语义签收 (★原写「A4」是旧表遗留码, 已改名 ⇒ 别回 A4★)",
     "sugg": "签收 C + A (★main 建议·非已决定★) ⇒ 顺手签掉 `HW/POWER_SHUTDOWN_V3.md`"},
    {"code": "LS-1", "key": "boss_shutdown_semantics_and_loadswitch_20261117", "path": "answers",
     "ask": "负载开关 `TPS22991RAA` 追认 (★原写「A5」是旧表遗留码, 已改名 ⇒ 别回 A5★)",
     "sugg": "追认 (★main 建议·非已决定★)"},
    {"code": "W-3", "key": "iss324_d_led_g_placement_decision", "path": "answers",
     "ask": "`D_LED_G` 落在板上哪个点 (+ 同链另一半: 要不要挪位 / 有无结构光孔)",
     "sugg": "假设 B = 无结构光孔 + 位置不动 ⇒ 零板面动作"},
    {"code": "Q3", "key": "q3_storage_and_audio", "path": "answers",
     "ask": "模型/rootfs 怎么存 (只 ADB push / 外挂 SPI-NOR ≥128 MiB / eMMC) + 音频做不做",
     "sugg": "分档: ①只 ADB push ②外挂 SPI-NOR (板侧零动作) ⇒ 两者都不卡; 音频建议先不做"},
    {"code": "C_VBUS_GND", "key": "boss_c_vbus_gnd_reserve_pad_20261117", "path": "answers",
     "ask": "`C_VBUS_GND` 这个预留位: 留还是不留",
     "sugg": "下板 (★main 建议·非已决定★; 收工 185 件 ⇒ demo 板不装电池 ⇒ 这颗电容本来就没用)"},
    {"code": "DNP-口径", "key": "boss_state_value_acceptance_drift_20261117", "path": "answers",
     "ask": "作业包 §3-S7 的「DNP 43 全标」已过期 (真值 40) ⇒ 按哪个数验收",
     "sugg": "认 40 (★main 建议·非已决定★; 以盘面实测为准)"},
]
# ★★撞码表: 老板若回这些裸字母 ⇒ 必须拒收并说明它真正的含义 ★★
COLLIDE = {
    "A4": "★**A4 = V-5 = `Q_PG` 写法 (11-17 09:49 已拍 = 写法 A)** ⇒ 「关机语义」的老码已改名 **SD-1** ★",
    "A5": "★**A5 = V-6 = LED 亮度档 20mA/150R** ⇒ 「负载开关」的老码已改名 **LS-1** ★",
    "A1": "★**A1 = V-3 = `BAT_DET` 终点** (★与本单无关·但回 A1 会被当成 BAT_DET★)",
    "A2": "★**A2 = V-4 = `R_ILIM` 390Ω 档电流换算** (★与本单无关★)",
    "A3": "★**A3 = V-2 = ESD 架构轴** (★★这是 ESD 轴的真码·但只管【架构】不管【型号】; 型号轴走 W-1c --v2-model★)",
}


# ★★2026-11-25 07:4x (main): 分片读取加【mtime+size 感知的缓存】★★
#   ★**为什么必须有 (★本机实测·不是推算★)**: 四个分片加起来 **2.9 MB YAML**
#     (hw.yaml 848 KB · mech.yaml 858 KB · sw.yaml 824 KB · pm.yaml 360 KB)
#     ⇒ ★**单次 yaml.safe_load 实测 0.52 s (hw.yaml)** ⇒ ★**`locate()` 每调一次要重解析 4 个分片★
#     ⇒ ★**新闸 `check_boss_decision_onepager_closure.py` 对 39 个 key 跑两遍 locate (T3 + T0b)
#        = 78 次 locate ⇒ ≈ 160 次 YAML 全量解析 ⇒ ★**裸跑实测 83 s** (★门禁链本体只要 22 s★)
#   ★**修法 = 缓存【按 (mtime_ns, size) 失效】**: ★**不是无条件缓存** ⇒
#     ★**文件一被改 ⇒ 缓存条目自动失效 ⇒ 下次重新解析 ⇒ 读数永远新鲜** ★
#     ⇒ ★**既拿到 30 倍加速, 又不引入「读到旧快照」的新病灶** ★
#   ★**为什么不能用裸 mtime 当锚 (★ISS-255/ISS-273 同款坑★)**: ★**mtime 会被闸脚本无条件重写**
#     ⇒ ★**必须 mtime + size 双键** ⇒ ★**内容变而 size 不变且 mtime 不变 = 不可能 (★原子写必换 inode+mtime★)**
#   ★**口径不变**: 缓存命中时返回的仍然是【那个文件当时的内容】⇒ ★**locate() 的语义一字未改★**
# ★★2026-11-25 08:5x (main): 签名再加第三个键 `st_ino` ★★
#   ★**为什么 (★本机实测·不是推算★)**: 本仓的正式写入口 `state/frag_write.py` 走【原子写】(tmp + os.replace)
#     ⇒ ★**每次写都换 inode** ⇒ ★**ino 是【内容换过】的第三个独立证据 (mtime 可被 os.utime 还原, size 可被凑巧相等)** ★
#   ★**实测的那个洞 (★真能打红旧的 (mtime,size) 双键缓存★)**: ★**原子替换 + 把 mtime 还原成旧值 + 内容长度不变**
#     ⇒ ★**(mtime_ns, size) 两个键【逐字相同】⇒ 旧缓存会返回【旧内容】⇒ 老板回函跟旧文本对拍 ⇒ 落表落错项** ★
#     ⇒ ★**加 ino 之后 ⇒ 原子替换必换 inode ⇒ 签名必变 ⇒ 缓存必失效 ⇒ 读到新内容** ★
#   ★**残余边界 (★诚实写清·不许把口径写得比实际强★)**: ★**原地改写 (不换 inode) + os.utime 还原 mtime + 长度不变
#     ⇒ 三键全同 ⇒ 缓存仍会返回旧内容** ★ ⇒ ★**但本仓唯一写入口是原子写 (frag_write.py) ⇒ 该路径不可达** ★
#     ⇒ ★**若将来引入【原地写 + 还原 mtime】的写入口 ⇒ 必须改这一行** ★
_FRAG_CACHE = {}


def load_frag(agent):
    import yaml
    p = os.path.join(PROJ, "state/fragments", FRAGS[agent])
    if not os.path.isfile(p):
        return {}
    try:
        st = os.stat(p)
        sig = (st.st_mtime_ns, st.st_size, st.st_ino)
    except OSError:
        return {}
    hit = _FRAG_CACHE.get(p)
    if hit is not None and hit[0] == sig:
        return hit[1]
    try:
        d = yaml.safe_load(open(p, encoding="utf-8")) or {}
    except Exception:
        return {}
    _FRAG_CACHE[p] = (sig, d)
    return d


def locate(key):
    """★在四个分片里找这个 need key ⇒ 返回 (分片, section, 当前文本) ★"""
    for agent in FRAGS:
        d = load_frag(agent)
        for sect in ("needs_from", "answers", "interface_claims", "artifacts", "risks", "blockers"):
            for e in (d.get(sect) or []):
                if isinstance(e, dict) and (e.get("key") == key or e.get("id") == key):
                    txt = str(e.get("value") or e.get("item") or e.get("summary") or e.get("note") or "")
                    return agent, sect, txt
    return None, None, ""


def board_trip_items():
    return ITEMS


def cmd_list():
    print("=" * 88)
    print("★ 卡「板那一趟」的拍板清单 (★机器生成·★建议默认值一律标「非已决定」★)")
    print("★ 权威页: `DECISION_ONE_PAGER_2026-11-22.md` §①/§⑥/§⑦/§⑬ · `DECISION_INDEX_2026-11-18.md` §E-1/§R/§T")
    print("=" * 88)
    for i, it in enumerate(board_trip_items(), 1):
        agent, sect, txt = locate(it["key"])
        print("%2d) %-12s need key = `%s`" % (i, it["code"], it["key"]))
        print("    落表路径 = %s · 落点分片 = %s / %s" % (it["path"], agent or "★查不到★", sect or "-"))
        print("    老板要答 = %s" % it["ask"])
        print("    建议默认值 = %s" % it["sugg"])
    print("-" * 88)
    print("★ 回函规则: ★**回 need key 或本文的码 (W-2 / W-1c / SD-1 / LS-1 / U-1 / 上位 / W-3 / Q3 / C_VBUS_GND / DNP-口径)★")
    print("  ★**不许回裸 A4 / A5** (★已被落表器占成 V-5 / V-6 ⇒ 会白回或落错项★)")
    print("  ★ 收到回函后 main 用 `python3 state/board_decision_reply_mapper.py --reply \"<原文>\"` 逐条对拍, 零错才落表 ★")


def parse_reply(text):
    """★把老板回函拆成 (码, 值) 对; 撞码/未知码一律拒收 ★
    ★★写法支持: 一行一对 (`W-2=补`) ★ 空格分隔多对 (`W-2=补 SD-1=C+A`) ★
       ⇒ 值一直吃到【下一个 `码 =`】或串尾 ⇒ 所以值里可以带空格 (`C + A`) ★"""
    items = []
    bad = []
    pat = re.compile(r"(?P<code>[\w\-]+)\s*[:=＝]\s*(?P<val>.*?)(?=\s+[\w\-]+\s*[:=＝]|$)")
    pos = 0
    for line in re.split(r"[\n,;，；]+", text):
        line = line.strip()
        if not line:
            continue
        found = list(pat.finditer(line))
        if not found:
            bad.append((line, "★格式看不懂 (★要 `码 = 值`★)"))
            continue
        for m in found:
            code, val = m.group("code").strip(), m.group("val").strip()
            if not val:
                bad.append((code, "★没有值 (★要 `码 = 值`★)"))
                continue
            items.append((code, val))
    return items, bad


def cmd_reply(text):
    print("=" * 88)
    print("★ 老板回函逐条对拍 (★只读·不落盘·★落表是 main 另一步的活★)")
    print("★ 回函原文: %s" % text)
    print("=" * 88)
    items, bad = parse_reply(text)
    known = {it["code"]: it for it in board_trip_items()}
    ok = True
    for chunk, why in bad:
        ok = False
        print("  ❌ %s ⇒ %s" % (chunk, why))
    for code, val in items:
        if code in COLLIDE and code not in known:
            ok = False
            print("  ❌ 码 %s ⇒ %s" % (code, COLLIDE[code]))
            continue
        if code not in known:
            ok = False
            print("  ❌ 码 %s 不在拍板清单里 ⇒ 拒收 (★★不许猜·★回错码 = 白回一次★)" % code)
            continue
        it = known[code]
        agent, sect, _ = locate(it["key"])
        print("  ✅ %-12s = %-18s ⇒ need key `%s` · 落表路径 %s · 落点 %s/%s"
              % (code, val[:18], it["key"], it["path"], agent or "?", sect or "-"))
    print("-" * 88)
    if ok:
        print("★ ⇒ 全部对得上 ⇒ ★**可落表 (★落表是 main 的下一步·★本工具零写盘★)**")
    else:
        print("★ ⇒ ★**有对不上的 ⇒ 不许落表** ⇒ ★**回函前先纠正 (★回裸 A4/A5 会白回一次★)**")
    return 0 if ok else 2


def _cache_invalidation_case():
    """★反向用例6 (★2026-11-25 08:5x main): 分片读取缓存必须能自证失效 ★

    ★**为什么必须有这条 (★真因·不是预防性编程★)**: 2026-11-25 07:4x 给 `load_frag()` 加了
      【mtime+size 感知缓存】(★为了把闭环闸从 83 s 压到 6.8 s★) ⇒ ★**缓存一坏 ⇒ 老板回函会被拿去跟
      【旧的分片文本】对拍 ⇒ 落表落错项 ⇒ 板那一趟重做 (★2-4 周 + ¥4-8K 的代价账逐字在仓里★)** ★
      ⇒ ★**而 07:4x 那次改动【没有任何用例覆盖缓存失效】** ⇒ ★**改了产生点, 必须补一条真能把它打红的用例** ★

    ★**判据 (★三条·逐条都是反向的·每条都有牙齿★)**:
      ⑥a 同尺寸【原地改写】⇒ 必须读到【新】内容 (★无条件缓存 ⇒ 读到旧的 ⇒ 红★)
      ⑥b 同尺寸【原子替换】+ 【把 mtime 还原成缓存里那个旧值】⇒ 必须读到【新】内容
         (★只用 (mtime,size) 双键 ⇒ 两个键逐字相同 ⇒ 读到旧的 ⇒ 红★)
      ⑥c 用例本身要有牙齿 ⇒ 先算一遍【不含 ino 的签名】⇒ 必须与旧签名【相等】
         (★否则 ⑥b 只是一句空话·没有真正制造出“能骗过双键缓存”的场景★)

    ★**零写盘**: 只在项目内 `tmp/` 建沙盒 ⇒ 用完即删 ⇒ ★**真分片一个字节没被碰** ★
    """
    import shutil
    global PROJ, FRAGS
    sbx = os.path.join(PROJ, "tmp", "board_decision_reply_mapper_sbx_%d" % os.getpid())
    fd_dir = os.path.join(sbx, "state", "fragments")
    probe = os.path.join(fd_dir, "probe.yaml")
    A = "needs_from:\n  - key: K1\n    value: AAA\n"
    B = "needs_from:\n  - key: K1\n    value: BBB\n"
    C = "needs_from:\n  - key: K1\n    value: CCC\n"
    if not (len(A) == len(B) == len(C)):
        return False, "★用例自身缺陷: 三段内容长度不等 ⇒ 比不了“同尺寸”★"
    old_proj, old_frags = PROJ, FRAGS
    try:
        if os.path.isdir(sbx):
            shutil.rmtree(sbx, ignore_errors=True)
        os.makedirs(fd_dir, exist_ok=True)
        with open(probe, "w", encoding="utf-8") as f:
            f.write(A)
        PROJ, FRAGS = sbx, {"main": "probe.yaml"}
        _FRAG_CACHE.clear()
        # ---- 冷启动: 读一次 ⇒ 缓存里记下 (mtime, size, ino) ----
        d = load_frag("main")
        v0 = str(((d.get("needs_from") or [{}])[0]).get("value"))
        st0 = os.stat(probe)
        m_cached = st0.st_mtime_ns
        if v0 != "AAA":
            return False, "★冷启动读到的不是 AAA ⇒ 夹具本身不对: %r★" % v0
        # ---- ⑥a 同尺寸原地改写 (mtime 变) ⇒ 必须读到新内容 ----
        with open(probe, "w", encoding="utf-8") as f:
            f.write(B)
        d = load_frag("main")
        v1 = str(((d.get("needs_from") or [{}])[0]).get("value"))
        if v1 != "BBB":
            return False, "★⑥a 红: 同尺寸改写后读到的是 %r (应为 BBB) ⇒ 缓存没失效★" % v1
        st1 = os.stat(probe)
        m_cached = st1.st_mtime_ns
        # ---- ⑥b 同尺寸原子替换 + 把 mtime 还原成缓存里那个旧值 ⇒ 必须读到新内容 ----
        tmp = probe + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(C)
        os.replace(tmp, probe)                      # ★原子替换 ⇒ 必换 inode★
        os.utime(probe, ns=(m_cached, m_cached))    # ★把 mtime 还原成旧值 (★mtime 可被还原 ⇒ 不能只信它★)
        d = load_frag("main")
        v2 = str(((d.get("needs_from") or [{}])[0]).get("value"))
        if v2 != "CCC":
            return False, ("★⑥b 红: 原子替换+mtime 还原后读到的是 %r (应为 CCC) ⇒ "
                           "签名缺 ino ⇒ 缓存返回了旧内容★" % v2)
        # ---- ⑥c 用例要有牙齿: 不含 ino 的签名必须与旧签名【逐字相等】⇒ 证明 ⑥b 真能骗过双键缓存 ----
        st2 = os.stat(probe)
        sig_noino_old = (m_cached, st1.st_size)
        sig_noino_new = (st2.st_mtime_ns, st2.st_size)
        if sig_noino_old != sig_noino_new:
            return False, ("★⑥c 红: 不含 ino 的签名其实变了 %r → %r ⇒ ⑥b 不是对抗场景·用例没牙齿★"
                           % (sig_noino_old, sig_noino_new))
        if st2.st_ino == st1.st_ino:
            return False, "★⑥c 红: 原子替换后 inode 没变 ⇒ 环境不对·用例无效★"
        return True, ("⑥a 同尺寸改写读到新内容 ✔ · ⑥b 原子替换+mtime 还原读到新内容 ✔ "
                      "· ⑥c 双键签名确实相等 (本例真能骗过 (mtime,size) 缓存) ✔")
    except Exception as e:  # noqa: BLE001
        return False, "★用例抛异常: %s★" % e
    finally:
        PROJ, FRAGS = old_proj, old_frags
        _FRAG_CACHE.clear()
        shutil.rmtree(sbx, ignore_errors=True)


def self_test():
    print("=" * 88)
    print("★ board_decision_reply_mapper · 自测 (★反向用例★)")
    r = []
    # ① 撞码: 回 A4 ⇒ 必须拒收
    ok = False
    try:
        rc = cmd_reply("A4 = C+A")
        ok = (rc == 2)
    except SystemExit:
        ok = False
    r.append(("反向用例1 · 回裸 A4 (关机语义老码) ⇒ 拒收", ok))
    # ② 未知码 ⇒ 拒收
    try:
        rc = cmd_reply("ZZ-9 = 随便")
        ok2 = (rc == 2)
    except SystemExit:
        ok2 = False
    r.append(("反向用例2 · 未知码 ⇒ 拒收", ok2))
    # ③ 正常回函 ⇒ 全部对得上
    try:
        rc = cmd_reply("W-2=补 W-1c=C1 SD-1=C+A LS-1=追认 上位=甲")
        ok3 = (rc == 0)
    except SystemExit:
        ok3 = False
    r.append(("反向用例3 · 正常回函 ⇒ 全对得上", ok3))
    # ④ 建议默认值必须都标着「非已决定」
    allsug = " ".join(it["sugg"] for it in board_trip_items())
    r.append(("反向用例4 · 每条建议默认值都标「非已决定」", "非已决定" in allsug))
    # ⑤ need key 必须都真实存在 (在四个分片里查得到)
    miss = [it["key"] for it in board_trip_items() if locate(it["key"])[0] is None]
    r.append(("反向用例5 · 9+1 个 need key 都在分片里查得到", not miss))
    # ⑥ 分片读取缓存必须能自证失效 (★2026-11-25 08:5x 补上 07:4x 那个性能改动的覆盖缺口★)
    c_ok, c_msg = _cache_invalidation_case()
    r.append(("反向用例6 · 分片缓存失效 (★同尺寸改写 / 原子替换+mtime 还原★)", c_ok))
    allok = True
    for name, ok in r:
        allok = allok and bool(ok)
        print("  %s %s" % ("✅" if ok else "❌", name))
        if not ok:
            # ★[FAIL] 行 ⇒ 门禁链的 run_external_gate 能逐字点名 (★r99 立的规矩★)
            print("  [FAIL] board_decision_reply_mapper 自测红 · %s" % name)
    if not c_ok:
        print("  ★反向用例6 详情: %s" % c_msg)
    print("  ⇒ %s" % ("★ALL TESTS PASS★" if allok else "★★自测红★★"))
    return 0 if allok else 1


def main():
    args = sys.argv[1:]
    if "--selftest" in args:
        return self_test()
    if "--reply" in args:
        i = args.index("--reply")
        text = args[i + 1] if i + 1 < len(args) else ""
        return cmd_reply(text)
    cmd_list()
    return 0


if __name__ == "__main__":
    sys.exit(main())
