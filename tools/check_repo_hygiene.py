#!/usr/bin/env python3
"""仓库结构、链接与基础质量自动校验脚本。

用于本地自查与 GitHub Actions CI，拦截常见低级失误：
1. 禁止在仓库根目录新增散落的章节 HTML / Markdown 文件；
2. 校验所有 README.md、index.html（含 reader.html?file=...）及全仓 HTML 内部相对路径是否存在；
3. 禁止提交垃圾文件、压缩包、PDF/Word 等禁传文件或超大单文件（>5 MB）；
4. 校验高等数学目录下每份 HTML 讲义包含基本的 DOCTYPE、viewport 与 title。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent

ALLOWED_ROOT_HTML = {"index.html", "reader.html"}
ALLOWED_ROOT_MD = {"README.md", "CONTRIBUTING.md", "DISCLAIMER.md"}

FORBIDDEN_EXTS = {".pdf", ".doc", ".docx", ".zip", ".rar", ".7z", ".tar", ".gz"}
FORBIDDEN_NAMES = {".DS_Store", "Thumbs.db", "desktop.ini"}
MAX_FILE_BYTES = 5 * 1024 * 1024  # 5 MB


def check_root_files(errors: list[str], warnings: list[str]) -> None:
    for item in sorted(ROOT.iterdir()):
        if not item.is_file():
            continue
        name = item.name
        if item.suffix.lower() == ".html" and name not in ALLOWED_ROOT_HTML:
            errors.append(
                f"禁止在仓库根目录放置 HTML 讲义: {name}（请移至 高等数学/直觉讲义/ 或 高等数学/零基础慢讲/）"
            )
        elif item.suffix.lower() == ".md" and name not in ALLOWED_ROOT_MD:
            errors.append(
                f"禁止在仓库根目录放置 Markdown 笔记: {name}（请移至 高等数学/教材笔记/ 或 线性代数/）"
            )


def check_readme_links(errors: list[str]) -> None:
    for md in sorted(ROOT.rglob("README.md")):
        if ".git" in md.parts:
            continue
        text = md.read_text(encoding="utf-8")
        rel = md.relative_to(ROOT)
        # 拦截全角右括号导致的 Markdown 断链，例如 [标题](路径.html）
        for m in re.finditer(r"\]\(([^)\n]+?)）", text):
            errors.append(f"{rel}: 链接右括号误用全角符号 -> {m.group(0)}")
        for m in re.finditer(r"\]\(([^)#]+)\)", text):
            href = m.group(1).strip()
            if href.startswith(("http://", "https://", "mailto:")):
                continue
            target = (md.parent / unquote(href)).resolve()
            if not target.exists():
                errors.append(f"{rel}: 死链 -> {href}")


def check_index_links(errors: list[str]) -> None:
    index_path = ROOT / "index.html"
    if not index_path.exists():
        errors.append("缺少根目录入口文件 index.html")
        return
    text = index_path.read_text(encoding="utf-8")

    # 1) 检查 reader.html?file=' + encodeURIComponent('...') 形式
    for m in re.finditer(r"encodeURIComponent\(\s*['\"]([^'\"]+)['\"]\s*\)", text):
        rel_target = m.group(1).strip()
        if not (ROOT / rel_target).exists():
            errors.append(f"index.html: 门户卡片指向不存在的笔记文件 -> {rel_target}")

    # 2) 检查 SECTIONS 中直接写的 href: '高等数学/...' 相对路径
    for m in re.finditer(r"href:\s*['\"]([^'\"]+)['\"]", text):
        href = m.group(1).strip()
        if href.startswith(("http://", "https://", "mailto:", "reader.html")):
            continue
        target = (ROOT / unquote(href)).resolve()
        if not target.exists():
            errors.append(f"index.html: 门户卡片指向不存在的 HTML 文件 -> {href}")


def check_html_internal_links(errors: list[str]) -> None:
    """校验全仓 HTML 文件内的相对 href/src 与脚本字符串中的 .html 相对路径。"""
    attr_re = re.compile(r"""(?:href|src)=["']([^"']+)["']""")
    str_html_re = re.compile(r"""["']([^"'\s<>]*?\.html(?:#[^"']*)?)["']""")

    for html in sorted(ROOT.rglob("*.html")):
        if ".git" in html.parts or html.name in ALLOWED_ROOT_HTML:
            continue
        rel = html.relative_to(ROOT)
        text = html.read_text(encoding="utf-8", errors="replace")
        seen_bad: set[str] = set()

        def _verify(raw_link: str) -> None:
            lk = raw_link.strip()
            if not lk or lk.startswith(
                ("http://", "https://", "#", "data:", "mailto:", "javascript:", "blob:", "file://")
            ):
                return
            if any(ch in lk for ch in ("{", "}", "$", "+")):
                return
            clean = unquote(lk.split("#", 1)[0].split("?", 1)[0])
            if not clean:
                return
            target = (html.parent / clean).resolve()
            if not target.exists() and lk not in seen_bad:
                seen_bad.add(lk)
                errors.append(f"{rel}: 内部相对死链 -> {lk}")

        for m in attr_re.finditer(text):
            _verify(m.group(1))
        for m in str_html_re.finditer(text):
            _verify(m.group(1))


def check_forbidden_and_large_files(errors: list[str]) -> None:
    for p in sorted(ROOT.rglob("*")):
        if ".git" in p.parts or not p.is_file():
            continue
        rel = p.relative_to(ROOT)
        if p.name in FORBIDDEN_NAMES:
            errors.append(f"禁止提交系统垃圾文件: {rel}")
        if p.suffix.lower() in FORBIDDEN_EXTS:
            errors.append(f"禁止提交受限文件类型 ({p.suffix}): {rel}（请遵守 DISCLAIMER.md 版权规范）")
        size = p.stat().st_size
        if size > MAX_FILE_BYTES:
            mb = size / (1024 * 1024)
            errors.append(f"单文件超过 5 MB 上限 ({mb:.2f} MB): {rel}")


def check_chapter_html_sanity(errors: list[str]) -> None:
    calc_dir = ROOT / "高等数学"
    if not calc_dir.exists():
        return
    for html in sorted(calc_dir.rglob("*.html")):
        rel = html.relative_to(ROOT)
        text = html.read_text(encoding="utf-8", errors="replace")
        head = text[:4000].lower()
        if "<!doctype html" not in head:
            errors.append(f"{rel}: 缺少 <!DOCTYPE html> 声明")
        if 'name="viewport"' not in head and "name='viewport'" not in head:
            errors.append(f"{rel}: 缺少 <meta name=\"viewport\">（手机端排版会异常）")
        if "<title" not in head:
            errors.append(f"{rel}: 缺少 <title> 标签")


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    check_root_files(errors, warnings)
    check_readme_links(errors)
    check_index_links(errors)
    check_html_internal_links(errors)
    check_forbidden_and_large_files(errors)
    check_chapter_html_sanity(errors)

    for w in warnings:
        print(f"::warning::{w}")

    if errors:
        print("❌ 仓库规范检查未通过，请修复以下问题（详见 CONTRIBUTING.md）：")
        for e in errors:
            print(f"  - {e}")
        return 1

    print("✓ 仓库结构、门户/README/HTML 内部链接、HTML 基础结构与文件合规检查全部通过。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
