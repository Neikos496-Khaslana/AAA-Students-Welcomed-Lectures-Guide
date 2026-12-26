#!/usr/bin/env python3
"""
clean_and_verify_md.py
一键清理并校验《高等数学》与《线性代数》Markdown 教材笔记中的：
1. 分块拼接/扫描校对残留（PDF 图像页码、本 Part 覆盖范围、读图存疑、不照抄注记等）
2. 知识结构表页码列格式不统一（如「本章总结（121） | —」→「本章总结 | 121」）
3. GitHub Flavored Markdown + MathJax 兼容问题：
   - 表格行内 $...$ 中的裸管道符 `|`（会被 GFM 误拆分为表格列）→ `\vert`
   - 行内/引用块内单行 `$$...$$` 拆分为 GitHub 规范的独立行块级公式
4. 输出全仓库 Markdown 质量校验报告（支持 `--check` 模式用于 CI 校验）
"""

from __future__ import annotations
import argparse
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

MD_GLOBS = [
    "高等数学/教材笔记/第*.md",
    "线性代数/第*.md",
]


def fix_table_math_pipes(line: str) -> tuple[str, int]:
    """Inside a Markdown table row, replace bare `|` inside $...$ with `\\vert`."""
    if not line.lstrip().startswith("|"):
        return line, 0

    fixes = 0

    def repl_math(m: re.Match) -> str:
        nonlocal fixes
        content = m.group(1)
        if "|" not in content:
            return m.group(0)
        # Replace \| (norm) temporarily so we don't touch it
        sentinel = "__ESCAPED_NORM__"
        s = content.replace(r"\|", sentinel)
        # Replace \left| and \right| and bare |
        if "|" in s:
            fixes += s.count("|")
            s = s.replace(r"\left|", r"\left\vert")
            s = s.replace(r"\right|", r"\right\vert")
            s = s.replace("|", r"\vert ")
        s = s.replace(sentinel, r"\|")
        return f"${s}$"

    new_line = re.sub(r"(?<!\$)\$(?!\$)([^$\n]+?)(?<!\$)\$(?!\$)", repl_math, line)
    return new_line, fixes


def normalize_display_math(text: str) -> tuple[str, int]:
    """Ensure single-line `$$...$$` (including inside blockquotes) uses clean multi-line block delimiters."""
    lines = text.splitlines()
    out: list[str] = []
    fixes = 0
    in_code = False

    # Matches optional blockquote/indent + $$formula$$
    single_dd = re.compile(r"^([ \t]*>?[ \t]*)\$\$([^$\n]+?)\$\$[ \t]*$")

    for line in lines:
        if line.strip().startswith("```"):
            in_code = not in_code
            out.append(line)
            continue
        if in_code:
            out.append(line)
            continue

        m = single_dd.match(line)
        if m:
            prefix, body = m.group(1), m.group(2).strip()
            # Normalize prefix so blockquote lines keep `> ` cleanly
            if ">" in prefix:
                bq_prefix = prefix.rstrip()
                if not bq_prefix.endswith(" "):
                    bq_prefix += " "
                out.append(f"{bq_prefix}$$")
                out.append(f"{bq_prefix}{body}")
                out.append(f"{bq_prefix}$$")
            else:
                if out and out[-1].strip() != "":
                    out.append("")
                out.append(f"{prefix}$$")
                out.append(f"{prefix}{body}")
                out.append(f"{prefix}$$")
            fixes += 1
        else:
            out.append(line)

    return "\n".join(out) + ("\n" if text.endswith("\n") else ""), fixes


def clean_markdown(text: str) -> tuple[str, dict[str, int]]:
    stats = {
        "pdf_meta_removed": 0,
        "part_blocks_removed": 0,
        "table_page_fixed": 0,
        "table_pipe_fixed": 0,
        "display_math_normalized": 0,
        "misc_text_cleaned": 0,
    }

    # 1. Remove parenthetical PDF/scan image references
    pdf_patterns = [
        r"（PDF\s*图像\s*p\d+[–\-—~]p?\d+）",
        r"（图\s*p\d+[–\-—~]p?\d+）",
        r"（图像\s*p\d+[–\-—~]p?\d+）",
    ]
    for pat in pdf_patterns:
        text, n = re.subn(pat, "", text)
        stats["pdf_meta_removed"] += n

    # 2. Remove internal meta notes & chunking scaffolding
    # Single-line Part scope callout
    text, n = re.subn(r"(?m)^>\s*\*\*本\s*Part\s*覆盖范围\*\*：[^\n]*\n?", "", text)
    stats["part_blocks_removed"] += n

    # Single-line "章首页只有一段导引文字，不抄录抒情部分..."
    text, n = re.subn(r"(?m)^（章首页只有一段导引文字，不[照抄录]+抒情部分[^）]*）\n?", "", text)
    stats["misc_text_cleaned"] += n

    # Inline "（原文为灰色底框导语，不照抄）"
    text, n = re.subn(r"（原文为灰色底框导语，不照抄）", "", text)
    stats["misc_text_cleaned"] += n

    # Inline "，不在本 Part 页段（书 p.081–100）之内"
    text, n = re.subn(r"，不在本\s*Part\s*页段（[^）]+）之内", "", text)
    stats["misc_text_cleaned"] += n

    # Remove "## 附录：本 Part 覆盖范围内的编号条目一览..." up to the next horizontal rule `---`
    text, n = re.subn(
        r"(?ms)^##\s*附录：本\s*Part\s*覆盖范围内的编号条目一览.*?\n---\n",
        "",
        text,
    )
    stats["part_blocks_removed"] += n

    # Remove "### 六、读图存疑处（记录）" and "### 七、本部分覆盖范围" blocks at end of chapter
    text, n = re.subn(
        r"(?ms)^###\s*[六七八]、(?:读图存疑处（记录）|本部分覆盖范围).*?(?=^###\s|^---\s*$|\Z)",
        "",
        text,
    )
    stats["part_blocks_removed"] += n

    # Normalize "本段习题" -> "本节习题"
    text, n = re.subn(r"本段习题", "本节习题", text)
    stats["misc_text_cleaned"] += n

    # 3. Fix Knowledge Structure table rows where page number was placed in title column
    # e.g. | — | 本章总结（121） | — |  -> | — | 本章总结 | 121 |
    def fix_ks_row(m: re.Match) -> str:
        stats["table_page_fixed"] += 1
        return f"| {m.group(1)} | {m.group(2).strip()} | {m.group(3)} |"

    text = re.sub(
        r"(?m)^\|\s*(—|-)\s*\|\s*([^|（\n]+?)（(\d+(?:[–\-]\d+)?)）\s*\|\s*(?:—|-)\s*\|$",
        fix_ks_row,
        text,
    )

    # 4. Fix bare `|` inside `$...$` in Markdown table rows
    new_lines = []
    for line in text.splitlines():
        fixed_line, n = fix_table_math_pipes(line)
        stats["table_pipe_fixed"] += n
        new_lines.append(fixed_line)
    text = "\n".join(new_lines) + ("\n" if text.endswith("\n") else "")

    # 5. Normalize single-line `$$...$$` display math
    text, n = normalize_display_math(text)
    stats["display_math_normalized"] += n

    # Collapse 3+ consecutive blank lines into 2
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text, stats


def audit_file(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    issues: list[str] = []
    if re.search(r"本\s*Part|读图存疑|本部分覆盖范围|PDF\s*图像|不照抄", text):
        issues.append("仍残留分块/扫描元信息")
    in_code = False
    for idx, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        s = line.replace(r"\$", "").replace("$$", "")
        if s.count("$") % 2 == 1:
            issues.append(f"L{idx}: 单 `$` 未配对")
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description="清理并校验仓库内所有 Markdown 教材笔记")
    parser.add_argument("--check", action="store_true", help="仅检查不修改文件（CI 模式）")
    args = parser.parse_args()

    files: list[Path] = []
    for pattern in MD_GLOBS:
        files.extend(sorted(REPO_ROOT.glob(pattern)))

    if not files:
        print("未找到目标 Markdown 文件。", file=sys.stderr)
        return 1

    totals = {
        "pdf_meta_removed": 0,
        "part_blocks_removed": 0,
        "table_page_fixed": 0,
        "table_pipe_fixed": 0,
        "display_math_normalized": 0,
        "misc_text_cleaned": 0,
    }
    remaining_issues = 0

    for f in files:
        rel = f.relative_to(REPO_ROOT)
        original = f.read_text(encoding="utf-8")
        cleaned, stats = clean_markdown(original)
        for k, v in stats.items():
            totals[k] += v

        if not args.check and cleaned != original:
            f.write_text(cleaned, encoding="utf-8")

        issues = audit_file(f if not args.check else f)
        if args.check and cleaned != original:
            issues.append("存在未清理项（运行 python3 tools/clean_and_verify_md.py 修复）")
        remaining_issues += len(issues)

        changed_summary = ", ".join(f"{k}={v}" for k, v in stats.items() if v) or "无改动"
        status = "OK" if not issues else f"WARN({len(issues)}: {'; '.join(issues[:3])})"
        print(f"[{status}] {rel} -> {changed_summary}")

    print("\n=== 汇总 ===")
    for k, v in totals.items():
        print(f"  {k}: {v}")
    print(f"  校验告警数: {remaining_issues}")
    return 1 if (args.check and remaining_issues > 0) else 0


if __name__ == "__main__":
    raise SystemExit(main())
