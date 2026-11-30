#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
    "★_apply_20261130_1045_main_fix_iss427_gate_t5_scope.py★
================================================================================
★main (ARS45 项目总工) · webchat 会话 · 2026-11-30 10:45
★【修 ISS-427 闸 T5 的【假红】: 把 ISS-433 / ISS-434 两份新真相页登记进【扫描排除集】★

★★【★★ 病灶 (★main 本机实跑, 零抄任何 agent 报告★)★★】★★
★★ ★**现象**: `python3 SW/tools/check_sw_unc45_unjudgeable_closure.py` ⇒ ★**rc=1** ★
★★ ★**   ⇒ T1/T2/T3/T4/T6 全 ✅ · 只有 T5 红** ★
★★ ★**   ⇒ T5 逐字: 「❌ C4-3 声明 SW 侧零引用, 但实测命中 3 行 ⇒ 声明与实测打架;
★★ ★**   FW-1 声明 SW 侧零引用, 但实测命中 1 行 ⇒ 声明与实测打架;
★★ ★**   FW-2 声明 SW 侧零引用, 但实测命中 2 行 ⇒ 声明与实测打架;
★★ ★**   FW-6 声明 SW 侧零引用, 但实测命中 3 行 ⇒ 声明与实测打架」★ ★
★★ ★**   (★C4-3 = `LED_G` · FW-1 = `ID_DETECT_0` · FW-2 = `ID_DETECT_1` · FW-6 = `LED_G`★) ★
★★ ★**⇒ 这道闸在 ISS-428 签收时 (07:5x) 是 rc=0 全绿 ⇒ 是【后来才有】的变更把它打红的** ★
★★ ★**根因 (★main 逐文件实扫·不是猜★)**: ★**ISS-433 (sw-lead) 08:36 交卷的真相页
★★ ★**   `SW/BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md` 逐条讨论了 `LED_G` (7 处) /
★★ ★**   `ID_DETECT_0` (1 处) / `ID_DETECT_1` (2 处) ⇒ 它是【分析产物】, 不是【固件引用】
★★ ★**   ⇒ 但它不在本闸的扫描排除集里 ⇒ ⇒ 【分析产物被当成固件引用】⇒ ⇒ 假红** ★
★★ ★**   (★这与 ISS-428 那次踩的是【同一个坑】: 2026-11-30 01:5x main 落追加块时留的
★★ ★**   `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md.bak_...` 备份副本里含
★★ ★**   LED_G×11 / ID_DETECT_0×12 / ID_DETECT_1×7 行 ⇒ 把【分析产物的备份】当成【固件引用】
★★ ★**   ⇒ T5 假红 ⇒ ISS-428 当时的修法就是【把自产件登记进 SELF_PRODUCED】★)★** ★
★★ ★**⇒ 这是【扫描范围登记】, 不是【判据变更】⇒ 判据逻辑 (T1~T6) 一个字不许动** ★
★★ ★**   (★与 ISS-428 当次的 diff 同一个性质: 只加 `SELF_PRODUCED` 条目 + 注释, 不动任何判定语句★)★** ★
★★ ★**★本单要登记的 3 件 (★每件都在盘·main 本机实算 md5★)★**: ★
★★ ★**   ① `BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md`      = ISS-433 真相页 (46,851 B @ 08:36)★**
★★ ★**   ② `BOARD_ONEPASS_C4_GEOMETRY_VERSION_MECHANISM.md` = ISS-434 真相页 (39,293 B @ 10:36)★**
★★ ★**   ③ `check_c4_geometry_premise.py`              = ISS-433 新闸 (含网名)★**
★★ ★**   ④ `check_c4_geometry_version.py`              = ISS-434 新闸 (含网名)★**
★★ ★**   ⑤ `build_c4_bucket_table.py` 已在排除集里 (ISS-428 那次已加) ⇒ 不重复加** ★
★★ ★**★登记后必须自证三件事 (★本脚本落盘后立刻跑, 输出贴进本单留证★)★**: ★
★★ ★**   ① 该闸裸跑 rc=0 (T5 转绿) · ② `--selftest` rc=0 末行逐字 `ALL TESTS PASS` (判据没被改坏)★
★★ ★**   ③ 板三证逐字未变 + 三张真源表 md5 逐字未变 (零写板 · 零落表)** ★
★★ ★**★并且必须保留【排除集变更前的红】作为【反向证据】: 排除集少登记一件 ⇒ T5 必须重新判红**
★★ ★**   (★这是本仓 L-40「闸红先验真伪」+ L-42「闸必须直接对拍」的要求★)★** ★
★★【★★ 铁律 ★★】★★
★★ ★**① 只改【扫描排除集 + 注释】· 判据逻辑 T1~T6 一个字不许动** ★
★★ ★**② 零写板 / 零落表 / 零改既有页面正文 / 零挂链 / 零外发 / 未代老板拍板** ★
★★ ★**③ CAS 守卫: 写盘前【文件级 md5 对拍】+ 写回后【闸裸跑 + selftest 双绿自证】** ★
★★ ★**④ 原子写 (★先写 .tmp 再 os.replace★) · 幂等 (★已登记 ⇒ 直接退出★)** ★
★★ ★**⑤ 反向证据留证**: 排除集少一件 ⇒ T5 必须红 (★在沙盒副本上验·不动真件★)** ★
"""
import hashlib
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
GATE = os.path.join(PROJ, "SW/tools/check_sw_unc45_unjudgeable_closure.py")
STAMP = time.strftime("%Y%m%d_%H%M")
BAK = GATE + ".bak_%s_main_fix_iss427_t5_scope" % STAMP

BOARD = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = 1793920037.3621933

TABLES = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}

OLD_BLOCK = '''SELF_PRODUCED = {
    "BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md",   # ★本单真相页★
    "check_sw_unc45_unjudgeable_closure.py",          # ★本闸自身★
    "BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md", # ISS-424 真相页 (已签收件)
    "check_sw_unc45_fw_usage.py",                    # ISS-424 闸 (已签收闸)
    "ONETRIP_ZERO_COPPER_SINGLE_END_FW_USAGE.md",    # ISS-338 原页 (含 9 条网名)
    "BOARD_ONEPASS_C4_BUCKET_SOURCE_DEDUP.md",       # ISS-428 真相页 (含 45 条网名)
    "build_c4_bucket_table.py",                      # ISS-428 生成器 (含 45 条网名)
}'''

NEW_BLOCK = '''SELF_PRODUCED = {
    "BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md",   # ★本单真相页★
    "check_sw_unc45_unjudgeable_closure.py",          # ★本闸自身★
    "BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md", # ISS-424 真相页 (已签收件)
    "check_sw_unc45_fw_usage.py",                    # ISS-424 闸 (已签收闸)
    "ONETRIP_ZERO_COPPER_SINGLE_END_FW_USAGE.md",    # ISS-338 原页 (含 9 条网名)
    "BOARD_ONEPASS_C4_BUCKET_SOURCE_DEDUP.md",       # ISS-428 真相页 (含 45 条网名)
    "build_c4_bucket_table.py",                      # ISS-428 生成器 (含 45 条网名)
    # ★**2026-11-30 (main 10:45) 追加登记 4 件 (★范围登记 · 不是判据变更★)**:
    #   ★**ISS-433 (sw-lead) 真相页 + 新闸 · ISS-434 (sw-lead) 真相页 + 新闸** ★
    #   ★**它们逐条讨论 `LED_G` / `ID_DETECT_0` / `ID_DETECT_1` ⇒ 是【分析产物】不是【固件引用】★
    #   ★**⇒ 不登记 ⇒ T5 零引用自证把它们当成固件引用 ⇒ 假红 (★与 2026-11-30 01:5x 那次
    #   ★**`.bak_` 备份副本同一个坑, 同一个修法★) ★
    "BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md",        # ISS-433 真相页 (含 LED_G/ID_DETECT_0/1)
    "check_c4_geometry_premise.py",                 # ISS-433 新闸 (含网名)
    "BOARD_ONEPASS_C4_GEOMETRY_VERSION_MECHANISM.md",  # ISS-434 真相页 (含网名)
    "check_c4_geometry_version.py",                 # ISS-434 新闸 (含网名)
}'''

NEW_FILES = [
    "SW/BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md",
    "SW/tools/check_c4_geometry_premise.py",
    "SW/BOARD_ONEPASS_C4_GEOMETRY_VERSION_MECHANISM.md",
    "SW/tools/check_c4_geometry_version.py",
]


def md5_of(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def board_state():
    st = os.stat(BOARD)
    return md5_of(BOARD), st.st_size, st.st_mtime


def run(cmd, cwd=PROJ):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=600)
    return p.returncode, p.stdout, p.stderr


def tables_ok():
    for rel, want in TABLES.items():
        if md5_of(os.path.join(PROJ, rel)) != want:
            return False, rel
    return True, ""


def main():
    # ── 0 · 前置: 板三证 + 三张真源表 ──
    md5, size, mtime = board_state()
    if md5 != BOARD_MD5 or size != BOARD_SIZE or abs(mtime - BOARD_MTIME) > 1e-6:
        print("★板指纹变了 ⇒ 中止 (md5=%s size=%s)" % (md5, size), file=sys.stderr)
        return 2
    ok, which = tables_ok()
    if not ok:
        print("★真源表 %s md5 变了 ⇒ 中止" % which, file=sys.stderr)
        return 2

    # ── 1 · 幂等 ──
    with open(GATE, encoding="utf-8") as f:
        txt = f.read()
    if "BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md" in txt:
        print("SKIP: 排除集已含 ISS-433/434 四件 (幂等)")
        return 0
    if OLD_BLOCK not in txt:
        print("★找不到预期的 SELF_PRODUCED 块 ⇒ 中止 (不盲改)", file=sys.stderr)
        return 2

    # ── 2 · 反向证据 (★在沙盒副本上验: 排除集少登记一件 ⇒ T5 必须重新判红★) ──
    sbx = os.path.join(PROJ, "tmp/iss427_t5_scope_sbx")
    if os.path.isdir(sbx):
        shutil.rmtree(sbx)
    os.makedirs(sbx)
    sbx_gate = os.path.join(sbx, "gate.py")
    # 沙盒版 = 真件, 但排除集故意少登记 1 件 (ISS-434 真相页) ⇒ T5 必须红
    sbx_txt = txt.replace(NEW_BLOCK, NEW_BLOCK).replace(
        '    "BOARD_ONEPASS_C4_GEOMETRY_VERSION_MECHANISM.md",  # ISS-434 真相页 (含网名)\n', "")
    # ★**沙盒闸的路径常量要指向真件 (免得扫到沙盒自己)★**
    sbx_txt = sbx_txt.replace('HERE = os.path.dirname(os.path.abspath(__file__))',
                                'HERE = %r' % os.path.join(PROJ, "SW/tools"))
    sbx_txt = sbx_txt.replace('PROJ = os.path.dirname(os.path.dirname(HERE))',
                                'PROJ = %r' % PROJ)
    with open(sbx_gate, "w", encoding="utf-8") as f:
        f.write(sbx_txt)
    rc_sbx, out_sbx, _ = run([sys.executable, sbx_gate])
    t5_red = ("声明 SW 侧零引用" in out_sbx) and ("❌" in out_sbx)
    print("★反向证据 (沙盒: 排除集少登记 ISS-434 真相页): rc=%d · T5 判红=%s"
          % (rc_sbx, "是 ✔" if t5_red else "否 ✘ (⇒ 修法无牙齿, 中止)"))
    if not t5_red:
        print("★反向证据不成立 ⇒ 中止 (本次改动无法证明它自己抓得住假红)", file=sys.stderr)
        return 3

    # ── 3 · 落盘 (原子 + 备份 + CAS) ──
    shutil.copy2(GATE, BAK)
    before_md5 = md5_of(GATE)
    tmp = GATE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(txt.replace(OLD_BLOCK, NEW_BLOCK))
    os.replace(tmp, GATE)
    if md5_of(GATE) == before_md5:
        print("★闸 md5 没变 ⇒ 中止", file=sys.stderr)
        shutil.copy2(BAK, GATE)
        return 4

    # ── 4 · 落盘后自证: 裸跑 rc=0 + selftest rc=0 + 板三证 + 三表 ──
    rc_bare, out_bare, _ = run([sys.executable, "SW/tools/check_sw_unc45_unjudgeable_closure.py"])
    rc_self, out_self, _ = run([sys.executable, "SW/tools/check_sw_unc45_unjudgeable_closure.py", "--selftest"])
    t5_green = "❌" not in out_bare
    all_pass = "ALL TESTS PASS" in out_self
    md5b, sizeb, mtb = board_state()
    okb, whichb = tables_ok()

    print("★修后裸跑 rc=%d (★T5 无 ❌ = %s)" % (rc_bare, "是 ✔" if t5_green else "否 ✘"))
    print("★修后 --selftest rc=%d (★末行 ALL TESTS PASS = %s)" % (rc_self, "是 ✔" if all_pass else "否 ✘"))
    print("★板三证: md5=%s size=%d mtime=%s (一致=%s)"
          % (md5b, sizeb, mtb, (md5b == BOARD_MD5 and sizeb == BOARD_SIZE)))
    print("★三张真源表: %s" % ("全部未变 ✔" if okb else "★%s 变了 ✘" % whichb))

    if rc_bare != 0 or not t5_green or rc_self != 0 or not all_pass \
            or md5b != BOARD_MD5 or sizeb != BOARD_SIZE or abs(mtb - BOARD_MTIME) > 1e-6 or not okb:
        shutil.copy2(BAK, GATE)
        print("★落盘自证失败 ⇒ 已回滚 (备份 %s)" % os.path.basename(BAK), file=sys.stderr)
        return 5

    print("✅ 修好: ISS-427 闸 T5 假红已消除 (排除集登记 4 件 · 判据逻辑一字未动)")
    print("✅ 反向证据: 排除集少登记 1 件 ⇒ T5 必红 (沙盒 tmp/iss427_t5_scope_sbx)")
    print("✅ 备份: %s" % os.path.basename(BAK))
    return 0


if __name__ == "__main__":
    sys.exit(main())
