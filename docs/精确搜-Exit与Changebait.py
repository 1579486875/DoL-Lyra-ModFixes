# -*- coding: utf-8 -*-
r"""精确搜 [[Exit| 与 Change bait 的原位。"""
import html as H
import re
import zipfile

OURS = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
z = zipfile.ZipFile(OURS)
raw = z.read("assets/www/index.html").decode("utf-8", "replace")

print("=" * 76)
print("=== 精确搜 [[Exit| ===")
print("=" * 76)
for m in re.finditer(r"\[\[Exit\|", raw):
    # 找所属 passage
    before = raw[:m.start()]
    pm = list(re.finditer(r'<tw-passagedata[^>]*name="([^"]*)"', before))
    pn = pm[-1].group(1) if pm else "(?)"
    seg = raw[max(0, m.start() - 300):m.start() + 300]
    print("\n【%s】@%d" % (pn, m.start()))
    print("  " + H.unescape(seg).replace("\n", " ")[:600])

print("\n" + "=" * 76)
print("=== 精确搜 Change bait ===")
print("=" * 76)
for m in re.finditer(r"Change bait", raw):
    before = raw[:m.start()]
    pm = list(re.finditer(r'<tw-passagedata[^>]*name="([^"]*)"', before))
    pn = pm[-1].group(1) if pm else "(?)"
    seg = raw[max(0, m.start() - 400):m.start() + 400]
    print("\n【%s】@%d" % (pn, m.start()))
    print("  " + H.unescape(seg).replace("\n", " ")[:750])

print("\n" + "=" * 76)
print("=== Testing Room 全文（判断是不是开发者工具）===")
print("=" * 76)
m = re.search(r'<tw-passagedata[^>]*name="Testing Room"[^>]*>(.*?)</tw-passagedata>', raw, re.S)
if m:
    body = H.unescape(m.group(1))
    print(body[:1200])
