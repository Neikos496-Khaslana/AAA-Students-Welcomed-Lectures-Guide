#!/usr/bin/env python3
"""
build_ch01_html.py
生成《高等数学·直觉讲义》第01章_函数与预备知识.html。
复用仓库中第02章内嵌的离线 MathJax 脚本，确保单文件双击即可断网阅读，
同时保持完全一致的宣纸配色、双栏目录、五幕式教学结构与原生 JS 互动画布。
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
    # Expect last two scripts to be MathJax config + webpack MathJax bundle
    mj_config = None
    mj_bundle = None
    for m in scripts:
        s = m.group(0)
        if "window.MathJax" in s:
            mj_config = s
        elif len(s) > 500_000:
            mj_bundle = s
    if not mj_config or not mj_bundle:
        raise RuntimeError("未能从参考 HTML 中提取内嵌 MathJax 脚本")
    return mj_config + "\n" + mj_bundle


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>第01章 函数与预备知识｜高数直觉讲义</title>
<style>
:root {
  --paper: #fbf8f0;
  --paper-deep: #f4efe3;
  --ink: #243330;
  --muted: #66736e;
  --teal: #155b55;
  --teal-deep: #103e3b;
  --teal-soft: #e8f1ed;
  --gold: #b7863e;
  --gold-soft: #fbf1dd;
  --rose: #9a4e3c;
  --rose-soft: #f9ece8;
  --line: #ddd5c5;
  --white: #fffdf8;
  --sans: "Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "Source Han Sans SC", sans-serif;
  --serif: "Noto Serif SC", "Source Han Serif SC", "Songti SC", "STSong", "SimSun", serif;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; scroll-padding-top: 26px; font-size: 16px; }
body {
  margin: 0;
  color: var(--ink);
  background:
    radial-gradient(circle at 8% 12%, rgba(183,134,62,.09), transparent 26rem),
    radial-gradient(circle at 92% 88%, rgba(21,91,85,.08), transparent 30rem),
    #e9e4d9;
  font-family: var(--sans);
  line-height: 1.9;
  text-align: justify;
  -webkit-font-smoothing: antialiased;
}
a { color: var(--teal); text-underline-offset: .18em; }
.progress {
  position: fixed; top: 0; left: 0; z-index: 50;
  height: 3px; width: 0; background: linear-gradient(90deg, var(--gold), #e2bd7e);
  transition: width .12s linear;
}
.layout {
  display: grid;
  grid-template-columns: 304px minmax(0, 1fr);
  max-width: 1400px;
  margin: 0 auto;
  background: var(--paper);
  box-shadow: 0 24px 80px rgba(20,42,39,.16);
}
.sidebar {
  position: sticky; top: 0; align-self: start;
  height: 100vh; overflow-y: auto;
  color: #e6f0eb;
  background:
    radial-gradient(circle at 85% 4%, rgba(226,189,126,.18), transparent 15rem),
    linear-gradient(180deg, #123f3b 0%, #0d302e 100%);
  padding: 34px 23px 26px;
  scrollbar-width: thin;
  scrollbar-color: rgba(255,255,255,.22) transparent;
}
.sidebar::before {
  content: "01";
  position: absolute; right: 12px; top: 92px;
  font: 700 128px/1 Georgia, "Times New Roman", serif;
  color: rgba(255,255,255,.04);
  pointer-events: none;
}
.brand {
  display: flex; align-items: center; gap: 11px;
  font-size: .76rem; letter-spacing: .16em; color: #b7d1c9;
}
.brand-mark {
  display: inline-grid; place-items: center;
  width: 38px; height: 38px; border: 1px solid rgba(255,255,255,.45);
  border-radius: 50%; color: #f0d4a0;
  font: 700 .86rem Georgia, serif; letter-spacing: 0;
}
.side-kicker { margin: 28px 0 0; color: #e6c48c; font-size: .76rem; letter-spacing: .2em; }
.side-title {
  margin: 6px 0 4px; font: 700 1.85rem/1.35 var(--serif);
  color: var(--white); letter-spacing: .05em;
}
.side-subtitle { margin: 0 0 20px; color: #a9c4bc; font-size: .88rem; }
.side-rule { border: 0; height: 1px; background: rgba(255,255,255,.16); margin: 16px 0; }
.toc-list, .toc-sub { list-style: none; margin: 0; padding: 0; }
.toc-top > a {
  display: block; padding: 6px 8px; border-radius: 6px;
  color: #f3f7f5; text-decoration: none; font-weight: 600; font-size: .9rem;
}
.toc-top > a:hover, .toc-sub a:hover { background: rgba(255,255,255,.09); }
.toc-sub { padding-left: 14px; margin: 2px 0 10px; border-left: 1px solid rgba(255,255,255,.15); }
.toc-sub a {
  display: block; padding: 3px 8px; border-radius: 5px;
  color: #b7cfc8; text-decoration: none; font-size: .82rem; line-height: 1.55;
}
.main {
  padding: 54px clamp(26px, 5vw, 72px) 96px;
  min-width: 0;
}
.hero {
  border-bottom: 1px solid var(--line);
  padding-bottom: 28px;
  margin-bottom: 40px;
}
.hero-tag {
  display: inline-block; padding: 4px 12px; border-radius: 999px;
  background: var(--teal-soft); color: var(--teal-deep);
  font-size: .82rem; font-weight: 600; letter-spacing: .08em;
}
.hero h1 {
  margin: 14px 0 10px;
  font: 700 clamp(1.9rem, 3.2vw, 2.55rem)/1.3 var(--serif);
  color: var(--teal-deep);
}
.hero-lead {
  margin: 0; color: var(--muted); font-size: 1.04rem; line-height: 1.85;
}
section.chapter-sec { margin-bottom: 58px; }
h2.sec-title {
  margin: 0 0 18px;
  padding-bottom: 10px;
  border-bottom: 2px solid var(--teal);
  font: 700 1.55rem/1.35 var(--serif);
  color: var(--teal-deep);
}
h3.sub-title {
  margin: 30px 0 12px;
  font: 700 1.18rem/1.45 var(--serif);
  color: var(--teal);
}
p { margin: 0 0 14px; }
ul, ol { margin: 0 0 16px; padding-left: 1.45em; }
li { margin-bottom: 6px; }
.card {
  background: var(--white);
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 20px 24px;
  margin: 20px 0;
  box-shadow: 0 4px 18px rgba(20,42,39,.04);
}
.card-teal { border-left: 4px solid var(--teal); background: #f5faf8; }
.card-gold { border-left: 4px solid var(--gold); background: var(--gold-soft); }
.card-rose { border-left: 4px solid var(--rose); background: var(--rose-soft); }
.card-title {
  margin: 0 0 10px; font-weight: 700; font-size: 1rem;
  color: var(--teal-deep); letter-spacing: .03em;
}
.card-gold .card-title { color: #7e571c; }
.card-rose .card-title { color: var(--rose); }
.example-box {
  background: var(--white);
  border: 1px solid var(--line);
  border-top: 3px solid var(--teal);
  border-radius: 10px;
  padding: 20px 24px;
  margin: 22px 0;
}
.example-head { font-weight: 700; color: var(--teal-deep); margin-bottom: 10px; }
.step-tag {
  display: inline-block; padding: 1px 8px; border-radius: 4px;
  font-size: .8rem; font-weight: 700; margin-right: 6px;
  background: var(--teal-soft); color: var(--teal-deep);
}
.step-tag.lookback { background: var(--gold-soft); color: #7e571c; }
table {
  width: 100%; border-collapse: collapse; margin: 18px 0 24px;
  font-size: .94rem; background: var(--white);
  border-radius: 10px; overflow: hidden; border: 1px solid var(--line);
}
th, td {
  padding: 11px 14px; border-bottom: 1px solid var(--line);
  text-align: left; vertical-align: top;
}
th { background: var(--teal-soft); color: var(--teal-deep); font-weight: 700; }
tr:last-child td { border-bottom: none; }
.widget {
  background: var(--white);
  border: 1px solid var(--line);
  border-radius: 14px;
  padding: 20px 22px;
  margin: 24px 0;
  box-shadow: 0 8px 28px rgba(16,62,59,.06);
}
.widget-head {
  display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
  gap: 10px; margin-bottom: 12px;
}
.widget-title { font-weight: 700; color: var(--teal-deep); font-size: 1.02rem; }
.widget-badge {
  font-size: .76rem; padding: 3px 10px; border-radius: 999px;
  background: var(--gold-soft); color: #7e571c; font-weight: 600;
}
.widget-controls {
  display: flex; flex-wrap: wrap; gap: 14px; align-items: center;
  margin: 12px 0 14px; padding: 10px 14px;
  background: var(--paper-deep); border-radius: 10px; font-size: .88rem;
}
.widget-controls label { display: inline-flex; align-items: center; gap: 6px; font-weight: 600; }
.widget-controls select, .widget-controls button {
  padding: 5px 10px; border-radius: 6px; border: 1px solid var(--line);
  background: var(--white); color: var(--ink); font-family: inherit; cursor: pointer;
}
.widget-controls button.active { background: var(--teal); color: #fff; border-color: var(--teal); }
canvas.interactive-canvas {
  width: 100%; max-width: 720px; height: 340px; display: block; margin: 0 auto;
  background: #fffefb; border: 1px solid var(--line); border-radius: 10px;
}
.widget-readout {
  margin-top: 10px; font-size: .88rem; color: var(--muted);
  display: flex; flex-wrap: wrap; gap: 16px; justify-content: center;
}
details.answer {
  margin: 10px 0 18px;
  padding: 10px 16px;
  background: var(--paper-deep);
  border-radius: 8px;
  border: 1px solid var(--line);
}
details.answer summary {
  cursor: pointer; font-weight: 600; color: var(--teal-deep);
}
details.answer[open] summary { margin-bottom: 10px; }
.math-display { display: block; overflow-x: auto; margin: 12px 0; text-align: center; }
.backtop {
  position: fixed; right: 24px; bottom: 24px; z-index: 40;
  width: 42px; height: 42px; border-radius: 50%; border: 1px solid var(--line);
  background: var(--white); color: var(--teal-deep); font-size: 1.1rem;
  cursor: pointer; box-shadow: 0 6px 18px rgba(0,0,0,.12);
  opacity: 0; pointer-events: none; transition: opacity .2s;
}
.backtop.show { opacity: 1; pointer-events: auto; }
@media (max-width: 960px) {
  .layout { grid-template-columns: 1fr; }
  .sidebar { position: relative; height: auto; }
}
@media print {
  .sidebar, .progress, .backtop, .widget-controls { display: none !important; }
  .layout { display: block; box-shadow: none; }
  body { background: #fff; }
}
</style>
</head>
<body>
<div class="progress" id="reading-progress" aria-hidden="true"></div>
<div class="layout">
  <aside class="sidebar">
    <div class="brand"><span class="brand-mark">∑</span><span>高数直觉讲义</span></div>
    <p class="side-kicker">同济 · 第八版上册</p>
    <h2 class="side-title">第一章<br>函数与预备知识</h2>
    <p class="side-subtitle">把函数当机器，把图像当语言</p>
    <hr class="side-rule">
    <nav class="toc" aria-label="本册目录">
      <ol class="toc-list">
        <li class="toc-top"><a href="#sec-0">开胃菜：为什么微积分要从函数讲起？</a></li>
        <li class="toc-top"><a href="#sec-1">1.1 集合、区间与邻域</a>
          <ol class="toc-sub">
            <li><a href="#sub-1-1">直觉先行：为什么偏爱“去心邻域”</a></li>
            <li><a href="#sub-1-2">正式定义与逐符号翻译</a></li>
          </ol>
        </li>
        <li class="toc-top"><a href="#sec-2">1.2 函数的概念与四大特性</a>
          <ol class="toc-sub">
            <li><a href="#sub-2-1">函数的本质：确定性的加工厂</a></li>
            <li><a href="#sub-2-2">有界、单调、奇偶、周期</a></li>
            <li><a href="#sub-2-3">例题三段式与易错辨析</a></li>
          </ol>
        </li>
        <li class="toc-top"><a href="#sec-3">1.3 反函数与复合函数</a>
          <ol class="toc-sub">
            <li><a href="#sub-3-1">互动实验：镜面翻转与套娃流水线</a></li>
            <li><a href="#sub-3-2">复合定义域与常见陷阱</a></li>
          </ol>
        </li>
        <li class="toc-top"><a href="#sec-4">1.4 基本初等函数全景图</a>
          <ol class="toc-sub">
            <li><a href="#sub-4-1">五大家族性格档案</a></li>
            <li><a href="#sub-4-2">互动实验：变形器与增速赛跑</a></li>
          </ol>
        </li>
        <li class="toc-top"><a href="#sec-5">1.5 常用不等式与极坐标直觉</a>
          <ol class="toc-sub">
            <li><a href="#sub-5-1">放缩工具箱：三角与均值不等式</a></li>
            <li><a href="#sub-5-2">互动实验：极坐标曲线画板</a></li>
          </ol>
        </li>
        <li class="toc-top"><a href="#sec-6">章末收束：反应表、自测与路线图</a></li>
      </ol>
    </nav>
  </aside>

  <main class="main">
    <header class="hero">
      <span class="hero-tag">第一册 · 预备知识与直觉奠基</span>
      <h1>第01章　函数与预备知识</h1>
      <p class="hero-lead">中学我们已经和函数打过多年交道，但高等数学看函数的眼光完全不同：中学喜欢把函数当成“代数字算结果的公式”，而微积分把函数看作<strong>一条可以放大、切分、变形、逼近的连续运动轨迹</strong>。这一章不背死定义，先帮你把微积分的“语法和工具箱”配齐。</p>
    </header>

    <!-- 开胃菜 -->
    <section class="chapter-sec" id="sec-0">
      <h2 class="sec-title">开胃菜：为什么微积分要从函数讲起？</h2>
      <p>想象你在修一条高速铁路。列车在每一秒的位置、每一刻的速度、耗电量、空气阻力，全都在随时间不停变化。如果我们想预测“下一毫秒列车有多快”，或者“全程一共耗了多少度电”，第一件事不是急着算，而是<strong>先把“谁随谁变、按什么规则变”说清楚</strong>——这就是函数。</p>
      <div class="card card-teal">
        <div class="card-title">本章核心路线图（先看全貌再进细节）</div>
        <ul>
          <li><strong>场地规则（1.1）</strong>：数轴上的“房间”（区间）和“放大镜视野”（邻域与去心邻域）。</li>
          <li><strong>主角档案（1.2）</strong>：函数怎么定义，以及判断函数“脾气”的四把尺子——有界、单调、奇偶、周期。</li>
          <li><strong>组装工艺（1.3）</strong>：把简单函数串联起来（复合函数），以及把加工流程倒着跑回去（反函数）。</li>
          <li><strong>标准零件（1.4）</strong>：幂、指、对、三角、反三角五类基本初等函数的图像直觉与增速排序。</li>
          <li><strong>加分装备（1.5）</strong>：做极限证明离不开的不等式放缩，以及积分应用最爱考的极坐标。</li>
        </ul>
      </div>
    </section>

    <!-- 1.1 -->
    <section class="chapter-sec" id="sec-1">
      <h2 class="sec-title">1.1 集合、区间与邻域：微积分的“放大镜视野”</h2>

      <h3 class="sub-title" id="sub-1-1">直觉先行：为什么微积分偏爱“去心邻域”？</h3>
      <p>中学画数轴，我们习惯关心某一个孤零零的点，比如 <span class="math-inline">\(x = 2\)</span>。但微积分研究的是<strong>变化趋势</strong>：如果一栋大楼在 <span class="math-inline">\(x = 2\)</span> 这一格地板刚好塌了个洞（函数在这一点没定义，比如 <span class="math-inline">\(\dfrac{\sin x}{x}\)</span> 在 <span class="math-inline">\(x=0\)</span> 处），我们依然想知道“站在洞口旁边无限靠近时，地面高度趋近于多少”。</p>
      <p>因此，我们需要一种数学记号，专门圈出“以 <span class="math-inline">\(x_0\)</span> 为中心、半径为 <span class="math-inline">\(\delta\)</span> 的一小块范围，但<strong>唯独把正中心 <span class="math-inline">\(x_0\)</span> 挖掉</strong>”。这就是下一章极限定义里天天见面的<strong>去心邻域</strong>。</p>

      <div class="card card-gold">
        <div class="card-title">漫士式反推：如果由你来发明“附近”的数学写法</div>
        <p>自然语言说“<span class="math-inline">\(x\)</span> 在 <span class="math-inline">\(x_0\)</span> 附近”，最大的问题是“多近才算近”？给它一把尺子 <span class="math-inline">\(\delta \gt 0\)</span>：凡是到 <span class="math-inline">\(x_0\)</span> 的距离小于 <span class="math-inline">\(\delta\)</span> 的点，全收进来，写成 <span class="math-inline">\(|x - x_0| \lt \delta\)</span>。如果不想包含中心点 <span class="math-inline">\(x_0\)</span> 本身，只需再加一句“距离大于 0”，于是就诞生了 <span class="math-inline">\(0 \lt |x - x_0| \lt \delta\)</span>。</p>
      </div>

      <h3 class="sub-title" id="sub-1-2">正式定义与逐符号翻译</h3>
      <table>
        <thead>
          <tr><th>名称</th><th>标准记号</th><th>不等式等价写法</th><th>直觉翻译</th></tr>
        </thead>
        <tbody>
          <tr>
            <td>开区间 / 闭区间</td>
            <td><span class="math-inline">\((a,b)\)</span> / <span class="math-inline">\([a,b]\)</span></td>
            <td><span class="math-inline">\(a \lt x \lt b\)</span> / <span class="math-inline">\(a \le x \le b\)</span></td>
            <td>不含墙的走廊 / 含两端墙的房间</td>
          </tr>
          <tr>
            <td><span class="math-inline">\(x_0\)</span> 的 <span class="math-inline">\(\delta\)</span> 邻域</td>
            <td><span class="math-inline">\(U(x_0, \delta)\)</span></td>
            <td><span class="math-inline">\(|x - x_0| \lt \delta\)</span></td>
            <td>以 <span class="math-inline">\(x_0\)</span> 为圆心、半径 <span class="math-inline">\(\delta\)</span> 的开区间 <span class="math-inline">\((x_0-\delta, x_0+\delta)\)</span></td>
          </tr>
          <tr>
            <td><span class="math-inline">\(x_0\)</span> 的去心 <span class="math-inline">\(\delta\)</span> 邻域</td>
            <td><span class="math-inline">\(\mathring{U}(x_0, \delta)\)</span></td>
            <td><span class="math-inline">\(0 \lt |x - x_0| \lt \delta\)</span></td>
            <td>把圆心 <span class="math-inline">\(x_0\)</span> 抠掉的小圆盘，专供极限“靠近但不踩上去”使用</td>
          </tr>
        </tbody>
      </table>
    </section>

    <!-- 1.2 -->
    <section class="chapter-sec" id="sec-2">
      <h2 class="sec-title">1.2 函数的概念与四大特性</h2>

      <h3 class="sub-title" id="sub-2-1">函数的本质：确定性的加工厂</h3>
      <p>设 <span class="math-inline">\(D\)</span> 是实数集 <span class="math-inline">\(\mathbb{R}\)</span> 的一个非空子集。如果对于每个 <span class="math-inline">\(x \in D\)</span>，按照对应法则 <span class="math-inline">\(f\)</span>，总有<strong>唯一确定</strong>的实数 <span class="math-inline">\(y\)</span> 与之对应，就称 <span class="math-inline">\(f\)</span> 是定义在 <span class="math-inline">\(D\)</span> 上的函数，记作 <span class="math-inline">\(y = f(x), \, x \in D\)</span>。</p>
      <p>决定两个函数是否“完全相同”，只看两件事：<strong>定义域 <span class="math-inline">\(D\)</span> 相同</strong> + <strong>对应法则 <span class="math-inline">\(f\)</span> 相同</strong>（自变量叫 <span class="math-inline">\(x\)</span> 还是 <span class="math-inline">\(t\)</span> 无所谓）。比如 <span class="math-inline">\(f(x)=\dfrac{x^2-1}{x-1}\)</span> 和 <span class="math-inline">\(g(x)=x+1\)</span> <strong>不是</strong>同一个函数——前者在 <span class="math-inline">\(x=1\)</span> 处有个洞，后者没有。</p>

      <h3 class="sub-title" id="sub-2-2">判断函数“脾气”的四把尺子</h3>
      <table>
        <thead>
          <tr><th>特性</th><th>直觉画面</th><th>严格定义（请默念量词顺序）</th><th>典型反例 / 避坑点</th></tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>有界性</strong></td>
            <td>整条曲线被夹在两条水平天花板和地板之间</td>
            <td><span class="math-inline">\(\exists M \gt 0, \forall x \in X, |f(x)| \le M\)</span></td>
            <td>有界必须指明区间！<span class="math-inline">\(\dfrac{1}{x}\)</span> 在 <span class="math-inline">\([1,+\infty)\)</span> 有界，但在 <span class="math-inline">\((0,1]\)</span> 无界</td>
          </tr>
          <tr>
            <td><strong>单调性</strong></td>
            <td>一路爬坡（单调增）或一路下坡（单调减）</td>
            <td><span class="math-inline">\(\forall x_1 \lt x_2 \in I \implies f(x_1) \le f(x_2)\)</span></td>
            <td><span class="math-inline">\(\dfrac{1}{x}\)</span> 在 <span class="math-inline">\((-\infty,0)\)</span> 与 <span class="math-inline">\((0,+\infty)\)</span> 上分别递减，但不能说在并集上递减！</td>
          </tr>
          <tr>
            <td><strong>奇偶性</strong></td>
            <td>偶函数照镜子（关于 <span class="math-inline">\(y\)</span> 轴对称）；奇函数转 180°（关于原点对称）</td>
            <td>定义域先关于原点对称；偶：<span class="math-inline">\(f(-x)=f(x)\)</span>，奇：<span class="math-inline">\(f(-x)=-f(x)\)</span></td>
            <td>先查定义域是否对称！<span class="math-inline">\(f(x)=x^2, \, x \in [-1,2]\)</span> 非奇非偶</td>
          </tr>
          <tr>
            <td><strong>周期性</strong></td>
            <td>把一段花纹不断左右平铺</td>
            <td><span class="math-inline">\(\exists T \gt 0, \forall x \in D, f(x+T)=f(x)\)</span></td>
            <td>并非所有周期函数都有最小正周期（例如常数函数与狄利克雷函数）</td>
          </tr>
        </tbody>
      </table>

      <h3 class="sub-title" id="sub-2-3">例题三段式：拆解一个经典奇偶性考题</h3>
      <div class="example-box">
        <div class="example-head">例 1.1　判断函数 <span class="math-inline">\(f(x) = \ln\left(x + \sqrt{x^2 + 1}\right)\)</span> 的奇偶性。</div>
        <p><span class="step-tag">思路</span>直接把 <span class="math-inline">\(x\)</span> 换成 <span class="math-inline">\(-x\)</span>，看看 <span class="math-inline">\(f(-x)\)</span> 和 <span class="math-inline">\(f(x)\)</span> 之间差不差一个负号。由于对数函数把“乘除”变成“加减”，判断 <span class="math-inline">\(f(-x)+f(x)\)</span> 是否等于 0 往往比硬凑更省力。</p>
        <p><span class="step-tag">解答</span>对任意 <span class="math-inline">\(x \in \mathbb{R}\)</span>，总有 <span class="math-inline">\(\sqrt{x^2+1} \gt |x| \ge -x\)</span>，故 <span class="math-inline">\(x+\sqrt{x^2+1} \gt 0\)</span>，定义域为 <span class="math-inline">\((-\infty,+\infty)\)</span>（关于原点对称）。计算：
        <span class="math-display">\[ f(-x) + f(x) = \ln\left(-x+\sqrt{x^2+1}\right) + \ln\left(x+\sqrt{x^2+1}\right) = \ln\left((x^2+1)-x^2\right) = \ln 1 = 0. \]</span>
        因此 <span class="math-inline">\(f(-x) = -f(x)\)</span>，<span class="math-inline">\(f(x)\)</span> 是<strong>奇函数</strong>。</p>
        <p><span class="step-tag lookback">回看</span>这个长相奇怪的函数其实大有来头——它就是反双曲正弦 <span class="math-inline">\(\operatorname{arsinh} x\)</span>，到了积分章（第 5 章）它是高频原函数，记住“它是奇函数且导数为 <span class="math-inline">\(\dfrac{1}{\sqrt{x^2+1}}\)</span>”能省下大量时间。</p>
      </div>
    </section>

    <!-- 1.3 -->
    <section class="chapter-sec" id="sec-3">
      <h2 class="sec-title">1.3 反函数与复合函数：镜面翻转与“套娃流水线”</h2>
      <p>如果 <span class="math-inline">\(y = f(x)\)</span> 是一台单向加工机，输入原料 <span class="math-inline">\(x\)</span> 吐出成品 <span class="math-inline">\(y\)</span>；只要每个成品都<strong>唯一对应</strong>一个原料（比如严格单调函数），我们就可以把机器倒着开，由成品 <span class="math-inline">\(y\)</span> 反推原料 <span class="math-inline">\(x = f^{-1}(y)\)</span>。习惯上再把字母换回 <span class="math-inline">\(y = f^{-1}(x)\)</span>，在坐标系里，这相当于<strong>交换横纵坐标——整条曲线沿直线 <span class="math-inline">\(y = x\)</span> 翻了个镜面</strong>。</p>

      <h3 class="sub-title" id="sub-3-1">互动实验：反函数镜面对称实验室</h3>
      <div class="widget">
        <div class="widget-head">
          <span class="widget-title">部件一：反函数与 <span class="math-inline">\(y = x\)</span> 镜面对称</span>
          <span class="widget-badge">原生 Canvas · 断网可玩</span>
        </div>
        <div class="widget-controls">
          <label>选择函数：
            <select id="inv-func">
              <option value="sq">y = x² (x ≥ 0) ↔ y = √x</option>
              <option value="exp">y = eˣ ↔ y = ln x</option>
              <option value="cube">y = x³ / 3 ↔ y = ∛(3x)</option>
            </select>
          </label>
          <label>测试点 x₀：<input type="range" id="inv-x" min="0.2" max="2.2" step="0.05" value="1.2"><span id="inv-x-val">1.20</span></label>
        </div>
        <canvas class="interactive-canvas" id="canvas-inv" width="720" height="340"></canvas>
        <div class="widget-readout" id="inv-readout"></div>
      </div>

      <h3 class="sub-title" id="sub-3-2">复合函数：两台机器串联成流水线</h3>
      <p>把第一台机器 <span class="math-inline">\(u = g(x)\)</span> 的出口，直接接到第二台机器 <span class="math-inline">\(y = f(u)\)</span> 的入口，就得到复合函数 <span class="math-inline">\(y = f[g(x)]\)</span>。能否接通，只有一个硬条件：<strong>内层吐出的货（值域），必须落在外层肯收的规格内（外层定义域）</strong>，即 <span class="math-inline">\(R_g \cap D_f \ne \varnothing\)</span>。</p>
      <div class="card card-rose">
        <div class="card-title">高频避坑：不是随便两个函数都能复合！</div>
        <p>例如 <span class="math-inline">\(f(u)=\arcsin u\)</span>（只收 <span class="math-inline">\([-1,1]\)</span>）和 <span class="math-inline">\(g(x)=2+x^2\)</span>（吐出的值永远 <span class="math-inline">\(\ge 2\)</span>），两者交集为空，所以 <span class="math-inline">\(\arcsin(2+x^2)\)</span> 根本不存在（定义域为空集）。</p>
      </div>
    </section>

    <!-- 1.4 -->
    <section class="chapter-sec" id="sec-4">
      <h2 class="sec-title">1.4 基本初等函数全景图：微积分的五大家族</h2>
      <p>整个高等数学上册 95% 以上的函数，都是由<strong>五类基本初等函数</strong>（幂函数、指数函数、对数函数、三角函数、反三角函数）经过有限次四则运算和复合拼装出来的。把它们的“性格”刻在脑子里，后面求极限、判断无穷大阶数时一眼就能看出胜负。</p>

      <h3 class="sub-title" id="sub-4-1">五大家族性格档案</h3>
      <table>
        <thead>
          <tr><th>家族</th><th>代表形式</th><th>关键特征与微积分“脾气”</th></tr>
        </thead>
        <tbody>
          <tr><td><strong>幂函数</strong></td><td><span class="math-inline">\(y = x^\alpha\)</span></td><td>全都过 <span class="math-inline">\((1,1)\)</span>；<span class="math-inline">\(\alpha \gt 0\)</span> 在第一象限增，<span class="math-inline">\(\alpha \lt 0\)</span> 减；增速夹在对数和指数之间</td></tr>
          <tr><td><strong>指数函数</strong></td><td><span class="math-inline">\(y = a^x \; (a \gt 0, a \ne 1)\)</span></td><td>恒正且过 <span class="math-inline">\((0,1)\)</span>；<span class="math-inline">\(e^x\)</span> 是微积分里的“超级英雄”，求导积分都不变身</td></tr>
          <tr><td><strong>对数函数</strong></td><td><span class="math-inline">\(y = \log_a x\)</span></td><td>指数函数的镜像，过 <span class="math-inline">\((1,0)\)</span>；当 <span class="math-inline">\(x \to +\infty\)</span> 时虽然趋于无穷，但涨得<strong>比任何正幂函数都慢</strong></td></tr>
          <tr><td><strong>三角函数</strong></td><td><span class="math-inline">\(\sin x, \cos x, \tan x\)</span></td><td>天然振荡器；<span class="math-inline">\(|\sin x|\le 1\)</span> 有界性极好用；在 <span class="math-inline">\(x \to 0\)</span> 时 <span class="math-inline">\(\sin x \approx x\)</span></td></tr>
          <tr><td><strong>反三角函数</strong></td><td><span class="math-inline">\(\arcsin x, \arccos x, \arctan x\)</span></td><td>务必背牢值域：<span class="math-inline">\(\arcsin x \in [-\frac{\pi}{2},\frac{\pi}{2}]\)</span>，<span class="math-inline">\(\arctan x \in (-\frac{\pi}{2},\frac{\pi}{2})\)</span>（有两条水平渐近线！）</td></tr>
        </tbody>
      </table>

      <h3 class="sub-title" id="sub-4-2">互动实验：三角函数变形器 &amp; 无穷大增速赛跑</h3>
      <div class="widget">
        <div class="widget-head">
          <span class="widget-title">部件二：函数变形器 <span class="math-inline">\(y = A\sin(\omega x + \varphi)\)</span> 与增速对比</span>
          <span class="widget-badge">滑块实时重绘</span>
        </div>
        <div class="widget-controls">
          <button type="button" id="mode-wave" class="active">波形变形器</button>
          <button type="button" id="mode-race">增速赛跑 (ln x vs x vs x² vs 2ˣ)</button>
          <span id="wave-sliders" style="display:inline-flex;flex-wrap:wrap;gap:12px;">
            <label>A=<input type="range" id="w-a" min="0.5" max="2.5" step="0.1" value="1.2"><span id="w-a-v">1.2</span></label>
            <label>ω=<input type="range" id="w-w" min="0.5" max="3" step="0.1" value="1.0"><span id="w-w-v">1.0</span></label>
            <label>φ=<input type="range" id="w-p" min="-3.14" max="3.14" step="0.1" value="0"><span id="w-p-v">0.0</span></label>
          </span>
        </div>
        <canvas class="interactive-canvas" id="canvas-elem" width="720" height="340"></canvas>
        <div class="widget-readout" id="elem-readout"></div>
      </div>
    </section>

    <!-- 1.5 -->
    <section class="chapter-sec" id="sec-5">
      <h2 class="sec-title">1.5 常用不等式与极坐标直觉</h2>

      <h3 class="sub-title" id="sub-5-1">放缩工具箱：证明极限离不开的三条不等式</h3>
      <ul>
        <li><strong>三角不等式</strong>：<span class="math-inline">\(||a| - |b|| \le |a \pm b| \le |a| + |b|\)</span>（直觉：三角形两边之和大于第三边，用在 <span class="math-inline">\(\varepsilon\)</span>-<span class="math-inline">\(\delta\)</span> 证明里拆绝对值）。</li>
        <li><strong>均值不等式</strong>：对正数 <span class="math-inline">\(a, b\)</span>，<span class="math-inline">\(\dfrac{2}{\frac{1}{a}+\frac{1}{b}} \le \sqrt{ab} \le \dfrac{a+b}{2} \le \sqrt{\dfrac{a^2+b^2}{2}}\)</span>，当且仅当 <span class="math-inline">\(a = b\)</span> 取等号。</li>
        <li><strong>伯努利不等式</strong>：对 <span class="math-inline">\(x \gt -1\)</span> 与正整数 <span class="math-inline">\(n\)</span>，<span class="math-inline">\((1+x)^n \ge 1 + nx\)</span>（证明 <span class="math-inline">\(\lim_{n\to\infty} a^n\)</span> 或 <span class="math-inline">\(\sqrt[n]{a}\)</span> 的利器）。</li>
      </ul>

      <h3 class="sub-title" id="sub-5-2">互动实验：极坐标曲线画板</h3>
      <p>直角坐标用“往东走几步、往北走几步”定位 <span class="math-inline">\((x,y)\)</span>；极坐标改用雷达视角——<strong>转过多少度 <span class="math-inline">\(\theta\)</span>，往前伸多长 <span class="math-inline">\(r\)</span></strong>。换算关系只有两条：<span class="math-inline">\(x = r\cos\theta, \; y = r\sin\theta\)</span>。拖动下面滑块，亲眼看雷达射线如何扫出心形线和玫瑰线！</p>
      <div class="widget">
        <div class="widget-head">
          <span class="widget-title">部件三：极坐标曲线画板 <span class="math-inline">\(r = r(\theta)\)</span></span>
          <span class="widget-badge">雷达扫描可视化</span>
        </div>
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

    <!-- 章末收束 -->
    <section class="chapter-sec" id="sec-6">
      <h2 class="sec-title">章末收束：随堂小练、易错清单与下一站路线图</h2>

      <h3 class="sub-title">随堂小练（基础 / 进阶分档）</h3>
      <ol>
        <li><strong>[基础]</strong> 求函数 <span class="math-inline">\(y = \sqrt{4 - x^2} + \ln(x + 1)\)</span> 的自然定义域。</li>
        <li><strong>[基础]</strong> 已知 <span class="math-inline">\(f(x - 1) = x^2 - 2x + 3\)</span>，求 <span class="math-inline">\(f(x)\)</span> 的表达式。</li>
        <li><strong>[进阶]</strong> 证明：定义在对称区间 <span class="math-inline">\((-l, l)\)</span> 上的任意函数 <span class="math-inline">\(f(x)\)</span>，都可以唯一地写成一个偶函数与一个奇函数之和。</li>
      </ol>
      <details class="answer">
        <summary>点击展开参考答案与关键步骤</summary>
        <ol>
          <li>需同时满足 <span class="math-inline">\(4 - x^2 \ge 0 \implies -2 \le x \le 2\)</span> 且 <span class="math-inline">\(x + 1 \gt 0 \implies x \gt -1\)</span>，取交集得定义域为 <span class="math-inline">\((-1, 2]\)</span>。</li>
          <li>配方法或换元法：令 <span class="math-inline">\(t = x - 1\)</span>，则 <span class="math-inline">\(x = t + 1\)</span>，代入得 <span class="math-inline">\(f(t) = (t+1)^2 - 2(t+1) + 3 = t^2 + 2\)</span>，故 <span class="math-inline">\(f(x) = x^2 + 2\)</span>。</li>
          <li>构造 <span class="math-inline">\(g(x) = \dfrac{f(x)+f(-x)}{2}\)</span>（显为偶函数）与 <span class="math-inline">\(h(x) = \dfrac{f(x)-f(-x)}{2}\)</span>（显为奇函数），则 <span class="math-inline">\(f(x)=g(x)+h(x)\)</span>。若另有分解 <span class="math-inline">\(f=g_1+h_1\)</span>，将 <span class="math-inline">\(x\)</span> 换为 <span class="math-inline">\(-x\)</span> 联立即可推得 <span class="math-inline">\(g_1=g, \, h_1=h\)</span>，唯一性得证。</li>
        </ol>
      </details>

      <div class="card card-teal">
        <div class="card-title">通往第 02 章《极限与连续》的接力棒</div>
        <p style="margin-bottom:0;">到这里，你已经手握<strong>去心邻域</strong>、<strong>五类基本初等函数图像</strong>和<strong>绝对值放缩</strong>三把钥匙。下一章《极限与连续》将正式打开微积分的大门——用“去心邻域里的挑战赛”驯服困扰人类两千年的“无穷”。准备好了就直接点击左下角或目录前往 <a href="第02章_极限与连续.html">第02章_极限与连续.html</a>！</p>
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
    var pct = max > 0 ? (h.scrollTop / max) * 100 : 0;
    if (bar) bar.style.width = pct.toFixed(1) + '%';
    if (backtop) backtop.classList.toggle('show', h.scrollTop > 400);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  if (backtop) backtop.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
  onScroll();
})();

/* ============ 高数直觉讲义第01章 · 原生 JS 互动部件 ============ */
(function () {
  // --- 部件一：反函数镜面对称 ---
  var cInv = document.getElementById('canvas-inv');
  var selInv = document.getElementById('inv-func');
  var rngInv = document.getElementById('inv-x');
  var valInv = document.getElementById('inv-x-val');
  var outInv = document.getElementById('inv-readout');

  function drawInv() {
    if (!cInv) return;
    var ctx = cInv.getContext('2d');
    var W = cInv.width, H = cInv.height;
    ctx.clearRect(0, 0, W, H);
    var mode = selInv.value;
    var x0 = parseFloat(rngInv.value);
    valInv.textContent = x0.toFixed(2);

    var ox = W * 0.32, oy = H * 0.72, scale = 58;
    function toX(x) { return ox + x * scale; }
    function toY(y) { return oy - y * scale; }

    // Grid & axes
    ctx.strokeStyle = '#ebe5d8'; ctx.lineWidth = 1;
    for (var g = -4; g <= 9; g++) {
      ctx.beginPath(); ctx.moveTo(toX(g), 0); ctx.lineTo(toX(g), H); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, toY(g)); ctx.lineTo(W, toY(g)); ctx.stroke();
    }
    ctx.strokeStyle = '#9aa8a3'; ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(0, oy); ctx.lineTo(W, oy); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(ox, 0); ctx.lineTo(ox, H); ctx.stroke();

    // Mirror y = x
    ctx.save();
    ctx.setLineDash([6, 5]);
    ctx.strokeStyle = '#b7863e'; ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.moveTo(toX(-3), toY(-3)); ctx.lineTo(toX(6), toY(6)); ctx.stroke();
    ctx.restore();

    function f(x) {
      if (mode === 'sq') return x * x;
      if (mode === 'exp') return Math.exp(x * 0.7);
      return (x * x * x) / 3;
    }
    function finv(y) {
      if (mode === 'sq') return Math.sqrt(Math.max(0, y));
      if (mode === 'exp') return Math.log(Math.max(0.02, y)) / 0.7;
      return Math.cbrt(3 * y);
    }

    // Plot f(x)
    ctx.strokeStyle = '#155b55'; ctx.lineWidth = 2.6;
    ctx.beginPath();
    var startX = mode === 'sq' ? 0 : -2.6;
    for (var x = startX; x <= 4.5; x += 0.03) {
      var px = toX(x), py = toY(f(x));
      if (x === startX) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }
    ctx.stroke();

    // Plot f^-1(x)
    ctx.strokeStyle = '#9a4e3c'; ctx.lineWidth = 2.6;
    ctx.beginPath();
    var startY = mode === 'exp' ? 0.15 : (mode === 'sq' ? 0 : -2.6);
    var first = true;
    for (var u = startY; u <= 6.2; u += 0.03) {
      var px2 = toX(u), py2 = toY(finv(u));
      if (first) { ctx.moveTo(px2, py2); first = false; } else ctx.lineTo(px2, py2);
    }
    ctx.stroke();

    // Test point & mirror segment
    var y0 = f(x0);
    ctx.save();
    ctx.setLineDash([4, 4]);
    ctx.strokeStyle = '#66736e'; ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(toX(x0), toY(y0)); ctx.lineTo(toX(y0), toY(x0)); ctx.stroke();
    ctx.restore();

    ctx.fillStyle = '#155b55';
    ctx.beginPath(); ctx.arc(toX(x0), toY(y0), 5.5, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#9a4e3c';
    ctx.beginPath(); ctx.arc(toX(y0), toY(x0), 5.5, 0, Math.PI * 2); ctx.fill();

    outInv.innerHTML =
      '<span style="color:#155b55;font-weight:700;">原函数点 P(' + x0.toFixed(2) + ', ' + y0.toFixed(2) + ')</span>' +
      '<span style="color:#9a4e3c;font-weight:700;">反函数对称点 Q(' + y0.toFixed(2) + ', ' + x0.toFixed(2) + ')</span>' +
      '<span style="color:#b7863e;">虚线：镜面 y = x</span>';
  }
  if (selInv) {
    selInv.addEventListener('change', drawInv);
    rngInv.addEventListener('input', drawInv);
    drawInv();
  }

  // --- 部件二：波形变形器 & 增速赛跑 ---
  var cElem = document.getElementById('canvas-elem');
  var btnWave = document.getElementById('mode-wave');
  var btnRace = document.getElementById('mode-race');
  var waveSliders = document.getElementById('wave-sliders');
  var rA = document.getElementById('w-a'), rW = document.getElementById('w-w'), rP = document.getElementById('w-p');
  var outElem = document.getElementById('elem-readout');
  var elemMode = 'wave';

  function drawElem() {
    if (!cElem) return;
    var ctx = cElem.getContext('2d');
    var W = cElem.width, H = cElem.height;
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

      // Reference sin x
      ctx.strokeStyle = 'rgba(183,134,62,0.5)'; ctx.lineWidth = 1.6;
      ctx.beginPath();
      for (var x = -6.5; x <= 6.5; x += 0.04) {
        var px = ox + x * sx, py = oy - Math.sin(x) * sy;
        if (x === -6.5) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.stroke();

      // Transformed A sin(wx + p)
      ctx.strokeStyle = '#155b55'; ctx.lineWidth = 2.8;
      ctx.beginPath();
      for (var x2 = -6.5; x2 <= 6.5; x2 += 0.03) {
        var px2 = ox + x2 * sx, py2 = oy - A * Math.sin(w * x2 + p) * sy;
        if (x2 === -6.5) ctx.moveTo(px2, py2); else ctx.lineTo(px2, py2);
      }
      ctx.stroke();
      outElem.innerHTML =
        '<span style="color:#155b55;font-weight:700;">当前：y = ' + A.toFixed(1) + ' sin(' + w.toFixed(1) + 'x + ' + p.toFixed(1) + ')</span>' +
        '<span>周期 T = 2π/ω ≈ ' + (2 * Math.PI / w).toFixed(2) + '</span>' +
        '<span style="color:#b7863e;">浅金线：基准 y = sin x</span>';
    } else {
      var ox2 = 54, oy2 = H - 36, sx2 = 95, sy2 = 9.5;
      ctx.strokeStyle = '#9aa8a3'; ctx.lineWidth = 1.3;
      ctx.beginPath(); ctx.moveTo(ox2, 16); ctx.lineTo(ox2, oy2); ctx.lineTo(W - 20, oy2); ctx.stroke();
      var curves = [
        { name: 'ln x（最慢）', color: '#66736e', fn: function (x) { return Math.log(x); } },
        { name: 'x', color: '#b7863e', fn: function (x) { return x; } },
        { name: 'x²', color: '#155b55', fn: function (x) { return x * x; } },
        { name: '2ˣ（爆发）', color: '#9a4e3c', fn: function (x) { return Math.pow(2, x); } }
      ];
      curves.forEach(function (c) {
        ctx.strokeStyle = c.color; ctx.lineWidth = 2.5;
        ctx.beginPath();
        var started = false;
        for (var x = 0.2; x <= 6.4; x += 0.04) {
          var y = c.fn(x);
          var py = oy2 - y * sy2;
          if (py < 10) break;
          var px = ox2 + x * sx2;
          if (!started) { ctx.moveTo(px, py); started = true; } else ctx.lineTo(px, py);
        }
        ctx.stroke();
      });
      outElem.innerHTML = curves.map(function (c) {
        return '<span style="color:' + c.color + ';font-weight:700;">■ ' + c.name + '</span>';
      }).join('');
    }
  }
  if (btnWave && btnRace) {
    btnWave.addEventListener('click', function () {
      elemMode = 'wave'; btnWave.classList.add('active'); btnRace.classList.remove('active');
      waveSliders.style.display = 'inline-flex'; drawElem();
    });
    btnRace.addEventListener('click', function () {
      elemMode = 'race'; btnRace.classList.add('active'); btnWave.classList.remove('active');
      waveSliders.style.display = 'none'; drawElem();
    });
    [rA, rW, rP].forEach(function (el) { el.addEventListener('input', drawElem); });
    drawElem();
  }

  // --- 部件三：极坐标曲线画板 ---
  var cPol = document.getElementById('canvas-polar');
  var selPol = document.getElementById('polar-type');
  var rngPol = document.getElementById('polar-theta');
  var valPol = document.getElementById('polar-theta-v');
  var outPol = document.getElementById('polar-readout');

  function drawPolar() {
    if (!cPol) return;
    var ctx = cPol.getContext('2d');
    var W = cPol.width, H = cPol.height;
    ctx.clearRect(0, 0, W, H);
    var cx = W / 2, cy = H / 2, R = 68;
    var maxT = parseFloat(rngPol.value);
    valPol.textContent = (maxT / Math.PI).toFixed(2) + 'π';
    var kind = selPol.value;

    // Polar rings
    ctx.strokeStyle = '#ece6da'; ctx.lineWidth = 1;
    [0.5, 1, 1.5, 2].forEach(function (k) {
      ctx.beginPath(); ctx.arc(cx, cy, k * R, 0, Math.PI * 2); ctx.stroke();
    });
    ctx.strokeStyle = '#9aa8a3';
    ctx.beginPath(); ctx.moveTo(0, cy); ctx.lineTo(W, cy); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(cx, 0); ctx.lineTo(cx, H); ctx.stroke();

    function rFn(t) {
      if (kind === 'cardioid') return 1 + Math.cos(t);
      if (kind === 'rose4') return 1.7 * Math.cos(2 * t);
      return 0.25 * t;
    }

    ctx.strokeStyle = '#155b55'; ctx.lineWidth = 2.6;
    ctx.beginPath();
    var lastX = cx, lastY = cy;
    for (var t = 0; t <= maxT; t += 0.02) {
      var r = rFn(t);
      var px = cx + r * Math.cos(t) * R;
      var py = cy - r * Math.sin(t) * R;
      if (t === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      lastX = px; lastY = py;
    }
    ctx.stroke();

    // Radar ray
    ctx.strokeStyle = '#9a4e3c'; ctx.lineWidth = 1.8;
    ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(lastX, lastY); ctx.stroke();
    ctx.fillStyle = '#9a4e3c';
    ctx.beginPath(); ctx.arc(lastX, lastY, 5, 0, Math.PI * 2); ctx.fill();

    var curR = rFn(maxT);
    outPol.innerHTML =
      '<span style="color:#155b55;font-weight:700;">θ = ' + (maxT * 180 / Math.PI).toFixed(0) + '°</span>' +
      '<span style="color:#9a4e3c;font-weight:700;">r(θ) = ' + curR.toFixed(2) + '</span>' +
      '<span>直角坐标 ≈ (' + (curR * Math.cos(maxT)).toFixed(2) + ', ' + (curR * Math.sin(maxT)).toFixed(2) + ')</span>';
  }
  if (selPol) {
    selPol.addEventListener('change', drawPolar);
    rngPol.addEventListener('input', drawPolar);
    drawPolar();
  }
})();
</script>
__MATHJAX_BUNDLE__
</body>
</html>
"""


def main() -> None:
    mj = extract_mathjax_bundle(REF_HTML)
    html = HTML_TEMPLATE.replace("__MATHJAX_BUNDLE__", mj)
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"已生成 {OUT_HTML.relative_to(REPO_ROOT)} ({OUT_HTML.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
