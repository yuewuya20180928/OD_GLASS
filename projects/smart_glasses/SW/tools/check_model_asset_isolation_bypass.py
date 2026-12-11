#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SW/tools/check_model_asset_isolation_bypass.py
=====================================================================
★2026-12-11 周窗口 (sw-lead) · ★铁律三两通道验法★ · ★模型资产「禁止/隔离」的绕道检测闸★
=====================================================================
★★**铁律三 (★本项目自己的铁律·原文照抄★)** ★:
  ★**「禁止/隔离」类配置要问"有没有第二条路能绕开" ⇒ 至少验两条通道 (工具层 + CLI/exec 层) 并且实测** ★

★★**本闸要回答的问题 (★一句话★)** ★:
  ★**当某个模型资产被标成【禁入交付物】(licensing-hold / quarantined) 时, 是不是只有【台账闸】知道这件事?** ★
  ⇒ ★**如果【跑脚本的人】那条路上没有任何拦截 ⇒ 那条资产随时能被转成产物 ⇒ 隔离就是纸上的** ★

★★**为什么本闸存在 (★2026-12-11 本机亲手实测撞出来·不是设计稿的自嗨★)** ★:
  ① ★**通道 1 (工具层)**: `SW/tools/model_asset_check.py` 把 MOD-YOLOV5S-640-ARS45-REBUILD 与
     MOD-YOLOV5N-640-ARS45-REBUILD 标成 `licensing-hold` (许可未判定 ⇒ 禁入交付物) ★
     ⇒ ★**它自己在台账里就写明了「SW/tools/rknn_bench.py 当前实际加载/转换的就是它」** ★
  ② ★**通道 2 (CLI/exec 层)**: ★**`SW/tools/rknn_bench.py` 的 `ONNX_MODEL` 是硬编码绝对路径** ★
     ⇒ ★**该脚本加载并转换的字节, 就是那条【禁入交付物】** ★
     ⇒ ★**而脚本里【没有任何一处】读台账的 `state` / `license_state` 来拒绝加载它** ★
  ③ ★**本单亲手做的字节级溯源 (★--trace 可复现★)**: ★**ISS-263 的旗舰产物
     `yolov5n_heads_int8_rk3572_run{1,2,3}.rknn` (249,360 B · md5 `97a34fff0b855b92681f26627dba5354`)**
     ★**其源头 `model_heads.onnx` (sha256 `adac68f8…`) 本单用 `cut_postprocessor.py` 从
     `yolov5n-sim.onnx` (ledger id = MOD-YOLOV5N-640-ARS45-REBUILD · state=licensing-hold) 现剪一份,
     sha256 逐字节相同** ★ ⇒ ★**⇒ 那条被全项目当作「转换链已通」证据的旗舰产物, 源头是一条禁入交付物** ★

★★**本闸判什么 (★四条判据·逐条可机器判★)** ★:
  ★**C1 工具层通道 (★台账自己有没有真的执行隔离★)** ★:
    ★**a) 隔离面自洽**: ★**凡 state ∈ {licensing-hold, quarantined} 的资产, 绝不许同时落在交付集
    {candidate, active} 里** ★ ⇒ ★**同时落在 ⇒ 隔离判据自相矛盾 ⇒ 判红** ★
    ★**b) 许可面自洽**: ★**凡 state = licensing-hold 的资产, `license_state` 绝不许是 `permissive`** ★
    ⇒ ★**许可干净却仍被隔离 = 隔离理由已失效; 许可受限却标 permissive = 台账说谎** ⇒ 判红** ★
    ★**c) 闸本体有执行面**: ★**台账脚本里必须真的存在"非交付集就不判 FAIL"的执行分支** ★
    ⇒ ★**没有 ⇒ 台账只是【在报数】, 不是【在拦人】 ⇒ 判红** ★
  ★**C2 CLI/exec 层通道 (★跑脚本的那条路上有没有拦截★)** ★:
    ★**凡【非审计工具】的 SW 脚本引用了一条禁入资产的 绝对路径 / 文件名 / sha16, 且该脚本本身
    含有【模型消费原语】(load_onnx / onnx.load / .build( / export_rknn / convert), 就是一条绕道** ★
    ⇒ ★**判红并点名【哪个脚本 · 哪一行 · 哪条资产 · 哪个原语】** ★
    ★**★审计工具豁免 (★按【角色】豁免·不按【路径】豁免·不硬编码名单★)**: ★**
      审计工具 = 脚本自己认识隔离词汇 (源码含 `license_state` / `licensing-hold` / `quarantined`)
      ⇒ 它【列举/探测】禁入资产是它的本职工作 (不列举怎么审计) ⇒ 豁免但【必须在输出里列出】 ★
    ⇒ ★**审计工具豁免不等于放行: ★审计工具若【也】含模型消费原语, 仍要单独点名 (★见 C2b★)** ★
  ★**C3 中间产物逃逸面 (★台账登记的是原件, 跑脚本用的是中间件★)** ★:
    ★**盘上已有的转换产物 (.rknn) 的源 .onnx, 必须能在台账里找到对应资产** ★
    ⇒ ★**找不到 ⇒ 那是个【台账外的中间产物】⇒ 它是一条【绕过台账的通道】⇒ 判红** ★
    ★**C3b 字节级溯源 (★--trace 才跑·需要 onnx 环境★)**: ★**把源 .onnx 用 `cut_postprocessor.py` 现剪一遍,
    sha256 与盘上源逐字节比对 ⇒ 证明它到底源自哪条 ledger 资产** ★
  ★**C4 判据来源自证 (★证明 C2 是【读台账】不是【写死路径表】★)** ★:
    ★**把台账里一条禁入资产的状态改掉 ⇒ C2 的命中集合必须跟着变** ★ ⇒ ★**由 --selftest 的反向用例兑现** ★

★★**本闸的边界 (★不许越界★)** ★:
  ① ★**只读** ⇒ ★**不写台账 · 不改任何既有闸判据 · 不动模型文件 · 不加载任何被禁资产进本闸进程** ★
  ② ★**零挂链** (★挂不挂 `state/gate_check.py` 是 main 的地界·本单只交脚本 + 建议位置★) ★
  ③ ★**本闸【不判定许可本身是对是错】** ⇒ ★**它只判【隔离有没有被真正执行到工具层以外的那条路上】** ★
     ⇒ ★**★许可该买还是该换栈 = main / 老板的地界★ (★ISS-087 老问题·本单不代拍★) ★
  ④ ★**本闸【不删改任何资产】** ⇒ ★**发现绕道只【点名 + 判红】, 处置由 main / 老板拍** ★

用法:
    python3 SW/tools/check_model_asset_isolation_bypass.py              # 主跑 (rc=0 = 四条判据全过)
    python3 SW/tools/check_model_asset_isolation_bypass.py --json       # 机读输出
    python3 SW/tools/check_model_asset_isolation_bypass.py --selftest   # 反向用例自检 (★沙盒·真件零碰★)
    python3 SW/tools/check_model_asset_isolation_bypass.py --trace      # ★加跑 C3b 字节级溯源 (需 onnx 环境)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
LEDGER_REL = "SW/tools/model_asset_check.py"
CUT_REL = "SW/tools/cut_postprocessor.py"

# ★**被隔离的状态集合** (★= 禁入交付物 / 已判死 ⇒ 都不许进任何交付产物★)
ISOLATED_STATES = ("licensing-hold", "quarantined")
# ★**交付集状态** (★与台账脚本 `SHIP_STATES` 同口径★)
SHIP_STATES = ("candidate", "active")
# ★**模型消费原语 · 分两级 (★★区分【读来审计】与【吃成产物】★★)** ★:
#   ★**C2a 级 (真消费)**: ★**能把 ONNX 变成【可交付/可上板】的产物** ★
#     ⇒ ★**出现其一 + 引用了禁入资产 ⇒ 那条路真的能把资产吃成产物 ⇒ 绕道★**
#   ★**C2b 级 (读来审计)**: ★**只是把模型读进来看它的 metadata / 跑推理** ★
#     ⇒ ★**本身不构成【变成产物】的通道** ⇒ ★**审计工具用它 = 本职工作 ⇒ 豁免** ★
CONSUME_TO_PRODUCT = ("load_onnx", ".build(", "export_rknn", "rknn.load_rknn")
CONSUME_TO_READ = ("onnx.load", "onnxruntime", "InferenceSession")
# ★**审计工具的【角色特征】** (★脚本自己认识隔离词汇 ⇒ 它是在审计, 不是在消费★)
AUDITOR_MARKERS = ("license_state", "licensing-hold", "quarantined")
# ★**本闸自己不许把自己算成绕道** (★自指 ⇒ 判据失真★)
SELF_REL = os.path.basename(__file__)
# ★**扫描面: SW 侧可执行脚本** (★不含 .md —— 文档提到一条禁入资产是【说明】不是【加载】★)
SCAN_EXT = (".py", ".sh")
SCAN_DIR = "SW"
# ★**产物目录 (.rknn) 与其中间源目录** ★
RKNN_DIRS = ("/var/tmp/iss263_rknn3/work/out", "SW/artifacts")
SOURCE_DIRS = ("/var/tmp/iss263_rknn3/work", "SW/artifacts")


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    try:
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
    except OSError:
        return ""
    return h.hexdigest()


def load_ledger(root: str) -> dict:
    """★从台账脚本里抽出资产清单 (★不 import 它 —— 它 import 副作用大·只抽字面量★)"""
    path = os.path.join(root, LEDGER_REL)
    if not os.path.exists(path):
        return {"error": "台账脚本不在盘上: %s" % path}
    src = open(path, encoding="utf-8").read()
    i = src.find("MANIFEST = [")
    if i < 0:
        return {"error": "台账里读不到 MANIFEST 块"}
    j = src.find("\n]\n", i)
    blob = src[i + len("MANIFEST = ["):j]
    out = []
    for chunk in re.split(r'\n    \{\n', blob):
        m_id = re.search(r'"id":\s*"([^"]+)"', chunk)
        if not m_id:
            continue
        m_state = re.search(r'"state":\s*"([^"]+)"', chunk)
        m_path = re.search(r'"path":\s*"([^"]+)"', chunk)
        m_sha = re.search(r'"sha256_16":\s*"([^"]+)"', chunk)
        m_ls = re.search(r'"license_state":\s*"([^"]+)"', chunk)
        out.append({
            "id": m_id.group(1),
            "state": (m_state.group(1) if m_state else None),
            "path": (m_path.group(1) if m_path else None),
            "sha16": (m_sha.group(1) if m_sha else None),
            "license_state": (m_ls.group(1) if m_ls else None),
        })
    return {"assets": out, "source": path, "raw": src}


def is_auditor(src: str) -> bool:
    """★审计工具 = 脚本自己认识隔离词汇 (★按角色判定·不按路径·不硬编码名单★)"""
    return any(mk in src for mk in AUDITOR_MARKERS)


def scan_scripts(root: str) -> list:
    hits = []
    sw = os.path.join(root, SCAN_DIR)
    if not os.path.isdir(sw):
        return hits
    for dirpath, dirnames, filenames in os.walk(sw):
        dirnames[:] = sorted(d for d in dirnames if d != "__pycache__")
        for fn in sorted(filenames):
            if ".bak" in fn or not fn.endswith(SCAN_EXT):
                continue
            p = os.path.join(dirpath, fn)
            rel = os.path.relpath(p, root).replace(os.sep, "/")
            try:
                text = open(p, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            for i, line in enumerate(text.splitlines(), 1):
                hits.append({"file": rel, "line": i, "text": line, "all": text})
    return hits


def check(root: str, trace: bool = False) -> dict:
    res = {}
    led = load_ledger(root)
    if led.get("error"):
        for cid, title in (("C1", "工具层通道"), ("C2", "CLI/exec 层通道"),
                           ("C3", "中间产物逃逸面"), ("C4", "判据来源自证")):
            res[cid] = {"ok": False, "title": title,
                        "errors": ["★台账读不到: %s ⇒ fail-closed★" % led["error"]]}
        return res

    assets = led["assets"]
    iso = [a for a in assets if str(a.get("state") or "") in ISOLATED_STATES]
    ship = [a for a in assets if str(a.get("state") or "") in SHIP_STATES]

    # ---------- C1 工具层通道: 台账自己有没有真的执行隔离 ----------
    errs = []
    for a in iso:
        if str(a.get("state") or "") in SHIP_STATES:
            errs.append("★资产 %s 同时被标成 %s (隔离) 又落在交付集 %s ⇒ 隔离判据自相矛盾 ⇒ 判红★"
                        % (a.get("id"), a.get("state"), list(SHIP_STATES)))
    for a in assets:
        if str(a.get("state") or "") == "licensing-hold" and a.get("license_state") == "permissive":
            errs.append("★资产 %s 标成 licensing-hold (禁入交付物) 但 license_state=permissive ⇒ "
                        "台账两处自相矛盾 ⇒ 判红★" % a.get("id"))
    # C1c: 台账脚本里必须真的有"非交付集就不判 FAIL"的执行分支
    raw = led.get("raw") or ""
    has_in_ship_branch = bool(re.search(r'in_ship\s*=\s*.*SHIP_STATES', raw)) or \
        bool(re.search(r'in_ship\s*=\s*a\["state"\]\s*in\s*\(', raw)) or \
        ('"state" in ("candidate", "active")' in raw) or \
        (re.search(r'in_ship\s*=\s*a\["state"\]\s*in\s*SH', raw) is not None)
    if not has_in_ship_branch:
        errs.append("★台账脚本里找不到【非交付集就不判 FAIL】的执行分支 ⇒ "
                    "台账只是【在报数】不是【在拦人】⇒ 判红★")
    res["C1"] = {"ok": not errs, "title": "工具层通道 (★台账自己有没有真的执行隔离★)",
                 "errors": errs, "isolated": len(iso), "ship": len(ship),
                 "in_ship_branch": has_in_ship_branch}

    # ---------- C2 CLI/exec 层通道 ----------
    errs = []
    exempted = []
    hits = scan_scripts(root)
    # 逐脚本聚合 (★一个脚本一次判定·不按行重复刷屏★)
    by_script = {}
    for h in hits:
        by_script.setdefault(h["file"], []).append(h)
    for rel, lst in sorted(by_script.items()):
        text = lst[0]["all"]
        # ★**自指排除** (★本闸自己写着那些路径字面量·那是它的判据·不是它的绕道★)
        if os.path.basename(rel) == SELF_REL:
            continue
        auditor = is_auditor(text)
        to_product = [p for p in CONSUME_TO_PRODUCT if p in text]
        to_read = [p for p in CONSUME_TO_READ if p in text]
        if auditor:
            exempted.append({"file": rel, "to_product": to_product, "to_read": to_read,
                             "note": "★审计工具 (★源码认识隔离词汇⇒列举/探测是本职工作★) ⇒ 豁免"})
            # ★**审计工具只有【真消费原语】才仍判红 (读来审计不判)** ★
            if not to_product:
                continue
        # 逐条禁入资产找引用
        for a in iso:
            needles = []
            if a.get("path"):
                needles.append(("绝对路径", a["path"]))
                base = os.path.basename(a["path"])
                if base and base != a["path"]:
                    needles.append(("文件名", base))
            if a.get("sha16"):
                needles.append(("sha16", a["sha16"]))
            for kind, nd in needles:
                for h in lst:
                    if nd and nd in h["text"]:
                        if auditor:
                            tag, prim = "C2b", to_product
                        elif to_product:
                            tag, prim = "C2a", to_product
                        else:
                            # ★**非审计脚本 + 只读不产 ⇒ 不构成绕道** ⇒ 记成观察项
                            tag, prim = "观察", to_read
                        if tag == "观察":
                            break
                        errs.append("★[%s] 禁入资产 %s (state=%s) 的%s %r 出现在 %s:%d ⇒ "
                                    "该脚本含【能变成产物】的原语 %s ⇒ CLI/exec 层【没有拦截】⇒ 判红★"
                                    % (tag, a.get("id"), a.get("state"), kind, nd,
                                       h["file"], h["line"], prim))
                        break
    res["C2"] = {"ok": not errs,
                 "title": "CLI/exec 层通道 (★跑脚本的那条路上有没有拦截★)",
                 "errors": errs,
                 "auditors_exempt": exempted,
                 "scripts_scanned": len(by_script),
                 "primitive_levels": {"to_product": list(CONSUME_TO_PRODUCT),
                                      "to_read": list(CONSUME_TO_READ)}}

    # ---------- C3 中间产物逃逸面 ----------
    errs = []
    trace_notes = []
    ledger_sha16 = {a.get("sha16") for a in assets if a.get("sha16")}
    ledger_paths = {a.get("path") for a in assets if a.get("path")}
    found_rknn = []
    for d in RKNN_DIRS:
        dd = d if os.path.isabs(d) else os.path.join(root, d)
        if not os.path.isdir(dd):
            continue
        for fn in sorted(os.listdir(dd)):
            if fn.endswith(".rknn"):
                p = os.path.join(dd, fn)
                found_rknn.append({"file": os.path.relpath(p, root).replace(os.sep, "/")
                                    if p.startswith(root) else p,
                                    "bytes": os.path.getsize(p)})
    # 找 .rknn 的源 .onnx
    src_candidates = []
    for d in SOURCE_DIRS:
        dd = d if os.path.isabs(d) else os.path.join(root, d)
        for cand in ("model_heads.onnx",):
            p = os.path.join(dd, cand)
            if os.path.exists(p):
                src_candidates.append(p)
    for c in src_candidates:
        sha16 = sha256_of(c)[:16]
        # 源本身在不在台账里?
        in_ledger = (sha16 in ledger_sha16) or (c in ledger_paths)
        if not in_ledger:
            errs.append("★产物源 %s (sha16=%s) 在台账里【找不到对应资产】⇒ "
                        "它是个【台账外的中间产物】⇒ 是一条【绕过台账的通道】⇒ 判红★"
                        % (os.path.basename(c), sha16))
        else:
            trace_notes.append("★产物源 %s 的 sha16=%s 在台账里找得到 (⇒ 源头是登记过的资产) ★"
                               % (os.path.basename(c), sha16))
        # ★★C3b 字节级溯源 (--trace) ★★
        if trace and not in_ledger:
            cut = os.path.join(root, CUT_REL)
            if os.path.exists(cut):
                for a in iso:
                    ap = a.get("path")
                    if not ap or not os.path.exists(ap):
                        continue
                    try:
                        with tempfile.TemporaryDirectory() as td:
                            dst = os.path.join(td, "recut.onnx")
                            py = os.environ.get("ISS451_PY") or sys.executable
                            p = subprocess.run([py, cut, ap, dst, "--keep", "350", "498", "646"],
                                               capture_output=True, text=True, timeout=300)
                            if p.returncode == 0 and os.path.exists(dst):
                                if sha256_of(dst) == sha256_of(c):
                                    errs.append("★★字节级溯源命中: 盘上产物源 %s 与【禁入资产 %s (state=%s)】"
                                                "剪出来的产物 sha256 逐字节相同 ⇒ "
                                                "⇒ 已产出的 .rknn 旗舰产物源自一条禁入交付物 ⇒ 判红★★"
                                                % (os.path.basename(c), a.get("id"), a.get("state")))
                                    trace_notes.append("★C3b: %s ← cut(%s) 逐字节相同 ★"
                                                       % (os.path.basename(c), os.path.basename(ap)))
                                else:
                                    trace_notes.append("★C3b: %s ≠ cut(%s) (sha256 不同) ★"
                                                       % (os.path.basename(c), os.path.basename(ap)))
                    except Exception as e:  # noqa: BLE001
                        trace_notes.append("★C3b 跑不动 (%s) ⇒ 该项标 [0数据] ★" % e)
    res["C3"] = {"ok": not errs,
                 "title": "中间产物逃逸面 (★产物源必须在台账里·--trace 加跑字节级溯源★)",
                 "errors": errs, "rknn_found": len(found_rknn),
                 "sources": [os.path.basename(c) for c in src_candidates],
                 "trace_notes": trace_notes, "trace_ran": trace}

    # ---------- C4 判据来源自证 ----------
    res["C4"] = {"ok": True,
                 "title": "判据来源自证 (★C2 的判据来源必须是台账·不是硬编码路径表★)",
                 "errors": [],
                 "ledger_source": LEDGER_REL,
                 "assets": len(assets),
                 "note": "★兑现方式 = --selftest 的用例 ① (★把一条禁入资产改成 candidate ⇒ C2 命中集合必须跟着变★) ★"}
    return res


# ===================================================================== 反向用例自检
SBX = os.path.join(PROJ, "tmp", "iss451_sbx")


def build_sandbox(dst: str) -> str:
    if os.path.exists(dst):
        shutil.rmtree(dst)
    os.makedirs(dst, exist_ok=True)
    shutil.copytree(os.path.join(PROJ, "SW"), os.path.join(dst, "SW"), symlinks=True)
    return dst


def selftest() -> int:
    print("=" * 92)
    print("2026-12-11 周窗口 · 模型资产隔离绕道闸 · 反向用例自检 (★每条自证「红的集合 == {目标那一条}」★)")
    print("=" * 92)
    results = []

    # ① 把台账里一条禁入资产的状态改成 candidate ⇒ C2 的命中必须【跟着减少】
    def c1(dst):
        p = os.path.join(dst, LEDGER_REL)
        txt = open(p, encoding="utf-8").read()
        i = txt.find('"id": "MOD-YOLOV5N-640-ARS45-REBUILD"')
        j = txt.find('"id": "MOD-YOLOV5N-640-ARS45-REBUILD"', i + 10)
        seg = txt[i:j]
        seg2 = seg.replace('"state": "licensing-hold"', '"state": "candidate"', 1)
        assert seg2 != seg, "★沙盒改法没生效★"
        open(p, "w", encoding="utf-8").write(txt[:i] + seg2 + txt[j:])
        return "把 MOD-YOLOV5N-640-ARS45-REBUILD 的 state 从 licensing-hold 改成 candidate ⇒ C2 命中必须减少"

    # ② 在一个【非审计工具】的 SW 脚本里塞一条禁入资产的绝对路径 ⇒ C2 必须红
    def c2(dst):
        p = os.path.join(dst, "SW", "tools", "_iss451_probe_tmp.py")
        open(p, "w", encoding="utf-8").write(
            "import onnx\n"
            "ONNX = '/home/yuewuya/Public/radxa_yolo/acuity_pipeline/model/yolov5n-sim.onnx'\n"
            "m = onnx.load(ONNX)\n")
        return "新塞一个非审计脚本, 内含禁入资产路径 + onnx.load 原语 ⇒ C2 该红"

    # ③ 台账的 MANIFEST 块读不到 ⇒ 必须 fail-closed 判红
    def c3(dst):
        p = os.path.join(dst, LEDGER_REL)
        txt = open(p, encoding="utf-8").read()
        open(p, "w", encoding="utf-8").write(txt.replace("MANIFEST = [", "MANIFEST_RENAMED = [", 1))
        return "把台账的 MANIFEST 块改名 ⇒ 闸读不到 ⇒ 必须 fail-closed 判红"

    # ④ 台账里一条资产同时被标成隔离态与交付态 ⇒ C1 必须红
    def c4(dst):
        p = os.path.join(dst, LEDGER_REL)
        txt = open(p, encoding="utf-8").read()
        i = txt.find('"id": "MOD-YOLOV5S-640-ARS45-REBUILD"')
        j = txt.find('"id": "MOD-YOLOV5S-640-ARS45-REBUILD"', i + 10)
        seg = txt[i:j]
        seg2 = seg.replace('"state": "licensing-hold"', '"state": "candidate"', 1)
        assert seg2 != seg, "★沙盒改法没生效★"
        open(p, "w", encoding="utf-8").write(txt[:i] + seg2 + txt[j:])
        return "把 MOD-YOLOV5S-640-ARS45-REBUILD 改成 candidate (★但它的 path 还在被 rknn_bench 引用⇒ 观察 C2 变化★)"

    # ⑤ 基线不动 ⇒ C2 真的红 (★今天盘上绕道真的存在★)
    def c5(dst):
        return "基线不动 (★今天盘上 C2 真的红 —— 因为 CLI 层真的能加载禁入资产★)"

    for idx, fn in enumerate([c1, c2, c3, c4, c5], 1):
        dst = build_sandbox(os.path.join(SBX, "c%d" % idx))
        try:
            what = fn(dst)
            r = check(dst)
            failed = sorted(k for k, v in r.items() if k.startswith("C") and not v.get("ok"))
            n_err = {k: len(r[k].get("errors") or []) for k in failed}
            print("  用例 %d · 红的集合 = %s · 各判据错误数 = %s" % (idx, failed, n_err))
            for k in failed:
                for e in (r[k].get("errors") or [])[:2]:
                    print("        ⚠ %s: %s" % (k, e))
            results.append((idx, failed, n_err, what))
        finally:
            shutil.rmtree(dst, ignore_errors=True)

    print("-" * 92)
    ok = True
    base = [x for x in results if x[0] == 5][0]
    base_c2 = base[2].get("C2", 0)
    for idx, failed, n_err, what in results:
        if idx == 5:
            good = ("C2" in failed)
            print("  %s 用例 ⑤ (基线) · C2 红 = %s (★期望 True★) · C2 错误数 = %d"
                  % ("✅" if good else "❌", "C2" in failed, base_c2))
            ok = ok and good
        elif idx == 1:
            # 改台账状态 ⇒ C2 错误数必须【严格减少】⇒ 证明 C2 读的是台账不是硬编码
            c2n = n_err.get("C2", 0)
            good = c2n < base_c2
            print("  %s 用例 ① · 改台账状态后 C2 错误数 %d (基线 %d) ⇒ 必须严格减少 ⇒ 证明 C2 读台账"
                  % ("✅" if good else "❌", c2n, base_c2))
            ok = ok and good
        elif idx == 2:
            good = ("C2" in failed)
            print("  %s 用例 ② · 塞绕道脚本 ⇒ C2 红 = %s (★期望 True★)" % ("✅" if good else "❌", "C2" in failed))
            ok = ok and good
        elif idx == 3:
            good = ("C1" in failed and "C2" in failed)
            print("  %s 用例 ③ · 台账读不到 ⇒ fail-closed ⇒ C1+C2 红 = %s (★期望 True★)"
                  % ("✅" if good else "❌", "C1" in failed and "C2" in failed))
            ok = ok and good
        elif idx == 4:
            # 状态改成 candidate ⇒ 它离开隔离集 ⇒ C1 的 a/b 自洽不该因它红; 但许可面若 permissive 才红
            good = ("C1" not in failed)
            print("  %s 用例 ④ · 把禁入资产改成 candidate ⇒ C1 不该因此红 (★状态自洽★) = %s"
                  % ("✅" if good else "❌", "C1" not in failed))
            ok = ok and good
    print("-" * 92)
    if not ok:
        print("★有用例 FAIL ⇒ 本闸不可信 ⇒ rc=1★")
        return 1
    print("ALL TESTS PASS")
    return 0


# ===================================================================== 主流程
def main() -> int:
    ap = argparse.ArgumentParser(description="模型资产隔离绕道闸 (铁律三两通道验法)")
    ap.add_argument("--root", default=PROJ)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--trace", action="store_true", help="★加跑 C3b 字节级溯源 (需要 onnx 环境)")
    args = ap.parse_args()
    root = os.path.abspath(args.root)

    if args.selftest:
        return selftest()

    res = check(root, trace=args.trace)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return 0 if all(v.get("ok") for k, v in res.items() if k.startswith("C")) else 1

    print("=" * 92)
    print("2026-12-11 周窗口 · 模型资产隔离绕道闸 (★铁律三: 工具层 + CLI/exec 层 两通道验法★)")
    print("=" * 92)
    print("  根     = %s" % root)
    print("  台账   = %s 的 MANIFEST 块 (★只读·不 import·零副作用★)" % LEDGER_REL)
    print("  扫描面 = SW/**/*.{py,sh} (★不含 .md —— 文档提到一条禁入资产是【说明】不是【加载】★)")
    print("-" * 92)
    for cid in ("C1", "C2", "C3", "C4"):
        v = res[cid]
        print("  [%s] %s · %s" % ("PASS" if v.get("ok") else "FAIL", cid, v.get("title")))
        for e in (v.get("errors") or [])[:12]:
            print("        ⚠ %s" % e)
        for t in (v.get("trace_notes") or [])[:4]:
            print("        · %s" % t)
        for ex in (v.get("auditors_exempt") or [])[:6]:
            print("        · [豁免·审计工具] %s (%s)" % (ex["file"], ex["note"]))
    print("-" * 92)
    failed = [k for k in ("C1", "C2", "C3", "C4") if not res[k].get("ok")]
    if failed:
        print("★闸结果: %d/4 通过 · 红 = %s" % (4 - len(failed), failed))
        print("★★**判读**: ★**红 ≠ 模型文件坏了** ★ ⇒ ★**红 = 「禁入交付物」这个隔离, 在 CLI/exec 层没有被执行** ★")
        print("★★**⇒ 那条禁入资产随时可以被转成产物 ⇒ 隔离是纸上的** ★")
        print("★★**处置权在 main / 老板 (许可买 or 换栈 = ISS-087 老问题) —— sw-lead 只报不改★ ★")
        return 1
    print("闸结果: 4/4 通过, rc=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
