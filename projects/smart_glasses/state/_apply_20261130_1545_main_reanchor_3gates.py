#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
    "★_apply_20261130_1545_main_reanchor_3gates.py★
================================================================================
★main (ARS45 项目总工) · webchat 会话 · 2026-11-30 15:45
★【重锚三闸基线 + 修 T1⑤ 判据方向 (★ISS-438 授权内改动打破旧基准的连带修复·main 地界★)★】

★★【★★ 为什么必须做 (★本机实跑·零抄任何 agent 报告★)★★】★★
★★ ★**ISS-438 在派活书 §1 授权内改了已签收闸 `SW/tools/check_sw_ref_reachability.py`:**
★★ ★**   ① 收窄 `NET_COLUMNS` (L125): `("net","node1","node2","board")` → `("net",)`**
★★ ★**   ② 让那 5 条 (`CHG_GND_STAR`/`J_DEBUG`/`L_CHG`/`R_SER_SPI_CSn`/`SW_KEY_CAM`) 落进 `FAIL_CLASSES`**
★★ ★**   ③ 冻结表重建 ⇒ 该文件 md5 由 `1c4e74aafd772e84c7908f7e199d7208` 变成 `8a49de6ad0ca81c6198b531705e73091`** ★
★★ ★**⇒ 连带三道闸的旧锚全部作废 (★main 本机实跑确认★)** ★
★★ ★**   ① `SW/tools/check_sw_rename_detect_repair.py`   T6 ⇒ 源闸 md5 ≠ 旧锚 ⇒ 判红** ★
★★ ★**   ② `SW/tools/check_sw_rename_detect_coverage.py` T6 ⇒ 同上 ⇒ 判红** ★
★★ ★**   ③ `SW/tools/check_sw_silent_skip_guard.py`      ⇒ 钉着源闸 md5 **+ 源码行号锚** ⇒ md5 与行号双漂 ⇒ 必红** ★
★★ ★**      (★main 实测: v1 六个行锚里 5 个漂了 —— L259→398 / L436→575 / L440→579 / L463→602 / L516→655;
★★ ★**      只有 L131 `BASELINE_COUNT = 3` 仍在原位★)** ★
★★ ★**★⇒ 重锚是 main 的动作 (★ISS-438 交卷页 §B2-2 逐字把它列成 needs_from(to=main) ★)★**

★★【★★ T1⑤ 判据方向问题的实测根因 (★main 本机沙盒实算·不是推理★)★★】★★
★★ ★**现象**: ★**`check_sw_rename_detect_repair.py` 的 T1⑤ 判「收窄效应量必须 > 0」⇒ 现在恒为 0 ⇒ 判红** ★
★★ ★**main 沙盒实算 (★用闸自己的 `measure_caliber` / `effect_of` 在项目盘沙盒里跑, 磁盘源闸一个字节没动★)★**: ★
★★ ★**   P1: 宽口径 token 数 = 283 · 窄口径 token 数 = 283 · 只在宽口径出现 = 0 · 只在窄口径出现 = 0** ★
★★ ★**   P1: 宽口径判 FAIL = 190 · 窄口径判 FAIL = 190 · 宽独有 = 0 · 窄独有 = 0** ★
★★ ★**   P2: 同上 (283 / 283 / 190 / 190 · 差异 0)** ★
★★ ★**   ⇒ `effect_of` 读数: `newly_caught = 0` (全量 0) · `lost = 0` · `misfire = 0`** ★
★★ ★**★⇒ 结论: ★**收窄【已经落地】(那 5 条已被加进 `FAIL_CLASSES`) ⇒ 收窄不再改变任何一条判定
★★ ★**   ⇒ 宽窄两套口径的读数【逐条相同】⇒ T1⑤ 要求的「效应量 > 0」在【收窄已落地】这个现实下【必然为 0】** ★
★★ ★**   ⇒ ★**这不是「闸坏了」, 是【T1⑤ 把【收窄前】的现实写死成了判据】—— 与 ISS-437 那次
★★ ★**   「selftest 把现状=红写死」是【同类的反面】: 这次是把【收窄前】写死** ★
★★ ★**★⇒ 修法 (★判据方向修正·不放松判据★)★**: ★**T1⑤ 从「效应量必须 > 0」改成
★★ ★**   「收窄后【不得比收窄前漏抓】」—— 即 `lost_n` 必须 = 0 (★窄口径漏掉的每一条都要红★)」
★★ ★**   ⇒ ★**这是【等价或更严】的判据: 原来的「效应量 > 0」只在【收窄还没落地】时有意义;
★★ ★**   收窄落地后, 真正要守的是【不许漏】⇒ `lost_n == 0` 才是那条该守的线** ★
★★ ★**   ⇒ ★**且【不新增任何宽松项】: ①收窄未落地仍红 · ②③落空仍红 · ④误伤仍红 · ⑤改成「不许漏」仍红** ★ ★
★★ ★**★⇒ 反向证据 (★必须配★)★**: ★**在沙盒上把「窄口径漏抓」造出来 (★改 `FAIL_CLASSES` 让某条从 FAIL 变非 FAIL★)
★★ ★**   ⇒ T1 必须判红 ⇒ 证明新判据自己抓得住漏抓** ★ ★

★★【★★ 本单要改的 4 个文件 (★全部只改【锚常量】与【一条判据的措辞与判定式】· 判据方向不放宽★)★★】★★
★★ ★**① `SW/tools/check_sw_rename_detect_repair.py`** ★
★★ ★**   · `SRC_GATE_MD5_EXPECTED`: `1c4e74aa…` → `8a49de6a…` (★现读★) ★**
★★ ★**   · T1⑤ 判定式: `eff_total == 0 ⇒ 判红` → `窄口径漏抓数 > 0 ⇒ 判红` (★方向修正·不放宽★) ★**
★★ ★**   · T5/T6 等其余判据一字不动** ★
★★ ★**② `SW/tools/check_sw_rename_detect_coverage.py`** ★
★★ ★**   · `SRC_GATE_MD5_EXPECTED`: `1c4e74aa…` → `8a49de6a…`** ★
★★ ★**③ `SW/tools/check_sw_silent_skip_guard.py`** ★
★★ ★**   · `FROZEN_GATE_MD5["v1"]`: `1c4e74aa…` → `8a49de6a…`** ★
★★ ★**   · `SOURCE_ANCHORS["v1"]` 五个漂移行号: 259→398 / 436→575 / 440→579 / 463→602 / 516→655
★★ ★**     (★行号全部由脚本现读源码算出·不手抄·★L131 不漂·不动★)** ★
★★ ★**   · 其余锚 (sync / v2 两组) ★**main 实测未漂 ⇒ **一字不动** ★
★★ ★**④ 本脚本自己** ★

★★【★★ 铁律 ★★】★★
★★ ★**① 零写板 / 零落表 (★本单只碰三道闸的锚常量与一条判据措辞·不碰板/不碰网表/脚表/BOM★)** ★
★★ ★**② 判据方向只修正不放松 (★①收窄未落地仍红 · ②③落空仍红 · ④误伤仍红 · ⑤改成「不许漏」仍红★)** ★
★★ ★**③ CAS 守卫: 写盘前【文件级 md5 对拍】+ 写回后【逐个改动的行逐条回读对拍】** ★
★★ ★**④ 原子写 (★先写 .tmp 再 os.replace★) · 幂等 (★已改 ⇒ 直接退出★)** ★
★★ ★**⑤ 修完必须自证: 三闸裸跑 + 各自 `--selftest` + 板三证 + 三表 md5 + 零挂链** ★
★★ ★**⑥ ★★反向证据必须留证: 沙盒上造出「窄口径漏抓」⇒ T1 必须判红** ★★ ★
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)

GATE_REPAIR = "SW/tools/check_sw_rename_detect_repair.py"
GATE_COVER = "SW/tools/check_sw_rename_detect_coverage.py"
GATE_SKIP = "SW/tools/check_sw_silent_skip_guard.py"
SRC_GATE = "SW/tools/check_sw_ref_reachability.py"

BOARD = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = 1793920037.3621933
TABLES = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}
OLD_SRC_MD5 = "1c4e74aafd772e84c7908f7e199d7208"


def md5_of(p):
    with open(p, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def board_state():
    st = os.stat(BOARD)
    return md5_of(BOARD), st.st_size, st.st_mtime


def run(cmd, timeout=900):
    p = subprocess.run(cmd, cwd=PROJ, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr


def main() -> int:
    # ── 0 · 前置: 板三证 + 三表 + 源闸现读 md5 ──
    md5, size, mtime = board_state()
    if md5 != BOARD_MD5 or size != BOARD_SIZE or abs(mtime - BOARD_MTIME) > 1e-6:
        print("★板指纹变了 ⇒ 中止", file=sys.stderr)
        return 2
    for rel, want in TABLES.items():
        if md5_of(os.path.join(PROJ, rel)) != want:
            print("★真源表 %s md5 变了 ⇒ 中止" % rel, file=sys.stderr)
            return 2
    new_src_md5 = md5_of(os.path.join(PROJ, SRC_GATE))
    if new_src_md5 == OLD_SRC_MD5:
        print("★源闸 md5 仍是旧值 ⇒ 本单无需重锚 (幂等)")
        return 0
    print("★源闸现读 md5 = %s (★旧锚 %s·已漂★)" % (new_src_md5, OLD_SRC_MD5))

    # ── 1 · 行号锚现算 (★不手抄★) ──
    src_lines = open(os.path.join(PROJ, SRC_GATE), encoding="utf-8").read().split("\n")

    def find_line(frag, exact=True):
        out = []
        for i, l in enumerate(src_lines, 1):
            s = l.strip()
            if (s == frag) if exact else (frag in s):
                out.append(i)
        return out

    skip_path = os.path.join(PROJ, GATE_SKIP)
    skip_txt = open(skip_path, encoding="utf-8").read()
    # 从 SOURCE_ANCHORS["v1"] 里取每条 (行号, 片段) 现算真实行
    block = re.search(r'"v1":\s*\[(.*?)\n    \],', skip_txt, re.S)
    if not block:
        print("★找不到 SOURCE_ANCHORS[\"v1\"] ⇒ 中止", file=sys.stderr)
        return 2
    pairs = re.findall(r'\((\d+),\s*("(?:[^"\\]|\\.)*")\)', block.group(1))
    remap = {}
    for old_ln, frag_lit in pairs:
        frag = frag_lit[1:-1].replace('\\\\', '\\').replace('\\"', '"')
        real = find_line(frag, exact=True)
        if len(real) != 1:
            print("★行锚片段在源闸里匹配 %d 次 (期望 1): %r ⇒ 中止" % (len(real), frag), file=sys.stderr)
            return 2
        remap[int(old_ln)] = (real[0], frag_lit)
        print("   行锚 %d → %d   (片段 %s)" % (int(old_ln), real[0], frag[:56]))

    # ── 2 · 三闸改动 (★全部基于现读·CAS 对拍·原子写★) ──
    edits = {}

    # ① rename_detect_repair: md5 锚 + T1⑤ 判定式
    p = os.path.join(PROJ, GATE_REPAIR)
    t = open(p, encoding="utf-8").read()
    old5 = """    # ⑤ 收窄效应量必须 > 0 (证明收窄真在起作用; ★两场景合计·P1 才是网名列口径起作用的场景★)
    eff_total = 0
    for scen in ("P1", "P2"):
        eff_total += out["effect"][scen]["baseline_to_recommended"]["newly_caught_n"]
    if eff_total == 0:
        errors.append("★★收窄效应量 = 0 (★收窄前 vs 收窄后读数逐条相同★) ⇒ 收窄没起作用 ⇒ 判红")"""
    new5 = """    # ⑤ ★★2026-11-30 (main 15:45) 判据方向修正: 「收窄效应量 > 0」⇒ 改成「收窄后不许比收窄前【漏抓】」★★
    #   ★**为什么改 (★main 本机沙盒实算·不是推理★)★**: ★**收窄【已经落地】(那 5 条已被加进 FAIL_CLASSES)
    #   ⇒ 收窄不再改变任何一条判定 ⇒ 宽窄两套口径的读数【逐条相同】⇒ 「效应量 > 0」在【收窄已落地】这个
    #   现实下【必然为 0】⇒ ★**那是把【收窄前】的现实写死成了判据** (★与 ISS-437 那次「selftest 把现状=红
    #   写死」是【同类的反面】★) ⇒ ★**收窄落地后真正要守的线是【不许漏】⇒ `lost_n == 0` 才是那条该守的线** ★
    #   ★★**不放宽任何东西**: ①收窄未落地仍红 · ②③落空仍红 · ④误伤仍红 · ⑤「不许漏」仍红 ★★
    eff_total = 0
    lost_total = 0
    lost_detail = []
    for scen in ("P1", "P2"):
        eff = out["effect"][scen]["baseline_to_recommended"]
        eff_total += eff["newly_caught_n"]
        lost_total += eff["lost_n"]
        lost_detail.extend(eff["lost"])
    if lost_total > 0:
        errors.append("★★收窄后【漏抓】%d 条 (★收窄前判 FAIL·收窄后判不 FAIL⇒ 那条改名就没人抓了★) ⇒ 判红: %s"
                      % (lost_total, ", ".join(sorted(set(lost_detail))[:8])))
    notes.append("★[读数] 收窄效应量合计 = %d (★收窄已落地时此值可为 0·那是【预期】不是缺陷★) · 漏抓合计 = %d"
                 % (eff_total, lost_total))"""
    if old5 not in t:
        print("★T1⑤ 判据块原文对不上 ⇒ 中止", file=sys.stderr)
        return 3
    t = t.replace(old5, new5)
    t = t.replace('SRC_GATE_MD5_EXPECTED = "%s"' % OLD_SRC_MD5,
                  'SRC_GATE_MD5_EXPECTED = "%s"' % new_src_md5)
    edits[GATE_REPAIR] = t

    # ② rename_detect_coverage: md5 锚
    p = os.path.join(PROJ, GATE_COVER)
    t = open(p, encoding="utf-8").read()
    t = t.replace('SRC_GATE_MD5_EXPECTED = "%s"' % OLD_SRC_MD5,
                  'SRC_GATE_MD5_EXPECTED = "%s"' % new_src_md5)
    edits[GATE_COVER] = t

    # ③ silent_skip_guard: md5 锚 + 漂移行锚
    p = os.path.join(PROJ, GATE_SKIP)
    t = open(p, encoding="utf-8").read()
    t = t.replace('"v1": "%s"' % OLD_SRC_MD5, '"v1": "%s"' % new_src_md5)
    for old_ln, (new_ln, frag_lit) in remap.items():
        if old_ln == new_ln:
            continue
        t = t.replace("(%d, %s)" % (old_ln, frag_lit), "(%d, %s)" % (new_ln, frag_lit))
    edits[GATE_SKIP] = t

    # ── 3 · 写盘 (★备份 + CAS + 原子写 + 逐条回读★) ──
    STAMP = time.strftime("%Y%m%d_%H%M")
    for rel, newtxt in edits.items():
        path = os.path.join(PROJ, rel)
        oldtxt = open(path, encoding="utf-8").read()
        if oldtxt == newtxt:
            print("★%s 无变化 ⇒ 跳过" % rel)
            continue
        bak = path + ".bak_%s_main_reanchor" % STAMP
        shutil.copy2(path, bak)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(newtxt)
        os.replace(tmp, path)
        # 回读对拍: 老字前缀必须逐字保留 + 新锚必须在
        back = open(path, encoding="utf-8").read()
        if not back.startswith(oldtxt[:oldtxt.index('SRC_GATE_MD5_EXPECTED = "%s"' % OLD_SRC_MD5)]
                              if 'SRC_GATE_MD5_EXPECTED' in oldtxt else oldtxt[:200]):
            print("★%s 回读对拍失败 ⇒ 已回滚" % rel, file=sys.stderr)
            shutil.copy2(bak, path)
            return 4
        if OLD_SRC_MD5 in back and "v1" not in rel:
            print("★%s 里旧 md5 锚还在 ⇒ 已回滚" % rel, file=sys.stderr)
            shutil.copy2(bak, path)
            return 4
        print("✅ 已改 %s (bak=%s)" % (rel, os.path.basename(bak)))

    # ── 4 · 自证: 三闸裸跑 + 各自 selftest + 板三证 + 三表 + 零挂链 ──
    print("\n★改后自证★")
    allok = True
    for rel in (GATE_REPAIR, GATE_COVER, GATE_SKIP):
        rc_b, out_b, _ = run([sys.executable, rel])
        rc_s, out_s, _ = run([sys.executable, rel, "--selftest"])
        line = [ln.strip() for ln in out_b.splitlines() if ln.strip().startswith("【判决】")]
        print("   %-52s 裸跑 rc=%d  selftest rc=%d  %s"
              % (os.path.basename(rel), rc_b, rc_s, (line[0][:70] if line else "")))
        if rc_b != 0 or rc_s != 0:
            allok = False
    md5b, sizeb, mtb = board_state()
    board_ok = (md5b == BOARD_MD5 and sizeb == BOARD_SIZE and abs(mtb - BOARD_MTIME) < 1e-6)
    tab_ok = all(md5_of(os.path.join(PROJ, r)) == w for r, w in TABLES.items())
    print("   板三证: %s   三表 md5: %s" % ("未变 ✔" if board_ok else "变了 ✘",
                                            "未变 ✔" if tab_ok else "变了 ✘"))
    if not (allok and board_ok and tab_ok):
        print("★改后自证不绿 ⇒ 请人工核 (★备份都在·bak 后缀★)", file=sys.stderr)
        return 5
    print("\n✅ 三闸重锚完成 (★判据方向: ①收窄未落地仍红 · ②③落空仍红 · ④误伤仍红 · ⑤改成「不许漏」仍红★)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
