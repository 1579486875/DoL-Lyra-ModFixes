# -*- coding: utf-8 -*-
r"""修正版：翻译表检查（先 unescape，不带 setup. 前缀，与 R20_ALL_TABLES.py 一致）。

第 4-6 轮脚本里这一项写错了：
  错：直接搜原始转义形态 + `setup.X =` 前缀
  对：先 html.unescape，再搜 `X\s*=\s*(?:mk\()?\{`
"""
import html as H
import re
import zipfile

OURS = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
z = zipfile.ZipFile(OURS)
g = H.unescape(z.read("assets/www/index.html").decode("utf-8", "replace"))

TABLES = [
    "NPC_CN_TOOLNAME",
    "CAFE_FOOD_CN",
    "brothelshowType_CN",
    "NPCTypeList_cn_name",
    "_DESC",
    "DirectionCN",
]

print("=" * 74)
print("翻译表检查（修正版）")
print("=" * 74)

results = []
for name in TABLES:
    m = re.search(r"%s\s*=\s*(?:mk\()?\{(.*?)\}\)?" % re.escape(name), g, re.S)
    if not m:
        m = re.search(r'setup\.%s\s+to\s+"(.*?)"' % re.escape(name), g, re.S)
    if not m:
        results.append((name, False, "未找到", 0, 0))
        print("  FAIL %-24s 未找到" % name)
        continue
    body = m.group(1)
    pairs = re.findall(r'"([^"]+)"\s*:\s*"([^"]*)"', body)
    if not pairs:
        pairs = []
        for p in body.split("|"):
            if "," in p:
                k, v = p.split(",", 1)
                pairs.append((k.strip(), v.strip()))
    bad = [(k, v) for k, v in pairs if v and not re.search(r"[\u4e00-\u9fff]", v)]
    ok = len(pairs) > 0 and len(bad) == 0
    results.append((name, ok, "%d 条" % len(pairs), len(pairs), len(bad)))
    print("  %s %-24s %4d 条 | 纯英文 %d" % ("OK  " if ok else "FAIL", name, len(pairs), len(bad)))
    for k, v in bad[:8]:
        print("        %-22s -> %r" % (k, v))

# 赋值唯一性
print("\n" + "=" * 74)
print("赋值唯一性（模板 §5.20：同一个表不能被赋值两次）")
print("=" * 74)
for name in TABLES:
    n_assign = len(re.findall(r"(?<![\w.])(?:setup\.)?%s\s*=" % re.escape(name), g))
    ok = n_assign <= 1
    print("  %s %-24s %d 次" % ("OK  " if ok else "FAIL", name, n_assign))

print("\n" + "=" * 74)
fail = [r for r in results if not r[1]]
print("汇总：%d 张表，失败 %d 张" % (len(results), len(fail)))
if fail:
    for n, ok, d, a, b in fail:
        print("  FAIL %s  %s  纯英文 %d" % (n, d, b))
else:
    print("✅ 全部通过")
