#!/usr/bin/env python3
"""
upgrade_html_lectures.py
批量升级《高等数学·直觉讲义》（第01–07章全套）与《零基础慢讲》所有单文件 HTML 讲义：
1. 修复侧边栏水印残留并统一所有章节 `<title>` 规范；
2. 注入幂等（可重复运行）的阅读体验与移动端适配增强包：
   - 修复 <=1120px 移动端/平板端抽屉目录失效问题（支持遮罩关闭、Esc 关闭、防背景滚动）
   - 移动端改用底部单行悬浮工具胶囊，适配 safe-area，不遮挡正文与公式
   - 全局防横向溢出（display 公式、表格、画布、图片自适应）
   - 宣纸日间 / 墨韵深色护眼模式切换（含系统深色偏好与完整组件对比度）
   - 字号调节（A- / A+）与底部上下章快捷导航
   - 打印模式自动隐藏所有悬浮控件
"""

from __future__ import annotations
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
START_MARK = "<!-- AAA-UX-ENHANCEMENT-START -->"
END_MARK = "<!-- AAA-UX-ENHANCEMENT-END -->"

CHAPTER_META = [
    {
        "rel": "高等数学/直觉讲义/第01章_函数与预备知识.html",
        "num": "01",
        "title": "第01章 函数与预备知识｜高数直觉讲义",
        "prev": None,
        "next": ("第02章 极限与连续", "第02章_极限与连续.html"),
    },
    {
        "rel": "高等数学/直觉讲义/第02章_极限与连续.html",
        "num": "02",
        "title": "第02章 极限与连续｜高数直觉讲义",
        "prev": ("第01章 函数与预备知识", "第01章_函数与预备知识.html"),
        "next": ("第03章 导数与微分", "第03章_导数与微分.html"),
    },
    {
        "rel": "高等数学/直觉讲义/第03章_导数与微分.html",
        "num": "03",
        "title": "第03章 导数与微分｜高数直觉讲义",
        "prev": ("第02章 极限与连续", "第02章_极限与连续.html"),
        "next": ("第04章 微分中值定理与导数的应用", "第04章_微分中值定理与导数的应用.html"),
    },
    {
        "rel": "高等数学/直觉讲义/第04章_微分中值定理与导数的应用.html",
        "num": "04",
        "title": "第04章 微分中值定理与导数的应用｜高数直觉讲义",
        "prev": ("第03章 导数与微分", "第03章_导数与微分.html"),
        "next": ("第05章 一元函数积分学", "第05章_一元函数积分学.html"),
    },
    {
        "rel": "高等数学/直觉讲义/第05章_一元函数积分学.html",
        "num": "05",
        "title": "第05章 一元函数积分学｜高数直觉讲义",
        "prev": ("第04章 微分中值定理与导数的应用", "第04章_微分中值定理与导数的应用.html"),
        "next": ("第06章 一元函数积分学的应用", "第06章_一元函数积分学的应用.html"),
    },
    {
        "rel": "高等数学/直觉讲义/第06章_一元函数积分学的应用.html",
        "num": "06",
        "title": "第06章 一元函数积分学的应用｜高数直觉讲义",
        "prev": ("第05章 一元函数积分学", "第05章_一元函数积分学.html"),
        "next": ("第07章 微分方程", "第07章_微分方程.html"),
    },
    {
        "rel": "高等数学/直觉讲义/第07章_微分方程.html",
        "num": "07",
        "title": "第07章 微分方程｜高数直觉讲义",
        "prev": ("第06章 一元函数积分学的应用", "第06章_一元函数积分学的应用.html"),
        "next": None,
    },
    {
        "rel": "高等数学/零基础慢讲/第五章一元函数积分学_高数习题答案.html",
        "num": "05",
        "title": "第05章 一元函数积分学（零基础习题慢讲）｜高数自学讲义",
        "prev": ("第05章 直觉讲义正文", "../直觉讲义/第05章_一元函数积分学.html"),
        "next": ("第06章 定积分的应用", "../直觉讲义/第06章_一元函数积分学的应用.html"),
    },
]


def build_enhancement_block(meta: dict) -> str:
    prev_html = (
        f'<a class="aaa-nav-btn" href="{meta["prev"][1]}">← 上一章：{meta["prev"][0]}</a>'
        if meta["prev"]
        else '<span class="aaa-nav-btn disabled">已是第一章</span>'
    )
    next_html = (
        f'<a class="aaa-nav-btn" href="{meta["next"][1]}">下一章：{meta["next"][0]} →</a>'
        if meta["next"]
        else '<span class="aaa-nav-btn disabled">上册已完结</span>'
    )

    return f"""{START_MARK}
<style id="aaa-ux-style">
html {{ overflow-x: clip; -webkit-text-size-adjust: 100%; }}
body {{ overflow-x: clip; }}
body.aaa-drawer-open {{ overflow: hidden !important; }}

/* Responsive math, media, and canvases across all lectures */
mjx-container[display="true"], .math-display {{
  overflow-x: auto !important;
  overflow-y: hidden !important;
  max-width: 100% !important;
  padding: 4px 2px;
  -webkit-overflow-scrolling: touch;
}}
canvas {{ max-width: 100% !important; height: auto !important; }}
img, svg {{ max-width: 100%; height: auto; }}

/* Desktop utility dock */
.aaa-toolbar {{
  position: fixed; right: 18px; bottom: 24px; z-index: 95;
  display: flex; flex-direction: column; gap: 7px;
  font-family: "PingFang SC", "Microsoft YaHei", system-ui, sans-serif;
}}
.aaa-tool-btn {{
  display: inline-flex; align-items: center; justify-content: center; gap: 4px;
  min-width: 42px; height: 36px; padding: 0 11px;
  border-radius: 999px; border: 1px solid rgba(21,91,85,.2);
  background: rgba(255,253,248,.92); color: #103e3b;
  font-size: 13px; font-weight: 600; text-decoration: none; cursor: pointer;
  box-shadow: 0 4px 16px rgba(16,62,59,.12);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  transition: transform .15s ease, background .15s ease, border-color .15s ease;
  white-space: nowrap;
  -webkit-tap-highlight-color: transparent;
}}
@media (hover: hover) {{
  .aaa-tool-btn:hover {{ transform: translateY(-1px); background: #e8f1ed; border-color: rgba(21,91,85,.35); }}
}}
.aaa-tool-btn:active {{ transform: scale(.96); }}
.aaa-toc-fab {{ display: none; }}

.aaa-chapter-nav {{
  display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
  gap: 10px; margin: 40px auto 12px; padding: 18px 22px 28px;
  max-width: 960px; border-top: 1px solid #ddd5c5;
  font-family: "PingFang SC", "Microsoft YaHei", system-ui, sans-serif;
}}
.aaa-nav-btn {{
  display: inline-flex; align-items: center; justify-content: center; gap: 6px;
  min-height: 40px; padding: 8px 16px; border-radius: 8px;
  background: #e8f1ed; color: #103e3b; font-size: 14px; font-weight: 600;
  text-decoration: none; border: 1px solid rgba(21,91,85,.18);
  transition: background .15s, color .15s;
}}
.aaa-nav-btn:hover {{ background: #155b55; color: #fffdf8; }}
.aaa-nav-btn.disabled {{ opacity: .45; pointer-events: none; }}

.aaa-drawer-mask {{
  display: none; position: fixed; inset: 0; z-index: 115;
  background: rgba(8, 20, 18, .52);
  backdrop-filter: blur(2px);
}}
.aaa-drawer-mask.open {{ display: block; }}

/* Dark mode */
html.aaa-dark body {{ background: #141918 !important; color: #dce4e1 !important; }}
html.aaa-dark .layout, html.aaa-dark .page, html.aaa-dark main, html.aaa-dark .main, html.aaa-dark .content, html.aaa-dark .container {{
  background: #1a211f !important; color: #dce4e1 !important;
}}
html.aaa-dark .card, html.aaa-dark .example-box, html.aaa-dark .widget, html.aaa-dark table,
html.aaa-dark details, html.aaa-dark blockquote, html.aaa-dark .callout, html.aaa-dark .tip,
html.aaa-dark .warn, html.aaa-dark .note, html.aaa-dark .box, html.aaa-dark .theorem,
html.aaa-dark .proof, html.aaa-dark .quiz, html.aaa-dark .hero {{
  background: #212b29 !important; color: #dce4e1 !important; border-color: #354440 !important;
}}
html.aaa-dark .widget-controls {{ background: #17201e !important; border-color: #354440 !important; color: #dce4e1 !important; }}
html.aaa-dark .widget-controls select, html.aaa-dark .widget-controls button,
html.aaa-dark .widget-controls input {{ background: #232f2d !important; color: #dce4e1 !important; border-color: #3b4f4a !important; }}
html.aaa-dark .widget-status, html.aaa-dark .widget-note, html.aaa-dark .widget-readout {{ color: #a7bab4 !important; }}
html.aaa-dark th {{ background: #1c3935 !important; color: #e8f4f0 !important; }}
html.aaa-dark td {{ border-color: #354440 !important; }}
html.aaa-dark h1, html.aaa-dark h2, html.aaa-dark h3, html.aaa-dark h4 {{ color: #9ad2c7 !important; }}
html.aaa-dark a {{ color: #7cc9bb; }}
html.aaa-dark canvas {{ filter: invert(0.88) hue-rotate(180deg); }}
html.aaa-dark .aaa-tool-btn {{ background: rgba(31,41,39,.92); color: #dce4e1; border-color: #3b4f4a; }}
html.aaa-dark .aaa-nav-btn {{ background: #223734; color: #d6ebe6; border-color: #35544f; }}
html.aaa-dark .aaa-chapter-nav {{ border-top-color: #31413d; }}

/* Tablet & Mobile drawer (<=1120px matches all chapters' sidebar collapse breakpoints) */
@media (max-width: 1120px) {{
  .aaa-toc-fab {{ display: inline-flex !important; }}
  .sidebar {{
    display: block !important;
    position: fixed !important; top: 0; left: 0; bottom: 0;
    width: 300px; max-width: 84vw; height: 100vh !important;
    overflow-y: auto !important; -webkit-overflow-scrolling: touch;
    z-index: 120 !important;
    transform: translateX(-108%);
    visibility: hidden;
    transition: transform .24s ease, visibility .24s ease;
    box-shadow: 8px 0 32px rgba(0, 0, 0, .35);
  }}
  .sidebar.aaa-open {{ transform: translateX(0) !important; visibility: visible !important; }}
}}

/* Mobile bottom floating capsule dock & clean reading spacing */
@media (max-width: 960px) {{
  .aaa-toolbar {{
    left: 50%; right: auto; transform: translateX(-50%);
    bottom: calc(12px + env(safe-area-inset-bottom));
    flex-direction: row; align-items: center; gap: 4px;
    padding: 5px 7px; border-radius: 999px;
    background: rgba(255, 253, 248, .92);
    border: 1px solid rgba(21, 91, 85, .18);
    box-shadow: 0 8px 28px rgba(16, 62, 59, .18);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    max-width: calc(100vw - 20px);
  }}
  html.aaa-dark .aaa-toolbar {{
    background: rgba(28, 38, 36, .92);
    border-color: #3b4f4a;
    box-shadow: 0 8px 28px rgba(0, 0, 0, .42);
  }}
  .aaa-tool-btn {{
    box-shadow: none; border: 0; background: transparent;
    min-width: 36px; height: 34px; padding: 0 9px; font-size: 12.5px;
  }}
  html.aaa-dark .aaa-tool-btn {{ background: transparent; border: 0; }}
  .backtop {{ bottom: calc(64px + env(safe-area-inset-bottom)) !important; right: 14px !important; }}
  .aaa-chapter-nav {{ padding-bottom: calc(78px + env(safe-area-inset-bottom)); }}
}}

@media (max-width: 760px) {{
  .main, .content {{ padding-left: 16px !important; padding-right: 16px !important; }}
  table {{ display: block; overflow-x: auto; max-width: 100%; -webkit-overflow-scrolling: touch; }}
  .widget {{ padding: 14px 12px !important; }}
  .widget-controls {{ padding: 10px !important; gap: 8px 10px !important; }}
  .widget-controls select {{ max-width: 100%; }}
  .aaa-chapter-nav {{ flex-direction: column; align-items: stretch; padding: 16px 16px calc(78px + env(safe-area-inset-bottom)); }}
}}

@media print {{ .aaa-toolbar, .aaa-chapter-nav, .aaa-drawer-mask {{ display: none !important; }} }}
</style>
<div class="aaa-drawer-mask" id="aaa-drawer-mask"></div>
<div class="aaa-toolbar" aria-label="阅读辅助工具栏">
  <a class="aaa-tool-btn" href="../../index.html" title="返回课程门户首页">🏠 首页</a>
  <button type="button" class="aaa-tool-btn aaa-toc-fab" id="aaa-toc-toggle" title="展开/收起目录">☰ 目录</button>
  <button type="button" class="aaa-tool-btn" id="aaa-theme-toggle" title="切换护眼深色/宣纸日间模式">🌙 夜间</button>
  <button type="button" class="aaa-tool-btn" id="aaa-font-dec" title="减小字号">A-</button>
  <button type="button" class="aaa-tool-btn" id="aaa-font-inc" title="增大字号">A+</button>
</div>
<nav class="aaa-chapter-nav" aria-label="章节切换">
  {prev_html}
  <a class="aaa-nav-btn" href="../../index.html">返回门户首页</a>
  {next_html}
</nav>
<script id="aaa-ux-script">
(function () {{
  var root = document.documentElement;
  var themeBtn = document.getElementById('aaa-theme-toggle');
  var incBtn = document.getElementById('aaa-font-inc');
  var decBtn = document.getElementById('aaa-font-dec');
  var tocBtn = document.getElementById('aaa-toc-toggle');
  var mask = document.getElementById('aaa-drawer-mask');
  var sidebar = document.querySelector('.sidebar');

  function applyTheme(dark) {{
    root.classList.toggle('aaa-dark', dark);
    if (themeBtn) themeBtn.textContent = dark ? '☀️ 日间' : '🌙 夜间';
    try {{ localStorage.setItem('aaa_theme', dark ? 'dark' : 'light'); }} catch (e) {{}}
  }}
  try {{
    var savedTheme = localStorage.getItem('aaa_theme');
    if (savedTheme === 'dark' || (!savedTheme && window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches)) {{
      applyTheme(true);
    }}
  }} catch (e) {{}}
  if (themeBtn) themeBtn.addEventListener('click', function () {{ applyTheme(!root.classList.contains('aaa-dark')); }});

  var size = 16;
  try {{
    var saved = parseInt(localStorage.getItem('aaa_font_size'), 10);
    if (saved >= 13 && saved <= 22) {{ size = saved; root.style.fontSize = size + 'px'; }}
  }} catch (e) {{}}
  function setSize(next) {{
    size = Math.max(13, Math.min(22, next));
    root.style.fontSize = size + 'px';
    try {{ localStorage.setItem('aaa_font_size', String(size)); }} catch (e) {{}}
  }}
  if (incBtn) incBtn.addEventListener('click', function () {{ setSize(size + 1); }});
  if (decBtn) decBtn.addEventListener('click', function () {{ setSize(size - 1); }});

  if (!sidebar && tocBtn) tocBtn.style.display = 'none';
  function toggleDrawer(open) {{
    if (!sidebar) return;
    sidebar.classList.toggle('aaa-open', open);
    if (mask) mask.classList.toggle('open', open);
    document.body.classList.toggle('aaa-drawer-open', open);
  }}
  if (tocBtn && sidebar) {{
    tocBtn.addEventListener('click', function () {{ toggleDrawer(!sidebar.classList.contains('aaa-open')); }});
    if (mask) mask.addEventListener('click', function () {{ toggleDrawer(false); }});
    document.addEventListener('keydown', function (e) {{ if (e.key === 'Escape') toggleDrawer(false); }});
    sidebar.querySelectorAll('a').forEach(function (a) {{ a.addEventListener('click', function () {{ toggleDrawer(false); }}); }});
  }}
}})();
</script>
{END_MARK}"""


def upgrade_file(meta: dict) -> None:
    path = REPO_ROOT / meta["rel"]
    if not path.exists():
        print(f"[SKIP] 未找到 {meta['rel']}")
        return
    txt = path.read_text(encoding="utf-8")
    txt = re.sub(r"<title>.*?</title>", f"<title>{meta['title']}</title>", txt, count=1, flags=re.S)
    txt = re.sub(r'(\.sidebar::before\s*\{[^}]*content:\s*")[^"]+(")', rf'\g<1>{meta["num"]}\g<2>', txt, count=1, flags=re.S)
    txt = re.sub(re.escape(START_MARK) + r".*?" + re.escape(END_MARK), "", txt, flags=re.S)
    block = build_enhancement_block(meta)
    idx = txt.rfind("</body>")
    txt = (txt + "\n" + block) if idx == -1 else (txt[:idx] + block + "\n" + txt[idx:])
    path.write_text(txt, encoding="utf-8")
    print(f"[UPGRADED] {meta['rel']} (watermark={meta['num']})")


def main() -> None:
    for meta in CHAPTER_META:
        upgrade_file(meta)


if __name__ == "__main__":
    main()
