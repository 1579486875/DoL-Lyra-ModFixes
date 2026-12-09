# -*- coding: utf-8 -*-
r"""验证批量修改后的 85 个脚本：语法 + 能否找到包。"""
import glob
import os
import subprocess
import sys

W = r"E:\TAML\_dol\work"

# 1) 语法检查所有含 _find_apk 的脚本
print("=" * 74)
print("【1】语法检查")
print("=" * 74)
bad = []
n = 0
for p in glob.glob(os.path.join(W, "*.py")):
    name = os.path.basename(p)
    try:
        s = open(p, encoding="utf-8", errors="replace").read()
    except Exception:
        continue
    if "_find_apk" not in s:
        continue
    n += 1
    r = subprocess.run([sys.executable, "-c", "import ast,sys; ast.parse(open(sys.argv[1],encoding='utf-8').read())", p],
                       capture_output=True, text=True, errors="replace")
    if r.returncode != 0:
        bad.append((name, (r.stderr or "")[-200:]))

print("  含 _find_apk 的脚本: %d 个" % n)
if bad:
    print("  ❌ 语法错误 %d 个:" % len(bad))
    for nm, err in bad:
        print("     %s" % nm)
        print("       %s" % err.replace("\n", " ")[:180])
else:
    print("  ✅ 全部语法正确")

# 2) 测试 _find_apk 能否找到包
print("\n" + "=" * 74)
print("【2】_find_apk 能否找到包")
print("=" * 74)
test_code = r'''
import glob as _g
import os as _o
import re as _re

def _find_apk():
    _cands = []
    for _p in _g.glob(r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-*.apk"):
        if _o.path.basename(_p).startswith("欲都孤儿-GNH个人整合版-2"):
            _cands.append(_p)
    if _cands:
        def _key(p):
            m = _re.search(r"(\d{4})\.(\d{2})\.(\d{2})", _o.path.basename(p))
            return m.groups() if m else ("0", "0", "0")
        return sorted(_cands, key=_key)[-1]
    _fallback = r"E:\TAML\_dol\out\DoL-Lyra-0.5.12.13-CHS-modded.apk"
    if _o.path.exists(_fallback):
        return _fallback
    raise FileNotFoundError("找不到任何交付包")

p = _find_apk()
print("  找到:", _o.path.basename(p))
print("  大小:", round(_o.path.getsize(p) / 1048576, 2), "MB")
print("  存在:", _o.path.exists(p))
'''
r = subprocess.run([sys.executable, "-c", test_code], capture_output=True, text=True, errors="replace")
print(r.stdout or r.stderr)

# 3) 实测跑一个脚本
print("=" * 74)
print("【3】实测跑 全量回归检查.py")
print("=" * 74)
p = os.path.join(W, "全量回归检查.py")
if os.path.exists(p):
    r = subprocess.run([sys.executable, p], cwd=W, capture_output=True, text=True, errors="replace")
    out = (r.stdout or "") + (r.stderr or "")
    print(out[-800:])
    print("\n  exit code:", r.returncode)
else:
    print("  不存在")
