# -*- coding: utf-8 -*-
"""验证神殿淋浴的 hygiene 清零已生效。"""
import re
import zipfile

APK = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
z = zipfile.ZipFile(APK)
h = z.read("assets/www/index.html").decode("utf-8", "replace")


def body_of(name):
    m = re.search(r'<tw-passagedata[^>]*name="' + re.escape(name) + r'"[^>]*>(.*?)</tw-passagedata>', h, re.S)
    return m.group(1) if m else None


print("=== 1) Temple Cloister Showers 沐浴链接 ===")
b = body_of("Temple Cloister Showers")
if b:
    for x in re.finditer(r'&lt;&lt;link \[\[沐浴[^\n]{0,220}?&lt;&lt;/link&gt;&gt;', b):
        print("  " + x.group(0))
    print("  含 hygiene to 0: %s" % ("✅ YES" if "hygiene to 0" in b else "❌ NO"))
else:
    print("  ❌ passage 不存在")

print("\n=== 2) 对照组：其他浴室 ===")
for nm in ("Bathroom", "Brothel Bathroom", "Strip Club Bathroom", "Farm Shed"):
    bb = body_of(nm)
    if bb:
        has = "hygiene to 0" in bb
        print("  %-24s %s" % (nm, "✅ 有" if has else "❌ 无"))
    else:
        print("  %-24s （不存在）" % nm)

print("\n=== 3) 全量统计：有 hygiene to 0 的 passage ===")
cnt = 0
for m in re.finditer(r'<tw-passagedata[^>]*name="([^"]*)"[^>]*>(.*?)</tw-passagedata>', h, re.S):
    nm = m.group(1)
    bd = m.group(2)
    if "hygiene to 0" in bd:
        print("  ", nm)
        cnt += 1
print("  共 %d 个" % cnt)

print("\n=== 4) 包结构 ===")
print("  条目:", len(z.namelist()))
print("  arsc:", z.getinfo("resources.arsc").compress_type, "(0=STORED)")
print("  index:", len(h), "字符")
print("  CRLF:", h.count("\r\n"))
