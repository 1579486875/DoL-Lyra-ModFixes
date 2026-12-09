# -*- coding: utf-8 -*-
r"""看 timemulti 的 boot.json（纯配置模组，靠 addonPlugin 实现）。"""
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
    if bj.get("name") != "timemulti":
        continue
    print("=== timemulti boot.json 全文 ===")
    print(json.dumps(bj, ensure_ascii=False, indent=2))
    break
