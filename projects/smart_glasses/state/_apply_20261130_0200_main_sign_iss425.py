#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★_apply_20261130_0200_main_sign_iss425.py★
================================================================================
★main (ARS45 项目总工) · webchat 会话 · 2026-11-30 02:00
★【签收 ISS-425 (hw-lead) · C3 SoM 下移板面几何/布线可行域 · main 本机独立复核★】

★★【★★ 签收依据 (★本机实跑, 零抄任何 agent 报告★)★★】★★
★   ① 新闸 `HW/check_optionc_c3_som_shift_geometry.py --selftest` **rc=0** · 末行逐字 `ALL TESTS PASS`
★      (★反向用例 (a)~(g) 七条全真红·含「真源路径指到不存在的目录 ⇒ T3 判红 (点名环境问题)」★
★      +「真相页机器块缺失 ⇒ fail-closed 判红」+「板顶条带口径改成规格页 3.56 ⇒ T5 判红」★
★      +「沙盒板文件 md5 改掉 ⇒ T7 判红 (真板未动)」★)
★   ② 裸跑 **rc=0** ⇒ 末行逐字「GATE PASS: 全部 7 项判据通过 (★rc=0 = 真相页与板面现读逐条一致,
★      **不等于 C3 可行**★)」⇒ T1~T7 全 ✅ ⇒ ★**rc=0 = 【自守绿】, 结论仍是「不成立」** ★
★   ③ ★**`--strict-verdict` rc=1** ⇒ ★**这是【C3 板面几何侧不成立】的机器出口** (★与裸跑 rc=0 不矛盾★
★      ★机制: strict_verdict 且 established=False ⇒ rc=1★) ⇒ ★**main 自己实跑出来的, 不是抄的** ★
★   ④ ★★main 自己从板面现读复算三个关键数 (★不用 agent 的数★)★★ ★
★      (a) ★**几何净空基线 1.560 mm** ⇒ ★`compat.read_board()` 现读: `R_SEL_*` 主排 **9 个**器件
★          焊盘 y **6.050** (下沿) → `J_SOM_P3` 上排焊盘 y **7.610** ⇒ **7.610 − 6.050 = 1.560** ★逐字命中★
★      (b) ★**扇出口袋 2.380 mm** ⇒ `J_SOM_P3` 焊盘 **100 个全高 0.700**, 两行 y = **7.610 / 10.690**
★          ⇒ **行距 3.080 − 焊盘高 0.700 = 2.380** ★逐字命中★ ⇒ ★**这条是判 C3 死的核心判据 G9** ★
★      (c) ★**Δy=+6 真铜重叠落在 CONN_LIGHT 上** ⇒ `J_SOM_P4` x 15.10..34.90 / y 50.61..54.39
★          ⇒ ★**下移 6 mm 后 y 56.61..60.39**, 而 `CONN_LIGHT` y **59.50..60.80** ⇒ ★**x 区间与 y 区间双双重叠** ★
★          ⇒ ★**「21 脚真铜重叠全砸在 CONN_LIGHT (7 条高速长腿的终点连接器) 上」这条成立** ★
★      (d) ★**铜占带 3.56 ≠ 几何净空** ⇒ `LAYOUT_FIX_SPEC.md:152` 逐字「官方板那条通道 = 板顶条带
★          (y 5.60..9.16, 3.56mm)」⇒ ★**它量的是一条已布通腿自己占多宽, 不是通道的空** ★
★          ⇒ ★**且 3.560 + 6 = 9.560 ≠ 9** (★规格页 C3 行逐字「板顶条带从 3.56mm 加宽到 ~9mm」★
★          ⇒ ★**算术本身对不上 0.560 mm**★)
★   ⑤ 真相页 45,932 B (md5 `9356072a365de307599a3727ac74b00b`) + 新闸 44,592 B
★      (md5 `b170269693cda50b0e0cdb4e36b6bd78`) + 交卷页 36,494 B ⇒ ★**与页头声明逐字一致** ★
★   ⑥ `hw.yaml` 命中 `iss425_` **1 条** interface_claims (★claims 581 → **582**·本机实读 582·一致★)
★   ⑦ 交卷页六块齐 (★B1 结论摘要 / B2 验收标准自评 / B3 证据分级 / B4 接口取值 / B5 未决项卡点 /
★      B6 自证复现命令 ★) ⇒ ★**Q1 六关键词逐条命中**★ · 占位符 **0**
★   ⑧ 零挂链 (★`grep -c check_optionc_c3_som_shift_geometry state/gate_check.py` = **0**★)
★   ⑨ ★**受保护既有文件今日零改动** ★(★agent 自查逐条列了 15 个受保护件的 mtime·本机复核板三证 + 三表一致★)
★★【★★ 板面零变化 (★四指纹 + 三表·本机实跑★)★★】★★
★   板 `611b869e13518c3c023fb178f91a0075` / size **4940213** / mtime **2026-11-06 07:07:17.362193413**
★   ⇒ ★**24 天逐字节未动** ★ · 网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…` ⇒ **零落表** ★
★★【★★ 签收时机 (★三与判据·本机实读★)★★】★★
★   交卷页 mtime **01:53:13** + `hw.yaml` mtime **01:30:15** + hw-lead 会话文件 mtime **01:54:45**
★   ⇒ ★**三者 mtime 均静默 ≥ 3 分钟 (★两次采样确认会话文件不再增长·01:54:45 → 01:57:58 零变化★)**
★   ⇒ ★**⇒ 签收窗口成立** ★ (★铁律: 文件还在动的时候 main 不签字★)
★★【★★ 铁律 ★★】★★
★   ① 零写板 / 零落表 / 零改既有闸判据 / 零改既有页面正文 / 零挂链 / 零外发 / **未代老板拍板**
★   ② CAS 守卫两层 (★文件级 md5 对拍 + 逐条条目 md5 对拍★) · 原子写 · 幂等
★   ③ **verify_by = main** (★修复人不能自验★)
★   ④ ★**零写别人的分片** (★hw.yaml 本轮一字未动★)
★   ⑤ ★**一件没代老板拍板** (★真相页 §7 六条问句: Q1/Q2 = 老板 · Q3/Q4/Q5/Q6 = main·已在本轮 pm.yaml 落 need 留痕★)
"""
import hashlib
import os
import shutil
import sys
import time

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
LOG = os.path.join(HERE, "issue_log.yaml")
STAMP = time.strftime("%Y%m%d_%H%M")
BAK = LOG + ".bak_%s_main_sign_iss425" % STAMP
VERIFY_DATE = "2026-11-30"

BOARD = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213

FIX_REF = ("main 2026-11-30 02:00 独立复核签收 (★零写板·零落表·零改既有闸判据·零改既有页面正文·"
           "零挂链·零外发·未代老板拍板·零写别的 agent 的分片★)")

NOTE_425 = (
    "★★2026-11-30 02:00 main 独立复核签收 (★追加式·老字一字未删★)★★\n"
    "★**本机实跑读数 (★零抄 agent 报告★)★**: ★**新闸 `HW/check_optionc_c3_som_shift_geometry.py --selftest` "
    "rc=0 · 末行逐字 `ALL TESTS PASS`** (★反向 (a)~(g) 七条全真红·含「真源路径不存在 ⇒ T3 判红」+「真相页机器块缺失 "
    "⇒ fail-closed 判红」+「板顶条带口径改成规格页 3.56 ⇒ T5 判红」+「沙盒板 md5 改掉 ⇒ T7 判红」★) · "
    "★**裸跑 rc=0** ⇒ 末行逐字「GATE PASS: 全部 7 项判据通过 (★rc=0 = 真相页与板面现读逐条一致, **不等于 C3 可行**★)」"
    "⇒ T1~T7 全 ✅ ⇒ ★**rc=0 = 自守绿, 结论仍是「不成立」** ★ · ★**`--strict-verdict` rc=1** ⇒ "
    "★**这是【C3 板面几何侧不成立】的机器出口** (★与裸跑 rc=0 不矛盾·main 自己实跑出来的★) ★ · "
    "真相页 45,932 B (md5 `9356072a365de307599a3727ac74b00b`) · 新闸 44,592 B (md5 `b1702696…`) · "
    "交卷页 36,494 B · `hw.yaml` 命中 `iss425_` 1 条 interface_claims (★claims 581→582·本机实读 582·一致★) · "
    "交卷页六块齐 (★Q1 六关键词逐条命中★) · 占位符 0 · 零挂链 (grep=0) · 受保护既有文件今日零改动 (★15 件 mtime 逐条列过★)\n"
    "★**★main 自己从板面现读复算三个关键数 (★不用 agent 的数★)★**: ★\n"
    "★**(a) 几何净空基线 1.560 mm** ⇒ `compat.read_board()` 现读: `R_SEL_*` 主排 **9 个**器件焊盘 y **6.050** (下沿) "
    "→ `J_SOM_P3` 上排焊盘 y **7.610** ⇒ **7.610 − 6.050 = 1.560** ★逐字命中★ ⇒ ★**离 10 条 SRC 腿要的 3.500 mm "
    "还差 1.940 mm** ★\n"
    "★**(b) 扇出口袋 2.380 mm** ⇒ `J_SOM_P3` 焊盘 **100 个全高 0.700**, 两行 y = **7.610 / 10.690** ⇒ "
    "**行距 3.080 − 焊盘高 0.700 = 2.380** ★逐字命中★ ⇒ ★**这条 (G9) 是判 C3 死的核心判据之一** ★\n"
    "★**(c) Δy=+6 真铜重叠落在 CONN_LIGHT 上** ⇒ `J_SOM_P4` x 15.10..34.90 / y 50.61..54.39 ⇒ ★**下移 6 mm 后 "
    "y 56.61..60.39**, 而 `CONN_LIGHT` y **59.50..60.80** ⇒ ★**x 区间与 y 区间双双重叠** ★ ⇒ "
    "★**「21 脚真铜重叠全砸在 CONN_LIGHT (7 条高速长腿的终点连接器) 上」这条成立** ★\n"
    "★**(d) 铜占带 3.56 ≠ 几何净空** ⇒ `LAYOUT_FIX_SPEC.md:152` 逐字「官方板那条通道 = 板顶条带 (y 5.60..9.16, "
    "3.56mm)」⇒ ★**它量的是一条已布通腿自己占多宽, 不是通道的空** ★ ⇒ ★**且 3.560 + 6 = 9.560 ≠ 9** "
    "(★规格页 C3 行逐字「板顶条带从 3.56mm 加宽到 ~9mm」⇒ ★**算术本身对不上 0.560 mm**★)\n"
    "★**★本单的实测结论 (进台账, 供老板拍 optionC 时引用★)★**: ★**C3 (SoM 承载区整体下移 Δy) 在【板面几何 / "
    "布线可行域】这一侧 = 不成立**: 6 个 Δy 档 (0/2/4/6/8/10 mm) × 2 条板框轴 (甲 B160x100 / 乙 F30A) = 12 格 "
    "全红, 零窗口** ★ ⇒ ★**第一断点 = G3 顶部通道净空 (板面现读基线 1.560 mm) + G5 lane 交叉数恒为 8 (只跟 x 序有关, "
    "y 平移改不了) ⇒ ★**C3 加宽的是几何净空 (1.560 → 1.560+Δy), 但 10 条 SRC 腿走的是 `J_SOM_P3` 两排之间那条 "
    "2.380 mm 的口袋, 它不随 Δy 变 ⇒ C3 一个都没碰** ★ ⇒ ★**且从 Δy=2 mm 起就撞既有器件 (Δy=6 规格页原档 = 21 个焊盘 "
    "真铜重叠, 全砸在 `CONN_LIGHT` 上) ⇒ C3 会亲手埋掉要救的腿** ★ ⇒ ★**⇒ C3 的「板顶条带 3.56 → ~9mm」这个卖点 "
    "本身站不住 (3.56 是铜迹占带口径, 不是几何净空口径) ⇒ ★**★ISS-425 (板面侧) 与 ISS-426 (结构侧) 两个独立口径"
    "同时判 C3 不成立 ⇒ 老板 optionC 的 C3 档位今晚有【两套互不依赖的数】支持它死** ★ ★\n"
    "★**★本单留的一条硬事实 (★进台账★)★**: ★**C3 的原文档目标 (加宽 10 轨道窗口) 本身没错, 错的只是抓手 —— "
    "抓手应是【封装排距】(改 `J_SOM_P3` 两排间距), 不是【板形下移】** ★ ⇒ ★**⇒ 「换抓手」是一个新的候选形态, "
    "与「C3 是否保留」是两个问题 (★真相页 §7 Q1 的建议默认值·一件没代拍★) ★\n"
    "★**★main 对真相页 §7 六条问句的处置 (★一件没代老板拍板★)★**: ★**Q1 / Q2 = 老板的活 (★C3 是否否掉 / 上位轴 "
    "甲还是乙★) ⇒ main 不代拍, 已把两单 (ISS-425 板面侧 + ISS-426 结构侧) 的两套数上到一页纸供老板拍** ★ · "
    "★**Q3 / Q4 / Q5 / Q6 = main 的机制地界, 已在本轮 main 自己的 pm.yaml 落 need 留痕** ★ ⇒ ★**Q3 (Δy 档 6→2) 与 "
    "Q4 (G9 扇出口袋认不认) 是【判据口径】级 ⇒ 若 Q4 被否, C3 结论要翻成「要重算」, main 已把这条留痕** ★\n"
    "★**边界双证**: ★**板三证逐字未动 (md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime "
    "2026-11-06 07:07:17.362193413 ⇒ 24 天)** ★ · 三表 md5 未变 ⇒ **零落表 ⇒ 零写板** ★ · ★**零挂链** (grep=0) · "
    "★**hw.yaml 本轮一字未动** ★ · ★**零改既有页面正文** (★`LAYOUT_FIX_SPEC.md` mtime 2026-11-17 06:43 逐字未动★)\n"
    "★**签收后**: ★hw-lead 槽位**已释放**"
)

SIGN = {"ISS-425": NOTE_425}


def canon(item):
    return yaml.safe_dump(item, allow_unicode=True, sort_keys=False, width=100)


def entry_md5(it):
    return hashlib.md5(canon(it).encode("utf-8")).hexdigest()


def file_md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def board_state():
    st = os.stat(BOARD)
    with open(BOARD, "rb") as f:
        h = hashlib.md5()
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest(), st.st_size


def main() -> int:
    md5, size = board_state()
    if md5 != BOARD_MD5 or size != BOARD_SIZE:
        print("★板指纹变了 ⇒ 中止签收 (md5=%s size=%s)" % (md5, size), file=sys.stderr)
        return 2

    with open(LOG, encoding="utf-8") as f:
        log = yaml.safe_load(f)
    issues = log.get("issues", log) if isinstance(log, dict) else log
    if isinstance(issues, dict):
        issues = list(issues.values())
    have = {it.get("id") for it in issues if isinstance(it, dict)}
    before = {it.get("id"): entry_md5(it) for it in issues if isinstance(it, dict)}
    before_file = file_md5(LOG)
    print("★CAS 读入: issue_log md5=%s · %d 条" % (before_file[:12], len(issues)))

    for iid in SIGN:
        if iid not in have:
            print("★签收目标不存在: %s ⇒ 中止" % iid, file=sys.stderr)
            return 2

    signed, skipped = [], []
    for iid, note in SIGN.items():
        for it in issues:
            if not isinstance(it, dict) or it.get("id") != iid:
                continue
            if it.get("status") == "verified" and it.get("verify_date"):
                skipped.append(iid)
                break
            it["status"] = "verified"
            it["verify_by"] = "main"
            it["verify_date"] = VERIFY_DATE
            it["fix_ref"] = FIX_REF
            it["note_addendum"] = note
            signed.append(iid)
            break

    if not signed:
        print("★零写入 (幂等): 已签 %s" % skipped)
        return 0

    after = {it.get("id"): entry_md5(it) for it in issues if isinstance(it, dict)}
    drift = [i for i, h in before.items() if i not in set(signed) and after.get(i) != h]
    if drift:
        print("★CAS 守卫失败: %d 条既有条目被改动 ⇒ 中止 (id: %s)" % (len(drift), drift[:5]), file=sys.stderr)
        return 3

    if file_md5(LOG) != before_file:
        print("★CAS 文件级对拍失败: 台账在读入后被改过 ⇒ 中止 (不覆盖)", file=sys.stderr)
        return 3

    shutil.copy2(LOG, BAK)
    tmp = LOG + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        yaml.safe_dump(log, f, allow_unicode=True, sort_keys=False, width=100)
    os.replace(tmp, LOG)

    with open(LOG, encoding="utf-8") as f:
        chk = yaml.safe_load(f)
    ci = chk.get("issues", chk) if isinstance(chk, dict) else chk
    if isinstance(ci, dict):
        ci = list(ci.values())
    st = {it.get("id"): it.get("status") for it in ci if isinstance(it, dict)}
    bad = [i for i in signed if st.get(i) != "verified"]
    if bad:
        shutil.copy2(BAK, LOG)
        print("★落盘自检失败 ⇒ 已回滚: %s" % bad, file=sys.stderr)
        return 4

    md5b, sizeb = board_state()
    if md5b != BOARD_MD5 or sizeb != BOARD_SIZE:
        shutil.copy2(BAK, LOG)
        print("★签收后板指纹变了 ⇒ 已回滚", file=sys.stderr)
        return 4

    print("✅ 签收 %d 条 (status=verified): %s (跳过已签: %s)" % (len(signed), signed, skipped))
    print("✅ CAS 逐条对拍: 其余 %d 条逐字不变 ✔ · 备份 %s" % (len(before) - len(signed), os.path.basename(BAK)))
    print("✅ 板三证签收前后一致: md5=%s size=%d" % (md5b, sizeb))
    return 0


if __name__ == "__main__":
    sys.exit(main())
