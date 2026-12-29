// 高数直觉讲义 · CHROME 互动引擎 v1.0（注册表模式）
// 架构：内核先注册（registerSim 可在任意位置调用），引擎在 DOMContentLoaded 后统一装配。
// 内核契约：{init(ctx), step(ctx), draw(ctx), readout(ctx)}，ctx = {canvas, params, state, lab}
(function() {
  'use strict';
  // ===== 早期注册表（可置于 <head>）=====
  window.SIM_LIB = window.SIM_LIB || {};
  window.registerSim = function(name, kernel) {
    window.SIM_LIB[name] = kernel;
  };
  window.PQ_LIB = window.PQ_LIB || {};
})();

// ===== 引擎主体（置于 </body> 前）=====
(function() {
  'use strict';
  var REDUCED = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function boot() {
    simEngine();
    pqEngine();
    flipEngine();
    srsEngine();
    quizWire();
  }

  // ---------- SIM 模拟实验室引擎 ----------
  function simEngine() {
    var labs = document.querySelectorAll('[data-sim]');
    Array.prototype.forEach.call(labs, function(lab) {
      var name = lab.getAttribute('data-sim');
      var kernel = window.SIM_LIB[name];
      if (!kernel) { console.warn('[SIM] 未注册的内核:', name); return; }
      var canvas = lab.querySelector('canvas');
      var readout = lab.querySelector('.sim-readout');
      var ctx = {
        lab: lab, canvas: canvas,
        c: canvas ? canvas.getContext('2d') : null,
        params: {}, state: { frame: 0, running: false, done: false },
        readoutEl: readout, kernel: kernel
      };
      // 滑杆
      var sliders = lab.querySelectorAll('input[type=range].sim-param');
      Array.prototype.forEach.call(sliders, function(s) {
        var key = s.getAttribute('data-param');
        ctx.params[key] = parseFloat(s.value);
        s.addEventListener('input', function() {
          ctx.params[key] = parseFloat(s.value);
          var lbl = lab.querySelector('[data-param-label="' + key + '"]');
          if (lbl) lbl.textContent = s.value;
          if (kernel.draw) { kernel.draw(ctx); }
          if (kernel.readout) { renderReadout(ctx, kernel); }
        });
      });
      // 按钮
      var stepBtn = lab.querySelector('.sim-step');
      var playBtn = lab.querySelector('.sim-play');
      var resetBtn = lab.querySelector('.sim-reset');
      function doStep() {
        if (kernel.step) kernel.step(ctx);
        if (kernel.draw) kernel.draw(ctx);
        if (kernel.readout) renderReadout(ctx, kernel);
      }
      function doReset() {
        ctx.state.frame = 0; ctx.state.running = false; ctx.state.done = false;
        if (kernel.init) kernel.init(ctx);
        if (kernel.draw) kernel.draw(ctx);
        if (kernel.readout) renderReadout(ctx, kernel);
        if (playBtn) playBtn.textContent = '播放';
      }
      var timer = null;
      function doPlay() {
        if (ctx.state.running) {
          ctx.state.running = false;
          if (timer) { clearInterval(timer); timer = null; }
          if (playBtn) playBtn.textContent = '播放';
        } else {
          ctx.state.running = true;
          if (playBtn) playBtn.textContent = '暂停';
          timer = setInterval(function() {
            if (ctx.state.done) { doPlay(); return; } // toggle off
            doStep();
          }, ctx.lab.getAttribute('data-interval') ? parseInt(ctx.lab.getAttribute('data-interval'), 10) : 700);
        }
      }
      if (stepBtn) stepBtn.addEventListener('click', doStep);
      if (playBtn) playBtn.addEventListener('click', doPlay);
      if (resetBtn) resetBtn.addEventListener('click', doReset);
      // 初始化 + 进场自动一轮（尊重 reduced-motion）
      if (kernel.init) kernel.init(ctx);
      if (kernel.draw) kernel.draw(ctx);
      if (kernel.readout) renderReadout(ctx, kernel);
      if (!REDUCED && lab.hasAttribute('data-autoplay') && lab.getAttribute('data-autoplay') !== '0') {
        var autoTimes = parseInt(lab.getAttribute('data-autoplay'), 10) || 8;
        if (autoTimes === 1) autoTimes = 8; // legacy boolean value
        var n = 0;
        var autoT = setInterval(function() {
          doStep(); n++;
          if (n >= autoTimes || ctx.state.done) clearInterval(autoT);
        }, 700);
      }
      lab.classList.add('sim-ready');
    });
  }
  function renderReadout(ctx, kernel) {
    if (!ctx.readoutEl) return;
    var html = kernel.readout(ctx);
    if (html == null) return;
    ctx.readoutEl.innerHTML = html;
    if (window.MathJax && MathJax.typesetPromise) {
      MathJax.typesetPromise([ctx.readoutEl]).catch(function() {});
    }
  }

  // ---------- PQ 预测卡引擎（先猜后看）----------
  function pqEngine() {
    var cards = document.querySelectorAll('.pq-card[data-truth]');
    Array.prototype.forEach.call(cards, function(card) {
      var truth = card.getAttribute('data-truth');
      var verdict = card.querySelector('.pq-verdict');
      var reveal = card.querySelector('.pq-reveal');
      var buttons = card.querySelectorAll('.pq-opts button');
      var locked = false;
      Array.prototype.forEach.call(buttons, function(btn) {
        btn.addEventListener('click', function() {
          if (locked) return;
          locked = true;
          var k = btn.getAttribute('data-k');
          Array.prototype.forEach.call(buttons, function(b) { b.disabled = true; });
          btn.classList.add('picked');
          if (k === truth) {
            btn.classList.add('right');
            if (verdict) { verdict.textContent = '✓ 猜对了——先猜后看记得牢'; verdict.className = 'pq-verdict ok'; }
          } else {
            btn.classList.add('wrong');
            var right = card.querySelector('.pq-opts button[data-k="' + truth + '"]');
            if (right) right.classList.add('right');
            if (verdict) { verdict.textContent = '✗ 再看一眼观察结果'; verdict.className = 'pq-verdict no'; }
          }
          if (reveal) {
            reveal.hidden = false;
            if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise([reveal]).catch(function() {});
          }
          var retry = card.querySelector('.pq-retry');
          if (retry) retry.hidden = false;
        });
      });
      var retry = card.querySelector('.pq-retry');
      if (retry) retry.addEventListener('click', function() {
        locked = false;
        Array.prototype.forEach.call(buttons, function(b) { b.disabled = false; b.className = ''; });
        if (reveal) reveal.hidden = true;
        if (verdict) { verdict.textContent = ''; verdict.className = 'pq-verdict'; }
        retry.hidden = true;
      });
    });
  }

  // ---------- FLIP 翻转卡引擎 ----------
  function flipEngine() {
    var cards = document.querySelectorAll('.flip-card');
    Array.prototype.forEach.call(cards, function(card) {
      function flip() { card.classList.toggle('flipped'); }
      card.addEventListener('click', flip);
      card.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); flip(); }
      });
    });
  }

  // ---------- SRS 间隔重复引擎（1/3/7/14 天）----------
  function srsEngine() {
    var PREFIX = 'gxjs:srs:';
    function today() { return Math.floor(Date.now() / 86400000); }
    function load() {
      try { return JSON.parse(localStorage.getItem(PREFIX + 'bank') || '[]'); } catch (e) { return []; }
    }
    function save(bank) {
      try { localStorage.setItem(PREFIX + 'bank', JSON.stringify(bank)); } catch (e) {}
    }
    // 1. 挂诊断表单 submit：错题入库
    var form = document.getElementById('diagnosis-form');
    if (form) {
      form.addEventListener('submit', function() {
        setTimeout(function() {
          var bank = load();
          var qs = form.querySelectorAll('.quiz-q.is-wrong');
          Array.prototype.forEach.call(qs, function(q) {
            var ref = q.getAttribute('data-ref') || '';
            var label = q.getAttribute('data-ref-label') || ('第' + (Array.prototype.indexOf.call(form.querySelectorAll('.quiz-q'), q) + 1) + '题');
            var id = location.pathname.split('/').pop() + '#' + (ref || label);
            if (!bank.some(function(x) { return x.id === id; })) {
              bank.push({ id: id, label: label, ref: ref, box: 0, due: today(), added: today() });
            }
          });
          save(bank);
          renderPanel();
        }, 200);
      });
    }
    // 2. 到期面板
    function renderPanel() {
      var panel = document.getElementById('srs-panel');
      if (!panel) return;
      var bank = load();
      var t = today();
      var due = bank.filter(function(x) { return x.due <= t; });
      var html = '';
      if (due.length === 0) {
        html = '<p class="srs-empty">今天没有到期错题——继续保持。</p>';
      } else {
        html = '<p class="srs-count">今日到期：' + due.length + ' 题</p><ul class="srs-list">';
        due.forEach(function(x) {
          html += '<li><span class="srs-item-label">' + (x.label || '错题') + '</span>' +
                  (x.ref ? ' <a href="' + x.ref + '">回看小节</a>' : '') +
                  ' <button type="button" class="srs-pass" data-id="' + x.id + '">记牢了</button></li>';
        });
        html += '</ul>';
      }
      panel.innerHTML = html;
      panel.querySelectorAll('.srs-pass').forEach(function(btn) {
        btn.addEventListener('click', function() {
          var id = btn.getAttribute('data-id');
          var bank = load();
          var intervals = [1, 3, 7, 14];
          bank = bank.filter(function(x) {
            if (x.id !== id) return true;
            x.box = Math.min(x.box + 1, 4);
            x.due = today() + (intervals[x.box - 1] || 14);
            return x.box < 4; // 毕业出库
          });
          save(bank);
          renderPanel();
        });
      });
    }
    renderPanel();
    // 暴露给外部（面板容器后加载场景）
    window.GXJS_SRS = { render: renderPanel };
  }

  // ---------- quiz-mini 兼容补线（若章节已有引擎则跳过）----------
  function quizWire() {
    if (document.querySelector('.quiz-mini[data-answer]') && !document.querySelector('.qm-wired')) {
      document.addEventListener('click', function(ev) {
        var t = ev.target;
        if (t && t.closest && t.closest('.quiz-mini button[data-k]')) {
          var card = t.closest('.quiz-mini');
          var ans = card.getAttribute('data-answer');
          var k = t.getAttribute('data-k');
          if (k === ans) t.classList.add('right');
          else t.classList.add('wrong');
        }
      });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else { boot(); }
})();
