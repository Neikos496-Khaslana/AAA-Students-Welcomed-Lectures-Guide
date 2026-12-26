#!/usr/bin/env python3
"""
upgrade_html_lectures.py
批量升级《高等数学·直觉讲义》与《零基础慢讲》所有单文件 HTML 讲义：
1. 修复第02章侧边栏水印残留 `content: "07"` 的 Bug，并统一所有章节 `<title>` 规范；
2. 注入幂等（可重复运行）的阅读体验增强包：
   - 宣纸日间 / 墨韵深色护眼模式切换（localStorage 记忆）
   - 字号调节（A- / A+）
   - 移动端抽屉式目录按钮（小屏不再被冗长侧边栏霸屏）
   - 章节底部的上一章 / 返回门户首页 / 下一章快捷导航条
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
        "next": ("第五章 积分学习题慢讲", "../零基础慢讲/第五章一元函数积分学_高数习题答案.html"),
    },
    {
        "rel": "高等数学/零基础慢讲/第五章一元函数积分学_高数习题答案.html",
        "num": "05",
        "title": "第05章 一元函数积分学（零基础习题慢讲）｜高数自学讲义",
        "prev": ("第04章 微分中值定理与导数的应用", "../直觉讲义/第04章_微分中值定理与导数的应用.html"),
        "next": ("第07章 微分方程", "../直觉讲义/第07章_微分方程.html"),
    },
    {
        "rel": "高等数学/直觉讲义/第07章_微分方程.html",
        "num": "07",
        "title": "第07章 微分方程｜高数直觉讲义",
        "prev": ("第五章 积分学习题慢讲", "../零基础慢讲/第五章一元函数积分学_高数习题答案.html"),
        "next": None,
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
        else '<span class="aaa-nav-btn disabled">后续章节筹备中</span>'
    )

    return f"""{START_MARK}
<style id="aaa-ux-style">
.aaa-toolbar {{
  position: fixed; right: 20px; bottom: 76px; z-index: 90;
  display: flex; flex-direction: column; gap: 8px;
  font-family: "Microsoft YaHei", "PingFang SC", sans-serif;
}}
.aaa-tool-btn {{
  display: inline-flex; align-items: center; justify-content: center; gap: 4px;
  min-width: 42px; height: 38px; padding: 0 11px;
  border-radius: 999px; border: 1px solid rgba(21,91,85,.22);
  background: rgba(255,253,248,.94); color: #103e3b;
  font-size: 13px; font-weight: 600; text-decoration: none; cursor: pointer;
  box-shadow: 0 6px 20px rgba(16,62,59,.14);
  backdrop-filter: blur(8px);
  transition: transform .15s, background .15s;
}}
.aaa-tool-btn:hover {{ transform: translateY(-1px); background: #e8f1ed; }}
.aaa-toc-fab {{ display: none; }}
.aaa-chapter-nav {{
  display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
  gap: 12px; margin: 40px auto 12px; padding: 18px 22px;
  max-width: 960px; border-top: 1px solid #ddd5c5;
  font-family: "Microsoft YaHei", "PingFang SC", sans-serif;
}}
.aaa-nav-btn {{
  display: inline-flex; align-items: center; gap: 6px;
  padding: 9px 16px; border-radius: 8px;
  background: #e8f1ed; color: #103e3b; font-size: 14px; font-weight: 600;
  text-decoration: none; border: 1px solid rgba(21,91,85,.18);
}}
.aaa-nav-btn:hover {{ background: #155b55; color: #fffdf8; }}
.aaa-nav-btn.disabled {{ opacity: .45; pointer-events: none; }}
.aaa-drawer-mask {{
  display: none; position: fixed; inset: 0; z-index: 95;
  background: rgba(10, 22, 20, .48);
}}
.aaa-drawer-mask.open {{ display: block; }}

/* Dark mode */
html.aaa-dark body {{
  background: #141918 !important; color: #dce4e1 !important;
}}
html.aaa-dark .layout,
html.aaa-dark .page,
html.aaa-dark main,
html.aaa-dark .main,
html.aaa-dark .container {{
  background: #1b2220 !important; color: #dce4e1 !important;
}}
html.aaa-dark .card,
html.aaa-dark .example-box,
html.aaa-dark .widget,
html.aaa-dark table,
html.aaa-dark details,
html.aaa-dark blockquote {{
  background: #222b29 !important; color: #dce4e1 !important;
  border-color: #354440 !important;
}}
html.aaa-dark th {{ background: #1c3935 !important; color: #e8f4f0 !important; }}
html.aaa-dark td {{ border-color: #354440 !important; }}
html.aaa-dark h1, html.aaa-dark h2, html.aaa-dark h3, html.aaa-dark h4 {{
  color: #9ad2c7 !important;
}}
html.aaa-dark a {{ color: #7cc9bb; }}
html.aaa-dark canvas {{ filter: invert(0.88) hue-rotate(180deg); }}
html.aaa-dark .aaa-tool-btn {{
  background: rgba(34,43,41,.94); color: #dce4e1; border-color: #3b4f4a;
}}
html.aaa-dark .aaa-nav-btn {{
  background: #243936; color: #d6ebe6; border-color: #35544f;
}}

@media (max-width: 960px) {{
  .aaa-toc-fab {{ display: inline-flex; }}
  .sidebar {{
    position: fixed !important; top: 0; left: 0; bottom: 0; width: 290px; max-width: 84vw;
    height: 100vh !important; z-index: 100;
    transform: translateX(-105%); transition: transform .24s ease;
  }}
  .sidebar.aaa-open {{ transform: translateX(0); }}
}}
@media print {{
  .aaa-toolbar, .aaa-chapter-nav, .aaa-drawer-mask {{ display: none !important; }}
}}
</style>
<div class="aaa-drawer-mask" id="aaa-drawer-mask"></div>
<div class="aaa-toolbar" aria-label="阅读辅助工具栏">
  <a class="aaa-tool-btn" href="../../index.html" title="返回课程门户首页">🏠 首页</a>
  <button type="button" class="aaa-tool-btn aaa-toc-fab" id="aaa-toc-toggle" title="展开/收起目录">☰ 目录</button>
  <button type="button" class="aaa-tool-btn" id="aaa-theme-toggle" title="切换护眼深色/宣纸日间模式">🌙 夜间</button>
  <button type="button" class="aaa-tool-btn" id="aaa-font-inc" title="增大字号">A+</button>
  <button type="button" class="aaa-tool-btn" id="aaa-font-dec" title="减小字号">A-</button>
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

  // Restore theme
  function applyTheme(dark) {{
    root.classList.toggle('aaa-dark', dark);
    if (themeBtn) themeBtn.textContent = dark ? '☀️ 日间' : '🌙 夜间';
    try {{ localStorage.setItem('aaa_theme', dark ? 'dark' : 'light'); }} catch (e) {{}}
  }}
  try {{
    if (localStorage.getItem('aaa_theme') === 'dark') applyTheme(true);
  }} catch (e) {{}}
  if (themeBtn) {{
    themeBtn.addEventListener('click', function () {{
      applyTheme(!root.classList.contains('aaa-dark'));
    }});
  }}

  // Font size zoom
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

  // Mobile sidebar drawer
  if (!sidebar && tocBtn) tocBtn.style.display = 'none';
  function toggleDrawer(open) {{
    if (!sidebar) return;
    sidebar.classList.toggle('aaa-open', open);
    if (mask) mask.classList.toggle('open', open);
  }}
  if (tocBtn && sidebar) {{
    tocBtn.addEventListener('click', function () {{
      toggleDrawer(!sidebar.classList.contains('aaa-open'));
    }});
    if (mask) mask.addEventListener('click', function () {{ toggleDrawer(false); }});
    sidebar.querySelectorAll('a').forEach(function (a) {{
      a.addEventListener('click', function () {{ toggleDrawer(false); }});
    }});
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

    # 1. Standardize <title>
    txt = re.sub(r"<title>.*?</title>", f"<title>{meta['title']}</title>", txt, count=1, flags=re.S)

    # 2. Fix hardcoded sidebar watermark `content: "07"` -> chapter num
    txt = re.sub(
        r'(\.sidebar::before\s*\{[^}]*content:\s*")[^"]+(")',
        rf'\g<1>{meta["num"]}\g<2>',
        txt,
        count=1,
        flags=re.S,
    )

    # 3. Remove previous enhancement block if re-running (idempotent)
    txt = re.sub(
        re.escape(START_MARK) + r".*?" + re.escape(END_MARK),
        "",
        txt,
        flags=re.S,
    )

    # 4. Inject enhancement block right before </body>
    block = build_enhancement_block(meta)
    idx = txt.rfind("</body>")
    if idx == -1:
        txt = txt + "\n" + block
    else:
        txt = txt[:idx] + block + "\n" + txt[idx:]

    path.write_text(txt, encoding="utf-8")
    print(f"[UPGRADED] {meta['rel']} (watermark={meta['num']})")


def main() -> None:
    for meta in CHAPTER_META:
        upgrade_file(meta)


if __name__ == "__main__":
    main()
