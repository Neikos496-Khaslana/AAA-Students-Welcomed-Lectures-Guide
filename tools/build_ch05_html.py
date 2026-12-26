#!/usr/bin/env python3
"""
build_ch05_html.py
生成《高等数学·直觉讲义》第05章_一元函数积分学.html（深度重写版）。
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
.sidebar { position: sticky; top: 0; align-self: start; height: 100vh; overflow-y: auto; color: #e6f0eb; background: linear-gradient(180deg, #123f3b 0%, #0d302e 100%); padding: 34px 23px 26px; }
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
.hero-lead { margin: 0; color: var(--muted); font-size: 1.03rem; line-height: 1.85; }
section.chapter-sec { margin-bottom: 58px; }
h2.sec-title { margin: 0 0 18px; padding-bottom: 10px; border-bottom: 2px solid var(--teal); font: 700 1.55rem/1.35 var(--serif); color: var(--teal-deep); }
h3.sub-title { margin: 30px 0 12px; font: 700 1.16rem/1.45 var(--serif); color: var(--teal); }
p { margin: 0 0 14px; }
ul, ol { margin: 0 0 16px; padding-left: 1.45em; }
li { margin-bottom: 7px; }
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
table { width: 100%; border-collapse: collapse; margin: 18px 0 24px; font-size: .93rem; background: var(--white); border: 1px solid var(--line); }
th, td { padding: 11px 14px; border-bottom: 1px solid var(--line); text-align: left; vertical-align: top; }
th { background: var(--teal-soft); color: var(--teal-deep); font-weight: 700; }
.widget { background: var(--white); border: 1px solid var(--line); border-radius: 14px; padding: 20px 22px; margin: 24px 0; box-shadow: 0 8px 28px rgba(16,62,59,.06); }
.widget-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 8px; }
.widget-title { font-weight: 700; color: var(--teal-deep); font-size: 1.01rem; }
.widget-note { margin: 0 0 12px; font-size: .88rem; color: var(--muted); }
.widget-controls { display: flex; flex-wrap: wrap; gap: 14px; align-items: center; margin: 10px 0 14px; padding: 10px 14px; background: var(--paper-deep); border-radius: 10px; font-size: .88rem; }
.widget-controls label { display: inline-flex; align-items: center; gap: 6px; font-weight: 600; }
.widget-controls select { padding: 5px 10px; border-radius: 6px; border: 1px solid var(--line); background: var(--white); color: var(--ink); font-family: inherit; }
canvas.interactive-canvas { width: 100%; max-width: 720px; height: 340px; display: block; margin: 0 auto; background: #fffefb; border: 1px solid var(--line); border-radius: 10px; }
.widget-readout { margin-top: 10px; font-size: .88rem; color: var(--muted); display: flex; flex-wrap: wrap; gap: 16px; justify-content: center; }
details.answer { margin: 10px 0 18px; padding: 10px 16px; background: var(--paper-deep); border-radius: 8px; border: 1px solid var(--line); }
details.answer summary { cursor: pointer; font-weight: 600; color: var(--teal-deep); }
details.answer[open] summary { margin-bottom: 10px; }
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
    <div class="brand"><span class="brand-mark">05</span><span>高数直觉讲义</span></div>
    <p class="side-kicker">同济 · 第八版上册</p>
    <h2 class="side-title">第五章<br>一元函数积分学</h2>
    <p class="side-subtitle">面积和导数原本各干各的，直到牛顿把它们接在了一起</p>
    <hr class="side-rule">
    <nav class="toc" aria-label="本册目录">
      <ol class="toc-list">
        <li class="toc-top"><a href="#sec-0">开胃菜：为什么求积分比求导难一截？</a></li>
        <li class="toc-top"><a href="#sec-1">5.1 定积分：先把曲边切成细长条</a>
          <ol class="toc-sub">
            <li><a href="#sub-1-1">黎曼和的定义与符号拆解</a></li>
            <li><a href="#sub-1-2">互动实验：矩形切片逼近精确面积</a></li>
            <li><a href="#sub-1-3">定积分的几何正负号与对称性捷径</a></li>
          </ol>
        </li>
        <li class="toc-top"><a href="#sec-2">5.2 微积分基本定理与变上限积分</a>
          <ol class="toc-sub">
            <li><a href="#sub-2-1">为什么面积的变化率等于右边界高度</a></li>
            <li><a href="#sub-2-2">互动实验：变上限积分双图联动</a></li>
            <li><a href="#sub-2-3">变限积分求导的通用公式与例题</a></li>
          </ol>
        </li>
        <li class="toc-top"><a href="#sec-3">5.3 不定积分与三大计算方法</a>
          <ol class="toc-sub">
            <li><a href="#sub-3-1">凑微分、换元法与分部积分的分工</a></li>
            <li><a href="#sub-3-2">例题车间：凑微分、三角代换与循环分部</a></li>
          </ol>
        </li>
        <li class="toc-top"><a href="#sec-4">5.4 反常积分：区间跑到无穷或出现瑕点</a></li>
        <li class="toc-top"><a href="#sec-5">章末收束：题型反应表、翻车清单与过关自测</a></li>
      </ol>
    </nav>
  </aside>

  <main class="main">
    <header class="hero">
      <span class="hero-tag">第五册 · 积分直觉与计算</span>
      <h1>第05章　一元函数积分学</h1>
      <p class="hero-lead">求导像拆机器：只要照着四则法则和链式法则一步步拆，任何初等函数都能机械地求出导数。积分则是把零件装回去——没有万能流水线，只能靠识别结构、换元变形和分部拆解。这一章先讲清定积分和导数为什么互为逆运算，再把最常用的计算套路按题型理顺。</p>
    </header>

    <section class="chapter-sec" id="sec-0">
      <h2 class="sec-title">开胃菜：为什么求积分比求导难一截？</h2>
      <p>历史上，“求曲边图形面积”比“求切线斜率”早出现将近两千年。阿基米德算抛物线弓形面积时，靠的是把图形切成无穷多个三角形硬算级数和——换一条曲线，整套巧思就得推倒重来。</p>
      <p>直到 17 世纪，牛顿和莱布尼茨发现：<strong>如果把右边界当成变量，面积函数对右边界求导，恰好就是曲线当前的高度</strong>。这一步把“切无穷片求和”的几何难题，彻底转化成了“找原函数”的代数问题。</p>
      <div class="card card-gold">
        <div class="card-title">配套习题慢讲</div>
        <p style="margin-bottom:0;">本册重点在梳理概念直觉和核心题型思路。刷教材习题 5-1 到 5-7 时如果需要逐题看详细推导，可直接对照 <a href="../零基础慢讲/第五章一元函数积分学_高数习题答案.html">第五章零基础习题慢讲</a>。</p>
      </div>
    </section>

    <section class="chapter-sec" id="sec-1">
      <h2 class="sec-title">5.1 定积分：先把曲边切成细长条</h2>

      <h3 class="sub-title" id="sub-1-1">黎曼和的定义与符号拆解</h3>
      <p>想算 <span class="math-inline">\(y = f(x)\)</span> 在 <span class="math-inline">\([a, b]\)</span> 下方的面积，把区间任意切分，第 <span class="math-inline">\(i\)</span> 小段宽度 <span class="math-inline">\(\Delta x_i\)</span>，在段内任选一点 <span class="math-inline">\(\xi_i\)</span> 用矩形 <span class="math-inline">\(f(\xi_i)\Delta x_i\)</span> 近似这一条的面积。把所有小矩形加起来得到黎曼和 <span class="math-inline">\(\sum_{i=1}^n f(\xi_i)\Delta x_i\)</span>。</p>
      <p>只要最大段宽 <span class="math-inline">\(\lambda = \max \Delta x_i \to 0\)</span> 时，不管怎么切、也不管 <span class="math-inline">\(\xi_i\)</span> 选在每段的哪儿，这个和都收敛到同一个确定数值 <span class="math-inline">\(I\)</span>，就称 <span class="math-inline">\(f(x)\)</span> 在 <span class="math-inline">\([a,b]\)</span> 上可积，记作：</p>
      <span class="math-display">\[ \int_a^b f(x)\,dx = \lim_{\lambda \to 0} \sum_{i=1}^n f(\xi_i)\Delta x_i. \]</span>
      <p><strong>关于可积性记住两条够用的结论</strong>：闭区间上连续的函数一定可积；闭区间上有界且只有有限个间断点的函数也一定可积。</p>

      <h3 class="sub-title" id="sub-1-2">互动实验：矩形切片逼近精确面积</h3>
      <div class="widget">
        <div class="widget-head">
          <span class="widget-title">实验一：调整切分数 <span class="math-inline">\(n\)</span> 与取点方式，对比黎曼和误差</span>
        </div>
        <p class="widget-note">先在 <span class="math-inline">\(n = 6\)</span> 时分别切换左端点、右端点、中点矩形：对于单调递增的 <span class="math-inline">\(x^2\)</span>，左端点永远偏小、右端点永远偏大，而中点矩形因为多出来的角和少掉的角互相抵消，精度高得多。再把 <span class="math-inline">\(n\)</span> 拉到 60，三种取法都会贴近精确值。</p>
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
              <option value="mid" selected>中点矩形</option>
              <option value="right">右端点矩形</option>
            </select>
          </label>
          <label>切分数 n：<input type="range" id="rm-n" min="2" max="60" step="1" value="8"><span id="rm-n-val">8</span></label>
        </div>
        <canvas class="interactive-canvas" id="canvas-riemann" width="720" height="340"></canvas>
        <div class="widget-readout" id="rm-readout"></div>
      </div>

      <h3 class="sub-title" id="sub-1-3">定积分的几何正负号与对称性捷径</h3>
      <ul>
        <li><strong>定积分是有符号面积</strong>：<span class="math-inline">\(x\)</span> 轴上方算正，下方算负。比如 <span class="math-inline">\(\int_0^{2\pi} \sin x\,dx = 0\)</span>，不是面积为 0，而是上下两拱正负抵消了。</li>
        <li><strong>对称区间奇偶性（考场第一直觉）</strong>：遇到 <span class="math-inline">\(\int_{-a}^{a} f(x)\,dx\)</span>，先别急着求原函数！奇函数直接等于 0，偶函数等于 <span class="math-inline">\(2\int_0^a f(x)\,dx\)</span>。</li>
        <li><strong>积分变量字母无关</strong>：<span class="math-inline">\(\int_a^b f(x)\,dx = \int_a^b f(t)\,dt\)</span>，定积分的结果是一个实数，不是关于 <span class="math-inline">\(x\)</span> 的函数。</li>
      </ul>
    </section>

    <section class="chapter-sec" id="sec-2">
      <h2 class="sec-title">5.2 微积分基本定理与变上限积分</h2>

      <h3 class="sub-title" id="sub-2-1">为什么面积的变化率等于右边界高度</h3>
      <p>固定左端点 <span class="math-inline">\(a\)</span>，让右端点 <span class="math-inline">\(x\)</span> 动起来，定义一个新函数 <span class="math-inline">\(\Phi(x) = \int_a^x f(t)\,dt\)</span>。当 <span class="math-inline">\(x\)</span> 往右挪动一小步 <span class="math-inline">\(\Delta x\)</span> 时，新增面积是一条极窄的竖条，宽 <span class="math-inline">\(\Delta x\)</span>，高度夹在区间内 <span class="math-inline">\(f\)</span> 的最小值和最大值之间。由连续性，当 <span class="math-inline">\(\Delta x \to 0\)</span> 时，<span class="math-inline">\(\dfrac{\Delta \Phi}{\Delta x} \to f(x)\)</span>，即：</p>
      <span class="math-display">\[ \Phi'(x) = \frac{d}{dx}\int_a^x f(t)\,dt = f(x). \]</span>
      <p>这条定理同时证明了两件事：一是连续函数必有原函数；二是任意原函数 <span class="math-inline">\(F(x)\)</span> 只和 <span class="math-inline">\(\Phi(x)\)</span> 差一个常数，代入端点即得<strong>牛顿–莱布尼茨公式</strong> <span class="math-inline">\(\int_a^b f(x)\,dx = F(b) - F(a)\)</span>。</p>

      <h3 class="sub-title" id="sub-2-2">互动实验：变上限积分双图联动</h3>
      <div class="widget">
        <div class="widget-head">
          <span class="widget-title">实验二：拖动右边界 <span class="math-inline">\(x\)</span>，观察上方高度与下方切线斜率</span>
        </div>
        <p class="widget-note">把滑块移到 <span class="math-inline">\(x \approx 1.57\)</span>（<span class="math-inline">\(f(t)\)</span> 的波峰处）和 <span class="math-inline">\(x \approx 4.71\)</span>（波谷处）对比：上方曲线越高，下方累计面积 <span class="math-inline">\(\Phi(x)\)</span> 爬升得越陡；上方降到低谷时，下方切线明显变平。</p>
        <div class="widget-controls">
          <label>右边界 x：<input type="range" id="ftc-x" min="0" max="6.28" step="0.04" value="2.0"><span id="ftc-x-val">2.00</span></label>
          <span style="color:var(--muted);">f(t) = sin t + 1.2，Φ(x) = 1 - cos x + 1.2x</span>
        </div>
        <canvas class="interactive-canvas" id="canvas-ftc" width="720" height="340"></canvas>
        <div class="widget-readout" id="ftc-readout"></div>
      </div>

      <h3 class="sub-title" id="sub-2-3">变限积分求导的通用公式与例题</h3>
      <p>如果上下限都是 <span class="math-inline">\(x\)</span> 的可导函数，配合链式法则直接记这一条通用式：</p>
      <span class="math-display">\[ \frac{d}{dx}\int_{\varphi_1(x)}^{\varphi_2(x)} f(t)\,dt = f(\varphi_2(x))\varphi_2'(x) - f(\varphi_1(x))\varphi_1'(x). \]</span>
      <div class="card card-rose">
        <div class="card-title">高频陷阱：被积函数里如果混进了 <span class="math-inline">\(x\)</span> 怎么办？</div>
        <p style="margin-bottom:0;">比如求 <span class="math-inline">\(\dfrac{d}{dx}\int_0^x (x - t)f(t)\,dt\)</span>，<strong>绝对不能直接把 <span class="math-inline">\(t\)</span> 换成 <span class="math-inline">\(x\)</span></strong>！必须先把不含 <span class="math-inline">\(t\)</span> 的因子 <span class="math-inline">\(x\)</span> 提到积分号外面，拆成 <span class="math-inline">\(x\int_0^x f(t)\,dt - \int_0^x t f(t)\,dt\)</span>，再用乘法求导法则，结果是 <span class="math-inline">\(\int_0^x f(t)\,dt\)</span>。</p>
      </div>
    </section>

    <section class="chapter-sec" id="sec-3">
      <h2 class="sec-title">5.3 不定积分与三大计算方法</h2>

      <h3 class="sub-title" id="sub-3-1">凑微分、换元法与分部积分的分工</h3>
      <table>
        <thead>
          <tr><th>方法</th><th>本质</th><th>什么长相的题该用它</th></tr>
        </thead>
        <tbody>
          <tr><td><strong>第一类换元（凑微分）</strong></td><td>链式法则倒着用：<span class="math-inline">\(\int f(u)u'\,dx = \int f(u)\,du\)</span></td><td>被积式里某一块的导数刚好出现在旁边，如 <span class="math-inline">\(\frac{\ln x}{x}\,dx = \ln x\,d(\ln x)\)</span></td></tr>
          <tr><td><strong>第二类换元</strong></td><td>主动设 <span class="math-inline">\(x = \varphi(t)\)</span> 把根号或分式消掉</td><td><span class="math-inline">\(\sqrt{a^2-x^2}\)</span> 令 <span class="math-inline">\(x=a\sin t\)</span>；<span class="math-inline">\(\sqrt{a^2+x^2}\)</span> 令 <span class="math-inline">\(x=a\tan t\)</span>；<span class="math-inline">\(\sqrt{x^2-a^2}\)</span> 令 <span class="math-inline">\(x=a\sec t\)</span>；复杂根式直接整体令 <span class="math-inline">\(t = \sqrt{\cdots}\)</span></td></tr>
          <tr><td><strong>分部积分</strong></td><td>乘积求导倒着用：<span class="math-inline">\(\int u\,dv = uv - \int v\,du\)</span></td><td>两类不同函数相乘，按<strong>“反、对、幂、指、三”</strong>把靠后的塞进 <span class="math-inline">\(dv\)</span>；单独的 <span class="math-inline">\(\ln x\)</span> 或 <span class="math-inline">\(\arctan x\)</span> 也常把 <span class="math-inline">\(1\cdot dx\)</span> 当作 <span class="math-inline">\(dv\)</span></td></tr>
        </tbody>
      </table>

      <h3 class="sub-title" id="sub-3-2">例题车间：凑微分、三角代换与循环分部</h3>
      <div class="example-box">
        <div class="example-head">例 5.1　求不定积分 <span class="math-inline">\(\int x \ln x \, dx\)</span>。</div>
        <p><span class="step-tag">思路</span>“幂 <span class="math-inline">\(\times\)</span> 对”，按“反对幂指三”，把幂函数 <span class="math-inline">\(x\)</span> 塞进微分 <span class="math-inline">\(d(\frac{1}{2}x^2)\)</span>，留着 <span class="math-inline">\(\ln x\)</span> 求导变成 <span class="math-inline">\(\frac{1}{x}\)</span>。</p>
        <p><span class="step-tag">解答</span>
        <span class="math-display">\[ \int x \ln x \, dx = \frac{1}{2}\int \ln x \, d(x^2) = \frac{1}{2}x^2\ln x - \frac{1}{2}\int x^2 \cdot \frac{1}{x}\,dx = \frac{1}{2}x^2\ln x - \frac{1}{4}x^2 + C. \]</span></p>
        <p><span class="step-tag lookback">回看</span>不定积分永远别忘写 <span class="math-inline">\(+ C\)</span>；做完随手求导验算一遍，能避开 90% 的系数符号错误。</p>
      </div>

      <div class="example-box">
        <div class="example-head">例 5.2　求不定积分 <span class="math-inline">\(I = \int e^x \sin x \, dx\)</span>（经典循环型）。</div>
        <p><span class="step-tag">思路</span><span class="math-inline">\(e^x\)</span> 和 <span class="math-inline">\(\sin x\)</span> 求导永远消不掉，但连续做两次分部积分后，右边会重新出现 <span class="math-inline">\(I\)</span> 本身，移项解方程即可！注意两次必须坚持把同一类函数塞进 <span class="math-inline">\(dv\)</span>，否则第二步会把第一步原样还原回去。</p>
        <p><span class="step-tag">解答</span>两次都把 <span class="math-inline">\(e^x\,dx = d(e^x)\)</span>：
        <span class="math-display">\[ I = \int \sin x\,d(e^x) = e^x\sin x - \int e^x\cos x\,dx = e^x\sin x - \left(e^x\cos x + \int e^x\sin x\,dx\right) = e^x(\sin x - \cos x) - I. \]</span>
        移项得 <span class="math-inline">\(2I = e^x(\sin x - \cos x)\)</span>，故 <span class="math-inline">\(I = \dfrac{1}{2}e^x(\sin x - \cos x) + C\)</span>。</p>
        <p><span class="step-tag lookback">回看</span>遇到“指数 <span class="math-inline">\(\times\)</span> 三角”或“<span class="math-inline">\(\sec^3 x\)</span>”这类怎么降都降不下去的积分，立刻想到做两次分部拼回原积分 <span class="math-inline">\(I\)</span>。</p>
      </div>
    </section>

    <section class="chapter-sec" id="sec-4">
      <h2 class="sec-title">5.4 反常积分：区间跑到无穷或出现瑕点</h2>
      <p>定积分原本要求“有限闭区间 + 被积函数有界”。打破前者得到<strong>无穷限反常积分</strong>，打破后者得到<strong>无界函数反常积分（瑕积分）</strong>，处理方法都是先扣掉无穷远或瑕点，算完常规定积分再取极限。</p>
      <div class="card card-teal">
        <div class="card-title">最常用的两把 <span class="math-inline">\(p\)</span>-积分标尺</div>
        <ul>
          <li><span class="math-inline">\(\int_1^{+\infty} \dfrac{dx}{x^p}\)</span>：<strong><span class="math-inline">\(p \gt 1\)</span> 收敛</strong>，<span class="math-inline">\(p \le 1\)</span> 发散（尾巴必须衰减得比 <span class="math-inline">\(\frac{1}{x}\)</span> 更快）。</li>
          <li><span class="math-inline">\(\int_0^1 \dfrac{dx}{x^p}\)</span>：<strong><span class="math-inline">\(p \lt 1\)</span> 收敛</strong>，<span class="math-inline">\(p \ge 1\)</span> 发散（在瑕点 0 处不能冲得太快）。</li>
        </ul>
      </div>
      <div class="card card-rose">
        <div class="card-title">千万别直接套牛顿–莱布尼茨公式的经典翻车</div>
        <p style="margin-bottom:0;">算 <span class="math-inline">\(\int_{-1}^{1} \dfrac{dx}{x^2}\)</span> 时，若直接套公式 <span class="math-inline">\(\left[-\frac{1}{x}\right]_{-1}^{1} = -2\)</span>，正函数的积分竟然算出了负数！错因在于 <span class="math-inline">\(x = 0\)</span> 是区间内部的瑕点，必须拆成 <span class="math-inline">\(\int_{-1}^0 + \int_0^1\)</span> 分别取极限，结果两者都发散到 <span class="math-inline">\(+\infty\)</span>。</p>
      </div>
    </section>

    <section class="chapter-sec" id="sec-5">
      <h2 class="sec-title">章末收束：题型反应表与过关自测</h2>
      <table>
        <thead>
          <tr><th>看到什么特征</th><th>第一反应</th></tr>
        </thead>
        <tbody>
          <tr><td>对称区间定积分 <span class="math-inline">\(\int_{-a}^a f(x)\,dx\)</span></td><td>先拆奇偶，奇函数直接写 0；被积函数含 <span class="math-inline">\(\sqrt{a^2-x^2}\)</span> 先想几何面积（半圆）</td></tr>
          <tr><td>定积分做换元 <span class="math-inline">\(x = \varphi(t)\)</span></td><td><strong>换元必换限</strong>，换完之后就不用再把 <span class="math-inline">\(t\)</span> 回代成 <span class="math-inline">\(x\)</span> 了</td></tr>
          <tr><td>求含变上限积分的 <span class="math-inline">\(0/0\)</span> 极限</td><td>洛必达法则配合变限积分求导，一步把积分号消掉</td></tr>
          <tr><td>区间内部有分母为零的点</td><td>先检查是不是瑕点，拆成两段反常积分，切忌盲套牛顿–莱布尼茨</td></tr>
        </tbody>
      </table>

      <h3 class="sub-title">过关自测（基础 3 题 + 进阶 3 题）</h3>
      <ol>
        <li><strong>[基础]</strong> 计算 <span class="math-inline">\(\int_0^{\pi/2} \sin^3 x \cos x \, dx\)</span>。</li>
        <li><strong>[基础]</strong> 计算 <span class="math-inline">\(\int_0^1 x e^x \, dx\)</span>。</li>
        <li><strong>[基础]</strong> 计算 <span class="math-inline">\(\int_{-2}^{2} \left(x^3\cos x + \sqrt{4 - x^2}\right) dx\)</span>。</li>
        <li><strong>[进阶]</strong> 求极限 <span class="math-inline">\(\lim_{x \to 0} \dfrac{\int_0^{x^2} \sin\sqrt{t}\,dt}{x^3}\)</span>。</li>
        <li><strong>[进阶]</strong> 计算反常积分 <span class="math-inline">\(\int_0^{+\infty} x e^{-x}\,dx\)</span>。</li>
        <li><strong>[进阶]</strong> 计算 <span class="math-inline">\(\int \dfrac{dx}{x(1 + \ln^2 x)}\)</span>。</li>
      </ol>
      <details class="answer">
        <summary>展开参考答案与关键步骤</summary>
        <ol>
          <li>凑微分 <span class="math-inline">\(\cos x\,dx = d(\sin x)\)</span>，得 <span class="math-inline">\(\left[\frac{1}{4}\sin^4 x\right]_0^{\pi/2} = \frac{1}{4}\)</span>。</li>
          <li>分部积分：<span class="math-inline">\([xe^x]_0^1 - \int_0^1 e^x\,dx = e - (e - 1) = 1\)</span>。</li>
          <li><span class="math-inline">\(x^3\cos x\)</span> 是奇函数积分为 0；<span class="math-inline">\(\sqrt{4-x^2}\)</span> 是半径为 2 的上半圆，面积为 <span class="math-inline">\(\frac{1}{2}\pi\cdot 2^2 = 2\pi\)</span>。</li>
          <li><span class="math-inline">\(0/0\)</span> 型用洛必达：分子求导得 <span class="math-inline">\(\sin(|x|)\cdot 2x\)</span>（<span class="math-inline">\(x\to 0^+\)</span> 时为 <span class="math-inline">\(2x\sin x\)</span>，注意 <span class="math-inline">\(x\to 0^-\)</span> 时 <span class="math-inline">\(\sqrt{x^2}=-x\)</span>，故极限需看单侧：右极限 <span class="math-inline">\(\frac{2}{3}\)</span>，左极限 <span class="math-inline">\(-\frac{2}{3}\)</span>，双侧极限不存在！这道题专门用来抓 <span class="math-inline">\(\sqrt{x^2}=|x|\)</span> 的坑）。</li>
          <li>分部积分：<span class="math-inline">\(\left[-xe^{-x}-e^{-x}\right]_0^{+\infty} = 0 - (-1) = 1\)</span>。</li>
          <li>凑微分 <span class="math-inline">\(\frac{dx}{x} = d(\ln x)\)</span>，得 <span class="math-inline">\(\int \frac{d(\ln x)}{1+\ln^2 x} = \arctan(\ln x) + C\)</span>。</li>
        </ol>
      </details>

      <div class="card card-teal">
        <div class="card-title">下一站：第 06 章《一元函数积分学的应用》</div>
        <p style="margin-bottom:0;">算熟积分之后，进入 <a href="第06章_一元函数积分学的应用.html">第06章_一元函数积分学的应用.html</a>，用微元法把面积、旋转体体积、弧长和变力做功串成同一套思路。</p>
      </div>
    </section>
  </main>
</div>

<button class="backtop" id="backtop" title="回到顶部" aria-label="回到顶部">↑</button>
<script>
(function () {
  var bar = document.getElementById('reading-progress'), backtop = document.getElementById('backtop');
  function onScroll() {
    var h = document.documentElement, max = h.scrollHeight - h.clientHeight;
    if (bar) bar.style.width = (max > 0 ? (h.scrollTop / max) * 100 : 0).toFixed(1) + '%';
    if (backtop) backtop.classList.toggle('show', h.scrollTop > 400);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  if (backtop) backtop.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
  onScroll();
})();

(function () {
  var cRm = document.getElementById('canvas-riemann'), selFn = document.getElementById('rm-fn');
  var selRule = document.getElementById('rm-rule'), rngN = document.getElementById('rm-n'), valN = document.getElementById('rm-n-val'), outRm = document.getElementById('rm-readout');
  function drawRiemann() {
    if (!cRm) return;
    var ctx = cRm.getContext('2d'), W = cRm.width, H = cRm.height;
    ctx.clearRect(0, 0, W, H);
    var n = parseInt(rngN.value, 10); valN.textContent = n;
    var kind = selFn.value, rule = selRule.value;
    var cfg = kind === 'x2' ? { a: 0, b: 2, ymax: 4.5, exact: 8 / 3, f: function (x) { return x * x; } }
      : kind === 'sin' ? { a: 0, b: Math.PI, ymax: 1.25, exact: 2, f: Math.sin }
      : { a: 0, b: 2, ymax: 3.8, exact: (Math.exp(1.2) - 1) / 0.6, f: function (x) { return Math.exp(0.6 * x); } };
    var padL = 56, padR = 30, padT = 24, padB = 38, pw = W - padL - padR, ph = H - padT - padB;
    function toX(x) { return padL + ((x - cfg.a) / (cfg.b - cfg.a)) * pw; }
    function toY(y) { return padT + ph - (y / cfg.ymax) * ph; }
    ctx.strokeStyle = '#9aa8a3'; ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(padL, padT); ctx.lineTo(padL, padT + ph); ctx.lineTo(W - padR, padT + ph); ctx.stroke();
    var dx = (cfg.b - cfg.a) / n, sum = 0;
    for (var i = 0; i < n; i++) {
      var x0 = cfg.a + i * dx, xi = rule === 'left' ? x0 : (rule === 'right' ? x0 + dx : x0 + dx / 2), h = cfg.f(xi);
      sum += h * dx;
      var rx = toX(x0), rw = toX(x0 + dx) - rx, ry = toY(h), rh = toY(0) - ry;
      ctx.fillStyle = 'rgba(21, 91, 85, 0.22)'; ctx.strokeStyle = '#155b55'; ctx.lineWidth = 1;
      ctx.fillRect(rx, ry, rw, rh); ctx.strokeRect(rx, ry, rw, rh);
    }
    ctx.strokeStyle = '#9a4e3c'; ctx.lineWidth = 2.8; ctx.beginPath();
    for (var s = 0; s <= 200; s++) {
      var x = cfg.a + (cfg.b - cfg.a) * (s / 200);
      if (s === 0) ctx.moveTo(toX(x), toY(cfg.f(x))); else ctx.lineTo(toX(x), toY(cfg.f(x)));
    }
    ctx.stroke();
    outRm.innerHTML = '<span style="color:#155b55;font-weight:700;">黎曼和：' + sum.toFixed(4) + '</span><span style="color:#9a4e3c;font-weight:700;">精确值：' + cfg.exact.toFixed(4) + '</span><span>误差：' + Math.abs(sum - cfg.exact).toFixed(4) + '</span>';
  }
  if (selFn) { selFn.addEventListener('change', drawRiemann); selRule.addEventListener('change', drawRiemann); rngN.addEventListener('input', drawRiemann); drawRiemann(); }

  var cFtc = document.getElementById('canvas-ftc'), rngFtc = document.getElementById('ftc-x'), valFtc = document.getElementById('ftc-x-val'), outFtc = document.getElementById('ftc-readout');
  function drawFtc() {
    if (!cFtc) return;
    var ctx = cFtc.getContext('2d'), W = cFtc.width, H = cFtc.height;
    ctx.clearRect(0, 0, W, H);
    var X = parseFloat(rngFtc.value); valFtc.textContent = X.toFixed(2);
    function f(t) { return Math.sin(t) + 1.2; }
    function F(x) { return 1 - Math.cos(x) + 1.2 * x; }
    var padL = 56, padR = 26, midY = H * 0.46, pw = W - padL - padR;
    function toX(t) { return padL + (t / 6.28) * pw; }
    function toYTop(y) { return midY - 12 - (y / 2.5) * (midY - 34); }
    function toYBot(y) { return H - 24 - (y / 9.5) * (H - midY - 46); }
    ctx.fillStyle = 'rgba(21,91,85,0.22)'; ctx.beginPath(); ctx.moveTo(toX(0), toYTop(0));
    for (var t = 0; t <= X; t += 0.04) ctx.lineTo(toX(t), toYTop(f(t)));
    ctx.lineTo(toX(X), toYTop(0)); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = '#155b55'; ctx.lineWidth = 2.4; ctx.beginPath();
    for (var t2 = 0; t2 <= 6.28; t2 += 0.04) { if (t2 === 0) ctx.moveTo(toX(t2), toYTop(f(t2))); else ctx.lineTo(toX(t2), toYTop(f(t2))); }
    ctx.stroke();
    ctx.strokeStyle = '#9a4e3c'; ctx.lineWidth = 2.4; ctx.beginPath(); ctx.moveTo(toX(X), toYTop(0)); ctx.lineTo(toX(X), toYTop(f(X))); ctx.stroke();
    ctx.strokeStyle = '#b7863e'; ctx.lineWidth = 2.5; ctx.beginPath();
    for (var t3 = 0; t3 <= 6.28; t3 += 0.04) { if (t3 === 0) ctx.moveTo(toX(t3), toYBot(F(t3))); else ctx.lineTo(toX(t3), toYBot(F(t3))); }
    ctx.stroke();
    var slope = f(X), yVal = F(X), dx = 0.65;
    ctx.strokeStyle = '#9a4e3c'; ctx.lineWidth = 2; ctx.beginPath();
    ctx.moveTo(toX(Math.max(0, X - dx)), toYBot(yVal - slope * Math.min(dx, X)));
    ctx.lineTo(toX(Math.min(6.28, X + dx)), toYBot(yVal + slope * Math.min(dx, 6.28 - X)));
    ctx.stroke();
    ctx.fillStyle = '#9a4e3c'; ctx.beginPath(); ctx.arc(toX(X), toYBot(yVal), 5, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#556560'; ctx.font = '12px sans-serif';
    ctx.fillText('上图：f(t) 与 [0, x] 阴影面积', padL, 18);
    ctx.fillText('下图：面积函数 Φ(x) 及切线（斜率 = f(x)）', padL, midY + 14);
    outFtc.innerHTML = '<span style="color:#155b55;font-weight:700;">高度 f(x) = ' + slope.toFixed(3) + '</span><span style="color:#b7863e;font-weight:700;">面积 Φ(x) = ' + yVal.toFixed(3) + '</span><span style="color:#9a4e3c;">切线斜率 Φ\'(x) = f(x)</span>';
  }
  if (rngFtc) { rngFtc.addEventListener('input', drawFtc); drawFtc(); }
})();
</script>
__MATHJAX_BUNDLE__
</body>
</html>
"""


def main() -> None:
    mj = extract_mathjax_bundle(REF_HTML)
    OUT_HTML.write_text(HTML_TEMPLATE.replace("__MATHJAX_BUNDLE__", mj), encoding="utf-8")
    print(f"已重写 {OUT_HTML.relative_to(REPO_ROOT)} ({OUT_HTML.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
