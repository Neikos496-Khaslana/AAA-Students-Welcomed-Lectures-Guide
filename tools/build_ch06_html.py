#!/usr/bin/env python3
"""
build_ch06_html.py
生成《高等数学·直觉讲义》第06章_一元函数积分学的应用.html。
复用第02章内嵌的离线 MathJax，内含「旋转体圆盘切片实验室」与「抽水做功分层微元实验室」两大原生 Canvas 互动部件。
"""

from __future__ import annotations
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
REF_HTML = REPO_ROOT / "高等数学/直觉讲义/第02章_极限与连续.html"
OUT_HTML = REPO_ROOT / "高等数学/直觉讲义/第06章_一元函数积分学的应用.html"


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
<title>第06章 一元函数积分学的应用｜高数直觉讲义</title>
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
.sidebar::before { content: "06"; position: absolute; right: 12px; top: 92px; font: 700 128px/1 Georgia, serif; color: rgba(255,255,255,.04); pointer-events: none; }
.brand { display: flex; align-items: center; gap: 11px; font-size: .76rem; letter-spacing: .16em; color: #b7d1c9; }
.brand-mark { display: inline-grid; place-items: center; width: 38px; height: 38px; border: 1px solid rgba(255,255,255,.45); border-radius: 50%; color: #f0d4a0; font: 700 .9rem Georgia, serif; }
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
.card-title { margin: 0 0 10px; font-weight: 700; font-size: 1rem; color: var(--teal-deep); }
.card-gold .card-title { color: #7e571c; }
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
    <div class="brand"><span class="brand-mark">dV</span><span>高数直觉讲义</span></div>
    <p class="side-kicker">同济 · 第八版上册</p>
    <h2 class="side-title">第六章<br>定积分的应用</h2>
    <p class="side-subtitle">万变不离微元法：切薄片，写 dU，加起来</p>
    <hr class="side-rule">
    <nav class="toc" aria-label="本册目录">
      <ol class="toc-list">
        <li class="toc-top"><a href="#sec-0">开胃菜：一招“微元法”通吃几何与物理</a></li>
        <li class="toc-top"><a href="#sec-1">6.1 微元法三步口诀</a></li>
        <li class="toc-top"><a href="#sec-2">6.2 几何应用：面积、旋转体体积与弧长</a>
          <ol class="toc-sub">
            <li><a href="#sub-2-1">公式总表与几何微元直觉</a></li>
            <li><a href="#sub-2-2">互动实验：旋转体圆盘切片实验室</a></li>
          </ol>
        </li>
        <li class="toc-top"><a href="#sec-3">6.3 物理应用：变力做功与抽水模型</a>
          <ol class="toc-sub">
            <li><a href="#sub-3-1">互动实验：圆锥水箱抽水做功</a></li>
          </ol>
        </li>
        <li class="toc-top"><a href="#sec-4">章末收束：随堂小练与下一站</a></li>
      </ol>
    </nav>
  </aside>

  <main class="main">
    <header class="hero">
      <span class="hero-tag">第六册 · 几何与物理建模实战</span>
      <h1>第06章　一元函数积分学的应用</h1>
      <p class="hero-lead">很多人觉得这一章公式太多背不住——面积、旋转体、弧长、抽水、水压……其实它们全都是<strong>同一件事</strong>：把一个弯曲或不均匀的量，切成无数极薄的“近似均匀薄片”，写出这一片的微元 <span class="math-inline">\(dU\)</span>，最后套上积分号 <span class="math-inline">\(\int_a^b dU\)</span>。</p>
    </header>

    <section class="chapter-sec" id="sec-0">
      <h2 class="sec-title">开胃菜：一招“微元法”通吃几何与物理</h2>
      <p>想算一根密度不均匀的铁棒有多重？把铁棒切成无数厚度为 <span class="math-inline">\(dx\)</span> 的小硬币，每枚小硬币薄到密度几乎恒定为 <span class="math-inline">\(\rho(x)\)</span>，于是这一片的质量微元就是 <span class="math-inline">\(dm = \rho(x)\,dx\)</span>，整根铁棒总质量立刻写成 <span class="math-inline">\(m = \int_a^b \rho(x)\,dx\)</span>。几何体积、水坝压力、变力做功，全都是这个套路。</p>
    </section>

    <section class="chapter-sec" id="sec-1">
      <h2 class="sec-title">6.1 微元法三步口诀</h2>
      <div class="card card-teal">
        <div class="card-title">微元法标准三步走</div>
        <ol style="margin-bottom:0;">
          <li><strong>定坐标、选变量</strong>：挑一个顺手的积分变量（<span class="math-inline">\(x\)</span>、<span class="math-inline">\(y\)</span> 或极角 <span class="math-inline">\(\theta\)</span>），确定变化区间 <span class="math-inline">\([a, b]\)</span>。</li>
          <li><strong>切薄片、写微元</strong>：在任意位置取一小段 <span class="math-inline">\([x, x+dx]\)</span>，用“以直代曲 / 以常代变”写出这一薄片的近似贡献 <span class="math-inline">\(dU = f(x)\,dx\)</span>。</li>
          <li><strong>加起来、算积分</strong>：令总量 <span class="math-inline">\(U = \int_a^b f(x)\,dx\)</span>，用第 5 章的技法算出结果。</li>
        </ol>
      </div>
    </section>

    <section class="chapter-sec" id="sec-2">
      <h2 class="sec-title">6.2 几何应用：面积、旋转体体积与弧长</h2>
      <h3 class="sub-title" id="sub-2-1">几何微元速查表（别死背，看清那一片长什么样）</h3>
      <table>
        <thead>
          <tr><th>几何量</th><th>薄片形状（直觉画面）</th><th>微元表达式 <span class="math-inline">\(dU\)</span></th></tr>
        </thead>
        <tbody>
          <tr><td>直角坐标平面面积</td><td>宽 <span class="math-inline">\(dx\)</span>、高 <span class="math-inline">\(|y_{\text{上}}-y_{\text{下}}|\)</span> 的窄矩形</td><td><span class="math-inline">\(dA = |f(x)-g(x)|\,dx\)</span></td></tr>
          <tr><td>极坐标曲边扇形面积</td><td>半径 <span class="math-inline">\(r(\theta)\)</span>、圆心角 <span class="math-inline">\(d\theta\)</span> 的窄披萨扇形</td><td><span class="math-inline">\(dA = \dfrac{1}{2}[r(\theta)]^2\,d\theta\)</span></td></tr>
          <tr><td>绕 <span class="math-inline">\(x\)</span> 轴旋转体体积（圆盘法）</td><td>半径 <span class="math-inline">\(|y|\)</span>、厚度 <span class="math-inline">\(dx\)</span> 的薄硬币</td><td><span class="math-inline">\(dV = \pi [f(x)]^2\,dx\)</span></td></tr>
          <tr><td>绕 <span class="math-inline">\(y\)</span> 轴旋转体体积（柱壳法）</td><td>半径 <span class="math-inline">\(x\)</span>、高 <span class="math-inline">\(y\)</span>、厚 <span class="math-inline">\(dx\)</span> 的空心卫生纸筒</td><td><span class="math-inline">\(dV = 2\pi x |f(x)|\,dx\)</span></td></tr>
          <tr><td>平面曲线弧长</td><td>直角边为 <span class="math-inline">\(dx, dy\)</span> 的微小斜边</td><td><span class="math-inline">\(ds = \sqrt{1+[y'(x)]^2}\,dx\)</span></td></tr>
        </tbody>
      </table>

      <h3 class="sub-title" id="sub-2-2">互动实验：旋转体圆盘切片实验室</h3>
      <div class="widget">
        <div class="widget-head">
          <span class="widget-title">部件一：拖动切片数 <span class="math-inline">\(n\)</span>，看薄硬币堆出旋转体体积</span>
          <span class="widget-badge">圆盘法可视化</span>
        </div>
        <div class="widget-controls">
          <label>旋转母线：
            <select id="vol-fn">
              <option value="sqrt">y = √x 在 [0, 4]（旋转抛物面，真值 8π）</option>
              <option value="cone">y = 0.5x 在 [0, 4]（圆锥，真值 16π/3）</option>
              <option value="sin">y = 1.6 sin(πx/4) 在 [0, 4]（纺锤体）</option>
            </select>
          </label>
          <label>圆盘片数 n：<input type="range" id="vol-n" min="3" max="45" step="1" value="10"><span id="vol-n-val">10</span></label>
        </div>
        <canvas class="interactive-canvas" id="canvas-vol" width="720" height="340"></canvas>
        <div class="widget-readout" id="vol-readout"></div>
      </div>
    </section>

    <section class="chapter-sec" id="sec-3">
      <h2 class="sec-title">6.3 物理应用：变力做功与抽水模型</h2>
      <p>把一满池水全部抽到池口，为什么不能直接用“总重量 <span class="math-inline">\(\times\)</span> 池深”？因为<strong>水面那一层几乎不用提，池底那一层却要提整整一个池深</strong>！所以必须沿深度 <span class="math-inline">\(y\)</span> 把水切成厚度为 <span class="math-inline">\(dy\)</span> 的水平薄水片：第 <span class="math-inline">\(y\)</span> 层薄水片的体积是 <span class="math-inline">\(A(y)\,dy\)</span>，需要提升的高度是 <span class="math-inline">\(y\)</span>，于是做功微元为：</p>
      <span class="math-display">\[ dW = \rho g \cdot A(y)\,dy \cdot y, \qquad W = \int_0^H \rho g y A(y)\,dy. \]</span>

      <h3 class="sub-title" id="sub-3-1">互动实验：圆锥水箱抽水做功实验室</h3>
      <div class="widget">
        <div class="widget-head">
          <span class="widget-title">部件二：拖动抽水深度 <span class="math-inline">\(y\)</span>，观察薄水层微元 <span class="math-inline">\(dW\)</span> 的累计变化</span>
          <span class="widget-badge">物理微元建模</span>
        </div>
        <div class="widget-controls">
          <label>已抽出深度 y (m)：<input type="range" id="pump-y" min="0" max="4" step="0.05" value="2.0"><span id="pump-y-val">2.00</span> m</label>
          <span style="color:var(--muted);">倒立圆锥水箱：顶半径 R = 2 m，总深 H = 4 m</span>
        </div>
        <canvas class="interactive-canvas" id="canvas-pump" width="720" height="340"></canvas>
        <div class="widget-readout" id="pump-readout"></div>
      </div>

      <div class="example-box">
        <div class="example-head">例 6.1　求上述倒立圆锥水箱（<span class="math-inline">\(R=2\text{ m}, H=4\text{ m}\)</span>）将满箱水全部抽至箱口所做的功。</div>
        <p><span class="step-tag">思路</span>以箱口为 <span class="math-inline">\(y=0\)</span>、向下为正方向。在深度 <span class="math-inline">\(y\)</span> 处，由相似三角形得水片半径 <span class="math-inline">\(r(y) = R\left(1-\dfrac{y}{H}\right) = 2\left(1-\dfrac{y}{4}\right)\)</span>。</p>
        <p><span class="step-tag">解答</span>
        <span class="math-display">\[ W = \int_0^4 \rho g y \cdot \pi \left[2\left(1-\frac{y}{4}\right)\right]^2 dy = 4\pi\rho g \int_0^4 \left(y - \frac{y^2}{2} + \frac{y^3}{16}\right) dy = \frac{16}{3}\pi\rho g \;\text{(J)}. \]</span></p>
        <p><span class="step-tag lookback">回看</span>注意总水量重心刚好在离顶面 <span class="math-inline">\(\frac{1}{4}H = 1\text{ m}\)</span> 处，满箱水体积 <span class="math-inline">\(V=\frac{1}{3}\pi R^2 H = \frac{16}{3}\pi\)</span>，乘以重心提升高度 <span class="math-inline">\(1\text{ m}\)</span> 正好等于 <span class="math-inline">\(\frac{16}{3}\pi\rho g\)</span>，完美自洽！</p>
      </div>
    </section>

    <section class="chapter-sec" id="sec-4">
      <h2 class="sec-title">章末收束：随堂小练与下一站</h2>
      <ol>
        <li><strong>[基础]</strong> 求抛物线 <span class="math-inline">\(y = x^2\)</span> 与直线 <span class="math-inline">\(y = x\)</span> 所围平面图形的面积。</li>
        <li><strong>[基础]</strong> 求上述图形绕 <span class="math-inline">\(x\)</span> 轴旋转一周所得旋转体的体积。</li>
        <li><strong>[进阶]</strong> 求心形线 <span class="math-inline">\(r = a(1+\cos\theta) \; (a \gt 0)\)</span> 所围成的总面积。</li>
      </ol>
      <details class="answer">
        <summary>点击展开参考答案与关键步骤</summary>
        <ol>
          <li>交点为 <span class="math-inline">\(x=0, 1\)</span>，面积 <span class="math-inline">\(A = \int_0^1 (x - x^2)\,dx = \frac{1}{2} - \frac{1}{3} = \frac{1}{6}\)</span>。</li>
          <li>垫圈法（外圆减内圆）：<span class="math-inline">\(V = \pi \int_0^1 (x^2 - x^4)\,dx = \pi(\frac{1}{3}-\frac{1}{5}) = \frac{2\pi}{15}\)</span>。</li>
          <li>由对称性：<span class="math-inline">\(A = 2 \cdot \frac{1}{2}\int_0^\pi a^2(1+\cos\theta)^2\,d\theta = a^2\int_0^\pi (1 + 2\cos\theta + \frac{1+\cos 2\theta}{2})\,d\theta = \frac{3}{2}\pi a^2\)</span>。</li>
        </ol>
      </details>
      <div class="card card-teal">
        <div class="card-title">下一站：第 07 章《微分方程》</div>
        <p style="margin-bottom:0;">至此，微分的“求导”和积分的“加总”你已全部打通！最后一章我们将把导数和函数写进同一条方程，用 <a href="第07章_微分方程.html">第07章_微分方程.html</a> 预测自然界的一切动态演化。</p>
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

/* ============ 第06章原生 JS 互动部件 ============ */
(function () {
  // 部件一：旋转体圆盘切片
  var cVol = document.getElementById('canvas-vol');
  var selVol = document.getElementById('vol-fn');
  var rngVol = document.getElementById('vol-n');
  var valVol = document.getElementById('vol-n-val');
  var outVol = document.getElementById('vol-readout');

  function drawVol() {
    if (!cVol) return;
    var ctx = cVol.getContext('2d');
    var W = cVol.width, H = cVol.height;
    ctx.clearRect(0, 0, W, H);
    var n = parseInt(rngVol.value, 10);
    valVol.textContent = n;
    var kind = selVol.value;

    var cfg = kind === 'sqrt'
      ? { exact: 8 * Math.PI, f: function (x) { return Math.sqrt(x); } }
      : kind === 'cone'
      ? { exact: (16 / 3) * Math.PI, f: function (x) { return 0.5 * x; } }
      : { exact: 1.6 * 1.6 * 2 * Math.PI, f: function (x) { return 1.6 * Math.sin(Math.PI * x / 4); } };

    var ox = 76, cy = H / 2, sx = 140, sy = 62;
    ctx.strokeStyle = '#9aa8a3'; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.moveTo(40, cy); ctx.lineTo(W - 30, cy); ctx.stroke();

    var dx = 4 / n, approx = 0;
    for (var i = 0; i < n; i++) {
      var xm = (i + 0.5) * dx;
      var r = cfg.f(xm);
      approx += Math.PI * r * r * dx;
      var xL = ox + i * dx * sx, w = dx * sx, hr = r * sy;
      ctx.fillStyle = 'rgba(21,91,85,0.18)';
      ctx.strokeStyle = '#155b55'; ctx.lineWidth = 1.1;
      ctx.fillRect(xL, cy - hr, w, hr * 2);
      ctx.strokeRect(xL, cy - hr, w, hr * 2);
      // 3D hint ellipse on right face
      ctx.beginPath();
      ctx.ellipse(xL + w, cy, Math.min(10, w * 0.35), Math.max(1, hr), 0, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(183,134,62,0.28)';
      ctx.fill(); ctx.stroke();
    }

    // Upper & lower generating curves
    ctx.strokeStyle = '#9a4e3c'; ctx.lineWidth = 2.5;
    [1, -1].forEach(function (sgn) {
      ctx.beginPath();
      for (var x = 0; x <= 4; x += 0.04) {
        var px = ox + x * sx, py = cy - sgn * cfg.f(x) * sy;
        if (x === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.stroke();
    });

    outVol.innerHTML =
      '<span style="color:#155b55;font-weight:700;">圆盘累加体积 ≈ ' + approx.toFixed(2) + '</span>' +
      '<span style="color:#9a4e3c;font-weight:700;">精确体积 = ' + cfg.exact.toFixed(2) + '</span>' +
      '<span>相对误差：' + (Math.abs(approx - cfg.exact) / cfg.exact * 100).toFixed(2) + '%</span>';
  }
  if (selVol) {
    selVol.addEventListener('change', drawVol);
    rngVol.addEventListener('input', drawVol);
    drawVol();
  }

  // 部件二：圆锥水箱抽水做功
  var cPump = document.getElementById('canvas-pump');
  var rngPump = document.getElementById('pump-y');
  var valPump = document.getElementById('pump-y-val');
  var outPump = document.getElementById('pump-readout');

  function drawPump() {
    if (!cPump) return;
    var ctx = cPump.getContext('2d');
    var W = cPump.width, H = cPump.height;
    ctx.clearRect(0, 0, W, H);
    var yCur = parseFloat(rngPump.value);
    valPump.textContent = yCur.toFixed(2);

    var cx = W * 0.35, topY = 42, coneH = 240, topR = 120;
    var yPx = topY + (yCur / 4) * coneH;
    var curR = topR * (1 - yCur / 4);

    // Remaining water (from yCur to 4)
    ctx.fillStyle = 'rgba(21,91,85,0.26)';
    ctx.beginPath();
    ctx.moveTo(cx - curR, yPx);
    ctx.lineTo(cx + curR, yPx);
    ctx.lineTo(cx, topY + coneH);
    ctx.closePath();
    ctx.fill();

    // Highlighted thin slice dy at yCur
    ctx.fillStyle = 'rgba(183,134,62,0.75)';
    ctx.fillRect(cx - curR, yPx - 4, curR * 2, 8);

    // Cone outline
    ctx.strokeStyle = '#243330'; ctx.lineWidth = 2.2;
    ctx.beginPath();
    ctx.moveTo(cx - topR, topY);
    ctx.lineTo(cx + topR, topY);
    ctx.lineTo(cx, topY + coneH);
    ctx.closePath();
    ctx.stroke();

    // Lift height arrow
    ctx.strokeStyle = '#9a4e3c'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(cx + topR + 28, topY); ctx.lineTo(cx + topR + 28, yPx); ctx.stroke();
    ctx.fillStyle = '#9a4e3c'; ctx.font = 'bold 13px sans-serif';
    ctx.fillText('提升高度 y = ' + yCur.toFixed(2) + ' m', cx + topR + 38, (topY + yPx) / 2 + 4);

    // Cumulative work W(y) / (pi * rho * g) = 4 * (y^2/2 - y^3/6 + y^4/64)
    var wUnit = 4 * (yCur * yCur / 2 - Math.pow(yCur, 3) / 6 + Math.pow(yCur, 4) / 64);
    var wTotal = 16 / 3;
    var pct = (wUnit / wTotal) * 100;

    // Right side progress bar
    var bx = W * 0.68, bw = 170, bh = 22;
    ctx.fillStyle = '#243330'; ctx.font = 'bold 13px sans-serif';
    ctx.fillText('累计做功进度：' + pct.toFixed(1) + '%', bx, topY + 30);
    ctx.fillStyle = '#e8e2d5'; ctx.fillRect(bx, topY + 46, bw, bh);
    ctx.fillStyle = '#155b55'; ctx.fillRect(bx, topY + 46, bw * (pct / 100), bh);
    ctx.strokeStyle = '#103e3b'; ctx.strokeRect(bx, topY + 46, bw, bh);

    outPump.innerHTML =
      '<span style="color:#b7863e;font-weight:700;">当前水片半径 r(y) = ' + (2 * (1 - yCur / 4)).toFixed(2) + ' m</span>' +
      '<span style="color:#155b55;font-weight:700;">已做功 W(y) = ' + wUnit.toFixed(2) + ' πρg J（总功 5.33 πρg J）</span>';
  }
  if (rngPump) {
    rngPump.addEventListener('input', drawPump);
    drawPump();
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
