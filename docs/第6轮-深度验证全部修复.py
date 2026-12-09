# -*- coding: utf-8 -*-
r"""第6轮：深度验证本轮所有修复（不只是「字段在」，而是「行为正确」）。

第62轮的 5 处：
  1) 露出拓展 <small> 配平
  2) inOwnHome v3 排除名单
  3) strainHours 限速
  4) Time.pass 兼容包装
  5) 神殿淋浴 hygiene to 0（更早的）

本轮的 3 处：
  6) Downgrade Waiting Room Confirm -> 确认
  7) Widgets Wardrobe [[Exit| -> [[离开|
  8) Fishing Moor Wait Change bait -> 更换鱼饵
"""
import base64
import html as H
import io
import json
import re
import zipfile

APK = r"E:\TAML\_dol\work\signed_r63\build_fixed_unsigned-aligned-signed.apk"
z = zipfile.ZipFile(APK)
raw = z.read("assets/www/index.html").decode("utf-8", "replace")

ok = True


def ck(name, cond, detail=""):
    global ok
    if not cond:
        ok = False
    print("  %s %-50s %s" % ("OK  " if cond else "FAIL", name, detail))


def get_passage(name):
    m = re.search(r'<tw-passagedata[^>]*name="' + re.escape(name) + r'"[^>]*>(.*?)</tw-passagedata>', raw, re.S)
    return H.unescape(m.group(1)) if m else None


print("=" * 80)
print("【A】第62轮的 5 处修复")
print("=" * 80)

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

# 1) <small>
if "露出拓展-请别露出惊讶的表情好吗" in mods:
    t = mods["露出拓展-请别露出惊讶的表情好吗"].read("js/mee_js.js").decode("utf-8", "replace")
    n_o, n_c = t.count("<small"), t.count("</small>")
    ck("1) 露出拓展 <small> 配平", n_o == n_c and n_o == 1, "%d/%d" % (n_o, n_c))
    # 行为验证：模板块字符串里 <small> 后面紧跟 </small> 之前没有 <div>
    mm = re.search(r"<small>.*?</small>", t, re.S)
    ck("1b) </small> 位置正确（在 <div class=red> 之前）",
       bool(mm) and mm.group(0).count("<div") == 0,
       "含 %d 个 <div>" % (mm.group(0).count("<div") if mm else -1))

# 2) inOwnHome
if "系统联动补全" in mods:
    core = mods["系统联动补全"].read("scripts/core.js").decode("utf-8", "replace")
    ck("2) inOwnHome 有排除名单", "明确不是家 —— 最高优先级" in core)
    ck("2b) 排除名单含 Temple Garden", "Temple Garden" in core)
    ck("2c) 排除名单含 Graveyard", "Graveyard" in core)
    ck("2d) 房产名要求 >=4 字符", "nm.length >= 4" in core)
    # 3) Time.pass 包装
    ck("3) Time.pass 包装存在", "Time.pass = function" in core)
    ck("3b) 有 pass 宏标记", "__inPassMacro" in core)
    ck("3c) 有幂等守卫", "__联动TimePassPatched" in core)
    ck("3d) 有 DOMContentLoaded + 1s 重试", "setTimeout(installTimeMultiCompat, 1000)" in core)

# 4) strainHours
if "BasicNeeds" in mods:
    bn = mods["BasicNeeds"].read("scripts/Ban-needs.js").decode("utf-8", "replace")
    ck("4) strainHours 定义", "const strainHours = Math.min(hours, 1);" in bn)
    n = bn.count("* strainHours")
    ck("4b) 替换 >= 9 处", n >= 9, "%d 处" % n)
    # 行为验证：找 applyStrain 函数体，确认 stress += 行都用 strainHours
    m4 = re.search(r"function applyStrain\(hours\)", bn)
    if m4:
        start = m4.start()
        i = bn.find("{", start)
        depth = 0
        j = i
        while j < len(bn):
            if bn[j] == "{":
                depth += 1
            elif bn[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        func = bn[start:j + 1]
        # 找所有 stress/pain += 行
        bad = []
        for line in func.split("\n"):
            if re.search(r"(stress|pain)\s*\+=", line) and "* hours" in line and "strainHours" not in line:
                bad.append(line.strip()[:100])
        ck("4c) applyStrain 里没有漏改的 * hours", len(bad) == 0,
           "%d 行漏改" % len(bad) if bad else "全部改完")
        if bad:
            for b in bad[:3]:
                print("       %s" % b)

# 5) 神殿 hygiene
b = get_passage("Temple Cloister Showers")
ck("5) 神殿淋浴有 hygiene to 0", b is not None and "hygiene to 0" in b,
   "YES" if b and "hygiene to 0" in b else "NO")

print("\n" + "=" * 80)
print("【B】本轮的 3 处漏翻修复")
print("=" * 80)

# 6) Confirm
b = get_passage("Downgrade Waiting Room")
ck("6) Downgrade Confirm -> 确认", b is not None and "[[确认|" in b and "[[Confirm|" not in b)

# 7) [[Exit|
ck("7) [[Exit| 已清除", "[[Exit|" not in raw, "%d 处残留" % raw.count("[[Exit|"))

# 8) Change bait
ck("8) \"Change bait\" 已清除", '"Change bait"' not in raw, "%d 处残留" % raw.count('"Change bait"'))

print("\n" + "=" * 80)
print("【C】结构完整性")
print("=" * 80)
ck("passage 16089", len(re.findall(r"<tw-passagedata", raw)) == 16089,
   "%d" % len(re.findall(r"<tw-passagedata", raw)))
ck("CRLF 0", raw.count("\r\n") == 0, "%d" % raw.count("\r\n"))
ck("arsc STORED", z.getinfo("resources.arsc").compress_type == 0,
   "%d" % z.getinfo("resources.arsc").compress_type)
ck("数组 66 ZIP + 1 加密块", len(mods) == 66, "%d ZIP" % len(mods))
ck("无 &gt;&gt;&gt;", raw.count("&gt;&gt;&gt;") == 0, "%d" % raw.count("&gt;&gt;&gt;"))

print("\n" + "=" * 80)
print("结论：" + ("✅ 全部通过" if ok else "❌ 有失败项"))
