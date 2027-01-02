# -*- coding: utf-8 -*-
"""lint_math.py — verify_ch 轻量版（不跑浏览器，纯文本检查）
检查：(1) math-inline 定界符配对 (2) CR=0 (3) bare < (4) title 位置
用法：python tools/lint_math.py <file1.html> [file2.html ...]
"""
import re, sys, collections

def check(path):
    t = open(path, encoding="utf-8").read()
    issues = []
    # 1. CR
    if "\r" in t:
        issues.append("含 CR")
    # 2. title 位置
    ti = t.find("<title>")
    if ti < 0 or ti > 500:
        issues.append("title 缺失或位置 >500")
    # 3. math-inline 定界符配对
    for m in re.finditer(r'<span class="math-inline">([^<]*)</span>', t):
        b = m.group(1)
        o, c = b.count("\\("), b.count("\\)")
        if o > 0 or c > 0:  # 定界符应只在两端
            issues.append("math-inline 内含定界符: %s" % b[:50])
        if re.search(r"[^\\]<[a-z]", b):
            issues.append("math-inline 裸 <: %s" % b[:50])
    # 4. math-display 检查
    for m in re.finditer(r'<span class="math-display">\[([^<]*)\]</span>', t):
        b = m.group(1)
        if b.count("\\(") > 0 or b.count("\\)") > 0:
            issues.append("math-display 混用行内定界符: %s" % b[:50])
    # 5. 重复 id
    ids = re.findall(r'\bid="([^"]+)"', t)
    # 剥 script/style
    t_clean = re.sub(r"<script[\s\S]*?</script>", "", t)
    t_clean = re.sub(r"<style[\s\S]*?</style>", "", t_clean)
    ids = re.findall(r'\bid="([^"]+)"', t_clean)
    dup = [k for k, v in collections.Counter(ids).items() if v > 1]
    if dup:
        issues.append("重复 id: %s" % dup[:6])
    return issues

def main():
    files = sys.argv[1:]
    if not files:
        print("usage: python lint_math.py <file> [file ...]")
        return 1
    total_issues = 0
    for f in files:
        issues = check(f)
        name = f.replace("\\", "/").split("/")[-1]
        print("%s: %s" % (name, "PASS" if not issues else "FAIL"))
        for i in issues:
            print("  -", i)
        total_issues += len(issues)
    return 1 if total_issues else 0

if __name__ == "__main__":
    sys.exit(main())
