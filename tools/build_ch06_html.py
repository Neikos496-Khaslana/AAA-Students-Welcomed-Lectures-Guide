#!/usr/bin/env python3
"""
build_ch06_html.py
生成《高等数学·直觉讲义》第06章_一元函数积分学的应用.html（深度重写版）。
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
.sidebar { position: sticky; top: 0; align-self: start; height: 100vh; overflow-y: auto; color: #e6f0eb; background: linear-gradient(180deg, #123f3b 0%, #0d302e 100%); padding: 34px 23px 26px; }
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
    <div class="brand"><span class="brand-mark">06</span><span>高数直觉讲义</span></div>
    <p class="side-kicker">同济 · 第八版上册</p>
    <h2 class="side-title">第六章<br>定积分的应用</h2>
    <p class="side-subtitle">别死背公式，看清切出来的那一薄片长什么样</p>
    <hr class="side-rule">
    <nav class="toc" aria-label="本册目录">
      <ol class="toc-list">
        <li class="toc-top"><a href="#sec-0">开胃菜：为什么这一章看着公式很多，其实只有一招</a></li>
        <li class="toc-top"><a href="#sec-1">6.1 微元法的本质与适用前提</a></li>
        <li class="toc-top"><a href="#sec-2">6.2 几何应用：面积、旋转体体积与弧长</a>
          <ol class="toc-sub">
            <li><a href="#sub-2-1">五类几何微元的直观推导</a></li>
            <li><a href="#sub-2-2">互动实验：圆盘切片逼近旋转体体积</a></li>
            <li><a href="#sub-2-3">圆盘法 vs 柱壳法：什么时候该换切法</a></li>
          </ol>
        </li>
        <li class="toc-top"><a href="#sec-3">6.3 物理应用：抽水做功与水静压力</a>
          <ol class="toc-sub">
            <li><a href="#sub-3-1">互动实验：圆锥水箱抽水做功</a></li>
            <li><a href="#sub-3-2">例题车间：抽水做功与闸门侧压力</a></li>
          </ol>
        </li>
        <li class="toc-top"><a href="#sec-4">章末收束：题型反应表与过关自测</a></li>
      </ol>
    </nav>
  </aside>

  <main class="main">
    <header class="hero">
      <span class="hero-tag">第六册 · 几何与物理建模</span>
      <h1>第06章　一元函数积分学的应用</h1>
      <p class="hero-lead">学到这一章，很多同学会试图把面积、极坐标面积、绕 <span class="math-inline">\(x\)</span> 轴体积、绕 <span class="math-inline">\(y\)</span> 轴体积、弧长、抽水、水压十几条公式硬背下来，结果考场上只要旋转轴平移一格（比如绕 <span class="math-inline">\(x = 2\)</span> 旋转）就全乱套。其实只要掌握<strong>微元法</strong>，现推一条公式只要十秒钟。</p>
    </header>

    <section class="chapter-sec" id="sec-0">
      <h2 class="sec-title">开胃菜：为什么这一章看着公式很多，其实只有一招</h2>
      <p>微积分处理“不规则、不均匀”对象的思路非常朴素：<strong>把它切得足够薄，薄到在这一小片上可以当成规则/均匀的来算</strong>，写出这一小片的近似值 <span class="math-inline">\(dU = f(x)\,dx\)</span>，最后从头到尾积分起来 <span class="math-inline">\(U = \int_a^b f(x)\,dx\)</span>。</p>
      <p>唯一要注意的是：切出来的局部近似，误差必须是 <span class="math-inline">\(dx\)</span> 的<strong>高阶无穷小</strong> <span class="math-inline">\(o(dx)\)</span>，这样累加后极限才不会跑偏。下面每一条公式，我们都直接从“那一片的形状”现推出来。</p>
    </section>

    <section class="chapter-sec" id="sec-1">
      <h2 class="sec-title">6.1 微元法的本质与适用前提</h2>
      <div class="card card-teal">
        <div class="card-title">微元法三步走（检查量是否具有“区间可加性”）</div>
        <ol style="margin-bottom:0;">
          <li><strong>定坐标系与积分变量</strong>：挑最顺手的变量（<span class="math-inline">\(x\)</span>、<span class="math-inline">\(y\)</span> 或 <span class="math-inline">\(\theta\)</span>），画出草图并标清范围 <span class="math-inline">\([a, b]\)</span>。</li>
          <li><strong>任取小段写微元</strong>：在 <span class="math-inline">\([x, x+dx]\)</span> 上，把变化的量先当常数，写出这一小片的贡献 <span class="math-inline">\(dU = f(x)\,dx\)</span>。</li>
          <li><strong>定限积分</strong>：<span class="math-inline">\(U = \int_a^b f(x)\,dx\)</span>，注意上下限必须与微元变量保持一致。</li>
        </ol>
      </div>
    </section>

    <section class="chapter-sec" id="sec-2">
      <h2 class="sec-title">6.2 几何应用：面积、旋转体体积与弧长</h2>

      <h3 class="sub-title" id="sub-2-1">五类几何微元的直观推导</h3>
      <table>
        <thead>
          <tr><th>所求量</th><th>这一小片长什么样</th><th>微元表达式 <span class="math-inline">\(dU\)</span></th></tr>
        </thead>
        <tbody>
          <tr><td>直角坐标平面面积</td><td>宽 <span class="math-inline">\(dx\)</span>、高 <span class="math-inline">\(|y_{\text{上}}-y_{\text{下}}|\)</span> 的窄竖条</td><td><span class="math-inline">\(dA = |y_{\text{上}}-y_{\text{下}}|\,dx\)</span></td></tr>
          <tr><td>极坐标曲边扇形面积</td><td>半径 <span class="math-inline">\(r(\theta)\)</span>、圆心角 <span class="math-inline">\(d\theta\)</span> 的窄扇形（面积 <span class="math-inline">\(\frac{1}{2}r^2\theta\)</span>）</td><td><span class="math-inline">\(dA = \dfrac{1}{2}[r(\theta)]^2\,d\theta\)</span></td></tr>
          <tr><td>绕 <span class="math-inline">\(x\)</span> 轴旋转体体积（圆盘法）</td><td>半径 <span class="math-inline">\(|y|\)</span>、厚度 <span class="math-inline">\(dx\)</span> 的薄圆柱片</td><td><span class="math-inline">\(dV = \pi y^2\,dx\)</span></td></tr>
          <tr><td>绕 <span class="math-inline">\(y\)</span> 轴旋转体体积（柱壳法）</td><td>半径 <span class="math-inline">\(x\)</span>、高 <span class="math-inline">\(|y|\)</span>、壁厚 <span class="math-inline">\(dx\)</span> 的空心圆筒展开成薄长方体</td><td><span class="math-inline">\(dV = 2\pi x |y|\,dx\)</span></td></tr>
          <tr><td>平面曲线弧长</td><td>直角边为 <span class="math-inline">\(dx, dy\)</span> 的微小直角三角形斜边</td><td><span class="math-inline">\(ds = \sqrt{(dx)^2+(dy)^2} = \sqrt{1+[y']^2}\,dx\)</span></td></tr>
        </tbody>
      </table>

      <h3 class="sub-title" id="sub-2-2">互动实验：圆盘切片逼近旋转体体积</h3>
      <div class="widget">
        <div class="widget-head">
          <span class="widget-title">实验一：调整圆盘片数 <span class="math-inline">\(n\)</span>，观察薄圆柱片累加逼近旋转体</span>
        </div>
        <p class="widget-note">当 <span class="math-inline">\(n = 6\)</span> 时，你能清楚看见每个薄圆柱的台阶误差；把 <span class="math-inline">\(n\)</span> 拖到 40 以上，台阶基本贴合母线轮廓，累加体积收敛到精确积分值。</p>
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

      <h3 class="sub-title" id="sub-2-3">圆盘法 vs 柱壳法：什么时候该换切法？</h3>
      <p>求由 <span class="math-inline">\(y = \sin x \; (0 \le x \le \pi)\)</span> 与 <span class="math-inline">\(x\)</span> 轴围成的图形绕 <strong><span class="math-inline">\(y\)</span> 轴</strong>旋转的体积：如果硬要用水平圆盘法（对 <span class="math-inline">\(y\)</span> 积分），就得反解 <span class="math-inline">\(x = \arcsin y\)</span> 和 <span class="math-inline">\(x = \pi - \arcsin y\)</span>，算起来很折腾；改用<strong>柱壳法</strong>（对 <span class="math-inline">\(x\)</span> 积分），直接写 <span class="math-inline">\(V = \int_0^\pi 2\pi x \sin x\,dx\)</span>，一次分部积分立刻出答案 <span class="math-inline">\(2\pi^2\)</span>。</p>
      <div class="card card-rose">
        <div class="card-title">高频排雷：旋转轴平移时怎么改公式？</div>
        <p style="margin-bottom:0;">记住<strong>公式里的半径永远是“微元到旋转轴的距离”</strong>，而不是死板的 <span class="math-inline">\(x\)</span> 或 <span class="math-inline">\(y\)</span>。例如曲线 <span class="math-inline">\(y = f(x)\)</span> 绕直线 <span class="math-inline">\(x = -1\)</span> 旋转，用柱壳法时，位置 <span class="math-inline">\(x\)</span> 处的圆筒半径是 <span class="math-inline">\(x - (-1) = x + 1\)</span>，微元立刻改成 <span class="math-inline">\(dV = 2\pi (x+1)|f(x)|\,dx\)</span>。</p>
      </div>
    </section>

    <section class="chapter-sec" id="sec-3">
      <h2 class="sec-title">6.3 物理应用：抽水做功与水静压力</h2>
      <p>物理应用题考得最多的就两类，它们的区别一句话就能分清：</p>
      <ul>
        <li><strong>抽水做功</strong>：不同深度的水被提升的高度不同。取深度 <span class="math-inline">\(y\)</span> 处厚 <span class="math-inline">\(dy\)</span> 的水平薄水片，重 <span class="math-inline">\(\rho g A(y)\,dy\)</span>，提升距离 <span class="math-inline">\(y\)</span>，所以 <span class="math-inline">\(dW = \rho g y A(y)\,dy\)</span>。</li>
        <li><strong>液体对竖直闸门的侧压力</strong>：不同深度的水压强 <span class="math-inline">\(p = \rho g y\)</span> 不同。取深度 <span class="math-inline">\(y\)</span> 处宽 <span class="math-inline">\(w(y)\)、高 <span class="math-inline">\(dy\)</span> 的水平窄条，压强近似恒定，所以 <span class="math-inline">\(dF = \rho g y \cdot w(y)\,dy\)</span>。</li>
      </ul>

      <h3 class="sub-title" id="sub-3-1">互动实验：圆锥水箱抽水做功</h3>
      <div class="widget">
        <div class="widget-head">
          <span class="widget-title">实验二：拖动液面下降深度 <span class="math-inline">\(y\)</span>，观察薄水层半径与做功累积</span>
        </div>
        <p class="widget-note">把深度 <span class="math-inline">\(y\)</span> 从 0 缓慢拉到 4 m：注意前一半深度（0 到 2 m）虽然提得矮，但横截面积大得多，已经占掉了大部分总功；越接近尖底，水层越窄，对总功的增量越来越小。</p>
        <div class="widget-controls">
          <label>已抽出深度 y (m)：<input type="range" id="pump-y" min="0" max="4" step="0.05" value="2.0"><span id="pump-y-val">2.00</span> m</label>
          <span style="color:var(--muted);">倒立圆锥水箱：顶半径 R = 2 m，总深 H = 4 m</span>
        </div>
        <canvas class="interactive-canvas" id="canvas-pump" width="720" height="340"></canvas>
        <div class="widget-readout" id="pump-readout"></div>
      </div>

      <h3 class="sub-title" id="sub-3-2">例题车间：抽水做功与弧长计算</h3>
      <div class="example-box">
        <div class="example-head">例 6.1　将上述倒立圆锥水箱（<span class="math-inline">\(R=2\text{ m}, H=4\text{ m}\)</span>）内的满箱水全部抽至箱口，求所做的功。</div>
        <p><span class="step-tag">思路</span>以箱口为原点、<span class="math-inline">\(y\)</span> 轴竖直向下。深度 <span class="math-inline">\(y\)</span> 处横截面是圆，由相似三角形得半径 <span class="math-inline">\(r(y) = 2\left(1 - \frac{y}{4}\right)\)</span>。</p>
        <p><span class="step-tag">解答</span>
        <span class="math-display">\[ W = \int_0^4 \rho g y \cdot \pi \left[2\left(1-\frac{y}{4}\right)\right]^2 dy = 4\pi\rho g \int_0^4 \left(y - \frac{y^2}{2} + \frac{y^3}{16}\right) dy = \frac{16}{3}\pi\rho g \;\text{(J)}. \]</span></p>
        <p><span class="step-tag lookback">回看</span>用重心法交叉验证：圆锥满水体积 <span class="math-inline">\(V = \frac{1}{3}\pi R^2 H = \frac{16}{3}\pi\)</span>，重心在离顶面 <span class="math-inline">\(\frac{1}{4}H = 1\text{ m}\)</span> 处，总重乘以重心提升高度正好也是 <span class="math-inline">\(\frac{16}{3}\pi\rho g\)</span>。</p>
      </div>
    </section>

    <section class="chapter-sec" id="sec-4">
      <h2 class="sec-title">章末收束：题型反应表与过关自测</h2>
      <table>
        <thead>
          <tr><th>看到什么问题</th><th>第一反应</th></tr>
        </thead>
        <tbody>
          <tr><td>两条曲线围成的面积，边界左右更好表示</td><td>把积分变量换成 <span class="math-inline">\(y\)</span>，写 <span class="math-inline">\(\int_c^d (x_{\text{右}} - x_{\text{左}})\,dy\)</span>，避免拆成两段</td></tr>
          <tr><td>绕 <span class="math-inline">\(y\)</span> 轴旋转但 <span class="math-inline">\(x\)</span> 不好反解</td><td>果断改用柱壳法 <span class="math-inline">\(V = \int_a^b 2\pi x |y|\,dx\)</span></td></tr>
          <tr><td>求极坐标曲线围成的面积</td><td>先画草图找清楚对称性与 <span class="math-inline">\(r \ge 0\)</span> 的 <span class="math-inline">\(\theta\)</span> 范围，再套 <span class="math-inline">\(\frac{1}{2}\int_\alpha^\beta r^2\,d\theta\)</span></td></tr>
          <tr><td>物理题（抽水 / 侧压力 / 变力）</td><td>先定坐标系方向，在任意深度 <span class="math-inline">\(y\)</span> 画出一薄层，写清距离/压强与微元面积</td></tr>
        </tbody>
      </table>

      <h3 class="sub-title">过关自测（基础 3 题 + 进阶 3 题）</h3>
      <ol>
        <li><strong>[基础]</strong> 求抛物线 <span class="math-inline">\(y = x^2\)</span> 与直线 <span class="math-inline">\(y = x\)</span> 所围平面图形的面积。</li>
        <li><strong>[基础]</strong> 求上述图形绕 <span class="math-inline">\(x\)</span> 轴旋转一周所得旋转体的体积。</li>
        <li><strong>[基础]</strong> 求曲线 <span class="math-inline">\(y = \dfrac{2}{3}x^{3/2}\)</span> 在 <span class="math-inline">\(x \in [0, 3]\)</span> 上的弧长。</li>
        <li><strong>[进阶]</strong> 求心形线 <span class="math-inline">\(r = a(1+\cos\theta) \; (a \gt 0)\)</span> 所围成的总面积。</li>
        <li><strong>[进阶]</strong> 用柱壳法求 <span class="math-inline">\(y = \sin x \; (0 \le x \le \pi)\)</span> 与 <span class="math-inline">\(x\)</span> 轴所围图形绕 <span class="math-inline">\(y\)</span> 轴旋转的体积。</li>
        <li><strong>[进阶]</strong> 一块宽 4 m、高 3 m 的矩形闸门竖直浸没在水中，上沿与水面齐平，求水对闸门一侧的总压力（保留 <span class="math-inline">\(\rho g\)</span>）。</li>
      </ol>
      <details class="answer">
        <summary>展开参考答案与关键步骤</summary>
        <ol>
          <li>交点 <span class="math-inline">\(x=0, 1\)</span>，面积 <span class="math-inline">\(\int_0^1 (x - x^2)\,dx = \frac{1}{6}\)</span>。</li>
          <li>垫圈法（外半径 <span class="math-inline">\(x\)</span> 减内半径 <span class="math-inline">\(x^2\)</span>）：<span class="math-inline">\(\pi\int_0^1 (x^2 - x^4)\,dx = \frac{2\pi}{15}\)</span>。</li>
          <li><span class="math-inline">\(y' = x^{1/2}\)</span>，弧长 <span class="math-inline">\(\int_0^3 \sqrt{1+x}\,dx = \left[\frac{2}{3}(1+x)^{3/2}\right]_0^3 = \frac{14}{3}\)</span>。</li>
          <li>由对称性，<span class="math-inline">\(A = 2\cdot\frac{1}{2}\int_0^\pi a^2(1+\cos\theta)^2\,d\theta = \frac{3}{2}\pi a^2\)</span>。</li>
          <li><span class="math-inline">\(V = \int_0^\pi 2\pi x \sin x\,dx = 2\pi\left([-x\cos x]_0^\pi + \int_0^\pi \cos x\,dx\right) = 2\pi^2\)</span>。</li>
          <li>深度 <span class="math-inline">\(y \in [0, 3]\)</span> 处宽 4 m，微元 <span class="math-inline">\(dF = \rho g y \cdot 4\,dy\)</span>，总压力 <span class="math-inline">\(F = \int_0^3 4\rho g y\,dy = 18\rho g\)</span>。</li>
        </ol>
      </details>

      <div class="card card-teal">
        <div class="card-title">下一站：第 07 章《微分方程》</div>
        <p style="margin-bottom:0;">一元微积分的计算与应用到这里就齐了。最后一章 <a href="第07章_微分方程.html">第07章_微分方程.html</a> 把函数和它的导数放进同一条等式里，反过来解出未知函数本身。</p>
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
  var cVol = document.getElementById('canvas-vol'), selVol = document.getElementById('vol-fn');
  var rngVol = document.getElementById('vol-n'), valVol = document.getElementById('vol-n-val'), outVol = document.getElementById('vol-readout');
  function drawVol() {
    if (!cVol) return;
    var ctx = cVol.getContext('2d'), W = cVol.width, H = cVol.height;
    ctx.clearRect(0, 0, W, H);
    var n = parseInt(rngVol.value, 10); valVol.textContent = n;
    var kind = selVol.value;
    var cfg = kind === 'sqrt' ? { exact: 8 * Math.PI, f: Math.sqrt }
      : kind === 'cone' ? { exact: (16 / 3) * Math.PI, f: function (x) { return 0.5 * x; } }
      : { exact: 1.6 * 1.6 * 2 * Math.PI, f: function (x) { return 1.6 * Math.sin(Math.PI * x / 4); } };
    var ox = 76, cy = H / 2, sx = 140, sy = 62;
    ctx.strokeStyle = '#9aa8a3'; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.moveTo(40, cy); ctx.lineTo(W - 30, cy); ctx.stroke();
    var dx = 4 / n, approx = 0;
    for (var i = 0; i < n; i++) {
      var xm = (i + 0.5) * dx, r = cfg.f(xm);
      approx += Math.PI * r * r * dx;
      var xL = ox + i * dx * sx, w = dx * sx, hr = r * sy;
      ctx.fillStyle = 'rgba(21,91,85,0.18)'; ctx.strokeStyle = '#155b55'; ctx.lineWidth = 1.1;
      ctx.fillRect(xL, cy - hr, w, hr * 2); ctx.strokeRect(xL, cy - hr, w, hr * 2);
      ctx.beginPath(); ctx.ellipse(xL + w, cy, Math.min(10, w * 0.35), Math.max(1, hr), 0, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(183,134,62,0.28)'; ctx.fill(); ctx.stroke();
    }
    ctx.strokeStyle = '#9a4e3c'; ctx.lineWidth = 2.5;
    [1, -1].forEach(function (sgn) {
      ctx.beginPath();
      for (var x = 0; x <= 4; x += 0.04) { if (x === 0) ctx.moveTo(ox + x * sx, cy - sgn * cfg.f(x) * sy); else ctx.lineTo(ox + x * sx, cy - sgn * cfg.f(x) * sy); }
      ctx.stroke();
    });
    outVol.innerHTML = '<span style="color:#155b55;font-weight:700;">圆盘累加 ≈ ' + approx.toFixed(2) + '</span><span style="color:#9a4e3c;font-weight:700;">精确体积 = ' + cfg.exact.toFixed(2) + '</span><span>相对误差：' + (Math.abs(approx - cfg.exact) / cfg.exact * 100).toFixed(2) + '%</span>';
  }
  if (selVol) { selVol.addEventListener('change', drawVol); rngVol.addEventListener('input', drawVol); drawVol(); }

  var cPump = document.getElementById('canvas-pump'), rngPump = document.getElementById('pump-y');
  var valPump = document.getElementById('pump-y-val'), outPump = document.getElementById('pump-readout');
  function drawPump() {
    if (!cPump) return;
    var ctx = cPump.getContext('2d'), W = cPump.width, H = cPump.height;
    ctx.clearRect(0, 0, W, H);
    var yCur = parseFloat(rngPump.value); valPump.textContent = yCur.toFixed(2);
    var cx = W * 0.35, topY = 42, coneH = 240, topR = 120, yPx = topY + (yCur / 4) * coneH, curR = topR * (1 - yCur / 4);
    ctx.fillStyle = 'rgba(21,91,85,0.26)'; ctx.beginPath(); ctx.moveTo(cx - curR, yPx); ctx.lineTo(cx + curR, yPx); ctx.lineTo(cx, topY + coneH); ctx.closePath(); ctx.fill();
    ctx.fillStyle = 'rgba(183,134,62,0.75)'; ctx.fillRect(cx - curR, yPx - 4, curR * 2, 8);
    ctx.strokeStyle = '#243330'; ctx.lineWidth = 2.2; ctx.beginPath(); ctx.moveTo(cx - topR, topY); ctx.lineTo(cx + topR, topY); ctx.lineTo(cx, topY + coneH); ctx.closePath(); ctx.stroke();
    ctx.strokeStyle = '#9a4e3c'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(cx + topR + 28, topY); ctx.lineTo(cx + topR + 28, yPx); ctx.stroke();
    ctx.fillStyle = '#9a4e3c'; ctx.font = 'bold 13px sans-serif'; ctx.fillText('提升高度 y = ' + yCur.toFixed(2) + ' m', cx + topR + 38, (topY + yPx) / 2 + 4);
    var wUnit = 4 * (yCur * yCur / 2 - Math.pow(yCur, 3) / 6 + Math.pow(yCur, 4) / 64), pct = (wUnit / (16 / 3)) * 100;
    var bx = W * 0.68, bw = 170, bh = 22;
    ctx.fillStyle = '#243330'; ctx.font = 'bold 13px sans-serif'; ctx.fillText('累计做功：' + pct.toFixed(1) + '%', bx, topY + 30);
    ctx.fillStyle = '#e8e2d5'; ctx.fillRect(bx, topY + 46, bw, bh);
    ctx.fillStyle = '#155b55'; ctx.fillRect(bx, topY + 46, bw * (pct / 100), bh);
    ctx.strokeStyle = '#103e3b'; ctx.strokeRect(bx, topY + 46, bw, bh);
    outPump.innerHTML = '<span style="color:#b7863e;font-weight:700;">水片半径 r(y) = ' + (2 * (1 - yCur / 4)).toFixed(2) + ' m</span><span style="color:#155b55;font-weight:700;">已做功 W(y) = ' + wUnit.toFixed(2) + ' πρg J（总功 5.33 πρg J）</span>';
  }
  if (rngPump) { rngPump.addEventListener('input', drawPump); drawPump(); }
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
