# -*- coding: utf-8 -*-
r"""查问题 2/3/4：
  2) 「将她的嘴从你的菊穴移开」不该出现（CombatActionsExt）
  3) 神殿宿舍/花园打扫不到最高等级
  4) 大小便时压力暴涨（BasicNeeds）
"""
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
print("【问题 2】「菊穴移开」选项的来源")
print("=" * 78)
# 搜所有模组的 js/twee
KEY_CN = "从你的菊穴移开"
KEY_EN = ["remove", "mouth", "anus"]
for nm, zz in mods.items():
    for f in zz.namelist():
        if not f.lower().endswith((".js", ".twee", ".tw")):
            continue
        try:
            if zz.getinfo(f).file_size > 4_000_000:
                continue
            t = zz.read(f).decode("utf-8", "replace")
        except Exception:
            continue
        if KEY_CN in t:
            print("\n【%s】%s" % (nm, f))
            for m in list(re.finditer(re.escape(KEY_CN), t))[:3]:
                seg = t[max(0, m.start() - 400):m.start() + 400]
                print("  @%d:" % m.start())
                print("    " + seg.replace("\n", " ")[:700])

# 也搜原版 index
print("\n--- 原版 index 里有没有 ---")
print("  出现 %d 次" % raw.count(KEY_CN))

print("\n" + "=" * 78)
print("【问题 3】神殿宿舍/花园的整洁度逻辑")
print("=" * 78)
for nm in ("Temple Quarters Clean", "Temple Garden Work", "Temple Garden"):
    m = re.search(r'<tw-passagedata[^>]*name="' + re.escape(nm) + r'"[^>]*>(.*?)</tw-passagedata>', raw, re.S)
    if not m:
        print("\n【%s】不存在" % nm)
        continue
    body = H.unescape(m.group(1))
    print("\n【%s】%d 字符" % (nm, len(body)))
    # 找整洁度相关
    for kw in ("clean", "Clean", "整洁", "tidy", "dirt", "mess"):
        for mm in list(re.finditer(kw, body))[:2]:
            seg = body[max(0, mm.start() - 200):mm.start() + 250].replace("\n", " ")
            print("  [%s] @%d: %s" % (kw, mm.start(), seg[:400]))

print("\n" + "=" * 78)
print("【问题 4】BasicNeeds 的厕所结算逻辑")
print("=" * 78)
if "BasicNeeds" in mods:
    zz = mods["BasicNeeds"]
    print("  BasicNeeds 文件:")
    for n in zz.namelist():
        if n.lower().endswith((".js", ".twee")):
            info = zz.getinfo(n)
            print("    %-40s %8d" % (n, info.file_size))
    # 找 bnSettleNow / bnMoodBoost
    for f in zz.namelist():
        if not f.lower().endswith((".js", ".twee")):
            continue
        try:
            t = zz.read(f).decode("utf-8", "replace")
        except Exception:
            continue
        for fn in ("bnSettleNow", "bnMoodBoost"):
            for mm in list(re.finditer(r"function\s+" + fn + r"|" + fn + r"\s*=", t))[:1]:
                start = mm.start()
                i = t.find("{", start)
                if i < 0:
                    continue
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
                print("\n--- %s @%s ---" % (fn, f))
                print(t[start:min(j + 1, start + 1200)])
