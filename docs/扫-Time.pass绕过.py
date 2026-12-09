# -*- coding: utf-8 -*-
r"""问题 7：扫全库所有「绕过 timemulti」的时间推进。

timemulti 只 patch 了 time-macros.js 里的 `Time.pass(time * multiplier)`。
任何直接调用 Time.pass(...) / Time.skip(...) 的地方都会绕过它。
"""
import base64
import html as H
import io
import json
import re
import zipfile
from collections import defaultdict

OURS = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
BASE = r"E:\TAML\_dol\apk\对照-基础版-无美化.apk"

PAT = re.compile(r"Time\.(pass|skip|advance|elapse)\s*\(")

print("=" * 80)
print("=== 1) index 里（我们 + 原版）直调 Time.pass 的地方 ===")
print("=" * 80)
for label, apk in (("原版", BASE), ("我们", OURS)):
    z = zipfile.ZipFile(apk)
    raw = z.read("assets/www/index.html").decode("utf-8", "replace")
    plain = H.unescape(raw)
    hits = list(PAT.finditer(plain))
    print("\n--- %s：%d 处 ---" % (label, len(hits)))
    # 按 passage 归类
    byp = defaultdict(int)
    for m in hits:
        # 往前找最近的 tw-passagedata
        before = plain[:m.start()]
        pm = list(re.finditer(r'<tw-passagedata[^>]*name="([^"]*)"', before))
        pname = pm[-1].group(1) if pm else "(脚本区)"
        byp[pname] += 1
    for p, c in sorted(byp.items(), key=lambda x: -x[1])[:20]:
        print("    %-52s %d" % (p[:50], c))

print("\n" + "=" * 80)
print("=== 2) 模组里直调 Time.pass 的地方 ===")
print("=" * 80)
z = zipfile.ZipFile(OURS)
raw = z.read("assets/www/index.html").decode("utf-8", "replace")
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
            if zz.getinfo(f).file_size > 4_000_000:
                continue
            t = zz.read(f).decode("utf-8", "replace")
        except Exception:
            continue
        hits = list(PAT.finditer(t))
        if hits:
            print("\n【%s】%s  ← %d 处" % (nm, f, len(hits)))
            for h in hits[:5]:
                seg = t[max(0, h.start() - 120):h.start() + 180].replace("\n", " ")
                print("     @%d: %s" % (h.start(), seg[:300]))
            if len(hits) > 5:
                print("     ...（还有 %d 处）" % (len(hits) - 5))

print("\n" + "=" * 80)
print("=== 3) 我们的联动补丁里的 Time.pass（要修） ===")
print("=" * 80)
core = open(r"E:\TAML\_dol\work\联动模组\系统联动补全\scripts\core.js", encoding="utf-8").read()
hits = list(PAT.finditer(core))
print("core.js: %d 处" % len(hits))
for h in hits:
    seg = core[max(0, h.start() - 150):h.start() + 200].replace("\n", " ")
    print("  @%d: %s" % (h.start(), seg[:350]))

# 联动补全的 twee
tw = open(r"E:\TAML\_dol\work\联动模组\系统联动补全\twee\text.twee", encoding="utf-8").read()
hits = list(PAT.finditer(tw))
print("\ntext.twee: %d 处" % len(hits))
for h in hits:
    seg = tw[max(0, h.start() - 150):h.start() + 200].replace("\n", " ")
    print("  @%d: %s" % (h.start(), seg[:350]))
