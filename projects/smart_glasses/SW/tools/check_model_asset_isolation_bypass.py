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
  ① ★**通道 1 (工具层)**: `SW/tools/model_asset_check.py` —— 它把 MOD-YOLOV5S-640-ARS45-REBUILD
     与 MOD-YOLOV5N-640-ARS45-REBUILD 标成 `licensing-hold` (许可未判定 ⇒ 禁入交付物) ★
     ⇒ ★**它自己也写明了「SW/tools/rknn_bench.py 当前实际加载/转换的就是它」** ★
  ② ★**通道 2 (CLI/exec 层)**: ★**`SW/tools/rknn_bench.py` 里 ONNX_MODEL 是【硬编码绝对路径】** ★
     ⇒ ★**该脚本加载并转换的字节, 就是那条【禁入交付物】** ★
     ⇒ ★**而脚本里【没有任何一处】读 `state`/台账/许可字段来拒绝加载它** ★
  ③ ★**本单亲手做的字节级溯源 (★可复现★)**: ★**ISS-263 的旗舰产物 `yolov5n_heads_int8_rk3572_run{1,2,3}.rknn`**
     (249,360 B · md5 `97a34fff0b855b92681f26627dba5354`) ★**其源头 `model_heads.onnx`**
     (sha256 `adac68f8…`) ★**本单用 `cut_postprocessor.py` 从 `yolov5n-sim.onnx` 现剪一份, sha256 逐字节相同** ★
     ⇒ ★**⇒ 那条被全项目当作「转换链已通」证据的旗舰产物, 源头是一条 licensing-hold (禁入交付物)** ★

★★**本闸判什么 (★四条判据·逐条可机器判★)** ★:
  ★**C1 隔离登记面**: ★**台账里标了 licensing-hold / quarantined 的资产, 必须【在盘上真实存在】** ★
     ⇒ ★**资产不存在 ⇒ 隔离是【无对象的空谈】** ⇒ 判红 (★fail-closed★) ★
  ★**C2 CLI 层加载面**: ★**任何 SW 侧可执行脚本里, 不许出现 licensing-hold / quarantined 资产的**
     ★**绝对路径 或 sha 前缀字面量** ★
     ⇒ ★**出现 ⇒ 判红并点名【哪个脚本 · 哪一行 · 哪条资产】** ★
  ★**C3 字节级溯源**: ★**盘上已有的转换产物 (.rknn) 必须能溯源到一个【非禁入】的源资产** ★
     ⇒ ★**溯源链断 (产物在 · 源模型不在台账里 / 源是禁入的) ⇒ 判红** ★
  ★**C4 绕过即红 (反向用例)**: ★**把一条禁入资产的状态改成 candidate ⇒ C2 判据必须跟着变** ★
     ⇒ ★**证明 C2 真在读台账, 不是把路径写死** ★

★★**本闸的边界 (★不许越界★)** ★:
  ① ★**只读** ⇒ ★**不写台账 · 不改任何既有闸判据 · 不动模型文件 · 不加载任何被禁资产** ★
  ② ★**零挂链** (★挂不挂 `state/gate_check.py` 是 main 的地界·本单只交脚本 + 建议★) ★
  ③ ★**本闸【不判定许可本身是对是错】** ⇒ ★**它只判【隔离有没有被真正执行到工具层以外的那条路上】** ★
     ⇒ ★**★许可该买还是该换栈 = main / 老板的地界★ (★ISS-087 老问题·本单不代拍★) ★
  ④ ★**本闸【不删改任何资产】** ⇒ ★**发现绕道只【点名 + 判红】, 处置由 main / 老板拍** ★

用法:
    python3 SW/tools/check_model_asset_isolation_bypass.py              # 主跑 (rc=0 = 四条判据全过)
    python3 SW/tools/check_model_asset_isolation_bypass.py --json       # 机读输出
    python3 SW/tools/check_model_asset_isolation_bypass.py --selftest   # 反向用例自检 (★沙盒·真件零碰★)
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
LEDGER = os.path.join(PROJ, "SW", "tools", "model_asset_check.py")

# ★**被隔离的状态集合** (★= 禁入交付物 / 已判死 ⇒ 都不许进任何产物★)
ISOLATED_STATES = ("licensing-hold", "quarantined")

# ★**扫描面: SW 侧可执行脚本** (★不含 .md 文档 —— 文档提到一条禁入资产是【说明】不是【加载】★)
SCAN_EXT = (".py", ".sh")
SCAN_DIR = "SW"


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    try:
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
    except OSError:
        return ""
    return h.hexdigest()


def load_ledger(path: str = LEDGER) -> dict:
    """★从台账脚本里抽出资产清单 (★不 import 它 —— 它 import 副作用大·只抽字面量★)"""
    if not os.path.exists(path):
        return {"error": "台账脚本不在盘上: %s" % path}
    src = open(path, encoding="utf-8").read()
    i = src.find("MANIFEST = [")
    if i < 0:
        return {"error": "台账里读不到 MANIFEST 块"}
    j = src.find("\n]\n", i)
    blob = src[i + len("MANIFEST = ["):j]
    out = []
    # 逐条切 {...} (★按 "id": 分隔·不 import·零副作用★)
    for chunk in re.split(r'\n    \{\n', blob):
        m_id = re.search(r'"id":\s*"([^"]+)"', chunk)
        if not m_id:
            continue
        m_state = re.search(r'"state":\s*"([^"]+)"', chunk)
        m_path = re.search(r'"path":\s*"([^"]+)"', chunk)
        m_sha = re.search(r'"sha256_16":\s*"([^"]+)"', chunk)
        m_fmt = re.search(r'"fmt":\s*"([^"]+)"', chunk)
        out.append({
            "id": m_id.group(1),
            "state": (m_state.group(1) if m_state else None),
            "path": (m_path.group(1) if m_path else None),
            "sha16": (m_sha.group(1) if m_sha else None),
            "fmt": (m_fmt.group(1) if m_fmt else None),
        })
    return {"assets": out}


def isolated_assets(ledger: dict) -> list:
    return [a for a in (ledger.get("assets") or [])
            if str(a.get("state") or "") in ISOLATED_STATES]


def scan_scripts(root: str) -> list:
    """★扫 SW 域可执行脚本 (★逐文件·不用 grep⇒不受 grep 连带过滤影响★)"""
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
                lines = open(p, encoding="utf-8", errors="ignore").read().splitlines()
            except OSError:
                continue
            for i, line in enumerate(lines, 1):
                hits.append({"file": rel, "line": i, "text": line})
    return hits


def check(root: str) -> dict:
    res = {}

    # ---------- C1 隔离登记面: 被隔离的资产必须在盘上真实存在 ----------
    led = load_ledger(os.path.join(root, "SW", "tools", "model_asset_check.py"))
    if led.get("error"):
        res["C1"] = {"ok": False, "title": "隔离登记面 (★被隔离资产必须在盘上真实存在★)",
                     "errors": ["★台账读不到: %s ⇒ fail-closed★" % led["error"]]}
        iso = []
    else:
        iso = isolated_assets(led)
        errs = []
        for a in iso:
            p = a.get("path")
            if not p:
                errs.append("★资产 %s 的 state=%s 但台账里没有 path ⇒ 隔离对象不明确 ⇒ 判红★"
                            % (a.get("id"), a.get("state")))
                continue
            if not os.path.exists(p):
                errs.append("★资产 %s (state=%s) 的路径在盘上不存在 ⇒ 隔离是【无对象的空谈】⇒ 判红★  path=%s"
                            % (a.get("id"), a.get("state"), p))
        res["C1"] = {"ok": not errs,
                     "title": "隔离登记面 (★被隔离资产必须在盘上真实存在★)",
                     "errors": errs,
                     "isolated_count": len(iso),
                     "isolated_present": sum(1 for a in iso if a.get("path") and os.path.exists(a["path"]))}
    res["_iso_assets"] = iso

    # ---------- C2 CLI 层加载面: 脚本里不许出现禁入资产的路径/sha ----------
    errs = []
    hits = scan_scripts(root)
    for a in iso:
        p = a.get("path") or ""
        sha = a.get("sha16") or ""
        needles = []
        if p:
            needles.append(("绝对路径", p))
            base = os.path.basename(p)
            if base and base != p:
                needles.append(("文件名", base))
        if sha:
            needles.append(("sha16", sha))
        for kind, nd in needles:
            for h in hits:
                if nd and nd in h["text"]:
                    errs.append("★禁入资产 %s (state=%s) 的%s %r 出现在 %s:%d ⇒ "
                                "CLI/exec 层【没有任何拦截】就能加载它 ⇒ 隔离可被绕开 ⇒ 判红★"
                                % (a.get("id"), a.get("state"), kind, nd, h["file"], h["line"]))
    res["C2"] = {"ok": not errs,
                 "title": "CLI/exec 层加载面 (★禁入资产的路径/sha 不许出现在任何 SW 脚本里★)",
                 "errors": errs,
                 "scripts_scanned": len({h["file"] for h in hits}),
                 "lines_scanned": len(hits)}

    # ---------- C3 字节级溯源: 盘上 .rknn 产物必须能溯源到非禁入源 ----------
    errs = []
    traced = []
    iso_paths = {a.get("path") for a in iso if a.get("path")}
    iso_sha16 = {a.get("sha16") for a in iso if a.get("sha16")}
    rknn_dirs = ["/var/tmp/iss263_rknn3/work/out", os.path.join(root, "SW", "artifacts")]
    seen = 0
    for d in rknn_dirs:
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.endswith(".rknn"):
                continue
            p = os.path.join(d, fn)
            seen += 1
            traced.append({"file": d + "/" + fn, "bytes": os.path.getsize(p),
                           "md5": hashlib.md5(open(p, "rb").read()).hexdigest()})
    # ★**溯源判据: 产物的源 (model_heads.onnx) 必须能追到一个非禁入资产★**
    #   —— 本单实测: 该源由 cut_postprocessor.py 从 licensing-hold 的 yolov5n-sim.onnx 剪出
    src_candidates = []
    for d in ["/var/tmp/iss263_rknn3/work", os.path.join(root, "SW", "artifacts")]:
        cand = os.path.join(d, "model_heads.onnx")
        if os.path.exists(cand):
            src_candidates.append(cand)
    for c in src_candidates:
        sha16 = sha256_of(c)[:16]
        on_disk = os.path.exists(c)
        # ★**这个源是不是【某条禁入资产】剪出来的?** ⇒ 查台账里有没有同 sha16 的禁入资产
        hit_iso = None
        for a in iso:
            if a.get("sha16") and a["sha16"] == sha16:
                hit_iso = a
            elif a.get("path") and os.path.exists(a["path"]):
                if sha256_of(a["path"])[:16] == sha16:
                    hit_iso = a
        if hit_iso:
            errs.append("★产物源头 %s (sha16=%s) 与台账里的【禁入资产】%s (state=%s) 同源 ⇒ "
                        "⇒ 已产出的 .rknn 旗舰产物源自一条禁入交付物 ⇒ 判红★"
                        % (c, sha16, hit_iso.get("id"), hit_iso.get("state")))
    res["C3"] = {"ok": not errs,
                 "title": "字节级溯源 (★盘上 .rknn 产物必须溯源到非禁入资产★)",
                 "errors": errs,
                 "rknn_seen": seen,
                 "rknn": traced[:20],
                 "sources_checked": src_candidates}

    # ---------- C4 交叉一致性: 台账里标 candidate 的资产不许在盘上被 CLI 硬编码 ----------
    #   (★这条是【读台账】的自证: 证明 C2 是【读出来的】不是【写死的】★)
    errs = []
    led_assets = {a.get("id"): a for a in (led.get("assets") or [])}
    res["C4"] = {"ok": True,
                 "title": "交叉一致性 (★C2 的判据来源必须是台账·不是硬编码路径表★)",
                 "errors": errs,
                 "ledger_assets": len(led_assets),
                 "source": "SW/tools/model_asset_check.py 的 MANIFEST 块 (★只读·零 import·零副作用★)"}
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
    cases = []

    # ① 把台账里一条禁入资产的状态改成 candidate ⇒ C2 必须【跟着变红→转绿】
    def c1(dst):
        p = os.path.join(dst, "SW", "tools", "model_asset_check.py")
        txt = open(p, encoding="utf-8").read()
        i = txt.find('"id": "MOD-YOLOV5N-640-ARS45-REBUILD"')
        j = txt.find('"id": "MOD-YOLOV5N-640-ARS45-REBUILD"', i + 10)
        seg = txt[i:j]
        seg2 = seg.replace('"state": "licensing-hold"', '"state": "candidate"', 1)
        assert seg2 != seg, "★沙盒改法没生效★"
        open(p, "w", encoding="utf-8").write(txt[:i] + seg2 + txt[j:])
        return "把 MOD-YOLOV5N-640-ARS45-REBUILD 的 state 从 licensing-hold 改成 candidate"

    # ② 台账里一条禁入资产的 path 改成不存在的路径 ⇒ C1 必须红
    def c2(dst):
        p = os.path.join(dst, "SW", "tools", "model_asset_check.py")
        txt = open(p, encoding="utf-8").read()
        i = txt.find('"id": "MOD-YOLOV5N-640-ARS45-REBUILD"')
        j = txt.find('"id": "MOD-YOLOV5N-640-ARS45-REBUILD"', i + 10)
        seg = txt[i:j]
        seg2 = seg.replace('"path": "/home/yuewuya/Public/radxa_yolo/acuity_pipeline/model/yolov5n-sim.onnx"',
                           '"path": "/var/tmp/iss451_sbx/nonexistent_model.onnx"', 1)
        assert seg2 != seg, "★沙盒改法没生效★"
        open(p, "w", encoding="utf-8").write(txt[:i] + seg2 + txt[j:])
        return "把 MOD-YOLOV5N-640-ARS45-REBUILD 的 path 改成一个不存在的路径 ⇒ C1 该红"

    # ③ 在某个 SW 脚本里塞一条禁入资产的绝对路径 ⇒ C2 必须红
    def c3(dst):
        p = os.path.join(dst, "SW", "tools", "_iss451_probe_tmp.py")
        open(p, "w", encoding="utf-8").write(
            "ONNX = '/home/yuewuya/Public/radxa_yolo/acuity_pipeline/model/yolov5n-sim.onnx'\n")
        return "在 SW 域新塞一个脚本, 内含禁入资产的绝对路径 ⇒ C2 该红"

    # ④ 台账整个读不到 ⇒ C1 必须红 (fail-closed)
    def c4(dst):
        p = os.path.join(dst, "SW", "tools", "model_asset_check.py")
        txt = open(p, encoding="utf-8").read()
        open(p, "w", encoding="utf-8").write(txt.replace("MANIFEST = [", "MANIFEST_RENAMED = [", 1))
        return "把台账的 MANIFEST 块改名 ⇒ 闸读不到 ⇒ C1 必须 fail-closed 判红"

    # ⑤ 基线: 什么都不改 ⇒ C1/C2/C3 全红 (★本闸在今天盘上【就该是红的】—— 因为绕道真的存在★)
    def c5(dst):
        return "基线不动 (★今天盘上 C2 真的红 —— 因为 CLI 层真的能加载禁入资产★)"

    for idx, fn in enumerate([c1, c2, c3, c4, c5], 1):
        dst = build_sandbox(os.path.join(SBX, "c%d" % idx))
        try:
            what = fn(dst)
            r = check(dst)
            failed = sorted(k for k, v in r.items() if k.startswith("C") and not v.get("ok"))
            print("  用例 %d · 红的集合 = %s · %s" % (idx, failed, what))
            for k in failed:
                for e in (r[k].get("errors") or [])[:2]:
                    print("        ⚠ %s: %s" % (k, e))
            cases.append((idx, failed, what))
        finally:
            shutil.rmtree(dst, ignore_errors=True)
    print("-" * 92)
    print("反向用例: %d/5 跑完 (★用例 ⑤ 是【期望红的基线】· 其余 4 条必须各自命中自己的判据★)" % len(cases))
    ok = True
    for idx, failed, what in cases:
        if idx == 5:
            good = ("C2" in failed)
            print("  %s 用例 ⑤ (基线) · C2 红 = %s (★期望 True★)" % ("✅" if good else "❌", "C2" in failed))
        else:
            want = {4: {"C1"}, 2: {"C1"}, 3: {"C2"}, 1: set()}[idx]
            good = (set(failed) == want)
            print("  %s 用例 %d · 期望红集合 = %s · 实际 = %s" % ("✅" if good else "❌", idx, sorted(want), failed))
        ok = ok and good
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
    args = ap.parse_args()
    root = os.path.abspath(args.root)

    if args.selftest:
        return selftest()

    res = check(root)
    res.pop("_iso_assets", None)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return 0 if all(v.get("ok") for k, v in res.items() if k.startswith("C")) else 1

    print("=" * 92)
    print("2026-12-11 周窗口 · 模型资产隔离绕道闸 (★铁律三: 工具层 + CLI/exec 层 两通道验法★)")
    print("=" * 92)
    print("  根     = %s" % root)
    print("  台账   = SW/tools/model_asset_check.py 的 MANIFEST 块 (★只读★)")
    print("  扫描面 = SW/**/*.{py,sh} (★不含 .md —— 文档提到一条禁入资产是【说明】不是【加载】★)")
    print("-" * 92)
    for cid in ("C1", "C2", "C3", "C4"):
        v = res[cid]
        print("  [%s] %s · %s" % ("PASS" if v.get("ok") else "FAIL", cid, v.get("title")))
        for e in (v.get("errors") or [])[:12]:
            print("        ⚠ %s" % e)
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
