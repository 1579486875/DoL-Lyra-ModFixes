# -*- coding: utf-8 -*-
r"""问题 7：timemulti x0 后仍加时间 —— 查 timemulti 怎么拦截时间推进。"""
import base64
import io
import json
import re
import zipfile

OURS = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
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

    if nm != "timemulti":
        continue
    print("=" * 78)
    print("=== timemulti v%s 文件列表 ===" % bj.get("version"))
    print("=" * 78)
    for n in zz.namelist():
        info = zz.getinfo(n)
        print("  %-50s %8d" % (n, info.file_size))

    for f in zz.namelist():
        if not f.lower().endswith((".js", ".twee", ".tw")):
            continue
        t = zz.read(f).decode("utf-8", "replace")
        print("\n" + "=" * 78)
        print("--- %s（%d 字符）---" % (f, len(t)))
        print("=" * 78)

        # 找拦截点
        for kw in ("Time.pass", "passTime", "Time.skip", "skipTime", "speed", "multiplier",
                   "Engine.play", "passageinit", "passagedisplay", "prerender",
                   "define", "Macro.add", "Time.date", "hours"):
            hits = list(re.finditer(re.escape(kw), t))
            if hits:
                print("\n  [%s] %d 次" % (kw, len(hits)))
                for h in hits[:3]:
                    seg = t[max(0, h.start() - 150):h.start() + 300].replace("\n", " ")
                    print("     @%d: %s" % (h.start(), seg[:380]))
        break
    break
