# -*- coding: utf-8 -*-
r"""修问题 1：露出拓展模组的 mee_js.js 里 <small> 未闭合。

做法：
  1. 从 APK 的 modDataValueZipList 里取出「露出拓展-请别露出惊讶的表情好吗」的 base64
  2. 解 ZIP → 改 mee_js.js（补 </small>）
  3. 重新打 ZIP → base64
  4. 用新 base64 替换 index 里的旧串

安全检查：
  · 只改这一个模组，不动别的
  · 改前备份 index
  · 校验：新 ZIP 能正常解、mee_js.js 里 <small> 配平
"""
import base64
import io
import json
import os
import re
import shutil
import zipfile

INDEX = r"E:\TAML\_dol\work\index_modded6.html"
BAK = r"E:\TAML\_dol\work\index_modded6.html.bak-before-mee-small"
TARGET_MOD = "露出拓展-请别露出惊讶的表情好吗"

print("读取 index...")
raw_bytes = open(INDEX, "rb").read()
raw = raw_bytes.decode("utf-8")
print("  %d 字节 / %d 字符 / CRLF %d" % (len(raw_bytes), len(raw), raw.count("\r\n")))

# 备份
if not os.path.exists(BAK):
    shutil.copy2(INDEX, BAK)
    print("  已备份到 %s" % os.path.basename(BAK))

# 定位模组
mz = re.search(r"window\.modDataValueZipList\s*=\s*\[(.*?)\];", raw, re.S)
if not mz:
    print("❌ 找不到 modDataValueZipList")
    raise SystemExit(1)

arr_start, arr_end = mz.start(1), mz.end(1)
arr = mz.group(1)

# 逐个 base64 找目标
pattern = re.compile(r'"([A-Za-z0-9+/=\s]{200,})"')
found = None
for m in pattern.finditer(arr):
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
        found = (m, s, d, zz, bj)
        break

if not found:
    print("❌ 找不到模组「%s」" % TARGET_MOD)
    raise SystemExit(1)

m, s_old, d_old, zz_old, bj = found
print("\n找到模组：%s v%s" % (bj.get("name"), bj.get("version")))
print("  原 base64 长度: %d（ZIP %d 字节）" % (len(s_old), len(d_old)))

# 检查 mee_js.js
MEE_PATH = "js/mee_js.js"
t = zz_old.read(MEE_PATH).decode("utf-8", "replace")
n_open = t.count("<small")
n_close = t.count("</small>")
print("  <small> %d / </small> %d  %s" % (n_open, n_close, "✅配平" if n_open == n_close else "❌需修"))

if n_open == n_close:
    print("\n已经配平，无需修改")
    raise SystemExit(0)

# 精确定位到那段模板字符串
# 目标：`<small>使用英语仔细确认：...衣服不会共享！</span>` 之后补 `</small>`
OLD = "衣服不会共享！</span>"
NEW = "衣服不会共享！</span></small>"
if OLD not in t:
    print("❌ 找不到锚点「%s」" % OLD)
    # 打印上下文
    idx = t.find("<small>使用英语仔细确认")
    if idx >= 0:
        print("  实际内容：%r" % t[idx:idx + 400])
    raise SystemExit(1)

cnt = t.count(OLD)
print("\n锚点「%s」出现 %d 次" % (OLD, cnt))
t2 = t.replace(OLD, NEW, 1)
n_open2 = t2.count("<small")
n_close2 = t2.count("</small>")
print("  改后 <small> %d / </small> %d  %s" % (n_open2, n_close2, "✅配平" if n_open2 == n_close2 else "❌仍不配平"))

if n_open2 != n_close2:
    print("❌ 修改后仍不配平，停止")
    raise SystemExit(1)

# 重打 ZIP（保持原有文件顺序与压缩方式）
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, allowZip64=True) as zo:
    for info in zz_old.infolist():
        data = t2.encode("utf-8") if info.filename == MEE_PATH else zz_old.read(info.filename)
        zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
        zi.compress_type = info.compress_type
        zi.external_attr = info.external_attr
        zo.writestr(zi, data)

d_new = buf.getvalue()
print("\n新 ZIP: %d 字节（原 %d，差 %+d）" % (len(d_new), len(d_old), len(d_new) - len(d_old)))

# 校验新 ZIP
zz_new = zipfile.ZipFile(io.BytesIO(d_new))
assert zz_new.testzip() is None, "新 ZIP 损坏"
bj_new = json.loads(zz_new.read("boot.json").decode("utf-8-sig"))
assert bj_new.get("name") == TARGET_MOD, "模组名变了"
t_check = zz_new.read(MEE_PATH).decode("utf-8")
assert t_check.count("<small") == t_check.count("</small>"), "<small> 仍不配平"
assert "</small></small>" not in t_check, "重复补了 </small>"
print("  ✅ 新 ZIP 校验通过（能解、boot.json 正常、<small> 配平）")

# 生成新 base64（与原来同样的格式）
s_new = base64.b64encode(d_new).decode("ascii")
print("  新 base64 长度: %d" % len(s_new))

# 替换：只替换这一处
old_lit = '"' + s_old + '"'
new_lit = '"' + s_new + '"'
if old_lit not in raw:
    print("❌ 在 index 里找不到原 base64 字面量")
    raise SystemExit(1)
n_occ = raw.count(old_lit)
print("  原 base64 字面量在 index 里出现 %d 次" % n_occ)
if n_occ != 1:
    print("⚠ 出现次数不是 1，为安全起见停止")
    raise SystemExit(1)

raw2 = raw.replace(old_lit, new_lit, 1)
print("\n替换后 index: %d -> %d 字符（差 %+d）" % (len(raw), len(raw2), len(raw2) - len(raw)))
assert raw2.count("\r\n") == 0, "CRLF 不为 0"

open(INDEX, "wb").write(raw2.encode("utf-8"))
print("✅ 已写入 %s" % INDEX)
print("   CRLF: %d" % raw2.count("\r\n"))
