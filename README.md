# AAA-Students-Welcomed-Lectures-Guide

一套面向大学生的免费开源自学讲义，目标是把教材里写得过于压缩的定义、推导和题型拆开讲明白。目前包含《高等数学》上册和《线性代数》两门课。

> *A student-first, free open-source lecture guide project turning dense university textbooks into readable self-study notes.*

## 怎么读

- **在线浏览（推荐）**：在仓库 `Settings → Pages` 中将 Source 设为 **GitHub Actions**，推送 `main` 后会自动发布 `index.html`。HTML 讲义可直接打开，Markdown 笔记会通过 `reader.html` 完整渲染 MathJax 公式（GitHub 网页端在单文件公式超过一千处时容易渲染超时）。
- **本地离线**：`高等数学/直觉讲义/` 和 `高等数学/零基础慢讲/` 下的 HTML 全部内嵌了样式、脚本与 MathJax，下载后双击即可断网看；如果想在本地通过 `index.html` 浏览 Markdown 笔记，在仓库根目录起一个临时静态服务即可：
  ```bash
  python3 -m http.server 8000
  ```

## 内容结构

| 系列 | 格式 | 对应教材 | 用途 |
|---|---|---|---|
| **直觉讲义** | 单文件 HTML（带原生 JS 互动图解） | 同济《高等数学》第八版·上册 | 第一次学或概念没懂时，先看图和动机再看定义 |
| **零基础慢讲** | 单文件 HTML | 同济《高等数学》课后习题 | 做题卡住时对照每一步代数变形 |
| **教材笔记** | Markdown | 朱士信、唐烁《高等数学（第三版）上册》&《线性代数》 | 考前按教材原编号系统复习、查公式与题型 |

### [高等数学](高等数学/README.md)

- **直觉讲义（1–7 章）**：见 [高等数学/直觉讲义/README.md](高等数学/直觉讲义/README.md)
  - [第 01 章 函数与预备知识](高等数学/直觉讲义/第01章_函数与预备知识.html)
  - [第 02 章 极限与连续](高等数学/直觉讲义/第02章_极限与连续.html)
  - [第 03 章 导数与微分](高等数学/直觉讲义/第03章_导数与微分.html)
  - [第 04 章 微分中值定理与导数的应用](高等数学/直觉讲义/第04章_微分中值定理与导数的应用.html)
  - [第 05 章 一元函数积分学](高等数学/直觉讲义/第05章_一元函数积分学.html)
  - [第 06 章 一元函数积分学的应用](高等数学/直觉讲义/第06章_一元函数积分学的应用.html)
  - [第 07 章 微分方程](高等数学/直觉讲义/第07章_微分方程.html)
- **零基础慢讲**：[第五章一元函数积分学（习题 5-1~5-7）](高等数学/零基础慢讲/第五章一元函数积分学_高数习题答案.html)
- **分章教材笔记（1–7 章）**：见 [高等数学/教材笔记/README.md](高等数学/教材笔记/README.md)

### [线性代数](线性代数/README.md)

- **分章教材笔记（1–5 章）**：[第 01 章 行列式](线性代数/第01章-行列式.md) ｜ [第 02 章 矩阵及其运算](线性代数/第02章-矩阵及其运算.md) ｜ [第 03 章 向量组](线性代数/第03章-向量组.md) ｜ [第 04 章 线性方程组](线性代数/第04章-线性方程组.md) ｜ [第 05 章 相似矩阵与二次型](线性代数/第05章-相似矩阵与二次型.md)

## 本地维护脚本

`tools/` 下放了几个用于构建和质检的小脚本（`.github/workflows/ci-quality.yml` 会在每次 push / PR 自动执行只读检查）：

```bash
python3 tools/clean_and_verify_md.py --check   # 检查 Markdown 公式与格式
python3 tools/check_repo_hygiene.py            # 检查目录位置、门户与 README 链接及 HTML 结构
python3 tools/inject_chapter_canvases.py       # 更新第 03/04/07 章的互动图解
python3 tools/upgrade_html_lectures.py         # 更新 HTML 的夜间模式、字号与章间跳转栏
```

## 纠错与参与

哪里有公式笔误、推导跳步或者看不懂的地方，欢迎提 Issue 或 PR；提交代码与讲义前请先阅读 [CONTRIBUTING.md](CONTRIBUTING.md)（含目录命名规范与本地质检命令）。协议见根目录 [LICENSE](LICENSE)，教材版权边界、免责声明与第三方致谢见 [DISCLAIMER.md](DISCLAIMER.md) 与 [NOTICE](NOTICE)。
