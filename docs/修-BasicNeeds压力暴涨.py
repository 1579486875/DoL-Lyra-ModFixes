# -*- coding: utf-8 -*-
r"""问题 4：BasicNeeds 的 applyStrain 在 hours 很大时一次灌入几千压力。

现象：玩家「上厕所出来压力从 15 变到 70」。
根因：settle() 的 hours 上限是 168（一周）。若某次结算积压了 30+ 小时，
      applyStrain 里 `if (bn.bowels >= MAX) stress += 150 * hours;` 一次加 4500+，
      再加上小便高值 / 身上发臭 / 心情，合计能到 5000+（= 显示 50%+）。

修法（**最小侵入，只限速压力/疼痛，不动饥饿/口渴/膀胱增长**）：
  在 applyStrain 开头加一个 `strainHours = Math.min(hours, 1)`，
  所有 stress/pain 的累加都用 strainHours，其余（tiredness 等）保持 hours。

这样：
  · 正常游玩（hours ≈ 0.05~1）：完全不变
  · 睡 8 小时（hours=8）：压力最多按 1 小时算（睡觉本来也不该涨压力）
  · 积压 30 小时：压力最多 +150 而不是 +4500
"""
import base64
import io
import json
import os
import re
import shutil
import zipfile

INDEX = r"E:\TAML\_dol\work\index_modded6.html"
BAK = r"E:\TAML\_dol\work\index_modded6.html.bak-before-bn-strain"
TARGET_MOD = "BasicNeeds"
TARGET_FILE = "scripts/Ban-needs.js"

print("读取 index...")
raw = open(INDEX, "rb").read().decode("utf-8")
print("  %d 字符 / CRLF %d" % (len(raw), raw.count("\r\n")))

if not os.path.exists(BAK):
    shutil.copy2(INDEX, BAK)
    print("  已备份")

mz = re.search(r"window\.modDataValueZipList\s*=\s*\[(.*?)\];", raw, re.S)
arr = mz.group(1)

found = None
for m in re.finditer(r'"([A-Za-z0-9+/=\s]{200,})"', arr):
    s = m.group(1)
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
    if bj.get("name") == TARGET_MOD:
        found = (s, d, zz, bj)
        break

if not found:
    print("❌ 找不到模组 %s" % TARGET_MOD)
    raise SystemExit(1)

s_old, d_old, zz_old, bj = found
print("\n找到 %s v%s（ZIP %d 字节）" % (bj.get("name"), bj.get("version"), len(d_old)))

t = zz_old.read(TARGET_FILE).decode("utf-8")
print("  %s: %d 字符" % (TARGET_FILE, len(t)))

# 找 applyStrain
mfun = re.search(r"function applyStrain\(hours\)\s*\{", t)
if not mfun:
    print("❌ 找不到 function applyStrain(hours)")
    raise SystemExit(1)
print("  applyStrain 起始位置: %d" % mfun.start())

# 检查是否已经改过
if "strainHours" in t:
    print("\n⚠ 已经含 strainHours（改过了），跳过")
    raise SystemExit(0)

# 在 applyStrain 函数体开头插入限速
# 原代码：
#   function applyStrain(hours) {
#       const bn = V.BasicNeeds;
#       let tired = 0;
MARK = "function applyStrain(hours) {"
i = t.find(MARK)
# 找函数体第一个 `{` 后
j = t.find("{", i) + 1
INS = (
    "\n    /* ★ 联动修正 2026-12-09：压力/疼痛按「每小时最多算 1 小时」限速。\n"
    "     * 原版 settle() 的 hours 上限是 168（一周），积压几十小时时会一次性灌入\n"
    "     * stress += 150 * hours（=4500+），玩家表现为「上个厕所出来压力从 15 跳到 70」。\n"
    "     * 这里只对 strain（压力/疼痛）限速，饥饿/口渴/膀胱的增长仍按真实 hours。 */\n"
    "    const strainHours = Math.min(hours, 1);\n"
)
t2 = t[:j] + INS + t[j:]

# 只替换 applyStrain 函数体内的 stress/pain 累加表达式里的 hours
# 定位函数范围
start = i
k = t2.find("{", start)
depth = 0
end = k
while end < len(t2):
    if t2[end] == "{":
        depth += 1
    elif t2[end] == "}":
        depth -= 1
        if depth == 0:
            break
    end += 1
func = t2[start:end + 1]
func2 = func
# 把 `* hours` 换成 `* strainHours`，但只针对 stress += 与 pain += 那几行
lines = func2.split("\n")
out = []
n_changed = 0
for ln in lines:
    if re.search(r"(stress|pain)\s*\+=", ln) and "* hours" in ln:
        ln2 = ln.replace("* hours", "* strainHours")
        if ln2 != ln:
            n_changed += 1
        out.append(ln2)
    else:
        out.append(ln)
func2 = "\n".join(out)
t2 = t2[:start] + func2 + t2[end + 1:]

print("\n替换了 %d 行（stress/pain 里的 * hours -> * strainHours）" % n_changed)
if n_changed == 0:
    print("❌ 没替换到任何行，停止")
    raise SystemExit(1)

# 校验：显示改动
print("\n--- 改动预览 ---")
for ln in func2.split("\n"):
    if "strainHours" in ln:
        print("  " + ln.strip()[:150])

# 重打 ZIP
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, allowZip64=True) as zo:
    for info in zz_old.infolist():
        data = t2.encode("utf-8") if info.filename == TARGET_FILE else zz_old.read(info.filename)
        zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
        zi.compress_type = info.compress_type
        zi.external_attr = info.external_attr
        zo.writestr(zi, data)

d_new = buf.getvalue()
print("\n新 ZIP: %d 字节（原 %d，差 %+d）" % (len(d_new), len(d_old), len(d_new) - len(d_old)))

zz_new = zipfile.ZipFile(io.BytesIO(d_new))
assert zz_new.testzip() is None
assert "strainHours" in zz_new.read(TARGET_FILE).decode("utf-8")
print("  ✅ 新 ZIP 校验通过")

s_new = base64.b64encode(d_new).decode("ascii")
old_lit = '"' + s_old + '"'
new_lit = '"' + s_new + '"'
if raw.count(old_lit) != 1:
    print("❌ base64 字面量出现 %d 次，停止" % raw.count(old_lit))
    raise SystemExit(1)

raw2 = raw.replace(old_lit, new_lit, 1)
assert raw2.count("\r\n") == 0
open(INDEX, "wb").write(raw2.encode("utf-8"))
print("\n✅ 已写入 index")
print("   %d -> %d 字符（差 %+d）" % (len(raw), len(raw2), len(raw2) - len(raw)))
print("   CRLF: %d" % raw2.count("\r\n"))
