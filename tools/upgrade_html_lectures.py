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

3. 统一注入 GXJS 增强引擎（错因归类 / 错因画像 / 个性化复习，issue #20）：
   第 01–07 章原先各自手工内联一份同源脚本（绕开了本工具的注入管线），
   现收口为独立的成对注释标记块，同样支持重复执行原地更新；
   仅注入给带 id="diagnosis-form" 诊断表的章节，其余章节自动跳过。

第 01/03/04 章已升级为 v0.3 设计（"函数与初等函数""导数与微分""微分中值定理与导数的应用"，
PR #14 合入的动图/批注/自诊断版本），它们自带响应式布局但组件类名与旧版不同。
这些章节在 CHAPTER_META 里标记 "gen": "v2"，注入专门为 v0.3 设计写的增强包
（build_enhancement_block_v2）：同样提供深色模式、字号、抽屉目录与上下章导航，
深色变量覆盖 v0.3 的暖色宣纸、提示卡、例题、速查表、测验、对话气泡等全部组件；
互动动图/图示保留浅色画布，避免反相滤镜破坏教学用色。
其余仍为旧版设计的章节继续使用原来的增强包，互不影响。
"""

from __future__ import annotations
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
START_MARK = "<!-- AAA-UX-ENHANCEMENT-START -->"
END_MARK = "<!-- AAA-UX-ENHANCEMENT-END -->"
# GXJS 增强引擎（错因归类/错因画像/个性化复习）的成对注释标记。
# 与上面的 AAA-UX 块相互独立：两块各自幂等移除、各自插入，互不吞并对方的更新。
GXJS_START_MARK = "<!-- GXJS-ENHANCE-START -->"
GXJS_END_MARK = "<!-- GXJS-ENHANCE-END -->"

CHAPTER_META = [
    {
        "rel": "高等数学/直觉讲义/第01章_函数与初等函数.html",
        "num": "01",
        "title": "第01章 函数与初等函数｜高数直觉讲义",
        "gen": "v2",
        "prev": None,
        "next": ("第02章 极限与连续", "第02章_极限与连续.html"),
    },
    {
        "rel": "高等数学/直觉讲义/第02章_极限与连续.html",
        "num": "02",
        "title": "第02章 极限与连续｜高数直觉讲义",
        "prev": ("第01章 函数与初等函数", "第01章_函数与初等函数.html"),
        "next": ("第03章 导数与微分", "第03章_导数与微分.html"),
    },
    {
        "rel": "高等数学/直觉讲义/第03章_导数与微分.html",
        "num": "03",
        "title": "第03章 导数与微分｜高数直觉讲义",
        "gen": "v2",
        "prev": ("第02章 极限与连续", "第02章_极限与连续.html"),
        "next": ("第04章 微分中值定理与导数的应用", "第04章_微分中值定理与导数的应用.html"),
    },
    {
        "rel": "高等数学/直觉讲义/第04章_微分中值定理与导数的应用.html",
        "num": "04",
        "title": "第04章 微分中值定理与导数的应用｜高数直觉讲义",
        "gen": "v2",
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


V03_DARK_CSS = """/* v0.3 组件的夜间模式适配 */
html.aaa-dark .quiz-mini { background: #18211f; border-color: #354440; }
html.aaa-dark .qm-opts button { background: #212c29; border-color: #3d5550; color: #dce4e1; }
html.aaa-dark .qm-opts button:hover { border-color: #2e7f74; background: #243632; }
html.aaa-dark .qm-opts button.is-correct { background: #2e7f74; border-color: #2e7f74; color: #f4fffb; }
html.aaa-dark .qm-opts button.is-wrong { background: #3a2620; border-color: #9a4e3c; color: #f0b3a4; }
html.aaa-dark .quiz-mini.ok .qm-fb { background: #18382c; color: #8fe0bd; }
html.aaa-dark .quiz-mini.no .qm-fb { background: #3a2620; color: #f0b3a4; }
html.aaa-dark .qm-retry { color: #8fd6c9; }
html.aaa-dark .pause { background: #2a2418; color: #e6d6b6; }
html.aaa-dark .pause strong { color: #edc985; }
html.aaa-dark .exercise-set { background: #16221f; border-color: #2f4d47; }
html.aaa-dark .exercise-title .exercise-badge { background: #2e7f74; color: #f4fffb; }
html.aaa-dark .exercise { border-bottom-color: #2f443f; }
html.aaa-dark details.solution { border-top-color: #3a4a45; }
html.aaa-dark details.solution > summary { background: #2a2418; border-color: #5a4a2a; color: #e6c98c; }
html.aaa-dark details.solution > summary:hover,
html.aaa-dark details.solution[open] > summary { background: #332b1c; }
html.aaa-dark details.hint > summary { border-color: #4a5a55; }
html.aaa-dark details.hint > summary:hover { background: #232b28; }
html.aaa-dark .anno { background: #2a1f1b; border-color: #8a5a4a; color: #e9b9a8; }
html.aaa-dark .anno strong { color: #f4c0aa; }
html.aaa-dark .dlg-turn.student .dlg-who { color: #f0b3a4; }
html.aaa-dark .dlg-turn.student .dlg-body { background: #212b28; border-color: #4a3833; }
html.aaa-dark .dlg-turn.teacher .dlg-who { color: #9fd8cc; }
html.aaa-dark .dlg-turn.teacher .dlg-body { background: #1d2c29; border-color: #2f4a45; }
html.aaa-dark .trick { background: #1a2320; border-color: #354440; }
html.aaa-dark .trick-head { background: linear-gradient(120deg, #33291a, #2b2418); color: #f0d49a; border-bottom-color: #4a3d24; }
html.aaa-dark .trick-cond { background: #1d2c29; }
html.aaa-dark .trick-cond strong { color: #9fd8cc; }
html.aaa-dark .trick-warn { background: #3a2620; }
html.aaa-dark .trick-warn strong { color: #f0b3a4; }
html.aaa-dark .trick-ex { color: #9aa8a3; border-top-color: #3d453f; }
html.aaa-dark .focus { background: #2a2518; border-color: #8a7444; }
html.aaa-dark .focus-head { color: #f0d49a; }
html.aaa-dark mark.key { background: linear-gradient(transparent 58%, rgba(217, 178, 108, .42) 58%); color: inherit; }
html.aaa-dark .etag-must { background: #8a6525; }
html.aaa-dark .etag-hot { background: #7a3a2a; }
html.aaa-dark .etag-trap { background: #3d4a46; }
html.aaa-dark .aaa-chapter-nav { border-top-color: #31413d; }
"""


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

    block = f"""{START_MARK}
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
/* 桌面端让位：避免原稿 .backtop(right:24px, bottom:24px, z-index:40) 被右侧工具坞遮挡；≤960px 由响应式规则收回 64px */
.backtop {{ bottom: 240px !important; right: 18px !important; z-index: 60; }}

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

    # 第07章独有 v0.3 互动组件的夜间模式适配：历史上手工保留在 AAA-UX 块内，
    # 重跑 v1 模板曾被覆盖删除（PR#23 评审发现的回退点）。现按章号条件补回，
    # 既保住第07章夜间模式，又保持其他章节零改动、脚本幂等。
    if meta.get("num") == "07":
        block = block.replace("\n/* Tablet & Mobile drawer", "\n" + V03_DARK_CSS + "\n/* Tablet & Mobile drawer", 1)
    return block


# ======================================================================
# v0.3 设计（第 01/03/04 章，PR #14）专用增强包
# 新设计的类名与旧版完全不同（.content > article、.hero、.example、.widget、
# .trick、.dialog、.anno、.focus ...），因此单独维护一份样式与脚本。
# ======================================================================
_V2_GLOBAL_CSS = r"""
html { overflow-x: clip; -webkit-text-size-adjust: 100%; }
body { overflow-x: clip; }
body.aaa-drawer-open { overflow: hidden !important; }

/* 桌面端阅读辅助坞 */
.aaa-toolbar {
  position: fixed; right: 18px; bottom: 24px; z-index: 95;
  display: flex; flex-direction: column; gap: 7px;
  font-family: "PingFang SC", "Microsoft YaHei", system-ui, sans-serif;
}
.aaa-tool-btn {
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
}
@media (hover: hover) {
  .aaa-tool-btn:hover { transform: translateY(-1px); background: #e8f1ed; border-color: rgba(21,91,85,.35); }
}
.aaa-tool-btn:active { transform: scale(.96); }
.aaa-tool-btn:disabled { opacity: .4; cursor: default; }
.aaa-toc-fab { display: none; }

.aaa-chapter-nav {
  display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
  gap: 10px; margin: 40px auto 12px; padding: 18px 22px 28px;
  max-width: 960px; border-top: 1px solid #ddd5c5;
  font-family: "PingFang SC", "Microsoft YaHei", system-ui, sans-serif;
}
.aaa-nav-btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 6px;
  min-height: 40px; padding: 8px 16px; border-radius: 8px;
  background: #e8f1ed; color: #103e3b; font-size: 14px; font-weight: 600;
  text-decoration: none; border: 1px solid rgba(21,91,85,.18);
  transition: background .15s, color .15s;
}
.aaa-nav-btn:hover { background: #155b55; color: #fffdf8; }
.aaa-nav-btn.disabled { opacity: .45; pointer-events: none; }

.aaa-drawer-mask {
  display: none; position: fixed; inset: 0; z-index: 115;
  background: rgba(8, 20, 18, .52);
  backdrop-filter: blur(2px);
}
.aaa-drawer-mask.open { display: block; }

/* 桌面端让位：原稿 .backtop(bottom:24px, right:22px, z-index:40) 会被右侧竖排工具坞
   (right:18px, bottom:24px, z-index:95) 整个盖住，抬到坞顶之上。
   满配 5 按钮高度 5*36+4*7=208px + 底距 24px + 间隙 8px = 240px（覆盖 961–1120px 区间
   目录按钮可见的情况）；≤960px 时由响应式规则改回 64px 底距。 */
.backtop { bottom: 240px !important; right: 18px !important; z-index: 60; }
"""

_V2_DARK_CSS = r"""
/* ===== v0.3 深色模式：仅屏幕生效，打印保持原样 ===== */
@media screen {
  html.aaa-dark {
    color-scheme: dark;
    --paper: #151c1a;
    --paper-deep: #101614;
    --ink: #dbe5e1;
    --muted: #9fb0aa;
    --teal: #6fc2b2;
    --teal-deep: #a6dccf;
    --teal-soft: #1a2e2a;
    --gold: #d9b26c;
    --gold-soft: #2b2519;
    --rose: #e09c8b;
    --rose-soft: #2d211d;
    --blue: #8fc0d8;
    --blue-soft: #17262e;
    --line: #33423e;
    --line-soft: #28332f;
    --white: #1b2422;
    --ok: #7fd1b0;
    --bad: #e6a595;
    --shadow: 0 14px 40px rgba(0, 0, 0, .38);
  }
  html.aaa-dark body {
    background:
      radial-gradient(circle at 8% 12%, rgba(217, 178, 108, .06), transparent 26rem),
      radial-gradient(circle at 92% 88%, rgba(111, 194, 178, .06), transparent 30rem),
      #0d1211;
    color: var(--ink);
  }
  html.aaa-dark ::selection { background: #35564f; color: #f4fbf8; }
  html.aaa-dark .layout { box-shadow: 0 24px 80px rgba(0, 0, 0, .45); }
  html.aaa-dark .sidebar { box-shadow: 24px 0 60px rgba(0, 0, 0, .28); }
  html.aaa-dark .mobile-toc { background: var(--white); border-color: var(--line); }

  /* 公式（MathJax SVG 用 currentColor 上色） */
  html.aaa-dark mjx-container { color: #dbe7e3; }
  html.aaa-dark .sidebar mjx-container { color: #dcebe5; }
  html.aaa-dark .mobile-toc mjx-container { color: var(--teal-deep); }
  html.aaa-dark .math-scroll-hint,
  html.aaa-dark .math-display-hint,
  html.aaa-dark .table-scroll-hint { color: #b9a98c; }

  /* 提示卡、公式卡、引用 */
  html.aaa-dark .note { background: #162623; border-color: #2a443e; border-left-color: #3f9488; }
  html.aaa-dark .warn { border-color: #5a4a2a; border-left-color: var(--gold); }
  html.aaa-dark .warn strong { color: #ecc988; }
  html.aaa-dark .vivid { border-color: #5a3a31; border-left-color: var(--rose); }
  html.aaa-dark .vivid strong { color: #f0b3a4; }
  html.aaa-dark .think { background: #2a2518; border-color: #8a7444; }
  html.aaa-dark .think::before { background: #2a2518; color: #e0bb78; }
  html.aaa-dark .insight { background: #1d2724; }
  html.aaa-dark blockquote { color: #b9c9c4; }
  html.aaa-dark .formula-card { background: linear-gradient(180deg, #1d2825, #18211e); }

  /* 表格 */
  html.aaa-dark .table-wrap { background: #171f1d; }
  html.aaa-dark thead { background: #1f4a43; color: #eaf6f2; }
  html.aaa-dark tbody tr:nth-child(even) { background: rgba(255, 255, 255, .035); }
  html.aaa-dark tbody tr:hover { background: rgba(255, 255, 255, .07); }

  /* 静态图示保留暖色纸面，避免 SVG 里写死的配色被反相 */
  html.aaa-dark figure.fig { background: #fbf6ea; border-color: #d9d0bd; }
  html.aaa-dark figure.fig svg { color: #243330; }
  html.aaa-dark figure.fig figcaption { color: #4d5c57; }
  html.aaa-dark figure.fig figcaption strong { color: #103e3b; }
  html.aaa-dark figure.fig mjx-container { color: #1e2d29; }

  /* 标签 */
  html.aaa-dark .pill.plus { color: #e6c07a; }
  html.aaa-dark .pill.optional { background: #262d2a; color: #b8b3a4; }
  html.aaa-dark .pill.good { background: #1b372c; }

  /* 路线图、方法卡、速查卡 */
  html.aaa-dark .route-card,
  html.aaa-dark .path-card,
  html.aaa-dark .mini-card,
  html.aaa-dark .method-card { background: #1a2320; }
  html.aaa-dark .route-card { color: var(--ink); }
  html.aaa-dark .route-card:hover { color: var(--ink); border-color: #55645e; box-shadow: 0 9px 24px rgba(0, 0, 0, .3); }

  /* 例题 */
  html.aaa-dark .example {
    background: linear-gradient(180deg, #1c2623 0%, #18201d 100%);
    box-shadow: 0 7px 24px rgba(0, 0, 0, .25);
  }
  html.aaa-dark .ex-no { background: #2e7f74; color: #f4fffb; }
  html.aaa-dark .example .variant { border-top-color: #3a4a45; }
  html.aaa-dark .example .variant > strong { color: #e6c07a; }
  html.aaa-dark .example .diagnosis { border-color: #5a3a31; }
  html.aaa-dark .example .diagnosis strong { color: #f0b3a4; }
  html.aaa-dark .eq-box { background: #161e1c; }

  /* 折叠解析与提示 */
  html.aaa-dark details.solution { border-top-color: #3a4a45; }
  html.aaa-dark details.solution > summary { background: #2a2418; border-color: #5a4a2a; color: #e6c98c; }
  html.aaa-dark details.solution > summary:hover,
  html.aaa-dark details.solution[open] > summary { background: #332b1c; }
  html.aaa-dark .example details.solution > summary { background: #1d3a34; border-color: #2f5a51; color: #c9efe6; }
  html.aaa-dark .example details.solution > summary:hover,
  html.aaa-dark .example details.solution[open] > summary { background: #234a42; color: #d8f5ee; }
  html.aaa-dark details.hint > summary { border-color: #4a5a55; }
  html.aaa-dark details.hint > summary:hover { background: #232b28; }

  /* 练习 */
  html.aaa-dark .exercise-set { background: #16221f; border-color: #2f4d47; }
  html.aaa-dark .exercise-title .exercise-badge { background: #2e7f74; color: #f4fffb; }
  html.aaa-dark .exercise { border-bottom-color: #2f443f; }

  /* 自诊断 */
  html.aaa-dark .quiz { background: #18211f; }
  html.aaa-dark .quiz-options label:hover { background: #22302c; }
  html.aaa-dark .quiz-q.is-correct .quiz-feedback { background: #18382c; color: #8fe0bd; }
  html.aaa-dark .quiz-q.is-wrong .quiz-feedback { color: #f0b3a4; }
  html.aaa-dark .quiz button { background: #2e7f74; border-color: #2e7f74; color: #f4fffb; }
  html.aaa-dark .quiz button:hover { background: #3a9488; }
  html.aaa-dark .quiz button[type="reset"] { background: transparent; color: var(--teal-deep); border-color: #3d6a61; }
  html.aaa-dark .quiz button[type="reset"]:hover { background: var(--teal-soft); }
  html.aaa-dark .quiz-result { background: #161f1d; }

  /* 过关卷、评分、复习计划、学习日志 */
  html.aaa-dark .exam-head { background: #1f4a43; color: #eaf6f2; }
  html.aaa-dark .exam-q,
  html.aaa-dark .rubric .rubric-item,
  html.aaa-dark .review-panel { background: #1a2320; }
  html.aaa-dark .learning-log-area { background: #141c1a; border-color: var(--line); color: var(--ink); }
  html.aaa-dark .btn-paper { background: #2e7f74; border-color: #2e7f74; color: #f4fffb; }
  html.aaa-dark .btn-paper:hover { background: #3a9488; color: #f4fffb; }
  html.aaa-dark .btn-paper.ghost { background: transparent; color: var(--teal-deep); border-color: #3d6a61; }
  html.aaa-dark .btn-paper.ghost:hover { background: var(--teal-soft); }
  html.aaa-dark .backtop { background: #1f4a43; color: #eaf6f2; border-color: #3d6a61; }
  html.aaa-dark .backtop:hover { background: #2a655b; }

  /* 互动动图：保留浅色画布与小部件面板，不套用反相滤镜，教学配色不变 */
  html.aaa-dark .widget { background: #fbf8ef; border-color: #d9d0bd; color: #243330; color-scheme: light; }
  html.aaa-dark .widget-head { color: #103e3b; }
  html.aaa-dark .widget-head::before { color: #b7863e; }
  html.aaa-dark .widget canvas { background: #fbf8ef; border-color: #e7dfcd; }
  html.aaa-dark .widget-controls { background: #f8f4e9; border-color: #d9d0bd; color: #3c4a46; }
  html.aaa-dark .widget-controls label { color: #3c4a46; }
  html.aaa-dark .widget-controls output { color: #103e3b; }
  html.aaa-dark .widget-controls .wbtn { background: #155b55; color: #fffdf8; }
  html.aaa-dark .widget-controls .wbtn:hover { background: #1d6b63; }
  html.aaa-dark .widget-status { color: #3c4a46; }
  html.aaa-dark .widget strong { color: #103e3b; }
  html.aaa-dark .widget em { color: #8d4636; }
  html.aaa-dark .widget a { color: #155b55; }
  html.aaa-dark .widget mjx-container { color: #1e2d29; }

  /* 「猜一猜」内嵌选择题 */
  html.aaa-dark .quiz-mini { background: #18211f; border-color: var(--line); }
  html.aaa-dark .qm-opts button { background: #212c29; border-color: #3d5550; color: var(--ink); }
  html.aaa-dark .qm-opts button:hover { border-color: var(--teal); background: #243632; }
  html.aaa-dark .qm-opts button.is-correct { background: #2e7f74; border-color: #2e7f74; color: #f4fffb; }
  html.aaa-dark .qm-opts button.is-wrong { background: var(--rose-soft); border-color: var(--rose); color: #f0b3a4; }
  html.aaa-dark .quiz-mini.ok .qm-fb { background: #18382c; color: #8fe0bd; }
  html.aaa-dark .quiz-mini.no .qm-fb { color: #f0b3a4; }

  /* 师生对话气泡 */
  html.aaa-dark .dlg-turn.student .dlg-who { color: #f0b3a4; }
  html.aaa-dark .dlg-turn.student .dlg-body { background: #212b28; border-color: #4a3833; }
  html.aaa-dark .dlg-turn.teacher .dlg-body { border-color: #2f4a45; }

  /* 停顿框、秒杀技卡、批注、划重点 */
  html.aaa-dark .pause { background: #2a2418; color: #e6d6b6; }
  html.aaa-dark .pause strong { color: #edc985; }
  html.aaa-dark .trick { background: #1a2320; border-color: var(--line); }
  html.aaa-dark .trick-head { background: linear-gradient(120deg, #33291a, #2b2418); color: #f0d49a; border-bottom-color: #4a3d24; }
  html.aaa-dark .trick-warn strong { color: #f0b3a4; }
  html.aaa-dark .anno { background: #2a1f1b; border-color: #8a5a4a; color: #e9b9a8; }
  html.aaa-dark .anno strong { color: #f4c0aa; }
  html.aaa-dark mark.key,
  html.aaa-dark .key { background: linear-gradient(transparent 58%, rgba(217, 178, 108, .42) 58%); color: inherit; }
  html.aaa-dark .focus { background: #2a2518; border-color: #8a7444; }
  html.aaa-dark .focus-head { color: #f0d49a; }

  /* 注入的悬浮工具与章节导航 */
  html.aaa-dark .aaa-tool-btn { background: rgba(31, 41, 39, .92); color: #dce4e1; border-color: #3b4f4a; }
  html.aaa-dark .aaa-nav-btn { background: #223734; color: #d6ebe6; border-color: #35544f; }
  html.aaa-dark .aaa-nav-btn:hover { background: #2f5a52; color: #fff; }
  html.aaa-dark .aaa-chapter-nav { border-top-color: #31413d; }
}
@media screen and (hover: hover) {
  html.aaa-dark .aaa-tool-btn:hover { background: #26332f; border-color: #4c655f; }
}
"""

_V2_RESPONSIVE_CSS = r"""
/* 平板 / 手机：把新设计的侧栏重新启用为抽屉目录（<=1120px 时原样式把它 display:none） */
@media (max-width: 1120px) {
  .aaa-toc-fab { display: inline-flex !important; }
  .sidebar {
    display: block !important;
    position: fixed !important; top: 0; left: 0; bottom: auto;
    width: 300px; max-width: 84vw; height: 100vh !important;
    overflow-y: auto !important; -webkit-overflow-scrolling: touch;
    z-index: 120 !important;
    transform: translateX(-108%);
    visibility: hidden;
    transition: transform .24s ease, visibility .24s ease;
    box-shadow: 8px 0 32px rgba(0, 0, 0, .35);
  }
  .sidebar.aaa-open { transform: translateX(0) !important; visibility: visible !important; }
}

/* 手机端底部单行悬浮胶囊坞，适配 safe-area，不遮挡正文与公式 */
@media (max-width: 960px) {
  .aaa-toolbar {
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
  }
  html.aaa-dark .aaa-toolbar {
    background: rgba(28, 38, 36, .92);
    border-color: #3b4f4a;
    box-shadow: 0 8px 28px rgba(0, 0, 0, .42);
  }
  .aaa-tool-btn {
    box-shadow: none; border: 0; background: transparent;
    min-width: 36px; height: 34px; padding: 0 9px; font-size: 12.5px;
  }
  html.aaa-dark .aaa-tool-btn { background: transparent; border: 0; }
  .backtop { bottom: calc(64px + env(safe-area-inset-bottom)) !important; right: 14px !important; }
  .aaa-chapter-nav { padding-bottom: calc(78px + env(safe-area-inset-bottom)); }
}

@media (max-width: 760px) {
  .aaa-chapter-nav { flex-direction: column; align-items: stretch; padding: 16px 16px calc(78px + env(safe-area-inset-bottom)); }
}

@media print { .aaa-toolbar, .aaa-chapter-nav, .aaa-drawer-mask { display: none !important; } }
"""

_V2_JS = r"""
(function () {
  var root = document.documentElement;
  var themeBtn = document.getElementById('aaa-theme-toggle');
  var incBtn = document.getElementById('aaa-font-inc');
  var decBtn = document.getElementById('aaa-font-dec');
  var tocBtn = document.getElementById('aaa-toc-toggle');
  var mask = document.getElementById('aaa-drawer-mask');
  var sidebar = document.querySelector('.sidebar');
  var mq = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;

  function storedTheme() { try { return localStorage.getItem('aaa_theme'); } catch (e) { return null; } }
  function applyTheme(dark, persist) {
    root.classList.toggle('aaa-dark', dark);
    if (themeBtn) {
      themeBtn.textContent = dark ? '☀️ 日间' : '🌙 夜间';
      themeBtn.setAttribute('aria-pressed', dark ? 'true' : 'false');
    }
    if (persist) { try { localStorage.setItem('aaa_theme', dark ? 'dark' : 'light'); } catch (e) {} }
  }
  var savedTheme = storedTheme();
  applyTheme(savedTheme === 'dark' || (!savedTheme && mq && mq.matches), false);
  if (themeBtn) themeBtn.addEventListener('click', function () { applyTheme(!root.classList.contains('aaa-dark'), true); });
  if (mq && mq.addEventListener) {
    mq.addEventListener('change', function (e) { if (!storedTheme()) applyTheme(e.matches, false); });
  }

  var size = 16;
  try {
    var saved = parseInt(localStorage.getItem('aaa_font_size'), 10);
    if (saved >= 13 && saved <= 22) { size = saved; root.style.fontSize = size + 'px'; }
  } catch (e) {}
  function syncFontButtons() {
    if (incBtn) incBtn.disabled = size >= 22;
    if (decBtn) decBtn.disabled = size <= 13;
  }
  function setSize(next) {
    size = Math.max(13, Math.min(22, next));
    root.style.fontSize = size + 'px';
    try { localStorage.setItem('aaa_font_size', String(size)); } catch (e) {}
    syncFontButtons();
  }
  syncFontButtons();
  if (incBtn) incBtn.addEventListener('click', function () { setSize(size + 1); });
  if (decBtn) decBtn.addEventListener('click', function () { setSize(size - 1); });

  if (!sidebar && tocBtn) tocBtn.style.display = 'none';
  function toggleDrawer(open) {
    if (!sidebar) return;
    sidebar.classList.toggle('aaa-open', open);
    if (mask) mask.classList.toggle('open', open);
    document.body.classList.toggle('aaa-drawer-open', open);
    if (tocBtn) tocBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  if (tocBtn && sidebar) {
    tocBtn.addEventListener('click', function () { toggleDrawer(!sidebar.classList.contains('aaa-open')); });
    if (mask) mask.addEventListener('click', function () { toggleDrawer(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') toggleDrawer(false); });
    sidebar.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', function () { toggleDrawer(false); }); });
    window.addEventListener('resize', function () { if (window.innerWidth > 1120) toggleDrawer(false); });
  }
})();
"""


def build_enhancement_block_v2(meta: dict) -> str:
    """为 v0.3 设计的新讲义生成增强包（深色、字号、抽屉目录、上下章导航）。"""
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
    style = (
        '<style id="aaa-ux-style">\n'
        + _V2_GLOBAL_CSS + _V2_DARK_CSS + _V2_RESPONSIVE_CSS
        + '</style>'
    )
    body = f"""<div class="aaa-drawer-mask" id="aaa-drawer-mask"></div>
<div class="aaa-toolbar" role="toolbar" aria-label="阅读辅助工具栏">
  <a class="aaa-tool-btn" href="../../index.html" title="返回课程门户首页">🏠 首页</a>
  <button type="button" class="aaa-tool-btn aaa-toc-fab" id="aaa-toc-toggle" title="展开/收起目录" aria-controls="sidebar" aria-expanded="false">☰ 目录</button>
  <button type="button" class="aaa-tool-btn" id="aaa-theme-toggle" title="切换护眼深色/宣纸日间模式" aria-pressed="false">🌙 夜间</button>
  <button type="button" class="aaa-tool-btn" id="aaa-font-dec" title="减小字号">A-</button>
  <button type="button" class="aaa-tool-btn" id="aaa-font-inc" title="增大字号">A+</button>
</div>
<nav class="aaa-chapter-nav" aria-label="章节切换">
  {prev_html}
  <a class="aaa-nav-btn" href="../../index.html">返回门户首页</a>
  {next_html}
</nav>"""
    return "\n".join([
        START_MARK,
        style,
        body,
        '<script id="aaa-ux-script">' + _V2_JS + "</script>",
        END_MARK,
    ])


# --- GXJS 增强引擎（issue #20 收口） ---------------------------------------
# 下面的脚本与 2026-12 各章手工内联的 v1.1 版本逐字节一致：收口只改变
# 注入方式，不改变行为。配套样式由脚本运行时自行创建 <style> 注入
# （含 html.aaa-dark 深色适配），因此这里只需管理脚本本体。
# 与 .aaa-* 层（底部工具坞、抽屉目录、夜间主题、字号调节）的边界：
# 本引擎不注册、也不触碰上述控件的任何 DOM 与事件，只通过
# html.aaa-dark 选择器适配深色样式；AAA-UX 层同样不依赖本引擎。
_GXJS_ENHANCE_SCRIPT = r"""<script>
/* ============================================================
 * 高数直觉讲义 · 增强引擎 v1.1
 *功能：错因归类 | 个性化学习路径（深色模式适配、重置清理、跨章链接过滤）
 * v1.1 变更：移除移动端导航与 .sidebar 规则（让位 v1/v2 UX 层）；删除未调用的前置弹窗；
 *           画像改为实时读取勾选；reset 时清理注入盒子与本机画像数据
 * 注入方式：在 </body> 前插入 <script> 标签
 * ============================================================ */
(function() {
  'use strict';

  var STORAGE_PREFIX = 'gxjs:enhance:';
  var store = {
    get: function(k) { try { return JSON.parse(localStorage.getItem(STORAGE_PREFIX + k) || 'null'); } catch(e) { return null; } },
    set: function(k, v) { try { localStorage.setItem(STORAGE_PREFIX + k, JSON.stringify(v)); } catch(e) {} }
  };

  /* 一、错因归类系统 */
  var ERROR_TYPES = {
    'calc': { label: '计算错误', color: '#9a4e3c', hint: '思路对了但算错了' },
    'concept': { label: '概念不清', color: '#155b55', hint: '对定义或定理的理解有偏差' },
    'reading': { label: '审题偏差', color: '#b7863e', hint: '没看清条件或答非所问' }
  };

  function injectErrorCategorization() {
    var form = document.getElementById('diagnosis-form');
    if (!form) return;
    var style = document.createElement('style');
    style.textContent = '.error-cat-box{margin:8px 0;padding:10px 14px;border:2px dashed #d9a08c;border-radius:10px;background:#fffaf7}.error-cat-box p{margin:0 0 8px;font-size:.87rem;color:#7a4b3a}.error-cat-btns{display:flex;gap:8px;flex-wrap:wrap}.error-cat-btn{flex:1;min-width:100px;border:2px solid #ddd;border-radius:8px;padding:8px 12px;background:#fff;cursor:pointer;font-size:.85rem;text-align:center}.error-cat-btn:hover{border-color:#155b55}.error-cat-btn.selected[data-type=calc]{border-color:#9a4e3c;background:#fbf0ea}.error-cat-btn.selected[data-type=concept]{border-color:#155b55;background:#e8f1ed}.error-cat-btn.selected[data-type=reading]{border-color:#b7863e;background:#fbf1dd}.error-profile{margin:15px 0;padding:15px 18px;border:2px solid #cfa84f;border-radius:14px;background:#fdf6e4}.error-profile h4{margin:0 0 10px;color:#6b4f1d}.error-profile-bar{display:flex;height:24px;border-radius:12px;overflow:hidden;margin:8px 0}.error-profile-bar .calc{background:#9a4e3c}.error-profile-bar .concept{background:#155b55}.error-profile-bar .reading{background:#b7863e}.error-profile-detail{font-size:.85rem;color:#55462c}.error-profile-recommend{margin-top:10px;padding:10px 14px;border-radius:8px;background:#e8f1ed}.error-profile-recommend a{color:#155b55;font-weight:bold}' +
    'html.aaa-dark .error-cat-box{background:#231a16;border-color:#5a4a2a}html.aaa-dark .error-cat-box p{color:#e0c9b0}html.aaa-dark .error-cat-btn{background:#1b2422;border-color:#33423e;color:#dbe5e1}html.aaa-dark .error-cat-btn span{color:#9fb0aa!important}html.aaa-dark .error-cat-btn:hover{border-color:#6fc2b2}html.aaa-dark .error-cat-btn.selected[data-type=calc]{border-color:#e09c8b;background:#2d211d}html.aaa-dark .error-cat-btn.selected[data-type=concept]{border-color:#6fc2b2;background:#1a2e2a}html.aaa-dark .error-cat-btn.selected[data-type=reading]{border-color:#d9b26c;background:#2b2519}html.aaa-dark .error-profile{background:#241f14;border-color:#6b5a2a}html.aaa-dark .error-profile h4{color:#d9b26c}html.aaa-dark .error-profile-detail{color:#cbbf9d}html.aaa-dark .error-profile-recommend{background:#1a2e2a}html.aaa-dark .error-profile-recommend a{color:#a6dccf}html.aaa-dark #personalized-review{background:#1a2e2a!important;border-color:#3f9488!important}html.aaa-dark #personalized-review h4{color:#a6dccf}html.aaa-dark #personalized-review a{color:#d9b26c!important}';
    document.head.appendChild(style);
    form.addEventListener('submit', function(e) {
      setTimeout(function() { showCategorizationUI(form); }, 100);
    }, true);
    form.addEventListener('reset', function() {
      setTimeout(function() {
        ['error-cat-container', 'error-profile-display', 'personalized-review'].forEach(function(id) {
          var el = document.getElementById(id);
          if (el) el.remove();
        });
        try {
          localStorage.removeItem(STORAGE_PREFIX + 'error-profile');
          localStorage.removeItem(STORAGE_PREFIX + 'error-profile-full');
        } catch (e2) {}
      }, 0);
    });
  }

  function showCategorizationUI(form) {
    var wrongQs = [];
    form.querySelectorAll('.quiz-q').forEach(function(q, i) {
      if (q.classList.contains('is-wrong')) {
        wrongQs.push({ index: i, ref: q.getAttribute('data-ref') || '', refLabel: q.getAttribute('data-ref-label') || '' });
      }
    });
    if (wrongQs.length === 0) return;
    var resultDiv = document.getElementById('diagnosis-result');
    if (!resultDiv) return;
    var old = document.getElementById('error-cat-container');
    if (old) old.remove();
    var container = document.createElement('div');
    container.id = 'error-cat-container';
    var box = document.createElement('div');
    box.className = 'error-cat-box';
    box.innerHTML = '<p><strong>追问一步：</strong>每道错题，你觉得主要错因是什么？</p>';
    var btnsRow = document.createElement('div');
    btnsRow.className = 'error-cat-btns';
    Object.keys(ERROR_TYPES).forEach(function(type) {
      var info = ERROR_TYPES[type];
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'error-cat-btn';
      btn.setAttribute('data-type', type);
      btn.innerHTML = '<strong>' + info.label + '</strong><br><span style="font-size:.75rem;color:#888">' + info.hint + '</span>';
      btn.addEventListener('click', function() { btn.classList.toggle('selected'); saveErrorProfile(form); });
      btnsRow.appendChild(btn);
    });
    box.appendChild(btnsRow);
    container.appendChild(box);
    var profileBtn = document.createElement('button');
    profileBtn.type = 'button';
    profileBtn.textContent = '生成我的错因画像';
    profileBtn.style.cssText = 'margin:12px 0;padding:10px 24px;border:0;border-radius:10px;cursor:pointer;background:#b7863e;color:#fff;font-size:.9rem;font-weight:bold';
    profileBtn.addEventListener('click', function() { generateErrorProfile(form, wrongQs, container); });
    container.appendChild(profileBtn);
    resultDiv.parentNode.insertBefore(container, resultDiv.nextSibling);
  }

  function saveErrorProfile(form) {
    var selections = {};
    form.querySelectorAll('.error-cat-btn.selected').forEach(function(btn) {
      var type = btn.getAttribute('data-type');
      selections[type] = (selections[type] || 0) + 1;
    });
    store.set('error-profile', selections);
  }

  function generateErrorProfile(form, wrongQuestions, container) {
    var selections = {};
    form.querySelectorAll('.error-cat-btn.selected').forEach(function(btn) {
      var type = btn.getAttribute('data-type');
      selections[type] = (selections[type] || 0) + 1;
    });
    var total = 0;
    Object.keys(selections).forEach(function(k) { total += selections[k]; });
    if (total === 0) return;
    var old = document.getElementById('error-profile-display');
    if (old) old.remove();
    var profile = document.createElement('div');
    profile.id = 'error-profile-display';
    profile.className = 'error-profile';
    var html = '<h4>你的错因画像</h4><div class="error-profile-bar">';
    ['calc','concept','reading'].forEach(function(type) {
      var pct = Math.round((selections[type] || 0) / total * 100);
      html += '<div class="' + type + '" style="width:' + pct + '%"></div>';
    });
    html += '</div><div class="error-profile-detail">';
    var dominant = 'calc', maxCount = 0;
    ['calc','concept','reading'].forEach(function(type) {
      var count = selections[type] || 0;
      var pct = Math.round(count / total * 100);
      if (count > maxCount) { maxCount = count; dominant = type; }
      if (count > 0) html += '<strong style="color:' + ERROR_TYPES[type].color + '">' + ERROR_TYPES[type].label + '</strong> ' + count + '题(' + pct + '%)<br>';
    });
    html += '</div><div class="error-profile-recommend"><strong>建议：</strong><ul>';
    if (dominant === 'calc') { html += '<li>错误主要来自计算——建议放慢速度，每步验一遍</li><li>重点练习速查卡中的公式代入</li>'; }
    else if (dominant === 'concept') { html += '<li>错误主要来自概念不清——建议重读错题对应小节的定义卡</li><li>把每个定义用自己的话复述一遍</li>'; }
    else { html += '<li>错误主要来自审题——建议做题前用笔圈出所有条件</li><li>看到「存在」「任意」「恒成立」先写下含义再动手</li>'; }
    if (wrongQuestions.length > 0) {
      html += '</ul><strong>建议优先回看：</strong><ul>';
      var seen = {};
      wrongQuestions.forEach(function(q) { if (q.ref && !seen[q.ref]) { seen[q.ref] = true; html += '<li><a href="' + q.ref + '">' + q.refLabel + '</a></li>'; } });
    }
    html += '</ul></div>';
    profile.innerHTML = html;
    container.appendChild(profile);
    store.set('error-profile-full', { selections: selections, wrongQuestions: wrongQuestions, timestamp: new Date().toISOString() });
  }

  /* 二、个性化学习路径 */
  function injectPersonalizedPath() {
    var profile = store.get('error-profile-full');
    if (!profile) return;
    var reviewSection = document.querySelector('[id*="review-plan"], [id*="review"]');
    if (!reviewSection) return;
    var old = document.getElementById('personalized-review');
    if (old) old.remove();
    var rec = document.createElement('div');
    rec.id = 'personalized-review';
    rec.style.cssText = 'margin:12px 0;padding:14px 18px;border:2px solid #155b55;border-radius:12px;background:#e8f1ed';
    var html = '<h4 style="margin:0 0 8px;color:#155b55">根据你的诊断结果定制的复习任务</h4>';
    var tasks = [];
    if (profile.wrongQuestions) {
      profile.wrongQuestions.forEach(function(q) {
        if (q.ref && q.refLabel) {
          var ok = false;
          try { ok = !!document.querySelector(q.ref); } catch (e) { ok = false; }
          if (ok) tasks.push({ label: '回看 ' + q.refLabel, href: q.ref });
        }
      });
    }
    if (tasks.length > 0) {
      html += '<ul style="margin:0;padding-left:20px;font-size:.88rem;line-height:2">';
      tasks.forEach(function(task) { html += '<li><a href="' + task.href + '" style="color:#9a4e3c;font-weight:bold">' + task.label + '</a></li>'; });
      html += '</ul>';
    } else {
      var hadOtherChapter = profile.wrongQuestions && profile.wrongQuestions.some(function(q) { return q.ref; });
      html += hadOtherChapter
        ? '<p style="font-size:.87rem;color:#155b55">上次诊断的错题指向其他章节——回看请到对应章节；本章可先做过关卷。</p>'
        : '<p style="font-size:.87rem;color:#155b55">上次诊断全对——做过关卷 B/C 层挑战自己！</p>';
    }
    rec.innerHTML = html;
    reviewSection.insertBefore(rec, reviewSection.firstChild);
  }

  function init() {
    injectErrorCategorization();
    injectPersonalizedPath();
  }
  if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', init); } else { init(); }
})();

</script>"""


def upgrade_gxjs_block(txt: str) -> str:
    """把 GXJS 增强引擎统一注入/更新到章节 HTML 文本中（幂等）。

    1. 先移除旧的 GXJS 标记块（成对注释标记包裹，可重复执行原地更新）；
    2. 再移除 v1.1 时代手工内联、无标记的同源 <script>（一次性迁移）；
    3. 仅当页面自带 id="diagnosis-form" 时重新注入统一版脚本，无诊断表
       的章节（如零基础慢讲）自动跳过，保持文件不被无谓改写；
    4. 插入位置在最后一个 </body> 之前（即 AAA-UX 块之后），最终随
       write_text 的 newline="\n" 一并按 LF 写回，保持跨平台幂等。
    """
    txt = re.sub(re.escape(GXJS_START_MARK) + r".*?" + re.escape(GXJS_END_MARK) + r"\n?", "", txt, flags=re.S)
    txt = re.sub(
        r"<script[^>]*>(?:(?!</script>).)*gxjs:enhance:(?:(?!</script>).)*</script>\n?",
        "",
        txt,
        flags=re.S,
    )
    if 'id="diagnosis-form"' not in txt:
        return txt
    block = "\n".join([GXJS_START_MARK, _GXJS_ENHANCE_SCRIPT, GXJS_END_MARK])
    idx = txt.rfind("</body>")
    return (txt + "\n" + block) if idx == -1 else (txt[:idx] + block + "\n" + txt[idx:])


def upgrade_file(meta: dict) -> None:
    path = REPO_ROOT / meta["rel"]
    if not path.exists():
        print(f"[SKIP] 未找到 {meta['rel']}")
        return
    txt = path.read_text(encoding="utf-8")
    txt = re.sub(r"<title>.*?</title>", f"<title>{meta['title']}</title>", txt, count=1, flags=re.S)
    txt = re.sub(r'(\.sidebar::before\s*\{[^}]*content:\s*")[^"]+(")', rf'\g<1>{meta["num"]}\g<2>', txt, count=1, flags=re.S)
    # 连注入块后面紧跟的那一个换行一起去掉，保证重复运行不会每次多留一个空行（幂等）
    txt = re.sub(re.escape(START_MARK) + r".*?" + re.escape(END_MARK) + r"\n?", "", txt, flags=re.S)
    block = build_enhancement_block_v2(meta) if meta.get("gen") == "v2" else build_enhancement_block(meta)
    idx = txt.rfind("</body>")
    txt = (txt + "\n" + block) if idx == -1 else (txt[:idx] + block + "\n" + txt[idx:])
    # GXJS 增强引擎：幂等移除（含 v1.1 手工内联的无标记副本）后统一注入（issue #20）
    txt = upgrade_gxjs_block(txt)
    # 显式 newline="\n"：避免 Windows 上 write_text 默认把 \n 翻译成 \r\n，
    # 导致 Linux/macOS 重跑脚本时出现整文件换行符 diff（保持跨平台幂等）
    path.write_text(txt, encoding="utf-8", newline="\n")
    print(f"[UPGRADED] {meta['rel']} (watermark={meta['num']}, gen={meta.get('gen', 'v1')})")


def main() -> None:
    for meta in CHAPTER_META:
        upgrade_file(meta)


if __name__ == "__main__":
    main()
