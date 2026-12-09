# -*- coding: utf-8 -*-
r"""深查问题 2/3/4 的具体实现。"""
import base64
import html as H
import io
import json
import re
import zipfile

OURS = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
z = zipfile.ZipFile(OURS)
raw = z.read("assets/www/index.html").decode("utf-8", "replace")
mz = re.search(r"window\.modDataValueZipList\s*=\s*\[(.*?)\];", raw, re.S)
mods = {}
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
    mods[bj.get("name")] = zz

print("=" * 78)
print("【问题 3】Temple Garden Work —— 打扫加多少")
print("=" * 78)
m = re.search(r'<tw-passagedata[^>]*name="Temple Garden Work"[^>]*>(.*?)</tw-passagedata>', raw, re.S)
if m:
    body = H.unescape(m.group(1))
    # 找 $temple_garden 的赋值
    for mm in re.finditer(r"<<set\s+\$temple_garden[^>]*>>", body):
        print("  ", mm.group(0))
    print("\n  --- 完整内容 ---")
    print(body[:3000])

print("\n" + "=" * 78)
print("【问题 3】Temple Quarters Clean —— 宿舍打扫")
print("=" * 78)
m = re.search(r'<tw-passagedata[^>]*name="Temple Quarters Clean"[^>]*>(.*?)</tw-passagedata>', raw, re.S)
if m:
    body = H.unescape(m.group(1))
    for mm in re.finditer(r"<<set\s+\$temple[^>]*>>", body):
        print("  ", mm.group(0))
    print("\n  --- 前 2000 字符 ---")
    print(body[:2000])

print("\n" + "=" * 78)
print("【问题 4】BasicNeeds settle() 实现")
print("=" * 78)
if "BasicNeeds" in mods:
    t = mods["BasicNeeds"].read("scripts/Ban-needs.js").decode("utf-8", "replace")
    # 找 settle
    for mm in re.finditer(r"(?:function\s+settle|settle\s*=\s*function|const\s+settle)", t):
        start = mm.start()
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
        print("\n--- settle @%d ---" % start)
        print(t[start:min(j + 1, start + 2500)])
        break
    # 找 stress 相关
    print("\n--- Ban-needs.js 里所有 stress 相关 ---")
    for mm in list(re.finditer(r"stress", t))[:15]:
        seg = t[max(0, mm.start() - 120):mm.start() + 180].replace("\n", " ")
        print("  @%d: %s" % (mm.start(), seg[:280]))

print("\n" + "=" * 78)
print("【问题 2】CombatActionsExt 文件列表 + 移除接触相关")
print("=" * 78)
if "CombatActionsExt" in mods:
    zz = mods["CombatActionsExt"]
    for n in zz.namelist():
        info = zz.getinfo(n)
        print("  %-50s %8d" % (n, info.file_size))
    for f in zz.namelist():
        if not f.lower().endswith((".js", ".twee")):
            continue
        try:
            t2 = zz.read(f).decode("utf-8", "replace")
        except Exception:
            continue
        # 找「移除」相关
        for kw in ("remove", "移除", "移开", "anus", "mouth"):
            hits = list(re.finditer(kw, t2))
            if hits:
                print("\n  [%s] %s: %d 次" % (kw, f, len(hits)))
                for h in hits[:2]:
                    seg = t2[max(0, h.start() - 200):h.start() + 300].replace("\n", " ")
                    print("     %s" % seg[:420])
else:
    print("  模组不存在")
