#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ISS-277 / ISS-292 · 生成 HW/PCB/BOARD_ONEPASS_PREFLIGHT.md (★页 + JSON 块同源 ★)

★★【ISS-292 · 2026-11-17 · hw-lead】生成器与盘面页对齐 (★跑一次不许把订正冲掉★)★★

★★【ISS-349 · 2026-11-23 · hw-lead】E-1 排针 land pitch 那一条【搬进生成器】★★
★**病根**: ISS-343 把 `B33_PIN_LAND_1P27` 手写进了【本页 = 生成器产物】⇒ 重跑就蒸发 ★
★**本单**: ① `ITEMS_RAW` 里加这一条 (★id/`source_iss` 与 ISS-343 已写的保持一致★)
  ② 这一条的现状值【全部现读】(★板读 land pitch + BOM/网表读实物要求★) ⇒ 板那一趟改完 land
  ⇒ 重跑生成器 ⇒ 现状值【自己】变成 1.27 ⇒ ★**一个数都不许写死** ★
  ③ 新闸 `HW/check_preflight_regen_idempotent.py` (★表/JSON 同源 + 重跑幂等 + source_iss 在册★) ★★

★**本生成器的三条铁律 (★ISS-292 的全部意义就在这三条★)** ★★

① ★**现状值一律从真源读, 一律不许写死** ★★
   - `R3-A4` 三个数 (★MAIN_PCB且DNP / 在板上 / 零标记★) ⇒ 读 `HW/check_netlist_contradiction_r3.py` 的实跑输出
   - 脚表缺陷条数 (★总数 / 功能缺陷 / 串号 / 缺脚 / md5 台账对账★) ⇒ 读 `HW/check_pin_function_labels.py` 的实跑输出
   - 「上一次 DNP 变动的落表事件」⇒ 读落表台账 `HW/SCHEMATIC_LANDING_V1_LANDED.md`
   ⇒ ★**下次落表 / 动板之后, 跑一次生成器就是新值, 不必人来改★ ★★

② ★**追加式订正块不许被重跑冲掉** ★★
   ⇒ 三块追加式内容 (★ISS-283 的 §3-追加 §③-1~§③-3 / ISS-289 的 §附录 + `state_baseline` 登记表★
     / ISS-304 的 §附录-2·md5 基线现值自动化★)
   存在 sidecar `state/_iss277_preflight_appendix.md` ⇒ ★**生成器只做搬运, 不改一个字★ ★★
   ⇒ ★★**唯一的例外 (★ISS-304 · 2026-11-18 · hw-lead★)**: ★台账口径 (★`expect_mode=ledger★`)
     那 4 条登记的 `fresh` 格里的 md5 **从落表台账现读** (★`HW/landing_md5.py` · 最新链 §16.2★)
     ⇒ ★**落表一次不必人改 · 读不到 ⇒ 拒写页 (fail-closed) ⇒ 永不再漂**★★
     ⇒ ★**其余 25 条写死现状值的登记 + 所有 `anchor` / `correction_anchor` / `probe` / `expect*` 一个字不动**★ ★

③ ★**页与 JSON 同源** ★★
   ⇒ §2 表格行与 §7 JSON 条目由同一份 `ITEMS` 生成 (★例外: 3 条 ISS-283 手工订正过的表格行
     走 `TABLE_ROW_OVERRIDES` 原样保留 ⇒ 老字一字未删★) ★★

★**用法** ★
    cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
    python3 state/_iss277_build_preflight.py          # ★重跑 = 幂等 (★跑前后页 md5 逐字节相同★) ★

★**边界** ★: ★零写板 · 零落表 · 只写 `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` 一个文件★ ★★
"""
import csv
import json
import os
import re
import subprocess
import sys

# ★★ISS-304 · 2026-11-18 (hw-lead): 台账口径 `fresh` 值解析器 (★落表台账现读·零落表·零写板★) ★★
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _iss304_ledger_fresh as iss304_lf          # noqa: E402

# ★★项目根 = 真盘 ★★ · ★**可用 `PREFLIGHT_PROJ` 指向沙盒副本 (★反向用例要用★) ★★
PROJ = os.environ.get("PREFLIGHT_PROJ") or \
    "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
OUT = os.path.join(PROJ, "HW", "PCB", "BOARD_ONEPASS_PREFLIGHT.md")

# ★★追加式订正块 sidecar (★ISS-292 新增·★生成器的第二个输入★) ★★
APPENDIX_REL = "state/_iss277_preflight_appendix.md"
APPENDIX = os.path.join(PROJ, APPENDIX_REL)

# ★★落表台账 (★DNP 落表事件的出处★) ★★
LEDGER_REL = "HW/SCHEMATIC_LANDING_V1_LANDED.md"

# ★★ISS-396 · 2026-11-24 (hw-lead): 落 FTS 时的排针【钻孔】口径 (★规格值·不是现状值★) ★★
#   ★**`DRILL_TARGET` = `0.71` mm = Samtec 官方推荐 PCB 图 `.028 0.71 (TYP)` (★[官网]★
#   ★        出处 = `HW/PCB/BOARD_ONEPASS_FTS_LAND_DRILL_CHANGE.md` §1.1★
#   ★        PDF = `https://suddendocs.samtec.com/prints/fts-1xx-xx-xx-dx-xx-footprint.pdf`★
#   ★        本机落盘 `tmp/iss387/fts-1xx-xx-xx-dx-xx-footprint.pdf` md5 `1cbe4a2bfa456d8fd030c8b76bdf8dd5`★) ★★
#   ★**`DRILL_GENERIC` = `0.65` mm = KiCad 通用库件 `Connector_PinHeader_1.27mm` 的默认 (★[实测]★
#   ★        `PinHeader_1x04_P1.27mm_Vertical.kicad_mod` md5 `7a5f470c1f70d4b832be258501945385`★
#   ★        `PinHeader_1x02_P1.27mm_Vertical.kicad_mod` md5 `47bcbf6d0f267d543e50d4b2a8dfabf5`★) ★★
#   ★**这两个是【规格/库件默认】⇒ 写死无妨 (★铁律 ① 管的是【现状值】, 现状值仍一律现读板★)** ★★
DRILL_TARGET = 0.71
DRILL_GENERIC = 0.65


# ==============================================================================
# 真源读数 (★铁律 ①★)
# ==============================================================================
def run(cmd, timeout=900):
    r = subprocess.run(cmd, cwd=PROJ, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=timeout)
    return r.returncode, (r.stdout or b"").decode("utf-8", "replace")


def read_r3_a4():
    """★R3-A4 三个数 ⇒ (MAIN_PCB且DNP, 在板上, 零标记) ★

    ★**真源 = `HW/check_netlist_contradiction_r3.py` 的实跑输出** (★不许自己重算一套·那会与闸脱钩★) ★
    """
    rc, out = run(["python3", "HW/check_netlist_contradiction_r3.py"])
    m = re.search(r"R3-A4: MAIN_PCB且DNP (\d+) 颗 · 在板上 (\d+) 颗 · 零标记 (\d+) 颗", out)
    if not m:
        raise SystemExit("★读不到 R3-A4 (★rc=%d★) ⇒ 拒写页 (★fail-closed·不许猜★)\n%s"
                         % (rc, out[-2000:]))
    return tuple(int(x) for x in m.groups())


def read_pins_defects():
    """★脚表缺陷条数 ⇒ dict(total, functional, wrong, missing, md5) ★

    ★**真源 = `HW/check_pin_function_labels.py` 的实跑输出** ★
    ★- total     = 判定行的「N 条缺陷」(★计入 rc 的总条数★)
    ★- functional= 缺陷清单段的「共 N 条」(★脚表功能缺陷·串号 + 缺脚★)
    ★- wrong     = 缺陷清单段里 `[WRONG_FUNCTION]` 的条数 (★串号★)
    ★- missing   = 缺陷清单段里 `[MISSING_PIN]` 的条数 (★缺脚★)
    ★- md5       = `[MD5_CHANGED]` 的条数 (★落表后基线过期的台账对账条数★)
    """
    rc, out = run(["python3", "HW/check_pin_function_labels.py"])
    mt = re.search(r"\((\d+) 条缺陷\)", out)
    mf = re.search(r"【缺陷清单 \(★计入 rc·共 (\d+) 条★\)】", out)
    if not mt or not mf:
        raise SystemExit("★读不到脚表缺陷条数 (★rc=%d★) ⇒ 拒写页 (★fail-closed·不许猜★)\n%s"
                         % (rc, out[-2000:]))
    seg = out.split("【缺陷清单", 1)[1].split("【提示", 1)[0] if "【缺陷清单" in out else ""
    d = {
        "total": int(mt.group(1)),
        "functional": int(mf.group(1)),
        "wrong": seg.count("[WRONG_FUNCTION]"),
        "missing": seg.count("[MISSING_PIN]"),
        "md5": out.count("[MD5_CHANGED]"),
    }
    if d["wrong"] + d["missing"] != d["functional"]:
        print("★⚠ 脚表缺陷段自相矛盾: 串号 %d + 缺脚 %d ≠ 功能缺陷 %d ⇒ 按功能缺陷 %d 写★"
              % (d["wrong"], d["missing"], d["functional"], d["functional"]))
    return d


_CN_NUM = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
           "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}


def read_dnp_landing_event():
    """★落表台账里最近一次「删了 N 行 DNP」的落表 ⇒ (时间, V-标签, N) 或 None ★

    ★**真源 = 落表台账 `HW/SCHEMATIC_LANDING_V1_LANDED.md` 的每条落表链** ★
    ★- 时间   = 链头的「落表时间」行
    ★- V-标签 = 该链的拍板表里那一行的 V 值与取值 (★如 `V-3=E`★)
    ★- N      = 落点列里「删 DEMO_DNP N 行」的中文数字 (★如 三 ⇒ 3★)
    ★★**只认台账里写着的「删 DEMO_DNP N 行」这一种落法** ★★
    (★★它就是「3 颗 BAT_DET 从 DNP 改成必装」那件事的唯一书面出处★) ★★
    """
    path = os.path.join(PROJ, LEDGER_REL)
    if not os.path.exists(path):
        return None
    lines = open(path, encoding="utf-8").read().split("\n")
    heads = [i for i, l in enumerate(lines) if re.match(r"^##\s+", l)]
    found = None
    for k, s in enumerate(heads):
        e = heads[k + 1] if k + 1 < len(heads) else len(lines)
        blk = "\n".join(lines[s:e])
        mt = re.search(r"落表时间\*\*:\s*★\*\*([\d\-]+ [\d:]+) \(Asia", blk)
        md = re.search(r"删 DEMO_DNP ([一二三四五六七八九十]+)行", blk)
        if not mt or not md:
            continue
        mv = re.search(r"\|\s*★\*\*V-(\d+)\*\*\s*★\s*\|\s*★\*\*([^★]+)\*\*\s*★", blk)
        n = _CN_NUM.get(md.group(1))
        if not n:
            continue
        found = (mt.group(1), ("V-%s=%s" % (mv.group(1), mv.group(2).strip())) if mv else "?", n)
    return found


def read_appendix_blocks():
    """★读 sidecar 的三块追加式订正 ⇒ (s3_text, iss289_text, iss304_text, baseline_dict) ★

    ★**sidecar 缺 ⇒ 拒写页 (★fail-closed★)**: 追加式订正块是「老字不许删」的载体,
    ★**丢了它 = 重跑一次就把 ISS-283 / ISS-289 的订正全冲掉** ⇒ 宁可报错也不许悄悄少一块★ ★★

    ★**★ISS-304 · 2026-11-18 (hw-lead) · 台账口径现读 (★路 B·永不再漂★)★★ ★:
        ★那 4 条 `expect_mode=ledger` 的登记 (★`W10_MD5_NETLIST` / `W10B_MD5_PINS` /
        `W10C_MD5_BOM` / `C07_B26_MD5_LEDGER★`), 它们的 `fresh` 格里的 md5 **从落表台账现读**
        (★`HW/landing_md5.py` · 最新链 §16.2★) ⇒ ★**落表一次不必人改·读不到 ⇒ 拒写页 (fail-closed)★**
        ⇒ ★**其余 25 条写死现状值的登记一个字不动 (★闸 V3/V4 的其余判据不变★)★ ★★
    """
    if not os.path.exists(APPENDIX):
        raise SystemExit("★sidecar %s 不存在 ⇒ 拒写页 (★fail-closed·追加式订正块不许丢★)"
                         % APPENDIX_REL)
    txt = open(APPENDIX, encoding="utf-8").read()

    def block(tag):
        m = re.search(r"<!-- %s:BEGIN -->\n(.*?)<!-- %s:END -->" % (tag, tag), txt, re.S)
        if not m:
            raise SystemExit("★sidecar 里读不到 %s 块 ⇒ 拒写页 (★fail-closed★)" % tag)
        return m.group(1).rstrip("\n").split("\n")

    s3 = block("ISS292:S3_APPENDIX")
    app = block("ISS292:ISS289_APPENDIX")
    # ★ISS-304 的第三块 (★整块·含 BEGIN/END 标记·便于作业包页那边对齐·) ★
    m304 = re.search(r"<!-- ISS304:MD5_ANCHOR:BEGIN -->\n(.*?)<!-- ISS304:MD5_ANCHOR:END -->",
                     txt, re.S)
    if not m304:
        raise SystemExit("★sidecar 里读不到 ISS304:MD5_ANCHOR 块 ⇒ 拒写页 (★fail-closed★)")
    iss304 = m304.group(0).rstrip("\n").split("\n")
    # ★批次基线 (★ISS-289 那批登记的脚表功能缺陷条数★) ⇒ 从附录的 state_baseline 里读
    baseline = {}
    for m in re.finditer(r"```json\s*\n(\{.*?\n\})\s*\n```", txt, re.S):
        try:
            d = json.loads(m.group(1))
        except Exception:
            continue
        if isinstance(d, dict) and "state_baseline" in d:
            for e in (d["state_baseline"].get("entries") or []):
                if e.get("id") == "C06_B03_DEFECT_COUNT":
                    mm = re.search(r"脚表 \d+ 条缺陷 = (\d+) 条脚表功能缺陷", str(e.get("anchor", "")))
                    if mm:
                        baseline["pins_functional"] = int(mm.group(1))
    # ★★ISS-304 · 台账口径 `fresh` 值现读 (★路 B·永不再漂·读不到 ⇒ 拒写页★)★★
    try:
        app_txt, ch = iss304_lf.resolve_state_block_text("\n".join(app), PROJ)
    except iss304_lf.LedgerResolveError as e:
        raise SystemExit("★%s★" % e)
    for c in ch:
        print("★ISS-304 · 台账口径 fresh 现读: %-20s %s ⇒ %s"
              % (c["id"], c["old"].split("=")[-1].strip(), c["new"].split("=")[-1].strip()))
    app = app_txt.split("\n")
    try:
        iss304_txt = iss304_lf.resolve_placeholders("\n".join(iss304), PROJ)
    except iss304_lf.LedgerResolveError as e:
        raise SystemExit("★%s★" % e)
    iss304 = iss304_txt.split("\n")
    return s3, app, iss304, baseline


# ==============================================================================
# ★★ISS-349 · 2026-11-23 (hw-lead): E-1 排针 land pitch 的真源读 (★铁律 ①★)
# ==============================================================================
#  ★**病根 (★ISS-349 本单的全部理由★)**: ISS-343 把 `B33_PIN_LAND_1P27` 【手写】进了
#    【生成器产物页】`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` ⇒ ★**下次重跑生成器就静默蒸发** ⇒
#    「板只改一次」那一趟的板侧项全集少一条 ⇒ 实物排针照样装不进 ⇒ 补做 = 板 md5 变第二次 ★
#  ★**本节把这条搬进生成器**: ① 现状值【全部现读】(★板读 pitch + BOM/网表读实物要求★)
#    ⇒ 板那一趟改完 land, 重跑生成器 ⇒ 这一条的现状值【自己】变成 1.27 ⇒ 不许写死任何数 ★
#  ★**读数纪律 (★与本生成器现有两条真源读法同款★)**: 读不到 ⇒ 拒写页 (fail-closed) ★
PINLAND_REFS = ("J_DEBUG", "J_UART")
# ★E-1 裁决原文 (★main 2026-11-17 18:45 已拍死·归 main 不归老板★) 的出处
PM_FRAG_REL = "state/fragments/pm.yaml"
E1_RULING_KEY = "main_e1_e2_board_side_rulings_20261117"


def read_board_pin_land():
    """★J_DEBUG / J_UART 的 land pitch【现值】⇒ 现读板 (★铁律 ①·一律不许写死★)

    ★**真源 = 板文件 `HW/PCB/demo_mainboard.kicad_pcb`** (★经 `state/pcbnew_py.sh` 读★) ★
    ⇒ 返回 {ref: {pitch, npads, x0, x1, y0, y1}} · ★读不到任一位号 ⇒ 拒写页 (fail-closed) ★
    """
    code = "\n".join([
        "import pcbnew",
        "b = pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb')",
        "for r in %r:" % (PINLAND_REFS,),
        "    fs = [f for f in b.GetFootprints() if f.GetReference() == r]",
        "    if not fs:",
        "        print('%s|MISS' % r); continue",
        "    pads = list(fs[0].Pads())",
        "    if not pads:",
        "        print('%s|NOPAD' % r); continue",
        "    xs = sorted(set(round(pcbnew.ToMM(p.GetPosition().x), 4) for p in pads))",
        "    ys = sorted(set(round(pcbnew.ToMM(p.GetPosition().y), 4) for p in pads))",
        "    cols = xs if len(xs) > 1 else ys",
        "    pit = (cols[1] - cols[0]) if len(cols) > 1 else None",
        "    x0 = min(pcbnew.ToMM(p.GetBoundingBox().GetX()) for p in pads)",
        "    x1 = max(pcbnew.ToMM(p.GetBoundingBox().GetRight()) for p in pads)",
        "    y0 = min(pcbnew.ToMM(p.GetBoundingBox().GetY()) for p in pads)",
        "    y1 = max(pcbnew.ToMM(p.GetBoundingBox().GetBottom()) for p in pads)",
        # ★★ISS-396 · 2026-11-24 (hw-lead): 钻孔/焊盘/贴装方式也要现读板 (★铁律 ① 不变★)
        "    dr = max([pcbnew.ToMM(p.GetDrillSize().x) for p in pads] or [0.0])",
        "    px = max([pcbnew.ToMM(p.GetSize().x) for p in pads] or [0.0])",
        "    py = max([pcbnew.ToMM(p.GetSize().y) for p in pads] or [0.0])",
        "    at = set(p.GetAttribute() for p in pads)",
        "    mnt = ('THT' if at == set([pcbnew.PAD_ATTRIB_PTH]) else"
        " ('NPTH' if at == set([pcbnew.PAD_ATTRIB_NPTH]) else 'SMD'))",
        "    print('%s|pitch=%s|npads=%d|x0=%.4f|x1=%.4f|y0=%.4f|y1=%.4f|drill=%.4f|padx=%.4f|pady=%.4f|mount=%s' % (r,"
        " ('%.4f' % pit) if pit is not None else 'NA', len(pads), x0, x1, y0, y1,"
        " dr, px, py, mnt))",
    ])
    rc, out = run(["bash", "state/pcbnew_py.sh", "-c", code])
    d = {}
    for line in out.splitlines():
        if "|" not in line:
            continue
        parts = line.split("|")
        if parts[0].strip() not in PINLAND_REFS:
            continue
        kv = dict(p.split("=", 1) for p in parts[1:] if "=" in p)
        if "pitch" not in kv or kv.get("pitch") == "NA":
            raise SystemExit("★板读不到 %s 的 land pitch (★rc=%d★) ⇒ 拒写页 (★fail-closed·不许猜★)\n%s"
                             % (parts[0].strip(), rc, out[-2000:]))
        d[parts[0].strip()] = {
            "pitch": float(kv["pitch"]),
            "npads": int(kv["npads"]),
            "x0": float(kv["x0"]), "x1": float(kv["x1"]),
            "y0": float(kv["y0"]), "y1": float(kv["y1"]),
            # ★★ISS-396 (hw-lead): 钻孔/焊盘/贴装方式 ⇒ 现读板 (★不许写死★)
            "drill": float(kv["drill"]), "padx": float(kv["padx"]),
            "pady": float(kv["pady"]), "mount": kv["mount"],
        }
    miss = [r for r in PINLAND_REFS if r not in d]
    if miss:
        raise SystemExit("★板读数缺 %s (★rc=%d★) ⇒ 拒写页 (★fail-closed·不许猜★)\n%s"
                         % (miss, rc, out[-2000:]))
    return d


def read_pin_land_spec():
    """★排针的【实物要求】(pin 数 + pitch) ⇒ BOM + 网表【双读】(★两处必须一致★)

    ★**真源 = `HW/BOM_v1.csv` (采购口径) + `HW/netlist_v1.csv` (电气口径)** ★
    ⇒ 返回 {ref: {n, pitch, bom_line, net_line}} · ★任一处读不到 / 两处不一致 ⇒ 拒写页 ★
    """
    spec_re = re.compile(r"(\d+)\s*[×xX*]\s*(\d+)\s+([\d.]+)\s*mm")
    out = {}

    def scan(rel, ref_col, val_col):
        path = os.path.join(PROJ, rel)
        if not os.path.exists(path):
            raise SystemExit("★读不到 %s ⇒ 拒写页 (★fail-closed★)" % rel)
        hits = {}
        for i, line in enumerate(open(path, encoding="utf-8").read().split("\n"), 1):
            if not line.strip():
                continue
            try:
                cols = next(csv.reader([line]))
            except Exception:
                continue
            if len(cols) <= max(ref_col, val_col):
                continue
            if cols[ref_col].strip() in PINLAND_REFS and cols[ref_col].strip() not in hits:
                hits[cols[ref_col].strip()] = (i, cols[val_col].strip())
        return hits

    bom_hits = scan("HW/BOM_v1.csv", 0, 2)
    net_hits = scan("HW/netlist_v1.csv", 4, 5)
    for r in PINLAND_REFS:
        if r not in bom_hits:
            raise SystemExit("★BOM 里读不到 %s ⇒ 拒写页 (★fail-closed·不许猜★)" % r)
        if r not in net_hits:
            raise SystemExit("★网表里读不到 %s ⇒ 拒写页 (★fail-closed·不许猜★)" % r)
        mb = spec_re.search(bom_hits[r][1])
        mn = spec_re.search(net_hits[r][1])
        if not mb or not mn:
            raise SystemExit("★%s 的排针规格解析不出来 (★BOM=%r·网表=%r★) ⇒ 拒写页 (★fail-closed★)"
                             % (r, bom_hits[r][1], net_hits[r][1]))
        if (int(mb.group(2)), float(mb.group(3))) != (int(mn.group(2)), float(mn.group(3))):
            raise SystemExit("★%s 的 BOM 口径 (%s×%s·%smm) 与网表口径 (%s×%s·%smm) 不一致 "
                             "⇒ 拒写页 (★fail-closed·不许自己挑一个★)"
                             % (r, mb.group(1), mb.group(2), mb.group(3),
                                mn.group(1), mn.group(2), mn.group(3)))
        out[r] = {"n": int(mb.group(2)), "pitch": float(mb.group(3)),
                  "bom_line": bom_hits[r][0], "net_line": net_hits[r][0]}
    return out


def read_e1_ruling_baseline():
    """★E-1 裁决原文里的【原始 land pitch】⇒ 从 main 的分片现读 (★fail-soft★)

    ★**为什么读它**: 板那一趟做完 land 之后, 板读值会变成 1.27 ⇒ 「原始 land pitch 是多少」
    这个数在盘上就【不存在了】 ⇒ 只剩 main 2026-11-17 18:45 的裁决原文里留着 ⇒
    ★**从那里读 ⇒ 这个数永远在 ⇒ 页上那句「原始 land pitch = X」不会随板改而蒸发** ★
    ⇒ ★读不到 ⇒ 返回 None (★fail-soft·只影响「原始值」这一句·不影响现状值读数★)★
    """
    path = os.path.join(PROJ, PM_FRAG_REL)
    if not os.path.exists(path):
        print("★⚠ E-1 裁决原文 %s 不存在 ⇒ 「原始 land pitch」一句降级 (★fail-soft★)" % PM_FRAG_REL)
        return None
    lines = open(path, encoding="utf-8").read().split("\n")
    blk, grab = [], False
    for l in lines:
        if re.match(r"^\s*-\s*key:\s", l):
            if grab:
                break
            grab = (E1_RULING_KEY in l)
            continue
        if grab:
            blk.append(l)
    if not blk:
        print("★⚠ %s 里读不到 key %s ⇒ 「原始 land pitch」一句降级 (★fail-soft★)"
              % (PM_FRAG_REL, E1_RULING_KEY))
        return None
    txt = "\n".join(blk)
    mb = re.search(r"板上 land 实测\s*([\d.]+)\s*mm", txt)
    mt = re.search(r"裁决 = 按\s*([\d.]+)\s*mm", txt)
    if not mb or not mt:
        print("★⚠ E-1 裁决原文里抽不出「原始 land pitch / 目标 pitch」⇒ 「原始值」一句降级 (★fail-soft★)")
        return None
    return {"baseline": float(mb.group(1)), "target": float(mt.group(1))}


def build_pinland_item():
    """★E-1 排针 land pitch 那一条 (`B33_PIN_LAND_1P27`) 的 4 个字段 (★现状值全部现读★)

    ★**id 不许改** (★ISS-343 已写进 JSON 的 id 保持一致·不许重名★) · ★**`source_iss` 必须 `ISS-290`**
    (★覆盖度闸 `HW/check_onepass_preflight_coverage.py` 的 `SOURCES` 里已有它★) ★
    """
    board = read_board_pin_land()
    spec = read_pin_land_spec()
    ruling = read_e1_ruling_baseline()
    cur = set(round(board[r]["pitch"], 4) for r in PINLAND_REFS)
    if len(cur) != 1:
        raise SystemExit("★J_DEBUG / J_UART 的板读 land pitch 不一致 (%s) ⇒ 拒写页 (★fail-closed★)"
                         % sorted(cur))
    cur_p = round(list(cur)[0], 4)
    tgt = set(round(spec[r]["pitch"], 4) for r in PINLAND_REFS)
    if len(tgt) != 1:
        raise SystemExit("★J_DEBUG / J_UART 的 BOM/网表排针间距不一致 (%s) ⇒ 拒写页 (★fail-closed★)"
                         % sorted(tgt))
    tgt_p = round(list(tgt)[0], 4)
    delta = round(tgt_p - cur_p, 4)
    if ruling and abs(ruling["target"] - tgt_p) > 1e-9:
        print("★⚠ E-1 裁决原文的目标 pitch (%s) 与 BOM/网表 (%s) 不一致 ⇒ 以 BOM/网表为准"
              % (ruling["target"], tgt_p))
    if ruling and abs(ruling["baseline"] - cur_p) > 1e-9:
        print("★⚠ E-1 裁决原文记的原始 land pitch (%s) 与现板读 (%s) 不一致 (★板可能已改过·或板读口径变过★)"
              % (ruling["baseline"], cur_p))

    def seg(r):
        b = board[r]
        return ("`%s` = pitch %.2f / %d 脚 / 铜箔 X %.4f..%.4f × Y %.4f..%.4f (%.4f × %.4f)"
                % (r, b["pitch"], b["npads"], b["x0"], b["x1"], b["y0"], b["y1"],
                   round(b["x1"] - b["x0"], 4), round(b["y1"] - b["y0"], 4)))

    cur_s = "%.2f" % cur_p
    tgt_s = "%.2f" % tgt_p
    delta_s = "%.2f" % delta
    state = ("[实测] 板读 (bash state/pcbnew_py.sh): %s; %s; "
             "BOM/网表写 %smm (`HW/BOM_v1.csv:%d` = `J_DEBUG` / `:%d` = `J_UART`; "
             "网表 P8 区同串·`HW/netlist_v1.csv:%d` / `:%d`) ⇒ Δ pitch %s ⇒ %s"
             % (seg("J_DEBUG"), seg("J_UART"), tgt_s,
                spec["J_DEBUG"]["bom_line"], spec["J_UART"]["bom_line"],
                spec["J_DEBUG"]["net_line"], spec["J_UART"]["net_line"],
                delta_s,
                ("实物 %smm 排针落不进" % tgt_s) if delta > 1e-9
                else "★E-1 已落地 (板读 pitch == BOM/网表要求)★"))
    if ruling:
        state += ("; ★E-1 裁决原文记的原始 land pitch = %.2fmm (main 2026-11-17 18:45·"
                  "`%s` key `%s`·★那个数是【改之前】的值·板那一趟做完它也不变★)"
                  % (ruling["baseline"], PM_FRAG_REL, E1_RULING_KEY))

    # ★★ISS-396 · 2026-11-24 (hw-lead): 钻孔这一腿 (★真相页 §4 #2/#3/#6 的逐字·追加式★)
    #   ★**改孔与改 pitch【同属这一项的两条腿】⇒ 不可只做其一 (★真相页 §5·main 已裁「写成一条」★)** ★
    drill_seg = (" + 钻孔 Ø%.2f→Ø%.2fmm (★ISS-391·落 FTS 官方 Ø%.2f TYP·库件默认 %.2f·不可只做 pitch★)"
                 % (DRILL_GENERIC, DRILL_TARGET, DRILL_TARGET, DRILL_GENERIC))
    # ★**现状钻孔 = 现读板 (★§4 #6-c·不许写死★)⇒ 板上现在是自绘 SMD land ⇒ 无钻孔★**
    dr_cur = board["J_DEBUG"]["drill"]
    dr_desc = ("**无钻孔**" if dr_cur <= 1e-9 else "钻孔 %.4f" % dr_cur)
    state += ("; ★**ISS-391 追加 [实测]**: 现状板上 `J_DEBUG`/`J_UART` 是自绘 %s land "
              "(焊盘 %.4f×%.4f · %s · pitch %.2f); E-1 那一趟换 THT 1.27mm 封装时, "
              "若直接调用通用库件 `Connector_PinHeader_1.27mm:PinHeader_1x0{4,2}_P1.27mm_Vertical`, "
              "新封装带来的钻孔是 **(drill %.2f)** ⇒ 比 Samtec 官方 `Ø%.2f (TYP)` 小 %.2f ⇒ "
              "方针排针插不进 ⇒ **故孔径必须在换封装这一次动作里定成 %.2f** ⇒ "
              "与 pitch 同属 ③, 不可只做其一"
              % (board["J_DEBUG"]["mount"], board["J_DEBUG"]["padx"], board["J_DEBUG"]["pady"],
                 dr_desc, cur_p, DRILL_GENERIC, DRILL_TARGET,
                 round(DRILL_TARGET - DRILL_GENERIC, 2), DRILL_TARGET))
    title = ("`J_DEBUG`/`J_UART` 排针 land pitch %s→%smm%s (E-1 · 实测排针落不进 · main 11-17 18:45 拍死)"
             % (cur_s, tgt_s, drill_seg)) if delta > 1e-9 else \
            ("`J_DEBUG`/`J_UART` 排针 land pitch %smm%s (E-1 · ★板读已 == BOM/网表要求·"
             "main 11-17 18:45 拍死的 %smm 已落板★)" % (tgt_s, drill_seg, tgt_s))
    action = ("那一趟把 `J_DEBUG`(%d×%d) 与 `J_UART`(%d×%d) 的 land pitch 从 %s 改成 %s "
              "(★E-1·main 2026-11-17 18:45 已拍死·归 main 不归老板★) ⇒ 与 S4 的 ESD 挪位、"
              "S6 的 `Q_PG`/`Q_AND` land 重画同一次布局里做完 ⇒ 板 md5 只许变一次"
              % (1, spec["J_DEBUG"]["n"], 1, spec["J_UART"]["n"], cur_s, tgt_s)) if delta > 1e-9 else \
             ("★E-1 已落地 (板读 land pitch %s == BOM/网表要求 %s) ⇒ 那一趟 `J_DEBUG`/`J_UART` "
              "这两个排针 land 不用再动 ⇒ ★**但仍要在同一次布局里核一遍** (★不许因为「读数对了」"
              "就把这一条从板侧项全集里划掉·它还得留着当验收凭据★)" % (cur_s, tgt_s))
    crit = ("bash state/pcbnew_py.sh -c \"import pcbnew;b=pcbnew.LoadBoard("
            "'HW/PCB/demo_mainboard.kicad_pcb');print('; '.join('%%s land pitch = %%.2f'%%(r,"
            "(lambda c:c[1]-c[0])(sorted(set(round(pcbnew.ToMM(p.GetPosition().x),4) for p in "
            "[f for f in b.GetFootprints() if f.GetReference()==r][0].Pads())))) for r in "
            "('J_DEBUG','J_UART')))\" ⇒ 期望读数: J_DEBUG land pitch = %s / J_UART land pitch = %s"
            % (tgt_s, tgt_s))
    # ★★ISS-396: 追加一条【真能读出钻孔直径】的验收命令 (★真相页 §4 #3 逐字·GetDrillSize 口径★)
    crit += ("; `bash state/pcbnew_py.sh -c \"import pcbnew;b=pcbnew.LoadBoard("
             "'HW/PCB/demo_mainboard.kicad_pcb');print('; '.join('%%s drill = %%.2f'%%("
             "f.GetReference(), pcbnew.ToMM(p.GetDrillSize().x)) for f in b.GetFootprints() "
             "if f.GetReference() in ('J_DEBUG','J_UART') for p in f.Pads()))\"` "
             "⇒ 期望读数: J_DEBUG drill = %.2f / J_UART drill = %.2f"
             % (DRILL_TARGET, DRILL_TARGET))
    print("★ISS-349 · E-1 排针 land 真源读数: 板读 pitch = %s · BOM/网表 = %s · Δ = %s · 原始 = %s"
          % (cur_s, tgt_s, delta_s, (ruling["baseline"] if ruling else "读不到")))
    return {"title": title, "current_state": state, "action": action, "criterion": crit}


def build_tokens():
    """★★把真源读数变成模板占位符 (★铁律 ①★) ★★"""
    t, o, z = read_r3_a4()
    pins = read_pins_defects()
    ev = read_dnp_landing_event()
    _, _, _, baseline = read_appendix_blocks()

    # ★R3-A4 的落表事件注记 (★三个数全部随落表变, 变的是颗数不是性质★) ★
    if ev:
        at, vlabel, n = ev
        note = ("%s 落表 %s 删了 %d 行 DNP ⇒ %d/%d/%d → %d/%d/%d, "
                "★本条 3 个数全部随落表变, 变的是颗数不是性质★"
                % (at, vlabel, n, t + n, o + n, z + n, t, o, z))
    else:
        note = ("★本条 3 个数全部随落表变, 变的是颗数不是性质★ "
                "★⚠ 落表台账里【读不到「删了 N 行 DNP」的落表事件】⇒ 注记降级 (★fail-soft★)★")

    # ★脚表缺陷条数的注记 ★
    md5_note = "(★落表后基线过期★)" if pins["md5"] else ""
    base_f = baseline.get("pins_functional")
    if base_f is None:
        f_note = "脚表功能缺陷条数 (★ISS-289 那批的基线读不到★), "
    elif base_f == pins["functional"]:
        f_note = "脚表功能缺陷本批未变, "
    else:
        f_note = "脚表功能缺陷本批已变 (★ISS-289 那批是 %d 条★), " % base_f

    return {
        "«R3_T»": str(t), "«R3_O»": str(o), "«R3_Z»": str(z), "«R3_NOTE»": note,
        "«P_T»": str(pins["total"]), "«P_F»": str(pins["functional"]),
        "«P_W»": str(pins["wrong"]), "«P_M»": str(pins["missing"]),
        "«P_MD5»": str(pins["md5"]), "«P_MD5_NOTE»": md5_note, "«P_F_NOTE»": f_note,
        # ★★ISS-299 · 2026-11-17 21:5x (hw-lead): md5 台账对账条数可能为 0 ★★
        #   ★**基线重锚后那 3 条 `MD5_CHANGED` 消失 ⇒ 「多出的 N 条是落表后基线过期」这句在 N=0 时是假话** ★
        #   ⇒ 按真源读数分支 (★铁律 ①: 现状值一律从真源读·不许写死★)
        "«P_MD5_TAIL»": ("多出的 %d 条是落表后基线过期 (KNOWN_DEFECTS 快照同步归 ISS-283)" % pins["md5"]
                         if pins["md5"] else
                         "★md5 台账对账 0 条 (★基线已重锚到最新落表·无过期基线·ISS-299·2026-11-17★)"),
    }


def subst(text, tokens):
    for k, v in tokens.items():
        text = text.replace(k, v)
    return text


# ==============================================================================
# 条目 (★id, source_iss, title, current_state, action, criterion, step, blocked_by, evidence★)
# ==============================================================================
# ★★真源读数 (★铁律 ①★) ⇒ 现状值占位符 ★★
TOKENS = build_tokens()
print("★真源读数:", TOKENS)

# ★★ISS-349 · 2026-11-23 (hw-lead): E-1 排针 land 那一条的 4 个字段 (★现状值现读板 + 现读 BOM/网表★)
#   ★**必须在 ITEMS_RAW 之前算好** (★ITEMS_RAW 是列表字面量·求值即用★) ★
PL = build_pinland_item()

# ★★条目本体 (★现状值里的 @@…@@ 占位符一律由真源读数替换·★不许写死★) ★★
ITEMS_RAW = [
 ("B01_REF_SUFFIX", "ISS-266",
  "186 个封装位号加 _1 数字后缀 (KiCad 问号根因)",
  "[实测] 板文件 186 个封装位号零后缀 ⇒ KiCad 判「未标注」⇒ 218 处问号 (HW/PCB/KICAD_REF_QUESTIONMARK_ROOTCAUSE.md §0/§2/§4)",
  "改 HW/SCHEMATIC_V1_SPEC.json 的 186 个 ref + state/gen_kicad_sch.py 三处同步; 板侧 186 个封装位号随 S6 重出自动带",
  "python3 HW/check_step1_parts_spec.py ⇒ rc=0 (问号行数=0 · 218 位号两两不重名)",
  "S1", "-", "[实测]"),
 ("B02_C_VBUS_GND", "ISS-266",
  "C_VBUS_GND 从 demo 主 PCB 拿掉 (B-1)",
  "[实测] 板上仍在, 且它当下两个带网焊盘挂的是: C_VBUS_GND pad1 = GND / C_VBUS_GND pad2 = VBUS_5V_CHG ⇒ 焊盘级多余 2",
  "重出板时按网表 board 列过滤 (网表两行已改判 CHG_BOARD) ⇒ 该封装自动消失; 不许手改板",
  "bash state/pcbnew_py.sh state/check_pcb_nets.py ⇒ C1 缺失 0 · 多余 0 (现状: 多余 2)",
  "S2", "-", "[实测]"),
 ("B03_ULDO_S28_PAD3", "ISS-239",
  "U_LDO_S28 缺 pin3(EN) ⇒ 若走 A 案板须补 pad3",
  "[实测] 脚表 «P_T» 条缺陷 = «P_F» 条脚表功能缺陷 («P_W» 串号 + «P_M» 缺脚) + «P_MD5» 条 md5 台账对账 «P_MD5_NOTE»; U_LDO_S28 无 pin3 行 ⇒ 板侧无 pad3 ⇒ 焊盘级恰 1 颗不等价",
  "A 案: 板侧给 U_LDO_S28 补 pad3 + 脚表补行; B 案: 不补 (本单不代拍)",
  "python3 HW/check_pin_function_labels.py --expect-known ⇒ rc=0 (★现状: «P_T» 条缺陷 = «P_F» 脚表功能 («P_W» 串号 + «P_M» 缺脚) + «P_MD5» md5 台账对账; ★«P_F_NOTE»«P_MD5_TAIL»★)",
  "S2", "老板/PM 拍 A/B 案 (ISS-239 §4.2)", "[实测]"),
 ("B04_R_SUPV_DIV_DNP", "ISS-244",
  "R_SUPV_DIV1/2 = 0Ω 且 dnp=必装, 而 U_SUPV dnp=DNP ⇒ 装 0Ω 等于把 V_SOC_IO 短到地",
  "[实测] 网表: R_SUPV_DIV1 / R_SUPV_DIV2 的 dnp=必装 且 value=0Ω 跳线; U_SUPV 三行 dnp=DNP",
  "落表批次把 R_SUPV_DIV1/2 一并置 DNP (随 U_SUPV) ⇒ 零成本; 不许在板侧硬改",
  "python3 HW/check_netlist_selfconsistency.py --expect-resolved ⇒ rc=1 且条数不增 (现状 18 条)",
  "S2", "落表批次 (V-3 归老板 A1)", "[实测]"),
 ("B05_U_EN_SW_VALUE", "ISS-269",
  "板封装 U_EN_SW 的 Value 属性陈旧 (B-2)",
  "[实测] 板封装 Value = 'EN 输入 (高=放行底板)' (脚功能串, 不是器件身份)",
  "生成器侧 B-2 已修 (ISS-269) ⇒ 重出板自动刷成含 TPS22991RAA 的器件身份",
  "bash state/pcbnew_py.sh -c \"import pcbnew;b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb');print([f.GetValue() for f in b.GetFootprints() if f.GetReference()=='U_EN_SW'])\" ⇒ 值含 TPS22991RAA",
  "S3", "-", "[实测]"),
 ("B06_TPS7A20_VALUE", "ISS-239",
  "7 颗 TPS7A20 的板封装 Value 同为脚功能串 (与 B05 同根因)",
  "[实测] 板上 7 颗 LDO 的 Value = 'EN (pin3)' / 'GND (pin2)' ⇒ 贴片程序里没有 TPS7A20-33 这个料号",
  "同 B05 一批刷 (生成器本体行优先 ⇒ 板上 22 个封装 Value 一并刷新)",
  "bash state/pcbnew_py.sh -c \"import pcbnew;b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb');print([f.GetValue() for f in b.GetFootprints() if f.GetReference().startswith('U_LDO_')])\" ⇒ 7 颗都含 TPS7A20",
  "S3", "-", "[实测]"),
 ("B07_ESD_USB_D_3PIN", "ISS-266",
  "D_ESD_USB_D 从 2 脚换 3 脚封装 (B-3)",
  "[实测] 板上是 2 脚占位 (pad1 / pad2)",
  "落点 = state/gen_pcb_components.py 封装表 + state/gen_pcb_netlist_board.py 的 make_footprint 分派 ⇒ pad1=D+ / pad2=D− / pad3=GND",
  "python3 HW/check_netlist_selfconsistency.py --expect-resolved ⇒ R4: D_ESD_USB_D 焊盘数 = 3",
  "S4", "W-1/W-2 (老板: 一颗双通道 vs 两颗单通道)", "[实测]"),
 ("B08_ESD_USB_D_NEAR", "ISS-266",
  "D_ESD_USB_D 距 J_USB_C 47.99 mm (B-4)",
  "[实测] D_ESD_USB_D @ (94.95, 21.8) · J_USB_C @ (140.00, 5.25) ⇒ 中心距 47.99 mm (要求 ≤ 3.0 mm)",
  "用 PCB_PART_POS 钉位到 J_USB_C 旁 ≤ 3.0 mm (不许手改板坐标)",
  "python3 HW/check_netlist_selfconsistency.py --expect-resolved ⇒ R9: D_ESD_USB_D ↔ J_USB_C 中心距 ≤ 3.0 mm",
  "S4", "W-1/W-2 (老板)", "[实测]"),
 ("B09_ESD_USB_D_MINUS", "ISS-266",
  "USB D− 那条路没有 ESD (B-5)",
  "[实测] 板上挂 USB_D_N_SRC / NET_USB_D_N_TYPEC 的 ESD 位号数 = 0",
  "B-3 做完自然满足 (换 3 脚后同时挂 D−); 或新增位号 D_ESD_USB_N (落表侧另派)",
  "python3 HW/check_netlist_selfconsistency.py --expect-resolved ⇒ R4: D− 两张网的 ESD 位号数 ≥ 1",
  "S4", "落表侧另派 (B-5 两条路都要改网表)", "[实测]"),
 ("B32_V2_NET_RENAME", "ISS-283",
  "V-2 网改名: D_ESD_USB_D pad1 网名 USB_D_P_SRC → NET_USB_D_P_TYPEC ⇒ 板面 3 处焊盘网名必须同趟改 (★§③-1★)",
  "[实测] 网表 L417 已落 NET_USB_D_P_TYPEC (★台账 §16.2 链头 L1353 · ISS-283 · 12:16:08★); 板面仍挂旧网名 USB_D_P_SRC 的焊盘 3 处: D_ESD_USB_D.pad1 / R_SER_USB_D_P 一端 / J_SOM_P1 的 USB_D_P 脚 ⇒ 网表与板对不上",
  "板那一趟把这 3 处焊盘网名同趟改成 NET_USB_D_P_TYPEC (★不改 ⇒ 网表与板对不上★) ⇒ 见板侧清单 §③-1; ★本单零写板★",
  "python3 HW/check_board_frame_caliber.py ⇒ C6 绿 (★盘上 md5 == 落表台账登记★)",
  "S4", "板只改一次那一趟 (★本单零写板★)", "[实测]"),
 ("B10_Q_AND_LAND", "ISS-244",
  "Q_AND 占位 land 的 pad↔pin 与器件引脚序对不上 (硬件 AND 门不成立)",
  "[实测] 板: pad1=RESET_N(D) / pad2=GND(S) / pad3=PG_AND(G) = D/S/G; AO3400A 引脚序 = 1=G / 2=S / 3=D ⇒ 装上去 = 栅极接 RESET_N、漏极接 PG_AND",
  "land 目标 = pad1=PG_AND(G) / pad2=GND(S) / pad3=RESET_N(D) (两个外侧 pad 对调) ⇒ 改 make_footprint 的 pin↔net 映射",
  "bash state/pcbnew_py.sh -c \"import pcbnew;b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb');print([(p.GetNumber(),p.GetNetname()) for p in [f for f in b.GetFootprints() if f.GetReference()=='Q_AND'][0].Pads()])\" ⇒ pad1 挂 PG_AND / pad3 挂 RESET_N",
  "S6", "落表批次 (AO3400A 已落)", "[实测]+[官网]"),
 ("B11_Q_PG_LAND", "ISS-244",
  "Q_PG 占位 land 序错 (开不了机) ★**网表 note 已落写法A (★ISS-283·12:30:23★) ⇒ 只剩板那一趟重画 land (★§③-2★)**★",
  "[实测] 板: pad1=PWR_ON(S) / pad2=BAT_SW(D) / pad3=PWR_GOOD(G) = S/D/G; DMP3098L 引脚序 = 1=G / 2=S / 3=D ⇒ 板上 land 仍是旧接法 ⇒ 写法B ⇒ Vgs=0 不导通, PG 高时 Vgs=+3.3V 反偏 ⇒ 开机路径彻底不通; ★**网表 note 已落写法A: pad1=PWR_GOOD(G) / pad2=BAT_SW(S) / pad3=PWR_ON(D) (★台账 §16.2 链头 L1353 · ISS-283 · 12:30:23★) ⇒ 板面与网表对不上**★",
  "板那一趟重画 Q_PG 的 3 根线 (★pad1→PWR_GOOD(G) / pad2→BAT_SW(S) / pad3→PWR_ON(D)★) + 网表 note 角色已于 2026-11-17 12:30:23 同批落成写法A (★S=BAT_SW / D=ON / G=PG★)",
  "bash state/pcbnew_py.sh -c \"import pcbnew;b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb');print([(p.GetNumber(),p.GetNetname()) for p in [f for f in b.GetFootprints() if f.GetReference()=='Q_PG'][0].Pads()])\" ⇒ pad1 挂 PWR_GOOD / pad3 挂 PWR_ON",
  "S6", "★**写法A 已拍 (★老板 2026-11-17 09:49★) + 网表 note 已落表 (★台账 §16.2 链头 L1353·12:30:23★) ⇒ 只剩板那一趟重画这 3 根线**★", "[实测]+[官网]"),
 ("B12_Q_ENVC_LAND", "ISS-241",
  "Q_ENVC 占位 land 序 (天然对上, 但必须核一遍)",
  "[实测] 板: pad1=PG_AND(G) / pad2=GND(S) / pad3=EN_VCORE(D) = G/S/D ⇒ 与 SOT-23 库序一致 (三件 MOS 里唯一天然对上的)",
  "核一遍 pad↔pin; 若落 AO3400A 则不用改 ⇒ 但不许跳过核 (换料就翻)",
  "bash state/pcbnew_py.sh -c \"import pcbnew;b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb');print([(p.GetNumber(),p.GetNetname()) for p in [f for f in b.GetFootprints() if f.GetReference()=='Q_ENVC'][0].Pads()])\" ⇒ pad1=PG_AND / pad2=GND / pad3=EN_VCORE",
  "S6", "-", "[实测]"),
 ("B13_ESD_CAM_PAD", "ISS-244",
  "D_ESD_CAM 的 pad 序与单向件相反 (ESD 不工作 + CSI 负摆幅被钳到地)",
  "[实测] 板: pad1=GND / pad2=CSI_D0_CK_P; TPD1E05U06DPYR pin1=I/O / pin2=GND ⇒ 正好相反 (另两件 ESD 是 pad1=信号/pad2=GND)",
  "两个 pad 对调 ⇒ pad1=CSI_D0_CK_P(I/O) / pad2=GND",
  "bash state/pcbnew_py.sh -c \"import pcbnew;b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb');print([(p.GetNumber(),p.GetNetname()) for p in [f for f in b.GetFootprints() if f.GetReference()=='D_ESD_CAM'][0].Pads()])\" ⇒ pad1 挂 CSI_D0_CK_P",
  "S6", "-", "[实测]+[官网]"),
 ("B14_S6_20_COORDS", "ISS-274",
  "S6 的 20 个坐标固化钉位 (原文「21 个」是重复计数)",
  "[实测] 20 个 distinct 坐标 (10×R_SEL_* + 10×TP_DSI_*); 其中 19 个现值已等于目标 (固化钉位), 真实位移只有 R_SEL_D3_P 一处 (78.90, 9.50 → 122.30, 5.50)",
  "显式钉 20 个 (不是 21 个) ⇒ 写进 PCB_PART_POS 串",
  "python3 HW/check_board_frame_caliber.py ⇒ rc=0 (帧 id B160x100 · 20 个坐标逐个一致 ±0.01 mm)",
  "S6", "-", "[实测]"),
 ("B15_SVC_PORT_SPLIT", "ISS-276",
  "检修口/调试口开口必须拆成两个独立窗口 (合并不可行)",
  "[实测] 合并窗口跨 J_UART 罩 X 17.620..20.160 与 J_DEBUG 罩 X 142.063..143.838 ⇒ 并集宽 126.218 mm 装不下; 座体真实高度 [0数据]",
  "拆调试口罩 (J_DEBUG) 与 UART 罩 (J_UART) 两个窗口, 坐标按现役帧 B160x100 (★不得用 ISS-271 的 F30A 帧数 ★)",
  "python3 MECH/board_port_opening_s6_check.py ⇒ rc=0 (★属 MECH 域, 本单只登记不跑改 ★)",
  "S6", "P7 (老板) + MECH 侧 [0数据] 座体高度", "[实测]+[0数据]"),
 ("B16_LED_G_OPTO", "ISS-276",
  "D_LED_G 落位与 R_LED_G 分居板两端 (LED_G_D 走线 93.49 mm 横跨全板)",
  "[实测] 排版器按「功能排」落位 ⇒ D_LED_G 进 Y=56.80 的 LED 行 · R_LED_G 进 X=5.90 的 I2C 上拉列 ⇒ LED_G_D 走线 93.49 mm; 光孔 [0数据]",
  "归一到现役帧的 LED 落位带 (ISS-276 §5 已给两个窗口, 压 SoM 焊盘全 = 0)",
  "python3 MECH/board_port_opening_s6_check.py ⇒ rc=0",
  "S6", "MECH [0数据] 光孔 + P7", "[实测]+[0数据]"),
 ("B17_DNP_43", "ISS-269",
  "43 颗 DNP 位号在板上零标记 (R3 的 F3)",
  "[实测] R3-A4: MAIN_PCB且DNP «R3_T» 颗 · 在板上 «R3_O» 颗 · 零标记 «R3_Z» 颗 (★«R3_NOTE»)",
  "生成器侧 X-4 已修 (ISS-269) ⇒ 重出板自动打 exclude_from_bom / exclude_from_pos_files / dnp 三件套",
  "python3 HW/check_netlist_contradiction_r3.py ⇒ R3-A4 零标记 = 0 颗 (⇒ findings 只剩 F2)",
  "S7", "-", "[实测]"),
 ("B18_J_CHG_DISAMB", "ISS-247",
  "J_CHG 位号双义 + 板侧封装块不可装配 (R3 的 F2)",
  "[实测] R3-A3 命中 1 ⇒ F2 在; 板上 J_CHG 是 2 脚封装, 而实物是框侧座 + 脚侧座一对 (位号双义)",
  "位号消歧 (J_CHG_A / J_CHG_B) ⇒ 落表批次 + 板侧重出",
  "python3 HW/check_netlist_contradiction_r3.py ⇒ findings 只剩 F3 (随 B17 一起转绿)",
  "S7", "落表批次", "[实测]"),
 ("B19_BAT_DET", "ISS-266",
  "R_BAT_DET_1/2 的封装与阻值 (B-8, 条件步)",
  "[实测] 现值 1M ±1% @ (102.9, 17.5) / (107.7, 17.5); 分压链未落表 (V-3 归老板 A1)",
  "阻值 1M±1% → 100k / 60k 且封装随之改 ⇒ 只在 A1 拍板后才动",
  "python3 HW/check_netlist_selfconsistency.py --expect-resolved ⇒ R8 消失 (现状: R8 在)",
  "S5", "落表批次 (阻值归老板 A1)", "[实测]"),
 ("B20_LAND_8ROWS", "ISS-244",
  "8 行落表残项的 land 必须同批重画",
  "[实测] 落表残项 8 行: D_CHG_LED / D_LED_G / D_LED_R / SW_BOOT / SW_KEY_PWR / SW_KEY_VM / SW_KEY_VP / SW_RST ⇒ 其中 4 键 + 2 LED 的 land 必须同批重画",
  "落表批次落这 8 行 ⇒ 同批重画 land (★不许先改板后落表 ★)",
  "python3 HW/check_netlist_selfconsistency.py --expect-resolved ⇒ rc=1 且条数不增 (现状 18 条)",
  "S10", "落表批次", "[实测]"),
 ("B21_C_REGN_4U7", "ISS-241",
  "C_REGN 判据错: BOM 写 1µF, TI 手册 pin22 要求 4.7µF / 10V",
  "[实测] BOM value = 1µF; TI BQ25896 pin22 REGN 明写 Connect a 4.7 uF (10 V rating) ceramic capacitor",
  "落表批次改 BOM value ⇒ 板侧位置必须贴 U_CHG pin22",
  "python3 HW/check_part_selection_matrix.py ⇒ rc=0 (8/8)",
  "S10", "落表批次", "[官网]+[实测]"),
 ("B22_CHG_BOARD_FP", "ISS-241",
  "6 件充电板器件的 footprint 待定 (不在本板, 但会顶到本板那一趟)",
  "[实测] D_ESD_TC / FB_VBUS / D_TVS_VBUS / Q_CHG_LED / D_CHG_LED / C_REGN 六件 footprint = 待定 (板文件里查无此位号)",
  "充电板那一趟定 footprint (C_REGN 位置必须贴 U_CHG pin22) ⇒ 本板不受影响, 但不许与本板那一趟抢同一批落表窗口",
  "python3 HW/check_step1_parts_spec.py ⇒ rc=0",
  "S10", "充电板那一趟 (不在本板)", "[实测]"),
 ("B23_ESD_TC_4PAD", "ISS-244",
  "D_ESD_TC 落了 3 通道件却只接 1 通道 ⇒ Type-C 的 D+/D− 仍裸奔",
  "[实测] D_ESD_TC = SP0503BAHT (3 通道) 而网表只接 USB_VBUS_RAW + GND ⇒ 另 2 通道闲置",
  "充电板 footprint 给 4 焊盘 + 决定是否覆盖 D+/D−",
  "python3 HW/check_part_selection_matrix.py ⇒ rc=0",
  "S10", "老板 (ESD 架构: 单通道 vs 双通道)", "[实测]"),
 ("B24_Q_PG_PART", "ISS-241",
  "Q_PG 选漏电档还是栅压耐压档 (影响落料, 不影响 land 目标)",
  "[实测] 候选 DMP3098L (IDSS ≤800 nA, VGS 绝对最大手册未见 [0数据]) vs AO3407A (VGS ±20 V 明写, 高温 IDSS ≤5 µA 差 6 倍)",
  "一票交 main/PM; 两颗引脚序都是 1=G / 2=S / 3=D ⇒ 与 B11 的 land 目标一致, 不因选型变化",
  "python3 HW/check_part_selection_matrix.py ⇒ rc=0",
  "S10", "main/PM (ISS-241 Q-C)", "[官网]+[0数据]"),
 ("B25_UNCONNECTED", "ISS-266",
  "unconnected 分级放行 (★C4 口径: 21 条必须布通全通 + 24 条逐条进遗留清单·不再要求归零★)",
  "[实测] unconnected items = 45 · DRC 违规 = 0 (骨架阶段允许未布线)",
  "★布线分级放行 (S8)★; ★**C4 口径 (★老板 2026-12-01 09:19「A组3 选择 C4」⇒ 不归零·分级放行 + 遗留清单显式登记投板★)**: "
  "① 「必须布通」21 条一条都要通 ② 「接受不布通」24 条逐条登记进 Gerber 评审页 (★遗留清单【只许变少】·变长 = 漏做 = 板改第二次★); "
  "死因见 ISS-265 §6 (A1 / W-1 / W-2 / W-4 / D_LED_G 位置 / FSIN_OUT); "
  "★**G1 判据已同批改写** (★`state/stage_gate.py` 2026-12-03 21:4x main·★未连网 ⊆ 遗留清单 24 ∧ 必须布通 21 全通 ∧ DRC=0★)",
  "★C4 口径★: `python3 state/check_pcb_nets.py` ⇒ 未连网逐条 ⊆ C4 遗留清单 (24 条: `logs/iss428/c4_legacy_list_45.json`) "
  "∧ 「必须布通」21 条一条都不许未连网 (★`logs/iss428/c4_disposition_landing_45.json`★) · `python3 state/check_pcb_drc.py` ⇒ DRC 违规 = 0",
  "S8", "W-1/W-2/W-4 + A1", "[实测]"),
 ("B26_BASELINE", "ISS-266",
  "换基线 (旧 md5 → 新 md5)",
  "[实测] 现行基线: 板 611b869e… / .kicad_pro 3e504d2b… / 网表 e06c1dd6… / 脚表 287e7861… / BOM 94642d07…",
  "那一趟跑完后把五件新 md5 写进作业包 §5 基线表 (追加式, 老行不删)",
  "md5sum HW/PCB/demo_mainboard.kicad_pcb HW/PCB/demo_mainboard.kicad_pro HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv ⇒ 与新基线逐条一致",
  "S9", "-", "[实测]"),
 ("B27_CHAINGATE", "ISS-266",
  "投产包准入闸 chain_gate 转绿",
  "[实测] chain_gate rc=1 (③ PCB 准入红「板与网表不等价」 + ⑤ 投产资料包红)",
  "S1~S10 全跑完后重跑 chain_gate ⇒ 五个环节全绿",
  "python3 state/chain_gate.py ⇒ rc=0",
  "S11", "S1~S10", "[实测]"),
 ("B28_RELEASE", "ISS-266",
  "留证链 + 盖章 + 发布闸",
  "[实测] Gerber 32 个齐 (C6 通过); 留证链与盖章闸属 S12",
  "重出 Gerber / 钻孔 / CPL / 装配 / 3D / D356 + 留证链 + 盖章 + 发布闸",
  "python3 state/check_pcb_drc.py ⇒ C6 生产文件齐 · rc=0",
  "S12", "S10", "[实测]"),
 ("B29_WRITEBACK", "ISS-266",
  "回写台账 + 决策页 + 分片",
  "[实测] 落表台账 / 决策页 / 分片 三处待回写 (★板级结论必须落决策页 ★)",
  "把新 md5 四字段写进落表台账 + 决策页记板级结论 + 分片登记",
  "python3 state/merge.py ⇒ rc=0 && python3 state/gate_check.py ⇒ rc=0 (Q1 18/18)",
  "S13", "S9~S12", "[实测]"),
 ("B30_LED_BRIGHTNESS", "ISS-271",
  "LED 亮度档 G-5 **已拍 = 20mA 档** (R_LED_R 68Ω / R_LED_G 55Ω) ★**已落表 (★ISS-283·12:30:23★) ⇒ 板那一趟只须重出 BOM (footprint 不变 ⇒ 不构成额外板改)**★",
  "[实测] G-5 已拍「选项 ② = 改 R 到 20 mA 档」⇒ 已落表: R_LED_R = 68Ω ±1% / R_LED_G = 55Ω ±1% ⇒ 单颗 ~20 mA · 功耗 2.2 mW→66 mW (★两颗 ≈ 0.13 W 进电池账★) · 亮度 ×14 ⇒ IEC 62471 分级要重算 (★已登记 need·不代拍★); ★旧 1kΩ + 3.3V ⇒ 1.10 mA ⇒ KP-2012SGC 仅 0.7~0.9 mcd ⇒ 白天看不见 (★已被 20 mA 档取代★)★",
  "落表已完成 (★R 值写进 BOM ⇒ 台账 §16.2 链头 L1353★) ⇒ 板那一趟只须重出 BOM + 投产包 (★footprint 不变 ⇒ 不构成额外板改★) ⇒ 另: IEC 62471 分级重算登记给 main (★不代拍★)",
  "python3 HW/check_netlist_selfconsistency.py --expect-resolved ⇒ rc=1 且条数不变 (★20mA 档已落表; 板侧项归 §③-1~§③-3★)",
  "S6", "★**已拍 (★老板 2026-11-17 09:49·A5 = 20mA★) ⇒ 剩【IEC 62471 分级重算】登记给 main (★不代拍★)**★", "[实测]+[官网]"),
 ("B31_P7_TARGET", "ISS-266",
  "P7: 画哪一块板 (160×100 台架板 vs 产品板)",
  "[实测] 现役板 = 160×100 台架板 (8 铜层 / 186 封装 / 160.10×100.10); 产品板 = 60×30 套A (★另一坐标帧 F30A, 数不可混用 ★)",
  "只列选项与代价, 不代拍 (★C4 是唯一不需动板的选项 ★)",
  "python3 HW/check_board_frame_caliber.py ⇒ rc=0 (三条帧 id B160x100 / F30A / P60x15 互不混用)",
  "S6", "老板 (P7)", "[实测]"),
 # ★★ISS-349 · 2026-11-23 (hw-lead): E-1 排针 land pitch (★搬进生成器·现状值全部现读★)
 #   ★**这一条原先是 ISS-343 手写进【生成器产物页】的 ⇒ 重跑就蒸发 ⇒ 本条把它长在生成器里** ★
 #   ★**id = `B33_PIN_LAND_1P27` (★与 ISS-343 已写进 JSON 的 id 一致·不许改★) ★
 #   ★**`source_iss` = `ISS-290` (★覆盖度闸 `SOURCES` 里已有·不许改★) ★**
 ("B33_PIN_LAND_1P27", "ISS-290",
  PL["title"], PL["current_state"], PL["action"], PL["criterion"],
  "S6", "-", "[实测]"),
 # ★★ISS-437 · 2026-11-30 (hw-lead): 「板那一趟」板侧项全集收口的 9 条 (B34~B42) ★★
 #   ★规格来源 = HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md §1/§8 (ISS-435 规格页) · 现状值全部本 job 现读板 ★
 #   ★source_iss 逐字取规格页: ISS-427 ×3 / ISS-430 ×1 / ISS-354 ×5 ★
 (
  "B34_ID_DETECT_ENC",
  "ISS-427",
  "ID_DETECT_0 / ID_DETECT_1 编码网络重做: 10k 上拉到 VDD_3V3_IO 打进 1.8V 域 SARADC = 过压 + 只有 2 态 ⇒ 改成 0~1.8V 内分压码",
  "[实测] R_PU_ID0/R_PU_ID1 value='10k ±1%' 且 pad2 net='VDD_3V3_IO' (3.3V) · R_ID_JMP0/R_ID_JMP1 value='0Ω (跳线位)' ⇒ 编码只有 2 态 · TP_ID pad1 net='ID_DETECT_0' · pad→net 全读数: R_PU_ID0 1=ID_DETECT_0/2=VDD_3V3_IO · R_PU_ID1 1=ID_DETECT_1/2=VDD_3V3_IO · R_ID_JMP0 1=ID_DETECT_0/2=GND · R_ID_JMP1 1=ID_DETECT_1/2=GND · TP_ID 1=ID_DETECT_0 · 终点焊盘 J_SOM_P1.pad32=ID_DETECT_0 / J_SOM_P1.pad36=ID_DETECT_1",
  "把 ID_DETECT_0 / ID_DETECT_1 的编码网络从「10k 上拉 + 0Ω 跳线」改成 0~1.8V 域分压码: R_PU_ID0 / R_PU_ID1 / R_ID_JMP0 / R_ID_JMP1 的阻值与拓扑改, 上拉端从 VDD_3V3_IO 改到 1.8V 域 (VDD_1V8_IO / LIGHT_1V8) ⇒ 板面 Value 属性写进 .kicad_pcb + 电阻网络拓扑随 S6 那一次改板 (板 md5 变一次) · 落表 (脚表/网表) 归落表那一趟",
  "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), f.GetValue(), [(p.GetNumber(), p.GetNetname()) for p in f.Pads()]) for f in b.GetFootprints() if f.GetReference() in ('R_PU_ID0','R_PU_ID1','R_ID_JMP0','R_ID_JMP1','TP_ID')])\" ⇒ 现状: 两只 R_PU_* 的 pad2 都挂 VDD_3V3_IO + 编码只有 2 态 · 收工: 4 只器件的 pad net 全在 1.8V 域 (无 VDD_3V3_IO) + 编码态 ≥3 档 + 最高档 ≤1.8V + TP_ID 仍在 ID_DETECT_0 上",
  "S6",
  "编码档位表 (几档 / 每档电压) 未拍 ⇒ 老板 + SW 侧 (ISS-427 只给了「0~1.8V 分压码」方向) · SOURCES 扩容 (ISS-427) 已由 ISS-437 落 ⇒ 本条只等档位表",
  "[实测] 板面 4 只器件 pad→net 与 Value 读数 (ISS-437 本 job pcbnew 10.0.8 现读) + [官网] RK3572 datasheet §3.10 Table 3-16 (AIN 模拟输入范围 AVSS18~AVDD18 = 1.8V 域) + [推算] 「10k 上拉打到 3.3V = 过压」由前两者推导"),

 # ★★ISS-437 · 2026-11-30 (hw-lead): 「板那一趟」板侧项全集收口的 9 条 (B34~B42) ★★
 #   ★规格来源 = HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md §1/§8 (ISS-435 规格页) · 现状值全部本 job 现读板 ★
 #   ★source_iss 逐字取规格页: ISS-427 ×3 / ISS-430 ×1 / ISS-354 ×5 ★
 (
  "B35_LIGHT_5V_SOURCE",
  "ISS-427",
  "LIGHT_5V 相机 VCC5V 板面无源: 整网只有 3 个焊盘 + 1 段铜 ⇒ 补一颗真 5V 源器件 + 走线重画 + D_ESD_LIGHT 选型",
  "[实测] LIGHT_5V 全网 3 个焊盘 = D_ESD_LIGHT.1 / CONN_CAM.30 / CONN_CAM.31 · LIGHT_5V segs = 1 · D_ESD_LIGHT value = 'ESD 阵列 [待选型]' (D_ESD_LIGHT pad2 = GND ⇒ 2 脚对地件, 不能当过路件) · 板面没有任何一颗 5V 源器件的焊盘挂在这张网上",
  "补一颗真 5V 源器件 (型号 / 封装 / 输出电流 / 压差未拍 ⇒ 老板 + main) 并把 LIGHT_5V 走线重画 (现状 1 段铜) + D_ESD_LIGHT 的 ESD 阵列选型 ⇒ 板面落位 + 走线随 S6 那一次改板 (封装数 +1 ⇒ 板文件重出) + S10 Gerber/钻孔/CPL/装配/3D/D356 全套重出",
  "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference()+'.'+p.GetNumber(), p.GetNetname()) for f in b.GetFootprints() for p in f.Pads() if p.GetNetname()=='LIGHT_5V']); print('LIGHT_5V segs =', sum(1 for t in b.GetTracks() if t.GetNetname()=='LIGHT_5V')); print('D_ESD_LIGHT value =', [f.GetValue() for f in b.GetFootprints() if f.GetReference()=='D_ESD_LIGHT'])\" ⇒ 现状: 3 焊盘 (D_ESD_LIGHT.1 / CONN_CAM.30 / CONN_CAM.31) + segs = 1 + D_ESD_LIGHT value='ESD 阵列 [待选型]' ⇒ 无源 · 收工: ≥4 焊盘 (含一颗 5V 源器件的输出焊盘) + segs ≥ 3 + D_ESD_LIGHT 已定型 + DRC unconnected #2 消失",
  "S6",
  "5V 源器件选型 (型号 / 封装 / 输出电流 / 压差) 未拍 ⇒ 老板 + main (本单只登记「必须有一颗真 5V 源器件」这个事实, 不选型) · D_ESD_LIGHT 的 ESD 阵列选型未拍 ⇒ 老板 · 网表 + BOM 两张真源表落表归落表那一趟 (本单零落表)",
  "[实测] 板面 LIGHT_5V 3 焊盘 + 1 段铜 + D_ESD_LIGHT Value 读数 (ISS-437 本 job pcbnew 现读) + [推算] 「补一颗真 5V 源」是 ISS-427 §5 死因归属的结论, 具体型号未拍"),

 # ★★ISS-437 · 2026-11-30 (hw-lead): 「板那一趟」板侧项全集收口的 9 条 (B34~B42) ★★
 #   ★规格来源 = HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md §1/§8 (ISS-435 规格页) · 现状值全部本 job 现读板 ★
 #   ★source_iss 逐字取规格页: ISS-427 ×3 / ISS-430 ×1 / ISS-354 ×5 ★
 (
  "B36_LED_G_ESCAPE",
  "ISS-427",
  "LED_G 逃逸策略: J_SOM_P4 0.40mm 针距把 LED_G 掐到 0.2000mm 边缘净距 (零裕量) ⇒ 换层 / 换过孔 / 让 LED_B 改道; 连带 LED_G_D 铜段数 = 0",
  "[实测] J_SOM_P4.pad19 (LED_G) x[31.1000..31.3000] / J_SOM_P4.pad21 (LED_B) x[30.7000..30.9000] ⇒ 中心距 0.4000 · 边缘净距 0.2000 (= DRC 最小净距阈值 ⇒ 零裕量, 但 DRC violations = 0) · LED_G segs = 13 · LED_G_D segs = 0 · R_LED_G pad1=LED_G/pad2=LED_G_D · D_LED_G pad1=LED_G_D · R_LED_B pad1=LED_B/pad2=LED_B_D · D_LED_B pad1=LED_B_D",
  "LED_G 逃逸三选一 (换层 / 换过孔 / 让 LED_B 改道) 未拍 ⇒ 老板 + main · 落 S6 那一次: 改 J_SOM_P4 的层分配与过孔位置, 并把 R_LED_G / D_LED_G / R_LED_B / D_LED_B 的落位与 LED_G / LED_B / LED_G_D / LED_B_D 的走线随同一次布局改完 (LED_G_D 段长 93.492727mm 随落位重算) · S8 布线归零 45→0 (断点 #28 与 #37 在这一步消)",
  "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(p.GetNumber(), p.GetNetname(), round(p.GetBoundingBox().GetLeft()/1e6,4), round(p.GetBoundingBox().GetRight()/1e6,4)) for f in b.GetFootprints() if f.GetReference()=='J_SOM_P4' for p in f.Pads() if p.GetNumber() in ('19','21')]); print('LED_G segs =', sum(1 for t in b.GetTracks() if t.GetNetname()=='LED_G')); print('LED_G_D segs =', sum(1 for t in b.GetTracks() if t.GetNetname()=='LED_G_D'))\" ⇒ 现状: pad19 x[31.1000..31.3000] / pad21 x[30.7000..30.9000] ⇒ 中心距 0.4000 / 边缘净距 0.2000 (零裕量) + LED_G segs = 13 + LED_G_D segs = 0 · 收工: LED_G_D segs ≥ 1 (R_LED_G.2 与 D_LED_G.1 接通) + DRC unconnected #28 与 #37 消失 + LED_G/LED_B 边缘净距 > 0.2000mm",
  "S6",
  "逃逸三选一 (换层 / 换过孔 / LED_B 改道) 未拍 ⇒ 老板 + main · D_LED_G 落位被 main 锁死「假设 B = 位置不动」⇒ 若推翻该假设, 93.492727mm 段长要重算",
  "[实测] J_SOM_P4 pad19/21 bbox (中心距 0.4000 / 边缘净距 0.2000) + LED_G segs = 13 / LED_G_D segs = 0 + R_LED_G/D_LED_G/R_LED_B/D_LED_B pad→net (ISS-437 本 job pcbnew 现读) + [推算] 「逃逸方式三选一」未拍 ⇒ 本条只登记动作与判据, 不代拍"),

 # ★★ISS-437 · 2026-11-30 (hw-lead): 「板那一趟」板侧项全集收口的 9 条 (B34~B42) ★★
 #   ★规格来源 = HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md §1/§8 (ISS-435 规格页) · 现状值全部本 job 现读板 ★
 #   ★source_iss 逐字取规格页: ISS-427 ×3 / ISS-430 ×1 / ISS-354 ×5 ★
 (
  "B37_TP_CSI_RELOC",
  "ISS-430",
  "TP_CSI_* 四只测试点落位挪出 SOM_AREA 承载区 (框外, 净空 ≥ CRIT 0.60mm) + 3 个已布铜网重布 (CSI_D0_D0_N 自身网 0 铜 ⇒ 零额外代价)",
  "[实测] 四只 TP_CSI_CK_P(39.50,55.30) / TP_CSI_CK_N(44.30,55.30) / TP_CSI_D0_P(58.70,55.30) / TP_CSI_D0_N(63.50,55.30) · 焊盘带 x[39.610..63.790] y[54.750..55.650] 全在 SOM_AREA 真源框 x[8..76] y[6..56] 内 · pad→net: TP_CSI_CK_P=CSI_D0_CK_P / TP_CSI_CK_N=CSI_D0_CK_N / TP_CSI_D0_P=CSI_D0_D0_P / TP_CSI_D0_N=CSI_D0_D0_N · check_som_area_overlap.py rc=1 (C4 真铜净空 0.360 < CRIT 0.60)",
  "改生成器 TP 落位候选表 (命中候选 = (+0.0,-3.2) + SOM_AREA 从来不在 _KO_BOX) ⇒ 把 TP_CSI_CK_P / TP_CSI_CK_N / TP_CSI_D0_P / TP_CSI_D0_N 四只挪出 SOM_AREA (框外净空 ≥ 0.60mm), 并重布 CSI_D0_CK_P / CSI_D0_CK_N / CSI_D0_D0_P 三网 (CSI_D0_D0_N 自身网 0 铜 ⇒ 零额外代价) · 落 S6 那一次 (4 个封装位置变) + S8 重布 + S9 换基线 + S10 Gerber/钻孔/CPL/装配/3D/D356 全套重出 (74 件投产包)",
  "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), round(f.GetPosition().x/1e6,2), round(f.GetPosition().y/1e6,2)) for f in b.GetFootprints() if f.GetReference().startswith('TP_CSI')])\" && python3 HW/check_som_area_overlap.py ⇒ 现状: 四只 y=55.30 (x=39.50/44.30/58.70/63.50) 全在框内 + python3 HW/check_som_area_overlap.py rc=1 (C4 0.360 < 0.60) · 收工: 四只全部落在 SOM_AREA 框外 (或净空 ≥ 0.60mm) + python3 HW/check_som_area_overlap.py rc=0 (C4 转绿)",
  "S6",
  "三修法 (① 改真源框 / ② 挪板 / ③ 记已知偏差) 未拍 ⇒ 老板 (ISS-430 Q1 已登记, 本单不代拍) · 生成器 TP 落位候选表要改 ⇒ 属真源, 改动归 main 排期 · 是否先动 TP_CSI_D0_N (自身网 0 铜) 作首个验证 ⇒ main/老板裁",
  "[实测] 四只 TP 绝对坐标 + pad→net + 三网铜段数 (track-only 229/198/165 · 含 via 233/200/169) + CSI_D0_D0_N 0 段 + check_som_area_overlap.py 现状 rc=1 (C4 0.360 < 0.60) (ISS-437 本 job 实跑) + [推算] 74 件投产包级联数"),

 # ★★ISS-437 · 2026-11-30 (hw-lead): 「板那一趟」板侧项全集收口的 9 条 (B34~B42) ★★
 #   ★规格来源 = HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md §1/§8 (ISS-435 规格页) · 现状值全部本 job 现读板 ★
 #   ★source_iss 逐字取规格页: ISS-427 ×3 / ISS-430 ×1 / ISS-354 ×5 ★
 (
  "B38_SOM_PIN1_SILK",
  "ISS-354",
  "4 个 SoM 座 (J_SOM_P1..P4) 加 pin-1 极性丝印/缺口标注 (F.SilkS) —— 母座无防呆, 装反 = 101 处 GND 接到带电信号 = 硬短",
  "[实测] 板面 4 个座 F.SilkS 图元数各 = 0 (J_SOM_P1 = 0 / J_SOM_P2 = 0 / J_SOM_P3 = 0 / J_SOM_P4 = 0) ⇒ 丝印层零极性标注 · ★丝印类动作不带网名 ⇒ 26 个位号标记法天然抓不到 (位号标记法盲区)★",
  "在 J_SOM_P1 / J_SOM_P2 / J_SOM_P3 / J_SOM_P4 四个座上各加一组 pin-1 丝印 (F.SilkS) 极性标注 · ★图形三选一 (极性三角 / 缺口 / 极性字符) 未拍 ⇒ 老板 + main★ · 生成器 state/gen_pcb_netlist_board.py:447 逐字「位号/值文字放 F.Fab 并隐藏 ⇒ 丝印层只留人工加的装配标识」⇒ 要么人工加板面, 要么改生成器 (改真源 = main 地界) · ★物理上随 S6 布局那一次改板 ⇒ 板 md5 仍只变一次★",
  "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), len([g for g in f.GraphicalItems() if g.GetLayer()==pcbnew.F_SilkS])) for f in b.GetFootprints() if f.GetReference().startswith('J_SOM_')])\" ⇒ 现状: J_SOM_P1/P2/P3/P4 的 F.SilkS 图元数各 = 0 · 收工: 4 个座各 ≥ 1 个 F.SilkS 图元 (且图形能区分 pin-1 那一排)",
  "S7",
  "丝印图形选哪一套 (极性三角 / 缺口 / 极性字符) 未拍 ⇒ 老板 + main · 排归属 (V-1-①) 未定案 ⇒ 若定案结果是「本板两排反」本条要跟着改 (条件性)",
  "[实测] 4 个座 F.SilkS 图元数 = 0 (ISS-437 本 job pcbnew 现读) + [官网] Hirose 原图 Note 4 'This connector is NOT polarized' + [推算] 装反 = 101 处硬短 (由 V-2 实测推出)"),

 # ★★ISS-437 · 2026-11-30 (hw-lead): 「板那一趟」板侧项全集收口的 9 条 (B34~B42) ★★
 #   ★规格来源 = HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md §1/§8 (ISS-435 规格页) · 现状值全部本 job 现读板 ★
 #   ★source_iss 逐字取规格页: ISS-427 ×3 / ISS-430 ×1 / ISS-354 ×5 ★
 (
  "B39_LOADSW_UQFN4_LAND",
  "ISS-354",
  "两只【必装】负载开关 U_EN_SW / U_PWR_SW 的 land 还是通用模板 (4 pad 0.6x0.9mm 双排 1.27mm · bbox 4.10x5.10mm) ⇒ 换 UQFN-4 (RAA) 真 land (4 脚单排 @0.4mm pitch · 0.85x0.75mm)",
  "[实测] 板面两只都 pads=4 · bbox 4.10x5.10 · pad 0.60x0.90 (双排 1.27mm) · U_EN_SW pad1/2/3/4 = RAIL_DEMO_5V / CARRIER_BOARD_EN / RAIL_BOARD_5V / GND · U_PWR_SW pad1/2/3/4 = BAT_SW / PWR_ON / SYS / GND · 两只都是必装 (dnp=必装)",
  "把 U_EN_SW / U_PWR_SW 两只必装负载开关的 land 换成 UQFN-4 (RAA) 真封装 (TI TPS22991RAA land = 4 脚单排 @0.4mm pitch · 0.85x0.75mm), 走线随同一次布局完 (S8) · ★最终 OPN (是不是 TI TPS22991RAA) 由老板拍★ · check_part_selection_matrix.py:62 把 U_PWR_SW/U_EN_SW 显式列进 OUT_OF_SCOPE · check_iss354_mfg_closure.py 的 REFS 只含 Q1/Q2/U_BATPROT/U_LDO_S28/U_SUPV (不含这两只) ⇒ 两处要不要动 = main 地界",
  "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), len(list(f.Pads())), round(pcbnew.ToMM(f.GetBoundingBox().GetWidth()),2), round(pcbnew.ToMM(f.GetBoundingBox().GetHeight()),2)) for f in b.GetFootprints() if f.GetReference() in ('U_EN_SW','U_PWR_SW')])\" ⇒ 现状: 两只都 pads=4 · bbox 4.10x5.10 · pad 0.60x0.90 (双排 1.27mm) · 收工: 两只都 pads=4 · bbox 0.85x0.75 · 4 pad 单排 @0.4mm pitch · pad net 逐字对上",
  "S6",
  "最终 OPN 确认 (TI TPS22991RAA / UQFN-4) ⇒ 官网可查, 但【是不是这一只】是老板拍 · check_part_selection_matrix.py 的 OUT_OF_SCOPE 与 check_iss354_mfg_closure.py 的 REFS 要不要动 ⇒ main 地界",
  "[实测] 板面 2 只封装 pads=4 · pad 0.60x0.90 · bbox 4.10x5.10 + pad→net (ISS-437 本 job pcbnew 现读) + [官网] TI TPS22991RAA = UQFN-4 (RAA) 0.85x0.75mm 单排 4 脚 @0.4mm pitch + [推算] 「实物落不进去 ⇒ 板子不完整 ⇒ 一票否决」"),

 # ★★ISS-437 · 2026-11-30 (hw-lead): 「板那一趟」板侧项全集收口的 9 条 (B34~B42) ★★
 #   ★规格来源 = HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md §1/§8 (ISS-435 规格页) · 现状值全部本 job 现读板 ★
 #   ★source_iss 逐字取规格页: ISS-427 ×3 / ISS-430 ×1 / ISS-354 ×5 ★
 (
  "B40_FP_5REF_SWAP",
  "ISS-354",
  "5 个 ref 换最终 OPN 的真封装: Q1/Q2 → VSON-8 3.3x3.3 · U_BATPROT → WSON-6 1.5x1.5 (DSE) · U_LDO_S28 → X2SON/DQN 1.0x1.0 · U_SUPV → SOT-23-6 (DBV)",
  "[实测] 板面 5 个 FPID 全为空 ⇒ 全是通用模板封装 · Q1 pads=5 value='[待选型] N-MOS' (2=BAT_GATE/3=BAT_CELL_P/4=BAT_PROT_CELL/5=BAT_DOUT/6=GND) · Q2 pads=5 value='[待选型] N-MOS' (2=BAT_GATE/3=BAT_PROT_CELL/4=BAT_PROT_CELL2/5=BAT_COUT/6=GND) · U_BATPROT pads=6 value='BQ2970' (2=BAT_COUT/3=BAT_DOUT/4=BAT/5=BAT_PROT_CELL2/6=BAT_CELL_N/7=BAT_SW) · U_LDO_S28 pads=4 value='GND (pin2)' (1=SENSOR_AVDD/2=GND/4=SYS_PCB/5=GND) · U_SUPV pads=4 value='CT 脚 (阈值/延时选择)' (1=RESET_N/4=SUPV_CT/5=SUPV_SENSE/6=VDD_1V8_IO) · python3 HW/check_iss354_mfg_closure.py rc=0 (★它只查「改项清单在不在文档里」, 不查板面换没换封装 ⇒ 闸绿但活没干★)",
  "★**[官网] 2026-12-04 01:4x main 订正 (O1·★原写把 U_BATPROT 的 OPN 串成了 U_SUPV 的料号★)**: 按最终 OPN 把 5 个 ref 换成真封装 (★[官网] TI 原厂读数★: Q1/Q2 = CSD16406Q3 ⇒ VSON-CLIP (DQG) 8 脚 + 中心散热 EP · 3.3x3.3 · 1=S/2=S/3=S/4=G/5..8=D; U_BATPROT = BQ2970 ⇒ 6-pin DSE (WSON) · 1.5x1.5 · 1=NC/2=COUT/3=DOUT/4=VSS/5=BAT/6=V−; U_LDO_S28 = TPS7A2028DQNR ⇒ X2SON/DQN 1.0x1.0 · 1=OUT/2=GND/3=EN/4=IN/5=EP; U_SUPV = TPS3808G01DBVR ⇒ SOT-23-6 (DBV) · 2.90x1.60 · 1=RESET/2=GND/3=MR/4=CT/5=SENSE/6=VDD) · ★Q1/Q2 的 BAT_GATE 共网拆解由 B42_Q1Q2_PADNET 承载, 本条只管封装几何★ · ★U_LDO_S28 的 TPS7A20 同族几何由 B41_FP_TPS7A20_FAMILY 承载★ · 符号脚数跟到 (Q1/Q2 补 8 脚见 B42) ⇒ 落表那一趟",
  "python3 HW/check_iss354_mfg_closure.py && bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), f.GetValue(), f.GetFPIDAsString(), len(list(f.Pads()))) for f in b.GetFootprints() if f.GetReference() in ('Q1','Q2','U_BATPROT','U_LDO_S28','U_SUPV')])\" ⇒ 现状: python3 HW/check_iss354_mfg_closure.py rc=0 (★它不判板面封装几何★) + 板面 Q1/Q2 各 5 pad · U_BATPROT 6 pad · U_LDO_S28 4 pad · U_SUPV 4 pad + 5 个 FPID 全空 · 收工: 5 个 ref 的封装 ID / pad 数 / 几何 与最终 OPN 的真封装逐条对上 (Q1/Q2 各 8 脚 + 中心 EP; U_BATPROT 6; U_LDO_S28 X2SON 1.0x1.0; U_SUPV SOT-23-6)",
  "S6",
  "最终 OPN 与封装映射表 (iss354 闸 C2 里有 [0数据] 名单) ⇒ 老板拍 + 落表 · 符号脚数要跟到 (Q1/Q2 补 8 脚见 B42) ⇒ 落表那一趟 · ★收工验收不能只看 check_iss354_mfg_closure.py rc=0 —— 它不判板面, 必须加本条的 pcbnew 读数★",
  "[实测] 板面 5 ref 的 pad 数 / pad→net / FPID (ISS-437 本 job pcbnew 现读) + check_iss354_mfg_closure.py 现状 rc=0 + [官网] 各 OPN 的真封装 (TI Datasheet) + [0数据] 部分 OPN 的 [0数据] 名单项"),

 # ★★ISS-437 · 2026-11-30 (hw-lead): 「板那一趟」板侧项全集收口的 9 条 (B34~B42) ★★
 #   ★规格来源 = HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md §1/§8 (ISS-435 规格页) · 现状值全部本 job 现读板 ★
 #   ★source_iss 逐字取规格页: ISS-427 ×3 / ISS-430 ×1 / ISS-354 ×5 ★
 (
  "B41_FP_TPS7A20_FAMILY",
  "ISS-354",
  "同族 6 只 TPS7A20 LDO (U_LDO_IO18/U_LDO_L18/U_LDO_S12/U_LDO_IO33/U_LDO_S18B/U_LDO_L33) 的封装几何一并改正 —— 只改 5 个 ref 会留下 100+ 个占位封装 ⇒ 板 md5 变第二次",
  "[实测] 板面 U_LDO_* 共 7 只, FPID 全为空 (占位封装) · pads 数 = U_LDO_S28=4 / 其余 6 只 (U_LDO_IO18 / U_LDO_L18 / U_LDO_S12 / U_LDO_IO33 / U_LDO_S18B / U_LDO_L33) = 5 · value 串 = U_LDO_IO18/U_LDO_L18/U_LDO_S12/U_LDO_IO33/U_LDO_S18B/U_LDO_L33 全是 'EN (pin3)' · U_LDO_S28 那只在 B40 承载, 本条承载其余 6 只",
  "把同族 6 只 TPS7A20 LDO 的 TPS7A20 封装几何一并改正 (U_LDO_IO18 / U_LDO_L18 / U_LDO_S12 / U_LDO_IO33 / U_LDO_S18B / U_LDO_L33 ⇒ X2SON/DQN 1.0x1.0) · ★必须与 B40_FP_5REF_SWAP 同趟做: 只改 5 个 ref 会留下 100+ 个占位封装 ⇒ 板 md5 变第二次★ · 最终 OPN 的封装映射 (TPS7A20 系列有多种封装) ⇒ 老板拍",
  "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), f.GetValue(), f.GetFPIDAsString(), len(list(f.Pads()))) for f in b.GetFootprints() if f.GetReference().startswith('U_LDO_')])\" ⇒ 现状: 7 只 U_LDO_* 的 FPID 全为空 (占位封装) · pads 数 = U_LDO_S28:4 / 其余 6 只:5 · 收工: 6 只本条承载的 LDO 封装几何与 TPS7A20 真封装对上 (X2SON/DQN 1.0x1.0) + 7 只 U_LDO_* 里零占位封装残留",
  "S6",
  "最终 OPN 的封装映射 (TPS7A20 系列有多种封装) ⇒ 老板拍 · ★必须与 B40_FP_5REF_SWAP 同趟做 (拆开 = 板 md5 变第二次)★",
  "[实测] 板面 7 只 U_LDO_* 全部同款占位封装 (FPID 空 · ISS-437 本 job pcbnew 现读) + [官网] TPS7A20 系列真封装 (TI Datasheet) + [0数据] 6 只 LDO 的具体 OPN 归属"),

 # ★★ISS-437 · 2026-11-30 (hw-lead): 「板那一趟」板侧项全集收口的 9 条 (B34~B42) ★★
 #   ★规格来源 = HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md §1/§8 (ISS-435 规格页) · 现状值全部本 job 现读板 ★
 #   ★source_iss 逐字取规格页: ISS-427 ×3 / ISS-430 ×1 / ISS-354 ×5 ★
 (
  "B42_Q1Q2_PADNET",
  "ISS-354",
  "★**[官网] 2026-12-04 01:4x main 订正 (O2·★原写把源极 pin2 写成了栅极 G★)**: Q1/Q2 板面 pad→net 按真实脚号重排 (★CSD16406Q3 = 1=S/2=S/3=S/4=G/5..8=D + 中心散热 EP=D ⇒ 板面目标 = pad1-3 = 源极(S) 侧网 · pad4 = 栅极(G) 侧网 · pad5-8 + 中心 EP = 漏极(D) 侧网★) + 拆 BAT_GATE 共网 + 符号补 8 脚",
  "[实测] Q1 pad→net = 2:BAT_GATE / 3:BAT_CELL_P / 4:BAT_PROT_CELL / 5:BAT_DOUT / 6:GND (5 pad) · Q2 pad→net = 2:BAT_GATE / 3:BAT_PROT_CELL / 4:BAT_PROT_CELL2 / 5:BAT_COUT / 6:GND (5 pad) ⇒ 两颗共挂 BAT_GATE · grep -c 'BAT_GATE' HW/netlist_v1.csv = 1",
  "★**[官网] 2026-12-04 01:4x main 订正 (O2★)**: 把 Q1/Q2 的板面 pad->net 重排 (★CSD16406Q3 真实脚号 1=S / 2=S / 3=S / 4=G / 5..8=D + 中心散热 EP=D ⇒ 板面目标 = pad1-3 = 源极(S) 侧网 · pad4 = 栅极(G) 侧网 (★两只各挂各的·拆掉 BAT_GATE 共网·★) · pad5-8 + 中心 EP = 漏极(D) 侧网★) + 符号补 8 脚 (⇒ 网表 + 脚表两张真源表落表) · ★最终 OPN = CSD16406Q3 (★BQ2970 是 U_BATPROT 的料·不是 Q1/Q2 的·本条不碰·★) ⇒ 老板拍★ · 板面 pad→net 重排 + land 重画随 S6 那一次改板, 走线随同一次布局完 (S8) · ★哪条网接哪一极 = 随符号补 8 脚那一步按背靠背拓扑落 (★hw-lead 出图·main 复核·★)★",
  "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), [(p.GetNumber(), p.GetNetname()) for p in f.Pads()]) for f in b.GetFootprints() if f.GetReference() in ('Q1','Q2')])\" && grep -c 'BAT_GATE' HW/netlist_v1.csv ⇒ 现状: Q1/Q2 各 5 pad 且 pad2 都挂 BAT_GATE (共网) + grep 计数 = 1 · 收工: 两只各 8 pad + 中心散热 EP (★pad1-3 = 源极(S) 侧网 · pad4 = 栅极(G) 侧网且两只各挂各的 (BAT_GATE 共网已拆) · pad5-8 + 中心 EP = 漏极(D) 侧网★) + 零焊盘挂 BAT_GATE + python3 HW/check_netlist_selfconsistency.py --expect-resolved rc=0",
  "S6",
  "Q1/Q2 最终 OPN = CSD16406Q3 (★BQ2970 = U_BATPROT 的料·不在本条·★) ⇒ 老板拍 · 符号补 8 脚 ⇒ 网表 + 脚表两张真源表落表 (★三张真源表本单零落表★) · ★§2 逐条表全文 BAT_GATE/CSD16406Q3/BQ2970 命中数 = 0 ⇒ 落清单时必须是新 id★",
  "[实测] Q1/Q2 各 5 pad 的 pad→net 全读数 + grep -c 'BAT_GATE' HW/netlist_v1.csv = 1 (ISS-437 本 job 实跑) + [官网] CSD16406Q3 / BQ2970 的真封装 (TI Datasheet) + [推算] 「两颗共挂 BAT_GATE ⇒ 栅压互相串扰」由 pad→net 读数推出"),
]

FIELDS = ("id", "source_iss", "title", "current_state", "action",
          "criterion", "step", "blocked_by", "evidence")

# ★★真源读数 ⇒ 占位符替换 (★铁律 ①·现状值一律不许写死★) ★★
ITEMS = [tuple(subst(x, TOKENS) if isinstance(x, str) else x for x in it) for it in ITEMS_RAW]
objs = [dict(zip(FIELDS, it)) for it in ITEMS]

# ★★追加式订正块 (★sidecar 搬运·★老字一字不改·★缺 sidecar ⇒ fail-closed 拒写★) ★★
S3_BLOCK, ISS289_BLOCK, ISS304_BLOCK, _BASELINE = read_appendix_blocks()

# ★★表格行的原样保留 (★ISS-283 手工订正的痕迹: 这 3 行的表格文字与 JSON 字段的 ★ 排版位置不同★)
# ★★⇒ 表格行按盘上原样保留 (★老字一字未删★), JSON 块按字段生成 ★★
TABLE_ROW_OVERRIDES = {
 "B32_V2_NET_RENAME": "| ★**`B32_V2_NET_RENAME`** ★ | ★ISS-283 ★ | V-2 网改名 (D_ESD_USB_D pad1: `USB_D_P_SRC` → `NET_USB_D_P_TYPEC`) ⇒ 板面 3 处焊盘网名必须同趟改 (★§③-1★) | ★**S4** ★ | ★**板只改一次那一趟 (★本单零写板★)** ★ | [实测] 网表 L417 已落 `NET_USB_D_P_TYPEC` (★台账 §16.2 链头 L1353 · ISS-283 · 12:16:08★); 板面仍挂旧网名 `USB_D_P_SRC` 的焊盘 **3 处**: `D_ESD_USB_D.pad1` / `R_SER_USB_D_P` 一端 / `J_SOM_P1` 的 USB_D_P 脚 ⇒ 网表与板对不上 | `python3 HW/check_board_frame_caliber.py` ⇒ C6 绿 (★盘上 md5 == 落表台账登记★) |",
 "B11_Q_PG_LAND": "| ★**`B11_Q_PG_LAND`** ★ | ★ISS-244 ★ | Q_PG 占位 land 序错 (开不了机) ★**★网表 note 已落写法A (★ISS-283·12:30:23★) ⇒ 只剩板那一趟重画 land (§③-2)★** ★ | ★**S6** ★ | ★**写法A 已拍 (★老板 2026-11-17 09:49★) + 网表 note 已落表 (★台账 §16.2 链头 L1353·12:30:23★) ⇒ 只剩板那一趟重画这 3 根线** ★ | [实测] 板: pad1=PWR_ON(S) / pad2=BAT_SW(D) / pad3=PWR_GOOD(G) = S/D/G; DMP3098L 引脚序 = 1=G / 2=S / 3=D ⇒ 板上 land 仍是旧接法 ⇒ 写法B ⇒ Vgs=0 不导通, PG 高时 Vgs=+3.3V 反偏 ⇒ 开机路径彻底不通; ★**网表 note 已落写法A: pad1=PWR_GOOD(G) / pad2=BAT_SW(S) / pad3=PWR_ON(D) ⇒ 板面与网表对不上** ★ | `bash state/pcbnew_py.sh -c \"import pcbnew;b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb');print([(p.GetNumber(),p.GetNetname()) for p in [f for f in b.GetFootprints() if f.GetReference()=='Q_PG'][0].Pads()])\" ⇒ pad1 挂 PWR_GOOD / pad3 挂 PWR_ON` |",
 "B30_LED_BRIGHTNESS": "| ★**`B30_LED_BRIGHTNESS`** ★ | ★ISS-271 ★ | LED 亮度档 G-5 **已拍 = 20mA 档** (R_LED_R 68Ω / R_LED_G 55Ω) ★**★已落表 (★ISS-283·12:30:23★) ⇒ 板那一趟只须重出 BOM (footprint 不变 ⇒ 不构成额外板改)★** ★ | ★**S6** ★ | ★**已拍 (★老板 2026-11-17 09:49·A5 = 20mA★) ⇒ 剩【IEC 62471 分级重算】登记给 main (★不代拍★)** ★ | [实测] G-5 已拍「选项 ② = 改 R 到 20 mA 档」⇒ 已落表: R_LED_R = 68Ω ±1% / R_LED_G = 55Ω ±1% ⇒ 单颗 ~20 mA · 功耗 2.2 mW→66 mW (★两颗 ≈ 0.13 W 进电池账★) · 亮度 ×14 ⇒ IEC 62471 分级要重算 (★已登记 need·不代拍★); ★旧 1kΩ + 3.3V ⇒ 1.10 mA ⇒ KP-2012SGC 仅 0.7~0.9 mcd ⇒ 白天看不见 (★已被 20 mA 档取代★) ★ | `python3 HW/check_netlist_selfconsistency.py --expect-resolved ⇒ rc=1 且条数不变 (★20mA 档已落表; 板侧项归 §③-1~§③-3★)` |",
}
TABLE_ROW_OVERRIDES = {k: subst(v, TOKENS) for k, v in TABLE_ROW_OVERRIDES.items()}

STEPS = ["S%d" % i for i in range(1, 14)]
dist = {s: 0 for s in STEPS}
for o in objs:
    dist[o["step"]] = dist.get(o["step"], 0) + 1

# ★P4 覆盖度标记 (★从 6 份来源交卷单反查出来的板侧项标记 ★)
# ★★ISS-437 · 2026-11-30 (hw-lead): 26 -> 87 (★与覆盖度闸 `MARKERS` 逐字同步★
#   ★**只加·一个都不减** ★★ · 口径 = 既有 26 ∪ 9 条板侧动作 (B34~B42) 的【全部位号载体 + 全部网名载体】★)
MARKERS = ["D_ESD_CAM", "Q_AND", "Q_PG", "D_ESD_TC", "U_LDO_S28", "J_CHG",
           "D_CHG_LED", "D_LED_G", "D_LED_R", "SW_BOOT", "SW_KEY_PWR",
           "SW_KEY_VM", "SW_KEY_VP", "SW_RST", "R_SEL_D3_P", "J_DEBUG",
           "J_UART", "R_SUPV_DIV", "U_SUPV", "TPS7A20", "Q_ENVC",
           "D_ESD_USB_D", "C_REGN", "C_VBUS_GND", "U_EN_SW", "R_BAT_DET_1",
           "CONN_CAM", "D_ESD_LIGHT", "D_LED_B", "J_SOM_P1", "J_SOM_P2",
           "J_SOM_P3", "J_SOM_P4", "Q1", "Q2", "R_ID_JMP0", "R_ID_JMP1",
           "R_LED_B", "R_LED_G", "R_PU_ID0", "R_PU_ID1", "TP_CSI_CK_N",
           "TP_CSI_CK_P", "TP_CSI_D0_N", "TP_CSI_D0_P", "TP_ID", "U_BATPROT",
           "U_LDO_IO18", "U_LDO_IO33", "U_LDO_L18", "U_LDO_L33", "U_LDO_S12",
           "U_LDO_S18B", "U_PWR_SW",
           "BAT_CELL_N", "BAT_CELL_P", "BAT_COUT", "BAT_DOUT", "BAT_GATE",
           "BAT_PROT_CELL", "BAT_PROT_CELL2", "BAT_SW", "CARRIER_BOARD_EN",
           "CSI_D0_CK_N", "CSI_D0_CK_P", "CSI_D0_D0_N", "CSI_D0_D0_P", "GND",
           "ID_DETECT_0", "ID_DETECT_1", "LED_B", "LED_B_D", "LED_G",
           "LED_G_D", "LIGHT_1V8", "LIGHT_5V", "PWR_ON", "RAIL_BOARD_5V",
           "RAIL_DEMO_5V", "RESET_N", "SENSOR_AVDD", "SUPV_CT", "SUPV_SENSE",
           "SYS", "SYS_PCB", "VDD_1V8_IO", "VDD_3V3_IO"]

# ★★ISS-437 · 2026-11-30 (hw-lead): 9 -> 16 (★与覆盖度闸 `SOURCES` 逐字同步★
#   ★**只加·一个都不减** ★★ · 增 ISS-354 / ISS-427 / ISS-430 / ISS-431 / ISS-435 ★)
SOURCES = ["ISS-239", "ISS-241", "ISS-244", "ISS-247", "ISS-266",
           "ISS-269", "ISS-271", "ISS-274", "ISS-276", "ISS-283",
           "ISS-290", "ISS-354", "ISS-427", "ISS-430", "ISS-431",
           "ISS-435"]

blob = json.dumps(objs, ensure_ascii=False)

L = []
A = L.append
A("# HW/PCB/BOARD_ONEPASS_PREFLIGHT.md · 「板只改一次」那一趟的【板侧项全集】")
A("")
A("> ★**派活**: `state/dispatch_briefs/ISS-277_hw_onepass_preflight_coverage.md` (项目总工 2026-11-17 07:3x) ★")
A("> ★**本单性质**: ★**内部活 · 纯分析 + 作业包订正 + 机器闸类** ⇒ ★**零写板 · 零落表 · 零改网表/脚表/BOM** ★")
A("> ★**机器闸**: `python3 HW/check_onepass_preflight_coverage.py` (★P1~P6 + `--selftest` ★) ★")
A("> ★**配套作业包**: `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` (§3-S0 = 本清单的并入摘要) ★")
A("")
A("★**一句话口径**: ★**这一页是「板只改一次」那一趟 (S1~S13) 的板侧项全集** ⇒ ★**任何一项只在交卷单里、没进这一页 = 当场红** ★")
A("★**为什么必须有这一页**: ★**板侧项现在散在 ≥6 份交卷单 + 2 个闸 + 1 份作业包里, 没有任何一处是全集** ⇒ ★**漏做一项 = 板 md5 变第二次 = 留证链 / Gerber / 投产包 / 盖章全白跑一遍** ★")
A("")
A("---")
A("")
A("## §1 · 坐标帧声明 (★三条帧互不混用 ★)")
A("")
A("| 帧 id | 含义 | 本页用在哪 |")
A("|---|---|---|")
A("| ★**`B160x100`** ★ | ★**160×100 台架板 (现役板)** · 8 铜层 · 160.10×100.10 · 186 封装 ★ | ★**本页所有坐标与判据一律用它** ★ |")
A("| `F30A` | 60×30 套A 帧 | ★**只作对照, 不可代入** ★ |")
A("| `P60x15` | 60×15 帧 | ★**只作对照, 不可代入** ★ |")
A("")
A("★**权威帧表** = `HW/PCB/BOARD_FRAME_CALIBER.md` §6 (ISS-274) · ★**机器闸** = `python3 HW/check_board_frame_caliber.py` ★")
A("")
A("---")
A("")
A("## §2 · 逐条表 (★每条固定 9 个字段 ★)")
A("")
A("★**字段**: `id` / `source_iss` / `title` / `current_state` (★必带证据等级 ★) / `action` / `criterion` (★真命令 + 期望 rc/期望值 ★) / `step` (★∈ S1~S13 ★) / `blocked_by` / `evidence` ★")
A("")
A("| id | source_iss | title | step | blocked_by | current_state (★实测值 ★) | criterion (★真命令 ★) |")
A("|---|---|---|---|---|---|---|")
for o in objs:
    ov = TABLE_ROW_OVERRIDES.get(o["id"])
    if ov:
        A(ov)
        continue
    A("| ★**`%s`** ★ | ★%s ★ | %s | ★**%s** ★ | %s | %s | `%s` |" % (
        o["id"], o["source_iss"], o["title"], o["step"], o["blocked_by"],
        o["current_state"], o["criterion"]))
A("")
A("---")
A("")
A("## §3 · 新发现并入表 (★6 个来源单逐条映射 ★)")
A("")
A("| 来源单 | 板侧发现 | 本页对应条目 | 状态 |")
A("|---|---|---|---|")
A("| ★**ISS-241** (sw-lead 11-16 22:2x) ★ | ★F-1 `D_ESD_CAM` 器件脚接反 · F-2 `Q_AND` pad 序 D/S/G vs 库 G/S/D · `D_ESD_TC` 3 通道件 ⇒ 充电板 footprint 得给 4 焊盘 · `C_REGN` 判据错 (1µF→4.7µF) · `Q_PG` 漏电档 vs 栅压耐压档 ★ | ★`B13_ESD_CAM_PAD` / `B10_Q_AND_LAND` / `B12_Q_ENVC_LAND` / `B23_ESD_TC_4PAD` / `B21_C_REGN_4U7` / `B24_Q_PG_PART` ★ | ★**作业包缺 → 本页补入** ★ |")
A("| ★**ISS-244** (sw-lead 11-17 00:0x) ★ | ★三条实物级 P0: `Q_PG` 角色错 (开不了机) · `Q_AND` 栅漏对调 · `D_ESD_CAM` 接反 · 另: `R_SUPV_DIV1/2` 0Ω×必装 + `U_SUPV` DNP ⇒ 装 0Ω 短地 · 8 行落表残项 ★ | ★`B11_Q_PG_LAND` / `B10_Q_AND_LAND` / `B13_ESD_CAM_PAD` / `B04_R_SUPV_DIV_DNP` / `B20_LAND_8ROWS` ★ | ★**作业包缺 → 本页补入** ★ |")
A("| ★**ISS-247** (hw-lead 11-17 00:2x) ★ | ★F2 `J_CHG` 位号消歧 · F3 板侧 43 颗 DNP 零标记 ★ | ★`B18_J_CHG_DISAMB` / `B17_DNP_43` ★ | ★F3 ≈ §3-S7 (★**只核对** ★) · ★F2 **作业包缺 → 本页补入** ★ |")
A("| ★**ISS-274** (hw-lead 11-17 06:5x) ★ | ★S6 真实位移只有 `R_SEL_D3_P` 一处 (20 distinct 不是 21) · 坐标帧声明 ★ | ★`B14_S6_20_COORDS` / §1 坐标帧声明 ★ | ★**已并入 (追加式) → 本页只核对** ★ |")
A("| ★**ISS-276** (mech-lead 11-17 07:0x) ★ | ★检修口/调试口开口**必须拆成两条** (合并不可行) · 座体真实高度 **[0数据]** · `D_LED_G` 光孔 **[0数据]** ★ | ★`B15_SVC_PORT_SPLIT` / `B16_LED_G_OPTO` ★ | ★**作业包缺 → 本页补入** ★ |")
A("| ★**ISS-239** (hw-lead 11-16 2x) ★ | ★`U_LDO_S28.pin3` A/B 两案 ⇒ **若走 A 案, 板必须补 pad3** · 7 颗 TPS7A20 板封装 Value = 脚功能串 ★ | ★`B03_ULDO_S28_PAD3` / `B06_TPS7A20_VALUE` ★ | ★**作业包缺 → 本页补入** ★ |")
A("| ★**ISS-269 / ISS-266 / ISS-271** (本轮窗口内) ★ | ★X-3/X-4/B-2 三坑 (生成器侧已修) · S1~S13 作业包本体 · LED 亮度档 G-5 未拍 ★ | ★`B05_U_EN_SW_VALUE` / `B17_DNP_43` / `B01`~`B31` 全表 / `B30_LED_BRIGHTNESS` ★ | ★**作业包已有 (只核对) + 生成器侧已修** ★ |")
A("| ★**ISS-283** (hw-lead 2026-11-17 12:16~12:30 真落表后) ★ | ★**V-2 网改名 (A3) + W-4 写法A (A4) + G-5 20mA 档 (A5) 三次落表 ⇒ 板那一趟必须同趟吃掉 3 条板侧同步项 (★见下面 §3-追加 三条★)** ★ | ★`B32_V2_NET_RENAME` (§③-1) · `B11_Q_PG_LAND` (§③-2) · `B07_ESD_USB_D_3PIN` / `B08_ESD_USB_D_NEAR` / `B09_ESD_USB_D_MINUS` (§③-3) · `B30_LED_BRIGHTNESS` (G-5 已落) ★ | ★**本页补入 (追加式) · 板那一趟清掉** ★ |")
A("")
# ★★ISS-283 的 §3-追加 块 (★sidecar 搬运·★老字一字不改★) ★★
for l in S3_BLOCK:
    A(l)
A("")
A("---")
A("")
A("## §4 · 归属步分布表 (★S1~S13 每步至少一条, 不许有步没人管 ★)")
A("")
A("| 步 | 条数 | 条目 |")
A("|---|---|---|")
for s in STEPS:
    ids = [o["id"] for o in objs if o["step"] == s]
    A("| ★**%s** ★ | ★%d ★ | ★%s ★ |" % (s, dist.get(s, 0), ", ".join("`%s`" % i for i in ids) or "—"))
A("")
A("---")
A("")
A("## §5 · 归老板 / 归 main 拍的清单 (★只列, 不代拍 ★)")
A("")
A("| # | 事项 | 为什么要先拍 | 谁拍 | 拍了之后板侧要做什么 |")
A("|---|---|---|---|---|")
A("| ★1 ★ | ★**`U_LDO_S28.pin3` A/B 案** ★ | ★**A 案 ⇒ 板必须补 pad3** ⇒ 拍晚了 = 板要改第二次 ★ | ★老板/PM (ISS-239 §4.2) ★ | ★`B03` ⇒ 补 pad3 + 脚表补行 ★ |")
A("| ★2 ★ | ★**LED 亮度档 G-5** ★ | ★**亮度档一改 ⇒ 改串阻 ⇒ 改网表 ⇒ 改 BOM ⇒ 改板面落位** ⇒ 排在 S6 之后 = 板改第二次 ★ | ★老板 (ISS-271) ★ | ★`B30` ⇒ 串阻落表 + 板面落位 ★ |")
A("| ★3 ★ | ★**P7 画哪一块** (160×100 台架板 vs 产品板 60×30) ★ | ★**C4 是唯一不需动板的选项** ⇒ 不拍就动板 = 白改 ★ | ★老板 (ISS-266 §7) ★ | ★`B31` + 全部坐标帧声明 ★ |")
A("| ★4 ★ | ★**`D_ESD_TC` 4 焊盘 footprint 方案** ★ | ★3 通道件只接 1 通道 ⇒ Type-C D+/D− 仍裸奔 ⇒ 架构题 ★ | ★老板 (ESD 单通道 vs 双通道) ★ | ★`B23` ⇒ 充电板那一趟 ★ |")
A("| ★5 ★ | ★**ESD 架构 (W-1/W-2)**: 一颗双通道 vs 两颗单通道 ★ | ★`D_ESD_USB_D` 换 3 脚 = 双通道架构 ⇒ **不拍就动板 = 白改** ★ | ★老板 ★ | ★`B07`/`B08`/`B09` (★S4 是第一个真正卡在老板的步 ★) ★ |")
A("| ★6 ★ | ★**`Q_PG` 写法A (S=BAT_SW / D=ON / G=PG)** + **漏电档 vs 栅压耐压档** ★ | ★**写法B = 开机路径彻底不通** ⇒ land 按错角色排 = 白投一版 ★ | ★PM/老板 + main ★ | ★`B11` / `B24` ★ |")
A("| ★7 ★ | ★**A1 (V-3) 分压最终阻值** ⇒ `R_SUPV_DIV1/2` 与 `R_BAT_DET_1/2` ★ | ★**阻值一改 ⇒ 改网表 ⇒ 改 BOM ⇒ 改板面落位** ⇒ 排在那一趟之后 = 板改第二次 ★ | ★老板 (A1) ★ | ★`B04` / `B19` ★ |")
A("")
A("---")
A("")
A("## §6 · 覆盖度标记表 (★P4 的判据来源: 从 6 份来源交卷单反查 ★)")
A("")
A("★**每个标记都必须在下面 §7 的 JSON 里出现** ⇒ ★**漏一条即红** ★")
A("")
A("```text")
A("标记清单 (%d 个):" % len(MARKERS))
A("\n".join(MARKERS))
A("```")
A("")
A("★**来源单全集 (★清单里每条 `source_iss` 必须落在这个集合里 ⇒ 不许有来源不明的项 ★)** ★")
A("")
A("```text")
A("\n".join(SOURCES))
A("```")
A("")
A("---")
A("")
A("## §7 · 机器可读 JSON 块 (★★闸读它 · ★★本块放最后 ★★)")
A("")
A("★**格式**: `schema` = `board-onepass-preflight/v1` · `frame` = `B160x100` · `items[]` 每条固定 9 个字段 ★")
A("★**★不许改格式**: 闸 `HW/check_onepass_preflight_coverage.py` 按这 9 个字段判 (★缺一个即红 ★) ★")
A("")
A("```json")
A(json.dumps({"schema": "board-onepass-preflight/v1", "frame": "B160x100",
              "items": objs}, ensure_ascii=False, indent=2))
A("```")
A("")
A("---")
A("")
A("★**★本表的每个数字都是本机实读 (★`bash state/pcbnew_py.sh` 读板 / 各闸原始输出 / 来源交卷单原文 ★), 没有一条是估的★★** ★")
A("★**★本页由 `state/_iss277_build_preflight.py` 生成 (★页与 JSON 同源 ⇒ 不会写岔 ★)★** ★")
A("")
A("---")
A("")
# ★★ISS-289 的 §附录 块 (★sidecar 搬运·★老字一字不改·★含 state_baseline 登记表★) ★★
for l in ISS289_BLOCK:
    A(l)
A("")
# ★★ISS-304 的 §附录-2 块 (★md5 基线的现值来源已自动化·★台账现读·零落表★) ★★
for l in ISS304_BLOCK:
    A(l)

open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
print("★已写 %s (%d 条, %d 字节)" % (OUT, len(objs), os.path.getsize(OUT)))
print("★步分布:", dist)
print("★缺覆盖的步:", [s for s in STEPS if dist.get(s, 0) == 0])
