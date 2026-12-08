# -*- coding: utf-8 -*-
r"""查 hygiene 的所有减少途径：water 宏、时间衰减、各洗澡场景的写法。"""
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
    return ps, raw


ps, raw = load(APK)
pb, rawb = load(BASE)

print("=== 1) 所有 <<set $hygiene to 0>> 的位置（我们）===")
cnt = 0
for n, body in ps.items():
    for mm in re.finditer(r"<<set\s+\$hygiene\s+to\s+0>>", body):
        print("  【%s】" % n)
        cnt += 1
print("  合计 %d 处" % cnt)

print("\n=== 2) 所有 hygiene 减少的写法（- 或 to 0）===")
for n, body in ps.items():
    for mm in re.finditer(r"<<set\s+\$hygiene\s+(-=?\s*\d+|to\s+0)>>", body):
        print("  【%s】%s" % (n, mm.group(0)))
    for mm in re.finditer(r"\$hygiene\s*-=\s*\d+", body):
        print("  【%s】%s" % (n, mm.group(0)))

print("\n=== 3) water 宏定义 ===")
for pn, body in ps.items():
    m = re.search(r'<<widget\s+"water"\s*>>', body)
    if m:
        start = m.start()
        nxt = body.find('<<widget "', start + 10)
        end = nxt if nxt > 0 else start + 3000
        print("  定义在 【%s】" % pn)
        print(body[start:end])
        break
else:
    print("  没有 water widget")

print("\n=== 4) hygiene 的时间衰减（JS）===")
for mm in list(re.finditer(r"hygiene", raw))[:200]:
    seg = raw[max(0, mm.start() - 250):mm.start() + 250]
    if re.search(r"(hygiene\s*[-+]=|hygiene\s*=\s*Math|Math\.max\(0,\s*V\.hygiene|timePass|perHour|perMin)", seg):
        print("  @%d: %s" % (mm.start(), seg.replace("\n", " ")[:400]))
        print()

print("\n=== 5) 各洗澡场景的 hygiene 写法对照 ===")
scenarios = [n for n in ps if re.search(r"(Shower|Bath|Wash)", n) and not n.startswith("Widgets")]
for n in sorted(scenarios):
    body = ps.get(n, "")
    if "hygiene" in body:
        for mm in re.finditer(r"<<set\s+\$hygiene[^>]*>>", body):
            print("  【%s】%s" % (n, mm.group(0)))
