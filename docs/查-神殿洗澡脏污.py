# -*- coding: utf-8 -*-
r"""查神殿淋浴场景：passage 名、hygiene 处理、是否被模组 patch 覆盖。"""
import base64
import html as H
import io
import json
import re
import zipfile

APK = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
BASE = r"E:\TAML\_dol\apk\对照-基础版-无美化.apk"


def load_passages(apk):
    z = zipfile.ZipFile(apk)
    raw = z.read("assets/www/index.html").decode("utf-8", "replace")
    ps = {}
    for m in re.finditer(r'<tw-passagedata[^>]*name="([^"]*)"[^>]*>(.*?)</tw-passagedata>', raw, re.S):
        ps[m.group(1)] = H.unescape(m.group(2))
    return ps, z, raw


print("加载我们的包...")
ps, z, raw = load_passages(APK)
print("  passage 数: %d" % len(ps))

# 1) 找神殿淋浴相关 passage
print("\n=== 1) 名字含 Temple + Shower/Bath 的 passage ===")
temple = [n for n in ps if re.search(r"temple", n, re.I) and re.search(r"shower|bath|wash|clean", n, re.I)]
for n in sorted(temple):
    print("  ", n)

print("\n=== 2) 名字含 Shower 的 passage（前 20）===")
for n in sorted([x for x in ps if "shower" in x.lower()])[:20]:
    print("  ", n)

# 2) 找「你擦干身体」这句
print("\n=== 3) 定位「擦干身体」所在 passage ===")
hits = []
for n, body in ps.items():
    if "擦干身体" in body:
        hits.append(n)
for n in hits:
    print("  ", n)

# 3) 看这些 passage 的 hygiene 处理
print("\n=== 4) hygiene 相关操作 ===")
for n in hits[:3]:
    body = ps[n]
    print("\n--- 【%s】 (%d 字符) ---" % (n, len(body)))
    for mm in re.finditer(r"hygiene", body):
        seg = body[max(0, mm.start() - 200):mm.start() + 200].replace("\n", " ")
        print("   @%d: %s" % (mm.start(), seg[:380]))

# 4) 原版对照
print("\n\n=== 5) 原版对照 ===")
pb, zb, rawb = load_passages(BASE)
for n in hits:
    if n in pb:
        bo, bb = ps[n], pb[n]
        print("\n【%s】" % n)
        print("  我们 %d 字符 / 原版 %d 字符  (%+d)" % (len(bo), len(bb), len(bo) - len(bb)))
        print("  我们 hygiene 次数: %d / 原版: %d" % (bo.count("hygiene"), bb.count("hygiene")))
        if bo != bb:
            # 找差异
            import difflib
            for line in difflib.unified_diff(bb.split("\n"), bo.split("\n"), "原版", "我们", lineterm="", n=1):
                if line.startswith(("+", "-")) and not line.startswith(("+++", "---")):
                    print("    " + line[:180])
    else:
        print("\n【%s】原版没有这个 passage" % n)
