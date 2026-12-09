# -*- coding: utf-8 -*-
r"""第 4-6 轮：翻译表 / 结构对照 / 模板 §5 事故台账防复发。

覆盖模板要求：
  §0.2  结构对照原版
  §3.x  翻译表只赋值一次
  §5.x  历史事故逐条防复发
"""
import base64
import io
import json
import re
import zipfile
from collections import Counter, defaultdict

OURS = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
BASE = r"E:\TAML\_dol\apk\对照-基础版-无美化.apk"

print("加载包...")
zo = zipfile.ZipFile(OURS)
ro = zo.read("assets/www/index.html").decode("utf-8", "replace")
zb = zipfile.ZipFile(BASE)
rb = zb.read("assets/www/index.html").decode("utf-8", "replace")


def passages(raw):
    d = {}
    for m in re.finditer(r'<tw-passagedata[^>]*name="([^"]*)"[^>]*>(.*?)</tw-passagedata>', raw, re.S):
        d[m.group(1)] = m.group(2)
    return d


po, pb = passages(ro), passages(rb)

results = []


def ck(code, name, ok, detail=""):
    results.append((code, name, ok, detail))
    print("  %s %-46s %s" % ("OK  " if ok else "FAIL", name, detail))


print("\n" + "=" * 78)
print("【第 4 轮】结构对照原版")
print("=" * 78)
ck("S1", "passage 数不为 0/个位数", len(po) > 15000, "%d" % len(po))
ck("S2", "widget 数不少于原版", ro.count("<<widget ") >= rb.count("<<widget "),
   "我们 %d / 原版 %d" % (ro.count("<<widget "), rb.count("<<widget ")))
ck("S3", "Template.add 数不少于原版", ro.count("Template.add") >= rb.count("Template.add"),
   "我们 %d / 原版 %d" % (ro.count("Template.add"), rb.count("Template.add")))
# 关键 passage 不能丢
key_passages = ["Start2", "Bedroom", "Bathroom", "Clothing Shop", "Temple Cloister Showers",
                "Orphanage Intro", "Forest Shop", "Social"]
missing = [n for n in key_passages if n not in po]
ck("S4", "关键 passage 齐全", len(missing) == 0, "缺 %s" % missing if missing else "8/8")

print("\n" + "=" * 78)
print("【第 5 轮】翻译表 / 变量赋值唯一性")
print("=" * 78)
# §5.20 setup.X_cn_name 被赋值两次
DUP_TARGETS = ["CafeFoodList_cn_name", "NPC_CN_TOOLNAME", "brothelshowType_CN",
               "NPCTypeList_cn_name", "DirectionCN"]
for t in DUP_TARGETS:
    n = len(re.findall(r"setup\.%s\s*=" % re.escape(t), ro))
    ck("T:" + t, "只赋值一次", n <= 1, "%d 次" % n)

# 各翻译表的条目数 + 纯英文探测
print("\n  --- 翻译表条目数 ---")
tables = {
    "NPC_CN_TOOLNAME": r"setup\.NPC_CN_TOOLNAME\s*=\s*\{(.*?)\};",
    "CafeFoodList_cn_name": r"setup\.CafeFoodList_cn_name\s*=\s*\{(.*?)\};",
    "brothelshowType_CN": r"setup\.brothelshowType_CN\s*=\s*\{(.*?)\};",
}
for name, pat in tables.items():
    m = re.search(pat, ro, re.S)
    if not m:
        ck("T:" + name, "存在", False, "未找到")
        continue
    body = m.group(1)
    entries = re.findall(r'"([^"]*)"\s*:\s*"([^"]*)"', body)
    pure_en = [k for k, v in entries if v and not re.search(r"[\u4e00-\u9fff]", v)]
    ck("T:" + name, "无纯英文值", len(pure_en) == 0, "%d 条 / 纯英文 %d" % (len(entries), len(pure_en)))

print("\n" + "=" * 78)
print("【第 6 轮】模板 §5 事故台账防复发")
print("=" * 78)
# §5.21 三重尖括号
n = len(re.findall(r"&gt;&gt;&gt;|(?<![<&])>>>(?![>])", ro))
ck("§5.21", "无三重尖括号", n == 0, "%d 处" % n)

# §5.24 裸尖括号（原始字节）
bare = sum(1 for b in po.values() if "<" in b or ">" in b)
ck("§5.24", "passage 正文无裸尖括号", bare == 0, "%d 个" % bare)

# §5.25 _x 当箭头参数
arrow = len(re.findall(r"\(\s*_\w+\s*=>", ro))
ck("§5.25", "无 _x 当箭头参数", arrow == 0, "%d 处" % arrow)

# §5.19 Template.add 名字无中文
tmpl = re.findall(r"Template\.add\(\s*[\"']([^\"']+)[\"']", ro)
cjk = [t for t in tmpl if re.search(r"[\u4e00-\u9fff]", t)]
ck("§5.19", "Template.add 名字无中文", len(cjk) == 0, "%d/%d" % (len(cjk), len(tmpl)))

# §5.27 显示值兼作逻辑值（抽样）
known = [("centaur", "半人马"), ("stallion", "种马"), ("meat", "肉"),
         ("harpy", "鹰身女妖"), ("Sydney", "悉尼"), ("the blood moon", "血月")]
bad = []
for en, cn in known:
    has_en = ('is "%s"' % en) in ro
    has_cn = ('is "%s"' % cn) in ro
    if has_cn and not has_en:
        bad.append((en, cn))
ck("§5.27", "显示值兼作逻辑值（抽样 6 项）", len(bad) == 0, "坏 %s" % bad if bad else "6/6")

# 遍历所有模组 patch，查 findRegex 以 [ 开头（§5.23）+ regexFlag 空串（§5.16）
mz = re.search(r"window\.modDataValueZipList\s*=\s*\[(.*?)\];", ro, re.S)
bad_re, empty_flag, total_patch, mods = [], 0, 0, 0
if mz:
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
        mods += 1
        nm = bj.get("name") or "?"
        for p in (bj.get("addonPlugin") or []):
            if not isinstance(p, dict) or "TweeReplacer" not in (p.get("modName") or ""):
                continue
            params = p.get("params")
            items = params if isinstance(params, list) else (
                [x for v in params.values() if isinstance(v, list) for x in v] if isinstance(params, dict) else [])
            for par in items:
                if not isinstance(par, dict):
                    continue
                total_patch += 1
                fr = par.get("findRegex")
                if isinstance(fr, str) and fr:
                    b2 = fr[1:] if fr.startswith("^") else fr
                    if b2.startswith("["):
                        bad_re.append((nm, par.get("passage") or par.get("passageName"), fr[:50]))
                if par.get("regexFlag") == "":
                    empty_flag += 1
        # 也查模组 twee 文件里的裸尖括号风险（§5.30 跨行字符串）
ck("§5.23", "findRegex 无以 [ 开头", len(bad_re) == 0, "%d 条 / %d patch" % (len(bad_re), total_patch))
ck("§5.16", "无 regexFlag 空字符串", empty_flag == 0, "%d 条" % empty_flag)
print("  （扫描模组 %d 个，TweeReplacer patch %d 条）" % (mods, total_patch))

# §5.1 双重转义：passage 里出现 &lt;&lt; 说明没被双重转义（正确）
esc = sum(1 for b in po.values() if "&lt;&lt;" in b)
ck("§5.1", "正文用转义形态（&lt;&lt;）", esc > 10000, "%d 个 passage" % esc)

# §5.29 npcrelationship 参数
n_cn_arg = len(re.findall(r"<<npcrelationship\s+\"?\$?[\u4e00-\u9fff]", ro))
ck("§5.29", "npcrelationship 无中文参数", n_cn_arg == 0, "%d 处" % n_cn_arg)

# §5.18 link 文本纯英文（抽样阈值）
eng_links = re.findall(r"\[\[([A-Za-z][A-Za-z '\-]{4,25})\|", ro)
top = Counter(eng_links).most_common(10)
ck("§5.18", "link 文本纯英文 < 50 处", len(eng_links) < 50, "%d 处" % len(eng_links))
if top:
    print("      最常见：")
    for t, c in top[:8]:
        print("        %-28s x%d" % (t, c))

print("\n" + "=" * 78)
fail = [r for r in results if not r[2]]
print("【汇总】检查 %d 项，失败 %d 项" % (len(results), len(fail)))
if fail:
    print("\n失败项：")
    for code, name, ok, detail in fail:
        print("  %s  %s  %s" % (code, name, detail))
else:
    print("✅ 全部通过")
