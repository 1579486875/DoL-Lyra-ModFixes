# -*- coding: utf-8 -*-
r"""第 7-8 轮：向下兼容审计。

【第 7 轮】旧版本游戏环境
  DoL 各版本间 API 差异 —— 我们的补丁/汉化用了哪些「新版本才有的」东西？
  一旦有人拿老版本 DoL 套我们的汉化/mod 就会崩。

【第 8 轮】旧版本模组
  ModLoader 对旧格式模组的兼容性：
    · boot.json 字段（旧版模组可能没有 addonPlugin / replacePatch 等新字段）
    · 模组 schemaVersion
    · TweeReplacer 的 params 格式（list vs dict）
"""
import base64
import io
import json
import re
import zipfile
from collections import Counter, defaultdict

OURS = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
BASE = r"E:\TAML\_dol\apk\对照-基础版-无美化.apk"

z = zipfile.ZipFile(OURS)
raw = z.read("assets/www/index.html").decode("utf-8", "replace")
zb = zipfile.ZipFile(BASE)
rb = zb.read("assets/www/index.html").decode("utf-8", "replace")

print("=" * 76)
print("【第 7 轮】旧版本游戏环境兼容性")
print("=" * 76)

# 1) 版本号
m = re.search(r"window\.modVersion\s*=\s*[\"']([^\"']+)", raw) or re.search(r'"version"\s*:\s*"([\d.]+)"', raw)
print("\n1) 游戏版本标识")
for pat, label in [(r"Passage\.get\(\"Start\"\)", "Start"), (r"SugarCube", "SugarCube")]:
    pass
mv = re.search(r"modVersion\s*[:=]\s*[\"']([^\"']+)", raw)
print("   modVersion:", mv.group(1) if mv else "未找到")
sv = re.search(r"SugarCube[^\d]{0,20}(\d+\.\d+\.\d+)", raw)
print("   SugarCube:", sv.group(1) if sv else "未找到")

# 2) 我们独有的 API（原版没有的 JS 函数名）
print("\n2) 我们引入的 JS 函数 / 变量（原版没有）")
our_funcs = set(re.findall(r"function\s+([A-Za-z_$][\w$]{2,40})\s*\(", raw))
base_funcs = set(re.findall(r"function\s+([A-Za-z_$][\w$]{2,40})\s*\(", rb))
new_funcs = our_funcs - base_funcs
print("   我们独有 %d 个（原版 %d，我们 %d）" % (len(new_funcs), len(base_funcs), len(our_funcs)))
suspicious = [f for f in new_funcs if re.match(r"^(V|State|Story|setup|SugarCube|Engine|jQuery|window|document)\b", f)]
print("   其中像「引擎内置」的（可能版本不符会崩）: %d" % len(suspicious))
for s in sorted(suspicious)[:10]:
    print("     ", s)

# 3) 我们独有的宏名
print("\n3) 我们引入的宏（原版没有）")
our_macros = set(re.findall(r"Macro\.add\(\s*[\"']([^\"']+)", raw)) | set(re.findall(r"<<widget\s+\"([^\"]+)\"", raw))
base_macros = set(re.findall(r"Macro\.add\(\s*[\"']([^\"']+)", rb)) | set(re.findall(r"<<widget\s+\"([^\"]+)\"", rb))
new_macros = our_macros - base_macros
print("   我们独有 %d 个（原版 %d，我们 %d）" % (len(new_macros), len(base_macros), len(our_macros)))
# 这些宏会不会跟原版重名冲突？（同一个名字定义两次）
dup_macros = our_macros & base_macros
print("   与原版重名: %d（重名宏会被后定义的覆盖）" % len(dup_macros))

# 4) ES 语法版本（旧 WebView 不支持的新语法）
print("\n4) ES 语法风险（旧 Android WebView 可能不支持）")
es_checks = {
    "可选链 ?.": len(re.findall(r"\?\.[A-Za-z_$]", raw)),
    "空值合并 ??": len(re.findall(r"\?\?", raw)),
    "逻辑赋值 ||= &&= ??=": len(re.findall(r"\|\|=|&&=|\?\?=", raw)),
    "私有字段 #x": len(re.findall(r"this\.#\w+", raw)),
    "静态类字段 static x =": len(re.findall(r"static\s+\w+\s*=", raw)),
    "顶层 await": len(re.findall(r"(?<![.\w])await\s+", raw)),
    "BigInt 字面量 123n": len(re.findall(r"\b\d+n\b", raw)),
}
for k, v in es_checks.items():
    flag = "OK  " if v == 0 else "⚠  "
    print("   %s %-24s %d 处" % (flag, k, v))

# 5) 我们改过的 passage 里有没有依赖新原版才有的 widget
print("\n5) 我们新增/改写的关键 widget 依赖检查")
our_widgets = set(re.findall(r"<<widget\s+\"([^\"]+)\"", raw))
base_widgets = set(re.findall(r"<<widget\s+\"([^\"]+)\"", rb))
for w in sorted(our_widgets - base_widgets)[:15]:
    print("   新增 widget:", w)

print("\n" + "=" * 76)
print("【第 8 轮】旧版本模组兼容性（boot.json schema）")
print("=" * 76)

mz = re.search(r"window\.modDataValueZipList\s*=\s*\[(.*?)\];", raw, re.S)
mods = []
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
    mods.append((bj.get("name") or "?", bj))

print("\n  模组总数: %d" % len(mods))

# 统计 boot.json 字段使用情况
field_count = Counter()
for nm, bj in mods:
    for k in bj:
        field_count[k] += 1
print("\n  字段使用频率:")
for k, v in field_count.most_common(20):
    print("    %-26s %d/%d" % (k, v, len(mods)))

# schemaVersion
print("\n  schemaVersion 分布:")
svs = Counter(bj.get("schemaVersion") for nm, bj in mods)
for k, v in sorted(svs.items(), key=lambda x: str(x[0])):
    print("    %-10s %d 个" % (k, v))

# TweeReplacer params 格式（list vs dict）
print("\n  TweeReplacer params 格式（旧版 = list，新版可能 = dict）:")
fmts = Counter()
fmt_mods = defaultdict(list)
for nm, bj in mods:
    for p in (bj.get("addonPlugin") or []):
        if not isinstance(p, dict) or "TweeReplacer" not in (p.get("modName") or ""):
            continue
        params = p.get("params")
        t = type(params).__name__
        fmts[t] += 1
        fmt_mods[t].append(nm)
print("    ", dict(fmts))
for t, names in fmt_mods.items():
    if len(names) <= 6:
        print("     %s: %s" % (t, names))

# 缺 name / version 的模组（旧模组可能没有）
print("\n  缺关键字段的模组:")
missing_key = []
for nm, bj in mods:
    miss = [k for k in ("name", "version") if k not in bj]
    if miss:
        missing_key.append((nm, miss))
if missing_key:
    for nm, miss in missing_key[:10]:
        print("    %-40s 缺 %s" % (nm[:38], miss))
else:
    print("    无（全部都有 name + version）")

# 旧格式模组：无 boot.json 的（老 ModLoader 用 mod.json）
print("\n  旧格式检测（mod.json 而非 boot.json）:")
old_fmt = 0
for s in re.findall(r'"([A-Za-z0-9+/=\s]{200,})"', mz.group(1)):
    try:
        d = base64.b64decode(re.sub(r"\s+", "", s))
    except Exception:
        continue
    if d[:2] != b"PK":
        continue
    try:
        zz = zipfile.ZipFile(io.BytesIO(d))
        names = zz.namelist()
    except Exception:
        continue
    if "mod.json" in names and "boot.json" not in names:
        old_fmt += 1
print("    mod.json-only 的模组: %d 个" % old_fmt)
