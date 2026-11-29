# -*- coding: utf-8 -*-
r"""给 AGENTS.md 补 GitHub Release 相关规则。"""
P = r"E:\TAML\AGENTS.md"
t = open(P, encoding="utf-8-sig").read()

ANCHOR = "- 工作目录：`E:\\TAML\\_dol\\work\\`（脚本 + 索引 + 数据）"

NEW = """- **★★★ GitHub Release 不能用中文文件名**（2026-11-29 实测）：
  `gh release create --asset "欲都孤儿-...apk"` 会把中文全部过滤掉，
  实际上传成 `-GNH.-2026.11.28.apk`（`gh` CLI 对非 ASCII 文件名的处理缺陷）。
  - **附件一律用英文名**：`DoL-GNH-Integrated-YYYY.MM.DD.apk`
  - Release **标题**和**说明**可以正常用中文
  - 说明里若要引用文件名，必须写**实际上传的英文名**，否则用户找不到
  - **上传后必须验证**：`gh release view <tag> --json assets --jq '.assets[].name'`
- **★★★ `repos\\` 目录是 git 仓库，清理时不要删**（2026-11-29 事故）：
  某次整理把 `E:\\TAML\\_dol\\repos\\` 整个删掉了（不在回收站，是永久删除）。
  虽然从 GitHub 重新 clone 能完整恢复（841 文件、历史齐全），但每次都要重连。
  - **恢复命令**：`git clone https://github.com/1579486875/DoL-Lyra-ModFixes.git E:\\TAML\\_dol\\repos\\DoL-Lyra-ModFixes`
- **发布 Release 的标准流程**：
  1. 确认交付包 SHA256 与本地一致
  2. 复制一份英文名的副本：`DoL-GNH-Integrated-YYYY.MM.DD.apk`
  3. `git tag -a v0.5.12.13-YYYY.MM.DD -m "..."` + `git push origin <tag>`
  4. `gh release create <tag> <英文名apk> --title "..." --notes-file <notes.md>`
  5. 验证：`isDraft=false`、`asset.name` 是英文、`asset.size` 与本地一致
  6. 测下载链接：`[System.Net.HttpWebRequest]` 带 `AddRange(0, 1048575)`，前 4 字节应为 `50 4B 03 04`
"""

if ANCHOR not in t:
    print("❌ 未找到锚点")
    raise SystemExit(1)

t2 = t.replace(ANCHOR, NEW + ANCHOR, 1)
open(P, "w", encoding="utf-8", newline="\n").write(t2)

print("✅ AGENTS.md 已更新")
print("   长度 %d -> %d 字节" % (len(t), len(t2)))
for k in ("GitHub Release 不能用中文文件名", "repos\\ 目录是 git 仓库", "发布 Release 的标准流程"):
    print("   %-32s %s" % (k, "OK" if k in t2 else "MISSING"))
