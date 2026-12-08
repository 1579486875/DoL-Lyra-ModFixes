# -*- coding: utf-8 -*-
r"""查 <<wash>> 宏的定义，看它是否还减少 $hygiene。"""
import base64
import html as H
import io
import json
import re
import zipfile

APK = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
BASE = r"E:\TAML\_dol\apk\对照-基础版-无美化.apk"


def load(apk):
    z = zipfile.ZipFile(apk)
    raw = z.read("assets/www/index.html").decode("utf-8", "replace")
    ps = {}
    for m in re.finditer(r'<tw-passagedata[^>]*name="([^"]*)"[^>]*>(.*?)</tw-passagedata>', raw, re.S):
        ps[m.group(1)] = H.unescape(m.group(2))
    return ps, raw, z


print("=== 1) 找 widget \"wash\" 定义（我们）===")
ps, raw, z = load(APK)
found_ours = []
for n, body in ps.items():
    for mm in re.finditer(r'<<widget\s+"wash"\s*>>', body):
        found_ours.append((n, body, mm.start()))
for n, body, pos in found_ours:
    print("\n--- 定义在 passage 【%s】 ---" % n)
    print(body[max(0, pos - 100):pos + 1200])

print("\n\n=== 2) 原版的呢 ===")
pb, rawb, zb = load(BASE)
found_base = []
for n, body in pb.items():
    for mm in re.finditer(r'<<widget\s+"wash"\s*>>', body):
        found_base.append((n, body, mm.start()))
for n, body, pos in found_base:
    print("\n--- 定义在 passage 【%s】 ---" % n)
    print(body[max(0, pos - 100):pos + 1200])

print("\n\n=== 3) JS 里的 wash 宏注册 ===")
for mm in list(re.finditer(r'DefineMacro\(\s*["\']wash["\']', raw))[:3]:
    print("\n@%d: %s" % (mm.start(), raw[max(0, mm.start() - 300):mm.start() + 1500]))

print("\n\n=== 4) 模组里的 wash 宏 ===")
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
        # widget wash 或 DefineMacro wash
        if re.search(r'<<widget\s+"wash"\s*>>', t) or re.search(r'DefineMacro\(\s*["\']wash["\']', t) or re.search(r'Macro\.add\(\s*["\']wash["\']', t):
            print("\n【%s】%s" % (nm, f.split("/")[-1]))
            for mm in re.finditer(r'(<<widget\s+"wash"\s*>>|DefineMacro\(\s*["\']wash["\']|Macro\.add\(\s*["\']wash["\'])', t):
                print("  @%d: %s" % (mm.start(), t[max(0, mm.start() - 150):mm.start() + 900].replace("\n", " ")[:1000]))
