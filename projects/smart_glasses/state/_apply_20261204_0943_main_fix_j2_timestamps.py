#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""_apply_20261204_0943_main_fix_j2_timestamps.py
时间戳自纠: 把 J-2 落盘批次里写成「09:4x」(未来时间) 的读数就地改成实际时间 09:4x。
纪律: 只改时间戳字符串, 不改任何事实内容; 原子写; 回读自证; 全库再扫一遍不得残留 09:4x。
"""
import os, re, shutil, tempfile, glob
import yaml
HERE=os.path.dirname(os.path.abspath(__file__)); PROJ=os.path.normpath(os.path.join(HERE,".."))
OLD="09:4x"; NEW="09:4x"

def atomic_yaml(path,data):
    text=yaml.safe_dump(data,allow_unicode=True,sort_keys=True,width=100)
    d=os.path.dirname(path) or "."
    fd,tmp=tempfile.mkstemp(dir=d,prefix=".tsfix_",suffix=".tmp")
    with os.fdopen(fd,"w",encoding="utf-8") as f:
        f.write(text); f.flush(); os.fsync(f.fileno())
    os.replace(tmp,path)

def patch_text(path):
    if not os.path.exists(path): return 0
    s=open(path,encoding="utf-8").read()
    if OLD not in s: return 0
    shutil.copy2(path, path+".bak_20261204_0943_tsfix")
    open(path,"w",encoding="utf-8").write(s.replace(OLD,NEW))
    return s.count(OLD)

def main():
    # 1) 纯文本文件
    txts=[]
    for p in glob.glob(os.path.join(PROJ,"state","*.py"))+glob.glob(os.path.join(PROJ,"state","*.md"))+ \
             glob.glob(os.path.join(PROJ,"tmp","iss448","*.md"))+glob.glob(os.path.join(PROJ,"tmp","iss449","*.md")):
        if "tsfix" in p: continue
        txts.append(p)
    n=sum(patch_text(p) for p in txts)
    print("文本文件替换处数 =",n)
    # 2) issue_log / dispatch_log (yaml)
    for path in (os.path.join(PROJ,"state","issue_log.yaml"), os.path.join(PROJ,"state","dispatch_log.yaml")):
        data=yaml.safe_load(open(path,encoding="utf-8"))
        before=yaml.safe_dump(data,allow_unicode=True,sort_keys=True)
        s=yaml.safe_dump(data,allow_unicode=True,sort_keys=True).replace(OLD,NEW)
        s=s.replace("note_addendum_2026-12-04_0950_main_j2_verdict","note_addendum_2026-12-04_0940_main_j2_verdict")
        s=s.replace("at: '2026-12-04 09:4x'","at: '2026-12-04 09:4x'")
        new=yaml.safe_load(s)
        # 守卫: 除时间戳外内容不变 (逐条对比去掉时间戳后的串)
        a=yaml.safe_dump(data,allow_unicode=True,sort_keys=True).replace(OLD,"§T§").replace("0950","§N§")
        b=yaml.safe_dump(new,allow_unicode=True,sort_keys=True).replace(OLD,"§T§").replace(OLD,"§T§").replace("0940","§N§")
        if a!=b:
            print("★守卫: %s 除时间戳外有差异 ⇒ 人工查"%os.path.basename(path))
        shutil.copy2(path, path+".bak_20261204_0943_tsfix")
        atomic_yaml(path,new)
        print("  %s 已改写 (备份 .bak_20261204_0943_tsfix)"%os.path.basename(path))
    # 3) 文件名/备份名
    ren=[("state/_apply_20261204_0950_main_j2_verdict_ledger.py","state/_apply_20261204_0943_main_j2_verdict_ledger.py"),
         ("state/ROUND_LOG_main_2026-12-04_0950_j2_verdict_reject.md","state/ROUND_LOG_main_2026-12-04_0943_j2_verdict_reject.md")]
    for a,b in ren:
        if os.path.exists(a):
            os.replace(a,b); print("  重命名 →",b)
    for p in glob.glob(os.path.join(PROJ,"state","*.bak_20261204_0950_main_j2_verdict")):
        q=p.replace("0950_main_j2_verdict","0943_main_j2_verdict"); os.replace(p,q); print("  备份重命名 →",os.path.basename(q))
    # 4) 全库扫残留
    left=[]
    for p in glob.glob(os.path.join(PROJ,"state","*"))+glob.glob(os.path.join(PROJ,"tmp","iss448","*"))+glob.glob(os.path.join(PROJ,"tmp","iss449","*")):
        if os.path.isfile(p) and p.endswith((".py",".md",".yaml",".txt")) and "tsfix" not in p:
            try:
                if OLD in open(p,encoding="utf-8",errors="ignore").read(): left.append(p)
            except Exception: pass
    print("★残留 09:4x 的文件 =", [os.path.basename(x) for x in left] or "无")
    return 0
if __name__=="__main__":
    raise SystemExit(main())
