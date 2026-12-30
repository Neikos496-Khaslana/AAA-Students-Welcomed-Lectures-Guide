# -*- coding: utf-8 -*-
# spec_lint.py v2.1 — 构建期规范检查（平衡 div 扫描 + 剥离 script + 精准 SRS 挂载检查）
# 用法: python spec_lint.py <chapter.html>
import re, sys, collections

QUIZ_EXEMPT_KEYWORDS = (
    '期末复习', '全册路线图', '入门诊断', '术语表', '速查卡', '附录_', '第00章_绪论',
    '期末模拟15套',  # 试卷/答案是成套模拟题，不是讲义正文，不受 quiz-mini 底线约束
)

def find_balanced_div(text, start):
    """从 start（'<div' 位置）扫描到配平的 </div>，返回 (body_start, end) 或 None。"""
    depth = 0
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
    issues = []
    # 5. LF 检查（先于注释剥离）
    if '\r' in t:
        issues.append('含 CR（须纯 LF）')
    # strip comments & script/style for HTML structural scanning
    t_no_comment = re.sub(r'<!--[\s\S]*?-->', '', t)
    t_dom = re.sub(r'<script[\s\S]*?</script>', '', t_no_comment, flags=re.I)
    t_dom = re.sub(r'<style[\s\S]*?</style>', '', t_dom, flags=re.I)

    # 1. SIM 必须配 sim-note 三要素（平衡 div 扫描）
    for m in re.finditer(r'<div class="sim-lab[^"]*"[^>]*data-sim="([^"]+)"[^>]*>', t_dom):
        name = m.group(1)
        span = find_balanced_div(t_dom, m.start())
        if not span:
            issues.append('SIM [%s] div 不配平' % name)
            continue
        body = t_dom[span[0]:span[1]]
        note = re.search(r'class="sim-note"([\s\S]{0,1200}?)(?=<div|</div>|$)', body)
        if not note:
            issues.append('SIM [%s] 缺 sim-note（看什么/为什么/与公式如何对应）' % name)
        else:
            nt = note.group(1)
            for kw in ('看什么', '为什么', '公式'):
                if kw not in nt:
                    issues.append('SIM [%s] sim-note 缺「%s」' % (name, kw))
    # data-sim 属性存在但无 sim-lab 类（仅扫 DOM，避免 JS querySelector 误报）
    for m in re.finditer(r'data-sim="([^"]+)"', t_dom):
        seg = t_dom[max(0, m.start()-120):m.start()]
        if 'sim-lab' not in seg:
            issues.append('data-sim="%s" 所在元素缺 sim-lab 类' % m.group(1))
    # 2. 组件数量底线（辅助导航页/附录/绪论豁免）
    norm_path = path.replace('\\', '/')
    if not any(kw in norm_path for kw in QUIZ_EXEMPT_KEYWORDS):
        quiz = len(re.findall(r'quiz-mini', t_no_comment))
        if quiz < 8:
            issues.append('quiz-mini 少于 8（当前 %d）' % quiz)
    # 3. id 唯一
    ids = re.findall(r'\bid="([^"]+)"', t_dom)
    dup = [k for k, v in collections.Counter(ids).items() if v > 1]
    if dup:
        issues.append('重复 id: %s' % dup[:8])
    # 4. TeX 危险字符：math-inline 里的裸 <（应为 \lt）以及未闭合 \(
    for m in re.finditer(r'<span class="math-inline">(.*?)</span>', t_dom):
        inner = m.group(1)
        if re.search(r'[^\\]<[a-z]', inner):
            issues.append('math-inline 疑似裸 <（用 \\lt）: %s' % inner[:50])
        if r'\(' in inner and r'\)' not in inner:
            issues.append('math-inline 缺少闭合 \\): %s' % inner[:50])
    # 6. PQ 卡必须 data-truth
    for m in re.finditer(r'<div class="pq-card([^"]*)"([^>]*)>', t_dom):
        if 'data-truth' not in m.group(2):
            issues.append('pq-card 缺 data-truth')
    # 7. FLIP 卡必须有 flip-inner 双面
    for m in re.finditer(r'<div class="flip-card[^"]*"[^>]*>', t_dom):
        span = find_balanced_div(t_dom, m.start())
        if span:
            body = t_dom[span[0]:span[1]]
            if 'flip-inner' not in body or body.count('flip-face') < 2:
                issues.append('flip-card 缺 flip-inner/双 flip-face')
    # 8. SRS 面板 DOM 挂载点检查（若页面存在 <form id="diagnosis-form"> 则必须有 id="srs-panel"）
    if 'id="diagnosis-form"' in t_dom and 'id="srs-panel"' not in t_dom:
        issues.append('有诊断表单但缺 <div id="srs-panel"> 挂载点（SRS 到期面板）')
    print('%s: %s' % (norm_path.split('/')[-1], 'PASS' if not issues else 'FAIL'))
    for i in issues:
        print('  -', i)
    return len(issues)

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('用法: python3 tools/spec_lint.py <chapter.html> [more.html ...]')
        sys.exit(2)
    total = 0
    for arg in sys.argv[1:]:
        total += lint(arg)
    sys.exit(1 if total else 0)
