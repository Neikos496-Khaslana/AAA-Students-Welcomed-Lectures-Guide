# 协作与提交规范（CONTRIBUTING）

为了避免文件放错位置、门户死链、移动端样式被覆盖等低级失误，所有 PR 在提交前请按本页核对。CI（`.github/workflows/ci-quality.yml`）会在每次 push / PR 自动拦截大部分结构错误。

## 1. 目录与命名规范（最重要）

**严禁将任何章节讲义（`.html`）或笔记（`.md`）直接放在仓库根目录。**

| 内容类型 | 唯一存放目录 | 命名格式 | 示例 |
|---|---|---|---|
| 高数直觉讲义 | `高等数学/直觉讲义/` | `第XX章_标题.html`（两位章号 + 下划线） | `高等数学/直觉讲义/第01章_函数与预备知识.html` |
| 高数零基础慢讲 | `高等数学/零基础慢讲/` | `第X章..._标题.html` | `高等数学/零基础慢讲/第五章一元函数积分学_高数习题答案.html` |
| 高数教材笔记 | `高等数学/教材笔记/` | `第XX章-标题.md`（两位章号 + 短横线） | `高等数学/教材笔记/第01章-函数.md` |
| 线性代数笔记 | `线性代数/` | `第XX章-标题.md` | `线性代数/第01章-行列式.md` |
| 维护与构建脚本 | `tools/` | `snake_case.py` | `tools/check_repo_hygiene.py` |

仓库根目录仅允许保留以下文档与入口文件：`index.html`、`reader.html`、`README.md`、`CONTRIBUTING.md`、`DISCLAIMER.md`、`LICENSE`、`NOTICE`。

## 2. 更新已有章节的正确做法

1. **优先原地覆盖同名文件**：例如更新第 3 章直觉讲义，直接覆盖 `高等数学/直觉讲义/第03章_导数与微分.html`，不要在根目录或其他目录另建副本。
2. **如确需重命名章节文件**：必须在**同一个 PR** 内完成以下四件事，否则门户首页仍会指向旧文件或报 404：
   - 删除被替代的旧文件；
   - 更新 `index.html` 中 `SECTIONS` 对应条目的 `href` 与标题；
   - 更新根目录 `README.md` 与对应子目录 `README.md` 中的链接；
   - 本地跑通 `python3 tools/check_repo_hygiene.py`。

## 3. HTML 讲义质量底线

- 必须包含完整的 `<!DOCTYPE html>`、`<meta name="viewport" ...>` 与 `<title>`。
- 若你是从外部重新导出了整份单文件 HTML，覆盖后请确认没有把项目既有的**移动端适配（抽屉目录、画布缩放）与深色模式**冲掉；如需统一补齐夜间模式、字号与章间跳转栏，运行：
  ```bash
  python3 tools/upgrade_html_lectures.py
  ```
- HTML 讲义须支持本地双击离线打开，不要引入需要后端接口或易失效的第三方私有图床外链。

## 4. Markdown 笔记与本地质检

提交前在仓库根目录运行这两条命令，全部通过再提 PR：

```bash
python3 tools/clean_and_verify_md.py --check   # 检查 Markdown 格式与 LaTeX 公式
python3 tools/check_repo_hygiene.py            # 检查目录位置、门户与 README 链接、HTML 基本结构及禁传文件
```

## 5. Git 与 PR 协作习惯

- **基于最新 `main` 开独立分支**：不要在过期分支上硬改，也不要直接往 `main` 强推。
- **PR 标题写清楚改了什么**：例如 `docs(calc): 更新第 03/04 章直觉讲义动图与批注` 或 `fix(ui): 修复第 05 章手机端公式溢出`，不要把 GitHub 网页链接直接粘贴当标题。
- **保持 PR 干净**：不要提交 `.DS_Store`、`Thumbs.db`、临时测试脚本、个人截图或压缩包；单次 PR 聚焦一类改动，方便审阅。

## 6. 版权与合规红线

- 严格遵守 [DISCLAIMER.md](DISCLAIMER.md) 与 [NOTICE](NOTICE)。
- **严禁上传**任何教材扫描 PDF、出版社原版电子书、未授权题库原文、Word 文档（`.doc`/`.docx`）或闭源商业素材。
