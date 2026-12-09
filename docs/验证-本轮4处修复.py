# -*- coding: utf-8 -*-
r"""验证本轮 4 处修复是否都在最终包里。"""
import base64
import io
import json
import re
import zipfile

APK = r"E:\TAML\_dol\work\signed_fix\build_fixed_unsigned-aligned-signed.apk"
z = zipfile.ZipFile(APK)
raw = z.read("assets/www/index.html").decode("utf-8", "replace")

ok = True


def ck(name, cond, detail=""):
    global ok
    if not cond:
        ok = False
    print("  %s %-44s %s" % ("OK  " if cond else "FAIL", name, detail))


print("=" * 76)
print("验证本轮 4 处修复")
print("=" * 76)

# 1) 露出拓展的 <small>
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

if "露出拓展-请别露出惊讶的表情好吗" in mods:
    t = mods["露出拓展-请别露出惊讶的表情好吗"].read("js/mee_js.js").decode("utf-8", "replace")
    ck("露出拓展 <small> 配平", t.count("<small") == t.count("</small>"),
       "%d/%d" % (t.count("<small"), t.count("</small>")))
else:
    ck("露出拓展 存在", False, "找不到模组")

# 2) core.js 的 inOwnHome v3 + Time.pass 兼容
if "系统联动补全" in mods:
    core = mods["系统联动补全"].read("scripts/core.js").decode("utf-8", "replace")
    ck("core.js inOwnHome v3 排除名单", "明确不是家 —— 最高优先级" in core or "Temple Garden|Temple Cloister" in core,
       "%d 字符" % len(core))
    ck("core.js Time.pass 兼容", "__联动TimePassPatched" in core, "YES" if "__联动TimePassPatched" in core else "NO")
    ck("core.js 有 strainHours 无关（这是 BasicNeeds 的）", True, "-")
else:
    ck("系统联动补全 存在", False, "找不到")

# 3) BasicNeeds 的 strainHours
if "BasicNeeds" in mods:
    bn = mods["BasicNeeds"].read("scripts/Ban-needs.js").decode("utf-8", "replace")
    ck("BasicNeeds strainHours 限速", "const strainHours = Math.min(hours, 1);" in bn,
       "YES" if "const strainHours" in bn else "NO")
    # 统计替换了几处
    n = bn.count("* strainHours")
    ck("BasicNeeds 替换行数 >= 9", n >= 9, "%d 处" % n)
else:
    ck("BasicNeeds 存在", False, "找不到")

# 4) 结构完整性
ck("数组条目 67", len(re.findall(r'"[A-Za-z0-9+/=\s]{200,}"', mz.group(1))) >= 66,
   "%d 个 base64 串" % len(re.findall(r'"[A-Za-z0-9+/=\s]{200,}"', mz.group(1))))
ck("passage 数 16089", len(re.findall(r"<tw-passagedata", raw)) == 16089,
   "%d" % len(re.findall(r"<tw-passagedata", raw)))
ck("CRLF = 0", raw.count("\r\n") == 0, "%d" % raw.count("\r\n"))
ck("arsc STORED", z.getinfo("resources.arsc").compress_type == 0,
   "%d" % z.getinfo("resources.arsc").compress_type)
ck("无多余尖括号", len(re.findall(r"--&gt;&gt;&gt;", raw)) == 0,
   "%d 处" % len(re.findall(r"--&gt;&gt;&gt;", raw)))

print("\n" + "=" * 76)
print("结论：" + ("✅ 全部通过" if ok else "❌ 有失败项"))
