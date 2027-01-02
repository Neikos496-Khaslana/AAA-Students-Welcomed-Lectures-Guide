# -*- coding: utf-8 -*-
"""sync_handover.py — 交接包双副本同步与落库脱敏（v2.2 纪律的自动化）

用法：
  python tools/sync_handover.py scan               # 只扫仓库副本的机器路径泄漏（CI 模式）
  python tools/sync_handover.py status             # 对比仓库副本与各交付侧副本的版本
  python tools/sync_handover.py sync SRC DST       # SRC→DST 单向同步（DST 为仓库路径时自动脱敏）
  python tools/sync_handover.py sync SRC DST       # 同上（--sync 兼容）

纪律（手册 §14.5 新坑 4）：
  交付侧工作副本记全量事实（本机路径/凭据细节），仓库副本一律占位、保持可移植。

环境变量（可选，status 模式使用）：
  HANDOVER_COPIES  逗号分隔的交付侧副本绝对路径
"""
import argparse, io, os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_COPY = os.path.join(REPO, "教材制作流程", "交接包_教材重制流程.md")

# 交付侧副本路径：从环境变量读取（公开仓不写死本机目录）
_env = os.environ.get("HANDOVER_COPIES", "")
DELIVERY_COPIES = [p.strip() for p in _env.split(",") if p.strip()] if _env else []

# 机器路径模式 → 占位（通用盘符规则，不依赖具体盘符/用户名）
SANITIZE_RULES = [
    (re.compile(r"[A-Za-z]:\\[^\\\s`）\)】\]\"']+\\教材重制_[^\\\s`）\)】\]\"']+"), "<项目根>/<科目项目>"),
    (re.compile(r"[A-Za-z]:\\[^\\\s`）\)】\]\"']+\\_gh_upload\\repo"), "<克隆根>/_gh_upload/repo"),
    (re.compile(r"[A-Za-z]:\\[^\\\s`）\)】\]\"']+\\_work\\[^\\\s`）\)】\]\"']+"), "<克隆根>/_work/…"),
    (re.compile(r"[A-Za-z]:\\Users\\[^\s`）\)】\]\"']+"), "<用户目录>/…"),
    (re.compile(r"[A-Za-z]:\\Program Files\\[^\\\s`）\)】\]\"']+"), "<Program Files>/…"),
]

def sanitize(text):
    for pat, rep in SANITIZE_RULES:
        text = pat.sub(rep, text)
    return text

def scan_leaks(path):
    t = io.open(path, encoding="utf-8").read()
    leaks = []
    for ln_no, line in enumerate(t.split("\n"), 1):
        for pat, _ in SANITIZE_RULES:
            m = pat.search(line)
            if m:
                leaks.append((ln_no, m.group(0)[:60]))
    return leaks

def get_version(path):
    t = io.open(path, encoding="utf-8").read()
    m = re.search(r"手册版本：v([0-9.]+)", t)
    return m.group(1) if m else "?"

def cmd_scan(_):
    leaks = scan_leaks(REPO_COPY)
    if leaks:
        print("FAIL: 仓库副本含机器路径 %d 处：" % len(leaks))
        for ln, s in leaks:
            print("  L%d: %s" % (ln, s))
        return 1
    print("PASS: 仓库副本无机器路径泄漏")
    return 0

def cmd_status(_):
    if not os.path.exists(REPO_COPY):
        print("!! 仓库副本不存在:", REPO_COPY); return 1
    rv = get_version(REPO_COPY)
    rt = os.path.getmtime(REPO_COPY)
    print("仓库副本   v%s  %s" % (rv, rt))
    if not DELIVERY_COPIES:
        print("（未设置 HANDOVER_COPIES 环境变量——跳过交付侧对比）")
        return 0
    for p in DELIVERY_COPIES:
        if os.path.exists(p):
            dv, dt = get_version(p), os.path.getmtime(p)
            newer = "→ 需同步到仓库" if dt > rt else "（旧于仓库）"
            print("交付副本   v%s  %s  %s  %s" % (dv, dt, p, newer))
        else:
            print("交付副本   不存在  %s" % p)
    return 0

def cmd_sync(a):
    src, dst = a.sync
    if not os.path.exists(src):
        print("!! 源不存在:", src); return 1
    t = io.open(src, encoding="utf-8").read()
    orig = t
    if os.path.abspath(dst) == os.path.abspath(REPO_COPY):
        t = sanitize(t)
        leaks = scan_leaks(src)
        print("脱敏：源文件含机器路径 %d 处 → 占位替换" % len(leaks))
    d = os.path.dirname(os.path.abspath(dst))
    if d:
        os.makedirs(d, exist_ok=True)
    io.open(dst, "w", encoding="utf-8", newline="\n").write(t)
    print("同步完成：%s → %s（%d 字符%s）" % (src, dst, len(t), "，已脱敏" if t != orig else ""))
    leaks = scan_leaks(dst)
    if leaks:
        print("WARNING: 目标仍含 %d 处模式未覆盖：" % len(leaks))
        for ln, s in leaks: print("  L%d: %s" % (ln, s))
        return 1
    return 0

if __name__ == "__main__":
    argv = sys.argv[1:]
    # 兼容 --scan / --status / --sync 写法
    aliases = {"--scan": "scan", "--status": "status", "--sync": "sync"}
    argv = [aliases.get(a, a) for a in argv]
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("scan").set_defaults(fn=cmd_scan)
    sub.add_parser("status").set_defaults(fn=cmd_status)
    sp = sub.add_parser("sync")
    sp.add_argument("sync", nargs=2, metavar=("SRC", "DST"))
    sp.set_defaults(fn=cmd_sync)
    a = ap.parse_args(argv)
    sys.exit(a.fn(a))
