# -*- coding: utf-8 -*-
r"""把 21 个脚本里硬编码的 `欲都孤儿-GNH个人整合版-2026.11.28.apk` 改成动态查找。

策略：注入一个 `find_apk()` 函数到每个脚本顶部，把硬编码路径替换成调用它。
  · 优先找 out\ 里日期最新的 `欲都孤儿-GNH个人整合版-*.apk`
  · 找不到就退回 `DoL-Lyra-0.5.12.13-CHS-modded.apk`
  · 再找不到就抛错（比静默用错包好）
"""
import glob
import os
import re
import shutil

W = r"E:\TAML\_dol\work"
BAK_DIR = os.path.join(W, "_bak-hardcoded-apk")
os.makedirs(BAK_DIR, exist_ok=True)

HELPER = '''# -*- coding: utf-8 -*-
# ★ 2026-12-09 自动注入：动态查找最新的交付包，避免硬编码过期的日期
import glob as _g
import os as _o

def _find_apk():
    _cands = []
    for _p in _g.glob(r"E:\\TAML\\_dol\\out\\欲都孤儿-GNH个人整合版-*.apk"):
        if _o.path.basename(_p).startswith("欲都孤儿-GNH个人整合版-2"):
            _cands.append(_p)
    if _cands:
        # 按文件名里的日期排序，取最新
        import re as _re
        def _key(p):
            m = _re.search(r"(\\d{4})\\.(\\d{2})\\.(\\d{2})", _o.path.basename(p))
            return m.groups() if m else ("0", "0", "0")
        return sorted(_cands, key=_key)[-1]
    _fallback = r"E:\\TAML\\_dol\\out\\DoL-Lyra-0.5.12.13-CHS-modded.apk"
    if _o.path.exists(_fallback):
        return _fallback
    raise FileNotFoundError("找不到任何交付包（out\\ 下没有 欲都孤儿-*.apk 或 DoL-Lyra-*-modded.apk）")
'''

# 匹配硬编码的包路径（相对与绝对两种形式）
PATS = [
    # 绝对路径
    (re.compile(r'r"E:\\TAML\\_dol\\out\\欲都孤儿-GNH个人整合版-2026\.11\.28\.apk"'), "_find_apk()"),
    (re.compile(r"'E:\\\\TAML\\\\_dol\\\\out\\\\欲都孤儿-GNH个人整合版-2026\\.11\\.28\\.apk'"), "_find_apk()"),
    # 相对路径（脚本在 work\ 下跑）
    (re.compile(r'r"out\\欲都孤儿-GNH个人整合版-2026\.11\.28\.apk"'), "_find_apk()"),
    (re.compile(r'"out/欲都孤儿-GNH个人整合版-2026\.11\.28\.apk"'), "_find_apk()"),
    # 无前缀
    (re.compile(r'"欲都孤儿-GNH个人整合版-2026\.11\.28\.apk"'), "_find_apk()"),
    (re.compile(r"'欲都孤儿-GNH个人整合版-2026\.11\.28\.apk'"), "_find_apk()"),
    # 英文名
    (re.compile(r'"DoL-GNH-Integrated-2026\.11\.28\.apk"'), "_find_apk()"),
]

fixed = []
skipped = []

for p in glob.glob(os.path.join(W, "*.py")):
    name = os.path.basename(p)
    if name.startswith("_"):
        continue
    try:
        s = open(p, encoding="utf-8", errors="replace").read()
    except Exception:
        continue
    if "2026.11.28.apk" not in s:
        continue

    orig = s

    # 1) 已在本次注入过 → 跳过
    if "_find_apk" in s:
        skipped.append((name, "已含 _find_apk"))
        continue

    # 2) 替换所有硬编码
    n_repl = 0
    for pat, repl in PATS:
        s2, n = pat.subn(repl, s)
        if n:
            s = s2
            n_repl += n

    if n_repl == 0:
        skipped.append((name, "模式没匹配到"))
        continue

    # 3) 在文件最前面（shebang/编码声明之后）插入 HELPER
    lines = s.split("\n")
    insert_at = 0
    for i, ln in enumerate(lines[:5]):
        if ln.startswith("#!") or "coding" in ln or ln.strip() == "":
            insert_at = i + 1
        else:
            break
    new_lines = lines[:insert_at] + ["", HELPER, ""] + lines[insert_at:]
    s = "\n".join(new_lines)

    # 4) 备份 + 写入
    shutil.copy2(p, os.path.join(BAK_DIR, name))
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    fixed.append((name, n_repl))

print("=" * 74)
print("批量修正硬编码包路径")
print("=" * 74)
print("\n✅ 已修正 %d 个：" % len(fixed))
for n, c in fixed:
    print("   %-44s 替换 %d 处" % (n[:42], c))

if skipped:
    print("\n⚠ 跳过 %d 个：" % len(skipped))
    for n, why in skipped:
        print("   %-44s %s" % (n[:42], why))

print("\n备份在: %s" % BAK_DIR)
