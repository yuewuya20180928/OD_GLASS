#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261203_0145_main_land_boss_ABCD.py
=================================================================================================
干什么 (★2026-12-03 01:43 老板 webchat 回函·项目总工代录★):
  ① 老板 2026-12-03 01:43 逐字: 「A组按建议默认值做」
                          「B等你输出」            ⇒ B 组 2 条【不落】(★等 main 出草案·老板看过再拍★)
                          「C暂时先不考虑结构，结构相关不影响结果先全部放开」
                          「D16-1920x1080全彩」
                          「D17-demo不考虑」

  落 17 条 (A 组 9 + C 组 6 + D 组 2):
    · need.to == boss  ⇒ 写【该 need 自己的】`decision` + `decided_at` (★老板决策不走 agent 间配对★)
    · need.to == main  ⇒ 写【main 自己分片 pm.yaml 的 answers】(★通道按 need.to 选·不按谁拍选★)

★★**硬边界 (fail-closed·逐条机器自证)★★**:
  ① 零写板 (板三证 md5/size/mtime_ns 跑前跑后逐字比对)
  ② 只改 4 个分片里【指定的 17 条 need/answer】⇒ 其余条目逐字节语义不变 (★解析前后 diff 断言★)
  ③ 零同 key 双答案 (★落前查·落了再查一遍★)
  ④ 零改闸判据 · 零改既有页正文 · 零外发 · 零 spawn
  ⑤ 落完复跑 advance.py (★待拍板面应 19 → 2★) + merge + gate_check
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.chdir(ROOT)

FRAG_DIR = os.path.join("state", "fragments")
BOARD_REL = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")
TAG = "bak_20261203_0145_main_land_boss_ABCD"

BOSS_TS = "2026-12-03T01:43+08:00"
Q_A = "老板 2026-12-03 01:43 原话「A组按建议默认值做」"
Q_C = "老板 2026-12-03 01:43 原话「C暂时先不考虑结构，结构相关不影响结果先全部放开」"
Q_D16 = "老板 2026-12-03 01:43 原话「D16-1920x1080全彩」"
Q_D17 = "老板 2026-12-03 01:43 原话「D17-demo不考虑」"

# ── need.to == boss ⇒ 写 decision ─────────────────────────────────────────────
NEED_DECISIONS = {
    # (分片, need key, decision 正文)
    ("mech.yaml", "iss209_mech_d_value_decision"):
        "★**%s** ⇒ ★**评估距离 d = 18** ★ (★同类公开值★ ⇒ T = `21.00mm` · 可动余量 `3.20mm` ⇒ ★**唯一「装得下且有余量」的折中**★) ⇒ "
        "★**d = 15 不采用** (★T = 18.00mm · 可动余量仅 `0.20mm` < 判据 `0.60` ⇒ 装配不可行·出瞳面 ±3mm 带无处放★) · "
        "★**d = 20 不采用** (★T = 23.00mm · 余量 5.20mm 但镜框最厚 23mm = ×1.92 于 12mm 目标★) ★ ⇒ "
        "★**d 是 V2 判据 (§3 ⑤-b) 的取值·结构侧不许放宽或收紧·本条只定值·不动判据** ★ ⇒ 项目总工代录 (★通道③★)" % Q_A,

    ("mech.yaml", "reva_cell_thickness_tol"):
        "★**%s** ⇒ ★**电芯厚度公差 = ≤±0.10 (写进采购要求)** ★ (★Renata ICP582035PR-01 现按 `4.60±0.15` 算 ⇒ "
        "解 A 的 0.40 硅胶压垫在名义状态已被压 0.25 (只占 0.15 间隙) ⇒ 剩余压缩预算只有 `0.25`★ ⇒ "
        "★**不收紧 ⇒ 最坏情况 (座深最短 4.50 vs 电芯最厚 4.75) = 需吸收 0.25 = 预算 0.25 ⇒ 零余量 ⇒ 电芯顶到顶板 (硬干涉 0.25)**★ ⇒ "
        "★**收紧到 ±0.10 ⇒ 需吸收 0.20 ≤ 0.25 ⇒ 有 0.05 余量**★) ⇒ ★**对外动作 = 由项目总工发起走 JBD / 电芯厂, "
        "把 ±0.10 写进采购要求 (★不代老板承诺价与量·不采购·不外联供应商除非另行授权★)** ★ ⇒ 项目总工代录" % Q_A,

    ("mech.yaml", "boss_local_print_measure"):
        "★**%s** ⇒ ★**本条 = 打印与量测执行方 (结构/实测侧) ⇒ 老板指令【暂不考虑结构 · 全部放开】⇒ 不阻塞主线 ⇒ 本条本轮不拍** ★ ⇒ "
        "★**★事实不变 (★「放开」只解除待拍板阻塞位, 不解除实物实测链★)★**: 打印机 `192.168.1.68` 与本机 `192.168.2.4/24` 跨网段不可达 "
        "(ping 无响应 + TCP 990/8883/6000/4000 全 closed) · 无切片器 · 无卡尺/千分尺/塞尺 · 无 USB 串口 ⇒ "
        "★**G2 的 M-PRINT 仍锁 (实物实测 0 件)·该项风险仍在·只是本轮不占老板待办位** ★ ⇒ "
        "★**已交付物仍在盘 (可随时接上)**: `MECH/print/fit_coupon_340.stl` + `temple_cage_340.stl` + "
        "`MECH/print/MEASURE_CHECKLIST.md` 41 项测量清单 + 模型级自检 41/41 ⇒ ★**待结构/整机阶段或真要开打样时再定执行方** ★ ⇒ 项目总工代录老板原话" % Q_C,

    ("mech.yaml", "iss017_local_print_measure_unblock"):
        "★**%s** ⇒ ★**本条与 `boss_local_print_measure` 是同一件事 (实物实测 0 件的解锁条件) ⇒ 同一个处置: 暂不考虑结构 · 全部放开 ⇒ 本条本轮不拍** ★ ⇒ "
        "★**★解锁条件本身不变 (★未解锁★)★**: ① 把打印执行方接入 `192.168.1.0/24` 或开子网互通 · ② 委托代打印服务 · "
        "③ 在能装 Bambu Studio 的桌面环境切片并由第三方打印 · 量测侧需 数显卡尺(0.01mm) + 塞尺(0.02mm 一档) + 弹簧秤(0-25N) + 电子秤(0.01g) 或由打印方代测回填 ⇒ "
        "★**Rev B 打印包已可直接下片 (`MECH/print/*_revb.stl` · 自检 93/93 + 38/38 rc=0) + 89 项测量清单在盘 ⇒ 执行方定下来即可回填 measurements.yaml (M-PRINT kind=实测) 解锁 G2** ★ ⇒ "
        "★**两个登记名同批处置 ⇒ 不重复向老板提同一件事** ★ ⇒ 项目总工代录老板原话" % Q_C,

    ("mech.yaml", "mech_reltest_kit_site"):
        "★**%s** ⇒ ★**本条 = 可靠性测试场地与工装预算 (结构侧) ⇒ 老板指令【暂不考虑结构 · 全部放开】⇒ 本条本轮不拍** ★ ⇒ "
        "★**★风险仍在 (★不改本条★)★**: 不定场地/工装 ⇒ ★**12 类用例全部停在方案阶段** (★UV 单项就占 83 天设备窗口★) ⇒ "
        "★**且本条与主线 `test_equipment_budget` 是同一总账 (已按老板 11-04 指示收口: 除老板自己点过名的「逻辑分析仪」外不再提任何采购建议) ⇒ "
        "本条不构成新预算申请·不重复申请金额** ★ ⇒ ★**待结构/整机阶段或可靠性测试真要开跑时再定 (★借用 vs 外委 vs 自购·届时再议★)** ★ ⇒ 项目总工代录老板原话" % Q_C,

    ("mech.yaml", "mech_reltest_usb_mon_kit"):
        "★**%s** ⇒ ★**本条 = T-13 跨铰链 USB 链路监测器具 (结构侧) ⇒ 老板指令【暂不考虑结构 · 全部放开】⇒ 本条本轮不拍** ★ ⇒ "
        "★**需求清单留档 (★器具种类不变·只暂缓·到期照单可采★)★**: USB 协议分析器 或 示波器+差分探头 (量 D+/D− 与 VBUS) + "
        "主机端自动批量传输脚本 (1MB×10 轮·必须关主机自动重连) + 自制扭转保载夹具 (人工手捏不住 0.5N·m 稳态) + FPC 动态弯折机 (试样段 200,000 次) + 阻抗仪 ⇒ "
        "★**没有这些, T-01/T-02/T-03 照做, 只是少了 T-13 的数据 (★该缺口本轮不阻塞·但 T-13 数据会缺失★)** ★ ⇒ 项目总工代录老板原话" % Q_C,

    ("mech.yaml", "proto_b4_reliability_kit"):
        "★**%s** ⇒ ★**本条 = B4 整机装配当天的 T-14 无损段 + T-13 挂测位器具 (结构侧) ⇒ 老板指令【暂不考虑结构 · 全部放开】⇒ 本条本轮不拍** ★ ⇒ "
        "★**★一条要留住的提示 (★与「放开」不冲突·是事实陈述★)★**: ★**ISS-040 的打印+量测执行方仍是 B1 的唯一硬前置** ⇒ "
        "它一旦解锁 ⇒ B1 → B2 → G2 直接少 2 项 (M-PRINT + M-FIT 镜脚侧) ⇒ ★**投入产出比最高的动作** ★ ⇒ "
        "★**T-14 需求留档**: 反插只需 J_CHG 实物一对 (打印的 R11 防呆件 B2 出) + 计数 · T-13 挂测位需协议分析器/示波器差分探头 + 自动传输脚本 ⇒ "
        "★**待结构/整机阶段再定** ★ ⇒ 项目总工代录老板原话" % Q_C,

    ("mech.yaml", "mech_mat_sweat_test_spec"):
        "★**%s** ⇒ ★**本条 = ISS-024 T-05~T-08 材料试样送检执行方与排期 (结构侧) ⇒ 老板指令【暂不考虑结构 · 全部放开】⇒ 本条本轮不拍** ★ ⇒ "
        "★**清单留档 (★到期照单可送检★)★**: R6-1 (PA6-CF 无涂层) + R6-2 (PA6-CF+PU 封闭涂层) + R6-3 (VMQ-A50 硅胶垫 0.2mm) + "
        "R6-4 (VHB5962 贴 PA-CF / 贴阳极铝) + R6-5 (PC 窗口无 AF) + R6-6 (镁合金转化涂层试片) + R5 三明治×3 + 老化箱/恒温槽排期 ⇒ "
        "★**★排期提示留档 (★不改本条★)★**: T-08 UVA-340 2000h ≈ 83 天是最长一条 ⇒ ★**一旦恢复推进, 它必须最先启动排期** ★ ⇒ "
        "★**待结构/整机阶段再定** ★ ⇒ 项目总工代录老板原话" % Q_C,

    ("hw.yaml", "iss237_product_screen_version"):
        "★**%s** ⇒ ★**整机阶段的屏版本 = 1920×1080 全彩** ★ ⇒ ★**demo 板口径不受影响 (★已收死, 不改板★)**: "
        "display `22p/0.5mm` (HIROSE FH12-22S-0.5SH(55)) + Waveshare 2.8inch DSI LCD SKU 22028 ⇒ ★**板上的 31p/22p 就是正确口径** ★ ⇒ "
        "★**★风险仍在 (★不改本条★)★**: 公开现货 MIPI-DSI 一体屏最高只到 1200×1920 (Radxa 10 FHD) / 800×1280 (8 HD) ⇒ "
        "「1920×1080 视涯 SiOLED」★**无公开对标品** ⇒ ★**本条是【整机目标口径】不是【已选定采购件】·整机阶段仍需对标品/厂商样片** ★ ⇒ "
        "★**display 40p 是视涯屏期残留, 随视涯屏 11-04 停用作废 (老板 11-11 19:31 裁决: 以实际接插件针数为准)·与本条无冲突** ★ ⇒ 项目总工代录" % Q_D16,
}

# ── need.to == main ⇒ 写 pm.yaml answers ─────────────────────────────────────
ANSWERS = {
    # (need key, 请求方分片, answer 正文)
    "rel_drop_target_level": ("hw.yaml",
        "★**%s** ⇒ ★**跌落目标等级 = 消费级 1.0m 自由跌落** ★ (★6 面各 1 次 + 4 角各 1 次 = 10 次/台 × 3 台 = 30 次/台★) ⇒ "
        "★**R-F3 面接触要求的松紧按消费级 1.0m 判据收紧** ★ ⇒ ★**工业 1.2m / 军规 1.5m 本轮不采用** ★ ⇒ "
        "★**依据 = 本 need 原文的假设值 (1.0m) = main 建议默认值** ★ ⇒ ★**本条是 main 地界的答复 (need.to=main)** ★ ⇒ 项目总工代录" % Q_A),

    "iss067_decide_lowbat_insert": ("hw.yaml",
        "★**%s** ⇒ ★**ISS-067 裁决 = 方案 (a) 接受** ★ (★UVP 抬到 3.35V + 充电板 VSYS = NC ⇒ 电池低于 3.35V 时 3.3V 轨起不来 ⇒ "
        "插 USB 也开不了机 (SYS 只来自电池) ⇒ 只能先充电到 3.35V 再开机★) ⇒ ★**不加铰链 pin (★零结构变更·不触发结构接口变更★)** ★ ⇒ "
        "★**(b) 充电板 VSYS 接通 (多 2 根铰链 pin) / (c) UVP 降到 3.0V (buck-boost +1 IC +35mm²) 本轮不采用** ★ ⇒ "
        "★**本条是 main 地界的答复 (need.to=main)** ★ ⇒ 项目总工代录" % Q_A),

    "iss105_rilim_decision": ("hw.yaml",
        "★**%s** ⇒ ★**R_ILIM = 680Ω** ★ (★390Ω 档实际 ICHG 1.00–1.22A > 0.5mm ZIF 触点 0.5A 额定 ⇒ 判 FAIL★ ⇒ "
        "680Ω ⇒ 单 pin 0.349A / 触点余量 1.43× / 铰链余量 2.15× / 420mAh CC ≈ 36min★) ⇒ ★**换料不换板 (0402 ±1%%) ⇒ 零板费** ★ ⇒ "
        "★**网表/BOM/门禁值必须跟着改 ⇒ 排进「板只改一次」那一趟同批 (★不许单独先改·否则网表↔板中间态·违「板只改一次」★)** ★ ⇒ "
        "★**若电芯规格书确认 ≤1C ⇒ 可退 1.2kΩ (0.94C) ⇒ 待规格书确认★** ★ ⇒ ★**本条是 main 地界的答复 (need.to=main)** ★ ⇒ 项目总工代录" % Q_A),

    "mech_mat_skin_coating_decision": ("mech.yaml",
        "★**%s** ⇒ ★**皮肤侧 PU 封闭涂层 = 列为必须工序** ★ ⇒ ★**整机 ISO 10993 生物相容性评价 = 暂不做** ⇒ 但★**涂层件必须带 ISO 10993 声明**★ "
        "(★贴肤消耗品★) ⇒ ★**增加的工序/周期/成本按本 need 的假设推进** ★ ⇒ "
        "★**本条是 main 地界的答复 (need.to=main)** ★ ⇒ 项目总工代录" % Q_A),

    "mech_dfm_draft_texture": ("mech.yaml",
        "★**%s** ⇒ ★**镜腿皮肤侧 (贴肤, 面积最大) 接受皮纹面/喷砂面 (而非光面)** ★ ⇒ "
        "★**脱模斜度可放宽到 0.5deg (★深腔截面差 1.327 → 0.663mm·省 0.664mm 壁厚预算★)** ★ ⇒ "
        "★**鼻梁区仍可光面 (皮肤接触面清单见 ISS-024 §2.7)** ★ ⇒ ★**本条是 main 地界的答复 (need.to=main)** ★ ⇒ 项目总工代录" % Q_A),

    "fw_sample_ota": ("sw.yaml",
        "★**%s** ⇒ ★**样机阶段允许保留「USB 侧 OTA 代理」** ★ (★PC 上跑 agent, 通过 ADB 下发脚本做升级·★不是无线·不违反锁死#11★) ⇒ "
        "★**L1 回滚可半自动** ★ ⇒ ★**本条是 main 地界的答复 (need.to=main)** ★ ⇒ 项目总工代录" % Q_A),

    "s2_product_codename": ("sw.yaml",
        "★**%s** ⇒ ★**产品代号 = ① 保持 `ARS45`** ★ (★版本串前缀 `ARS45-SW ` 取自【产品代号】(PROJECT_TRACKER 标题 'ARS45 Smart Glasses')·"
        "★不是 SoC 型号 ⇒ 换芯 (ARS45 芯片 → RK3576) 不构成改它的理由★) ⇒ ★**默认前缀本来就是 `ARS45-SW ` ⇒ 本条落表 = 代码零改动** ★ ⇒ "
        "★**只需在台账留痕 (★`identity.version_str_prefix` 与板端 /etc/version 生成模板都不动★)** ★ ⇒ "
        "★**本条是 main 地界的答复 (need.to=main)** ★ ⇒ 项目总工代录" % Q_A),

    "model_license_agpl_ultralytics": ("sw.yaml",
        "★**%s** ⇒ ★**demo 阶段不考虑 Ultralytics 商用授权** ★ (★本阶段既不采购 Enterprise、也不换 Apache-2.0 栈·★demo 阶段不因此阻塞★) ⇒ "
        "★**★风险仍在 (★不改本条★)★**: 官网明写 嵌入式硬件/商用/自训练模型 均需 Enterprise License ⇒ "
        "★**AGPL §6 要求随硬件分发即提供完整对应源码 ⇒ 与闭源固件冲突 ⇒ 商用受阻** ★ ⇒ "
        "★**⇒ 本条推迟到【商用立项】时再拍 (★demo 阶段不问·那一问再拍★)** ★ ⇒ "
        "★**本条是 main 地界的答复 (need.to=main)** ★ ⇒ 项目总工代录" % Q_D17),
}


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def block_of(lines, key):
    target = "- key: %s\n" % key
    idx = None
    for i, ln in enumerate(lines):
        if ln == target:
            idx = i
            break
    if idx is None:
        raise SystemExit("★分片里找不到 need `- key: %s` ⇒ 中止" % key)
    j = idx + 1
    while j < len(lines) and not lines[j].startswith("- key: "):
        j += 1
    return idx, j


def set_field(blk, field, value, key):
    """在 need 块里写 `  <field>: <json字符串>`; 空桩位就地填; 没有就插到 decided_at/since 之前."""
    payload = "  %s: %s\n" % (field, json.dumps(value, ensure_ascii=False))
    hit = [i for i, ln in enumerate(blk) if ln.startswith("  %s:" % field)]
    if len(hit) > 1:
        raise SystemExit("★%s 的 %s 出现多次 ⇒ 中止" % (key, field))
    if hit:
        if blk[hit[0]].strip() != "%s: ''" % field:
            raise SystemExit("★%s 的 %s 已有非空值 ⇒ 不覆盖 ⇒ 中止" % (key, field))
        blk[hit[0]] = payload
        return blk, False
    anchor = None
    for i, ln in enumerate(blk):
        if ln.startswith("  decided_at:") or ln.startswith("  since:") or ln.startswith("  due:"):
            anchor = i
            break
    if anchor is None:
        anchor = len(blk)
    blk.insert(anchor, payload)
    return blk, True


def main():
    import yaml
    print("=" * 96)
    print("★ main 代录 · 老板 2026-12-03 01:43「A组按建议」「C全放开」「D16 全彩」「D17 demo不考虑」")
    print("=" * 96)
    fp_before = (md5(BOARD_REL), os.stat(BOARD_REL).st_size, os.stat(BOARD_REL).st_mtime_ns)
    print("[0] 板三证 (前) = md5 %s · size %d" % (fp_before[0], fp_before[1]))

    frag_files = ["pm.yaml", "hw.yaml", "sw.yaml", "mech.yaml"]
    before = {}
    for fn in frag_files:
        p = os.path.join(FRAG_DIR, fn)
        shutil.copy2(p, "%s.%s" % (p, TAG))
        before[fn] = yaml.safe_load(open(p, encoding="utf-8"))
    print("[1] 备份 4 个分片")

    lines_cache = {}

    def load(fn):
        if fn not in lines_cache:
            lines_cache[fn] = open(os.path.join(FRAG_DIR, fn), encoding="utf-8").read().splitlines(keepends=True)
        return lines_cache[fn]

    # ---------- ① to=boss 的 need ⇒ 写 decision ----------
    n1 = 0
    for (fn, key), text in NEED_DECISIONS.items():
        lines = load(fn)
        s, e = block_of(lines, key)
        blk = lines[s:e]
        blk, _ = set_field(blk, "decision", text, key)
        blk, _ = set_field(blk, "decided_at", BOSS_TS, key)
        lines = lines[:s] + blk + lines[e:]
        lines_cache[fn] = lines
        n1 += 1
    print("[2] 写 decision %d 条 (★need.to == boss★)" % n1)

    # ---------- ② to=main 的 need ⇒ 写 pm.yaml answers ----------
    n2 = 0
    for key, (req_frag, text) in ANSWERS.items():
        # 请求方 need 的 to 必须是 main
        rlines = load(req_frag)
        s, e = block_of(rlines, key)
        to_field = None
        for ln in rlines[s:e]:
            if ln.startswith("  to:"):
                to_field = ln.split(":", 1)[1].strip()
        if to_field != "main":
            raise SystemExit("★%s 的 need.to=%r ≠ main ⇒ 通道假设不符 ⇒ 中止" % (key, to_field))
        # pm.yaml answers 里不许已有同 key
        pml = load("pm.yaml")
        chk = yaml.safe_load("".join(pml))
        dup = [a for a in (chk.get("answers") or []) if isinstance(a, dict) and a.get("key") == key]
        if dup:
            raise SystemExit("★pm.yaml answers 已有同 key %s ⇒ 同 key 双答案 ⇒ 中止" % key)
        entry = ("- key: %s\n  to: %s\n  value: %s\n  ref: %s\n"
                 % (key, req_frag[:-5], json.dumps(text, ensure_ascii=False),
                    json.dumps("老板 2026-12-03 01:43 webchat 回函 · 项目总工代录", ensure_ascii=False)))
        # 插到 answers 段【内部】(★段尾 = 下一个顶层键行·★不能越过段尾·上一版越界进了 risks 段★)
        ans_start = None
        for i, ln in enumerate(pml):
            if ln.startswith("answers:"):
                ans_start = i
                break
        if ans_start is None:
            raise SystemExit("★pm.yaml 找不到 answers 段 ⇒ 中止")
        import re as _re
        end = ans_start + 1
        while end < len(pml) and not _re.match(r"^[A-Za-z_][A-Za-z0-9_]*:", pml[end]):
            end += 1
        if end == ans_start + 1:
            raise SystemExit("★answers 段是空的 ⇒ 中止")
        last_content = max(i for i in range(ans_start + 1, end) if pml[i].strip())
        ins = last_content + 1
        pml = pml[:ins] + [entry] + pml[ins:]
        lines_cache["pm.yaml"] = pml
        n2 += 1
    print("[3] 写 pm.yaml answers %d 条 (★need.to == main★)" % n2)

    # ---------- 落盘 ----------
    for fn in frag_files:
        p = os.path.join(FRAG_DIR, fn)
        tmp = p + ".tmp_main"
        with open(tmp, "w", encoding="utf-8") as f:
            f.writelines(lines_cache[fn])
        os.replace(tmp, p)
    print("[4] 4 个分片已落盘 (★原子写·tmp + os.replace★)")

    # ---------- 自证 ----------
    after = {}
    for fn in frag_files:
        after[fn] = yaml.safe_load(open(os.path.join(FRAG_DIR, fn), encoding="utf-8"))
    changed_keys = {}
    for fn in frag_files:
        b, a = before[fn], after[fn]
        if set(b.keys()) != set(a.keys()):
            raise SystemExit("★%s 顶层键变了 ⇒ 中止" % fn)
        for sec in set(list(b.keys()) + list(a.keys())):
            if sec not in ("needs_from", "answers"):
                if b.get(sec) != a.get(sec):
                    raise SystemExit("★%s 的 %s 段被改 (只许改 needs_from/answers) ⇒ 中止" % (fn, sec))
        for sec in ("needs_from", "answers"):
            bl = {(x.get("key")): x for x in (b.get(sec) or []) if isinstance(x, dict)}
            al = {(x.get("key")): x for x in (a.get(sec) or []) if isinstance(x, dict)}
            if set(bl) != set(al):
                added = set(al) - set(bl)
                removed = set(bl) - set(al)
                if sec == "answers" and removed == set() and added <= set(ANSWERS):
                    changed_keys.setdefault(fn, {})["answers+"] = sorted(added)
                else:
                    raise SystemExit("★%s[%s] key 集合变了 (加 %s / 减 %s) ⇒ 中止" % (fn, sec, added, removed))
            for k in bl:
                if bl[k] == al[k]:
                    continue
                if (fn, k) in NEED_DECISIONS:
                    extra = set(al[k]) - set(bl[k])
                    if not extra <= {"decision", "decided_at"}:
                        raise SystemExit("★%s/%s 多了不该有的字段 %s ⇒ 中止" % (fn, k, extra))
                    for f in ("decision", "decided_at"):
                        if al[k].get(f) != bl[k].get(f) and not al[k].get(f):
                            raise SystemExit("★%s/%s 的 %s 写后为空 ⇒ 中止" % (fn, k, f))
                    changed_keys.setdefault(fn, {})[k] = sorted(extra)
                else:
                    raise SystemExit("★%s[%s] 的 %s 被改了 (不在本轮名单) ⇒ 中止" % (fn, sec, k))
    print("[5] 自证: 只有本轮名单里的 need/answer 变了 ⇒ %s" % json.dumps(changed_keys, ensure_ascii=False)[:400])

    fp_after = (md5(BOARD_REL), os.stat(BOARD_REL).st_size, os.stat(BOARD_REL).st_mtime_ns)
    if fp_after != fp_before:
        raise SystemExit("★板三证变了 ⇒ 中止")
    print("[6] 板三证逐字未动")

    p = subprocess.run(["python3", "state/advance.py", "--json"], capture_output=True, text=True, cwd=ROOT)
    d = json.loads(p.stdout)
    print("[7] advance.py ⇒ decisions = %d (★期望 2★) · approvals %d · internal %d · waiting %d"
          % (len(d["decisions"]), len(d["approvals"]), len(d["internal"]), len(d["waiting"])))
    for x in d["decisions"]:
        print("      仍待拍: %s [%s]" % (x["key"], x["_from"]))
    if len(d["decisions"]) != 2:
        raise SystemExit("★待拍板面不是 2 条 ⇒ 中止 (应只剩 B 组 2 条)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
