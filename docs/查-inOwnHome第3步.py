# -*- coding: utf-8 -*-
r"""看 inOwnHome 第 3 步完整实现 + Temple Garden Forest 的 $location。"""
import base64
import html as H
import io
import json
import re
import zipfile

OURS = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
z = zipfile.ZipFile(OURS)
raw = z.read("assets/www/index.html").decode("utf-8", "replace")

print("=" * 78)
print("【inOwnHome 完整实现】")
print("=" * 78)
mz = re.search(r"window\.modDataValueZipList\s*=\s*\[(.*?)\];", raw, re.S)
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
    if bj.get("name") != "系统联动补全":
        continue
    for f in zz.namelist():
        if not f.endswith("core.js"):
            continue
        t = zz.read(f).decode("utf-8", "replace")
        m = re.search(r"function\s+inOwnHome\(", t)
        start = m.start()
        i = t.find("{", start)
        depth = 0
        j = i
        while j < len(t):
            if t[j] == "{":
                depth += 1
            elif t[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        print(t[start:j + 1])
        break
    break

print("\n" + "=" * 78)
print("【Temple Garden Forest 的 $location 与裸体相关】")
print("=" * 78)
for nm in ("Temple Garden Forest", "Temple Garden Forest 2", "Temple Garden Habit",
           "Temple Garden Exposed", "Temple Garden Work"):
    m = re.search(r'<tw-passagedata[^>]*name="' + re.escape(nm) + r'"[^>]*>(.*?)</tw-passagedata>', raw, re.S)
    if not m:
        continue
    body = H.unescape(m.group(1))
    locs = re.findall(r"<</?set\s+\$location[^>]*>>", body)
    print("\n【%s】 %d 字符" % (nm, len(body)))
    if locs:
        for l in locs:
            print("   ", l)
    else:
        print("    无 $location 设置")
    if "裸" in body or "exposed" in body.lower():
        print("    ⚠ 含「裸」或 exposed")

print("\n" + "=" * 78)
print("【全局：哪些 passage 把 $location 设成 home】")
print("=" * 78)
cnt = 0
for m in re.finditer(r'<tw-passagedata[^>]*name="([^"]*)"[^>]*>(.*?)</tw-passagedata>', raw, re.S):
    body = H.unescape(m.group(2))
    if re.search(r"\$location\s+to\s+\"?home", body):
        print("  ", m.group(1))
        cnt += 1
        if cnt >= 30:
            print("  ...")
            break
print("  共 %d 个" % cnt)
