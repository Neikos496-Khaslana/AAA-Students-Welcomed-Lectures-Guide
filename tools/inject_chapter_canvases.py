#!/usr/bin/env python3
"""
inject_chapter_canvases.py
为《高等数学·直觉讲义》第 03、04、07 章注入克制、清晰的原生 JS 互动实验（幂等可重复运行）。
"""

from __future__ import annotations
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
START_MARK = "<!-- AAA-CANVAS-WIDGET-START -->"
END_MARK = "<!-- AAA-CANVAS-WIDGET-END -->"

COMMON_WIDGET_CSS = """
<style id="aaa-canvas-lab-style">
.aaa-lab-box {
  background: #fffdf8; border: 1px solid #ddd5c5; border-top: 3px solid #155b55;
  border-radius: 14px; padding: 18px 20px; margin: 24px 0 30px;
  box-shadow: 0 8px 26px rgba(16,62,59,.06);
  font-family: "PingFang SC", "Microsoft YaHei", system-ui, sans-serif;
}
.aaa-lab-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 6px; }
.aaa-lab-title { font-weight: 700; color: #103e3b; font-size: 1.02rem; line-height: 1.4; }
.aaa-lab-note { margin: 0 0 12px; font-size: .88rem; color: #5c6b66; line-height: 1.7; }
.aaa-lab-ctrl {
  display: flex; flex-wrap: wrap; gap: 12px 16px; align-items: center;
  margin: 10px 0 14px; padding: 10px 14px; background: #f4efe3; border-radius: 10px; font-size: .88rem;
}
.aaa-lab-ctrl label { display: inline-flex; align-items: center; gap: 8px; font-weight: 600; color: #243330; flex-wrap: wrap; }
.aaa-lab-ctrl select, .aaa-lab-ctrl button {
  min-height: 34px; padding: 5px 10px; border-radius: 7px; border: 1px solid #d4cab6;
  background: #fffdf8; color: #243330; font-family: inherit; font-size: .86rem; cursor: pointer;
  max-width: 100%;
}
.aaa-lab-ctrl input[type="range"] { accent-color: #155b55; min-width: 120px; }
.aaa-lab-canvas {
  width: 100%; max-width: 720px; height: auto; aspect-ratio: 720 / 320;
  display: block; margin: 0 auto;
  background: #fffefb; border: 1px solid #ddd5c5; border-radius: 10px;
  cursor: crosshair; touch-action: manipulation;
}
.aaa-lab-readout {
  margin-top: 10px; font-size: .86rem; color: #556560;
  display: flex; flex-wrap: wrap; gap: 8px 16px; justify-content: center;
  text-align: center;
}
html.aaa-dark .aaa-lab-box { background: #202927; border-color: #354440; border-top-color: #58b4a4; }
html.aaa-dark .aaa-lab-title { color: #9ad2c7; }
html.aaa-dark .aaa-lab-note { color: #9fb2ac; }
html.aaa-dark .aaa-lab-ctrl { background: #18211f; }
html.aaa-dark .aaa-lab-ctrl label { color: #dce4e1; }
html.aaa-dark .aaa-lab-ctrl select, html.aaa-dark .aaa-lab-ctrl button {
  background: #232e2c; color: #dce4e1; border-color: #3b4f4a;
}
html.aaa-dark .aaa-lab-readout { color: #a7bab4; }
@media (max-width: 640px) {
  .aaa-lab-box { padding: 14px 12px; margin: 18px 0 24px; border-radius: 12px; }
  .aaa-lab-title { font-size: .96rem; }
  .aaa-lab-ctrl { flex-direction: column; align-items: stretch; padding: 10px 12px; gap: 10px; }
  .aaa-lab-ctrl label { width: 100%; justify-content: space-between; }
  .aaa-lab-ctrl select { width: 100%; }
  .aaa-lab-ctrl input[type="range"] { flex: 1 1 120px; }
  .aaa-lab-readout { font-size: .82rem; gap: 6px 12px; }
}
@media print { .aaa-lab-ctrl { display: none !important; } }
</style>
"""

WIDGET_CH03 = COMMON_WIDGET_CSS + r"""
<section class="aaa-lab-box" aria-label="互动图解：割线逼近切线">
  <div class="aaa-lab-head">
    <span class="aaa-lab-title">章前互动图解：把 Δx 慢慢拉向 0，观察割线如何变成切线</span>
  </div>
  <p class="aaa-lab-note">红线是过两点的割线，虚线是定点处的真实切线。拖动 Δx 滑块向左缩小时，留意下方“割线斜率 Δy/Δx”与“导数 f'(x₀)”的差值如何趋于 0。</p>
  <div class="aaa-lab-ctrl">
    <label>函数：
      <select id="ch03-fn">
        <option value="x2">f(x) = 0.5x²（x₀ = 1 处导数 = 1）</option>
        <option value="sin">f(x) = sin x（x₀ = 0.5 处导数 ≈ 0.878）</option>
        <option value="exp">f(x) = e^(0.5x)（x₀ = 1 处导数 ≈ 0.824）</option>
      </select>
    </label>
    <label>步长 Δx：<input type="range" id="ch03-dx" min="0.02" max="2.0" step="0.02" value="1.40"><span id="ch03-dx-v">1.40</span></label>
  </div>
  <canvas class="aaa-lab-canvas" id="ch03-canvas" width="720" height="320"></canvas>
  <div class="aaa-lab-readout" id="ch03-out"></div>
</section>
<script>
(function () {
  var cv = document.getElementById('ch03-canvas'), sel = document.getElementById('ch03-fn');
  var rng = document.getElementById('ch03-dx'), val = document.getElementById('ch03-dx-v'), out = document.getElementById('ch03-out');
  if (!cv) return;
  function draw() {
    var ctx = cv.getContext('2d'), W = cv.width, H = cv.height;
    ctx.clearRect(0, 0, W, H);
    var dx = parseFloat(rng.value); val.textContent = dx.toFixed(2);
    var k = sel.value;
    var cfg = k === 'x2' ? { x0: 1.0, f: function (x) { return 0.5 * x * x; }, df: function (x) { return x; } }
      : k === 'sin' ? { x0: 0.5, f: Math.sin, df: Math.cos }
      : { x0: 1.0, f: function (x) { return Math.exp(0.5 * x); }, df: function (x) { return 0.5 * Math.exp(0.5 * x); } };
    var ox = 150, oy = H - 56, sx = 120, sy = 76;
    function toX(x) { return ox + x * sx; }
    function toY(y) { return oy - y * sy; }
    ctx.strokeStyle = '#ebe5d8'; ctx.lineWidth = 1;
    for (var g = -1; g <= 4; g++) { ctx.beginPath(); ctx.moveTo(toX(g), 0); ctx.lineTo(toX(g), H); ctx.stroke(); ctx.beginPath(); ctx.moveTo(0, toY(g)); ctx.lineTo(W, toY(g)); ctx.stroke(); }
    ctx.strokeStyle = '#9aa8a3'; ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(0, oy); ctx.lineTo(W, oy); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(ox, 0); ctx.lineTo(ox, H); ctx.stroke();
    ctx.strokeStyle = '#155b55'; ctx.lineWidth = 2.6; ctx.beginPath();
    for (var x = -1.2; x <= 4.2; x += 0.03) { if (x === -1.2) ctx.moveTo(toX(x), toY(cfg.f(x))); else ctx.lineTo(toX(x), toY(cfg.f(x))); }
    ctx.stroke();
    var x0 = cfg.x0, y0 = cfg.f(x0), x1 = x0 + dx, y1 = cfg.f(x1), kSec = (y1 - y0) / dx, kTan = cfg.df(x0);
    ctx.save(); ctx.setLineDash([6, 5]); ctx.strokeStyle = '#b7863e'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(toX(x0 - 1.4), toY(y0 - 1.4 * kTan)); ctx.lineTo(toX(x0 + 2.4), toY(y0 + 2.4 * kTan)); ctx.stroke(); ctx.restore();
    ctx.strokeStyle = '#9a4e3c'; ctx.lineWidth = 2.2;
    ctx.beginPath(); ctx.moveTo(toX(x0 - 0.8), toY(y0 - 0.8 * kSec)); ctx.lineTo(toX(x1 + 0.8), toY(y1 + 0.8 * kSec)); ctx.stroke();
    ctx.fillStyle = '#155b55'; ctx.beginPath(); ctx.arc(toX(x0), toY(y0), 5.5, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#9a4e3c'; ctx.beginPath(); ctx.arc(toX(x1), toY(y1), 5.5, 0, Math.PI * 2); ctx.fill();
    out.innerHTML = '<span style="color:#9a4e3c;font-weight:700;">割线斜率 Δy/Δx = ' + kSec.toFixed(4) + '</span><span style="color:#b7863e;font-weight:700;">切线斜率 f\'(x₀) = ' + kTan.toFixed(4) + '</span><span>误差：' + Math.abs(kSec - kTan).toFixed(4) + '</span>';
  }
  sel.addEventListener('change', draw); rng.addEventListener('input', draw); draw();
})();
</script>
"""

WIDGET_CH04 = COMMON_WIDGET_CSS + r"""
<section class="aaa-lab-box" aria-label="互动图解：泰勒多项式逼近">
  <div class="aaa-lab-head">
    <span class="aaa-lab-title">章前互动图解：泰勒多项式怎样一阶阶贴近原函数</span>
  </div>
  <p class="aaa-lab-note">把阶数 N 从 1 慢慢拉到 9：多项式总是在展开点 x = 0 附近先贴合，随着阶数提高，贴合范围再一点点向两侧铺开——这就是“局部逼近”的直观含义。</p>
  <div class="aaa-lab-ctrl">
    <label>目标函数：
      <select id="ch04-fn">
        <option value="sin">f(x) = sin x（x = 0 处展开）</option>
        <option value="cos">f(x) = cos x（x = 0 处展开）</option>
        <option value="exp">f(x) = eˣ（x = 0 处展开）</option>
      </select>
    </label>
    <label>最高阶数 N：<input type="range" id="ch04-n" min="1" max="9" step="1" value="3"><span id="ch04-n-v">3</span></label>
  </div>
  <canvas class="aaa-lab-canvas" id="ch04-canvas" width="720" height="320"></canvas>
  <div class="aaa-lab-readout" id="ch04-out"></div>
</section>
<script>
(function () {
  var cv = document.getElementById('ch04-canvas'), sel = document.getElementById('ch04-fn');
  var rng = document.getElementById('ch04-n'), val = document.getElementById('ch04-n-v'), out = document.getElementById('ch04-out');
  if (!cv) return;
  function fact(k) { var r = 1; for (var i = 2; i <= k; i++) r *= i; return r; }
  function taylor(kind, x, N) {
    var s = 0;
    for (var k = 0; k <= N; k++) {
      if (kind === 'exp') s += Math.pow(x, k) / fact(k);
      else if (kind === 'sin' && k % 2 === 1) s += ((k % 4 === 1) ? 1 : -1) * Math.pow(x, k) / fact(k);
      else if (kind === 'cos' && k % 2 === 0) s += ((k % 4 === 0) ? 1 : -1) * Math.pow(x, k) / fact(k);
    }
    return s;
  }
  function draw() {
    var ctx = cv.getContext('2d'), W = cv.width, H = cv.height;
    ctx.clearRect(0, 0, W, H);
    var N = parseInt(rng.value, 10); val.textContent = N;
    var kind = sel.value, exact = kind === 'sin' ? Math.sin : (kind === 'cos' ? Math.cos : Math.exp);
    var ox = W / 2, oy = kind === 'exp' ? H * 0.72 : H / 2, sx = 56, sy = 56;
    function toX(x) { return ox + x * sx; }
    function toY(y) { return oy - y * sy; }
    ctx.strokeStyle = '#9aa8a3'; ctx.lineWidth = 1.3;
    ctx.beginPath(); ctx.moveTo(0, oy); ctx.lineTo(W, oy); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(ox, 0); ctx.lineTo(ox, H); ctx.stroke();
    ctx.strokeStyle = '#155b55'; ctx.lineWidth = 2.8; ctx.beginPath();
    for (var x = -6; x <= 6; x += 0.04) { var py = toY(exact(x)); if (py < -80 || py > H + 80) continue; if (x === -6) ctx.moveTo(toX(x), py); else ctx.lineTo(toX(x), py); }
    ctx.stroke();
    ctx.strokeStyle = '#9a4e3c'; ctx.lineWidth = 2.2; ctx.beginPath();
    var started = false;
    for (var x2 = -6; x2 <= 6; x2 += 0.04) {
      var py2 = toY(taylor(kind, x2, N)); if (py2 < -120 || py2 > H + 120) { started = false; continue; }
      if (!started) { ctx.moveTo(toX(x2), py2); started = true; } else ctx.lineTo(toX(x2), py2);
    }
    ctx.stroke();
    out.innerHTML = '<span style="color:#155b55;font-weight:700;">绿线：f(x)</span><span style="color:#9a4e3c;font-weight:700;">红线：' + N + ' 阶泰勒多项式</span><span>x = 2 处误差：' + Math.abs(exact(2) - taylor(kind, 2, N)).toFixed(5) + '</span>';
  }
  sel.addEventListener('change', draw); rng.addEventListener('input', draw); draw();
})();
</script>
"""

WIDGET_CH07 = COMMON_WIDGET_CSS + r"""
<section class="aaa-lab-box" aria-label="互动图解：一阶微分方程斜率场">
  <div class="aaa-lab-head">
    <span class="aaa-lab-title">章前互动图解：一阶微分方程的斜率场与特解曲线</span>
  </div>
  <p class="aaa-lab-note">一阶方程 y' = f(x, y) 相当于在平面每个点画好了一支“方向箭头”。通解是一整族顺着箭头走出来的曲线；在画布任意位置点一下，给出初值 (x₀, y₀)，就唯一钉死了一条特解曲线。</p>
  <div class="aaa-lab-ctrl">
    <label>微分方程：
      <select id="ch07-ode">
        <option value="exp">y' = 0.6 y（指数增长 / 衰减）</option>
        <option value="circle">y' = -x / y（同心圆族）</option>
        <option value="logistic">y' = y(2 - y)（逻辑斯蒂增长）</option>
      </select>
    </label>
    <button type="button" id="ch07-clear">清除曲线</button>
  </div>
  <canvas class="aaa-lab-canvas" id="ch07-canvas" width="720" height="320"></canvas>
  <div class="aaa-lab-readout" id="ch07-out">点击画布任意位置，画出经过该初值点的特解曲线</div>
</section>
<script>
(function () {
  var cv = document.getElementById('ch07-canvas'), sel = document.getElementById('ch07-ode');
  var clr = document.getElementById('ch07-clear'), out = document.getElementById('ch07-out');
  if (!cv) return;
  var seeds = [{ x: -1.5, y: 0.6 }, { x: 0, y: 1.4 }];
  var ox = cv.width / 2, oy = cv.height / 2, sx = 72, sy = 56;
  function toX(x) { return ox + x * sx; }
  function toY(y) { return oy - y * sy; }
  function fromX(px) { return (px - ox) / sx; }
  function fromY(py) { return (oy - py) / sy; }
  function slope(kind, x, y) {
    if (kind === 'exp') return 0.6 * y;
    if (kind === 'circle') return -x / (Math.abs(y) < 0.06 ? (y >= 0 ? 0.06 : -0.06) : y);
    return y * (2 - y);
  }
  function trace(ctx, kind, x0, y0, dir) {
    var x = x0, y = y0, h = 0.04 * dir;
    ctx.beginPath(); ctx.moveTo(toX(x), toY(y));
    for (var i = 0; i < 220; i++) {
      var k1 = slope(kind, x, y), k2 = slope(kind, x + h / 2, y + h * k1 / 2);
      var k3 = slope(kind, x + h / 2, y + h * k2 / 2), k4 = slope(kind, x + h, y + h * k3);
      var dy = (h / 6) * (k1 + 2 * k2 + 2 * k3 + k4);
      if (!isFinite(dy) || Math.abs(dy) > 1.5) break;
      x += h; y += dy; if (Math.abs(x) > 5.5 || Math.abs(y) > 3.4) break;
      ctx.lineTo(toX(x), toY(y));
    }
    ctx.stroke();
  }
  function draw() {
    var ctx = cv.getContext('2d'), W = cv.width, H = cv.height;
    ctx.clearRect(0, 0, W, H);
    var kind = sel.value;
    ctx.strokeStyle = '#9aa8a3'; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.moveTo(0, oy); ctx.lineTo(W, oy); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(ox, 0); ctx.lineTo(ox, H); ctx.stroke();
    ctx.strokeStyle = 'rgba(21, 91, 85, 0.42)'; ctx.lineWidth = 1.3;
    for (var x = -4.5; x <= 4.5; x += 0.45) {
      for (var y = -2.4; y <= 2.4; y += 0.4) {
        var ang = Math.atan(slope(kind, x, y) * (sy / sx)), len = 10, px = toX(x), py = toY(y);
        ctx.beginPath(); ctx.moveTo(px - Math.cos(ang) * len, py + Math.sin(ang) * len); ctx.lineTo(px + Math.cos(ang) * len, py - Math.sin(ang) * len); ctx.stroke();
      }
    }
    seeds.forEach(function (pt) {
      ctx.strokeStyle = '#9a4e3c'; ctx.lineWidth = 2.4;
      trace(ctx, kind, pt.x, pt.y, 1); trace(ctx, kind, pt.x, pt.y, -1);
      ctx.fillStyle = '#b7863e'; ctx.beginPath(); ctx.arc(toX(pt.x), toY(pt.y), 5, 0, Math.PI * 2); ctx.fill();
    });
  }
  cv.addEventListener('click', function (e) {
    var rect = cv.getBoundingClientRect();
    var x0 = fromX((e.clientX - rect.left) * (cv.width / rect.width));
    var y0 = fromY((e.clientY - rect.top) * (cv.height / rect.height));
    seeds.push({ x: x0, y: y0 }); if (seeds.length > 6) seeds.shift();
    out.textContent = '初值点 (' + x0.toFixed(2) + ', ' + y0.toFixed(2) + ')，当前共 ' + seeds.length + ' 条特解曲线';
    draw();
  });
  sel.addEventListener('change', draw);
  clr.addEventListener('click', function () { seeds = []; draw(); out.textContent = '已清空，点击画布任意位置添加初值点'; });
  draw();
})();
</script>
"""

TARGETS = [
    ("高等数学/直觉讲义/第03章_导数与微分.html", WIDGET_CH03),
    ("高等数学/直觉讲义/第04章_微分中值定理与导数的应用.html", WIDGET_CH04),
    ("高等数学/直觉讲义/第07章_微分方程.html", WIDGET_CH07),
]


def inject_one(rel: str, widget_html: str) -> None:
    p = REPO_ROOT / rel
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(re.escape(START_MARK) + r".*?" + re.escape(END_MARK), "", txt, flags=re.S)
    block = f"\n{START_MARK}\n{widget_html}\n{END_MARK}\n"
    m = re.search(r"</header>", txt, flags=re.I)
    pos = m.end() if m else (re.search(r"<main[^>]*>", txt, flags=re.I).end())
    txt = txt[:pos] + block + txt[pos:]
    p.write_text(txt, encoding="utf-8")
    print(f"[UPGRADED CANVAS UI] {rel}")


def main() -> None:
    for rel, w in TARGETS:
        inject_one(rel, w)


if __name__ == "__main__":
    main()
