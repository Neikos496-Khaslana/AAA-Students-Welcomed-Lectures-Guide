#!/usr/bin/env python3
"""
inject_chapter_canvases.py
为《高等数学·直觉讲义》原本缺少交互画布的第 03、04、07 章注入专属原生 JS 互动实验室（幂等可重复运行）：
- 第 03 章《导数与微分》：割线逼近切线实验室（拖动 Δx → 0 观察斜率收敛）
- 第 04 章《微分中值定理与导数的应用》：泰勒多项式逐阶贴合实验室（N = 1..9 实时贴合 sin x / cos x / e^x）
- 第 07 章《微分方程》：一阶微分方程斜率场与 RK4 积分曲线画板（点击任意初值点实时画出特解轨迹）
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
  border-radius: 14px; padding: 20px 22px; margin: 26px 0 32px;
  box-shadow: 0 8px 26px rgba(16,62,59,.07);
  font-family: "Microsoft YaHei", "PingFang SC", sans-serif;
}
.aaa-lab-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 10px; }
.aaa-lab-title { font-weight: 700; color: #103e3b; font-size: 1.04rem; }
.aaa-lab-badge { font-size: .76rem; padding: 3px 10px; border-radius: 999px; background: #fbf1dd; color: #7e571c; font-weight: 600; }
.aaa-lab-ctrl {
  display: flex; flex-wrap: wrap; gap: 14px; align-items: center;
  margin: 10px 0 14px; padding: 10px 14px; background: #f4efe3; border-radius: 10px; font-size: .88rem;
}
.aaa-lab-ctrl label { display: inline-flex; align-items: center; gap: 6px; font-weight: 600; color: #243330; }
.aaa-lab-ctrl select, .aaa-lab-ctrl button {
  padding: 5px 10px; border-radius: 6px; border: 1px solid #ddd5c5;
  background: #fffdf8; color: #243330; font-family: inherit; cursor: pointer;
}
.aaa-lab-canvas {
  width: 100%; max-width: 720px; height: 320px; display: block; margin: 0 auto;
  background: #fffefb; border: 1px solid #ddd5c5; border-radius: 10px; cursor: crosshair;
}
.aaa-lab-readout {
  margin-top: 10px; font-size: .88rem; color: #556560;
  display: flex; flex-wrap: wrap; gap: 16px; justify-content: center;
}
html.aaa-dark .aaa-lab-box { background: #222b29; border-color: #354440; }
html.aaa-dark .aaa-lab-title { color: #9ad2c7; }
html.aaa-dark .aaa-lab-ctrl { background: #1a2321; }
html.aaa-dark .aaa-lab-ctrl label { color: #dce4e1; }
@media print { .aaa-lab-ctrl { display: none !important; } }
</style>
"""

WIDGET_CH03 = COMMON_WIDGET_CSS + r"""
<section class="aaa-lab-box" aria-label="互动实验室：割线逼近切线">
  <div class="aaa-lab-head">
    <span class="aaa-lab-title">交互实验室：拖动 Δx → 0，亲眼看割线变成切线</span>
    <span class="aaa-lab-badge">原生 Canvas · 导数几何直觉</span>
  </div>
  <div class="aaa-lab-ctrl">
    <label>函数：
      <select id="ch03-fn">
        <option value="x2">f(x) = 0.5x²（在 x₀ = 1 处切线斜率 = 1）</option>
        <option value="sin">f(x) = sin x（在 x₀ = 0.5 处切线斜率 ≈ 0.878）</option>
        <option value="exp">f(x) = e^(0.5x)（在 x₀ = 1 处切线斜率 ≈ 0.824）</option>
      </select>
    </label>
    <label>步长 Δx：<input type="range" id="ch03-dx" min="0.02" max="2.0" step="0.02" value="1.40"><span id="ch03-dx-v">1.40</span></label>
  </div>
  <canvas class="aaa-lab-canvas" id="ch03-canvas" width="720" height="320"></canvas>
  <div class="aaa-lab-readout" id="ch03-out"></div>
</section>
<script>
(function () {
  var cv = document.getElementById('ch03-canvas');
  var sel = document.getElementById('ch03-fn');
  var rng = document.getElementById('ch03-dx');
  var val = document.getElementById('ch03-dx-v');
  var out = document.getElementById('ch03-out');
  if (!cv) return;

  function draw() {
    var ctx = cv.getContext('2d'), W = cv.width, H = cv.height;
    ctx.clearRect(0, 0, W, H);
    var dx = parseFloat(rng.value); val.textContent = dx.toFixed(2);
    var k = sel.value;
    var cfg = k === 'x2'
      ? { x0: 1.0, f: function (x) { return 0.5 * x * x; }, df: function (x) { return x; } }
      : k === 'sin'
      ? { x0: 0.5, f: function (x) { return Math.sin(x); }, df: function (x) { return Math.cos(x); } }
      : { x0: 1.0, f: function (x) { return Math.exp(0.5 * x); }, df: function (x) { return 0.5 * Math.exp(0.5 * x); } };

    var ox = 150, oy = H - 56, sx = 120, sy = 76;
    function toX(x) { return ox + x * sx; }
    function toY(y) { return oy - y * sy; }

    ctx.strokeStyle = '#ebe5d8'; ctx.lineWidth = 1;
    for (var g = -1; g <= 4; g++) {
      ctx.beginPath(); ctx.moveTo(toX(g), 0); ctx.lineTo(toX(g), H); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, toY(g)); ctx.lineTo(W, toY(g)); ctx.stroke();
    }
    ctx.strokeStyle = '#9aa8a3'; ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(0, oy); ctx.lineTo(W, oy); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(ox, 0); ctx.lineTo(ox, H); ctx.stroke();

    // Curve
    ctx.strokeStyle = '#155b55'; ctx.lineWidth = 2.6;
    ctx.beginPath();
    for (var x = -1.2; x <= 4.2; x += 0.03) {
      var px = toX(x), py = toY(cfg.f(x));
      if (x === -1.2) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }
    ctx.stroke();

    var x0 = cfg.x0, y0 = cfg.f(x0);
    var x1 = x0 + dx, y1 = cfg.f(x1);
    var kSec = (y1 - y0) / dx, kTan = cfg.df(x0);

    // Exact tangent (dashed gold)
    ctx.save(); ctx.setLineDash([6, 5]); ctx.strokeStyle = '#b7863e'; ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(toX(x0 - 1.4), toY(y0 - 1.4 * kTan));
    ctx.lineTo(toX(x0 + 2.4), toY(y0 + 2.4 * kTan));
    ctx.stroke(); ctx.restore();

    // Secant (solid rose)
    ctx.strokeStyle = '#9a4e3c'; ctx.lineWidth = 2.2;
    ctx.beginPath();
    ctx.moveTo(toX(x0 - 0.8), toY(y0 - 0.8 * kSec));
    ctx.lineTo(toX(x1 + 0.8), toY(y1 + 0.8 * kSec));
    ctx.stroke();

    // Points P and Q
    ctx.fillStyle = '#155b55'; ctx.beginPath(); ctx.arc(toX(x0), toY(y0), 5.5, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#9a4e3c'; ctx.beginPath(); ctx.arc(toX(x1), toY(y1), 5.5, 0, Math.PI * 2); ctx.fill();

    out.innerHTML =
      '<span style="color:#9a4e3c;font-weight:700;">割线斜率 Δy/Δx = ' + kSec.toFixed(4) + '</span>' +
      '<span style="color:#b7863e;font-weight:700;">真实导数 f\'(x₀) = ' + kTan.toFixed(4) + '</span>' +
      '<span>误差：' + Math.abs(kSec - kTan).toFixed(4) + '</span>';
  }
  sel.addEventListener('change', draw);
  rng.addEventListener('input', draw);
  draw();
})();
</script>
"""

WIDGET_CH04 = COMMON_WIDGET_CSS + r"""
<section class="aaa-lab-box" aria-label="互动实验室：泰勒多项式逐阶贴合">
  <div class="aaa-lab-head">
    <span class="aaa-lab-title">交互实验室：拖动泰勒展开阶数 N，看多项式如何贴合原曲线</span>
    <span class="aaa-lab-badge">原生 Canvas · 泰勒逼近直觉</span>
  </div>
  <div class="aaa-lab-ctrl">
    <label>目标函数：
      <select id="ch04-fn">
        <option value="sin">f(x) = sin x（在 x = 0 展开）</option>
        <option value="cos">f(x) = cos x（在 x = 0 展开）</option>
        <option value="exp">f(x) = eˣ（在 x = 0 展开）</option>
      </select>
    </label>
    <label>多项式最高阶数 N：<input type="range" id="ch04-n" min="1" max="9" step="1" value="3"><span id="ch04-n-v">3</span></label>
  </div>
  <canvas class="aaa-lab-canvas" id="ch04-canvas" width="720" height="320"></canvas>
  <div class="aaa-lab-readout" id="ch04-out"></div>
</section>
<script>
(function () {
  var cv = document.getElementById('ch04-canvas');
  var sel = document.getElementById('ch04-fn');
  var rng = document.getElementById('ch04-n');
  var val = document.getElementById('ch04-n-v');
  var out = document.getElementById('ch04-out');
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
    var kind = sel.value;
    var exact = kind === 'sin' ? Math.sin : (kind === 'cos' ? Math.cos : Math.exp);

    var ox = W / 2, oy = kind === 'exp' ? H * 0.72 : H / 2, sx = 56, sy = 56;
    function toX(x) { return ox + x * sx; }
    function toY(y) { return oy - y * sy; }

    ctx.strokeStyle = '#9aa8a3'; ctx.lineWidth = 1.3;
    ctx.beginPath(); ctx.moveTo(0, oy); ctx.lineTo(W, oy); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(ox, 0); ctx.lineTo(ox, H); ctx.stroke();

    // True curve
    ctx.strokeStyle = '#155b55'; ctx.lineWidth = 2.8;
    ctx.beginPath();
    for (var x = -6; x <= 6; x += 0.04) {
      var py = toY(exact(x));
      if (py < -80 || py > H + 80) continue;
      if (x === -6) ctx.moveTo(toX(x), py); else ctx.lineTo(toX(x), py);
    }
    ctx.stroke();

    // Taylor polynomial
    ctx.strokeStyle = '#9a4e3c'; ctx.lineWidth = 2.2;
    ctx.beginPath();
    var started = false;
    for (var x2 = -6; x2 <= 6; x2 += 0.04) {
      var y2 = taylor(kind, x2, N);
      var py2 = toY(y2);
      if (py2 < -120 || py2 > H + 120) { started = false; continue; }
      if (!started) { ctx.moveTo(toX(x2), py2); started = true; } else ctx.lineTo(toX(x2), py2);
    }
    ctx.stroke();

    var errAt2 = Math.abs(exact(2) - taylor(kind, 2, N));
    out.innerHTML =
      '<span style="color:#155b55;font-weight:700;">绿线：真实函数 f(x)</span>' +
      '<span style="color:#9a4e3c;font-weight:700;">红线：' + N + ' 阶麦克劳林多项式 P_' + N + '(x)</span>' +
      '<span>在 x = 2 处的逼近误差：' + errAt2.toFixed(5) + '</span>';
  }
  sel.addEventListener('change', draw);
  rng.addEventListener('input', draw);
  draw();
})();
</script>
"""

WIDGET_CH07 = COMMON_WIDGET_CSS + r"""
<section class="aaa-lab-box" aria-label="互动实验室：微分方程斜率场">
  <div class="aaa-lab-head">
    <span class="aaa-lab-title">交互实验室：一阶微分方程斜率场与特解积分曲线（点击画布任一点设初值）</span>
    <span class="aaa-lab-badge">原生 Canvas · RK4 实时求解</span>
  </div>
  <div class="aaa-lab-ctrl">
    <label>微分方程：
      <select id="ch07-ode">
        <option value="exp">y' = 0.6 y（指数增长/衰减）</option>
        <option value="circle">y' = -x / (y + 0.001)（同心圆族）</option>
        <option value="logistic">y' = y(2 - y)（逻辑斯蒂 S 型增长）</option>
      </select>
    </label>
    <button type="button" id="ch07-clear">清除轨迹</button>
  </div>
  <canvas class="aaa-lab-canvas" id="ch07-canvas" width="720" height="320"></canvas>
  <div class="aaa-lab-readout" id="ch07-out">点击画布中任意位置 (x₀, y₀)，立即画出穿过该点的特解曲线</div>
</section>
<script>
(function () {
  var cv = document.getElementById('ch07-canvas');
  var sel = document.getElementById('ch07-ode');
  var clr = document.getElementById('ch07-clear');
  var out = document.getElementById('ch07-out');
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
      var k1 = slope(kind, x, y);
      var k2 = slope(kind, x + h / 2, y + h * k1 / 2);
      var k3 = slope(kind, x + h / 2, y + h * k2 / 2);
      var k4 = slope(kind, x + h, y + h * k3);
      var dy = (h / 6) * (k1 + 2 * k2 + 2 * k3 + k4);
      if (!isFinite(dy) || Math.abs(dy) > 1.5) break;
      x += h; y += dy;
      if (Math.abs(x) > 5.5 || Math.abs(y) > 3.4) break;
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

    // Slope field arrows
    ctx.strokeStyle = 'rgba(21, 91, 85, 0.42)'; ctx.lineWidth = 1.3;
    for (var x = -4.5; x <= 4.5; x += 0.45) {
      for (var y = -2.4; y <= 2.4; y += 0.4) {
        var m = slope(kind, x, y);
        var ang = Math.atan(m * (sy / sx));
        var len = 10;
        var px = toX(x), py = toY(y);
        ctx.beginPath();
        ctx.moveTo(px - Math.cos(ang) * len, py + Math.sin(ang) * len);
        ctx.lineTo(px + Math.cos(ang) * len, py - Math.sin(ang) * len);
        ctx.stroke();
      }
    }

    // Integral curves
    seeds.forEach(function (pt) {
      ctx.strokeStyle = '#9a4e3c'; ctx.lineWidth = 2.4;
      trace(ctx, kind, pt.x, pt.y, 1);
      trace(ctx, kind, pt.x, pt.y, -1);
      ctx.fillStyle = '#b7863e';
      ctx.beginPath(); ctx.arc(toX(pt.x), toY(pt.y), 5, 0, Math.PI * 2); ctx.fill();
    });
  }

  cv.addEventListener('click', function (e) {
    var rect = cv.getBoundingClientRect();
    var px = (e.clientX - rect.left) * (cv.width / rect.width);
    var py = (e.clientY - rect.top) * (cv.height / rect.height);
    var x0 = fromX(px), y0 = fromY(py);
    seeds.push({ x: x0, y: y0 });
    if (seeds.length > 6) seeds.shift();
    out.textContent = '已添加初值点 (' + x0.toFixed(2) + ', ' + y0.toFixed(2) + ')，当前共绘制 ' + seeds.length + ' 条特解曲线';
    draw();
  });
  sel.addEventListener('change', draw);
  clr.addEventListener('click', function () { seeds = []; draw(); out.textContent = '已清空，点击画布任意位置添加新初值点'; });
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
    # Remove old block if present
    txt = re.sub(re.escape(START_MARK) + r".*?" + re.escape(END_MARK), "", txt, flags=re.S)

    block = f"\n{START_MARK}\n{widget_html}\n{END_MARK}\n"
    # Insert right after first </header> inside main, or fallback after <main...>
    m = re.search(r"</header>", txt, flags=re.I)
    if m:
        pos = m.end()
    else:
        m2 = re.search(r"<main[^>]*>", txt, flags=re.I)
        pos = m2.end() if m2 else txt.find("<body")
    txt = txt[:pos] + block + txt[pos:]
    p.write_text(txt, encoding="utf-8")
    print(f"[INJECTED CANVAS] {rel}")


def main() -> None:
    for rel, w in TARGETS:
        inject_one(rel, w)


if __name__ == "__main__":
    main()
