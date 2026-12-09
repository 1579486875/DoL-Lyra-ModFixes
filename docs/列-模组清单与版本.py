# -*- coding: utf-8 -*-
r"""列出 66 个模组的名字 + 版本 + 是否有 GitHub/工坊来源线索。"""
import base64
import io
import json
import re
import zipfile

OURS = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
z = zipfile.ZipFile(OURS)
raw = z.read("assets/www/index.html").decode("utf-8", "replace")
mz = re.search(r"window\.modDataValueZipList\s*=\s*\[(.*?)\];", raw, re.S)

rows = []
for i, s in enumerate(re.findall(r'"([A-Za-z0-9+/=\s]{200,})"', mz.group(1))):
    try:
        d = base64.b64decode(re.sub(r"\s+", "", s))
    except Exception:
        continue
    if d[:2] != b"PK":
        continue
    try:
        zz = zipfile.ZipFile(io.BytesIO(d))
        bj = json.loads(zz.read("boot.json").decode("utf-8-sig"))
    except Exception:
        continue
    nm = bj.get("name") or "?"
    ver = bj.get("version") or "?"
    desc = (bj.get("description") or "")[:100].replace("\n", " ")
    # 找来源线索
    src = ""
    for k in ("github", "gitgud", "url", "homepage", "link"):
        for kk in bj:
            if k in kk.lower():
                src = str(bj[kk])[:80]
                break
        if src:
            break
    # 模组内 README / About
    has_readme = any(n.lower().endswith(("readme.md", "readme.txt")) for n in zz.namelist())
    rows.append((i, nm, ver, len(d), src, has_readme, desc))

print("=" * 96)
print("66 个模组清单")
print("=" * 96)
print("%-4s %-34s %-12s %8s %-6s %s" % ("#", "名称", "版本", "KB", "README", "来源"))
print("-" * 96)
for i, nm, ver, size, src, hr, desc in rows:
    print("%-4d %-34s %-12s %8d %-6s %s"
          % (i, nm[:32], str(ver)[:12], size // 1024, "有" if hr else "-", src[:30]))

print("\n共 %d 个" % len(rows))

# 版本号形态统计
print("\n" + "=" * 96)
print("版本号形态（用于判断哪些可能是旧版）")
print("=" * 96)
from collections import Counter
forms = Counter()
for i, nm, ver, size, src, hr, desc in rows:
    v = str(ver)
    if re.match(r"^\d+\.\d+\.\d+", v):
        forms["语义化 x.y.z"] += 1
    elif re.match(r"^\d+\.\d+", v):
        forms["x.y"] += 1
    elif re.match(r"^v?\d+$", v):
        forms["纯数字"] += 1
    else:
        forms["其他/中文"] += 1
for k, v in forms.most_common():
    print("  %-14s %d" % (k, v))

print("\n" + "=" * 96)
print("非语义化版本号的模组（可能是自制的/本地版）")
print("=" * 96)
for i, nm, ver, size, src, hr, desc in rows:
    if not re.match(r"^\d+\.\d+\.\d+", str(ver)):
        print("  #%-3d %-34s v%s" % (i, nm[:32], ver))
