# -*- coding: utf-8 -*-
r"""在 release notes 的下载步骤后插入「关于文件名」说明。"""
P = r"E:\TAML\_dol\work\_release_notes.md"
lines = open(P, encoding="utf-8").read().split("\n")

# 找含下载步骤的行（用子串匹配，避开反引号引号转义问题）
KEY = "DoL-GNH-Integrated-2026.11.28.apk"
idx = -1
for i, ln in enumerate(lines):
    if KEY in ln and ("下载" in ln or ln.strip().startswith("1.")):
        idx = i
        break

print("找到行号:", (idx + 1) if idx >= 0 else "未找到")
if idx < 0:
    for i, ln in enumerate(lines):
        if KEY in ln:
            print("  候选 %d: %s" % (i + 1, ln.strip()[:80]))
    raise SystemExit(1)

INS = [
    "",
    "> **关于文件名**：GitHub Release 对中文文件名的支持不稳定（会被过滤成 `-GNH.-2026.11.28.apk`），",
    "> 因此附件使用英文名 `DoL-GNH-Integrated-2026.11.28.apk`，内容与本整合包完全一致。",
]

lines[idx:idx] = INS
text = "\n".join(lines)
open(P, "w", encoding="utf-8", newline="\n").write(text)

print("✅ 已插入 3 行说明")
print("   说明出现次数:", text.count("关于文件名"))
print("   文件名出现次数:", text.count(KEY))
print("   新长度:", len(text.encode("utf-8")), "字节")
