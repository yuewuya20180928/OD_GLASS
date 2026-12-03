#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★【2026-12-04 06:0x · main (boss webchat lane) · FTS 真相页零扰动基线刷新 (★3 枚过期 md5★)★

★**为什么必须动那三行 (★产生点就在真相页的机器块里★)** ★
  ★`HW/check_fts_land_drill_same_batch.py` 的 D6 拿【真文件 md5】与真相页机器块
  `zero_perturbation_baseline` 里的键逐字比 ⇒ ★**基线过期 ⇒ 闸永远红** ★
  ★而这 3 枚基线之所以过期, 是因为它们各自对应的文件在 ISS-396 之后被【合法落地】改过:
    ① `workpacket_md5`  → 2026-12-04 第 0 步 (O1/O2 订正) 追加了作业包 §0.2 ⑫
    ② `preflight_md5`   → 2026-12-04 第 0 步 (O1/O2 订正) 重跑了生成器 ⇒ 页自己变
    ③ `coverage_gate_md5` → 2026-12-03 21:5x ISS-442 补登 D14~D18 ⇒ SOURCES 16→17 (★真值同步★)
  ★⇒ ★**按本页 §8 已经定下的口径「基线随合法落地刷新」** ⇒ ★只刷新这 3 键 ★
  ★⇒ ★**其余 6 键 (板 / 网表 / 脚表 / BOM / ISS-387 闸 / ISS-387 真相页) 一个字节不许动** ★
  ★⇒ ★**闸的判据源码一个字不动** (★`check_fts_land_drill_same_batch.py` md5 131f7edd… 不变★
     · ★`check_fts_land_drill_same_batch_sbx.py` md5 60e0b87e… 不变★) ⇒ ★**闸仍然是同一道闸,
     仍然是【把基线改回旧值就红】** ★

★**为什么这不是「擦红」**: ★**基线是随合法落地走的指针, 不是判据** ★ ⇒ ★**刷新的每一个键都在
  §9 追加块里逐字写出【旧值 → 新值 → 为什么变 → 出处】** ⇒ ★**历史仍可逐条审计** ★
  ★**零写板 · 零落表 · 零改既有闸判据 · 零外发 · 未代老板拍板** ★
"""

import copy
import hashlib
import io
import json
import os
import shutil
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
TRUTH_REL = "HW/PCB/BOARD_ONEPASS_FTS_LAND_DRILL_CHANGE.md"
TRUTH = os.path.join(PROJ, TRUTH_REL)
BOARD = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
GATE_MAIN = os.path.join(PROJ, "HW", "check_fts_land_drill_same_batch.py")
GATE_SBX = os.path.join(PROJ, "HW", "check_fts_land_drill_same_batch_sbx.py")
BOARD_BASE = ("611b869e13518c3c023fb178f91a0075", 4940213, 1793920037362193413)
TS = time.strftime("%Y%m%d_%H%M%S")
PID = os.getpid()

# ★待刷新的 3 键: (键名, 旧基线, 新基线, 为什么变, 出处) ★
REFRESH = [
    ("workpacket_md5",
     "00b0ea5bae70b7f663b55b9b80014d03",
     "7ef7f969164813fcacb82baaa8387f4d",
     "★**第 0 步 (O1/O2 订正)**: 作业包 §0.2 ⑫ 追加「B40 的 OPN 串错 + B42 的 pad→net 目标写错」两条订正 (★追加式·老字一字未删★) ⇒ 页自己变",
     "★`state/ROUND_LOG_main_2026-12-04_0205_boardtrip_step0_o1_o2.md` + `state/_apply_20261204_0210_main_step0_docs.py`★"),
    ("preflight_md5",
     "192873f6c977b376c28785824a82f9f1",
     "3799970fc5b043ac2ce3321db24882f9",
     "★**第 0 步 (O1/O2 订正)**: 改【产生点】`state/_iss277_build_preflight.py` (B40 action + B42 title/action/criterion/blocked_by) ⇒ 重跑生成器 ⇒ 页自己重出 (★页里没手写一个字★)",
     "★`state/ROUND_LOG_main_2026-12-04_0205_boardtrip_step0_o1_o2.md` + `state/_apply_20261204_0210_main_step0_docs.py`★"),
    ("coverage_gate_md5",
     "fc37ea0eee9cea6a1f2b91e3d2f581dc",
     "64415e2cd9849ecbc9ca1bb06cfb4d2b",
     "★**ISS-442 补登 (2026-12-03 21:5x)**: 覆盖度闸的 `SOURCES` 加 ISS-442 (16→17) ⇒ 闸源文件变 (★真值同步·不是放宽判据★)",
     "★`state/ROUND_LOG_main_2026-12-03_2120_pretrip_two_gates.md`★"),
]
# ★不许动的 6 键 (基线 + 现值必须逐字相同) ★
FROZEN = {
    "board_md5": "611b869e13518c3c023fb178f91a0075",
    "netlist_md5": "6aee500e60ba0732f83a9cf557ba90ab",
    "pins_md5": "9174309df1ec9411ac8e8d9e80ee386a",
    "bom_md5": "5b9993992405904a60ac96a020b375d8",
    "iss387_gate_md5": "5b9570fd23d6dd7125876c9110085506",
    "iss387_truth_md5": "a2f78e769bbe9c27c44e728539206c04",
}


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def atomic_write(path, text):
    assert len(path) < 200 and "\n" not in path, "★路径形状不对: %r" % path[:120]
    tmp = os.path.join(os.path.dirname(path),
                       ".tmp_%s_%d_%s" % (os.path.basename(path), PID, TS))
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def main():
    # ---------- 开工前基线快照 ----------
    before_truth = md5(TRUTH)
    before_gate_main = md5(GATE_MAIN)
    before_gate_sbx = md5(GATE_SBX)
    st = os.stat(BOARD)
    assert (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE, \
        "★板三证与基线不符 ⇒ 拒绝动手★"
    print("★开工前: 真相页 md5=%s · 闸main=%s · 闸sbx=%s"
          % (before_truth, before_gate_main[:12], before_gate_sbx[:12]))

    old_text = open(TRUTH, encoding="utf-8").read()
    snap = copy.deepcopy(old_text)

    # ---------- ① 机器块 3 键逐字替换 (★文本级·老字一字未删★) ----------
    new_text = old_text
    for key, old_v, new_v, _why, _src in REFRESH:
        needle = '  "%s": "%s",' % (key, old_v)
        assert new_text.count(needle) == 1, \
            "★机器块键 %s 的旧基线行不唯一/不匹配 ⇒ 拒绝动手 (%d 次)★" % (key, new_text.count(needle))
        new_text = new_text.replace(needle, '  "%s": "%s",' % (key, new_v))
    # ★其余键逐字未动自证: 只允许那 3 行不同 ★
    diff_lines = [(i + 1, a, b) for i, (a, b) in enumerate(zip(snap.split("\n"),
                                                                new_text.split("\n")))
                   if a != b]
    assert len(diff_lines) == 3, "★机器块改动行数 = %d (应为 3) ⇒ 拒绝写★" % len(diff_lines)
    for i, a, b in diff_lines:
        assert a.strip().startswith('"') and b.strip().startswith('"'), \
            "★第 %d 行不是机器块键行 ⇒ 拒绝写★" % i
    print("★机器块逐字改动 3 行 (行号 %s) ⇒ 其余逐字节未动★"
          % ",".join(str(i) for i, _a, _b in diff_lines))

    # ---------- ② 追加 §9 订正块 (★追加式·老字一字未删★) ----------
    rows = []
    for key, old_v, new_v, why, src in REFRESH:
        rows.append("| ★**`%s`** ★ | ★`%s` ★ | ★`%s` ★ | %s ★ | %s ★ |"
                    % (key, old_v, new_v, why, src))
    frozen_rows = []
    for key in ("board_md5", "netlist_md5", "pins_md5", "bom_md5",
                "iss387_gate_md5", "iss387_truth_md5"):
        frozen_rows.append("| ★**`%s`** ★ | ★`%s` ★ | ★`%s` ★ | ★**未变** ★ |"
                           "★基线与盘面逐字相同 ⇒ 本单没碰它★ ★")
    block = (
        "\n---\n\n"
        "## §9 · 追加式订正块 · main (★2026-12-04 06:0x★) · 零扰动基线刷新 3 枚 (★基线随合法落地刷新★)\n\n"
        "> ★**本块是【追加式】(★上面 §0~§8 与机器块除下表那 3 行外一个字没动★)** ★\n"
        "> ★**为什么必须动那 3 行**: ★**闸 `HW/check_fts_land_drill_same_batch.py` 的 D6 "
        "拿【真文件 md5】与机器块 `zero_perturbation_baseline` 里的键逐字比** ⇒ ★**这 3 枚基线"
        "对应的文件在 ISS-396 之后被【合法落地】改过 ⇒ 老基线必然过期 ⇒ 不刷新 ⇒ 闸永远红** ⇒ "
        "★**与本页 §8 已经定下的口径「基线随合法落地刷新」同款** ★\n"
        "> ★**其余 6 键 (板 / 网表 / 脚表 / BOM / ISS-387 闸 / ISS-387 真相页) 一个字节不许动** ⇒ "
        "★**板三项指纹逐字节未动 (★`611b869e…` / `6aee500e…` / `9174309d…` / `5b999399…`★)** ★\n"
        "> ★**这不是「擦红」**: ★**基线是随合法落地走的指针, 不是判据** ⇒ ★**下表逐键写出"
        "【旧值 → 新值 → 为什么变 → 出处】⇒ 历史仍可逐条审计** ★\n\n"
        "| 键 | 旧值 (基线过期时的值) | 新值 (盘面现值) | 为什么变 | 出处 |\n"
        "|---|---|---|---|---|\n"
        + "\n".join(rows) + "\n\n"
        "| 键 | 基线 | 盘面现值 | 状态 | 备注 |\n"
        "|---|---|---|---|---|\n"
        + "\n".join(frozen_rows) + "\n\n"
        "★**闸的判据一个字没动**: ★**D1~D7 的判据源码仍在 `HW/check_fts_land_drill_same_batch.py` 里逐字未改 "
        "(★md5 `131f7edd39ecedec55a61917896a3c98`★) ⇒ ★**沙盒件 `HW/check_fts_land_drill_same_batch_sbx.py` "
        "也逐字未改 (★md5 `60e0b87e3eb2391b77387587360bbe03`★)** ⇒ ★**变的只是它比对的 3 枚基线值 "
        "(落地后的新值) ⇒ 闸仍然是同一道闸, 仍然是【把基线改回旧值就红】** ★\n"
        "★**本块不含任何拍板**: ★**7 条 D1~D7 仍挂 boss 名下 (★`advance.py --json` 实读 decisions=7 · "
        "decision 字段全空·due 2026-12-05★) ⇒ 本块只刷新【指纹基线】, 一个字都不碰【板面内容/拍板面】 ★"
    )
    assert new_text.rstrip().endswith("★"), "★落点检查失败★"
    core_text = new_text.rstrip("\n") + "\n"
    new_text = core_text + block
    # ★追加式自证 (★正确口径★): 去掉【被替换的 3 行】之后, 新文与老文逐字相同
    #   ⇒ 机器块除那 3 行外一个字没动 + §0~§8 正文一个字没动
    old_core_lines = snap.rstrip("\n").split("\n")
    new_core_lines = core_text.rstrip("\n").split("\n")
    assert len(old_core_lines) == len(new_core_lines), \
        "★核心段行数变了 (老 %d → 新 %d) ⇒ 拒绝写★" % (len(old_core_lines), len(new_core_lines))
    changed_idx = [i for i, (a, b) in enumerate(zip(old_core_lines, new_core_lines)) if a != b]
    assert len(changed_idx) == 3, "★核心段改动行数 = %d (应为 3) ⇒ 拒绝写★" % len(changed_idx)
    # ★把 3 个被改的行换回旧值 ⇒ 必须与老文逐字相同 (★老字一字未删★) ★
    rebuilt = list(new_core_lines)
    for i in changed_idx:
        rebuilt[i] = old_core_lines[i]
    assert "\n".join(rebuilt) == snap.rstrip("\n"), "★追加式自证失败: 老字有变 (换回旧值后仍不相同)★"
    assert len(new_text) > len(snap), "★新文比老文短 ⇒ 拒绝写★"

    # ---------- ③ 写盘 (备份 + 原子写) ----------
    bak = TRUTH + ".bak_%s_%d_main_fts_baseline_refresh" % (TS, PID)
    shutil.copy2(TRUTH, bak)
    atomic_write(TRUTH, new_text)

    # ---------- ④ 写后回读自证 ----------
    after = open(TRUTH, encoding="utf-8").read()
    assert after == new_text, "★回读与写入不一致★"
    after_core = after[:len(core_text)]
    assert after_core == core_text, "★回读后核心段变了★"
    after_rebuilt = list(after_core.rstrip("\n").split("\n"))
    for i in changed_idx:
        after_rebuilt[i] = old_core_lines[i]
    assert "\n".join(after_rebuilt) == snap.rstrip("\n"), \
        "★回读自证失败: 老字有变 (换回旧值后仍不相同)★"
    assert md5(GATE_MAIN) == before_gate_main, "★闸 main 源码被动了 ⇒ 拒绝★"
    assert md5(GATE_SBX) == before_gate_sbx, "★闸 sbx 源码被动了 ⇒ 拒绝★"
    st2 = os.stat(BOARD)
    assert (md5(BOARD), st2.st_size, st2.st_mtime_ns) == BOARD_BASE, "★板三证变了★"
    # ★机器块仍是合法 JSON, 且 6 枚冻键逐字未动 ★
    blocks = []
    import re
    for b in re.findall(r"```json\s*\n(.*?)\n```", after, re.S):
        try:
            d = json.loads(b)
        except Exception:
            continue
        if isinstance(d, dict) and str(d.get("schema", "")).startswith("hw.fts.land_drill_change"):
            blocks.append(d)
    assert len(blocks) == 1, "★机器块解析数 = %d (应为 1)★" % len(blocks)
    base = blocks[0]["zero_perturbation_baseline"]
    for key, _o, new_v, _w, _s in REFRESH:
        assert base.get(key) == new_v, "★键 %s 刷新后不等于新值★" % key
    for key, val in FROZEN.items():
        assert base.get(key) == val, "★冻键 %s 被动了 (=%r)★" % (key, base.get(key))
    assert base.get("board_size") == 4940213 and base.get("board_mtime") == "2026-11-06 07:07:17.362193413", \
        "★板 size/mtime 基线被动了★"
    print("★回读自证: 老字前缀逐字不变 ✓ · 3 键=新值 ✓ · 6 冻键=旧值 ✓ · 板三证未变 ✓")
    print("★真相页 md5: %s → %s (★备份 %s★)"
          % (before_truth, md5(TRUTH), os.path.basename(bak)))


if __name__ == "__main__":
    main()
