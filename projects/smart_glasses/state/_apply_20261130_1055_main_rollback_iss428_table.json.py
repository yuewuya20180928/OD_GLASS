#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
    "★_apply_20261130_1055_main_rollback_iss428_table_json.py★
================================================================================
★main (ARS45 项目总工) · webchat 会话 · 2026-11-30 10:55
★【回滚: 我自己跑生成器造成的【已签收件被覆盖】(★自曝·零推给任何人★)★

★★【★★ 事故 (★main 本机实读·零抄任何 agent 报告★)★★】★★
★★ ★**10:42 main 为复核 ISS-434 跑了 `python3 SW/tools/build_c4_bucket_table.py` (★裸跑·无 --out-dir★)**
★★ ★**⇒ 该生成器的默认落盘位就是 `logs/iss428/` ⇒ ⇒ 它把 ISS-428 已签收的机器产物覆盖了** ★
★★ ★**覆盖前后 (★main 本机 md5 实算★)** ★
★★ ★**  `logs/iss428/c4_bucket_table_45.json`  81,766 B `e44a1db4c3cc1bd656353db604a89470` (★ISS-428 签收登记值★)**
★★ ★**                                       ⇒ 85,861 B `bd14bb16f88a352bf8ff134172e2c004` (★被覆盖★) ★
★★ ★**  `logs/iss428/c4_bucket_table_45.md`    12,904 B `c3bf03188afb645e775c6411ef744386` ⇒ ★**逐字未变** ★
★★ ★**  `logs/iss428/c4_deadcause_before_after.md` 10,820 B `4a0149bfc7f77346f52fca59f22fe762` ⇒ ★**逐字未变** ★
★★ ★**⇒ 只有 JSON 变了 (★因为 ISS-434 给生成器加了 `geometry_version` 列 ⇒ JSON 每行多一个字段★)** ★
★★ ★**★为什么必须回滚 (而不是「就认了」)★**: ★
★★ ★**① ISS-434 交卷页 §B2-4 逐字写的是「★**本单【没有】改 `logs/iss428/c4_bucket_table_45.json`★
★★ ★**   (★硬边界第 9 条: 只许写本单列出的文件★) ⇒ ★**落表 = 跑一次 `python3 SW/tools/build_c4_bucket_table.py
★★ ★**   --out-dir logs/iss428` (★30 秒内★), ★**由 main 拍**★」⇒ ⇒ 【落表是 main 的拍板动作】★
★★ ★**   ⇒ 而 main 在 10:42 那次是【为复核而误跑】⇒ ★**它不是一次拍板, 是一次副作用**★** ★
★★ ★**② 「落表」不是无害的落表**: ★**加 `geometry_version` 列 = 把【桶值是在哪一版几何上算出来的】这件事
★★ ★**   写进权威表 ⇒ 而 ISS-433 实测: 老板认哪一版几何 (★板框第一问 甲/乙★) 至今未拍 ⇒ 若拍乙 ⇒
★★ ★**   整块板换框 ⇒ 45 条全部作废 ⇒ C4 清单要重做 ⇒ ⇒ 【在甲/乙未拍之前给权威表盖几何戳】
★★ ★**   = 提前把一个未定的选择固化进已签收件** ⇒ ★**必须等老板那一问**★** ★
★★ ★**③ 已签收件的 md5 变更必须【有决策记录】**: ★**ISS-428 的签收 note 逐字登记了
★★ ★**   `c4_bucket_table_45.json` = `e44a1db4…` (81,766 B) ⇒ 若盘上变成 `bd14bb16…` ⇒
★★ ★**   ★**【台账与盘上不一致】⇒ 每一轮事后复核都会把它当漂移报出来** ⇒ ⇒ 必须回到签收时的字面值**★** ★
★★ ★**④ 回滚是【可逆且零信息损失】的**: ★**ISS-434 的 agent 自己把改前基线留在了
★★ ★**   `tmp/iss434/rerun_baseline/c4_bucket_table_45.json` ⇒ main 本机实算 md5 = `e44a1db4…` (81,766 B)
★★ ★**   ⇒ 与 ISS-428 签收登记值【逐字一致】⇒ ⇒ 回滚源是干净的** ★** ★
★★【★★ 回滚后必须自证 (★本脚本落盘后立刻跑★)★★】★★
★★ ★**① 三个产物 md5 逐字等于 ISS-428 签收登记值** ★
★★ ★**② 板三证逐字未变 + 三张真源表 md5 逐字未变** ★
★★ ★**③ ISS-428 的两道闸 (ISS-427 闸 / ISS-424 闸) 仍绿 (★回滚不能连带打红别的闸★)** ★
★★ ★**④ ISS-434 新闸仍按设计红在 T1/T2 (★「红的是现状」★) ⇒ 回滚不改变任何闸的判据** ★
★★【★★ 铁律 ★★】★★
★★ ★**① 只回滚【main 自己误覆盖的那一件 JSON】· 其余一切一字不动** ★
★★ ★**② 零写板 / 零落表 (★本脚本只动 logs/iss428/ 下的机器产物·不碰网表/脚表/BOM★)** ★
★★ ★**③ CAS 守卫: 写盘前【文件级 md5 对拍】⇒ 只有逐字等于「被覆盖后的已知值」才允许回滚**
★★ ★**   (★防呆: 若盘上已是签收基线 ⇒ 幂等跳过; 若盘上是第三种值 ⇒ 中止并报错★)** ★
★★ ★**④ 原子写 (★先写 .tmp 再 os.replace★)** ★
"""
import hashlib
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)

TARGET = os.path.join(PROJ, "logs/iss428/c4_bucket_table_45.json")
SOURCE = os.path.join(PROJ, "tmp/iss434/rerun_baseline/c4_bucket_table_45.json")
BAK = TARGET + ".bak_20261130_1055_main_rollback"

# ★**ISS-428 签收登记的三个产物基线 (★逐字来自 state/_apply_20261130_0750_cron775d_sign_iss428.py★)** ★
SIGNED = {
    "logs/iss428/c4_bucket_table_45.json": ("e44a1db4c3cc1bd656353db604a89470", 81766),
    "logs/iss428/c4_bucket_table_45.md": ("c3bf03188afb645e775c6411ef744386", 12904),
    "logs/iss428/c4_deadcause_before_after.md": ("4a0149bfc7f77346f52fca59f22fe762", 10820),
}
# ★**被覆盖后的值 (★main 10:42 实算·回滚前必须逐字等于它·否则中止★)** ★
OVERWRITTEN = ("bd14bb16f88a352bf8ff134172e2c004", 85861)

BOARD = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = 1793920037.3621933

TABLES = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}


def md5_of(p):
    with open(p, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def board_state():
    st = os.stat(BOARD)
    return md5_of(BOARD), st.st_size, st.st_mtime


def run(cmd):
    p = subprocess.run(cmd, cwd=PROJ, capture_output=True, text=True, timeout=900)
    return p.returncode, p.stdout, p.stderr


def main():
    # ── 0 · 前置自证: 板三证 + 三表 ──
    md5, size, mtime = board_state()
    if md5 != BOARD_MD5 or size != BOARD_SIZE or abs(mtime - BOARD_MTIME) > 1e-6:
        print("★板指纹变了 ⇒ 中止", file=sys.stderr)
        return 2
    for rel, want in TABLES.items():
        if md5_of(os.path.join(PROJ, rel)) != want:
            print("★真源表 %s md5 变了 ⇒ 中止" % rel, file=sys.stderr)
            return 2

    # ── 1 · 回滚源必须是干净的 (逐字等于签收基线) ──
    if not os.path.exists(SOURCE):
        print("★回滚源不存在: %s ⇒ 中止" % SOURCE, file=sys.stderr)
        return 2
    src_md5 = md5_of(SOURCE)
    src_size = os.path.getsize(SOURCE)
    want_md5, want_size = SIGNED["logs/iss428/c4_bucket_table_45.json"]
    if (src_md5, src_size) != (want_md5, want_size):
        print("★回滚源不干净: %s (%s, %d B) ≠ 签收基线 (%s, %d B) ⇒ 中止"
              % (SOURCE, src_md5, src_size, want_md5, want_size), file=sys.stderr)
        return 2
    print("★回滚源自证通过: %s = %s (%d B) = ISS-428 签收登记值"
          % (os.path.relpath(SOURCE, PROJ), src_md5, src_size))

    # ── 2 · CAS 守卫: 盘上必须是「被覆盖后的已知值」才允许回滚 ──
    cur_md5 = md5_of(TARGET)
    cur_size = os.path.getsize(TARGET)
    if (cur_md5, cur_size) == (want_md5, want_size):
        print("★幂等: 盘上已是签收基线 ⇒ 无需回滚")
    elif (cur_md5, cur_size) != OVERWRITTEN:
        print("★盘上是第三种值 (%s, %d B) ⇒ 中止 (不盲改)"
              % (cur_md5, cur_size), file=sys.stderr)
        return 3
    else:
        shutil.copy2(TARGET, BAK)
        tmp = TARGET + ".tmp"
        shutil.copy2(SOURCE, tmp)
        os.replace(tmp, TARGET)
        print("★已回滚: %s ⇒ %s (%d B)"
              % (cur_md5, md5_of(TARGET), os.path.getsize(TARGET)))

    # ── 3 · 落盘后自证 ──
    ok = True
    for rel, (want, wsz) in SIGNED.items():
        p = os.path.join(PROJ, rel)
        got, gsz = md5_of(p), os.path.getsize(p)
        good = (got == want and gsz == wsz)
        ok = ok and good
        print("  %s → %s (%d B) %s" % (rel, got, gsz, "✔" if good else "✘ 不等于签收基线"))

    md5b, sizeb, mtb = board_state()
    board_ok = (md5b == BOARD_MD5 and sizeb == BOARD_SIZE and abs(mtb - BOARD_MTIME) < 1e-6)
    print("★板三证: md5=%s size=%d mtime=%s %s"
          % (md5b, sizeb, mtb, "✔ 未变" if board_ok else "✘ 变了"))
    tab_ok = all(md5_of(os.path.join(PROJ, r)) == w for r, w in TABLES.items())
    print("★三张真源表: %s" % ("全部未变 ✔" if tab_ok else "✘ 有变的"))

    rc427, out427, _ = run([sys.executable, "SW/tools/check_sw_unc45_unjudgeable_closure.py"])
    rc424, out424, _ = run([sys.executable, "SW/tools/check_sw_unc45_fw_usage.py"])
    rc434, out434, _ = run([sys.executable, "SW/tools/check_c4_geometry_version.py"])
    print("★ISS-427 闸 (ISS-428 签收时的绿闸) rc=%d %s" % (rc427, "✔" if rc427 == 0 else "✘"))
    print("★ISS-424 闸 (ISS-428 签收时的绿闸) rc=%d %s" % (rc424, "✔" if rc424 == 0 else "✘"))
    print("★ISS-434 新闸 rc=%d (★按设计红在 T1/T2 = 权威表还没加戳 ⇒ 【红的是现状】★)" % rc434)

    if not (ok and board_ok and tab_ok and rc427 == 0 and rc424 == 0):
        print("★落盘自证失败 ⇒ 回滚到回滚前状态", file=sys.stderr)
        if os.path.exists(BAK):
            shutil.copy2(BAK, TARGET)
            print("★已恢复被覆盖版 (备份 %s)" % os.path.basename(BAK), file=sys.stderr)
        return 4

    print("✅ 回滚完成: 三个产物逐字回到 ISS-428 签收登记值 · 板三证未变 · 三表未变 · 两道旧闸仍绿")
    print("★备份: %s" % os.path.basename(BAK))
    return 0


if __name__ == "__main__":
    sys.exit(main())
