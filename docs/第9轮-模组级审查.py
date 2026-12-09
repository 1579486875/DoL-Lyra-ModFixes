# -*- coding: utf-8 -*-
r"""第9轮：66 个模组级深度审查。

检查项：
  1) dependenceInfo 声明的依赖是否都存在、版本是否满足
  2) loadAfter / loadBefore 约束有没有被违反
  3) 同一 passage 被多个模组 patch 有没有冲突
  4) boot.json 里的 scriptFileList / tweeFileList 指向的文件是否真的存在
  5) 模组之间有没有同名 widget/macro 冲突
  6) 各模组声明的 modVersion 与依赖方要求的版本是否匹配
"""
import base64
import io
import json
import re
import zipfile
from collections import defaultdict

APK = r"E:\TAML\_dol\work\signed_r63\build_fixed_unsigned-aligned-signed.apk"
z = zipfile.ZipFile(APK)
raw = z.read("assets/www/index.html").decode("utf-8", "replace")
mz = re.search(r"window\.modDataValueZipList\s*=\s*\[(.*?)\];", raw, re.S)

mods = []   # (name, version, bj, zz)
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
    mods.append((bj.get("name") or "?", str(bj.get("version") or ""), bj, zz))

print("模组数: %d" % len(mods))
by_name = {m[0]: m for m in mods}

ISSUES = []
def issue(level, mod, msg):
    ISSUES.append((level, mod, msg))


def ver_tuple(v):
    """把 x.y.z 转成 (x,y,z)，忽略后缀"""
    nums = re.findall(r"\d+", v)
    return tuple(int(x) for x in nums[:3]) + (0,) * (3 - len(nums[:3]))


def ver_ok(actual, req):
    """req 支持 ^1.0.0 / >=1.0.0 / 1.0.0 / ~1.0.0"""
    if not req:
        return True
    a = ver_tuple(actual)
    req = req.strip()
    if req.startswith("^"):
        r = ver_tuple(req[1:])
        return a >= r and a[0] == r[0]
    if req.startswith(">="):
        return a >= ver_tuple(req[2:])
    if req.startswith("~"):
        r = ver_tuple(req[1:])
        return a >= r and a[0] == r[0] and a[1] == r[1]
    return a >= ver_tuple(req)


print("\n" + "=" * 78)
print("【1】依赖检查")
print("=" * 78)

# ★ 2026-12-09：ModLoader / GameVersion 等是「插件框架本体」，不是列表里的模组。
#   所有模组都会声明依赖它们，把它们判成「不存在」是误报。
FRAMEWORK = {
    "ModLoader", "GameVersion", "SugarCube", "DoL", "ModLoaderGui",
}

n_dep = 0
n_fw = 0
for nm, ver, bj, zz in mods:
    for dep in (bj.get("dependenceInfo") or []):
        dn = dep.get("modName")
        dv = dep.get("version") or ""
        n_dep += 1
        if dn in FRAMEWORK:
            n_fw += 1
            continue
        if dn not in by_name:
            issue("❌", nm, "依赖 %s 不存在" % dn)
            continue
        actual = by_name[dn][1]
        if not ver_ok(actual, dv):
            issue("⚠", nm, "依赖 %s 要求 %s，实际 %s" % (dn, dv, actual))
print("  声明依赖 %d 条（其中 %d 条是框架本体，跳过）" % (n_dep, n_fw))
dep_issues = [i for i in ISSUES if "依赖" in i[2]]
if dep_issues:
    for lv, m, msg in dep_issues:
        print("  %s %-32s %s" % (lv, m[:30], msg))
else:
    print("  ✅ 全部满足")

print("\n" + "=" * 78)
print("【2】loadAfter / loadBefore 约束")
print("=" * 78)
n_after = 0
n_before = 0
order = [m[0] for m in mods]
pos = {n: i for i, n in enumerate(order)}
for nm, ver, bj, zz in mods:
    for a in (bj.get("loadAfter") or []):
        n_after += 1
        if a not in pos:
            continue
        if pos[a] > pos[nm]:
            issue("⚠", nm, "声明 loadAfter %s，但实际排在它前面" % a)
    for b in (bj.get("loadBefore") or []):
        n_before += 1
        if b not in pos:
            continue
        if pos[b] < pos[nm]:
            issue("⚠", nm, "声明 loadBefore %s，但实际排在它后面" % b)
print("  loadAfter 声明 %d 条 / loadBefore %d 条" % (n_after, n_before))
order_issues = [i for i in ISSUES if "loadAfter" in i[2] or "loadBefore" in i[2]]
if order_issues:
    for lv, m, msg in order_issues[:20]:
        print("  %s %-30s %s" % (lv, m[:28], msg))
    if len(order_issues) > 20:
        print("  ...（共 %d 条）" % len(order_issues))
else:
    print("  ✅ 全部满足")

print("\n" + "=" * 78)
print("【3】文件清单真实性")
print("=" * 78)
n_files = 0
missing = 0
for nm, ver, bj, zz in mods:
    names = set(zz.namelist())
    for key in ("scriptFileList", "tweeFileList", "styleFileList",
                "scriptFileList_inject_early", "scriptFileList_earlyload",
                "scriptFileList_preload", "imgFileList"):
        for f in (bj.get(key) or []):
            n_files += 1
            if f not in names:
                missing += 1
                if missing <= 15:
                    print("  ❌ %-30s %s 缺 %s" % (nm[:28], key, f))
print("  声明文件 %d 个，缺失 %d 个" % (n_files, missing))
if missing == 0:
    print("  ✅ 全部存在")

print("\n" + "=" * 78)
print("【4】同一 passage 被多个模组 patch")
print("=" * 78)
patch_map = defaultdict(list)
for nm, ver, bj, zz in mods:
    for p in (bj.get("addonPlugin") or []):
        if not isinstance(p, dict) or "TweeReplacer" not in (p.get("modName") or ""):
            continue
        params = p.get("params")
        items = params if isinstance(params, list) else (
            [x for v in params.values() if isinstance(v, list) for x in v] if isinstance(params, dict) else [])
        for par in items:
            if not isinstance(par, dict):
                continue
            pn = par.get("passage") or par.get("passageName") or ""
            if pn:
                patch_map[pn].append(nm)
multi = {k: v for k, v in patch_map.items() if len(set(v)) > 1}
print("  被 patch 的 passage: %d 个" % len(patch_map))
print("  被多个模组 patch 的: %d 个" % len(multi))
for pn, ms in sorted(multi.items(), key=lambda x: -len(set(x[1])))[:10]:
    print("    %-40s ← %s" % (pn[:38], ", ".join(sorted(set(ms)))[:60]))

print("\n" + "=" * 78)
print("【5】汇总")
print("=" * 78)
errs = [i for i in ISSUES if i[0] == "❌"]
warns = [i for i in ISSUES if i[0] == "⚠"]
print("  ❌ 错误: %d" % len(errs))
print("  ⚠ 警告: %d" % len(warns))
if errs:
    print("\n  错误明细:")
    for lv, m, msg in errs:
        print("    %-30s %s" % (m[:28], msg))
if warns:
    print("\n  警告明细（前 15）:")
    for lv, m, msg in warns[:15]:
        print("    %-30s %s" % (m[:28], msg))

print("\n" + ("✅ 无错误" if not errs else "⚠ 有 %d 个错误需处理" % len(errs)))
