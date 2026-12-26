#!/usr/bin/env python3
"""
build_ch01_html.py
生成《高等数学·直觉讲义》第01章_函数与预备知识.html（深度重写版）。
"""

from __future__ import annotations
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
REF_HTML = REPO_ROOT / "高等数学/直觉讲义/第02章_极限与连续.html"
OUT_HTML = REPO_ROOT / "高等数学/直觉讲义/第01章_函数与预备知识.html"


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
<title>第01章 函数与预备知识｜高数直觉讲义</title>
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
  -webkit-font-smoothing: antialiased;
}
a { color: var(--teal); text-underline-offset: .18em; }
.progress { position: fixed; top: 0; left: 0; z-index: 50; height: 3px; width: 0; background: linear-gradient(90deg, var(--gold), #e2bd7e); }
.layout { display: grid; grid-template-columns: 304px minmax(0, 1fr); max-width: 1400px; margin: 0 auto; background: var(--paper); box-shadow: 0 24px 80px rgba(20,42,39,.16); }
.sidebar {
  position: sticky; top: 0; align-self: start; height: 100vh; overflow-y: auto;
  color: #e6f0eb; background: linear-gradient(180deg, #123f3b 0%, #0d302e 100%);
  padding: 34px 23px 26px;
}
.sidebar::before { content: "01"; position: absolute; right: 12px; top: 92px; font: 700 128px/1 Georgia, serif; color: rgba(255,255,255,.04); pointer-events: none; }
.brand { display: flex; align-items: center; gap: 11px; font-size: .76rem; letter-spacing: .16em; color: #b7d1c9; }
.brand-mark { display: inline-grid; place-items: center; width: 38px; height: 38px; border: 1px solid rgba(255,255,255,.45); border-radius: 50%; color: #f0d4a0; font: 700 .86rem Georgia, serif; }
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
.widget-controls select, .widget-controls button { padding: 5px 10px; border-radius: 6px; border: 1px solid var(--line); background: var(--white); color: var(--ink); font-family: inherit; cursor: pointer; }
.widget-controls button.active { background: var(--teal); color: #fff; border-color: var(--teal); }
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
    <div class="brand"><span class="brand-mark">01</span><span>高数直觉讲义</span></div>
    <p class="side-kicker">同济 · 第八版上册</p>
    <h2 class="side-title">第一章<br>函数与预备知识</h2>
    <p class="side-subtitle">中学学过函数，为什么大学还要重讲一遍？</p>
    <hr class="side-rule">
    <nav class="toc" aria-label="本册目录">
      <ol class="toc-list">
        <li class="toc-top"><a href="#sec-0">开胃菜：大学重新讲函数，到底在补什么？</a></li>
        <li class="toc-top"><a href="#sec-1">1.1 区间与邻域：为什么极限非要“挖掉中心点”</a>
          <ol class="toc-sub">
            <li><a href="#sub-1-1">把“在附近”翻译成不等式</a></li>
            <li><a href="#sub-1-2">为什么要多一个“去心”？</a></li>
          </ol>
        </li>
        <li class="toc-top"><a href="#sec-2">1.2 函数的概念与四个基本性质</a>
          <ol class="toc-sub">
            <li><a href="#sub-2-1">定义域不是形式主义</a></li>
            <li><a href="#sub-2-2">有界、单调、奇偶、周期：四个最常踩的坑</a></li>
            <li><a href="#sub-2-3">例题车间（一）：定义域与奇偶性判断</a></li>
          </ol>
        </li>
        <li class="toc-top"><a href="#sec-3">1.3 反函数与复合函数</a>
          <ol class="toc-sub">
            <li><a href="#sub-3-1">反函数：什么时候能“倒着算回去”</a></li>
            <li><a href="#sub-3-2">互动实验：原函数与反函数的对称关系</a></li>
            <li><a href="#sub-3-3">复合函数：拆层与定义域对接</a></li>
          </ol>
        </li>
        <li class="toc-top"><a href="#sec-4">1.4 基本初等函数与增长速度阶梯</a>
          <ol class="toc-sub">
            <li><a href="#sub-4-1">五类函数的图像性格与关键点</a></li>
            <li><a href="#sub-4-2">互动实验：参数变形与无穷大增速对比</a></li>
            <li><a href="#sub-4-3">例题车间（二）：反三角函数与分段函数</a></li>
          </ol>
        </li>
        <li class="toc-top"><a href="#sec-5">1.5 放缩不等式与极坐标</a>
          <ol class="toc-sub">
            <li><a href="#sub-5-1">后面证明极限绕不开的三条不等式</a></li>
            <li><a href="#sub-5-2">互动实验：极坐标曲线描点过程</a></li>
          </ol>
        </li>
        <li class="toc-top"><a href="#sec-6">章末收束：题型反应表、翻车清单与过关自测</a></li>
      </ol>
    </nav>
  </aside>

  <main class="main">
    <header class="hero">
      <span class="hero-tag">第一册 · 预备知识</span>
      <h1>第01章　函数与预备知识</h1>
      <p class="hero-lead">很多人大一第一节高数课听到“函数、区间、奇偶性”会直接走神，觉得这都是高中炒冷饭。其实大学重讲这一章，目标完全变了：高中把函数当成“算题用的表达式”，而微积分需要你用<strong>局域眼光（邻域）</strong>、<strong>全局估计（有界与不等式）</strong>和<strong>分层视角（复合与反函数）</strong>去看待函数。这一章把这些接口先对齐，后面学极限和求导才不会卡壳。</p>
    </header>

    <section class="chapter-sec" id="sec-0">
      <h2 class="sec-title">开胃菜：大学重新讲函数，到底在补什么？</h2>
      <p>翻开后面的第二章《极限与连续》，第一页就会撞上一串让人头皮发麻的记号：<span class="math-inline">\(\forall \varepsilon \gt 0, \exists \delta \gt 0\)</span>，当 <span class="math-inline">\(0 \lt |x - x_0| \lt \delta\)</span> 时有 <span class="math-inline">\(|f(x) - A| \lt \varepsilon\)</span>。如果你在第一章没有把“绝对值不等式表示距离”“去心邻域”“有界性”这些工具用顺手，到了第二章就会被迫同时应付新概念和新符号，两头顾不上。</p>
      <p>所以这一章只干四件实事：</p>
      <ol>
        <li>把日常语言里的“靠近某一点”翻译成<strong>邻域与去心邻域</strong>；</li>
        <li>重新校准<strong>有界、单调、奇偶、周期</strong>的严格边界，专门挑高中容易忽略的反例；</li>
        <li>把<strong>反函数与复合函数</strong>讲透——第三章反函数求导、链式法则、第五章换元积分全靠它们；</li>
        <li>把<strong>五类基本初等函数</strong>的图像、值域和增速顺序压进直觉，再顺手补上<strong>常用不等式</strong>与<strong>极坐标</strong>。</li>
      </ol>
    </section>

    <section class="chapter-sec" id="sec-1">
      <h2 class="sec-title">1.1 区间与邻域：为什么极限非要“挖掉中心点”</h2>

      <h3 class="sub-title" id="sub-1-1">把“在附近”翻译成不等式</h3>
      <p>在数轴上，两个数 <span class="math-inline">\(x\)</span> 和 <span class="math-inline">\(x_0\)</span> 之间的距离就是 <span class="math-inline">\(|x - x_0|\)</span>。如果想说“<span class="math-inline">\(x\)</span> 离 <span class="math-inline">\(x_0\)</span> 很近”，口语里“很近”没有标准，数学里必须给一个正数半径 <span class="math-inline">\(\delta \gt 0\)</span>：凡是距离严格小于 <span class="math-inline">\(\delta\)</span> 的点构成一个开区间 <span class="math-inline">\((x_0 - \delta, x_0 + \delta)\)</span>，叫做点 <span class="math-inline">\(x_0\)</span> 的 <strong><span class="math-inline">\(\delta\)</span> 邻域</strong>，记作 <span class="math-inline">\(U(x_0, \delta)\)</span>。</p>

      <h3 class="sub-title" id="sub-1-2">为什么要多一个“去心”？</h3>
      <p>看一个最常见的例子：<span class="math-inline">\(f(x) = \dfrac{\sin x}{x}\)</span>。当 <span class="math-inline">\(x = 0\)</span> 时，分母为零，函数根本没有定义。但只要 <span class="math-inline">\(x\)</span> 稍微偏离 0（不管是从左边还是右边），比值都非常接近 1。微积分研究极限时，关心的是“<strong>向 <span class="math-inline">\(x_0\)</span> 靠拢的过程中发生了什么</strong>”，而完全不在乎 <span class="math-inline">\(x_0\)</span> 这一点本身有没有定义、或者定义成什么奇怪的值。</p>
      <p>怎么把 <span class="math-inline">\(x = x_0\)</span> 这个点精准地从邻域里剔除出去？只需在 <span class="math-inline">\(|x - x_0| \lt \delta\)</span> 左边加一个 <span class="math-inline">\(0 \lt\)</span>：距离大于 0 就意味着 <span class="math-inline">\(x \ne x_0\)</span>。于是就得到了<strong>去心 <span class="math-inline">\(\delta\)</span> 邻域</strong>：</p>
      <span class="math-display">\[ \mathring{U}(x_0, \delta) = \{x \mid 0 \lt |x - x_0| \lt \delta\} = (x_0 - \delta, x_0) \cup (x_0, x_0 + \delta). \]</span>

      <table>
        <thead>
          <tr><th>名称</th><th>记号</th><th>等价不等式</th><th>人话翻译</th></tr>
        </thead>
        <tbody>
          <tr><td><span class="math-inline">\(x_0\)</span> 的 <span class="math-inline">\(\delta\)</span> 邻域</td><td><span class="math-inline">\(U(x_0, \delta)\)</span></td><td><span class="math-inline">\(|x - x_0| \lt \delta\)</span></td><td>以 <span class="math-inline">\(x_0\)</span> 为中点、左右各伸出 <span class="math-inline">\(\delta\)</span> 的开区间</td></tr>
          <tr><td>去心 <span class="math-inline">\(\delta\)</span> 邻域</td><td><span class="math-inline">\(\mathring{U}(x_0, \delta)\)</span></td><td><span class="math-inline">\(0 \lt |x - x_0| \lt \delta\)</span></td><td>同上，但把正中心 <span class="math-inline">\(x_0\)</span> 挖掉</td></tr>
          <tr><td>左 / 右去心邻域</td><td><span class="math-inline">\((x_0-\delta, x_0)\)</span> / <span class="math-inline">\((x_0, x_0+\delta)\)</span></td><td><span class="math-inline">\(x_0-\delta \lt x \lt x_0\)</span> 等</td><td>只从左侧或右侧逼近时使用（对应单侧极限）</td></tr>
        </tbody>
      </table>
    </section>

    <section class="chapter-sec" id="sec-2">
      <h2 class="sec-title">1.2 函数的概念与四个基本性质</h2>

      <h3 class="sub-title" id="sub-2-1">定义域不是形式主义</h3>
      <p>两个函数相等，要求<strong>定义域</strong>和<strong>对应法则</strong>完全一致。例如 <span class="math-inline">\(f(x) = \dfrac{x^2 - 1}{x - 1}\)</span> 与 <span class="math-inline">\(g(x) = x + 1\)</span>：虽然约分后长相一样，但前者在 <span class="math-inline">\(x = 1\)</span> 处没有定义，图像上少了一个点，所以它们不是同一个函数。平时做题约分消去公因式时，脑子里要自动补一句“前提是分母不为 0”。</p>
      <p>另外，教材里常出现<strong>分段函数</strong>（如符号函数 <span class="math-inline">\(\operatorname{sgn} x\)</span>、取整函数 <span class="math-inline">\([x]\)</span>、绝对值函数 <span class="math-inline">\(|x|\)</span>）。注意分段函数是<strong>一个函数</strong>，不是几个函数拼在一起；分段点往往是后面求极限、判断连续和可导的必考点。</p>

      <h3 class="sub-title" id="sub-2-2">有界、单调、奇偶、周期：四个最常踩的坑</h3>
      <table>
        <thead>
          <tr><th>性质</th><th>严格定义</th><th>常见误区与反例</th></tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>有界性</strong></td>
            <td>存在常数 <span class="math-inline">\(M \gt 0\)</span>，使对一切 <span class="math-inline">\(x \in X\)</span> 都有 <span class="math-inline">\(|f(x)| \le M\)</span></td>
            <td><strong>脱离开区间谈有界毫无意义。</strong><span class="math-inline">\(y = \dfrac{1}{x}\)</span> 在 <span class="math-inline">\([1, +\infty)\)</span> 上有界（<span class="math-inline">\(M=1\)</span>），但在 <span class="math-inline">\((0, 1]\)</span> 上无界；<span class="math-inline">\(y = x\sin x\)</span> 虽然乘了有界的 <span class="math-inline">\(\sin x\)</span>，但在 <span class="math-inline">\((-\infty, +\infty)\)</span> 上既无上界也无下界。</td>
          </tr>
          <tr>
            <td><strong>单调性</strong></td>
            <td>对区间 <span class="math-inline">\(I\)</span> 内任意 <span class="math-inline">\(x_1 \lt x_2\)</span>，有 <span class="math-inline">\(f(x_1) \le f(x_2)\)</span>（或 <span class="math-inline">\(\ge\)</span>）</td>
            <td><strong>不能把两个单调区间随便用“并集”连起来。</strong><span class="math-inline">\(y = \dfrac{1}{x}\)</span> 在 <span class="math-inline">\((-\infty, 0)\)</span> 和 <span class="math-inline">\((0, +\infty)\)</span> 上各自严格递减，但取 <span class="math-inline">\(x_1=-1 \lt x_2=1\)</span> 时却有 <span class="math-inline">\(f(-1)=-1 \lt f(1)=1\)</span>。</td>
          </tr>
          <tr>
            <td><strong>奇偶性</strong></td>
            <td>先要求定义域关于原点对称；偶：<span class="math-inline">\(f(-x)=f(x)\)</span>，奇：<span class="math-inline">\(f(-x)=-f(x)\)</span></td>
            <td><strong>忘记检查定义域对称性</strong>是最容易丢分的低级错。比如 <span class="math-inline">\(f(x)=x^2, x\in[-1,2]\)</span> 非奇非偶。另外，若奇函数在 <span class="math-inline">\(x=0\)</span> 处有定义，必有 <span class="math-inline">\(f(0)=0\)</span>。</td>
          </tr>
          <tr>
            <td><strong>周期性</strong></td>
            <td>存在正数 <span class="math-inline">\(T\)</span>，对所有 <span class="math-inline">\(x \in D\)</span> 有 <span class="math-inline">\(x\pm T \in D\)</span> 且 <span class="math-inline">\(f(x+T)=f(x)\)</span></td>
            <td><strong>并非所有周期函数都有最小正周期。</strong>常数函数 <span class="math-inline">\(f(x)=C\)</span> 以及狄利克雷函数 <span class="math-inline">\(D(x)\)</span>（有理数取 1、无理数取 0）都是周期函数，但不存在最小正周期。</td>
          </tr>
        </tbody>
      </table>

      <h3 class="sub-title" id="sub-2-3">例题车间（一）：定义域与奇偶性判断</h3>
      <div class="example-box">
        <div class="example-head">例 1.1　求函数 <span class="math-inline">\(y = \dfrac{1}{\sqrt{9 - x^2}} + \arcsin\dfrac{x - 1}{2}\)</span> 的自然定义域。</div>
        <p><span class="step-tag">思路</span>自然定义域就是“让式子里每个零件都合法的 <span class="math-inline">\(x\)</span> 的交集”。这里有两个约束：偶次根号在分母里（要求内部严格大于 0），以及 <span class="math-inline">\(\arcsin\)</span> 的输入必须落在 <span class="math-inline">\([-1, 1]\)</span>。</p>
        <p><span class="step-tag">解答</span>列出不等式组：
        <span class="math-display">\[ \begin{cases} 9 - x^2 \gt 0 \\ -1 \le \dfrac{x - 1}{2} \le 1 \end{cases} \implies \begin{cases} -3 \lt x \lt 3 \\ -1 \le x \le 3 \end{cases} \]</span>
        取交集，注意 <span class="math-inline">\(x = 3\)</span> 被第一条严格不等式排除了，因此定义域为 <span class="math-inline">\([-1, 3)\)</span>。</p>
        <p><span class="step-tag lookback">回看</span>端点开闭是这类题最容易出错的地方。写完答案后，习惯性把两个端点 <span class="math-inline">\(-1\)</span> 和 <span class="math-inline">\(3\)</span> 代回原式验一遍，三秒钟就能防住低级失误。</p>
      </div>

      <div class="example-box">
        <div class="example-head">例 1.2　判断 <span class="math-inline">\(f(x) = \ln\left(x + \sqrt{x^2 + 1}\right)\)</span> 的奇偶性。</div>
        <p><span class="step-tag">思路</span>直接拿 <span class="math-inline">\(f(-x)\)</span> 和 <span class="math-inline">\(f(x)\)</span> 对比不太直观，但对数函数把乘法变成加法，所以算 <span class="math-inline">\(f(x) + f(-x)\)</span> 往往一眼出结果。</p>
        <p><span class="step-tag">解答</span>对任意实数 <span class="math-inline">\(x\)</span>，都有 <span class="math-inline">\(\sqrt{x^2 + 1} \gt |x| \ge -x\)</span>，所以真数恒正，定义域为 <span class="math-inline">\((-\infty, +\infty)\)</span>，关于原点对称。再计算：
        <span class="math-display">\[ f(x) + f(-x) = \ln\left[\left(\sqrt{x^2+1} + x\right)\left(\sqrt{x^2+1} - x\right)\right] = \ln\left((x^2+1) - x^2\right) = \ln 1 = 0. \]</span>
        故 <span class="math-inline">\(f(-x) = -f(x)\)</span>，<span class="math-inline">\(f(x)\)</span> 是<strong>奇函数</strong>。</p>
        <p><span class="step-tag lookback">回看</span>这个函数在第五章不定积分里会频繁出现（它就是 <span class="math-inline">\(\int \frac{dx}{\sqrt{x^2+1}}\)</span> 的原函数，即反双曲正弦 <span class="math-inline">\(\operatorname{arsinh} x\)</span>）。记住它是奇函数，以后碰到对称区间定积分可以直接秒杀为 0。</p>
      </div>
    </section>

    <section class="chapter-sec" id="sec-3">
      <h2 class="sec-title">1.3 反函数与复合函数</h2>

      <h3 class="sub-title" id="sub-3-1">反函数：什么时候能“倒着算回去”</h3>
      <p>函数 <span class="math-inline">\(y = f(x)\)</span> 允许不同的 <span class="math-inline">\(x\)</span> 算出同一个 <span class="math-inline">\(y\)</span>（比如 <span class="math-inline">\(y = x^2\)</span> 中，<span class="math-inline">\(x=2\)</span> 和 <span class="math-inline">\(x=-2\)</span> 都给出 <span class="math-inline">\(y=4\)</span>）。但如果你想反过来问“输出是 4，输入是谁？”，答案就不唯一了。因此，<strong>只有一一映射（特别地，严格单调函数）才存在反函数</strong>。</p>
      <p>在同一个直角坐标系里，习惯把自变量仍记作 <span class="math-inline">\(x\)</span>、因变量记作 <span class="math-inline">\(y\)</span>，也就是把 <span class="math-inline">\(x = f^{-1}(y)\)</span> 改写成 <span class="math-inline">\(y = f^{-1}(x)\)</span>。这一步字母互换在几何上等价于交换横纵坐标，所以两条曲线必然关于直线 <span class="math-inline">\(y = x\)</span> 对称。</p>

      <h3 class="sub-title" id="sub-3-2">互动实验：原函数与反函数的对称关系</h3>
      <div class="widget">
        <div class="widget-head">
          <span class="widget-title">实验一：观察点 <span class="math-inline">\(P(x_0, y_0)\)</span> 与对称点 <span class="math-inline">\(Q(y_0, x_0)\)</span></span>
        </div>
        <p class="widget-note">切换不同函数并拖动 <span class="math-inline">\(x_0\)</span>：注意 <span class="math-inline">\(y = x^2\)</span> 必须先限制在 <span class="math-inline">\(x \ge 0\)</span> 才能拥有反函数 <span class="math-inline">\(y = \sqrt{x}\)</span>；另外观察切线斜率的关系——原曲线越陡的地方，反函数曲线反而越平缓，这就是第三章“反函数导数互为倒数”的几何来源。</p>
        <div class="widget-controls">
          <label>选择函数：
            <select id="inv-func">
              <option value="sq">y = x² (x ≥ 0) ↔ y = √x</option>
              <option value="exp">y = e^(0.7x) ↔ y = (1/0.7) ln x</option>
              <option value="cube">y = x³ / 3 ↔ y = ∛(3x)</option>
            </select>
          </label>
          <label>测试点 x₀：<input type="range" id="inv-x" min="0.2" max="2.2" step="0.05" value="1.2"><span id="inv-x-val">1.20</span></label>
        </div>
        <canvas class="interactive-canvas" id="canvas-inv" width="720" height="340"></canvas>
        <div class="widget-readout" id="inv-readout"></div>
      </div>

      <h3 class="sub-title" id="sub-3-3">复合函数：拆层与定义域对接</h3>
      <p>把 <span class="math-inline">\(u = g(x)\)</span> 代入 <span class="math-inline">\(y = f(u)\)</span> 得到 <span class="math-inline">\(y = f[g(x)]\)</span>，能否复合成功取决于一个条件：内层函数的值域 <span class="math-inline">\(R_g\)</span> 与外层函数的定义域 <span class="math-inline">\(D_f\)</span> 必须有交集（<span class="math-inline">\(R_g \cap D_f \ne \varnothing\)</span>）。</p>
      <div class="card card-rose">
        <div class="card-title">反例排雷：写得出来的式子不一定构成函数</div>
        <p style="margin-bottom:0;">比如 <span class="math-inline">\(y = \arcsin(2 + x^2)\)</span>，因为 <span class="math-inline">\(2 + x^2 \ge 2\)</span>，永远落不进 <span class="math-inline">\(\arcsin\)</span> 的定义域 <span class="math-inline">\([-1, 1]\)</span>，所以它无法复合成实函数。做第三章链式求导前，也要练熟把复杂函数拆层，例如 <span class="math-inline">\(y = \ln\cos(3x+1)\)</span> 拆成 <span class="math-inline">\(y=\ln u, \; u=\cos v, \; v=3x+1\)</span> 三层。</p>
      </div>
    </section>

    <section class="chapter-sec" id="sec-4">
      <h2 class="sec-title">1.4 基本初等函数与增长速度阶梯</h2>

      <h3 class="sub-title" id="sub-4-1">五类函数的图像性格与关键点</h3>
      <p>大学高数上册见到的绝大多数函数，都是由<strong>幂函数、指数函数、对数函数、三角函数、反三角函数</strong>经有限次四则运算和复合拼出来的（称为<strong>初等函数</strong>）。有几个高频关键特征必须脱口而出：</p>
      <table>
        <thead>
          <tr><th>函数族</th><th>必须记牢的图像与边界</th><th>后续章节的常见用法</th></tr>
        </thead>
        <tbody>
          <tr><td><strong>幂函数</strong> <span class="math-inline">\(x^\alpha\)</span></td><td>都过 <span class="math-inline">\((1,1)\)</span>；<span class="math-inline">\(\alpha \gt 0\)</span> 时在 <span class="math-inline">\((0,+\infty)\)</span> 递增，<span class="math-inline">\(\alpha \lt 0\)</span> 时递减</td><td>无穷小/无穷大阶数比较的标准标尺</td></tr>
          <tr><td><strong>指数函数</strong> <span class="math-inline">\(a^x\)</span></td><td>值域 <span class="math-inline">\((0,+\infty)\)</span>，过 <span class="math-inline">\((0,1)\)</span>；底数 <span class="math-inline">\(a \gt 1\)</span> 与 <span class="math-inline">\(0 \lt a \lt 1\)</span> 单调性相反</td><td><span class="math-inline">\(e^x\)</span> 求导不变；<span class="math-inline">\(x \to -\infty\)</span> 时 <span class="math-inline">\(e^x \to 0\)</span>，注意区分 <span class="math-inline">\(+\infty\)</span> 与 <span class="math-inline">\(-\infty\)</span></td></tr>
          <tr><td><strong>对数函数</strong> <span class="math-inline">\(\log_a x\)</span></td><td>定义域 <span class="math-inline">\((0,+\infty)\)</span>，过 <span class="math-inline">\((1,0)\)</span>，与 <span class="math-inline">\(a^x\)</span> 互为反函数</td><td><span class="math-inline">\(x \to +\infty\)</span> 时涨得比任何正幂 <span class="math-inline">\(x^\varepsilon\)</span> 都慢</td></tr>
          <tr><td><strong>三角函数</strong></td><td><span class="math-inline">\(|\sin x|\le 1, |\cos x|\le 1\)</span>；<span class="math-inline">\(\tan x\)</span> 在 <span class="math-inline">\(\pm\frac{\pi}{2}\)</span> 处有铅直渐近线</td><td>有界函数乘无穷小仍为无穷小；<span class="math-inline">\(x\to 0\)</span> 时 <span class="math-inline">\(\sin x \sim x\)</span></td></tr>
          <tr><td><strong>反三角函数</strong></td><td><span class="math-inline">\(\arcsin x \in [-\frac{\pi}{2}, \frac{\pi}{2}]\)</span>；<span class="math-inline">\(\arccos x \in [0, \pi]\)</span>；<span class="math-inline">\(\arctan x \in (-\frac{\pi}{2}, \frac{\pi}{2})\)</span></td><td><span class="math-inline">\(\arctan x\)</span> 在 <span class="math-inline">\(x\to +\infty\)</span> 趋于 <span class="math-inline">\(\frac{\pi}{2}\)</span>，在 <span class="math-inline">\(x\to -\infty\)</span> 趋于 <span class="math-inline">\(-\frac{\pi}{2}\)</span>，常考左右极限不等</td></tr>
        </tbody>
      </table>

      <h3 class="sub-title" id="sub-4-2">互动实验：参数变形与无穷大增速对比</h3>
      <div class="widget">
        <div class="widget-head">
          <span class="widget-title">实验二：三角函数变形器 / 无穷大增速对比</span>
        </div>
        <p class="widget-note">在“波形变形器”里调大 <span class="math-inline">\(\omega\)</span>，观察图像是怎样被横向压紧的；切到“增速对比”，直观感受为什么当 <span class="math-inline">\(x \to +\infty\)</span> 时，总有 <span class="math-inline">\(\ln x \ll x \ll x^2 \ll 2^x\)</span>。</p>
        <div class="widget-controls">
          <button type="button" id="mode-wave" class="active">波形变形器</button>
          <button type="button" id="mode-race">增速对比 (ln x, x, x², 2ˣ)</button>
          <span id="wave-sliders" style="display:inline-flex;flex-wrap:wrap;gap:12px;">
            <label>A=<input type="range" id="w-a" min="0.5" max="2.5" step="0.1" value="1.2"><span id="w-a-v">1.2</span></label>
            <label>ω=<input type="range" id="w-w" min="0.5" max="3" step="0.1" value="1.0"><span id="w-w-v">1.0</span></label>
            <label>φ=<input type="range" id="w-p" min="-3.14" max="3.14" step="0.1" value="0"><span id="w-p-v">0.0</span></label>
          </span>
        </div>
        <canvas class="interactive-canvas" id="canvas-elem" width="720" height="340"></canvas>
        <div class="widget-readout" id="elem-readout"></div>
      </div>

      <h3 class="sub-title" id="sub-4-3">例题车间（二）：反三角函数与分段函数复合</h3>
      <div class="example-box">
        <div class="example-head">例 1.3　化简 <span class="math-inline">\(\arcsin(\sin 2)\)</span>（注意 2 是弧度，不是角度）。</div>
        <p><span class="step-tag">思路</span>最容易顺手写错成 2！但 <span class="math-inline">\(\arcsin\)</span> 的输出必须落在 <span class="math-inline">\([-\frac{\pi}{2}, \frac{\pi}{2}] \approx [-1.57, 1.57]\)</span> 内，而 <span class="math-inline">\(2 \gt 1.57\)</span>，已经超界了，必须用诱导公式把角折回主值区间。</p>
        <p><span class="step-tag">解答</span>因为 <span class="math-inline">\(\sin 2 = \sin(\pi - 2)\)</span>，且 <span class="math-inline">\(\pi - 2 \approx 1.14 \in [-\frac{\pi}{2}, \frac{\pi}{2}]\)</span>，所以：
        <span class="math-display">\[ \arcsin(\sin 2) = \arcsin(\sin(\pi - 2)) = \pi - 2. \]</span></p>
        <p><span class="step-tag lookback">回看</span>只有当 <span class="math-inline">\(x \in [-\frac{\pi}{2}, \frac{\pi}{2}]\)</span> 时才有 <span class="math-inline">\(\arcsin(\sin x) = x\)</span>；反之 <span class="math-inline">\(\sin(\arcsin x) = x\)</span> 对所有 <span class="math-inline">\(x \in [-1, 1]\)</span> 恒成立。两者不要混为一谈。</p>
      </div>
    </section>

    <section class="chapter-sec" id="sec-5">
      <h2 class="sec-title">1.5 放缩不等式与极坐标</h2>

      <h3 class="sub-title" id="sub-5-1">后面证明极限绕不开的三条不等式</h3>
      <ul>
        <li><strong>三角不等式</strong>：<span class="math-inline">\(||a| - |b|| \le |a \pm b| \le |a| + |b|\)</span>。在第二章 <span class="math-inline">\(\varepsilon\)</span>-<span class="math-inline">\(\delta\)</span> 证明中，用来把一坨和式的绝对值拆开放大。</li>
        <li><strong>均值不等式</strong>：对正数 <span class="math-inline">\(a_1,\dots,a_n\)</span>，调和平均 <span class="math-inline">\(\le\)</span> 几何平均 <span class="math-inline">\(\le\)</span> 算术平均 <span class="math-inline">\(\le\)</span> 平方平均，常用来配合单调有界准则证明数列极限存在。</li>
        <li><strong>伯努利不等式</strong>：当 <span class="math-inline">\(x \gt -1\)</span> 且 <span class="math-inline">\(n \in \mathbb{N}^+\)</span> 时，<span class="math-inline">\((1 + x)^n \ge 1 + nx\)</span>。证明 <span class="math-inline">\(\lim_{n\to\infty} \sqrt[n]{a} = 1 \; (a \gt 0)\)</span> 时直接派上用场。</li>
      </ul>

      <h3 class="sub-title" id="sub-5-2">互动实验：极坐标曲线描点过程</h3>
      <p>极坐标不用横纵坐标，而是用极角 <span class="math-inline">\(\theta\)</span> 和极径 <span class="math-inline">\(r\)</span> 定位平面上的点，转换关系为 <span class="math-inline">\(x = r\cos\theta, \; y = r\sin\theta\)</span>。第六章算心形线、玫瑰线面积和弧长时会大量用到极坐标，提前看清曲线是怎么随 <span class="math-inline">\(\theta\)</span> 扫出来的，后面定积分上下限就不会找错。</p>
      <div class="widget">
        <div class="widget-head">
          <span class="widget-title">实验三：极坐标曲线扫描过程</span>
        </div>
        <p class="widget-note">切换“四叶玫瑰线”并慢慢拖动 <span class="math-inline">\(\theta\)</span>：留意当 <span class="math-inline">\(\cos(2\theta) \lt 0\)</span> 时，点实际上落在了射线的反向延长线上——这也是为什么画玫瑰线时 <span class="math-inline">\(\theta\)</span> 走完 <span class="math-inline">\(2\pi\)</span> 刚好扫出四片花瓣。</p>
        <div class="widget-controls">
          <label>曲线类型：
            <select id="polar-type">
              <option value="cardioid">心形线 r = 1 + cos θ</option>
              <option value="rose4">四叶玫瑰线 r = cos(2θ)</option>
              <option value="spiral">阿基米德螺线 r = 0.25θ</option>
            </select>
          </label>
          <label>扫描角 θ：<input type="range" id="polar-theta" min="0" max="6.28" step="0.04" value="6.28"><span id="polar-theta-v">2.00π</span></label>
        </div>
        <canvas class="interactive-canvas" id="canvas-polar" width="720" height="340"></canvas>
        <div class="widget-readout" id="polar-readout"></div>
      </div>
    </section>

    <section class="chapter-sec" id="sec-6">
      <h2 class="sec-title">章末收束：题型反应表、翻车清单与过关自测</h2>

      <h3 class="sub-title">题型反应表</h3>
      <table>
        <thead>
          <tr><th>看到什么特征</th><th>第一反应</th></tr>
        </thead>
        <tbody>
          <tr><td>求自然定义域</td><td>逐项列不等式（分母非零、偶次根号非负、对数真数正、反三角在 <span class="math-inline">\([-1,1]\)</span>）后取交集，最后单验端点</td></tr>
          <tr><td>已知 <span class="math-inline">\(f(\varphi(x))\)</span> 求 <span class="math-inline">\(f(x)\)</span></td><td>换元令 <span class="math-inline">\(t = \varphi(x)\)</span> 反解 <span class="math-inline">\(x\)</span>，同时顺手标出 <span class="math-inline">\(t\)</span> 的取值范围（即 <span class="math-inline">\(f\)</span> 的定义域）</td></tr>
          <tr><td>判断对数复合函数的奇偶性</td><td>先查定义域是否关于原点对称，再算 <span class="math-inline">\(f(x) + f(-x)\)</span> 看能否凑成 <span class="math-inline">\(\ln 1 = 0\)</span></td></tr>
          <tr><td>含 <span class="math-inline">\(\arctan x\)</span> 或 <span class="math-inline">\(e^{1/x}\)</span> 的问题</td><td>警觉左右两侧趋势不同（<span class="math-inline">\(+\infty\)</span> 与 <span class="math-inline">\(-\infty\)</span> 结果完全不一样）</td></tr>
        </tbody>
      </table>

      <h3 class="sub-title">过关自测（基础 3 题 + 进阶 3 题）</h3>
      <ol>
        <li><strong>[基础]</strong> 求函数 <span class="math-inline">\(y = \sqrt{4 - x^2} + \ln(x + 1)\)</span> 的自然定义域。</li>
        <li><strong>[基础]</strong> 已知 <span class="math-inline">\(f(x - 1) = x^2 - 2x + 3\)</span>，求 <span class="math-inline">\(f(x)\)</span>。</li>
        <li><strong>[基础]</strong> 设 <span class="math-inline">\(f(x) = \dfrac{e^x - 1}{e^x + 1}\)</span>，判断其奇偶性并求其反函数。</li>
        <li><strong>[进阶]</strong> 已知 <span class="math-inline">\(f(x) + 2f\!\left(\dfrac{1}{x}\right) = 3x \; (x \ne 0)\)</span>，求 <span class="math-inline">\(f(x)\)</span> 的解析式。</li>
        <li><strong>[进阶]</strong> 证明：定义在对称区间 <span class="math-inline">\((-l, l)\)</span> 上的任意函数 <span class="math-inline">\(f(x)\)</span>，均可唯一地写成一个偶函数与一个奇函数之和。</li>
        <li><strong>[进阶]</strong> 把极坐标方程 <span class="math-inline">\(r = 2a\cos\theta \; (a \gt 0)\)</span> 化为直角坐标方程，并说明它是什么曲线。</li>
      </ol>
      <details class="answer">
        <summary>展开参考答案与关键步骤</summary>
        <ol>
          <li>由 <span class="math-inline">\(4 - x^2 \ge 0\)</span> 且 <span class="math-inline">\(x + 1 \gt 0\)</span>，取交集得 <span class="math-inline">\((-1, 2]\)</span>。</li>
          <li>令 <span class="math-inline">\(t = x - 1 \implies x = t + 1\)</span>，代入得 <span class="math-inline">\(f(t) = (t+1)^2 - 2(t+1) + 3 = t^2 + 2\)</span>，故 <span class="math-inline">\(f(x) = x^2 + 2\)</span>。</li>
          <li><span class="math-inline">\(f(-x) = \dfrac{e^{-x}-1}{e^{-x}+1} = \dfrac{1-e^x}{1+e^x} = -f(x)\)</span>，为奇函数；由 <span class="math-inline">\(y(e^x+1)=e^x-1 \implies e^x=\dfrac{1+y}{1-y}\)</span>，得反函数 <span class="math-inline">\(y = \ln\dfrac{1+x}{1-x}, \; x \in (-1, 1)\)</span>。</li>
          <li>将原式中的 <span class="math-inline">\(x\)</span> 换为 <span class="math-inline">\(\frac{1}{x}\)</span> 得 <span class="math-inline">\(f(\frac{1}{x}) + 2f(x) = \frac{3}{x}\)</span>，与原式消去 <span class="math-inline">\(f(\frac{1}{x})\)</span>，解得 <span class="math-inline">\(f(x) = \dfrac{2}{x} - x\)</span>。</li>
          <li>构造 <span class="math-inline">\(g(x)=\frac{f(x)+f(-x)}{2}\)</span>（偶）和 <span class="math-inline">\(h(x)=\frac{f(x)-f(-x)}{2}\)</span>（奇），满足 <span class="math-inline">\(f=g+h\)</span>。若另有分解 <span class="math-inline">\(f=g_1+h_1\)</span>，用 <span class="math-inline">\(-x\)</span> 代入联立即可解出 <span class="math-inline">\(g_1=g, h_1=h\)</span>。</li>
          <li>两边同乘 <span class="math-inline">\(r\)</span> 得 <span class="math-inline">\(r^2 = 2ar\cos\theta \implies x^2 + y^2 = 2ax\)</span>，配方为 <span class="math-inline">\((x - a)^2 + y^2 = a^2\)</span>，是圆心在 <span class="math-inline">\((a, 0)\)</span>、半径为 <span class="math-inline">\(a\)</span> 的圆。</li>
        </ol>
      </details>

      <div class="card card-teal">
        <div class="card-title">下一站：第 02 章《极限与连续》</div>
        <p style="margin-bottom:0;">预备工具齐了。接下来进入 <a href="第02章_极限与连续.html">第02章_极限与连续.html</a>，用这里刚练过的去心邻域和绝对值放缩，去啃下整个微积分的第一块硬骨头——极限。</p>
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

(function () {
  var cInv = document.getElementById('canvas-inv');
  var selInv = document.getElementById('inv-func');
  var rngInv = document.getElementById('inv-x');
  var valInv = document.getElementById('inv-x-val');
  var outInv = document.getElementById('inv-readout');
  function drawInv() {
    if (!cInv) return;
    var ctx = cInv.getContext('2d'), W = cInv.width, H = cInv.height;
    ctx.clearRect(0, 0, W, H);
    var mode = selInv.value, x0 = parseFloat(rngInv.value);
    valInv.textContent = x0.toFixed(2);
    var ox = W * 0.32, oy = H * 0.72, scale = 58;
    function toX(x) { return ox + x * scale; }
    function toY(y) { return oy - y * scale; }
    ctx.strokeStyle = '#ebe5d8'; ctx.lineWidth = 1;
    for (var g = -4; g <= 9; g++) {
      ctx.beginPath(); ctx.moveTo(toX(g), 0); ctx.lineTo(toX(g), H); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, toY(g)); ctx.lineTo(W, toY(g)); ctx.stroke();
    }
    ctx.strokeStyle = '#9aa8a3'; ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(0, oy); ctx.lineTo(W, oy); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(ox, 0); ctx.lineTo(ox, H); ctx.stroke();
    ctx.save(); ctx.setLineDash([6, 5]); ctx.strokeStyle = '#b7863e'; ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.moveTo(toX(-3), toY(-3)); ctx.lineTo(toX(6), toY(6)); ctx.stroke(); ctx.restore();
    function f(x) { return mode === 'sq' ? x * x : (mode === 'exp' ? Math.exp(x * 0.7) : (x * x * x) / 3); }
    function finv(y) { return mode === 'sq' ? Math.sqrt(Math.max(0, y)) : (mode === 'exp' ? Math.log(Math.max(0.02, y)) / 0.7 : Math.cbrt(3 * y)); }
    ctx.strokeStyle = '#155b55'; ctx.lineWidth = 2.6; ctx.beginPath();
    var startX = mode === 'sq' ? 0 : -2.6;
    for (var x = startX; x <= 4.5; x += 0.03) {
      if (x === startX) ctx.moveTo(toX(x), toY(f(x))); else ctx.lineTo(toX(x), toY(f(x)));
    }
    ctx.stroke();
    ctx.strokeStyle = '#9a4e3c'; ctx.lineWidth = 2.6; ctx.beginPath();
    var startY = mode === 'exp' ? 0.15 : (mode === 'sq' ? 0 : -2.6), first = true;
    for (var u = startY; u <= 6.2; u += 0.03) {
      if (first) { ctx.moveTo(toX(u), toY(finv(u))); first = false; } else ctx.lineTo(toX(u), toY(finv(u)));
    }
    ctx.stroke();
    var y0 = f(x0);
    ctx.save(); ctx.setLineDash([4, 4]); ctx.strokeStyle = '#66736e'; ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(toX(x0), toY(y0)); ctx.lineTo(toX(y0), toY(x0)); ctx.stroke(); ctx.restore();
    ctx.fillStyle = '#155b55'; ctx.beginPath(); ctx.arc(toX(x0), toY(y0), 5.5, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#9a4e3c'; ctx.beginPath(); ctx.arc(toX(y0), toY(x0), 5.5, 0, Math.PI * 2); ctx.fill();
    outInv.innerHTML =
      '<span style="color:#155b55;font-weight:700;">原函数 P(' + x0.toFixed(2) + ', ' + y0.toFixed(2) + ')</span>' +
      '<span style="color:#9a4e3c;font-weight:700;">反函数 Q(' + y0.toFixed(2) + ', ' + x0.toFixed(2) + ')</span>' +
      '<span style="color:#b7863e;">对称轴 y = x</span>';
  }
  if (selInv) { selInv.addEventListener('change', drawInv); rngInv.addEventListener('input', drawInv); drawInv(); }

  var cElem = document.getElementById('canvas-elem');
  var btnWave = document.getElementById('mode-wave'), btnRace = document.getElementById('mode-race');
  var waveSliders = document.getElementById('wave-sliders');
  var rA = document.getElementById('w-a'), rW = document.getElementById('w-w'), rP = document.getElementById('w-p');
  var outElem = document.getElementById('elem-readout'), elemMode = 'wave';
  function drawElem() {
    if (!cElem) return;
    var ctx = cElem.getContext('2d'), W = cElem.width, H = cElem.height;
    ctx.clearRect(0, 0, W, H);
    if (elemMode === 'wave') {
      var A = parseFloat(rA.value), w = parseFloat(rW.value), p = parseFloat(rP.value);
      document.getElementById('w-a-v').textContent = A.toFixed(1);
      document.getElementById('w-w-v').textContent = w.toFixed(1);
      document.getElementById('w-p-v').textContent = p.toFixed(1);
      var ox = W / 2, oy = H / 2, sx = 52, sy = 52;
      ctx.strokeStyle = '#ebe5d8'; ctx.lineWidth = 1;
      for (var gx = -6; gx <= 6; gx++) { ctx.beginPath(); ctx.moveTo(ox + gx * sx, 0); ctx.lineTo(ox + gx * sx, H); ctx.stroke(); }
      ctx.strokeStyle = '#9aa8a3'; ctx.lineWidth = 1.3;
      ctx.beginPath(); ctx.moveTo(0, oy); ctx.lineTo(W, oy); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(ox, 0); ctx.lineTo(ox, H); ctx.stroke();
      ctx.strokeStyle = 'rgba(183,134,62,0.5)'; ctx.lineWidth = 1.6; ctx.beginPath();
      for (var x = -6.5; x <= 6.5; x += 0.04) { if (x === -6.5) ctx.moveTo(ox + x * sx, oy - Math.sin(x) * sy); else ctx.lineTo(ox + x * sx, oy - Math.sin(x) * sy); }
      ctx.stroke();
      ctx.strokeStyle = '#155b55'; ctx.lineWidth = 2.8; ctx.beginPath();
      for (var x2 = -6.5; x2 <= 6.5; x2 += 0.03) { if (x2 === -6.5) ctx.moveTo(ox + x2 * sx, oy - A * Math.sin(w * x2 + p) * sy); else ctx.lineTo(ox + x2 * sx, oy - A * Math.sin(w * x2 + p) * sy); }
      ctx.stroke();
      outElem.innerHTML = '<span style="color:#155b55;font-weight:700;">y = ' + A.toFixed(1) + ' sin(' + w.toFixed(1) + 'x + ' + p.toFixed(1) + ')</span><span>周期 T = 2π/ω ≈ ' + (2 * Math.PI / w).toFixed(2) + '</span><span style="color:#b7863e;">参考线：y = sin x</span>';
    } else {
      var ox2 = 54, oy2 = H - 36, sx2 = 95, sy2 = 9.5;
      ctx.strokeStyle = '#9aa8a3'; ctx.lineWidth = 1.3;
      ctx.beginPath(); ctx.moveTo(ox2, 16); ctx.lineTo(ox2, oy2); ctx.lineTo(W - 20, oy2); ctx.stroke();
      var curves = [
        { name: 'ln x', color: '#66736e', fn: Math.log },
        { name: 'x', color: '#b7863e', fn: function (x) { return x; } },
        { name: 'x²', color: '#155b55', fn: function (x) { return x * x; } },
        { name: '2ˣ', color: '#9a4e3c', fn: function (x) { return Math.pow(2, x); } }
      ];
      curves.forEach(function (c) {
        ctx.strokeStyle = c.color; ctx.lineWidth = 2.5; ctx.beginPath();
        var started = false;
        for (var x = 0.2; x <= 6.4; x += 0.04) {
          var py = oy2 - c.fn(x) * sy2; if (py < 10) break;
          if (!started) { ctx.moveTo(ox2 + x * sx2, py); started = true; } else ctx.lineTo(ox2 + x * sx2, py);
        }
        ctx.stroke();
      });
      outElem.innerHTML = curves.map(function (c) { return '<span style="color:' + c.color + ';font-weight:700;">■ ' + c.name + '</span>'; }).join('');
    }
  }
  if (btnWave && btnRace) {
    btnWave.addEventListener('click', function () { elemMode = 'wave'; btnWave.classList.add('active'); btnRace.classList.remove('active'); waveSliders.style.display = 'inline-flex'; drawElem(); });
    btnRace.addEventListener('click', function () { elemMode = 'race'; btnRace.classList.add('active'); btnWave.classList.remove('active'); waveSliders.style.display = 'none'; drawElem(); });
    [rA, rW, rP].forEach(function (el) { el.addEventListener('input', drawElem); });
    drawElem();
  }

  var cPol = document.getElementById('canvas-polar'), selPol = document.getElementById('polar-type');
  var rngPol = document.getElementById('polar-theta'), valPol = document.getElementById('polar-theta-v'), outPol = document.getElementById('polar-readout');
  function drawPolar() {
    if (!cPol) return;
    var ctx = cPol.getContext('2d'), W = cPol.width, H = cPol.height;
    ctx.clearRect(0, 0, W, H);
    var cx = W / 2, cy = H / 2, R = 68, maxT = parseFloat(rngPol.value), kind = selPol.value;
    valPol.textContent = (maxT / Math.PI).toFixed(2) + 'π';
    ctx.strokeStyle = '#ece6da'; ctx.lineWidth = 1;
    [0.5, 1, 1.5, 2].forEach(function (k) { ctx.beginPath(); ctx.arc(cx, cy, k * R, 0, Math.PI * 2); ctx.stroke(); });
    ctx.strokeStyle = '#9aa8a3';
    ctx.beginPath(); ctx.moveTo(0, cy); ctx.lineTo(W, cy); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(cx, 0); ctx.lineTo(cx, H); ctx.stroke();
    function rFn(t) { return kind === 'cardioid' ? 1 + Math.cos(t) : (kind === 'rose4' ? 1.7 * Math.cos(2 * t) : 0.25 * t); }
    ctx.strokeStyle = '#155b55'; ctx.lineWidth = 2.6; ctx.beginPath();
    var lastX = cx, lastY = cy;
    for (var t = 0; t <= maxT; t += 0.02) {
      var r = rFn(t), px = cx + r * Math.cos(t) * R, py = cy - r * Math.sin(t) * R;
      if (t === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      lastX = px; lastY = py;
    }
    ctx.stroke();
    ctx.strokeStyle = '#9a4e3c'; ctx.lineWidth = 1.8; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(lastX, lastY); ctx.stroke();
    ctx.fillStyle = '#9a4e3c'; ctx.beginPath(); ctx.arc(lastX, lastY, 5, 0, Math.PI * 2); ctx.fill();
    var curR = rFn(maxT);
    outPol.innerHTML = '<span style="color:#155b55;font-weight:700;">θ = ' + (maxT * 180 / Math.PI).toFixed(0) + '°</span><span style="color:#9a4e3c;font-weight:700;">r(θ) = ' + curR.toFixed(2) + '</span><span>直角坐标 ≈ (' + (curR * Math.cos(maxT)).toFixed(2) + ', ' + (curR * Math.sin(maxT)).toFixed(2) + ')</span>';
  }
  if (selPol) { selPol.addEventListener('change', drawPolar); rngPol.addEventListener('input', drawPolar); drawPolar(); }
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
