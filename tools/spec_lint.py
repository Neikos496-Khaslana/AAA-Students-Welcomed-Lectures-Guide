# -*- coding: utf-8 -*-
# spec_lint.py v2.2 — 构建期规范检查（DOM 口径组件计数 + 动态 SRS 挂载识别 + 体系范围治理）
# 用法: python spec_lint.py <chapter.html> [more.html ...]
#
# v2.2 变更(2026-12-31):
#   1. 组件计数改用剥净 <script>/<style> 后的 DOM 口径。v2.1 连 CSS 选择器/JS 引擎字符串
#      一起数,各章普遍虚高 7-14 次,导致「DOM 实际 0 个组件」也可能通过底线
#      (实际案例:线代 6 章 quiz-mini 组件为 0,raw 计数 7 仅来自 CSS/JS)。
#   2. 读中互动组件口径扩展:quiz-mini / pq-guess / pq-card 同为「猜一猜」类组件,合并计数,
#      底线 2。依据 2026-12-31 全库实测:非豁免讲义页分布 2-12(高数下第11章=2,概率论
#      最高=12);线代用 pq-guess 4-5 个/章,与其他科目功能等价,只是组件选型不同。
#   3. SRS 挂载检查(#8)接受三种实现:静态 <div id="srs-panel"> / 静态 id="srs-box" /
#      JS 动态 createElement 后赋 id(线代实现:box.id = 'srs-box')。
#   4. pq data-truth 检查(#6)覆盖 pq-guess(线代/概率论组件)。
#   5. 范围治理:C++/、零基础慢讲/ 与根门户页(index.html/reader.html)不属于直觉讲义体系,
#      跳过体系规范检查(#1 SIM/#2 组件底线/#6 pq/#7 flip/#8 SRS),
#      仅保留结构安全检查(CR、id 唯一、math-inline 危险字符)。C++ 页的翻牌用
#      .lab-shell[data-mode] 父容器控制,非 flip-inner 双面实现,属合法差异。
import re, sys, collections

QUIZ_EXEMPT_KEYWORDS = (
    '期末复习', '全册路线图', '入门诊断', '术语表', '速查卡', '附录_', '第00章_绪论',
    '期末模拟15套',  # 试卷/答案是成套模拟题，不是讲义正文，不受 quiz-mini 底线约束
)

# 不属于「直觉讲义规范体系」的路径:体系规范检查不适用(它们另有自己的实现/组件约定)
NON_SPEC_PATH_KEYWORDS = ('C++/', '零基础慢讲/', 'index.html', 'reader.html')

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
    norm_path = path.replace('\\', '/')
    in_spec_scope = not any(kw in norm_path for kw in NON_SPEC_PATH_KEYWORDS)

    if in_spec_scope:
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
        # 2. 读中互动组件底线（辅助导航页/附录/绪论/模拟卷豁免；DOM 口径,v2.2）
        if not any(kw in norm_path for kw in QUIZ_EXEMPT_KEYWORDS):
            n_quiz = len(re.findall(r'class="[^"]*quiz-mini', t_dom))
            n_pq = len(re.findall(r'<div class="pq-(?:guess|card)[^"]*"', t_dom))
            if n_quiz + n_pq < 2:
                issues.append('读中互动组件(quiz-mini/pq-guess/pq-card)少于 2（quiz=%d pq=%d）' % (n_quiz, n_pq))
        # 6. PQ 卡必须 data-truth（含 pq-guess）
        for m in re.finditer(r'<div class="pq-(?:card|guess)[^"]*"([^>]*)>', t_dom):
            if 'data-truth' not in m.group(1):
                issues.append('pq-card/pq-guess 缺 data-truth')
        # 7. FLIP 卡必须有 flip-inner 双面
        for m in re.finditer(r'<div class="flip-card[^"]*"[^>]*>', t_dom):
            span = find_balanced_div(t_dom, m.start())
            if span:
                body = t_dom[span[0]:span[1]]
                if 'flip-inner' not in body or body.count('flip-face') < 2:
                    issues.append('flip-card 缺 flip-inner/双 flip-face')
        # 8. SRS 面板 DOM 挂载点检查（三实现任一即可:静态 srs-panel/静态 srs-box/JS 动态创建）
        if 'id="diagnosis-form"' in t_dom:
            static_ok = ('id="srs-panel"' in t_dom) or ('id="srs-box"' in t_dom)
            dynamic_ok = re.search(r"\bid\s*=\s*'(?:srs-box|srs-panel)'", t) is not None
            if not (static_ok or dynamic_ok):
                issues.append('有诊断表单但缺 SRS 挂载点(静态 srs-panel/srs-box 或 JS 动态创建)')

    # 3. id 唯一（结构安全,全范围检查）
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
