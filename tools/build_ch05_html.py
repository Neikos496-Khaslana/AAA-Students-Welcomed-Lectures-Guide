#!/usr/bin/env python3
"""
build_ch05_html.py
生成《高等数学·直觉讲义》第05章_一元函数积分学.html。
复用第02章内嵌的离线 MathJax，内含「黎曼和切片实验室」与「微积分基本定理面积累加器」两大原生 Canvas 互动部件。
"""

from __future__ import annotations
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
REF_HTML = REPO_ROOT / "高等数学/直觉讲义/第02章_极限与连续.html"
OUT_HTML = REPO_ROOT / "高等数学/直觉讲义/第05章_一元函数积分学.html"


def extract_mathjax_bundle(ref_path: Path) -> str:
    txt = ref_path.read_text(encoding="utf-8")
    scripts = list(re.finditer(r"<script[^>]*>.*?</script>", txt, re.S))
    mj_config = None
    mj_bundle = None
    for m in scripts:
        s = m.group(0)
        if "window.MathJax" in s:
            mj_config = s
        elif len(s) > 500_000:
            mj_bundle = s
    if not mj_config or not mj_bundle:
        raise RuntimeError("未能提取内嵌 MathJax 脚本")
    return mj_config + "\n" + mj_bundle


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>第05章 一元函数积分学｜高数直觉讲义</title>
<style>
:root {
  --paper: #fbf8f0; --paper-deep: #f4efe3; --ink: #243330; --muted: #66736e;
  --teal: #155b55; --teal-deep: #103e3b; --teal-soft: #e8f1ed;
  --gold: #b7863e; --gold-soft: #fbf1dd; --rose: #9a4e3c; --rose-soft: #f9ece8;
  --line: #ddd5c5; --white: #fffdf8;
  --sans: "Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", sans-serif;
  --serif: "Noto Serif SC", "Source Han Serif SC", "Songti SC", serif;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; scroll-padding-top: 26px; font-size: 16px; }
body {
  margin: 0; color: var(--ink);
  background: radial-gradient(circle at 8% 12%, rgba(183,134,62,.09), transparent 26rem),
              radial-gradient(circle at 92% 88%, rgba(21,91,85,.08), transparent 30rem), #e9e4d9;
  font-family: var(--sans); line-height: 1.9; text-align: justify;
}
a { color: var(--teal); text-underline-offset: .18em; }
.progress { position: fixed; top: 0; left: 0; z-index: 50; height: 3px; width: 0; background: linear-gradient(90deg, var(--gold), #e2bd7e); }
.layout { display: grid; grid-template-columns: 304px minmax(0, 1fr); max-width: 1400px; margin: 0 auto; background: var(--paper); box-shadow: 0 24px 80px rgba(20,42,39,.16); }
.sidebar {
  position: sticky; top: 0; align-self: start; height: 100vh; overflow-y: auto;
  color: #e6f0eb; background: linear-gradient(180deg, #123f3b 0%, #0d302e 100%);
  padding: 34px 23px 26px;
}
.sidebar::before { content: "05"; position: absolute; right: 12px; top: 92px; font: 700 128px/1 Georgia, serif; color: rgba(255,255,255,.04); pointer-events: none; }
.brand { display: flex; align-items: center; gap: 11px; font-size: .76rem; letter-spacing: .16em; color: #b7d1c9; }
.brand-mark { display: inline-grid; place-items: center; width: 38px; height: 38px; border: 1px solid rgba(255,255,255,.45); border-radius: 50%; color: #f0d4a0; font: 700 .95rem Georgia, serif; }
.side-kicker { margin: 28px 0 0; color: #e6c48c; font-size: .76rem; letter-spacing: .2em; }
.side-title { margin: 6px 0 4px; font: 700 1.85rem/1.35 var(--serif); color: var(--white); }
.side-subtitle { margin: 0 0 20px; color: #a9c4bc; font-size: .88rem; }
.side-rule { border: 0; height: 1px; background: rgba(255,255,255,.16); margin: 16px 0; }
.toc-list, .toc-sub { list-style: none; margin: 0; padding: 0; }
.toc-top > a { display: block; padding: 6px 8px; border-radius: 6px; color: #f3f7f5; text-decoration: none; font-weight: 600; font-size: .9rem; }
.toc-top > a:hover, .toc-sub a:hover { background: rgba(255,255,255,.09); }
.toc-sub { padding-left: 14px; margin: 2px 0 10px; border-left: 1px solid rgba(255,255,255,.15); }
.toc-sub a { display: block; padding: 3px 8px; border-radius: 5px; color: #b7cfc8; text-decoration: none; font-size: .82rem; line-height: 1.55; }
.main { padding: 54px clamp(26px, 5vw, 72px) 96px; min-width: 0; }
.hero { border-bottom: 1px solid var(--line); padding-bottom: 28px; margin-bottom: 40px; }
.hero-tag { display: inline-block; padding: 4px 12px; border-radius: 999px; background: var(--teal-soft); color: var(--teal-deep); font-size: .82rem; font-weight: 600; }
.hero h1 { margin: 14px 0 10px; font: 700 clamp(1.9rem, 3.2vw, 2.55rem)/1.3 var(--serif); color: var(--teal-deep); }
.hero-lead { margin: 0; color: var(--muted); font-size: 1.04rem; line-height: 1.85; }
section.chapter-sec { margin-bottom: 58px; }
h2.sec-title { margin: 0 0 18px; padding-bottom: 10px; border-bottom: 2px solid var(--teal); font: 700 1.55rem/1.35 var(--serif); color: var(--teal-deep); }
h3.sub-title { margin: 30px 0 12px; font: 700 1.18rem/1.45 var(--serif); color: var(--teal); }
p { margin: 0 0 14px; }
ul, ol { margin: 0 0 16px; padding-left: 1.45em; }
li { margin-bottom: 6px; }
.card { background: var(--white); border: 1px solid var(--line); border-radius: 12px; padding: 20px 24px; margin: 20px 0; }
.card-teal { border-left: 4px solid var(--teal); background: #f5faf8; }
.card-gold { border-left: 4px solid var(--gold); background: var(--gold-soft); }
.card-rose { border-left: 4px solid var(--rose); background: var(--rose-soft); }
.card-title { margin: 0 0 10px; font-weight: 700; font-size: 1rem; color: var(--teal-deep); }
.card-gold .card-title { color: #7e571c; }
.card-rose .card-title { color: var(--rose); }
.example-box { background: var(--white); border: 1px solid var(--line); border-top: 3px solid var(--teal); border-radius: 10px; padding: 20px 24px; margin: 22px 0; }
.example-head { font-weight: 700; color: var(--teal-deep); margin-bottom: 10px; }
.step-tag { display: inline-block; padding: 1px 8px; border-radius: 4px; font-size: .8rem; font-weight: 700; margin-right: 6px; background: var(--teal-soft); color: var(--teal-deep); }
.step-tag.lookback { background: var(--gold-soft); color: #7e571c; }
table { width: 100%; border-collapse: collapse; margin: 18px 0 24px; font-size: .94rem; background: var(--white); border: 1px solid var(--line); }
th, td { padding: 11px 14px; border-bottom: 1px solid var(--line); text-align: left; vertical-align: top; }
th { background: var(--teal-soft); color: var(--teal-deep); font-weight: 700; }
.widget { background: var(--white); border: 1px solid var(--line); border-radius: 14px; padding: 20px 22px; margin: 24px 0; box-shadow: 0 8px 28px rgba(16,62,59,.06); }
.widget-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 12px; }
.widget-title { font-weight: 700; color: var(--teal-deep); font-size: 1.02rem; }
.widget-badge { font-size: .76rem; padding: 3px 10px; border-radius: 999px; background: var(--gold-soft); color: #7e571c; font-weight: 600; }
.widget-controls { display: flex; flex-wrap: wrap; gap: 14px; align-items: center; margin: 12px 0 14px; padding: 10px 14px; background: var(--paper-deep); border-radius: 10px; font-size: .88rem; }
.widget-controls label { display: inline-flex; align-items: center; gap: 6px; font-weight: 600; }
.widget-controls select { padding: 5px 10px; border-radius: 6px; border: 1px solid var(--line); background: var(--white); color: var(--ink); font-family: inherit; }
canvas.interactive-canvas { width: 100%; max-width: 720px; height: 340px; display: block; margin: 0 auto; background: #fffefb; border: 1px solid var(--line); border-radius: 10px; }
.widget-readout { margin-top: 10px; font-size: .88rem; color: var(--muted); display: flex; flex-wrap: wrap; gap: 16px; justify-content: center; }
details.answer { margin: 10px 0 18px; padding: 10px 16px; background: var(--paper-deep); border-radius: 8px; border: 1px solid var(--line); }
details.answer summary { cursor: pointer; font-weight: 600; color: var(--teal-deep); }
.math-display { display: block; overflow-x: auto; margin: 12px 0; text-align: center; }
.backtop { position: fixed; right: 24px; bottom: 24px; z-index: 40; width: 42px; height: 42px; border-radius: 50%; border: 1px solid var(--line); background: var(--white); color: var(--teal-deep); font-size: 1.1rem; cursor: pointer; opacity: 0; pointer-events: none; transition: opacity .2s; }
.backtop.show { opacity: 1; pointer-events: auto; }
@media (max-width: 960px) { .layout { grid-template-columns: 1fr; } .sidebar { position: relative; height: auto; } }
@media print { .sidebar, .progress, .backtop, .widget-controls { display: none !important; } .layout { display: block; box-shadow: none; } body { background: #fff; } }
</style>
</head>
<body>
<div class="progress" id="reading-progress" aria-hidden="true"></div>
<div class="layout">
  <aside class="sidebar">
    <div class="brand"><span class="brand-mark">∫</span><span>高数直觉讲义</span></div>
    <p class="side-kicker">同济 · 第八版上册</p>
    <h2 class="side-title">第五章<br>一元函数积分学</h2>
    <p class="side-subtitle">先切碎再加总，原来与求导互为逆旅</p>
    <hr class="side-rule">
    <nav class="toc" aria-label="本册目录">
      <ol class="toc-list">
        <li class="toc-top"><a href="#sec-0">开胃菜：把弯曲的世界切成直条</a></li>
        <li class="toc-top"><a href="#sec-1">5.1 定积分：黎曼和的切片艺术</a>
          <ol class="toc-sub">
            <li><a href="#sub-1-1">四步曲：分割、近似、求和、取极限</a></li>
            <li><a href="#sub-1-2">互动实验：黎曼和矩形逼近</a></li>
          </ol>
        </li>
        <li class="toc-top"><a href="#sec-2">5.2 微积分基本定理：高数最震撼的桥梁</a>
          <ol class="toc-sub">
            <li><a href="#sub-2-1">为什么面积的变化率就是高度？</a></li>
            <li><a href="#sub-2-2">互动实验：变上限积分累加器</a></li>
          </ol>
        </li>
        <li class="toc-top"><a href="#sec-3">5.3 不定积分与三大计算技法</a>
          <ol class="toc-sub">
            <li><a href="#sub-3-1">第一类换元（凑微分）与第二类换元</a></li>
            <li><a href="#sub-3-2">分部积分与“反对幂指三”口诀</a></li>
          </ol>
        </li>
        <li class="toc-top"><a href="#sec-4">5.4 反常积分：走向无穷的面积</a></li>
        <li class="toc-top"><a href="#sec-5">章末收束：随堂小练与配套慢讲</a></li>
      </ol>
    </nav>
  </aside>

  <main class="main">
    <header class="hero">
      <span class="hero-tag">第五册 · 积分直觉与计算核心</span>
      <h1>第05章　一元函数积分学</h1>
      <p class="hero-lead">微分学做的是“把整体拆碎看瞬时变化率”，积分学做的是“把无数瞬时切片重新拼回总量”。本章最精彩的地方，是亲眼见证两个看似毫不相干的问题——<strong>求切线斜率</strong>与<strong>求曲边梯形面积</strong>——竟被牛顿–莱布尼茨公式紧紧焊在了一起。</p>
    </header>

    <section class="chapter-sec" id="sec-0">
      <h2 class="sec-title">开胃菜：把弯曲的世界切成直条</h2>
      <p>如果一辆车以恒定速度 60 km/h 开 2 小时，路程就是矩形面积 <span class="math-inline">\(60 \times 2 = 120\)</span> km。但如果速度曲线忽快忽慢呢？阿基米德和牛顿想到的办法简单到不可思议：<strong>把时间切成几千个极短的瞬间，在每一小瞬间里把速度当成不变的，算出每个窄长方形的面积再全部加起来</strong>。切得越细，误差越小，取极限后的精确总量就是定积分 <span class="math-inline">\(\int_a^b f(x)\,dx\)</span>。</p>
      <div class="card card-gold">
        <div class="card-title">配套资源提示</div>
        <p style="margin-bottom:0;">本章侧重建立积分概念与核心技巧的直觉。如果你在做教材习题 5-1~5-7 时卡壳，可以直接打开仓库配套的 <a href="../零基础慢讲/第五章一元函数积分学_高数习题答案.html">《第五章 零基础逐题慢讲》</a>，两份讲义互为搭档。</p>
      </div>
    </section>

    <section class="chapter-sec" id="sec-1">
      <h2 class="sec-title">5.1 定积分：黎曼和的切片艺术</h2>
      <h3 class="sub-title" id="sub-1-1">四步曲：分割 → 近似 → 求和 → 取极限</h3>
      <p>把区间 <span class="math-inline">\([a, b]\)</span> 任意切成 <span class="math-inline">\(n\)</span> 段，第 <span class="math-inline">\(i\)</span> 段宽 <span class="math-inline">\(\Delta x_i\)</span>，在每段里任选一点 <span class="math-inline">\(\xi_i\)</span> 用矩形高度 <span class="math-inline">\(f(\xi_i)\)</span> 代替曲边，总和就是黎曼和 <span class="math-inline">\(\sum_{i=1}^n f(\xi_i)\Delta x_i\)</span>。只要最宽的那一小段 <span class="math-inline">\(\lambda = \max \Delta x_i \to 0\)</span> 时，这个和稳定收敛到同一个数 <span class="math-inline">\(I\)</span>，我们就记作：</p>
      <span class="math-display">\[ \int_a^b f(x)\,dx = \lim_{\lambda \to 0} \sum_{i=1}^n f(\xi_i)\Delta x_i. \]</span>
      <p>记号 <span class="math-inline">\(\int\)</span> 本质上就是拉长的字母 <strong>S</strong>（Sum，求和），<span class="math-inline">\(f(x)\,dx\)</span> 就是“高 <span class="math-inline">\(\times\)</span> 极窄的底宽”。</p>

      <h3 class="sub-title" id="sub-1-2">互动实验：黎曼和矩形切片实验室</h3>
      <div class="widget">
        <div class="widget-head">
          <span class="widget-title">部件一：拖动切分数 <span class="math-inline">\(n\)</span>，看矩形面积逼近精确积分</span>
          <span class="widget-badge">原生 Canvas · 断网可玩</span>
        </div>
        <div class="widget-controls">
          <label>被积函数：
            <select id="rm-fn">
              <option value="x2">f(x) = x² 在 [0, 2]（真值 8/3 ≈ 2.6667）</option>
              <option value="sin">f(x) = sin x 在 [0, π]（真值 2.0000）</option>
              <option value="exp">f(x) = e^(0.6x) 在 [0, 2]（真值 ≈ 3.8669）</option>
            </select>
          </label>
          <label>取点方式：
            <select id="rm-rule">
              <option value="left">左端点矩形</option>
              <option value="mid" selected>中点矩形（误差最小）</option>
              <option value="right">右端点矩形</option>
            </select>
          </label>
          <label>切分数 n：<input type="range" id="rm-n" min="2" max="60" step="1" value="8"><span id="rm-n-val">8</span></label>
        </div>
        <canvas class="interactive-canvas" id="canvas-riemann" width="720" height="340"></canvas>
        <div class="widget-readout" id="rm-readout"></div>
      </div>
    </section>

    <section class="chapter-sec" id="sec-2">
      <h2 class="sec-title">5.2 微积分基本定理：高数最震撼的桥梁</h2>
      <h3 class="sub-title" id="sub-2-1">为什么面积的增长速度，刚好等于右边界的高度？</h3>
      <p>设 <span class="math-inline">\(\Phi(x) = \int_a^x f(t)\,dt\)</span> 表示从左墙 <span class="math-inline">\(a\)</span> 刷油漆刷到位置 <span class="math-inline">\(x\)</span> 的总面积。现在把右边界往右推极小一步 <span class="math-inline">\(\Delta x\)</span>，新多出来的油漆是一条极窄的竖条，宽 <span class="math-inline">\(\Delta x\)</span>、高约等于 <span class="math-inline">\(f(x)\)</span>，所以面积增量 <span class="math-inline">\(\Delta \Phi \approx f(x)\Delta x\)</span>。两边除以 <span class="math-inline">\(\Delta x\)</span> 取极限，立刻得到：</p>
      <span class="math-display">\[ \Phi'(x) = \frac{d}{dx}\int_a^x f(t)\,dt = f(x). \]</span>
      <p>由此顺理成章推出<strong>牛顿–莱布尼茨公式</strong>：只要找到任意一个导数等于 <span class="math-inline">\(f(x)\)</span> 的原函数 <span class="math-inline">\(F(x)\)</span>，算整块曲边面积就再也不用切一万个矩形了，只需用“终点减起点”：</p>
      <span class="math-display">\[ \int_a^b f(x)\,dx = F(b) - F(a). \]</span>

      <h3 class="sub-title" id="sub-2-2">互动实验：变上限积分面积累加器</h3>
      <div class="widget">
        <div class="widget-head">
          <span class="widget-title">部件二：拖动右边界 <span class="math-inline">\(x\)</span>，同步观察面积 <span class="math-inline">\(\Phi(x)\)</span> 与其导数 <span class="math-inline">\(f(x)\)</span></span>
          <span class="widget-badge">双图联动</span>
        </div>
        <div class="widget-controls">
          <label>右边界位置 x：<input type="range" id="ftc-x" min="0" max="6.28" step="0.04" value="2.0"><span id="ftc-x-val">2.00</span></label>
          <span style="color:var(--muted);">曲线：f(t) = sin t + 1.2，原函数 Φ(x) = 1 - cos x + 1.2x</span>
        </div>
        <canvas class="interactive-canvas" id="canvas-ftc" width="720" height="340"></canvas>
        <div class="widget-readout" id="ftc-readout"></div>
      </div>
    </section>

    <section class="chapter-sec" id="sec-3">
      <h2 class="sec-title">5.3 不定积分与三大计算技法</h2>
      <p>求导是按部就班的“顺水行舟”，求原函数（不定积分 <span class="math-inline">\(\int f(x)\,dx = F(x)+C\)</span>）则是考验眼力的“逆水行舟”。绝大多数题目逃不出以下三板斧：</p>

      <h3 class="sub-title" id="sub-3-1">第一类换元（凑微分）与第二类换元（去根号）</h3>
      <table>
        <thead>
          <tr><th>技法</th><th>核心口诀</th><th>典型触发信号</th></tr>
        </thead>
        <tbody>
          <tr><td><strong>第一类换元（凑微分）</strong></td><td>把 <span class="math-inline">\(g'(x)\,dx\)</span> 揉成 <span class="math-inline">\(d(g(x))\)</span></td><td>被积式里同时出现某坨表达式和它的导数，如 <span class="math-inline">\(\int 2x e^{x^2}\,dx = \int e^{x^2}\,d(x^2)\)</span></td></tr>
          <tr><td><strong>第二类换元（三角/根式代换）</strong></td><td>令 <span class="math-inline">\(x = \varphi(t)\)</span> 把难看的根号消掉</td><td><span class="math-inline">\(\sqrt{a^2-x^2}\)</span> 令 <span class="math-inline">\(x=a\sin t\)</span>；<span class="math-inline">\(\sqrt{a^2+x^2}\)</span> 令 <span class="math-inline">\(x=a\tan t\)</span>；<span class="math-inline">\(\sqrt{x^2-a^2}\)</span> 令 <span class="math-inline">\(x=a\sec t\)</span></td></tr>
          <tr><td><strong>分部积分法</strong></td><td><span class="math-inline">\(\int u\,dv = uv - \int v\,du\)</span></td><td>两类不同家族函数相乘，按<strong>“反、对、幂、指、三”</strong>顺序，越靠后的越优先塞进 <span class="math-inline">\(dv\)</span></td></tr>
        </tbody>
      </table>

      <h3 class="sub-title" id="sub-3-2">例题三段式：分部积分的“降幂”与“循环”</h3>
      <div class="example-box">
        <div class="example-head">例 5.1　求不定积分 <span class="math-inline">\(\int x \ln x \, dx\)</span>。</div>
        <p><span class="step-tag">思路</span>被积函数是“幂函数 <span class="math-inline">\(x\)</span>”乘“对数函数 <span class="math-inline">\(\ln x\)</span>”。口诀“反对幂指三”里，幂在对数后面，所以把 <span class="math-inline">\(x\)</span> 凑进微分 <span class="math-inline">\(d(\frac{1}{2}x^2)\)</span>，留着 <span class="math-inline">\(\ln x\)</span> 求导变成干净的 <span class="math-inline">\(\frac{1}{x}\)</span>！</p>
        <p><span class="step-tag">解答</span>
        <span class="math-display">\[ \int x \ln x \, dx = \frac{1}{2}\int \ln x \, d(x^2) = \frac{1}{2}x^2\ln x - \frac{1}{2}\int x^2 \cdot \frac{1}{x}\,dx = \frac{1}{2}x^2\ln x - \frac{1}{4}x^2 + C. \]</span></p>
        <p><span class="step-tag lookback">回看</span>检验不定积分正确与否最稳的方法永远只有一个：把结果求一遍导，看能不能还原回 <span class="math-inline">\(x\ln x\)</span>。</p>
      </div>
    </section>

    <section class="chapter-sec" id="sec-4">
      <h2 class="sec-title">5.4 反常积分：走向无穷的面积</h2>
      <p>当积分区间伸到 <span class="math-inline">\(+\infty\)</span>，或者被积函数在某个点（瑕点）冲向无穷大时，把“极限”请回来定义反常积分。牢记最常用的两把 <strong><span class="math-inline">\(p\)</span>-积分标尺</strong>：</p>
      <div class="card card-teal">
        <div class="card-title">必背黄金标尺</div>
        <ul>
          <li><strong>无穷区间型</strong>：<span class="math-inline">\(\int_1^{+\infty} \dfrac{dx}{x^p}\)</span> —— <strong><span class="math-inline">\(p \gt 1\)</span> 收敛</strong>，<span class="math-inline">\(p \le 1\)</span> 发散（尾巴掉得够快，总面积才有限）。</li>
          <li><strong>无界瑕点型</strong>：<span class="math-inline">\(\int_0^1 \dfrac{dx}{x^p}\)</span> —— <strong><span class="math-inline">\(p \lt 1\)</span> 收敛</strong>，<span class="math-inline">\(p \ge 1\)</span> 发散（在 <span class="math-inline">\(0\)</span> 附近冲得别太猛，面积才有限）。</li>
        </ul>
      </div>
    </section>

    <section class="chapter-sec" id="sec-5">
      <h2 class="sec-title">章末收束：随堂小练与下一站</h2>
      <ol>
        <li><strong>[基础]</strong> 计算定积分 <span class="math-inline">\(\int_0^{\pi/2} \sin^3 x \cos x \, dx\)</span>。</li>
        <li><strong>[基础]</strong> 计算 <span class="math-inline">\(\int_0^1 x e^x \, dx\)</span>。</li>
        <li><strong>[进阶]</strong> 求变上限积分导数 <span class="math-inline">\(\dfrac{d}{dx}\int_0^{x^2} \cos(t^2)\,dt\)</span>。</li>
      </ol>
      <details class="answer">
        <summary>点击展开参考答案与关键步骤</summary>
        <ol>
          <li>凑微分 <span class="math-inline">\(\cos x\,dx = d(\sin x)\)</span>，得 <span class="math-inline">\(\left[\frac{1}{4}\sin^4 x\right]_0^{\pi/2} = \frac{1}{4}\)</span>。</li>
          <li>分部积分：<span class="math-inline">\([xe^x]_0^1 - \int_0^1 e^x\,dx = e - (e - 1) = 1\)</span>。</li>
          <li>复合函数链式法则 + 微积分基本定理：<span class="math-inline">\(\cos((x^2)^2)\cdot (x^2)' = 2x\cos(x^4)\)</span>。</li>
        </ol>
      </details>
      <div class="card card-teal">
        <div class="card-title">下一站：第 06 章《一元函数积分学的应用》</div>
        <p style="margin-bottom:0;">会算积分之后，下一章我们就用“微元法”把定积分变成万能建模工具——求不规则面积、旋转体体积、曲线弧长和变力做功！直接前往 <a href="第06章_一元函数积分学的应用.html">第06章_一元函数积分学的应用.html</a>。</p>
      </div>
    </section>
  </main>
</div>

<button class="backtop" id="backtop" title="回到顶部" aria-label="回到顶部">↑</button>
<script>
(function () {
  var bar = document.getElementById('reading-progress');
  var backtop = document.getElementById('backtop');
  function onScroll() {
    var h = document.documentElement;
    var max = h.scrollHeight - h.clientHeight;
    if (bar) bar.style.width = (max > 0 ? (h.scrollTop / max) * 100 : 0).toFixed(1) + '%';
    if (backtop) backtop.classList.toggle('show', h.scrollTop > 400);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  if (backtop) backtop.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
  onScroll();
})();

/* ============ 第05章原生 JS 互动部件 ============ */
(function () {
  // 部件一：黎曼和矩形切片
  var cRm = document.getElementById('canvas-riemann');
  var selFn = document.getElementById('rm-fn');
  var selRule = document.getElementById('rm-rule');
  var rngN = document.getElementById('rm-n');
  var valN = document.getElementById('rm-n-val');
  var outRm = document.getElementById('rm-readout');

  function drawRiemann() {
    if (!cRm) return;
    var ctx = cRm.getContext('2d');
    var W = cRm.width, H = cRm.height;
    ctx.clearRect(0, 0, W, H);
    var n = parseInt(rngN.value, 10);
    valN.textContent = n;
    var kind = selFn.value, rule = selRule.value;

    var cfg = kind === 'x2'
      ? { a: 0, b: 2, ymax: 4.5, exact: 8 / 3, f: function (x) { return x * x; } }
      : kind === 'sin'
      ? { a: 0, b: Math.PI, ymax: 1.25, exact: 2, f: function (x) { return Math.sin(x); } }
      : { a: 0, b: 2, ymax: 3.8, exact: (Math.exp(1.2) - 1) / 0.6, f: function (x) { return Math.exp(0.6 * x); } };

    var padL = 56, padR = 30, padT = 24, padB = 38;
    var pw = W - padL - padR, ph = H - padT - padB;
    function toX(x) { return padL + ((x - cfg.a) / (cfg.b - cfg.a)) * pw; }
    function toY(y) { return padT + ph - (y / cfg.ymax) * ph; }

    // Axes
    ctx.strokeStyle = '#9aa8a3'; ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(padL, padT); ctx.lineTo(padL, padT + ph); ctx.lineTo(W - padR, padT + ph); ctx.stroke();

    // Rectangles
    var dx = (cfg.b - cfg.a) / n;
    var sum = 0;
    for (var i = 0; i < n; i++) {
      var x0 = cfg.a + i * dx;
      var xi = rule === 'left' ? x0 : (rule === 'right' ? x0 + dx : x0 + dx / 2);
      var h = cfg.f(xi);
      sum += h * dx;
      var rx = toX(x0), rw = toX(x0 + dx) - rx;
      var ry = toY(h), rh = toY(0) - ry;
      ctx.fillStyle = 'rgba(21, 91, 85, 0.22)';
      ctx.strokeStyle = '#155b55';
      ctx.lineWidth = 1;
      ctx.fillRect(rx, ry, rw, rh);
      ctx.strokeRect(rx, ry, rw, rh);
    }

    // Exact curve
    ctx.strokeStyle = '#9a4e3c'; ctx.lineWidth = 2.8;
    ctx.beginPath();
    for (var s = 0; s <= 200; s++) {
      var x = cfg.a + (cfg.b - cfg.a) * (s / 200);
      var px = toX(x), py = toY(cfg.f(x));
      if (s === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }
    ctx.stroke();

    var err = Math.abs(sum - cfg.exact);
    outRm.innerHTML =
      '<span style="color:#155b55;font-weight:700;">黎曼和近似值：' + sum.toFixed(4) + '</span>' +
      '<span style="color:#9a4e3c;font-weight:700;">精确积分值：' + cfg.exact.toFixed(4) + '</span>' +
      '<span>绝对误差：' + err.toFixed(4) + '</span>';
  }
  if (selFn) {
    selFn.addEventListener('change', drawRiemann);
    selRule.addEventListener('change', drawRiemann);
    rngN.addEventListener('input', drawRiemann);
    drawRiemann();
  }

  // 部件二：变上限积分面积累加器
  var cFtc = document.getElementById('canvas-ftc');
  var rngFtc = document.getElementById('ftc-x');
  var valFtc = document.getElementById('ftc-x-val');
  var outFtc = document.getElementById('ftc-readout');

  function drawFtc() {
    if (!cFtc) return;
    var ctx = cFtc.getContext('2d');
    var W = cFtc.width, H = cFtc.height;
    ctx.clearRect(0, 0, W, H);
    var X = parseFloat(rngFtc.value);
    valFtc.textContent = X.toFixed(2);

    function f(t) { return Math.sin(t) + 1.2; }
    function F(x) { return 1 - Math.cos(x) + 1.2 * x; }

    var padL = 56, padR = 26, midY = H * 0.46;
    var pw = W - padL - padR;
    function toX(t) { return padL + (t / 6.28) * pw; }
    function toYTop(y) { return midY - 12 - (y / 2.5) * (midY - 34); }
    function toYBot(y) { return H - 24 - (y / 9.5) * (H - midY - 46); }

    // Top panel: shaded area under f(t)
    ctx.fillStyle = 'rgba(21,91,85,0.22)';
    ctx.beginPath();
    ctx.moveTo(toX(0), toYTop(0));
    for (var t = 0; t <= X; t += 0.04) ctx.lineTo(toX(t), toYTop(f(t)));
    ctx.lineTo(toX(X), toYTop(0));
    ctx.closePath();
    ctx.fill();

    // f(t) curve
    ctx.strokeStyle = '#155b55'; ctx.lineWidth = 2.4;
    ctx.beginPath();
    for (var t2 = 0; t2 <= 6.28; t2 += 0.04) {
      if (t2 === 0) ctx.moveTo(toX(t2), toYTop(f(t2))); else ctx.lineTo(toX(t2), toYTop(f(t2)));
    }
    ctx.stroke();

    // Right boundary bar on top
    ctx.strokeStyle = '#9a4e3c'; ctx.lineWidth = 2.4;
    ctx.beginPath(); ctx.moveTo(toX(X), toYTop(0)); ctx.lineTo(toX(X), toYTop(f(X))); ctx.stroke();

    // Bottom panel: F(x) curve & tangent
    ctx.strokeStyle = '#b7863e'; ctx.lineWidth = 2.5;
    ctx.beginPath();
    for (var t3 = 0; t3 <= 6.28; t3 += 0.04) {
      if (t3 === 0) ctx.moveTo(toX(t3), toYBot(F(t3))); else ctx.lineTo(toX(t3), toYBot(F(t3)));
    }
    ctx.stroke();

    // Tangent at X on bottom panel
    var slope = f(X), yVal = F(X);
    ctx.strokeStyle = '#9a4e3c'; ctx.lineWidth = 2;
    ctx.beginPath();
    var dx = 0.65;
    ctx.moveTo(toX(Math.max(0, X - dx)), toYBot(yVal - slope * Math.min(dx, X)));
    ctx.lineTo(toX(Math.min(6.28, X + dx)), toYBot(yVal + slope * Math.min(dx, 6.28 - X)));
    ctx.stroke();
    ctx.fillStyle = '#9a4e3c';
    ctx.beginPath(); ctx.arc(toX(X), toYBot(yVal), 5, 0, Math.PI * 2); ctx.fill();

    // Labels
    ctx.fillStyle = '#556560'; ctx.font = '12px sans-serif';
    ctx.fillText('上图：被积函数 f(t) 与阴影面积', padL, 18);
    ctx.fillText('下图：面积函数 Φ(x) 及其在 x 处的切线（斜率 = f(x)）', padL, midY + 14);

    outFtc.innerHTML =
      '<span style="color:#155b55;font-weight:700;">当前高度 f(x) = ' + slope.toFixed(3) + '</span>' +
      '<span style="color:#b7863e;font-weight:700;">累计面积 Φ(x) = ' + yVal.toFixed(3) + '</span>' +
      '<span style="color:#9a4e3c;">下图切线斜率 Φ\'(x) ≡ f(x)</span>';
  }
  if (rngFtc) {
    rngFtc.addEventListener('input', drawFtc);
    drawFtc();
  }
})();
</script>
__MATHJAX_BUNDLE__
</body>
</html>
"""


def main() -> None:
    mj = extract_mathjax_bundle(REF_HTML)
    OUT_HTML.write_text(HTML_TEMPLATE.replace("__MATHJAX_BUNDLE__", mj), encoding="utf-8")
    print(f"已生成 {OUT_HTML.relative_to(REPO_ROOT)} ({OUT_HTML.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
