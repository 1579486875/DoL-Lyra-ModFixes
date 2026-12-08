# -*- coding: utf-8 -*-
r"""查 washLoads() 的实现，以及 hygiene 减少逻辑在哪。"""
import base64
import html as H
import io
import json
import re
import zipfile

APK = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
BASE = r"E:\TAML\_dol\apk\对照-基础版-无美化.apk"


def raw_of(apk):
    z = zipfile.ZipFile(apk)
    return z.read("assets/www/index.html").decode("utf-8", "replace")


print("=== 1) washLoads 定义（我们）===")
ro = raw_of(APK)
for mm in list(re.finditer(r"function\s+washLoads", ro))[:2]:
    print(ro[max(0, mm.start() - 200):mm.start() + 1800])
    print("---")

print("\n=== 2) washLoads 定义（原版）===")
rb = raw_of(BASE)
for mm in list(re.finditer(r"function\s+washLoads", rb))[:2]:
    print(rb[max(0, mm.start() - 200):mm.start() + 1800])
    print("---")

print("\n=== 3) hygiene 减少的所有地方（我们）===")
cnt = 0
for mm in re.finditer(r"hygiene", ro):
    seg = ro[max(0, mm.start() - 150):mm.start() + 150]
    if re.search(r"hygiene\s*[-=]|hygiene\s*\+=", seg) or "-=" in seg or "set" in seg.lower():
        print("  @%d: %s" % (mm.start(), seg.replace("\n", " ")[:280]))
        cnt += 1
        if cnt >= 12:
            break
print("  （共 %d 处 hygiene，显示前 12）" % len(re.findall(r"hygiene", ro)))

print("\n=== 4) 模组里有没有改 hygiene ===")
mz = re.search(r"window\.modDataValueZipList\s*=\s*\[(.*?)\];", ro, re.S)
for s in re.findall(r'"([A-Za-z0-9+/=\s]{200,})"', mz.group(1)):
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
    for f in zz.namelist():
        if not f.lower().endswith((".js", ".twee", ".tw")):
            continue
        try:
            if zz.getinfo(f).file_size > 3_000_000:
                continue
            t = zz.read(f).decode("utf-8", "replace")
        except Exception:
            continue
        if "hygiene" not in t and "washLoads" not in t:
            continue
        n_hyg = len(re.findall(r"hygiene", t))
        n_wl = len(re.findall(r"washLoads", t))
        print("\n【%s】%s  hygiene=%d washLoads=%d" % (nm, f.split("/")[-1], n_hyg, n_wl))
        for mm in list(re.finditer(r"washLoads", t))[:2]:
            print("   washLoads @%d: %s" % (mm.start(), t[max(0, mm.start() - 300):mm.start() + 600].replace("\n", " ")[:800]))
        for mm in list(re.finditer(r"hygiene", t))[:2]:
            print("   hygiene  @%d: %s" % (mm.start(), t[max(0, mm.start() - 200):mm.start() + 300].replace("\n", " ")[:450]))
