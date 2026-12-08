# -*- coding: utf-8 -*-
r"""对比「能清零的 Bathroom」和「不能清零的 Temple Cloister Shower Take」。"""
import html as H
import re
import zipfile

APK = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"


def load(apk):
    z = zipfile.ZipFile(apk)
    raw = z.read("assets/www/index.html").decode("utf-8", "replace")
    ps = {}
    for m in re.finditer(r'<tw-passagedata[^>]*name="([^"]*)"[^>]*>(.*?)</tw-passagedata>', raw, re.S):
        ps[m.group(1)] = H.unescape(m.group(2))
    return ps, raw


ps, raw = load(APK)

print("=== Bathroom（能清零，孤儿院浴室）wash 相关片段 ===")
b = ps.get("Bathroom", "")
for mm in re.finditer(r"hygiene", b):
    print("\n@%d:" % mm.start())
    print(b[max(0, mm.start() - 400):mm.start() + 300])
    break

print("\n\n=== Bathroom 里 wash / waterwash 的用法 ===")
for mm in re.finditer(r"<<wash>>|<<waterwash>>|<<water\b", b):
    print("  @%d: %s" % (mm.start(), b[max(0, mm.start() - 100):mm.start() + 200].replace("\n", " ")[:280]))

print("\n\n=== Bath Finish 和 Bath 里的写法 ===")
for nm in ("Bath", "Bath Finish"):
    body = ps.get(nm, "")
    print("\n【%s】%d 字符" % (nm, len(body)))
    for mm in re.finditer(r"<<wash>>|<<waterwash>>|hygiene", body):
        print("  @%d: %s" % (mm.start(), body[max(0, mm.start() - 150):mm.start() + 200].replace("\n", " ")[:300]))

print("\n\n" + "=" * 72)
print("=== waterwash 宏定义（完整）===")
print("=" * 72)
for pn, body in ps.items():
    m = re.search(r'<<widget\s+"waterwash"\s*>>', body)
    if m:
        start = m.start()
        nxt = body.find('<<widget "', start + 10)
        end = nxt if nxt > 0 else start + 5000
        seg = body[start:end]
        print("定义在 【%s】" % pn)
        print(seg)
        break
else:
    print("没有 waterwash widget，改为查 JS")
    for mm in list(re.finditer(r"waterwash", raw))[:3]:
        print("\n@%d: %s" % (mm.start(), raw[max(0, mm.start() - 400):mm.start() + 800]))
