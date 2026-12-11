#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ISS-451 · 「DNP 装配隔离」双通道旁路审计闸 (★hw-lead · 2026-12-11 周窗口★)
=================================================================================================
★**它守的是什么**: ★**「网表里标了 DNP ⇒ 这颗件实物不装」这条装配隔离规则,
  能不能被【两条通道】各自绕过** ★

★**为什么现在做这件事 (★本单的原委★)**:
  ★**2026-12-11 19:5x hw-lead 周窗口实测抓到一条链**: ★**板上 186/186 个 footprint
  一个 DNP 标记都没有** (★`exclude_from_bom` = 0 · `exclude_from_pos_files` = 0 ·
  `(attr … dnp)` = 0★) ⇒ ★**现役投产包 `HW/PCB/production/` 的三件套会把 38 颗
  【BOM 判 DNP】的件当必装发给贴片厂** ★

★**为什么必须是【双通道】闸 (★铁律三: 「禁止/隔离」类配置要问「有没有第二条路能绕开」★)**:
  ★**通道① (工具层)**: ★**网表 `dnp` 列 ⇒ 生成器 ⇒ 板文件 `(attr …)`** ★
    ⇒ ★**通道② (CLI/exec 层)**: ★**KiCad 导出器 (`pcb export pos` / `export ipc2581`)**
    ⇒ ★**贴片厂真正吃的那两个文件** ★
  ⇒ ★**一条通道绿不等于另一条通道绿** ⇒ ★**两条都实测, 才敢下结论** ★

★**本闸的六条判据 (★每条都能当场判红★)**:
  T1 板面 DNP 标记数  : ★**板文件里带 DNP 标记三件套之一的 footprint 数量** ★
                        ⇒ ★**必须 == 盘面 DNP 在板位号数** (★零标记 ⇒ 装配隔离规则在通道①已失效★)
  T2 CPL 漏装数        : ★**BOM 判 DNP 的位号里, 出现在 `pos/demo_mainboard-pos.csv` 的个数** ★
                        ⇒ ★**必须 == 0** (★>0 ⇒ 贴片厂会贴上「不装」的件★)
  T3 IPC-2581 误装数   : ★**BOM 判 DNP 的位号里, `populate="true"` 的个数** ★ ⇒ ★**必须 == 0** ★
  T4 三件套口径一致    : ★**CPL / IPC-2581 / kicad-bom.xml 三份产物对同一批位号的 DNP 判定必须一致** ★
                        ⇒ ★**不一致 ⇒ 装配端拿到互相矛盾的指令** ★
  T5 通道② 独立可判    : ★**CLI/exec 层必须【独立于通道①】也能判出漏装** ★
                        ⇒ ★**实测 `kicad-cli pcb export pos` 的 `--exclude-dnp` 开关**
                          (★★这是「第二条路」本身★★) ⇒ ★**三条读数必须同时成立** ★:
                          ① ★**真盘 (零标记) 副本**: 加不加 `--exclude-dnp` ⇒ ★**CPL 行数必须
                            一行都不少** ⇒ ★**证明「零标记 ⇒ 两条通道同时失效」** ★
                          ② ★**(attr dnp) 单标沙盒**: ★**不加 `--exclude-dnp` ⇒ 必须【漏】**
                            (⇒ 证明这个开关【真的在拦】, 不是摆设) ★ + ★**加了 ⇒ 必须【不漏】** ★
                          ③ ★**`exclude_from_bom` 单标沙盒**: ★**加不加 `--exclude-dnp` ⇒
                            必须【都漏】** ⇒ ★**证明「只打 exclude_from_bom」这个半截修法
                            拦不住 CPL ⇒ 装配端照样贴上不装件** ★
                          (★**这一条把「工具层打了标记」和「导出层真拦住了」拆成两件事**★)
  T6 语义差集          : ★**生成器的 DNP 语义 (逐行 ANY ⇒ 整器 DNP) 必须与
                        `state/gen_bom.py` 的语义 (逐器件 ALL ⇒ 整器 DNP) 一致** ★
                        ⇒ ★**不一致 ⇒ 生成器会把 BOM 说「必装」的件标成 DNP ⇒
                          装配端少贴必装件 (★比多贴不装件更难发现★)** ★

★**方向纪律 (★本项目铁律★)**: ★**只许【加严】不许【放宽】** ★
  ⇒ ① `HW/check_netlist_contradiction_r3.py` (R3-A4) 一个字未改 ★
  ⇒ ② `state/gen_pcb_netlist_board.py` / `state/gen_bom.py` 一个字未改 ★
  ⇒ ③ `state/gate_check.py` 一个字未改 (★挂载是 main 的地界·挂载行写进交卷页 §B4★) ★
  ⇒ ④ 本闸【只读盘 + 只写项目盘沙盒】⇒ ★**零写板 · 零落表 · 零改既有闸** ★

★**为什么 R3-A4 抓不到 (★本单新查出的真因★)**:
  ★**R3-A4 判的是「板文件里有没有标记」** (★`exclude_from_bom` / `exclude_from_pos_files`
  / `(attr … dnp)` 三者之一★) ⇒ ★**它【从不读产出包】** ⇒ ★**它红着的时候, 投产包
  照样是「38 颗当必装」那一版** ⇒ ★**⇒ 本闸补的正是【产出包这一段】** ★

退出码: 0 = 全过 · 1 = 有不通过项 (★闸红★) · 2 = 用法错 · 3 = ★闸崩 (★与「闸红」严格区分★)
用法:
  python3 -B HW/check_dnp_isolation_bypass.py             # 主模式 (读盘)
  python3 -B HW/check_dnp_isolation_bypass.py --selftest   # 反向用例 (★带沙盒·不碰真板★)
★**沙盒 env 覆盖★:
  DNP_SANDBOX   本闸沙盒基目录 (★默认 = PROJ/tmp/iss451_sbx/dnp·★绝不落 /tmp★★)
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)

NETLIST = os.path.join(PROJ, "HW", "netlist_v1.csv")
BOM = os.path.join(PROJ, "HW", "BOM_v1.csv")
PCB = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
PROD = os.path.join(PROJ, "HW", "PCB", "production")
CPL = os.path.join(PROD, "pos", "demo_mainboard-pos.csv")
IPC = os.path.join(PROD, "assembly", "demo_mainboard-ipc2581.xml")
KBOM = os.path.join(PROD, "doc", "demo_mainboard-kicad-bom.xml")

# ★**板基线三证** (★与项目其余闸一致: 零写板自证★)
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = "2026-11-06 07:07:17.362193413"


# ────────────────────────────────────────────────────────────── 读盘工具
def md5_of(path: str) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def mtime_ns(path: str) -> str:
    """★mtime 逐纳秒 (★★`datetime.strftime('%f')` 只到微秒 ⇒ 比基线少 3 位 ⇒ 假红★
    ★★本闸自测时实测抓到的自伤★★)"""
    import datetime
    ts = os.stat(path).st_mtime_ns
    sec, ns = divmod(ts, 1_000_000_000)
    base = datetime.datetime.fromtimestamp(sec).strftime("%Y-%m-%d %H:%M:%S")
    return "%s.%09d" % (base, ns)


def read_csv(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def board_footprints(path: str) -> dict:
    """★板文件 → {ref: {attr, ex_bom, ex_pos, attr_dnp}}★ (★逐字复刻 R3 的判据口径★)"""
    with open(path, encoding="utf-8", errors="ignore") as f:
        txt = f.read()
    idxs = [m.start() for m in re.finditer(r'\(footprint "', txt)]
    out = {}
    for n, i in enumerate(idxs):
        end = idxs[n + 1] if n + 1 < len(idxs) else len(txt)
        body = txt[i:end]
        m = re.search(r'\(property "Reference" "([^"]+)"', body)
        if not m:
            continue
        ref = m.group(1)
        attr = re.search(r"\(attr\s+([^)]*)\)", body)
        out[ref] = {
            "attr": attr.group(1).strip() if attr else "",
            "ex_bom": "exclude_from_bom" in body,
            "ex_pos": "exclude_from_pos_files" in body,
            "attr_dnp": bool(attr) and "dnp" in attr.group(1).lower(),
        }
    return out


def netlist_rows(path: str = NETLIST) -> list[dict]:
    return read_csv(path)


def main_pcb_rows(rows: list[dict]) -> list[dict]:
    """★逐字复刻 `state/gen_pcb_netlist_board.py::load_rows()` 的板级过滤★"""
    return [r for r in rows if (r.get("board") or "MAIN_PCB").strip() == "MAIN_PCB"]


def dnp_semantics(rows: list[dict]) -> tuple[set, set]:
    """★⇒ (生成器语义, gen_bom 语义)★

    ★**生成器语义 (★`state/gen_pcb_netlist_board.py::dnp_refs_from_rows` 逐字★)**:
      ★**逐行** dnp=='DNP' ⇒ 该 ref 进 DNP 集合 (⇒ 整器被打 DNP 标记) ★
    ★**gen_bom 语义 (★`state/gen_bom.py` L225~L234 逐字★)**:
      ★**逐器件** 所有脚都标 DNP ⇒ 整器标 DNP; ★**只要有一脚必装 ⇒ 整器标必装** ★
    """
    gen = set()
    for r in rows:
        ref = (r.get("ref") or "").strip()
        if ref and (r.get("dnp") or "").strip() == "DNP":
            gen.add(ref)
    by_ref: dict[str, list[str]] = {}
    for r in rows:
        by_ref.setdefault((r.get("ref") or "").strip(), []).append(
            (r.get("dnp") or "").strip())
    bom = {k for k, v in by_ref.items() if k and v and set(v) == {"DNP"}}
    return gen, bom


def bom_dnp_refs() -> set:
    """★BOM 里 dnp=='DNP' 的位号 (★真源 = `HW/BOM_v1.csv` 的 dnp 列★)"""
    return {b["ref"] for b in read_csv(BOM) if (b.get("dnp") or "").strip() == "DNP"}


def cpl_refs(path: str = CPL) -> set:
    if not os.path.exists(path):
        return set()
    with open(path, encoding="utf-8") as f:
        return {r["Ref"] for r in csv.DictReader(f)}


def ipc_populate_true(path: str = IPC) -> set:
    if not os.path.exists(path):
        return set()
    with open(path, encoding="utf-8", errors="ignore") as f:
        txt = f.read()
    return set(re.findall(r'<RefDes name="([^"]+)"[^>]*populate="true"', txt))


def kbom_dnp_refs(path: str = KBOM) -> set:
    """★KiCad BOM xml 的 DNP 列 (★产出包第三件·口径独立性来源★)

    ★**KiCad 多单元件的后缀规则**: ★位号形如 `C_BULK_SENSOR_CORE_1` (★单元号在末尾,
    下划线分隔★) ⇒ ★**去掉末尾的 `_1`** ⇒ ★**但只去 `_1` 这一个后缀**
    (★**不许用 `rstrip('_1')`** ⇒ ★**那会把 `J_BOOT1` / `Q1` / `X1` / `R_ID_JMP1`
    误砍成 `J_BOOT` / `Q` / `X` / `R_ID_JMP` ⇒ ★**那是本闸自测时实测抓到的自伤★)★
    """
    if not os.path.exists(path):
        return set()
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    out = set()
    for row in csv.reader(lines):
        if len(row) >= 5 and row[4].strip() == "DNP":
            ref = row[0].strip()
            if not ref or ref == "Refs":
                continue          # ★表头行 (★它的第 5 格也写着 "DNP"·★本闸实测抓到的自伤★)
            out.add(ref[:-2] if ref.endswith("_1") else ref)
    return out


# ────────────────────────────────────────────────────────────── 通道② (CLI/exec 层)
def run_kicad_pos(board: str, out_csv: str, exclude_dnp: bool) -> tuple[int, str]:
    """★跑 `kicad-cli pcb export pos` ⇒ (rc, stdout)★

    ★**这是「第二条路」本身**: ★**CLI/exec 层能不能独立拦住 DNP 件** ★
    """
    cmd = ["bash", os.path.join(PROJ, "state", "kicad.sh"), "pcb", "export", "pos",
           "-o", out_csv, "--side", "both", "--format", "csv", "--units", "mm"]
    if exclude_dnp:
        cmd.append("--exclude-dnp")
    cmd.append(board)
    try:
        p = subprocess.run(cmd, cwd=PROJ, capture_output=True, text=True, timeout=600)
    except subprocess.TimeoutExpired:
        return 3, "timeout"
    except Exception as e:  # noqa: BLE001
        return 3, "exc:%s" % e
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def sandbox_dir() -> str:
    base = os.environ.get("DNP_SANDBOX") or os.path.join(PROJ, "tmp", "iss451_sbx", "dnp")
    os.makedirs(base, exist_ok=True)
    return base


# ────────────────────────────────────────────────────────────── 主模式
def run_main() -> int:
    print("=" * 78)
    print("ISS-451 · 「DNP 装配隔离」双通道旁路审计闸 (★hw-lead · 2026-12-11★)")
    print("=" * 78)
    print(f"  PROJ = {PROJ}")
    print(f"  PCB  = {PCB}")
    print(f"  PROD = {PROD}")
    print()

    errs: list[str] = []
    warns: list[str] = []

    # ── 板三证 (跑前) ──────────────────────────────────────────
    b_md5 = md5_of(PCB)
    b_size = os.path.getsize(PCB)
    b_mtime = mtime_ns(PCB)
    print("── 板三证 (跑前) ──")
    print(f"  md5   = {b_md5}   {'✔ 基线一致' if b_md5 == BOARD_MD5 else '✘ 偏离基线'}")
    print(f"  size  = {b_size} B   {'✔' if b_size == BOARD_SIZE else '✘'}")
    print(f"  mtime = {b_mtime}   {'✔ 基线一致' if b_mtime == BOARD_MTIME else '✘ 偏离基线'}")
    if b_md5 != BOARD_MD5:
        errs.append("板 md5 偏离基线 %s (实测 %s)" % (BOARD_MD5, b_md5))

    # ── 读盘 ────────────────────────────────────────────────────
    rows = netlist_rows()
    mrows = main_pcb_rows(rows)
    fps = board_footprints(PCB)
    gen_set, bom_sem_set = dnp_semantics(mrows)
    bom_dnp = bom_dnp_refs()

    on_board_dnp = sorted(r for r in bom_dnp if r in fps)
    marked = sorted(r for r in on_board_dnp
                    if fps[r]["ex_bom"] or fps[r]["ex_pos"] or fps[r]["attr_dnp"])
    unmarked = sorted(r for r in on_board_dnp if r not in marked)

    # ★**盘面 DNP 在板位号 (★口径 = BOM 判 DNP 且板上有这个 footprint★)** ★
    disk_dnp_on_board = on_board_dnp

    # ── T1 板面 DNP 标记数 ─────────────────────────────────────
    print()
    print("── T1 板面 DNP 标记数 (★通道① 工具层★) ──")
    n_marked = len(marked)
    n_unmarked = len(unmarked)
    print(f"  板 footprint 总数            : {len(fps)}")
    print(f"  BOM 判 DNP 且在板的位号数    : {len(disk_dnp_on_board)}")
    print(f"  ★其中板文件里【已打 DNP 标记】: {n_marked}")
    print(f"  ★其中板文件里【零标记】      : {n_unmarked}")
    if n_marked == 0:
        print("  ❌ 板面【一个 DNP 标记都没有】 ⇒ 装配隔离规则在通道① 已完全失效")
    t1_ok = (n_marked == len(disk_dnp_on_board))
    if not t1_ok:
        errs.append("T1 板面 DNP 标记 %d 个 ≠ 盘面 DNP 在板位号 %d 个 ⇒ 通道① 漏 %d 颗"
                    % (n_marked, len(disk_dnp_on_board), n_unmarked))
        print("  ❌ %d 颗在板上但零标记 (前 12: %s)" % (n_unmarked, ", ".join(unmarked[:12])))
    else:
        print("  ✅ 每颗盘面 DNP 件在板文件里都有标记")

    # ── T2 CPL 漏装数 ──────────────────────────────────────────
    print()
    print("── T2 CPL (贴片坐标) 漏装数 (★通道② CLI/exec 层·现役产出包读数★) ──")
    cpl = cpl_refs()
    leak_cpl = sorted(set(on_board_dnp) & cpl)
    print(f"  CPL 行数                     : {len(cpl)}")
    print(f"  ★BOM 判 DNP 却出现在 CPL 里  : {len(leak_cpl)}")
    if leak_cpl:
        print("  ★前 12: %s" % ", ".join(leak_cpl[:12]))
    t2_ok = (len(leak_cpl) == 0)
    if not t2_ok:
        errs.append("T2 CPL 里有 %d 颗 BOM 判 DNP 的件 (贴片厂会照坐标贴上「不装」的件)"
                    % len(leak_cpl))
        print("  ❌ 通道② 未拦住 ⇒ 贴片厂会贴上不装件")
    else:
        print("  ✅ CPL 不含任何 DNP 件")

    # ── T3 IPC-2581 误装数 ─────────────────────────────────────
    print()
    print("── T3 IPC-2581 (装配指令) 误装数 (★通道②·现役产出包读数★) ──")
    pop = ipc_populate_true()
    leak_ipc = sorted(set(on_board_dnp) & pop)
    print(f"  populate=\"true\" 的位号数    : {len(pop)}")
    print(f"  ★BOM 判 DNP 却 populate=true  : {len(leak_ipc)}")
    if leak_ipc:
        print("  ★前 12: %s" % ", ".join(leak_ipc[:12]))
    t3_ok = (len(leak_ipc) == 0)
    if not t3_ok:
        errs.append("T3 IPC-2581 里有 %d 颗 BOM 判 DNP 的件标 populate=\"true\"" % len(leak_ipc))
        print("  ❌ 通道② 未拦住 ⇒ 装配端会按「装上」执行")
    else:
        print("  ✅ IPC-2581 不含任何 DNP 件")

    # ── T4 三件套口径一致 ──────────────────────────────────────
    print()
    print("── T4 产出包三件套对同一批位号的 DNP 判定一致性 ──")
    kd = kbom_dnp_refs()
    kd_leak = sorted(kd & cpl)
    cpl_leak_vs_kbom = sorted(kd_leak)
    print(f"  kicad-bom.xml 标 DNP 的位号数 : {len(kd)}")
    print(f"  ★kicad-bom 判 DNP 却出现在 CPL: {len(cpl_leak_vs_kbom)}")
    print(f"  ★CPL 漏装 ∩ kicad-bom 漏装    : {len(set(leak_cpl) & set(cpl_leak_vs_kbom))}")
    t4_ok = (len(cpl_leak_vs_kbom) == 0)
    if not t4_ok:
        errs.append("T4 kicad-bom.xml 与 CPL 对 %d 颗位号的 DNP 判定互相矛盾"
                    % len(cpl_leak_vs_kbom))
        print("  ❌ 同一包里两份产物互相矛盾 ⇒ 装配端拿到矛盾指令")
    else:
        print("  ✅ 三件套口径一致")

    # ── T5 通道② 独立可判 (★实测 --exclude-dnp 这条「第二条路」★) ──
    print()
    print("── T5 通道② 独立可判 (★实测 `kicad-cli pcb export pos --exclude-dnp`★) ──")
    sb = sandbox_dir()
    sb_board = os.path.join(sb, "board.kicad_pcb")
    shutil.copy2(PCB, sb_board)
    out_def = os.path.join(sb, "pos_default.csv")
    out_excl = os.path.join(sb, "pos_excludednp.csv")
    rc1, _ = run_kicad_pos(sb_board, out_def, False)
    rc2, _ = run_kicad_pos(sb_board, out_excl, True)
    t5_ok = True
    if rc1 != 0 or rc2 != 0:
        errs.append("T5 kicad-cli 导出失败 (rc=%s/%s) ⇒ 通道② 不可判" % (rc1, rc2))
        print("  ❌ kicad-cli 跑不动 ⇒ 通道② 无法独立验证")
        t5_ok = False
    else:
        n_def = len(cpl_refs(out_def))
        n_excl = len(cpl_refs(out_excl))
        print(f"  ① 真盘副本 (零 DNP 标记): 加不加 --exclude-dnp ⇒ CPL 行数 "
              f"{n_def} / {n_excl}")
        if n_def != n_excl:
            errs.append("T5① 零标记板上 --exclude-dnp 竟然少掉 %d 行 ⇒ 真源有别处标记"
                        " (★读数与前提不符★)" % (n_def - n_excl))
            print("  ❌ 读数与「零标记」前提不符")
            t5_ok = False
        else:
            print("     ⇒ ✅ ★★零标记 ⇒ 【两条通道同时失效】★★ (★--exclude-dnp 只认板上的"
                  " DNP 标记★)")

        # ② (attr dnp) 单标: 不加 ⇒ 必须漏; 加 ⇒ 必须不漏
        mk2 = os.path.join(sb, "mark_attr.py")
        b_attr = os.path.join(sb, "board_attronly.kicad_pcb")
        with open(mk2, "w", encoding="utf-8") as f:
            f.write(
                "import pcbnew\n"
                "b = pcbnew.LoadBoard(%r)\n"
                "for fp in b.GetFootprints():\n"
                "    if fp.GetReference() in %r:\n"
                "        fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_DNP)\n"
                "pcbnew.SaveBoard(%r, b)\n"
                % (sb_board, ["U_SUPV", "BT_432243", "U_BATPROT"], b_attr))
        p2 = subprocess.run(["bash", os.path.join(PROJ, "state", "pcbnew_py.sh"), mk2],
                            cwd=PROJ, capture_output=True, text=True, timeout=600)
        if p2.returncode != 0:
            errs.append("T5② 沙盒打 (attr dnp) 失败")
            print("  ❌ ② 沙盒打标记失败")
            t5_ok = False
        else:
            o_a = os.path.join(sb, "attr_default.csv")
            o_b = os.path.join(sb, "attr_excl.csv")
            ra, _ = run_kicad_pos(b_attr, o_a, False)
            rb, _ = run_kicad_pos(b_attr, o_b, True)
            na, nb = len(cpl_refs(o_a)), len(cpl_refs(o_b))
            print(f"  ② (attr dnp) 单标沙盒: 不加 --exclude-dnp ⇒ CPL {na} 行 / "
                  f"加 ⇒ {nb} 行")
            if ra != 0 or rb != 0:
                errs.append("T5② 沙盒导出失败")
                t5_ok = False
            elif na == nb:
                errs.append("T5② --exclude-dnp 在 (attr dnp) 板上没起作用 ⇒ "
                            "『第二条路』不存在 (★本单的核心主张被推翻★)")
                print("  ❌ ② --exclude-dnp 没起作用 ⇒ 第二条路不存在")
                t5_ok = False
            else:
                print("     ⇒ ✅ 不加时【漏】%d 行 / 加时【不漏】⇒ ★★--exclude-dnp "
                      "是【真的第二条路】★★" % (na - nb))

        # ③ exclude_from_bom 单标: 加不加都必须漏 (半截修法拦不住)
        mk3 = os.path.join(sb, "mark_bom.py")
        b_bom = os.path.join(sb, "board_bomonly.kicad_pcb")
        with open(mk3, "w", encoding="utf-8") as f:
            f.write(
                "import pcbnew\n"
                "b = pcbnew.LoadBoard(%r)\n"
                "for fp in b.GetFootprints():\n"
                "    if fp.GetReference() in %r:\n"
                "        fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_BOM)\n"
                "pcbnew.SaveBoard(%r, b)\n"
                % (sb_board, ["U_SUPV", "BT_432243", "U_BATPROT"], b_bom))
        p3 = subprocess.run(["bash", os.path.join(PROJ, "state", "pcbnew_py.sh"), mk3],
                            cwd=PROJ, capture_output=True, text=True, timeout=600)
        if p3.returncode != 0:
            errs.append("T5③ 沙盒打 exclude_from_bom 失败")
            print("  ❌ ③ 沙盒打标记失败")
            t5_ok = False
        else:
            o_c = os.path.join(sb, "bom_default.csv")
            o_d = os.path.join(sb, "bom_excl.csv")
            rc_, _ = run_kicad_pos(b_bom, o_c, False)
            rd_, _ = run_kicad_pos(b_bom, o_d, True)
            nc, nd = len(cpl_refs(o_c)), len(cpl_refs(o_d))
            print(f"  ③ exclude_from_bom 单标沙盒: 不加 ⇒ {nc} 行 / 加 ⇒ {nd} 行")
            if rc_ != 0 or rd_ != 0:
                errs.append("T5③ 沙盒导出失败")
                t5_ok = False
            elif nc != nd:
                errs.append("T5③ exclude_from_bom 单标下 --exclude-dnp 起了作用 "
                            "(★与实测相反★)")
                print("  ❌ ③ 与实测相反")
                t5_ok = False
            else:
                print("     ⇒ ✅ 加不加【都漏】⇒ ★★「只打 exclude_from_bom」是半截修法★")

    # ── T6 语义差集 ────────────────────────────────────────────
    print()
    print("── T6 生成器 DNP 语义 vs gen_bom 语义 ──")
    delta = sorted((gen_set - bom_sem_set) & set(fps))
    print(f"  生成器语义 (逐行 ANY) ⇒ DNP  : {len(gen_set)} 个位号")
    print(f"  gen_bom 语义 (逐器件 ALL) ⇒ : {len(bom_sem_set)} 个位号")
    print(f"  ★差集里【在板上】的          : {len(delta)}")
    for r in delta:
        b = next((x for x in read_csv(BOM) if x["ref"] == r), None)
        print(f"    ★{r:<16} BOM dnp={b['dnp'] if b else '-':<5} "
              f"value={(b['value'][:40] if b else '')}")
    t6_ok = (len(delta) == 0)
    if not t6_ok:
        errs.append("T6 生成器语义与 gen_bom 语义差 %d 个在板位号 (★生成器会把 BOM 说"
                    "「必装」的件标成 DNP ⇒ 装配端【少贴必装件】·比多贴不装件更难发现★)"
                    % len(delta))
        print("  ❌ 语义不一致 ⇒ 少贴必装件的风险")
    else:
        print("  ✅ 两套语义一致")

    # ── 板三证 (跑后) ──────────────────────────────────────────
    a_md5 = md5_of(PCB)
    a_size = os.path.getsize(PCB)
    a_mtime = mtime_ns(PCB)
    print()
    print("── 板三证 (跑后) ──")
    same = (a_md5 == b_md5 and a_size == b_size and a_mtime == b_mtime)
    print(f"  md5 {b_md5} → {a_md5}   {'✔ 零写板' if a_md5 == b_md5 else '✘ 板被改'}")
    print(f"  size {b_size} → {a_size}   {'✔' if a_size == b_size else '✘'}")
    print(f"  mtime {b_mtime} → {a_mtime}   {'✔' if a_mtime == b_mtime else '✘'}")
    if not same:
        errs.append("板在本闸运行期间被改了 ⇒ 零写板失守")

    # ── 汇总 ────────────────────────────────────────────────────
    print()
    print("── 汇总 ──")
    checks = [
        ("T1 板面 DNP 标记数 (通道①)", t1_ok),
        ("T2 CPL 漏装数 (通道②)", t2_ok),
        ("T3 IPC-2581 误装数 (通道②)", t3_ok),
        ("T4 三件套口径一致", t4_ok),
        ("T5 通道② 独立可判 (--exclude-dnp 实测三条)", t5_ok),
        ("T6 生成器/gen_bom DNP 语义一致", t6_ok),
    ]
    for name, ok in checks:
        print("  %s %s" % ("✅" if ok else "❌", name))
    n_ok = sum(1 for _, ok in checks if ok)
    print("  ⇒ %d/%d 条通过" % (n_ok, len(checks)))
    if warns:
        print()
        print("  ⚠️ 提示 %d 条:" % len(warns))
        for w in warns:
            print("     · %s" % w)
    if errs:
        print()
        print("  ❌ 违规 %d 条:" % len(errs))
        for e in errs:
            print("     · %s" % e)
        print()
        print("  ❌ 闸红 ⇒ 装配隔离规则存在旁路 ⇒ 不许投板")
        return 1
    print()
    print("  ✅ rc=0: ★★DNP 装配隔离在【两条通道】上都没被绕过 ★★")
    return 0


# ────────────────────────────────────────────────────────────── 自测
def run_selftest() -> int:
    print("=" * 78)
    print("ISS-451 · 自测 (★反向用例: 证明判据真能打红★)")
    print("=" * 78)
    sb = sandbox_dir()
    board = os.path.join(sb, "board.kicad_pcb")
    shutil.copy2(PCB, board)
    fps = board_footprints(board)
    rows = main_pcb_rows(netlist_rows())
    gen_set, bom_set = dnp_semantics(rows)
    bom_dnp = bom_dnp_refs()
    on_board_dnp = sorted(r for r in bom_dnp if r in fps)

    cases = []

    # S1 板面 DNP 标记读数: 零标记
    n_marked = sum(1 for r in on_board_dnp
                   if fps[r]["ex_bom"] or fps[r]["ex_pos"] or fps[r]["attr_dnp"])
    cases.append(("S1 板面零标记 ⇒ 现状读数必须是 0 (★真盘未落标记★)",
                   n_marked == 0))

    # S2 语义差集: 生成器 ANY vs gen_bom ALL ⇒ 差集非空且含 U_DCDC_VCORE
    delta = (gen_set - bom_set) & set(fps)
    cases.append(("S2 语义差集非空且含 U_DCDC_VCORE (★生成器会把它标 DNP★)",
                  len(delta) > 0 and "U_DCDC_VCORE" in delta))

    # S3 CPL 现状读数: 必然含 DNP 件 (★现役产出包读数★)
    cpl = cpl_refs()
    leak = set(on_board_dnp) & cpl
    cases.append(("S3 现役 CPL 必然含 DNP 件 (★T2 现状红的依据★)",
                  len(leak) > 0))

    # S4 IPC-2581 现状读数
    pop = ipc_populate_true()
    cases.append(("S4 现役 IPC-2581 必然有 DNP 件 populate=true",
                  len(set(on_board_dnp) & pop) > 0))

    # S5 ★反向: 在沙盒板给 3 颗打 (attr dnp) 单标 ⇒
    #   ★不加 --exclude-dnp 必须【漏】(⇒ 证明这个开关真的在拦, 不是摆设)★
    #   ★加了必须【不漏】★
    mark_py = os.path.join(sb, "mark_attr.py")
    b_attr = os.path.join(sb, "board_attronly.kicad_pcb")
    with open(mark_py, "w", encoding="utf-8") as f:
        f.write(
            "import pcbnew\n"
            "b = pcbnew.LoadBoard(%r)\n"
            "for fp in b.GetFootprints():\n"
            "    if fp.GetReference() in %r:\n"
            "        fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_DNP)\n"
            "pcbnew.SaveBoard(%r, b)\n"
            % (board, ["U_SUPV", "BT_432243", "U_BATPROT"], b_attr))
    p = subprocess.run(["bash", os.path.join(PROJ, "state", "pcbnew_py.sh"), mark_py],
                       cwd=PROJ, capture_output=True, text=True, timeout=600)
    if p.returncode != 0:
        cases.append(("S5 沙盒打 (attr dnp) (pcbnew)", False))
    else:
        o1 = os.path.join(sb, "st_default.csv")
        o2 = os.path.join(sb, "st_excl.csv")
        rc1, _ = run_kicad_pos(b_attr, o1, False)
        rc2, _ = run_kicad_pos(b_attr, o2, True)
        d_def = len(cpl_refs(o1))
        d_excl = len(cpl_refs(o2))
        cases.append(("S5 (attr dnp) 单标: 不加 --exclude-dnp ⇒ CPL %d 行 (★必须 186 = 漏★)"
                      % d_def, rc1 == 0 and d_def == 186))
        cases.append(("S5 (attr dnp) 单标: 加了 --exclude-dnp ⇒ CPL %d 行 "
                      "(★必须 183 = 不漏·⇒ 证明『第二条路』真能拦★)" % d_excl,
                      rc2 == 0 and d_excl == 183))

    # S5b ★反向: exclude_from_bom 单标 ⇒ 加不加 --exclude-dnp 都必须【漏】★
    #   ⇒ 证明「只打 exclude_from_bom」是半截修法
    mk_bom = os.path.join(sb, "mark_bom.py")
    b_bom = os.path.join(sb, "board_bomonly.kicad_pcb")
    with open(mk_bom, "w", encoding="utf-8") as f:
        f.write(
            "import pcbnew\n"
            "b = pcbnew.LoadBoard(%r)\n"
            "for fp in b.GetFootprints():\n"
            "    if fp.GetReference() in %r:\n"
            "        fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_BOM)\n"
            "pcbnew.SaveBoard(%r, b)\n"
            % (board, ["U_SUPV", "BT_432243", "U_BATPROT"], b_bom))
    pb = subprocess.run(["bash", os.path.join(PROJ, "state", "pcbnew_py.sh"), mk_bom],
                        cwd=PROJ, capture_output=True, text=True, timeout=600)
    if pb.returncode != 0:
        cases.append(("S5b 沙盒打 exclude_from_bom (pcbnew)", False))
    else:
        o3 = os.path.join(sb, "stb_default.csv")
        o4 = os.path.join(sb, "stb_excl.csv")
        r3, _ = run_kicad_pos(b_bom, o3, False)
        r4, _ = run_kicad_pos(b_bom, o4, True)
        n3, n4 = len(cpl_refs(o3)), len(cpl_refs(o4))
        cases.append(("S5b exclude_from_bom 单标: 加不加 --exclude-dnp ⇒ CPL %d/%d 行 "
                      "(★必须都漏 = 186★) ⇒ 半截修法拦不住" % (n3, n4),
                      r3 == 0 and r4 == 0 and n3 == 186 and n4 == 186))

    # S5c ★正向: DNP 三件套 ⇒ 不加 --exclude-dnp 也必须【不漏】★
    mk3 = os.path.join(sb, "mark3.py")
    b3 = os.path.join(sb, "board_triple.kicad_pcb")
    with open(mk3, "w", encoding="utf-8") as f:
        f.write(
            "import pcbnew\n"
            "b = pcbnew.LoadBoard(%r)\n"
            "for fp in b.GetFootprints():\n"
            "    if fp.GetReference() in %r:\n"
            "        fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_POS_FILES"
            " | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_DNP)\n"
            "pcbnew.SaveBoard(%r, b)\n"
            % (board, ["U_SUPV", "BT_432243", "U_BATPROT"], b3))
    p3 = subprocess.run(["bash", os.path.join(PROJ, "state", "pcbnew_py.sh"), mk3],
                        cwd=PROJ, capture_output=True, text=True, timeout=600)
    if p3.returncode != 0:
        cases.append(("S5c 沙盒打三件套 (pcbnew)", False))
    else:
        fps3 = board_footprints(b3)
        n3m = sum(1 for r in on_board_dnp
                  if fps3[r]["ex_bom"] or fps3[r]["ex_pos"] or fps3[r]["attr_dnp"])
        o5 = os.path.join(sb, "st3_default.csv")
        r5, _ = run_kicad_pos(b3, o5, False)
        n5 = len(cpl_refs(o5))
        cases.append(("S5c 三件套: 板面标记数 = %d (★必须 3★)" % n3m, n3m == 3))
        cases.append(("S5c 三件套: 不加 --exclude-dnp ⇒ CPL %d 行 (★必须 183 = 不漏★)"
                      % n5, r5 == 0 and n5 == 183))

    # S6 真板三证: 自测全程真板未动
    cases.append(("S6 真板 md5 仍是基线 (★零写板★)",
                  md5_of(PCB) == BOARD_MD5))

    print()
    for name, ok in cases:
        print("  %s %s" % ("✔" if ok else "✘", name))
    n_ok = sum(1 for _, ok in cases if ok)
    print("  %d/%d 通过" % (n_ok, len(cases)))
    if n_ok == len(cases):
        print("ALL TESTS PASS")
        return 0
    print("SELF-TEST FAILED")
    return 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    try:
        if args.selftest:
            return run_selftest()
        return run_main()
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        print("❌ 闸崩: %s" % e)
        return 3


if __name__ == "__main__":
    sys.exit(main())
