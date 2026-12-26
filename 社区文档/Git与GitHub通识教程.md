# Git 与 GitHub 通识课教程

> 面向零基础读者的版本控制入门：从「Git 是什么」一路讲到「多人共创仓库时，仓库主人、协作者、外部贡献者各自该怎么做」，重点是 Issue 与 Pull Request（PR）的完整工作流。
>
> 读完这份教程，你应该能：独立使用本地 Git 仓库管理自己的笔记/代码，并参与一个 GitHub 上的多人共创项目——无论是提 issue、提 PR，还是作为仓库主人审别人的 PR。

---

## 目录

1. [为什么需要 Git 和 GitHub](#1-为什么需要-git-和-github)
2. [Git 基本操作：本地仓库](#2-git-基本操作本地仓库)
3. [分支：并行开发不互相踩脚](#3-分支并行开发不互相踩脚)
4. [GitHub 与远程仓库](#4-github-与远程仓库)
5. [Issue：把问题和想法变成可追踪的工单](#5-issue把问题和想法变成可追踪的工单)
6. [Pull Request 详解：多人共创的核心](#6-pull-request-详解多人共创的核心)
   - 6.1 PR 到底是什么
   - 6.2 三种角色模型
   - 6.3 情景 A：协作者（有写权限）的标准流程
   - 6.4 情景 B：外部贡献者（fork 主仓库再修改）
   - 6.5 仓库主人的操作指导（review 与合并）
   - 6.6 冲突的处理
   - 6.7 PR 礼仪与最佳实践
7. [常见坑速查表](#7-常见坑速查表)
8. [命令小抄](#8-命令小抄)

---

## 1. 为什么需要 Git 和 GitHub

**Git** 是一个**分布式版本控制系统**：它把你项目里每一次「存档」记录成一个提交（commit），每个提交都记着「改了什么、谁改的、什么时候、为什么改」。你可以随时回到任何一个存档点，也可以把两条开发线合并起来。

**GitHub** 是托管 Git 仓库的**平台**（同类还有 GitLab、Gitee 等）：把你的仓库放到云端，别人能看到、能下载、能提议修改，多人协作就有了「共同的会议室」。

一个直观的对比：

| 需求 | 只用文件夹复制 | 用 Git | 用 Git + GitHub |
|---|---|---|---|
| 保存历史版本 | `论文_终版_v3_真的最终版.docx` | 每次提交都是干净存档 | 同左 + 云端备份 |
| 找出某行是谁/何时改的 | 翻聊天记录 | `git blame` 一秒定位 | 同左 |
| 两个人同时改 | 互相覆盖 | 分支互不干扰，最后合并 | 分支 + 远程同步 + 网页审阅 |
| 贡献者没有仓库权限 | 发文件给他 | — | fork + Pull Request |

> 术语速览：**仓库（repository）** = 一个被 Git 管理的项目目录；**提交（commit）** = 一次存档；**分支（branch）** = 一条独立的开发线；**远程（remote）** = 仓库在云端（或别人机器上）的副本。

---

## 2. Git 基本操作：本地仓库

### 2.1 安装与首次配置

从 [git-scm.com](https://git-scm.com/downloads) 下载安装（Windows 版自带 Git Bash 和凭据管理器）。装好后**必须**配置身份——它会写进每一个提交里，是将来区分「谁干的」的唯一依据：

```bash
git config --global user.name  "你的名字"
git config --global user.email "你@邮箱.com"
```

> 邮箱建议用 GitHub 账号绑定的邮箱，这样 GitHub 能把你的提交和账号关联起来，头像绿点才会亮（隐私敏感者可在 GitHub 设置里开启 `Keep my email addresses private`，用 GitHub 提供的 `xxx@users.noreply.github.com`）。

查看配置：`git config --list`。常用推荐项：

```bash
git config --global init.defaultBranch main   # 新仓库默认分支叫 main（旧版叫 master）
git config --global core.quotepath false      # 让中文文件名正常显示（不变成 \xxx 转义）
```

### 2.2 三区模型：Git 的心脏

理解这三个区域，Git 的命令就不再神秘：

```
工作区          暂存区            本地仓库
(你正在编辑    (git add 后的     (git commit 后的
 的文件)        待提交快照)        永久存档)
  │  git add      │  git commit       │  git push
  │──────────────▶│──────────────────▶│──────────▶ 远程仓库(GitHub)
  │◀──────────────│◀──────────────────│◀──────────
     git restore     git reset            git pull
  (丢弃未暂存改动)  (取消暂存)          (取回远程更新)
```

- **工作区**：你眼前看到的文件。
- **暂存区（stage/index）**：你挑选好的「这次提交要包含哪些改动」。它存在的意义：一次提交只放一组相关的改动，而不是你桌面上所有乱七八糟的变化。
- **本地仓库**：提交历史，`git log` 能看到全部。

### 2.3 造一个仓库并完成第一次提交

```bash
mkdir 我的笔记 && cd 我的笔记
git init                      # ① 初始化，生成隐藏的 .git 目录
echo "# 我的笔记" > README.md   # ② 随便写点什么
git status                    # ③ 查看状态（新手要养成随手看的习惯）
git add README.md             # ④ 把改动放进暂存区（add . = 全部）
git commit -m "初始化仓库"      # ⑤ 提交，-m 后是提交说明
git log --oneline             # ⑥ 查看历史
```

日常循环就是 `改 → git status → git add → git commit`。几个要点：

- **提交说明写清楚「为什么」**：一个月后你自己都记不得「fix bug」修的是哪个 bug。推荐格式：一行动词开头的摘要（如 `修正第三章例题符号错误`），需要的话空一行再写细节。
- **一个提交只做一件事**：改错字和加新章节分两次提交，将来回滚/审查都方便。
- `git diff` 看未暂存的具体改动；`git diff --staged` 看已暂存的。
- `git restore 文件名` 丢弃某个文件未暂存的改动（**不可恢复**，慎用）；`git restore --staged 文件名` 只取消暂存、保留改动。
- **`.gitignore`**：在仓库根目录放一个 `.gitignore` 文件，列出不想纳入版本控制的东西（临时文件、编译产物、含密码的配置等），例如：
  ```
  *.tmp
  .DS_Store
  node_modules/
  secret.env
  ```
  已经被跟踪的文件不受影响，所以**敏感文件要在第一次提交前就忽略**。

---

## 3. 分支：并行开发不互相踩脚

分支就像平行世界：在 `main` 稳定的同时，你在 `写第四章` 分支上随便折腾，互不影响，做完再合回来。

```bash
git branch                     # 列出本地分支（* 号是当前分支）
git switch -c 写第四章           # 新建并切换到分支（旧写法 git checkout -b）
# ……在分支上正常 add / commit ……
git switch main                # 切回主分支
git merge 写第四章               # 把分支的提交合并进当前分支
git branch -d 写第四章           # 删除已合并的分支
```

一条被广泛验证的纪律：**main 分支永远保持可用状态**，所有新工作都在别的分支上做，做完通过 PR 合并回 main（见第 6 章）。这就是后面多人协作流程的地基。

**合并冲突**：如果两个分支改了**同一处**（同一段文字/同一片代码），Git 无法替你决定谁对谁错，会停下来说「冲突了」，并把文件改成这样：

```
<<<<<<< HEAD
当前分支的内容
=======
被合进来的分支的内容
>>>>>>> 写第四章
```

处理办法：打开文件，人工决定保留哪部分（或揉成两者结合），删掉 `<<<`/`===`/`>>>` 三组标记，然后 `git add 文件` 标记已解决，最后 `git commit` 完成合并。`git merge --abort` 可以放弃这次合并回到冲突前。

---

## 4. GitHub 与远程仓库

### 4.1 远程的概念与基本命令

**远程仓库**就是放在服务器上的一份仓库副本。协作的本质是：各自的本地仓库 ↔ 远程仓库之间搬运提交。

```bash
git clone https://github.com/某人/某仓库.git   # 下载远程仓库到本地（自动绑定，远程名叫 origin）
git remote -v                                 # 查看绑定了哪些远程
git remote add upstream <另一个远程的地址>      # 绑第二个远程（fork 工作流要用，见 6.4）
git push origin main                          # 把本地 main 的新提交推上去
git fetch origin                              # 只下载远程新提交，先不动自己的文件
git pull origin main                          # fetch + merge：下载并合并进当前分支
```

一句话区别：**push 是上传，pull 是下载合并，fetch 是只下载看看**。多人协作时推送被拒（non-fast-forward）几乎都是因为远程有别人先推的新提交——先 `git pull` 再 `git push` 即可。

### 4.2 身份认证（2026 年现状）

GitHub 早已不接受账号密码推送，三种主流方式：

| 方式 | 适用 | 说明 |
|---|---|---|
| **HTTPS + 凭据管理器** | 个人电脑日常使用 | Windows/Mac 的 Git 自带 Git Credential Manager，第一次 push 会弹浏览器登录授权，之后凭据存进系统凭据管理器，免密推送。**最省心，推荐入门首选** |
| **SSH 密钥** | 频繁推送、服务器 | `ssh-keygen -t ed25519` 生成密钥对，把公钥贴到 GitHub 账号设置里；之后走 `git@github.com:...` 地址免密 |
| **Personal Access Token (PAT)** | 脚本、CI | 在 GitHub 网页生成限时令牌当密码用；权限最小化、设过期时间 |

另有一条「免网页」的捷径：GitHub 官方 CLI（`gh`），`gh auth login` 登录后，开 issue、开 PR、看 CI 都可以在命令行完成（`gh pr create` / `gh issue create`），本教程以网页操作为主，装了它会更顺手。

### 4.3 仓库上的权限层级

一个 GitHub 仓库天然分成三层人，后面第 6 章的流程差异全部由此决定：

| 角色 | 权限 | 进入方式 |
|---|---|---|
| **仓库主人（Owner）** | 全部：合并 PR、加人、改设置、删仓库 | 建仓库的人（或组织管理员） |
| **协作者（Collaborator）** | 读 + 写：可**直接 push 分支**，但一般仍走 PR | 主人在 Settings → Collaborators 里邀请 |
| **外部贡献者** | 只读 | 任何人；想改就走 **fork + PR** |

> 判断自己属于哪层：试着 `git push`，被拒就是没写权限（或者去仓库页面看自己能不能直接建分支/编辑文件）。被拒了别慌——这正是 fork 工作流存在的意义，见 6.4。

---

## 5. Issue：把问题和想法变成可追踪的工单

**Issue（议题）**是仓库的「留言板 + 待办清单」：发现 typo、想加一章内容、某道例题答案疑似有错、想讨论一个方案——都先开 issue。它的价值在于**可追踪**：谁认领（assign）、什么状态（open/closed）、和哪个 PR 挂钩，全都串起来。

### 5.1 怎么提一个高质量 issue

网页上：仓库页 → `Issues` 标签 → 绿色 `New issue` 按钮。好 issue 的四要素：

1. **标题一句话说清问题**：✗「有错误」；✓「第三章 3.2 节泰勒公式系数排版错误」。
2. **正文三段式**：
   - **现象**：在哪里看到了什么（贴截图/原文引用）；
   - **预期**：应该是什么样；
   - **复现/依据**：怎么触发它，或你判断的出处（教材页码、官方文档链接）。
3. **环境**（涉及运行时才有必要）：操作系统、版本号等。
4. **别一贴多题**：三个不相关的问题开三个 issue，方便分别认领和关闭。

> 提示：仓库若配置了 issue 模板，点 New issue 会先让你选类型（bug / 功能建议 / 提问），照着填就好。写作语气对事不对人——issue 是工单，不是问责。

### 5.2 提了 issue 之后会发生什么

维护者会给它打标签（`bug`、`enhancement`、`documentation`…）、指派负责人，或直接回复讨论。**修完的标志是它被 close**——最优雅的 close 方式是让 PR 自动关闭它：在 PR 描述里写上关键字，合并时 GitHub 自动关闭对应 issue：

```
Fixes #12        # 合并后自动关闭第 12 号 issue
Closes #12       # 同义
Refs #12         # 仅关联，不自动关闭（适合“部分解决”）
```

在任意 issue/PR 评论区 `@某人` 会给对方发通知；每个 issue/PR 有一个专属编号（`#12`），全仓库通用，讨论其他 issue 时引用它即可。

---

## 6. Pull Request 详解：多人共创的核心

### 6.1 PR 到底是什么

**Pull Request（拉取请求，PR）**一句话：**「我这条分支上做好了一些提交，请把它们合并进目标分支（通常是 main），合并前请审阅。」**

它不是把文件发给别人，而是一条**正式的合并申请**，附带着：

- 完整的改动对照（红删绿增的 diff）；
- 逐行评论、整体审阅结论的能力；
- 自动检查（CI 测试、格式检查）的挂载点；
- 讨论线程与修改历史（你在原分支上继续 push，PR 会自动更新）。

一次 PR 的生命周期：

```
开发者                          仓库主人/维护者
  │ 建分支 → 提交 → push          │
  │ ──────── 开 PR ─────────────▶ │
  │                              │ review：留言 / 要求修改 / 批准
  │ ◀────────────────────────────│
  │ 在同一分支继续提交、push        │  （PR 自动更新，重新审）
  │                              │
  │                              │ 合并（merge）→ 按需删分支
  │                              │ PR 自动关闭，issue 若关联也自动关闭
```

**为什么有写权限也推荐走 PR？** 因为人审阅 + 讨论留痕 + 可回退，是多人项目防止「一人手滑、全员遭殃」的保险丝。直接 push main 适合只有你一个人的仓库。

### 6.2 三种角色模型

后面小节按角色分流程。先记住选择规则：

```
你能直接 push 到主仓库吗？
 ├─ 能（协作者/主人）──▶ 情景 A：在主仓库里建分支开发（6.3）
 └─ 不能（外部贡献者）─▶ 情景 B：fork 一份到自己账号下开发（6.4）
```

两种情景里「写代码 → 开 PR → review」的部分完全一样，差别只在**分支推到哪里**。仓库主人视角的 review 与合并见 6.5。

### 6.3 情景 A：协作者（有写权限）的标准流程

适用：你被邀请进团队（Settings → Collaborators 有你），或本就是主人。以一个真实例子贯穿（为仓库添加 LICENSE）：

**第 1 步：同步本地 main**

```bash
git switch main
git pull origin main          # 拿到别人的最新提交，别在旧基础上开工
```

> 刚 clone 的仓库可跳过；隔了几天再动手则必做。在过时的 main 上建分支，后面合并时冲突概率大增。

**第 2 步：从 main 建一个「任务分支」**

```bash
git switch -c add-mitnc-license     # 分支名用短横线连英文，描述这一小任务
```

分支命名习惯：`add-xxx`（新增）、`fix-xxx`（修复）、`doc-xxx`（文档）、`feat-xxx`（功能）。

**第 3 步：小步提交**

改文件 → `git status` → `git add` → `git commit`。一个任务分支只做一件事：这次 PR 只加一个 `LICENSE` 文件，就不要顺手改 README 的错字——那是另一个分支的事。

**第 4 步：推送分支到主仓库**

```bash
git push -u origin add-mitnc-license
```

`-u`（`--set-upstream`）把本地分支和远程分支绑定，之后直接 `git push` 即可。push 成功时终端会直接打印一条创建 PR 的链接：

```
remote: Create a pull request for 'add-mitnc-license' on GitHub by visiting:
remote:      https://github.com/用户/仓库/pull/new/add-mitnc-license
```

**第 5 步：打开 PR**

点上面的链接，或仓库页 → `Pull requests` → `New pull request` → 选 `base: main` ← `compare: add-mitnc-license`。填写：

- **标题**：一行动词开头说清做了什么（`Add MITNC-1.1 license`）；
- **描述**：**为什么**做、做了什么、如何验证；改动涉及敏感决策（如换开源许可证）时把注意事项写明；
- 有对应 issue 就写 `Fixes #12`；
- 右侧栏确认目标分支是 `main`（PR 是「从哪到哪」，别把方向选反）。

点 `Create pull request`，进入 review 阶段。

**第 6 步：按 review 意见继续改**

审阅者留言指出问题后，**不需要新开 PR**——回到本地，切到同一个分支，继续改、提交、push，PR 页面自动刷新成新版本：

```bash
git switch add-mitnc-license
# ……修改……
git add -A && git commit -m "按 review 意见调整 xxx"
git push
```

**第 7 步：合并后收尾**

维护者合并后，删除分支：

```bash
git switch main
git pull origin main           # 把刚合并的成果拉回本地
git branch -d add-mitnc-license          # 删本地分支
git push origin --delete add-mitnc-license   # 删远程分支（网页上按 Delete branch 也行）
```

保持「任务做完就删分支、main 干干净净」的习惯，分支列表才不会长成杂草丛。

### 6.4 情景 B：外部贡献者（fork 主仓库再修改）

适用：没有主仓库写权限——想给别人的开源项目贡献、同学在别的账号下建的项目、或主仓库规定「人人都走 fork」（很多大型开源项目如此，哪怕维护者自己）。

**核心思想：fork 是在「你自己的账号下」复制一份仓库。你推不动主仓库，但自己的 fork 想怎么推都行；最后请求主仓库从你的 fork 里拉取改动。**

**第 1 步：网页上 fork**

主仓库页右上角 `Fork` → `Create fork`。几秒后你账号下出现 `你的用户名/仓库`。

**第 2 步：克隆你自己的 fork（不是主仓库！）**

```bash
git clone https://github.com/你的用户名/仓库.git
cd 仓库
```

clone 下来自动绑定的 `origin` 指向你的 fork。

**第 3 步：把主仓库绑成第二个远程 upstream**

```bash
git remote add upstream https://github.com/主人用户名/仓库.git
git remote -v
# origin    https://github.com/你的用户名/仓库.git   ← 推代码到这里
# upstream  https://github.com/主人用户名/仓库.git   ← 只从这里同步最新进展
```

> 记法：`origin` 是「我的地盘」（可写），`upstream` 是「上游正主」（只读）。

**第 4 步：从 upstream 的 main 建分支开发**

```bash
git fetch upstream                       # 先取上游最新
git switch -c fix-typo-branch upstream/main   # 基于上游最新 main 建分支
# ……修改、add、commit……
```

**第 5 步：推到自己的 fork，开 PR 指向上游**

```bash
git push -u origin fix-typo-branch
```

然后两种方式开 PR：

- 你的 fork 页面会横幅提示 `This branch is N commits ahead of 主人/仓库:main`，点 `Contribute` → `Open pull request`；
- 或直接访问 `https://github.com/主人用户名/仓库/compare/main...你的用户名:fix-typo-branch`。

此时 PR 页面的 base 是**主仓库的 main**，head 是**你 fork 里的分支**——注意方向别选反（base ← compare 是「拉取方向」）。填写标题描述，创建。之后 review、修改、再 push 的循环与情景 A 第 6 步完全相同。

**第 6 步：长期贡献者的日常——保持 fork 同步**

主仓库在前进，你的 fork 会落后，开工前先同步：

```bash
git fetch upstream
git switch main
git merge upstream/main      # 或 git rebase upstream/main
git push origin main         # 把 fork 的 main 也推上去
```

> fork 工作流常见的翻车：直接在 fork 的 main 上开发——等主仓库一更新，你的分支塞满过期提交，PR diff 里混进一堆「别人的旧改动」。**永远在任务分支上干活**，main 只用来镜像上游。

### 6.5 仓库主人的操作指导（review 与合并）

你是 Owner/Collaborator 中的维护者，别人（同学/陌生贡献者）提了 PR，该做什么：

**（1）看什么**

- PR 描述是否说清了动机；diff 是否只做了一件事；
- 逐个文件看改动（`Files changed` 标签），点具体行可留**行内评论**——这是 review 最有价值的部分；
- 若配置了 CI，等检查（☑/☒）跑完再合并；
- 涉及许可证、依赖、安全面的改动，多留一个心眼，必要时在评论里 @ 更多人。

**（2）三种审阅结论**

review 结束时三选一（`Finish your review` 按钮）：

| 选项 | 含义 | 何时用 |
|---|---|---|
| **Comment** | 只留意见，不表态 | 讨论、提问、非阻塞建议 |
| **Approve** | 批准合并 | 达到合并标准 |
| **Request changes** | 要求修改后才合 | 有必须解决的问题 |

给意见的语气建议：「这里改成 X 会更清楚，因为 Y」优于「这不对」；对人客客气气，对代码锱铢必较。

**（3）合并方式三选一**（`Merge pull request` 按钮旁的下拉箭头）

| 方式 | 效果 | 适合 |
|---|---|---|
| **Create a merge commit** | 保留分支上全部提交 + 附加一个合并提交；历史呈真实分叉 | 想完整保留过程与拓扑 |
| **Squash and merge** | 压成**一个**提交进 main | 分支里有一堆 `fix typo`/`再改`的碎提交，只想留一条干净记录 |
| **Rebase and merge** | 逐个提交变基到 main 上，无合并提交 | 想线性历史且每个提交都有意义 |

对讲义/文档类共创项目，**Squash and merge** 通常最省心：main 历史一条线，每个合并就是「一次贡献」。

**（4）合并后的动作**

- 点提示里的 `Delete branch` 清理已合并分支（fork 来的 PR 删的是贡献者 fork 里的分支，删不掉也不用管）；
- 确认关联的 issue 被自动关闭（写了 `Fixes #N` 才会）；
- 对外部贡献者道声谢——社区温度就是这一句 `Thank you for your contribution!`。

**（5）主人侧的预防性设置**（Settings 里）

- **Branch protection**（分支保护）：给 main 上锁——禁止直接 push、要求 PR、要求 N 个 approve、要求 CI 通过。团队 ≥2 人就值得开，是从制度上强制「人人走 PR」的开关（注意：免费版对私有仓库有限制，公开仓库可用）。
- **CODEOWNERS**（`.github/CODEOWNERS` 文件）：指定「哪些路径的改动必须由谁审」，如 `05_建模/ @建模负责人`。

**（6）不想合怎么办**

关闭 PR 前**留一句理由**（`Close` 按钮旁选 `Close not planned` 并评论），比如「与 #8 重复，已在别处解决」。直接无声关闭是开源社区的冷暴力，能避免就避免。

### 6.6 冲突的处理

PR 页面出现 `This branch has conflicts that must be resolved` = 目标分支在你开发期间改了同一处。两条路：

**路 A：本地解决（推荐，可控）**

```bash
# 协作者（情景 A）：
git fetch origin
git switch add-mitnc-license
git merge origin/main        # 或 git rebase origin/main
# fork（情景 B）：把 origin 换成 upstream

# 逐个打开冲突文件，处理 <<< >>> 标记（见第 3 章）：
git add 修改过的文件
git commit                  # rebase 的话是 git rebase --continue
git push                    # PR 自动更新，冲突标记消失
```

merge 与 rebase 的取舍：merge 简单直观；rebase 让 PR 变成「基于最新 main 的干净提交」，维护者更喜欢，但会改写提交（需要 `git push --force-with-lease` 覆盖远程分支，见第 7 章）。

**路 B：网页解决**：冲突提示条上 `Resolve conflicts` 按钮进网页编辑器，适合冲突简单（几行）的情况。复杂冲突 GitHub 会拒绝并让你回本地。

### 6.7 PR 礼仪与最佳实践

**提交者侧：**

- **小而专**：一次 PR 一个主题。300 行以内的 PR 通常当天就被审完；3000 行的会拖到天荒地老。
- **描述写 Why**：diff 本身就是 What，维护者最想知道你**为什么**这么改。
- 自我审查一遍再提交：开 PR 后自己先看 `Files changed`，把调试代码、多余空行清掉。
- 尊重 Request changes：逐条回应评论（回复 + 修改 + push），别静默地推一版新提交。
- PR 被要求大改时，如果方向确实变了，关旧开新并互相注明。

**维护者侧：**

- **及时响应**：24–48 小时内至少留个「收到，周末看」；
- 反馈给「可执行的动作」而不是「感觉不好」；
- 对外部贡献者的第一次 PR 格外耐心——第一次贡献体验决定一个项目社区的质量。

---

## 7. 常见坑速查表

| 症状 | 原因 | 解法 |
|---|---|---|
| `git push` 报 `non-fast-forward` / `rejected` | 远程有你没有的提交（别人先推了） | `git pull` 再 `git push`；反复冲突可 `git pull --rebase` |
| `git push` 要密码但输入账号密码被拒 | GitHub 已废除密码推送 | 首次会弹浏览器授权（凭据管理器）；或改用 SSH/PAT，见 4.2 |
| 中文文件名显示成 `"\346\226\207..."` | 默认转义路径 | `git config --global core.quotepath false` |
| 警告 `LF will be replaced by CRLF` | Windows/Unix 换行符差异 | 纯文档无害可忽略；团队统一：`git config --global core.autocrlf input`（或仓库根加 `.gitattributes` 写 `* text=auto`） |
| 不小心 commit 了 100MB 的大文件/敏感文件 | — | 还没 push：`git reset --soft HEAD~1` 撤回提交后删文件；已 push：`git rm --cached 文件` 并尽快改密钥（历史里的可用 `git filter-repo` 清理） |
| 想撤销上一次提交但保留改动 | — | `git reset --soft HEAD~1`（`--hard` 则连文件改动一起丢，慎用） |
| `git push --force` 被同事骂 | 强推覆盖了别人的提交 | 几乎永远改用 `--force-with-lease`（远程有新提交时会拒绝，保险丝）；共享分支不要 force |
| fork 的 PR 混入几百个无关提交 | 在 fork 的 main 上开发，或 fork 太旧 | 按 6.4 重建任务分支：`git switch -c fix upstream/main` 再 cherry-pick/重做你的改动 |
| 合并后分支删不掉 `git branch -d` 拒绝 | 分支尚未合并（`-d` 是安全锁） | 确认真不要了用 `git branch -D`；先想清楚再按 |
| PR 显示 `This branch is out-of-date` | 目标分支前进了但无冲突 | 点 `Update branch` 按钮即可，一般无需处理 |

---

## 8. 命令小抄

```bash
# ── 配置 ─────────────────────────────────────────
git config --global user.name "名字"        # 身份（写进每个提交）
git config --global user.email "邮箱"
git config --global init.defaultBranch main
git config --list                           # 查看配置

# ── 本地基本循环 ─────────────────────────────────
git init / git clone <地址>                 # 建仓库 / 下载仓库
git status                                  # 当前状态（随手看）
git add <文件|.>                            # 暂存
git commit -m "说明"                         # 提交
git log --oneline                           # 历史
git diff [--staged]                         # 改动明细（[已暂存的]）

# ── 撤销（从轻到重）──────────────────────────────
git restore --staged <文件>                 # 取消暂存，改动还在
git restore <文件>                          # 丢弃工作区改动（不可恢复）
git reset --soft HEAD~1                     # 撤销上次提交，改动回到暂存区
git commit --amend                          # 修补上一次提交（未 push 前）

# ── 分支 ─────────────────────────────────────────
git branch                                  # 列分支
git switch -c <名>                           # 新建+切换
git switch <名>                              # 切换
git merge <名>                               # 合并进当前分支
git branch -d <名>                           # 删已合并分支

# ── 远程 ─────────────────────────────────────────
git remote -v                               # 看远程
git remote add upstream <地址>               # fork 流程绑上游
git fetch [upstream]                        # 只下载
git pull [upstream main]                    # 下载+合并
git push -u origin <分支>                    # 推送（-u 绑定跟踪）
git push origin --delete <分支>              # 删远程分支
```

**工作流速记（最重要的两行）：**

```bash
# 情景 A 协作者：fetch → 建分支 → 提交 → push → PR → review → merge → 删分支
# 情景 B fork：  fork → clone 自己的 → add upstream → 建分支 → push origin → 向 upstream 开 PR → 常态同步
```

---

## 延伸阅读

- 官方教程（中文）：[Pro Git Book](https://git-scm.com/book/zh/v2)
- 交互式练习：[Learn Git Branching](https://learngitbranching.js.org/?locale=zh_CN)
- GitHub 官方文档：[docs.github.com](https://docs.github.com/zh)
- 可视化理解 rebase/merge：[「图解 Git」](https://marklodato.github.io/visual-git-guide/index-zh-cn.html)
