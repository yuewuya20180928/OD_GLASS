#!/usr/bin/env python3
"""定点替换 + 老字节逐字不变自证 (L-128 同族: 去掉替换段后应与 pristine 逐字相同)"""
import hashlib
import shutil
import sys

path = sys.argv[1]
old = sys.argv[2]
new = sys.argv[3]
bak = path + ".bak_20261212_0715_main_esd_wording_fix"

txt = open(path, encoding="utf-8").read()
n = txt.count(old)
print("★旧串出现次数 =", n)
if n != 1:
    print("★★不是唯一出现 ⇒ 中止 (不写盘)")
    sys.exit(2)
shutil.copyfile(path, bak)
out = txt.replace(old, new, 1)
open(path, "w", encoding="utf-8").write(out)

# 自证: 把新串换回旧串, 应与 pristine 逐字相同
back = out.replace(new, old, 1)
pristine = open(bak, encoding="utf-8").read()
print("★回代自证:", "逐字相同 ✔" if back == pristine else "★不一致 ✘")
print("  原 md5 =", hashlib.md5(pristine.encode()).hexdigest())
print("  新 md5 =", hashlib.md5(out.encode()).hexdigest())
print("  字节 %d -> %d" % (len(pristine), len(out)))
