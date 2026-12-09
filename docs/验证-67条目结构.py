# -*- coding: utf-8 -*-
r"""验证模组数组的 67 条目结构（66 ZIP + 1 加密块）。"""
import base64
import re
import zipfile

APK = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
z = zipfile.ZipFile(APK)
h = z.read("assets/www/index.html").decode("utf-8", "replace")

mz = re.search(r"window\.modDataValueZipList\s*=\s*\[(.*?)\];", h, re.S)
items = re.findall(r'"([A-Za-z0-9+/=\s]{200,})"', mz.group(1))

print("数组条目总数: %d（应为 67）" % len(items))

pk = 0
non_pk = []
for i, s in enumerate(items):
    try:
        d = base64.b64decode(re.sub(r"\s+", "", s))
    except Exception as e:
        non_pk.append((i, "base64 fail: %s" % e, 0))
        continue
    if d[:2] == b"PK":
        pk += 1
    else:
        non_pk.append((i, d[:8].hex(), len(d)))

print("  ZIP 头 (PK): %d" % pk)
print("  非 ZIP     : %d" % len(non_pk))
for i, hdr, ln in non_pk:
    print("     索引 %d: 头=%s  长度=%d 字节" % (i, hdr, ln))

print("\n结论: %s" % ("✅ 67 = 66 ZIP + 1 加密块（正常）"
                    if len(items) == 67 and pk == 66 and len(non_pk) == 1
                    else "⚠ 结构异常"))
