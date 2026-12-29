# -*- coding: utf-8 -*-
# spec_lint.py v2 — 构建期规范检查（平衡 div 扫描版）
# 用法: python spec_lint.py <chapter.html>
import re, sys, collections

def find_balanced_div(text, start):
    """从 start（'<div' 位置）扫描到配平的 </div>，返回 (body_start, end) 或 None。"""
    depth = 0
    i = start
    pat = re.compile(r'<div\b|</div>')
    for m in pat.finditer(text, start):
        if m.group(0) == '<div':
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                return (start, m.end())
    return None

def lint(path):
    t = open(path, encoding='utf-8').read()
    # strip comments for structural scanning (lint-bridge comments contain literal tags)
    t = re.sub(r'<!--[\s\S]*?-->', '', t)
    issues = []
    # 1. SIM 必须配 sim-note 三要素（平衡 div 扫描）
    for m in re.finditer(r'<div class="sim-lab[^"]*"[^>]*data-sim="([^"]+)"[^>]*>', t):
        name = m.group(1)
        span = find_balanced_div(t, m.start())
        if not span:
            issues.append('SIM [%s] div 不配平' % name)
            continue
        body = t[span[0]:span[1]]
        note = re.search(r'class="sim-note"([\s\S]{0,1200}?)(?=<div|</div>|$)', body)
        if not note:
            issues.append('SIM [%s] 缺 sim-note（看什么/为什么/与公式如何对应）' % name)
        else:
            nt = note.group(1)
            for kw in ('看什么', '为什么', '公式'):
                if kw not in nt:
                    issues.append('SIM [%s] sim-note 缺「%s」' % (name, kw))
    # data-sim 属性存在但无 class（防止漏检）
    for m in re.finditer(r'data-sim="([^"]+)"', t):
        seg = t[max(0, m.start()-120):m.start()]
        if 'sim-lab' not in seg:
            issues.append('data-sim="%s" 所在元素缺 sim-lab 类' % m.group(1))
    # 2. 组件数量底线
    quiz = len(re.findall(r'quiz-mini', t))
    if quiz < 8 and '期末复习' not in path:
        issues.append('quiz-mini 少于 8（当前 %d）' % quiz)
    # 3. id 唯一
    ids = re.findall(r'id="([^"]+)"', t)
    dup = [k for k, v in collections.Counter(ids).items() if v > 1]
    if dup: issues.append('重复 id: %s' % dup[:8])
    # 4. TeX 危险字符：math-inline 里的裸 <（应为 \lt）
    for m in re.finditer(r'<span class="math-inline">(.*?)</span>', t):
        if re.search(r'[^\\]<[a-z]', m.group(1)):
            issues.append('math-inline 疑似裸 <（用 \\lt）: %s' % m.group(1)[:50])
    # 5. LF 检查
    if '\r' in t: issues.append('含 CR（须纯 LF）')
    # 6. PQ 卡必须 data-truth
    for m in re.finditer(r'<div class="pq-card([^"]*)"([^>]*)>', t):
        if 'data-truth' not in m.group(2):
            issues.append('pq-card 缺 data-truth')
    # 7. FLIP 卡必须有 flip-inner 双面
    for m in re.finditer(r'<div class="flip-card[^"]*"[^>]*>', t):
        span = find_balanced_div(t, m.start())
        if span:
            body = t[span[0]:span[1]]
            if 'flip-inner' not in body or body.count('flip-face') < 2:
                issues.append('flip-card 缺 flip-inner/双 flip-face')
    # 8. SRS 面板 id 检查（若存在 diagnosis-form 则应有 srs-panel）
    if 'diagnosis-form' in t and 'srs-panel' not in t:
        issues.append('有诊断表单但缺 #srs-panel（SRS 到期面板）')
    print('%s: %s' % (path.replace('\\', '/').split('/')[-1], 'PASS' if not issues else 'FAIL'))
    for i in issues: print('  -', i)
    return len(issues)

if __name__ == '__main__':
    n = lint(sys.argv[1])
    sys.exit(1 if n else 0)
