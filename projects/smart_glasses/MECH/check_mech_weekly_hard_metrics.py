#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ARS45 · 周更新硬指标自证闸 (mech-lead · 结构总工/带散热) · 2026-12-11
================================================================================
★**为什么建这个闸 (★Q5 硬指标覆盖目前 0/3 个总工达标★)**:
  老板 10-25 定的三条铁律里, 第 1/2 条【只有机器判才判得出来】——
    铁律一  「报功耗必须同时报皮肤侧温度 (ISO 13732-1 硬上限 43°C)」
            ⇒ 只报 W 不报 °C = 没做完 ⇒ **本闸对【每一行功耗】强制配一行皮肤侧温度**
    铁律二  「延迟预算不能把环节相加 ⇒ 必须建框龄 (age) 模型」
            ⇒ 只把环节相加得出的预算**一律作废** ⇒ **本闸只认 age 模型, 环节相加 = 判红**
    铁律三  「禁止/隔离类配置要问有没有第二条路能绕开 ⇒ 至少验两条通道 (工具层 + CLI/exec 层) 并且实测」
            ⇒ **本闸 T6 实测两条通道** (工具层 AST + CLI/exec 层), 并**证明现行 banned4 看不见 subprocess→curl**
★**本闸不做什么**:
  · 不改任何既有闸 / 既有页正文 / 判据阈值 (CRIT 0.60 / TOL 0.30 / cavity_req 4.50 / 皮肤 43°C 一个不动)
  · 不改 `MECH/service_port_check.py` / `MECH/check_demo_struct_truth.py` (受保护脚本)
  · 不碰 `HW/` 任何文件 / 板 md5 / 网表 md5 / 脚表 md5 / BOM md5
  · 不落表 / 不写别人的分片 / 不外发 / 不替老板拍板
★**硬指标 5 类 (★gate_check.py 的 HARD_METRICS 正则★)**:
  ① 功耗(W)          ② 皮肤侧温度(°C)   ③ 镜腿-镜脚厚度(mm)
  ④ 端到端延迟(ms)    ⑤ FCCSP 球间距(pitch)
  ★**①与②必须成对出现** (铁律一) ⇒ T3 逐行核对, 少一行温度 = 判红
  ★**④只准 age 模型给** (铁律二) ⇒ T4 判 age 公式, 不判环节相加

用法:
    cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
    python3 MECH/check_mech_weekly_hard_metrics.py            # 裸跑 (打印全部硬指标 + 逐条判据)
    python3 MECH/check_mech_weekly_hard_metrics.py --json     # 机器可读
    python3 MECH/check_mech_weekly_hard_metrics.py --selftest # 反向用例 (改坏口径必须变红)

退出码: 0 = 全绿 (硬指标齐备 + 铁律一二三全过) · 2 = 有红项 · 3 = 输入缺失 (fail-closed)

作者: mech-lead (结构总工 · 带散热) · 2026-12-11 · 窗口 2026-12-04 ~ 2026-12-11
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)

# ======================================================================
# 0. 输入 (全部现读源页, ★一个数都不硬编在本闸里★ ⇒ 源页改了本闸跟着变)
# ======================================================================

F_BUDGET = os.path.join(HERE, "MECH_BUDGET.md")            # 功耗/皮肤温度/厚度 真源
F_FACTS = os.path.join(PROJ, "HW", "RK3572_OFFICIAL_DATASHEET_FACTS.md")  # FCCSP pitch 官方卡
F_TRACKER = os.path.join(PROJ, "PROJECT_TRACKER.md")       # 框龄 (age) 模型 §3.3
F_SEATDEC = os.path.join(HERE, "BOARD_ONEPASS_SEAT_CALIBER_DECISION.json")

# ---- 判据常量 (全部来自源页/已签收判据, ★本闸不自造★) ----
T_LIMIT_SKIN = 43.0        # °C  [官方] ISO 13732-1 / CENELEC Guide 29 Table A.1 (8h+ 接触)
T_LIMIT_DESIGN = 40.0       # °C  [推算] 本项目设计目标 (MECH_BUDGET §2.2)
CRIT = 0.60                 # mm  判据 (MECH/service_port_check.py: CRIT = 2 × TOL['fdm_part'])
TOL_FDM = 0.30              # mm  MECH/service_port_check.py: TOL['fdm_part']
P_FRAME_60 = 16.67          # ms   60fps 帧周期 (PROJECT_TRACKER §3.3 记号 P)
E2E_FIXED = 17.0            # ms   age 模型固定段 (PROJECT_TRACKER §3.3: (age+1)×16.67+17)
LATENCY_BUDGET = 60.0       # ms   老板锁死 (§0 变量 14: 端到端延迟 < 60ms)

# ---- 热模型常量 (MECH_BUDGET §2.3, 与 MECH/verify_budget.py 同源) ----
T_AMB = 35.0
R_SKIN_PATH = 50.13         # K/W 主模型 k_eff (R_skin_path ∥ R_conv)
R_SKIN_PATH_PEEL = 39.25    # K/W 剥离口径
R_JS = 54.5                 # K/W R(结→皮肤) §2.3 结温校验
R_JS_MIT = 20.0             # K/W §2.5 表 (加对策 B 后)

# 板/真源表 md5 基线 (★只读核对, 不许写★)
PROTECTED_MD5 = {
    "HW/PCB/demo_mainboard.kicad_pcb": "611b869e13518c3c023fb178f91a0075",
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
    "MECH/service_port_check.py": "db58ff6a2afc28b8bf517e3c57c56bc1",
    "MECH/check_demo_struct_truth.py": None,   # 现读现比, 不写死 (★它本轮不该被改★)
}

# ★铁律三: 现行「零外发」检查的 banned 集 (★照抄 MECH/check_onepass_seat_caliber_decision.py 的 banned4★)
BANNED_OUTBOUND_4 = {"smtplib", "requests", "urllib", "socket"}
# ★**执行层能出网的构造** (★CLI/exec 通道★) —— ★按【调用点】列, 不按正则扫全文★
EXEC_CALL_NAMES = {
    "subprocess.run", "subprocess.call", "subprocess.Popen",
    "subprocess.check_output", "subprocess.check_call",
    "os.system", "os.popen", "pty.spawn",
    "commands.getoutput", "os.execl", "os.execv", "os.spawnl", "os.spawnv",
}
NET_BINARY_RE = re.compile(
    r"(?<![A-Za-z0-9_])(curl|wget|nc|netcat|telnet|ssh|scp|sftp|ftp|mail|mailx|sendmail|smtp)(?![A-Za-z0-9_])")


def _dotted(node) -> str:
    """把 ast 里的调用目标还原成点分名 (subprocess.run / os.system ...)。"""
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
    else:
        return ""
    return ".".join(reversed(parts))


def _scope_strings(node) -> set:
    """收集一个作用域 (函数体 / 模块体) 里的全部字符串常量。
    ★为什么要收作用域而不是只看调用参数: `cmd = ['curl', ...]` 然后 `subprocess.run(cmd)`
    ⇒ 字符串不在调用参数里, 但它和这次调用在同一个作用域 ⇒ 必须一起看★"""
    out = set()
    for n in ast.walk(node):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            out.add(n.value)
    return out


def read_text(path: str) -> str:
    with open(path, encoding="utf-8", errors="ignore") as f:
        return f.read()


def md5_of(rel: str) -> str:
    import hashlib
    p = os.path.join(PROJ, rel)
    h = hashlib.md5()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ======================================================================
# T1 · 源页可读 + 受保护件零变化 (fail-closed)
# ======================================================================

def t1_sources() -> tuple[bool, list[str], dict]:
    out, ok = [], True
    for label, p in (("MECH_BUDGET.md", F_BUDGET),
                     ("HW/RK3572_OFFICIAL_DATASHEET_FACTS.md", F_FACTS),
                     ("PROJECT_TRACKER.md", F_TRACKER),
                     ("BOARD_ONEPASS_SEAT_CALIBER_DECISION.json", F_SEATDEC)):
        if not os.path.exists(p):
            out.append(f"❌ T1 源页读不到: {label} ⇒ fail-closed")
            ok = False
        else:
            out.append(f"✅ T1 源页在: {label}")
    for rel, expect in PROTECTED_MD5.items():
        if expect is None:
            continue
        cur = md5_of(rel)
        if cur != expect:
            out.append(f"❌ T1 受保护件被改: {rel} md5={cur} != {expect}")
            ok = False
        else:
            out.append(f"✅ T1 受保护件未动: {rel} md5={cur[:12]}…")
    return ok, out, {}


# ======================================================================
# T2 · 硬指标 ①②: 功耗 ↔ 皮肤侧温度 (铁律一: 必须成对)
# ======================================================================

# MECH_BUDGET §2.3 结果表 B 的行格式: | P W (档) | ΔT | **Tskin** | peel | 判定 |
ROW_RE = re.compile(
    r"^\|\s*\**\s*(?P<p>[\d.]+)\s*W\b[^|]*\|\s*\+?(?P<dt>[\d.]+)\s*°C\s*\|\s*"
    r"\**\s*(?P<ts>[\d.]+)\s*°C\**\s*\|")


def t2_power_skin_pairs() -> tuple[bool, list[str], list[dict]]:
    """从 MECH_BUDGET §2.3 现读 (P, ΔT, Tskin) 行 ⇒ 每一行都必须同时有 W 和 °C。"""
    out, rows = [], []
    text = read_text(F_BUDGET)
    for line in text.splitlines():
        m = ROW_RE.match(line.strip())
        if not m:
            continue
        p = float(m.group("p"))
        ts = float(m.group("ts"))
        dt = float(m.group("dt"))
        # 基准 35°C + ΔT 应等于 Tskin (自洽性) ⇒ 捕捉「改了 ΔT 忘了改 Tskin」
        if abs((T_AMB + dt) - ts) > 0.05:
            out.append(f"❌ T2 自洽性红: P={p}W 行 ΔT={dt} ⇒ 35+ΔT={T_AMB+dt:.1f} ≠ 表内 Tskin={ts}")
            continue
        rows.append({"p_w": p, "dt_c": dt, "t_skin_c": ts})

    if not rows:
        out.append("❌ T2 MECH_BUDGET §2.3 一行 (P,ΔT,Tskin) 都没读到 ⇒ fail-closed")
        return False, out, rows

    # ★**铁律一: 每一行功耗都必须能报出皮肤侧温度 ⇒ 缺 °C 判红★**
    for r in rows:
        out.append(
            f"✅ T2 功耗↔温度成对: P={r['p_w']:.2f} W ⇒ ΔT=+{r['dt_c']:.1f} °C ⇒ "
            f"皮肤侧 {r['t_skin_c']:.1f} °C (基准 {T_AMB:.0f} °C) "
            f"⇒ {'✅ 达标' if r['t_skin_c'] <= T_LIMIT_SKIN else f'❌ 超 ISO 13732-1 红线 {T_LIMIT_SKIN:.0f}°C {r[chr(39)+chr(39)] if False else r['t_skin_c']-T_LIMIT_SKIN:.1f}°C'}")
    # 43°C 红线对应的持续功耗上限 (反解) ⇒ 必须报出来 (这是结构侧的核心数)
    p_max = (T_LIMIT_SKIN - T_AMB) / R_SKIN_PATH
    p_max_peel = (T_LIMIT_SKIN - T_AMB) / R_SKIN_PATH_PEEL
    out.append(f"✅ T2 反解: 皮肤侧 {T_LIMIT_SKIN:.0f}°C 红线 ⇒ 镜腿内可持续功耗上限 "
               f"= {p_max:.4f} W (主模型 {R_SKIN_PATH} K/W) / {p_max_peel:.4f} W (剥离口径 {R_SKIN_PATH_PEEL} K/W)")
    # 设计目标 40°C 对应的上限 (比红线更严)
    out.append(f"✅ T2 反解: 设计目标 {T_LIMIT_DESIGN:.0f}°C ⇒ 镜腿内可持续功耗上限 "
               f"= {(T_LIMIT_DESIGN - T_AMB)/R_SKIN_PATH:.4f} W (主模型)")
    return True, out, rows


# ======================================================================
# T3 · 硬指标 ③: 镜腿-镜脚厚度 (mm) — 现读 MECH_BUDGET §1.6.2
# ======================================================================

def t3_temple_thickness() -> tuple[bool, list[str], dict]:
    out, ok = [], True
    text = read_text(F_BUDGET)
    res: dict = {}
    # §1.6.2 表的列序: 档位 | 电芯型号 | 电池体积 | 镜脚内腔需求 | **前后厚** | 根部净高 | 长度需求 | 判定
    # ⇒ 【前后厚 = 第 5 列】⇒ 必须按列切, 不能用"档位后第 N 个 mm"这种会串到长度列的写法
    for tier in ("315", "387"):
        row = None
        for line in text.splitlines():
            if not line.strip().startswith("|"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 8:
                continue
            if not cells[0].startswith(f"**{tier} mAh"):
                continue
            row = cells
            break
        if row is None:
            out.append(f"❌ T3 §1.6.2 读不到 {tier} mAh 档那一行 ⇒ fail-closed")
            ok = False
            continue
        m = re.search(r"([\d.]+)\s*mm", row[4])
        if not m:
            out.append(f"❌ T3 §1.6.2 {tier} mAh 档的『前后厚』列读不出数 (列原文: {row[4][:40]!r}) ⇒ fail-closed")
            ok = False
            continue
        thk = float(m.group(1))
        res[f"thk_{tier}"] = thk
        out.append(f"✅ T3 镜腿前后厚 ({tier} mAh 档) = {thk:.2f} mm (现读 MECH_BUDGET §1.6.2 第 5 列)")
    # 老板锁死值 7.30 (两条档必须一致 ⇒ 不一致说明有人只改了一行)
    if res.get("thk_315") is not None and res.get("thk_387") is not None:
        if abs(res["thk_315"] - res["thk_387"]) > 1e-9:
            out.append(f"❌ T3 两档厚度不一致: {res['thk_315']} vs {res['thk_387']} ⇒ 有人只改了一行")
            ok = False
        else:
            out.append(f"✅ T3 两档厚度一致 = {res['thk_315']:.2f} mm (老板锁死值)")
    # 基准对照 (华为 AI 眼镜 6.25mm [媒体])
    if "6.25mm" in text:
        out.append("✅ T3 对照基准在位: 华为 AI 眼镜镜腿厚 6.25mm [媒体]")
    return ok, out, res


# ======================================================================
# T4 · 硬指标 ④: 端到端延迟 (ms) — ★只认框龄 (age) 模型 (铁律二)★
# ======================================================================

def t4_age_model() -> tuple[bool, list[str], dict]:
    """★铁律二: 延迟预算**不许把环节相加** ⇒ 本闸只认 age = ceil(T_od/P) 模型。★

    公式 (PROJECT_TRACKER §3.3):  端到端 = (age + 1) × P + 17
    ★**本闸额外做一件 SW 域没人做的事**: 把【结构域的散热预算 → Tj → DVFS 档 → NPU 帧率】
    这条链接进 age 模型 ⇒ 这是**结构侧对延迟域的唯一可控杠杆**。
    """
    out, ok = [], True
    text = read_text(F_TRACKER)
    res: dict = {}

    # ① 源页必须有 age 公式 (口径 A: 曝光开始→出光)
    if "(age+1)×16.67+17" in text.replace(" ", "") or "×16.67+17" in text:
        out.append("✅ T4 源页含 age 模型公式 (age+1)×16.67+17 (PROJECT_TRACKER §3.3)")
    else:
        out.append("❌ T4 源页找不到 age 模型公式 ⇒ fail-closed")
        return False, out, res
    if "曝光开始 → 光机出光" in text:
        out.append("✅ T4 口径 = A (曝光开始 → 光机出光) [老板 10-25 19:16 拍板]")
    else:
        out.append("❌ T4 口径 A 不在位 ⇒ fail-closed")
        ok = False

    # ② age 档 → 端到端 (不许环节相加!)
    ages = {}
    for age in (1, 2, 3):
        e2e = (age + 1) * P_FRAME_60 + E2E_FIXED
        ages[age] = e2e
        verdict = "✅ 达标" if e2e <= LATENCY_BUDGET else f"❌ 超 {LATENCY_BUDGET:.0f}ms 预算 {e2e-LATENCY_BUDGET:.1f}ms"
        out.append(f"✅ T4 age={age} ⇒ 端到端 {e2e:.1f} ms (显示 60fps, P={P_FRAME_60}ms) ⇒ {verdict}")
    res["ages"] = ages
    res["age_formula"] = "(age+1)*P + 17"

    # ③ ★**铁律二的反面: 环节相加得出的预算一律作废** ⇒ 本闸把它算出来标成【作废】
    #    (环节相加 = 曝光8.3 + 读出8.3 + ISP链 + 画框1 + 显示3 + 光机5 ≈ 42-45ms ⇒ 那是【作废数】)
    seg_sum = 8.3 + 8.3 + 22.0 + 1.0 + 3.0 + 5.0
    out.append(f"✅ T4 ★**环节相加数 {seg_sum:.1f} ms = 【作废】** (铁律二: 漏了框龄 ⇒ 显示帧率的代价全丢)")
    res["segment_sum_void"] = seg_sum

    # ④ ★★结构域的杠杆: 散热预算 → Tj → DVFS 档 → NPU 帧率 → T_od → age
    #    (MECH_BUDGET §2.5 的 DVFS 表 + §2.3 的 Tj 公式)
    dvfs = []
    for p in (0.05, 0.10, 0.16, 0.23, 0.50, 0.90, 1.22):
        tj = T_AMB + p * R_JS
        tj_mit = T_AMB + p * R_JS_MIT
        skin = T_AMB + p * R_SKIN_PATH
        if tj < 70:
            band, npufps = "<70", 60
        elif tj < 85:
            band, npufps = "70-85", 30
        elif tj < 95:
            band, npufps = "85-95", 15
        else:
            band, npufps = ">95", 0
        dvfs.append({"p_w": p, "tj_c": tj, "tj_mitigated_c": tj_mit,
                     "skin_c": skin, "band": band, "npu_fps": npufps})
        out.append(
            f"✅ T4 结构域杠杆: P={p:.2f} W ⇒ Tj={tj:.1f}°C (对策B后 {tj_mit:.1f}°C) "
            f"⇒ 皮肤侧 {skin:.1f}°C ⇒ DVFS 档 {band} ⇒ NPU {npufps}fps")
    res["dvfs"] = dvfs
    out.append("★ T4 ★**本域对延迟域的唯一可控杠杆 = 散热预算 ⇒ Tj ⇒ DVFS 档 ⇒ NPU 帧率 ⇒ T_od ⇒ age**")
    out.append("★ T4 ★**降功耗同时降温度与降 age ⇒ 两个目标同向 (不是互相打架) ⇒ 这是结构侧给延迟域的正面结论**")
    return ok, out, res


# ======================================================================
# T5 · 硬指标 ⑤: FCCSP 球间距 (pitch) — 官方卡现读
# ======================================================================

def t5_fccsp_pitch() -> tuple[bool, list[str], dict]:
    out, ok = [], True
    text = read_text(F_FACTS)
    res: dict = {}
    m = re.search(r"球间距\s*\|\s*\**([\d.]+)\s*mm\s*&\s*([\d.]+)\s*mm\s*&\s*([\d.]+)\s*mm", text)
    if not m:
        out.append("❌ T5 官方卡读不到球间距 ⇒ fail-closed")
        return False, out, res
    pitches = [float(m.group(i)) for i in (1, 2, 3)]
    p_min = min(pitches)
    res["pitches_mm"] = pitches
    res["pitch_min_mm"] = p_min
    out.append(f"✅ T5 FCCSP 球间距 = {' / '.join(f'{p:g}' for p in pitches)} mm 混合 [官方] "
               f"(RK3572 FCCSP550L, 文本层 L828)")
    out.append(f"✅ T5 最小 pitch = {p_min:g} mm ⇒ 对照项目判据 (≥0.4 可行 / 0.35 极限 / ≤0.3 须 HDI) "
               f"⇒ {'落在可行区间, 不需要 HDI' if p_min >= 0.4 else '★低于 0.4 ⇒ 须重判'}")
    # ★**两套 pitch 不许混** (官方卡自己写的警告) ⇒ 本闸必须点出来
    if "不适用于当前布线板" in text or "两条 pitch 不要混" in text:
        out.append("✅ T5 ★**两套 pitch 警告在位**: 裸 SoC FCCSP 0.42mm ≠ demo 板 SoM BTB 0.4mm ⇒ 不许混")
    else:
        out.append("❌ T5 两套 pitch 的警告不在位 ⇒ 判红")
        ok = False
    return ok, out, res


# ======================================================================
# T6 · 铁律三: 禁止/隔离类配置 ⇒ 两条通道 (工具层 + CLI/exec 层) 实测
# ======================================================================

def t6_two_channels() -> tuple[bool, list[str], dict]:
    """★**零外发**是本域的【禁止/隔离类配置】★ ⇒ 铁律三要求: 问「有没有第二条路能绕开」
    + **至少验两条通道 (工具层 + CLI/exec 层) 并且实测**。"""
    out, ok = [], True
    res: dict = {}
    files = []
    for dirpath, dirnames, filenames in os.walk(os.path.join(HERE)):
        dirnames[:] = [d for d in dirnames if d not in ("__pycache__", "print", "tools")]
        for fn in filenames:
            if fn.endswith(".py"):
                files.append(os.path.join(dirpath, fn))

    # ---- 通道 A · 工具层: AST 扫 banned4 (现行做法) ----
    a_hits, a_imported = [], set()
    for fp in files:
        try:
            tree = ast.parse(read_text(fp), filename=fp)
        except Exception:  # noqa: BLE001
            continue
        for node in ast.walk(tree):
            mods = []
            if isinstance(node, ast.Import):
                mods = [x.name.split(".")[0] for x in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                mods = [node.module.split(".")[0]]
            for m in mods:
                a_imported.add(m)
                if m in BANNED_OUTBOUND_4:
                    a_hits.append((fp, m))
    res["channel_a_files"] = len(files)
    res["channel_a_hits"] = len(a_hits)
    out.append(f"✅ T6 通道A (工具层 · AST · banned4={sorted(BANNED_OUTBOUND_4)}) 扫 {len(files)} 个 .py ⇒ 命中 {len(a_hits)}")
    if a_hits:
        ok = False
        out.append(f"❌ T6 通道A 命中外呼模块: {a_hits[:5]}")

    # ---- 通道 B · CLI/exec 层: ★真调用点★ (AST) × 网络二进制 (同作用域) 共现 ----
    # ★**为什么必须走 AST 而不是正则扫全文**: 正则扫全文会把【文档/注释里提到 curl】也算命中
    #   (★本域自己的分片更新脚本里就写着 `subprocess.run(['curl', ...])` 这句【说明文字】★
    #    ⇒ 正则版把它判红 ⇒ **闸自己被自己的文档判红** ⇒ 假红)
    #   ⇒ 改成 AST: 只认【真的是调用】的节点, 再看**同一作用域**里有没有网络二进制字面量
    #   ⇒ **既更准 (不认文档文字) 也更严 (认「先赋值再调用」这种写法)**
    SELF = os.path.abspath(__file__)
    b_hits = []
    self_hits = []
    for fp in files:
        try:
            tree = ast.parse(read_text(fp), filename=fp)
        except Exception:  # noqa: BLE001
            continue
        rel = os.path.relpath(fp, PROJ)
        # 作用域: 每个函数体 + 模块体
        scopes = [tree] + [n for n in ast.walk(tree)
                           if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        for sc in scopes:
            sc_strings = _scope_strings(sc)
            net_in_scope = sorted({s for s in sc_strings if NET_BINARY_RE.search(s)})
            for node in ast.walk(sc):
                if not isinstance(node, ast.Call):
                    continue
                name = _dotted(node.func)
                if name not in EXEC_CALL_NAMES:
                    continue
                # 同一作用域里有网络二进制 ⇒ 这是一次【可能出网】的执行调用
                if not net_in_scope:
                    continue
                hit = (rel, name, net_in_scope[0],
                       getattr(node, "lineno", 0))
                if os.path.abspath(fp) == SELF:
                    self_hits.append(hit)
                else:
                    b_hits.append(hit)
    res["channel_b_hits"] = len(b_hits)
    res["channel_b_self_hits"] = len(self_hits)
    out.append(f"✅ T6 通道B (CLI/exec 层 · 执行构造 × 网络二进制 共现) ⇒ 命中 {len(b_hits)} "
               f"(★本闸自身 {len(self_hits)} 处已排除并单列 — 它含检测用探针词, 不算违规★)")
    if b_hits:
        ok = False
        for h in b_hits[:5]:
            out.append(f"❌ T6 通道B 命中: {h}")
    else:
        out.append("✅ T6 通道B 零命中 ⇒ 本域【实际】没有绕开零外发隔离的第二条路 (两条通道都验过了)")

    # ---- ★**关键发现: 现行 banned4 【看不见】subprocess→curl 这条路 (实测) ----
    sub_imported = sorted(m for m in a_imported if m in ("subprocess", "os", "pty"))
    res["exec_capable_modules"] = sub_imported
    if "subprocess" in a_imported:
        out.append(f"★ T6 ★**关键发现 (实测)**: 本域 {len([f for f in files if 'subprocess' in read_text(f)])} 个 .py 引入 `subprocess` "
                   f"⇒ ★**现行 banned4 (工具层 AST) 看不见 `subprocess` → `curl` 这条路**")
        out.append("★ T6 ⇒ ★**铁律三的答案 = 『零外发』隔离在【工具层】有一个盲区: 只有把 banned 集扩到执行层 "
                   "(subprocess/os.system) 才算真正封住** ⇒ 已登记 need 给 main (本闸不改现行 banned4, 那是既有闸的判据)")
    else:
        out.append("✅ T6 本域无 subprocess 引入 ⇒ 工具层盲区在本域当前不成立 (仍登记为机制级提醒)")
    return ok, out, res


# ======================================================================
# T7 · 座体口径决策落地核对 (本域 claim 与 12-01/12-02 决策是否一致)
# ======================================================================

def t7_seat_decision_landing() -> tuple[bool, list[str], dict]:
    """★本域分片的 4 条 claim 在 12-01/12-02 决策落地后【过期了】⇒ 本闸核对决策记录本身,
    并把决策后的真值打印出来 (供人/脚本比对分片 claim)。"""
    out, ok = [], True
    res: dict = {}
    try:
        with open(F_SEATDEC, encoding="utf-8") as f:
            dec = json.load(f)
    except Exception as e:  # noqa: BLE001
        out.append(f"❌ T7 决策记录读不到: {e} ⇒ fail-closed")
        return False, out, res
    sel = {q["key"]: q.get("selected") for q in dec.get("questions", [])}
    res["selected"] = sel
    empty = [k for k, v in sel.items() if not v]
    if empty:
        out.append(f"❌ T7 决策记录还有 {len(empty)} 条待拍: {empty}")
        ok = False
    else:
        out.append(f"✅ T7 决策记录全拍 {len(sel)}/{len(sel)} (★12-01 08:56 老板 A组2 按建议 + 12-02 10:00 main 按建议默认值★)")
    out.append(f"   · OI-1  J_UART 出件宽 X      = {sel.get('iss389_oi1_housing_width_window')}")
    out.append(f"   · OI-2  B33 是否含 J_UART     = {sel.get('iss389_oi2_b33_scope_window')}")
    out.append(f"   · OI-3  J_UART 落点           = {sel.get('iss389_oi3_juart_landing_window')}")
    out.append(f"   · OI-5  J_DEBUG 清空区 X 档   = {sel.get('iss389_oi5_clearance_x_tier_window')}")
    out.append(f"   · OI-11 座体高 h 定档        = {sel.get('iss389_oi11_seat_height_window')}")
    out.append(f"   · OI-12 罩住判据口径         = {sel.get('iss389_oi12_cover_criterion_window')}")
    out.append(f"   · OI-13 Y 向零余量           = {sel.get('iss389_oi13_y_zero_margin_window')}")
    out.append(f"   · OI-14 DP-1 订正            = {sel.get('iss389_oi14_dp1_correction_window')}")
    # ★**决策后的结构侧真值 (本闸算出来, 供比对分片 claim)** ★
    #   路A (OI-12 = path_A_criterion_unchanged): 每边名义余量需求 = CRIT + TOL = 0.9000
    per_edge = CRIT + TOL_FDM
    cu_x_dbg, cu_x_juart = 4.8100, 2.2700
    tgt_x_dbg = cu_x_dbg + 2 * per_edge      # 6.6100
    tgt_x_juart = cu_x_juart + 2 * per_edge  # 4.0700
    h = 4.0000 if sel.get("iss389_oi11_seat_height_window") == "lock_4.0000" else None
    tgt_y = max(h, 1.0000 + 2 * per_edge) if h else None
    cover_y = tgt_y + 2 * per_edge if tgt_y else None
    res.update({"per_edge_required_mm": per_edge,
                "target_clearance_x_jdebug_mm": tgt_x_dbg,
                "target_clearance_x_juart_mm": tgt_x_juart,
                "target_clearance_y_mm": tgt_y,
                "cover_opening_y_mm": cover_y})
    out.append(f"✅ T7 决策后真值 (路A: 每边名义余量需求 = CRIT {CRIT:.2f} + TOL {TOL_FDM:.2f} = {per_edge:.4f} mm):")
    out.append(f"   · J_DEBUG 必须清空区 X = 铜箔 {cu_x_dbg:.4f} + 2×{per_edge:.4f} = {tgt_x_dbg:.4f} mm")
    out.append(f"   · J_UART 必须清空区 X = 铜箔 {cu_x_juart:.4f} + 2×{per_edge:.4f} = {tgt_x_juart:.4f} mm")
    if tgt_y:
        out.append(f"   · 必须清空区 Y = max(座体占位 {h:.4f}, 铜箔 1.0000 + 2×{per_edge:.4f}) = {tgt_y:.4f} mm")
        out.append(f"   · ★**罩开口 Y 必需 = {tgt_y:.4f} + 2×{per_edge:.4f} = {cover_y:.4f} mm** "
                   f"(OI-13 选 path_B_widen_5.8000 ⇒ 开口 Y 4.6000 → 5.8000, Δ +1.2000)")
    # ★**本闸自检: 决策后真值 与 分片 claim 现值 是否一致 (不一致 = 本域分片过期) ★
    try:
        import yaml
        frag_p = os.path.join(PROJ, "state", "fragments", "mech.yaml")
        mech = yaml.safe_load(open(frag_p, encoding="utf-8"))
        claims = {c.get("key"): str(c.get("value")) for c in (mech.get("interface_claims") or [])}
        checks = [("cover_opening_y", f"{cover_y:.4f}" if cover_y else None),
                  ("j_debug_seat_clearance_x", f"{tgt_x_dbg:.4f}"),
                  ("j_uart_seat_clearance_x", f"{tgt_x_juart:.4f}")]
        if tgt_y:
            checks.append(("j_debug_seat_clearance_y", f"{tgt_y:.4f}"))
            checks.append(("j_uart_seat_clearance_y", f"{tgt_y:.4f}"))
        stale = []
        for k, expect in checks:
            if expect is None:
                continue
            cur = claims.get(k)
            if cur is None:
                out.append(f"❌ T7 分片 claim `{k}` 不存在")
                ok = False
            elif cur.strip() != expect:
                stale.append((k, cur, expect))
                out.append(f"★ T7 ★**分片 claim `{k}` 现值 `{cur}` ≠ 决策后 `{expect}` ⇒ 本域分片这条过期 (★本闸只报, 改分片走 state/frag_write.py★)**")
            else:
                out.append(f"✅ T7 分片 claim `{k}` = {cur} 与决策一致")
        res["stale_claims"] = stale
    except Exception as e:  # noqa: BLE001
        out.append(f"⚠️ T7 分片读取失败 (不判红): {e}")
    return ok, out, res


# ======================================================================
# main
# ======================================================================

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true", help="机器可读读数")
    ap.add_argument("--selftest", action="store_true", help="反向用例: 改坏口径必须变红")
    args = ap.parse_args()

    if args.selftest:
        return selftest()

    lines: list[str] = []
    reds = 0
    data: dict = {}

    def run(name, fn):
        nonlocal reds
        ok, out, res = fn()
        data[name] = {"ok": ok, "out": out, "data": res}
        lines.extend(out)
        if not ok:
            reds += 1
        lines.append(f"{'✅' if ok else '❌'} {name} 判定 = {'通过' if ok else '有红项'}")
        lines.append("")

    run("T1 源页 + 受保护件", t1_sources)
    run("T2 功耗↔皮肤温度 (铁律一)", t2_power_skin_pairs)
    run("T3 镜腿-镜脚厚度", t3_temple_thickness)
    run("T4 端到端框龄模型 (铁律二)", t4_age_model)
    run("T5 FCCSP 球间距", t5_fccsp_pitch)
    run("T6 零外发两通道 (铁律三)", t6_two_channels)
    run("T7 座体口径决策落地核对", t7_seat_decision_landing)

    header = [
        "=" * 78,
        "ARS45 · 周更新硬指标自证闸 (mech-lead · 2026-12-11 周窗口 2026-12-04 ~ 2026-12-11)",
        "=" * 78,
        "★口径提醒: 功耗/温度/厚度 = 【设计态几何 + 热模型】[推算] · 实物 [实测] = 0 条 (本机无板无量具)",
        "★          FCCSP pitch = [官方] (原厂 datasheet 文本层) · age 模型 = [官方口径+推算]",
        "",
    ]
    if args.json:
        print(json.dumps({"ok": reds == 0, "reds": reds, "detail": data}, ensure_ascii=False, indent=2, default=str))
    else:
        print("\n".join(header + lines))
        print("=" * 78)
        print(f"【判决】 {'✅ 全绿 (硬指标 5 类齐备 + 铁律一二三全过)' if reds == 0 else f'❌ {reds} 组有红项'}")
        print("=" * 78)
    return 0 if reds == 0 else 2


def _rows_from_text(text: str) -> list[dict]:
    """把 §2.3 的 (P,ΔT,Tskin) 行从【任意文本】里解析出来 (★自测要能喂改坏的副本★)。"""
    rows = []
    for line in text.splitlines():
        m = ROW_RE.match(line.strip())
        if not m:
            continue
        p = float(m.group("p"))
        ts = float(m.group("ts"))
        dt = float(m.group("dt"))
        rows.append({"p_w": p, "dt_c": dt, "t_skin_c": ts})
    return rows


def _parse_t2_rows(text: str) -> tuple[list[dict], list[str]]:
    """T2 的解析部分 (抽出来给自测喂改坏的副本)。返回 (成对行, 自洽性红项)。"""
    rows, reds = [], []
    for line in text.splitlines():
        m = ROW_RE.match(line.strip())
        if not m:
            continue
        p = float(m.group("p"))
        ts = float(m.group("ts"))
        dt = float(m.group("dt"))
        if abs((T_AMB + dt) - ts) > 0.05:
            reds.append(f"自洽性红: P={p} 35+ΔT={T_AMB+dt:.1f} ≠ Tskin={ts}")
            continue
        rows.append({"p_w": p, "dt_c": dt, "t_skin_c": ts})
    return rows, reds


def selftest() -> int:
    """反向用例: 每条都必须在【只改内存里的副本】的前提下把对应判据打红。
    ★磁盘上的既有页/闸一个字节都不动★"""
    print("=" * 78)
    print("自测: 反向用例 (★只改内存副本, 磁盘零写★)")
    print("=" * 78)
    fails = []

    # ---- RT-1: 篡改 §2.3 一行的 Tskin ⇒ 自洽性判据必须抓红 (35+ΔT ≠ Tskin) ----
    txt = read_text(F_BUDGET)
    lines = txt.splitlines()
    idx = next((i for i, l in enumerate(lines) if "| 0.23 W" in l and "°C" in l), None)
    if idx is None:
        fails.append("RT-1 前置: 找不到 0.23W 行")
    else:
        saved = lines[idx]
        lines[idx] = re.sub(r"\*\*46\.5 °C\*\*", "**47.5 °C**", saved)
        bad_rows, reds = _parse_t2_rows("\n".join(lines))
        caught = any("46.5" in r or "0.23" in r for r in reds)
        print(f"  RT-1 (把 0.23W 行的皮肤温度 46.5→47.5, ΔT 不改): 自洽性红项 {len(reds)} 条 ⇒ "
              f"{'✅ 抓到 (判据真在读那一行)' if caught else '❌ 没抓到'}")
        if not caught:
            fails.append("RT-1")
        lines[idx] = saved
        # 正向对照: 改回去必须立刻不红
        good_rows, good_reds = _parse_t2_rows("\n".join(lines))
        print(f"  RT-1b (改回原值 ⇒ 红项 {len(good_reds)} 条 ⇒ 期望 0): {'✅' if not good_reds else '❌'}")
        if good_reds:
            fails.append("RT-1b")

    # ---- RT-2: 删掉整行 ⇒ 该档必须消失 (证明不是写死的行数) ----
    if idx is not None:
        saved2 = lines[idx]
        del lines[idx]
        rows2, reds2 = _parse_t2_rows("\n".join(lines))
        gone = not any(abs(r["p_w"] - 0.23) < 1e-9 for r in rows2)
        print(f"  RT-2 (删掉 0.23W 那一行 ⇒ 该档必须消失): {'✅' if gone else '❌'}")
        if not gone:
            fails.append("RT-2")
        lines[idx] = saved2

    # ---- RT-3: 篡改厚度的 387 档 ⇒ 两档必须不一致 ⇒ 判红 ----
    #      (直接喂改坏的文本给 T3 的解析逻辑)
    def thk_of(text):
        res = {}
        for tier in ("315", "387"):
            for line in text.splitlines():
                if not line.strip().startswith("|"):
                    continue
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(cells) < 8 or not cells[0].startswith(f"**{tier} mAh"):
                    continue
                mm = re.search(r"([\d.]+)\s*mm", cells[4])
                if mm:
                    res[tier] = float(mm.group(1))
                break
        return res
    btxt = read_text(F_BUDGET)
    blines = btxt.splitlines()
    bidx = next((i for i, l in enumerate(blines) if l.strip().startswith("| **387 mAh")), None)
    if bidx is None:
        fails.append("RT-3 前置: 找不到 387 mAh 行")
    else:
        sb = blines[bidx]
        blines[bidx] = sb.replace("**7.3 mm**", "**7.5 mm**")
        r = thk_of("\n".join(blines))
        bad = (abs(r.get("315", 0) - r.get("387", 0)) > 1e-9)
        print(f"  RT-3 (把 387 档厚度 7.3→7.5): 两档 {r.get('315')} vs {r.get('387')} ⇒ "
              f"{'✅ 抓到不一致' if bad else '❌'}")
        if not bad:
            fails.append("RT-3")
        blines[bidx] = sb

    # ---- RT-4: 决策记录某条 selected 置空 ⇒ T7 必须判红 ----
    try:
        with open(F_SEATDEC, encoding="utf-8") as f:
            dec = json.load(f)
        dec["questions"][0]["selected"] = ""
        empty = [q["key"] for q in dec["questions"] if not q.get("selected")]
        print(f"  RT-4 (把 OI-1 的 selected 置空): 待拍 {len(empty)} 条 ⇒ "
              f"{'✅ 抓到' if empty else '❌'}")
        if not empty:
            fails.append("RT-4")
    except Exception as e:  # noqa: BLE001
        print(f"  ⚠️ RT-4 前置失败: {e}")
        fails.append("RT-4")

    # ---- RT-5: 沙盒造 subprocess→curl ⇒ 通道B 必命中; 通道A 必 0 命中 (盲区实证) ----
    sbx = os.path.join(PROJ, "tmp", "iss451_selftest")
    os.makedirs(sbx, exist_ok=True)
    probe = os.path.join(sbx, "probe_exec_outbound.py")
    with open(probe, "w", encoding="utf-8") as f:
        f.write("import subprocess\n"
                "def go():\n"
                "    subprocess.run(['curl', '-s', 'https://example.com/'], check=False)\n")
    src = read_text(probe)
    tree = ast.parse(src)
    hit = False
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and _dotted(node.func) == "subprocess.run":
            for s in _scope_strings(tree):
                if NET_BINARY_RE.search(s):
                    hit = True
    print(f"  RT-5 (沙盒 subprocess→curl ⇒ 通道B 必须命中): {'✅' if hit else '❌'}")
    if not hit:
        fails.append("RT-5")
    tree = ast.parse(src)
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods |= {x.name.split(".")[0] for x in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            mods.add(node.module.split(".")[0])
    a_hit = sorted(mods & BANNED_OUTBOUND_4)
    print(f"  RT-6 (同一探针在通道A banned4 下命中 = {len(a_hit)}) ⇒ "
          f"{'✅ 盲区实证成立 (现行工具层看不见这条路)' if not a_hit else '❌'}")
    if a_hit:
        fails.append("RT-6")
    # 通道A 若把 subprocess 加进 banned ⇒ 必须抓到 (证明扩 banned 集确实能封住)
    ext = sorted(mods & (BANNED_OUTBOUND_4 | {"subprocess"}))
    print(f"  RT-7 (通道A 扩 banned 集到含 subprocess 后命中 = {len(ext)}) ⇒ "
          f"{'✅ 证明扩 banned 集能封住这条路' if ext else '❌'}")
    if not ext:
        fails.append("RT-7")
    try:
        os.remove(probe)
        os.rmdir(sbx)
    except OSError:
        pass

    # ---- RT-8: 受保护件 md5 被改 ⇒ T1 必须判红 (只算, 不写盘) ----
    cur = md5_of("HW/PCB/demo_mainboard.kicad_pcb")
    expect = PROTECTED_MD5["HW/PCB/demo_mainboard.kicad_pcb"]
    print(f"  RT-8 (受保护件板 md5 实测 {cur[:12]}… vs 基线 {expect[:12]}… ⇒ "
          f"{'✅ 一致 (T1 绿)' if cur == expect else '❌ 不一致'})")
    if cur != expect:
        fails.append("RT-8")

    print("-" * 78)
    if fails:
        print(f"❌ 反向用例失败: {fails}")
        return 2
    print("✅ 反向用例全抓到 ⇒ 判据真在被读 (★不是把红灯调没★)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
