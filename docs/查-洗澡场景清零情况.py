# -*- coding: utf-8 -*-
r"""列出所有「洗澡/清洗场景」里有没有 <<set $hygiene to 0>>。

判据：
  含 <<wash>> 或 <<waterwash>> 或名字像洗澡的 passage
  -> 检查有没有 <<set $hygiene to 0>>
"""
import html as H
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
    return ps


ps = load(APK)
pb = load(BASE)

CLEAN_RE = re.compile(r"<<set\s+\$hygiene\s+to\s+0>>")

rows = []
for n, body in ps.items():
    # 判断是否是「洗澡/清洁」场景
    has_wash = "<<wash>>" in body or "<<waterwash>>" in body
    name_hint = bool(re.search(r"(Shower|Bath|Wash)", n)) and not n.startswith("Widgets")
    if not (has_wash or name_hint):
        continue
    if n.startswith("Widgets") or n in ("Bathroom Brush",):
        continue
    cleaned = bool(CLEAN_RE.search(body))
    rows.append((n, has_wash, name_hint, cleaned, len(body)))

print("=== 洗澡/清洗类 passage 共 %d 个 ===\n" % len(rows))
print("%-42s %6s %6s %6s" % ("passage", "wash", "名字像", "清零"))
print("-" * 70)
clean_yes = []
clean_no = []
for n, hw, nh, cl, ln in sorted(rows):
    print("%-42s %6s %6s %6s" % (n[:40], "Y" if hw else "-", "Y" if nh else "-", "Y" if cl else "❌"))
    (clean_yes if cl else clean_no).append(n)

print("\n=== 有清零的: %d 个 ===" % len(clean_yes))
for n in clean_yes:
    print("  ", n)

print("\n=== 没有清零的: %d 个 ===" % len(clean_no))
for n in clean_no:
    body = ps[n]
    flag = []
    if "<<wash>>" in body:
        flag.append("wash")
    if "<<waterwash>>" in body:
        flag.append("waterwash")
    # 原版有没有这个 passage
    inbase = n in pb
    print("  %-44s [%s] %s" % (n, ",".join(flag) or "无宏", "原版有" if inbase else "★ 原版没有"))

# 重点：有 <<wash>> 但没清零的
print("\n\n=== ★ 重点：有 <<wash>> 但没清零的 ===")
for n in clean_no:
    body = ps[n]
    if "<<wash>>" in body:
        print("\n【%s】" % n)
        print("  " + body.replace("\n", " ")[:400])
